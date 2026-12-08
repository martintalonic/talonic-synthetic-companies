"""Extended plan, HR: ART (policies, monthly premium statements, coverage certificates with a waiver of subrogation for
clients' shoots), mandatory group life insurance, income tax on wages (F.572 web and F.1357), holiday schedules and
notices (LCT art. 154) and medical certificates. Amounts come from the payroll (fin.slip / sueldos.f931_split)."""
import datetime as dt
import os
from collections import defaultdict
from decimal import Decimal

from reportlab.lib import colors
from reportlab.platypus import Spacer, PageBreak

from comun import months, month_end
from . import fin as F
from . import ext_data as X
from . import photo as PH
from .base import D, CUIT, RAZON, DOM, DRIVE, R, fmt_d, MESES, CLI, ORG, PROY, REC, fecha_larga
from .cx_base import RRHH, letterhead, page_fn
from .cx_soc import staff_cuil, staff_dni, VALERIA_DNI
from .contratos import letras
from .ext_contab import reg

mm = D.mm
Dt = dt.date
ZERO = Decimal(0)
ART_DIR = os.path.join(RRHH, "ART y seguro de vida")
G4_DIR = os.path.join(RRHH, "Ganancias 4ta")
VAC_DIR = os.path.join(RRHH, "Vacaciones")
LIC_DIR = os.path.join(VAC_DIR, "Licencias médicas")
S = D.styles(8.6)
ars = lambda x: "$ " + D.num(x)


def P(t, st="j"):
    return D.P(t, st, S, markup=True)


def per(y, m):
    return f"{m:02d}/{y}"


# ================================================================== ART
ART_LH = letterhead("RESGUARDO ART S.A.", f"Aseguradora de Riesgos del Trabajo · {X.ART['dom']} · {X.ART['tel']} · "
                                          f"{X.ART['web']}", color="#00695C", mark="tri")
ART_EMP = [("Razón social", RAZON.upper()), ("CUIT", CUIT), ("Domicilio de explotación", DOM),
           ("Actividad (CIIU)", "731001 - Servicios de publicidad"), ("Contrato de afiliación", f"N° {X.ART['contrato']}"),
           ("Fecha de alta", fmt_d(X.ART["alta"]))]


def staff_at(d):
    """Employees and interns on the payroll at date d."""
    out = [p for p in F.SAL_2025 if F.HIRE[p] <= d and not (p == "bs04" and d < Dt(2026, 3, 2))]
    return sorted(out, key=lambda p: F.LEGAJO[p])


def nomina_rows(pids):
    rows = [["CUIL", "Apellido y nombre", "Tarea", "Alta"]]
    for p in pids:
        rows.append([staff_cuil(p), ORG[p]["name"].upper(), ORG[p]["title_local"],
                     fmt_d(max(F.HIRE[p], X.ART["alta"]))])
    return rows


def art_policy(year):
    start, end = Dt(year, 3, 1), Dt(year + 1, 2, 28)
    emis = Dt(year, 2, 12)
    pids = staff_at(start)
    st = [P(f"<b>CONTRATO DE AFILIACIÓN N° {X.ART['contrato']} - RENOVACIÓN {year}</b>", "h2"),
          P("Condiciones particulares - Ley 24.557 de Riesgos del Trabajo y modificatorias (Leyes 26.773 y 27.348)"),
          Spacer(1, 3 * mm),
          D.kv_table(ART_EMP + [("Vigencia", f"{fmt_d(start)} al {fmt_d(end)} (renovación automática anual)"),
                                ("Fecha de emisión", fmt_d(emis))], [55 * mm, 115 * mm], S=S, grid=True),
          Spacer(1, 4 * mm), P("<b>1. Régimen de alícuotas</b>"),
          D.table([["Concepto", "Alícuota", "Suma fija por trabajador"],
                   ["Personal en relación de dependencia", "1,80 % de la remuneración sujeta a aportes", "$ 0,00"],
                   ["Pasantes (Ley 26.427, art. 14)", "2,50 % de la asignación estímulo", "$ 0,00"]],
                  [70 * mm, 60 * mm, 40 * mm], S=S),
          P("La cuota se calcula sobre la remuneración declarada en el Formulario 931 de cada período, incluido el sueldo "
            "anual complementario, y se ingresa a través del Sistema Único de la Seguridad Social (código 312). La ART "
            "pone a disposición del empleador la liquidación mensual de la cuota en el Portal Empresas."),
          P("<b>2. Nivel de riesgo y prevención.</b> Establecimiento de servicios administrativos y creativos, nivel de riesgo "
            "1. El empleador presentó el Relevamiento General de Riesgos Laborales (RGRL) el "
            f"{fmt_d(Dt(year, 1, 20 + year % 3))}. Visita de asesoramiento en prevención prevista para el segundo trimestre. "
            "Las producciones fotográficas y audiovisuales fuera del establecimiento quedan cubiertas, debiendo el "
            "empleador solicitar con anticipación los certificados de cobertura que requieran terceros."),
          P("<b>3. Prestaciones.</b> En especie: asistencia médica y farmacéutica, prótesis y ortopedia, rehabilitación, "
            "recalificación profesional y servicio funerario. Dinerarias: incapacidad laboral temporaria, permanente "
            "provisoria y definitiva, gran invalidez y muerte, conforme los artículos 13 a 18 de la Ley 24.557 y el artículo "
            "3 de la Ley 26.773."),
          P("<b>4. Denuncia de siniestros.</b> Centro de atención 24 horas: 0800-222-7378. El empleador debe denunciar el "
            "accidente dentro de las 48 horas y derivar al trabajador al prestador más cercano. Prestadores en CABA: Clínica "
            "Resguardo Palermo (Av. Córdoba 4560) y Centro Médico Laboral Microcentro (Tucumán 745)."),
          P("<b>5. Nómina declarada al inicio de la vigencia</b>"),
          D.table(nomina_rows(pids), [30 * mm, 50 * mm, 62 * mm, 26 * mm], S=S, font_size=7.4, zebra=True),
          Spacer(1, 4 * mm),
          P("La nómina se actualiza automáticamente con las altas y bajas informadas en el Sistema de Simplificación "
            "Registral. Las modificaciones de alícuota se notifican con sesenta (60) días de anticipación."),
          Spacer(1, 6 * mm), D.Signature(f"art-pol-{year}", w=44 * mm, h_=12 * mm, color="#00695C"),
          P("Lic. Hernán Gaspari<br/>Gerente Comercial - Resguardo ART S.A.<br/>Documento firmado digitalmente", "n")]
    path = os.path.join(ART_DIR, f"Póliza ART {year} - Resguardo contrato {X.ART['contrato']}.pdf")
    D.build_pdf(path, st, title=f"Contrato {X.ART['contrato']} renovación {year}", author="Resguardo ART",
                creator="Portal Empresas", margins=(22, 22, 30, 20), on_page=ART_LH, page_numbers="Página {p} de {n}")
    return reg(path, "Póliza ART (renovación anual del contrato de afiliación)", emis, f"vigencia {start} a {end}")


