"""Build archivos.js for the dashboard: each company's folder tree, with file names and types.

What exists ("done") is counted from the real folders under EMPRESAS, and the script fails if a real file is
not covered by exactly one entry. What is still to be generated ("plan") comes from each company's ficha
(01, 02) or from the systems list on the dashboard (03-10, draft plan).

    python3 _build_archivos.py [EMPRESAS root]   -> writes archivos.js next to this script

Per-company trees: a file trees/NN.py (NN = 02..10) replaces the tree defined here for that company. It runs with
D, F, P, control, stub_control and re already defined, and must set TREE (the list of top nodes: DATOS and _CONTROL).
Optional: DRAFT = False once the company is generated; FICHA = {...} with the facts for the dashboard card.
Each parallel session edits only its own trees/NN.py, so branches merge without conflicts.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "EMPRESAS")


# ---------------------------------------------------------------- tree helpers
def D(name, *children, x=None, rx=None, s=None):
    """Folder. x / rx: a pattern folder standing for several real ones (rx matches their names)."""
    return {"k": "d", "d": name, "c": list(children), "rx": rx, "s": s, "x": x}


def F(name, t, rx=None, n=None, s=None):
    """File entry. name: a real name or a pattern with ‹…›; a list of names for a set of small files.
    rx: regex for the real files it stands for (done entries); n: count for planned entries ('≈90' allowed)."""
    return {"k": "f", "f": name, "t": t if isinstance(t, list) else [t], "rx": rx, "n": n, "s": s}


def P(node):
    """Mark a subtree as planned."""
    node["s"] = "p"
    return node


# ---------------------------------------------------------------- 01 Brote Sur
MES = r"(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre|ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)"

BS = [
    D("DATOS",
      D("Facturacion - ARCA",
        D("Emitidas",
          F("30715842366_‹tipo›_‹pto vta›_‹número›.pdf", "pdf", r"^30715842366_\d{3}_\d{5}_\d{8}\.pdf$"),
          F("Mis Comprobantes Emitidos - CUIT 30715842366 - ‹año›.xlsx", "xlsx", r"^Mis Comprobantes Emitidos")),
        D("Recibidas",
          F("‹CUIT freelancer›_011_‹pto vta›_‹número›.pdf", "pdf", r"^\d{11}_\d{3}_\d{5}_\d{8}\.pdf$"),
          F("Factura A 0001-‹número› - Faro Films.pdf", "pdf", r"^Factura A 0001-"),
          F("MRP-FA-0002-‹número›.pdf", "pdf", r"^MRP-FA-"),
          F("Factura ‹número› Brote Sur.pdf", "pdf", r"^Factura \d+ Brote Sur\.pdf$"),
          F("Libreria Thames FA ‹número›.pdf", "pdf", r"^Libreria Thames FA"),
          F("ANDES_FA_‹número›.pdf", "pdf", r"^ANDES_FA_"),
          F("Sabores de Palermo - FA ‹número›.pdf", "pdf", r"^Sabores de Palermo"),
          F("Rental_FA_0004-‹número›.pdf", "pdf", r"^Rental_FA_"),
          F("FAC_A_0004_‹número›.pdf", "pdf", r"^FAC_A_"),
          F("Mis Comprobantes Recibidos - CUIT 30715842366 - ‹año›.xlsx", "xlsx", r"^Mis Comprobantes Recibidos"))),
      D("Contabilidad - Colppy",
        F(["Colppy - Clientes", "Colppy - Proveedores", "Colppy - Ventas 2025-2026", "Colppy - Compras 2025-2026",
           "Colppy - Cobranzas 2025-2026", "Colppy - Pagos 2025-2026", "Colppy - Libro Diario 2025-2026"], "xlsx",
          r"^Colppy - (?!Balance).*\.xlsx$"),
        F("Colppy - Balance de sumas y saldos ‹dd-mm-aaaa›.xlsx", "xlsx", r"^Colppy - Balance de sumas y saldos")),
      D("Pagos - Mercado Pago",
        F("Mercado Pago - resumen de cuenta ‹aaaa-mm›.csv", "csv", r"^Mercado Pago - resumen de cuenta \d{4}-\d{2}\.csv$")),
      D("Archivos - Google Drive",
        D("Administración",
          D("Contabilidad",
            D("Estados contables",
              D("2025", F(["EECC 2025 Brote Sur SRL - version final", "EECC 2025 Brote Sur - firmado"], "pdf", r"^EECC 2025")),
              D("2024", F("EECC 2024 Brote Sur - firmado.pdf", "pdf", r"^EECC 2024"))),
            D("Bienes de uso", F("Registro de bienes de uso.xlsx", "xlsx", r"^Registro de bienes de uso\.xlsx$"),
              F("Factura ‹proveedor› ‹número› ‹equipo›.pdf (2019-2023, algunas escaneadas)", "pdf", r"\.pdf$"))),
          D("Impuestos",
            D("IVA",
              D("‹año›",
                F("IVA ‹mm-aaaa› acuse F2051.pdf", "pdf", r"(acuse F2051|^acuse iva)"),
                F("VEP IVA ‹mm-aaaa›.pdf", "pdf", r"^(VEP IVA|pago iva)"),
                F("PT IVA ‹mm-aaaa›.xlsx", "xlsx", r"^PT IVA"), x=True, rx=r"^\d{4}$")),
            D("Ingresos Brutos CABA",
              D("‹año›",
                F("DDJJ IIBB ‹mm-aaaa›.pdf", "pdf", r"^DDJJ IIBB"),
                F("Pago IIBB ‹mm-aaaa›.pdf", "pdf", r"^(Pago IIBB|IIBB anticipo|comprobante iibb)"), x=True, rx=r"^\d{4}$")),
            D("SICORE",
              D("‹año›", F("VEP SICORE ganancias 4ta ‹mm-aaaa›.pdf", "pdf", r"^VEP SICORE"), x=True, rx=r"^\d{4}$")),
            D("Ganancias",
              D("DDJJ ‹año›", F("F713 Ganancias ‹año› acuse.pdf", "pdf", r"^F713"),
                F("VEP Saldo DDJJ Ganancias ‹año›.pdf", "pdf", r"^VEP Saldo"), x=True, rx=r"^DDJJ \d{4}$"),
              D("Anticipos ‹año›", F("VEP Anticipo ‹n› Ganancias ‹año›.pdf", "pdf", r"^VEP Anticipo"), x=True, rx=r"^Anticipos \d{4}$"))),
          D("RRHH",
            D("Sueldos",
              D("‹año›",
                D("‹aaaa-mm›",
                  F("Recibos_BROTE SUR_‹mm-aaaa›.pdf", "pdf", r"^(Recibos_BROTE SUR|recibos )"),
                  F("F931 ‹mm-aaaa›.pdf", "pdf", r"^(F931|931 )"),
                  F("VEP 931 ‹mm-aaaa› pagado.pdf", "pdf", r"^(VEP 931|comprobante pago 931)"),
                  F("Resumen liquidacion ‹mm-aaaa›.xlsx", "xlsx", r"^Resumen liquidacion"), x=True, rx=r"^\d{4}-\d{2}$"),
                x=True, rx=r"^\d{4}$")),
            D("Legajos",
              D("‹empleado›",
                F("Confidencialidad y equipos - ‹empleado›.pdf", "pdf", r"^Confidencialidad y equipos"),
                F("Carta oferta ‹empleado› - firmada.pdf", "pdf", r"[Oo]ferta"),
                F("Alta de personal - ‹empleado› ‹mes-aaaa›.pdf", "pdf", r"^Alta de personal"), x=True, rx=r".")),
            D("Pasantias",
              F(["Convenio marco pasantias Univ Tres Fuentes 2024", "Acuerdo individual pasantia Bruno Castro 2025",
                 "Bruno Castro - renovacion pasantia ene-jun 2026"], "pdf", r"(?i)pasant")),
            D("ART y seguro de vida", F("Póliza ART ‹año› - Resguardo contrato 41.877.pdf", "pdf", r"^P.liza ART"),
              F("Seguro de vida obligatorio ‹año›.pdf", "pdf", r"^Seguro de vida"),
              D("Cuotas", F("ART cuota ‹mm-aaaa›.pdf (liquidación mensual, se paga con el F.931)", "pdf", r"\.pdf$")),
              D("Certificados no repeticion", F("Certificado ART no repetición ‹cliente› ‹dd-mm-aa›.pdf", "pdf", r"\.pdf$"))),
            D("Ganancias 4ta",
              D("‹año›", F("F.572 ‹empleado› ‹año›.pdf (SiRADIG)", "pdf", r"572"),
                F("F.1357 ‹empleado› 2025.pdf (liquidación anual)", "pdf", r"1357"), x=True, rx=r"^\d{4}$")),
            D("Vacaciones", F("Cronograma vacaciones ‹año›.xlsx", "xlsx", r"^Cronograma"),
              D("Notificaciones", D("‹año›", F("Notificación vacaciones ‹empleado› ‹año›.pdf (firmada, escaneo)", "pdf",
                                               r"\.pdf$"), x=True, rx=r"^\d{4}$")),
              D("Licencias médicas", F("Certificado médico ‹empleado› ‹fecha›.jpg (foto o escaneo)", ["jpg", "jpeg", "pdf"],
                                       r".")))),
          D("Retenciones sufridas",
            D("‹año›",
              F("AvisoPago_‹nº documento›.pdf", "pdf", r"^AvisoPago_"),
              F("Retenciones Lacteos ‹mes› ‹aa›.pdf", "pdf", r"^Retenciones Lacteos"),
              F("OP_0001-‹número›.pdf", "pdf", r"^OP_0001-"),
              F("OP Ribera ‹mes›.pdf", "pdf", r"^OP Ribera"),
              F("CamScanner ‹dd-mm-aaaa› ‹hh.mm›.pdf", "pdf", r"^CamScanner"),
              F("ret iibb bodega ‹mes›.pdf", "pdf", r"^ret iibb bodega"),
              F("CERT_GAN_‹número›.pdf · CERT_IIBB_‹número›.pdf", "pdf", r"^CERT_"),
              F("Constancia Retencion IIBB ‹número›.pdf", "pdf", r"^Constancia Retencion IIBB"), x=True, rx=r"^\d{4}$")),
          D("Tarjeta", F("Resumen tarjeta empresa ‹mes aaaa›.pdf (Visa Business 4417)", "pdf", r"\.pdf$")),
          D("Banco", F("Acuerdo de descubierto 2025 - Banco del Plata Austral (firmado).pdf", "pdf", r"^Acuerdo"),
            F("Confirmación de saldos al ‹31-12-aaaa›.pdf", "pdf", r"^Confirmaci")),
          D("Servicios",
            D("Alquiler", F("Factura alquiler ‹mes aaaa›.pdf (copia de la factura C del locador)", "pdf", r"\.pdf$")),
            D("Expensas", F("Expensas Gorriti 4870 ‹mes aaaa›.pdf", "pdf", r"\.pdf$")),
            D("Luz", F("Factura luz ‹bimestre›.pdf (a nombre del locador)", "pdf", r"\.pdf$")),
            D("Internet y telefonía", F("Fibra Urbana resumen servicio ‹mm-aaaa›.pdf", "pdf", r"\.pdf$")),
            D("Limpieza", F("Parte limpieza ‹mes aaaa›.pdf (firmado, escaneo)", "pdf", r"\.pdf$"))),
          D("Caja chica", F("Caja chica ‹aaaa-mm›.xlsx", "xlsx", r"^Caja chica \d{4}-\d{2}\.xlsx$"),
            D("‹aaaa-mm›", F("ticket ‹comercio› ‹dd-mm›.jpg (foto, WhatsApp o CamScanner)", ["jpg", "jpeg", "pdf"], r"."),
              x=True, rx=r"^\d{4}-\d{2}$")),
          D("Inscripciones", F(["Constancia de inscripción ARCA", "Certificado MiPyME 2026", "Constancia IIBB CABA",
                                "Certificado CBU Banco del Plata Austral", "Constancia de CUIT con domicilio fiscal",
                                "Formulario alta proveedor (modelo)"], "pdf", r".")),
          D("Políticas", F(["Política de gastos y viáticos v2", "Uso de equipos", "Trabajo remoto", "Límites de aprobación",
                            "Política de compras"], ["pdf", "docx"], r"."))),
        D("Contratos",
          D("Societario",
            F(["Contrato social Brote Sur SRL 2016 (copia escaneada)", "Poder especial Julieta Sosa - escritura 45 (2023)",
               "Acta 22 - aprobacion balance 2024 (abr-2025)", "Acta 23 reunion socios 20-01-2026 distribucion utilidades",
               "Acta 24 - reforma art 6 y designacion gerente (mar-2026)", "Acta 25 aprobacion balance 2025 - firmada",
               "Acuerdo de socios 2026 FIRMADO - confidencial"], "pdf", r".")),
          D("Seguros",
            F(["Poliza integral comercio 2025 - Seguros del Litoral", "Renovacion poliza integral 2026 (Seguros del Litoral)",
               "Poliza caucion alquiler 01-118442 Caucion Austral"], "pdf", r".")),
          D("Oficina Gorriti",
            F(["Contrato de locación - Gorriti 4870 2do piso - 2024-2027", "Recibo deposito garantia Benegas 22-02-2024",
               "Nota Benegas - precio enero 2025", "nota locador actualizacion alquiler ene-2026 + caucion",
               "Constancia monotributo - Raúl Benegas (mar-2026)"], "pdf", r".")),
          D("Clientes",
            D("‹cliente›",
              F("CT-‹código› - ‹razón social› - contrato de abono firmado.pdf", "pdf", r"^CT-"),
              F("Adenda ‹n› ‹contrato› - firmada.pdf", "pdf", r"^Adenda"),
              F("Nota / propuesta de renovación ‹cliente›.pdf", "pdf", r"(?i)renovacion"),
              F("Northfield Outdoor - Master Services Agreement + SOW 1 (signed).pdf", "pdf", r"Master Services"),
              F("Kunan Tech - acuerdo de confidencialidad (firmado).pdf", "pdf", r"confidencialidad"),
              F("Ombú - nota de rescisión, rechazo de factura y respuesta.pdf", "pdf", r"(?i)^(ombu|ombú|respuesta a ombu)"),
              D("Ordenes de compra", F("OC ‹número› ‹cliente› - ‹abono o proyecto›.pdf", "pdf", r"^OC")),
              D("Notas de ajuste", F("Nota ajuste ‹cliente› ‹aaaa-mm›.pdf", "pdf", r"^Nota ajuste")),
              D("Presupuestos aceptados", F("P-‹aa›-‹nº› Presupuesto aceptado - ‹proyecto› FIRMADO.pdf", "pdf", r"^P-\d{2}-\d{2}")),
              D("Alta proveedor", F("Formulario alta proveedor ‹cliente› (formato del cliente).pdf", "pdf", r".")),
              x=True, rx=r".")),
          D("Proveedores",
            D("Altas de proveedores", F("Alta proveedor - ‹proveedor›.pdf", "pdf", r"^Alta proveedor")),
            D("Constancias monotributo", F("Constancia monotributo - ‹proveedor› (‹mes-aaaa›).pdf", "pdf", r"(?i)^constancia")),
            D("Freelancers",
              D("‹freelancer›",
                F("Contrato marco ‹freelancer› ‹especialidad› - firmado.pdf", "pdf", r"(?i)contrato"),
                F("OT-‹aaaa›-‹nº› ‹freelancer› - ‹proyecto›.pdf", "pdf", r"^OT-"),
                F("Constancia monotributo - ‹freelancer› (‹mes-aaaa›).pdf", "pdf", r"(?i)^constancia"),
                F("NDA / acuerdo de confidencialidad ‹freelancer›.pdf", "pdf", r"(?i)(^NDA|^Acuerdo confidencialidad)"), x=True, rx=r".")),
            D("Faro Films", F("Contrato marco produccion Faro Films 2025 (firmado).pdf", "pdf", r"^Contrato marco"),
              D("Presupuestos", F("FF-‹aa›-‹nº› Presupuesto ‹proyecto› - aprobado.pdf", "pdf", r"^FF-"))),
            D("Rental Luz y Camara", F("Condiciones generales Rental Luz y Camara - firmadas.pdf", "pdf", r"^Condiciones"),
              D("Presupuestos", F("Presupuesto ‹nº› Rental - ‹proyecto› ACEPTADO.pdf", "pdf", r"^Presupuesto")),
              D("Remitos", F("Remito entrega ‹nº› - ‹proyecto›.pdf", "pdf", r"^Remito entrega"),
                F("Remito devolucion ‹nº› - ‹proyecto›.pdf", "pdf", r"^Remito devolucion"))),
            D("Imprenta Grafica Belgrano", F("Presup ‹nº› Grafica Belgrano ‹proyecto› - conforme.pdf", "pdf", r"^Presup")),
            D("Estudio contable Sarmiento & Galvan",
              F(["Propuesta honorarios 2025 - Sarmiento Galvan", "Carta de honorarios 2025 FIRMADA - Sarmiento & Galvan",
                 "Adenda 1 carta honorarios - enero 2026 firmada"], "pdf", r"\.pdf$"),
              F("Carta honorarios 2025 BORRADOR v1 (para revisar).docx", "docx", r"\.docx$")),
            D("Fibra Urbana (internet y telefonia)",
              F(["Solicitud alta Fibra Urbana feb 2024 + debito", "Condiciones Generales Servicio Empresas v2024-01"], "pdf", r".")),
            D("Limpiezas Integrales Norte", F("Contrato limpieza 2025 - Limpiezas Integrales Norte firmado.pdf", "pdf", r"^Contrato"),
              D("ART y seguros", F("Certificado ART ‹empresa› ‹mes-aaaa›.pdf", "pdf", r"."))))),
        D("Planillas",
          F(["Cobranzas 2025", "Cobranzas 2026", "Horas por cliente", "Ajustes IPC", "Tarifario 2025", "Tarifario 2026",
             "Pauta a refacturar", "Presupuesto 2026"], "xlsx", r"^(?!Aportes sindicales).*\.xlsx$"),
          F("Aportes sindicales.xlsx", "xlsx", r"^Aportes sindicales\.xlsx$"),
          D("Gestión", F("Reporte de gestión ‹aaaa-mm›.xlsx (solo socios)", "xlsx", r"^Reporte de gesti"))),
        D("Propuestas y presupuestos",
          D("‹año›", F("Propuesta ‹cliente› ‹proyecto› v‹n›.pdf (presentación o documento)", "pdf", r"\.pdf$"), x=True, rx=r"^\d{4}$")),
        D("Clientes",
          D("‹cliente›",
            D("Grillas", D("‹año›", F("Grilla ‹cliente› ‹MES aaaa›.xlsx (cada cuenta la nombra a su manera)", "xlsx", r"\.xlsx$"),
                           x=True, rx=r"^\d{4}$")),
            D("Reportes", D("‹año›", F("Reporte ‹mensual o trimestral› ‹cliente› ‹mes aaaa›.pdf", "pdf", r"\.pdf$"),
                            x=True, rx=r"^\d{4}$")),
            D("Pauta", F("Plan de medios ‹M-nn› ‹cliente› v‹n› (aprobado).xlsx", "xlsx", r"\.xlsx$")),
            D("‹proyecto›",
              F("Brief ‹proyecto› (del cliente o interno).pdf / .docx", ["pdf", "docx"],
                r"(?i)^(?!.*(acta|constancia|remito)).*\.(pdf|docx)$"),
              F("Seguimiento ‹proyecto›.xlsx", "xlsx", r"(?i)\.xlsx$"),
              F("Acta / constancia / remito de entrega ‹proyecto› firmada (escaneo).pdf", "pdf",
                r"(?i)(acta|constancia|remito).*\.pdf$"),
              x=True, rx=r"^(?!(Grillas|Reportes|Pauta)$)"),
            x=True, rx=r".")),
        D("Comercial", F(["Credenciales Brote Sur 2026", "Caso Bodega Cuesta Alta - Vendimia",
                          "Caso Grupo Ribera - lanzamiento Ribera Sur"], "pdf", r"\.pdf$"))),
      D("Correo - Gmail",
        D("‹casilla›@brotesur.com.ar",
          D("Takeout", D("Correo", F("Todo el correo, incluido Spam y Papelera.mbox", "mbox", r"\.mbox$"))),
          D("eml", F("‹aaaa-mm-dd hhmm› - ‹asunto›.eml", "eml", r"\.eml$")),
          x=True, rx=r"@brotesur\.com\.ar$")),
      D("Reuniones - Google Meet",
        D("‹organizador›@brotesur.com.ar",
          D("Meet Recordings",
            F("‹reunión› - ‹aaaa_mm_dd hh_mm› GMT-03_00 - Notas de Gemini.docx", "docx", r"Notas de Gemini\.docx$"),
            F("‹reunión› - ‹aaaa_mm_dd hh_mm› GMT-03_00 - Transcripción.docx", "docx", r"Transcripci.n\.docx$")),
          x=True, rx=r"@brotesur\.com\.ar$"))),
]


def control(done_extra, plan_extra, verdad_rx=r"."):
    return D("_CONTROL",
             F("ficha.md", "md", r"^ficha\.md$"), F("organigrama_y_personas.md", "md", r"^organigrama_y_personas\.md$"),
             *done_extra,
             D("verdad", F("‹tabla›.csv · README.md · empresa.json · organigrama.json", ["csv", "md", "json"], verdad_rx)),
             D("resultados", P(F("Resultados de la medición.xlsx", "xlsx", n=1))),
             *plan_extra)


BS.append(control([F("trampas_‹tema›.md", "md", r"^trampas_"),
                   F("preguntas_y_respuestas.md", "md", r"^preguntas_y_respuestas\.md$")], []))

# ---------------------------------------------------------------- 02 Kleinert & Vogt
SAP_T = ["OCRD", "OITM", "OSPP", "SPP1", "SPP2", "OCTG", "ORDR", "RDR1", "ODLN", "DLN1", "OINV", "INV1", "ORIN", "RIN1",
         "OPOR", "POR1", "OPDN", "PDN1", "OPCH", "PCH1", "ORPC", "RPC1"]
KV = [
    D("DATOS",
      D("ERP - SAP Business One", F(SAP_T, "csv", r"\.csv$")),
      P(D("Contabilidad - DATEV",
          F("EXTF_Buchungsstapel_‹JJJJMM›.csv", "csv", n=23), F("EXTF_Debitoren_Kreditoren.csv", "csv", n=1),
          F("OPOS_‹JJJJMM›.csv", "csv", n=23), F("Summen- und Saldenliste ‹JJJJ›.pdf", "pdf", n=2))),
      P(D("CRM - HubSpot", F(["companies", "contacts", "deals", "activities"], "csv", n=4))),
      P(D("Correo - Outlook", D("‹Postfach›", F("‹JJJJ-MM-TT› ‹Betreff›.eml", "eml", n="≈2.000"), x=6))),
      P(D("Archivos - SharePoint",
          D("Verträge", F("Rahmenvertrag ‹Kunde› ‹Jahr›.pdf", "pdf"), F("Nachtrag ‹Nr› zum Rahmenvertrag ‹Kunde›.pdf", "pdf"),
            F("Qualitätssicherungsvereinbarung ‹Kunde›.pdf", "pdf"), F("Geheimhaltungsvereinbarung ‹Partner›.pdf", "pdf"),
            F("Liefervertrag ‹Lieferant›.pdf", "pdf")),
          D("Zertifikate", F("IATF 16949 Zertifikat · ISO 9001 · ISO 14001.pdf", "pdf"),
            F("Abnahmeprüfzeugnis 3.1 ‹Lieferant› ‹Charge›.pdf", "pdf", n="≈140"), F("Lieferantenzertifikat ‹Lieferant›.pdf", "pdf")),
          D("Qualitätsmanagement", F("8D-Report ‹Reklamationsnr›.pdf", ["pdf", "docx"], n=30),
            F("Erstmusterprüfbericht ‹Teilenr›.pdf", "pdf", n=31)),
          D("Einkauf", F("Preisvereinbarung ‹Lieferant› ‹Jahr›.pdf", "pdf"), F("Legierungszuschläge ‹Monat›.xlsx", "xlsx")),
          D("Vertrieb", F("Angebot ‹Nr› ‹Kunde›.pdf", "pdf", n="≈150"), F("Kalkulation ‹Angebotsnr›.xlsx", "xlsx"),
            F("Lieferabruf ‹Kunde› KW‹nn›.pdf", ["pdf", "xlsx"])))),
      P(D("Facturacion - XRechnung ZUGFeRD",
          D("Eingangsrechnungen", F("‹Lieferant›_‹Rechnungsnr›.xml (XRechnung)", "xml", n="≈1.180"),
            F("‹Lieferant›_‹Rechnungsnr›.pdf (ZUGFeRD, XML embebido)", "pdf", n="≈280"),
            F("‹Lieferant› Rechnung ‹Nr›.pdf", "pdf", n="≈350"), F("Scan_‹Datum›.pdf", "pdf", n="≈40")),
          D("Ausgangsrechnungen", F("RE-‹Nr›_ZUGFeRD.pdf", "pdf", n="≈110")))),
      P(D("RRHH - Personio", F(["employees", "absences", "compensation_history"], ["csv", "xlsx"]))),
      P(D("Reuniones - Teams", F("‹JJJJ-MM-TT› ‹Besprechung›.vtt", "vtt", n="≈70"),
          F("‹JJJJ-MM-TT› ‹Besprechung› - Notizen.docx", "docx", n="≈70")))),
    control([], [P(F("trampas_‹tema›.md", "md")), P(F("preguntas_y_respuestas.md", "md", n=1))]),
]


# ---------------------------------------------------------------- 03-10: draft plans from the systems list
def stub_control():
    return D("_CONTROL", P(F("ficha.md", "md")), F("organigrama_y_personas.md", "md", r"^organigrama_y_personas\.md$"),
             D("verdad", F(["organigrama.csv", "organigrama.json"], ["csv", "json"], r"^organigrama\."),
               P(F("‹tabla›.csv · README.md · empresa.json", ["csv", "md", "json"]))),
             D("resultados", P(F("Resultados de la medición.xlsx", "xlsx"))),
             P(F("trampas_‹tema›.md · preguntas_y_respuestas.md", "md")))


PLANS = {
    "03": [P(D("DATOS",
               D("CRM - HubSpot", F(["companies", "contacts", "deals", "line_items", "activities"], "csv")),
               D("Cobros - Stripe", F(["customers", "subscriptions", "invoices", "charges", "refunds", "payouts"], "csv"),
                 D("Invoices", F("Invoice-‹nummer›.pdf", "pdf"))),
               D("Contabilidad - Exact Online", F("Grootboekmutaties ‹jaar›.xlsx", "xlsx"), F(["Debiteuren", "Crediteuren"], "xlsx"),
                 F("Verkoopboek ‹jaar›.xlsx · Inkoopboek ‹jaar›.xlsx", "xlsx"), F("Openstaande posten ‹maand›.xlsx", "xlsx"),
                 F("BTW-aangifte ‹kwartaal›.pdf", "pdf")),
               D("Contratos - DocuSign", F("‹Klant› - Subscription Agreement (signed).pdf", "pdf"),
                 F("‹Klant› - Order Form ‹jaar›.pdf", "pdf"), F("‹Klant› - Verwerkersovereenkomst.pdf", "pdf"),
                 F("Certificate of Completion ‹envelope-id›.pdf", "pdf")),
               D("Correo - Gmail", D("‹mailbox›", F("All mail.mbox", "mbox"), F("‹jjjj-mm-dd› ‹onderwerp›.eml", "eml"))),
               D("Archivos - Google Drive",
                 D("Klanten", D("‹klant›", F("Implementatieplan ‹klant›.docx", "docx"), F("QBR ‹kwartaal›.pdf", "pdf"))),
                 D("Offertes", F("Offerte ‹klant› ‹jaar› v‹n›.pdf", "pdf")),
                 D("Financiën", F(["Prijslijst 2025", "Prijslijst 2026", "MRR-overzicht", "Begroting 2026"], "xlsx"))),
               D("Mensajería - Slack", F(["channels.json", "users.json"], "json"), D("‹kanaal›", F("‹jjjj-mm-dd›.json", "json"))),
               D("Llamadas de venta", F("‹jjjj-mm-dd› ‹klant› - ‹type call›.vtt", "vtt"), F("‹jjjj-mm-dd› ‹klant› - notes.docx", "docx")))),
           stub_control()],
    "04": [P(D("DATOS",
               D("Correo - Outlook", D("‹boîte›", F("‹aaaa-mm-jj› ‹objet›.eml", "eml"))),
               D("Archivos - SharePoint",
                 D("Clients", D("‹client›", F("Fiche client ‹client›.docx", "docx"))),
                 D("Propositions commerciales", F("Proposition ‹client› ‹mission› v‹n›.pdf", ["pdf", "docx"])),
                 D("Lettres de mission", F("LDM ‹client› ‹année› signée.pdf", "pdf"), F("Avenant ‹n› LDM ‹client›.pdf", "pdf")),
                 D("Livrables", F("‹client› - Rapport ‹mission›.pdf", "pdf"), F("‹client› - Comité de pilotage ‹date›.pdf", "pdf"))),
               D("Horas - Harvest", F(["harvest_time_report_‹période›", "projects", "clients", "people"], "csv")),
               D("Contabilidad - Pennylane", F("Grand livre ‹année›.xlsx", "xlsx"), F("Balance ‹année›.xlsx", "xlsx"),
                 F("FEC ‹SIREN›‹date clôture›.txt", "txt"), F(["Factures clients", "Factures fournisseurs"], "xlsx")),
               D("Facturacion",
                 D("Factures clients", F("FAC-‹année›-‹nnnn›.pdf (Factur-X)", "pdf")),
                 D("Factures fournisseurs", F("‹fournisseur› - facture ‹n›.pdf", "pdf")),
                 D("Chorus Pro - secteur public", F("Facture ‹n› - dépôt Chorus Pro.pdf", "pdf"), F("Accusé de réception ‹n›.pdf", "pdf"))),
               D("RRHH - PayFit", F("Bulletins de paie ‹mois›.pdf", "pdf"), F("Journal de paie ‹mois›.xlsx", "xlsx"),
                 F("Registre du personnel.csv", "csv")),
               D("Reuniones - Teams", F("‹aaaa-mm-jj› ‹réunion›.vtt", "vtt"), F("‹aaaa-mm-jj› ‹réunion› - compte rendu.docx", "docx")))),
           stub_control()],
    "05": [P(D("DATOS",
               D("TMS", F(["zlecenia", "kursy", "pojazdy", "kierowcy", "dopłaty"], "csv")),
               D("ERP - Comarch Optima", F("Rejestr VAT sprzedaży ‹miesiąc›.xlsx · Rejestr VAT zakupów ‹miesiąc›.xlsx", "xlsx"),
                 F(["Kontrahenci", "Dziennik księgowań ‹rok›", "Rozrachunki ‹miesiąc›"], "xlsx")),
               D("Facturacion - KSeF", D("Sprzedaż", F("‹numer KSeF›.xml (FA)", "xml"), F("UPO ‹numer KSeF›.xml", "xml")),
                 D("Zakupy", F("‹numer KSeF›.xml (FA)", "xml"))),
               D("Escaneos - CMR POD", F("CMR ‹nr zlecenia›.pdf", ["pdf", "jpg"]), F("POD ‹nr zlecenia›.jpg", "jpg")),
               D("GPS y combustible", F("GPS trasy ‹miesiąc›.csv", "csv"), F("Karty paliwowe ‹miesiąc›.csv", "csv")),
               D("Correo - Outlook", D("‹skrzynka›", F("‹rrrr-mm-dd› ‹temat›.eml", "eml"))),
               D("Servidor",
                 D("Umowy", F("Umowa przewozowa ‹klient›.pdf", "pdf"), F("Aneks ‹n› ‹klient›.pdf", "pdf")),
                 D("Cenniki", F("Cennik ‹klient› ‹rok›.xlsx", "xlsx")),
                 D("Reklamacje", F("Reklamacja ‹nr›.pdf", ["pdf", "docx"]))))),
           stub_control()],
    "06": [P(D("DATOS",
               D("ERP - Sienge", F(["Contas a receber", "Contas a pagar", "Pedidos de compra", "Centros de custo",
                                    "Orçamento por obra"], "xlsx")),
               D("Facturacion - NF-e NFS-e",
                 D("Emitidas", F("NFS-e ‹número›.xml", "xml"), F("DANFSe ‹número›.pdf", "pdf")),
                 D("Recebidas", F("‹chave de acesso›-nfe.xml", "xml"), F("DANFE ‹número› ‹fornecedor›.pdf", "pdf"))),
               D("Mensajería - WhatsApp", D("‹grupo da obra›", F("Conversa do WhatsApp com ‹grupo›.txt", "txt"),
                                            F("IMG-‹aaaammdd›-WA‹nnnn›.jpg", "jpg"))),
               D("Escaneos - Diário de obra", F("Diário de obra ‹obra› ‹data›.pdf", ["pdf", "jpg"])),
               D("Archivos - Google Drive",
                 D("Obras", D("‹obra›", F("Cronograma físico-financeiro ‹obra›.xlsx", "xlsx"), F("Foto ‹data›.jpg", "jpg"))),
                 D("Contratos de empreitada", F("Contrato ‹cliente› ‹obra›.pdf", "pdf"), F("Aditivo ‹n› ‹obra›.pdf", "pdf")),
                 D("Orçamentos", F("Orçamento ‹obra› rev‹n›.xlsx", ["xlsx", "pdf"])),
                 D("Medições", F("Boletim de medição ‹n› ‹obra›.pdf", ["pdf", "xlsx"]))),
               D("Correo - Gmail", D("‹caixa›", F("Todo o e-mail.mbox", "mbox"))),
               D("Banco - Extratos", F("Extrato ‹banco› ‹mês›.pdf", "pdf"), F("Extrato ‹banco› ‹mês›.ofx", "ofx")))),
           stub_control()],
    "07": [P(D("DATOS",
               D("ERP - TeamSystem", F(["Anagrafica clienti", "Anagrafica articoli e lotti", "Movimenti di magazzino",
                                        "Ordini clienti", "Scadenzario"], "xlsx")),
               D("Facturacion - FatturaPA SdI",
                 D("Fatture attive", F("IT‹P.IVA›_‹progressivo›.xml", "xml"), F("Ricevuta SdI ‹progressivo›.xml", "xml")),
                 D("Fatture passive", F("IT‹P.IVA fornitore›_‹progressivo›.xml.p7m", "p7m"), F("Copia di cortesia ‹n›.pdf", "pdf"))),
               D("Correo - PEC", D("‹casella PEC›", F("‹aaaa-mm-gg› ‹oggetto›.eml (con daticert.xml)", "eml"))),
               D("Correo - Outlook", D("‹casella›", F("‹aaaa-mm-gg› ‹oggetto›.eml", "eml"))),
               D("Servidor",
                 D("Certificazioni CE-MDR", F("Certificato CE ‹prodotto› ‹n›.pdf", "pdf"), F("Dichiarazione di conformità UE ‹prodotto›.pdf", "pdf")),
                 D("Gare d'appalto", D("‹ente› - ‹CIG›", F("Bando.pdf · Offerta tecnica.pdf · Offerta economica.pdf · Aggiudicazione.pdf", "pdf"))),
                 D("DDT", F("DDT ‹numero› ‹cliente›.pdf", "pdf")),
                 D("Contratti fornitori", F("Contratto di distribuzione ‹fornitore›.pdf", "pdf")),
                 D("Schede tecniche", F("Scheda tecnica ‹prodotto›.pdf", "pdf"))))),
           stub_control()],
    "08": [P(D("DATOS",
               D("Gestión - Arthur Online", F(["properties", "units", "tenancies", "tenants", "landlords", "rent_transactions"], "csv")),
               D("Mantenimiento - Fixflo", F(["issues", "work_orders"], "csv"), F("Contractor quote ‹n›.pdf", "pdf")),
               D("Contabilidad - Xero", F("General Ledger ‹year›.xlsx", "xlsx"), F("Aged Receivables ‹month›.xlsx", "xlsx"),
                 F(["Invoices", "Bills"], "csv")),
               D("Banco - Statements", F("Client account statement ‹month›.pdf", "pdf"), F("Office account ‹month›.csv", "csv")),
               D("Correo - Outlook", D("‹mailbox›", F("‹yyyy-mm-dd› ‹subject›.eml", "eml"))),
               D("Archivos - OneDrive",
                 D("Tenancy Agreements", F("AST ‹address› ‹start date›.pdf", "pdf"), F("Renewal ‹address› ‹date›.pdf", "pdf")),
                 D("Compliance Certificates", F("Gas Safety Record ‹address› ‹date›.pdf", "pdf"), F("EICR ‹address›.pdf", "pdf"),
                   F("EPC ‹address›.pdf", "pdf")),
                 D("Deposit Protection", F("Deposit certificate ‹ref›.pdf", "pdf")),
                 D("Landlord Statements", F("Statement ‹landlord› ‹month›.pdf", "pdf")),
                 D("Contractor Invoices", F("‹contractor› INV-‹n›.pdf", "pdf"))))),
           stub_control()],
    "09": [P(D("DATOS",
               D("SE - Lindqvist Nordic Group AB · Lindqvist Sverige AB",
                 D("ERP - Fortnox", F(["Kundfakturor ‹år›", "Leverantörsfakturor ‹år›"], "xlsx"), F("SIE4 ‹år›.se", "se"),
                   F("Kunder.csv · Leverantörer.csv", "csv")),
                 D("Consolidación - Excel", F("Koncernkonsolidering ‹månad›.xlsx", "xlsx")),
                 D("Correo - Outlook", D("‹brevlåda›", F("‹åååå-mm-dd› ‹ämne›.eml", "eml"))),
                 D("Archivos - SharePoint", D("Avtal", F("Avtal ‹motpart›.pdf", "pdf")),
                   D("Styrelseprotokoll", F("Styrelseprotokoll ‹datum›.pdf", "pdf")),
                   D("Koncernredovisning", F("Årsredovisning ‹år›.pdf", "pdf"), F("Koncernbokslut ‹år›.xlsx", "xlsx")))),
               D("DE - Lindqvist Deutschland GmbH",
                 D("ERP - SAP", F(["Debitorenposten", "Kreditorenposten", "Hauptbuch ‹Jahr›"], "xlsx")),
                 D("Correo - Outlook", D("‹Postfach›", F("‹JJJJ-MM-TT› ‹Betreff›.eml", "eml")))),
               D("ES - Lindqvist Ibérica S.L.", D("Solo PDFs", F("Factura ‹serie›-‹n›.pdf", "pdf"), F("Libro mayor ‹año›.pdf", "pdf"),
                                         F("Balance de sumas y saldos ‹año›.pdf", "pdf"))),
               D("UK - Lindqvist UK Ltd",
                 D("Contabilidad - Sage", F(["Nominal ledger ‹year›", "Aged debtors", "Aged creditors"], "csv")),
                 D("Archivos - OneDrive", F("Customer contract ‹customer›.pdf", "pdf"))),
               D("Intercompany", F("IC-avstämning ‹månad›.xlsx", "xlsx"), F("Intercompany agreement ‹bolag›.pdf", "pdf"),
                 F("Management fee invoice ‹n›.pdf", "pdf")))),
           stub_control()],
    "10": [P(D("DATOS",
               D("Tienda - PrestaShop", F(["orders", "order_details", "customers", "products"], "csv")),
               D("Marketplace - Amazon", F("Informe de pedidos ‹mes›.txt", "txt"), F("Liquidación ‹período›.csv", "csv"),
                 F("Devoluciones ‹mes›.csv", "csv")),
               D("Contabilidad - Holded", F(["Facturas de venta", "Gastos", "Contactos", "Libro diario ‹año›"], "xlsx")),
               D("Facturacion - Verifactu",
                 D("Emitidas", F("F‹serie›-‹número›.pdf (con QR)", "pdf"), F("Registro de facturación ‹mes›.xml", "xml")),
                 D("Recibidas", F("‹proveedor› - Factura ‹número›.pdf", "pdf"))),
               D("Transportistas", F("Albaranes ‹transportista› ‹mes›.csv", "csv"), F("Factura ‹transportista› ‹número›.pdf", "pdf")),
               D("Banco y TPV", F("Extracto ‹banco› ‹mes›.n43", "n43"), F("Liquidación TPV ‹mes›.pdf", "pdf")),
               D("Correo - Gmail", D("‹buzón›", F("Todo el correo.mbox", "mbox"))))),
           stub_control()],
}

FOLDERS = {"01": "01 Brote Sur Comunicacion - Argentina", "02": "02 Kleinert Vogt Praezisionsteile - Alemania",
           "03": "03 Tulpwerk Software - Paises Bajos", "04": "04 Delorme Vasseur Conseil - Francia",
           "05": "05 Wislotrans Logistyka - Polonia", "06": "06 Construtora Serra do Ipe - Brasil",
           "07": "07 Medivalle Forniture Medicali - Italia", "08": "08 Calderbrook Lettings and Estates - Reino Unido",
           "09": "09 Lindqvist Nordic Group - Suecia", "10": "10 Almacenes Garbi Distribucion - Espana"}
TREES = {"01": BS, "02": KV, **PLANS}


# ---------------------------------------------------------------- resolve against the real folders
def has_done(node, inherited):
    """True if the node or a descendant is an existing (not planned) file entry. An empty folder git does not keep,
    such as _CONTROL/resultados, may then be missing on disk."""
    s = node["s"] or inherited
    if s == "p":
        return False
    if node["k"] == "f":
        return True
    return any(has_done(ch, s) for ch in node["c"])


def resolve(node, paths, inherited, claimed):
    """paths: real directories this node stands for. Returns the JSON node."""
    s = node["s"] or inherited
    if node["k"] == "f":
        out = {"f": node["f"], "t": node["t"], "s": "d" if s != "p" else "p"}
        if s != "p":
            rx = re.compile(node["rx"])
            n = 0
            for p in paths:
                if not os.path.isdir(p):
                    continue
                for fn in sorted(os.listdir(p)):
                    fp = os.path.join(p, fn)
                    if os.path.isfile(fp) and rx.search(fn):
                        if fp in claimed:
                            raise SystemExit(f"claimed twice: {fp} ({claimed[fp]} / {node['f']})")
                        claimed[fp] = node["f"]
                        n += 1
            if not n:
                raise SystemExit(f"no files for done entry {node['f']} in {paths}")
            out["n"] = n
        elif node["n"] is not None:
            out["n"] = node["n"]
        return out
    out = {"d": node["d"], "s": "d" if s != "p" else "p", "c": []}
    if node["x"]:
        if s != "p":
            rx = re.compile(node["rx"])
            sub = []
            for p in paths:
                if os.path.isdir(p):
                    sub += [os.path.join(p, d) for d in sorted(os.listdir(p)) if os.path.isdir(os.path.join(p, d)) and rx.search(d)]
            out["x"] = len(sub)
            mine = sub
        else:
            out["x"] = node["x"] if node["x"] is not True else None
            mine = []
    else:
        mine = [os.path.join(p, node["d"]) for p in paths]
        if s != "p" and not any(os.path.isdir(p) for p in mine) and has_done(node, s):
            raise SystemExit(f"missing folder {mine}")
    out["c"] = [resolve(ch, mine, s, claimed) for ch in node["c"]]
    if out.get("x") is None:
        out.pop("x", None)
    return out


def load_trees():
    """trees/NN.py overrides: {cid: (tree, draft, ficha)}."""
    out = {}
    d = os.path.join(HERE, "trees")
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        m = re.match(r"^(\d\d)\.py$", f)
        if not m:
            continue
        ns = {"D": D, "F": F, "P": P, "control": control, "stub_control": stub_control, "re": re}
        with open(os.path.join(d, f), encoding="utf-8") as fh:
            exec(compile(fh.read(), os.path.join(d, f), "exec"), ns)
        out[m.group(1)] = (ns["TREE"], ns.get("DRAFT", True), ns.get("FICHA"))
    return out


# ---------------------------------------------------------------- files per real system (logo cloud)
# (company, logo slug, regex on the path under DATOS). A file counts for the first rule that matches;
# folders of fictional systems (banks, carriers, file servers, PEC, scans, intercompany) match none.
def _zugferd(path):
    with open(path, "rb") as fh:
        b = fh.read()
    return b"EmbeddedFile" in b and (b"factur-x" in b.lower() or b"zugferd" in b.lower())


SYSTEM_RULES = [
    ("01", "arca", r"^Facturacion - ARCA/"), ("01", "colppy", r"^Contabilidad - Colppy/"),
    ("01", "mercado-pago", r"^Pagos - Mercado Pago/"), ("01", "google-drive", r"^Archivos - Google Drive/"),
    ("01", "gmail", r"^Correo - Gmail/"), ("01", "google-meet", r"^Reuniones - Google Meet/"),
    ("02", "sap", r"^ERP - SAP Business One/"), ("02", "datev", r"^Contabilidad - DATEV/"),
    ("02", "hubspot", r"^CRM - HubSpot/"), ("02", "personio", r"^RRHH - Personio/"),
    ("02", "outlook", r"^Correo - Outlook/"), ("02", "sharepoint", r"^Archivos - SharePoint/"),
    ("02", "xrechnung", r"^Facturacion - XRechnung ZUGFeRD/.*\.xml$"),
    ("02", "zugferd", r"^Facturacion - XRechnung ZUGFeRD/.*\.pdf$", _zugferd),
    ("02", "teams", r"^Reuniones - Teams/"),
    ("03", "hubspot", r"^CRM - HubSpot/"), ("03", "stripe", r"^Cobros - Stripe/"),
    ("03", "exact-online", r"^Contabilidad - Exact Online/"), ("03", "docusign", r"^Contratos - DocuSign/"),
    ("03", "gmail", r"^Correo - Gmail/"), ("03", "google-drive", r"^Archivos - Google Drive/"),
    ("03", "slack", r"^Mensajer.a - Slack/"), ("03", "zoom", r"^Llamadas de venta - Zoom/"),
    ("04", "outlook", r"^Correo - Outlook/"), ("04", "sharepoint", r"^Archivos - SharePoint/"),
    ("04", "harvest", r"^Horas - Harvest/"), ("04", "pennylane", r"^(Contabilidad - Pennylane|Facturacion/Factures clients)/"),
    ("04", "chorus-pro", r"^Facturacion/Chorus Pro/"), ("04", "payfit", r"^RRHH - PayFit/"),
    ("04", "teams", r"^Reuniones - Teams/"),
    ("05", "ksef", r"^Facturacion - KSeF/"), ("05", "comarch", r"^ERP - Comarch Optima/"), ("05", "outlook", r"^Correo - Outlook/"),
    ("06", "sienge", r"^ERP - Sienge/"), ("06", "nfe", r"^Facturacion - NF-e NFS-e/"),
    ("06", "whatsapp", r"^Mensajer.a - WhatsApp/"), ("06", "google-drive", r"^Archivos - Google Drive/"),
    ("06", "gmail", r"^Correo - Gmail/"),
    ("07", "teamsystem", r"^ERP - TeamSystem/"), ("07", "fatturapa", r"^Facturacion - FatturaPA SdI/"),
    ("07", "outlook", r"^Correo - Outlook/"),
    ("08", "arthur-online", r"^Gestion - Arthur Online/"), ("08", "fixflo", r"^Mantenimiento - Fixflo/"),
    ("08", "xero", r"^Contabilidad - Xero/"), ("08", "outlook", r"^Correo - Outlook/"), ("08", "onedrive", r"^Archivos - OneDrive/"),
    ("09", "fortnox", r"^SE - [^/]+/ERP - Fortnox/"), ("09", "excel", r"^SE - [^/]+/Konsolidering - Excel/"),
    ("09", "outlook", r"^(SE|DE) - [^/]+/Correo - Outlook/"), ("09", "sharepoint", r"^SE - [^/]+/Archivos - SharePoint/"),
    ("09", "sap", r"^DE - [^/]+/ERP - SAP/"), ("09", "sage", r"^UK - [^/]+/Contabilidad - Sage/"),
    ("09", "onedrive", r"^UK - [^/]+/Archivos - OneDrive/"),
    ("10", "prestashop", r"^Tienda - PrestaShop/"), ("10", "amazon", r"^Marketplace - Amazon/"),
    ("10", "holded", r"^Contabilidad - Holded/"), ("10", "verifactu", r"^Facturacion - Verifactu/"),
    ("10", "gmail", r"^Correo - Gmail/"),
]


def system_counts():
    """{slug: {company: files}} counted on disk under each company's DATOS."""
    out = {}
    for cid, folder in FOLDERS.items():
        base = os.path.join(ROOT, folder, "DATOS")
        rules = [(r[1], re.compile(r[2]), r[3] if len(r) > 3 else None) for r in SYSTEM_RULES if r[0] == cid]
        for r, ds, fs in os.walk(base):
            for f in fs:
                path = os.path.join(r, f)
                rel = os.path.relpath(path, base).replace(os.sep, "/")
                for slug, rx, pred in rules:
                    if rx.search(rel) and (pred is None or pred(path)):
                        out.setdefault(slug, {}).setdefault(cid, 0)
                        out[slug][cid] += 1
                        break
    for cid, slug, *_ in SYSTEM_RULES:
        if not out.get(slug, {}).get(cid):
            raise SystemExit(f"{cid}: system {slug} has no files; check SYSTEM_RULES")
    return out


