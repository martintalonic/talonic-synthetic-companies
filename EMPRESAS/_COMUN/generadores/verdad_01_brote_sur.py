#!/usr/bin/env python3
"""Ground truth for 01 Brote Sur Comunicación S.R.L. (see _CONTROL/ficha.md).

Writes CSV/JSON tables to 01 .../_CONTROL/verdad. Deterministic (fixed seed), standard library only.
Usage: python3 _COMUN/generadores/verdad_01_brote_sur.py [EMPRESAS_ROOT]
"""
import json
import os
import random
import sys
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import (D, TD, HOL_AR, AR_FIRST_F, AR_FIRST_M, AR_LAST, money, rnd, months, add_months, month_end,
                   is_bd, next_bd, nth_bd, next_weekday, cuit, write_csv, write_json, default_root)

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default_root(__file__)
OUT = os.path.join(ROOT, "01 Brote Sur Comunicacion - Argentina", "_CONTROL", "verdad")
rng = random.Random(1001)
H = HOL_AR
START, END = D(2025, 1, 1), D(2026, 11, 30)
MONTHS = months(2025, 1, 2026, 11)
IVA = Decimal("0.21")
ZERO = Decimal("0")
MES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
       "noviembre", "diciembre"]
COMPANY = {
    "legal_name": "Brote Sur Comunicación S.R.L.", "cuit": "30-71584236-6", "iva": "Responsable Inscripto",
    "address": "Gorriti 4870, 2° piso, C1414 Ciudad Autónoma de Buenos Aires", "founded": 2016,
    "partners": ["Valeria Ponce (50%)", "Tomás Ledesma (50%)"], "email_domain": "brotesur.com.ar",
    "mercado_pago_cvu": "0000003100071584236015", "bank": "Cuenta corriente en un banco (extractos no entregados)",
    "punto_de_venta": {"A_B": 3, "E": 4}, "data_period": ["2025-01-01", "2026-11-30"],
}

# ---------------------------------------------------------------- macro series (fictional)
CPI_RATE = {(2024, 7): 4.0, (2024, 8): 4.2, (2024, 9): 3.5, (2024, 10): 2.7, (2024, 11): 2.4, (2024, 12): 2.7}
for (y, m), r in zip(months(2025, 1, 2026, 11), [2.2, 2.4, 3.4, 2.8, 1.8, 1.7, 1.9, 2.0, 2.1, 2.3, 2.4, 2.6,
                                                 2.2, 2.0, 2.1, 1.9, 1.8, 1.7, 1.7, 1.6, 1.6, 1.5, 1.5]):
    CPI_RATE[(y, m)] = r
CPI = {(2024, 6): Decimal("100")}
for ym in months(2024, 7, 2026, 11):
    prev = add_months(*ym, -1)
    CPI[ym] = (CPI[prev] * (1 + Decimal(str(CPI_RATE[ym])) / 100)).quantize(Decimal("0.0001"))

USD_AVG = dict(zip(months(2024, 12, 2026, 12), [1030, 1048, 1062, 1075, 1150, 1160, 1185, 1245, 1320, 1380, 1430,
                                                 1445, 1460, 1475, 1490, 1505, 1520, 1535, 1550, 1565, 1580, 1595,
                                                 1610, 1625, 1640]))
EURUSD = dict(zip(months(2024, 12, 2026, 12), [1.04, 1.04, 1.04, 1.08, 1.12, 1.13, 1.15, 1.17, 1.16, 1.17, 1.16,
                                               1.16, 1.17, 1.17, 1.16, 1.15, 1.16, 1.16, 1.17, 1.18, 1.17, 1.17,
                                               1.16, 1.16, 1.16]))


def _interp(series, d):
    a = D(d.year, d.month, 15)
    if d < a:
        y0, m0 = add_months(d.year, d.month, -1)
        a, y1, m1 = D(y0, m0, 15), d.year, d.month
    else:
        y0, m0 = d.year, d.month
        y1, m1 = add_months(d.year, d.month, 1)
    b = D(y1, m1, 15)
    t = (d - a).days / (b - a).days
    return series[(y0, m0)] + (series[(y1, m1)] - series[(y0, m0)]) * t


def fx(d, cur):
    usd = Decimal(str(_interp(USD_AVG, d))).quantize(Decimal("0.01"))
    if cur == "USD":
        return usd
    return (usd * Decimal(str(_interp(EURUSD, d)))).quantize(Decimal("0.01"))


# ---------------------------------------------------------------- people (from the org chart)
ORG = json.load(open(os.path.join(ROOT, "_COMUN", "organigramas.json"), encoding="utf-8"))["companies"]["01"]
PEOPLE = {p[0]: {"id": p[0], "name": p[1], "title": p[2]} for p in ORG["people"]}
EMAIL = {pid: (p["name"].split()[0].lower().translate(str.maketrans("áéíóúñ", "aeioun")) + "@brotesur.com.ar")
         for pid, p in PEOPLE.items()}
EMAIL["bs03"] = "administracion@brotesur.com.ar"

