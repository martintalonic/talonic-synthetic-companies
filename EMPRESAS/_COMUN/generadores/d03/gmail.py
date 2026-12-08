"""Gmail: four mailboxes exported with Google Takeout (.mbox) plus one .eml per message.

Mailboxes: finance@tulpwerk.nl (shared AR mailbox: Ruben Janssen, Sophie Brouwer), lotte.mulder@ (VP Sales),
eva.meijer@ (Head of CS), milan.vandijk@ (legal). Platform notifications (Stripe, DocuSign, HubSpot) are not in
the mail on purpose: no address of a real company's domain is used; those systems speak through Slack bots."""
import datetime as dt
import email.utils
from collections import defaultdict

from .base import D, PEOPLE, R, out, pname, pmail, TZ, UTC

FOLDER = "Correo - Gmail"
BOXES = {"finance@tulpwerk.nl": "finance@tulpwerk.nl", "lotte.mulder@tulpwerk.nl": "lotte.mulder@tulpwerk.nl",
         "eva.meijer@tulpwerk.nl": "eva.meijer@tulpwerk.nl", "milan.vandijk@tulpwerk.nl": "milan.vandijk@tulpwerk.nl"}
THREADS = []
INDEX = []
FIN = ("Finance Tulpwerk", "finance@tulpwerk.nl")


def P_(pid):
    """(name, email) of a Tulpwerk person."""
    return (pname(pid), pmail(pid))


def fmt_addr(a):
    return D.addr(a[0], a[1]) if a[0] else a[1]


def lt(d, h, m, s=0):
    return dt.datetime(d.year, d.month, d.day, h, m, s, tzinfo=TZ)


MAAND_K = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
DAG_K = ["ma", "di", "wo", "do", "vr", "za", "zo"]


def quote_header(m, lang):
    t = m["date"]
    n = m["from"][0] or m["from"][1]
    if lang == "nl":
        return f"Op {DAG_K[t.weekday()]} {t.day} {MAAND_K[t.month - 1]} {t.year} om {t:%H:%M} schreef {n} <{m['from'][1]}>:"
    return f"On {t:%a}, {t:%b} {t.day}, {t.year} at {t:%H:%M} {n} <{m['from'][1]}> wrote:"


class Thread:
    def __init__(self, subject, lang="nl", kind="", ref="", fact=""):
        self.subject, self.lang, self.kind, self.ref, self.fact = subject, lang, kind, ref, fact
        self.msgs = []
        THREADS.append(self)

    def add(self, frm, to, when, body, cc=(), attach=(), subject=None, quote=True, kind=None, fact=None, fwd=False,
            labels=None):
        prev = self.msgs[-1] if self.msgs else None
        subj = subject or (self.subject if not prev else
                           (("Fwd: " if fwd else ("Re: " if self.lang != "de" else "AW: ")) + self.subject)
                           if not self.subject.lower().startswith(("re:", "fwd:")) else self.subject)
        if prev and quote:
            q = "\n".join("> " + x if x else ">" for x in prev["full"].split("\n"))
            if fwd:
                hdr = ("---------- Doorgestuurd bericht ---------\n" if self.lang == "nl" else
                       "---------- Forwarded message ---------\n")
                hdr += (f"Van: {prev['from'][0]} <{prev['from'][1]}>\nDate: {prev['date']:%a, %d %b %Y om %H:%M}\n"
                        f"Subject: {prev['subject']}\nTo: {', '.join(x[1] for x in prev['to'])}\n\n")
                full = body + "\n\n" + hdr + prev["full"]
            else:
                full = body + "\n\n" + quote_header(prev, self.lang) + "\n" + q
        else:
            full = body
        m = dict(frm=frm, **{"from": frm}, to=list(to), cc=list(cc), date=when, subject=subj, body=body, full=full,
                 attach=list(attach), kind=kind or self.kind, fact=fact or self.fact, labels=labels)
        self.msgs.append(m)
        return m


def domain_of(addr):
    return addr.split("@")[-1]


def build_all():
    """Turn the threads into .eml bytes, assign them to mailboxes and write Takeout mbox + eml files."""
    boxes = {b: D.Mailbox(out(FOLDER, b, "eml")) for b in BOXES}
    mbox_items = defaultdict(list)
    n = 0
    for th_i, th in enumerate(THREADS):
        refs = []
        for k, m in enumerate(th.msgs):
            dom = domain_of(m["from"][1])
            mid = D.msg_id((th_i, k, m["subject"], m["date"].isoformat()), dom if "." in dom else "tulpwerk.nl")
            data = D.eml_bytes(frm=fmt_addr(m["from"]), to=[fmt_addr(a) for a in m["to"]],
                               cc=[fmt_addr(a) for a in m["cc"]] or None, subject=m["subject"], date=m["date"],
                               body=m["full"], msgid=mid, in_reply_to=refs[-1] if refs else None,
                               references=list(refs) if refs else None, attachments=m["attach"],
                               headers={"X-Mailer": "Microsoft Outlook 16.0" if dom not in ("tulpwerk.nl", "gmail.com")
                                        and R("xm", dom).random() < 0.5 else "Gmail"} if dom != "tulpwerk.nl" else None)
            refs.append(mid)
            addrs = {m["from"][1].lower()} | {a[1].lower() for a in m["to"]} | {a[1].lower() for a in m["cc"]}
            holders = [b for b in BOXES if b in addrs]
            for b in holders:
                boxes[b].add(m["date"], m["subject"], data)
                sent = m["from"][1].lower() == b
                lab = m["labels"] or ("Verzonden berichten" if sent else "Inbox")
                mbox_items[b].append((m["date"], data, lab))
            INDEX.append(dict(id=mid.strip("<>"), thread=th_i + 1, position=k + 1, date=m["date"].isoformat(),
                              sender=m["from"][1], to="|".join(a[1] for a in m["to"]),
                              cc="|".join(a[1] for a in m["cc"]), subject=m["subject"],
                              attachments="|".join(a[0] for a in m["attach"]), mailboxes="|".join(holders),
                              kind=m["kind"], ref=th.ref, fact=m["fact"] or ""))
            n += 1
    paths = []
    import mailbox
    for b, mb in boxes.items():
        mb.write()
        mbox_path = out(FOLDER, b, "Takeout", "E-mail", "Alle e-mail inclusief spam en prullenbak.mbox")
        D.ensure_dir(mbox_path)
        import os
        if os.path.exists(mbox_path):
            os.remove(mbox_path)
        box = mailbox.mbox(mbox_path, create=True)
        for when, data, lab in sorted(mbox_items[b], key=lambda x: (x[0], x[1])):
            msg = mailbox.mboxMessage(data.replace(b"\r\n", b"\n"))
            msg["X-Gmail-Labels"] = lab
            msg["X-GM-THRID"] = str(int(D.h("thr", msg["Message-ID"], n=12), 16))
            msg.set_from("MAILER-DAEMON", when.astimezone(dt.timezone.utc).timetuple())
            box.add(msg)
        box.flush()
        box.close()
        paths.append(mbox_path)
    return n


def run():
    THREADS.clear()
    INDEX.clear()
    from . import gmail_fin, gmail_sales, gmail_cs, gmail_legal, gmail_noise
    gmail_fin.build()
    gmail_sales.build()
    gmail_cs.build()
    gmail_legal.build()
    gmail_noise.build()
    return build_all()
