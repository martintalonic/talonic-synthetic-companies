"""GPS (Lokator telematics) stops and daily mileage; fuel card transactions (PaliwoNet); toll report (EuroMyto + e-TOLL).

Lokator exports `;`-separated CSV in Windows-1250 (Polish Windows default), local Polish time, plate and the driver read
from the tachograph card; it knows nothing about orders or trips. Client plants and the depot are geofences (POI)."""
import datetime as dt
from collections import defaultdict
from decimal import Decimal

from . import base as B
from .base import D, dd, dtm, pl, d_pl, dec

GPS = "GPS - Lokator"
FUEL = "Combustible y peajes"
POI = {"MW-WRZ": "POI Meble Warta Września", "MW-SWA": "POI Meble Warta Swarzędz", "HK-HER": "POI Hausmann Herford",
       "ZK-KOL": "POI Złoty Kłos Koło", "DX-SWA": "POI Detalix Swarzędz", "DX-OST": "POI Detalix Ostrava",
       "VDM-VEN": "POI VDM Venlo", "ED-WRO": "POI Electra-Dom Wronki", "NJ-GRO": "POI Jantar Grodzisk",
       "CB-OPO": "POI Ceramika Opoczno", "BB-GDY": "POI BCT Gdynia", "KX-LUB": "POI Kartonex Luboń",
       "LA-LIS": "POI Lombarda Lissone", "WT-TPG": "BAZA Tarnowo Podgórne", "C-STR": "POI Panattoni Stryków",
       "C-BLO": "POI CD Błonie"}


def _w1250(path, rows):
    txt = D.csv_text(rows, sep=";", lineterm="\r\n")
    B.write(path, txt.encode("cp1250", errors="replace"))


def months():
    return ["2026-06"] if B.SAMPLE else ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]


def driver_of(k):
    return B.DRV[k["driver"]]["name"] if k and k["driver"] else ""


