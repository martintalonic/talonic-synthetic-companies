"""Extended plan: Brote Sur's five internal policies (Administración/Políticas). Real length and wording; the figures
(petty-cash fund, approval limits, card, suppliers) are the ones the books and the other documents show."""
import datetime as dt
import os

from reportlab.platypus import Spacer, PageBreak

from .base import D, RAZON, DRIVE
from .cx_base import bs_letterhead
from .ext_contab import reg

mm = D.mm
Dt = dt.date
POL = os.path.join(DRIVE, "Administración", "Políticas")

# Each policy: (file name, format, date, author, title, version table, sections [(heading, [paragraphs | ('list', [...])])])
GASTOS = ("Política de gastos y viáticos v2 (enero 2026) - aprobada.pdf", "pdf", Dt(2026, 1, 5), "Carolina Méndez",
          "Política de gastos, viáticos y caja chica", [
              ("1.0", "15/03/2023", "Versión inicial (fondo fijo de $ 60.000).", "Valeria Ponce"),
              ("1.1", "02/12/2024", "Actualización del fondo fijo a $ 185.000 y de los topes por comprobante.", "Valeria Ponce"),
              ("2.0", "05/01/2026", "Fondo fijo de $ 300.000, nuevo tope por comprobante, control mensual del resumen de la "
                                    "tarjeta y responsable de caja (Luciano Ferreyra desde marzo).", "Valeria Ponce y Tomás Ledesma")], [
    ("1. Objetivo", [
        "Esta política establece cómo se autorizan, pagan, rinden y registran los gastos menores de la agencia, los viáticos "
        "del equipo y los consumos con la tarjeta corporativa. Busca que cada peso que sale de la caja o de la tarjeta tenga un "
        "comprobante, un motivo y un responsable, y que el registro en Colppy sea simple y oportuno.",
        "La política no reemplaza el criterio: ante una situación no prevista, consultar antes a Administración. Lo que no está "
        "autorizado expresamente se considera no autorizado."]),
    ("2. Alcance", [
        "Alcanza a los socios, a todo el personal en relación de dependencia y al pasante. Los freelancers y proveedores no "
        "rinden gastos: si un trabajo requiere un gasto a su cargo (traslados, insumos), debe estar incluido en su presupuesto u "
        "orden de trabajo.",
        "No incluye la compra de servicios de terceros para clientes (producción, imprenta, freelancers), que sigue la Política "
        "de compras, ni la inversión en pauta, que sigue el plan de medios aprobado por el cliente."]),
    ("3. Principios", [
        ("list", ["Necesidad: el gasto tiene que estar relacionado con un cliente, un proyecto o el funcionamiento de la oficina.",
                  "Razonabilidad: se elige la opción más económica que resuelva bien la necesidad.",
                  "Comprobante: todo gasto se respalda con factura o tique a nombre de Brote Sur (CUIT 30-71584236-6) o, si "
                  "no es posible, a consumidor final.",
                  "Oportunidad: los comprobantes se entregan dentro de los 5 días hábiles del gasto y nunca después del "
                  "cierre del mes.",
                  "Transparencia: nadie aprueba sus propios gastos."])]),
    ("4. Caja chica (fondo fijo)", [
        "4.1. La agencia mantiene un fondo fijo en efectivo de $ 300.000 (pesos trescientos mil) desde el 5 de enero de 2026. "
        "Hasta esa fecha el fondo era de $ 185.000. El responsable de la caja es Luciano Ferreyra desde marzo de 2026; antes lo "
        "fue Carolina Méndez. El efectivo se guarda en la caja de seguridad de Administración.",
        "4.2. La caja chica se usa solo para gastos menores y urgentes: traslados en taxi o remís, estacionamiento, cadetería y "
        "envíos puntuales, refrigerios para reuniones y rodajes, artículos de librería, ferretería, limpieza y botiquín.",
        "4.3. Tope por comprobante: $ 60.000 desde enero de 2026 ($ 40.000 hasta diciembre de 2025). Un gasto mayor se paga por "
        "transferencia, con factura a nombre de la agencia, y sigue la Política de compras. No se permite dividir un gasto en "
        "varios comprobantes para no superar el tope.",
        "4.4. El último día hábil de cada mes el responsable cierra la planilla de rendición (archivo 'Caja chica aaaa-mm' en "
        "Drive), adjunta la foto o el escaneo de cada comprobante en la carpeta del mes y hace el arqueo: el efectivo más los "
        "comprobantes debe sumar el fondo fijo.",
        "4.5. Con la rendición aprobada por Carolina Méndez se repone el fondo por el total rendido, mediante extracción de la "
        "cuenta corriente del Banco del Plata Austral. La rendición se contabiliza en Colppy por rubro (movilidad y viáticos, "
        "gastos de oficina, mensajería) y la reposición como movimiento entre banco y caja.",
        "4.6. Excepcionalmente, si se perdió el comprobante, se admite un vale de caja firmado por quien hizo el gasto y "
        "autorizado por Carolina Méndez, por hasta $ 15.000 y no más de uno por mes. El vale no da derecho a crédito fiscal.",
        "4.7. No se adelanta efectivo a cuenta de gastos futuros, salvo para rodajes, contra un vale con cargo de rendir dentro "
        "de las 48 horas."]),
    ("5. Movilidad", [
        "5.1. Se reintegran taxis y remises cuando: (a) se trasladan equipos o materiales; (b) la reunión o el rodaje termina "
        "después de las 21 horas; (c) el destino no tiene transporte público razonable (por ejemplo Nordelta, Munro, Pilar); o "
        "(d) lo autoriza el responsable del área.",
        "5.2. Los viajes en el auto particular se reintegran por kilómetro según la tabla que publica Administración cada "
        "trimestre, más peajes y estacionamiento con comprobante.",
        "5.3. No se reintegran multas de tránsito ni traslados entre el domicilio y la oficina."]),
    ("6. Viajes y viáticos", [
        "6.1. Los viajes a clientes del interior (Córdoba, Mendoza, Bariloche, Salta) se planifican con al menos 10 días de "
        "anticipación. Los pasajes y el alojamiento los compra Administración con la tarjeta corporativa o por transferencia; "
        "el viajero no adelanta dinero propio salvo urgencia.",
        "6.2. Pasajes aéreos en clase económica con equipaje de mano; si se lleva equipo de producción se agrega el despacho. "
        "Alojamiento en hotel de categoría tres o cuatro estrellas cercano al cliente.",
        "6.3. Viático diario para comidas: $ 45.000 por día de viaje en 2026, con comprobantes. Las comidas con el cliente se "
        "rinden aparte e indicando los asistentes.",
        "6.4. El viaje se rinde dentro de los 5 días hábiles del regreso con el formulario de rendición de viaje y los "
        "comprobantes. Los gastos reintegrables a cargo del cliente se informan a la ejecutiva de cuentas para refacturarlos."]),
    ("7. Comidas y refrigerios", [
        "Se cubren refrigerios para reuniones con clientes en la oficina, rodajes y jornadas de producción, y una cena de "
        "equipo por cierre de campaña aprobada por un socio. No se cubren bebidas alcohólicas salvo en eventos aprobados por "
        "los socios."]),
    ("8. Tarjeta corporativa", [
        "8.1. La agencia tiene una tarjeta Visa Business del Banco del Plata Austral terminada en 4417, cuya responsable es "
        "Valeria Ponce. Se usa para suscripciones de software (Workspace, Adobe, Figma, Canva, Colppy), pauta digital "
        "por cuenta de clientes y pasajes. No se usa para gastos personales ni para pagar proveedores que pueden facturar a la "
        "agencia y cobrar por transferencia.",
        "8.2. Cada alta de suscripción o de cuenta publicitaria se informa a Administración con el nombre del servicio, el "
        "importe, la moneda y el cliente al que corresponde, para el control de la pauta a refacturar.",
        "8.3. Control del resumen: cuando llega el aviso del resumen, Administración descarga el PDF, lo guarda en Drive "
        "(Administración/Tarjeta) y controla cada consumo contra las suscripciones activas y los planes de medios. Cualquier "
        "cargo duplicado o no reconocido se desconoce ante el banco dentro de los 30 días de recibido el resumen (Ley 25.065, "
        "art. 26) y se deja constancia en el mail del resumen.",
        "8.4. El resumen se debita de la cuenta corriente al vencimiento por el total. Se contabiliza en Colppy al cierre: "
        "software y suscripciones, o pauta a refacturar por cliente."]),
    ("9. Reintegros al personal", [
        "Los gastos pagados con fondos propios se reintegran contra el formulario de reintegro firmado por el responsable del "
        "área, junto con los comprobantes. Administración los paga por transferencia los viernes, dentro de los 15 días de "
        "recibidos. Los reintegros no forman parte de la remuneración."]),
    ("10. Gastos no reintegrables", [
        ("list", ["Gastos personales, de familiares o acompañantes.", "Multas, recargos e intereses por pagos fuera de término "
                  "imputables a quien hizo el gasto.", "Regalos a clientes no aprobados por un socio.", "Propinas superiores al "
                  "10 % del consumo.", "Gastos sin comprobante, salvo el vale del punto 4.6."])]),
    ("11. Aprobaciones y control", [
        "Los gastos se aprueban según la Política de límites de aprobación. Administración controla mensualmente la caja chica, "
        "el resumen de la tarjeta y los reintegros, y puede rechazar los gastos que no cumplan esta política. El estudio "
        "contable revisa la rendición de caja de diciembre y de junio como parte de su trabajo."]),
    ("12. Vigencia", [
        "Esta versión rige desde el 5 de enero de 2026 y reemplaza a la versión 1.1. Se revisa una vez por año o antes si la "
        "inflación desactualiza los topes."]),
])