ART_NAMES = ["ART cuota {mm}-{yyyy}.pdf", "Resguardo ART - liquidacion {yyyy}-{mm}.pdf", "cuota ART {mes3}{yy}.pdf",
             "Liquidacion cuota ART periodo {mm}{yyyy}.pdf"]


def art_cuota(c):
    y, m = map(int, c["periodo"].split("-"))
    emis = Dt(*F.add_months(y, m, 1), 16)
    rows = [["Concepto", "Base", "Alícuota", "Importe"],
            ["Trabajadores en relación de dependencia (" + str(c["capitas"]) + " cápitas)", ars(c["masa_empleados"]),
             c["alicuota_empleados"], ars(F.q(c["masa_empleados"] * Decimal("0.018")))]]
    if c["capitas_pasantes"]:
        rows.append([f"Pasantes Ley 26.427 ({c['capitas_pasantes']} cápita)", ars(c["masa_pasantes"]), c["alicuota_pasantes"],
                     ars(F.q(c["masa_pasantes"] * Decimal("0.025")))])
    rows.append(["", "", "Cuota del período", ars(c["cuota_art"])])
    st = [P(f"<b>LIQUIDACIÓN DE CUOTA MENSUAL - PERÍODO {per(y, m)}</b>", "h2"),
          P("Documento no válido como factura. La cuota se ingresa con la declaración jurada F.931 (SUSS)."),
          Spacer(1, 2 * mm), D.kv_table(ART_EMP + [("Fecha de emisión", fmt_d(emis))], [55 * mm, 115 * mm], S=S, grid=True),
          Spacer(1, 4 * mm), D.table(rows, [80 * mm, 34 * mm, 26 * mm, 30 * mm], right=(1, 3), S=S, bold_rows=(-1,)),
          Spacer(1, 4 * mm), P("<b>Estado de cuenta corriente del contrato</b>"),
          D.table([["Concepto", "Fecha", "Debe", "Haber", "Saldo"],
                   ["Saldo anterior", "", "", "", "$ 0,00"],
                   [f"Cuota período {per(y, m)}", fmt_d(emis), ars(c["cuota_art"]), "", ars(c["cuota_art"])],
                   [f"Pago SUSS - F.931 VEP {c['vep']}", fmt_d(Dt.fromisoformat(c["pagado"])), "", ars(c["cuota_art"]),
                    "$ 0,00"]],
                  [62 * mm, 24 * mm, 28 * mm, 28 * mm, 28 * mm], right=(2, 3, 4), S=S),
          Spacer(1, 3 * mm),
          P(f"Remuneración total declarada en el F.931 del período: {ars(c['masa_empleados'] + c['masa_pasantes'])}. "
            "La cuota informada coincide con el importe ingresado bajo el código 312 (L.R.T.). Ante diferencias, comunicarse "
            f"con {X.ART['mail']}."),
          P("Seguro Colectivo de Vida Obligatorio (Dto. 1567/74): la prima del período, ingresada con el mismo F.931 "
            f"(código 028), fue de {ars(c['scvo'])} y se liquida a {X.SCVO['name']}.", "s")]
    k = R("artn", c["periodo"]).randrange(len(ART_NAMES))
    name = ART_NAMES[k].format(mm=f"{m:02d}", yyyy=y, yy=str(y)[2:], mes3=MESES[m - 1][:3])
    path = os.path.join(ART_DIR, "Cuotas", name)
    D.build_pdf(path, st, title=f"Liquidación cuota {per(y, m)}", author="Resguardo ART", creator="Portal Empresas",
                margins=(22, 22, 30, 20), on_page=ART_LH)
    return reg(path, "Liquidación mensual de cuota ART", emis, f"período {per(y, m)}", importe=str(c["cuota_art"]))


