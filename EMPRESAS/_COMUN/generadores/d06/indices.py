"""The *_documentos.csv tables in _CONTROL/verdad: which file in DATOS holds which record."""
import os

from comun import write_csv
from .base import V, DATOS, NFE, NFSE, NFSE_REC


def r(p):
    return os.path.relpath(p, DATOS) if p else ""


def write(res):
    rows = []
    for d in res["nfse"]:
        rows.append({"tipo": d["tipo"], "numero": d["numero"], "chave": d["chave"], "bm": d["bm"], "xml": r(d["xml"]), "pdf": r(d["pdf"])})
    write_csv(V, "nfse_documentos.csv", rows)
    write_csv(V, "nfe_documentos.csv", [{"chave": d["chave"], "numero": d["numero"], "fornecedor": d["fornecedor"], "xml": r(d["xml"]),
                                          "pdf": r(d["pdf"]), "evento_cancelamento": r(d["evento"]), "pdf_escaneado": d["escaneado"]}
                                         for d in res["nfe"]])
    write_csv(V, "medicoes_documentos.csv", [{"bm": d.get("bm", ""), "nfse_recebida": d.get("nfse_recebida", ""), "path": r(d["path"])}
                                              for d in res["medicoes"]])
    drive = [{"tipo": d["tipo"], "ref": d.get("ref", d.get("obra", "")), "path": r(d["path"])} for d in res["contratos"] + res["obras"]]
    write_csv(V, "drive_documentos.csv", drive)
    wa = []
    for d in res["whatsapp"]:
        for p in d["arquivos"]:
            wa.append({"grupo": d["grupo"], "telefone_exportador": d["telefone"], "path": r(p)})
    write_csv(V, "whatsapp_documentos.csv", wa)
    write_csv(V, "diario_documentos.csv", [{"obra": d["obra"], "path": r(d["path"]), "dias": "|".join(d["dias"])} for d in res["diario"]])
    write_csv(V, "banco_documentos.csv", [{"mes": d["mes"], "path": r(d["path"])} for d in res["banco"]])
    boxes, index = res["gmail"]
    write_csv(V, "correos.csv", index)
