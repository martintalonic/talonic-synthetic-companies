"""Brote Sur (01): people and helpers shared by the key-thread modules (correo_k_*). Thread bodies are hand-written in
correo_k_prop25, correo_k_prop26 and correo_k_hechos; this module only knows who writes and which files go attached."""
import csv
import glob
import os

from .base import D, DRIVE, PROP, V, money
from .correo import Party, Thread, at, client, staff
from .correo_claves import (DIEGO, GABI, MARTINA, MEGAN, ENSAMBLE, NF_AP, AGUS, CARO, CARO_EN, FACU, JULI, TOMI,
                            VALE, arca_pdf, northfield_remittance)

__all__ = ["Party", "Thread", "at", "client", "staff", "DIEGO", "GABI", "MARTINA", "MEGAN", "ENSAMBLE", "NF_AP", "AGUS",
           "CARO", "CARO_EN", "FACU", "JULI", "TOMI", "VALE", "arca_pdf", "northfield_remittance"]

FLOR = staff("bs14")
LUCHO = staff("bs04")
ROCIO, NICO = staff("bs08"), staff("bs13")
JULI_EN = staff("bs05", en=True)
BY_PID = {"bs05": JULI, "bs06": AGUS, "bs07": FACU}


def P(name, email, style="gmail", lang="es", sig=None):
    return Party(name, email, style, lang, sig)


# ------------------------------------------------------------------ clients and their people
# Lácteos del Plata (R1)
NATALIA = P("Natalia Prieto", "nprieto@lacteosdelplata.com.ar", "outlook", "es",
            "Natalia Prieto\nJefa de Producto Leches\nLácteos del Plata S.A.\n(0351) 497-2100 int. 262")
SILVIA = P("Silvia Correa", "scorrea@lacteosdelplata.com.ar", "outlook", "es",
           "Dra. Silvia Correa\nAsuntos Legales\nLácteos del Plata S.A.")
LAC_COMPRAS = P("Compras - Lácteos del Plata", "compras@lacteosdelplata.com.ar", "outlook", "es",
                "Mariela Ríos\nCompras de Servicios\nGerencia de Abastecimiento · Lácteos del Plata S.A.\n"
                "Av. Circunvalación Agustín Tosco 3450 · X5008 Córdoba\nTel. (0351) 497-2100 int. 318")
FERRERO = P("Ing. Javier Ferrero", "jferrero@lacteosdelplata.com.ar", "outlook", "es",
            "Ing. Javier Ferrero\nJefe de Aseguramiento de Calidad\nLácteos del Plata S.A.")
# Bodega Cuesta Alta (R2)
RAMIRO = client("R2", sig="Ramiro Lucero\nBrand Manager | Bodega Cuesta Alta\nRuta 15 km 23,5 · Perdriel · Luján de Cuyo\n"
                          "+54 9 261 455-2087")
ELENA = P("Elena Godoy", "elena@cuestaalta.com.ar", "gmail", "es", "Elena Godoy\nEnoturismo | Bodega Cuesta Alta")
# Grupo Ribera (R3)
LORENA = client("R3", style="outlook", sig="Lorena Báez\nJefa de Comunicación\nGrupo Ribera Desarrollos S.A.\n"
                                           "Av. de los Lagos 7008, Of. 12 · Nordelta\nTel. (011) 4871-6600 int. 214")
MOCAMPO = P("Martín Ocampo", "mocampo@gruporibera.com.ar", "outlook", "es",
            "Martín Ocampo\nGerente Comercial\nGrupo Ribera Desarrollos S.A.")
PIRIARTE = P("Paula Iriarte", "piriarte@gruporibera.com.ar", "outlook", "es",
             "Arq. Paula Iriarte\nDesarrollo de Producto\nGrupo Ribera Desarrollos S.A.")
RIB_COMPRAS = P("Compras Grupo Ribera", "compras@gruporibera.com.ar", "outlook", "es",
                "Gisela Ferro\nCompras y Contrataciones\nGrupo Ribera Desarrollos S.A.\nTel. (011) 4871-6600 int. 231")
# Ferretería Ombú (R4)
HECTOR = client("R4", style="outlook", sig="Héctor Gaitán\nGerente Comercial\nFerretería Industrial Ombú S.A.\n"
                                           "Av. Mitre 2245 · Avellaneda")
OMBU_ADM = P("Administración Ombú", "administracion@ferreteriaombu.com.ar", "outlook", "es",
             "Marta Quiroga\nCompras y Administración\nFerretería Industrial Ombú S.A.")
