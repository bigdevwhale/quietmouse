"""Plays the prototype's stories to the end (a minute lasts 1.5 s with ?fast) and checks what is left."""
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
    a, c, d, e = page("fast&h=18"), page("fast&h=18"), page("fast&h=22"), page("fast&h=20&shot")
    # work done through the real interface
    a.click("#in"); a.wait_for_timeout(300); a.click("[data-s=craft]"); a.click("[data-w=chair]"); a.click("[data-m='1']"); a.click("[data-a=go]")
    ok("work starts", a.evaluate("S.craft&&S.craft.id")=="chair")
    # interrupted: away for longer than the grace, then back
    c.evaluate("""S.craft={id:'dress',total:30,done:.4,paused:false};window.__h=true;Object.defineProperty(document,'hidden',{get:()=>window.__h});
      document.dispatchEvent(new Event('visibilitychange'));hiddenAt-=20000;window.__h=false;document.dispatchEvent(new Event('visibilitychange'))""")
    ok("interrupted work waits", c.evaluate("S.craft.paused&&Math.abs(S.craft.done-.4)<.05"))
    c.evaluate("""S.craft.paused=false;window.__h=true;document.dispatchEvent(new Event('visibilitychange'));hiddenAt-=5000;window.__h=false;document.dispatchEvent(new Event('visibilitychange'))""")
    ok("a short look away is forgiven", c.evaluate("!S.craft.paused"))
    d.click("#in"); d.wait_for_timeout(300); d.click("[data-s=sleep]"); d.click("[data-m='1']")
    e.evaluate("startGround();for(let i=0;i<5;i++)tapGround(400,900)")
    a.wait_for_timeout(2500)
    ok("work done and kept", a.evaluate("!S.craft&&S.shelf.chair.n===1&&!!JSON.parse(localStorage['quietmouse.v1']).shelf.chair"))
    ok("sleep: lights out, screen dark", d.evaluate("!wants(R_('room'),'fire')&&!wants(R_('room'),'lamp')&&+$('#veil').style.opacity>.9"))
    d.mouse.click(200, 400); ok("a touch brings the room back", d.evaluate("sleep===null"))
    ok("ground: five seen -> touch", e.evaluate("ground.i")==1)
    e.evaluate("for(let i=0;i<4;i++)tapGround(400,900)"); e.wait_for_timeout(1100); ok("ground: listening", e.evaluate("ground.i")==2)
    # walking about the house by touch
    n = page("h=12.5&shot"); cdp = n.context.new_cdp_session(n)
    def swipe(x0, y0, x1, y1, steps=6):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x0, "y": y0}]})
        for i in range(1, steps + 1):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x0 + (x1 - x0) * i / steps, "y": y0 + (y1 - y0) * i / steps}]})
            n.wait_for_timeout(16)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); n.wait_for_timeout(700)
    where = lambda: n.evaluate("whole?'house':here.id")
    swipe(330, 400, 60, 400); swipe(330, 400, 60, 400); ok("swipe left: kitchen", where() == "kitchen")
    swipe(200, 650, 200, 250); ok("swipe up: pantry", where() == "pantry")
    swipe(200, 250, 200, 650); swipe(200, 250, 200, 650); ok("swipe down twice: bedroom", where() == "bedroom")
    swipe(200, 250, 200, 650); ok("attic from the bedroom", where() == "attic")
    swipe(200, 250, 200, 650); ok("nothing above the attic", where() == "attic")
    n.evaluate("visit('room',1)"); n.wait_for_timeout(700); swipe(60, 400, 330, 400); swipe(60, 400, 330, 400); ok("swipe right: street", where() == "street")
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 60, "y": 200, "id": 0}, {"x": 330, "y": 650, "id": 1}]})
    for i in range(1, 9):
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 60 + i * 15, "y": 200 + i * 25, "id": 0}, {"x": 330 - i * 15, "y": 650 - i * 25, "id": 1}]}); n.wait_for_timeout(16)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); n.wait_for_timeout(900); ok("pinch: whole house", where() == "house")
    p0 = n.evaluate("(()=>{const r=R_('nursery');return[(r.x+500-cam.x)*cam.z+vw/2,(r.y+800-cam.y)*cam.z+vh/2]})()"); n.touchscreen.tap(*p0); n.wait_for_timeout(500); ok("tap a room: nursery", where() == "nursery")
    # a whole day: everyone has a picture and a place, nobody shares a spot
    bad = n.evaluate("""(()=>{const bad=[],ids=new Set();const rd=weekend;for(const wd of[1,6,7])for(const we of['clear','cloud','fog','rain','snow'])for(let h=0;h<24;h+=.25){S.weather=we;const d=new Date();
      shiftH=((wd-(d.getDay()||7))*24)+h-(d.getHours()+d.getMinutes()/60)+.01;
      const c=cast(),seen={};for(const k in c){if(!c[k])continue;const id=c[k].id.split(':')[0],at=we+' day'+wd+' '+h+' ';ids.add(id);if(!IMG[id+'_0'])bad.push(at+'no picture '+id);if(!(SPOT[c[k].room]||{})[id])bad.push(at+'no spot '+c[k].room+'/'+id);
        const s=SPOT[c[k].room]&&SPOT[c[k].room][id];if(s)for(const q in seen)if(seen[q][0]===c[k].room&&Math.hypot(seen[q][1][0]-s[0],seen[q][1][1]-s[1])<120)bad.push(at+k+' over '+q);seen[k]=[c[k].room,s||[0,0]]}}
      const at=(h,we,wd)=>{S.weather=we;const d=new Date();shiftH=((wd-(d.getDay()||7))*24)+h-(d.getHours()+d.getMinutes()/60)+.01;return cast()};
      if(at(12,'rain',2).kids.room==='street')bad.push('kids out in the rain');if(at(12,'clear',2).kids.room!=='street')bad.push('kids stay in on a clear noon');if(at(11.5,'clear',7).post)bad.push('post on Sunday');if(at(10,'clear',6).kids.id==='kids_lessons')bad.push('lessons on Saturday');
      shiftH=0;S.weather='auto';
      return[...new Set(bad)]})()""")
    sun = n.evaluate("""(()=>{const out={};const f=(m,d,lat,lon)=>{S.geo={lat,lon};shiftH=(new Date(2026,m,d,12)-new Date())/36e5;const z=now().getTimezoneOffset()/60,v=sun();return[v[0]+z,v[1]+z]};const r=[f(11,24,59.4,24.8),f(5,21,59.4,24.8),f(5,21,-33.9,151.2)];S.geo=null;shiftH=0;return r})()""")
    want = [(7.3, 13.37), (1.05, 19.7), (-3.0, 6.9)]
    ok("sunrise and sunset", all(abs(a - b) < .15 for s, w in zip(sun, want) for a, b in zip(s, w))); print([[round(x, 2) for x in s] for s in sun])
    ok("a whole day without gaps", not bad); print("\n".join(bad[:12]))
    f = page("h=20&shot"); fps = f.evaluate("new Promise(r=>{let n=0,t=performance.now();(function k(){n++;performance.now()-t>2000?r(n/2):requestAnimationFrame(k)})()})")
    f.evaluate("house()"); f.wait_for_timeout(800); print("fps room", fps, "house", f.evaluate("new Promise(r=>{let n=0,t=performance.now();(function k(){n++;performance.now()-t>2000?r(n/2):requestAnimationFrame(k)})()})")); print("errors", errs); b.close()
