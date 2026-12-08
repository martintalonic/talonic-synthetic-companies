"""Brote Sur (01): hand-written key threads of the Gmail export. Every amount, number and date comes from verdad
(comprobantes, cobros, retenciones, pagos, propuestas, hechos_correo, reuniones, grillas)."""
import os
import tempfile

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Spacer, Table, TableStyle

from . import retenciones as RT
from .base import BANCO, CBU, CLI, CUIT, CVU, D, DRIVE, ARCA, INV_BY_ID, REC_BY_ID, SUP, SWIFT, ars
from .correo import Party, Thread, at, client, staff

VALE, TOMI, CARO, JULI, AGUS, FACU = (staff(x) for x in ("bs01", "bs02", "bs03", "bs05", "bs06", "bs07"))
CARO_EN = staff("bs03", en=True)

GABI = Party("Gabriela Funes", "gabriela@lacteosdelplata.com.ar", "outlook", "es",
             "Gabriela Funes\nGerente de Marketing\nLácteos del Plata S.A.\nTel. (0351) 497-2100 int. 240\n"
             "www.lacteosdelplata.com.ar")
DIEGO = Party("Diego Arce", "darce@lacteosdelplata.com.ar", "outlook")
LAC_AP = Party("Cuentas a Pagar - Lácteos del Plata", "proveedores@lacteosdelplata.com.ar", "outlook")
RIB_PAGOS = Party("Pagos Grupo Ribera", "pagos@gruporibera.com.ar", "plain")
PAULA = Party("Paula Medina", SUP["S05"]["email"], "gmail", "es")
NF_AP = Party("Northfield Accounts Payable", "ap@northfieldoutdoor.com", "outlook", "en",
              "Accounts Payable\nNorthfield Outdoor Co.\n1650 Wynkoop St, Suite 300 | Denver, CO 80202\n"
              "ap@northfieldoutdoor.com | +1 (303) 555-0148")
MEGAN = client("X1", style="gmail")
ENSAMBLE = Party("Ricardo Lamas", "rlamas@grupoensamble.com.ar", "gmail", "es",
                 "Ricardo Lamas\nPresidente | Grupo Ensamble\nCórdoba · Rosario · Buenos Aires\n+54 9 351 618-4427")
MARTINA = client("R5", style="apple")


def _read(*parts):
    with open(os.path.join(*parts), "rb") as f:
        return f.read()


def arca_pdf(inv_id):
    """The ARCA PDF of an invoice we issued, with ARCA's own file name."""
    r = INV_BY_ID[inv_id]
    name = f"{CUIT.replace('-', '')}_{'019' if r['letra'] == 'E' else '001'}_{int(r['pv']):05d}_{int(r['numero']):08d}.pdf"
    return name, _read(ARCA, "Emitidas", name)


def arca_pdf_recibida(rec_id):
    r = REC_BY_ID[rec_id]
    s = SUP[r["proveedor"]]
    name = f"{s['cuit'].replace('-', '')}_011_{int(r['pv']):05d}_{int(r['numero']):08d}.pdf"
    return name, _read(ARCA, "Recibidas", name)


def ribera_op(cob):
    p = [x for x in RT.PAYMENTS if x["id"] == cob][0]
    op = f"0001-{RT.PAYNUM[cob]:08d}"
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "op.pdf")
        RT.build_r3(p, path)
        return p, op, (f"OP_{op}.pdf", _read(path))


