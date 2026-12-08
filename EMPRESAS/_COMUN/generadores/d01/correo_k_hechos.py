"""Brote Sur (01): key threads for the facts of hechos_correo.csv that are not in correo_claves (H01, H03, H05-H10, H12,
H14-H18, H20-H23), the Norte Grande delay, the Maleva arrears and the partners' answer to Grupo Ensamble (appended to
H13). Amounts and dates from comprobantes, cobros, pauta and the client folders."""
from .base import ARCA, BANCO, CUIT, CVU, D, INV_BY_ID, ars, money
from .correo_claves import _read
from .correo_k_base import (AGUS, BRUNO_S, CARO, CARO_EN, ENSAMBLE, FACU, FLOR, GABI, HECTOR, INES, JULI, LORENA,
                            LUCHO, MARTINA, MEGAN, NF_AP, OMBU_ADM, P, SERGIO, TOMI, VALE, ANDRES, Thread, at, drive,
                            lab, northfield_remittance)

IBARGUREN = P("Paula Ibarguren", "paula.ibarguren@gmail.com", "gmail", "es",
              "Dra. Paula F. Ibarguren\nAbogada · T° 98 F° 412 C.P.A.C.F.\nTel. 11 5263-4180")
NG_ADM = P("Administración Norte Grande", "administracion@nortegrande.com.ar", "outlook", "es",
           "Administración y Finanzas\nDistribuidora Norte Grande S.A.\nAv. Mitre 1280 · San Miguel de Tucumán")
NG_DEP = P("Depósito Norte Grande", "deposito@nortegrande.com.ar", "outlook", "es",
           "Walter Ibarra\nJefe de Depósito · Distribuidora Norte Grande S.A.")

_CODE = {"FA": "001", "FB": "006", "NCA": "003", "FE": "019"}


def arca(inv_id):
    """The ARCA PDF of any document we issued (A, B, E and credit notes), with ARCA's file name."""
    r = INV_BY_ID[inv_id]
    name = f"{CUIT.replace('-', '')}_{_CODE[r['tipo']]}_{int(r['pv']):05d}_{int(r['numero']):08d}.pdf"
    return name, _read(ARCA, "Emitidas", name)


def num(inv_id):
    """'A 0003-00001312' as people write it."""
    r = INV_BY_ID[inv_id]
    return f"{r['letra']} {int(r['pv']):04d}-{int(r['numero']):08d}"


def tot(inv_id):
    return ars(INV_BY_ID[inv_id]["total"])


def m(inv_id):
    return money(INV_BY_ID[inv_id]["total"])


def dm(s):
    return D.pdate(s).strftime("%d/%m")


def contrato(rel):
    return drive("Contratos/Clientes/" + rel)


def cob(client):
    return lab(CARO, "Cobranzas", CARO, client)


# =================================================================== H01 · Lácteos, renovación del abono 2025
def h01():
    t = Thread("CORREO-H01", "Renovación abono 2025 - condiciones", labels=lab(VALE, "Clientes"), hecho="H01",
               tipo="contrato", ref="CT-R1-2025",
               nota="CT-R1-2025 firmado el 18/12/2024: ajuste semestral por IPC (enero y julio) en lugar de trimestral y "
                    "pago a 60 días. Fee inicial 9.600.000 + IVA.")
    t.add(GABI, [VALE], at("2024-12-16", "11:42"), cc=[AGUS], body="""
Valeria, buen día.

Te escribo por la renovación del abono 2025. Lo revisamos con Compras y para firmar necesitan dos cambios respecto del contrato actual:

1. El ajuste por IPC, semestral (enero y julio) y no trimestral. Con cuatro ajustes por año no logran cerrar el presupuesto anual de Marketing.
2. Pago a 60 días de la fecha de factura, que es el plazo que tienen hoy todos los proveedores de servicios.

El fee de enero y el alcance (20 piezas, 6 reels y las 20 horas de soporte) están bien como los charlamos.

Saludos,
Gabriela
""")
    t.add(VALE, [GABI], at("2024-12-16", "16:20"), cc=[AGUS], body="""
Gabi, ¿cómo estás?

Los dos cambios nos complican, pero los entendemos. Te propongo esto:

- Ajuste semestral por IPC en enero y julio, sobre el índice acumulado de los seis meses anteriores.
- Pago a 60 días de la fecha de factura.
- Contrato por dos años, de enero de 2025 a diciembre de 2026, para que los dos tengamos previsibilidad.

Si les cierra, te mando el contrato mañana para firmar.

Saludos,
Valeria
""")
    t.add(GABI, [VALE], at("2024-12-17", "10:05"), cc=[AGUS], body="""
Valeria, Compras está de acuerdo con los dos años. Mandalo y lo firmamos esta semana.

Gabriela
""")
    t.add(GABI, [VALE], at("2024-12-18", "17:36"), cc=[AGUS],
          att=[contrato("Lácteos del Plata/CT-R1-2025 - Lácteos del Plata S.A. - contrato de abono firmado.pdf")], body="""
Valeria, te adjunto el contrato firmado por nuestro apoderado. El original va por correo a la oficina.

La OC del abono 2025 la emite Compras antes de fin de año.

Saludos,
Gabriela
""")
    return t


