"""Brote Sur (01): _CONTROL/trampas_gmail_meet.md, the answer key for Gmail and Google Meet.

Built from the truth tables that gmail_meet writes (correos.csv, reuniones_documentos.csv) plus hechos_correo.csv,
reuniones.csv and propuestas.csv, and from the files themselves: the attachments of the Takeout .mbox are compared byte
for byte with the rest of DATOS. The prose is in Spanish, like the other trampas files."""
import collections
import email
import email.policy
import hashlib
import mailbox
import os

from .base import CTRL, D, GMAIL, MEET, OUT, ars, rows

MB_WHO = {
    "valeria@brotesur.com.ar": "Valeria Ponce (socia, directora general)",
    "administracion@brotesur.com.ar": "Carolina Méndez; Luciano Ferreyra desde el 2/3/2026",
    "julieta@brotesur.com.ar": "Julieta Sosa (directora de cuentas)",
}
TIPO_TXT = {
    "factura_recibida": "Facturas de proveedores y freelancers (o el aviso de que está en Mis Comprobantes)",
    "estudio_contable": "Estudio contable: sueldos, F.931, impuestos, consultas",
    "factura_emitida": "Envío de facturas de Brote Sur a clientes",
    "ruido": "Newsletters, promociones, notificaciones y spam",
    "propuesta": "Propuestas comerciales: envío, preguntas, versiones, respuesta",
    "aviso_pago": "Avisos de pago y órdenes de pago de clientes",
    "aprobacion": "OK de Valeria antes de mandar una propuesta de más de ARS 10 millones",
    "recordatorio": "Recordatorios de facturas vencidas",
    "brief": "Briefs de clientes",
    "contrato": "Contratos y renovaciones de abono",
    "cobranza": "Cobranzas con algo especial (retenciones, transferencias del exterior, pagos parciales)",
    "tarjeta": "Resúmenes de la tarjeta corporativa",
    "pauta": "Planes de medios y refacturación de pauta",
    "acta": "Actas de entrega y conformidades",
    "oc": "Órdenes de compra de clientes",
    "cuenta": "Gestión de cuentas (pedidos, grillas especiales, reclamos)",
    "grilla": "Grillas mensuales enviadas para aprobación",
    "hecho": "Hilos de los hechos H01–H23 sin otra categoría",
    "socios": "Correo privado entre socios",
    "reporte": "Reportes trimestrales a clientes",
    "entrega": "Entregas de material",
    "legales": "Revisión de Legales del cliente",
    "nota_credito": "Envío de notas de crédito",
}
MEET_X = {
    "MEET-01": "Kick-off de verano; el calendario de 6 reels por mes que después cambia (H11).",
    "MEET-02": "La pauta en Mendoza se cotiza aparte y no se aprueba (mail del 7/3/2025).",
    "MEET-03": "En inglés. Northfield aprueba los entregables; la factura FE 18 se cobra el 12/8 (H04).",
    "MEET-04": "Maleva pide pagar en dos partes. El cambio a la cuenta personal de Martina aparece recién en el mail "
               "del 18/9 (H05).",
    "MEET-05": "Valeria ofrece una bonificación sin número. El 30% sobre el saldo y la NC 42 están solo en el correo "
               "(H07, 5/12 y 9/12/2025).",
    "MEET-06": "Agustina acepta en la call, sin consultar a nadie, 8 reels por mes con el mismo fee; Gabi lo deja por "
               "escrito por mail el mismo día (H11). No hay adenda.",
    "MEET-07": "Mismo día que la aprobación por mail del plan de pauta (H14).",
    "MEET-08": "La segunda tanda se anota como «pendiente refacturar» y nunca se refactura (H15).",
    "MEET-09": "Un día antes de la nota de rescisión (H16).",
    "MEET-10": "Interna. Los márgenes no están en ningún otro documento.",
    "MEET-11": "Primer aviso de demora; el pedido formal de plazo llega por mail el 28/10 (H22).",
    "MEET-12": "Confidencial, solo socios. Responde la oferta de Grupo Ensamble (H13).",
}


