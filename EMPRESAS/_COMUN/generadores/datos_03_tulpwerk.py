"""Tulpwerk (03): build every document in DATOS from the ground truth.

Run from the EMPRESAS folder, after the truth tables:
    python3 _COMUN/generadores/verdad_03_tulpwerk.py
    python3 _COMUN/generadores/datos_03_tulpwerk.py            # add --clean to empty DATOS first
    python3 _COMUN/generadores/datos_03_tulpwerk.py --out DIR  # write somewhere else (used for the samples)

Order: HubSpot, Stripe (exports and PDFs), Exact Online, DocuSign, Google Drive, Slack, Zoom, Gmail (Gmail attaches
files written by the earlier steps). Writes the document indexes into _CONTROL/verdad. Deterministic: two runs give
the same bytes."""
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def write_indexes(base, rel_to):
    from comun import write_csv
    from d03 import docusign, drive, gmail, slack, zoom, stripe_pdf

    def rel(p):
        return os.path.relpath(p, rel_to)
    V = base.V
    rows = [dict(r, path=rel(r["path"])) for r in docusign.DOCS]
    write_csv(V, "contratos_documentos.csv", rows)
    write_csv(V, "drive_documentos.csv", [dict(r, path=rel(r["path"])) for r in drive.INDEX])
    write_csv(V, "correos.csv", gmail.INDEX)
    write_csv(V, "slack_mensajes.csv", slack.INDEX)
    write_csv(V, "llamadas.csv", [dict(r, transcript=rel(r["transcript"]), notes=rel(r["notes"])) for r in zoom.INDEX])
    st = []
    for inv in stripe_pdf.period_invoices():
        lang = "nl" if base.CUST[inv["customer"]]["language"] == "nl" else "en"
        st.append(dict(number=inv["number"], customer=inv["customer"], kind="invoice",
                       path=os.path.join("DATOS", "Cobros - Stripe", "Invoices",
                                         f"{'Factuur' if lang == 'nl' else 'Invoice'}-{inv['number']}.pdf")))
    for cn in base.CNOTES:
        lang = "nl" if base.CUST[cn["customer"]]["language"] == "nl" else "en"
        st.append(dict(number=cn["number"], customer=cn["customer"], kind="credit note",
                       path=os.path.join("DATOS", "Cobros - Stripe", "Invoices",
                                         f"{'Creditnota' if lang == 'nl' else 'CreditNote'}-{cn['number']}.pdf")))
    write_csv(V, "stripe_documentos.csv", st)


def main(clean=False, out_dir=None, indexes=True):
    t = time.time()
    from d03 import base
    if out_dir:
        base.set_out(out_dir)
    if clean and os.path.isdir(base.OUT):
        shutil.rmtree(base.OUT)
    if not out_dir:
        os.makedirs(os.path.join(base.CTRL, "resultados"), exist_ok=True)   # empty, for the measurement
    from d03 import hubspot, stripe_csv, stripe_pdf, exact, docusign, drive, slack, zoom, gmail
    steps = [
        ("HubSpot", hubspot.run),
        ("Stripe: exports", stripe_csv.run),
        ("Stripe: invoice PDFs", stripe_pdf.run),
        ("Exact Online", exact.run),
        ("DocuSign", docusign.run),
        ("Google Drive", drive.run),
        ("Slack", slack.run),
        ("Zoom", zoom.run),
        ("Gmail (4 mailboxes)", gmail.run),
    ]
    for label, fn in steps:
        t0 = time.time()
        res = fn()
        print(f"{label}: {res if isinstance(res, int) else len(res)}  ({time.time() - t0:.1f} s)", flush=True)
    if indexes:
        write_indexes(base, base.CO if not out_dir else os.path.dirname(base.OUT))
        from d03 import control
        print("Trampas y preguntas:", control.run())
    print(f"total {time.time() - t:.1f} s")


if __name__ == "__main__":
    args = sys.argv[1:]
    od = args[args.index("--out") + 1] if "--out" in args else None
    main(clean="--clean" in args, out_dir=od, indexes=od is None)