EQUIPOS = ("Uso de equipos y herramientas - politica v1.3.docx", "docx", Dt(2025, 3, 3), "Tomás Ledesma",
           "Política de uso de equipos, cuentas y herramientas", [
               ("1.0", "01/09/2021", "Versión inicial, con la compra de notebooks de noviembre 2021.", "Tomás Ledesma"),
               ("1.2", "15/02/2024", "Mudanza a Gorriti 4870: red Wi-Fi, NAS en rack y llaves.", "Tomás Ledesma"),
               ("1.3", "03/03/2025", "Pasantes, segundo factor en todas las cuentas y devolución de equipos.", "Valeria Ponce")], [
    ("1. Para qué sirve", [
        "Las notebooks, monitores, cámaras y el servidor de archivos son herramientas de trabajo de la agencia y están "
        "registrados en el Registro de bienes de uso que lleva Administración. Esta política explica cómo se asignan, cómo se "
        "cuidan y qué se puede y no se puede hacer con ellos, para proteger el trabajo de los clientes y la información de "
        "la agencia."]),
    ("2. Asignación", [
        "Cada equipo tiene un número de bien (BU-001, BU-002...) y un responsable. Al recibirlo, la persona firma la "
        "constancia de entrega, que se archiva en su legajo junto con el acuerdo de confidencialidad y uso de equipos. Los "
        "equipos compartidos (estación de edición BU-010, cámara BU-011, impresora BU-015) quedan a cargo de producción o "
        "de administración y se reservan en el calendario 'Equipos'.",
        "Las notebooks de diseño son de alta gama porque las usan programas de diseño y video; no se reasignan a otras áreas "
        "sin acuerdo de la directora de arte."]),
    ("3. Cuidado y traslado", [
        ("list", ["Transportar las notebooks en funda acolchada; nunca dejarlas a la vista en el auto.",
                  "La cámara y los lentes viajan en su valija rígida y se registran en la planilla de salida de equipos.",
                  "No comer ni tomar sobre el teclado; usar el soporte y el teclado externo en la oficina.",
                  "Reportar de inmediato cualquier golpe, falla o pérdida a Administración."])]),
    ("4. Cuentas y contraseñas", [
        "Cada persona usa su cuenta de Google Workspace (nombre@brotesur.com.ar). Las cuentas compartidas de administración "
        "(administracion@) solo las usan Administración y los socios. Todas las cuentas tienen el segundo factor de "
        "autenticación activado desde marzo de 2025.",
        "Las contraseñas de clientes (redes sociales, administradores de anuncios, sitios) se guardan en el gestor de "
        "contraseñas de la agencia, en la bóveda del cliente; nunca en planillas, notas ni mensajes. Al terminar una cuenta, el "
        "responsable revoca los accesos de la agencia y lo informa por mail al cliente."]),
    ("5. Software", [
        "Solo se instala software con licencia de la agencia (paquete de diseño, prototipado, plantillas, contabilidad) o "
        "software libre aprobado por el director creativo. Las licencias son de la agencia: se asignan y se liberan desde la "
        "consola de administración. Está prohibido usar software descargado sin licencia o con 'cracks'.",
        "Las fuentes tipográficas y bancos de imágenes se usan según su licencia; si un cliente necesita una licencia "
        "extendida, se presupuesta en el proyecto."]),
    ("6. Archivos y copias de seguridad", [
        "Los archivos de trabajo se guardan en la unidad compartida de Drive de cada cliente o en el servidor de archivos "
        "(NAS BU-012) para los proyectos de video pesados. El NAS hace una copia diaria a las 23 h y una copia semanal en la "
        "nube. No se guardan archivos de clientes solo en el disco local.",
        "Al terminar un proyecto, el responsable mueve el material final a la carpeta 'Entregado' y borra las copias locales."]),
    ("7. Uso personal", [
        "Se permite un uso personal moderado de los equipos (correo personal, banca, lectura), siempre que no interfiera con el "
        "trabajo, no ocupe espacio significativo y no implique descargas ilegales, juegos en red ni minería. La agencia no "
        "revisa el contenido personal, pero puede auditar el equipo ante un incidente de seguridad, con aviso previo a la "
        "persona."]),
    ("8. Trabajo fuera de la oficina", [
        "En los días de trabajo remoto se usa el equipo asignado, con la conexión doméstica protegida con contraseña o con la "
        "conexión de datos del celular. No se usan redes Wi-Fi públicas sin la red privada de la agencia. Ver también la "
        "Política de trabajo remoto."]),
    ("9. Pérdida, robo o daño", [
        "Ante un robo se hace la denuncia policial dentro de las 24 horas y se envía a Administración, que la presenta ante la "
        "aseguradora (póliza integral de comercio, cobertura de equipos electrónicos). Administración bloquea la cuenta y el "
        "equipo de forma remota. Los daños por negligencia grave pueden ser descontados según la ley."]),
    ("10. Devolución", [
        "Al terminar la relación laboral o la pasantía, la persona devuelve el equipo con su cargador y accesorios el último "
        "día de trabajo. Administración controla el estado contra el registro, restablece el equipo y lo marca como disponible. "
        "Los archivos personales se retiran antes de la devolución."]),
])

