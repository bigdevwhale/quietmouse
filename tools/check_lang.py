"""The English house: no Russian letter is left in any line, sheet or name."""
import functools, http.server, re, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / "design"
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer.request_queue_size = 256
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(D)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
lines = set()
for f in ("prototype.html", "house.js", "life.js", "walk.js", "story.js"):
    for l in (D / f).read_text(encoding="utf-8").split("\n"):
        l = re.sub(r"(^|\s)//.*|/\*.*?\*/", "", l)
        lines |= {m for m in re.findall(r"'([^'`<>{}$]*[А-Яа-яё][^'`<>{}$]*)'", l)}
skip = {"идёт ", "Русский", "кого-то ищет."} | {l for l in lines if re.match(r"(в|на) [а-яё]+$", l)}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 393, "height": 851}); er = []
    pg.on("pageerror", lambda e: er.append(str(e)))
    pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=en&shot&h=12&st=5.3"); pg.wait_for_function("window.READY")
    r = pg.evaluate("""L=>{const cyr=/[а-яё]/i,bad=[];for(const s of L){let q=Tr(s);if(cyr.test(q))q=Tr(s+'.');if(cyr.test(q))bad.push(s)}
      const see=n=>{const t=sheet.innerText+[...sheet.querySelectorAll('[placeholder]')].map(i=>i.placeholder);if(cyr.test(t.replace('Русский','')))bad.push(n+': '+t)};
      S.geo=null;SHEET.weather();see('weather');SHEET.settings();see('settings');SHEET.place();see('place');SHEET.craft();see('craft');SHEET.sleep();see('sleep');for(let i=0;i<6;i++){album(i);see('album')}
      S.craft={id:'dress',total:30,done:0,paused:true};SHEET.craft();see('craft on');S.craft=null;S.geo={lat:1,lon:1,name:''};SHEET.weather();see('weather 2');close();
      for(const k in SAY)for(let i=0;i<6;i++){const s=Tr('Гостиная. '+lineFor({id:k,room:'room'}));if(cyr.test(s))bad.push(s)}
      for(const R in TO){const s=Tr('идёт '+TO[R]+'.');if(cyr.test(s))bad.push(s)}
      for(const q of TRACE){const s=Tr('Пока тебя не было,')+' '+Tr(q.news+'.');if(cyr.test(s))bad.push(s)}
      if(cyr.test(document.querySelector('#dock').innerText+document.querySelector('#stop').innerText+document.title))bad.push('dock');return[...new Set(bad)]}""", sorted(l.removeprefix('. ') for l in lines - skip))
    print("ok  " if not r and not er else "FAIL", len(lines), "lines", "\n".join(r).encode("ascii", "backslashreplace").decode() if 0 else r, er); b.close()