def northfield_remittance(ref, pay_date, inv_id, amount):
    """Northfield's AP remittance advice (fictional company, its own layout)."""
    inv = INV_BY_ID[inv_id]
    S = D.styles(8.5)
    blue = colors.HexColor("#1F3A4D")
    st = [D.P("NORTHFIELD OUTDOOR CO.", "h1", S),
          D.P("1650 Wynkoop St, Suite 300 · Denver, CO 80202 · USA · ap@northfieldoutdoor.com", "xs", S),
          Spacer(1, 8 * mm), D.P("REMITTANCE ADVICE", "h2", S), Spacer(1, 2 * mm)]
    kv = [["Payment number", ref, "Payment date", pay_date.strftime("%m/%d/%Y")],
          ["Payment method", "International wire (SWIFT)", "Currency", "USD"],
          ["Vendor ID", "V-20418", "Charges", "OUR (paid by remitter)"]]
    t = Table(kv, colWidths=[32 * mm, 55 * mm, 30 * mm, 55 * mm])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 8.5), ("FONT", (0, 0), (0, -1), "Helvetica-Bold", 8.5),
                           ("FONT", (2, 0), (2, -1), "Helvetica-Bold", 8.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    st += [t, Spacer(1, 6 * mm), D.P("Payee", "h3", S),
           D.P("Brote Sur Comunicación S.R.L.\nGorriti 4870, 2° piso, C1414 Buenos Aires, Argentina\nTax ID (CUIT) "
               f"{CUIT}", "n", S),
           Spacer(1, 3 * mm), D.P("Beneficiary bank", "h3", S),
           D.P(f"{BANCO}\nSWIFT/BIC {SWIFT}\nAccount (CBU) {CBU}", "n", S), Spacer(1, 6 * mm),
           D.P("Invoices paid", "h3", S)]
    rows = [["Invoice", "Invoice date", "Description", "Gross", "Discount", "Paid"],
            [f"E {int(inv['pv']):04d}-{int(inv['numero']):08d}", D.pdate(inv["fecha"]).strftime("%m/%d/%Y"),
             inv["concepto"], D.num_en(amount), "0.00", D.num_en(amount)],
            ["", "", "Total paid (USD)", "", "", D.num_en(amount)]]
    t = Table(rows, colWidths=[30 * mm, 22 * mm, 64 * mm, 20 * mm, 16 * mm, 20 * mm])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 8), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8),
                           ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("BACKGROUND", (0, 0), (-1, 0), blue),
                           ("FONT", (0, -1), (-1, -1), "Helvetica-Bold", 8), ("LINEABOVE", (0, -1), (-1, -1), 0.6, blue),
                           ("ALIGN", (3, 0), (-1, -1), "RIGHT"), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    st += [t, Spacer(1, 8 * mm),
           D.P("Please allow 1-2 business days for funds to be credited. Questions about this payment: "
               "ap@northfieldoutdoor.com, quoting the payment number.", "s", S)]
    return f"Remittance_{ref}.pdf", D.pdf_bytes(st, title=f"Remittance Advice {ref}", author="Northfield Outdoor Co.",
                                               creator="NetSuite")


def _prop_pdf(rel):
    return os.path.basename(rel), _read(DRIVE, "Propuestas y presupuestos", rel)


# ------------------------------------------------------------------ threads
def t_lacteos_reels():
    """H11 · MEET-06. 24/2/2026: Gabi asks, by mail after the status call, for the «30 segundos» series (+2 reels a
    month from March, same fee). Agustina accepts without consulting anyone. Julieta is in copy and says nothing."""
    t = Thread("CORREO-H11", "Serie «30 segundos» - 2 reels más por mes desde marzo", hecho="H11",
               nota="MEET-06 el mismo día. Grilla marzo 2026: 8 reels; los 2 de la serie aprobados el 2/3. "
                    "FA 1404 (marzo) sigue con 12.623.000 de neto.")
    t.add(GABI, [AGUS], at("2026-02-24", "12:47"), cc=[JULI, DIEGO], body="""
Hola Agus,

Como lo charlamos hoy en la call, te dejo el pedido por escrito así queda registrado:

- A partir de marzo sumamos la serie «30 segundos»: recetas o tips que se resuelven en medio minuto, con la cortina nueva que nos mostró Ignacio.
- Son 2 reels por mes además de los 6 del abono, o sea que pasamos a 8 reels por mes.
- El fee queda como está. Este año no tengo margen en el presupuesto de redes (lo cerramos con Compras hasta diciembre), así que lo necesitamos dentro del abono.
- Si se puede, que arranquen en la segunda quincena de marzo. Los temas los definimos con Diego, que está en copia.

Confirmame cuando puedas así lo paso a Dirección.

Gracias!!
Gabi
""")
    t.add(AGUS, [GABI], at("2026-02-24", "13:22"), cc=[JULI, DIEGO], body="""
Hola Gabi, ¿cómo va?

Sí, confirmado: desde marzo van 8 reels por mes, los 6 del abono más 2 de la serie «30 segundos», con el mismo fee.

La grilla de marzo te la mando esta tarde con los 6 reels de siempre, así la pueden aprobar el jueves. Los dos de la serie te los paso aparte a principios de la semana que viene, cuando Ignacio cierre la cortina. Arrancamos en la segunda quincena, como pediste.

Diego, cuando puedas pasame la lista de consultas del 0800 que comentaste y elegimos los temas. De nuestro lado, para arrancar, tenemos el café con leche espumado sin máquina y la crema pastelera en el microondas.

Abrazo,
Agustina
""")
    t.add(GABI, [AGUS], at("2026-02-24", "13:41"), cc=[JULI, DIEGO], body="""
Genial, gracias Agus!! Lo paso así.

Saludos,
Gabi
""", sig=False)
    return t