REMOTO = ("Trabajo remoto - politica hibrida 2025.docx", "docx", Dt(2025, 2, 17), "Valeria Ponce",
          "Política de trabajo remoto (modalidad híbrida)", [
              ("1.0", "01/04/2022", "Vuelta a la oficina después de la pandemia: dos días remotos por semana.", "Valeria Ponce"),
              ("2.0", "17/02/2025", "Días fijos de oficina, reglas de disponibilidad y desconexión.", "Valeria Ponce")], [
    ("1. Modalidad", [
        "Brote Sur trabaja en modalidad híbrida. La oficina de Gorriti 4870 es el lugar de trabajo habitual y cada persona "
        "trabaja tres días por semana en la oficina y hasta dos días en forma remota. La prestación es mayoritariamente "
        "presencial; por eso la modalidad no constituye teletrabajo en los términos de la Ley 27.555, que rige solo cuando la "
        "mayor parte de la jornada se presta a distancia. Si en el futuro alguien pasara a trabajar mayoritariamente a "
        "distancia, se firmará el acuerdo específico que exige esa ley."]),
    ("2. Días de oficina", [
        "Martes, miércoles y jueves son días de oficina para todo el equipo: son los días de reuniones internas, revisiones "
        "creativas y la mayor parte de las reuniones con clientes. Lunes y viernes cada persona elige, de acuerdo con su "
        "responsable, si trabaja desde la oficina o en forma remota.",
        "Producción audiovisual y fotografía organizan sus días según los rodajes. Administración cubre la oficina todos los días "
        "hábiles para recibir proveedores, mensajería y documentación."]),
    ("3. Jornada y disponibilidad", [
        "La jornada es la misma en la oficina y en casa: de 9.30 a 18.30 con una hora para almorzar. Los días remotos se está "
        "disponible por el chat y el correo de la agencia y con la cámara encendida en las reuniones de Meet. Si alguien no "
        "va a estar disponible durante parte del día, lo avisa en el canal del equipo."]),
    ("4. Derecho a la desconexión", [
        "Fuera de la jornada nadie está obligado a responder mensajes ni correos. Los mensajes enviados fuera de horario se "
        "programan para el día siguiente salvo urgencias reales de un cliente (por ejemplo, una crisis en redes), que se "
        "atienden por guardia rotativa del equipo de community management según el calendario de guardias."]),
    ("5. Lugar de trabajo remoto", [
        "Cada persona declara a Administración el domicilio desde el que trabaja en forma remota; ese domicilio se informa a la "
        "ART para la cobertura de accidentes. Trabajar desde otro lugar por más de una semana (por ejemplo, desde otra ciudad) "
        "requiere acuerdo previo del responsable y aviso a Administración."]),
    ("6. Equipos y gastos", [
        "Se usa el equipo asignado por la agencia según la Política de uso de equipos. La agencia no reintegra gastos de "
        "conectividad ni de energía de los días remotos, porque la modalidad es opcional y mayoritariamente presencial; sí "
        "provee, a pedido, un monitor y una silla para el hogar, registrados como bienes de la agencia."]),
    ("7. Confidencialidad", [
        "En casa rigen las mismas reglas de confidencialidad que en la oficina: no se trabaja con material de clientes en "
        "lugares públicos, la pantalla se bloquea al alejarse y las reuniones con clientes se toman con auriculares. Los "
        "documentos impresos de clientes no salen de la oficina."]),
    ("8. Revisión", [
        "La modalidad se revisa una vez por año en la reunión de equipo de febrero. Los socios pueden suspender los días remotos "
        "en períodos de alta demanda (Vendimia, lanzamientos de fin de año) con una semana de aviso."]),
])

