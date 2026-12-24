"""Screenshots of the prototype: python tools/shots.py <outdir> name:query[:js] ..."""
import sys, http.server, threading, functools
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / "design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 256
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
out = Path(sys.argv[1])
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for spec in sys.argv[2:]:
        name, q, *js = spec.split("|")
        land = name.startswith("land")
        c = b.new_context(viewport={"width": 851, "height": 393} if land else {"width": 320, "height": 568} if name.startswith("small") else {"width": 800, "height": 1280} if name.startswith("tab") else {"width": 1280, "height": 800} if name.startswith("wide") else {"width": 393, "height": 851}, device_scale_factor=2)
        pg = c.new_page()
        pg.on("pageerror", lambda e: print(name, "ERR", e)); pg.on("console", lambda m: m.type == "error" and "favicon" not in m.location.get("url","") and print(name, m.text, m.location.get("url")))
        pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?shot&{q}&lang=ru")
        pg.wait_for_function("window.READY", timeout=20000)
        if js: pg.evaluate(js[0])
        pg.wait_for_timeout(1800)
        pg.screenshot(path=str(out / f"{name}.png")); c.close()
    b.close()