# ---------------------------------------------------------------- customers
# code, legal name, name in ARCA, trade name (Colppy), nickname 2025 sheet, nickname 2026 sheet, kind, letter,
# VAT status, city, email domain, contact, contact role, account owner, payer name in Mercado Pago,
# mean days to pay, sd, channel, withholdings, client since, until, CUIT prefix
CL = [
    ("R1", "Lácteos del Plata S.A.", "LACTEOS DEL PLATA SOCIEDAD ANONIMA", "Lácteos del Plata", "Lácteos", "LACTEOS DP",
     "retainer", "A", "RI", "Córdoba", "lacteosdelplata.com.ar", "Gabriela Funes", "Gerente de Marketing", "bs06",
     "LACTEOS DEL PLATA S A", 60, 3, "mp_transfer", ["ganancias", "iibb", "iva"], D(2019, 3, 1), None, "30"),
    ("R2", "Bodega Cuesta Alta S.A.", "BODEGA CUESTA ALTA S A", "Bodega Cuesta Alta", "Cuesta Alta", "Bodega CA",
     "retainer", "A", "RI", "Luján de Cuyo, Mendoza", "cuestaalta.com.ar", "Ramiro Lucero", "Brand Manager", "bs06",
     "BODEGA CUESTA ALTA SA", 30, 5, "mp_transfer", ["iibb"], D(2025, 2, 20), None, "30"),
    ("R3", "Grupo Ribera Desarrollos S.A.", "GRUPO RIBERA DESARROLLOS SOCIEDAD ANONIMA", "Grupo Ribera", "Ribera",
     "Ribera Desarrollos", "retainer", "A", "RI", "Tigre, Buenos Aires", "gruporibera.com.ar", "Lorena Báez",
     "Jefa de Comunicación", "bs07", "GRUPO RIBERA DESARROLLOS", 35, 6, "mp_transfer", ["ganancias", "iibb"],
     D(2021, 8, 1), None, "30"),
    ("R4", "Ferretería Industrial Ombú S.A.", "FERRETERIA INDUSTRIAL OMBU S A", "Ferretería Ombú", "Ombú", "Ombu",
     "retainer", "A", "RI", "Avellaneda, Buenos Aires", "ferreteriaombu.com.ar", "Héctor Gaitán", "Gerente Comercial",
     "bs07", "FERRETERIA IND OMBU SA", 25, 5, "mp_transfer", [], D(2022, 5, 1), D(2026, 7, 31), "30"),
    ("R5", "Tienda Maleva S.R.L.", "TIENDA MALEVA S R L", "Tienda Maleva", "Maleva", "Maleva SRL", "retainer", "A",
     "RI", "CABA", "maleva.com.ar", "Martina Quiroga", "Socia gerente", "bs07", "TIENDA MALEVA SRL", 20, 4,
     "mp_transfer", [], D(2023, 2, 1), None, "30"),
    ("R6", "Clínica Sonrisa Norte S.R.L.", "CLINICA SONRISA NORTE S.R.L.", "Clínica Sonrisa Norte", "Sonrisa",
     "Sonrisa Norte", "retainer", "A", "RI", "Vicente López, Buenos Aires", "sonrisanorte.com.ar", "Andrés Villar",
     "Director", "bs06", "CLINICA SONRISA NORTE SRL", 10, 3, "mp_transfer", [], D(2023, 9, 1), None, "30"),
    ("R7", "Cervecería Lupular S.R.L.", "CERVECERIA LUPULAR SRL", "Cervecería Lupular", "Lupular",
     "Cervecería Lupular", "retainer", "A", "RI", "San Carlos de Bariloche", "lupular.com.ar", "Nahuel Echeverry",
     "Socio", "bs06", "CERVECERIA LUPULAR", 20, 5, "mp_transfer", [], D(2025, 9, 1), None, "30"),
    ("R8", "Fundación Puentes Verdes", "FUNDACION PUENTES VERDES", "Fundación Puentes Verdes", "Puentes Verdes",
     "Fundación PV", "retainer", "B", "EX", "CABA", "puentesverdes.org.ar", "Inés Saravia",
     "Coordinadora de Comunicación", "bs07", "FUNDACION PUENTES VERDES", 30, 6, "mp_transfer", [], D(2024, 3, 1),
     None, "30"),
    ("X1", "Northfield Outdoor Co.", "NORTHFIELD OUTDOOR CO.", "Northfield Outdoor", "Northfield", "Northfield (USA)",
     "export", "E", "EXT", "Denver, CO, USA", "northfieldoutdoor.com", "Megan Holloway", "Creative Director", "bs05",
     None, 45, 3, "wire", [], D(2025, 5, 20), None, None),
    ("X2", "Mar Abierto Estudio S.L.", "MAR ABIERTO ESTUDIO S.L.", "Mar Abierto Estudio", "Mar Abierto",
     "Mar Abierto (ES)", "export", "E", "EXT", "Valencia, España", "marabiertoestudio.es", "Pau Benlloch", "Socio",
     "bs05", None, 30, 4, "wire", [], D(2025, 9, 25), None, None),
    ("P1", "Laboratorios Andina Farma S.A.", "LABORATORIOS ANDINA FARMA SOCIEDAD ANONIMA", "Andina Farma",
     "Andina Farma", "Lab. Andina", "project", "A", "RI", "Munro, Buenos Aires", "andinafarma.com.ar",
     "Silvina Roldán", "Jefa de Producto", "bs05", "LABORATORIOS ANDINA FARMA SA", 45, 5, "mp_transfer",
     ["ganancias", "iibb"], D(2025, 3, 10), None, "30"),
    ("P2", "Hotel Boutique Alameda S.A.", "HOTEL BOUTIQUE ALAMEDA S A", "Hotel Alameda", "Hotel Alameda", "Alameda",
     "project", "A", "RI", "Salta", "hotelalameda.com.ar", "Pilar Cornejo", "Gerente General", "bs05",
     "HOTEL BOUTIQUE ALAMEDA SA", 25, 6, "mp_transfer", [], D(2025, 4, 2), None, "30"),
    ("P3", "Cooperativa Agrícola La Unión Ltda.", "COOPERATIVA AGRICOLA LA UNION LIMITADA", "Coop. La Unión",
     "Coop La Unión", "Cooperativa La Union", "project", "A", "RI", "Pergamino, Buenos Aires", "coopnlaunion.com.ar",
     "Ernesto Bianchi", "Gerente Administrativo", "bs06", "COOP AGRICOLA LA UNION LTDA", 30, 8, "mp_transfer", [],
     D(2025, 6, 10), None, "30"),
    ("P4", "Estudio Ferrari & Asociados S.C.", "ESTUDIO FERRARI Y ASOCIADOS SOCIEDAD CIVIL", "Estudio Ferrari",
     "-", "Ferrari Abogados", "project", "A", "RI", "CABA", "estudioferrari.com.ar", "Laura Ferrari", "Socia",
     "bs05", "ESTUDIO FERRARI Y ASOC", 20, 5, "mp_transfer", [], D(2026, 4, 6), None, "30"),
    ("P5", "Turismo Glaciar S.R.L.", "TURISMO GLACIAR S R L", "Turismo Glaciar", "Glaciar", "Turismo Glaciar",
     "project", "A", "RI", "El Calafate, Santa Cruz", "turismoglaciar.com.ar", "Facundo Ibáñez", "Socio gerente",
     "bs07", "TURISMO GLACIAR SRL", 30, 6, "mp_transfer", [], D(2025, 4, 28), None, "30"),
    ("P6", "Café Tostadero Alfaro S.A.S.", "CAFE TOSTADERO ALFARO S.A.S.", "Café Alfaro", "Café Alfaro", "Alfaro",
     "project", "A", "RI", "CABA", "cafealfaro.com.ar", "Joaquín Alfaro", "Fundador", "bs06", "CAFE TOSTADERO ALFARO",
     15, 4, "mp_link", [], D(2025, 8, 18), None, "30"),
    ("P7", "Gimnasios Pulso S.A.", "GIMNASIOS PULSO S A", "Gimnasios Pulso", "Pulso", "Pulso Gym", "project", "A",
     "RI", "Rosario, Santa Fe", "gimnasiospulso.com.ar", "Carolina Sanz", "Responsable de Marketing", "bs07",
     "GIMNASIOS PULSO SA", 20, 5, "mp_transfer", [], D(2025, 10, 20), None, "30"),
    ("P8", "Editorial Cometa S.R.L.", "EDITORIAL COMETA S.R.L.", "Editorial Cometa", "Cometa", "-", "project", "A",
     "RI", "CABA", "editorialcometa.com.ar", "Marcela Ortúzar", "Directora Editorial", "bs06",
     "EDITORIAL COMETA SRL", 30, 7, "mp_transfer", [], D(2025, 10, 27), None, "30"),
    ("P9", "Kunan Tech S.A.S.", "KUNAN TECH S.A.S.", "Kunan Tech", "-", "Kunan", "project", "A", "RI", "Córdoba",
     "kunan.tech", "Bruno Salvatierra", "CFO", "bs05", "KUNAN TECH SAS", 20, 4, "mp_transfer", [], D(2026, 6, 1),
     None, "30"),
    ("P10", "Asociación Civil Colegio Bilingüe Los Aromos", "ASOCIACION CIVIL COLEGIO BILINGUE LOS AROMOS",
     "Colegio Los Aromos", "-", "Colegio Aromos", "project", "B", "EX", "Pilar, Buenos Aires", "losaromos.edu.ar",
     "Mónica Duarte", "Directora de Admisiones", "bs07", "ASOC CIVIL COLEGIO BILINGUE LOS AROMOS", 30, 6,
     "mp_transfer", [], D(2026, 2, 9), None, "30"),
    ("P11", "Martín Echeverría", "ECHEVERRIA MARTIN", "Martín Echeverría", "-", "Echeverría", "project", "B", "MT",
     "CABA", "gmail.com", "Martín Echeverría", "Coach deportivo", "bs07", "Martín Echeverría", 5, 2, "mp_link", [],
     D(2026, 5, 4), None, "20"),
    ("P12", "Distribuidora Norte Grande S.A.", "DISTRIBUIDORA NORTE GRANDE S A", "Distribuidora Norte Grande",
     "Norte Grande", "Dist. Norte Grande", "project", "A", "RI", "San Miguel de Tucumán",
     "nortegrande.com.ar", "Sergio Albarracín", "Gerente de Trade Marketing", "bs05", "DISTRIBUIDORA NORTE GRANDE SA",
     35, 5, "mp_transfer", ["iibb"], D(2025, 9, 1), None, "30"),
]
CLIENTS = {}
for i, c in enumerate(CL, 1):
    (code, legal, arca, trade, n25, n26, kind, letter, iva, city, dom, contact, role, owner, payer, pdays, psd,
     channel, wh, since, until, pref) = c
    CLIENTS[code] = dict(
        code=code, colppy_code=f"CLI-{i:03d}", legal_name=legal, arca_name=arca, trade_name=trade,
        nickname_cobranzas_2025=None if n25 == "-" else n25, nickname_cobranzas_2026=None if n26 == "-" else n26,
        kind=kind, invoice_letter=letter, vat_status=iva, city=city, email_domain=dom, contact_name=contact,
        contact_role=role, contact_email=(contact.split()[0].lower().translate(str.maketrans("áéíóúñ", "aeioun"))
                                          + "@" + dom) if dom != "gmail.com" else "martin.echeverria.coach@gmail.com",
        account_owner=owner, account_owner_name=PEOPLE[owner]["name"], mp_payer_name=payer, pay_days=pdays,
        pay_sd=psd, pay_channel=channel, withholds=wh, client_since=since, client_until=until,
        cuit=cuit(pref, rng) if pref else None,
        foreign_tax_id={"X1": "EIN 84-3176502", "X2": "NIF B98765432"}.get(code),
        currency={"X1": "USD", "X2": "EUR"}.get(code, "ARS"))
CLIENTS["P12"]["dispute"] = "Late delivery of POP material (Nov 2025): 30% credit note on the final invoice"

# Withholdings applied by the clients that are withholding agents.
# - Ganancias: RG 830, régimen 94 (locaciones de obra y/o servicios), 2% on the payments of the month net of VAT, minus the
#   monthly amount not subject to withholding (MNS, $ 67.170), which each agent deducts once per calendar month.
# - Ingresos Brutos: all of them withhold as AGIP (CABA) agents; the rate is Brote Sur's rate in AGIP's padrón, the same
#   for every agent.
# - IVA: RG 2854, 80% of the VAT on services.
WH_RATE = {"ganancias": ("net", Decimal("0.02")), "iibb": ("net", Decimal("0.015")), "iva": ("vat", Decimal("0.80"))}
WH_RATE_CLIENT = {}
GAN_MNS = Decimal("67170.00")
# Months in which the agent had already used the MNS paying 2024 invoices (opening balances, d01/fin.py OPEN_AR_DEF).
GAN_MNS_USED = {("R1", "2025-01"), ("R1", "2025-02"), ("R3", "2025-01")}
# Each agent numbers its certificates with its own series (its system's format); the gap between two certificates to
# Brote Sur reflects the certificates the agent issued to its other suppliers in between.
#   (agent, tax): (prefix, digits, first number, gap range)
CERT_SERIES = {
    ("R1", "ganancias"): ("20", 8, 4812, (180, 420)), ("R1", "iibb"): ("30", 8, 12655, (190, 450)),
    ("R1", "iva"): ("40", 8, 1933, (60, 170)),
    ("R3", "ganancias"): ("0001-", 8, 4521, (35, 110)), ("R3", "iibb"): ("0002-", 8, 3318, (30, 95)),
    ("R2", "iibb"): ("IB-", 6, 231, (8, 30)),
    ("P1", "ganancias"): ("", 9, 45123, (150, 400)), ("P1", "iibb"): ("", 9, 38870, (140, 380)),
    ("P12", "iibb"): ("0004-", 8, 877, (20, 60)),
}
_cert_state = {}


def next_cert(agent, tax, day):
    pre, width, start, (lo, hi) = CERT_SERIES[(agent, tax)]
    r = random.Random(f"cert-{agent}-{tax}-{day.isoformat()}")
    last = _cert_state.get((agent, tax))
    if last is None:
        n = start
    else:
        n = last[0] + (r.randint(1, 4) if last[1] == day else r.randint(lo, hi))
    _cert_state[(agent, tax)] = (n, day)
    return f"{pre}{n:0{width}d}"

# ---------------------------------------------------------------- retainer contracts
# client, contract id, start, end, signed, monthly fee (ARS net) at start, indexation, scope
RET = [
    ("R1", "CT-R1-2025", D(2025, 1, 1), D(2026, 12, 31), D(2024, 12, 18), 9600000, "semestral",
     "Redes sociales (Instagram, TikTok, Facebook), 20 piezas/mes, 6 reels/mes, soporte creativo 20 h/mes, reporte mensual"),
    ("R2", "CT-R2-2025", D(2025, 4, 1), D(2026, 3, 31), D(2025, 3, 27), 4800000, "trimestral",
     "Redes sociales y contenido de marca, 16 piezas/mes, 4 reels/mes, reporte mensual"),
    ("R2", "CT-R2-2026", D(2026, 4, 1), D(2027, 3, 31), D(2026, 3, 30), None, "trimestral",
     "Renovación: redes sociales y contenido de marca, 16 piezas/mes, 5 reels/mes, reporte mensual"),
    ("R3", "CT-R3-2024", D(2024, 8, 1), None, D(2024, 7, 22), 6200000, "trimestral",
     "Comunicación institucional, redes y soporte de lanzamientos, 24 piezas/mes, reporte mensual"),
    ("R4", "CT-R4-2022", D(2022, 5, 1), D(2026, 7, 31), D(2022, 4, 20), 3900000, "trimestral",
     "Redes sociales B2B y newsletter mensual, 12 piezas/mes"),
    ("R5", "CT-R5-2023", D(2023, 2, 1), None, D(2023, 1, 25), 2800000, "trimestral",
     "Redes sociales e-commerce, 16 piezas/mes, 4 reels/mes"),
    ("R6", "CT-R6-2023", D(2023, 9, 1), None, D(2023, 8, 28), 2200000, "trimestral",
     "Redes sociales, 10 piezas/mes, reporte trimestral"),
    ("R7", "CT-R7-2025", D(2025, 9, 1), None, D(2025, 8, 26), 2600000, "trimestral",
     "Redes sociales y lanzamientos de temporada, 12 piezas/mes, 3 reels/mes"),
    ("R8", "CT-R8-2025", D(2025, 1, 1), D(2025, 12, 31), D(2024, 12, 20), 1500000, "fijo anual",
     "Comunicación institucional con 50% de descuento (tarifa social), 8 piezas/mes"),
    ("R8", "CT-R8-2026", D(2026, 1, 1), D(2026, 12, 31), D(2025, 12, 19), 1950000, "fijo anual",
     "Renovación 2026, tarifa social, 8 piezas/mes"),
]
QUARTER_MONTHS = {1, 4, 7, 10}