def cert_events():
    """Shoots and on-site work at clients that asked for an ART certificate with a waiver (no repetición)."""
    from . import cx_serv as V
    ev = []
    for r in REC:
        if r["proveedor"] == "S15" and r["project"]:
            _, _, shoot = V.faro_dates(r)
            ev.append((shoot, PROY[r["project"]]["client"], PROY[r["project"]]["name"], "Rodaje"))
    extra = [(Dt(2025, 5, 14), "R1", "Producción de fotos en planta Córdoba (abono)", "Producción fotográfica"),
             (Dt(2025, 9, 23), "R3", "Registro de obra Ribera Norte torre 2 (abono)", "Visita de obra"),
             (Dt(2026, 2, 26), "R2", "Vendimia 2026 - registro de cosecha", "Producción fotográfica"),
             (Dt(2026, 8, 6), "R3", "Registro de avance de obra Ribera Sur (abono)", "Visita de obra")]
    ev += extra
    seen, out = set(), []
    for d, cl, what, kind in sorted(ev):
        if (cl, d) in seen or cl.startswith("X") or d > Dt(2026, 11, 30):
            continue
        if CLI[cl]["cuit"] is None or CLI[cl]["cuit"] == "":
            continue
        seen.add((cl, d))
        out.append((d, cl, what, kind))
    rr = R("art-cert-pick")
    keep = sorted(rr.sample(out, min(12, len(out))))
    return keep


CREW = {"Rodaje": ["bs13", "bs08", "bs15"], "Producción fotográfica": ["bs13", "bs08", "bs12"], "Visita de obra": ["bs13", "bs12"]}


def art_cert(d, cl, what, kind, k):
    emis = Dt.fromordinal(d.toordinal() - R("artc", cl, d).randint(3, 8))
    while emis.weekday() >= 5:
        emis -= dt.timedelta(days=1)
    owner = CLI[cl]["account_owner"]
    pids = [p for p in CREW[kind] + [owner] if F.HIRE[p] <= d and not (p == "bs15" and d > Dt(2026, 6, 30) and False)]
    pids = sorted(set(pids), key=lambda p: F.LEGAJO[p])
    from .base import CLI_DOM
    num = f"CNR-{emis.year}-{R('artcn', cl, d).randint(10000, 99999)}"
    st = [P("<b>CERTIFICADO DE COBERTURA CON CLÁUSULA DE NO REPETICIÓN</b>", "h2"), P(f"Certificado N° {num}"),
          Spacer(1, 3 * mm),
          P(f"Resguardo ART S.A. certifica que la empresa <b>{RAZON.upper()}</b>, CUIT {CUIT}, se encuentra afiliada bajo el "
            f"contrato N° {X.ART['contrato']}, vigente a la fecha, con cobertura para el personal que se detalla, en los términos "
            "de la Ley 24.557 y sus modificatorias."),
          D.table(nomina_rows(pids), [30 * mm, 50 * mm, 62 * mm, 26 * mm], S=S, font_size=7.6),
          Spacer(1, 3 * mm),
          P(f"<b>Cláusula de no repetición.</b> Resguardo ART S.A. renuncia en forma expresa a iniciar toda acción de repetición "
            f"o de regreso contra <b>{CLI[cl]['legal_name'].upper()}</b>, CUIT {CLI[cl]['cuit']}, sus funcionarios, "
            "empleados u obreros, bien sea con fundamento en el artículo 39, inciso 5, de la Ley 24.557 o en cualquier otra "
            "norma jurídica, con motivo de las prestaciones en especie o dinerarias que se vea obligada a otorgar o abonar al "
            f"personal dependiente o ex dependiente de {RAZON.upper()} alcanzado por la cobertura de la presente póliza, por "
            "accidentes del trabajo o enfermedades profesionales sufridos o contraídos por el hecho o en ocasión del trabajo o "
            "en el trayecto entre el domicilio del trabajador y el lugar de trabajo."),
          P(f"<b>Tarea y lugar:</b> {what} ({kind.lower()}), {fmt_d(d)}. Domicilio del comitente: {CLI_DOM[cl]}."),
          P(f"<b>Vigencia del certificado:</b> desde {fmt_d(emis)} hasta {fmt_d(emis + dt.timedelta(days=30))}. Este "
            "certificado no modifica las condiciones del contrato de afiliación y caduca automáticamente ante la extinción del "
            "contrato por cualquier causa."),
          Spacer(1, 5 * mm), D.Signature(f"artcert{k}", w=40 * mm, h_=11 * mm, color="#00695C"),
          P("Departamento de Emisión - Resguardo ART S.A.<br/>Emitido a solicitud del empleador desde el Portal Empresas", "n")]
    nm = {0: "Certificado ART no repeticion {c} {d}.pdf", 1: "cert ART + clausula {c} ({d}).pdf",
          2: "Certificado cobertura ART con no repetición - {c} {m}.pdf"}[k % 3]
    short = CLI[cl]["trade_name"].replace("Distribuidora ", "").replace("Laboratorios ", "")
    path = os.path.join(ART_DIR, "Certificados no repeticion", nm.format(c=short, d=d.strftime("%d-%m-%y"),
                                                                         m=f"{MESES[d.month - 1][:3]}-{d.year}"))
    D.build_pdf(path, st, title=num, author="Resguardo ART", creator="Portal Empresas", margins=(22, 22, 30, 20),
                on_page=ART_LH)
    return reg(path, "Certificado de cobertura ART con cláusula de no repetición", emis, f"{cl} {what}",
               cliente=cl, evento=d.isoformat())


