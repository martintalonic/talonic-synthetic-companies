"""Calderbrook (08): email engine for the Outlook shared mailboxes.

A thread is a list of messages. The engine does what a mail client does: RE:/FW: prefixes, the quoted history in the
writer's client style (Outlook, Gmail, iPhone), signatures, text/plain + text/html parts, attachments, Message-ID,
In-Reply-To and References. Each message lands in every exported shared mailbox that sent or received it."""
import base64
import datetime as dt
import html as H
import os
import re

from .base import D, DOM, OUTLOOK, R

MAILBOXES = [f"lettings@{DOM}", f"propertymanagement@{DOM}", f"accounts@{DOM}", f"sales@{DOM}"]
BOXNAME = {f"lettings@{DOM}": "lettings", f"propertymanagement@{DOM}": "propertymanagement", f"accounts@{DOM}": "accounts",
           f"sales@{DOM}": "sales"}


class Party:
    def __init__(self, name, email, style="outlook", sig=None):
        self.name, self.email, self.style, self.sig = name, email, style, sig

    @property
    def addr(self):
        return D.addr(self.name, self.email)


def _long(w):
    return f"{w:%A}, {w.day} {w:%B %Y} {w:%H:%M}"


def _short_gmail(w):
    return f"On {w:%a}, {w.day} {w:%b %Y} at {w:%H:%M}"


def quote_block(prev, writer):
    w, f = prev["at"], prev["frm"]
    if writer.style == "outlook":
        head = [f"From: {f.addr}", f"Sent: {_long(w)}", f"To: {'; '.join(p.addr for p in prev['to'])}"]
        if prev["cc"]:
            head.append(f"Cc: {'; '.join(p.addr for p in prev['cc'])}")
        head.append(f"Subject: {prev['subject']}")
        text = "\n\n" + "_" * 32 + "\n" + "\n".join(head) + "\n\n" + prev["text"]
        hh = "".join(f"<b>{H.escape(x.split(':', 1)[0])}:</b>{H.escape(x.split(':', 1)[1])}<br>" for x in head)
        html = (f'<div id="appendonsend"></div><hr style="display:inline-block;width:98%"><div id="divRplyFwdMsg" dir="ltr">'
                f'<font face="Calibri, sans-serif" style="font-size:11pt">{hh}</font><div>&nbsp;</div></div>{prev["html"]}')
        return text, html
    if writer.style == "iphone":
        attr = f"On {w.day} {w:%b %Y}, at {w:%H:%M}, {f.name} <{f.email}> wrote:"
    else:
        attr = f"{_short_gmail(w)} {f.name} <{f.email}> wrote:"
    gt = "\n".join((">" + x) if x.startswith(">") else ("> " + x if x else ">") for x in prev["text"].split("\n"))
    text = "\n\n" + attr + "\n\n" + gt
    html = (f'<br><div class="gmail_quote"><div dir="ltr" class="gmail_attr">{H.escape(attr)}<br></div>'
            f'<blockquote class="gmail_quote" style="margin:0 0 0 .8ex;border-left:1px #ccc solid;padding-left:1ex">{prev["html"]}</blockquote></div>')
    return text, html


def message_id(f, key):
    tok = D.h("mid08", key, n=40)
    if f.email.endswith("@" + DOM) or f.style == "outlook":
        return f"<{tok[:4].upper()}PR{tok[4:8].upper()}MB{tok[8:12].upper()}{tok[12:30].upper()}@{'GBR' + tok[30:32].upper()}P265.PROD.OUTLOOK.COM>"
    if f.style in ("gmail", "iphone") and f.email.endswith("gmail.com"):
        b = base64.b64encode(bytes.fromhex(tok)).decode().replace("/", "_").replace("+", "-").rstrip("=")
        return f"<CA{b[:2]}+{b[2:]}@mail.gmail.com>"
    return f"<{tok}@{f.email.split('@')[1]}>"


def _para(text):
    return "<br>".join(H.escape(x) for x in text.split("\n"))


