"""Twenty minutes in the nursery with the children on the far side of the bed: nobody marks time on the way. Prints who stood still and for how long. usage: check_stand.py [old walk.js]"""
import functools, http.server, sys, threading, json
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent.parent/"design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
http.server.ThreadingHTTPServer.request_queue_size=256
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=str(D)));threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome");pg=b.new_page(viewport={"width":393,"height":851})
    if len(sys.argv)>1:pg.route("**/walk.js",lambda r:r.fulfill(body=Path(sys.argv[1]).read_text(encoding="utf-8"),content_type="text/javascript"))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=ru&shot&h=17.88&st=0.0&tr=pie,vase3,letter,boots,scarf,bucket2,vase2,piebench");pg.wait_for_function("window.READY")
    print(json.dumps(pg.evaluate("""()=>{const o=[];frame=()=>{};snd=()=>{};say=()=>{};visit('nursery',1);Object.assign(cam,goal);let t=prev+1e5;was=t-17;walkOn=true;const c0=cast;cast=()=>({...c0(),kids:{room:'nursery',id:'kids_ride'}});settleFolk();
     const m={},st={stand:{},worst:[]};let n=0;for(let i=0;i<72000;i++){t+=16.7;prev=t;direct(t);for(const b in folk){const f=folk[b],q=m[b]||(m[b]={x:0,y:0,t,k:''});const k=f.pose||f.at&&f.todo.length||!f.room?'busy':f.climb?'climb':f.here?'here':'go';
       if(k==='busy'||k==='climb'||k!==q.k||Math.hypot(f.x-q.x,f.y-q.y)>12){const d=t-q.t;if((q.k==='go'||q.k==='here')&&d>2000){const w=q.k+' '+b+' '+q.r+' '+(q.x/20|0)*20+','+(q.y/20|0)*20;const z=st.stand[w]||(st.stand[w]=[0,0]);z[0]++;z[1]=Math.max(z[1],Math.round(d/100)/10)}Object.assign(q,{x:f.x,y:f.y,t,k,r:f.room})}}}
     return Object.entries(st.stand).sort((a,b)=>b[1][1]-a[1][1]).slice(0,14).map(([k,v])=>k+' x'+v[0]+' max '+v[1]+'s')}"""),ensure_ascii=False,indent=0));b.close()