SCVO_LH = letterhead("VIDA AUSTRAL COMPAÑÍA DE SEGUROS S.A.", f"Seguros de personas · {X.SCVO['dom']} · Inscripta en la "
                                                               "Superintendencia de Seguros de la Nación", color="#283593")


def scvo_doc(year):
    emis = Dt(year, 1, 14)
    pids = [p for p in staff_at(Dt(year, 1, 2)) if F.CAT[p] != "PAS"]
    cuotas = [c for c in X.art_cuotas() if c["periodo"][:4] == str(year - 1) and Dt.fromisoformat(c["pagado"]) < emis]
    rows = [["Período", "Prima ingresada (F.931, cód. 028)", "Fecha de pago"]] + \
        [[c["periodo"][5:] + "/" + c["periodo"][:4], ars(c["scvo"]), fmt_d(Dt.fromisoformat(c["pagado"]))] for c in cuotas]
    st = [P("<b>SEGURO COLECTIVO DE VIDA OBLIGATORIO - Decreto 1567/74</b>", "h2"),
          P(f"Póliza N° {X.SCVO['poliza']} - Certificado de cobertura {year}"), Spacer(1, 3 * mm),
          D.kv_table([("Tomador", RAZON.upper()), ("CUIT", CUIT), ("Domicilio", DOM),
                      ("Vigencia", f"01/01/{year} al 31/12/{year} (renovación automática)"), ("Emisión", fmt_d(emis)),
                      ("Capital asegurado", "Uniforme por persona, según el valor fijado por la Superintendencia de Seguros "
                                            "de la Nación para el seguro de vida obligatorio"),
                      ("Forma de pago", "Prima mensual ingresada con el F.931 (código 028); la compañía la percibe del SUSS")],
                     [45 * mm, 125 * mm], S=S, grid=True),
          Spacer(1, 4 * mm), P("<b>Personal asegurado al inicio de la vigencia</b>"),
          D.table(nomina_rows(pids), [30 * mm, 50 * mm, 62 * mm, 26 * mm], S=S, font_size=7.4, zebra=True),
          Spacer(1, 3 * mm),
          P("Están comprendidos todos los trabajadores en relación de dependencia del tomador, cualquiera sea su edad, desde "
            "el primer día de trabajo. Los beneficiarios son los designados por el asegurado en el formulario de designación "
            "de beneficiarios; en su defecto, los herederos legales. La cobertura es independiente del seguro de vida previsto "
            "en el convenio colectivo de trabajo aplicable."),
          P(f"<b>Primas ingresadas por los períodos {year - 1}</b> (según F.931 presentados a la fecha de emisión)"),
          D.table(rows, [40 * mm, 70 * mm, 40 * mm], right=(1,), S=S, font_size=7.6) if len(rows) > 1 else Spacer(1, 1),
          Spacer(1, 5 * mm), D.Signature(f"scvo{year}", w=40 * mm, h_=11 * mm, color="#283593"),
          P("Gerencia Técnica Vida Colectivo - Vida Austral Compañía de Seguros S.A.", "n")]
    path = os.path.join(ART_DIR, f"Seguro de vida obligatorio {year}.pdf")
    D.build_pdf(path, st, title=f"SCVO {year}", author="Vida Austral", creator="Emisión Vida Colectivo",
                margins=(22, 22, 30, 20), on_page=SCVO_LH, page_numbers="Página {p} de {n}")
    return reg(path, "Seguro colectivo de vida obligatorio (certificado y nómina)", emis, f"año {year}")


# ================================================================== income tax on wages: F.572 web and F.1357
BARRIOS = [("Av. Scalabrini Ortiz 1550, 7° A", "C1414"), ("Juan Ramírez de Velasco 845, 3° B", "C1414"),
           ("Av. Corrientes 5320, 9° C", "C1414"), ("Lambaré 1012, PB 2", "C1414"), ("Av. Díaz Vélez 4860, 6° A", "C1405"),
           ("Gurruchaga 260, 2° D", "C1414"), ("Av. Forest 1402, 11° B", "C1427"), ("Acevedo 715, 4° A", "C1414"),
           ("Céspedes 3121, 5° F", "C1426"), ("Bonpland 2240, 1° C", "C1425"), ("Av. Rivadavia 5833, 8° B", "C1406"),
           ("Juan B. Justo 4021, 3° A", "C1414"), ("Aráoz 1180, 7° D", "C1414")]


def home(pid):
    a, cp = BARRIOS[sorted(F.SAL_2025).index(pid) % len(BARRIOS)]
    return f"{a}, Ciudad Autónoma de Buenos Aires ({cp})"


