"""Brote Sur (01): Gmail engine.

A thread is a list of messages written by hand or from a template. The engine does what a mail client does: subject
prefixes, quoted history in the sender's client style (Gmail or Outlook, Spanish or English), signatures, a text/plain
and a text/html part, attachments, Message-ID / In-Reply-To / References. Each message lands in every exported mailbox
that sent or received it (From, To, Cc or Bcc). Output: one .eml per message per mailbox and a Google Takeout .mbox per
mailbox, with X-GM-THRID and X-Gmail-Labels as Takeout writes them.

Only three mailboxes are exported (ficha §5): valeria@, administracion@ (Carolina and Luciano) and julieta@. Mail of
Agustina, Facundo or Florencia reaches the export only when one of those three is in copy or gets a forward."""
import datetime as dt
import html as H
import os
import re

from .base import ADMIN, CLI, D, DOMAIN, PEOPLE, R, firma

TZ = dt.timezone(dt.timedelta(hours=-3))
EXPORT = ["valeria@" + DOMAIN, ADMIN, "julieta@" + DOMAIN]
MBOX_NAME = "Todo el correo, incluido Spam y Papelera.mbox"

DIA_AB = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MES_AB = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sept", "oct", "nov", "dic"]
DIA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
       "noviembre", "diciembre"]
DAY_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MON_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def at(d, hm):
    """'2026-02-24', '12:47' -> aware datetime (Buenos Aires, UTC-3, no DST)."""
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    hh, mm = (int(x) for x in hm.split(":"))
    return dt.datetime(d.year, d.month, d.day, hh, mm, R("sec", d, hm).randrange(60), tzinfo=TZ)


class Party:
    """Someone who writes or receives mail. style: gmail | outlook | apple (quote style of their client);
    lang: es | en."""

    def __init__(self, name, email, style="gmail", lang="es", sig=None):
        self.name, self.email, self.style, self.lang, self.sig = name, email, style, lang, sig

    @property
    def addr(self):
        return D.addr(self.name, self.email)

    def __repr__(self):
        return self.addr


def staff(pid, en=False):
    p = PEOPLE[pid]
    mail = ADMIN if pid in ("bs03", "bs04") else p["email"]
    return Party(p["name"], mail, "gmail", "en" if en else "es", firma(pid, en=en))


def client(code, sig=None, style=None):
    c = CLI[code]
    return Party(c["contact_name"], c["contact_email"], style or "gmail", "en" if code.startswith("X") else "es", sig)


# ------------------------------------------------------------------ quoting
def _d_es_short(w):
    return f"{DIA_AB[w.weekday()]}, {w.day} {MES_AB[w.month - 1]} {w.year} a las {w:%H:%M}"


def _d_es_long(w):
    return f"{DIA[w.weekday()]}, {w.day} de {MES[w.month - 1]} de {w.year} {w:%H:%M}"


def _d_en_short(w):
    hh = w.hour % 12 or 12
    return f"{DAY_EN[w.weekday()][:3]}, {MON_EN[w.month - 1][:3]} {w.day}, {w.year} at {hh}:{w:%M} {'AM' if w.hour < 12 else 'PM'}"


def _d_en_long(w):
    hh = w.hour % 12 or 12
    return f"{DAY_EN[w.weekday()]}, {MON_EN[w.month - 1]} {w.day}, {w.year} {hh}:{w:%M} {'AM' if w.hour < 12 else 'PM'}"


def _addrs(ps):
    return "; ".join(p.addr for p in ps)


def _gt(s):
    return "\n".join((">" + x) if x.startswith(">") else ("> " + x if x else ">") for x in s.split("\n"))


def _html_para(text):
    out = []
    for line in text.split("\n"):
        out.append(H.escape(line) if line else "")
    return "<br>".join(out)


