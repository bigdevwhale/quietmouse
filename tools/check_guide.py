"""The first visit: follows the firefly with real gestures; then only watches; then comes a second time. python tools/check_guide.py [folder for pictures]"""
import sys
import functools, http.server, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / "design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 256
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
errs = []
def ok(name, v): print("ok  " if v else "FAIL", name)
out = sys.argv[1] if len(sys.argv) > 1 else None
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--mute-audio"])
    def page(w=393, h=851, init=""):
        c = b.new_context(viewport={"width": w, "height": h}, has_touch=True); g = c.new_page(); g.on("pageerror", lambda e: errs.append(str(e)))
        if init: g.add_init_script(init)
        g.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=ru&h=14"); g.wait_for_function("window.READY"); g.click("#in"); return g
    g = page(); step = lambda i, q=g, ms=14000: q.wait_for_function(f"guide&&guide.i==={i}&&!guide.next", timeout=ms)
    said = lambda q: q.evaluate("$('#say').textContent")
    def pic(n):
        if out: g.wait_for_timeout(1700); g.screenshot(path=f"{out}/g{n}.png")
    def drag(x0, y0, x1, y1):
        g.mouse.move(x0, y0); g.mouse.down()
        for i in range(1, 9): g.mouse.move(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * i / 8); g.wait_for_timeout(16)
        g.mouse.up()
    step(0); pic(0); g.mouse.click(85, 560); step(1); ok("touch -> sideways", "вбок" in said(g)); pic(1)
    drag(340, 430, 50, 430); g.wait_for_timeout(700)
    if g.evaluate("here.id") == "room": drag(340, 430, 50, 430)
    step(2); ok("kitchen -> floors", g.evaluate("here.id") == "kitchen"); pic(2)
    drag(196, 300, 196, 620); step(3); ok("floors -> whole house", g.evaluate("here.id") == "bedroom"); pic(3)
    g.evaluate("house()"); step(4); ok("house -> look in", True); pic(4)
    g.mouse.click(150, 390); g.wait_for_function("!guide", timeout=9000); ok("ends and is remembered", g.evaluate("S.led") and "Вот и всё" in said(g))
    g.wait_for_function("$('#sheet').classList.contains('on')", timeout=9000); ok("then asks about the place", True)
    g.evaluate("close();SHEET.settings()"); g.click("[data-a=way]"); step(0); ok("can be shown again", True)
    # the second visit
    q = page(init="localStorage['quietmouse.v1']='{\"led\":true,\"asked\":true}'"); q.wait_for_timeout(4500); ok("no hints on the second visit", q.evaluate("guide===null"))
    # who only looks (time runs eight times faster)
    w = page(851, 393); step(0, w); w.evaluate("(()=>{const f=showWay;let k=0;showWay=t=>{if(guide){guide.t-=120;if(guide.next)guide.next-=120}f(t)}})()")
    w.wait_for_function("!guide", timeout=30000); ok("who only looks is left in peace", w.evaluate("S.led===true"))
    print("errors", errs); b.close()