def main():
    companies = {}
    draft = {cid: cid not in ("01", "02") for cid in TREES}
    ficha = {}
    for cid, (tree, dr, fi) in load_trees().items():
        TREES[cid], draft[cid] = tree, dr
        if fi:
            ficha[cid] = fi
    for cid, tree in TREES.items():
        base = os.path.join(ROOT, FOLDERS[cid])
        if os.path.exists(os.path.join(base, "README.md")):   # the English description shown on GitHub
            tree = [F("README.md", "md", r"^README\.md$")] + list(tree)
        claimed = {}
        nodes = [resolve(n, [base], None, claimed) for n in tree]
        real = set()
        for r, ds, fs in os.walk(base):
            for f in fs:
                real.add(os.path.join(r, f))
        missing = sorted(real - set(claimed))
        if missing:
            raise SystemExit(f"{cid}: {len(missing)} real files not in the tree, e.g. {missing[:5]}")
        companies[cid] = {"tree": nodes, "done": len(claimed), "draft": draft[cid]}
        if cid in ficha:
            companies[cid]["ficha"] = ficha[cid]
        print(cid, "files on disk:", len(real), "covered:", len(claimed))
    js = "/* Generated by _build_archivos.py: folder and file tree per company. done = exists, counted on disk; p = planned. */\n"
    systems = system_counts()
    print("systems:", len(systems), "files attributed:", sum(sum(v.values()) for v in systems.values()))
    js += "window.ARCH=" + json.dumps({"updated": "2026-12-08", "companies": companies, "systems": systems}, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(os.path.join(HERE, "archivos.js"), "w", encoding="utf-8") as f:
        f.write(js)
    print("archivos.js", len(js.encode()), "bytes")


if __name__ == "__main__":
    main()