# =================================================================== H03 · Sonrisa Norte, factura de abril con el importe de marzo
def h03():
    bad, nc, good = "FA 00003-00001312", "NCA 00003-00000041", "FA 00003-00001314"
    t = Thread("CORREO-H03", "Factura abril - importe", labels=cob("Sonrisa Norte"), hecho="H03", tipo="cobranza",
               ref=f"{bad};{nc};{good}",
               nota="FA 1312 (3/4/2025) salió con el importe de marzo (2.395.000 neto); se anula con NCA 41 y se emite "
                    "FA 1314 (5/4) por 2.574.000 neto, con el ajuste trimestral de abril. El envío de la NC y la FA está en CORREO-T-NC-41.")
    t.add(ANDRES, [CARO], at("2025-04-03", "16:48"), body=f"""
Carolina, buenas tardes.

Recibimos la factura {num(bad)} del abono de abril por {tot(bad)}. Es el mismo importe de marzo, pero en abril corresponde el ajuste trimestral por IPC: según nuestra cuenta, el abono pasa a $ 2.574.000 + IVA.

¿La rehacen? Así la cargamos bien en el sistema.

Saludos,
Andrés
""")
    t.add(CARO, [ANDRES], at("2025-04-03", "17:15"), cc=[AGUS], body="""
Andrés, tenés razón, se nos pasó el ajuste. La anulo con una nota de crédito y te mando la correcta desde esta casilla.

Disculpas.
""")
    return t


# =================================================================== H05 · Maleva, pago en dos partes desde la cuenta de Martina
def h05():
    ago, sep = "FA 00003-00001344", "FA 00003-00001353"
    t = Thread("CORREO-H05", "Maleva - facturas agosto y septiembre", labels=cob("Maleva"), hecho="H05",
               tipo="cobranza", ref=f"{ago};{sep};COB-0065;COB-0075",
               nota="Martina paga desde su cuenta personal de Mercado Pago con un link por factura: agosto el 29/9/2025 "
                    "(COB-0065) y septiembre el 12/11 (COB-0075). Hasta julio pagaba Tienda Maleva S.R.L. por transferencia.")
    t.add(CARO, [MARTINA], at("2025-09-18", "10:40"), cc=[FACU], att=[arca(ago), arca(sep)], body=f"""
Hola Martina, ¿cómo estás?

Te escribo por las facturas del abono de agosto ({num(ago)}, {tot(ago)}, vencida el {dm(INV_BY_ID[ago]['vto_pago'])}) y de septiembre ({num(sep)}, {tot(sep)}, vencida el {dm(INV_BY_ID[sep]['vto_pago'])}). Te las adjunto de nuevo.

¿Me confirmás cuándo las podrían pagar?

Saludos,
""")
    t.add(MARTINA, [CARO], at("2025-09-18", "21:03"), cc=[FACU], body="""
Caro, perdón. Agosto fue malísimo y la cuenta de la empresa está justa.

¿Te puedo pagar en dos partes? Una factura ahora y la otra en unas semanas. Te paso desde mi MP, que es más fácil. Mandame un link de pago por cada factura.

Martina

Enviado desde mi iPhone
""", sig=False)
    t.add(CARO, [MARTINA], at("2025-09-19", "09:35"), cc=[FACU], body=f"""
Martina, dale. Te mando un link de Mercado Pago por cada factura:

- Agosto ({num(ago)}): {tot(ago)} → mpago.la/2qXvB7k
- Septiembre ({num(sep)}): {tot(sep)} → mpago.la/1hTnW3c

Tené en cuenta que el pago con link tiene comisión de Mercado Pago, que absorbemos nosotros por esta vez. Cuando pagues, avisame así lo imputo.

Saludos,
""")
    t.add(MARTINA, [CARO], at("2025-09-29", "18:22"), cc=[FACU], body="""
Caro, pagué la de agosto. La de septiembre te la pago en cuanto pueda.

M.

Enviado desde mi iPhone
""", sig=False)
    return t


