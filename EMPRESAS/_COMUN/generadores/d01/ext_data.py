"""Brote Sur (01), extended plan (ficha §11): the new ground truth and the facts the new documents share.

Pure and deterministic: nothing is written here. sistemas.journal posts the new cash transactions (building fees,
electricity, petty cash), and ext_run writes the tables to _CONTROL/verdad:
- expensas.csv: the 23 monthly building-fee statements of Gorriti 4870, UF 6 (tenant pays the ordinary fees only).
- luz.csv: the 12 bimonthly electricity bills; the service is still in the landlord's name (trap: no VAT credit, not in
  Mis Comprobantes), paid by direct debit from Brote Sur's bank account.
- caja_chica.csv: every petty-cash receipt, and the monthly reimbursement of the imprest fund from the bank.
- bienes_de_uso.csv: the fixed-asset register (ties to Anexo I of the statements).
- art_cuotas.csv, vacaciones.csv, licencias_medicas.csv, ganancias_4ta.csv.
"""
import datetime as dt
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from comun import months, month_end, next_bd, HOL_AR, add_months, cuit as mk_cuit
from .base import R, rows, money, MESES, TAR, PROY, CLI, ORG
from . import fin as F

Q2 = Decimal("0.01")
ZERO = Decimal(0)
Dt = dt.date
PERIOD = months(2025, 1, 2026, 11)


def q(x):
    return Decimal(x).quantize(Q2, ROUND_HALF_UP)


def r100(x):
    return (Decimal(x) / 100).quantize(Decimal(1), ROUND_HALF_UP) * 100


def bd(d):
    return next_bd(d, HOL_AR)


def prev_bd(d):
    while d.weekday() >= 5 or d in HOL_AR:
        d -= dt.timedelta(days=1)
    return d


IPC = {r["mes"]: Decimal(r["indice"]) for r in rows("ipc.csv")}


def cpi(y, m):
    """CPI index relative to January 2025."""
    return IPC[f"{y}-{m:02d}"] / IPC["2025-01"]


# ================================================================== building fees (expensas) — Gorriti 4870, UF 6
CONSORCIO = dict(name="Consorcio de Propietarios Gorriti 4870", cuit=mk_cuit("30", R("consorcio-cuit")),
                 dom="Gorriti 4870, Ciudad Autónoma de Buenos Aires (C1414)", uf="UF 6 - 2° piso (oficina)",
                 coef=Decimal("8.42"))
ADMINISTRADOR = dict(name="Administración Rivas & Ferro", razon="Rivas & Ferro Administraciones S.R.L.",
                     cuit=mk_cuit("30", R("admin-cuit")), rpa="RPA N° 11.482 (Ley 941 CABA)",
                     dom="Av. Córdoba 5711, 4° piso, CABA (C1414)", tel="(011) 4772-6618",
                     mail="expensas@rivasferro.com.ar", banco="Banco del Plata Austral S.A.",
                     cbu="2850590940090223418867", alias="CONSORCIO.GORRITI.4870")
# The consorcio's monthly expenses (gastos of the month before), as shares of the total
EXP_ITEMS = [("Sueldo y cargas sociales del encargado (CCT 589/10)", Decimal("0.405")),
             ("Suplencias y francos", Decimal("0.035")),
             ("Energía eléctrica - espacios comunes", Decimal("0.072")),
             ("Agua y cloacas", Decimal("0.028")),
             ("Mantenimiento de ascensores (abono)", Decimal("0.088")),
             ("Artículos de limpieza", Decimal("0.032")),
             ("Seguro integral del consorcio (cuota)", Decimal("0.048")),
             ("Honorarios de administración", Decimal("0.098")),
             ("Gastos bancarios y de impresión", Decimal("0.016")),
             ("Mantenimiento y reparaciones varias", Decimal("0.083")),
             ("Fondo de reserva", Decimal("0.095"))]
assert sum(x[1] for x in EXP_ITEMS) == 1
# Extraordinary works, owner's cost under the lease (cláusula "Expensas, servicios e impuestos")
EXTRA = {(2025, 4): ("Impermeabilización de terraza - cuota 1 de 4", Decimal(9600000)),
         (2025, 5): ("Impermeabilización de terraza - cuota 2 de 4", Decimal(9600000)),
         (2025, 6): ("Impermeabilización de terraza - cuota 3 de 4", Decimal(9600000)),
         (2025, 7): ("Impermeabilización de terraza - cuota 4 de 4", Decimal(9600000)),
         (2026, 3): ("Pintura de hall y palier - cuota 1 de 3", Decimal(7800000)),
         (2026, 4): ("Pintura de hall y palier - cuota 2 de 3", Decimal(7800000)),
         (2026, 5): ("Pintura de hall y palier - cuota 3 de 3", Decimal(7800000))}
LATE_EXP = (2025, 8)      # paid after the first due date: 3 % surcharge


