"""Nobody is ever stuck: every mouse goes alone from many places of a room to every stop and seat of it, at several hours. usage: check_paths.py [walk.js]"""
import functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / "design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 256
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 393, "height": 851}); er = []
    pg.on("pageerror", lambda e: er.append(str(e)))
    if len(sys.argv) > 1: pg.route("**/walk.js", lambda r: r.fulfill(body=Path(sys.argv[1]).read_text(encoding="utf-8"), content_type="text/javascript"))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=ru&shot&h=17.88&st=0.0"); pg.wait_for_function("window.READY")
    r = pg.evaluate("""()=>{const out={walks:0,stuck:0,slow:0,through:0,steps:0,where:{},longest:0,ms:0};snd=()=>{};let T=prev+1e6;
      shiftH=0;for(const h of[8.4,13.5,17.88,20.8]){shiftH+=h-hour();castNow=cast();settleFolk();for(const k in act)act[k]={id:castNow[k]?castNow[k].id:null,room:castNow[k]?castNow[k].room:null,a:1,f:0,n:0,t:1};
       for(const r of HOUSE)for(const b of['boy','mama']){const f=folk[b],goals=STOP[r.id].map(s=>[s[0],s[1]]);for(const k in castNow)if(castNow[k]&&castNow[k].room===r.id)crewOf(k,castNow[k].id).forEach((_,i,c)=>{const q=place(r.id,castNow[k].id,i,c.length);goals.push([q.x,q.y])});
        for(const G of goals)for(const S0 of[[418,1092],[120,1000],[900,1010],[150,1400],[880,1420],[520,1200]]){
         for(const o in folk)folk[o].room=o===b?r.id:null;Object.assign(f,{pose:null,x:S0[0],y:S0[1],a:1,climb:null,wait:0,legKey:null,way:null,round:null,hurry:1,todo:[]});prev=T;for(const k in solidAt)delete solidAt[k];
         const to={room:r.id,x:G[0],y:G[1]};let t0=T,still=0,lx=f.x,ly=f.y,bad=0,mark=T;const w0=performance.now();
         while(T-t0<60000&&!step1(f,to,33,T)){T+=33;prev=T;out.steps++;if(solids(r.id).some(o=>inside(o,f.x,f.y,0)))out.through++;if(T-mark>1500){if(Math.hypot(f.x-lx,f.y-ly)<12)bad=1;lx=f.x;ly=f.y;mark=T}}
         out.ms+=performance.now()-w0;out.walks++;const s=(T-t0)/1000;out.longest=Math.max(out.longest,s);if(bad){out.stuck++;out.where[r.id]=(out.where[r.id]||0)+1}if(s>30)out.slow++;T+=5000}}}
      out.through=+(out.through/out.steps).toFixed(3);out.msPerStep=+(out.ms/out.steps).toFixed(3);delete out.ms;return out}""")
    print("ok  " if not r["stuck"] and not r["slow"] and not er else "FAIL", r, er); b.close()