def quote_block(prev, writer):
    """(text, html) of the quoted history that `writer`'s client appends below a reply to `prev`."""
    w = prev["at"]
    f = prev["frm"]
    if writer.style == "outlook":
        if writer.lang == "en":
            head = [f"From: {f.addr}", f"Sent: {_d_en_long(w)}", f"To: {_addrs(prev['to'])}"]
            if prev["cc"]:
                head.append(f"Cc: {_addrs(prev['cc'])}")
            head.append(f"Subject: {prev['subject']}")
        else:
            head = [f"De: {f.addr}", f"Enviado: {_d_es_long(w)}", f"Para: {_addrs(prev['to'])}"]
            if prev["cc"]:
                head.append(f"CC: {_addrs(prev['cc'])}")
            head.append(f"Asunto: {prev['subject']}")
        text = "\n\n" + "_" * 32 + "\n" + "\n".join(head) + "\n\n" + prev["text"]
        hh = "".join(f"<b>{H.escape(x.split(':', 1)[0])}:</b>{H.escape(x.split(':', 1)[1])}<br>" for x in head)
        html = ('<div id="appendonsend"></div><hr style="display:inline-block;width:98%" tabindex="-1">'
                f'<div id="divRplyFwdMsg" dir="ltr"><font face="Calibri, sans-serif" style="font-size:11pt" '
                f'color="#000000">{hh}</font><div>&nbsp;</div></div>{prev["html"]}')
        return text, html
    if writer.lang == "en":
        attr = f"On {_d_en_short(w)} {f.name} <{f.email}> wrote:"
    elif writer.style == "apple":
        attr = f"El {w.day} {MES_AB[w.month - 1]} {w.year}, a las {w:%H:%M}, {f.name} <{f.email}> escribió:"
    else:
        attr = f"El {_d_es_short(w)}, {f.name} (<{f.email}>) escribió:"
    text = "\n\n" + attr + "\n\n" + _gt(prev["text"])
    html = (f'<br><div class="gmail_quote"><div dir="ltr" class="gmail_attr">{H.escape(attr)}<br></div>'
            '<blockquote class="gmail_quote" style="margin:0px 0px 0px 0.8ex;border-left:1px solid rgb(204,204,204);'
            f'padding-left:1ex">{prev["html"]}</blockquote></div>')
    return text, html


def forward_block(prev, writer):
    w = prev["at"]
    f = prev["frm"]
    if writer.style == "outlook":
        return quote_block(prev, writer)
    if writer.lang == "en":
        head = ["---------- Forwarded message ---------", f"From: {f.name} <{f.email}>", f"Date: {_d_en_short(w)}",
                f"Subject: {prev['subject']}", f"To: {', '.join(p.addr for p in prev['to'])}"]
    else:  # Gmail in Spanish mixes "De:" with English field names
        head = ["---------- Forwarded message ---------", f"De: {f.name} <{f.email}>", f"Date: {_d_es_short(w)}",
                f"Subject: {prev['subject']}", f"To: {', '.join(p.addr for p in prev['to'])}"]
    if prev["cc"]:
        head.append(f"Cc: {', '.join(p.addr for p in prev['cc'])}")
    text = "\n\n" + "\n".join(head) + "\n\n\n" + prev["text"]
    html = (f'<br><div class="gmail_quote"><div dir="ltr" class="gmail_attr">{"<br>".join(H.escape(x) for x in head)}'
            f'<br></div><br><br>{prev["html"]}</div>')
    return text, html


# ------------------------------------------------------------------ ids
def _ms(w):
    return int(w.timestamp() * 1000)


def gm_id(w, *key):
    """A Gmail-like 64-bit id: milliseconds in the high bits, noise in the low 20."""
    return (_ms(w) << 20) | R("gmid", *key).randrange(1 << 20)


def message_id(m, key):
    f = m["frm"]
    tok = D.h("mid", key, n=40)
    if f.style == "outlook":
        dom = f.email.split("@")[1]
        return f"<{tok[:12].upper()}{tok[12:30].upper()}@{dom}>"
    if f.email.endswith("@" + DOMAIN) or f.email.endswith("@gmail.com") or f.style == "gmail":
        import base64
        b = base64.b64encode(bytes.fromhex(tok)).decode().replace("/", "_").replace("+", "-").rstrip("=")
        return f"<CA{b[:2]}+{b[2:]}@mail.gmail.com>"
    return f"<{tok}@{f.email.split('@')[1]}>"