def _expensas():
    out = []
    for y, m in PERIOD:
        rr = R("expensas", y, m)
        total = q(Decimal(2480000) * cpi(*add_months(y, m, -1)) * Decimal(str(rr.uniform(0.97, 1.04))))
        items, acc = [], ZERO
        for i, (lab, w) in enumerate(EXP_ITEMS):
            v = total - acc if i == len(EXP_ITEMS) - 1 else q(total * w)
            items.append((lab, v))
            acc += v
        ordin = q(total * CONSORCIO["coef"] / 100)
        ex_lab, ex_tot = EXTRA.get((y, m), (None, ZERO))
        extra = q(ex_tot * CONSORCIO["coef"] / 100)
        emis = bd(Dt(y, m, 1) + dt.timedelta(days=rr.randint(1, 3)))
        vto1, vto2 = bd(Dt(y, m, 10)), bd(Dt(y, m, 20))
        if (y, m) == LATE_EXP:
            pago, recargo = vto2 - dt.timedelta(days=1), q(ordin * Decimal("0.03"))
            pago = prev_bd(pago)
        else:
            pago, recargo = prev_bd(vto1 - dt.timedelta(days=rr.randint(0, 4))), ZERO
            pago = max(pago, emis + dt.timedelta(days=1))
            pago = bd(pago)
        out.append(dict(periodo=f"{y}-{m:02d}", gastos_de=f"{add_months(y, m, -1)[0]}-{add_months(y, m, -1)[1]:02d}",
                        emision=emis, vto1=vto1, vto2=vto2, total_consorcio=total, items=items, coef=CONSORCIO["coef"],
                        ordinarias=ordin, extra_concepto=ex_lab or "", extra_consorcio=ex_tot, extraordinarias=extra,
                        recargo=recargo, pago_fecha=pago, pago_importe=ordin + recargo,
                        nro=f"{y % 100:02d}{m:02d}-06"))
    return out


EXPENSAS = _expensas()


# ================================================================== electricity (still in the landlord's name)
DISTRIB = dict(name="Electro Metropolitana Distribuidora S.A.", short="Electro Metropolitana",
               cuit=mk_cuit("30", R("distrib-cuit")), dom="Av. Paseo Colón 1190, CABA (C1063)",
               tel="0800-333-4120", web="www.electrometropolitana.com.ar")
LUZ_CLIENTE = "3-0417-2281-6"
LUZ_TITULAR = "BENEGAS RAUL HERNAN"
LUZ_MEDIDOR = "TM 88213047"
LUZ_TARIFA = "T1-G2 - Pequeñas demandas uso general"
# bimonthly bills: (issue year, month) -> consumption period end
LUZ_MESES = [(2025, 1), (2025, 3), (2025, 5), (2025, 7), (2025, 9), (2025, 11), (2026, 1), (2026, 3), (2026, 5),
             (2026, 7), (2026, 9), (2026, 11)]
SEASON = {1: Decimal("1.32"), 3: Decimal("1.18"), 5: Decimal("0.92"), 7: Decimal("1.12"), 9: Decimal("0.95"),
          11: Decimal("1.06")}