# =================================================================== Norte Grande: artes, entrega tarde, reclamo (H06) y acuerdo (H07)
def norte_grande():
    ar = Thread("CORREO-NG-ARTES", "Trade Q4 - artes finales para aprobación", labels=lab(JULI, "Clientes/Norte Grande"),
                tipo="entrega", ref="P-25-11",
                nota="Artes aprobados por WhatsApp el 8/10/2025 y por mail el 9/10 (el plazo de la propuesta era el 26/9). "
                     "La nueva fecha de entrega se avisó por teléfono el 10/10: no quedó por mail.")
    ar.add(JULI, [SERGIO], at("2025-10-07", "18:30"), body="""
Sergio, buenas tardes.

Te paso los artes finales del material POP para aprobación: exhibidor de canasta navideña, afiche y stopper de Cosecha del Norte, cartel de heladera para bebidas y las tarjetas de precio. Están en la carpeta compartida, con las medidas que mandó el depósito.

Con tu OK los mandamos a imprenta.

Saludos,
Julieta
""")
    ar.add(SERGIO, [JULI], at("2025-10-09", "09:12"), body="""
Julieta, como te dije ayer por WhatsApp: aprobados los artes. Mándenlos a imprenta ya, por favor, que estamos muy sobre la fecha.

Sergio
""")
    a1377 = "FA 00003-00001377"
    rm = Thread("CORREO-NG-REMITO", "Entrega material POP Q4 - remito firmado", labels=lab(JULI, "Clientes/Norte Grande"),
                tipo="entrega", ref=f"P-25-11;{a1377}",
                nota="El material llegó al depósito de Tucumán el 5/11/2025 (prometido para el 15/10). Con el remito "
                     "firmado sale la factura del saldo A-1377 el 6/11.")
    rm.add(NG_DEP, [JULI], at("2025-11-05", "16:20"), cc=[SERGIO],
           att=[drive("Clientes/Norte Grande (Distribuidora)/POP Q4 2025/remito expreso NG 5-11 firmado.pdf")], body="""
Buenas tardes:

Les envío el remito de Expreso del Norte firmado. Se recibieron 10 bultos, sin daños a la vista. El detalle de los kits lo controla mañana el equipo de trade.

Saludos,
""")
    rm.add(JULI, [CARO], at("2025-11-06", "09:05"), kind="fwd",
           subject="Fwd: Entrega material POP Q4 - remito firmado", body="""
Caro, llegó el material a Tucumán (remito firmado del 5/11). Ya podés facturar el saldo del 50% de Norte Grande: $ 7.700.000 + IVA.

Ojo que llegó tres semanas tarde. Sergio seguro reclama.
""", sig=False)
    rm.add(CARO, [JULI], at("2025-11-06", "11:48"), body=f"""
Juli, salió la {num(a1377)} por {tot(a1377)}. La mandé a administracion@nortegrande.com.ar.

Caro
""", sig=False)
    h6 = Thread("CORREO-H06", "Reclamo por demora - material POP Q4", labels=lab(JULI, "Clientes/Norte Grande"),
                hecho="H06", tipo="hecho", ref="P-25-11;MEET-05",
                nota="Reclamo de Sergio: prometido para el 15/10, llegó el 5/11. Pide descuento. Llamada con Valeria el "
                     "13/11 (MEET-05).")
    h6.add(SERGIO, [JULI], at("2025-11-12", "10:34"), body="""
Julieta:

Les escribo formalmente por la campaña de trade del cuarto trimestre. El material tenía que estar en el depósito el 15 de octubre y llegó el 5 de noviembre. Perdimos tres semanas de exhibición en plena carga de la canasta navideña, y tuvimos que explicarle a 40 clientes por qué el material no estaba.

Recibimos también la factura del saldo. Antes de pagarla queremos que nos propongan un descuento por la demora.

Sergio Albarracín
""")
    h6.add(JULI, [SERGIO], at("2025-11-12", "11:20"), cc=[VALE], body="""
Sergio, tenés razón en el reclamo y te pido disculpas.

Parte del atraso vino de nuestro lado y parte de los tiempos de aprobación, pero eso no cambia lo que pasó en sus clientes. Te propongo una llamada mañana con Valeria Ponce, nuestra directora, que está en copia. ¿A las 11 te queda bien?

Julieta
""")
    h6.add(SERGIO, [JULI], at("2025-11-12", "12:02"), cc=[VALE], body="""
Mañana a las 11 está bien.

Sergio
""")
    nc = "NCA 00003-00000042"
    h7 = Thread("CORREO-H07", "Acuerdo por la demora - campaña trade Q4", labels=lab(VALE, "Clientes"), hecho="H07",
                tipo="hecho", ref=f"P-25-11;{a1377};{nc}",
                nota="Bonificación del 30% sobre el saldo (A-1377, 7.700.000 neto): NC 42 por 2.310.000 + IVA del 9/12/2025 (enviada en CORREO-T-NC-42).")
    h7.add(VALE, [SERGIO], at("2025-12-05", "12:15"), cc=[JULI], body="""
Sergio, ¿cómo estás?

Te confirmo por escrito lo que te adelanté por teléfono: les hacemos una bonificación del 30% sobre el saldo de la campaña, es decir $ 2.310.000 + IVA sobre los $ 7.700.000 + IVA de la factura A 0003-00001377. Carolina les emite la nota de crédito la semana que viene y pueden pagar la factura neta de la nota.

Lamento de nuevo lo que pasó. Para la campaña del primer trimestre armamos el calendario de aprobaciones con fechas fijas y un margen de dos semanas antes de la entrega.

Saludos,
Valeria
""")
    h7.add(SERGIO, [VALE], at("2025-12-05", "15:40"), cc=[JULI], body="""
Valeria, de acuerdo. Gracias por resolverlo rápido. Espero la nota de crédito para liberar el pago.

Sergio
""")
    return [ar, rm, h6, h7]


# =================================================================== H08 / H17 · Northfield remittances
def _remit(key, hecho, ref, pay, adv_at, inv, amount, cob_id, desc, ack_at):
    att = northfield_remittance(ref, D.pdate(pay), inv, amount)
    r = INV_BY_ID[inv]
    t = Thread(key, f"Remittance Advice - Payment {ref} - Brote Sur Comunicacion SRL", labels=cob("Northfield"),
               hecho=hecho, tipo="cobranza", ref=f"{inv};{cob_id}",
               nota=f"{cob_id} ({D.pdate(pay).strftime('%d/%m/%Y')}, transferencia bancaria, USD {f'{amount:,}'.replace(',', '.')}) cancela "
                    f"{inv}. El aviso de pago tiene fecha posterior al cobro.")
    t.add(NF_AP, [CARO_EN], adv_at, cc=[MEGAN], att=[att], body=f"""
Hello,

Please find attached the remittance advice for payment {ref}, in the amount of USD {amount:,}.00.

The payment was released on {D.pdate(pay).strftime('%B %-d, %Y')} by international wire to the bank account on file. It settles invoice E {int(r['pv']):04d}-{int(r['numero']):08d} dated {D.pdate(r['fecha']).strftime('%B %-d, %Y')} ({desc}).

Thank you,
""")
    t.add(CARO_EN, [NF_AP], ack_at, cc=[MEGAN], body=f"""
Hi,

Thank you. We confirm the USD {amount:,}.00 was credited to our account at {BANCO}.
Invoice E {int(r['pv']):04d}-{int(r['numero']):08d} is now fully paid.

Best regards,
Carolina
""")
    return t