class Thread:
    def __init__(self, key, subject, tipo, ref="", fact="", confidential=False):
        self.key, self.subject, self.tipo, self.ref, self.fact, self.confidential = key, subject, tipo, ref, fact, confidential
        self.msgs = []

    def add(self, frm, to, at_, body, cc=(), att=(), kind="reply", subject=None, sig=True, quote=True):
        self.msgs.append(dict(frm=frm, to=list(to), cc=list(cc), at=at_, body=body.strip("\n"), att=list(att),
                              kind="new" if not self.msgs else kind, subject=subject, sig=sig, quote=quote))
        return self

    def build(self):
        out = []
        for i, m in enumerate(self.msgs):
            f = m["frm"]
            prev = out[-1] if out else None
            if m["subject"]:
                subj = m["subject"]
            elif m["kind"] == "new":
                subj = self.subject
            else:
                base = re.sub(r"^((re|fw|fwd)\s*:\s*)+", "", prev["subject"], flags=re.I)
                subj = ("RE: " if f.style == "outlook" else "Re: ") if m["kind"] == "reply" else ("FW: " if f.style == "outlook" else "Fwd: ")
                subj += base
            own = m["body"]
            if m["sig"] and f.sig:
                own_t = own + "\n\n" + f.sig
                own_h = f'<div>{_para(own)}<br><br><span style="color:#1E4D3A">{_para(f.sig)}</span></div>'
            else:
                own_t, own_h = own, f"<div>{_para(own)}</div>"
            qt, qh = quote_block(prev, f) if (prev is not None and m["quote"]) else ("", "")
            text = own_t + qt
            frag = own_h + qh
            full = ('<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"></head><body>'
                    f'<div style="font-family:Aptos,Calibri,Helvetica,sans-serif;font-size:11pt">{frag}</div></body></html>')
            mid = message_id(f, (self.key, i))
            refs = (prev["refs"] + [prev["mid"]])[-10:] if prev is not None and m["kind"] != "new" else []
            out.append(dict(m, subject=subj, text=text, html=frag, html_full=full, mid=mid, refs=refs,
                            irt=prev["mid"] if prev is not None and m["kind"] != "new" else None, idx=i))
        return out


def _eml(m):
    hdr = {}
    if m["frm"].style == "outlook":
        hdr["Thread-Topic"] = re.sub(r"^((re|fw|fwd)\s*:\s*)+", "", m["subject"], flags=re.I)
        hdr["Content-Language"] = "en-GB"
        hdr["X-MS-Has-Attach"] = "yes" if m["att"] else ""
        if not m["att"]:
            del hdr["X-MS-Has-Attach"]
    atts = []
    for a in m["att"]:
        mt = "application/pdf" if a[0].lower().endswith(".pdf") else ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                                                                     if a[0].lower().endswith(".xlsx") else "image/jpeg" if a[0].lower().endswith(".jpg") else "application/octet-stream")
        atts.append((a[0], a[1], mt))
    return D.eml_bytes(frm=m["frm"].addr, to=[p.addr for p in m["to"]], cc=[p.addr for p in m["cc"]] or None, subject=m["subject"],
                       date=m["at"], body=m["text"], html=m["html_full"], msgid=m["mid"], in_reply_to=m["irt"],
                       references=m["refs"] or None, headers=hdr, attachments=atts)


class Export:
    def __init__(self):
        self.box = {mb: D.Mailbox("") for mb in MAILBOXES}
        self.rows = []

    def add(self, th):
        for m in th.build():
            data = _eml(m)
            addrs = {p.email.lower() for p in m["to"] + m["cc"]}
            boxes = [mb for mb in MAILBOXES if m["frm"].email.lower() == mb or mb in addrs]
            for mb in boxes:
                self.box[mb].add(m["at"], m["subject"], data)
            self.rows.append({"thread": th.key, "position": m["idx"] + 1, "date": m["at"].strftime("%Y-%m-%d %H:%M"),
                              "from": m["frm"].email, "to": "|".join(p.email for p in m["to"]), "cc": "|".join(p.email for p in m["cc"]),
                              "subject": m["subject"], "attachments": "|".join(a[0] for a in m["att"]),
                              "mailboxes": "|".join(BOXNAME[b] for b in boxes), "message_id": m["mid"], "type": th.tipo, "ref": th.ref,
                              "fact": th.fact, "confidential": "yes" if th.confidential else ""})

    def write(self, target, only_first=None):
        n = 0
        for mb in MAILBOXES:
            box = self.box[mb]
            if target.sample:
                items = box.items
                for date, base, data in sorted(items)[:only_first or len(items)]:
                    D.write_bytes(target.path(f"Outlook - {BOXNAME[mb]} - {base}.eml"), data)
                    n += 1
                continue
            box.folder = os.path.join(target.root, OUTLOOK, BOXNAME[mb] + "@" + DOM)
            n += box.write()
            for date, base, data in box.items:
                target.written.append(os.path.join(box.folder, base))
        return n