def _luz():
    out = []
    prev_read = 58214
    lect0 = Dt(2024, 11, 12)
    for k, (y, m) in enumerate(LUZ_MESES):
        rr = R("luz", y, m)
        lect1 = Dt(y, m, rr.randint(9, 13))
        kwh = int(Decimal(2280) * SEASON[m] * Decimal(str(rr.uniform(0.94, 1.06))))
        tariff = q(Decimal("118.40") * cpi(y, m) * Decimal("1.08") ** (k // 3))
        fijo = q(Decimal("9840") * cpi(y, m))
        var = q(kwh * tariff)
        energia = fijo + var
        iva = q(energia * Decimal("0.27"))
        mun = q(energia * Decimal("0.06383"))
        ley = q(energia * Decimal("0.006"))
        total = energia + iva + mun + ley
        emis = bd(lect1 + dt.timedelta(days=rr.randint(4, 7)))
        vto = bd(emis + dt.timedelta(days=14))
        out.append(dict(factura=f"0122-{70412233 + k * 61873 + rr.randint(0, 900):08d}", emision=emis, vto=vto,
                        desde=lect0, hasta=lect1, dias=(lect1 - lect0).days, lect_ant=prev_read, lect_act=prev_read + kwh,
                        kwh=kwh, precio_kwh=tariff, cargo_fijo=fijo, cargo_variable=var, iva=iva, contrib_municipal=mun,
                        ley_23681=ley, total=total, debito=vto, cae=f"{75 if emis.year == 2025 else 76}"
                        f"{rr.randint(10 ** 11, 10 ** 12 - 1)}"))
        prev_read += kwh
        lect0 = lect1
    return out


LUZ = _luz()


# ================================================================== petty cash (fondo fijo)
FONDO = {2025: Decimal(185000), 2026: Decimal(300000)}
assert FONDO[2025] == F.CAJA_0
FONDO_UP = Dt(2026, 1, 5)      # imprest fund raised to 300,000 (Política de gastos v2)
TOPE = {2025: Decimal(40000), 2026: Decimal(60000)}   # cap per receipt (Política de gastos, 4.3)
SHOPS = {
    "movilidad": [("Radio Taxi Del Parque", "recibo", "Viaje a {x}"), ("Remises Gorriti", "recibo", "Traslado a {x}"),
                  ("Estacionamiento Playa Thames", "tique", "Estadía {h} h"), ("Taxi (recibo manual)", "recibo", "Viaje a {x}")],
    "cadeteria": [("Cadetería Moto Express Palermo", "factura_c", "Envío de muestras a {x}"),
                  ("Postal Rápida - sucursal Palermo", "tique", "Envío certificado a {x}")],
    "comida": [("Panadería La Espiga de Oro", "tique", "Facturas y medialunas (reunión con {x})"),
               ("Autoservicio Los Hermanos", "tique", "Agua, gaseosas y snacks para rodaje {x}"),
               ("Café Malabia", "factura_b", "Almuerzo de producción ({x})"),
               ("Pizzería El Fortín de Gorriti", "factura_b", "Cena equipo cierre de campaña {x}")],
    "oficina": [("Librería Gurruchaga", "factura_b", "Cartulinas, cinta y marcadores"),
                ("Ferretería Thames 1800", "tique", "Lamparitas LED, cinta doble faz y precintos"),
                ("Fotocopias Palermo Copy", "factura_c", "Impresiones color A3 para presentación {x}"),
                ("Farmacia Plaza Serrano", "tique", "Reposición botiquín de primeros auxilios"),
                ("Distribuidora de Limpieza Palermo", "factura_b", "Lavandina, detergente y rollos de cocina"),
                ("Cerrajería Cabrera", "factura_c", "Copia de llaves oficina (x4)")]}
CAT_ACC = {"movilidad": "5.1.2.17", "comida": "5.1.2.17", "cadeteria": "5.1.2.09", "oficina": "5.1.2.08"}
CAT_LAB = {"movilidad": "Movilidad", "comida": "Refrigerios y comidas de trabajo", "cadeteria": "Cadetería y envíos",
           "oficina": "Gastos de oficina"}
PLACES = ["Lácteos (Córdoba) - Aeroparque", "Grupo Ribera (Nordelta)", "Andina Farma (Munro)", "estudio de fotos Colegiales",
          "Imprenta Gráfica Belgrano", "Rental Luz y Cámara", "Ombú (Avellaneda)", "Café Alfaro", "Sonrisa Norte (Florida)",
          "Hotel Alameda (show-room Palermo)", "escribanía (Av. Santa Fe)", "Banco del Plata Austral (sucursal)"]
BASE_AMT = {"movilidad": (5200, 21000), "cadeteria": (4800, 12500), "comida": (9800, 46000), "oficina": (6400, 38000)}


def _caja():
    out = []
    n = 0
    for y, m in PERIOD:
        rr = R("caja", y, m)
        fondo = FONDO[y]
        k = rr.choice([4, 5, 5, 5, 6, 6]) + (1 if m in (3, 8, 11) else 0)
        days = sorted(rr.sample(range(1, month_end(y, m).day - 1), k))
        spent = ZERO
        for j, day in enumerate(days):
            d = Dt(y, m, day)
            while d.weekday() == 6:
                d -= dt.timedelta(days=1)
            cat = rr.choice(["movilidad", "movilidad", "comida", "comida", "oficina", "oficina", "cadeteria"])
            shop, kind, txt = rr.choice(SHOPS[cat])
            lo, hi = BASE_AMT[cat]
            amt = Decimal(rr.randint(lo, hi)) * cpi(y, m)
            amt = (amt / 10).quantize(Decimal(1), ROUND_HALF_UP) * 10 if kind != "recibo" else r100(amt)
            amt = min(amt, TOPE[y] - Decimal(rr.randint(1, 60)) * 100)       # policy: cap per receipt
            sin = (y, m) in ((2025, 10), (2026, 6)) and j == 0
            if sin:                                                              # policy 4.6: voucher up to 15,000
                amt = r100(Decimal(rr.randint(85, 148)) * 100)
            if spent + amt > fondo * Decimal("0.92"):
                continue
            who = ("bs04" if (y, m) >= (2026, 3) and rr.random() < 0.6 else
                   rr.choice(["bs03", "bs13", "bs15", "bs06", "bs07"]))
            if cat == "comida" and "rodaje" in txt:
                who = "bs13"
            n += 1
            out.append(dict(id=f"CC-{n:04d}", periodo=f"{y}-{m:02d}", fecha=d, comercio=shop, comprobante=kind if not sin
                            else "vale", categoria=cat, cuenta=CAT_ACC[cat],
                            detalle=txt.format(x=rr.choice(PLACES), h=rr.randint(2, 6)), importe=q(amt), responsable=who,
                            sin_comprobante=sin))
            spent += q(amt)
    return out


CAJA = _caja()


def caja_month(y, m):
    return [c for c in CAJA if c["periodo"] == f"{y}-{m:02d}"]


def rendicion_date(y, m):
    return prev_bd(month_end(y, m))


# ================================================================== ART and group life (paid inside the F.931)
ART = dict(name="Resguardo ART S.A.", cuit=mk_cuit("30", R("art-cuit")), contrato="41.877",
           dom="Av. Leandro N. Alem 1050, piso 11, CABA (C1001)", tel="0800-222-7378", web="www.resguardoart.com.ar",
           mail="empresas@resguardoart.com.ar", alta=Dt(2017, 3, 1))
SCVO = dict(name="Vida Austral Compañía de Seguros S.A.", cuit=mk_cuit("30", R("scvo-cuit")), poliza="SCVO-0088.412",
            dom="Tte. Gral. J. D. Perón 646, piso 3, CABA (C1038)")


def art_cuotas():
    """One row per F.931 period (Dec 2024 – Oct 2026): the ART premium is code 312 of the F.931."""
    from . import sueldos as SU
    out = []
    by_per = {r["periodo"]: r for r in rows("cargas_sociales_931.csv")}
    for y, m in SU.periods():
        if F.f931_due(y, m) > F.END_PAY:
            continue
        ss = SU.month_slips(y, m)
        split, total = SU.f931_split(ss)
        lrt = next(v for c, _, v in split if c == "312")
        scvo = next(v for c, _, v in split if c == "028")
        emp = [s for s in ss if s["cat"] != "PAS"]
        pas = [s for s in ss if s["cat"] == "PAS"]
        f931 = by_per[f"{m:02d}/{y}"]
        out.append(dict(periodo=f"{y}-{m:02d}", masa_empleados=sum((s["rem"] for s in emp), ZERO),
                        masa_pasantes=sum((s["rem"] for s in pas), ZERO),
                        capitas=len({s["pid"] for s in emp}), capitas_pasantes=len({s["pid"] for s in pas}),
                        alicuota_empleados="1,80 %", alicuota_pasantes="2,50 %", cuota_art=lrt, scvo=scvo,
                        vep=f931["vep"], pagado=f931["vencimiento"], total_931=money(f931["total"])))
    return out


# ================================================================== fixed assets (Anexo I: 16.45M + 4.98M at origin)
# Straight line, full year in the year of purchase (equipment 5 years, furniture 10 years). No purchases in 2024-2026:
# the cash-flow statements show no investing activity.
#   id, account, description, supplier key, invoice, date, qty, original value, assigned to / location, serial
BU_ITEMS = [
    ("BU-001", "1.2.1.02", "Escritorios bench 160 x 80 con cajonera (x8)", "MOB", "0003-00004127", Dt(2019, 3, 18), 8, "684000.00", "Planta abierta", ""),
    ("BU-002", "1.2.1.02", "Sillas ergonómicas con apoyabrazos (x10)", "MOB", "0003-00004127", Dt(2019, 3, 18), 10, "516000.00", "Planta abierta", ""),
    ("BU-003", "1.2.1.02", "Mesa de reuniones 8 personas + 8 sillas", "MOB", "0003-00006480", Dt(2021, 4, 12), 1, "1140000.00", "Sala de reuniones", ""),
    ("BU-004", "1.2.1.02", "Bibliotecas y guardado bajo (x6)", "MOB", "0003-00006480", Dt(2021, 4, 12), 6, "780000.00", "Planta abierta", ""),
    ("BU-005", "1.2.1.02", "Sillas ergonómicas (x6) - ampliación equipo", "MOB", "0003-00006611", Dt(2021, 8, 23), 6, "660000.00", "Planta abierta", ""),
    ("BU-006", "1.2.1.02", "Living sala creativa (sillón 3 cuerpos, 2 puffs, mesa baja)", "MOB", "0004-00001302", Dt(2023, 9, 4), 1, "1200000.00", "Sala creativa", ""),
    ("BU-007", "1.2.1.01", "Notebook 14\" M1 Pro 16 GB / 512 GB (x6)", "TEC", "0007-00018834", Dt(2021, 11, 9), 6, "4980000.00", "Diseño y cuentas", "C02G{}"),
    ("BU-008", "1.2.1.01", "Notebook 13\" M1 8 GB / 256 GB (x5)", "TEC", "0007-00018834", Dt(2021, 11, 9), 5, "2120000.00", "Cuentas y administración", "FVF{}"),
    ("BU-009", "1.2.1.01", "Monitor 27\" 4K IPS calibrado (x8)", "TEC", "0007-00018835", Dt(2021, 11, 9), 8, "1904000.00", "Diseño", "MN27{}"),
    ("BU-010", "1.2.1.01", "Estación de edición: workstation 32 GB + GPU 12 GB", "IMG", "0002-00009921", Dt(2021, 12, 6), 1, "1356000.00", "Producción audiovisual", "WS-{}"),
    ("BU-011", "1.2.1.01", "Cámara mirrorless full frame + lente 24-70 f2.8", "IMG", "0002-00009922", Dt(2021, 12, 6), 1, "1680000.00", "Producción audiovisual", "CAM{}"),
    ("BU-012", "1.2.1.01", "Servidor NAS 4 bahías + 4 discos 8 TB", "TEC", "0007-00018901", Dt(2021, 12, 14), 1, "670000.00", "Rack", "NAS{}"),
    ("BU-013", "1.2.1.01", "Notebook 14\" M2 Pro 16 GB / 1 TB (x2)", "TEC", "0007-00024410", Dt(2022, 7, 19), 2, "1690000.00", "Diseño", "C02Q{}"),
    ("BU-014", "1.2.1.01", "Tableta gráfica profesional (x2)", "IMG", "0002-00011745", Dt(2022, 7, 26), 2, "430000.00", "Diseño", "TAB{}"),
    ("BU-015", "1.2.1.01", "Impresora láser color multifunción A3", "TEC", "0007-00025102", Dt(2022, 10, 3), 1, "420000.00", "Administración", "IMP{}"),
    ("BU-016", "1.2.1.01", "Notebook 15\" M2 16 GB / 512 GB", "TEC", "0007-00031876", Dt(2023, 10, 17), 1, "1200000.00", "Cuentas", "C02X{}"),
]
BU_SUP = {
    "MOB": dict(name="Equipamientos Corporativos Belgrano S.A.", cuit=mk_cuit("30", R("bu-mob")),
                dom="Av. Cabildo 3044, CABA (C1429)", tag="Mobiliario de oficina · Proyectos llave en mano",
                tel="(011) 4703-2210", color="#3B4A5A", iva="0.21"),
    "TEC": dict(name="Compudata Soluciones S.R.L.", cuit=mk_cuit("30", R("bu-tec")),
                dom="Av. Corrientes 4180, CABA (C1195)", tag="Distribuidor de equipos informáticos y redes",
                tel="(011) 4862-7710", color="#0D47A1", iva="0.105"),
    "IMG": dict(name="ImagenPro Equipamiento S.A.", cuit=mk_cuit("30", R("bu-img")),
                dom="Av. Federico Lacroze 3320, CABA (C1427)", tag="Equipos de foto, video y posproducción",
                tel="(011) 4554-1188", color="#6A1B9A", iva="0.105"),
}
BU_LIFE = {"1.2.1.01": 5, "1.2.1.02": 10}


def _bu():
    out = []
    for iid, acc, desc, sup, nro, d, qty, vo, loc, serial in BU_ITEMS:
        vo = Decimal(vo)
        life = BU_LIFE[acc]
        dep = q(vo / life)
        yrs24 = min(2024 - d.year + 1, life)
        acc24 = q(vo * yrs24 / life)
        d25 = dep if 2025 - d.year < life else ZERO
        d26 = dep if 2026 - d.year < life else ZERO
        sn = serial.format(D_h(iid)) if serial else ""
        out.append(dict(id=iid, cuenta=acc, descripcion=desc, proveedor=BU_SUP[sup]["name"], proveedor_key=sup,
                        factura=f"FA {nro}", fecha_alta=d, cantidad=qty, valor_origen=vo, vida_util=life,
                        amort_acum_2024=acc24, amort_2025=d25, amort_acum_2025=acc24 + d25,
                        neto_2024=vo - acc24, neto_2025=vo - acc24 - d25, amort_2026_proyectada=d26,
                        ubicacion=loc, serie=sn))
    for acc, (name, vo, am, acc0) in F.BU.items():
        its = [x for x in out if x["cuenta"] == acc]
        assert sum(x["valor_origen"] for x in its) == vo, acc
        assert sum(x["amort_acum_2024"] for x in its) == acc0, (acc, sum(x["amort_acum_2024"] for x in its), acc0)
        assert sum(x["amort_2025"] for x in its) == am, acc
    return out


def D_h(*k):
    import hashlib
    return hashlib.sha1("|".join(map(str, k)).encode()).hexdigest()[:6].upper()


BIENES = _bu()


def bu_invoices():
    """The equipment invoices (one PDF each): {invoice: dict(sup, date, items, neto, iva, total, cae)}."""
    inv = {}
    for b in BIENES:
        k = (b["proveedor_key"], b["factura"])
        x = inv.setdefault(k, dict(sup=b["proveedor_key"], nro=b["factura"][3:], fecha=b["fecha_alta"], items=[]))
        x["items"].append(b)
    out = []
    for (sup, f), x in sorted(inv.items(), key=lambda kv: kv[1]["fecha"]):
        rate = Decimal(BU_SUP[sup]["iva"])
        neto = sum(b["valor_origen"] for b in x["items"])
        iva = q(neto * rate)
        rr = R("bu-cae", f)
        out.append(dict(x, neto=neto, iva=iva, total=neto + iva, alicuota=rate,
                        cae=f"{71 + x['fecha'].year - 2019}{rr.randint(10 ** 11, 10 ** 12 - 1)}"))
    return out


# ================================================================== holidays (LCT arts. 150-154)
VAC_STAFF = ["bs03", "bs05", "bs06", "bs07", "bs08", "bs09", "bs10", "bs11", "bs12", "bs13", "bs14", "bs04"]


def lct_days(pid, year):
    """Days for the holiday period of `year` (seniority at 31 December)."""
    h = F.HIRE[pid]
    end = Dt(year, 12, 31)
    yrs = end.year - h.year - ((end.month, end.day) < (h.month, h.day))
    if h.year == year:
        worked = (end - h).days + 1
        if worked < 183:                      # less than half the year: one day every 20 worked
            return max(1, worked // 20 * 1), yrs
    return (14 if yrs < 5 else 21 if yrs < 10 else 28 if yrs < 20 else 35), yrs


def monday_on_or_after(d):
    while d.weekday() != 0 or d in HOL_AR:
        d += dt.timedelta(days=1)
    return d


# Start of each block: (year, pid) -> [(start, days)]. Summer, with a few split blocks agreed in writing.
VAC_PLAN = {
    2025: {"bs03": [(Dt(2026, 1, 12), 21)], "bs05": [(Dt(2026, 1, 5), 14), (Dt(2026, 7, 20), 7)],
           "bs06": [(Dt(2026, 1, 26), 14)], "bs07": [(Dt(2026, 2, 9), 14)], "bs08": [(Dt(2026, 1, 5), 21)],
           "bs09": [(Dt(2026, 2, 2), 21)], "bs10": [(Dt(2026, 2, 23), 14)], "bs11": [(Dt(2026, 1, 19), 14)],
           "bs12": [(Dt(2025, 12, 29), 14)], "bs13": [(Dt(2026, 3, 2), 14)], "bs14": [(Dt(2026, 1, 12), 14)]},
    2026: {"bs03": [(Dt(2027, 1, 11), 21)], "bs05": [(Dt(2027, 1, 4), 21)], "bs06": [(Dt(2027, 1, 25), 14)],
           "bs07": [(Dt(2027, 2, 8), 14)], "bs08": [(Dt(2027, 1, 4), 21)], "bs09": [(Dt(2027, 2, 1), 21)],
           "bs10": [(Dt(2027, 2, 22), 14)], "bs11": [(Dt(2027, 1, 18), 21)], "bs12": [(Dt(2026, 12, 28), 14)],
           "bs13": [(Dt(2027, 3, 1), 21)], "bs14": [(Dt(2027, 1, 11), 14)], "bs04": [(Dt(2027, 2, 15), 14)]},
}
VAC_TRAP = ("bs09", 2025, 14)   # the 2025 schedule still shows Ignacio Vera with 14 days (his 2024 entitlement)


def _vacaciones():
    out = []
    for year, plan in VAC_PLAN.items():
        for pid in VAC_STAFF:
            if pid not in plan:
                continue
            days, yrs = lct_days(pid, year)
            blocks = plan[pid]
            assert sum(b[1] for b in blocks) == days, (pid, year, days, blocks)
            for k, (start, n) in enumerate(blocks):
                assert start.weekday() == 0, (pid, start)
                end = start + dt.timedelta(days=n - 1)
                back = bd(end + dt.timedelta(days=1))
                rr = R("vac-notif", pid, year, k)
                notif = prev_bd(start - dt.timedelta(days=rr.randint(48, 62)))
                sched = days
                if (pid, year) == VAC_TRAP[:2]:
                    sched = VAC_TRAP[2]
                out.append(dict(periodo=year, pid=pid, empleado=ORG[pid]["name"], legajo=F.LEGAJO[pid],
                                ingreso=F.HIRE[pid], antiguedad_anios=yrs, dias_lct=days, bloque=k + 1,
                                bloques=len(blocks), desde=start, hasta=end, reintegro=back, dias_bloque=n,
                                notificacion=notif, dias_cronograma=sched if len(blocks) == 1 else n,
                                acuerdo_fraccionamiento=len(blocks) > 1,
                                fuera_de_temporada=not (start.month >= 10 or start.month <= 4)))
    return out


VACACIONES = _vacaciones()
VAC_SNAPSHOT = Dt(2026, 11, 30)

# Medical leave (enfermedad inculpable, art. 208 LCT): paid as usual, no payslip line
MEDICOS = [("Dra. Silvina Etcheverry", "M.N. 118.204", "Clínica Médica"), ("Dr. Martín Oyarzún", "M.N. 132.877", "Medicina General"),
           ("Dra. Paula Rinaldi", "M.N. 140.311", "Otorrinolaringología"), ("Dr. Gustavo Ferrán", "M.N. 99.452", "Traumatología"),
           ("Dra. Inés Kowalski", "M.N. 151.029", "Clínica Médica")]
CENTROS = ["Centro Médico Palermo Soho", "Policlínico Villa Crespo", "Consultorios Scalabrini Ortiz", "Guardia Sanatorio del Parque"]
DIAG = [("Cuadro gripal / síndrome febril", 2), ("Faringoamigdalitis aguda", 3), ("Gastroenteritis aguda", 2),
        ("Lumbalgia aguda", 4), ("Esguince de tobillo grado I", 5), ("Bronquitis aguda", 4), ("Conjuntivitis", 2),
        ("Migraña con aura", 1)]


def _licencias():
    out = []
    picks = [("bs10", Dt(2025, 3, 17)), ("bs12", Dt(2025, 5, 6)), ("bs07", Dt(2025, 6, 23)), ("bs09", Dt(2025, 7, 14)),
             ("bs13", Dt(2025, 8, 26)), ("bs06", Dt(2025, 9, 29)), ("bs14", Dt(2025, 11, 4)), ("bs11", Dt(2026, 3, 9)),
             ("bs04", Dt(2026, 5, 19)), ("bs10", Dt(2026, 6, 30)), ("bs08", Dt(2026, 8, 11)), ("bs12", Dt(2026, 10, 6))]
    for k, (pid, d) in enumerate(picks):
        rr = R("lic", pid, d)
        diag, days = rr.choice(DIAG)
        spec = ("Traumatología" if diag.startswith(("Lumbalgia", "Esguince")) else
                "Otorrinolaringología" if diag.startswith("Faringo") else None)
        med = rr.choice([m for m in MEDICOS if (m[2] == spec if spec else m[2] in ("Clínica Médica", "Medicina General"))])
        out.append(dict(id=f"LM-{k + 1:02d}", pid=pid, empleado=ORG[pid]["name"], fecha=d, dias=days,
                        hasta=d + dt.timedelta(days=days - 1), diagnostico=diag, medico=med[0], matricula=med[1],
                        especialidad=med[2], centro=rr.choice(CENTROS), formato=rr.choice(["foto", "foto", "scan"])))
    return out


LICENCIAS = _licencias()


# ================================================================== income tax on wages (4ta categoría), fiscal year 2025
# Annual amounts used by the payroll firm for 2025 (art. 30 and art. 94 of the law, as updated for the year).
GNI_2025 = Decimal("3198417.50")
DE_2025 = q(GNI_2025 * Decimal("4.8"))
CONYUGE_2025 = Decimal("3012288.60")
HIJO_2025 = Decimal("1519094.25")
SCALE_2025_T = [Decimal(x) for x in ("1749901.61", "3499803.22", "5249704.83", "7874557.24", "15749114.49",
                                      "23623671.73", "35435507.59", "53153261.38")]
SCALE_RATES = [Decimal(x) for x in ("0.05", "0.09", "0.12", "0.15", "0.19", "0.23", "0.27", "0.31", "0.35")]


def _scale():
    out, lo, fixed = [], ZERO, ZERO
    for hi, rate in zip(SCALE_2025_T + [None], SCALE_RATES):
        out.append((lo, hi, fixed, rate))
        if hi is not None:
            fixed = fixed + (hi - lo) * rate
            lo = hi
    return out


SCALE_2025 = _scale()


def tax_2025(x):
    if x <= 0:
        return ZERO
    for lo, hi, fixed, rate in SCALE_2025:
        if hi is None or x <= hi:
            return q(fixed + (x - lo) * rate)


def inv_tax_2025(t):
    """The net taxable income whose tax is exactly t (to the cent)."""
    for lo, hi, fixed, rate in SCALE_2025:
        top = None if hi is None else fixed + (hi - lo) * rate
        if top is None or t <= top:
            x = q(lo + (t - fixed) / rate)
            while tax_2025(x) < t:
                x += Q2
            while tax_2025(x - Q2) >= t and tax_2025(x) > t:
                x -= Q2
            while tax_2025(x) > t:
                x -= Q2
            assert tax_2025(x) == t, (t, x, tax_2025(x))
            return x


# Family and deductions declared in SiRADIG (F.572 web): (cónyuge, hijos, [(code, concept, detail, annual 2025)])
FAMILY = {"bs03": (False, 1), "bs05": (False, 0), "bs08": (False, 0), "bs09": (True, 1), "bs06": (False, 1),
          "bs07": (True, 0), "bs11": (False, 1), "bs14": (False, 0), "bs13": (True, 2), "bs10": (False, 0),
          "bs12": (False, 0), "bs04": (False, 0)}
F572_STAFF = ["bs03", "bs05", "bs08", "bs09", "bs06", "bs07", "bs11", "bs14", "bs13"]
PREPAGAS = ["Salud Integral Plata S.A.", "Medicina Privada del Sur S.A.", "Cobertura Médica Andes S.A."]
LANDLORDS = [("GARCIA ROXANA BEATRIZ", "27"), ("PELLEGRINI HUGO ALBERTO", "20"), ("DIAZ VELEZ NORMA", "27"),
             ("ROSSI FEDERICO MARTIN", "20"), ("LOMBARDI SUSANA", "27"), ("ACOSTA RAMIRO", "20")]


def _gan4():
    """Fiscal year 2025: the annual settlement (F.1357) of every employee and the deductions (F.572) that explain it."""
    acc = defaultdict(lambda: defaultdict(lambda: ZERO))
    for y, m, kind, ss in F.liquidations(2025, 1, 2025, 12):
        for s in ss:
            if s["cat"] == "PAS":
                continue
            a = acc[s["pid"]]
            a["rem"] += s["rem"]
            a["jub"] += sum(d[3] for d in s["ded"] if d[0] == "0501")
            a["pami"] += sum(d[3] for d in s["ded"] if d[0] == "0502")
            a["os"] += sum(d[3] for d in s["ded"] if d[0] == "0503")
            a["sind"] += s["union"]
            a["ret"] += s["ganancias"]
            if kind == "sac":
                a["sac"] += s["rem"]
    out = {}
    for pid in sorted(acc, key=lambda p: F.LEGAJO[p]):
        a = acc[pid]
        cony, hijos = FAMILY[pid]
        cargas = (CONYUGE_2025 if cony else ZERO) + HIJO_2025 * hijos
        neta = a["rem"] - a["jub"] - a["pami"] - a["os"] - a["sind"]
        before = neta - GNI_2025 - DE_2025 - cargas
        rr = R("f572", pid)
        if a["ret"] > 0:
            x = inv_tax_2025(a["ret"])
            need = before - x
            assert need >= 0, (pid, need)
        else:
            need = max(before, ZERO) + Decimal(rr.randint(50, 300)) * 1000
            x = None
        items = _f572_items(pid, need, neta) if pid in F572_STAFF else []
        ded = sum((i[3] for i in items), ZERO)
        base = before - ded
        tax = tax_2025(base)
        assert tax == a["ret"], (pid, tax, a["ret"])
        out[pid] = dict(pid=pid, empleado=ORG[pid]["name"], legajo=F.LEGAJO[pid], rem=a["rem"], sac=a["sac"],
                        jub=a["jub"], pami=a["pami"], os=a["os"], sind=a["sind"], neta=neta, gni=GNI_2025, de=DE_2025,
                        conyuge=CONYUGE_2025 if cony else ZERO, hijos=hijos, hijos_imp=HIJO_2025 * hijos,
                        f572=items, deducciones_generales=ded, base=max(base, ZERO), impuesto=tax, retenido=a["ret"],
                        saldo=ZERO)
    return out


def _f572_items(pid, need, neta):
    """Split the deductions into what an employee really declares, within the legal caps; the last one takes the exact
    remainder, so the annual tax equals what was withheld."""
    rr = R("f572-items", pid)
    cap5 = q(neta * Decimal("0.05"))
    plan = [("01", "Cuotas médico asistenciales (prepaga)", rr.choice(PREPAGAS),
             min(q(Decimal(rr.randint(70, 120)) * 1000 * 12), cap5), cap5)]
    if pid in ("bs05", "bs13", "bs09", "bs03"):
        plan.append(("02", "Primas de seguro para el caso de muerte", "Vida Austral Cía. de Seguros (póliza individual)",
                     Decimal(rr.choice([312000, 396000, 444000])), Decimal("528000.00")))
    if pid in ("bs13", "bs09", "bs03"):
        plan.append(("07", "Honorarios médicos y paramédicos (40 %)", "Facturas de profesionales informadas en SiRADIG",
                     q(Decimal(rr.randint(160, 420)) * 1000), cap5))
    land = rr.choice(LANDLORDS)
    plan.append(("22", "Alquiler de inmueble destinado a casa habitación (40 %)",
                 f"Locador: {land[0]} - CUIT {mk_cuit(land[1], R('landlord', pid))}", None, GNI_2025))
    items, rest = [], need
    for code, lab, det, amt, cap in plan:
        if rest <= 0:
            break
        v = rest if amt is None else min(amt, rest)
        assert v <= cap, (pid, lab, v, cap)
        items.append((code, lab, det, v))
        rest -= v
    assert rest == 0, (pid, rest)
    return items


GAN4 = _gan4()
