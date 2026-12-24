"""The stories day by day: a new chapter every day, nothing skipped after a week away, every picture there, the album opens."""
import functools, http.server, threading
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
    pg.goto(f"http://127.0.0.1:{srv.server_port}/prototype.html?lang=ru&shot"); pg.wait_for_function("window.READY")
    r = pg.evaluate("""(()=>{const bad=[],news=[];delete S.st;const total=STORY.reduce((n,q)=>n+q.ch.length,0);shiftH=0;
      for(let d=0;d<total+3;d++){newVisit();if(d<total){if(!storyNew)bad.push('no chapter on day '+d);else news.push(storyNew)}else if(storyNew)bad.push('after the end');const one=storyNew;newVisit();if(storyNew)bad.push('two chapters in a day '+d);
        for(const q of storyThings()){if(!IMG[q.n])bad.push('no picture '+q.n);if(!SND[q.s])bad.push('no sound '+q.s)}
        const ids=storyThings().map(q=>q.id);if(new Set(ids).size!==ids.length)bad.push('twice '+ids);
        const at=storyThings();for(const a of at)for(const c of at)if(a.id<c.id&&a.room===c.room&&Math.hypot(a.at[0]-c.at[0],a.at[1]-c.at[1])<70)bad.push('overlap '+a.id+' '+c.id);
        album();if(!sheet.querySelector('.photo img'))bad.push('album '+d);shiftH+=d%5===4?24*7:24;settleAll();prev+=16}
      return{bad:[...new Set(bad)],chapters:news.length,different:new Set(news).size,kept:storyThings().length,done:S.st.done.length}})()""")
    print("ok  " if not r["bad"] and not er and r["done"] == 6 else "FAIL", r, er); b.close()
