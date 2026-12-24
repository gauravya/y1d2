#!/usr/bin/env python3
"""Hang a new drawing at the start of the wall and put it live.

  drawing                      newest image in ~/Downloads, medium size
  drawing photo.jpg            that file
  drawing photo.jpg l          size s, m or l
  drawing photo.jpg l some-name   name it some-name instead of by date
  drawing photo.jpg 2026-12-21    the day it was drawn, if not today
  drawing --no-push ...        change the files but don't commit or push
"""
import re, subprocess, sys, tempfile
from datetime import date
from pathlib import Path
from PIL import Image, ImageChops

SITE = Path(__file__).resolve().parent
IMAGES = SITE / "images"
EXTS = {".png", ".jpg", ".jpeg", ".heic", ".webp"}

args = sys.argv[1:]
push = "--no-push" not in args
args = [a for a in args if a != "--no-push"]
size = next((a for a in args if a in ("s", "m", "l")), "m")
paths = [a for a in args if Path(a).expanduser().is_file()]
dates = [a for a in args if re.fullmatch(r"\d{4}-\d\d-\d\d", a)]
day = date.fromisoformat(dates[0]).isoformat() if dates else date.today().isoformat()
names = [a for a in args if a not in ("s", "m", "l") and a not in paths + dates]

if paths:
    src = Path(paths[0]).expanduser()
else:
    found = [p for p in (Path.home() / "Downloads").iterdir() if p.suffix.lower() in EXTS]
    if not found:
        sys.exit("No image in ~/Downloads.")
    src = max(found, key=lambda p: p.stat().st_mtime)
print(f"Using {src}")

# Name it as given, or by date: 2026-12-19, then 2026-12-19-2 and so on.
base = names[0] if names else day
name, n = base, 2
while (IMAGES / f"{name}.png").exists():
    name = f"{base}-{n}"
    n += 1

# sips reads iPhone HEIC as well as JPG and PNG.
with tempfile.TemporaryDirectory() as tmp:
    png = Path(tmp) / "in.png"
    subprocess.run(["sips", "-s", "format", "png", str(src), "--out", str(png)],
                   check=True, capture_output=True)
    img = Image.open(png).convert("RGB")

# Trim the empty paper around the drawing, keeping a small margin.
diff = ImageChops.difference(img, Image.new("RGB", img.size, "white"))
box = diff.convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()
if box:
    pad = round(max(img.size) * 0.02)
    img = img.crop((max(box[0] - pad, 0), max(box[1] - pad, 0),
                    min(box[2] + pad, img.width), min(box[3] + pad, img.height)))

# Full size is what opens on a tap: 3000px is plenty and keeps phones happy.
img.thumbnail((3000, 3000), Image.LANCZOS)
img.save(IMAGES / f"{name}.png", optimize=True)
small = img.resize((round(img.width * 360 / img.height), 360), Image.LANCZOS)
small.save(IMAGES / "small" / f"{name}.webp", quality=85)

line = (f'<a href="/images/{name}.png" data-date="{day}"><img class="{size}" '
        f'src="/images/small/{name}.webp" width="{small.width}" height="360"></a>')
index = SITE / "index.html"
html, count = re.subn(r'(<div class="things">\n)', rf"\g<1>{line}\n", index.read_text(), count=1)
if not count:
    sys.exit('Could not find <div class="things"> in index.html.')
index.write_text(html)
print(f"Hung {name} ({size}).")

if push:
    git = ["git", "-C", str(SITE)]
    subprocess.run(git + ["add", "index.html", f"images/{name}.png", f"images/small/{name}.webp"], check=True)
    subprocess.run(git + ["-c", "user.email=aryangauravyadav@gmail.com",
                          "commit", "-qm", f"Add drawing {name}"], check=True)
    subprocess.run(git + ["push", "-q", "origin", "main"], check=True)
    print("Pushed. Live on y1d2.com in about a minute.")
