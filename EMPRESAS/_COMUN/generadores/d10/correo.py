"""Garbí (10): Gmail engine. A thread is a list of messages; the engine adds subject prefixes, the quoted history in each
sender's client style (Gmail in Spanish or Catalan, Outlook), signatures, a text and an HTML part, attachments and the
Message-ID / In-Reply-To / References chain. Each message lands in every exported mailbox that sent or received it.
Output: one Google Takeout .mbox per exported mailbox, with X-GM-THRID and X-Gmail-Labels."""
import datetime as dt
import html as H
import os
import re
from zoneinfo import ZoneInfo

from .base import D, DOMAIN, PEOPLE, R

TZ = ZoneInfo("Europe/Madrid")
EXPORT = [f"pedidos@{DOMAIN}", f"administracion@{DOMAIN}", f"compras@{DOMAIN}", f"atencioncliente@{DOMAIN}"]
MBOX_NAME = "Todo el correo, incluido Spam y Papelera.mbox"
DIA_AB = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MES_AB = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sept", "oct", "nov", "dic"]
DIA_CA = ["dl.", "dt.", "dc.", "dj.", "dv.", "ds.", "dg."]
MES_CA = ["de gen.", "de febr.", "de març", "d’abr.", "de maig", "de juny", "de jul.", "d’ag.", "de set.", "d’oct.", "de nov.", "de des."]
DIA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def at(d, hm, *salt):
    if isinstance(d, str):
        d = dt.date.fromisoformat(d[:10])
    hh, mm = (int(x) for x in hm.split(":"))
    return dt.datetime(d.year, d.month, d.day, hh, mm, R("sec", d, hm, *salt).randrange(60), tzinfo=TZ)


class Party:
    def __init__(self, name, email, lang="es", sig=None, style="gmail"):
        self.name, self.email, self.lang, self.sig, self.style = name, email, lang, sig, style

    @property
    def addr(self):
        return D.addr(self.name, self.email)


def staff(pid, box=None, lang="es"):
    p = PEOPLE[pid]
    email = box or p["email"]
    sig = f"{p['name']}\n{p['title']}\nAlmacenes Garbí Distribución S.L.\nTel. +34 937 26 41 80 · www.almacenesgarbi.com"
    return Party(p["name"], email, lang, sig, "gmail")


def _quote_head(m):
    w, f = m["at"], m["frm"]
    if f.style == "outlook":
        if f.lang == "ca":
            return (f"De: {f.name} <{f.email}>\nEnviat el: {DIA_CA[w.weekday()]} {w.day} {MES_CA[w.month - 1]} {w.year} {w:%H:%M}\n"
                    f"Per a: {', '.join(p.email for p in m['to'])}\nAssumpte: {m['subject']}\n")
        return (f"De: {f.name} <{f.email}>\nEnviado el: {DIA[w.weekday()]}, {w.day} de {MES[w.month - 1]} de {w.year} {w:%H:%M}\n"
                f"Para: {', '.join(p.email for p in m['to'])}\nAsunto: {m['subject']}\n")
    if f.lang == "ca":
        return f"El {DIA_CA[w.weekday()]}, {w.day} {MES_CA[w.month - 1]} {w.year} a les {w:%H:%M}, {f.name} (<{f.email}>) va escriure:"
    return f"El {DIA_AB[w.weekday()]}, {w.day} {MES_AB[w.month - 1]} {w.year} a las {w:%H:%M}, {f.name} (<{f.email}>) escribió:"