def h08():
    return _remit("CORREO-H08", "H08", "NF-251229-0412", "2025-12-26", at("2025-12-29", "13:05"), "FE 00004-00000019",
                  22000, "COB-0103", "Holiday campaign content", at("2025-12-29", "15:40"))


def h17():
    return _remit("CORREO-H17", "H17", "NF-260710-0277", "2026-07-08", at("2026-07-10", "12:18"), "FE 00004-00000021",
                  16000, "COB-0170", "Summer collection social content", at("2026-07-10", "14:02"))


# =================================================================== H09 · socios, retiro de utilidades 2025 (confidencial)
def h09():
    t = Thread("CORREO-H09", "Utilidades 2025", labels=lab(VALE, "Socios"), hecho="H09", tipo="socios",
               ref="Acta 23", confidencial=True,
               nota="Confidencial, solo socios. Distribución a cuenta del resultado 2025: ARS 96.000.000, 48 M por socio, "
                    "resuelta por Acta N° 23 y transferida desde el banco el 20/1/2026.")
    t.add(VALE, [TOMI], at("2026-01-19", "20:12"), body=f"""
Tomi:

Sarmiento me mandó hoy el cierre preliminar de 2025. Antes de impuestos da bastante mejor de lo que pensábamos, aun con el atraso de Maleva y la bonificación a Norte Grande.

Te propongo retirar 96 millones a cuenta del resultado, 48 para cada uno. Mirando la caja:

- En el banco queda lo necesario para los sueldos y las cargas de enero y febrero, el anticipo de Ganancias y el alquiler, más lo que entra de Lácteos y Ribera en febrero.
- No tocamos el plazo fijo.

Si estás de acuerdo, mañana a las 9 firmamos el acta con Sarmiento en el estudio y transfiero en el día. Esto no lo hablemos en la oficina.

V.
""", sig=False)
    t.add(TOMI, [VALE], at("2026-01-19", "21:40"), body="""
De acuerdo con los 48. Yo dejaría un poco más de colchón por si Maleva se vuelve a atrasar, pero con el plazo fijo intacto estamos bien.

Mañana a las 9 estoy.

T.
""", sig=False)
    t.add(VALE, [TOMI], at("2026-01-20", "12:25"), body="""
Firmada el acta 23 y transferido: 48.000.000 a cada uno desde la cuenta del banco. Sarmiento se lleva una copia para el libro.

V.
""", sig=False)
    return t


# =================================================================== H10 · Puentes Verdes necesita factura B
def h10():
    bad, nc, good = "FA 00003-00001402", "NCA 00003-00000043", "FB 00003-00000227"
    t = Thread("CORREO-H10", "Factura febrero - somos exentos", labels=cob("Puentes Verdes"), hecho="H10",
               tipo="cobranza", ref=f"{bad};{nc};{good}",
               nota="FA 1402 (4/2/2026) a una fundación exenta: se anula con NCA 43 y se emite FB 227 el 5/2. El contrato "
                    "CT-R8-2026 dice «Factura B».")
    t.add(INES, [CARO], at("2026-02-04", "15:10"), body=f"""
Hola Carolina:

Recibimos la factura del abono de febrero, pero vino como Factura A ({num(bad)}). La Fundación es exenta de IVA y necesitamos Factura B, como el año pasado; si no, el contador no la puede cargar.

¿Nos la pueden rehacer?

Gracias,
Inés
""")
    t.add(CARO, [INES], at("2026-02-04", "17:40"), cc=[FACU], body=f"""
Hola Inés:

Tenés razón, disculpas. Con el contrato nuevo se cargó mal el tipo de comprobante en el sistema.

Mañana a primera hora te mando la nota de crédito que anula la {num(bad)} y la Factura B correcta. Ya lo corregí para los meses que siguen.

Saludos,
""")
    return t


# =================================================================== H12 · Carolina le explica a Luciano la planilla Cobranzas 2026
def h12():
    t = Thread("CORREO-H12", "Cobranzas 2026 - cómo cargarla", labels=lab(CARO, "Administración"), hecho="H12",
               tipo="hecho", ref="Planillas/Cobranzas 2026.xlsx",
               nota="Cobranzas 2026 cambia de estructura: una fila por factura (2025 tenía una hoja por mes y una fila por "
                    "cliente). Los clientes van con otro apodo que en 2025.")
    t.add(CARO, [LUCHO], at("2026-03-02", "17:45"), att=[drive("Planillas/Cobranzas 2026.xlsx")], body="""
Lucho, te dejo por escrito lo que vimos hoy, así lo tenés a mano cuando yo no esté.

La planilla de 2026 cambió:

1. Ya no hay una hoja por mes. Es una sola hoja, «Facturas 2026», con una fila por factura (no por cliente).
2. Columnas: N° de factura, fecha, cliente, concepto, total, vencimiento, cobrado, fecha de cobro, retenciones, saldo, estado, días de atraso y comentario.
3. Cuando un cliente paga en dos partes (Maleva, por ejemplo), no abras otra fila: sumás en «Cobrado» y ponés la segunda fecha en el comentario.
4. Las retenciones van en «Ret. $» con el número de certificado en el comentario. Lácteos, Ribera y Cuesta Alta retienen siempre.
5. Los nombres de los clientes no son los mismos que en 2025: Lácteos es «LACTEOS DP», Cuesta Alta es «Bodega CA», Ribera es «Ribera Desarrollos». No los cambies, que el tablero de Valeria busca por esos nombres.
6. Los cobros por link de Mercado Pago entran netos de comisión. En «Cobrado» va el importe bruto; la comisión la carga Colppy aparte.

Las de enero y febrero ya están cargadas. Desde marzo las cargás vos y yo las reviso los viernes.

Caro
""", sig=False)
    t.add(LUCHO, [CARO], at("2026-03-02", "18:20"), body="""
Caro, gracias. Una duda: las facturas que se anulan con nota de crédito, ¿las dejo en la planilla o las borro?

Lucho
""", sig=False)
    t.add(CARO, [LUCHO], at("2026-03-03", "09:10"), body="""
Las dejás, con estado «Anulada» y en el comentario el número de la nota de crédito. Nunca borres filas.

Caro
""", sig=False)
    return t