def run():
    n = 0
    kurs = B.KUR_BY
    by_vm = defaultdict(list)
    for s in B.STOPS:
        by_vm[s["start"][:7]].append(s)
    # ---- stops
    for m in months():
        rows = [["Pojazd", "Kierowca (karta)", "Początek postoju", "Koniec postoju", "Czas postoju [min]", "Strefa POI",
                 "Lokalizacja", "Kraj", "Szerokość", "Długość", "Zapłon"]]
        for s in sorted(by_vm[m], key=lambda s: (B.VEH[s["vehicle"]]["plate"], s["start"])):
            k = kurs.get(s["kurs"])
            v = B.VEH[s["vehicle"]]
            poi = POI.get(s["site"], "")
            loc = s["place"] if s["site"] else f"okolice {s['place']}"
            mins = int(s["minutes"])
            rows.append([v["plate"], driver_of(k), B.dt_pl(dtm(s["start"])), B.dt_pl(dtm(s["end"])), mins, poi, loc,
                         s["country"], pl(dec(s["lat"]), 5), pl(dec(s["lon"]), 5),
                         "wył." if mins > 20 else "wł."])
        _w1250(B.out(GPS, f"Lokator_postoje_{m}.csv"), rows)
        n += 1
    # ---- daily mileage per vehicle (driving between consecutive stops at the average speed)
    per_v = defaultdict(list)
    for s in B.STOPS:
        per_v[s["vehicle"]].append(s)
    daily = defaultdict(lambda: defaultdict(float))
    hours = defaultdict(float)
    for vid, lst in per_v.items():
        lst.sort(key=lambda s: s["start"])
        for a, b_ in zip(lst, lst[1:]):
            t0, t1 = dtm(a["end"]), dtm(b_["start"])
            gap = (t1 - t0).total_seconds() / 3600
            if gap <= 0 or gap > 14:
                continue
            km = gap * 68.0
            cc = a["country"] if a["country"] == b_["country"] else b_["country"]
            daily[(vid, t0.date())][cc] += km
            hours[(vid, t0.date())] += gap
    for m in months():
        rows = [["Data", "Pojazd", "Przebieg [km]", "Km PL", "Km DE", "Km NL", "Km BE", "Km FR", "Km IT", "Km CZ",
                 "Km SK", "Km AT", "Czas jazdy [h]"]]
        for (vid, day), cc in sorted(daily.items(), key=lambda kv_: (kv_[0][1], B.VEH[kv_[0][0]]["plate"])):
            if day.isoformat()[:7] != m:
                continue
            tot = sum(cc.values())
            rows.append([d_pl(day), B.VEH[vid]["plate"], pl(tot, 1)] +
                        [pl(cc.get(c, 0), 1) for c in ("PL", "DE", "NL", "BE", "FR", "IT", "CZ", "SK", "AT")] +
                        [pl(hours[(vid, day)], 2)])
        _w1250(B.out(GPS, f"Lokator_przebiegi_dzienne_{m}.csv"), rows)
        n += 1
    # ---- fuel card transactions (PaliwoNet portal export, UTF-8)
    inv_no = {}
    for p in B.PUR:
        if p["supplier"] == "D01":
            inv_no[p["note"]] = p["number"]
    for m in months():
        rows = [["Data", "Godzina", "Nr karty", "Nr rejestracyjny", "Licznik [km]", "Stacja", "Kraj", "Produkt",
                 "Ilość", "Jedn.", "Cena jedn. netto", "Waluta", "Wartość netto", "Stawka VAT [%]", "VAT",
                 "Wartość brutto", "Nr faktury zbiorczej", "Nr transakcji"]]
        for f in B.FUEL:
            if f["ts"][:7] != m:
                continue
            t = dtm(f["ts"])
            me = (dt.date(t.year + (t.month == 12), t.month % 12 + 1, 1) - dt.timedelta(days=1)).day
            half = "01-15" if t.day <= 15 else f"16-{me:02d}"
            key = f"zestawienie transakcji {half}.{t.month:02d}.{t.year}"
            v = B.VEH[f["vehicle"]]
            rows.append([d_pl(t.date()), t.strftime("%H:%M"), f["card"], v["plate"], f["odometer"], f["station"],
                         f["country"], "Olej napędowy" if f["product"] == "ON" else "AdBlue", pl(dec(f["litres"])), "l",
                         pl(dec(f["unit_net"]), 3), f["currency"], pl(dec(f["net"])), f["vat_rate"], pl(dec(f["vat"])),
                         pl(dec(f["gross"])), inv_no.get(key, ""), f["id"]])
        B.write(B.out(FUEL, "Karty paliwowe PaliwoNet", f"PaliwoNet_transakcje_{m}.csv"),
                ("﻿" + D.csv_text(rows, sep=";")).encode("utf-8"))
        n += 1
    # ---- toll report (EuroMyto: foreign systems; e-TOLL statement for Poland)
    for m in months():
        rows = [["Data przejazdu", "Nr rejestracyjny", "Kraj", "System poboru", "Km płatne", "Kwota netto", "Waluta"]]
        agg = defaultdict(lambda: [Decimal("0"), Decimal("0")])
        for t in B.TOLLS:
            if t["date"][:7] != m:
                continue
            a = agg[(t["date"], t["vehicle"], t["country"], t["system"], t["currency"])]
            a[0] += dec(t["km"])
            a[1] += dec(t["amount"])
        for (d_, vid, cc, system, cur), (km, amt) in sorted(agg.items(), key=lambda kv_: (kv_[0][0], B.VEH[kv_[0][1]]["plate"], kv_[0][2])):
            rows.append([d_pl(dd(d_)), B.VEH[vid]["plate"], cc, system, pl(km, 1), pl(amt), cur])
        B.write(B.out(FUEL, "Oplaty drogowe", f"Raport_oplat_drogowych_{m}.csv"),
                ("﻿" + D.csv_text(rows, sep=";")).encode("utf-8"))
        n += 1
    return n