LIMITES = ("Politica de limites de aprobacion 2026 FIRMADA.pdf", "pdf", Dt(2026, 3, 23), "Valeria Ponce",
           "Política de límites de aprobación y firmas", [
               ("1.0", "10/01/2023", "Versión inicial: propuestas de más de $ 3.000.000 requieren aprobación de la "
                                     "socia gerente.", "Valeria Ponce"),
               ("2.0", "08/01/2025", "Propuestas de más de $ 10.000.000 (cualquier moneda, al tipo de cambio del día) "
                                     "requieren aprobación previa y escrita de Valeria Ponce.", "Valeria Ponce"),
               ("2.1", "23/03/2026", "Segundo gerente (Acta 24): firma conjunta para pagos de más de $ 20.000.000.",
                "Valeria Ponce y Tomás Ledesma")], [
    ("1. Objetivo", [
        "Definir quién puede comprometer a la agencia frente a clientes, proveedores y bancos, y hasta qué importe, para que "
        "las decisiones se tomen rápido sin perder el control. Los importes son netos de IVA salvo que se indique otra cosa."]),
    ("2. Propuestas y presupuestos a clientes", [
        "2.1. Toda propuesta o presupuesto que supere $ 10.000.000 neto de IVA (o su equivalente en dólares o euros al tipo de "
        "cambio vendedor del día de envío) requiere la aprobación previa y por escrito de Valeria Ponce antes de enviarse al "
        "cliente. La aprobación se pide por mail a valeria@brotesur.com.ar con la propuesta adjunta, y el mail de aprobación se "
        "guarda en el hilo del cliente.",
        "2.2. Las versiones nuevas de una propuesta ya aprobada que aumenten el importe más de un 10 % o lo lleven por encima "
        "del límite requieren una nueva aprobación.",
        "2.3. Las propuestas de hasta $ 10.000.000 las aprueba la directora de cuentas, Julieta Sosa; las ejecutivas y "
        "ejecutivos pueden enviar sin aprobación propuestas de hasta $ 3.000.000 basadas en el tarifario vigente.",
        "2.4. Descuentos: hasta 10 % sobre el tarifario, la directora de cuentas; más de 10 %, Valeria Ponce."]),
    ("3. Contratos con clientes", [
        "Los contratos de abono, sus adendas y renovaciones, los acuerdos de confidencialidad y los contratos de servicios con "
        "clientes del exterior los firma un gerente. Las notas de ajuste por IPC las firma la directora de cuentas o un "
        "gerente. Ninguna persona puede aceptar por mail cambios de alcance de un abono sin dejar constancia escrita y "
        "aprobada por un gerente."]),
    ("4. Compras y contrataciones", [
        ("table", ["Importe por operación (neto)", "Aprueba", "Requisitos"],
         [["Hasta $ 500.000", "Responsable de administración", "Comprobante a nombre de la agencia"],
          ["De $ 500.001 a $ 3.000.000", "Responsable de administración y un socio", "Presupuesto aceptado u orden de trabajo"],
          ["De $ 3.000.001 a $ 10.000.000", "Un gerente", "Dos presupuestos comparables (salvo proveedor habitual con contrato)"],
          ["Más de $ 10.000.000", "Ambos gerentes", "Tres presupuestos o justificación escrita"],
          ["Freelancers con contrato marco", "Responsable del área", "Orden de trabajo firmada antes de empezar"]]),
        "Los gastos con la caja chica y la tarjeta corporativa siguen la Política de gastos y viáticos."]),
    ("5. Pagos y bancos", [
        "5.1. Administración prepara los pagos (proveedores los viernes por Mercado Pago; impuestos y cargas sociales por VEP) "
        "y la socia gerente los autoriza en la banca electrónica.",
        "5.2. Desde el 23 de marzo de 2026 los pagos individuales de más de $ 20.000.000 requieren la firma conjunta de los "
        "dos gerentes. Las distribuciones de utilidades requieren acta de reunión de socios.",
        "5.3. El acuerdo de descubierto con el Banco del Plata Austral solo se utiliza con aprobación de un gerente y se "
        "informa en la reunión de socios siguiente."]),
    ("6. Facturación y notas de crédito", [
        "Las facturas se emiten según el contrato, el abono mensual o el presupuesto aceptado. Las notas de crédito, las "
        "anulaciones y cualquier refacturación las aprueba un gerente por escrito, indicando el motivo. La refacturación de "
        "pauta se hace dentro del mes siguiente a la inversión, con el 10 % de fee pactado."]),
    ("7. Personal", [
        "Las incorporaciones, aumentos fuera de paritarias, bonos, pasantías y desvinculaciones los aprueban los dos socios. "
        "Las vacaciones las aprueba el responsable de cada área y las notifica Administración con 45 días de anticipación, "
        "según la Ley de Contrato de Trabajo."]),
    ("8. Excepciones", [
        "Cualquier excepción a esta política la autorizan por escrito los dos gerentes y se informa en la reunión de socios "
        "siguiente. Las decisiones tomadas sin la aprobación requerida deben regularizarse dentro de las 48 horas."]),
])

COMPRAS = ("Politica de compras y proveedores - borrador final.docx", "docx", Dt(2025, 6, 9), "Carolina Méndez",
           "Política de compras, contratación de proveedores y freelancers", [
               ("0.9", "20/05/2025", "Borrador para revisión de los socios.", "Carolina Méndez"),
               ("1.0", "09/06/2025", "Versión aprobada por Valeria Ponce (pendiente de firma de Tomás Ledesma).",
                "Carolina Méndez")], [
    ("1. Objetivo y alcance", [
        "Ordenar cómo se eligen, dan de alta, contratan y pagan los proveedores de la agencia: freelancers (fotografía, "
        "ilustración, motion, desarrollo, retoque, locución, traducción, redacción, community management, edición y 3D), "
        "productoras, imprentas, catering, alquiler de equipos y servicios de oficina. No incluye la pauta digital, que sigue el "
        "plan de medios aprobado por el cliente."]),
    ("2. Alta de proveedores", [
        "Antes de la primera contratación, Administración da de alta al proveedor en Colppy y en la carpeta 'Contratos/"
        "Proveedores' de Drive con: constancia de inscripción en ARCA (o constancia de monotributo con la categoría vigente), "
        "constancia de CBU o CVU a nombre del proveedor, datos de contacto y, para empresas, constancia de Ingresos Brutos.",
        "Los monotributistas actualizan su constancia cada vez que se recategorizan (enero y julio) y como mínimo una vez por "
        "año. Administración controla que lo facturado por la agencia en los últimos doce meses no supere el tope de la "
        "categoría informada; si lo supera, se le pide al proveedor que se recategorice antes del próximo pago.",
        "No se contrata a quien no pueda emitir factura electrónica."]),
    ("3. Contrato y orden de trabajo", [
        "Los freelancers habituales firman un contrato marco de locación de servicios, con cláusulas de confidencialidad y "
        "cesión de derechos, y cada trabajo se encarga con una orden de trabajo (OT) que indica el alcance, el honorario, la "
        "fecha de entrega y el cliente. Los honorarios mensuales fijos (por ejemplo, apoyo de community management) solo se "
        "revisan en las ventanas que fije el contrato.",
        "Productoras, imprentas y rental trabajan con presupuesto aceptado por escrito y, cuando corresponde, con remito de "
        "entrega y devolución. Ningún contrato se considera vigente si no está firmado por ambas partes; un contrato vencido "
        "no se renueva tácitamente."]),
    ("4. Selección y cotizaciones", [
        "Se elige al proveedor por calidad, plazo y precio. Para compras de más de $ 3.000.000 se piden dos presupuestos "
        "comparables, y para más de $ 10.000.000 tres, salvo proveedores con contrato marco vigente. Las cotizaciones se "
        "guardan con el presupuesto aceptado."]),
    ("5. Recepción de facturas", [
        "Los proveedores envían la factura a administracion@brotesur.com.ar, con el número de OT o de presupuesto. "
        "Administración controla que la factura coincida con la OT o el presupuesto (importe, concepto y cliente), que sea del "
        "tipo correcto (A para responsables inscriptos, C para monotributistas) y que figure en Mis Comprobantes de ARCA.",
        "La factura se carga en Colppy dentro de las 48 horas de recibida, copiando los importes de ARCA; el PDF se guarda en "
        "la carpeta de recibidas. Los proveedores con débito automático (internet, limpieza, seguro) se controlan con Mis "
        "Comprobantes al cierre del mes."]),
    ("6. Pagos", [
        "Los pagos a freelancers y proveedores se hacen los viernes por transferencia desde Mercado Pago, a los 7 a 15 días de "
        "recibida la factura, salvo otro plazo pactado. El alquiler se paga del 1 al 10 de cada mes. Los servicios con débito "
        "automático se debitan al vencimiento. La agencia no es agente de retención de Ganancias ni de Ingresos Brutos."]),
    ("7. Evaluación", [
        "Al cierre de cada proyecto, la ejecutiva de cuentas deja una nota breve sobre el desempeño de los proveedores "
        "(calidad, plazos, comunicación) en la planilla de seguimiento del proyecto. Una vez por año se revisa la lista de "
        "proveedores habituales y sus tarifas."]),
    ("8. Conflictos de interés", [
        "Quien tenga un vínculo familiar o comercial con un proveedor lo informa a Administración y no participa en su "
        "selección ni en la aprobación de sus facturas."]),
])

