import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
}

// Release signing comes from environment variables, as in the sibling apps.
// Without them the release build falls back to the debug key so it still installs.
val releaseKeystore = System.getenv("SIGNING_KEYSTORE_PATH")?.let(::file)?.takeIf { it.exists() }

android {
    namespace = "app.quietmouse"
    compileSdk = 36
    defaultConfig {
        applicationId = "app.quietmouse"
        minSdk = 28
        targetSdk = 36
        versionCode = (System.getenv("VERSION_CODE") ?: "1").toInt()
        versionName = System.getenv("VERSION_NAME") ?: "1.0.0"
    }
    signingConfigs {
        if (releaseKeystore != null) create("release") {
            storeFile = releaseKeystore
            storePassword = System.getenv("SIGNING_STORE_PASSWORD")
            keyAlias = System.getenv("SIGNING_KEY_ALIAS")
            keyPassword = System.getenv("SIGNING_KEY_PASSWORD")
        }
    }
    buildTypes {
        // A test build never takes the place of the real app.
        debug { applicationIdSuffix = ".dev" }
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"))
            signingConfig = signingConfigs.findByName("release") ?: signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures { buildConfig = true }
    androidResources { noCompress += listOf("webp", "woff2", "ogg") }
    lint { disable += setOf("GradleDependency", "AndroidGradlePluginVersion") }
    sourceSets["main"].assets.srcDir(layout.buildDirectory.dir("house"))
}

kotlin { compilerOptions { jvmTarget.set(JvmTarget.JVM_17) } }

// The house itself lives in design/: the same files open in a desktop browser.
val house by tasks.registering(Sync::class) {
    from(rootProject.file("design")) {
        include("prototype.html", "house.js", "art.js", "life.js", "walk.js", "story.js", "en.js", "snd.js", "snd/*.ogg", "art/*.webp", "fonts/fonts.css", "fonts/*.woff2")
        into("house")
    }
    into(layout.buildDirectory.dir("house"))
}
tasks.named("preBuild") { dependsOn(house) }
