"""Phone photos of paper (receipts, medical certificates): a rendered page or a drawn ticket, tilted in perspective on a
desk, with uneven light, grain and JPEG compression. Deterministic: every random draw comes from the seed (no C rand)."""
import datetime as dt
import os
import random
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .base import D

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
MONO = os.path.join(FONT_DIR, "DejaVuSansMono.ttf")
MONO_B = os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
HAND = "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf"
DESKS = [(118, 92, 70), (170, 150, 128), (92, 96, 104), (205, 200, 190), (60, 58, 62), (140, 110, 82)]


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(SANS, size)


def _noise(size, rr, amp):
    w, h = size
    data = bytes(max(0, min(255, 128 + int(rr.gauss(0, amp)))) for _ in range(w * h))
    return Image.frombytes("L", size, data)


def _perspective_coeffs(src, dst):
    """Solve the 8 perspective coefficients mapping dst corners to src corners (pure Python Gauss elimination)."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        B.append(v)
    n = 8
    M = [row[:] + [b] for row, b in zip(A, B)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                M[r] = [a - f * b for a, b in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def photographed(paper, seed, out, when=None, scale=1.0, quality=74):
    """paper: RGB image of the document. Puts it on a desk at an angle and saves a JPEG at out."""
    rr = random.Random(f"photo|{seed}")
    pw, ph = paper.size
    margin = int(max(pw, ph) * rr.uniform(0.08, 0.16))
    W, H = pw + 2 * margin, ph + 2 * margin
    desk = Image.new("RGB", (W, H), rr.choice(DESKS))
    dn = _noise((W // 4, H // 4), rr, 18).resize((W, H)).filter(ImageFilter.GaussianBlur(3))
    desk = Image.composite(desk, Image.new("RGB", (W, H), (20, 20, 20)), dn.point(lambda v: 200 + (v - 128) // 3))
    # perspective: jitter the four corners of the paper
    j = lambda: rr.uniform(-0.035, 0.035) * min(pw, ph)
    dst = [(margin + j(), margin + j()), (margin + pw + j(), margin + j()), (margin + pw + j(), margin + ph + j()),
           (margin + j(), margin + ph + j())]
    src = [(0, 0), (pw, 0), (pw, ph), (0, ph)]
    coeffs = _perspective_coeffs(src, dst)
    warped = paper.transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=(0, 0, 0))
    mask = Image.new("L", paper.size, 255).transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=0)
    shadow = mask.filter(ImageFilter.GaussianBlur(margin * 0.25)).point(lambda v: int(v * 0.55))
    off = int(margin * 0.12)
    desk.paste((15, 12, 10), (off, off), shadow)
    desk.paste(warped, (0, 0), mask)
    desk = desk.rotate(rr.uniform(-3.5, 3.5), resample=Image.BICUBIC, fillcolor=rr.choice(DESKS))
    # light: a soft gradient from one corner and a warm/cool cast
    grad = Image.linear_gradient("L").rotate(rr.choice([0, 90, 180, 270])).resize((W, H))
    k_light = rr.uniform(0.18, 0.34)
    light = grad.point(lambda v: int(255 - v * k_light))
    desk = Image.composite(desk, Image.new("RGB", (W, H), (0, 0, 0)), light)
    tint = rr.choice([(255, 244, 225), (250, 250, 255), (255, 250, 238)])
    desk = Image.blend(desk, Image.new("RGB", (W, H), tint), 0.07)
    g = _noise((W // 2, H // 2), rr, 10).resize((W, H))
    desk = Image.composite(desk, Image.merge("RGB", (g, g, g)), Image.new("L", (W, H), 232))
    desk = desk.filter(ImageFilter.GaussianBlur(rr.uniform(0.4, 0.9)))
    if scale != 1.0:
        desk = desk.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    D.ensure_dir(out)
    if out.lower().endswith(".pdf"):
        when = when or dt.datetime(2026, 12, 7)
        if isinstance(when, dt.date) and not isinstance(when, dt.datetime):
            when = dt.datetime(when.year, when.month, when.day, 9, 0)
        desk.convert("L").save(out, "PDF", resolution=110, quality=55, creationDate=when.timetuple(),
                               modDate=when.timetuple(), producer="CamScanner", creator="CamScanner", title="")
    else:
        desk.save(out, "JPEG", quality=quality, optimize=False, progressive=False, subsampling=2)
    return out


def pdf_page_image(pdf_path, dpi=100, page=1):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-png", pdf_path,
                        os.path.join(td, "p")], check=True)
        f = sorted(os.listdir(td))[0]
        return Image.open(os.path.join(td, f)).convert("RGB")


def photo_story(out, story, seed, when=None, dpi=100, pagesize=None, **kw):
    """Render a reportlab story (first page) and photograph it."""
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "x.pdf")
        if pagesize:
            kw["pagesize"] = pagesize
        D.build_pdf(p, story, note="", **kw)
        img = pdf_page_image(p, dpi)
    return photographed(img, seed, out, when=when)


# ------------------------------------------------------------------ thermal and hand-written receipts
def ticket(lines, seed, width=360, handwritten=False):
    """lines: list of (text, style) with style in 'c' (centred), 'b' (bold centred), 'l', 'r', 'lr' ((left, right)),
    'sep', 'big'. Returns an RGB image of the paper."""
    rr = random.Random(f"ticket|{seed}")
    f_n = font(HAND if handwritten else MONO, 17 if handwritten else 15)
    f_b = font(HAND if handwritten else MONO_B, 18 if handwritten else 16)
    f_big = font(HAND if handwritten else MONO_B, 24 if handwritten else 21)
    lh = 22 if handwritten else 19
    h = 40 + sum((30 if s == "big" else 12 if s == "sep" else lh) for _, s in lines) + 40
    paper_col = (252, 251, 246) if not handwritten else (250, 247, 236)
    im = Image.new("RGB", (width, h), paper_col)
    d = ImageDraw.Draw(im)
    ink = (38, 38, 52) if not handwritten else (28, 44, 120)
    y = 24
    for txt, s in lines:
        if s == "sep":
            d.line([(14, y + 5), (width - 14, y + 5)], fill=(120, 120, 120), width=1)
            y += 12
            continue
        f = f_big if s == "big" else f_b if s == "b" else f_n
        if s == "lr":
            a, b = txt
            d.text((14, y), D.safe(a), font=f, fill=ink)
            bw = d.textlength(D.safe(b), font=f)
            d.text((width - 14 - bw, y), D.safe(b), font=f, fill=ink)
        else:
            t = D.safe(txt)
            tw = d.textlength(t, font=f)
            x = (width - tw) / 2 if s in ("c", "b", "big") else (width - 14 - tw if s == "r" else 14)
            if handwritten:
                x += rr.uniform(-6, 6)
            d.text((x, y), t, font=f, fill=ink)
        y += 30 if s == "big" else lh
    if not handwritten:   # fading thermal print and a fold
        k_fade = rr.uniform(0.05, 0.25)
        fade = Image.linear_gradient("L").resize((width, h)).point(lambda v: 255 - int(v * k_fade))
        im = Image.composite(im, Image.new("RGB", (width, h), paper_col), fade)
        dd = ImageDraw.Draw(im)
        fy = int(h * rr.uniform(0.35, 0.65))
        dd.line([(0, fy), (width, fy + rr.randint(-6, 6))], fill=(222, 220, 212), width=2)
    return im