class Thread:
    def __init__(self, key, tipo, ref="", hecho="", folder=None, nota=""):
        self.key, self.tipo, self.ref, self.hecho, self.folder, self.nota = key, tipo, ref, hecho, folder, nota
        self.msgs = []

    def add(self, when, frm, to, subject, body, cc=(), att=(), quote=True, sig=True, auto=False, html=None):
        to = list(to) if isinstance(to, (list, tuple)) else [to]
        self.msgs.append(dict(at=when, frm=frm, to=to, cc=list(cc), subject=subject, body=body, att=list(att), quote=quote,
                              sig=sig, auto=auto, html=html, idx=len(self.msgs)))
        return self

    def build(self):
        out = []
        prev_ids = []
        base_subject = self.msgs[0]["subject"]
        for i, m in enumerate(self.msgs):
            subj = m["subject"]
            if i and subj == base_subject:
                pre = "Re: " if m["frm"].lang == "es" or m["frm"].style == "gmail" else "RE: "
                subj = pre + base_subject
            m["subject"] = subj
            text = m["body"].rstrip()
            if m["sig"] and m["frm"].sig:
                text += "\n\n" + ("--\n" if m["frm"].style == "gmail" else "") + m["frm"].sig
            if i and m["quote"]:
                p = out[-1]
                q = "\n".join(("> " + l) if l else ">" for l in p["text"].split("\n"))
                if m["frm"].style == "outlook":
                    text += "\n\n" + "_" * 32 + "\n" + _quote_head(p) + "\n" + p["text"]
                else:
                    text += "\n\n" + _quote_head(p) + "\n\n" + q
            m["text"] = text
            dom = m["frm"].email.split("@")[1]
            m["mid"] = f"<{'CA' if m['frm'].style == 'gmail' else 'AM'}{D.h(self.key, i, m['at'].isoformat(), n=28).upper()}@{'mail.gmail.com' if m['frm'].style == 'gmail' else dom}>"
            m["irt"] = prev_ids[-1] if prev_ids else None
            m["refs"] = list(prev_ids)
            prev_ids.append(m["mid"])
            out.append(m)
        return out


def _html(text):
    parts = []
    for block in text.split("\n\n"):
        if block.startswith(">") or block.startswith("> "):
            parts.append(f"<blockquote class=\"gmail_quote\" style=\"margin:0 0 0 .8ex;border-left:1px #ccc solid;padding-left:1ex\">"
                         f"{H.escape(block).replace(chr(10), '<br>')}</blockquote>")
        else:
            parts.append(f"<div>{H.escape(block).replace(chr(10), '<br>')}</div>")
    return "<div dir=\"ltr\">" + "<br>".join(parts) + "</div>"


def _eml(m, key):
    headers = {"X-Mailer": "Microsoft Outlook 16.0"} if m["frm"].style == "outlook" else {}
    if m["auto"]:
        headers = {"Auto-Submitted": "auto-generated", "X-Auto-Response-Suppress": "All"}
    return D.eml_bytes(frm=m["frm"].addr, to=[p.addr for p in m["to"]], cc=[p.addr for p in m["cc"]] or None, subject=m["subject"],
                       date=m["at"], body=m["text"], msgid=m["mid"], in_reply_to=m["irt"], references=m["refs"] or None,
                       html=m["html"] or _html(m["text"]), headers=headers,
                       attachments=[(a[0], a[1]) for a in m["att"]])


def gm_id(*k):
    return str(int(D.h("gm", *k, n=15), 16))


class Export:
    def __init__(self):
        self.box = {mb: [] for mb in EXPORT}
        self.rows = []

    def add(self, th, spam=False):
        msgs = th.build()
        for m in msgs:
            data = _eml(m, th.key)
            rcpt = [p.email.lower() for p in m["to"] + m["cc"]]
            holders = []
            for mb in EXPORT:
                sent = m["frm"].email.lower() == mb
                got = mb in rcpt
                if not (sent or got):
                    continue
                holders.append(mb)
                if spam:
                    labels = ["Spam"]
                else:
                    labels = ["Enviados"] if sent else [th.folder or "Recibidos"]
                    if not sent:
                        labels.append("Abierto")
                self.box[mb].append((m["at"], th, m, labels, data))
            self.rows.append(dict(thread=th.key, n=m["idx"] + 1, fecha=m["at"].strftime("%Y-%m-%d %H:%M"), de=m["frm"].email,
                                  para="; ".join(p.email for p in m["to"]), cc="; ".join(p.email for p in m["cc"]),
                                  asunto=m["subject"], adjuntos="; ".join(a[0] for a in m["att"]), buzones="; ".join(holders),
                                  message_id=m["mid"], tipo=th.tipo, ref=th.ref, hecho=th.hecho,
                                  nota=th.nota if m["idx"] == 0 else ""))
        return msgs

    def write(self, root):
        n = 0
        for mb, items in self.box.items():
            if not items:
                continue
            items.sort(key=lambda x: (x[0], x[1].key, x[2]["idx"]))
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
                n += 1
            D.write_bytes(os.path.join(root, mb, "Takeout", "Correo", MBOX_NAME), b"".join(chunks))
        return n