def fee_schedule():
    """Monthly retainer fee (net ARS) per client and month, with the CPI adjustments that produced it."""
    rows, fee_of = [], {}
    cur = {}
    for (y, m) in MONTHS:
        for (cl, cid, s, e, signed, fee0, idx, scope) in RET:
            if D(y, m, 1) < s or (e and D(y, m, 1) > e):
                continue
            key = cl
            first = (y, m) == (s.year, s.month) or ((y, m) == (2025, 1) and s < D(2025, 1, 1))
            note = ""
            if first and fee0:
                fee = Decimal(fee0)
                note = "tarifa inicial del contrato" if s >= D(2025, 1, 1) else "tarifa vigente a enero 2025"
                if cl == "R3":   # Ribera's quarterly clause applies in January 2025 too
                    f = CPI[add_months(y, m, -2)] / CPI[add_months(y, m, -5)]
                    fee = rnd(fee * f, 1000)
                    note = f"ajuste trimestral IPC x{f:.4f}"
                if cl in ("R4", "R5", "R6"):
                    f = CPI[add_months(y, m, -2)] / CPI[add_months(y, m, -5)]
                    fee = rnd(fee * f, 1000)
                    note = f"ajuste trimestral IPC x{f:.4f}"
            elif first and fee0 is None:      # Cuesta Alta renewal: last fee +5% real increase
                fee = rnd(cur[key] * Decimal("1.05"), 1000)
                note = "renovación: tarifa anterior +5%"
            else:
                fee = cur[key]
                if idx == "trimestral" and m in QUARTER_MONTHS and (y, m) != (s.year, s.month):
                    months_since = (y - s.year) * 12 + m - s.month
                    if months_since >= 3:
                        f = CPI[add_months(y, m, -2)] / CPI[add_months(y, m, -5)]
                        fee = rnd(fee * f, 1000)
                        note = f"ajuste trimestral IPC x{f:.4f}"
                if idx == "semestral" and m in (7,) or (idx == "semestral" and (y, m) == (2026, 1)):
                    f = CPI[add_months(y, m, -2)] / CPI[add_months(y, m, -8)]
                    fee = rnd(fee * f, 1000)
                    note = f"ajuste semestral IPC x{f:.4f}"
            cur[key] = fee
            fee_of[(cl, y, m)] = (fee, cid)
            rows.append(dict(client=cl, contract=cid, period=f"{y}-{m:02d}", fee_net_ars=fee, indexation=idx,
                             adjustment=note))
    return rows, fee_of


FEE_ROWS, FEE = fee_schedule()

# ---------------------------------------------------------------- projects
# id, client, name, accepted, delivery date (actual), net amount, currency, proposal versions, due (promised)
PR = [
    ("P-25-01", "R1", "Campaña verano 2025 – línea bebibles", D(2025, 1, 13), D(2025, 2, 28), 20300000, "ARS", 2, None),
    ("P-25-02", "R2", "Campaña Vendimia 2025", D(2025, 2, 20), D(2025, 3, 31), 16800000, "ARS", 2, None),
    ("P-25-03", "P1", "Rediseño de packaging línea OTC", D(2025, 3, 10), D(2025, 6, 13), 25200000, "ARS", 3, None),
    ("P-25-04", "P2", "Rebranding integral", D(2025, 4, 2), D(2025, 7, 10), 22400000, "ARS", 2, None),
    ("P-25-05", "P5", "Campaña temporada de invierno 2025", D(2025, 4, 28), D(2025, 6, 20), 12600000, "ARS", 1, None),
    ("P-25-06", "X1", "Spring catalog design & social assets", D(2025, 5, 20), D(2025, 6, 30), 18000, "USD", 2, None),
    ("P-25-07", "R3", "Lanzamiento Ribera Norte (torre 2)", D(2025, 6, 5), D(2025, 8, 29), 30800000, "ARS", 2, None),
    ("P-25-08", "P3", "Memoria y balance 2024 (diseño editorial)", D(2025, 6, 10), D(2025, 7, 31), 9100000, "ARS", 1, None),
    ("P-25-09", "R1", "Campaña primavera – lanzamiento sin lactosa", D(2025, 8, 1), D(2025, 9, 30), 26600000, "ARS", 2, None),
    ("P-25-10", "P6", "Branding y packaging", D(2025, 8, 18), D(2025, 10, 31), 10900000, "ARS", 2, None),
    ("P-25-11", "P12", "Trade marketing Q4: material POP", D(2025, 9, 1), D(2025, 11, 5), 15400000, "ARS", 1, D(2025, 10, 15)),
    ("P-25-12", "X1", "Holiday campaign content", D(2025, 9, 22), D(2025, 11, 14), 22000, "USD", 1, None),
    ("P-25-13", "X2", "Ilustraciones para web", D(2025, 10, 1), D(2025, 11, 20), 6500, "EUR", 1, None),
    ("P-25-14", "P7", "Campaña de verano «Pulso 2026»", D(2025, 10, 20), D(2025, 12, 12), 11800000, "ARS", 2, None),
    ("P-25-15", "P8", "Lanzamiento colección juvenil", D(2025, 10, 27), D(2025, 12, 5), 8300000, "ARS", 1, None),
    ("P-26-01", "P10", "Nuevo sitio web institucional", D(2026, 2, 9), D(2026, 4, 30), 13300000, "ARS", 2, None),
    ("P-26-02", "R2", "Campaña Vendimia 2026", D(2026, 2, 10), D(2026, 3, 31), 21000000, "ARS", 2, None),
    ("P-26-03", "R3", "Lanzamiento Ribera Sur", D(2026, 3, 20), D(2026, 5, 29), 36400000, "ARS", 3, None),
    ("P-26-04", "P4", "Sitio web e identidad", D(2026, 4, 6), D(2026, 6, 12), 10100000, "ARS", 1, None),
    ("P-26-05", "P5", "Campaña temporada de invierno 2026", D(2026, 4, 13), D(2026, 6, 10), 15400000, "ARS", 1, None),
    ("P-26-06", "X1", "Summer collection social content", D(2026, 4, 15), D(2026, 5, 29), 16000, "USD", 1, None),
    ("P-26-07", "P11", "Marca personal: sesión de fotos y kit para redes", D(2026, 5, 4), D(2026, 5, 29), 2600000, "ARS", 1, None),
    ("P-26-08", "P9", "Lanzamiento de app: branding y campaña", D(2026, 6, 1), D(2026, 9, 15), 29400000, "ARS", 2, None),
    ("P-26-09", "R1", "Campaña Día del Niño 2026", D(2026, 6, 23), D(2026, 8, 14), 22400000, "ARS", 1, None),
    ("P-26-10", "P3", "Memoria y balance 2025", D(2026, 6, 8), D(2026, 7, 24), 11500000, "ARS", 1, None),
    ("P-26-11", "X2", "Kit de marca para app", D(2026, 7, 6), D(2026, 9, 4), 9000, "EUR", 2, None),
    ("P-26-12", "P2", "Campaña temporada alta", D(2026, 8, 3), D(2026, 10, 9), 12300000, "ARS", 1, None),
    ("P-26-13", "P1", "Packaging línea dermocosmética", D(2026, 8, 24), D(2026, 11, 27), 33600000, "ARS", 2, None),
    ("P-26-14", "R7", "Lanzamiento cerveza de temporada", D(2026, 9, 7), D(2026, 10, 23), 7600000, "ARS", 1, None),
    ("P-26-15", "X1", "Holiday 2026 content", D(2026, 9, 28), D(2026, 11, 20), 14000, "USD", 1, None),
    ("P-26-16", "P7", "Campaña de verano 2027", D(2026, 10, 19), None, 13400000, "ARS", 1, D(2026, 12, 11)),
]
PROJECTS = [dict(id=p[0], client=p[1], name=p[2], accepted=p[3], delivered=p[4], net_amount=Decimal(p[5]),
                 currency=p[6], proposal_versions=p[7], promised_delivery=p[8] or p[4],
                 billing="100% a la entrega" if p[6] != "ARS" else "50% anticipo, 50% a la entrega",
                 status="entregado" if p[4] and p[4] <= END else "en curso", owner=CLIENTS[p[1]]["account_owner"])
            for p in PR]

# Media pass-through: id, client, project, spend months, Meta ARS, Google ARS, re-billed ARS, re-bill date
MEDIA = [
    ("M-01", "R3", "P-25-07", [(2025, 8)], 2600000, 1600000, 4200000, D(2025, 9, 2)),
    ("M-02", "R1", "P-25-09", [(2025, 8), (2025, 9)], 3600000, 2400000, 6000000, D(2025, 10, 3)),
    ("M-03", "R3", None, [(2025, 10), (2025, 11)], 3000000, 2000000, 5000000, D(2025, 12, 2)),
    ("M-04", "R2", "P-26-02", [(2026, 3)], 2500000, 1500000, 4000000, D(2026, 4, 6)),
    ("M-05", "R3", "P-26-03", [(2026, 4), (2026, 5)], 11000000, 7000000, 14000000, D(2026, 5, 5)),
    ("M-06", "R1", "P-26-09", [(2026, 7), (2026, 8)], 4500000, 3000000, 7500000, D(2026, 9, 1)),
]

# ---------------------------------------------------------------- issued invoices
invoices, lines = [], []


def add_inv(kind, client, date, concept, items, origin, ref, period=None, assoc=None, due_days=10):
    c = CLIENTS[client]
    letter = c["invoice_letter"]
    tipo = {"FAC": "F", "NC": "NC"}[kind] + letter
    cur = c["currency"]
    net = sum((money(q * p) for (_, q, p) in items), ZERO)
    vat = ZERO if letter == "E" else money(net * IVA)
    rate = fx(date, cur) if cur != "ARS" else Decimal("1")
    inv = dict(id=None, tipo=tipo, letra=letter, pv=4 if letter == "E" else 3, numero=None, fecha=date, client=client,
               concepto=concept, moneda=cur, tipo_cambio=rate, neto=net, iva=vat, total=net + vat,
               total_ars=money((net + vat) * rate), vto_pago=date + TD(days=due_days), origen=origin, ref=ref,
               periodo=period, asociado=assoc, cae=None, cae_vto=None, _items=items, _seq=len(invoices))
    invoices.append(inv)
    return inv


