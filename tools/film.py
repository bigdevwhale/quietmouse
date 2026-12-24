"""Film strip of the living house: python tools/film.py <dir> name|query|room or house|seconds between frames ..."""
import functools, http.server, sys, threading, io
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / "design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 256
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
def film(a):
    name, q, where, gap = a.split("|")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 393, "height": 851})
        pg.on("pageerror", lambda e: print(name, "ERR", e))
        pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?shot&{q}&lang=ru"); pg.wait_for_function("window.READY")
        pg.evaluate("w=>{walkOn=true;w==='house'?house():visit(w,1);Object.assign(cam,goal);settleAll();errAt=prev+300;errElse=prev+300}", where)
        o = Image.new("RGB", (8 * 236, 510))
        for i in range(8):
            pg.wait_for_timeout(float(gap) * 1000)
            o.paste(Image.open(io.BytesIO(pg.screenshot())).convert("RGB").resize((235, 510)), (i * 236, 0))
        o.save(Path(sys.argv[1]) / f"{name}.png"); b.close()
with ThreadPoolExecutor(4) as ex: list(ex.map(film, sys.argv[2:]))