# =================================================================== H14 / H15 · pauta de Ribera Sur (M-05)
def h14():
    t = Thread("CORREO-H14", "Plan de medios lanzamiento Ribera Sur (M-05)", labels=lab(JULI, "Clientes/Ribera"),
               hecho="H14", tipo="pauta", ref="M-05;P-26-03",
               nota="Lorena aprueba el plan v3 en el día del kick-off (25/3/2026): ARS 18 M en dos tandas, abril (T1, "
                    "20/4 al 3/5) y fines de mayo (T2, preventa del 30 y 31/5). Se refactura aparte con fee del 10%.")
    t.add(FLOR, [LORENA], at("2026-03-25", "15:48"), cc=[FACU, JULI],
          att=[drive("Clientes/Grupo Ribera/Pauta/Plan de medios M-05 Ribera Sur v3 (aprobado).xlsx")], body="""
Lorena, ¿cómo estás?

Te paso la versión 3 del plan de medios para el lanzamiento de Ribera Sur, con los cambios que charlamos hoy en el lote:

- Inversión total: ARS 18.000.000 (Meta y Google), en dos tandas.
- Tanda 1, del 20/4 al 3/5: apertura de la sala y agenda de visitas. ARS 14.000.000.
- Tanda 2, a fines de mayo: preventa del 30 y 31/5. ARS 4.000.000 (Meta 2,5 M y Google 1,5 M).
- Segmentación: zona sur del GBA y CABA, 30 a 55 años, con exclusión de los compradores de Ribera Norte.

Como siempre, la inversión la pagamos nosotros con la tarjeta de la agencia y se refactura al cierre de cada tanda, con el fee de gestión del 10%.

Saludos,
Florencia
""")
    t.add(LORENA, [FLOR], at("2026-03-25", "18:05"), cc=[FACU, JULI], body="""
Florencia, aprobado el plan v3 por ARS 18.000.000 en las dos tandas.

La refacturación mandala a mí con copia a administración, que la carga Compras.

Lorena
""")
    t.add(LORENA, [FACU], at("2026-06-15", "12:40"), cc=[FLOR, JULI], body="""
Facundo, Florencia:

Les comparto el número: al 15 de junio llevamos 34 reservas en Ribera Sur, 21 de ellas de la preventa del fin de semana del 30. Martín está muy contento.

Lorena
""")
    return t


def h15():
    fa = "FA 00003-00001429"
    t = Thread("CORREO-H15", "Refacturación pauta abril - Ribera Sur (M-05)", labels=lab(CARO, "Cobranzas", CARO, "Ribera"),
               hecho="H15", tipo="pauta", ref=f"M-05;{fa}",
               nota="Tanda 1: 14.000.000 + fee 10% = FA 1429 por 15.400.000 neto (5/5/2026). La tanda 2 (4.000.000, fines "
                    "de mayo) queda «pendiente refacturar» y nunca se refactura.")
    t.add(FLOR, [LORENA], at("2026-05-05", "11:20"), cc=[CARO, FACU], body=f"""
Lorena, buen día.

Te envío la refacturación de la primera tanda de pauta de Ribera Sur (20/4 al 3/5):

- Inversión en Meta y Google: ARS 14.000.000.
- Fee de gestión (10%): ARS 1.400.000.
- Factura {num(fa)}: $ 15.400.000 + IVA, total {tot(fa)}.

La factura te la mandó Caro esta mañana, con copia a Pagos. El detalle de consumos por plataforma te lo mando en el reporte de cierre de la tanda 2, a fines de mayo.

Saludos,
Florencia
""")
    t2 = Thread("CORREO-M05-T2", "Ribera Sur - tanda 2 de pauta activa", labels=lab(CARO, "Administración"),
                tipo="pauta", ref="M-05",
                nota="Tanda 2: ARS 4.000.000 (Meta 2,5 M y Google 1,5 M), activa el 27/5/2026. Pendiente de refacturar; "
                     "en la planilla «Pauta a refacturar» sigue pendiente y nunca se emitió la factura.")
    t2.add(FLOR, [CARO], at("2026-05-27", "17:02"), body="""
Caro, quedó activa la tanda 2 de Ribera Sur para la preventa del 30 y 31: ARS 4.000.000, Meta 2,5 M y Google 1,5 M, con la tarjeta de la agencia.

La anoté en «Pauta a refacturar» como pendiente. Cuando cierre la tanda te paso los consumos y la refacturamos con el fee, como la de abril.

Flor
""", sig=False)
    t2.add(CARO, [FLOR], at("2026-05-28", "09:15"), body="""
Dale, Flor. Avisame cuando cierre.

Caro
""", sig=False)
    return [t, t2]


