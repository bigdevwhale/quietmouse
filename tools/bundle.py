"""Packs the prototype with its pictures and fonts into one file: design/quietmouse.html"""
import base64, json, re
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "design"
b64 = lambda f, t: f"data:{t};base64," + base64.b64encode(f.read_bytes()).decode()
s = (D / "prototype.html").read_text(encoding="utf-8")
css = "".join(b for b in re.findall(r"@font-face\s*{.*?}", (D / "fonts/fonts.css").read_text(encoding="utf-8"), re.S)
              if "Old Standard" in b and "400" in b and "normal" in b)
css = re.sub(r"url\(([^)]+)\)", lambda m: f"url({b64(D / 'fonts' / m[1], 'font/woff2')})", css)
s = s.replace('<link rel="stylesheet" href="fonts/fonts.css">', f"<style>{css}</style>")
skip = {"table", "frame", "candle", "paper"}
pics = {f.stem: b64(f, "image/webp") for f in sorted((D / "art").glob("*.webp")) if f.stem not in skip and not f.stem.startswith("d_")}
s = re.sub(r"(url\(|src=\")art/([a-z_0-9]+)\.webp", lambda m: m[1] + b64(D / "art" / f"{m[2]}.webp", "image/webp"), s)
s = s.replace('art/${k}_3.webp', '${DATA[k+"_3"]}')
s = s.replace('src="art/${i}.webp"', 'src="${DATA[i]}"')
pics |= {f"snd/{f.stem}": b64(f, "audio/ogg") for f in sorted((D / "snd").glob("*.ogg"))}
meta = (D / "art.js").read_text(encoding="utf-8")
s = s.replace('<script src="art.js"></script>', "<script>window.DATA=" + json.dumps(pics) + ";" + meta + "</script>")
s = s.replace('<script src="house.js"></script>', "<script>" + (D / "house.js").read_text(encoding="utf-8") + "</script>")
for n in ("snd.js", "life.js", "walk.js", "story.js", "en.js"):
    s = s.replace(f'<script src="{n}"></script>', "<script>" + (D / n).read_text(encoding="utf-8") + "</script>")
(D / "quietmouse.html").write_text(s, encoding="utf-8")
print(round(len(s) / 1e6, 1), "MB", len(pics), "pictures", "left:", re.findall(r'(?:src=|url\()"?(?:art|fonts)/[^)" ]+', s))
