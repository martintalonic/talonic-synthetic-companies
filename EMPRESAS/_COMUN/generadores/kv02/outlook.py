"""Outlook (Microsoft 365) mailbox export of K&V: one folder per mailbox, Outlook folders inside, one .eml per message.

Mailboxes exported: Sabine Vogt, Jörg Hofmann, Melanie Schröder, Thomas Becker, Katrin Wagner, Florian Neumann,
Dr. Petra Lange and the shared invoice inbox rechnungseingang@. A message lands in every exported mailbox that sent it
(Gesendete Elemente) or received it (Posteingang or a subfolder), so cc'd mail shows up twice with the same bytes.

Content: mail_keys.py (the 30 hand-written key threads of hechos_correo.csv), mail_bulk.py (call-offs, incoming
invoices, quotes, payment advices, dunning, certificates, internal coordination) and mail_noise.py (newsletters,
promotions, spam, out-of-office). Truth: verdad/correos_documentos.csv (one row per file)."""
import base64
import datetime as dt
import importlib
import mimetypes
import os
import re

import docs
from .base import (KV, person, kv_signature, out, register, rel, hnum, rng, translit, cust, supplier,  # noqa: F401
                   contact_of, cust_phone)

TZ = docs.TZ_DE
DOMAIN = KV["domain"]
INBOX = f"rechnungseingang@{DOMAIN}"

# exported mailboxes: address -> org id (None for the shared inbox)
MAILBOXES = {
    f"sabine.vogt@{DOMAIN}": "kv02", f"joerg.hofmann@{DOMAIN}": "kv03", f"melanie.schroeder@{DOMAIN}": "kv04",
    f"thomas.becker@{DOMAIN}": "kv05", f"katrin.wagner@{DOMAIN}": "kv06", f"florian.neumann@{DOMAIN}": "kv07",
    f"petra.lange@{DOMAIN}": "kv10", INBOX: None,
}
# distribution lists and their exported members
DLISTS = {f"buchhaltung@{DOMAIN}": [f"joerg.hofmann@{DOMAIN}"],
          f"einkauf@{DOMAIN}": [f"thomas.becker@{DOMAIN}"],
          f"qualitaet@{DOMAIN}": [f"petra.lange@{DOMAIN}"],
          f"vertrieb@{DOMAIN}": [f"katrin.wagner@{DOMAIN}"],
          f"fuehrungskreis@{DOMAIN}": [f"sabine.vogt@{DOMAIN}", f"joerg.hofmann@{DOMAIN}", f"thomas.becker@{DOMAIN}",
                                       f"katrin.wagner@{DOMAIN}", f"petra.lange@{DOMAIN}"],
          f"alle@{DOMAIN}": list(MAILBOXES)[:-1]}

WD = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November",
       "Dezember"]
WD_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MON_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


# ---------------------------------------------------------------- people as (name, email)
def kv(key):
    p = person(key)
    return (p["name"], p["email"])


def A(name, email):
    return (name, email)


def fmt_addr(a):
    return docs.addr(a[0], a[1]) if a[0] else a[1]


def fmt_list(lst):
    return [fmt_addr(a) for a in lst]


def plain(a):
    return f"{a[0]} <{a[1]}>" if a[0] else a[1]


def names(lst):
    return "; ".join(f"{a[0]} <{a[1]}>" if a[0] else a[1] for a in lst)


# ---------------------------------------------------------------- attachments from the other modules
def att(mod, fn, *args):
    """Attachment(s) produced by another kv02 module: always a list of (filename, bytes, mime)."""
    try:
        f = getattr(importlib.import_module(f"kv02.{mod}"), fn)
    except (ImportError, AttributeError) as e:
        if os.environ.get("KV02_MAIL_DEV"):
            name = f"{fn}_{'_'.join(map(str, args))}.pdf"
            return [(name, b"%PDF-1.4\n% placeholder\n", "application/pdf")]
        raise RuntimeError(f"outlook needs kv02.{mod}.{fn}: {e}")
    res = f(*args)
    if res is None:
        return []
    if isinstance(res, tuple) and len(res) in (2, 3) and isinstance(res[0], str):
        res = [res]
    outl = []
    for a in res:
        mt = a[2] if len(a) > 2 else (mimetypes.guess_type(a[0])[0] or "application/octet-stream")
        if a[0].lower().endswith(".xml"):
            mt = "application/xml"
        outl.append((a[0], a[1], mt))
    return outl


def own(name, data):
    mt = mimetypes.guess_type(name)[0] or "application/octet-stream"
    if name.endswith(".xlsx"):
        mt = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return (name, data, mt)