def t_factura_lacteos():
    """Monthly invoice to Lácteos' accounts payable (template). FA 1404, retainer March 2026."""
    inv = INV_BY_ID["FA 00003-00001404"]
    t = Thread("CORREO-FA-1404", "Brote Sur Comunicación SRL - Factura A 0003-00001404 - Abono marzo 2026",
               labels={CARO.email: ["Facturas emitidas"]}, important=False,
               nota="Plantilla de factura emitida. Importes de comprobantes_emitidos.csv.")
    vto = D.pdate(inv["vto_pago"]).strftime("%d/%m/%Y")
    t.add(CARO, [LAC_AP], at("2026-03-02", "10:18"), cc=[GABI], att=[arca_pdf(inv["id"])], body=f"""
Buenos días,

Adjuntamos la Factura A N° 0003-00001404, correspondiente al abono de servicios de comunicación de marzo 2026 (contrato CT-R1-2025).

Importe neto: {ars(inv['neto'])}
IVA 21%: {ars(inv['iva'])}
Total: {ars(inv['total'])}
CAE: {inv['cae']}
Vencimiento de pago: {vto} (60 días de la fecha de factura)

Datos para la transferencia:
Brote Sur Comunicación S.R.L. - CUIT {CUIT}
CVU {CVU} (Mercado Pago)

Les pedimos por favor que nos envíen el aviso de pago y los certificados de retención al momento de pagar.

Muchas gracias.
Saludos cordiales,
""")
    return t


def t_ribera_op():
    """COB-0078. Ribera's payment order with two withholding certificates that never reached Drive."""
    p, op, att = ribera_op("COB-0078")
    gan, iibb = p["rets"]
    t = Thread("CORREO-COB-0078", f"Grupo Ribera Desarrollos S.A. - Orden de Pago {op}",
               labels={CARO.email: ["Cobranzas"]}, important=False,
               nota="Los certificados 0001-00005149 y 0002-00004020 solo están en este correo (retenciones_documentos.csv: "
                    "«nunca llegó a Drive»).")
    t.add(RIB_PAGOS, [CARO], at(p["fecha"], "15:06"), att=[att], body=f"""
Señores
BROTE SUR COMUNICACION S.R.L.
CUIT {CUIT}

Les informamos que el {p['fecha'].strftime('%d/%m/%Y')} se emitió a su favor la Orden de Pago N° {op}, con el siguiente detalle:

Comprobante cancelado: FAC A 0003-00001356 del {p['inv_fecha'].strftime('%d/%m/%Y')} - {ars(p['total'])}
Retención Impuesto a las Ganancias - certificado {gan['certificado']}: {ars(gan['importe'])}
Retención IIBB CABA - constancia {iibb['certificado']}: {ars(iibb['importe'])}
Importe transferido: {ars(p['pagado'])}

La transferencia se envió al CVU {CVU}. Adjuntamos la orden de pago y los comprobantes de retención.

Este es un mensaje automático, por favor no lo responda. Consultas: tesoreria@gruporibera.com.ar - (011) 4871-6600.

Grupo Ribera Desarrollos S.A.
Tesorería
""", sig=False)
    return t


def t_freelance_paula():
    """FC 552 of Paula Medina (S05), February 2026 retouching for Lácteos; paid on 6/3 (PAG-0218)."""
    rec = REC_BY_ID["FC 00003-00000552 S05"]
    t = Thread("CORREO-FC-552-S05", "Factura febrero - Paula Medina", labels={CARO.email: ["Proveedores"]},
               important=False, nota="Pago PAG-0218 del 6/3/2026 por 1.569.000.")
    t.add(PAULA, [CARO], at("2026-02-25", "19:34"), att=[arca_pdf_recibida(rec["id"])], body="""
Hola Caro! ¿Cómo estás?

Te paso la factura de febrero por los retoques de Lácteos (son los 26 del mes, como siempre).

Cualquier cosa me avisás. Gracias!
Pau
""")
    t.add(CARO, [PAULA], at("2026-02-26", "09:12"), body="""
Hola Pau, recibida, gracias.
Sale con los pagos del viernes 6/3, por Mercado Pago como siempre.

Saludos,
Carolina
""")
    return t


