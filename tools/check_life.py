"""Touches every point of every room and of the house, and compares thirty visits."""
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
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    def page(q):
        pg = b.new_context(viewport={"width": 393, "height": 851}, has_touch=True).new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=ru&{q}"); pg.wait_for_function("window.READY"); return pg
    # every point of every place answers with a sound that exists
    z = page("h=12&shot&tr=vase,letter,boots,scarf,drawing,books,basket,pie,blocks,snowmouse"); mute = z.evaluate("""(()=>{touchPiece=()=>{};say=()=>{};dock=()=>{};newVisit;const go=visit;const bad=new Set(),all=new Set();let n=0;for(const night of[0,1]){shiftH=null;for(const r of HOUSE){visit=go;go(r.id,1);visit=()=>{};Object.assign(cam,goal);prev+=16;room(r,prev,night,false);
      for(let x=12;x<1024;x+=32)for(let y=12;y<1536;y+=32){window.HEARD=[];here=r;whole=false;tap(r.x+x,r.y+y);n++;if(!HEARD.length)bad.add('silent '+r.id+' '+x+','+y);for(const s of HEARD){all.add(s);if(!SND[s])bad.add('no sound '+s)}}}}
      for(let x=-1390;x<2470;x+=60)for(let y=-700;y<6900;y+=60){window.HEARD=[];here=R_('room');whole=true;tap(x,y);n++;if(!HEARD.length)bad.add('silent house '+x+','+y);for(const s of HEARD){all.add(s);if(!SND[s])bad.add('no sound '+s)}}
      const named=[...Object.values(HIT).flat().map(q=>q[4]).filter(q=>q!=='roof'),...Object.values(TOUCH).map(q=>q[0]),...Object.values(VOICE).filter(Boolean),...Object.values(DOES).map(q=>q[1]),...TRACE.map(q=>q.s),...Object.values(GUEST).map(q=>q.s),...Object.values(LOOP),...Object.values(DOCK)];for(const s of named)if(!SND[s])bad.add('no sound '+s);
      for(const q of TRACE)if(!IMG[q.n==='vase'?'vase_twig':q.n])bad.add('no picture '+q.n);return[n,all.size,...bad]})()""")
    ok(f"every touch sounds ({mute[0]} touches, {mute[1]} sounds)", len(mute) == 2); print("\n".join(mute[2:12]))
    # visits differ
    v = z.evaluate("""(()=>{const seen=[];shiftH=0;for(let i=0;i<30;i++){newVisit();const D=now();const o={...about(),h:15,d:0,sky:'clear',wet:false};const out={};for(const k in DAY){let e=DAY[k][0];for(const x of DAY[k])if(15>=x[0])e=x;out[k]=e[1]?{room:e[1],id:e[2]}:null}adapt(out,{...o,free:false});vary(out,o);seen.push(JSON.stringify(out)+S.tr)}let same=0;for(let i=1;i<30;i++)if(seen[i]===seen[i-1])same++;return[same,new Set(seen.map(s=>s.split('}[')[0])).size,S.tr.length]})()""")
    ok(f"every visit is different {v}", v[0] == 0 and v[1] > 12)
    print("errors", errs); b.close()
