"""TMS (KursPlan) CSV exports: zlecenia, kursy, dopłaty, pojazdy, naczepy, kierowcy, klienci.

KursPlan exports `;`-separated UTF-8 with BOM, Polish headers, decimal comma, dates dd.mm.rrrr hh:mm.
What the TMS knows: planned slots (awizacje), the trip's tractor as keyed by dispatch (tms_vehicle), prices as keyed
(freight_billed), surcharges that dispatch entered, ePOD status for domestic orders. It does not know GPS times,
CMR scans or invoices."""
import os

from . import base as B
from .base import D, dd, dtm, pl, d_pl, dt_pl

FOLDER = "TMS - KursPlan"


def _csv(name, rows):
    path = B.out(FOLDER, name)
    B.D.write_text(path, "﻿" + D.csv_text(rows, sep=";", lineterm="\r\n"))
    return path


def tms_client_name(code):
    c = B.CUS[code]
    if code == "K05":
        return "VDM VENLO (Van der Meulen)"
    if code == "K04":
        return "Detalix Automotive Sp. z o.o."  # not updated after the rename
    return c["legal_name"]


def run():
    n = 0
    # ---- zlecenia
    hdr = ["Nr zlecenia", "Data przyjęcia", "Kod klienta", "Klient", "Nr zlecenia klienta", "Miejsce załadunku",
           "Adres załadunku", "Kraj zał.", "Awizacja załadunku", "Miejsce rozładunku", "Adres rozładunku", "Kraj rozł.",
           "Awizacja rozładunku", "Dodatkowy punkt rozładunku", "Towar", "Palety", "Waga [kg]", "Opakowanie",
           "Temperatura", "Km (relacja)", "Fracht netto", "Waluta", "Dopłata paliwowa [%]", "Nr kursu", "Spedytor",
           "Status", "Typ POD", "Status ePOD", "Data ePOD", "Uwagi"]
    out = [hdr]
    for o in sorted(B.ORD, key=lambda o: (o["load_slot"], o["id"])):
        so, sd = B.SITES[o["origin"]], B.SITES[o["dest"]]
        s2 = B.SITES[o["second_drop"]] if o["second_drop"] else None
        epod = o["epod_status"]
        st = "zrealizowane" if o["status"] == "zrealizowane" else "w realizacji"
        out.append([
            o["id"], d_pl(dd(o["received"])), B.CUS[o["client"]]["tms_code"], tms_client_name(o["client"]),
            o["client_ref"], so["name"], f"{so['street']}, {so['postal']} {so['city']}", so["country"],
            dt_pl(dtm(o["load_slot"])), sd["name"], f"{sd['street']}, {sd['postal']} {sd['city']}", sd["country"],
            dt_pl(dtm(o["unload_slot"])), (f"{s2['name']}, {s2['street']}, {s2['postal']} {s2['city']}" if s2 else ""),
            o["goods"], o["pallets"], o["weight_kg"], o["packaging"], o["temp"], o["km"], pl(o["freight_billed"]),
            o["currency"], pl(o["fuel_pct_billed"], 1) if B.CUS[o["client"]]["kind"] == "contract" else "",
            o["kurs"], B.PEOPLE[o["dispatcher"]]["name"] if o["dispatcher"] == "wt06" else "Tomasz Wójcik",
            st, o["pod_type"], {"signed": "podpisany", "missing": "brak", "": ""}[epod] if o["pod_type"] == "ePOD" else "",
            d_pl(dd(o["pod_received"])) if o["pod_type"] == "ePOD" and epod == "signed" else "",
            "zlecenie od podwykonawcy" if False else ("2 punkty rozładunku" if o["drops"] == "2" else "")])
    _csv("zlecenia_2026-06_2026-11.csv", out)
    n += 1
    # ---- kursy
    hdr = ["Nr kursu", "Zlecenia", "Kod klienta", "Data wyjazdu (plan)", "Ciągnik", "Naczepa", "Kierowca",
           "Przewoźnik", "Nr rej. przewoźnika", "Nr rej. naczepy przewoźnika", "Kierowca przewoźnika",
           "Relacja", "Km ładowne (plan)", "Km dojazdu (plan)", "Awizacja załadunku", "Awizacja ostatniego rozładunku",
           "Status"]
    out = [hdr]
    for k in sorted(B.KUR, key=lambda k: (k["arrive_load"], k["id"])):
        ords = [B.ORD_BY[x] for x in k["orders"].split("|")]
        ln = B.LANES[k["lane"]]
        own = k["own"] == "true"
        veh = B.VEH.get(k["tms_vehicle"])
        trl = B.TRL.get(k["trailer"])
        drv = B.DRV.get(k["driver"])
        out.append([
            k["id"], ", ".join(o["id"] for o in ords), B.CUS[k["client"]]["tms_code"],
            dt_pl(dtm(k["depart"])) if own else d_pl(dd(ords[0]["load_slot"][:10])),
            veh["plate"] if veh else "", trl["plate"] if trl else "", drv["name"] if drv else "",
            "Wisłotrans" if own else B.SUP[k["subcontractor"]]["name"], "" if own else k["sub_plate"],
            "" if own else k["sub_trailer"], "" if own else k["sub_driver"],
            f"{ln['origin_city']} – {ln['dest_city']}" + (f" + {B.SITES[ords[-1]['dest']]['city']}" if len(ords) > 1 else ""),
            sum(int(o["km"]) for o in ords) if own else ln["km"], k["empty_km"] if own else "",
            dt_pl(dtm(ords[0]["load_slot"])), dt_pl(dtm(ords[-1]["unload_slot"])),
            "zakończony" if all(o["status"] == "zrealizowane" for o in ords) else "w trasie"])
    _csv("kursy_2026-06_2026-11.csv", out)
    n += 1
    # ---- dopłaty (only what dispatch entered)
    out = [["Nr zlecenia", "Nr kursu", "Rodzaj dopłaty", "Miejsce", "Ilość", "Jedn.", "Stawka", "Kwota netto", "Waluta",
            "Wprowadził", "Data wprowadzenia"]]
    for s in B.SUR:
        if s["charged"] != "true":
            continue
        o = B.ORD_BY[s["order"]]
        r = B.R("dopl", s["order"], s["stop"])
        who = "Kamil Lewandowski" if o["dispatcher"] == "wt06" else r.choice(["Tomasz Wójcik", "Aneta Grabowska",
                                                                               "Dariusz Pawlak"])
        when = dd(o["delivered"]) or dd(o["unload_slot"][:10])
        out.append([o["id"], o["kurs"], "postój ponad czas wolny" if s["kind"] == "postój" else "dodatkowy punkt rozładunku",
                    s["stop"], s["hours"] or "1", "h" if s["kind"] == "postój" else "szt.", pl(s["rate"]), pl(s["due"]),
                    s["currency"], who, d_pl(when + B.dt.timedelta(days=r.choice([0, 1, 1, 2])))])
    _csv("doplaty_2026-06_2026-11.csv", out)
    n += 1
    # ---- pojazdy, naczepy
    out = [["ID", "Nr rejestracyjny", "Rodzaj", "Marka", "Model", "Rok prod.", "VIN", "Norma emisji",
            "Naczepa (domyślna)", "Leasingodawca", "Przegląd techniczny ważny do", "OC ważne do", "Tachograf",
            "Karta paliwowa", "Agregat chłodniczy"]]
    for v in B.VEH.values():
        out.append([v["id"], v["plate"], v["kind"], v["make"], v["model"], v["year"], v["vin"], v["euro"],
                    B.TRL[v["pair_trailer"]]["plate"], v["lessor"], d_pl(dd(v["inspection_until"])),
                    d_pl(dd(v["oc_until"])), v["tachograph"], v["card"], "tak" if v["reefer"] == "true" else ""])
    _csv("pojazdy.csv", out)
    out = [["ID", "Nr rejestracyjny", "Rodzaj", "Marka", "Model", "Rok prod.", "VIN", "Miejsca paletowe",
            "Ładowność [kg]", "Przegląd techniczny ważny do"]]
    for t in B.TRL.values():
        out.append([t["id"], t["plate"], t["kind"], t["make"], t["model"], t["year"], t["vin"], t["pallets"],
                    t["payload_kg"], d_pl(dd(t["inspection_until"]))])
    _csv("naczepy.csv", out)
    # ---- kierowcy (personal data: phone, licence, medical)
    out = [["ID", "Imię i nazwisko", "Obywatelstwo", "Telefon", "Nr prawa jazdy", "Kategorie", "Nr karty kierowcy",
            "Karta ważna do", "Świadectwo kwalifikacji ważne do", "Badania lekarskie ważne do", "ADR",
            "Forma zatrudnienia", "Zatrudniony od", "Przypisany ciągnik"]]
    for d in B.DRV.values():
        v = B.VEH.get(d["vehicle"])
        out.append([d["id"], d["name"], d["nationality"], d["phone"], d["licence"], d["categories"], d["card_no"],
                    d_pl(dd(d["card_until"])), d_pl(dd(d["qualification_until"])), d_pl(dd(d["medical_until"])),
                    "tak" if d["adr"] == "true" else "nie", d["employment"], d_pl(dd(d["since"])),
                    v["plate"] if v else ""])
    _csv("kierowcy.csv", out)
    # ---- klienci (TMS master data)
    out = [["Kod", "Nazwa", "NIP / VAT UE", "Ulica", "Kod pocztowy", "Miasto", "Kraj", "Osoba kontaktowa", "E-mail",
            "Termin płatności [dni]", "Cennik"]]
    for c in B.CUS.values():
        out.append([c["tms_code"], tms_client_name(c["code"]), c["vat_id"], c["street"], c["postal"], c["city"],
                    c["country"], c["contact"], c["contact_email"], c["pay_days"],
                    "tak" if c["kind"] == "contract" else "spot"])
    _csv("klienci.csv", out)
    return n + 4