POLICIES = [GASTOS, EQUIPOS, REMOTO, LIMITES, COMPRAS]


def _pdf(path, title, date, author, versions, sections, signed):
    S = D.styles(10.4)
    st = [D.P(title.upper(), "h1", S), D.P(f"{RAZON} · Documento interno · Vigente desde {date.strftime('%d/%m/%Y')}", "s", S),
          Spacer(1, 4 * mm),
          D.table([["Versión", "Fecha", "Cambios", "Aprobó"]] + [list(v) for v in versions],
                  [16 * mm, 22 * mm, 100 * mm, 32 * mm], S=S, font_size=7.6), Spacer(1, 5 * mm)]
    for head, paras in sections:
        st.append(D.P(head, "h3", S))
        for p in paras:
            if isinstance(p, tuple) and p[0] == "list":
                for x in p[1]:
                    st.append(D.P(f"• {x}", "j", S))
            elif isinstance(p, tuple) and p[0] == "table":
                st.append(D.table([p[1]] + p[2], [50 * mm, 50 * mm, 70 * mm], S=S, font_size=8))
                st.append(Spacer(1, 2 * mm))
            else:
                st.append(D.P(p, "j", S))
    if signed:
        st += [Spacer(1, 10 * mm),
               D.table([[D.Signature(f"pol{title}a", w=40 * mm, h_=11 * mm), D.Signature(f"pol{title}b", w=40 * mm, h_=11 * mm,
                                                                                          color="#202020")],
                        ["Valeria Ponce - Socia gerente", "Tomás Ledesma - Socio gerente"]],
                       [85 * mm, 85 * mm], header=False, grid=False, S=S)]
        D.scan_story(path, st, seed=os.path.basename(path), when=date + dt.timedelta(days=1), margins=(22, 22, 26, 20),
                     on_page=bs_letterhead, page_numbers="Página {p}")
    else:
        D.build_pdf(path, st, title=title, author=author, creator="Google Docs", margins=(22, 22, 26, 20),
                    on_page=bs_letterhead, page_numbers="Página {p} de {n}")


def _docx(path, title, date, author, versions, sections):
    blocks = [("h1", title), ("meta", f"{RAZON} · Documento interno · Vigente desde {date.strftime('%d/%m/%Y')}"),
              ("table", ["Versión", "Fecha", "Cambios", "Aprobó"], [list(v) for v in versions])]
    for head, paras in sections:
        blocks.append(("h2", head))
        for p in paras:
            if isinstance(p, tuple) and p[0] == "list":
                blocks.append(("bullets", p[1]))
            elif isinstance(p, tuple) and p[0] == "table":
                blocks.append(("table", p[1], p[2]))
            else:
                blocks.append(("p", p))
    D.docx(path, blocks, title=title, author=author, when=dt.datetime.combine(date, dt.time(18, 20)), font="Arial",
           base_size=11)


def run(samples=False):
    out = []
    for name, fmt, date, author, title, versions, sections in POLICIES:
        if samples and name not in (GASTOS[0], REMOTO[0]):
            continue
        path = os.path.join(POL, name)
        if fmt == "pdf":
            _pdf(path, title, date, author, versions, sections, signed="FIRMADA" in name or "aprobada" in name)
        else:
            _docx(path, title, date, author, versions, sections)
        words = sum(len(p.split()) if isinstance(p, str) else sum(len(str(x).split()) for x in p[1])
                    for _, ps in sections for p in ps)
        out.append(reg(path, "Política interna", date, f"{title} ({words} palabras)"))
    return out


# ------------------------------------------------------------------ annexes, procedures and FAQs (appended to each policy)
def _faq(items):
    out = []
    for q, a in items:
        out.append(f"¿{q}? {a}")
    return out