# ---------------------------------------------------------------- messages
class Msg:
    def __init__(self, frm, to, subject, date, body, cc=(), bcc=(), atts=(), irt=None, refs=(), lang="de",
                 style=None, headers=None, reply_to=None, msgid=None):
        self.frm, self.to, self.cc, self.bcc = frm, list(to), list(cc), list(bcc)
        self.subject, self.date, self.body, self.atts = subject, date, body, list(atts)
        self.irt, self.refs, self.lang = irt, list(refs), lang
        self.headers, self.reply_to = headers or {}, reply_to
        dom = frm[1].split("@")[-1]
        self.style = style or ("outlook" if dom == DOMAIN or hnum("style", dom, mod=4) else "classic")
        self.msgid = msgid or make_msgid(frm[1], subject, date)
        self.text = body  # full text incl. quoted history

    def quote_block(self, lang="de"):
        """The previous message as Outlook (or a classic client) quotes it under a reply."""
        if lang == "en":
            hdr = [f"From: {plain(self.frm)}",
                   f"Sent: {WD_EN[self.date.weekday()]}, {MON_EN[self.date.month - 1]} {self.date.day}, "
                   f"{self.date.year} {self.date.strftime('%I:%M %p').lstrip('0')}",
                   f"To: {names(self.to)}"]
            if self.cc:
                hdr.append(f"Cc: {names(self.cc)}")
            hdr.append(f"Subject: {self.subject}")
        else:
            hdr = [f"Von: {plain(self.frm)}",
                   f"Gesendet: {WD[self.date.weekday()]}, {self.date.day}. {MON[self.date.month - 1]} {self.date.year} "
                   f"{self.date.strftime('%H:%M')}",
                   f"An: {names(self.to)}"]
            if self.cc:
                hdr.append(f"Cc: {names(self.cc)}")
            hdr.append(f"Betreff: {self.subject}")
        return "\n".join(hdr) + "\n\n" + self.text

    def classic_quote(self, lang="de"):
        if lang == "en":
            head = f"On {self.date.strftime('%d.%m.%Y %H:%M')}, {self.frm[0] or self.frm[1]} wrote:"
        else:
            head = f"Am {self.date.strftime('%d.%m.%Y')} um {self.date.strftime('%H:%M')} schrieb {self.frm[0] or self.frm[1]}:"
        return head + "\n" + "\n".join(("> " + l) if l else ">" for l in self.text.split("\n"))

    def bytes(self, with_bcc=False):
        hdrs = dict(self.headers)
        if self.frm[1].endswith("@" + DOMAIN):
            hdrs.setdefault("Content-Language", "en-US" if self.lang == "en" else "de-DE")
            hdrs.setdefault("Thread-Topic", re.sub(r"^((AW|WG|RE|FW|Fwd|Antwort):\s*)+", "", self.subject))
            hdrs.setdefault("Thread-Index", thread_index(self))
            hdrs.setdefault("X-MS-Has-Attach", "yes" if self.atts else "")
            hdrs.setdefault("X-MS-Exchange-Organization-AuthAs", "Internal")
        return docs.eml_bytes(frm=fmt_addr(self.frm), to=fmt_list(self.to), cc=fmt_list(self.cc) or None,
                              bcc=(fmt_list(self.bcc) if with_bcc and self.bcc else None), subject=self.subject,
                              date=self.date, body=self.text, msgid=self.msgid, in_reply_to=self.irt,
                              references=self.refs or None, attachments=self.atts, headers=hdrs,
                              reply_to=fmt_addr(self.reply_to) if self.reply_to else None)


def thread_index(m):
    raw = bytes.fromhex(docs.h("ti", re.sub(r"^((AW|WG|RE|FW):\s*)+", "", m.subject), n=44))
    return base64.b64encode(raw).decode()


def make_msgid(addr, subject, date):
    dom = addr.split("@")[-1]
    key = (addr, subject, date.isoformat())
    if dom == DOMAIN or hnum("exo", dom, mod=3) == 0:
        srv = f"{['AM9PR', 'FR3P281', 'BE1P281', 'DB9PR', 'FRYP281'][hnum('srv', addr, mod=5)]}{hnum('n', addr, mod=90) + 10:02d}MB{hnum('m', key, mod=9000) + 1000}"
        return f"<{srv}{docs.h(key, n=12).upper()}{docs.h(key, 'b', n=12).upper()}@{srv}.eurprd0{hnum('e', addr, mod=9) + 1}.prod.outlook.com>"
    return f"<{docs.h(key, n=20)}.{hnum('t', key, mod=10 ** 9)}@{('mail.' if hnum('mx', dom, mod=2) else 'mx.') + dom}>"


def strip_prefix(s):
    return re.sub(r"^((AW|WG|RE|FW|Fwd|Antwort|Re|Fw):\s*)+", "", s)


def send(frm, to, subject, date, body, cc=(), bcc=(), atts=(), lang="de", **kw):
    return Msg(frm, to, subject, date, body, cc=cc, bcc=bcc, atts=atts, lang=lang, **kw)


