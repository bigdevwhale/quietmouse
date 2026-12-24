"""Records 22 s of every room as the app really sounds, into <folder>/mix_<room>.wav, and checks that only sounds of the room itself are heard.\n\n    python tools/check_rooms.py <folder> [query, by default h=14]"""
import base64, sys
import subprocess, functools, http.server, threading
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
out = Path(sys.argv[1]); q = sys.argv[2] if len(sys.argv) > 2 else "h=14"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required", "--mute-audio"]); G = {}
    for k in ("room", "kitchen", "nursery", "bedroom", "attic", "workshop", "pantry", "street"):
        g = G[k] = b.new_context(viewport={"width": 196, "height": 425}).new_page(); g.on("pageerror", lambda e: errs.append(str(e)))
        g.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=ru&{q}")
    for k, g in G.items():
        g.wait_for_function("window.READY"); g.evaluate("S.asked=S.led=true;S.tick=false;room=garden=walls=roof=()=>{};$('#in').click()")          # only the sound matters here
    for k, g in G.items():
        g.wait_for_function("A&&A.state==='running'&&HOUSE.every(r=>AIR[r.id].now.every(q=>BUF[(ALIAS[q[0]]||q)[0]+'_0']))", timeout=40000)
        g.evaluate("""k=>{visit(k,1);window.USED=new Set();const c=A.createBufferSource.bind(A);A.createBufferSource=()=>{const s=c(),t=s.start.bind(s);s.start=(...a)=>{for(const n in BUF)if(BUF[n]===s.buffer)USED.add(n);t(...a)};return s};
          setTimeout(()=>{const d=A.createMediaStreamDestination();lid.connect(d);const m=new MediaRecorder(d.stream),L=[];m.ondataavailable=e=>L.push(e.data);m.onstop=async()=>{const u=new Uint8Array(await new Blob(L).arrayBuffer());let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));window.REC=btoa(s)};m.start();setTimeout(()=>m.stop(),22000)},1500)}""", k)
    good = True
    for k, g in G.items():
        g.wait_for_function("window.REC", timeout=40000); used = g.evaluate("[...USED]"); own = g.evaluate("k=>AIR[k].now.map(q=>(ALIAS[q[0]]||q)[0])", k); good &= any(n[:-2] in own for n in used) and not any(n.startswith("m_") for n in used)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "-", "-ac", "1", "-ar", "24000", str(out / f"mix_{k}.wav")], input=base64.b64decode(g.evaluate("REC")), check=True)
        print(k, used, flush=True)
    ok("every room has its own sounds and no tunes", good); print("errors", errs); b.close()
