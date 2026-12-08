"""Garbí (10): the card-terminal (virtual POS) contract signed with the bank in March 2024, as a full-length scanned
document: particular conditions with the fee table (0.40% min. 0.05 EUR for every EEA card, the rate the September
settlements break), general conditions, chargebacks, PCI-DSS, guarantees, term, termination, data protection, governing
law, three annexes and the signatures with the bank's stamp on the last page."""
import datetime as dt

from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, PageBreak, Spacer, Table, TableStyle

from comun import fmt_iban
from .base import D, DIR1, DIR2, EMP, IBAN, NIF, RAZON, path

BANK = EMP["bank"]
FUC = EMP["tpv_merchant_code"]
SIGNED = dt.date(2024, 3, 11)
BANK_NIF = "A08417690"  # fictional bank


def _cl(S, story, title, paras):
    story.append(D.P(title, "h3", S))
    for k, t in enumerate(paras, 1):
        story.append(D.P(t if t.startswith(("a)", "b)", "c)", "d)", "e)", "f)", "g)")) else f"{k}. {t}", "j", S))


def story():
    S = D.styles(10.5, "Times")
    st = []
    st += [D.P(BANK, "h1", S), D.P("Banca de Empresas · Servicios de Comercio Electrónico", "n", S), Spacer(1, 6 * mm),
           D.P("CONTRATO DE ADQUIRENCIA Y PRESTACIÓN DEL SERVICIO DE TERMINAL PUNTO DE VENTA VIRTUAL (TPV VIRTUAL) PARA COMERCIO ELECTRÓNICO", "h2", S),
           D.kv_table([("Número de contrato", f"TPV-{FUC}"), ("Código de comercio (FUC)", FUC), ("Terminal", EMP["tpv_terminal"]),
                       ("Oficina gestora", "0231 Sabadell - Rambla"), ("Fecha", SIGNED.strftime("%d/%m/%Y"))],
                      [55 * mm, 110 * mm], font_size=9, S=S), Spacer(1, 5 * mm),
           D.P("REUNIDOS", "h3", S),
           D.P(f"De una parte, {BANK}, con NIF {BANK_NIF} y domicilio social en Passeig de Gràcia 118, 08008 Barcelona, inscrita en el "
               "Registro Mercantil de Barcelona y en el Registro de Entidades de Crédito del Banco de España, representada en este acto por "
               "D.ª Marta Grau Esteve, directora de la oficina 0231, con poder suficiente (en adelante, «el Banco»).", "j", S),
           D.P(f"De otra parte, {RAZON}, con NIF {NIF} y domicilio en {DIR1}, {DIR2}, {EMP['registry']}, representada por D. Jordi "
               "Garbí Puig, en su condición de administrador único (en adelante, «el Comercio»).", "j", S),
           D.P("Ambas partes se reconocen capacidad legal suficiente para obligarse y", "j", S), D.P("EXPONEN", "h3", S),
           D.P("I. Que el Comercio desarrolla la actividad de comercio al por mayor de artículos de menaje y hogar (CNAE 4644) y comercializa "
               "sus productos a través del establecimiento en línea b2b.almacenesgarbi.com, dirigido a comercios minoristas.", "j", S),
           D.P("II. Que el Banco es entidad adquirente de operaciones de pago con tarjeta de las marcas Visa y Mastercard y presta el servicio "
               "de TPV virtual a través de una pasarela de pago homologada.", "j", S),
           D.P("III. Que el Comercio desea aceptar pagos con tarjeta en su establecimiento en línea y ambas partes acuerdan formalizar el "
               "presente contrato, que se compone de las Condiciones Particulares, las Condiciones Generales y los Anexos I a III, con "
               "sujeción a las siguientes", "j", S), PageBreak()]
    # particular conditions
    st += [D.P("CONDICIONES PARTICULARES", "h2", S),
           D.P("Las presentes Condiciones Particulares prevalecen sobre las Condiciones Generales en caso de discrepancia.", "j", S),
           D.P("1. Datos del establecimiento", "h3", S),
           D.kv_table([("Nombre comercial", "Garbí B2B"), ("URL", "https://b2b.almacenesgarbi.com"), ("Actividad / MCC", "Comercio mayorista de menaje · 5200"),
                       ("Volumen anual estimado", "2.400.000 € en operaciones con tarjeta"), ("Importe medio por operación", "1.800 €"),
                       ("Divisa de operación", "Euro"), ("Autenticación", "EMV 3-D Secure 2.x obligatoria")], [55 * mm, 110 * mm], font_size=8.5, S=S),
           D.P("2. Cuenta de abono y de adeudo", "h3", S),
           D.P(f"Las liquidaciones se abonarán y las comisiones, cuotas y devoluciones se adeudarán en la cuenta {fmt_iban(IBAN)}, de la que el "
               "Comercio es titular en el Banco.", "j", S),
           D.P("3. Tasas de descuento", "h3", S),
           D.P("El Banco aplicará sobre el importe de cada operación de venta las siguientes tasas de descuento, con un mínimo de 0,05 euros por "
               "operación. Las devoluciones no devengan tasa de descuento.", "j", S)]
    t = [["Tipo de tarjeta", "Ámbito de emisión", "Tasa de descuento", "Mínimo por operación"],
         ["Débito y prepago de particulares (Visa, Mastercard)", "Espacio Económico Europeo", "0,40 %", "0,05 €"],
         ["Crédito de particulares (Visa, Mastercard)", "Espacio Económico Europeo", "0,40 %", "0,05 €"],
         ["Empresa y corporativas (Visa Business, Mastercard Business/Corporate)", "Espacio Económico Europeo", "0,40 %", "0,05 €"],
         ["Todas las tarjetas", "Fuera del Espacio Económico Europeo", "1,95 %", "0,30 €"]]
    st += [D.table(t, [70 * mm, 42 * mm, 26 * mm, 28 * mm], right=(2, 3), font_size=8.3, S=S), Spacer(1, 3 * mm),
           D.P("4. Otras comisiones y cuotas", "h3", S)]
    t = [["Concepto", "Importe"], ["Cuota mensual de mantenimiento del TPV virtual (cargo el día 3 de cada mes)", "24,20 €"],
         ["Alta del servicio e integración de la pasarela", "Exento"], ["Gestión de contracargo (por cada contracargo recibido)", "15,00 €"],
         ["Solicitud de copia de comprobantes de operación", "6,00 €"], ["Cambio de cuenta de abono", "Exento"]]
    st += [D.table(t, [136 * mm, 30 * mm], right=(1,), font_size=8.3, S=S),
           D.P("5. Plazo de abono", "h3", S),
           D.P("Las operaciones aceptadas cada día natural hasta las 23:59 horas se liquidarán y abonarán en la cuenta de abono el día hábil "
               "siguiente (D+1), por su importe bruto deducidas las tasas de descuento de la cláusula 3 y las devoluciones del día.", "j", S),
           D.P("6. Información", "h3", S),
           D.P("El Banco pondrá a disposición del Comercio, a través de la banca en línea, el detalle diario de operaciones y una liquidación "
               "mensual con indicación, por día, del número de operaciones, el importe bruto, la tasa aplicada, la comisión y el importe neto "
               "abonado.", "j", S), PageBreak()]
    # general conditions
    st.append(D.P("CONDICIONES GENERALES", "h2", S))
    _cl(S, st, "PRIMERA. Objeto", [
        "El presente contrato regula la prestación por el Banco al Comercio del servicio de adquirencia de operaciones de pago con tarjeta "
        "realizadas a distancia en el establecimiento en línea identificado en las Condiciones Particulares, mediante el TPV virtual.",
        "El servicio comprende la autorización de las operaciones, su compensación con las marcas de tarjeta, la liquidación al Comercio y la "
        "gestión de devoluciones, contracargos e incidencias.",
        "El Comercio no podrá utilizar el TPV virtual para operaciones de un establecimiento distinto, ni para actividades diferentes de la "
        "declarada, sin el consentimiento previo y escrito del Banco."])
    _cl(S, st, "SEGUNDA. Obligaciones del Comercio", [
        "Aceptar como medio de pago todas las tarjetas de las marcas indicadas, sin aplicar recargos al titular por el uso de la tarjeta.",
        "Exhibir en su sitio web, de forma clara, la identidad del Comercio, su domicilio, las condiciones de venta, de entrega, de devolución y "
        "de reembolso, y la política de privacidad.",
        "Utilizar la autenticación reforzada del titular (EMV 3-D Secure) en todas las operaciones, salvo en las exenciones admitidas por la "
        "normativa de servicios de pago.",
        "Entregar los bienes en los plazos ofrecidos y conservar durante al menos dieciocho meses la justificación de la entrega de cada pedido "
        "pagado con tarjeta, que deberá aportar al Banco cuando éste la requiera.",
        "Efectuar las devoluciones a los titulares exclusivamente sobre la misma tarjeta con la que se realizó la operación original y por un "
        "importe no superior a ésta.",
        "Comunicar al Banco cualquier cambio en su actividad, titularidad, dirección web o datos de contacto con una antelación mínima de "
        "quince días."])
    _cl(S, st, "TERCERA. Obligaciones del Banco", [
        "Mantener operativa la pasarela de pago con una disponibilidad mensual mínima del 99,5%, salvo paradas programadas comunicadas con "
        "antelación.",
        "Abonar las operaciones en el plazo pactado en las Condiciones Particulares.",
        "Facilitar al Comercio la documentación técnica de integración y el soporte necesario durante el horario de atención a comercios."])
    _cl(S, st, "CUARTA. Liquidación y abono de las operaciones", [
        "El Banco liquidará diariamente las operaciones aceptadas y abonará su importe en la cuenta de abono en el plazo indicado en la cláusula "
        "5 de las Condiciones Particulares, deduciendo las tasas de descuento y, en su caso, las devoluciones y contracargos.",
        "El abono se efectuará con la referencia del código de comercio y la fecha de las operaciones liquidadas, de forma que el Comercio pueda "
        "identificar cada liquidación diaria en su extracto.",
        "Las cuotas fijas mensuales se adeudarán por separado en la cuenta de adeudo."])
    _cl(S, st, "QUINTA. Comisiones", [
        "El Comercio abonará al Banco las tasas de descuento, comisiones y cuotas que figuran en las cláusulas 3 y 4 de las Condiciones "
        "Particulares, que incluyen las tasas de intercambio y las tasas de las marcas.",
        "Las tasas de descuento se aplicarán sobre el importe bruto de cada operación de venta, con independencia del tipo de tarjeta dentro de "
        "cada categoría, y no se aplicarán a las devoluciones.",
        "Los impuestos que en su caso graven estas comisiones serán por cuenta del Comercio."])
    _cl(S, st, "SEXTA. Modificación de las condiciones", [
        "Cualquier modificación de las tasas de descuento, comisiones o cuotas pactadas deberá ser comunicada por escrito al Comercio con una "
        "antelación mínima de dos meses a su entrada en vigor.",
        "La modificación requerirá la aceptación expresa del Comercio, que deberá constar por escrito o mediante firma electrónica. A falta de "
        "aceptación expresa se mantendrán las condiciones aquí pactadas, sin perjuicio del derecho de cualquiera de las partes a resolver el "
        "contrato conforme a la cláusula decimocuarta.",
        "Las modificaciones que resulten de cambios normativos o de las tasas fijadas por las marcas se trasladarán al Comercio con la misma "
        "antelación, acompañadas de la justificación correspondiente."])
    _cl(S, st, "SÉPTIMA. Devoluciones", [
        "El Comercio podrá realizar devoluciones totales o parciales de operaciones previamente liquidadas a través del módulo de administración "
        "del TPV virtual. Su importe se adeudará en la liquidación del día en que se realicen.",
        "Las devoluciones no generan tasa de descuento ni reintegran la tasa cobrada por la operación original."])
    _cl(S, st, "OCTAVA. Contracargos y retrocesiones", [
        "Cuando un titular o su entidad emisora impugnen una operación, el Banco podrá adeudar su importe al Comercio, junto con la comisión de "
        "gestión de contracargo, si el Comercio no acredita en el plazo de diez días naturales la autorización del titular y la entrega del bien.",
        "Las operaciones realizadas sin autenticación reforzada cuando ésta fuera exigible serán por cuenta y riesgo del Comercio.",
        "Si el porcentaje de contracargos superase el 1% del número de operaciones de un mes, el Banco podrá exigir las garantías previstas en la "
        "cláusula novena o suspender el servicio."])
    _cl(S, st, "NOVENA. Retenciones y garantías", [
        "El Banco podrá retener el abono de operaciones sospechosas de fraude durante el tiempo necesario para su verificación, informando al "
        "Comercio de forma inmediata.",
        "En caso de riesgo de contracargos superior al habitual, el Banco podrá exigir la constitución de un depósito o aval por un importe no "
        "superior al de las operaciones de los últimos treinta días.",
        "El Comercio autoriza al Banco a compensar cualquier cantidad que le adeude en virtud de este contrato con los saldos de la cuenta de abono."])
    _cl(S, st, "DÉCIMA. Seguridad y normativa PCI-DSS", [
        "El Comercio no almacenará, procesará ni transmitirá datos completos de tarjetas en sus sistemas. La captura de los datos de la tarjeta "
        "se realizará exclusivamente en la página de pago alojada por la pasarela del Banco.",
        "El Comercio cumplimentará anualmente el cuestionario de autoevaluación PCI-DSS que corresponda a su modalidad de integración (SAQ A) y "
        "lo remitirá al Banco cuando éste lo solicite.",
        "El Comercio custodiará las claves de firma de las peticiones de pago y de acceso al módulo de administración, y comunicará de inmediato "
        "al Banco cualquier sospecha de compromiso."])
    _cl(S, st, "UNDÉCIMA. Responsabilidad", [
        "El Banco no será responsable de los daños derivados de interrupciones del servicio debidas a causas ajenas a su control, ni de la "
        "relación comercial entre el Comercio y sus clientes.",
        "El Comercio responderá frente al Banco de las sanciones que las marcas impongan por incumplimientos imputables al Comercio."])
    _cl(S, st, "DUODÉCIMA. Protección de datos", [
        "Cada parte tratará los datos personales a los que tenga acceso con ocasión de este contrato conforme al Reglamento (UE) 2016/679 y a la "
        "Ley Orgánica 3/2018. Los datos de los representantes firmantes se tratarán para la gestión del contrato y se conservarán durante su "
        "vigencia y los plazos de prescripción legal.",
        "Los datos de los titulares de tarjeta serán tratados por el Banco como responsable para la prestación del servicio de adquirencia y la "
        "prevención del fraude."])
    _cl(S, st, "DUODÉCIMA BIS. Prevención del blanqueo de capitales", [
        "El Comercio facilitará al Banco la información y documentación que éste le requiera en cumplimiento de la Ley 10/2010, de prevención "
        "del blanqueo de capitales y de la financiación del terrorismo, incluida la identificación de sus titulares reales.",
        "El Banco podrá suspender el servicio si el Comercio no aporta la documentación requerida en el plazo de quince días."])
    _cl(S, st, "DUODÉCIMA TER. Confidencialidad", [
        "Las partes guardarán confidencialidad sobre las condiciones económicas del contrato y sobre la información técnica intercambiada, salvo "
        "requerimiento legal o de las autoridades supervisoras.",
        "Esta obligación subsistirá durante tres años después de la terminación del contrato."])
    _cl(S, st, "DUODÉCIMA QUÁTER. Auditoría y control", [
        "El Comercio permitirá al Banco, con un preaviso razonable, verificar el cumplimiento de las obligaciones de seguridad y de entrega de "
        "los bienes, mediante la revisión de la documentación de pedidos pagados con tarjeta.",
        "Las marcas de tarjeta podrán exigir al Banco revisiones adicionales del Comercio en los programas de control de fraude y contracargos."])
    _cl(S, st, "DUODÉCIMA QUINQUIES. Fuerza mayor y cesión", [
        "Ninguna de las partes será responsable del incumplimiento debido a causas de fuerza mayor, incluidas las caídas generalizadas de las "
        "redes de las marcas de tarjeta.",
        "El Comercio no podrá ceder el contrato sin el consentimiento escrito del Banco. El Banco podrá ceder su posición a otra entidad de su "
        "grupo, comunicándolo al Comercio con un mes de antelación y sin alteración de las condiciones pactadas."])
    _cl(S, st, "DECIMOTERCERA. Duración", [
        "El contrato entra en vigor en la fecha de su firma y tiene duración indefinida."])
    _cl(S, st, "DECIMOCUARTA. Resolución", [
        "Cualquiera de las partes podrá resolver el contrato en cualquier momento con un preaviso de un mes, sin coste para el Comercio.",
        "El Banco podrá resolverlo con efecto inmediato en caso de fraude, incumplimiento grave de las cláusulas octava a décima o cambio no "
        "comunicado de la actividad.",
        "La resolución no afectará a las obligaciones derivadas de operaciones anteriores, en particular a los contracargos que se reciban dentro "
        "de los trece meses siguientes."])
    _cl(S, st, "DECIMOQUINTA. Comunicaciones", [
        f"Las comunicaciones entre las partes se realizarán por escrito a los domicilios indicados o, en el caso del Comercio, a la dirección "
        f"electrónica administracion@{EMP['email_domain']}. Las comunicaciones de modificación de condiciones requerirán, además, la aceptación "
        "prevista en la cláusula sexta."])
    _cl(S, st, "DECIMOSEXTA. Ley aplicable y jurisdicción", [
        "El presente contrato se rige por la ley española. Para cualquier controversia, las partes se someten a los juzgados y tribunales de "
        "Sabadell, con renuncia a cualquier otro fuero."])
    st.append(PageBreak())
    # annexes
    st += [D.P("ANEXO I. Especificaciones técnicas de integración", "h2", S),
           D.P("Modalidad de integración: redirección a la página de pago alojada (sin captura de datos de tarjeta en el Comercio).", "j", S),
           D.table([["Parámetro", "Valor"], ["Código de comercio (FUC)", FUC], ["Terminal", EMP["tpv_terminal"]], ["Moneda", "978 (EUR)"],
                    ["Tipo de transacción", "0 (autorización) · 3 (devolución)"], ["Formato de número de pedido", "4 a 12 caracteres, los 4 primeros numéricos"],
                    ["Firma de peticiones", "HMAC SHA-256 con clave secreta del comercio"], ["Notificación de resultado", "URL de notificación online (POST)"],
                    ["Entorno de pruebas", "Facilitado por el Banco durante la integración"]], [70 * mm, 96 * mm], font_size=8.3, S=S),
           Spacer(1, 4 * mm),
           D.P("El Comercio utilizará como número de pedido el identificador de carrito de su tienda en línea, completado con ceros a la izquierda "
               "hasta doce posiciones.", "j", S), Spacer(1, 6 * mm),
           PageBreak(), D.P("ANEXO II. Autorización de adeudo en cuenta", "h2", S),
           D.P(f"El Comercio autoriza al Banco a adeudar en la cuenta {fmt_iban(IBAN)} las tasas de descuento, comisiones, cuotas, devoluciones y "
               "contracargos derivados del presente contrato, así como a abonar en ella el importe de las liquidaciones.", "j", S),
           Spacer(1, 6 * mm),
           PageBreak(), D.P("ANEXO III. Folleto de tarifas e información precontractual entregada", "h2", S),
           D.table([["Concepto", "Tarifa estándar", "Tarifa pactada"],
                    ["Tasa de descuento tarjetas EEE particulares", "0,65 %", "0,40 %"],
                    ["Tasa de descuento tarjetas EEE empresa", "1,10 %", "0,40 %"],
                    ["Tasa de descuento tarjetas no EEE", "2,40 %", "1,95 %"],
                    ["Mínimo por operación (EEE)", "0,10 €", "0,05 €"],
                    ["Cuota mensual TPV virtual", "30,00 €", "24,20 €"],
                    ["Gestión de contracargo", "20,00 €", "15,00 €"]], [80 * mm, 40 * mm, 40 * mm], right=(1, 2), font_size=9, S=S),
           Spacer(1, 4 * mm),
           D.P("El Comercio declara haber recibido con antelación a la firma: el folleto de tarifas del servicio de TPV virtual, la guía de "
               "integración técnica, la guía de buenas prácticas contra el fraude en comercio electrónico y el modelo de cuestionario PCI-DSS SAQ A.",
               "j", S), PageBreak()]
    # signatures
    sig = Table([[D.P(f"Por {BANK}", "n", S), D.P(f"Por {RAZON}", "n", S)],
                 [D.Signature("bank-sig-grau"), D.Signature("jordi-sig")],
                 [D.P("D.ª Marta Grau Esteve\nDirectora oficina 0231", "s", S), D.P("D. Jordi Garbí Puig\nAdministrador único", "s", S)],
                 [D.Stamp(["BANC MEDITERRANI", "D'EMPRESES · Of. 0231"], seed="bank-stamp", color="#1F3F8F"),
                  D.Stamp(["ALMACENES GARBÍ", "DISTRIBUCIÓN S.L."], seed="garbi-stamp", color="#7A1F2B")]],
                colWidths=[85 * mm, 85 * mm])
    sig.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st += [D.P("Y en prueba de conformidad, las partes firman el presente contrato, compuesto por las Condiciones Particulares, las Condiciones "
               "Generales y los Anexos I a III, por duplicado y a un solo efecto, en el lugar y fecha indicados en el encabezamiento.", "j", S),
           Spacer(1, 8 * mm), KeepTogether(sig), Spacer(1, 10 * mm),
           D.P(f"Sabadell, a {SIGNED.day} de marzo de {SIGNED.year}.", "n", S)]
    return st


def contract():
    p = path("Banco y TPV", "TPV", "Contrato TPV virtual firmado 2024.pdf")
    D.scan_story(p, story(), seed="tpv-contract", when=dt.datetime(2024, 3, 12, 10, 0), title="", margins=(28, 28, 26, 26),
                 page_numbers="Página {p}")
    return p