def t_prop_x07():
    """PROP-X-07 (Lácteos, chocolatada de invierno, 21.800.000 + IVA). Valeria approves before it goes out (> ARS 10M);
    Facundo sends it on Saturday 5/4/2025; Gabi rejects on 9/4 (the reason lives only here); Facundo forwards to
    Valeria."""
    name, pdf = _prop_pdf("2025/Propuesta invierno Lacteos del Plata - chocolatada.pdf")
    a = Thread("CORREO-PROP-X-07-OK", "OK propuesta invierno Lácteos (chocolatada)", labels={VALE.email: ["Propuestas"]},
               nota="Aprobación de Valeria (propuesta de más de ARS 10 millones). Solo está en el correo.")
    a.add(FACU, [VALE], at("2025-04-04", "18:52"), cc=[JULI], att=[(name, pdf)], body="""
Vale, ¿cómo va?

Te paso para tu OK la propuesta de invierno para Lácteos. Es la de la chocolatada que Gabi y Diego Arce nos pidieron en la reunión del martes. Agus está con el cierre de verano y la armé yo con Tomás y Rocío.

- Total: $ 21.800.000 + IVA. Incluye concepto y KV, spot de 30" con cortes, una jornada de fotos, 5 reels, 20 piezas (redes, recetas y góndola) y las adaptaciones de góndola.
- No incluye pauta: si la manejamos nosotros, va con el fee del 10%.
- Pago 50/50 a 60 días. Validez de 15 días.
- Les pedimos comentarios hasta el viernes 11/4 para salir al aire el lunes 2/6.

Si te parece bien, la mando mañana a primera hora, así Gabi la tiene para el lunes.

Gracias!
Facu
""")
    a.add(VALE, [FACU], at("2025-04-05", "09:31"), cc=[JULI], body="""
OK, mandala así.

Ojo con los tiempos: si aprueban el 11/4, del 21/4 al 2/6 queda justo para casting y rodaje. Avisale a Nico que se reserve una jornada en mayo.

V.
""", sig=False)
    b = Thread("CORREO-PROP-X-07", "Propuesta campaña invierno 2025 - Chocolatada Del Plata",
               labels={VALE.email: ["Propuestas"], JULI.email: ["Propuestas"]},
               nota="PROP-X-07 rechazada. Motivo (solo en el correo): sin campaña de invierno 2025; el presupuesto del "
                    "segundo semestre va al lanzamiento Sin Lactosa de septiembre (P-25-09).")
    b.add(FACU, [GABI], at("2025-04-05", "10:14"), cc=[DIEGO, AGUS, JULI], att=[(name, pdf)], body="""
Hola Gabi, ¿cómo estás?

Como quedamos el martes, te adjunto la propuesta para la campaña de invierno de la Chocolatada Del Plata, «Tazas de invierno».

En el documento está el detalle de entregables, el cronograma y la inversión. Para llegar al aire el lunes 2/6 necesitaríamos los comentarios antes del viernes 11/4.

Si les sirve, la repasamos en una videollamada a principios de la semana que viene.

Saludos,
Facundo
""")
    b.add(GABI, [FACU], at("2025-04-09", "17:52"), cc=[DIEGO, AGUS, JULI], body="""
Hola Facu,

Gracias por la propuesta, nos gustó mucho la idea de las tazas.

Lo estuvimos viendo con Dirección y este invierno no vamos a hacer campaña de chocolatada. El presupuesto del segundo semestre se concentra en el lanzamiento de la línea Sin Lactosa, que sale en septiembre, y para eso les vamos a pedir una propuesta en julio. La chocolatada va a tener solo acciones en el punto de venta, que maneja Trade Marketing con su proveedor.

Quedamos en contacto. Les aviso apenas tengamos el brief de Sin Lactosa.

Saludos,
Gabi
""")
    b.add(FACU, [VALE], at("2025-04-09", "18:20"), kind="fwd", body="""
Vale, nos rebotaron la de invierno. Te copio abajo lo que dice Gabi.

Lo bueno: en julio nos piden el lanzamiento de Sin Lactosa. Le aviso a Nico que libere la jornada de mayo.
""")
    return [a, b]