GASTOS[6].extend([
    ("13. Responsabilidades", [
        ("list", ["Cada persona: pedir autorización antes de gastar, conservar el comprobante y rendir en término.",
                  "Responsable de caja: custodiar el efectivo, registrar cada gasto en la planilla del mes, guardar las fotos de "
                  "los comprobantes en la carpeta 'aaaa-mm' y hacer el arqueo del último día hábil.",
                  "Responsable de administración y finanzas: aprobar la rendición, reponer el fondo, controlar el resumen de la "
                  "tarjeta y contabilizar en Colppy.",
                  "Socios: aprobar las excepciones, los viajes al exterior y las cenas de equipo.",
                  "Estudio contable: revisar la rendición de junio y diciembre y el tratamiento impositivo de los comprobantes."])]),
    ("14. Procedimiento de rendición de caja chica, paso a paso", [
        "1) Quien hace el gasto pide el efectivo o adelanta el pago y entrega el comprobante el mismo día o el siguiente hábil. "
        "2) El responsable de caja verifica que el comprobante esté completo (fecha, CUIT del comercio, importe, detalle) y lo "
        "fotografía o escanea; el original se guarda en el sobre del mes. 3) Carga el gasto en la planilla con el comercio, el "
        "tipo de comprobante, el detalle, el rubro, la cuenta contable y quién lo solicitó. 4) El último día hábil del mes "
        "cuenta el efectivo, completa el arqueo y envía la planilla a Carolina Méndez. 5) Aprobada la rendición, se hace la "
        "extracción por el total rendido y se repone el fondo. 6) Administración contabiliza la rendición y la reposición en "
        "Colppy con fecha del último día hábil.",
        "Si el arqueo no cierra, la diferencia se informa en la planilla y la explica el responsable de caja. Una diferencia "
        "faltante sin explicación se repone de inmediato y se informa a los socios."]),
    ("Anexo I - Formulario de reintegro de gastos", [
        ("table", ["Campo", "Qué completar", "Ejemplo"],
         [["Fecha del gasto", "Día en que se pagó", "14/03/2026"], ["Concepto", "Qué se compró o pagó y para qué",
                                                                    "Taxi a Munro con equipo de rodaje"],
          ["Cliente / proyecto", "Código del cliente o del proyecto, si corresponde", "P1 - Packaging Dermandi"],
          ["Comprobante", "Tipo y número", "Recibo 0001-00004521"], ["Importe", "Total pagado, en pesos", "$ 18.400,00"],
          ["Forma de pago", "Efectivo propio, tarjeta propia, transferencia", "Efectivo"],
          ["Aprobó", "Responsable del área", "Tomás Ledesma"], ["Firma", "Quien solicita el reintegro", ""]])]),
    ("Anexo II - Reintegro por kilómetro (primer trimestre de 2026)", [
        ("table", ["Vehículo", "Valor por km", "Observaciones"],
         [["Auto particular", "$ 420", "Incluye combustible y desgaste; peajes y estacionamiento aparte"],
          ["Moto particular", "$ 190", "Solo para trámites y cadetería; no para traslado de equipos"],
          ["Bicicleta / caminata", "-", "No se reintegra; se puede pedir cadete por la caja chica"]]),
        "La tabla se actualiza cada trimestre con la variación del precio del combustible en CABA."]),
    ("Anexo III - Rubros de caja chica y cuentas de Colppy", [
        ("table", ["Rubro de la planilla", "Cuenta de Colppy", "Ejemplos"],
         [["Movilidad", "5.1.2.17 Movilidad y viáticos", "Taxi, remís, estacionamiento, peajes"],
          ["Refrigerios y comidas de trabajo", "5.1.2.17 Movilidad y viáticos", "Café y facturas para reuniones, agua para rodajes"],
          ["Cadetería y envíos", "5.1.2.09 Mensajería", "Cadete en moto, envío certificado"],
          ["Gastos de oficina", "5.1.2.08 Gastos de oficina", "Librería, ferretería, limpieza, botiquín, cerrajería"]])]),
    ("Anexo IV - Preguntas frecuentes", _faq([
        ("Puedo pagar un almuerzo de rodaje para todo el equipo con la caja chica", "Sí, hasta el tope por comprobante. Si se "
         "supera, se pide factura a nombre de la agencia y se paga por transferencia, o se incluye en el presupuesto del "
         "catering del proyecto."),
        ("Qué hago si el taxi no da recibo", "Se pide el recibo manual con fecha, recorrido e importe, firmado por el chofer. "
         "Si no es posible, se rinde con un vale de caja (punto 4.6)."),
        ("Puedo usar la tarjeta corporativa para un pasaje personal y devolver la plata", "No. La tarjeta no se usa para "
         "gastos personales bajo ninguna circunstancia."),
        ("Qué pasa si encuentro un consumo repetido en el resumen de la tarjeta", "Se avisa a Administración el mismo día; "
         "Carolina lo desconoce ante el banco y deja constancia en el hilo del resumen. El plazo para desconocer un cargo es "
         "de 30 días desde que se recibe el resumen."),
        ("Los gastos del cliente se refacturan", "Sí, cuando el presupuesto aceptado lo prevé (por ejemplo, traslados a "
         "plantas o rodajes en el interior). La ejecutiva de cuentas los incluye en la factura del proyecto.")])),
])

EQUIPOS[6][0:0] = [
    ("Definiciones", [
        ("list", ["Equipo: todo bien de uso de la agencia (notebooks, monitores, tabletas, cámara, estación de edición, servidor, "
                  "impresora y periféricos) identificado con un número de bien.",
                  "Responsable: la persona a la que se asignó el equipo, que responde por su cuidado.",
                  "Cuenta: el usuario de Google Workspace y de las herramientas de la agencia asignado a una persona.",
                  "Información de clientes: todo archivo, dato, contraseña o material entregado por un cliente o producido "
                  "para él."])])]
EQUIPOS[6].extend([
    ("11. Incidentes de seguridad", [
        "Se considera incidente: un correo sospechoso que pide contraseñas, un acceso no reconocido a una cuenta, la pérdida "
        "de un equipo o de un pendrive con material de clientes, o el envío de un archivo al destinatario equivocado. Ante "
        "un incidente: (1) no borrar nada; (2) avisar inmediatamente a Tomás Ledesma y a Administración; (3) cambiar las "
        "contraseñas afectadas; (4) si hay datos de un cliente involucrados, la directora de cuentas informa al cliente dentro "
        "de las 24 horas. Cada incidente se registra en la planilla de incidentes con la fecha, qué pasó y qué se hizo."]),
    ("12. Altas y bajas de personal", [
        "Al ingresar una persona, Administración crea su cuenta, le asigna equipo y licencias y le hace firmar el acuerdo de "
        "confidencialidad y uso de equipos. Al egreso, el último día se suspende la cuenta, se transfieren los archivos de "
        "Drive al responsable del área, se revocan los accesos a herramientas y cuentas de clientes y se recibe el equipo. "
        "La cuenta se elimina a los 60 días, después de exportar el correo."]),
    ("Anexo I - Constancia de entrega de equipo (modelo)", [
        "En Ciudad Autónoma de Buenos Aires, a los ... días del mes de ... de ..., recibo de Brote Sur Comunicación S.R.L. el "
        "equipo que se detalla, en perfecto estado de funcionamiento, con su cargador y accesorios, para uso exclusivo en las "
        "tareas que me asigne la agencia, y me comprometo a cumplir la Política de uso de equipos y a devolverlo al finalizar "
        "la relación o cuando la agencia lo solicite.",
        ("table", ["Campo", "Detalle"], [["N° de bien", "BU-..."], ["Descripción", "..."], ["N° de serie", "..."],
                                         ["Accesorios", "Cargador, funda, adaptador"], ["Estado", "Nuevo / usado en buen estado"],
                                         ["Firma y aclaración", ""]])]),
    ("Anexo II - Checklist de seguridad (revisión trimestral)", [
        ("list", ["Sistema operativo y navegador actualizados.", "Cifrado de disco activado.", "Bloqueo automático de pantalla a "
                  "los 5 minutos.", "Segundo factor activo en Workspace y en el gestor de contraseñas.", "Sin software sin "
                  "licencia.", "Copia de seguridad del NAS verificada (restaurar un archivo de prueba).", "Accesos de "
                  "exempleados y freelancers revocados."])]),
    ("Anexo III - Preguntas frecuentes", _faq([
        ("Puedo llevar la notebook de vacaciones", "Solo si hay una guardia asignada o una entrega pendiente, con aviso a "
         "Administración; el seguro cubre el equipo en el país."),
        ("Puedo instalar una aplicación gratuita que me sirve para el trabajo", "Sí, si la aprueba el director creativo y no "
         "pide acceso a las cuentas de clientes."),
        ("Puedo usar mi celular para publicar en las cuentas de clientes", "Sí, con la aplicación oficial y la sesión "
         "iniciada con el usuario de la agencia, nunca con la cuenta personal."),
        ("Qué hago con los discos externos de un rodaje", "Se copian al NAS el mismo día, se verifican y recién entonces se "
         "formatean; el disco viaja con la valija de la cámara.")])),
])