# ------------------------------------------------------------------ thread
class Thread:
    """key: stable id (also used for the truth CSV). subject: of the first message. labels: {mailbox: [labels]}
    added to every message of the thread in that mailbox (user labels such as 'Socios' or 'Retenciones')."""

    def __init__(self, key, subject, labels=None, important=True, hecho="", nota="", tipo="", ref="", folder=None,
                 unread=False, confidencial=False):
        """tipo: category for the truth CSV (factura_emitida, aviso_pago, propuesta, ruido...). ref: ids of the related
        truth records, ';'-separated. folder: replaces 'Recibidos' for received mail (e.g. 'Spam'). unread: received
        copies without the 'Abierto' label."""
        self.key, self.subject, self.labels, self.important = key, subject, labels or {}, important
        self.hecho, self.nota, self.tipo, self.ref = hecho, nota, tipo, ref
        self.folder, self.unread, self.confidencial = folder, unread, confidencial
        self.msgs = []

    def add(self, frm, to, at_, body, cc=(), bcc=(), att=(), kind="reply", subject=None, sig=True, quote=True,
            reply_to=None):
        """kind: new | reply | fwd. reply_to: index of the message answered (default the last one)."""
        self.msgs.append(dict(frm=frm, to=list(to), cc=list(cc), bcc=list(bcc), at=at_, body=body.strip("\n"),
                              att=list(att), kind="new" if not self.msgs else kind, subject=subject, sig=sig,
                              quote=quote, reply_to=reply_to))
        return self

    def build(self):
        out = []
        for i, m in enumerate(self.msgs):
            f = m["frm"]
            prev = out[m["reply_to"] if m["reply_to"] is not None else -1] if out else None
            if m["subject"]:
                subj = m["subject"]
            elif m["kind"] == "new":
                subj = self.subject
            else:
                base = re.sub(r"^((re|fwd|rv|fw|aw)\s*:\s*)+", "", prev["subject"], flags=re.I)
                if m["kind"] == "fwd":
                    pre = "RV: " if f.style == "outlook" and f.lang == "es" else ("FW: " if f.style == "outlook" else "Fwd: ")
                else:
                    pre = "RE: " if f.style == "outlook" else "Re: "
                subj = pre + base
            own = m["body"]
            if m["sig"] and f.sig:
                own_t = own + ("\n\n--\n" if f.style == "gmail" else "\n\n") + f.sig
                sig_h = "<br>".join(H.escape(x) for x in f.sig.split("\n"))
                own_h = (f'<div dir="ltr">{_html_para(own)}<br><br><span class="gmail_signature_prefix">-- </span><br>'
                         f'<div dir="ltr" class="gmail_signature">{sig_h}</div></div>') if f.style == "gmail" else \
                    f'<div>{_html_para(own)}<br><br>{sig_h}</div>'
            else:
                own_t = own
                own_h = f'<div dir="ltr">{_html_para(own)}</div>'
            if prev is not None and m["kind"] == "fwd":
                qt, qh = forward_block(prev, f)
            elif prev is not None and m["quote"]:
                qt, qh = quote_block(prev, f)
            else:
                qt, qh = "", ""
            text = own_t + qt
            if f.style == "outlook":
                htm = (f'<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"></head>'
                       f'<body><div class="elementToProof" style="font-family:Aptos,Calibri,Helvetica,sans-serif;'
                       f'font-size:12pt">{own_h}</div>{qh}</body></html>')
                frag = f'<div>{own_h}</div>{qh}'
            else:
                htm = f'{own_h}{qh}'
                frag = htm
            mid = message_id(m, (self.key, i))
            refs = []
            if prev is not None and m["kind"] != "new":
                refs = prev["refs"] + [prev["mid"]]
                refs = refs[-10:]
            out.append(dict(m, subject=subj, text=text, html=frag, html_full=htm, mid=mid, refs=refs,
                            irt=prev["mid"] if prev is not None and m["kind"] != "new" else None, idx=i))
        return out


def _mime(fn):
    import mimetypes
    ext = fn.lower().rsplit(".", 1)[-1]
    known = {"pdf": "application/pdf", "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
             "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "jpg": "image/jpeg",
             "jpeg": "image/jpeg", "png": "image/png", "csv": "text/csv", "zip": "application/zip", "ics": "text/calendar"}
    return known.get(ext) or mimetypes.guess_type(fn)[0] or "application/octet-stream"