# =================================================================== H16 / H18 · Ombú: rescisión y factura de agosto
def h16():
    t = Thread("CORREO-H16", "Ferretería Ombú - rescisión del contrato de abono", labels=lab(VALE, "Clientes"),
               hecho="H16", tipo="contrato", ref="CT-R4-2022",
               nota="Nota de rescisión del 25/6/2026 con 30 días de preaviso: último mes del abono julio 2026 (CT-R4-2022 "
                    "termina el 31/7). Motivo: recorte de presupuesto del segundo semestre.")
    t.add(HECTOR, [FACU], at("2026-06-25", "12:05"), cc=[VALE],
          att=[contrato("Ferretería Ombú/Ombú - nota de rescisión del abono (junio 2026).pdf")], body="""
Facundo, Valeria:

Les adjunto la nota formal. Con el recorte de presupuesto que nos bajó el directorio para el segundo semestre, damos de baja el contrato de abono con el preaviso de 30 días de la cláusula de rescisión. El último mes es julio.

Les agradezco mucho estos cuatro años. Con Marta vamos a seguir con el newsletter por nuestra cuenta, al menos por ahora.

Saludos,
Héctor
""")
    t.add(FACU, [HECTOR], at("2026-06-25", "13:30"), cc=[VALE], body="""
Héctor, recibida la nota. Lamentamos la decisión, pero la entendemos.

Julio sale completo: las 12 piezas y el newsletter N° 51. A fin de mes te mando los archivos abiertos de las plantillas, así Marta puede seguir.

Saludos,
Facundo
""")
    t.add(VALE, [HECTOR], at("2026-06-25", "18:44"), cc=[FACU], body="""
Héctor, gracias por avisar con tiempo. Fueron cuatro años muy lindos de trabajo. Si a fin de año cambia el presupuesto, acá estamos.

Un abrazo,
Valeria
""")
    return t


def ombu_newsletter():
    t = Thread("CORREO-OMBU-NL51", "Newsletter N° 51 - julio 2026 para aprobar", labels=lab(JULI, "Clientes/Ombú"),
               tipo="entrega", ref="CT-R4-2022",
               nota="Último newsletter de Brote Sur para Ombú (N° 51, julio 2026). Héctor: el de agosto lo arman ellos "
                    "con Marta. No hay grilla de agosto.")
    t.add(FACU, [HECTOR], at("2026-07-08", "16:10"), cc=[OMBU_ADM, JULI],
          att=[drive("Clientes/Ferretería Ombú/Grillas/2026/OMBU grilla 07.2026.xlsx")], body="""
Héctor, ¿cómo estás?

Te paso para aprobar el newsletter N° 51 de julio: ofertas de invierno en calefacción y herramientas eléctricas, la charla de seguridad en altura y el recordatorio del horario de vacaciones de invierno. Está en la última fila de la grilla de julio, con el link a la vista previa.

Si lo aprobás hoy, sale el martes 14 a las 9.

Saludos,
Facundo
""")
    t.add(HECTOR, [FACU], at("2026-07-09", "10:22"), cc=[OMBU_ADM, JULI], body="""
Facundo, aprobado. Cambiale el horario del sábado: abrimos de 8 a 13.

El de agosto ya lo armamos nosotros con Marta, con las plantillas que nos pasás.

Gracias por todo.
Héctor
""")
    return t


def h18():
    fa, nc = "FA 00003-00001457", "NCA 00003-00000044"
    t = Thread("CORREO-H18", "Factura agosto 2026 - contrato finalizado", labels=cob("Ombú"), hecho="H18",
               tipo="cobranza", ref=f"{fa};{nc};CT-R4-2022",
               nota="FA 1457 (4/8/2026) se emitió por el abono de agosto con el contrato terminado el 31/7. Ombú la rechaza "
                    "por nota el 6/8; se anula con NC 44 del 10/8.")
    t.add(OMBU_ADM, [CARO], at("2026-08-06", "10:48"), cc=[HECTOR],
          att=[contrato("Ferretería Ombú/Ombu - rechazo factura agosto 2026.pdf")], body=f"""
Buenos días:

Recibimos la factura {num(fa)} por el abono de agosto 2026. El contrato de abono terminó el 31 de julio por la nota de rescisión del 25 de junio, de la que ustedes acusaron recibo, y en agosto no se prestó ningún servicio.

Adjuntamos la nota de rechazo. Les pedimos que anulen la factura con la nota de crédito correspondiente.

Saludos,
""")
    t.add(CARO, [OMBU_ADM], at("2026-08-06", "12:15"), cc=[HECTOR, FACU], body="""
Marta, buenos días. Tienen razón: la factura salió por un error en la carga de los abonos de agosto. La anulamos con nota de crédito esta semana.

Disculpas.
""")
    t.add(CARO, [OMBU_ADM], at("2026-08-10", "15:30"), cc=[HECTOR, FACU],
          att=[contrato("Ferretería Ombú/Respuesta a Ombu - NC 0003-00000044 (anulacion FA agosto).pdf")], body=f"""
Marta:

Adjuntamos nuestra respuesta. La nota de crédito {num(nc)} por {tot(nc)}, que anula la factura {num(fa)}, se la mandamos al mediodía desde esta casilla. Con esto la cuenta de Ombú queda en cero.

Saludos,
""")
    return t


