"""The way to the settings: always in sight, also in and after the breathing; the language changes and comes back; the links go where they should."""
import functools, http.server, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / "design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 256
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
n = [0]
def ok(name, v): n[0] += not v; print("ok  " if v else "FAIL", name)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 393, "height": 851}, locale="ru-RU"); er = []
    pg.on("pageerror", lambda e: er.append(str(e)))
    pg.add_init_script("window.OPENED=[];window.Phone={open:u=>OPENED.push(u),version:()=>'9.9',awake(){},where(){}}")
    pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?h=20"); pg.wait_for_function("window.READY")
    J = pg.evaluate; seen = lambda q: J("q=>!document.querySelector(q).classList.contains('away')", q)
    ok("no cog on the title", not seen("#cog"))
    J("S.led=true;S.asked=true;enter()"); pg.wait_for_timeout(2600); ok("cog in the room", seen("#cog"))
    J("dock(false);walkOn=false;Object.assign(cam,goal)"); pg.wait_for_timeout(400)
    pts = J("""()=>{const D=[],E=[];for(let y=300;y<790;y+=14)for(let x=20;x<380;x+=14){if(document.elementFromPoint(x,y)!==cv)continue;const w=world(x,y),X=w[0]-here.x,Y=w[1]-here.y;let hit=null,near=0;
      for(const o of seenL){const im=IMG[o.act?o.n+'_0':o.n];if(!im)continue;const W2=im.width/im.height*o.h;if(inB(X,Y,o.x-W2*.3,o.y-o.h*.8,o.x+W2*.3,o.y-o.h*.1)&&(o.act||o.w))hit=o.n;if(inB(X,Y,o.x-W2*.6-60,o.y-o.h-60,o.x+W2*.6+60,o.y+60))near=1}
      if(hit)D.push([x,y]);else if(!near&&Y>FLOOR.room[0])E.push([x,y])}return[D,E]}""")
    m = max(pts[0], key=lambda q: q[1]); pg.mouse.click(*m); pg.wait_for_timeout(200); ok(f"a mouse at {m} does not bring the dock", not seen("#dock") and J("onThing"))
    e = pts[1][len(pts[1]) // 2]; pg.mouse.click(*e); pg.wait_for_timeout(200); ok(f"an empty place at {e} does", seen("#dock"))
    pg.mouse.click(*m); pg.wait_for_timeout(200); ok("a mouse sends the dock away", not seen("#dock"))
    J("SHEET.ground()"); pg.wait_for_timeout(500); ok("finish button, no dock", seen("#stop") and not seen("#dock") and seen("#cog"))
    pg.click("#stop"); pg.wait_for_timeout(500); ok("finish brings the dock back", J("!ground") and seen("#dock") and not seen("#stop"))
    J("startGround();nextGround();nextGround()"); pg.wait_for_timeout(300); pg.click("#stop"); J("startGround()"); pg.wait_for_timeout(4200)
    ok("an old exercise does not disturb the new one", J("ground.i===0&&!ground.only"))
    pg.click("#cog"); pg.wait_for_timeout(700); ok("cog leaves the exercise for the settings", J("!ground&&sheet.innerText.includes('Настройки')&&sheet.innerText.includes('9.9')"))
    for i in range(5): pg.click(f"#sheet [data-u='{i}']")
    ok("links", J("OPENED.length===5&&OPENED.every((u,i)=>u===LINKS[i][2])"))
    with pg.expect_navigation(): pg.click("#sheet [data-l='en']")
    pg.wait_for_function("window.READY"); pg.wait_for_timeout(800); ok("English, still in the settings", J("LANG==='en'&&sheet.classList.contains('on')&&sheet.innerText.includes('Settings')"))
    with pg.expect_navigation(): pg.click("#sheet [data-l='']")
    pg.wait_for_function("window.READY"); pg.wait_for_timeout(800); ok("back to the phone's language", J("LANG==='ru'&&sheet.classList.contains('on')"))
    J("close();house()"); pg.wait_for_function("!document.querySelector('#in')"); pg.wait_for_timeout(500); ok("cog on the whole house", seen("#cog"))
    print("FAILED" if n[0] or er else "all good", er); b.close()