def t_northfield_h04():
    """H04 · COB-0051. Northfield's remittance advice for FE 18 (USD 18,000). Wired to the bank account on 12/8,
    not to Mercado Pago; the advice is dated 14/8. The only evidence besides the Colppy entry."""
    ref = "NF-250814-0193"
    att = northfield_remittance(ref, D.pdate("2025-08-12"), "FE 00004-00000018", 18000)
    t = Thread("CORREO-H04", f"Remittance Advice - Payment {ref} - Brote Sur Comunicacion SRL",
               labels={CARO.email: ["Cobranzas", "Northfield"]}, hecho="H04",
               nota="COB-0051 (12/8/2025, transferencia bancaria, USD 18.000) cancela FE 00004-00000018.")
    t.add(NF_AP, [CARO], at("2025-08-14", "11:37"), cc=[MEGAN], att=[att], body="""
Hello,

Please find attached the remittance advice for payment NF-250814-0193, in the amount of USD 18,000.00.

The payment was released on August 12, 2025 by international wire to the bank account on file (Banco del Plata Austral, SWIFT BPAUARBAXXX). It settles invoice E 0004-00000018 dated June 30, 2025 (Spring catalog design & social assets).

Please note that we can only send payments to the bank account in our vendor master. We are unable to pay to the Mercado Pago account shown on the invoice.

Thank you,
""")
    t.add(CARO_EN, [NF_AP], at("2025-08-14", "12:05"), cc=[MEGAN], body="""
Hi,

Thank you. We confirm the USD 18,000.00 was credited to our bank account.
Invoice E 0004-00000018 is now fully paid.

Best regards,
Carolina
""")
    return t


def t_ensamble_h13():
    """H13 · confidential. Grupo Ensamble offers to buy 30% of the agency. Only the two partners."""
    t = Thread("CORREO-H13", "Propuesta - confidencial", labels={VALE.email: ["Socios"]}, hecho="H13",
               nota="Confidencial. Oferta: 30% de las cuotas por USD 210.000 (150.000 al cierre + hasta 60.000 de "
                    "earn-out sobre la facturación 2026-2027). Respuesta en MEET-12 (4/11/2026).")
    t.add(ENSAMBLE, [VALE], at("2026-03-11", "19:48"), body="""
Valeria, ¿cómo estás?

Gracias otra vez por el almuerzo del jueves. Como te adelanté, te paso por escrito lo que estuvimos charlando, así lo pueden ver tranquilos con Tomás.

En Grupo Ensamble tenemos hoy cuatro agencias (dos en Córdoba, una en Rosario y Ensamble Medios) y nos falta una pata creativa fuerte en Buenos Aires. Brote Sur es la que más nos gusta: la cartera, el equipo y cómo trabajan los abonos.

La propuesta, en grandes líneas:

1. Compramos el 30% de las cuotas de Brote Sur Comunicación S.R.L. por USD 210.000: USD 150.000 al cierre y hasta USD 60.000 de earn-out, atado a la facturación de 2026 y 2027.
2. Ustedes siguen al frente de la agencia, con la misma marca y el mismo equipo. Nosotros tendríamos un lugar en la gerencia, con voto en las decisiones de inversión grandes.
3. La compra y planificación de medios de sus clientes pasa a Ensamble Medios, con las mismas condiciones que les dan hoy a ellos.
4. Opción de compra de un 21% adicional en 2028, a una valuación a definir con la misma fórmula.

Antes de una oferta formal necesitaríamos ver los balances 2024 y 2025 y la cartera de clientes, con un acuerdo de confidencialidad de por medio. Si les interesa avanzar, les mando el borrador de NDA y una carta de intención no vinculante.

Te pido que esto quede entre nosotros por ahora. De nuestro lado solo lo sabe el directorio.

Un abrazo,
Ricardo
""")
    t.add(VALE, [TOMI], at("2026-03-11", "21:14"), kind="fwd", body="""
Tomi, leé esto con calma. Por ahora no se lo comentes a nadie, ni a Juli ni a Caro.

Lo hablamos el jueves en el café, no en la oficina.
""", sig=False)
    t.add(TOMI, [VALE], at("2026-03-12", "08:03"), body="""
Lo leí dos veces.

El número no es malo: 210 mil por el 30% es valuar la agencia en 700 mil dólares, más de lo que facturamos en 2025. Lo que no me cierra es el punto 3. Si los medios pasan a Ensamble Medios, perdemos el fee de pauta de Ribera, de Lácteos y de la bodega, y la relación con Flor y con los clientes queda en manos de ellos. Y la opción del 21% en 2028 es, en la práctica, vender la mayoría.

Hablemos hoy en el café. Yo no le diría que no de entrada, pero tampoco le mandaría los balances todavía.

T.
""", sig=False)
    return t