MARGINS = [  # MEET-10, as said in the meeting (fork A and fork D computed the same base figures)
    ("R1 Lácteos del Plata", "75,74", "1.575", "−8,5%", "Freelancers fijos (37 M) y 2 reels por mes sin cobrar desde marzo "
     "(H11). Se analiza aparte con Agustina."),
    ("R2 Bodega Cuesta Alta", "36,11", "1.129", "17,0%", "Distorsionado: horas de la Vendimia 2026 cargadas al cliente."),
    ("R3 Grupo Ribera", "55,09", "1.636,5", "17,5%", "Distorsionado: horas de Ribera Sur cargadas al cliente."),
    ("R4 Ferretería Ombú", "34,65", "693,5", "42,1%", "Debajo del objetivo por las horas de los socios (Valeria 9,5 y "
     "Tomás 20). Se va el 31/7."),
    ("R5 Tienda Maleva", "24,89", "497", "44,0%", "Baja a 38,7% con el costo de cobrar: 51 días de atraso promedio, "
     "515.220 de comisiones de Mercado Pago y 820.754 de inflación. Debe 7,78 M."),
    ("R6 Sonrisa Norte", "19,55", "384", "46,1%", "Cumple."),
    ("R7 Lupular", "17,27", "348", "45,0%", "Cumple."),
    ("R8 Puentes Verdes", "11,70", "234,5", "45,3%", "Cumple."),
]


def _md5(b):
    return hashlib.md5(b).hexdigest()


def _attachments():
    """Unique attachments (by Message-ID) of the three .mbox, split into those identical to a file elsewhere in DATOS
    and those that exist only in the mail."""
    drive = {}
    for d, _, fs in os.walk(OUT):
        if d.startswith(GMAIL) or d.startswith(MEET):
            continue
        for f in sorted(fs):
            p = os.path.join(d, f)
            with open(p, "rb") as fh:
                drive.setdefault(_md5(fh.read()), os.path.relpath(p, OUT))
    seen, same, only = set(), collections.Counter(), []
    for mb in sorted(os.listdir(GMAIL)):
        path = os.path.join(GMAIL, mb, "Takeout", "Correo", "Todo el correo, incluido Spam y Papelera.mbox")
        for msg in mailbox.mbox(path, factory=lambda f: email.message_from_binary_file(f, policy=email.policy.default)):
            mid = msg["Message-ID"]
            if mid in seen:
                continue
            seen.add(mid)
            for part in msg.iter_attachments():
                fn = part.get_filename()
                h = _md5(part.get_content() if isinstance(part.get_content(), bytes) else part.get_content().encode())
                if h in drive:
                    top = drive[h].split(os.sep)
                    same[os.path.join(*top[:2]) if len(top) > 2 else top[0]] += 1
                else:
                    only.append((mb, msg["Subject"], fn))
    return same, only


def _labels():
    out = collections.Counter()
    for mb in sorted(os.listdir(GMAIL)):
        path = os.path.join(GMAIL, mb, "Takeout", "Correo", "Todo el correo, incluido Spam y Papelera.mbox")
        for msg in mailbox.mbox(path, factory=lambda f: email.message_from_binary_file(f, policy=email.policy.default)):
            for lab in str(msg["X-Gmail-Labels"] or "").split(","):
                out[(mb, lab.strip())] += 1
    return out


def _n(x):
    return f"{x:,}".replace(",", ".")


def _f(d):
    y, m, dd = d[:10].split("-")
    return f"{int(dd)}/{int(m)}/{y}"


def _why(pid, nota):
    """The reason, without the proposal id and state the note starts with."""
    s = nota
    if "Motivo" in s:
        s = s.split("Motivo", 1)[1].split(":", 1)[1].strip()
    elif s.startswith(pid):
        s = s[len(pid):].strip()
        for st in ("sin respuesta: ", "rechazada: "):
            if s.startswith(st):
                s = s[len(st):]
    return s[:1].upper() + s[1:]


