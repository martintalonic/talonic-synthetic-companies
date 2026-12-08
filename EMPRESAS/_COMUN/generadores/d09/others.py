"""Lindqvist UK's OneDrive (customer framework agreement with Ashworth, warehouse lease, board minutes) and Spain's
corporate PDFs (minutes of the shareholders' meeting, annual accounts FY 2025/26)."""
import datetime as dt
from decimal import Decimal

from .base import D, V, CO, Out, F_UK, F_ES, n_en, n_es, d_uk, d_es, q, Z, reg, ic_name, R, SIMON, AMY, JOHAN, KARIN, JAVIER, CARMEN, MESES
from . import contract
from .contract import SC


def ashworth():
    c = next(c for c in V.CUSTOMERS if c["group_key"] == "ASHWORTH")
    cl = [("Scope", ["Lindqvist UK Ltd (\"the Supplier\") supplies Ashworth Food Systems Ltd (\"the Customer\") with bearings, power "
                     "transmission, pneumatic and hydraulic components and maintenance consumables for the Customer's plants in Bury and Wigan."]),
          ("Prices", ["The prices in Schedule 1 (1,140 lines) are fixed from 1 April 2025 until 31 March 2027. No price increase, surcharge "
                      "or currency adjustment may be applied during this period, whatever the change in the Supplier's own costs.",
                      "From 1 April 2027 prices may be reviewed once a year with ninety (90) days' written notice."]),
          ("Volume", ["The Customer expects to purchase approximately GBP 5.5 million a year. There is no minimum purchase obligation."]),
          ("Delivery and service", ["Next-day delivery for stocked items ordered before 4 pm; a vending machine for consumables at each plant; "
                                    "monthly stock review with the Customer's maintenance planners."]),
          ("Invoicing and payment", ["Weekly consolidated invoices by e-mail to the Customer's accounts payable; payment 30 days end of month."]),
          ("Term", ["1 April 2025 to 31 March 2027, then rolling twelve months unless terminated with six months' notice."]),
          ("Law", ["The laws of England and Wales; the courts of England."])]
    p = Out.p(F_UK, "Archivos - OneDrive", "Customers", "Ashworth Food Systems - Supply Agreement 2025-2027 (signed).pdf")
    contract.render(p, "SUPPLY FRAMEWORK AGREEMENT", "Lindqvist UK Ltd and Ashworth Food Systems Ltd",
                    [f"This Agreement is made on 24 March 2025 between Lindqvist UK Ltd (company no. 10284417) and {c['name']}, {c['street']}, {c['city']} {c['zip']}."],
                    cl, [("Lindqvist UK Ltd", SIMON["name"], "Managing Director", True), (c["name"], "Robert Ashworth", "Operations Director", True)],
                    place_date="", author="Lindqvist UK Ltd", scan="ashworth", when=dt.datetime(2025, 3, 26, 11, 0))
    return reg(p, "uk_customer_agreement", "UK", ref=c["id"], date=dt.date(2025, 3, 24))


def uk_lease():
    cl = [("Premises", ["Unit 7, Westinghouse Road, Trafford Park, Manchester M17 1PG: warehouse and offices, 6,800 sq m."]),
          ("Rent", ["GBP 438,000 a year plus VAT (the Landlord has opted to tax), payable quarterly in advance on 1 June, 1 September, 1 December "
                    "and 1 March (amended by the deed of variation of 2 May 2026, previously the usual quarter days)."]),
          ("Term", ["Ten years from 1 March 2021; tenant's break option at 1 March 2026 not exercised."]),
          ("Repairs and service charge", ["Full repairing lease; service charge billed separately by the managing agent."])]
    p = Out.p(F_UK, "Archivos - OneDrive", "Premises", "Lease Unit 7 Westinghouse Road - deed of variation 2026.pdf")
    contract.render(p, "DEED OF VARIATION OF LEASE", "Trafford Park Estates Ltd (Landlord) and Lindqvist UK Ltd (Tenant)", [], cl,
                    [("Trafford Park Estates Ltd", "Jonathan Pryce", "Director", True), ("Lindqvist UK Ltd", SIMON["name"], "Director", True)],
                    place_date="Executed as a deed on 2 May 2026", author="Trafford Park Estates Ltd")
    return reg(p, "uk_lease", "UK", date=dt.date(2026, 5, 2))