def kid_cuil(pid, k):
    from comun import cuit as mk
    import random
    rr = random.Random(f"kid-{pid}-{k}")
    while True:
        dni = rr.randint(52000000, 58900000)
        pref = rr.choice(["20", "27"])
        body = f"{pref}{dni:08d}"
        w = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
        r = 11 - sum(int(a) * b for a, b in zip(body, w)) % 11
        if r != 10:
            return f"{body[:2]}-{body[2:]}-{0 if r == 11 else r}"


FAM_NAMES = {"bs03": ["Tomás"], "bs09": ["Ana Laura (cónyuge)", "Benjamín"], "bs13": ["Mariela (cónyuge)", "Lola", "Santino"],
             "bs07": ["Victoria (cónyuge)"], "bs06": ["Olivia"], "bs11": ["Joaquín"], "bs05": [], "bs08": [], "bs14": []}
SIRADIG_LH = letterhead("ARCA - SiRADIG Trabajador", "Formulario 572 Web · Régimen de retención del impuesto a las ganancias "
                                                     "4ta. categoría (RG 4003)", color="#0B3D91")


def f572(pid, year):
    g = X.GAN4[pid]
    cuil = staff_cuil(pid)
    name = ORG[pid]["name"]
    last, first = name.split()[-1].upper(), " ".join(name.split()[:-1]).upper()
    scale = Decimal(1) if year == 2025 else Decimal("1.28") * Decimal(11) / 12
    pres = Dt(year, 3, 10 + F.LEGAJO[pid] % 12) if year == 2025 else Dt(year, 4, 6 + F.LEGAJO[pid] % 14)
    while pres.weekday() >= 5:
        pres += dt.timedelta(days=1)
    nro = 1 if year == 2025 else 2 + F.LEGAJO[pid] % 3
    cony, hijos = X.FAMILY[pid]
    fam = [["Parentesco", "Apellido y nombre", "CUIL", "Desde", "Hasta", "% deducción"]]
    names = FAM_NAMES.get(pid, [])
    k = 0
    if cony:
        fam.append(["Cónyuge", f"{last} {names[0].split(' (')[0].upper()}" if names else "-", kid_cuil(pid, "c"),
                    f"01/{year}", f"12/{year}", "100 %"])
        k = 1
    for h in range(hijos):
        nm = names[k + h] if k + h < len(names) else f"Hijo/a {h + 1}"
        fam.append(["Hijo/a menor de 18 años", f"{last} {nm.upper()}", kid_cuil(pid, h), f"01/{year}", f"12/{year}", "50 %"])
    ded = [["Tipo de deducción", "Detalle / prestador", "Período", "Monto"]]
    total = ZERO
    for code, lab, det, amt in g["f572"]:
        v = F.q(amt * scale)
        total += v
        ded.append([f"{code} - {lab}", det, f"01 a {'12' if year == 2025 else '11'}/{year}", ars(v)])
    ded.append(["", "", "Total deducciones", ars(total)])
    st = [P(f"<b>F.572 WEB - PERÍODO FISCAL {year}</b>", "h2"),
          P(f"Presentación N° {nro} - Fecha y hora: {fmt_d(pres)} {9 + F.LEGAJO[pid] % 9:02d}:{(F.LEGAJO[pid] * 7) % 60:02d} - "
            f"Transacción {R('sir', pid, year).randint(10 ** 9, 10 ** 10 - 1)}"),
          Spacer(1, 2 * mm), P("<b>1. Datos del trabajador</b>"),
          D.kv_table([("CUIL", cuil), ("Apellido y nombre", f"{last} {first}"), ("Domicilio", home(pid))],
                     [45 * mm, 125 * mm], S=S, grid=True),
          P("<b>2. Empleadores</b>"),
          D.table([["CUIT", "Denominación", "Agente de retención", "Desde"],
                   [CUIT, RAZON.upper(), "Sí", fmt_d(F.HIRE[pid])]], [32 * mm, 80 * mm, 30 * mm, 28 * mm], S=S),
          P("<b>3. Cargas de familia</b>"),
          D.table(fam, [32 * mm, 48 * mm, 30 * mm, 18 * mm, 18 * mm, 22 * mm], S=S, font_size=7.4) if len(fam) > 1
          else P("No informa cargas de familia."),
          P("<b>4. Deducciones y desgravaciones</b>"),
          D.table(ded, [62 * mm, 62 * mm, 22 * mm, 24 * mm], right=(3,), S=S, font_size=7.4, bold_rows=(-1,)),
          P("<b>5. Ganancias liquidadas en otros empleos / beneficios:</b> no informa. <b>6. Retenciones, percepciones y "
            "pagos a cuenta:</b> no informa."),
          Spacer(1, 3 * mm),
          P("El trabajador declara bajo juramento que los datos consignados son correctos y completos. La presentación fue "
            "enviada al empleador (agente de retención) por SiRADIG.", "s")]
    nm = f"F.572 {name} {year}.pdf" if R("f572n", pid, year).random() < 0.6 else f"572 web {last.lower()} {year}.pdf"
    path = os.path.join(G4_DIR, str(year), nm)
    D.build_pdf(path, st, title=f"F572 Web {cuil} {year}", author="ARCA", creator="SiRADIG", margins=(20, 20, 30, 18),
                on_page=SIRADIG_LH)
    return reg(path, "F.572 web (SiRADIG) - deducciones del trabajador", pres, f"{name} {year}", importe=str(total))