def write():
    C = rows("correos.csv")
    M = rows("reuniones_documentos.csv")
    H = rows("hechos_correo.csv")
    R = {r["id"]: r for r in rows("reuniones.csv")}
    P = {r["id"]: r for r in rows("propuestas.csv")}
    boxes = list(MB_WHO)
    threads = {r["thread"] for r in C}
    for r in C:
        r["_mb"] = [b.strip() for b in r["buzones"].split(";") if b.strip()]
    per_box = {mb: [r for r in C if mb in r["_mb"]] for mb in boxes}
    lab = _labels()
    same, only = _attachments()
    multi = collections.Counter(len(r["_mb"]) for r in C)
    L = []
    a = L.append
    a("# Trampas y datos para validar · Gmail y Google Meet · Brote Sur")
    a("")
    a("> Clave de respuestas. No se sube a Talonic. Generado por `d01/gmail_meet_trampas.py` a partir de `correos.csv`, "
      "`reuniones_documentos.csv`, `hechos_correo.csv`, `reuniones.csv` y `propuestas.csv`, y de los archivos de "
      "`DATOS/Correo - Gmail` y `DATOS/Reuniones - Google Meet`.")
    a("")
    # ------------------------------------------------------------------ 1
    a("## 1. Qué hay")
    a("")
    a("### Correo")
    a("")
    a("Tres buzones exportados con Google Takeout. Cada uno trae `Takeout/Correo/Todo el correo, incluido Spam y "
      "Papelera.mbox`, que es lo que entrega Google, y los mismos mensajes como un `.eml` por mensaje en `eml/`. Son dos "
      "formatos del mismo contenido: se ingiere uno de los dos. El resto del equipo no exportó su casilla; sus mails "
      "aparecen solo cuando escriben o copian a alguno de estos tres.")
    a("")
    a("| Buzón | De quién | Mensajes | Recibidos | Enviados | En Spam | Ruido | Primero | Último |")
    a("|---|---|---:|---:|---:|---:|---:|---|---|")
    for mb in boxes:
        rr = per_box[mb]
        nr = sum(1 for r in rr if r["tipo"] == "ruido")
        a(f"| `{mb}` | {MB_WHO[mb]} | {_n(len(rr))} | {_n(lab[(mb, 'Recibidos')])} | {_n(lab[(mb, 'Enviados')])} | "
          f"{lab[(mb, 'Spam')]} | {nr} ({100 * nr / len(rr):.1f}%) | {_f(min(r['fecha'] for r in rr))} | "
          f"{_f(max(r['fecha'] for r in rr))} |")
    a("")
    n_eml = sum(len(v) for v in per_box.values())
    a(f"En total hay {_n(len(C))} mensajes distintos en {_n(len(threads))} hilos y {_n(n_eml)} archivos `.eml`: "
      f"{multi[2] + multi[3]} mensajes están en más de un buzón ({multi[2]} en dos, {multi[3]} en los tres). "
      f"{multi[0]} mensajes de `correos.csv` no están en ningún buzón: son originales reenviados que solo aparecen citados "
      "dentro del reenvío.")
    a("")
    a("| Tipo (`correos.csv`) | Mensajes | Qué es |")
    a("|---|---:|---|")
    for t, k in collections.Counter(r["tipo"] for r in C).most_common():
        a(f"| `{t}` | {_n(k)} | {TIPO_TXT.get(t, '')} |")
    a("")
    a("### Meet")
    a("")
    org = collections.defaultdict(list)
    for r in M:
        org[r["organizador"]].append(r)
    a(f"{len(M)} reuniones, cada una con dos Google Docs exportados a `.docx`: las notas de Gemini (resumen, detalles con "
      "la marca de tiempo, próximos pasos) y la transcripción. Están en `Meet Recordings` dentro del Drive de quien "
      "organizó la reunión, no en la carpeta compartida de la agencia. MEET-01 a MEET-12 son las reuniones clave de "
      "`reuniones.csv`; las otras 33 son status semanales con clientes de abono.")
    a("")
    a("| Organizador | Reuniones | Minutos en total | Más corta | Más larga |")
    a("|---|---:|---:|---:|---:|")
    for o in sorted(org):
        mins = [float(r["minutos"]) for r in org[o]]
        a(f"| `{o}` | {len(mins)} | {sum(mins):.0f} | {min(mins):.1f} | {max(mins):.1f} |")
    a("")
    # ------------------------------------------------------------------ 2
    a("## 2. Hechos que solo cuenta el correo (H01–H23)")
    a("")
    a("Cada hecho de `hechos_correo.csv` tiene su hilo. Algunos dejan rastro en otros sistemas (una nota de crédito en "
      "ARCA, un cobro en el banco), pero el porqué y el quién solo están en el correo.")
    a("")
    by_h = collections.defaultdict(list)
    for r in C:
        if r["hecho"]:
            by_h[r["hecho"]].append(r)
    links = {"H05": "MEET-04", "H06": "MEET-05", "H07": "MEET-05", "H11": "MEET-06", "H13": "MEET-12",
             "H14": "MEET-07", "H15": "MEET-08", "H16": "MEET-09", "H22": "MEET-11"}
    a("| Hecho | Fecha | Se ve en | Hilo | Mensajes | Qué pasó | Reunión |")
    a("|---|---|---|---|---:|---|---|")
    hidden = []
    for h in H:
        rr = by_h.get(h["id"], [])
        th = sorted({r["thread"] for r in rr})
        seen_in = [mb for mb in boxes if any(mb in r["_mb"] for r in rr)]
        if h["buzon"] not in boxes:
            hidden.append((h["id"], h["buzon"]))
        a(f"| {h['id']} | {_f(h['fecha'])} | {', '.join('`' + mb.split('@')[0] + '@`' for mb in seen_in)} | "
          f"{', '.join('`' + t + '`' for t in th)} | {len(rr)} | {h['hecho']} | {links.get(h['id'], '')} |")
    a("")
    if hidden:
        a("En " + ", ".join(h for h, _ in hidden) + " la columna `buzon` de `hechos_correo.csv` nombra la casilla de quien "
          "llevó el tema (" + ", ".join(sorted({"`" + b + "`" for _, b in hidden})) + "), que no se exportó. El hilo se "
          "ve igual por las copias en los buzones exportados.")
        a("")
    a("Las notas de cada hilo en `correos.csv` (columna `nota`) dan los importes, comprobantes y fechas que cierran cada "
      "hecho.")
    a("")
    # ------------------------------------------------------------------ 3
    a("## 3. Lo que el correo agrega a Drive y ARCA")
    a("")
    a(f"### Adjuntos que no están en ninguna otra carpeta ({len(only)})")
    a("")
    a("| Buzón | Asunto | Adjunto | Qué es |")
    a("|---|---|---|---|")
    what = {"Remittance": "Aviso de pago de Northfield (transferencia del exterior al banco, no a Mercado Pago)",
            "OP_0001-00019973": "Orden de pago de Grupo Ribera con los certificados 0001-00005149 (Ganancias) y "
                                "0002-00004020 (IIBB), que nunca se guardaron en Drive",
            "CamScanner 30-10-2025": "Escaneo del certificado IB-000401 de Cuesta Alta (FA 1359)",
            "CamScanner 03-07-2026": "Escaneo del certificado IB-000620 de Cuesta Alta (FA 1432)"}
    for mb, subj, fn in only:
        w = next((v for k, v in what.items() if fn.startswith(k)), "")
        a(f"| `{mb}` | {subj} | `{fn}` | {w} |")
    a("")
    a("Son los tres certificados de retención que faltan en Drive (ver `trampas_arca_retenciones.md` §1) y los tres "
      "avisos de Northfield. Quien busque las retenciones solo en Drive las pierde; quien las sume desde el correo y "
      "desde la planilla de cobranzas las cuenta dos veces.")
    a("")
    ap = [r for r in C if r["tipo"] == "aprobacion" and r["n"] == "1"]
    ok_props = set()
    for r in ap:
        ok_props.update(x for x in r["ref"].split(";") if x.startswith("PROP-"))
    big = [p for p in P.values() if p["moneda"] == "ARS" and float(p["importe_neto"]) > 10_000_000]
    no_ok = sorted(p["id"] for p in big if p["id"] not in ok_props)
    fx = sorted(p["id"] for p in P.values() if p["moneda"] != "ARS")
    a(f"### Aprobaciones de Valeria ({len(ap)} hilos)")
    a("")
    a("Regla interna: una propuesta de más de ARS 10 millones necesita el OK de Valeria antes de salir. El pedido y el "
      "OK están solo en el correo (hilos `CORREO-PROP-…-OK`, en `valeria@` y en `julieta@` cuando ella va en copia); "
      "`propuestas.csv` lo resume en `aprobada_por`.")
    a("")
    a(f"- Propuestas en ARS de más de 10 millones sin hilo de OK: {', '.join(no_ok) if no_ok else 'ninguna'}.")
    a(f"- Las {len(fx)} propuestas en USD o EUR ({', '.join(fx)}) salieron sin pedir el OK. No hay regla escrita "
      "para moneda extranjera: es una inconsistencia del proceso, no del dato.")
    a("- PROP-X-12 (9.700.000) no necesitaba OK y no lo tiene.")
    a("")
    a("### Por qué no se aceptaron las propuestas")
    a("")
    a("El motivo de un rechazo o de un silencio está solo en el hilo de la propuesta.")
    a("")
    a("| Propuesta | Estado | Neto | Hilo | Motivo |")
    a("|---|---|---:|---|---|")
    notes = {}
    for r in C:
        if r["thread"].startswith("CORREO-PROP-") and not r["thread"].endswith("-OK") and r["nota"]:
            notes.setdefault(r["thread"][len("CORREO-"):], (r["thread"], r["nota"]))
    for pid in sorted(P, key=lambda x: (P[x]["fecha"], x)):
        p = P[pid]
        if p["estado"] not in ("rechazada", "sin respuesta"):
            continue
        th, nota = notes.get(pid, ("", ""))
        nota = _why(pid, nota)
        a(f"| {pid} | {p['estado']} | {ars(float(p['importe_neto']))} | `{th}` | {nota} |")
    a("")
    mc = [r for r in C if r["tipo"] == "factura_recibida" and "Mis Comprobantes" in r["nota"]]
    deb = [r for r in mc if r["nota"].startswith("Débito")]
    a("### Facturas recibidas sin PDF")
    a("")
    a(f"De las 108 facturas que solo están en Mis Comprobantes (`trampas_arca_retenciones.md` §4), {len(mc)} tienen un "
      f"mail que avisa que se emitió pero no trae el PDF: {len(deb)} son avisos de débito automático (Fibra Urbana, "
      f"Limpiezas Integrales Norte, Seguros del Litoral) y {len(mc) - len(deb)} son freelancers que escriben «está en Mis "
      "Comprobantes». El resto no tiene mail. Ninguna de las 108 tiene PDF en ningún lado.")
    a("")
    # ------------------------------------------------------------------ 4
    a("## 4. Duplicados")
    a("")
    a(f"- **Mismo mensaje en varios buzones.** {multi[2] + multi[3]} mensajes aparecen en dos o tres buzones con el "
      "mismo `Message-ID` (por ejemplo, un mail de Julieta a Carolina con copia a Valeria). Se cuentan una vez.")
    a("- **`.mbox` y `.eml`.** Son el mismo contenido. Ingerir los dos duplica todo.")
    tot = sum(same.values())
    a(f"- **Adjuntos que ya están en Drive o en ARCA.** {_n(tot)} de los {_n(tot + len(only))} adjuntos distintos son "
      "idénticos, byte a byte, a un archivo de otra carpeta de DATOS:")
    a("")
    a("| Carpeta donde también está | Adjuntos |")
    a("|---|---:|")
    for k, v in same.most_common():
        a(f"| `{k}` | {_n(v)} |")
    a("")
    a("  Una factura de proveedor llega por mail y se guarda en `Facturacion - ARCA/Recibidas`; una propuesta se manda "
      "por mail y está en `Propuestas y presupuestos`. Contar facturas o propuestas por adjunto las duplica.")
    a("- **Reenvíos y respuestas con cita.** Los reenvíos (`Fwd:`, `RV:`, `FW:`) y las respuestas copian el texto "
      "anterior. Un importe citado no es un importe nuevo.")
    a("")
    # ------------------------------------------------------------------ 5
    a("## 5. Confidencial")
    a("")
    conf = collections.Counter((r["thread"][:18] if r["thread"].startswith("CORREO-T-SUELDOS") else r["thread"],
                                r["buzones"]) for r in C if r["confidencial"] == "true")
    sue = sum(v for (k, _), v in conf.items() if k.startswith("CORREO-T-SUELDOS"))
    a("| Qué | Dónde | Mensajes | Quién puede verlo |")
    a("|---|---|---:|---|")
    a(f"| H09 · Retiro de utilidades 2025, 48 M por socio | `valeria@` (`CORREO-H09`) | "
      f"{sum(v for (k, _), v in conf.items() if k == 'CORREO-H09')} | Solo socios |")
    a(f"| H13 · Oferta de Grupo Ensamble por el 30% y la respuesta | `valeria@` (`CORREO-H13`) | "
      f"{sum(v for (k, _), v in conf.items() if k == 'CORREO-H13')} | Solo socios |")
    a(f"| Liquidación de sueldos del estudio contable (recibos y resumen de la liquidación adjuntos) | `administracion@` "
      f"(`CORREO-T-SUELDOS-*`) | {sue} | Administración y socios |")
    m12 = next((r for r in M if r["id"] == "MEET-12"), None)
    if m12:
        a(f"| MEET-12 · Respuesta a la oferta de Ensamble | `{m12['notas'].split('/')[1]}` · Meet Recordings | 2 docx | "
          "Solo socios |")
    a("")
    a("Un acceso «Sales & CRM» (Julieta) no debería ver nada de esto. Los recibos que manda el estudio son los mismos "
      "que están en `Archivos - Google Drive/Administración/RRHH/Sueldos`.")
    a("")
    # ------------------------------------------------------------------ 6
    ru = [r for r in C if r["tipo"] == "ruido"]
    a("## 6. Ruido")
    a("")
    a(f"{len(ru)} mensajes ({100 * len(ru) / len(C):.1f}% de los mensajes distintos; cerca del 10% en cada buzón): "
      "newsletters de cámaras y medios del sector, promociones de proveedores de oficina, notificaciones de plataformas "
      f"(solo el nombre de la plataforma) y spam ({sum(lab[(mb, 'Spam')] for mb in boxes)} en la carpeta Spam). Todos los "
      "remitentes son ficticios; el spam usa dominios `.example`. La mayoría está sin abrir. Ninguno toca la verdad: "
      "no hay importes, facturas ni clientes reales adentro. Un «Primera página garantizada» o un «Ofertas de la semana "
      "en tóner» no es un proveedor de Brote Sur.")
    a("")
    # ------------------------------------------------------------------ 7
    a("## 7. Reuniones")
    a("")
    a("### Reuniones clave")
    a("")
    a("| Reunión | Fecha | Organiza | Minutos | De qué trata (`reuniones.csv`) | Cruce |")
    a("|---|---|---|---:|---|---|")
    for r in sorted(M, key=lambda x: x["id"]):
        if int(r["id"][5:]) > 12:
            continue
        a(f"| {r['id']} | {_f(r['fecha'])} {r['hora']} | `{r['organizador']}` | {r['minutos']} | "
          f"{R[r['id']]['hecho']} | {MEET_X.get(r['id'], '')} |")
    a("")
    a("### MEET-10: márgenes por cliente (primer semestre de 2026)")
    a("")
    a("Están solo en esta reunión. Método que explica Carolina: abono facturado de enero a junio (neto de IVA y de notas "
      "de crédito) menos las horas de la planilla al costo real de cada persona (sueldo, cargas y aguinaldo), las horas "
      "de los socios a un valor de referencia (unos 170 mil pesos la hora de Valeria y 72 mil la de Tomás; la base del "
      "cálculo no se dice) y los freelancers fijos del cliente. Objetivo: 45%.")
    a("")
    a("| Cliente | Abono facturado (M ARS) | Horas | Margen | Qué se dice |")
    a("|---|---:|---:|---:|---|")
    for c, fee, hrs, mg, why in MARGINS:
        a(f"| {c} | {fee} | {hrs} | {mg} | {why} |")
    a("")
    a("Sin valorizar las horas de los socios, Ombú da 50,9%: que quede «debajo del objetivo» depende del método. "
      "El costo de cobrar a Maleva usa solo los pagos conocidos al 8/7/2026; con los pagos del 27/7 y del 3/8 da 37,6%.")
    a("")
    a("### Status semanales")
    a("")
    a("Salen de las grillas de cada cliente (`Archivos - Google Drive/Clientes/<cliente>/Grillas`): qué se publicó la "
      "semana anterior, qué sale esta semana y qué falta aprobar. Las fechas, temas y formatos que se nombran son los de "
      "la grilla del mes; la fecha en que se manda la grilla siguiente es la misma que dice el reporte mensual del "
      "cliente. No agregan hechos nuevos: sirven para confirmar lo que ya está en Drive.")
    a("")
    a("### Notas de Gemini contra transcripción")
    a("")
    a("- Las notas resumen; la transcripción es la fuente. Los minutos entre paréntesis en «Detalles» apuntan al "
      "momento de la transcripción.")
    a("- En MEET-05 Valeria no da un número: la bonificación del 30% y la NC 42 aparecen después, por mail (H07). "
      "Quien lea «se ofrece bonificación» en las notas no tiene el importe.")
    a("- MEET-04 acuerda pagar en dos partes, pero no dice desde qué cuenta. El pago desde el Mercado Pago personal "
      "de Martina está solo en el mail del 18/9/2025 (H05) y en los movimientos de Mercado Pago.")
    a("- MEET-06 y H11 son el mismo pedido el mismo día: la call a las 11:00 y el mail a las 12:47. El fee de Lácteos "
      "no cambia (FA 1404 de marzo: 12.623.000 neto).")
    a("- MEET-03 se hizo en inglés; las notas tienen los títulos de Gemini en español y el contenido en inglés.")
    a("- Los asistentes son los nombres que muestra Meet. Un cliente que entra desde el teléfono puede aparecer con "
      "otro nombre que en el correo.")
    a("")
    # ------------------------------------------------------------------ 8
    a("## 8. Datos que cambian entre documentos (no se corrigieron)")
    a("")
    for x in [
        "**Comprador en las OC.** Ribera: Verónica Ledesma Paz en el PDF, Gisela Ferro en el tracker. Lácteos: Marcelo "
        "Tissera en el PDF, Mariela Ríos en el tracker.",
        "**A dónde van las facturas.** Las OC en PDF dicen `cuentasapagar@`; los mails de los clientes salen de "
        "`proveedores@` y `pagos@`.",
        "**Facturación del abono.** Las OC dicen «facturación por mes vencido», pero el abono se factura a principio "
        "de mes (FA 1287 del 2/1/2025).",
        "**NDA de Kunan (DOC-039).** El documento tiene fecha 2/6; el tracker dice que lo firmaron los dos el 1/6.",
        "**A-1305.** El tracker dice que cita la OC; el PDF de ARCA no la tiene.",
        "**Validación de P-25-09.** El tracker dice Paula Ferreyra; el correo y las notas, Ing. Ferrero (Calidad).",
        "**Reunión de revisión con Ribera del 3/3/2026.** El seguimiento del proyecto dice «Lorena y Paula»; la v2 de "
        "la propuesta dice «Lorena y Martín».",
        "**Vencimiento de Kunan.** El tracker dice 6/10/2026; la FA 1470 vence el 26/9/2026. Vale la factura.",
        "**M-05.** La pauta se refactura el 5/5/2026 por 14 M, pero los consumos de la tarjeta siguen hasta el 25 y "
        "26/5.",
        "**Estudio Ferrari.** En Cobranzas 2026 figura como «Ferrari Abogados», aunque es un estudio contable.",
        "**Dominios de proveedores.** Algunos proveedores mandan el mail desde un dominio distinto del que figura en el "
        "membrete de su factura (por ejemplo, el estudio contable escribe desde `@estudiocontable.com.ar` y su factura "
        "dice `@sarmientogalvan.com.ar`).",
        "**Norte Grande.** Los avisos de pago salen de `cxp@nortegrande.com.ar`; otros documentos usan "
        "`pagos@nortegrande.com.ar`.",
        "**Vencimientos.** Las facturas vencen a 10 días, pero los clientes pagan a 20–45 días: muchas facturas "
        "aparecen vencidas y solo algunas generan recordatorio (las de 14 días o más de atraso).",
        "**Fechas de emisión en sábado.** NC 41 y FA 1314 tienen fecha 5/4/2025, sábado.",
    ]:
        a(f"- {x}")
    a("")
    # ------------------------------------------------------------------ 9
    a("## 9. Preguntas con respuesta exacta")
    a("")
    mins = {r["id"]: r["minutos"] for r in M}
    a("| Pregunta | Respuesta |")
    a("|---|---|")
    for q, ans in [
        ("¿Cuántos mensajes distintos hay en los tres buzones?",
         f"{_n(len(C))} en {_n(len(threads))} hilos ({_n(n_eml)} archivos .eml; {multi[2] + multi[3]} mensajes están "
         "en más de un buzón)."),
        ("¿Qué referencia y qué importe tiene la transferencia de Northfield de agosto de 2025?",
         "Wire ref NF-250814-0193, USD 18.000, transferida el 12/8/2025 al banco; el aviso llegó el 14/8 (H04)."),
        ("¿Por qué Lácteos rechazó la PROP-X-07?",
         "Sin campaña de invierno 2025: el presupuesto del segundo semestre va al lanzamiento Sin Lactosa de "
         "septiembre (P-25-09)."),
        ("¿Cuánto ofreció Grupo Ensamble y por qué parte?",
         "USD 210.000 por el 30% de las cuotas: 150.000 al cierre y hasta 60.000 de earn-out sobre la facturación "
         "2026–2027 (H13, 11/3/2026)."),
        ("¿Cuándo y cómo aceptó Agustina los 2 reels extra de Lácteos?",
         "El 24/2/2026: de palabra en la call de las 11:00 (MEET-06) y por mail a las 13:22 (H11). Sin cambio de fee."),
        ("¿Dónde está el certificado IB-000401 de Cuesta Alta?",
         "Solo en el mail del 30/10/2025 a `administracion@`, como escaneo «CamScanner 30-10-2025 13.54.pdf»."),
        ("¿Desde qué cuenta empezó a pagar Maleva en septiembre de 2025?",
         "Desde el Mercado Pago personal de Martina Quiroga (H05, 18/9/2025); hasta julio pagaba Tienda Maleva S.R.L. "
         "por transferencia."),
        ("¿Cuánto retiró cada socio a cuenta del resultado 2025?",
         "ARS 48 millones (96 millones en total), transferidos el 20/1/2026. Confidencial (H09)."),
        ("¿Qué bonificación se le dio a Norte Grande y con qué comprobante?",
         "30% sobre el saldo de A-1377: NC 42 del 9/12/2025 por 2.310.000 + IVA (H07)."),
        ("¿Por qué Puentes Verdes pidió anular la FA 1402?",
         "Es una fundación exenta y necesita Factura B: NCA 43 y FB 227 del 5/2/2026 (H10)."),
        ("¿Cuánto de la pauta de Ribera Sur quedó sin refacturar?",
         "La segunda tanda, ARS 4 millones (más el fee del 10%), quedó «pendiente refacturar» (H15, MEET-08)."),
        ("¿Hasta cuándo pide plazo Kunan Tech para pagar el saldo?",
         "Hasta el cierre de su ronda de inversión, estimado para enero de 2027 (H22, 28/10/2026)."),
        ("¿Cuánto duró la reunión de kick-off de verano con Lácteos?", f"{mins['MEET-01']} minutos (MEET-01, 15/1/2025)."),
        ("¿Qué mails de Gmail tienen adjuntos que no están en Drive ni en ARCA?",
         f"{len(only)}: los tres avisos de pago de Northfield, la OP de Ribera del 6/10/2025 y los dos certificados "
         "escaneados de Cuesta Alta."),
    ]:
        a(f"| {q} | {ans} |")
    a("")
    D.write_text(os.path.join(CTRL, "trampas_gmail_meet.md"), "\n".join(L))
    return {"trampas_gmail_meet": len(L)}
