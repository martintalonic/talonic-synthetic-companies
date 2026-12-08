"""CMR consignment notes (24 boxes, PL/DE/EN), drawn as paper and then scanned or photographed.

- Own trucks: the driver hands in an envelope when the rotation ends; the office scans the whole envelope (cover sheet
  filled in by hand + every CMR) into one PDF. Scanner names differ by clerk.
- Subcontracted trips: the carrier e-mails a photo of the CMR after unloading (see outlook.py) and posts the original
  with its invoice; billing scans each envelope the day it arrives (`cmr_orig_received`).
- Phone photos: when a client wants proof of delivery fast, the driver photographs the CMR (JPG, colour).
Everything typed on a CMR comes from the order; plates come from the truck that really drove (GPS), not the TMS entry.
Pages are drawn with Pillow directly (TTF fonts with Polish letters), noise from seeded Python random (no C rand)."""
import datetime as dt
import io
import math
import os
import random
from collections import defaultdict
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import base as B
from .base import dd, dtm, d_pl

FOLDER = "Escaneos - CMR POD"
DPI = 120
W, H = int(210 / 25.4 * DPI), int(297 / 25.4 * DPI)
_FONTS = {}


def F(name, px):
    k = (name, px)
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(B.font_file(name), px)
    return _FONTS[k]


def mm(v):
    return int(round(v / 25.4 * DPI))


PRINT = (30, 110, 60)       # green print of the carrier's copy
INK = (25, 40, 120)         # blue ballpoint
BLACK = (25, 25, 25)


# ------------------------------------------------------------------ primitives
def label(d, x, y, n, lines, w=None):
    d.text((mm(x) + 2, mm(y) + 1), f"{n}", font=F("Arial-Bold", 11), fill=PRINT)
    yy = mm(y) + 1
    for i, t in enumerate(lines):
        d.text((mm(x) + 16, yy), t, font=F("Arial", 8), fill=PRINT)
        yy += 9


def box(d, x0, y0, x1, y1, width=1):
    d.rectangle([mm(x0), mm(y0), mm(x1), mm(y1)], outline=PRINT, width=width)


def typed(d, x, y, text, size=13, font="Mono", fill=BLACK, lh=None):
    yy = mm(y)
    for t in str(text).split("\n"):
        d.text((mm(x), yy), t, font=F(font, size), fill=fill)
        yy += lh or int(size * 1.2)


def hand(img, x, y, text, rng, size=17, color=INK, angle=None):
    """Handwritten-looking text: per-character jitter on an RGBA layer, then a slight rotation."""
    if not text:
        return
    f = F("Hand", size)
    tw = int(f.getlength(text) * 1.15) + 20
    th = int(size * 1.9)
    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    cx = 6
    for ch in text:
        fs = F("Hand" if rng.random() < 0.8 else "HandB", max(9, size + rng.randint(-2, 2)))
        ld.text((cx, int(size * 0.35) + rng.randint(-2, 2)), ch, font=fs, fill=color + (rng.randint(190, 245),))
        cx += fs.getlength(ch) * rng.uniform(0.92, 1.06)
    layer = layer.rotate(angle if angle is not None else rng.uniform(-3.5, 3.5), resample=Image.BICUBIC, expand=True)
    img.paste(layer, (mm(x) - 4, mm(y) - int(size * 0.35)), layer)