def f1357(pid):
    g = X.GAN4[pid]
    cuil = staff_cuil(pid)
    name = ORG[pid]["name"]
    emis = Dt(2026, 6, 12)
    ded_gen = [["Aportes jubilatorios (SIPA) y Ley 19.032", g["jub"] + g["pami"]], ["Aportes a obras sociales", g["os"]],
               ["Cuota sindical y aportes sindicales", g["sind"]]]
    for code, lab, det, amt in g["f572"]:
        ded_gen.append([lab, amt])
    rows = [["Concepto", "Importe"], ["Remuneración bruta (incluye S.A.C.)", ars(g["rem"])],
            ["   de la cual S.A.C.", ars(g["sac"])], ["Remuneraciones exentas o no alcanzadas", "$ 0,00"]]
    rows += [[f"Menos: {a}", ars(-b)] for a, b in ded_gen]
    gn = g["rem"] - sum(b for _, b in ded_gen)
    rows += [["Ganancia neta", ars(gn)], ["Menos: ganancia no imponible (art. 30 inc. a)", ars(-g["gni"])],
             ["Menos: deducción especial (art. 30 inc. c, ap. 2)", ars(-g["de"])]]
    if g["conyuge"]:
        rows.append(["Menos: cónyuge / unido convivencial", ars(-g["conyuge"])])
    if g["hijos"]:
        rows.append([f"Menos: hijos ({g['hijos']})", ars(-g["hijos_imp"])])
    base = gn - g["gni"] - g["de"] - g["conyuge"] - g["hijos_imp"]
    assert F.q(max(base, ZERO)) == g["base"], (pid, base, g["base"])
    rows += [["Ganancia neta sujeta a impuesto", ars(max(base, ZERO))], ["Impuesto determinado (art. 94)", ars(g["impuesto"])],
             ["Retenciones efectuadas en el período", ars(g["retenido"])], ["Saldo", "$ 0,00"]]
    alic = "-"
    if g["base"] > 0:
        for lo, hi, fixed, rate in X.SCALE_2025:
            if hi is None or g["base"] <= hi:
                alic = f"{D.num(rate * 100, 0)} %"
                break
    st = [P("<b>LIQUIDACIÓN DE IMPUESTO A LAS GANANCIAS - 4TA. CATEGORÍA RELACIÓN DE DEPENDENCIA</b>", "h2"),
          P("Formulario 1357 - Período fiscal 2025 - Tipo de presentación: ANUAL"), Spacer(1, 2 * mm),
          D.kv_table([("Agente de retención", f"{RAZON.upper()} - CUIT {CUIT}"), ("Beneficiario", f"{name.upper()} - CUIL {cuil}"),
                      ("Legajo", str(F.LEGAJO[pid])), ("Período", "01/01/2025 al 31/12/2025"),
                      ("Fecha de liquidación", fmt_d(emis)), ("Alícuota marginal aplicable", alic)],
                     [55 * mm, 115 * mm], S=S, grid=True),
          Spacer(1, 3 * mm), D.table(rows, [120 * mm, 50 * mm], right=(1,), S=S, font_size=7.8,
                                     bold_rows=tuple(i for i, r in enumerate(rows) if r[0].startswith(("Ganancia", "Impuesto", "Saldo")))),
          Spacer(1, 3 * mm),
          P("Liquidación practicada por el agente de retención sobre la base de las remuneraciones abonadas y de las "
            "deducciones informadas por el beneficiario mediante el F.572 web (SiRADIG). Montos del período fiscal 2025 según "
            "la tabla de deducciones y la escala del art. 94 vigentes, publicadas por ARCA.", "s"),
          Spacer(1, 6 * mm),
          D.table([[D.Signature(f"1357-{pid}", w=38 * mm, h_=10 * mm), D.Signature(f"1357b-{pid}", w=38 * mm, h_=10 * mm,
                                                                                   color="#202020")],
                   ["Firma del agente de retención (Carolina Méndez p/ Brote Sur)", f"Recibí copia: {name}"]],
                  [85 * mm, 85 * mm], header=False, grid=False, S=S)]
    nm = f"F.1357 {name} 2025.pdf" if R("f1357n", pid).random() < 0.7 else f"1357 anual 2025 - legajo {F.LEGAJO[pid]}.pdf"
    path = os.path.join(G4_DIR, "2025", nm)
    D.build_pdf(path, st, title=f"F1357 {cuil} 2025", author="LiquiSueldos 9 - Sarmiento & Galván",
                creator="LiquiSueldos 9", margins=(20, 20, 18, 18))
    return reg(path, "F.1357 - liquidación anual de Ganancias 4ta categoría", emis, f"{name} 2025",
               importe=str(g["impuesto"]))