def uk_minutes():
    out = []
    specs = [(dt.date(2026, 9, 15), [("Accounts", ["The directors approved the financial statements for the year ended 31 May 2026 for filing "
                                                  "at Companies House. Auditors' report unqualified (Hargreaves Clough LLP)."]),
                                    ("Trading", ["Q1 sales GBP 5.79 million, in line with budget. Hollins Packaging Ltd has confirmed it is moving "
                                                 "to a competitor from September; annual sales to Hollins were about GBP 0.9 million."])]),
             (dt.date(2026, 11, 19), [("Trading", ["Gross margin for September and October below budget. The new intercompany price list from "
                                                    "Gothenburg took effect on 1 September; Ashworth's prices are fixed to 31 March 2027."]),
                                       ("Actions", ["Simon Pearce to review price lists for all other customers by 15 December. Amy Collins to "
                                                    "check the GBP intercompany prices against the transfer-pricing agreement."])])]
    for d, items in specs:
        p = Out.p(F_UK, "Archivos - OneDrive", "Board", f"Board minutes {d.strftime('%Y-%m-%d')}.pdf")
        contract.render(p, "MINUTES OF A MEETING OF THE BOARD OF DIRECTORS", f"Lindqvist UK Ltd (company no. 10284417) · {d_uk(d)}, Trafford Park",
                        ["Present: Simon Pearce (Managing Director, chair), Johan Lindqvist (Director), Karin Andersson (Director, by video). "
                         "In attendance: Amy Collins (Finance Manager, minutes)."],
                        [(f"{i}. {h}", ps) for i, (h, ps) in enumerate(items, 1)], [("Chair", SIMON["name"], "", True)],
                        place_date="", author="Lindqvist UK Ltd")
        out.append(reg(p, "uk_board_minutes", "UK", date=d))
    return out


def es_junta():
    p = Out.p(F_ES, "Documentación enviada (PDF)", "Societario", "Acta Junta General Ordinaria 26-11-2026.pdf")
    items = [("Constitución", ["Se reúne en el domicilio social, con carácter de Junta General Ordinaria y Universal, el socio único Lindqvist "
                               "Nordic Group AB, titular de 600.000 participaciones de 1 euro de valor nominal, representado por D. Johan Lindqvist."]),
             ("Aprobación de las cuentas anuales", ["Se aprueban las cuentas anuales del ejercicio cerrado a 31 de mayo de 2026 (balance, cuenta de "
                                                     "pérdidas y ganancias, estado de cambios en el patrimonio neto y memoria), formuladas por el "
                                                     "administrador único el 28 de agosto de 2026."]),
             ("Aplicación del resultado", ["Se acuerda aplicar el resultado del ejercicio, beneficio de 412.806,31 euros, a reservas voluntarias."]),
             ("Gestión del órgano de administración", ["Se aprueba la gestión del administrador único durante el ejercicio."]),
             ("Depósito", ["Se faculta al administrador único para depositar las cuentas en el Registro Mercantil de Valencia."])]
    contract.render(p, "ACTA DE LA JUNTA GENERAL ORDINARIA Y UNIVERSAL", "Lindqvist Ibérica, S.L. (Sociedad Unipersonal) · Paterna, 26 de noviembre de 2026",
                    [], [(f"{['Primero', 'Segundo', 'Tercero', 'Cuarto', 'Quinto'][i]}. {h}", ps) for i, (h, ps) in enumerate(items)],
                    [("El socio único", JOHAN["name"], "p.p. Lindqvist Nordic Group AB", True), ("El administrador único", JAVIER["name"], "", True)],
                    place_date="", author="Lindqvist Ibérica S.L.", scan="juntaES", when=dt.datetime(2026, 11, 30, 12, 0), page_fmt="Página {p} de {n}")
    return reg(p, "es_acta_junta", "ES", date=dt.date(2026, 11, 26))