# =================================================================== Maleva 2026: intimación (H20), pago a cuenta (H21), pausa, H23
def maleva_2026():
    jul, ago, sep = "FA 00003-00001448", "FA 00003-00001455", "FA 00003-00001466"
    deuda = sum(m(x) for x in (jul, ago, sep))
    h20 = Thread("CORREO-H20", "Intimación de pago - Tienda Maleva S.R.L.", labels=lab(VALE, "Clientes"), hecho="H20",
                 tipo="cobranza", ref=f"{jul};{ago};{sep}",
                 nota="Intimación de la Dra. Paula Ibarguren (asesora legal de Brote Sur) por las facturas de julio, agosto "
                      "y septiembre. La carta documento salió el mismo día por Correo Argentino.")
    h20.add(IBARGUREN, [MARTINA], at("2026-10-14", "11:05"), cc=[VALE], body=f"""
Sra. Martina Quiroga
Socia gerente — Tienda Maleva S.R.L.

De mi consideración:

En mi carácter de letrada apoderada de Brote Sur Comunicación S.R.L., y en relación con el contrato de abono de servicios de comunicación CT-R5-2023, le informo que a la fecha se encuentran impagas las siguientes facturas, todas vencidas:

- {num(jul)} (abono julio 2026): {tot(jul)}, vencida el {dm(INV_BY_ID[jul]['vto_pago'])}.
- {num(ago)} (abono agosto 2026): {tot(ago)}, vencida el {dm(INV_BY_ID[ago]['vto_pago'])}.
- {num(sep)} (abono septiembre 2026): {tot(sep)}, vencida el {dm(INV_BY_ID[sep]['vto_pago'])}.

Total adeudado: {ars(deuda)}, más los intereses que correspondan.

Por la presente la intimo en forma fehaciente a cancelar la suma adeudada, o a acordar por escrito un plan de pagos, dentro de los quince (15) días de recibida la presente, bajo apercibimiento de suspender la prestación de los servicios conforme a la cláusula de mora del contrato y de iniciar las acciones legales pertinentes.

Hoy se remitió carta documento con el mismo contenido al domicilio social.

Atentamente,
""")
    h21 = Thread("CORREO-H21", "Pago a cuenta - Maleva", labels=cob("Maleva"), hecho="H21", tipo="cobranza",
                 ref=f"{jul};COB-0223",
                 nota="COB-0223 (20/10/2026): ARS 1.000.000 por link de Mercado Pago desde la cuenta personal de Martina, "
                      "imputado a cuenta de julio (FA 1448 queda parcial). Promete el resto en noviembre.")
    h21.add(MARTINA, [CARO], at("2026-10-20", "19:31"), cc=[FACU], body="""
Caro, te acabo de pagar $ 1.000.000 con el link de MP, desde mi cuenta. Es a cuenta de julio.

El resto lo pago en noviembre, cuando entre lo de CyberMonday. Por favor, que la abogada no siga con esto.

Martina

Enviado desde mi iPhone
""", sig=False)
    h21.add(CARO, [MARTINA], at("2026-10-21", "10:05"), cc=[FACU, VALE], body=f"""
Martina, recibido. Lo imputé a cuenta de la factura de julio ({num(jul)}), que queda con un saldo de $ {D.num(m(jul) - 1000000)}.

Siguen pendientes agosto, septiembre y la de octubre que les llegó este mes. Para frenar la intimación, Valeria necesita un plan de pagos por escrito con fechas. ¿Me lo mandás esta semana?

Saludos,
""")
    pausa = Thread("CORREO-MALEVA-PAUSA", "Maleva - pausa de publicaciones desde el 16/11", labels=lab(VALE, "Clientes"),
                   tipo="cobranza", ref="CT-R5-2023;FA 00003-00001483",
                   nota="Aviso de pausa del 13/11/2026: desde el 16/11 no se publica (11 piezas de noviembre quedan sin "
                        "salir, Black Friday incluido). Noviembre ya estaba facturado completo (FA 1483).")
    pausa.add(FACU, [MARTINA], at("2026-11-13", "16:40"), cc=[VALE, CARO], body="""
Martina, ¿cómo estás?

Te escribo por algo que no me gusta tener que decirte. Como no llegó el plan de pagos y siguen pendientes julio (saldo), agosto, septiembre y octubre, a partir del lunes 16 pausamos las publicaciones del abono, como prevé la cláusula de mora del contrato y como te anticipó la intimación.

Lo que ya está publicado queda. La grilla de noviembre, con Black Friday, queda lista para salir el mismo día que regularicen.

Ojalá lo podamos resolver rápido.

Saludos,
Facundo
""")
    h23 = Thread("CORREO-H23", "Tienda Maleva - facturas vencidas (2° aviso)", labels=cob("Maleva"), hecho="H23",
                 tipo="cobranza", ref=f"{jul};{ago};{sep};FA 00003-00001474",
                 nota="Segundo recordatorio. Martina contesta que paga «la semana que viene». Al 30/11 seguía impago.")
    oct_ = "FA 00003-00001474"
    pend = m(jul) - 1000000 + sum(m(x) for x in (ago, sep, oct_))
    h23.add(CARO, [MARTINA], at("2026-11-18", "10:20"), cc=[FACU], body=f"""
Hola Martina:

Te escribo de nuevo por la deuda del abono. Al día de hoy está pendiente:

- {num(jul)} (julio): saldo $ {D.num(m(jul) - 1000000)}.
- {num(ago)} (agosto): {tot(ago)}.
- {num(sep)} (septiembre): {tot(sep)}.
- {num(oct_)} (octubre): {tot(oct_)}.

Total: {ars(pend)}. ¿Me confirmás una fecha de pago? CVU {CVU}, a nombre de Brote Sur Comunicación S.R.L.

Saludos,
""")
    h23.add(MARTINA, [CARO], at("2026-11-18", "22:47"), cc=[FACU], body="""
Caro, la semana que viene te pago. Estoy esperando que me liquiden las ventas de CyberMonday.

M.

Enviado desde mi iPhone
""", sig=False)
    return [h20, h21, pausa, h23]