REMOTO[6].extend([
    ("9. Cómo pedir un cambio de días", [
        "El cambio puntual de un día de oficina por uno remoto (por ejemplo, por un trámite o una visita técnica en el hogar) "
        "se pide al responsable del área con 48 horas de anticipación y se registra en el calendario del equipo. Los cambios "
        "permanentes (por ejemplo, por cuidado de familiares o estudio) se acuerdan por escrito con los socios y se revisan "
        "cada seis meses."]),
    ("10. Reuniones y comunicación", [
        ("list", ["Las reuniones internas de status son los martes a las 10 h en la oficina, con conexión por Meet para "
                  "quien esté de viaje.",
                  "Las reuniones semanales con clientes de abono se hacen por Meet desde la oficina o desde casa, con "
                  "fondo neutro y auriculares; se graban con las notas automáticas solo si el cliente está de acuerdo.",
                  "Lo urgente se resuelve por llamada; el chat es para coordinación diaria y el correo para lo que tiene que "
                  "quedar registrado (aprobaciones, presupuestos, cambios de alcance).",
                  "Los acuerdos con clientes tomados en una reunión se confirman por mail dentro de las 24 horas."])]),
    ("11. Salud, seguridad y ergonomía", [
        "El lugar de trabajo remoto debe tener una silla adecuada, buena iluminación y la pantalla a la altura de los ojos. "
        "Se recomienda una pausa activa de cinco minutos cada hora. Los accidentes ocurridos durante la jornada en el domicilio "
        "declarado se denuncian a Administración el mismo día para su comunicación a la ART."]),
    ("12. Situaciones especiales", [
        "En días de paro de transporte, alertas meteorológicas o cortes de luz en la oficina, los socios pueden disponer que "
        "todo el equipo trabaje en forma remota, avisando por el canal general antes de las 8 h. Si en el domicilio no hay "
        "conexión, la persona avisa y se coordina el trabajo con el responsable."]),
    ("Anexo I - Declaración de domicilio para trabajo remoto (modelo)", [
        "Declaro que los días de trabajo remoto prestaré tareas desde el domicilio que se indica, que cuenta con las "
        "condiciones de seguridad e higiene adecuadas, y me comprometo a informar cualquier cambio a Administración.",
        ("table", ["Campo", "Dato"], [["Apellido y nombre", ""], ["Legajo", ""], ["Domicilio", ""], ["Localidad", ""],
                                      ["Teléfono de contacto", ""], ["Fecha y firma", ""]])]),
    ("Anexo II - Preguntas frecuentes", _faq([
        ("Puedo trabajar desde la costa una semana en enero", "Sí, si coincide con días remotos acordados y con aviso a "
         "Administración y al responsable; los martes a jueves se mantiene la presencia salvo vacaciones."),
        ("La agencia me paga internet", "No. La modalidad híbrida es opcional y mayoritariamente presencial; la agencia "
         "provee el equipo y, a pedido, monitor y silla."),
        ("Tengo que tener la cámara prendida todo el día", "No. Solo en las reuniones."),
        ("Qué pasa si me enfermo un día remoto", "Se avisa antes de las 9.30 h y se presenta el certificado médico igual "
         "que un día de oficina.")])),
])

LIMITES[6].extend([
    ("9. Ejemplos", [
        "Ejemplo 1. Una propuesta de campaña a un cliente nuevo por $ 12.400.000 + IVA: la arma la ejecutiva, la revisa la "
        "directora de cuentas y antes de enviarla se pide la aprobación de Valeria Ponce por mail. Sin ese mail la propuesta no "
        "se envía.",
        "Ejemplo 2. Una propuesta en dólares a un cliente del exterior por USD 9.000: al tipo de cambio vendedor del día "
        "supera los $ 10.000.000, así que también requiere la aprobación de Valeria Ponce.",
        "Ejemplo 3. La v2 de una propuesta aprobada por $ 9.500.000 sube a $ 10.600.000: supera el límite y requiere "
        "aprobación, aunque la v1 no la necesitaba.",
        "Ejemplo 4. Contratar a una productora por $ 4.200.000 para un rodaje con contrato marco vigente: lo aprueba un "
        "gerente con el presupuesto aceptado; no hace falta comparar presupuestos.",
        "Ejemplo 5. Emitir una nota de crédito parcial por un reclamo de un cliente: la aprueba un gerente por escrito, "
        "indicando el motivo y el importe, antes de emitirla en ARCA."]),
    ("10. Matriz de responsabilidades (resumen)", [
        ("table", ["Operación", "Prepara", "Aprueba"],
         [["Propuesta hasta $ 3.000.000", "Ejecutiva/o de cuentas", "Sin aprobación previa (tarifario)"],
          ["Propuesta de $ 3.000.001 a $ 10.000.000", "Ejecutiva/o de cuentas", "Directora de cuentas"],
          ["Propuesta de más de $ 10.000.000", "Directora de cuentas", "Valeria Ponce (por escrito)"],
          ["Contrato de abono o adenda", "Directora de cuentas", "Un gerente (firma)"],
          ["Orden de trabajo a freelancer", "Responsable del área", "Responsable del área"],
          ["Pago a proveedores", "Administración", "Socia gerente (banca electrónica)"],
          ["Pago de más de $ 20.000.000 (desde 23/03/2026)", "Administración", "Ambos gerentes"],
          ["Nota de crédito o anulación", "Administración", "Un gerente"],
          ["Distribución de utilidades", "Estudio contable", "Reunión de socios (acta)"]])]),
    ("11. Registro de firmas autorizadas", [
        "Firmantes ante bancos y organismos: Valeria Ponce (socia gerente, en forma individual) y, desde la inscripción de la "
        "reforma del artículo sexto (Acta 24), Tomás Ledesma (socio gerente). Apoderada para presentaciones ante ARCA: "
        "Carolina Méndez (delegación de servicios con clave fiscal). El estudio Sarmiento & Galván presenta las declaraciones "
        "juradas por delegación."]),
])