def scribble(img, x, y, rng, w=38, h_=12, color=INK):
    layer = Image.new("RGBA", (mm(w), mm(h_)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    px = 4
    pts = []
    while px < mm(w) - 6:
        pts.append((px, rng.uniform(mm(h_) * 0.2, mm(h_) * 0.85)))
        px += rng.uniform(5, 15)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        steps = 6
        for s in range(steps):
            t0, t1 = s / steps, (s + 1) / steps
            ya = a[1] + (b[1] - a[1]) * t0 + math.sin(t0 * math.pi) * rng.uniform(-6, 6)
            yb = a[1] + (b[1] - a[1]) * t1 + math.sin(t1 * math.pi) * rng.uniform(-6, 6)
            d.line([(a[0] + (b[0] - a[0]) * t0, ya), (a[0] + (b[0] - a[0]) * t1, yb)], fill=color + (230,), width=2)
    d.line([(4, mm(h_) * 0.9), (px, mm(h_) * rng.uniform(0.78, 0.95))], fill=color + (200,), width=1)
    layer = layer.rotate(rng.uniform(-8, 8), resample=Image.BICUBIC, expand=True)
    img.paste(layer, (mm(x), mm(y)), layer)


def stamp(img, x, y, lines, rng, color=(60, 60, 170), w=60, h_=20, round_=False):
    layer = Image.new("RGBA", (mm(w) + 20, mm(h_) + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = rng.randint(150, 215)
    if round_:
        d.ellipse([10, 10, mm(w) + 10, mm(h_) + 10], outline=color + (a,), width=3)
    else:
        d.rectangle([10, 10, mm(w) + 10, mm(h_) + 10], outline=color + (a,), width=3)
    n = len(lines)
    yy = 10 + (mm(h_) - n * 15) // 2
    for i, t in enumerate(lines):
        f = F("Arial-Bold" if i == 0 else "Arial", 14 if i == 0 else 11)
        tw = f.getlength(t)
        sc = min(1.0, (mm(w) - 8) / max(tw, 1))
        if sc < 1:
            f = F("Arial-Bold" if i == 0 else "Arial", max(8, int((14 if i == 0 else 11) * sc)))
            tw = f.getlength(t)
        d.text((10 + (mm(w) - tw) / 2, yy), t, font=f, fill=color + (a,))
        yy += 15
    # patchy ink
    px = layer.load()
    for _ in range(int(layer.size[0] * layer.size[1] * 0.08)):
        i, j = rng.randrange(layer.size[0]), rng.randrange(layer.size[1])
        r_, g_, b_, al = px[i, j]
        if al:
            px[i, j] = (r_, g_, b_, int(al * rng.uniform(0.1, 0.6)))
    layer = layer.rotate(rng.uniform(-9, 9), resample=Image.BICUBIC, expand=True)
    img.paste(layer, (mm(x) - 10, mm(y) - 10), layer)


# ------------------------------------------------------------------ the CMR form
COPY = {3: ("3", "Egzemplarz dla przewoźnika", "Exemplar für den Frachtführer", "Copy for carrier")}


def draw_form(d):
    d.rectangle([mm(8), mm(8), mm(202), mm(286)], outline=PRINT, width=2)
    # row 1
    box(d, 8, 8, 105, 36)
    label(d, 8, 8, 1, ["Nadawca (nazwisko lub nazwa, adres, kraj)", "Absender (Name, Anschrift, Land)",
                       "Sender (name, address, country)"])
    d.text((mm(108), mm(10)), "MIĘDZYNARODOWY SAMOCHODOWY", font=F("Arial-Bold", 13), fill=PRINT)
    d.text((mm(108), mm(15)), "LIST PRZEWOZOWY", font=F("Arial-Bold", 13), fill=PRINT)
    d.text((mm(108), mm(20.5)), "INTERNATIONALER FRACHTBRIEF", font=F("Arial", 10), fill=PRINT)
    d.text((mm(108), mm(24.5)), "INTERNATIONAL CONSIGNMENT NOTE", font=F("Arial", 10), fill=PRINT)
    d.text((mm(176), mm(10)), "CMR", font=F("Arial-Bold", 34), fill=PRINT)
    d.text((mm(108), mm(30)), "Niniejszy przewóz podlega, niezależnie od wszelkich przeciwnych klauzul, postanowieniom "
                              "Konwencji o umowie", font=F("Arial", 7), fill=PRINT)
    d.text((mm(108), mm(32.5)), "międzynarodowego przewozu drogowego towarów (CMR) / Diese Beförderung unterliegt "
                                "trotz einer gegenteiligen", font=F("Arial", 7), fill=PRINT)
    # row 2-4
    box(d, 8, 36, 105, 58)
    label(d, 8, 36, 2, ["Odbiorca (nazwisko lub nazwa, adres, kraj)", "Empfänger (Name, Anschrift, Land)",
                        "Consignee (name, address, country)"])
    box(d, 105, 36, 202, 58)
    label(d, 105, 36, 16, ["Przewoźnik (nazwisko lub nazwa, adres, kraj)", "Frachtführer (Name, Anschrift, Land)",
                           "Carrier (name, address, country)"])
    box(d, 8, 58, 105, 74)
    label(d, 8, 58, 3, ["Miejsce przeznaczenia (miejscowość, kraj)", "Auslieferungsort des Gutes (Ort, Land)",
                        "Place of delivery of the goods (place, country)"])
    box(d, 105, 58, 202, 74)
    label(d, 105, 58, 17, ["Kolejni przewoźnicy (nazwisko lub nazwa, adres, kraj)", "Nachfolgende Frachtführer",
                           "Successive carriers"])
    box(d, 8, 74, 105, 92)
    label(d, 8, 74, 4, ["Miejsce i data załadowania (miejscowość, kraj, data)", "Ort und Tag der Übernahme des Gutes",
                        "Place and date of taking over the goods"])
    box(d, 105, 74, 202, 106)
    label(d, 105, 74, 18, ["Zastrzeżenia i uwagi przewoźnika", "Vorbehalte und Bemerkungen der Frachtführer",
                           "Carrier's reservations and observations"])
    box(d, 8, 92, 105, 106)
    label(d, 8, 92, 5, ["Załączone dokumenty", "Beigefügte Dokumente", "Documents attached"])
    # goods
    box(d, 8, 106, 202, 160)
    cols = [(8, 6, "Cechy i numery", "Kennzeichen u. Nummern", "Marks and Nos"),
            (38, 7, "Ilość sztuk", "Anzahl d. Packstücke", "Number of packages"),
            (62, 8, "Sposób opakowania", "Art der Verpackung", "Method of packing"),
            (92, 9, "Rodzaj towaru", "Bezeichnung des Gutes", "Nature of the goods"),
            (142, 10, "Nr statystyczny", "Statistiknummer", "Statistical number"),
            (162, 11, "Waga brutto w kg", "Bruttogewicht in kg", "Gross weight in kg"),
            (183, 12, "Objętość w m³", "Umfang in m³", "Volume in m³")]
    for i, (x, n, a, b_, c) in enumerate(cols):
        if i:
            d.line([mm(x), mm(106), mm(x), mm(160)], fill=PRINT, width=1)
        d.text((mm(x) + 2, mm(107)), str(n), font=F("Arial-Bold", 10), fill=PRINT)
        for j, t in enumerate((a, b_, c)):
            d.text((mm(x) + 2, mm(110) + j * 8), t, font=F("Arial", 7), fill=PRINT)
    box(d, 8, 160, 105, 190)
    label(d, 8, 160, 13, ["Instrukcje nadawcy", "Anweisungen des Absenders", "Sender's instructions"])
    box(d, 105, 160, 202, 172)
    label(d, 105, 160, 19, ["Postanowienia specjalne", "Besondere Vereinbarungen", "Special agreements"])
    box(d, 105, 172, 202, 204)
    label(d, 105, 172, 20, ["Do zapłacenia / Zu zahlen vom / To be paid by:"])
    for j, t in enumerate(["Przewoźne / Fracht / Carriage charges", "Bonifikaty / Ermäßigungen / Deductions",
                           "Saldo / Zwischensumme / Balance", "Dopłaty / Zuschläge / Supplem. charges",
                           "Koszty dodatkowe / Nebengebühren", "Razem / Gesamtsumme / Total"]):
        d.text((mm(107), mm(178) + j * 17), t, font=F("Arial", 7), fill=PRINT)
    for x in (160, 180):
        d.line([mm(x), mm(176), mm(x), mm(204)], fill=PRINT, width=1)
    d.text((mm(161), mm(173.5)), "Nadawca", font=F("Arial", 7), fill=PRINT)
    d.text((mm(181), mm(173.5)), "Odbiorca", font=F("Arial", 7), fill=PRINT)
    box(d, 8, 190, 105, 204)
    label(d, 8, 190, 14, ["Postanowienia odnośnie przewoźnego", "Frachtzahlungsanweisungen",
                          "Instructions as to payment for carriage"])
    d.text((mm(12), mm(199)), "Franco / Frei / Carriage paid   ☐      Niefranco / Unfrei / Carriage forward  ☐",
           font=F("DejaVu", 8), fill=PRINT)
    box(d, 8, 204, 105, 218)
    label(d, 8, 204, 21, ["Wystawiono w / Ausgefertigt in / Established in", "dnia / am / on"])
    box(d, 105, 204, 202, 218)
    label(d, 105, 204, 15, ["Zapłata / Rückerstattung / Cash on delivery"])
    for x0, x1, n, lines in ((8, 72, 22, ["Podpis i stempel nadawcy", "Unterschrift und Stempel des Absenders",
                                          "Signature and stamp of the sender"]),
                             (72, 137, 23, ["Podpis i stempel przewoźnika", "Unterschrift und Stempel des Frachtführers",
                                            "Signature and stamp of the carrier"]),
                             (137, 202, 24, ["Przesyłkę otrzymano / Gut empfangen / Goods received",
                                             "Miejscowość / Ort / Place ............ dnia / am / on ......"])):
        box(d, x0, 218, x1, 270)
        label(d, x0, 218, n, lines)
    d.text((mm(139), mm(257)), "Podpis i stempel odbiorcy / Unterschrift und Stempel", font=F("Arial", 7), fill=PRINT)
    d.text((mm(139), mm(260)), "des Empfängers / Signature and stamp of the consignee", font=F("Arial", 7), fill=PRINT)
    n, a, b_, c = COPY[3]
    d.text((mm(10), mm(272)), n, font=F("Arial-Bold", 28), fill=PRINT)
    d.text((mm(20), mm(273)), f"{a} / {b_} / {c}", font=F("Arial-Bold", 10), fill=PRINT)
    d.text((mm(20), mm(279)), "Wzór zgodny z IRU/CMR 1976 · druk: Drukarnia Akcydensowa Formularz s.c., Kalisz · "
                              "nr kat. 03/CMR/3", font=F("Arial", 7), fill=PRINT)


def wt_carrier_lines():
    return ["WISŁOTRANS LOGISTYKA Sp. z o.o.", "ul. Starołęcka 214, 61-361 Poznań", f"NIP {B.NIP_F}",
            "tel. +48 61 874 22 10"]


def sender_stamp(o):
    s = B.SITES[o["origin"]]
    cl = o["client"]
    name = s["name"].split(" – ")[0]
    return [name.upper()[:34], f"{s['street']}", f"{s['postal']} {s['city']}"]


def consignee_stamp(o, sid):
    s = B.SITES[sid]
    name = s["name"].split(" – ")[0]
    if s["country"] == "DE":
        last = "Wareneingang"
    elif s["country"] in ("NL", "BE"):
        last = "Ontvangen / Received"
    elif s["country"] == "FR":
        last = "Réception marchandises"
    elif s["country"] == "IT":
        last = "Ricevimento merci"
    elif s["country"] in ("CZ", "SK"):
        last = "Příjem zboží"
    else:
        last = "Przyjęcie towaru"
    return [name[:30], f"{s['postal']} {s['city']}", last]


GOODS_EN = {"meble skrzyniowe (paczki)": "Möbel / furniture (flat-pack)", "elementy meblowe / fronty": "Möbelteile / Fronten",
            "nabiał – produkty mleczne (2–6 °C)": "Nabiał / Milchprodukte", "części samochodowe w skrzyniach": "Autoteile / car parts",
            "towary AGD i elektronika": "AGD / Elektrogeräte", "sprzęt AGD": "AGD / Haushaltsgeräte",
            "napoje w butelkach PET": "Napoje / Getränke", "płytki ceramiczne": "Płytki / Fliesen / tiles",
            "meble tapicerowane": "Meble / upholstered furniture", "towar drobnicowy z kontenera": "Drobnica / general cargo",
            "opakowania kartonowe": "Kartony / Kartonagen", "meble kuchenne": "Meble kuchenne / kitchen furniture"}


def draw_cmr(o, seed, real_vehicle, real_trailer, driver_name, carrier_lines, unsigned=False):
    rng = random.Random(seed)
    img = Image.new("RGB", (W, H), (250, 251, 246))
    d = ImageDraw.Draw(img)
    draw_form(d)
    d.text((mm(150), mm(28)), f"Nr {o['cmr_no']}", font=F("Arial-Bold", 15), fill=(190, 30, 40))
    so, sd = B.SITES[o["origin"]], B.SITES[o["dest"]]
    load = dd(o["load_slot"][:10])
    printed = rng.random() < 0.7    # most shippers print the CMR from their ERP
    if printed:
        typed(d, 11, 18, f"{so['name'].split(' – ')[0]}\n{so['street']}\n{so['postal']} {so['city']}\n{B.CC_NAME.get(so['country'], so['country'])}", 12)
        typed(d, 11, 46, f"{sd['name']}\n{sd['street']}\n{sd['postal']} {sd['city']}\n{B.CC_NAME.get(sd['country'], sd['country'])}", 12)
        typed(d, 11, 67, f"{sd['city']} ({sd['country']})", 13)
        typed(d, 11, 84, f"{so['city']} ({so['country']})   {d_pl(load)}", 13)
    else:
        hand(img, 12, 19, so["name"].split(" – ")[0][:36], rng, 16)
        hand(img, 12, 25, f"{so['street']}, {so['postal']} {so['city']}", rng, 15)
        hand(img, 12, 46, sd["name"][:38], rng, 16)
        hand(img, 12, 52, f"{sd['street']}, {sd['postal']} {sd['city']} ({sd['country']})", rng, 15)
        hand(img, 14, 67, f"{sd['city']}, {sd['country']}", rng, 18)
        hand(img, 14, 84, f"{so['city']}  {load.strftime('%d.%m.%y')}", rng, 18)
    # 5 documents
    wz = f"WZ {rng.randint(1000, 9999)}/{load.month:02d}"
    typed(d, 11, 100, f"{wz}; Packing list; zlec. kl. {o['client_ref']}", 11)
    if rng.random() < 0.55:
        hand(img, 70, 102, f"ZL {o['id'][3:]}" if rng.random() < 0.5 else o["id"], rng, 14, color=(20, 20, 20))
    # goods
    pallets = int(o["pallets_cmr"]) if o["pallets_cmr"] else int(o["pallets"])
    weight = int(o["weight_cmr"]) if o["weight_cmr"] else int(o["weight_kg"])
    order_pallets = int(o["pallets"])
    goods = GOODS_EN.get(o["goods"], o["goods"])
    if printed:
        typed(d, 11, 136, "wg etykiet", 12)
        typed(d, 41, 136, f"{order_pallets}", 15)
        typed(d, 64, 136, o["packaging"][:22], 11)
        typed(d, 94, 136, goods[:30], 11)
        typed(d, 164, 136, f"{int(o['weight_kg'])}", 15)
        typed(d, 186, 136, f"{order_pallets * 1.8:.1f}".replace(".", ","), 12)
    else:
        hand(img, 42, 137, f"{order_pallets} pal.", rng, 19)
        hand(img, 64, 137, "EUR pal.", rng, 17)
        hand(img, 94, 137, goods[:26], rng, 16)
        hand(img, 164, 137, f"{int(o['weight_kg'])} kg", rng, 18)
    if pallets != order_pallets or weight != int(o["weight_kg"]):
        # the count at delivery differs: corrected by hand on the goods line
        d.line([mm(40), mm(139), mm(60), mm(139)], fill=INK, width=2)
        hand(img, 42, 146, f"{pallets} !", rng, 19)
        if weight != int(o["weight_kg"]):
            hand(img, 164, 146, f"{weight}", rng, 18)
    # 13 instructions
    if o["temp"]:
        typed(d, 11, 172, f"Temperatura / Temperatur: {o['temp']}\nZapis z rejestratora wymagany", 11)
    else:
        typed(d, 11, 172, "Nie piętrować / Nicht stapeln\nAwizacja telefoniczna 2 h przed", 11)
    if printed:
        typed(d, 11, 196, "X", 14)
    # 16 carrier and plates
    stamp(img, 108, 45, carrier_lines, rng, color=(50, 50, 160), w=64, h_=18)
    hand(img, 174, 49, real_vehicle, rng, 18)
    hand(img, 174, 54, real_trailer, rng, 16)
    # 18 carrier remarks
    if rng.random() < 0.18:
        hand(img, 108, 92, "Towar zafoliowany – nie sprawdzano zawartości", rng, 14)
    # 21
    hand(img, 20, 211, f"{so['city']}", rng, 17)
    hand(img, 62, 211, load.strftime("%d.%m.%Y" if rng.random() < 0.5 else "%d.%m.%y"), rng, 17)
    # 22 sender
    stamp(img, 12, 232, sender_stamp(o), rng, color=rng.choice([(40, 60, 170), (110, 40, 140), (40, 40, 40)]), w=56, h_=16)
    scribble(img, 18, 250, rng, 40, 12)
    # 23 driver
    scribble(img, 80, 238, rng, 40, 13)
    hand(img, 78, 258, driver_name, rng, 15)
    # 24 consignee
    unload = dtm(o["unload_arrive"]) if o["unload_arrive"] else None
    if not unsigned and unload:
        hand(img, 140, 230, B.SITES[o["dest"]]["city"], rng, 16)
        hand(img, 176, 230, unload.strftime("%d.%m.%y"), rng, 16)
        dep = dtm(o["unload_depart"])
        if rng.random() < 0.6:
            hand(img, 176, 236, dep.strftime("%H:%M"), rng, 15)
        stamp(img, 140, 238, consignee_stamp(o, o["dest"]), rng, color=rng.choice([(40, 60, 170), (150, 30, 50),
                                                                                       (110, 40, 140)]), w=56, h_=15)
        scribble(img, 150, 253, rng, 42, 11)
        if o["remarks_cmr"]:
            rem = o["remarks_cmr"]
            hand(img, 139, 222, rem[:34], rng, 15, color=(20, 20, 20), angle=rng.uniform(-6, 2))
            if len(rem) > 34:
                hand(img, 139, 227, rem[34:68], rng, 15, color=(20, 20, 20))
    return img


def cover_sheet(env, seed):
    """Driver's envelope cover: printed Wisłotrans form, filled in by hand."""
    rng = random.Random(seed)
    img = Image.new("RGB", (W, H), (252, 252, 250))
    d = ImageDraw.Draw(img)
    d.text((mm(15), mm(14)), "WISŁOTRANS LOGISTYKA Sp. z o.o.", font=F("Arial-Bold", 20), fill=BLACK)
    d.text((mm(15), mm(22)), "ROZLICZENIE DOKUMENTÓW KURSU – KOPERTA KIEROWCY", font=F("Arial-Bold", 17), fill=BLACK)
    d.text((mm(15), mm(29)), "Druk wewnętrzny DR-07/2024 · dokumenty oddać w biurze rozliczeń (pok. 12) po powrocie na bazę",
           font=F("Arial", 10), fill=BLACK)
    fields = [("Kierowca:", 40), ("Ciągnik nr rej.:", 50), ("Naczepa nr rej.:", 60), ("Data zdania dokumentów:", 70),
              ("Liczba dokumentów CMR:", 80)]
    for t, y in fields:
        d.text((mm(15), mm(y)), t, font=F("Arial", 13), fill=BLACK)
        d.line([mm(75), mm(y) + 18, mm(195), mm(y) + 18], fill=(120, 120, 120), width=1)
    hand(img, 78, 39, env["driver_name"], rng, 20)
    hand(img, 78, 49, env["plate"], rng, 20)
    hand(img, 78, 59, env["trailer"], rng, 20)
    hand(img, 78, 69, env["date"].strftime("%d.%m.%Y"), rng, 20)
    hand(img, 78, 79, str(len(env["rows"])), rng, 18)
    y0 = 95
    # column heads sit over the columns the driver fills in (x in mm, same as the handwriting below)
    for x, head in ((15, "Lp."), (24, "Nr zlecenia / kursu"), (70, "Nr CMR"), (98, "Miejsce rozładunku"),
                    (140, "Uwagi (postój, szkoda, braki)")):
        d.text((mm(x), mm(y0)), head, font=F("Arial-Bold", 10), fill=BLACK)
    for x in (22, 68, 96, 138):
        d.line([mm(x) - 6, mm(y0) - 4, mm(x) - 6, mm(y0 + 7 + 11 * 9) + 20], fill=(170, 170, 170), width=1)
    for i in range(12):
        y = y0 + 7 + i * 9
        d.line([mm(15), mm(y) + 20, mm(195), mm(y) + 20], fill=(150, 150, 150), width=1)
        d.text((mm(16), mm(y) + 4), f"{i + 1}.", font=F("Arial", 11), fill=BLACK)
    for i, (o, note) in enumerate(env["rows"][:12]):
        y = y0 + 7 + i * 9
        ref = o["kurs"] if rng.random() < 0.35 else o["id"]
        hand(img, 24, y + 1.5, ref, rng, 15)
        hand(img, 70, y + 1.5, o["cmr_no"], rng, 15)
        hand(img, 98, y + 1.5, B.SITES[o["dest"]]["city"], rng, 15)
        if note:
            hand(img, 140, y + 1.5, note[:30], rng, 14)
    d.text((mm(15), mm(214)), "Uwagi kierowcy:", font=F("Arial", 12), fill=BLACK)
    for k in range(4):
        d.line([mm(15), mm(221 + k * 8), mm(195), mm(221 + k * 8)], fill=(150, 150, 150), width=1)
    if env.get("remark"):
        hand(img, 17, 216, env["remark"], rng, 16)
    d.text((mm(15), mm(258)), "Podpis kierowcy:", font=F("Arial", 12), fill=BLACK)
    scribble(img, 50, 252, rng, 45, 14)
    d.text((mm(115), mm(258)), "Przyjął (biuro):", font=F("Arial", 12), fill=BLACK)
    hand(img, 150, 256, rng.choice(["E. Sz.", "A. Michalak", "M. Baran", "J. Król"]), rng, 15)
    hand(img, 150, 262, env["date"].strftime("%d.%m"), rng, 14)
    return img


# ------------------------------------------------------------------ capture effects
def _noise(size, rng, amount):
    w, h = size
    raw = rng.randbytes(w * h)
    n = Image.frombytes("L", size, raw)
    return n.point(lambda v: 255 - int(max(0, 128 - v) * amount))


def scan_page(img, seed):
    rng = random.Random(seed)
    g = img.convert("L")
    g = g.rotate(rng.uniform(-1.6, 1.6), resample=Image.BICUBIC, fillcolor=255)
    off = (rng.randint(-10, 10), rng.randint(-14, 10))
    canvas = Image.new("L", g.size, 255)
    canvas.paste(g, off)
    g = canvas.filter(ImageFilter.GaussianBlur(rng.uniform(0.35, 0.65)))
    g = Image.composite(g, _noise(g.size, rng, 0.35), Image.new("L", g.size, 228))
    tone = rng.randint(226, 246)
    g = g.point(lambda v, t=tone: int(v * (t / 255.0)) + (255 - t) // 6)
    d = ImageDraw.Draw(g)
    for _ in range(rng.randint(3, 10)):
        x, y = rng.randrange(g.size[0]), rng.randrange(g.size[1])
        r = rng.uniform(0.5, 2.0)
        d.ellipse([x - r, y - r, x + r, y + r], fill=rng.randint(60, 140))
    if rng.random() < 0.5:
        x0 = rng.choice([0, g.size[0] - 7])
        d.rectangle([x0, 0, x0 + 6, g.size[1]], fill=rng.randint(140, 200))
    if rng.random() < 0.25:   # folded paper: a soft crease
        y = rng.randint(int(g.size[1] * 0.3), int(g.size[1] * 0.7))
        d.line([0, y, g.size[0], y + rng.randint(-6, 6)], fill=rng.randint(190, 215), width=2)
    return g


def photo(img, seed):
    """Phone photo of a CMR on the truck's dashboard / a table: colour, perspective, shadow, vignette."""
    rng = random.Random(seed)
    bg_col = rng.choice([(92, 78, 64), (70, 72, 76), (120, 104, 84), (48, 52, 58)])
    BW, BH = int(W * 1.22), int(H * 1.16)
    bg = Image.new("RGB", (BW, BH), bg_col)
    bd = ImageDraw.Draw(bg)
    for _ in range(40):
        x, y = rng.randrange(BW), rng.randrange(BH)
        c = tuple(max(0, min(255, v + rng.randint(-14, 14))) for v in bg_col)
        bd.rectangle([x, y, x + rng.randint(30, 200), y + rng.randint(2, 6)], fill=c)
    page = img.rotate(rng.uniform(-6, 6), resample=Image.BICUBIC, expand=True, fillcolor=bg_col)
    bg.paste(page, ((BW - page.size[0]) // 2 + rng.randint(-30, 30), (BH - page.size[1]) // 2 + rng.randint(-30, 30)))
    # perspective
    dx = rng.uniform(0.02, 0.07) * BW
    coeffs = _persp([(0, 0), (BW, 0), (BW, BH), (0, BH)],
                    [(dx, rng.uniform(0, 30)), (BW - rng.uniform(0, 20), 0), (BW, BH), (rng.uniform(0, 25), BH - rng.uniform(0, 30))])
    bg = bg.transform((BW, BH), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
    # light gradient + vignette
    shade = Image.new("L", (BW, BH), 0)
    sd = ImageDraw.Draw(shade)
    for i in range(0, BH, 8):
        sd.rectangle([0, i, BW, i + 8], fill=int(40 * (i / BH) ** 1.5))
    dark = Image.new("RGB", (BW, BH), (0, 0, 0))
    bg = Image.composite(dark, bg, shade)
    warm = Image.new("RGB", (BW, BH), (255, 236, 200))
    bg = Image.blend(bg, warm, 0.06)
    bg = bg.filter(ImageFilter.GaussianBlur(0.7))
    return bg.resize((int(BW * 0.92), int(BH * 0.92)))


def _persp(pa, pb):
    """Perspective coefficients for Image.transform: solve the 8x8 system (plain Python)."""
    A, Bv = [], []
    for (x, y), (u, v) in zip(pa, pb):
        A.append([u, v, 1, 0, 0, 0, -x * u, -x * v])
        Bv.append(x)
        A.append([0, 0, 0, u, v, 1, -y * u, -y * v])
        Bv.append(y)
    n = 8
    M = [row[:] + [b] for row, b in zip(A, Bv)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def save_pdf(pages, path, when):
    B.D.ensure_dir(path)
    t = dt.datetime.combine(when, dt.time(9, 0)) if not isinstance(when, dt.datetime) else when
    pages[0].save(path, "PDF", resolution=DPI, save_all=True, append_images=pages[1:], quality=42,
                  creationDate=t.timetuple(), modDate=t.timetuple(), producer="Scanner", creator="Scanner", title="")


# ------------------------------------------------------------------ envelopes and files
def sub_when(ids):
    """Date the subcontractor's original CMR (posted with its invoice) arrives and is scanned."""
    return max(dd(B.ORD_BY[x]["cmr_orig_received"]) for x in ids)


def plan():
    """Envelopes (own trucks), single subcontractor scans and phone photos. Returns a list of jobs."""
    jobs = []
    env = defaultdict(list)
    subs = defaultdict(list)
    for o in B.ORD:
        if o["pod_type"] != "CMR" or o["status"] != "zrealizowane" or o["cmr_status"] == "missing":
            continue
        k = B.KUR_BY[o["kurs"]]
        if dd(o["pod_received"]) is None or dd(o["pod_received"]) > B.TODAY:
            continue
        if k["own"] == "true":
            # the driver hands in the CMRs in an envelope on the day the office receives them (pod_received),
            # so the date written on the envelope matches the ground truth for every order inside it
            env[(k["driver"], o["pod_received"])].append(o)
        else:   # one postal envelope: per trip (carriers invoicing per order) or per month
            per_order = B.SUP[k["subcontractor"]]["invoicing"] == "order"
            subs[(k["subcontractor"], k["id"] if per_order else "", o["cmr_orig_received"])].append(o["id"])
    envs = []
    for (drv, blk), lst in sorted(env.items()):
        lst.sort(key=lambda o: o["load_slot"])
        # an envelope is handed in when the driver returns: split long lists into returns of up to 6 CMRs
        for i in range(0, len(lst), 6):
            ids = [o["id"] for o in lst[i:i + 6]]
            envs.append((max(B.ORD_BY[x]["pod_received"] for x in ids), drv, blk, ids))
    # the billing office scans either each envelope on its own or the whole day's pile in one go
    by_day = defaultdict(list)
    for e in envs:
        by_day[e[0]].append(e)
    for day in sorted(by_day):
        lst = by_day[day]
        if len(lst) > 1 and B.R("batch", day).random() < 0.5:
            jobs.append(("batch", day, [(e[1], e[2], e[3]) for e in lst]))
        else:
            for e in lst:
                drv, blk, ids = e[1], e[2], e[3]
                v = B.VEH[B.KUR_BY[B.ORD_BY[ids[0]]["kurs"]]["vehicle"]]
                name, _ = job_name(("env",), B.R("env", drv, blk, ids[0]), dd(e[0]), drv=surname(drv), plate=v["plate"])
                jobs.append(("env", drv, blk, ids, name))
    seen = defaultdict(int)
    for j in jobs:   # unique names per month folder, decided here (not by the order the workers finish)
        if j[0] == "env":
            key = (max(B.ORD_BY[x]["pod_received"] for x in j[3])[:7], j[4])
            seen[key] += 1
    dup = {k for k, v in seen.items() if v > 1}
    jobs = [("env", j[1], j[2], j[3], j[4][:-4] + f" ({j[3][0][-4:]}).pdf")
            if j[0] == "env" and (max(B.ORD_BY[x]["pod_received"] for x in j[3])[:7], j[4]) in dup else j for j in jobs]
    for _key, ids in sorted(subs.items()):
        ids = sorted(ids)
        if sub_when(ids) <= B.TODAY:   # the carrier's envelope has arrived by post
            jobs.append(("sub", ids))
    for o in B.ORD:
        if o["photo_pod"] == "true" and o["cmr_status"] == "signed" and B.KUR_BY[o["kurs"]]["own"] == "true":
            jobs.append(("photo", o["id"]))
    return jobs


SCAN_NAMES = ["SKAN_{d:%Y%m%d}_{t:%H%M%S}.pdf", "Scan{d:%Y-%m-%d}_{t:%H%M%S}.pdf", "koperta {drv} {plate} {d:%d.%m}.pdf",
              "CMR {plate} {d:%d-%m-%Y}.pdf", "{d:%Y%m%d}{t:%H%M%S}_KM-C3550i.pdf"]


def surname(drv):
    """How the billing office names a driver's envelope: by surname, as written on it."""
    return B.DRV[drv]["name"].split()[-1]


def job_name(job, rng, when, drv=None, plate=None):
    t = dt.datetime.combine(when, dt.time(rng.randint(8, 15), rng.randint(0, 59), rng.randint(0, 59)))
    if job[0] == "env":
        fmt = SCAN_NAMES[rng.choices(range(5), weights=[4, 2, 3, 2, 3])[0]]
        return fmt.format(d=when, t=t, drv=drv, plate=plate.replace(" ", "")), t
    return None, t


def do_job(job):
    kind = job[0]
    if kind == "batch":
        _, day, envs = job
        pages, ids_all = [], []
        for drv, blk, ids in envs:
            pg, _, _ = env_pages(drv, blk, ids)
            pages += pg
            ids_all += ids
        when = dd(day)
        rng = B.R("batchname", day)
        t = dt.datetime.combine(when, dt.time(rng.randint(14, 17), rng.randint(0, 59), rng.randint(0, 59)))
        name = rng.choice([f"SKAN_{when:%Y%m%d}_{t:%H%M%S}.pdf", f"{when:%Y%m%d}{t:%H%M%S}_KM-C3550i.pdf",
                           f"koperty {when:%d.%m.%Y}.pdf", f"Scan{when:%Y-%m-%d}_{t:%H%M%S}.pdf"])
        path = B.out(FOLDER, "Koperty kierowców", f"{when:%Y-%m}", name)
        save_pdf(pages, path, t)
        return [(os.path.relpath(path, B.OUT), "batch", "|".join(ids_all), when.isoformat(), len(pages))]
    if kind == "env":
        _, drv, blk, ids, name = job
        pages, when, v = env_pages(drv, blk, ids)
        _, t = job_name(job, B.R("env", drv, blk, ids[0]), when, drv=surname(drv), plate=v["plate"])
        path = B.out(FOLDER, "Koperty kierowców", f"{when:%Y-%m}", name)
        save_pdf(pages, path, t)
        return [(os.path.relpath(path, B.OUT), "envelope", "|".join(ids), when.isoformat(), len(pages))]
    return do_job2(job)


def env_pages(drv, blk, ids):
    if True:
        ords = [B.ORD_BY[x] for x in ids]
        d = B.DRV[drv]
        k = B.KUR_BY[ords[0]["kurs"]]
        v = B.VEH[k["vehicle"]]
        trl = B.TRL[k["trailer"]]
        when = max(dd(o["pod_received"]) for o in ords)
        rng = B.R("env", drv, blk, ids[0])
        rows = []
        notes = {}
        for o in ords:
            note = ""
            for s in B.SUR_BY.get(o["id"], []):
                if s["kind"] == "postój" and int(s["excess_min"]) >= 100 and rng.random() < 0.7:
                    place = B.SITES[o["origin"]]["city"] if s["stop"] == "załadunek" else B.SITES[o["dest"]]["city"]
                    note = f"postój {s['stop'][:4]}. {place} {int(s['minutes_on_site']) // 60}h"
            if o["remarks_cmr"]:
                note = "uwagi w CMR!"
            rows.append((o, note))
        odo0 = rng.randint(200000, 700000)
        envd = dict(driver_name=d["name"], plate=v["plate"], trailer=trl["plate"], date=when, rows=rows,
                    odo0=odo0, odo1=odo0 + sum(int(o["km"]) for o in ords) + rng.randint(200, 1400),
                    remark=rng.choice(["", "", "", "brak uwag", "Naczepa – do sprawdzenia plandeka (lewa str.)",
                                       "Tachograf – wydruk w kopercie", "Zgłaszam postój – patrz CMR"]))
        pages = [scan_page(cover_sheet(envd, f"cov|{drv}|{blk}|{ids[0]}"), f"scov|{drv}|{ids[0]}")]
        for o in ords:
            kk = B.KUR_BY[o["kurs"]]
            vv = B.VEH[kk["vehicle"]]
            tt = B.TRL[kk["trailer"]]
            img = draw_cmr(o, f"cmr|{o['id']}", vv["plate"], tt["plate"], B.DRV[kk["driver"]]["name"],
                           wt_carrier_lines(), unsigned=o["cmr_status"] == "unsigned")
            pages.append(scan_page(img, f"scan|{o['id']}"))
            if rng.random() < 0.12:   # a delivery note (WZ) stapled behind the CMR
                pages.append(scan_page(wz_page(o), f"wz|{o['id']}"))
        return pages, when, v


def sub_cmr(o):
    """The CMR of a subcontracted trip, as the carrier's driver had it signed (the same paper is photographed for the
    e-mail and later scanned from the original)."""
    k = B.KUR_BY[o["kurs"]]
    s = B.SUP[k["subcontractor"]]
    lines = [s["name"].upper()[:32], f"{s['street']}", f"{s['postal']} {s['city']}", f"NIP {s['nip']}"]
    return draw_cmr(o, f"cmr|{o['id']}", k["sub_plate"], k["sub_trailer"], k["sub_driver"], lines,
                    unsigned=o["cmr_status"] == "unsigned")


def do_job2(job):
    kind = job[0]
    if kind == "sub":
        ids = job[1]
        pages = []
        for oid in ids:
            o = B.ORD_BY[oid]
            pages.append(scan_page(sub_cmr(o), f"scan|{o['id']}"))
        o = B.ORD_BY[ids[-1]]
        s = B.SUP[B.KUR_BY[o["kurs"]]["subcontractor"]]
        rng = B.R("subscan", ids[0])
        when = sub_when(ids)
        if len(ids) == 1:
            name = rng.choice([f"CMR {o['id'].replace('/', '-')}.pdf", f"{s['name'].split()[0]} CMR {o['cmr_no']}.pdf",
                               f"podwykonawca {o['kurs']} CMR.pdf"])
        elif s["invoicing"] == "order":   # one trip with several orders
            name = rng.choice([f"podwykonawca {o['kurs']} CMR.pdf",
                               f"{s['name'].split()[0]} CMR {o['kurs'].replace('KR', 'PZ')}.pdf"])
        else:
            name = rng.choice([f"{s['name'].split()[0]} CMR {o['delivered'][5:7]}-{o['delivered'][:4]}.pdf",
                               f"CMR podwykonawca {s['name'].split()[0]} {when:%d.%m.%Y}.pdf"])
        path = B.out(FOLDER, "Podwykonawcy", f"{when:%Y-%m}", name)
        save_pdf(pages, path, when)
        return [(os.path.relpath(path, B.OUT), "subcontractor", "|".join(ids), when.isoformat(), len(pages))]
    if kind == "photo":
        o = B.ORD_BY[job[1]]
        k = B.KUR_BY[o["kurs"]]
        vv, tt = B.VEH[k["vehicle"]], B.TRL[k["trailer"]]
        img = draw_cmr(o, f"cmr|{o['id']}", vv["plate"], tt["plate"], B.DRV[k["driver"]]["name"], wt_carrier_lines())
        ph = photo(img, f"photo|{o['id']}")
        t = dtm(o["unload_depart"]) + dt.timedelta(minutes=B.R("ph", o["id"]).randint(4, 40))
        rng = B.R("phn", o["id"])
        name = rng.choice([f"IMG_{t:%Y%m%d_%H%M%S}.jpg", f"WhatsApp Image {t:%Y-%m-%d} at {t:%H.%M.%S}.jpeg"])
        path = B.out(FOLDER, "Zdjęcia od kierowców", f"{t:%Y-%m}", name)
        B.D.ensure_dir(path)
        buf = io.BytesIO()
        ph.save(buf, "JPEG", quality=78)
        B.write(path, buf.getvalue())
        return [(os.path.relpath(path, B.OUT), "photo", o["id"], t.date().isoformat(), 1)]
    return []


def wz_page(o):
    """Shipper's delivery note (WZ), printed by its ERP, with the consignee's stamp."""
    rng = random.Random("wz" + o["id"])
    img = Image.new("RGB", (W, H), (253, 253, 253))
    d = ImageDraw.Draw(img)
    so, sd = B.SITES[o["origin"]], B.SITES[o["dest"]]
    load = dd(o["load_slot"][:10])
    d.text((mm(15), mm(15)), so["name"].split(" – ")[0], font=F("Arial-Bold", 18), fill=BLACK)
    d.text((mm(15), mm(22)), f"{so['street']}, {so['postal']} {so['city']}", font=F("Arial", 12), fill=BLACK)
    d.text((mm(15), mm(36)), f"WZ – WYDANIE ZEWNĘTRZNE nr WZ {rng.randint(1000, 9999)}/{load.month:02d}/{load.year}",
           font=F("Arial-Bold", 16), fill=BLACK)
    d.text((mm(15), mm(44)), f"Data wydania: {d_pl(load)}    Zamówienie: {o['client_ref']}", font=F("Arial", 12), fill=BLACK)
    d.text((mm(15), mm(52)), f"Odbiorca: {sd['name']}, {sd['street']}, {sd['postal']} {sd['city']}", font=F("Arial", 12), fill=BLACK)
    d.text((mm(15), mm(60)), "Przewoźnik: Wisłotrans Logistyka Sp. z o.o.", font=F("Arial", 12), fill=BLACK)
    y = 72
    d.text((mm(15), mm(y)), "Lp.  Indeks         Nazwa                                   Ilość   J.m.  Palet", font=F("Mono-Bold", 12), fill=BLACK)
    total = int(o["pallets"])
    k = 0
    rest = total
    while rest > 0 and k < 18:
        k += 1
        p = min(rest, rng.randint(1, 6))
        rest -= p
        d.text((mm(15), mm(y + 6 + k * 6)), f"{k:>3}  {rng.randint(100000, 999999):<13} {(o['goods'][:36]):<38} {p * rng.randint(8, 40):>5}   szt.  {p:>4}",
               font=F("Mono", 12), fill=BLACK)
    d.text((mm(15), mm(y + 14 + (k + 1) * 6)), f"Razem palet: {total}    Waga brutto: {o['weight_kg']} kg", font=F("Mono-Bold", 12), fill=BLACK)
    stamp(img, 120, 240, consignee_stamp(o, o["dest"]), rng, w=58, h_=16)
    scribble(img, 128, 258, rng, 40, 12)
    return img


def run():
    jobs = plan()
    if B.SAMPLE:
        sel = []
        env_jobs = [j for j in jobs if j[0] == "env"]
        # an envelope with the claim (pallet shortage) and one with an unsigned CMR, one plain
        t10 = B.TRAPS["T10"]["refs"].split("|")[0]
        t02 = B.TRAPS["T02"]["refs"].split("|")[0]
        for want in (t10, t02):
            sel += [j for j in env_jobs if want in j[3]][:1]
        sel += env_jobs[5:6]
        sel += [j for j in jobs if j[0] == "sub"][:1] + [j for j in jobs if j[0] == "photo"][:2]
        jobs = sel
    if B.SAMPLE or len(jobs) < 20:
        res = [do_job(j) for j in jobs]
    else:
        with Pool(4) as p:
            res = p.map(do_job, jobs, chunksize=8)
    rows = [r for lst in res for r in lst]
    rows.sort()
    if not B.SAMPLE:
        B.D.write_text(os.path.join(B.V, "cmr_documentos.csv"),
                       "﻿" + B.D.csv_text([["file", "kind", "orders", "date", "pages"]] + [list(r) for r in rows],
                                               sep=",", lineterm="\n"))
    return len(rows)