# ================================================================== holidays
def cronograma(year):
    rows = [[f"Cronograma de vacaciones - período {year}"], [f"{RAZON} - preparado por Administración"], [],
            ["Legajo", "Empleado", "Fecha de ingreso", "Antigüedad al 31/12", "Días (LCT art. 150)", "Desde", "Hasta",
             "Reintegro", "Notificado", "Estado", "Observaciones"]]
    for v in sorted([v for v in X.VACACIONES if v["periodo"] == year], key=lambda v: (v["legajo"], v["bloque"])):
        notif = v["notificacion"] if v["notificacion"] <= X.VAC_SNAPSHOT else None
        snap = Dt(2025, 10, 31) if year == 2025 else Dt(2026, 11, 27)
        if year == 2025:
            estado = "Gozadas" if v["hasta"] < Dt(2026, 11, 30) else "Programadas"
        else:
            estado = "Notificadas" if notif else "A notificar"
        obs = []
        if v["bloques"] > 1:
            obs.append(f"Fraccionadas en {v['bloques']} (acuerdo firmado); bloque {v['bloque']}")
        if v["legajo"] == 24:
            obs.append("Ingreso 02/03/2026: 14 días (más de medio año trabajado)")
        rows.append([v["legajo"], v["empleado"], v["ingreso"], f"{v['antiguedad_anios']} años",
                     v["dias_cronograma"] if v["bloques"] == 1 else v["dias_bloque"], v["desde"], v["hasta"], v["reintegro"],
                     notif, estado, "; ".join(obs)])
    # weekly calendar
    first = min(v["desde"] for v in X.VACACIONES if v["periodo"] == year)
    first -= dt.timedelta(days=first.weekday())
    weeks = [first + dt.timedelta(days=7 * k) for k in range(16)]
    cal = [["Empleado"] + [w.strftime("%d/%m") for w in weeks]]
    for pid in X.VAC_STAFF:
        vs = [v for v in X.VACACIONES if v["periodo"] == year and v["pid"] == pid]
        if not vs:
            continue
        line = [ORG[pid]["name"]]
        for w in weeks:
            on = any(v["desde"] <= w + dt.timedelta(days=3) <= v["hasta"] for v in vs)
            line.append("V" if on else "")
        cal.append(line)
    when = dt.datetime(2025, 10, 24, 12, 10) if year == 2025 else dt.datetime(2026, 11, 27, 16, 45)
    path = os.path.join(VAC_DIR, f"Cronograma vacaciones {year}.xlsx")
    D.xlsx(path, [{"name": f"Vacaciones {year}", "rows": rows, "bold_rows": [0, 3], "freeze": "C5", "widths": {"B": 22, "K": 52},
                   "formats": {2: "DD/MM/YYYY", 5: "DD/MM/YYYY", 6: "DD/MM/YYYY", 7: "DD/MM/YYYY", 8: "DD/MM/YYYY"}},
                  {"name": "Calendario", "rows": cal, "widths": {"A": 22}}],
           creator="Carolina Méndez" if year == 2025 else "Luciano Ferreyra", when=when)
    return reg(path, "Cronograma de vacaciones", when.date(), f"período {year}")


def notificacion(v):
    pid = v["pid"]
    name = v["empleado"]
    st = [Spacer(1, 6 * mm), P(f"Ciudad Autónoma de Buenos Aires, {fecha_larga(v['notificacion'])}", "r"), Spacer(1, 6 * mm),
          P(f"Sr./Sra. {name}<br/>Legajo N° {v['legajo']} - CUIL {staff_cuil(pid)}<br/>Presente", "n"), Spacer(1, 4 * mm),
          P("<b>Ref.: Notificación de vacaciones anuales - período " + str(v["periodo"]) + "</b>", "n"), Spacer(1, 3 * mm),
          P("De nuestra consideración:")]
    if v["bloques"] == 1:
        st.append(P(f"Por medio de la presente le notificamos, conforme lo dispuesto por el artículo 154 de la Ley de Contrato "
                    f"de Trabajo, que gozará de su licencia anual ordinaria correspondiente al período {v['periodo']}, de "
                    f"{letras(v['dias_bloque'])} ({v['dias_bloque']}) días corridos, desde el día lunes "
                    f"{fmt_d(v['desde'])} hasta el día {fmt_d(v['hasta'])} inclusive, debiendo reintegrarse a sus tareas el "
                    f"día {fmt_d(v['reintegro'])}."))
    else:
        st.append(P(f"Por medio de la presente le notificamos, conforme lo dispuesto por el artículo 154 de la Ley de Contrato "
                    f"de Trabajo y el acuerdo de fraccionamiento suscripto oportunamente, que gozará de la fracción N° "
                    f"{v['bloque']} de su licencia anual ordinaria correspondiente al período {v['periodo']} (total: "
                    f"{v['dias_lct']} días), de {letras(v['dias_bloque'])} ({v['dias_bloque']}) días corridos, desde el día "
                    f"lunes {fmt_d(v['desde'])} hasta el día {fmt_d(v['hasta'])} inclusive, debiendo reintegrarse a sus "
                    f"tareas el día {fmt_d(v['reintegro'])}."))
    st += [P(f"Según su antigüedad al 31 de diciembre de {v['periodo']} ({v['antiguedad_anios']} años), le corresponden "
             f"{v['dias_lct']} días de vacaciones (artículo 150 LCT). La retribución de las vacaciones se abonará al comienzo "
             "de las mismas, conforme el artículo 155 de la LCT."),
           P("Sin otro particular, saludamos a usted atentamente."), Spacer(1, 8 * mm),
           D.table([[D.Signature(f"vacvp{pid}{v['periodo']}{v['bloque']}", w=40 * mm, h_=11 * mm),
                     D.Signature(f"vacemp{pid}{v['periodo']}{v['bloque']}", w=40 * mm, h_=11 * mm, color="#202020")],
                    [f"Valeria Ponce - Socia gerente\n{RAZON}",
                     f"Notificado/a: {name}\nFecha: {fmt_d(v['notificacion'])}"]],
                   [85 * mm, 85 * mm], header=False, grid=False, S=S)]
    first = name.split()[0]
    k = R("vacn", pid, v["periodo"], v["bloque"]).randrange(3)
    nm = [f"Notificación vacaciones {name} {v['periodo']}.pdf", f"notif vacaciones {first} {v['periodo']}.pdf",
          f"Vacaciones {v['periodo']} - {name} (firmada).pdf"][k]
    if v["bloques"] > 1:
        nm = nm.replace(".pdf", f" - fraccion {v['bloque']}.pdf")
    path = os.path.join(VAC_DIR, "Notificaciones", str(v["periodo"]), nm)
    from .cx_base import bs_letterhead
    D.scan_story(path, st, seed=f"vac{pid}{v['periodo']}{v['bloque']}", when=v["notificacion"] + dt.timedelta(days=1),
                 margins=(25, 22, 28, 22), on_page=bs_letterhead)
    return reg(path, "Notificación de vacaciones (art. 154 LCT) firmada", v["notificacion"],
               f"{name} {v['periodo']} bloque {v['bloque']}: {v['dias_bloque']} días desde {v['desde']}")