def _eml(m, thread_key):
    hdr = {}
    f = m["frm"]
    if f.style == "outlook":
        hdr["Thread-Topic"] = re.sub(r"^((re|fwd|rv|fw)\s*:\s*)+", "", m["subject"], flags=re.I)
        hdr["Content-Language"] = "en-US" if f.lang == "en" else "es-AR"
        if m["att"]:
            hdr["X-MS-Has-Attach"] = "yes"
    return D.eml_bytes(frm=f.addr, to=[p.addr for p in m["to"]], cc=[p.addr for p in m["cc"]] or None,
                       subject=m["subject"], date=m["at"], body=m["text"], html=m["html_full"], msgid=m["mid"],
                       in_reply_to=m["irt"], references=m["refs"] or None, headers=hdr,
                       attachments=[(a[0], a[1], (a[2] if len(a) > 2 else None) or _mime(a[0])) for a in m["att"]])


def _strip_bcc(data):
    return data


class Export:
    """Collects built threads and writes, per exported mailbox, the .eml files and the Takeout .mbox."""

    def __init__(self):
        self.box = {mb: [] for mb in EXPORT}  # mailbox -> [(datetime, thread, msg, labels, bytes)]
        self.rows = []

    def add(self, th):
        msgs = th.build()
        for m in msgs:
            data = _eml(m, th.key)
            to_cc = [p.email.lower() for p in m["to"] + m["cc"] + m["bcc"]]
            for mb in EXPORT:
                sent = m["frm"].email.lower() == mb
                got = mb in to_cc
                if not (sent or got):
                    continue
                labels = ["Enviados"] if sent else [th.folder or "Recibidos"]
                if th.important and not sent:
                    labels.append("Importante")
                if not sent and not th.unread:
                    labels.append("Abierto")
                labels += th.labels.get(mb, [])
                if sent and m["bcc"]:
                    pass
                body = data
                if not sent and m["bcc"]:  # recipients never see the Bcc header
                    body = re.sub(rb"\r?\nBcc: [^\r\n]*", b"", data, count=1)
                self.box[mb].append((m["at"], th, m, labels, body))
            self.rows.append(dict(thread=th.key, n=m["idx"] + 1, fecha=m["at"].strftime("%Y-%m-%d %H:%M"),
                                  de=m["frm"].email, para="; ".join(p.email for p in m["to"]),
                                  cc="; ".join(p.email for p in m["cc"]), asunto=m["subject"],
                                  adjuntos="; ".join(a[0] for a in m["att"]),
                                  buzones="; ".join(mb for mb in EXPORT if m["frm"].email.lower() == mb or mb in
                                                    [p.email.lower() for p in m["to"] + m["cc"] + m["bcc"]]),
                                  message_id=m["mid"], tipo=th.tipo, ref=th.ref, hecho=th.hecho,
                                  confidencial="true" if th.confidencial else "false",
                                  nota=th.nota if m["idx"] == 0 else ""))
        return msgs

    def write(self, root, eml=True, mbox=True):
        n = 0
        for mb, items in self.box.items():
            if not items:
                continue
            items.sort(key=lambda x: (x[0], x[1].key, x[2]["idx"]))
            if eml:
                used = set()
                for w, th, m, labels, data in items:
                    base = f"{w:%Y-%m-%d %H%M} - {D.fname(m['subject'], 80) or 'sin asunto'}"
                    name, k = base + ".eml", 1
                    while name.lower() in used:
                        k += 1
                        name = f"{base} ({k}).eml"
                    used.add(name.lower())
                    D.write_bytes(os.path.join(root, mb, "eml", name), data)
                    n += 1
            if mbox:
                chunks = []
                for w, th, m, labels, data in items:
                    thrid = gm_id(th.msgs[0]["at"], mb, th.key)
                    msgid = gm_id(w, mb, th.key, m["idx"])
                    u = w.astimezone(dt.timezone.utc)
                    raw = data.replace(b"\r\n", b"\n")
                    raw = re.sub(rb"(?m)^(>*From )", rb">\1", raw)
                    head = (f"From {msgid}@xxx {u:%a %b %d %H:%M:%S} +0000 {u:%Y}\n"
                            f"X-GM-THRID: {thrid}\nX-Gmail-Labels: {','.join(labels)}\n").encode()
                    if "Enviados" not in labels:
                        head += f"Delivered-To: {mb}\n".encode()
                    chunks.append(head + raw.rstrip(b"\n") + b"\n\n")
                D.write_bytes(os.path.join(root, mb, "Takeout", "Correo", MBOX_NAME), b"".join(chunks))
        return n