# Clínica Sonrisa Norte (R6), Lupular (R7), Puentes Verdes (R8)
ANDRES = client("R6", sig="Dr. Andrés Villar\nDirector | Clínica Sonrisa Norte\nAv. Maipú 1840, Florida")
NAHUEL = client("R7", sig="Nahuel Echeverry\nSocio | Cervecería Lupular\nTaproom: Av. Bustillo km 11,2 · Bariloche")
MALENA = P("Malena Quintana", "malena@lupular.com.ar", "gmail", "es", "Male Quintana\nMaestra cervecera | Cervecería Lupular")
INES = client("R8", sig="Inés Saravia\nCoordinadora de Comunicación\nFundación Puentes Verdes")
# Project clients
SILVINA = client("P1", style="outlook", sig="Silvina Roldán\nJefa de Producto\nLaboratorios Andina Farma S.A.\n"
                                            "Planta Munro · Av. Bartolomé Mitre 3690\nTel. (011) 4756-8800 int. 412")
SCIARRA = P("Hernán Sciarra", "hsciarra@andinafarma.com.ar", "outlook", "es",
            "Hernán Sciarra\nComprador de servicios\nLaboratorios Andina Farma S.A.")
GOCAMPO = P("Gabriel Ocampo", "gocampo@andinafarma.com.ar", "outlook", "es",
            "Gabriel Ocampo\nGerente de Marketing\nLaboratorios Andina Farma S.A.")
AND_COMPRAS = P("Compras Andina Farma", "compras@andinafarma.com.ar", "outlook", "es",
                "Ariel Domínguez\nCompras\nLaboratorios Andina Farma S.A.")
PILAR = client("P2", sig="Pilar Cornejo\nGerente General\nHotel Boutique Alameda · Salta\n+54 9 387 512-3390")
ESTEBAN = P("Esteban Arancibia", "esteban@hotelalameda.com.ar", "gmail", "es")
GONZALO = P("Gonzalo Arias", "reservas@hotelalameda.com.ar", "gmail", "es",
            "Gonzalo Arias\nReservas y Ventas | Hotel Alameda")
ERNESTO = client("P3", style="outlook", sig="Ernesto Bianchi\nGerente Administrativo\nCooperativa Agrícola La Unión Ltda.\n"
                                            "Pergamino, Buenos Aires")
LAURA = client("P4", sig="Laura Ferrari\nSocia | Estudio Ferrari & Asociados\nTucumán 1455, piso 8 B, CABA")
FIBANEZ = client("P5", sig="Facundo Ibáñez\nSocio gerente | Turismo Glaciar\nEl Calafate, Santa Cruz")
LVIDAL = P("Lorena Vidal", "lvidal@turismoglaciar.com.ar", "gmail", "es", "Lorena Vidal\nVentas y agencias | Turismo Glaciar")
JOAQUIN = client("P6", sig="Joaquín Alfaro\nCafé Tostadero Alfaro")
CSANZ = client("P7", sig="Carolina Sanz\nResponsable de Marketing\nGimnasios Pulso")
MARCELA = client("P8", style="outlook", sig="Marcela Ortúzar\nDirectora Editorial\nEditorial Cometa S.R.L.")
BRUNO_S = client("P9", sig="Bruno Salvatierra\nCFO | Kunan Tech")
SOFIA_K = P("Sofía Arguello", "sofia@kunan.tech", "gmail", "es", "Sofía Arguello\nProduct Lead | Kunan Tech")
EZEQUIEL = P("Ezequiel Barros", "ezequiel@kunan.tech", "gmail", "es", "Ezequiel Barros\nCEO y cofundador | Kunan Tech")
MONICA = client("P10", style="outlook", sig="Mónica Duarte\nDirectora de Admisiones\nColegio Bilingüe Los Aromos")
MARTIN_E = client("P11", style="apple")
SERGIO = client("P12", style="outlook", sig="Sergio Albarracín\nGerente de Trade Marketing\nDistribuidora Norte Grande S.A.\n"
                                            "San Miguel de Tucumán")
# Foreign clients
MEGAN_S = client("X1", style="gmail", sig="Megan Holloway\nCreative Director | Northfield Outdoor Co.\nDenver, CO")
TYLER = P("Tyler Brandt", "tyler@northfieldoutdoor.com", "gmail", "en")
PAU = client("X2", sig="Pau Benlloch\nSoci | Mar Abierto Estudio\nCarrer de la Reina 41, València")
MARTA_C = P("Marta Climent", "marta@marabiertoestudio.es", "gmail", "es", "Marta Climent\nArquitecta | Mar Abierto Estudio")
# Prospects (names as the proposals have them)
ETCHART = P("Gustavo Etchart", "getchart@frigorificopampasur.com.ar", "outlook", "es",
            "Gustavo Etchart\nGerente Comercial\nFrigorífico Pampa Sur S.A. · Azul")