COMPRAS[6].extend([
    ("9. Documentos que se archivan por proveedor", [
        ("table", ["Documento", "Freelancer", "Empresa", "Dónde"],
         [["Constancia de inscripción o de monotributo", "Sí (actualizada)", "Sí", "Contratos/Proveedores"],
          ["Constancia de CBU / CVU", "Sí", "Sí", "Contratos/Proveedores/Altas de proveedores"],
          ["Contrato marco o condiciones generales", "Sí, si es habitual", "Sí, si es habitual", "Carpeta del proveedor"],
          ["Acuerdo de confidencialidad", "Sí", "Según el caso", "Carpeta del proveedor"],
          ["Orden de trabajo o presupuesto aceptado", "Sí, por trabajo", "Sí, por trabajo", "Carpeta del proveedor"],
          ["Certificado de ART y seguros", "No", "Sí, si trabaja en la oficina o en rodajes", "Carpeta del proveedor"]])]),
    ("10. Modelo de orden de trabajo (OT)", [
        ("table", ["Campo", "Contenido"],
         [["Número", "OT-aaaa-nnn"], ["Proveedor", "Nombre y CUIT"], ["Cliente y proyecto", "Código y nombre del proyecto"],
          ["Alcance", "Entregables, cantidad de piezas, formatos, rondas de cambios incluidas"],
          ["Honorario", "Importe total y forma de pago"], ["Fechas", "Inicio, entregas parciales y entrega final"],
          ["Aprobó", "Responsable del área y fecha"]])]),
    ("11. Incumplimientos", [
        "Si un proveedor entrega fuera de plazo o con calidad insuficiente, la ejecutiva de cuentas lo informa a Administración "
        "antes de que se pague la factura. Se puede retener el pago de la parte observada hasta que se corrija. Los "
        "incumplimientos reiterados implican la baja del proveedor de la lista de habituales."]),
    ("12. Preguntas frecuentes", _faq([
        ("Puedo pedirle a un freelancer que empiece antes de tener la OT firmada", "Solo en urgencias y con mail del "
         "responsable del área; la OT se firma dentro de las 48 horas."),
        ("Qué pasa si un freelancer factura más de lo que dice la OT", "Administración no paga la diferencia hasta que el "
         "responsable del área la apruebe o el proveedor emita una nota de crédito."),
        ("Puedo pagar a un proveedor nuevo por la caja chica", "Solo si el importe está dentro del tope por comprobante y el "
         "gasto es menor y urgente; en el resto de los casos, alta de proveedor y transferencia."),
        ("Quién controla que la constancia de monotributo esté al día", "Administración, en cada pago y en las "
         "recategorizaciones de enero y julio.")])),
])

LIMITES[6][0:0] = [
    ("Antecedentes", [
        "Hasta 2022 las decisiones se tomaban entre los dos socios sin reglas escritas. Con el crecimiento de la cartera "
        "(clientes de abono en Córdoba, Mendoza y el exterior, proyectos de más de $ 20.000.000 y un equipo de cuentas de "
        "cuatro personas) hizo falta fijar por escrito quién puede comprometer a la agencia. En enero de 2025, después de dos "
        "propuestas enviadas con precios por debajo del tarifario, se elevó el umbral de aprobación de la socia gerente a "
        "$ 10.000.000 y se exigió que la aprobación quede por escrito.",
        "La reforma del contrato social de marzo de 2026 (Acta 24) incorporó a Tomás Ledesma como segundo gerente; esta "
        "versión incorpora la firma conjunta para los pagos más grandes."]),
    ("Glosario", [
        ("list", ["Gerente: socio designado gerente según el contrato social (Valeria Ponce y, desde marzo de 2026, Tomás "
                  "Ledesma).", "Aprobación por escrito: un mail desde la cuenta del aprobador que identifica el documento y su "
                  "importe; un 'ok' en el chat no alcanza.", "Importe neto: sin IVA ni otros impuestos.",
                  "Tarifario: el tarifario vigente del año, publicado en Planillas."])])]
LIMITES[6].extend([
    ("12. Control y auditoría", [
        "Administración guarda en la carpeta de cada cliente el mail de aprobación de toda propuesta de más de $ 10.000.000. "
        "Una vez por trimestre, la directora de cuentas y Administración cruzan la lista de propuestas enviadas con las "
        "aprobaciones y presentan el resultado en la reunión de socios. Una propuesta enviada sin aprobación se informa como "
        "incumplimiento, aunque el cliente la haya aceptado.",
        "El estudio contable revisa al cierre del ejercicio que las notas de crédito y las distribuciones de utilidades tengan "
        "su aprobación y su acta."]),
    ("13. Vigencia y difusión", [
        "Esta versión rige desde el 23 de marzo de 2026. Se envía por mail a todo el equipo y se guarda en Drive "
        "(Administración/Políticas). Cada persona que ingresa la recibe con su carta oferta."]),
])
COMPRAS[6][0:0] = [
    ("Antecedentes", [
        "En 2024 la agencia trabajó con más de veinte freelancers y una decena de empresas de servicios. Varias contrataciones "
        "se hicieron sin contrato firmado y algunos honorarios se ajustaron sin acuerdo previo. Esta política ordena el "
        "circuito para que cada pago tenga detrás un alta completa, un contrato o presupuesto aceptado y una factura "
        "controlada contra ARCA.",
        "Esta versión es un borrador final aprobado por la socia gerente el 9 de junio de 2025; queda pendiente la firma del "
        "socio Tomás Ledesma."])]
COMPRAS[6].extend([
    ("13. Circuito resumido", [
        ("list", ["1. Necesidad: el área define qué necesita, para qué cliente y con qué presupuesto.",
                  "2. Selección: se elige el proveedor (habitual o nuevo, con cotizaciones si corresponde).",
                  "3. Alta: si es nuevo, Administración completa el alta con la documentación del punto 2.",
                  "4. Encargo: OT o presupuesto aceptado por escrito, antes de empezar.",
                  "5. Recepción: el área confirma la entrega y la calidad.",
                  "6. Factura: el proveedor la envía; Administración la controla, la carga en Colppy y guarda el PDF.",
                  "7. Pago: el viernes siguiente al vencimiento, por Mercado Pago.",
                  "8. Evaluación: nota breve del desempeño en el seguimiento del proyecto."])]),
])
REMOTO[6][0:0] = [
    ("Antecedentes", [
        "Durante 2020 y 2021 el equipo trabajó en forma totalmente remota. En abril de 2022 volvimos a la oficina con dos días "
        "remotos por semana a elección de cada persona, lo que hizo difícil coincidir para las revisiones creativas y las "
        "reuniones con clientes. Esta versión fija días comunes de oficina y ordena la disponibilidad y la desconexión. Fue "
        "conversada con el equipo en la reunión del 11 de febrero de 2025."]),
    ("Alcance", [
        "Rige para todo el personal en relación de dependencia. El pasante trabaja en la oficina los días y horarios de su "
        "acuerdo de pasantía. Los freelancers organizan su trabajo según su contrato y no están alcanzados."])]