def certificado_medico(lm, k):
    pid = lm["pid"]
    S2 = D.styles(11, "Times")
    st = [D.P(lm["centro"].upper(), "h2", S2), D.P("Consultorios externos · Turnos (011) 4831-" + str(2000 + k * 137)[-4:], "s", S2),
          Spacer(1, 8 * mm), D.P("CERTIFICADO MÉDICO", "b", S2), Spacer(1, 4 * mm),
          D.P(f"Certifico que {lm['empleado']}, DNI {staff_dni(pid)}, fue asistido/a en la fecha por {lm['diagnostico'].lower()}, "
              f"debiendo guardar reposo laboral por {'un' if lm['dias'] == 1 else letras(lm['dias'])} ({lm['dias']}) "
              f"{'día' if lm['dias'] == 1 else 'días'} a partir del "
              f"{fmt_d(lm['fecha'])}, inclusive.", "j", S2),
          D.P("Se extiende el presente a pedido del interesado/a para ser presentado ante quien corresponda.", "j", S2),
          Spacer(1, 3 * mm), D.P(f"Buenos Aires, {fmt_d(lm['fecha'])}", "n", S2), Spacer(1, 10 * mm),
          D.Signature(f"med{k}", w=44 * mm, h_=13 * mm, color="#1A237E"),
          D.Stamp([lm["medico"].upper(), lm["especialidad"], lm["matricula"]], seed=f"medst{k}", w=58 * mm, h_=18 * mm,
                  color="#1A237E")]
    first = lm["empleado"].split()[0]
    d = lm["fecha"]
    if lm["formato"] == "foto":
        nm = [f"Certificado médico {lm['empleado']} {d.strftime('%d-%m-%Y')}.jpg",
              f"WhatsApp Image {d.isoformat()} at {9 + k % 9:02d}.{(k * 13) % 60:02d}.{(k * 29) % 60:02d}.jpeg",
              f"certificado {first.lower()} {d.strftime('%d%m')}.jpg"][k % 3]
        path = os.path.join(LIC_DIR, nm)
        PH.photo_story(path, st, seed=f"lic{k}", when=d, dpi=80, pagesize=(148 * mm, 210 * mm), margins=(16, 16, 16, 16))
    else:
        nm = f"Certificado médico {lm['empleado']} {d.strftime('%d-%m-%Y')}.pdf"
        path = os.path.join(LIC_DIR, nm)
        D.scan_story(path, st, seed=f"lic{k}", when=d + dt.timedelta(days=1), margins=(18, 18, 18, 18),
                     pagesize=(148 * mm, 210 * mm))
    return reg(path, "Certificado médico (licencia por enfermedad, art. 208 LCT)", d,
               f"{lm['empleado']} {lm['dias']} días desde {d}")


def run(samples=False):
    out = []
    for y in (2025, 2026):
        out.append(art_policy(y))
        out.append(scvo_doc(y))
    cuotas = X.art_cuotas()
    for c in (cuotas[:1] if samples else cuotas):
        out.append(art_cuota(c))
    evs = cert_events()
    for k, e in enumerate(evs[:1] if samples else evs):
        out.append(art_cert(*e, k))
    for pid in X.GAN4:
        if samples and pid != "bs05":
            continue
        out.append(f1357(pid))
    for pid in X.F572_STAFF:
        if samples and pid != "bs05":
            continue
        for y in (2025, 2026):
            out.append(f572(pid, y))
    for y in (2025, 2026):
        out.append(cronograma(y))
    vs = [v for v in X.VACACIONES if v["notificacion"] <= X.VAC_SNAPSHOT]
    for v in (vs[:1] if samples else vs):
        out.append(notificacion(v))
    for k, lm in enumerate(X.LICENCIAS):
        if samples and k > 1:
            continue
        out.append(certificado_medico(lm, k))
    return out
