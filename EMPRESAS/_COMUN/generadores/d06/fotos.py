"""Procedural site photos (Pillow): building under construction, interiors, slabs, deliveries, a sheet of paper on a
table. Deterministic per seed. Drive photos keep camera EXIF; WhatsApp photos are recompressed without EXIF."""
import io
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def _rng(seed):
    return random.Random(str(seed))


def _sky(d, w, h, r, rainy):
    for y in range(h):
        t = y / h
        if rainy:
            c = int(150 + 40 * t + r.uniform(-3, 3))
            d.line([(0, y), (w, y)], fill=(c - 6, c - 2, c + 4))
        else:
            d.line([(0, y), (w, y)], fill=(int(110 + 90 * t), int(160 + 70 * t), int(220 + 25 * t)))


def exterior(seed, w=1600, h=1200, floors_done=10, floors_total=18, rainy=False, crane=True, label=None):
    r = _rng(seed)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    horizon = int(h * r.uniform(0.62, 0.72))
    _sky(d, w, horizon, r, rainy)
    # background hills / buildings
    for k in range(r.randint(5, 9)):
        x0 = r.randint(-100, w)
        bw, bh = r.randint(80, 260), r.randint(60, 300)
        g = r.randint(150, 200) if not rainy else r.randint(130, 160)
        d.rectangle([x0, horizon - bh, x0 + bw, horizon], fill=(g, g - 5, g - 12))
    # ground
    d.rectangle([0, horizon, w, h], fill=(126, 98, 72) if not rainy else (98, 82, 66))
    for _ in range(400):
        x, y = r.randrange(w), r.randrange(horizon, h)
        c = r.randint(80, 150)
        d.point((x, y), fill=(c, int(c * 0.8), int(c * 0.6)))
    # building frame
    bx0 = int(w * r.uniform(0.18, 0.32))
    bw = int(w * r.uniform(0.38, 0.5))
    fh = max(18, int((horizon - 60) / (floors_total + 2)))
    cols = r.randint(5, 8)
    for f in range(floors_done):
        y1 = horizon - f * fh
        y0 = y1 - fh
        d.rectangle([bx0, y0, bx0 + bw, y0 + 6], fill=(178, 178, 172))  # slab
        for k in range(cols + 1):
            x = bx0 + k * bw // cols
            d.rectangle([x - 4, y0, x + 4, y1], fill=(165, 165, 160))
        infill = f < floors_done - 3
        for k in range(cols):
            x = bx0 + k * bw // cols
            if infill:
                col = (176, 92, 62) if r.random() < 0.85 else (210, 210, 205)
                d.rectangle([x + 5, y0 + 7, x + bw // cols - 5, y1 - 1], fill=col)
                if f < floors_done - 6 and r.random() < 0.6:
                    d.rectangle([x + bw // cols // 3, y0 + fh // 3, x + 2 * bw // cols // 3, y1 - fh // 4], fill=(60, 70, 80))
            else:
                d.rectangle([x + 5, y0 + 7, x + bw // cols - 5, y1 - 1], fill=(45, 45, 48))
    top = horizon - floors_done * fh
    # props on the top slab
    for k in range(r.randint(6, 14)):
        x = bx0 + r.randint(0, bw)
        d.line([(x, top), (x, top - r.randint(8, 30))], fill=(110, 80, 50), width=2)
    # scaffolding on one side
    sx = bx0 + bw + 6
    for y in range(top, horizon, 22):
        d.line([(sx, y), (sx + 40, y)], fill=(90, 90, 90), width=2)
    for x in (sx, sx + 40):
        d.line([(x, top), (x, horizon)], fill=(90, 90, 90), width=3)
    d.rectangle([sx - 2, top, sx + 42, horizon], outline=(30, 110, 60), width=1)
    if crane:
        cx = bx0 + int(bw * r.uniform(0.2, 0.8))
        ct = max(20, top - int(h * 0.18))
        for y in range(ct, horizon, 16):
            d.line([(cx - 8, y), (cx + 8, y + 16)], fill=(235, 180, 30), width=2)
            d.line([(cx + 8, y), (cx - 8, y + 16)], fill=(235, 180, 30), width=2)
        d.line([(cx - 8, ct), (cx - 8, horizon)], fill=(235, 180, 30), width=3)
        d.line([(cx + 8, ct), (cx + 8, horizon)], fill=(235, 180, 30), width=3)
        jib = int(w * r.uniform(0.3, 0.45))
        d.line([(cx - jib // 3, ct), (cx + jib, ct)], fill=(235, 180, 30), width=6)
        d.line([(cx + jib * 2 // 3, ct), (cx + jib * 2 // 3, ct + int(h * 0.22))], fill=(40, 40, 40), width=1)
        d.rectangle([cx - jib // 3, ct - 6, cx - jib // 3 + 40, ct + 14], fill=(120, 120, 120))
    # hoarding (tapume) with the company's name
    d.rectangle([0, horizon + 10, w, horizon + 70], fill=(40, 90, 55))
    try:
        f = ImageFont.truetype(FONT, 26)
        d.text((40, horizon + 25), "SERRA DO IPÊ CONSTRUTORA", fill=(230, 190, 60), font=f)
        if label:
            d.text((w // 2, horizon + 25), label, fill=(240, 240, 240), font=f)
    except OSError:
        pass
    if rainy:
        for _ in range(900):
            x, y = r.randrange(w), r.randrange(h)
            d.line([(x, y), (x - 4, y + 18)], fill=(200, 205, 215), width=1)
    return _finish(im, r)


def interior(seed, w=1600, h=1200, kind="alvenaria"):
    r = _rng(seed)
    im = Image.new("RGB", (w, h), (150, 150, 145))
    d = ImageDraw.Draw(im)
    fy = int(h * r.uniform(0.62, 0.75))
    # floor
    d.polygon([(0, fy), (w, fy), (w, h), (0, h)], fill=(128, 126, 120))
    if kind == "piso":
        n = r.randint(6, 10)
        for k in range(-n, 2 * n):
            x0 = w // 2 + (k - n // 2) * w // n
            d.line([(w // 2 + (x0 - w // 2) // 4, fy), (x0, h)], fill=(200, 196, 188), width=2)
        for k in range(6):
            y = fy + int((h - fy) * (k / 6) ** 1.6)
            d.line([(0, y), (w, y)], fill=(200, 196, 188), width=2)
        d.polygon([(0, fy), (w, fy), (w, h), (0, h)], outline=(210, 205, 196))
    # back wall
    if kind in ("alvenaria", "eletrica"):
        bh, bw = 24, 58
        for row, y in enumerate(range(0, fy, bh)):
            off = (row % 2) * bw // 2
            for x in range(-bw, w, bw):
                c = r.randint(150, 190)
                d.rectangle([x + off + 2, y + 2, x + off + bw - 2, y + bh - 2], fill=(c, int(c * 0.52), int(c * 0.38)))
        if kind == "eletrica":
            for k in range(r.randint(3, 6)):
                x = r.randint(80, w - 80)
                d.line([(x, 0), (x, fy - r.randint(80, 300))], fill=(240, 200, 40), width=7)
                d.rectangle([x - 14, fy - 330, x + 14, fy - 290], fill=(70, 120, 200))
    elif kind == "laje":
        d.rectangle([0, 0, w, fy], fill=(180, 200, 225))
        for x in range(0, w, 26):
            d.line([(x, fy), (w // 2 + (x - w // 2) * 3, h)], fill=(90, 60, 40), width=2)
        for y in range(fy, h, 22):
            d.line([(0, y), (w, y)], fill=(90, 60, 40), width=2)
    elif kind == "pintura":
        d.rectangle([0, 0, w, fy], fill=(232, 230, 222))
        d.rectangle([int(w * 0.6), 0, w, fy], fill=(205, 203, 196))
    elif kind == "drywall":
        for x in range(0, w, 120):
            d.rectangle([x, 0, x + 118, fy], fill=(215, 215, 210) if r.random() < 0.7 else (190, 190, 185))
            d.line([(x, 0), (x, fy)], fill=(160, 160, 160), width=3)
    # window opening and light
    if kind != "laje":
        wx = r.randint(100, w - 500)
        d.rectangle([wx, int(fy * 0.25), wx + 380, int(fy * 0.75)], fill=(225, 235, 245))
    # a few objects: bucket, sacks
    for _ in range(r.randint(1, 4)):
        x = r.randint(50, w - 150)
        y = r.randint(fy + 20, h - 120)
        d.rectangle([x, y, x + r.randint(60, 140), y + r.randint(40, 90)], fill=(r.randint(170, 230), r.randint(170, 230), r.randint(150, 200)))
    return _finish(im, r)


def paper(seed, lines, w=1200, h=1600, title=""):
    """A sheet of paper with handwriting on a wooden table (photo taken with a phone)."""
    r = _rng(seed)
    im = Image.new("RGB", (w, h), (120, 84, 52))
    d = ImageDraw.Draw(im)
    for y in range(0, h, 6):
        c = r.randint(110, 135)
        d.line([(0, y), (w, y + r.randint(-2, 2))], fill=(c, int(c * 0.7), int(c * 0.45)))
    sheet = Image.new("RGB", (int(w * 0.8), int(h * 0.82)), (244, 242, 232))
    sd = ImageDraw.Draw(sheet)
    for y in range(120, sheet.size[1], 46):
        sd.line([(30, y), (sheet.size[0] - 30, y)], fill=(170, 190, 215), width=1)
    try:
        ft = ImageFont.truetype(FONT, 34)
        fh = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansOblique.ttf", 34)
    except OSError:
        ft = fh = None
    if title:
        sd.text((40, 40), title, fill=(30, 30, 30), font=ft)
    y = 82
    for ln in lines:
        x = 40 + r.randint(-6, 6)
        for ch in ln:
            sd.text((x, y + r.randint(-2, 2)), ch, fill=(25, 40, 120), font=fh)
            x += (sd.textlength(ch, font=fh) if fh else 18) + r.uniform(-0.5, 1.2)
        y += 46
    sheet = sheet.rotate(r.uniform(-6, 6), expand=True, fillcolor=(120, 84, 52))
    im.paste(sheet, ((w - sheet.size[0]) // 2, (h - sheet.size[1]) // 2))
    return _finish(im, r)


def _finish(im, r):
    im = im.filter(ImageFilter.GaussianBlur(r.uniform(0.6, 1.1)))
    px = im.load()
    w, h = im.size
    for _ in range(w * h // 40):
        x, y = r.randrange(w), r.randrange(h)
        p = px[x, y]
        n = r.randint(-14, 14)
        px[x, y] = (max(0, min(255, p[0] + n)), max(0, min(255, p[1] + n)), max(0, min(255, p[2] + n)))
    # vignette-ish brightness
    return im


def jpeg_bytes(im, quality=82, exif_dt=None, model="SM-A546E", make="samsung"):
    buf = io.BytesIO()
    kw = {"quality": quality, "optimize": False}
    if exif_dt:
        ex = Image.Exif()
        ex[0x010F] = make
        ex[0x0110] = model
        ex[0x0132] = exif_dt.strftime("%Y:%m:%d %H:%M:%S")
        ex[0x0131] = "A546EXXU5CXK1"
        kw["exif"] = ex.tobytes()
    im.save(buf, "JPEG", **kw)
    return buf.getvalue()