def reply(prev, frm, date, body, to=None, cc=None, atts=(), lang=None, all_=True, prefix=None):
    lang = lang or prev.lang
    if to is None:
        to = [prev.frm]
        if all_:
            to += [a for a in prev.to if a[1] != frm[1]]
    if cc is None:
        cc = [a for a in prev.cc if a[1] != frm[1] and a not in to] if all_ else []
    pre = prefix or ("RE: " if lang == "en" else "AW: ")
    subj = prev.subject if re.match(r"^(AW|RE|Re):", prev.subject) else pre + prev.subject
    m = Msg(frm, to, subj, date, body, cc=cc, atts=atts, irt=prev.msgid, refs=(prev.refs + [prev.msgid])[-8:], lang=lang)
    if m.style == "classic" and not frm[1].endswith("@" + DOMAIN):
        m.text = body + "\n\n" + prev.classic_quote(lang)
    else:
        m.text = body + "\n\n" + ("-----Original Message-----\n" if lang == "en" else "-----Ursprüngliche Nachricht-----\n") + prev.quote_block(lang)
    return m


def forward(prev, frm, to, date, body, cc=(), lang=None, atts=None):
    lang = lang or prev.lang
    subj = ("FW: " if lang == "en" else "WG: ") + strip_prefix(prev.subject)
    m = Msg(frm, to, subj, date, body, cc=cc, atts=prev.atts if atts is None else atts,
            refs=(prev.refs + [prev.msgid])[-8:], lang=lang)
    m.text = body + "\n\n" + ("-----Original Message-----\n" if lang == "en" else "-----Ursprüngliche Nachricht-----\n") + prev.quote_block(lang)
    return m


# ---------------------------------------------------------------- delivery into the mailboxes
class Store:
    def __init__(self):
        self.files = {}  # path -> bytes
        self.rows = []

    def post(self, m, tipo, ref="", hecho="", conf=False, inbox_folder=None, extra_boxes=(), sent_folder=None,
             thread="", n=1, note=""):
        """Put message m into every exported mailbox it touches. inbox_folder: folder name or {mailbox: folder}."""
        targets = []  # (mailbox, folder, with_bcc)
        if m.frm[1] in MAILBOXES:
            targets.append((m.frm[1], sent_folder or "Gesendete Elemente", True))
        rcpts = []
        for a in m.to + m.cc + list(extra_boxes):
            addr = a[1] if isinstance(a, tuple) else a
            rcpts += DLISTS.get(addr, [addr])
        for addr in rcpts:
            if addr in MAILBOXES and addr != m.frm[1] and addr not in [t[0] for t in targets]:
                f = inbox_folder.get(addr, "Posteingang") if isinstance(inbox_folder, dict) else (inbox_folder or "Posteingang")
                targets.append((addr, f, False))
        if not targets:
            return []
        paths = []
        for box, folder, wb in targets:
            data = m.bytes(with_bcc=wb)
            base = f"{m.date.strftime('%Y-%m-%d %H%M')} - {docs.fname(m.subject, 70) or 'Kein Betreff'}"
            d = out("outlook", box, *folder.split("/"))
            p, k = os.path.join(d, base + ".eml"), 1
            while p in self.files and self.files[p] != data:
                k += 1
                p = os.path.join(d, f"{base} ({k}).eml")
            self.files[p] = data
            paths.append(p)
            self.rows.append(dict(thread=thread or tipo, n=n, fecha=m.date.strftime("%Y-%m-%d %H:%M"),
                                  de=m.frm[1], para="; ".join(a[1] for a in m.to), cc="; ".join(a[1] for a in m.cc),
                                  asunto=m.subject, adjuntos="|".join(a[0] for a in m.atts), buzones=box,
                                  carpeta=folder, message_id=m.msgid, tipo=tipo, ref=ref, hecho=hecho,
                                  confidencial=conf, nota=note, ruta=rel(p)))
        return paths

    def thread(self, msgs, tipo, ref="", hecho="", conf=False, thread="", **kw):
        for i, m in enumerate(msgs, 1):
            self.post(m, tipo, ref=ref, hecho=hecho, conf=conf, thread=thread or f"{tipo}-{ref}", n=i, **kw)

    def write(self):
        for p, data in sorted(self.files.items()):
            docs.write_bytes(p, data)
        for r in self.rows:
            register("correos", **r)
        return len(self.files)


def at(d_, hh, mi=0):
    if isinstance(d_, str):
        d_ = dt.date.fromisoformat(d_)
    return dt.datetime(d_.year, d_.month, d_.day, hh, mi, tzinfo=TZ)


def later(m, minutes):
    return m.date + dt.timedelta(minutes=minutes)


def run():
    from . import base, mail_keys, mail_bulk, mail_noise
    S = Store()
    mail_keys.build(S, sample=base.SAMPLE)
    mail_bulk.build(S, sample=base.SAMPLE)
    mail_noise.build(S, sample=base.SAMPLE)
    n = S.write()
    per = {}
    for p in S.files:
        parts = os.path.relpath(p, out("outlook")).split(os.sep)
        per[parts[0].split("@")[0]] = per.get(parts[0].split("@")[0], 0) + 1
    per["total"] = n
    return per
