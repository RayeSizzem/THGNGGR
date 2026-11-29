"""Builds the gallery into _site/ from everything in images/.
Captions: captions.txt, one line per image:  filename | Title | Credit
Images without a line get their file name as the title."""
import html, json, pathlib, shutil
from PIL import Image

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "images", ROOT / "_site"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".jfif", ".gif", ".avif", ".bmp"}
SITE_TITLE = "THGNGGR"
TAGLINE = "A collected gallery of images, renders and references."

caps = {}
cf = ROOT / "captions.txt"
if cf.exists():
    for line in cf.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#") and "|" in line:
            parts = [p.strip() for p in line.split("|")]
            caps[parts[0]] = (parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else "")

shutil.rmtree(OUT, ignore_errors=True)
(OUT / "img").mkdir(parents=True)

files = sorted((p for p in SRC.iterdir() if p.suffix.lower() in EXTS),
               key=lambda p: p.stat().st_mtime, reverse=True)
# keep captions.txt order first, then the rest newest-first
order = {n: i for i, n in enumerate(caps)}
files.sort(key=lambda p: order.get(p.name, len(order)))

cards = []
for i, p in enumerate(files):
    im = Image.open(p).convert("RGB")
    full = im.copy(); full.thumbnail((2400, 2400))
    thumb = im.copy(); thumb.thumbnail((900, 900))
    stem = f"{i:03d}"
    full.save(OUT / "img" / f"{stem}.jpg", quality=88)
    thumb.save(OUT / "img" / f"{stem}_t.jpg", quality=82)
    title, credit = caps.get(p.name, (p.stem.replace("-", " ").replace("_", " "), ""))
    t, c = html.escape(title), html.escape(credit)
    cards.append(f'<figure class="card" data-full="img/{stem}.jpg"><img src="img/{stem}_t.jpg" '
                 f'width="{thumb.width}" height="{thumb.height}" alt="{t}" loading="lazy">'
                 f'<figcaption><b>{t}</b><span>{c}</span></figcaption></figure>')

tpl = (ROOT / "template.html").read_text(encoding="utf-8")
page = (tpl.replace("{{TITLE}}", html.escape(SITE_TITLE))
           .replace("{{TAGLINE}}", html.escape(TAGLINE))
           .replace("{{CARDS}}", "\n".join(cards)))
(OUT / "index.html").write_text(page, encoding="utf-8")
(OUT / ".nojekyll").write_text("")
print(f"Built {len(cards)} images -> {OUT}")
