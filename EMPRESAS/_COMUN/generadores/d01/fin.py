"""Brote Sur's financial core: detailed payroll, taxes, opening balances, bank charges and year-end entries.

Everything that the payslips, F.931, tax returns and the 2025 financial statements show comes from here, and the
Colppy journal (sistemas.journal) posts exactly these amounts, so the documents and the books tie to the cent.
Written to _CONTROL/verdad as sueldos.csv, impuestos.csv and balance.csv.
"""
import datetime as dt
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from comun import months, month_end, next_bd, HOL_AR, add_months
from .base import PEOPLE

Q2 = Decimal("0.01")
ZERO = Decimal(0)
D = dt.date


def q(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


def bd(d):
    return next_bd(d, HOL_AR)


def nth_bd(y, m, n):
    d, k = D(y, m, 1), 0
    while True:
        if d.weekday() < 5 and d not in HOL_AR:
            k += 1
            if k == n:
                return d
        d += dt.timedelta(days=1)


# ================================================================== staff
SAL_2025 = {"bs03": 2600000, "bs05": 3000000, "bs06": 1900000, "bs07": 1900000, "bs14": 1800000, "bs08": 2600000,
            "bs09": 2000000, "bs10": 1500000, "bs11": 1900000, "bs12": 1500000, "bs15": 700000, "bs13": 1800000,
            "bs04": 1300000}
HIRE = {"bs03": D(2017, 3, 1), "bs08": D(2018, 2, 5), "bs05": D(2019, 4, 1), "bs09": D(2020, 3, 2), "bs11": D(2021, 6, 1),
        "bs13": D(2021, 9, 1), "bs06": D(2022, 2, 1), "bs12": D(2022, 8, 1), "bs07": D(2023, 3, 1), "bs14": D(2024, 8, 5),
        "bs10": D(2024, 10, 1), "bs15": D(2025, 1, 6), "bs04": D(2026, 3, 2)}
LEGAJO = {"bs03": 3, "bs08": 5, "bs05": 7, "bs09": 9, "bs11": 12, "bs13": 13, "bs06": 15, "bs12": 16, "bs07": 18,
          "bs14": 21, "bs10": 22, "bs15": 23, "bs04": 24}
# CCT 130/75 (empleados de comercio) category, or FC (fuera de convenio, jerárquico) / PAS (pasantía Ley 26.427)
CAT = {"bs03": "FC", "bs05": "FC", "bs08": "FC", "bs09": "Administrativo D", "bs10": "Administrativo C",
       "bs11": "Administrativo D", "bs12": "Administrativo C", "bs13": "Administrativo D", "bs06": "Vendedor C",
       "bs07": "Vendedor C", "bs14": "Vendedor B", "bs04": "Administrativo B", "bs15": "PAS"}
ASIM = {"bs09": "diseño gráfico", "bs10": "diseño gráfico", "bs11": "redacción creativa", "bs13": "producción audiovisual",
        "bs14": "planificación de medios", "bs12": "community management"}
SCALE_2025 = {"Administrativo A": 1010000, "Administrativo B": 1018000, "Administrativo C": 1027000,
              "Administrativo D": 1045000, "Administrativo E": 1061000, "Administrativo F": 1083000,
              "Vendedor A": 1018000, "Vendedor B": 1045000, "Vendedor C": 1055000, "Vendedor D": 1083000}
AFILIADOS = {"bs12", "bs13"}          # pay the 2% union dues
OBRA_SOCIAL = "Obra Social Unión Mercantil del Sur (RNOS 1-1407-3)"
PAY_BANK = "Banco del Plata Austral"
CONTRIB = Decimal("0.24")             # employer: SIPA, PAMI, FNE, family allowances, health, ART and group life
CONTRIB_PAS = Decimal("0.085")        # interns: health plan and ART only
GAN_RATE = Decimal("0.27")
GAN_FLOOR_2025 = Decimal(2000000)     # monthly net (after social security) not subject to withholding, Q1 2025


def factor(y, m):
    """Quarterly paritaria (≈ CPI): +6.5 % in Jan, Apr, Jul and Oct."""
    k = (y - 2025) * 12 + (m - 1)
    return Decimal("1.065") ** (k // 3)


def active(pid, y, m):
    first, last = D(y, m, 1), month_end(y, m)
    return HIRE[pid] <= last and not (pid == "bs04" and (y, m) < (2026, 3))


def staff(y, m):
    return [p for p in SAL_2025 if active(p, y, m)]


def years_of_service(pid, d):
    h = HIRE[pid]
    n = d.year - h.year - ((d.month, d.day) < (h.month, h.day))
    return max(n, 0)


def gross(pid, y, m):
    return q(Decimal(SAL_2025[pid]) * factor(y, m))


def worked_days(pid, a, b):
    s = max(a, HIRE[pid])
    return max((b - s).days + 1, 0)


def name(pid):
    return PEOPLE[pid]["name"]


def title(pid):
    return PEOPLE[pid]["title"]


def slip(pid, y, m, kind="mensual"):
    """One payslip. kind: 'mensual' or 'sac' (aguinaldo, June and December)."""
    cat = CAT[pid]
    f = factor(y, m)
    hab = []  # (code, concept, units, amount)
    if kind == "sac":
        sem = (D(y, 1, 1), D(y, 6, 30)) if m == 6 else (D(y, 7, 1), D(y, 12, 31))
        mm = [(y, k) for k in (range(1, 7) if m == 6 else range(7, 13)) if active(pid, y, k)]
        best = max(gross(pid, *x) for x in mm)
        days, total = worked_days(pid, *sem), (sem[1] - sem[0]).days + 1
        sac = q(best / 2 * days / total)
        hab.append(("0400", f"S.A.C. {'1° semestre' if m == 6 else '2° semestre'} {y}", f"{days} días", sac))
    else:
        g = gross(pid, y, m)
        if cat == "PAS":
            hab.append(("0010", "Asignación estímulo (Ley 26.427)", "20 h/sem", g))
        elif cat == "FC":
            hab.append(("0001", "Sueldo básico (fuera de convenio)", "30 días", g))
        else:
            basic = q(Decimal(SCALE_2025[cat]) * f)
            yrs = years_of_service(pid, D(y, m, 1))
            antig = q(basic * Decimal("0.01") * yrs)
            pres = q((basic + antig) / 12)
            adic = g - basic - antig - pres
            assert adic > 0, (pid, y, m)
            hab += [("0001", "Sueldo básico", "30 días", basic)]
            if antig:
                hab.append(("0020", "Antigüedad", f"{yrs} año{'s' if yrs > 1 else ''}", antig))
            hab += [("0030", "Presentismo (art. 40 CCT 130/75)", "8,33 %", pres),
                    ("0050", "Adicional a cuenta de futuros aumentos", "", adic)]
    rem = sum(h[3] for h in hab)
    ded = []
    if cat != "PAS":
        ded += [("0501", "Jubilación (SIPA)", "11 %", q(rem * Decimal("0.11"))),
                ("0502", "Ley 19.032 (INSSJP)", "3 %", q(rem * Decimal("0.03"))),
                ("0503", "Obra social", "3 %", q(rem * Decimal("0.03")))]
        if cat != "FC":
            ded.append(("0510", "Aporte FAECYS (art. 100 CCT 130/75)", "0,5 %", q(rem * Decimal("0.005"))))
            if pid in AFILIADOS:
                ded.append(("0511", "Cuota sindical", "2 %", q(rem * Decimal("0.02"))))
        net_ss = rem * Decimal("0.83")
        floor = ZERO if kind == "sac" else GAN_FLOOR_2025 * f
        gan_base = net_ss - floor
        exempt = kind == "sac" and slip(pid, y, m)["ganancias"] == 0
        if gan_base > 0 and not exempt:
            ded.append(("0590", "Impuesto a las Ganancias 4ta. categoría", "", q(gan_base * GAN_RATE)))
    ss = sum(d[3] for d in ded if d[0] in ("0501", "0502", "0503"))
    union = sum(d[3] for d in ded if d[0] in ("0510", "0511"))
    gan = sum(d[3] for d in ded if d[0] == "0590")
    net = rem - ss - union - gan
    contrib = q(rem * (CONTRIB_PAS if cat == "PAS" else CONTRIB))
    return dict(pid=pid, y=y, m=m, kind=kind, cat=cat, hab=hab, ded=ded, rem=rem, ss=ss, union=union, ganancias=gan,
                net=net, contrib=contrib)


def pay_date(y, m, kind):
    if kind == "sac":
        return bd(D(y, 6, 30)) if m == 6 else bd(D(y, 12, 18))
    y2, m2 = add_months(y, m, 1)
    return nth_bd(y2, m2, 4)


def liquidations(y0=2025, m0=1, y1=2026, m1=11):
    """[(y, m, kind, [slips])] in posting order."""
    out = []
    for y, m in months(y0, m0, y1, m1):
        out.append((y, m, "mensual", [slip(p, y, m) for p in staff(y, m)]))
        if m in (6, 12):
            out.append((y, m, "sac", [slip(p, y, m, "sac") for p in staff(y, m) if CAT[p] != "PAS"]))
    return out


def f931_due(y, m):
    y2, m2 = add_months(y, m, 1)
    return bd(D(y2, m2, 10))


# ================================================================== opening balance (31/12/2024)
RNA_2023 = Decimal("101385460.20")
PL_2024 = dict(ventas=Decimal("512380000.00"), pre=Decimal("55050000.00"))
# Corporate income-tax scale (art. 73 LIG), amounts updated by CPI for fiscal years starting in each year
GAN_SCALE = {2024: [(Decimal("34703523.08"), Decimal("0"), Decimal("0.25")),
                    (Decimal("347035230.79"), Decimal("8675880.77"), Decimal("0.30")),
                    (None, Decimal("102375393.08"), Decimal("0.35"))],
             2025: [(Decimal("101679575.26"), Decimal("0"), Decimal("0.25")),
                    (Decimal("1016795752.60"), Decimal("25419893.82"), Decimal("0.30")),
                    (None, Decimal("299954747.02"), Decimal("0.35"))]}


def gan_soc(base, year):
    """Tax on the net taxable income of a company for a fiscal year (progressive scale)."""
    lo = Decimal(0)
    for hi, fixed, rate in GAN_SCALE[year]:
        if hi is None or base <= hi:
            return q(fixed + (base - lo) * rate)
        lo = hi


GAN_2024 = gan_soc(PL_2024["pre"], 2024)
NET_2024 = PL_2024["pre"] - GAN_2024
DIST_2024 = Decimal("24000000")       # Acta 21, 22/04/2024 (approval of the 2023 statements)
RNA_2024 = RNA_2023 + NET_2024 - DIST_2024
GAN_RET_2024 = Decimal("2148600.00")  # withholdings suffered in 2024
ITF_COMP_2024 = Decimal("1036400.00")  # 33 % of the tax on bank credits, computable against income tax
ANT_BASE_2024 = Decimal("8546000.00")  # anticipos of fiscal 2024 (based on the 2023 return)
ANT_2024 = [q(ANT_BASE_2024 * Decimal("0.25"))] + [q(ANT_BASE_2024 * Decimal("0.0833"))] * 9
ANT_2024_DATES = [bd(D(2024, 6, 13))] + [bd(D(*add_months(2024, 6, k), 13)) for k in range(1, 10)]
IVA_DIC_2024 = Decimal("4853220.00")
IIBB_DIC_2024 = Decimal("2181450.00")
BU = {"1.2.1.01": ("Equipos de computación", Decimal("16450000.00"), Decimal("3290000.00"), Decimal("12172000.00")),
      "1.2.1.02": ("Muebles y útiles", Decimal("4980000.00"), Decimal("498000.00"), Decimal("1992000.00"))}
#            account: (name, original value, 2025 depreciation, accumulated depreciation at 31/12/2024)
# Receivables and payables at 31/12/2024: Nov-Dec 2024 invoices collected / paid in Jan-Feb 2025 by bank transfer
# (in 2024 clients still paid to the bank account; the switch to the Mercado Pago CVU came with the 2025 invoices).
#          invoice, client, date, neto, iva, collected, retention rates (ganancias, iibb, % of VAT), concept
OPEN_AR_DEF = [
    ("FA 00003-00001268", "R1", D(2024, 11, 4), "9600000.00", "2016000.00", D(2025, 1, 6), ("0.02", "0.015", "0.80"),
     "Abono mensual de servicios de comunicación – noviembre 2024"),
    ("FA 00003-00001279", "R1", D(2024, 12, 2), "9600000.00", "2016000.00", D(2025, 2, 3), ("0.02", "0.015", "0.80"),
     "Abono mensual de servicios de comunicación – diciembre 2024"),
    ("FA 00003-00001280", "R3", D(2024, 12, 2), "6748000.00", "1417080.00", D(2025, 1, 8), ("0.02", "0.015", None),
     "Abono mensual de servicios de comunicación – diciembre 2024"),
    ("FB 00003-00000213", "R8", D(2024, 12, 5), "1500000.00", "315000.00", D(2025, 1, 6), (None, None, None),
     "Abono mensual de servicios de comunicación – diciembre 2024"),
    ("FA 00003-00001284", "R3", D(2024, 12, 16), "5180000.00", "1087800.00", D(2025, 1, 20), ("0.02", "0.015", None),
     "Campaña fiestas de fin de año – saldo 50%"),
    ("FA 00003-00001286", "R4", D(2024, 12, 23), "1850000.00", "388500.00", D(2025, 1, 17), (None, None, None),
     "Diseño y producción catálogo temporada verano"),
]
#          invoice, supplier, date, neto, iva, paid, concept
OPEN_AP_DEF = [
    ("FA 00002-00000038 S22", "S22", D(2024, 12, 5), "820000.00", "172200.00", D(2025, 1, 3),
     "Honorarios contables e impositivos – diciembre 2024"),
    ("FC 00002-00000105 S03", "S03", D(2024, 12, 18), "780000.00", "0.00", D(2025, 1, 8),
     "Diseño de piezas gráficas campaña fiestas"),
    ("FA 00004-00000394 S16", "S16", D(2024, 12, 12), "1150000.00", "241500.00", D(2025, 1, 10),
     "Impresión catálogo temporada verano – 2.000 ejemplares"),
    ("FA 00001-00000466 S15", "S15", D(2024, 12, 19), "3400000.00", "714000.00", D(2025, 1, 15),
     "Producción audiovisual spot fiestas – jornada de rodaje y edición"),
]
CARD_DIC_2024 = Decimal("1486320.55")   # corporate card statement of December 2024, paid on 10/01/2025
GAN_MNS = Decimal("67170.00")   # RG 830 régimen 94: monthly amount not subject to Ganancias withholding, per agent


def _cert_numbers():
    """Certificate numbers for the opening collections, in each agent's own series (retenciones.csv): a certificate dated
    between two 2025 certificates of the same agent gets a number between theirs; one dated before all of them counts back
    from the first, with the gaps of the certificates the agent issued to its other suppliers."""
    import re
    import random
    from .base import RET
    fixed = defaultdict(list)
    for r in RET:
        pre, digits = re.match(r"^(.*?)(\d+)$", r["certificado"]).groups()
        fixed[(r["agente"], r["tipo"])].append((r["fecha"], int(digits), pre, len(digits)))
    out = {}
    for inv, cli, d, neto, iva, col, rates, conc in OPEN_AR_DEF:
        for tipo, rate in zip(("ganancias", "iibb", "iva"), rates):
            if rate:
                out[(inv, tipo)] = (cli, col.isoformat())
    for k in {(v[0], tipo) for (inv, tipo), v in out.items()}:
        series = sorted(fixed[k])
        pre, width = series[0][2], series[0][3]
        items = sorted((v[1], inv) for (inv, tipo), v in out.items() if (v[0], tipo) == k)
        nums = {}
        for day, inv in items:                       # forward: between the neighbours
            prev = max([n for f, n, *_ in series if f < day] + [n for (dy, i), n in nums.items() if dy < day], default=None)
            if prev is None:
                continue
            nxt = min(n for f, n, *_ in series if f > day)
            gap = nxt - prev
            nums[(day, inv)] = prev + random.Random(f"open-cert-{k}-{inv}").randint(max(1, gap // 4), max(1, gap // 2))
        for day, inv in reversed(items):             # backward: before the first certificate of the series
            if (day, inv) in nums:
                continue
            nxt = min([n for f, n, *_ in series if f > day] + [n for (dy, i), n in nums.items() if dy > day])
            nums[(day, inv)] = nxt - random.Random(f"open-cert-{k}-{inv}").randint(60, 260)
        for (day, inv), n in nums.items():
            out[(inv, k[1])] = f"{pre}{n:0{width}d}"
    return out


def _open_items():
    ar, rets = [], []
    cert = _cert_numbers()
    gan_month = set()
    for inv, cli, d, neto, iva, col, (rg, rb, rv), conc in sorted(OPEN_AR_DEF, key=lambda x: x[5]):
        neto, iva = Decimal(neto), Decimal(iva)
        total = neto + iva
        rr = []
        for tipo, rate, base in (("ganancias", rg, neto), ("iibb", rb, neto), ("iva", rv, iva)):
            if rate:
                mns = Decimal(0)
                if tipo == "ganancias" and (cli, col.isoformat()[:7]) not in gan_month:
                    mns = GAN_MNS
                    gan_month.add((cli, col.isoformat()[:7]))
                rr.append(dict(certificado=cert[(inv, tipo)], fecha=col.isoformat(), agente=cli, tipo=tipo,
                               comprobante=inv, base=str(base), minimo_no_sujeto=str(mns), alicuota=rate,
                               importe=str(q((base - mns) * Decimal(rate))), cobro=f"COB-SI-{inv[-4:]}"))
        rets += rr
        ar.append(dict(id=f"COB-SI-{inv[-4:]}", invoice=inv, client=cli, fecha_factura=d, neto=neto, iva=iva, total=total,
                       fecha=col.isoformat(), concepto=conc,
                       importe=total - sum(Decimal(x["importe"]) for x in rr), rets=rr))
    ap = [dict(id=f"PAG-SI-{i + 1}", invoice=inv, proveedor=sup, fecha_factura=d, neto=Decimal(neto), iva=Decimal(iva),
               total=Decimal(neto) + Decimal(iva), fecha=paid.isoformat(), concepto=conc)
          for i, (inv, sup, d, neto, iva, paid, conc) in enumerate(OPEN_AP_DEF)]
    return ar, rets, ap


OPEN_AR, OPEN_RET, OPEN_AP = _open_items()
CAJA_0 = Decimal("185000.00")
MP_0 = Decimal("6350000.00")


def opening():
    """Balances at 31/12/2024 as {account: signed amount (debit +)}; the bank is the balancing figure."""
    dec = [slip(p, 2024, 12) for p in SAL_2025 if active(p, 2024, 12) and p != "bs15"]
    paid_2024 = sum((a for a, d in zip(ANT_2024, ANT_2024_DATES) if d.year == 2024), ZERO)
    gan_pay = GAN_2024 - paid_2024 - GAN_RET_2024 - ITF_COMP_2024
    b = {"1.1.1.01": CAJA_0, "1.1.1.04": MP_0, "1.1.2.01": sum(x["total"] for x in OPEN_AR),
         "2.1.1.01": -sum(x["total"] for x in OPEN_AP), "2.1.1.02": -CARD_DIC_2024,
         "1.2.1.01": BU["1.2.1.01"][1], "1.2.1.02": BU["1.2.1.02"][1],
         "1.2.1.91": -(BU["1.2.1.01"][3] + BU["1.2.1.02"][3]),
         "2.1.3.01": -sum(s["net"] for s in dec), "2.1.3.02": -sum(s["ss"] + s["contrib"] for s in dec),
         "2.1.3.03": -sum(s["union"] for s in dec), "2.1.3.04": -sum(s["ganancias"] for s in dec),
         "2.1.2.02": -IVA_DIC_2024, "2.1.2.03": -IIBB_DIC_2024, "2.1.2.04": -gan_pay,
         "3.1.0.01": Decimal(-100000), "3.1.0.02": Decimal(-20000), "3.1.1.01": -RNA_2024}
    b["1.1.1.02"] = -sum(b.values())
    return b, dec


# ================================================================== the posting helpers used by sistemas.journal
def payroll_entries(add):
    """Monthly and SAC payroll, payment of net pay, F.931, union dues and income-tax withholdings (SICORE)."""
    _, dec = opening()
    # December 2024 liabilities settled in January 2025
    add(pay_date(2024, 12, "mensual"), "Pago de sueldos diciembre 2024", [("2.1.3.01", sum(s["net"] for s in dec), 0),
                                                                        ("1.1.1.02", 0, sum(s["net"] for s in dec))])
    _settle(add, 2024, 12, dec)
    monthly = defaultdict(list)
    for y, m, kind, ss in liquidations():
        tot = {k: sum(s[k] for s in ss) for k in ("rem", "ss", "union", "ganancias", "net", "contrib")}
        when = month_end(y, m) if kind == "mensual" else pay_date(y, m, "sac")
        label = (f"Liquidación de sueldos {MESES[m - 1]} {y} (estudio)" if kind == "mensual"
                 else f"Liquidación S.A.C. {'1° semestre' if m == 6 else '2° semestre'} {y} (estudio)")
        add(when, label, [("5.1.3.01", tot["rem"], 0), ("5.1.3.02", tot["contrib"], 0), ("2.1.3.01", 0, tot["net"]),
                          ("2.1.3.02", 0, tot["ss"] + tot["contrib"]), ("2.1.3.03", 0, tot["union"]),
                          ("2.1.3.04", 0, tot["ganancias"])])
        pd_ = pay_date(y, m, kind)
        if pd_ <= END_PAY:
            add(pd_, ("Pago de sueldos " if kind == "mensual" else "Pago S.A.C. ") + f"{MESES[m - 1]} {y}",
                [("2.1.3.01", tot["net"], 0), ("1.1.1.02", 0, tot["net"])])
        monthly[(y, m)] += ss
    for (y, m), ss in monthly.items():
        _settle(add, y, m, ss)


def _settle(add, y, m, ss):
    f931 = sum(s["ss"] + s["contrib"] for s in ss)
    union = sum(s["union"] for s in ss)
    gan = sum(s["ganancias"] for s in ss)
    y2, m2 = add_months(y, m, 1)
    for d, det, acc, v in [(f931_due(y, m), f"Pago F.931 cargas sociales {MESES[m - 1]} {y} (VEP)", "2.1.3.02", f931),
                           (bd(D(y2, m2, 15)), f"Pago aportes FAECYS y cuota sindical {MESES[m - 1]} {y}", "2.1.3.03", union),
                           (bd(D(y2, m2, 20)), f"Pago retenciones Ganancias 4ta. cat. (SICORE) {MESES[m - 1]} {y}", "2.1.3.04",
                            gan)]:
        if v and d <= END_PAY:
            add(d, det, [(acc, v, 0), ("1.1.1.02", 0, v)])


END_PAY = D(2026, 11, 30)   # the books are exported at 30/11/2026: November payroll and taxes are still owed
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre",
         "diciembre"]


def iva_iibb(tax_months):
    """Monthly VAT and CABA gross-income returns with carry-forward of credits. Returns a list of dicts."""
    out = []
    carry_tec = carry_lib = carry_iibb = ZERO
    for y, m, df, cf, ri, base, ret_iibb in tax_months:
        cf_av, ri_av = cf + carry_tec, ri + carry_lib
        cf_used = min(df, cf_av)
        tec = df - cf_used
        ri_used = min(tec, ri_av)
        pay = tec - ri_used
        carry_tec, carry_lib = cf_av - cf_used, ri_av - ri_used
        iibb = q(base * Decimal("0.05"))
        av = ret_iibb + carry_iibb
        used = min(iibb, av)
        out.append(dict(y=y, m=m, df=df, cf=cf, ri=ri, cf_used=cf_used, ri_used=ri_used, iva_pay=pay,
                        saldo_tec=carry_tec, saldo_lib=carry_lib, base=base, iibb=iibb, ret_iibb=ret_iibb, iibb_used=used,
                        iibb_pay=iibb - used, iibb_favor=av - used,
                        iva_due=bd(D(*add_months(y, m, 1), 20)), iibb_due=bd(D(*add_months(y, m, 1), 15))))
        carry_iibb = av - used
    return out


def tax_entries(add, tax_months):
    """Opening tax liabilities paid in January, monthly VAT/IIBB returns, income-tax anticipos and the 2024 return."""
    add(bd(D(2025, 1, 20)), "Pago IVA diciembre 2024 (VEP)", [("2.1.2.02", IVA_DIC_2024, 0), ("1.1.1.02", 0, IVA_DIC_2024)])
    add(bd(D(2025, 1, 15)), "Pago IIBB CABA diciembre 2024", [("2.1.2.03", IIBB_DIC_2024, 0), ("1.1.1.02", 0, IIBB_DIC_2024)])
    for r in iva_iibb(tax_months):
        y, m = r["y"], r["m"]
        me = month_end(y, m)
        add(me, f"DDJJ IVA {MESES[m - 1]} {y}", [("2.1.2.01", r["df"], 0), ("1.1.3.04", 0, r["cf_used"]),
                                                  ("1.1.3.03", 0, r["ri_used"]), ("2.1.2.02", 0, r["iva_pay"])])
        if r["iva_pay"]:
            add(r["iva_due"], f"Pago IVA {MESES[m - 1]} {y} (VEP)", [("2.1.2.02", r["iva_pay"], 0), ("1.1.1.02", 0, r["iva_pay"])])
        add(me, f"DDJJ IIBB CABA {MESES[m - 1]} {y}", [("5.1.2.10", r["iibb"], 0), ("1.1.3.02", 0, r["iibb_used"]),
                                                        ("2.1.2.03", 0, r["iibb_pay"])])
        if r["iibb_pay"]:
            add(r["iibb_due"], f"Pago IIBB CABA {MESES[m - 1]} {y}", [("2.1.2.03", r["iibb_pay"], 0),
                                                                     ("1.1.1.02", 0, r["iibb_pay"])])
    for a, d in zip(ANT_2024, ANT_2024_DATES):
        if d.year == 2025:
            add(d, f"Pago anticipo Ganancias período fiscal 2024 (VEP)", [("2.1.2.04", a, 0), ("1.1.1.02", 0, a)])
    paid = sum(ANT_2024) + GAN_RET_2024 + ITF_COMP_2024
    saldo = GAN_2024 - paid
    add(bd(D(2025, 5, 15)), "Pago saldo DDJJ Ganancias sociedades período 2024 (VEP)",
        [("2.1.2.04", saldo, 0), ("1.1.1.02", 0, saldo)])
    for k, (a, d) in enumerate(anticipos(GAN_2024 - GAN_RET_2024 - ITF_COMP_2024, 2025), 1):
        add(d, f"Pago anticipo N° {k} Ganancias período fiscal 2025 (VEP)", [("1.1.3.05", a, 0), ("1.1.1.02", 0, a)])


def anticipos(base, fiscal_year):
    """Ten anticipos: 25 % in June after the close, then 8.33 % monthly until March."""
    amts = [q(base * Decimal("0.25"))] + [q(base * Decimal("0.0833"))] * 9
    dates = [bd(D(*add_months(fiscal_year, 6, k), 13)) for k in range(10)]
    return list(zip(amts, dates))


BANK_FEE_2025 = Decimal("68500")   # account maintenance + transfer package, monthly, updated with CPI quarterly
ITF = Decimal("0.006")


def bank_entries(add, E, period):
    """Impuesto sobre los créditos y débitos (Ley 25.413) and bank fees, from the bank lines already posted."""
    for y, m in period:
        a, b = D(y, m, 1), month_end(y, m)
        cr = sum((ln[1] for e in E if a <= e[0] <= b and not e[1].startswith("Asiento de apertura")
                  for ln in e[2] if ln[0] == "1.1.1.02"), ZERO)
        db = sum((ln[2] for e in E if a <= e[0] <= b for ln in e[2] if ln[0] == "1.1.1.02"), ZERO)
        on_cr, on_db = q(cr * ITF), q(db * ITF)
        comp = q(on_cr * Decimal("0.33"))
        fee = q(BANK_FEE_2025 * factor(y, m))
        add(b, f"Impuesto Ley 25.413 {MESES[m - 1]} {y} (s/ resumen Banco del Plata Austral)",
            [("5.1.2.12", on_cr + on_db - comp, 0), ("1.1.3.06", comp, 0), ("1.1.1.02", 0, on_cr + on_db)])
        add(b, f"Comisiones y gastos bancarios {MESES[m - 1]} {y}", [("5.1.2.13", fee, 0), ("1.1.1.02", 0, fee)])
    overdraft_interest(add, E, period)


OVERDRAFT_LIMIT = Decimal("60000000")   # acuerdo de giro en descubierto, Banco del Plata Austral
OVERDRAFT_TNA = Decimal("0.42")


def overdraft_interest(add, E, period):
    """Interest on the days the current account is overdrawn (posted at month end, debited by the bank)."""
    days = defaultdict(Decimal)
    for e in E:
        for ln in e[2]:
            if ln[0] == "1.1.1.02":
                days[e[0]] += ln[1] - ln[2]
    for y, m in period:
        bal = sum((v for d, v in days.items() if d < D(y, m, 1)), ZERO)
        acc = ZERO
        d = D(y, m, 1)
        while d <= month_end(y, m):
            bal += days.get(d, ZERO)
            if bal < 0:
                assert -bal <= OVERDRAFT_LIMIT, (d, bal)
                acc += -bal * OVERDRAFT_TNA / 365
            d += dt.timedelta(days=1)
        if acc:
            add(month_end(y, m), f"Intereses giro en descubierto {MESES[m - 1]} {y} - Banco del Plata Austral",
                [("5.1.2.14", q(acc), 0), ("1.1.1.02", 0, q(acc))])


def itf_comp(E, year):
    return sum((ln[1] for e in E if e[0].year == year and e[1].startswith("Impuesto Ley 25.413") for ln in e[2]
                if ln[0] == "1.1.3.06"), ZERO)


def year_end_2025(add):
    """Adjustments the accountant posts with the 2025 statements (dated 31/12/2025)."""
    d = D(2025, 12, 31)
    add(d, "Amortizaciones bienes de uso ejercicio 2025 (asiento de ajuste del estudio)",
        [("5.1.2.11", BU["1.2.1.01"][2] + BU["1.2.1.02"][2], 0), ("1.2.1.91", 0, BU["1.2.1.01"][2] + BU["1.2.1.02"][2])])


def pre_tax(E, year):
    tot = ZERO
    for e in E:
        if e[0].year == year:
            for acc, db, cr in e[2]:
                if acc[0] in "45" and acc != "5.1.4.01":
                    tot += cr - db
    return tot


def ganancias_2025(add, E):
    """Provision at 31/12/2025, the 2025 return (May 2026) and the 2026 anticipos."""
    pre = pre_tax(E, 2025)
    tax = gan_soc(pre, 2025)
    add(D(2025, 12, 31), "Provisión Impuesto a las Ganancias ejercicio 2025 (asiento de ajuste del estudio)",
        [("5.1.4.01", tax, 0), ("2.1.2.04", 0, tax)])
    ret = sum((ln[1] for e in E if e[0].year == 2025 for ln in e[2] if ln[0] == "1.1.3.01"), ZERO)
    comp = itf_comp(E, 2025)
    ant = sum(a for a, _ in anticipos(GAN_2024 - GAN_RET_2024 - ITF_COMP_2024, 2025))
    saldo = tax - ret - comp - ant
    lines = [("2.1.2.04", tax, 0), ("1.1.3.01", 0, ret), ("1.1.3.06", 0, comp), ("1.1.3.05", 0, ant)]
    lines.append(("1.1.1.02", 0, saldo) if saldo >= 0 else ("1.1.3.05", -saldo, 0))
    add(bd(D(2026, 5, 14)), "DDJJ Ganancias sociedades período 2025 - pago del saldo (VEP)", lines)
    base26 = max(tax - ret - comp, ZERO)
    for k, (a, d) in enumerate(anticipos(base26, 2026), 1):
        if d <= D(2026, 11, 30):
            add(d, f"Pago anticipo N° {k} Ganancias período fiscal 2026 (VEP)", [("1.1.3.05", a, 0), ("1.1.1.02", 0, a)])
    return dict(pre=pre, tax=tax, ret=ret, comp=comp, ant=ant, saldo=saldo, base26=base26)


# ================================================================== closing figures (for the statements and the minutes)
_CACHE = {}


def journal():
    if "E" not in _CACHE:
        from .sistemas import journal as j
        _CACHE["E"] = j()
    return _CACHE["E"]


def balances(upto, since=None):
    out = defaultdict(Decimal)
    for e in journal():
        if e[0] <= upto and (since is None or e[0] >= since):
            for acc, db, cr in e[2]:
                out[acc] += db - cr
    return out


def cierre_2025():
    """Figures of the 2025 statements, straight from the books (nominal currency, see the auditor's report)."""
    b = balances(D(2025, 12, 31))
    pl = {a: v for a, v in b.items() if a[0] in "45"}
    ventas = -sum(v for a, v in pl.items() if a.startswith("4.1"))
    otros = -sum(v for a, v in pl.items() if a.startswith("4.2"))
    gastos = sum(v for a, v in pl.items() if a.startswith("5") and a != "5.1.4.01")
    gan = pl.get("5.1.4.01", ZERO)
    pre = ventas + otros - gastos
    net = pre - gan
    activo = sum(v for a, v in b.items() if a[0] == "1")
    pasivo = -sum(v for a, v in b.items() if a[0] == "2")
    pn = Decimal(100000) + Decimal(20000) + RNA_2024 + net
    assert q(activo - pasivo - pn) == 0, (activo, pasivo, pn)
    return dict(ventas=ventas, otros=otros, gastos=gastos, pre=pre, gan=gan, net=net, activo=activo, pasivo=pasivo, pn=pn,
                rna_2024=RNA_2024, dist=Decimal(96000000), rna_after=RNA_2024 + net - Decimal(96000000), saldos=b)