def t_maleva_h19():
    """H19. 21/9/2026: reminder to Tienda Maleva for the July invoice (FA 1448). No answer."""
    jul, ago, sep = (INV_BY_ID[x] for x in ("FA 00003-00001448", "FA 00003-00001455", "FA 00003-00001466"))
    t = Thread("CORREO-H19", "Tienda Maleva - Factura A 0003-00001448 (julio 2026) vencida",
               labels={CARO.email: ["Cobranzas", "Maleva"]}, hecho="H19",
               nota="Sin respuesta. Luego: intimación (H20, 14/10), pago a cuenta de 1.000.000 (H21, 20/10), "
                    "segundo recordatorio (H23, 18/11).")
    t.add(CARO, [MARTINA], at("2026-09-21", "11:26"), cc=[FACU], att=[arca_pdf(jul["id"])], body=f"""
Hola Martina, ¿cómo estás?

Te escribo por la factura del abono de julio, A 0003-00001448 por {ars(jul['total'])}, que venció el {D.pdate(jul['vto_pago']).strftime('%d/%m')} y todavía figura impaga. Te la vuelvo a adjuntar.

Además están pendientes la de agosto (A 0003-00001455, {ars(ago['total'])}, vencida el {D.pdate(ago['vto_pago']).strftime('%d/%m')}) y la de septiembre (A 0003-00001466, {ars(sep['total'])}, vencida el {D.pdate(sep['vto_pago']).strftime('%d/%m')}).

¿Me podrás confirmar una fecha de pago para la de julio? Si te resulta más cómodo, como el año pasado, la podés pagar en dos transferencias.

Los datos para transferir son los de siempre: CVU {CVU} a nombre de Brote Sur Comunicación S.R.L.

Gracias, quedo atenta.
Saludos,
""")
    return t


def sample_threads():
    out = [t_lacteos_reels(), t_factura_lacteos(), t_ribera_op(), t_freelance_paula()]
    out += t_prop_x07()
    out += [t_northfield_h04(), t_ensamble_h13(), t_maleva_h19()]
    return out


def key_threads():
    """Every hand-written key thread (fork B): H01-H23, the 70 proposals with Valeria's OKs, briefs, OCs, actas,
    contracts, pauta, Legales and the client facts of trampas_clientes §9. Leaves out the three template samples
    (t_factura_lacteos, t_ribera_op, t_freelance_paula): correo_tpl writes invoices, payments and suppliers."""
    from . import correo_k_cuentas, correo_k_hechos, correo_k_prop25, correo_k_prop26
    from .correo import EXPORT
    h11 = t_lacteos_reels()
    h11.tipo, h11.ref = "hecho", "H11;MEET-06"
    x07_ok, x07 = t_prop_x07()
    x07_ok.tipo, x07_ok.ref = "aprobacion", "PROP-X-07"
    x07.tipo, x07.ref = "propuesta", "PROP-X-07"
    h04 = t_northfield_h04()
    h04.tipo, h04.ref = "cobranza", "FE 00004-00000018;COB-0051"
    h13 = correo_k_hechos.ensamble_reply(t_ensamble_h13())
    h13.tipo, h13.ref, h13.confidencial = "socios", "H13;MEET-12", True
    h19 = t_maleva_h19()
    h19.tipo, h19.ref = "cobranza", "FA 00003-00001448;FA 00003-00001455;FA 00003-00001466"
    out = [h11, x07_ok, x07, h04, h13, h19]
    out += correo_k_prop25.threads() + correo_k_prop26.threads() + correo_k_hechos.threads() + correo_k_cuentas.threads()
    keys = [t.key for t in out]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    assert not dup, dup
    assert all(k.startswith("CORREO-") for k in keys)
    exp = {e.lower() for e in EXPORT}
    for t in out:
        assert any(m["frm"].email.lower() in exp or exp & {p.email.lower() for p in m["to"] + m["cc"] + m["bcc"]}
                   for m in t.msgs), t.key
    return out