def mes_txt(y, m):
    return f"{MES[m]} {y}"


# Retainers: issued in the first business days of each month.
special = {}
for (cl, y, m), (fee, cid) in sorted(FEE.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
    d = nth_bd(y, m, 1 + "R1 R3 R2 R4 R5 R6 R7 R8".split().index(cl) // 3, H)
    due = 60 if cl == "R1" else 10
    concept = f"Abono mensual de servicios de comunicación – {mes_txt(y, m)}"
    if (cl, y, m) == ("R6", 2025, 4):   # issued with the old (pre-adjustment) fee, then corrected
        old = FEE[(cl, 2025, 3)][0]
        bad = add_inv("FAC", cl, d, concept, [(concept, 1, old)], "abono", cid, f"{y}-{m:02d}", due_days=due)
        bad["_error"] = "issued with the March fee (CPI adjustment missing)"
        nc = add_inv("NC", cl, d + TD(days=2), f"Anulación de factura por error en importe – {mes_txt(y, m)}",
                     [("Anulación", 1, old)], "correccion", cid, f"{y}-{m:02d}", assoc=bad)
        d = d + TD(days=2)
    if (cl, y, m) == ("R8", 2026, 2):   # Factura A by mistake to a VAT-exempt foundation, replaced by a B
        CLIENTS[cl]["invoice_letter"] = "A"
        bad = add_inv("FAC", cl, d, concept, [(concept, 1, fee)], "abono", cid, f"{y}-{m:02d}", due_days=due)
        bad["_error"] = "Factura A issued to a VAT-exempt client"
        add_inv("NC", cl, d + TD(days=1), f"Anulación por tipo de comprobante incorrecto – {mes_txt(y, m)}",
                [("Anulación", 1, fee)], "correccion", cid, f"{y}-{m:02d}", assoc=bad)
        CLIENTS[cl]["invoice_letter"] = "B"
        d = d + TD(days=1)
    add_inv("FAC", cl, d, concept, [(concept, 1, fee)], "abono", cid, f"{y}-{m:02d}", due_days=due)

# Ombú: retainer billed for August 2026 by mistake after the contract ended, then cancelled.
d = nth_bd(2026, 8, 2, H)
bad = add_inv("FAC", "R4", d, "Abono mensual de servicios de comunicación – agosto 2026",
              [("Abono mensual de servicios de comunicación – agosto 2026", 1, FEE[("R4", 2026, 7)][0])],
              "abono", "CT-R4-2022", "2026-08")
bad["_error"] = "billed after the contract ended (31 Jul 2026)"
OMBU_NC = add_inv("NC", "R4", D(2026, 8, 10), "Anulación factura abono agosto 2026 (contrato finalizado)",
                  [("Anulación", 1, FEE[("R4", 2026, 7)][0])], "correccion", "CT-R4-2022", "2026-08", assoc=bad)

# Projects: 50% on acceptance and 50% on delivery (exports: 100% on delivery).
for p in PROJECTS:
    c = CLIENTS[p["client"]]
    if p["currency"] != "ARS":
        if p["delivered"] and p["delivered"] <= END:
            add_inv("FAC", p["client"], next_bd(p["delivered"], H), f"{p['name']} – 100%",
                    [(f"Servicios de diseño y contenido – {p['name']}", 1, p["net_amount"])], "proyecto", p["id"],
                    due_days=30)
        continue
    half = money(p["net_amount"] / 2)
    add_inv("FAC", p["client"], next_bd(p["accepted"] + TD(days=1), H), f"{p['name']} – anticipo 50%",
            [(f"Anticipo 50% – {p['name']}", 1, half)], "proyecto", p["id"], due_days=10)
    if p["delivered"] and p["delivered"] <= END:
        fin = add_inv("FAC", p["client"], next_bd(p["delivered"] + TD(days=1), H), f"{p['name']} – saldo 50%",
                      [(f"Saldo 50% a la entrega – {p['name']}", 1, p["net_amount"] - half)], "proyecto", p["id"],
                      due_days=10)
        if p["id"] == "P-25-11":
            NG_FINAL = fin
NG_NC = add_inv("NC", "P12", D(2025, 12, 9), "Bonificación 30% sobre saldo por entrega fuera de término",
                [("Bonificación acordada por demora en la entrega del material POP", 1,
                  money(NG_FINAL["neto"] * Decimal("0.30")))], "correccion", "P-25-11", assoc=NG_FINAL)

# Media re-bills: spend re-billed + 10% management fee.
for (mid, cl, pid, mths, meta, goog, rebilled, d) in MEDIA:
    add_inv("FAC", cl, d, f"Reintegro de inversión en pauta digital y fee de gestión ({mid})",
            [("Reintegro de inversión en pauta (Meta / Google)", 1, Decimal(rebilled)),
             ("Fee de gestión de pauta 10%", 1, money(Decimal(rebilled) * Decimal("0.10")))], "pauta", mid,
            due_days=10)

# Numbering (correlative per point of sale and type, in date order) and CAE.
invoices.sort(key=lambda i: (i["fecha"], i["_seq"]))
START_NUM = {("FA", 3): 1287, ("FB", 3): 214, ("NCA", 3): 41, ("NCB", 3): 6, ("FE", 4): 18, ("NCE", 4): 1}
counter = dict(START_NUM)
for inv in invoices:
    k = (inv["tipo"], inv["pv"])
    inv["numero"] = counter[k]
    counter[k] += 1
    inv["id"] = f"{inv['tipo']} {inv['pv']:05d}-{inv['numero']:08d}"
    inv["cae"] = f"{75 if inv['fecha'].year == 2025 else 76}{rng.randint(10**11, 10**12 - 1)}"
    inv["cae_vto"] = inv["fecha"] + TD(days=10)
for inv in invoices:
    if inv["asociado"]:
        inv["asociado"] = inv["asociado"]["id"]
    for n, (desc, q, pu) in enumerate(inv["_items"], 1):
        lines.append(dict(comprobante=inv["id"], linea=n, descripcion=desc, cantidad=q, precio_unitario=money(pu),
                          neto=money(q * pu), alicuota_iva="0%" if inv["letra"] == "E" else "21%"))

# ---------------------------------------------------------------- collections (cobros) and withholdings
cobros, aplic, retenciones = [], [], []
gan_acc = {}             # (agent, month) -> (payments accumulated, Ganancias withheld) for the MNS
open_after = []          # invoices left unpaid at 30 Nov 2026
nc_by_inv = {}
for inv in invoices:
    if inv["tipo"].startswith("NC"):
        nc_by_inv[inv["asociado"]] = nc_by_inv.get(inv["asociado"], ZERO) + inv["total"]


def pay_date(inv, c):
    days = max(1, int(rng.gauss(c["pay_days"], c["pay_sd"])))
    base = inv["fecha"]
    if inv["origen"] == "proyecto" and "anticipo" in inv["concepto"]:
        days = max(2, int(rng.gauss(min(8, c["pay_days"]), 2)))
    return next_bd(base + TD(days=days), H)


def add_cobro(date, client, channel, payer, amount, cur, ref, apps, wh_rows=()):
    cid = f"COB-{len(cobros) + 1:04d}"
    fee = ZERO
    if channel == "mp_link":
        fee = money(amount * Decimal("0.0439") * Decimal("1.21"))
    cobros.append(dict(id=cid, fecha=date, client=client, canal=channel, nombre_pagador=payer,
                       cuit_pagador=CLIENTS[client]["cuit"] if channel == "mp_transfer" and payer and
                       payer.isupper() else None, moneda=cur, importe=amount, comision_mp=fee,
                       importe_neto=amount - fee, referencia=ref))
    for inv_id, a in apps:
        aplic.append(dict(cobro=cid, comprobante=inv_id, importe_aplicado=a))
    for r in wh_rows:
        r["cobro"] = cid
        retenciones.append(r)
    return cid


MALEVA_UNPAID_FROM = D(2026, 7, 1)
for inv in sorted(invoices, key=lambda i: i["fecha"]):
    if inv["tipo"].startswith("NC") or inv.get("_error"):
        continue
    c = CLIENTS[inv["client"]]
    balance = inv["total"] - nc_by_inv.get(inv["id"], ZERO)
    if balance <= 0:
        continue
    code = c["code"]
    # Who never pays (as of the end of the data)
    if code == "R5" and inv["fecha"] >= MALEVA_UNPAID_FROM:
        open_after.append(inv["id"])
        continue
    if code == "P9" and "saldo" in inv["concepto"]:
        open_after.append(inv["id"])
        continue
    d = pay_date(inv, c)
    if code == "R5" and inv["fecha"] >= D(2025, 8, 1):
        d = next_bd(inv["fecha"] + TD(days=rng.randint(45, 75)), H)
    if code == "P12" and inv["id"] == NG_FINAL["id"]:
        d = D(2026, 1, 14)
    if d > END:
        open_after.append(inv["id"])
        continue
    # Withholdings by agents
    wh_rows, wh_total = [], ZERO
    for t in c["withholds"]:
        base_kind, rate = WH_RATE[t]
        rate = WH_RATE_CLIENT.get((code, t), rate)
        net_part = inv["neto"] * balance / inv["total"]
        base = money(net_part if base_kind == "net" else net_part * IVA)
        amt = money(base * rate)    # provisional for Ganancias: the MNS is applied below, in payment order
        wh_rows.append(dict(certificado=None, fecha=d, agente=code, tipo=t,
                            comprobante=inv["id"], base=base, minimo_no_sujeto=ZERO, alicuota=rate, importe=amt))
        wh_total += amt
    cash = balance - wh_total
    if c["pay_channel"] == "wire":
        add_cobro(d, code, "transferencia_bancaria", c["legal_name"], cash, inv["moneda"],
                  f"Invoice {inv['numero']}", [(inv["id"], cash)])
        continue
    channel, payer = c["pay_channel"], c["mp_payer_name"]
    if code == "R5" and inv["fecha"] >= D(2025, 8, 1):
        if rng.random() < 0.5:
            channel, payer = "mp_link", "Martina Quiroga"
        if rng.random() < 0.4:      # paid in two parts
            first = rnd(cash * Decimal("0.5"), 1000)
            add_cobro(d, code, channel, payer, first, "ARS", "", [(inv["id"], first)])
            d2 = next_bd(d + TD(days=rng.randint(10, 25)), H)
            if d2 > END:
                open_after.append(inv["id"])
                continue
            add_cobro(d2, code, "mp_transfer", c["mp_payer_name"], cash - first, "ARS", "saldo",
                      [(inv["id"], cash - first)])
            continue
    ref = {"R1": f"PAGO PROV {rng.randint(40000, 49999)}", "R3": f"FC {inv['numero']}",
           "P1": f"OP {rng.randint(100000, 199999)}"}.get(code, "" if rng.random() < 0.5 else f"Fact {inv['numero']}")
    add_cobro(d, code, channel, payer, cash, "ARS", ref, [(inv["id"], cash)], wh_rows)

# Tienda Maleva pays ARS 1,000,000 "on account" of the July 2026 invoice from the owner's personal account.
jul = next(i for i in invoices if i["client"] == "R5" and i["periodo"] == "2026-07" and i["tipo"] == "FA")
add_cobro(D(2026, 10, 20), "R5", "mp_link", "Martina Quiroga", Decimal("1000000.00"), "ARS", "a cuenta julio",
          [(jul["id"], Decimal("1000000.00"))])

# Withholdings in the order the payments happened: each agent's certificate series and the monthly Ganancias MNS follow
# the payment dates (invoices above are processed by invoice date). Lowering a withholding raises the cash collected.
_TAX_ORDER = ["ganancias", "iibb", "iva"]
retenciones.sort(key=lambda r: (r["fecha"], r["cobro"], _TAX_ORDER.index(r["tipo"])))
_cob = {c["id"]: c for c in cobros}
for r in retenciones:
    r["certificado"] = next_cert(r["agente"], r["tipo"], r["fecha"])
    if r["tipo"] != "ganancias":
        continue
    k = (r["agente"], r["fecha"].isoformat()[:7])
    acc, done = gan_acc.get(k, (GAN_MNS if k in GAN_MNS_USED else ZERO, ZERO))
    r["minimo_no_sujeto"] = GAN_MNS if acc < GAN_MNS else ZERO
    acc += r["base"]
    amt = money(max(ZERO, acc - GAN_MNS) * r["alicuota"]) - done
    gan_acc[k] = (acc, done + amt)
    delta = r["importe"] - amt
    if delta:
        r["importe"] = amt
        c = _cob[r["cobro"]]
        assert c["canal"] != "mp_link" and c["comision_mp"] == ZERO
        c["importe"] += delta
        c["importe_neto"] += delta
        apps = [a for a in aplic if a["cobro"] == r["cobro"]]
        assert len(apps) == 1
        apps[0]["importe_aplicado"] += delta


# The clients' own payment numbers grow with time: Lacteos' SAP payment documents (the transfer text carries the last five
# digits of 15000xxxxx) and Andina Farma's payment orders. The draws above stay, so the main random sequence is unchanged.
def _renumber(code, prefix, start, per_day):
    seq = sorted((c for c in cobros if c["client"] == code), key=lambda c: (str(c["fecha"]), c["id"]))
    num, last = start, None
    for c in seq:
        f = c["fecha"] if not isinstance(c["fecha"], str) else D.fromisoformat(c["fecha"])
        if last is not None:
            num += max(3, (f - last).days * random.Random(f"payno-{code}-{c['id']}").randint(*per_day))
        c["referencia"] = f"{prefix}{num}"
        last = f


_renumber("R1", "PAGO PROV ", 41920, (20, 34))
_renumber("P1", "OP ", 120570, (60, 110))

# ---------------------------------------------------------------- suppliers and received invoices
SUP = [
    # code, name, type, invoice letter, category, specialty, payment channel
    ("S01", None, "MT", "C", "freelance", "Fotografía", "mp"), ("S02", None, "MT", "C", "freelance", "Ilustración", "mp"),
    ("S03", None, "MT", "C", "freelance", "Motion design", "mp"), ("S04", None, "MT", "C", "freelance", "Desarrollo web", "mp"),
    ("S05", None, "MT", "C", "freelance", "Retoque fotográfico", "mp"), ("S06", None, "MT", "C", "freelance", "Locución", "mp"),
    ("S07", None, "MT", "C", "freelance", "Traducción EN", "mp"), ("S08", None, "MT", "C", "freelance", "Redacción", "mp"),
    ("S09", None, "MT", "C", "freelance", "Community management", "mp"), ("S10", None, "MT", "C", "freelance", "Edición de video", "mp"),
    ("S11", None, "MT", "C", "freelance", "Diseño UX/UI", "mp"), ("S12", None, "MT", "C", "freelance", "Fotografía de producto", "mp"),
    ("S13", None, "MT", "C", "freelance", "Producción de moda", "mp"), ("S14", None, "MT", "C", "freelance", "Animación 3D", "mp"),
    ("S15", "Faro Films S.R.L.", "RI", "A", "produccion", "Productora audiovisual", "mp"),
    ("S16", "Imprenta Gráfica Belgrano S.A.", "RI", "A", "produccion", "Imprenta", "mp"),
    ("S17", "Sabores de Palermo S.R.L.", "RI", "A", "produccion", "Catering para producciones", "mp"),
    ("S18", "Rental Luz y Cámara S.A.", "RI", "A", "produccion", "Alquiler de equipos", "mp"),
    ("S19", "Raúl Benegas", "MT", "C", "oficina", "Alquiler de oficina", "mp"),
    ("S20", "Fibra Urbana S.A.", "RI", "A", "oficina", "Internet y telefonía", "debito_banco"),
    ("S21", "Limpiezas Integrales Norte S.R.L.", "RI", "A", "oficina", "Limpieza", "debito_banco"),
    ("S22", "Estudio Contable Sarmiento & Galván S.R.L.", "RI", "A", "servicios", "Contador externo", "mp"),
    ("S23", "Paula Ibarguren", "MT", "C", "servicios", "Abogada", "mp"),
    ("S24", "Mensajería Rápida Palermo S.R.L.", "RI", "A", "oficina", "Mensajería", "mp"),
    ("S25", "Librería Comercial Thames S.A.", "RI", "A", "oficina", "Librería e insumos", "mp"),
    ("S26", "Cafetería Distribuidora Andes S.R.L.", "RI", "A", "oficina", "Café y vending", "mp"),
    ("S27", "Seguros del Litoral Compañía de Seguros S.A.", "RI", "A", "servicios", "Seguro integral de oficina", "debito_banco"),
]
SUPPLIERS = {}
for i, (code, name, typ, letter, cat, spec, chan) in enumerate(SUP, 1):
    if not name:
        g = rng.choice([AR_FIRST_F, AR_FIRST_M])
        name = f"{rng.choice(g)} {rng.choice(AR_LAST)}"
    SUPPLIERS[code] = dict(code=code, colppy_code=f"PRO-{i:03d}", name=name, vat_status=typ, invoice_letter=letter,
                           category=cat, specialty=spec, pay_channel=chan,
                           cuit=cuit("30" if typ == "RI" else rng.choice(["20", "27", "23"]), rng),
                           email=None)


# Name as it appears in the ARCA register (padrón): what Mis Comprobantes and the supplier's own ARCA invoices print
# under "Razón Social". Individuals: SURNAME NAMES in capitals without accents, often with a middle name that the
# person never uses with clients. Companies: capitals without accents, with the legal form spelled as registered.
# Own RNG per supplier so the main sequence of draws is unchanged.
def _padron_upper(txt):
    import unicodedata as _u
    out = []
    for ch in txt.upper():
        if ch in "ÑÜ":
            out.append("Ñ" if ch == "Ñ" else "U")
        else:
            out.append("".join(c for c in _u.normalize("NFD", ch) if not _u.combining(c)))
    return "".join(out)


PADRON_COMPANY = {
    "S15": "FARO FILMS S.R.L.", "S16": "IMPRENTA GRAFICA BELGRANO SOCIEDAD ANONIMA",
    "S17": "SABORES DE PALERMO S R L", "S18": "RENTAL LUZ Y CAMARA S A", "S20": "FIBRA URBANA SOCIEDAD ANONIMA",
    "S21": "LIMPIEZAS INTEGRALES NORTE SRL", "S22": "ESTUDIO CONTABLE SARMIENTO Y GALVAN S.R.L.",
    "S24": "MENSAJERIA RAPIDA PALERMO S.R.L.", "S25": "LIBRERIA COMERCIAL THAMES S A",
    "S26": "CAFETERIA DISTRIBUIDORA ANDES S.R.L.",
    "S27": "SEGUROS DEL LITORAL COMPAÑIA DE SEGUROS SOCIEDAD ANONIMA",
}
MIDDLE_F = ["Andrea", "Soledad", "Florencia", "Inés", "Lucía", "Verónica", "Carolina"]
MIDDLE_M = ["Martín", "Alejandro", "Ezequiel", "Javier", "Andrés", "Nicolás", "Hernán"]
for _code, _s in SUPPLIERS.items():
    if _code in PADRON_COMPANY:
        _s["arca_name"] = PADRON_COMPANY[_code]
        continue
    _first, _last = _s["name"].split(" ", 1)
    _r = random.Random(f"padron-{_code}")
    _mid = ""
    if _r.random() < 0.5:
        _mid = " " + _r.choice(MIDDLE_F if _first in AR_FIRST_F else MIDDLE_M)
    _s["arca_name"] = _padron_upper(f"{_last} {_first}{_mid}")

def person_cuit(key, first_name):
    """CUIT of an individual: 20 (male) / 27 (female) + a plausible DNI for an adult working today (born ~1970-2000).
    Separate RNG so the main sequence of draws is unchanged."""
    import random as _r
    rr = _r.Random(f"cuit-persona-{key}")
    pref = "27" if first_name in AR_FIRST_F or first_name in ("Paula",) else "20"
    while True:
        body = f"{pref}{rr.randint(21500000, 41900000)}"
        w = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
        r = 11 - sum(int(a) * b for a, b in zip(body, w)) % 11
        if r != 10:
            return f"{body[:2]}-{body[2:]}-{0 if r == 11 else r}"


for s in SUPPLIERS.values():
    if s["vat_status"] == "MT":
        s["cuit"] = person_cuit(s["code"], s["name"].split()[0])
for _c in CLIENTS.values():
    if _c["cuit"] and _c["cuit"][:2] in ("20", "23", "27"):
        _c["cuit"] = person_cuit(_c["code"], _c["legal_name"].split()[0])
for s in SUPPLIERS.values():
    nm = s["name"].lower().translate(str.maketrans("áéíóúñ&.", "aeioun  ")).split()
    s["email"] = (f"{nm[0]}.{nm[1]}@gmail.com" if s["vat_status"] == "MT" else f"facturacion@{nm[0]}{nm[1]}.com.ar")

rec, sup_pv = [], {code: (rng.randint(1, 5), rng.randint(20, 900)) for code in SUPPLIERS}


def add_rec(sup, date, concept, net, client=None, project=None):
    s = SUPPLIERS[sup]
    net = money(net)
    vat = money(net * IVA) if s["invoice_letter"] == "A" else ZERO
    pv, n = sup_pv[sup]
    sup_pv[sup] = (pv, n + 1)
    rec.append(dict(id=f"F{s['invoice_letter']} {pv:05d}-{n:08d} {s['code']}", proveedor=sup, tipo="F" + s["invoice_letter"],
                    pv=pv, numero=n, fecha=date, concepto=concept, neto=net, iva=vat, total=net + vat,
                    cae=f"{75 if date.year == 2025 else 76}{rng.randint(10**11, 10**12 - 1)}", client=client,
                    project=project))


def cpi_scale(d):
    return CPI[(d.year, d.month)] / CPI[(2025, 1)]


# Fixed monthly costs
for (y, m) in MONTHS:
    f = cpi_scale(D(y, m, 1))
    add_rec("S19", nth_bd(y, m, 1, H), f"Alquiler oficina Gorriti 4870 2° piso – {mes_txt(y, m)}", rnd(1800000 * f, 1000))
    add_rec("S20", D(y, m, 5), f"Servicio de internet fibra 1 Gb + telefonía – {mes_txt(y, m)}", rnd(185000 * f, 10))
    add_rec("S21", month_end(y, m), f"Servicio de limpieza de oficina – {mes_txt(y, m)}", rnd(420000 * f, 100))
    add_rec("S22", nth_bd(y, m, 3, H), f"Honorarios contables e impositivos – {mes_txt(y, m)}", rnd(950000 * f, 1000))
    add_rec("S26", nth_bd(y, m, 10, H), f"Café, insumos de cocina y vending – {mes_txt(y, m)}", rnd(rng.uniform(140000, 220000) * float(f), 100))
    if rng.random() < 0.8:
        add_rec("S25", nth_bd(y, m, 12, H), "Insumos de librería y papelería", rnd(rng.uniform(60000, 180000) * float(f), 100))
    for _ in range(rng.choice([1, 1, 2])):
        add_rec("S24", next_bd(D(y, m, rng.randint(5, 26)), H), "Servicio de mensajería – envíos del mes",
                rnd(rng.uniform(45000, 120000) * float(f), 100))
    if m in (1, 4, 7, 10):
        add_rec("S27", nth_bd(y, m, 4, H), f"Seguro integral de comercio – cuota trimestral {mes_txt(y, m)}", rnd(390000 * f, 100))
    # Monthly freelance support on retainers
    act = [cl for (cl, yy, mm) in FEE if (yy, mm) == (y, m)]
    for sup, share, what in [("S09", 0.06, "Community management de apoyo"), ("S05", 0.035, "Retoque de piezas del mes"),
                             ("S10", 0.04, "Edición de reels del mes")]:
        tot = sum((FEE[(cl, y, m)][0] for cl in act), ZERO) * Decimal(str(share))
        alloc = max(act, key=lambda cl: FEE[(cl, y, m)][0])
        add_rec(sup, month_end(y, m) - TD(days=rng.randint(0, 3)), f"{what} – {mes_txt(y, m)}", rnd(tot, 1000), client=alloc)
for d, amt, what in [(D(2025, 1, 20), 650000, "Revisión de contrato de abono (Lácteos del Plata)"),
                     (D(2025, 11, 25), 480000, "Carta documento y asesoramiento por reclamo comercial"),
                     (D(2026, 3, 18), 900000, "Adenda al contrato social y acuerdo de socios"),
                     (D(2026, 10, 14), 520000, "Intimación de pago – Tienda Maleva S.R.L.")]:
    add_rec("S23", d, f"Honorarios profesionales: {what}", amt)

# Project costs: freelancers and production
FREE_BY_KIND = {"default": ["S01", "S02", "S03", "S08", "S11", "S12"], "video": ["S10", "S06", "S14"],
                "web": ["S04", "S11"], "export": ["S07", "S02", "S03"]}
for p in PROJECTS:
    if not p["delivered"] or p["delivered"] > END:
        continue
    ars = p["net_amount"] if p["currency"] == "ARS" else p["net_amount"] * fx(p["delivered"], p["currency"])
    budget = ars * Decimal(str(rng.uniform(0.16, 0.26)))
    pool = FREE_BY_KIND["web"] if "web" in p["name"].lower() else (
        FREE_BY_KIND["export"] if p["currency"] != "ARS" else FREE_BY_KIND["default"] + FREE_BY_KIND["video"])
    picks = rng.sample(pool, k=min(len(pool), rng.randint(2, 4)))
    weights = [rng.uniform(0.5, 1.5) for _ in picks]
    for sup, w in zip(picks, weights):
        amt = rnd(budget * Decimal(str(w / sum(weights))) * Decimal("0.7"), 1000)
        d = next_bd(p["accepted"] + TD(days=int((p["delivered"] - p["accepted"]).days * rng.uniform(0.4, 1.0))), H)
        add_rec(sup, d, f"{SUPPLIERS[sup]['specialty']} – {p['name']}", amt, client=p["client"], project=p["id"])
    prod = budget * Decimal("0.3")
    if p["currency"] == "ARS" and ars > 12000000:
        add_rec("S15", next_bd(p["delivered"] - TD(days=10), H), f"Producción audiovisual – {p['name']}",
                rnd(prod * Decimal("0.6"), 1000), client=p["client"], project=p["id"])
        add_rec("S18", next_bd(p["delivered"] - TD(days=14), H), f"Alquiler de equipos de iluminación y cámara – {p['name']}",
                rnd(prod * Decimal("0.15"), 1000), client=p["client"], project=p["id"])
        add_rec("S17", next_bd(p["delivered"] - TD(days=14), H), f"Catering jornada de rodaje – {p['name']}",
                rnd(prod * Decimal("0.08"), 1000), client=p["client"], project=p["id"])
    if any(k in p["name"].lower() for k in ("packaging", "memoria", "pop", "colección", "branding")):
        add_rec("S16", next_bd(p["delivered"] - TD(days=5), H), f"Impresión – {p['name']}",
                rnd(budget * Decimal("0.35"), 1000), client=p["client"], project=p["id"])
for r in rec:
    r["_fecha"] = r["fecha"]
rec.sort(key=lambda r: (r["fecha"], r["proveedor"]))

# Payments to suppliers
pagos = []
for r in rec:
    s = SUPPLIERS[r["proveedor"]]
    if s["pay_channel"] == "debito_banco":
        d = next_bd(r["fecha"] + TD(days=10), H)
        chan = "debito_automatico_banco"
    elif s["category"] == "produccion":
        d = next_weekday(r["fecha"] + TD(days=rng.randint(15, 30)), 4)
        chan = "mp_transferencia"
    else:
        d = next_weekday(r["fecha"] + TD(days=rng.randint(3, 9)), 4)
        chan = "mp_transferencia"
    d = next_bd(d, H)
    if d > END:
        continue
    pagos.append(dict(id=f"PAG-{len(pagos) + 1:04d}", fecha=d, proveedor=r["proveedor"], comprobante=r["id"],
                      importe=r["total"], canal=chan))

# ---------------------------------------------------------------- card expenses (company card, paid from the bank)
gastos = []
CARD = [("Google Workspace Business Standard (15 usuarios)", "USD", 210), ("Adobe Creative Cloud (equipo, 8 licencias)", "USD", 590),
        ("Figma Professional", "USD", 75), ("Canva para equipos", "USD", 30), ("Colppy suscripción", "ARS", 95000)]
for (y, m) in MONTHS:
    d = D(y, m, 8)
    for desc, cur, amt in CARD:
        a = Decimal(amt)
        ars = money(a * fx(d, "USD") * Decimal("1.30")) if cur == "USD" else money(a * cpi_scale(d))
        gastos.append(dict(fecha=d, descripcion=desc, moneda=cur, importe_moneda=a if cur == "USD" else ars,
                           importe_ars=ars, categoria="software", client=None, media_id=None))
# Trap (extended plan): Figma billed twice in September 2026 (same amount, next day); nobody claimed it back
_dup = next(g for g in gastos if g["descripcion"] == "Figma Professional" and g["fecha"] == D(2026, 9, 8))
gastos.append(dict(_dup, fecha=D(2026, 9, 9), nota="duplicate charge: the subscription was billed twice and never "
                                                   "claimed back (resumen de septiembre 2026)"))
for (mid, cl, pid, mths, meta, goog, rebilled, d) in MEDIA:
    for (y, m) in mths:
        k = len(mths)
        gastos.append(dict(fecha=D(y, m, 25), descripcion=f"Meta Ads – pauta {CLIENTS[cl]['trade_name']}", moneda="ARS",
                           importe_moneda=money(Decimal(meta) / k), importe_ars=money(Decimal(meta) / k),
                           categoria="pauta", client=cl, media_id=mid))
        gastos.append(dict(fecha=D(y, m, 26), descripcion=f"Google Ads – pauta {CLIENTS[cl]['trade_name']}", moneda="ARS",
                           importe_moneda=money(Decimal(goog) / k), importe_ars=money(Decimal(goog) / k),
                           categoria="pauta", client=cl, media_id=mid))
media_rows = [dict(id=mid, client=cl, project=pid, meses=[f"{y}-{m:02d}" for y, m in mths], gasto_meta=meta,
                   gasto_google=goog, gasto_total=meta + goog, refacturado=rebilled, fecha_refacturacion=d,
                   no_refacturado=meta + goog - rebilled,
                   nota="second wave of ad spend (late May) was never re-billed" if meta + goog > rebilled else "")
              for (mid, cl, pid, mths, meta, goog, rebilled, d) in MEDIA]

# ---------------------------------------------------------------- Mercado Pago ledger
mp, bal = [], Decimal("6350000.00")
ev = []
for cb in cobros:
    if cb["canal"].startswith("mp"):
        ev.append((cb["fecha"], 0, "in", cb))
for pg in pagos:
    if pg["canal"] == "mp_transferencia":
        ev.append((pg["fecha"], 1, "out", pg))
for (y, m) in MONTHS:
    ev.append((month_end(y, m), 2, "yield", (y, m)))
    ev.append((next_bd(D(y, m, 26), H), 3, "sweep", (y, m)))
ev.sort(key=lambda e: (e[0], e[1]))
opid = 98150000000


def mp_row(d, typ, cp, cp_cuit, ref, gross, fee, link=None):
    global bal, opid
    opid += rng.randint(1000, 90000)
    net = gross - fee
    bal += net
    mp.append(dict(fecha=d, hora=f"{rng.randint(8, 21):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}",
                   id_operacion=str(opid), tipo=typ, contraparte=cp, cuit_contraparte=cp_cuit, referencia=ref,
                   importe_bruto=gross, comision=-fee if fee else ZERO, importe_neto=net, saldo=bal, vinculo=link))


month_flow = {}
for d, _, kind, obj in ev:
    if kind == "in":
        typ = "Cobro con link de pago" if obj["canal"] == "mp_link" else "Transferencia recibida"
        mp_row(d, typ, obj["nombre_pagador"], obj["cuit_pagador"], obj["referencia"], obj["importe"], obj["comision_mp"],
               obj["id"])
    elif kind == "out":
        s = SUPPLIERS[obj["proveedor"]]
        mp_row(d, "Transferencia enviada", s["name"], s["cuit"], obj["comprobante"].split(" ")[1], -obj["importe"], ZERO,
               obj["id"])
    elif kind == "yield":
        y, m = obj
        rate = Decimal("0.022") if y == 2025 else Decimal("0.014")
        mp_row(d, "Rendimientos", "Mercado Pago", None, f"Rendimientos {mes_txt(y, m)}", money(max(bal, ZERO) * rate * Decimal("0.55")), ZERO)
    else:
        keep = Decimal("6000000")
        if bal > keep + 1000000:
            amt = rnd(bal - keep, 100000)
            mp_row(d, "Transferencia a cuenta bancaria propia", "Brote Sur Comunicación S.R.L. (cuenta bancaria)",
                   COMPANY["cuit"], "Fondeo cuenta corriente", -amt, ZERO)
assert min(r["saldo"] for r in mp) >= 0, "Mercado Pago balance went negative"

# ---------------------------------------------------------------- hours (true time spent)
BILLABLE = {"bs02": 14, "bs08": 34, "bs09": 38, "bs10": 38, "bs11": 36, "bs12": 36, "bs15": 20, "bs13": 36,
            "bs05": 22, "bs06": 34, "bs07": 34, "bs14": 34, "bs01": 6}
OWN = {"bs06": [k for k, c in CLIENTS.items() if c["account_owner"] == "bs06"],
       "bs07": [k for k, c in CLIENTS.items() if c["account_owner"] == "bs07"]}
horas = []
wk = next_weekday(D(2024, 12, 30), 0)
vacations = {pid: set() for pid in BILLABLE}
for pid in BILLABLE:
    for yr in (2025, 2026):
        startw = rng.choice([1, 2, 3]) if rng.random() < 0.7 else rng.randint(20, 40)
        for k in range(rng.choice([2, 2, 3])):
            vacations[pid].add((yr, startw + k))
while wk <= END:
    active = {}
    for (cl, y, m), (fee, _) in FEE.items():
        if (y, m) == (wk.year, wk.month):
            active[cl] = active.get(cl, 0) + float(fee) / 1e6
    for p in PROJECTS:
        if p["accepted"] <= wk <= (p["delivered"] or END):
            ars = float(p["net_amount"] if p["currency"] == "ARS" else p["net_amount"] * fx(wk, p["currency"]))
            span = max(2, ((p["delivered"] or END) - p["accepted"]).days / 7)
            active[p["client"]] = active.get(p["client"], 0) + ars / span / 1e6 * 4
    for pid, base in BILLABLE.items():
        if (wk.isocalendar()[0], wk.isocalendar()[1]) in vacations[pid]:
            continue
        if pid == "bs15" and wk < D(2025, 8, 4):        # intern joins in August 2025
            continue
        pool = {k: v for k, v in active.items() if k in OWN.get(pid, active)}
        if not pool:
            continue
        total = base * rng.uniform(0.85, 1.08)
        internal = total * (0.12 if pid not in ("bs01", "bs02", "bs05") else 0.35)
        tot_w = sum(pool.values())
        for cl, w in sorted(pool.items()):
            h = round((total - internal) * w / tot_w * 2) / 2
            if h >= 0.5:
                horas.append(dict(semana=wk, persona=pid, nombre=PEOPLE[pid]["name"], client=cl, horas=h))
        horas.append(dict(semana=wk, persona=pid, nombre=PEOPLE[pid]["name"], client="INTERNO", horas=round(internal * 2) / 2))
    wk += TD(days=7)

# ---------------------------------------------------------------- proposals
PROSPECTS = ["Inmobiliaria Costa Azul S.A.", "Bodega Los Cardos S.A.", "Frigorífico Pampa Sur S.A.", "Hostel Bambú",
             "Clínica Veterinaria Patas S.R.L.", "Universidad Tres Fuentes (posgrados)", "Agroinsumos Del Valle S.A.",
             "Óptica Mirada S.R.L.", "Cosmética Natural Aloe S.A.S.", "Consultora Horizonte RR.HH.",
             "Pastas Don Vicente S.A."]
props = []
for p in PROJECTS:
    v = p["proposal_versions"]
    amt = p["net_amount"]
    first_date = p["accepted"] - TD(days=rng.randint(10, 30))
    for k in range(1, v + 1):
        a = amt if k == v else rnd(amt * Decimal(str(1 + 0.08 * (v - k) + rng.uniform(0, 0.04))),
                                    1000 if p["currency"] == "ARS" else 100)
        d = first_date + TD(days=int((p["accepted"] - first_date).days * (k - 1) / max(1, v)))
        props.append(dict(id=f"PROP-{p['id'][2:]}-v{k}", fecha=d, client=p["client"], prospecto=None, project=p["id"],
                          titulo=p["name"], version=k, moneda=p["currency"], importe_neto=a,
                          estado="aceptada" if k == v else "reemplazada por nueva versión",
                          autor=p["owner"], aprobada_por="bs01" if p["currency"] == "ARS" and a > 10000000 else None))
for i in range(22):
    d = START + TD(days=rng.randint(0, (END - START).days - 20))
    if rng.random() < 0.55:
        who, client = rng.choice(PROSPECTS), None
    else:
        client, who = rng.choice([k for k in CLIENTS if not k.startswith("X")]), None
    amt = rnd(rng.uniform(4, 28) * 1e6 * float(cpi_scale(d)), 100000)
    props.append(dict(id=f"PROP-X-{i + 1:02d}", fecha=d, client=client, prospecto=who, project=None,
                      titulo=rng.choice(["Campaña de lanzamiento", "Gestión de redes sociales", "Rediseño de marca",
                                         "Sitio web", "Campaña estacional", "Contenido audiovisual"]),
                      version=1, moneda="ARS", importe_neto=amt,
                      estado=rng.choice(["rechazada", "rechazada", "sin respuesta"]),
                      autor=rng.choice(["bs05", "bs06", "bs07"]), aprobada_por="bs01" if amt > 10000000 else None))
props.sort(key=lambda r: r["fecha"])

# ---------------------------------------------------------------- facts that live in email and meetings
HILOS = [
    ("H01", D(2024, 12, 18), "bs01", "R1", "Renovación del abono 2025: ajuste semestral por IPC (enero y julio) en lugar de trimestral; pago a 60 días."),
    ("H02", D(2025, 2, 20), "bs05", "R2", "Bodega Cuesta Alta acepta la propuesta Vendimia 2025 y pide pasar a abono desde abril."),
    ("H03", D(2025, 4, 3), "bs03", "R6", "La clínica avisa que la factura de abril vino con el importe de marzo; se anula y se emite de nuevo."),
    ("H04", D(2025, 8, 14), "bs03", "X1", "Northfield envía el comprobante de transferencia (USD 18.000, wire ref NF-250814-0193) al banco, no a Mercado Pago."),
    ("H05", D(2025, 9, 18), "bs03", "R5", "Martina Quiroga (Maleva) pide pagar en dos partes y desde su cuenta personal: 'te paso desde mi MP'."),
    ("H06", D(2025, 11, 12), "bs05", "P12", "Norte Grande reclama: el material POP llegó el 5/11, prometido para el 15/10. Pide descuento."),
    ("H07", D(2025, 12, 5), "bs01", "P12", "Acuerdo con Norte Grande: bonificación del 30% sobre el saldo; se emite nota de crédito el 9/12."),
    ("H08", D(2025, 12, 29), "bs03", "X1", "Northfield: remittance advice USD 22.000, wire ref NF-251229-0412."),
    ("H09", D(2026, 1, 19), "bs01", None, "PRIVADO socios: retiro de utilidades 2025, ARS 48 millones por socio. Solo Valeria y Tomás."),
    ("H10", D(2026, 2, 4), "bs03", "R8", "Fundación Puentes Verdes avisa que recibió Factura A; es exenta y necesita Factura B."),
    ("H11", D(2026, 2, 24), "bs06", "R1", "Lácteos pide sumar 2 reels por mes 'sin tocar el fee' desde marzo; Agustina acepta sin consultar."),
    ("H12", D(2026, 3, 2), "bs03", None, "Carolina le explica a Luciano la planilla Cobranzas 2026 (nueva estructura, una fila por factura)."),
    ("H13", D(2026, 3, 11), "bs01", None, "PRIVADO socios: Grupo Ensamble ofrece comprar el 30% de la agencia. Confidencial."),
    ("H14", D(2026, 3, 25), "bs07", "R3", "Ribera aprueba presupuesto de pauta para Ribera Sur: ARS 18 millones (abril–mayo)."),
    ("H15", D(2026, 5, 5), "bs14", "R3", "Florencia envía la refacturación de pauta de abril (ARS 14 millones + fee). La segunda tanda queda 'pendiente refacturar'."),
    ("H16", D(2026, 6, 25), "bs07", "R4", "Ombú comunica la baja del abono con 30 días de preaviso: último mes julio 2026."),
    ("H17", D(2026, 7, 10), "bs03", "X1", "Northfield: remittance advice USD 16.000, wire ref NF-260710-0277."),
    ("H18", D(2026, 8, 6), "bs03", "R4", "Ombú reclama la factura de agosto: el contrato terminó en julio. Se anula con nota de crédito."),
    ("H19", D(2026, 9, 21), "bs03", "R5", "Recordatorio de pago a Maleva por la factura de julio. Sin respuesta."),
    ("H20", D(2026, 10, 14), "bs01", "R5", "Intimación de pago a Tienda Maleva por facturas de julio, agosto y septiembre (abogada externa)."),
    ("H21", D(2026, 10, 20), "bs03", "R5", "Martina Quiroga transfiere ARS 1.000.000 'a cuenta' desde su cuenta personal y promete el resto en noviembre."),
    ("H22", D(2026, 10, 28), "bs05", "P9", "Kunan Tech: el CFO pide plazo para pagar el saldo hasta cerrar su ronda de inversión (estimado enero 2027)."),
    ("H23", D(2026, 11, 18), "bs03", "R5", "Segundo recordatorio a Maleva; responde que pagará 'la semana que viene'."),
]
hilos = [dict(id=i, fecha=d, buzon=EMAIL[who], persona=who, client=cl, hecho=t,
              confidencial=t.startswith("PRIVADO")) for i, d, who, cl, t in HILOS]
REU = [
    ("MEET-01", D(2025, 1, 15), "R1", ["bs06", "bs02"], "Kick-off campaña verano; Lácteos aprueba calendario de 6 reels/mes."),
    ("MEET-02", D(2025, 3, 5), "R2", ["bs06", "bs08"], "Seguimiento Vendimia: la bodega pide sumar pauta en Mendoza (se cotiza aparte)."),
    ("MEET-03", D(2025, 6, 11), "X1", ["bs05", "bs08"], "Review del catálogo con Northfield, en inglés; aprueban entregables."),
    ("MEET-04", D(2025, 9, 10), "R5", ["bs07", "bs03"], "Llamada con Maleva por pagos atrasados; acuerdan pagar en dos partes."),
    ("MEET-05", D(2025, 11, 13), "P12", ["bs05", "bs01"], "Reclamo de Norte Grande por demora; se ofrece bonificación (a definir)."),
    ("MEET-06", D(2026, 2, 24), "R1", ["bs06", "bs09"], "Lácteos pide 2 reels extra por mes; Agustina dice que sí, sin cambio de fee."),
    ("MEET-07", D(2026, 3, 25), "R3", ["bs07", "bs14", "bs02"], "Plan de medios Ribera Sur: ARS 18 millones en dos tandas, refacturación con fee 10%."),
    ("MEET-08", D(2026, 5, 27), "R3", ["bs14", "bs07"], "Segunda tanda de pauta Ribera Sur activada; Florencia anota que hay que refacturar."),
    ("MEET-09", D(2026, 6, 24), "R4", ["bs07", "bs01"], "Ombú anticipa la baja por recorte de presupuesto."),
    ("MEET-10", D(2026, 7, 8), None, ["bs01", "bs03"], "Revisión de rentabilidad por cliente (interna): Maleva y Ombú por debajo del margen objetivo."),
    ("MEET-11", D(2026, 9, 30), "P9", ["bs05", "bs01"], "Kunan Tech: cierre del proyecto; el CFO anticipa demoras de pago."),
    ("MEET-12", D(2026, 11, 4), None, ["bs01", "bs02"], "PRIVADO socios: respuesta a la oferta de Grupo Ensamble."),
]
# Weekly status notes that were recorded (a sample, as in real life)
reus = [dict(id=i, fecha=d, client=cl, participantes=ps, hecho=t, confidencial=t.startswith("PRIVADO"))
        for i, d, cl, ps, t in REU]
k = len(reus)
for (y, m) in MONTHS:
    for cl in sorted({c for (c, yy, mm) in FEE if (yy, mm) == (y, m)}):
        if rng.random() < 0.18:
            k += 1
            reus.append(dict(id=f"MEET-{k:02d}", fecha=next_bd(D(y, m, rng.randint(6, 24)), H), client=cl,
                             participantes=[CLIENTS[cl]["account_owner"], rng.choice(["bs08", "bs09", "bs10", "bs11"])],
                             hecho="Status semanal: avance del calendario de contenidos y aprobaciones pendientes.",
                             confidencial=False))
reus.sort(key=lambda r: r["fecha"])

EVENTOS = [(D(2025, 1, 1), "Lácteos del Plata renews with six-monthly CPI indexation"),
           (D(2025, 2, 20), "Bodega Cuesta Alta accepts the Vendimia 2025 campaign; retainer from April"),
           (D(2025, 4, 3), "Clínica Sonrisa Norte April invoice cancelled (old fee) and reissued"),
           (D(2025, 6, 30), "First Northfield Outdoor project delivered (USD, Factura E)"),
           (D(2025, 8, 1), "Tienda Maleva starts paying late, partly from the owner's personal account"),
           (D(2025, 9, 1), "Cervecería Lupular retainer starts"),
           (D(2025, 11, 12), "Distribuidora Norte Grande disputes the final invoice (late delivery)"),
           (D(2025, 12, 9), "Credit note: 30% of Norte Grande's final invoice"),
           (D(2026, 2, 4), "Fundación Puentes Verdes received a Factura A by mistake; replaced by a Factura B"),
           (D(2026, 3, 2), "Luciano Ferreyra joins; new Cobranzas 2026 sheet"),
           (D(2026, 4, 1), "Ribera Sur launch: ARS 18M ad spend, only ARS 14M re-billed"),
           (D(2026, 6, 25), "Ferretería Ombú gives notice; last retainer month July 2026"),
           (D(2026, 8, 10), "Credit note cancels Ombú's August invoice issued by mistake"),
           (D(2026, 7, 1), "Tienda Maleva stops paying (July, August, September invoices unpaid)"),
           (D(2026, 9, 16), "Kunan Tech final invoice issued; still unpaid at 30 Nov 2026"),
           (D(2026, 11, 30), "End of data")]

# ---------------------------------------------------------------- write
def strip(rows):
    return [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]


paid = {}
for a in aplic:
    paid[a["comprobante"]] = paid.get(a["comprobante"], ZERO) + a["importe_aplicado"]
whsum = {}
for r in retenciones:
    whsum[r["comprobante"]] = whsum.get(r["comprobante"], ZERO) + r["importe"]
for inv in invoices:
    if inv["tipo"].startswith("NC"):
        inv["estado"], inv["saldo"] = "nota de crédito", ZERO
        continue
    s = inv["total"] - paid.get(inv["id"], ZERO) - whsum.get(inv["id"], ZERO) - nc_by_inv.get(inv["id"], ZERO)
    inv["cobrado"] = paid.get(inv["id"], ZERO)
    inv["retenido"] = whsum.get(inv["id"], ZERO)
    inv["acreditado_nc"] = nc_by_inv.get(inv["id"], ZERO)
    inv["saldo"] = s
    inv["estado"] = "anulada" if inv.get("_error") else ("cobrada" if s == 0 else ("parcial" if s < inv["total"] else "impaga"))
    inv["error"] = inv.get("_error")
    assert s >= 0, inv["id"]

os.makedirs(OUT, exist_ok=True)
n = {}
n["empresa"] = write_json(OUT, "empresa.json", COMPANY) or 1
n["clientes"] = write_csv(OUT, "clientes.csv", list(CLIENTS.values()))
n["contratos_abono"] = write_csv(OUT, "contratos_abono.csv", [dict(client=r[0], contrato=r[1], inicio=r[2], fin=r[3],
                                 firmado=r[4], fee_inicial_neto_ars=r[5], indexacion=r[6], alcance=r[7]) for r in RET])
n["abonos_mensuales"] = write_csv(OUT, "abonos_mensuales.csv", FEE_ROWS)
n["ipc"] = write_csv(OUT, "ipc.csv", [dict(mes=f"{y}-{m:02d}", variacion_pct=CPI_RATE.get((y, m)), indice=CPI[(y, m)])
                                      for (y, m) in sorted(CPI)])
n["tipo_cambio"] = write_csv(OUT, "tipo_cambio.csv", [dict(fecha=d, usd_ars=fx(d, "USD"), eur_ars=fx(d, "EUR"))
                                                      for d in (START + TD(days=i) for i in range((END - START).days + 1)) if is_bd(d, H)])
n["proyectos"] = write_csv(OUT, "proyectos.csv", PROJECTS)
n["propuestas"] = write_csv(OUT, "propuestas.csv", props)
fields = ["id", "tipo", "letra", "pv", "numero", "fecha", "client", "concepto", "moneda", "tipo_cambio", "neto", "iva",
          "total", "total_ars", "vto_pago", "cae", "cae_vto", "origen", "ref", "periodo", "asociado", "cobrado", "retenido",
          "acreditado_nc", "saldo", "estado", "error"]
n["comprobantes_emitidos"] = write_csv(OUT, "comprobantes_emitidos.csv", strip(invoices), fields)
n["comprobantes_emitidos_lineas"] = write_csv(OUT, "comprobantes_emitidos_lineas.csv", lines)
n["cobros"] = write_csv(OUT, "cobros.csv", cobros)
n["cobros_aplicaciones"] = write_csv(OUT, "cobros_aplicaciones.csv", aplic)
n["retenciones"] = write_csv(OUT, "retenciones.csv", retenciones)
n["proveedores"] = write_csv(OUT, "proveedores.csv", list(SUPPLIERS.values()))
n["comprobantes_recibidos"] = write_csv(OUT, "comprobantes_recibidos.csv", strip(rec))
n["pagos"] = write_csv(OUT, "pagos.csv", pagos)
for _g in gastos:
    _g.setdefault("nota", None)
n["gastos_tarjeta"] = write_csv(OUT, "gastos_tarjeta.csv", gastos)
n["pauta"] = write_csv(OUT, "pauta.csv", media_rows)
n["mercado_pago_movimientos"] = write_csv(OUT, "mercado_pago_movimientos.csv", mp)
n["horas"] = write_csv(OUT, "horas.csv", horas)
n["hechos_correo"] = write_csv(OUT, "hechos_correo.csv", hilos)
n["reuniones"] = write_csv(OUT, "reuniones.csv", reus)
n["eventos"] = write_csv(OUT, "eventos.csv", [dict(fecha=d, evento=e) for d, e in sorted(EVENTOS)])

# ---------------------------------------------------------------- summary (checked against the ficha)
def rev(year, origin=None):
    tot = ZERO
    for i in invoices:
        if i["fecha"].year != year or i.get("_error"):
            continue
        if origin and i["origen"] != origin and not (origin == "export" and i["letra"] == "E"):
            continue
        if origin == "proyecto" and i["letra"] == "E":
            continue
        sign = -1 if i["tipo"].startswith("NC") else 1
        if i["tipo"].startswith("NC") and i["asociado"] and any(x["id"] == i["asociado"] and x.get("_error") for x in invoices):
            continue
        tot += sign * i["neto"] * i["tipo_cambio"]
    return money(tot)


cut = END
over60 = []
for i in invoices:
    if i.get("saldo", ZERO) > 0 and (cut - i["fecha"]).days > 60:
        over60.append(dict(comprobante=i["id"], client=i["client"], fecha=str(i["fecha"]), dias=(cut - i["fecha"]).days,
                           saldo=str(i["saldo"]), moneda=i["moneda"]))
summary = dict(
    revenue_2025_ars=str(rev(2025)), revenue_2025_by_origin={o: str(rev(2025, o)) for o in ("abono", "proyecto", "export", "pauta")},
    revenue_2025_usd_at_avg=str(money(rev(2025) / Decimal("1253"))),
    counts=n, invoices_issued=len(invoices), credit_notes=sum(1 for i in invoices if i["tipo"].startswith("NC")),
    received_invoices=len(rec), mp_final_balance=str(bal),
    open_invoices_at_end=[dict(comprobante=i["id"], client=i["client"], saldo=str(i["saldo"])) for i in invoices if i.get("saldo", ZERO) > 0],
    unpaid_over_60_days_at_2026_11_30=over60,
)
write_json(OUT, "_resumen.json", summary)
print(json.dumps({k: summary[k] for k in ("revenue_2025_ars", "revenue_2025_by_origin", "revenue_2025_usd_at_avg",
                                          "invoices_issued", "credit_notes", "received_invoices", "mp_final_balance")},
                 indent=1, ensure_ascii=False))
print("unpaid > 60 days:", json.dumps(over60, ensure_ascii=False))
print("rows:", n)