def es_cuentas():
    ob = {}
    for v in V.VOUCHERS:
        if v["company"] == "ES" and v["date"] <= V.OPEN_DATE:
            for l in v["lines"]:
                g = V.ACCOUNT["ES"][l["account"]][1]
                ob[g] = ob.get(g, Z) + l["amount"]
    act = [("Inmovilizado material", ob.get("1210", Z)), ("Existencias", ob.get("1410", Z)), ("Deudores comerciales", ob.get("1510", Z)),
           ("Otros deudores", ob.get("1690", Z)), ("Efectivo", ob.get("1930", Z))]
    pas = [("Capital social", -ob.get("2081", Z)), ("Reservas", -ob.get("2090", Z)), ("Deudas con empresas del grupo a largo plazo", -ob.get("2360", Z)),
           ("Proveedores", -ob.get("2440", Z)), ("Proveedores, empresas del grupo", -ob.get("2460", Z)),
           ("Otras deudas", -(ob.get("2610", Z) + ob.get("2710", Z) + ob.get("2860", Z) + ob.get("2990", Z)))]
    st = [D.P("Lindqvist Ibérica, S.L.", "h1", SC), D.P("Cuentas anuales abreviadas del ejercicio 01/06/2025 – 31/05/2026", "h2", SC),
          D.P("Balance a 31 de mayo de 2026 (euros)", "h2", SC),
          D.table([["ACTIVO", ""]] + [[a, n_es(b)] for a, b in act] + [["TOTAL ACTIVO", n_es(sum(b for _, b in act))], ["PATRIMONIO NETO Y PASIVO", ""]] +
                  [[a, n_es(b)] for a, b in pas] + [["TOTAL PATRIMONIO NETO Y PASIVO", n_es(sum(b for _, b in pas))]],
                  [110 * D.mm, 40 * D.mm], right=(1,), font_size=9, S=SC),
          D.Spacer(1, 6), D.P("Cuenta de pérdidas y ganancias abreviada (euros)", "h2", SC),
          D.table([["", "2025/26"], ["Importe neto de la cifra de negocios", n_es(Decimal("23987114.62"))], ["Aprovisionamientos", n_es(-Decimal("18802166.40"))],
                   ["Gastos de personal", n_es(-Decimal("2911347.85"))], ["Otros gastos de explotación", n_es(-Decimal("1477940.12"))],
                   ["Amortización del inmovilizado", n_es(-Decimal("113400.00"))], ["Resultado de explotación", n_es(Decimal("682260.25"))],
                   ["Gastos financieros (empresas del grupo)", n_es(-Decimal("54000.00"))], ["Diferencias de cambio", n_es(-Decimal("74.84"))],
                   ["Resultado antes de impuestos", n_es(Decimal("628185.41"))], ["Impuesto sobre beneficios", n_es(-Decimal("215379.10"))],
                   ["Resultado del ejercicio", n_es(Decimal("412806.31"))]], [110 * D.mm, 40 * D.mm], right=(1,), font_size=9, S=SC),
          D.Spacer(1, 6), D.P("Memoria (extracto). La sociedad pertenece al grupo Lindqvist, cuya dominante es Lindqvist Nordic Group AB (Suecia). "
                              "Las compras a empresas del grupo ascendieron a 16,1 millones de euros. El préstamo del socio único (1.200.000 euros, "
                              "4,50 %) vence el 31/05/2027. Las cuentas han sido formuladas por el administrador único el 28/08/2026.", "j", SC)]
    p = Out.p(F_ES, "Documentación enviada (PDF)", "Societario", "Cuentas anuales 2025-2026 Lindqvist Iberica.pdf")
    D.build_pdf(p, st, title="Cuentas anuales 2025/26", author="Turia Assessors S.L.P.", creator="Turia Assessors", page_numbers="{p}")
    return reg(p, "es_cuentas_anuales", "ES", date=dt.date(2026, 5, 31))


def run(sample=False):
    ashworth()
    uk_minutes() if not sample else uk_minutes()[:1]
    if not sample:
        uk_lease()
        es_cuentas()
    es_junta()
    return True