# =================================================================== H22 · Kunan pide plazo para el saldo
def h22():
    fa = "FA 00003-00001470"
    t = Thread("CORREO-H22", "Kunan Tech - factura saldo lanzamiento app", labels=lab(JULI, "Clientes/Kunan"), hecho="H22",
               tipo="cobranza", ref=f"{fa};P-26-08",
               nota="A-1470 (saldo 50%, 17.787.000 total) vencida el 26/9/2026. El 28/10 Bruno Salvatierra pide esperar al "
                    "cierre de la ronda de inversión (estimado enero 2027).")
    t.add(CARO, [BRUNO_S], at("2026-10-07", "10:12"), cc=[JULI], att=[arca(fa)], body=f"""
Hola Bruno, ¿cómo estás?

Te escribo por la factura {num(fa)} del saldo del lanzamiento de la app, por {tot(fa)}, que venció el {dm(INV_BY_ID[fa]['vto_pago'])}. Te la adjunto de nuevo.

¿Me podés confirmar la fecha de pago?

Saludos,
""")
    t.add(CARO, [BRUNO_S], at("2026-10-21", "11:40"), cc=[JULI], body=f"""
Bruno, te escribo de nuevo por la {num(fa)}. ¿Tenés novedades?

Saludos,
""")
    t.add(BRUNO_S, [JULI], at("2026-10-28", "18:52"), cc=[CARO], body="""
Julieta, te escribo a vos porque es un tema delicado.

No vamos a poder pagar el saldo ahora. Estamos cerrando una ronda de inversión y el directorio decidió no comprometer caja hasta tenerla firmada; estimamos enero. Ya se lo adelanté a Valeria en la reunión de cierre.

La deuda la reconocemos, obviamente. Si necesitan algo por escrito para su contador, lo firmo.

Bruno
""")
    t.add(JULI, [BRUNO_S], at("2026-10-29", "10:15"), cc=[CARO, VALE], body="""
Bruno, gracias por avisar con claridad.

Lo hablo con Valeria y te respondo esta semana. Mientras tanto, sí, mandanos una nota firmada que reconozca la deuda y la fecha estimada de pago.

Julieta
""")
    return t


# =================================================================== H13 · respuesta de los socios a Grupo Ensamble
def ensamble_reply(t):
    """Appended to CORREO-H13 after MEET-12 (4/11/2026): decline selling equity; propose a commercial alliance with
    Ensamble Medios without equity."""
    t.add(VALE, [ENSAMBLE], at("2026-11-06", "10:20"), cc=[TOMI], reply_to=0, body="""
Ricardo, ¿cómo estás?

Perdón por la demora. Quisimos pensarlo con tiempo y con los números de este año a la vista. Te escribo en nombre de los dos.

Les agradecemos mucho la propuesta y el interés, pero decidimos no vender cuotas de Brote Sur, ni ahora ni con una opción a futuro. Nos importa seguir decidiendo solos sobre el equipo, los clientes y hacia dónde va la agencia.

Lo que sí nos interesa es trabajar con ustedes. Te proponemos una alianza comercial con Ensamble Medios, sin participación societaria:

1. Cuando un cliente nuestro necesite compra de medios fuera de lo digital (TV, radio, vía pública), la hace Ensamble Medios. La relación con el cliente sigue siendo nuestra, y también el fee de gestión de la pauta digital que ya hacemos.
2. Derivaciones en los dos sentidos: los clientes de Ensamble que necesiten creatividad, contenido o redes en Buenos Aires vienen a Brote Sur, y nosotros les pasamos los que necesiten planificación de medios grande.
3. Por cada derivación que se concrete, el que deriva cobra un porcentaje del fee del primer año. El número lo definimos juntos.
4. Un acuerdo de un año, renovable, con salida libre con 60 días de aviso.

Si les interesa, armamos un borrador y lo vemos en un almuerzo en diciembre.

Un abrazo,
Valeria
""")
    t.add(ENSAMBLE, [VALE], at("2026-11-09", "18:15"), cc=[TOMI], body="""
Valeria, Tomás:

Gracias por la respuesta, y por la franqueza. Me imaginaba algo así: se nota cuánto les importa la agencia.

La alianza nos interesa. Lo hablé con el directorio y con Ensamble Medios: el punto 1 lo vemos bien, el 2 también. En el 3 vamos a querer hablar del porcentaje y de cómo medimos «concretada», pero es un detalle.

Almorcemos la segunda semana de diciembre. Llevo a Mauricio, que dirige Ensamble Medios.

Un abrazo,
Ricardo
""")
    return t


def threads():
    out = [h01(), h03(), h05()]
    out += norte_grande()
    out += [h08(), h09(), h10(), h12(), h14()]
    out += h15()
    out += [h16(), ombu_newsletter(), h17(), h18()]
    out += maleva_2026()
    out += [h22()]
    return out
