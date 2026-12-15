"""Real photos for the dashboard, plus clean fallbacks.

Put your photos in the SAME folder as app.py (GitHub folder upload is not needed).
Names (any of .jpg .jpeg .png .webp, upper or lower case):
    <species>_<breed>_<number>.jpg   e.g. cow_sahiwal_1.jpg, buffalo_nili-ravi_2.jpg, goat_beetal_1.jpg
    cover.jpg                        -> wide farm photo for the top banner
An animal gets (1) the photo uploaded for that animal, else (2) a photo of its breed,
else (3) any photo of its species, else a plain tile. The same animal always shows the same photo.
If a photo is missing, a neat plain tile is shown instead, so the app never breaks.
"""
import base64
import io
import os
import re
from functools import lru_cache

from PIL import Image, ImageDraw, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
EXTS = (".jpg", ".jpeg", ".png", ".webp")
DARK, GREEN, GOLD = "#1B4D32", "#2E7D4F", "#E3A72F"


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")


@lru_cache(maxsize=4)
def _index_for(mtime):
    out = []
    try:
        names = os.listdir(HERE)
    except OSError:
        return ()
    for f in sorted(names):
        base, ext = os.path.splitext(f)
        if ext.lower() in EXTS:
            out.append((base.lower(), os.path.join(HERE, f)))
    return tuple(out)


def _index():
    try:
        m = os.path.getmtime(HERE)
    except OSError:
        m = 0
    return _index_for(m)


def _locate(stem):
    for base, path in _index():
        if base == stem:
            return path
    return None


def _pool(species, breed=None):
    """Photos for this animal: same breed first, then any photo of the species."""
    sp = species.lower()
    idx = _index()
    if breed:
        b = _slug(breed)
        hit = [p for base, p in idx if base.startswith(f"{sp}_{b}_") or base == f"{sp}_{b}"]
        if hit:
            return hit
    return [p for base, p in idx if base.startswith(sp + "_") or base == sp or (base.startswith(sp) and base[len(sp):].isdigit())]


def _crop_ratio(im, ratio):
    w, h = im.size
    if w / h > ratio:                       # too wide: trim the sides
        nw = int(h * ratio); x = (w - nw) // 2
        return im.crop((x, 0, x + nw, h))
    nh = int(w / ratio); y = max(0, int((h - nh) * 0.4))   # too tall: keep the upper part
    return im.crop((0, y, w, y + nh))


@lru_cache(maxsize=32)
def _encode(path, mtime, max_w, quality, ratio):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if ratio:
        im = _crop_ratio(im, ratio)
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def _svg_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


HEX = "50,6 90,28 90,72 50,94 10,72 10,28"


@lru_cache(maxsize=16)
def placeholder(species):
    """Plain, professional tile (no cartoon) shown when no photo has been added."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{DARK}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient></defs>
<rect width="400" height="300" fill="url(#g)"/>
<g transform="translate(140,50) scale(1.2)" fill="none" stroke="{GOLD}" stroke-width="2" opacity=".55"><polygon points="{HEX}"/><polygon points="50,28 72,40 72,60 50,72 28,60 28,40"/></g>
<text x="200" y="232" text-anchor="middle" font-family="Georgia, serif" font-size="30" letter-spacing="6" fill="#fff">{species.upper()}</text>
<rect x="176" y="248" width="48" height="3" fill="{GOLD}"/></svg>'''
    return _svg_uri(svg)


def animal_uri(species, tag=None, breed=None, photo=None):
    """Own uploaded photo > photo of the same breed > any photo of the species > plain tile."""
    if photo:
        try:
            return upload_uri(bytes(photo))
        except Exception:
            pass
    paths = _pool(species, breed)
    if paths:
        path = paths[(sum(ord(c) for c in tag) if tag else 0) % len(paths)]
        try:
            return _encode(path, os.path.getmtime(path), 700, 82, 4 / 3)
        except Exception:
            pass
    return placeholder(species)


@lru_cache(maxsize=64)
def upload_uri(data):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    im = _crop_ratio(im, 4 / 3)
    if im.width > 700:
        im = im.resize((700, int(im.height * 700 / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, format="JPEG", quality=82, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def prepare_upload(data, max_w=800):
    """Shrink an uploaded photo before it is saved in the database (keeps it small)."""
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, format="JPEG", quality=85, optimize=True)
    return buf.getvalue()


def has_photo(species):
    return bool(_pool(species))


def cover_uri():
    path = _locate("cover")
    if path:
        try:
            return _encode(path, os.path.getmtime(path), 1500, 78, None)
        except Exception:
            pass
    return None


@lru_cache(maxsize=1)
def pattern_uri():
    """Faint hexagon pattern for the banner when there is no cover photo."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="120" height="104" viewBox="0 0 120 104">
<g fill="none" stroke="#ffffff" stroke-opacity=".08" stroke-width="2"><polygon points="30,2 60,19 60,53 30,70 0,53 0,19"/><polygon points="90,54 120,71 120,105 90,122 60,105 60,71"/></g></svg>'''
    return _svg_uri(svg)


@lru_cache(maxsize=1)
def mark_uri():
    """Small logo mark (hexagon block with a gold node) for the sidebar."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><polygon points="{HEX}" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linejoin="round"/>
<polygon points="50,30 70,41 70,59 50,70 30,59 30,41" fill="{GOLD}" opacity=".9"/></svg>'''
    return _svg_uri(svg)


@lru_cache(maxsize=1)
def favicon():
    """Browser-tab icon drawn with PIL (no emoji)."""
    s = 256
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(128, 12), (232, 70), (232, 186), (128, 244), (24, 186), (24, 70)]
    d.polygon(pts, fill=DARK)
    inner = [(128, 70), (184, 100), (184, 156), (128, 186), (72, 156), (72, 100)]
    d.polygon(inner, fill=GOLD)
    return im.resize((64, 64), Image.LANCZOS)
