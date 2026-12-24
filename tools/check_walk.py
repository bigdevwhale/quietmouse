"""The family on its feet: twenty minutes of the house in fast time. Nobody is lost, doubled or stuck; somebody moves in the room we look at."""
import functools, http.server, sys, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / "design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 256
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
JS = """(()=>{const run=direct;window.direct=()=>{};{const D=new Date();shiftH=%s-D.getHours()-D.getMinutes()/60}walkOn=true;settleAll();whole=false;here=R_('room');let t=prev+100,bad={},n=0;const no=(k)=>bad[k]=(bad[k]||0)+1;const doneIn={},still={};let mets=0,floors=0,climbing={},seenM=new Set(),core=0,stepN=0;let quiet=0,maxQuiet=0,moves=0,lost={};
 was=t;for(let i=0;i<36000;i++){t+=33;prev=t;shiftH+=33/36e5;run(t);if(i%%6000===5999){here=HOUSE[(i/6000|0)*3%%HOUSE.length]}
  if(i%%200===0)for(const r of HOUSE)for(const o of[...walkers(r),...leftThings(r)])if(!IMG[o.n])no('no picture '+o.n);for(const M of meets)if(M.t0&&!seenM.has(M)){seenM.add(M);mets++}let anyMove=0;for(const b in folk){const f=folk[b];if(f.climb&&!climbing[b])floors++;climbing[b]=!!f.climb;if(f.climb&&(isNaN(f.climb.y)||f.climb.y<0||f.climb.y>1500))no('off the ladder '+b);if(f.pose){const a=act[f.pose];if(!a||!a.id)no('pose without picture '+b);if(f.a>.99&&a&&a.a>.99)no('doubled '+b)}
   else if(f.room){if(f.fr<4||f.climb)anyMove|=f.room===here.id;if(f.fr<4){stepN++;if(!f.climb&&solids(f.room).some(o=>inside(o,f.x,f.y,-10)))core++}if(isNaN(f.x+f.y))no('NaN '+b);const key=f.room+f.x.toFixed(0)+f.y.toFixed(0)+(f.climb?f.climb.y.toFixed(0):'');if(still[b]!==key){still[b]=key;lost[b]=t}else if(t-lost[b]>60000)no('stuck '+b+' in '+f.room)}
   if(f.pose||!f.room)lost[b]=t}
  if(anyMove)moves++;if(anyMove)quiet=0;else{quiet+=.033;maxQuiet=Math.max(maxQuiet,quiet)}}
 for(const R in STOP)for(const s of STOP[R])if(!SND[s[4]])no('no sound '+s[4]);window.HEARD=[];for(const b in folk){HEARD.length=0;touchWalker(folk[b],.5);if(!HEARD.length)no('silent '+b)}
 return{bad,meetings:mets,floors,throughThings:+(core/stepN).toFixed(3),movingShare:+(moves/36000).toFixed(2),longestQuiet:Math.round(maxQuiet)}})()"""
def one(h):
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 393, "height": 851}); er = []
        pg.on("pageerror", lambda e: er.append(str(e)))
        pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=ru&shot&h={h}"); pg.wait_for_function("window.READY")
        r = pg.evaluate(JS % h); b.close(); return h, r, er
with ThreadPoolExecutor(2) as ex:
    for h, r, er in ex.map(one, [float(a) for a in sys.argv[1:]] or [8.4, 11.2, 15, 18.4, 20.8, 22.9]):
        print("ok  " if not r["bad"] and not er else "FAIL", h, r, er)