SOCAMPO = P("Silvia Ocampo", "socampo@tresfuentes.edu.ar", "outlook", "es",
            "Mg. Silvia Ocampo\nDirectora de la Escuela de Posgrados\nUniversidad Tres Fuentes")
PBIANCHI = P("Paula Bianchi", "paula@aloecosmetica.com.ar", "apple", "es")
GALLARDO = P("Verónica Gallardo", "vgallardo@opticamirada.com.ar", "outlook", "es",
             "Verónica Gallardo\nSocia gerente | Óptica Mirada")
LBASSI = P("Lorena Bassi", "lbassi@opticamirada.com.ar", "outlook", "es", "Lorena Bassi\nGerente de Marketing | Óptica Mirada")
FERRAN = P("Ezequiel Ferrán", "ezequiel@hostelbambu.com.ar", "gmail", "es", "Eze Ferrán\nHostel Bambú · Palermo / Puerto Iguazú")
PVICENTE = P("Paula Vicente", "paula@pastasdonvicente.com.ar", "gmail", "es",
             "Paula Vicente\nMarketing y Ventas | Pastas Don Vicente\nVilla Urquiza, CABA")
FARIAS = P("Federico Arias", "farias@bodegaloscardos.com.ar", "outlook", "es",
           "Federico Arias\nGerente Comercial\nBodega Los Cardos S.A.")
LESCANO = P("Mariana Lescano", "mlescano@patasveterinaria.com.ar", "gmail", "es",
            "M.V. Mariana Lescano\nDirectora médica | Clínica Veterinaria Patas")

# ------------------------------------------------------------------ files
_PDOC = {}
with open(os.path.join(V, "propuestas_documentos.csv"), encoding="utf-8-sig") as _f:
    for _r in csv.DictReader(_f):
        _PDOC[_r["id"]] = _r
PROP_BY_ID = {p["id"]: p for p in PROP}


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def prop_pdf(pid):
    """The proposal PDF exactly as it is in Drive."""
    rel = _PDOC[pid]["archivo"].split("Archivos - Google Drive/", 1)[1]
    return os.path.basename(rel), _read(os.path.join(DRIVE, rel))


def drive(rel):
    return os.path.basename(rel), _read(os.path.join(DRIVE, rel))


def drive_glob(pattern):
    hits = sorted(glob.glob(os.path.join(DRIVE, pattern)))
    assert len(hits) == 1, (pattern, hits)
    return os.path.basename(hits[0]), _read(hits[0])


def oc_pdf(num):
    return drive_glob(f"Contratos/Clientes/*/Ordenes de compra/{num} *.pdf")


def pesos(pid_or_amount, iva=False):
    """'$ 20.300.000 + IVA' as people write it in a mail (no cents)."""
    x = money(PROP_BY_ID[pid_or_amount]["importe_neto"]) if isinstance(pid_or_amount, str) else pid_or_amount
    return f"$ {D.num(x, 0)}" + (" + IVA" if iva else "")


def lab(*pairs):
    """lab(JULI, 'Propuestas', VALE, 'Propuestas') -> {email: [labels]}"""
    out = {}
    for i in range(0, len(pairs), 2):
        out.setdefault(pairs[i].email, []).append(pairs[i + 1])
    return out


def approval(pid, frm, req_at, ok_at, req, ok, subject=None, cc=None, att=True, ok_sig=False, extra=()):
    """Valeria's OK before a proposal over ARS 10 million goes out. The author asks (Agustina and Facundo copy
    Julieta); Valeria answers in a line or two. extra: more (frm, to, at, body) messages after the OK."""
    p = PROP_BY_ID[pid]
    t = Thread(f"CORREO-{pid}-OK", subject or f"OK propuesta {p['titulo']}", labels=lab(VALE, "Propuestas"),
               tipo="aprobacion", ref=f"{pid};{p['project']}".strip(";"),
               nota=f"Aprobación de Valeria antes del envío (más de ARS 10 millones): {pid}, neto {pesos(pid)}.")
    if cc is None:
        cc = [] if frm is JULI else [JULI]
    t.add(frm, [VALE], req_at, req, cc=cc, att=[prop_pdf(pid)] if att else [])
    t.add(VALE, [frm], ok_at, ok, cc=cc, sig=ok_sig)
    for f, to, w, body in extra:
        t.add(f, to, w, body, cc=cc)
    return t
