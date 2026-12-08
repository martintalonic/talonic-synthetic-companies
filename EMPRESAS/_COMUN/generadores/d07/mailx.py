"""Mail helpers shared by the PEC and Outlook generators: plain messages, PEC envelopes and receipts, attachments
borrowed from the document modules, and the message log (verdad/correo_documentos.csv via REG)."""
import datetime as dt
import os
from email import policy
from email.message import EmailMessage
from email.utils import format_datetime, formataddr

from .base import D, R, TZ, REG, out, dd, cms_sign, PEC_ADDR, sample

CRLF = b"\r\n"


def addr(name, email):
    return formataddr((name, email)) if name else email


def when(d, h, mi, s=None, key=""):
    if isinstance(d, str):
        d = dd(d)
    s = R("sec", d, h, mi, key).randint(0, 59) if s is None else s
    return dt.datetime(d.year, d.month, d.day, h, mi, s, tzinfo=TZ)


def msgid(domain, *k):
    return f"<{D.h('mv-msg', *k, n=24)}@{domain}>"


def message(frm, to, subject, date, body, cc=None, attachments=(), msg_id=None, in_reply_to=None, references=None,
            headers=None, html=False, domain=None):
    """Plain email (Outlook/Exchange flavour). attachments: (filename, bytes[, mime])."""
    dom = domain or frm.split("@")[-1].strip(">")
    hdrs = {"X-Mailer": "Microsoft Outlook 16.0", "Thread-Topic": subject.replace("RE: ", "").replace("R: ", "").replace("I: ", "")}
    hdrs.update(headers or {})
    return D.eml_bytes(frm=frm, to=to, cc=cc, subject=subject, date=date, body=body, attachments=attachments,
                       msgid=msg_id or msgid(dom, frm, subject, date.isoformat()), in_reply_to=in_reply_to,
                       references=references, headers=hdrs)


def quote(prev_from, prev_date, prev_body, lang="it"):
    if lang == "it":
        head = f"Da: {prev_from}\nInviato: {D_IT_LONG(prev_date)}\n"
    elif lang == "de":
        head = f"Von: {prev_from}\nGesendet: {prev_date.strftime('%d.%m.%Y %H:%M')}\n"
    else:
        head = f"From: {prev_from}\nSent: {prev_date.strftime('%d %B %Y %H:%M')}\n"
    return "\n\n" + head + "\n" + "\n".join("> " + l if l else ">" for l in prev_body.split("\n"))


GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre",
        "dicembre"]


def D_IT_LONG(d):
    return f"{GIORNI[d.weekday()]} {d.day} {MESI[d.month - 1]} {d.year} {d.strftime('%H:%M')}"


# ------------------------------------------------------------------ PEC
def _gestore(pec):
    dom = pec.split("@")[1]
    return f"posta-certificata@{dom}", dom


def _opec_id(dom, d, *k):
    r = R("opec", dom, d.isoformat(), *k)
    return f"opec{r.randint(210000, 299999)}.{d.strftime('%Y%m%d%H%M%S')}.{r.randint(10000, 99999)}.{r.randint(10, 999)}.1.{r.randint(40, 69)}@{dom}"


def daticert(tipo, mittente, destinatari, oggetto, d, ident, msgid_orig, consegna=None, gestore="Gestore PEC fittizio S.p.A."):
    zona = d.strftime("%z")
    xml = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<postacert tipo="{tipo}" errore="nessuno">',
        "  <intestazione>",
        f"    <mittente>{mittente}</mittente>"]
    for dst in destinatari:
        xml.append(f'    <destinatari tipo="certificato">{dst}</destinatari>')
    xml += [f"    <risposte>{mittente}</risposte>",
            f"    <oggetto>{_x(oggetto)}</oggetto>",
            "  </intestazione>",
            "  <dati>",
            f"    <gestore-emittente>{gestore}</gestore-emittente>",
            f'    <data zona="{zona}">',
            f"      <giorno>{d.strftime('%d/%m/%Y')}</giorno>",
            f"      <ora>{d.strftime('%H:%M:%S')}</ora>",
            "    </data>",
            f"    <identificativo>{ident}</identificativo>",
            f"    <msgid>{_x(msgid_orig)}</msgid>"]
    if consegna:
        xml.append(f"    <consegna>{consegna}</consegna>")
    if tipo == "avvenuta-consegna":
        xml.append("    <ricevuta tipo=\"completa\" />")
    xml += ["  </dati>", "</postacert>", ""]
    return "\n".join(xml).encode("utf-8")


