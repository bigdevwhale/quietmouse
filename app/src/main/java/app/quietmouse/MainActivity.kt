package app.quietmouse

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.location.Location
import android.location.LocationManager
import android.os.Build
import android.os.Bundle
import android.view.View
import android.view.WindowInsets
import android.view.WindowInsetsController
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import java.io.ByteArrayInputStream
import java.io.IOException
import java.util.Locale

/** The whole app is one window into the house. The house is a page in the assets; only the weather comes from outside. */
class MainActivity : Activity() {
    private lateinit var web: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        web = WebView(this).apply {
            setBackgroundColor(Color.rgb(0x17, 0x12, 0x0E))
            overScrollMode = View.OVER_SCROLL_NEVER
            isHapticFeedbackEnabled = false
            setOnLongClickListener { true }
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.mediaPlaybackRequiresUserGesture = false
            settings.textZoom = 100
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            addJavascriptInterface(Phone(), "Phone")
            webViewClient = House()
        }
        setContentView(web)
        awake(true)
        fullScreen()
        if (Build.VERSION.SDK_INT >= 33) onBackInvokedDispatcher.registerOnBackInvokedCallback(0) { back() }
        // `adb shell am start ... -e q fps` opens the page with a query; only in the test build.
        val query = if (BuildConfig.DEBUG) intent.getStringExtra("q").orEmpty() else ""
        web.loadUrl("https://$HOST/prototype.html" + if (query.isEmpty()) "" else "?$query")
    }

    override fun onStart() {
        super.onStart()
        web.onResume()
    }

    /** The page sees that it is hidden: it goes quiet and the work in hand waits. */
    override fun onStop() {
        web.onPause()
        super.onStop()
    }

    override fun onDestroy() {
        web.destroy()
        super.onDestroy()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) fullScreen()
    }

    @Deprecated("Used below Android 13")
    @SuppressLint("GestureBackNavigation")
    override fun onBackPressed() = back()

    /** Back closes the sheet, then steps out to see the whole house, then leaves. */
    private fun back() {
        web.evaluateJavascript("!!(window.goBack && goBack())") { if (it != "true") moveTaskToBack(true) }
    }

    private fun awake(on: Boolean) {
        if (on) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
    }

    @Suppress("DEPRECATION")
    private fun fullScreen() {
        if (Build.VERSION.SDK_INT >= 30) {
            window.setDecorFitsSystemWindows(false)
            window.insetsController?.run {
                systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                hide(WindowInsets.Type.systemBars())
            }
        } else {
            window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or View.SYSTEM_UI_FLAG_FULLSCREEN or
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
        }
    }

    override fun onRequestPermissionsResult(code: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(code, permissions, results)
        if (results.firstOrNull() == PackageManager.PERMISSION_GRANTED) find() else tell(null)
    }

    private fun tell(at: Location?) {
        val args = if (at == null) "null" else String.format(Locale.ROOT, "%.1f,%.1f", at.latitude, at.longitude)
        web.evaluateJavascript("gotPlace($args)", null)
    }

    @SuppressLint("MissingPermission")
    private fun find() {
        val service = getSystemService(LocationManager::class.java)
        val known = service.allProviders.mapNotNull { runCatching { service.getLastKnownLocation(it) }.getOrNull() }.maxByOrNull { it.time }
        if (known != null && System.currentTimeMillis() - known.time < 6 * 60 * 60 * 1000L) return tell(known)
        // Ask once; if nothing comes in time, an old place is still better than none.
        var answered = false
        val answer = { at: Location? -> if (!answered) { answered = true; tell(at ?: known) } }
        runCatching {
            if (Build.VERSION.SDK_INT >= 30) service.getCurrentLocation(LocationManager.NETWORK_PROVIDER, null, mainExecutor) { answer(it) }
            else @Suppress("DEPRECATION") service.requestSingleUpdate(LocationManager.NETWORK_PROVIDER, { answer(it) }, mainLooper)
        }.onFailure { answer(null) }
        web.postDelayed({ answer(null) }, 15_000)
    }

    private inner class Phone {
        /** Once everyone in the house is asleep the page lets the phone's screen go out too. */
        @JavascriptInterface
        fun awake(on: Boolean) = runOnUiThread { this@MainActivity.awake(on) }

        @JavascriptInterface
        fun version(): String = BuildConfig.VERSION_NAME

        /** The StillCraft links open outside; the page itself never leaves the house. */
        @JavascriptInterface
        fun open(link: String) = runOnUiThread {
            val uri = Uri.parse(link)
            if (uri.scheme == "https" && uri.host in OUTSIDE) runCatching { startActivity(Intent(Intent.ACTION_VIEW, uri)) }
        }

        /** Finds the rough place for the weather; the page gets the answer in gotPlace(). */
        @JavascriptInterface
        fun where() = runOnUiThread {
            if (checkSelfPermission(COARSE) == PackageManager.PERMISSION_GRANTED) find() else requestPermissions(arrayOf(COARSE), 1)
        }
    }

    private inner class House : WebViewClient() {
        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? {
            if (request.url.scheme == "https" && request.url.host in SKY) return null
            val path = request.url.path.orEmpty().trimStart('/')
            val type = when (path.substringAfterLast('.')) {
                "html" -> "text/html"
                "js" -> "text/javascript"
                "css" -> "text/css"
                "webp" -> "image/webp"
                "woff2" -> "font/woff2"
                "ogg" -> "audio/ogg"
                else -> "application/octet-stream"
            }
            return try {
                if (request.url.host != HOST) throw IOException("outside the house")
                WebResourceResponse(type, if (type.startsWith("text")) "utf-8" else null, assets.open("house/$path"))
            } catch (_: IOException) {
                WebResourceResponse("text/plain", "utf-8", 404, "Not found", emptyMap(), ByteArrayInputStream(ByteArray(0)))
            }
        }

        /** Only the house itself may be loaded (again): a change of language reloads the page. */
        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest) = request.url.host != HOST

        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
            recreate()
            return true
        }
    }

    private companion object {
        const val COARSE = Manifest.permission.ACCESS_COARSE_LOCATION
        const val HOST = "house.quietmouse.invalid"
        val OUTSIDE = setOf("t.me", "bigdevwhale.github.io")
        val SKY = setOf("api.open-meteo.com", "geocoding-api.open-meteo.com")
    }
}