def _x(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _signed(part1, extra_headers, key):
    """Assemble multipart/signed with a detached CMS signature over part1 (bytes with CRLF)."""
    sig = cms_sign(part1, "pec_gestore", detached=True)
    b = f"----=_Signed_{D.h('sig', key, n=18)}"
    import base64
    sig64 = base64.encodebytes(sig).replace(b"\n", CRLF)
    hdr = "".join(f"{k}: {v}\r\n" for k, v in extra_headers)
    msg = (hdr + "MIME-Version: 1.0\r\n"
           f'Content-Type: multipart/signed; protocol="application/pkcs7-signature"; micalg=sha-256; boundary="{b}"\r\n\r\n'
           "This is an S/MIME signed message\r\n\r\n").encode() + \
        f"--{b}\r\n".encode() + part1 + CRLF + \
        (f"--{b}\r\n" 'Content-Type: application/pkcs7-signature; name="smime.p7s"\r\n'
         "Content-Transfer-Encoding: base64\r\n" 'Content-Disposition: attachment; filename="smime.p7s"\r\n\r\n').encode() + \
        sig64 + CRLF + f"--{b}--\r\n".encode()
    return msg


def _mixed(text, files, key):
    """part1: multipart/mixed with the provider's text, daticert.xml and optionally postacert.eml."""
    m = EmailMessage(policy=policy.SMTP)
    m.set_content(text, cte="quoted-printable")
    html = "<html><body><p>" + text.replace("&", "&amp;").replace("<", "&lt;").replace("\n", "<br/>\n") + "</p></body></html>"
    m.add_alternative(html, subtype="html", cte="quoted-printable")
    for fn, data, mt in files:
        if mt == "message/rfc822":
            from email import message_from_bytes
            inner = message_from_bytes(data, policy=policy.SMTP)
            m.add_attachment(inner, disposition="attachment", filename=fn)
        else:
            mt1, mt2 = mt.split("/")
            m.add_attachment(data, maintype=mt1, subtype=mt2, filename=fn)
    for i, part in enumerate(m.walk()):
        if part.is_multipart():
            part.set_boundary(f"----=_Part_{i}_{D.h('mix', key, i, n=16)}")
    raw = m.as_bytes()
    # drop the top-level MIME-Version line (it goes to the outer message)
    raw = raw.replace(b"MIME-Version: 1.0\r\n", b"", 1)
    return raw


def pec_envelope(original, orig_from, orig_to, subject, d, orig_msgid):
    """What the recipient's PEC mailbox stores: the transport envelope 'POSTA CERTIFICATA: ...'."""
    gestore, dom = _gestore(orig_from)
    ident = _opec_id(dom, d, subject)
    txt = (f"Messaggio di posta certificata\n\nIl giorno {d.strftime('%d/%m/%Y')} alle ore {d.strftime('%H:%M:%S')} "
           f"({d.strftime('%z')}) il messaggio\n\"{subject}\" è stato inviato da \"{orig_from}\"\nindirizzato a:\n"
           + "\n".join(orig_to) + "\nIl messaggio originale è incluso in allegato.\nIdentificativo messaggio: " + ident + "\n")
    dc = daticert("posta-certificata", orig_from, orig_to, subject, d, ident, orig_msgid)
    p1 = _mixed(txt, [("daticert.xml", dc, "application/xml"), ("postacert.eml", original, "message/rfc822")], ident)
    hdrs = [("Return-Path", f"<{gestore}>"), ("Date", format_datetime(d)),
            ("From", f'"Per conto di: {orig_from}" <{gestore}>'), ("Reply-To", orig_from), ("To", ", ".join(orig_to)),
            ("Subject", f"POSTA CERTIFICATA: {subject}"), ("Message-ID", f"<{ident}>"),
            ("X-Riferimento-Message-ID", orig_msgid), ("X-Trasporto", "posta-certificata")]
    return _signed(p1, hdrs, ident), ident


def pec_receipts(original, orig_from, orig_to, subject, d, orig_msgid):
    """The two receipts the sender gets: ACCETTAZIONE (from its own provider) and AVVENUTA CONSEGNA (from the recipient's)."""
    out_ = []
    g_own, dom_own = _gestore(orig_from)
    ident = _opec_id(dom_own, d, subject, "acc")
    txt = (f"Ricevuta di accettazione\n\nIl giorno {d.strftime('%d/%m/%Y')} alle ore {d.strftime('%H:%M:%S')} ({d.strftime('%z')}) "
           f"il messaggio\n\"{subject}\" proveniente da \"{orig_from}\"\ned indirizzato a:\n" +
           "\n".join(f"{x} (\"posta certificata\")" for x in orig_to) +
           "\nè stato accettato dal sistema ed inoltrato.\nIdentificativo messaggio: " + ident + "\n")
    dc = daticert("accettazione", orig_from, orig_to, subject, d, ident, orig_msgid)
    p1 = _mixed(txt, [("daticert.xml", dc, "application/xml")], ident)
    hdrs = [("Return-Path", f"<{g_own}>"), ("Date", format_datetime(d)), ("From", f'"Posta Certificata" <{g_own}>'),
            ("To", orig_from), ("Subject", f"ACCETTAZIONE: {subject}"), ("Message-ID", f"<{ident}>"),
            ("X-Riferimento-Message-ID", orig_msgid), ("X-Ricevuta", "accettazione")]
    out_.append(("ACCETTAZIONE: " + subject, d, _signed(p1, hdrs, ident)))
    for k, dst in enumerate(orig_to):
        g_dst, dom_dst = _gestore(dst)
        d2 = d + dt.timedelta(seconds=R("cons", subject, dst).randint(2, 40))
        ident2 = _opec_id(dom_dst, d2, subject, "cons", dst)
        txt = (f"Ricevuta di avvenuta consegna\n\nIl giorno {d2.strftime('%d/%m/%Y')} alle ore {d2.strftime('%H:%M:%S')} "
               f"({d2.strftime('%z')}) il messaggio\n\"{subject}\" proveniente da \"{orig_from}\"\ned indirizzato a \"{dst}\"\n"
               f"è stato consegnato nella casella di destinazione.\nIdentificativo messaggio: {ident2}\n")
        dc = daticert("avvenuta-consegna", orig_from, orig_to, subject, d2, ident2, orig_msgid, consegna=dst)
        p1 = _mixed(txt, [("daticert.xml", dc, "application/xml"), ("postacert.eml", original, "message/rfc822")], ident2)
        hdrs = [("Return-Path", f"<{g_dst}>"), ("Date", format_datetime(d2)), ("From", f'"Posta Certificata" <{g_dst}>'),
                ("To", orig_from), ("Subject", f"CONSEGNA: {subject}"), ("Message-ID", f"<{ident2}>"),
                ("X-Riferimento-Message-ID", orig_msgid), ("X-Ricevuta", "avvenuta-consegna")]
        out_.append(("CONSEGNA: " + subject, d2, _signed(p1, hdrs, ident2)))
    return out_


# ------------------------------------------------------------------ attachments from the other modules
def att(module, fn, *args, **kw):
    """Bytes of a document built by another module (imported lazily)."""
    import importlib
    mod = importlib.import_module(f"d07.{module}")
    return getattr(mod, fn)(*args, **kw)


# ------------------------------------------------------------------ mailbox writer with the log
class Box:
    """One mail folder: .eml files named '<aaaa-mm-gg hhmm> - <oggetto>.eml'."""

    def __init__(self, *path, system, owner):
        self.folder = out(*path)
        self.system, self.owner = system, owner
        self.mb = D.Mailbox(self.folder)
        self.meta = []

    def add(self, date, subject, data, **meta):
        self.mb.add(date, subject, data)
        self.meta.append((date, subject, meta))

    def write(self):
        n = self.mb.write()
        # rebuild the names exactly like D.Mailbox does, to log the file of each message
        used = set()
        items = sorted(zip(self.mb.items, [None] * len(self.mb.items)), key=lambda x: (x[0][0], x[0][1]))
        lookup = {}
        for (date, subject, meta) in self.meta:
            base = f"{date.strftime('%Y-%m-%d %H%M')} - {D.fname(subject, 70) or 'sin asunto'}"
            lookup.setdefault((date, base), []).append(meta)
        for (date, base, data), _ in items:
            k, name = 1, base + ".eml"
            while name.lower() in used:
                k += 1
                name = f"{base} ({k}).eml"
            used.add(name.lower())
            meta = lookup[(date, base)].pop(0)
            REG.add("correo", os.path.join(self.folder, name), sistema=self.system, casella=self.owner,
                    cartella=os.path.basename(self.folder), data=date.isoformat(), **meta)
        return n
