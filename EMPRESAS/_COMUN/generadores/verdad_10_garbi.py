"""Almacenes Garbí Distribución S.L. (10): ground truth.

Writes `10 Almacenes Garbi Distribucion - Espana/_CONTROL/verdad/*.csv|json`. Standard library + comun.py only.
Deterministic (fixed seed). The period is a parameter (P0..P1); documents in DATOS are built from these tables by
datos_10_garbi.py and the d10 package.

    python3 _COMUN/generadores/verdad_10_garbi.py [EMPRESAS root]
"""
import datetime as dt
import hashlib
import json
import os
import random
import sys
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import D, TD, money, months, add_months, month_end, write_csv, write_json, default_root, iban, next_bd  # noqa

# ------------------------------------------------------------------ parameters
P0 = D(2026, 6, 1)          # first day of the generated period
P1 = D(2026, 11, 30)        # last day
EXPORT = D(2026, 12, 7)     # day the systems are exported
SEED = 102026
Q = Decimal("0.01")
ZERO = Decimal("0")

ROOT = sys.argv[1] if len(sys.argv) > 1 else default_root(__file__)
CO = os.path.join(ROOT, "10 Almacenes Garbi Distribucion - Espana")
OUT = os.path.join(CO, "_CONTROL", "verdad")

R = random.Random(SEED)


def rr(*k):
    """Independent generator per item."""
    return random.Random(hashlib.sha1(("garbi|" + "|".join(map(str, k))).encode()).hexdigest())


def m2(x):
    return Decimal(str(x)).quantize(Q, ROUND_HALF_UP)


# Catalonia 2026 (+ Sabadell local holiday). Weekends handled by is_bd.
HOL = {D(2026, 1, 1), D(2026, 1, 6), D(2026, 4, 3), D(2026, 4, 6), D(2026, 5, 1), D(2026, 6, 24), D(2026, 8, 15),
       D(2026, 9, 7), D(2026, 9, 11), D(2026, 10, 12), D(2026, 12, 8), D(2026, 12, 25), D(2026, 12, 26),
       D(2026, 5, 25)}


def is_bd(d):
    return d.weekday() < 5 and d not in HOL


def nbd(d):
    while not is_bd(d):
        d += TD(days=1)
    return d


def add_bd(d, n):
    while n > 0:
        d += TD(days=1)
        if is_bd(d):
            n -= 1
    return d


def days(a, b):
    d = a
    while d <= b:
        yield d
        d += TD(days=1)


BDAYS = [d for d in days(P0, P1) if is_bd(d)]


# ------------------------------------------------------------------ Spanish identifiers (valid check digits)
DNI_L = "TRWAGMYFPDXBNJZSQVHLCKE"


def cif(letter, rng, prov="08"):
    """Company NIF (CIF): letter + 7 digits + control. A/B/E/H take a digit control."""
    body = prov + f"{rng.randint(0, 99999):05d}"
    s_even = sum(int(body[i]) for i in (1, 3, 5))
    s_odd = sum(sum(divmod(2 * int(body[i]), 10)) for i in (0, 2, 4, 6))
    c = (10 - (s_even + s_odd) % 10) % 10
    if letter in "ABEH":
        return f"{letter}{body}{c}"
    return f"{letter}{body}{'JABCDEFGHI'[c]}"


def dni(rng):
    n = rng.randint(30000000, 49999999)  # Catalan-range DNIs
    return f"{n:08d}{DNI_L[n % 23]}"


def nie(rng):
    p = rng.choice("XY")
    n = rng.randint(1000000, 9999999)
    return f"{p}{n:07d}{DNI_L[int(str('XYZ'.index(p)) + f'{n:07d}') % 23]}"


def _ccc_dc(digits10):
    w = [1, 2, 4, 8, 5, 10, 9, 7, 3, 6]
    r = 11 - sum(int(a) * b for a, b in zip(digits10, w)) % 11
    return {11: 0, 10: 1}.get(r, r)


def iban_es(bank, rng, branch=None):
    branch = branch or f"{rng.randint(100, 9999):04d}"
    acct = f"{rng.randint(0, 10**10 - 1):010d}"
    dc = f"{_ccc_dc('00' + bank + branch)}{_ccc_dc(acct)}"
    return iban("ES", bank + branch + dc + acct)


def oid24(r):
    return f"{r.getrandbits(96):024x}"


def ean13(body12):
    s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(body12))
    return body12 + str((10 - s % 10) % 10)


# ------------------------------------------------------------------ company and people
NIF = cif("B", rr("nif-garbi"), "65")
BANK_CODE = "1497"  # fictional entity: Banc Mediterrani d'Empreses
IBAN = iban_es(BANK_CODE, rr("iban-garbi"), "0231")
EMPRESA = {
    "legal_name": "Almacenes Garbí Distribución S.L.", "trade_name": "Garbí Home", "nif": NIF, "vat_eu": "ES" + NIF,
    "address": "Carrer del Teler 18, Polígon Industrial Can Roqueta", "postcode": "08202", "city": "Sabadell",
    "province": "Barcelona", "founded": "2009-03-16", "registry": "Registre Mercantil de Barcelona, tom 41.226, foli 88, full B-387.512",
    "email_domain": "almacenesgarbi.com", "web": "www.almacenesgarbi.com", "b2b_shop": "b2b.almacenesgarbi.com",
    "amazon_store": "Garbí Home", "amazon_merchant_token": "A2G7RB0KQ1XE4M",
    "bank": "Banc Mediterrani d'Empreses, S.A.", "bank_code": BANK_CODE, "bank_branch": "0231",
    "bank_branch_name": "Oficina 0231 Sabadell - Rambla", "iban": IBAN, "bic": "BMEDESBBXXX",
    "tpv_merchant_code": "348921075", "tpv_terminal": "001",
    "phone": "+34 937 26 41 80", "employees": 50, "currency": "EUR",
    "revenue_2025": "5.48 million EUR net (cuentas anuales 2025)",
    "period_start": P0.isoformat(), "period_end": P1.isoformat(), "export_date": EXPORT.isoformat(),
    "verifactu_since": "2026-01-02",
    "verifactu_system": {"name": "Holded", "id": "HD", "version": "4.12", "installation": "GRB-0001"},
}
DOMAIN = EMPRESA["email_domain"]


# ------------------------------------------------------------------ geography
TOWNS = [  # town, province, postcode, region, weight
    ("Sabadell", "Barcelona", "08203", "CAT", 5), ("Terrassa", "Barcelona", "08221", "CAT", 5),
    ("Manresa", "Barcelona", "08241", "CAT", 3), ("Vic", "Barcelona", "08500", "CAT", 3),
    ("Granollers", "Barcelona", "08400", "CAT", 3), ("Mataró", "Barcelona", "08301", "CAT", 3),
    ("Igualada", "Barcelona", "08700", "CAT", 2), ("Berga", "Barcelona", "08600", "CAT", 1),
    ("Vilanova i la Geltrú", "Barcelona", "08800", "CAT", 2), ("Badalona", "Barcelona", "08911", "CAT", 2),
    ("Sant Cugat del Vallès", "Barcelona", "08172", "CAT", 2), ("Rubí", "Barcelona", "08191", "CAT", 2),
    ("Barcelona", "Barcelona", "08012", "CAT", 4), ("Girona", "Girona", "17001", "CAT", 3),
    ("Figueres", "Girona", "17600", "CAT", 2), ("Olot", "Girona", "17800", "CAT", 2),
    ("Banyoles", "Girona", "17820", "CAT", 1), ("Palafrugell", "Girona", "17200", "CAT", 1),
    ("Blanes", "Girona", "17300", "CAT", 1), ("Lleida", "Lleida", "25001", "CAT", 3),
    ("Balaguer", "Lleida", "25600", "CAT", 1), ("Reus", "Tarragona", "43201", "CAT", 2),
    ("Tarragona", "Tarragona", "43001", "CAT", 2), ("Tortosa", "Tarragona", "43500", "CAT", 1),
    ("Valls", "Tarragona", "43800", "CAT", 1),
    ("València", "Valencia", "46004", "VAL", 3), ("Gandia", "Valencia", "46701", "VAL", 1),
    ("Xàtiva", "Valencia", "46800", "VAL", 1), ("Castelló de la Plana", "Castellón", "12001", "VAL", 2),
    ("Alacant", "Alicante", "03001", "VAL", 2), ("Elx", "Alicante", "03201", "VAL", 1),
    ("Zaragoza", "Zaragoza", "50001", "ARA", 3), ("Huesca", "Huesca", "22001", "ARA", 1),
    ("Teruel", "Teruel", "44001", "ARA", 1),
    ("Palma", "Illes Balears", "07001", "BAL", 2), ("Manacor", "Illes Balears", "07500", "BAL", 1),
    ("Maó", "Illes Balears", "07701", "BAL", 1),
    ("Madrid", "Madrid", "28012", "MAD", 3), ("Alcalá de Henares", "Madrid", "28801", "MAD", 1),
    ("Logroño", "La Rioja", "26001", "RES", 1), ("Pamplona", "Navarra", "31001", "RES", 1),
    ("Bilbao", "Bizkaia", "48001", "RES", 1), ("Murcia", "Murcia", "30001", "RES", 1),
    ("Valladolid", "Valladolid", "47001", "RES", 1), ("Burgos", "Burgos", "09001", "RES", 1),
    ("Albacete", "Albacete", "02001", "RES", 1), ("Santander", "Cantabria", "39001", "RES", 1),
    ("Oviedo", "Asturias", "33001", "RES", 1), ("Granada", "Granada", "18001", "RES", 1),
    ("Málaga", "Málaga", "29001", "RES", 1), ("A Coruña", "A Coruña", "15001", "RES", 1),
]
STREETS_CA = ["Carrer Major", "Carrer de Sant Pere", "Rambla", "Carrer Nou", "Passeig de la Pau", "Carrer de la Font",
              "Plaça de l'Església", "Carrer del Mercat", "Avinguda de Catalunya", "Carrer de Sant Joan", "Carrer Ample",
              "Carrer de la Riera", "Carrer del Pont", "Ronda de Ponent"]
STREETS_ES = ["Calle Mayor", "Avenida de la Constitución", "Calle San Vicente", "Calle Real", "Plaza España",
              "Calle del Carmen", "Avenida de Aragón", "Calle Nueva", "Calle Alfonso XIII", "Paseo de la Estación",
              "Calle San Antonio", "Calle del Mercado"]
FIRST_CA_M = ["Jordi", "Joan", "Pere", "Josep", "Marc", "Albert", "Xavier", "Ramon", "Lluís", "Oriol", "Jaume", "Enric",
              "Francesc", "Miquel", "Pau"]
FIRST_CA_F = ["Montserrat", "Núria", "Anna", "Laia", "Mercè", "Rosa", "Marta", "Gemma", "Carme", "Roser", "Meritxell",
              "Glòria", "Eulàlia", "Imma", "Neus"]
FIRST_ES_M = ["Antonio", "José", "Manuel", "Francisco", "Javier", "David", "Carlos", "Miguel", "Rafael", "Pedro",
              "Ángel", "Luis", "Sergio", "Alberto", "Fernando"]
FIRST_ES_F = ["María", "Carmen", "Ana", "Isabel", "Pilar", "Lucía", "Laura", "Elena", "Rocío", "Cristina", "Patricia",
              "Beatriz", "Marta", "Raquel", "Silvia"]
LAST_CA = ["Puig", "Vila", "Soler", "Ferrer", "Serra", "Pujol", "Roca", "Font", "Casas", "Riera", "Bosch", "Prat",
           "Mas", "Sala", "Camps", "Vidal", "Costa", "Planas", "Comas", "Torrent", "Rovira", "Badia", "Sabaté",
           "Grau", "Pons", "Batlle", "Codina", "Fàbregas", "Masó", "Esteve"]
LAST_ES = ["García", "Martínez", "López", "Sánchez", "Pérez", "Gómez", "Ruiz", "Hernández", "Jiménez", "Moreno",
           "Navarro", "Romero", "Alonso", "Gutiérrez", "Torres", "Domínguez", "Vázquez", "Ramos", "Gil", "Serrano",
           "Blanco", "Molina", "Ortega", "Delgado", "Castro", "Rubio", "Marín", "Sanz", "Iglesias", "Medina"]


def strip_acc(s):
    import unicodedata
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


# ------------------------------------------------------------------ products
# family, base name (es), name (ca), supplier code, cost range, pack, kg, variants
CATALOG = [
    ("CU", "Cazuela de barro {v}", "Cassola de fang {v}", "P02", (3.10, 7.40), 6, 1.4, ["14 cm", "18 cm", "22 cm", "26 cm"]),
    ("CU", "Plato llano gres {v}", "Plat pla de gres {v}", "P02", (1.85, 2.60), 12, 0.6, ["blanco", "arena", "azul"]),
    ("CU", "Taza desayuno gres 350 ml {v}", "Tassa d'esmorzar de gres 350 ml {v}", "P02", (1.40, 1.90), 12, 0.35, ["blanca", "terracota", "verde salvia"]),
    ("CU", "Bol cerámica {v}", "Bol de ceràmica {v}", "P02", (1.20, 2.20), 12, 0.3, ["12 cm", "15 cm"]),
    ("CU", "Set 3 recipientes vidrio hermético {v}", "Set 3 carmanyoles de vidre hermètiques {v}", "P04", (5.20, 7.90), 6, 1.6, ["rectangulares", "redondos"]),
    ("CU", "Botella vidrio con tapón {v}", "Ampolla de vidre amb tap {v}", "P04", (1.30, 2.10), 12, 0.45, ["0,5 L", "1 L"]),
    ("CU", "Juego 6 vasos {v}", "Joc de 6 gots {v}", "P04", (3.60, 5.10), 6, 1.8, ["sidra", "agua 300 ml", "tubo 450 ml"]),
    ("CU", "Tarro de vidrio con cierre {v}", "Pot de vidre amb tanca {v}", "P04", (1.10, 1.95), 12, 0.5, ["0,5 L", "1 L", "1,5 L"]),
    ("CU", "Sartén aluminio fundido {v}", "Paella d'alumini fos {v}", "P06", (6.80, 11.50), 4, 1.1, ["20 cm", "24 cm", "28 cm"]),
    ("CU", "Cazo inducción {v}", "Cassó inducció {v}", "P06", (5.10, 7.60), 4, 0.9, ["16 cm", "18 cm"]),
    ("CU", "Paellera esmaltada {v}", "Paella esmaltada {v}", "P06", (3.90, 9.80), 4, 1.3, ["30 cm", "36 cm", "42 cm"]),
    ("CU", "Cuchillo {v}", "Ganivet {v}", "P07", (2.40, 6.30), 6, 0.2, ["cebollero 20 cm", "pan 22 cm", "puntilla 9 cm", "santoku 18 cm"]),
    ("CU", "Tabla de cortar bambú {v}", "Tauló de tallar de bambú {v}", "P08", (2.20, 4.60), 6, 0.9, ["30x20", "38x28", "45x30"]),
    ("CU", "Set utensilios silicona {v}", "Set d'estris de silicona {v}", "P09", (4.10, 5.90), 6, 0.7, ["5 piezas", "8 piezas"]),
    ("CU", "Escurreplatos {v}", "Escorreplats {v}", "P05", (4.40, 8.20), 4, 1.2, ["acero", "plegable silicona"]),
    ("CU", "Termo acero inoxidable {v}", "Termo d'acer inoxidable {v}", "P09", (3.70, 5.80), 6, 0.4, ["500 ml", "750 ml"]),
    ("CU", "Molinillo sal y pimienta {v}", "Molinet de sal i pebre {v}", "P08", (2.60, 3.90), 6, 0.3, ["madera", "acrílico"]),
    ("TX", "Juego de sábanas percal 200 hilos {v}", "Joc de llençols percal 200 fils {v}", "P01", (11.80, 19.60), 4, 1.3, ["90 cm", "135 cm", "150 cm"]),
    ("TX", "Funda nórdica algodón {v}", "Funda nòrdica de cotó {v}", "P01", (13.20, 21.00), 4, 1.5, ["135 cm", "150 cm"]),
    ("TX", "Toalla rizo 500 g {v}", "Tovallola de rinxol 500 g {v}", "P03", (2.10, 5.40), 6, 0.45, ["lavabo 50x100", "baño 70x140", "ducha 100x150"]),
    ("TX", "Albornoz rizo {v}", "Barnús de rinxol {v}", "P03", (12.40, 14.20), 4, 1.2, ["talla M", "talla L"]),
    ("TX", "Mantel antimanchas {v}", "Estovalles antitaques {v}", "P10", (5.60, 9.40), 6, 0.6, ["140x140", "140x200", "140x250"]),
    ("TX", "Paño de cocina pack 3 {v}", "Drap de cuina pack 3 {v}", "P10", (2.30, 2.90), 12, 0.25, ["cuadros", "rayas"]),
    ("TX", "Cojín lino {v}", "Coixí de lli {v}", "P01", (4.60, 6.10), 6, 0.5, ["45x45 natural", "45x45 terracota", "30x50 gris"]),
    ("TX", "Manta sofá punto {v}", "Manta de sofà de punt {v}", "P03", (9.20, 12.80), 4, 1.1, ["130x170 crudo", "130x170 mostaza"]),
    ("TX", "Delantal algodón {v}", "Davantal de cotó {v}", "P10", (2.70, 3.30), 12, 0.2, ["liso", "rayas"]),
    ("OR", "Caja almacenaje con tapa {v}", "Caixa d'emmagatzematge amb tapa {v}", "P05", (2.80, 6.90), 6, 0.9, ["15 L", "30 L", "50 L"]),
    ("OR", "Cesta seagrass {v}", "Cistella de seagrass {v}", "P11", (4.30, 9.70), 4, 0.8, ["S", "M", "L"]),
    ("OR", "Organizador de cajones {v}", "Organitzador de calaixos {v}", "P05", (1.60, 3.20), 12, 0.25, ["4 compartimentos", "6 compartimentos"]),
    ("OR", "Perchas terciopelo pack 10 {v}", "Penjadors de vellut pack 10 {v}", "P11", (3.10, 3.60), 6, 0.6, ["negras", "beige"]),
    ("OR", "Bolsa de vacío pack 4 {v}", "Bossa de buit pack 4 {v}", "P05", (3.40, 4.80), 6, 0.5, ["mediana", "grande"]),
    ("OR", "Zapatero {v}", "Sabater {v}", "P11", (8.20, 13.40), 2, 3.2, ["4 baldas", "bambú 3 baldas"]),
    ("OR", "Cubo de basura reciclaje {v}", "Cubell d'escombraries reciclatge {v}", "P05", (9.80, 14.60), 2, 2.4, ["2x15 L", "3x10 L"]),
    ("OR", "Tendedero de aluminio {v}", "Estenedor d'alumini {v}", "P12", (11.20, 15.90), 2, 3.6, ["18 m", "ala 20 m"]),
    ("OR", "Bote cocina hermético {v}", "Pot de cuina hermètic {v}", "P05", (1.20, 2.10), 12, 0.2, ["0,8 L", "1,4 L", "2,3 L"]),
]


# ------------------------------------------------------------------ suppliers
SUPPLIERS = [
    # code, name, city, province, cp, lang, kind, terms days, contact, email local, domain, increase
    ("P01", "Tèxtils Ribes del Ter, S.L.", "Ripoll", "Girona", "17500", "ca", "mercaderia", 60, "Marta Coll i Vinyes", "comandes", "textilsribes.cat"),
    ("P02", "Ceràmica Bisbal Artesana, S.L.", "La Bisbal d'Empordà", "Girona", "17100", "ca", "mercaderia", 60, "Enric Pagès", "administracio", "bisbalartesana.cat"),
    ("P03", "Tovalloles Pirineu, S.A.", "Puigcerdà", "Girona", "17520", "ca", "mercaderia", 60, "Gemma Ribas", "factures", "tovallolespirineu.cat"),
    ("P04", "Vidres del Maresme, S.L.", "Mataró", "Barcelona", "08302", "ca", "mercaderia", 60, "Albert Puigdomènech", "comercial", "vidresmaresme.cat"),
    ("P05", "Plàstics Montcada, S.A.", "Montcada i Reixac", "Barcelona", "08110", "ca", "mercaderia", 60, "Rosa Vilaró", "admin", "plasticsmontcada.cat"),
    ("P06", "Fundiciones Menaje Ibérica, S.A.", "Ibi", "Alicante", "03440", "es", "mercaderia", 60, "Juan Carlos Verdú", "pedidos", "menajeiberica.es"),
    ("P07", "Cuchillería Albacete Tradición, S.L.", "Albacete", "Albacete", "02006", "es", "mercaderia", 60, "Rocío Martínez Alarcón", "administracion", "cuchilleriatradicion.es"),
    ("P08", "Importaciones Zhongshan Europa, S.L.", "Badalona", "Barcelona", "08918", "es", "mercaderia", 30, "Wei Chen Liu", "ventas", "zhongshaneuropa.es"),
    ("P09", "Hogar Útil Distribuciones, S.L.", "Valencia", "Valencia", "46014", "es", "mercaderia", 60, "Patricia Llorens", "facturacion", "hogarutil-dist.es"),
    ("P10", "Teixits de Cuina Bages, S.L.", "Manresa", "Barcelona", "08243", "ca", "mercaderia", 60, "Jaume Torrents", "comptabilitat", "teixitsbages.cat"),
    ("P11", "Cistelleria i Ordre Empordà, S.L.", "Figueres", "Girona", "17600", "ca", "mercaderia", 60, "Laia Sureda", "comandes", "cistelleriaemporda.cat"),
    ("P12", "Metalúrgica Hogar Navarra, S.A.", "Tudela", "Navarra", "31500", "es", "mercaderia", 60, "Iñaki Goñi", "administracion", "metalhogarnavarra.es"),
    ("P13", "Embalatges Ripollet, S.L.", "Ripollet", "Barcelona", "08291", "ca", "embalaje", 30, "Oriol Fusté", "factures", "embalatgesripollet.cat"),
    # services
    ("S01", "Inmobiliària Can Roqueta Patrimonial, S.L.", "Sabadell", "Barcelona", "08202", "ca", "alquiler", 0, "Francesc Viladomat", "gestio", "canroquetapatrimonial.cat"),
    ("S02", "Elèctrica del Vallès Comercialitzadora, S.L.", "Terrassa", "Barcelona", "08225", "ca", "suministro", 0, "Atenció al client", "factures", "electricavalles.cat"),
    ("S03", "Assessoria Laboral Sant Quirze, S.L.", "Sant Quirze del Vallès", "Barcelona", "08192", "ca", "asesoria", 15, "Pilar Ventura", "nomines", "assessoriasantquirze.cat"),
    ("S04", "Carretons Elevadors Vallès, S.L.", "Barberà del Vallès", "Barcelona", "08210", "ca", "renting", 0, "Xavier Llobet", "lloguer", "carretonsvalles.cat"),
    ("S05", "Neteges Industrials Arraona, S.L.", "Sabadell", "Barcelona", "08204", "ca", "limpieza", 30, "Carme Bertran", "factures", "netegesarraona.cat"),
    ("S06", "Telecomunicaciones Llobregat Fibra, S.L.", "Cornellà de Llobregat", "Barcelona", "08940", "es", "telecom", 0, "Atención empresas", "facturas", "llobregatfibra.es"),
    ("S07", "Seguridad Vigilancia Vallès, S.A.", "Sabadell", "Barcelona", "08205", "es", "seguridad", 0, "Departamento administración", "admin", "vigilanciavalles.es"),
    # carriers
    ("T01", "TransVallès Express, S.L.", "Barberà del Vallès", "Barcelona", "08210", "ca", "transportista", 30, "Núria Gasull", "facturacio", "transvalles.cat"),
    ("T02", "MesetaPack Envíos Urgentes, S.A.", "Getafe", "Madrid", "28906", "es", "transportista", 15, "Departamento de facturación", "facturacion", "mesetapack.es"),
    ("T03", "Xpress Llevant Paqueteria, S.L.", "Riba-roja de Túria", "Valencia", "46190", "es", "transportista", 15, "Sandra Pastor", "clientes", "xpressllevant.es"),
]
# price increases: supplier -> (date of new tariff, pct, announced?)
INCREASES = {
    "P02": (D(2026, 9, 1), Decimal("0.06"), True),     # Ceràmica Bisbal: new tariff, announced by email
    "P06": (D(2026, 10, 1), Decimal("0.045"), True),   # Menaje Ibérica: new tariff
    "P05": (D(2026, 10, 1), Decimal("0.04"), False),   # Plàstics Montcada: silent increase, no new tariff
    "P01": (D(2026, 9, 15), Decimal("0.08"), False),   # Tèxtils Ribes: silent +8% on sheets only (see trap)
}


def build_suppliers():
    out = []
    for i, s in enumerate(SUPPLIERS):
        code, name, city, prov, cp, lang, kind, terms, contact, local, dom = s
        r = rr("sup", code)
        pcode = {"Barcelona": "08", "Girona": "17", "Alicante": "03", "Albacete": "02", "Valencia": "46", "Navarra": "31",
                 "Madrid": "28"}[prov]
        letter = "A" if name.endswith("S.A.") else "B"
        street = (r.choice(["Carrer de la Indústria", "Polígon Industrial Sud", "Carrer del Comerç", "Carretera de Vic", "Carrer de la Fàbrica"])
                  if lang == "ca" else r.choice(["Calle de la Industria", "Polígono Industrial El Pla", "Avenida del Comercio", "Calle de los Artesanos"]))
        bank = r.choice(["2100", "0081", "0182", "2085", "0049", "3058"])  # codes only; banks not named
        out.append({
            "code": code, "name": name, "nif": cif(letter, r, pcode), "city": city, "province": prov, "postcode": cp,
            "address": (f"{street}, nau {r.randint(2, 24)}" if street.startswith("Pol") else f"{street}, {r.randint(2, 140)}"), "lang": lang, "kind": kind, "terms_days": terms,
            "contact": contact, "email": f"{local}@{dom}", "domain": dom, "iban": iban_es(bank, r),
            "payment": ("domiciliación" if kind in ("alquiler", "suministro", "renting", "telecom", "seguridad") or code in ("T02", "T03")
                        else "transferencia"),
            "holded_id": oid24(r),
            "account": f"4000{i + 1:04d}" if kind in ("mercaderia", "embalaje") else f"4100{i + 1:04d}",
        })
    return out


SUP = build_suppliers()
SUPD = {s["code"]: s for s in SUP}


def build_products():
    out = []
    n = 0
    for fam, es, ca, sup, (c0, c1), pack, kg, variants in CATALOG:
        k = len(variants)
        for j, v in enumerate(variants):
            n += 1
            r = rr("prod", n)
            cost = m2(Decimal(str(c0)) + (Decimal(str(c1)) - Decimal(str(c0))) * Decimal(j) / Decimal(max(1, k - 1)))
            cost = m2(cost * Decimal(str(r.uniform(0.97, 1.03))))
            b2b = m2((cost * Decimal(str(r.uniform(1.62, 1.85)))))
            b2b = (b2b * 20).to_integral_value(ROUND_HALF_UP) / 20  # 0.05 steps
            ref = f"GRB-{fam}-{1000 + n * 7:04d}"
            pvp = (b2b * Decimal("2.05")).to_integral_value(ROUND_HALF_UP) - Decimal("0.05")
            amazon = r.random() < 0.55 or fam == "OR"
            sref = {"P01": "TR", "P02": "CB", "P03": "TP", "P04": "VM", "P05": "PM", "P06": "FMI", "P07": "CAT", "P08": "ZE",
                    "P09": "HU", "P10": "TCB", "P11": "CIO", "P12": "MHN"}[sup]
            out.append({
                "ref": ref, "ean13": ean13(f"84370{(41 + n * 113) % 100000:05d}{n % 100:02d}"[:12]),
                "name_es": es.format(v=v), "name_ca": ca.format(v=v), "family": {"CU": "Cocina", "TX": "Textil hogar", "OR": "Orden y almacenaje"}[fam],
                "supplier": sup, "supplier_ref": f"{sref}-{r.randint(100, 9899):04d}", "cost_2026": cost, "price_b2b": m2(b2b),
                "pack": pack, "weight_kg": Decimal(str(kg)), "amazon": amazon,
                "asin": ("B0" + "".join(r.choice("0123456789ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(8))) if amazon else "",
                "amazon_sku": (f"GH-{ref[4:]}" if amazon else ""), "pvp_amazon": (pvp if amazon else ""),
                "ps_id_product": 300 + n,
            })
    return out


PROD = build_products()
PRODD = {p["ref"]: p for p in PROD}
AMZ_PROD = [p for p in PROD if p["amazon"]]


def cost_at(p, d, invoiced=False):
    """Supplier price for product p on date d: the 2026 tariff, raised from the increase date if any.
    P01's silent increase only hits sheets and duvet covers."""
    inc = INCREASES.get(p["supplier"])
    c = p["cost_2026"]
    if inc and d >= inc[0]:
        if p["supplier"] == "P01" and not (p["name_es"].startswith("Juego de sábanas") or p["name_es"].startswith("Funda nórdica")):
            return c
        if p["supplier"] in ("P05", "P01") and not invoiced:
            return c  # silent: the tariff Garbí holds does not change; only invoices carry the new price
        return m2(c * (1 + inc[1]))
    return c


# ------------------------------------------------------------------ people
ORG = [
    ("ga01", "Jordi Garbí Puig", "jordi"), ("ga10", "Sergi Pujol", "sergi"), ("ga02", "Montserrat Vidal", "montserrat"),
    ("ga03", "Núria Ferrer", "nuria"), ("ga09", "Elena Font", "elena"), ("ga04", "Pau Soler", "pau"),
    ("ga05", "Laura Serra", "laura"), ("ga11", "Carla Riera", "carla"), ("ga07", "Anna Martí", "anna"),
    ("ga06", "Marc Roca", "marc"), ("ga08", "Xavier Bosch", "xavier"),
]
UNNAMED = [("ga12", "Oriol Camps", "Comercial B2B (equipo de Carla)"), ("ga13", "Ivet Sala", "Atención al cliente"),
           ("ga14", "David Ruiz", "Administración (equipo de Núria)"), ("ga15", "Txell Grau", "Marketplace (equipo de Laura)"),
           ("ga16", "Rubén Ortega", "Jefe de turno almacén")]

# ------------------------------------------------------------------ customers (shops)
SHOP_PREFIX_CA = ["Ferreteria", "Parament de la Llar", "Basar", "Drogueria", "La Botiga de", "Casa", "Llar i Cuina", "Cal"]
SHOP_PREFIX_ES = ["Ferretería", "Bazar", "Menaje", "Droguería", "Hogar y Cocina", "Textil Hogar", "Casa", "La Tienda de"]


def phone_es(r, region):
    pre = {"CAT": ["93", "93", "972", "973", "977", "6"], "VAL": ["96", "6"], "ARA": ["976", "6"], "BAL": ["971", "6"],
           "MAD": ["91", "6"]}.get(region, ["9", "6"])
    p = r.choice(pre)
    n = p + "".join(str(r.randint(0, 9)) for _ in range(9 - len(p)))
    if p == "6":
        n = "6" + n[1:]
    return f"+34 {n[:3]} {n[3:5]} {n[5:7]} {n[7:]}"


def build_customers():
    out = []
    weights = [t[4] for t in TOWNS]
    used = set()
    for i in range(1, 151):
        r = rr("cli", i)
        town = r.choices(TOWNS, weights)[0]
        city, prov, cp, region, _ = town
        cat = region in ("CAT", "BAL") or (region == "VAL" and r.random() < 0.3)
        sl = r.random() < 0.42
        if cat:
            f, l1, l2 = r.choice(FIRST_CA_M + FIRST_CA_F), r.choice(LAST_CA), r.choice(LAST_CA + LAST_ES)
            pref = r.choice(SHOP_PREFIX_CA)
        else:
            f, l1, l2 = r.choice(FIRST_ES_M + FIRST_ES_F), r.choice(LAST_ES), r.choice(LAST_ES)
            pref = r.choice(SHOP_PREFIX_ES)
        if pref in ("Cal",):
            trade = f"Cal {f}"
        elif pref in ("Casa",):
            trade = f"Casa {l1}"
        elif pref.startswith("La Botiga") or pref.startswith("La Tienda"):
            trade = f"{pref} {r.choice(['la Plaça', 'la Rambla', 'l Mercat', 'Sant Jordi', 'la Vila']) if cat else r.choice(['la Plaza', 'Mercado', 'la Estación', 'San Juan'])}".replace("de l M", "del M").replace("de la Plaza", "de la Plaza")
        elif r.random() < 0.5:
            trade = f"{pref} {l1}"
        else:
            trade = f"{pref} {city.split()[0] if len(city) < 12 else l1}"
        key = trade + city
        if key in used:
            trade = f"{trade} {l2}"
        used.add(key)
        street = r.choice(STREETS_CA if cat else STREETS_ES)
        addr = f"{street}, {r.randint(1, 120)}" + ("" if r.random() < 0.6 else f", baixos" if cat else ", bajo")
        if sl:
            legal = f"{trade.replace('La Botiga de ', '').replace('La Tienda de ', '')} {r.choice(['S.L.', 'S.L.', 'S.L.U.', 'S.L.'])}"
            nif = cif("B", r, cp[:2])
            owner = f"{f} {l1} {l2}"
            re = False
        else:
            legal = f"{f} {l1} {l2}"
            nif = dni(r) if r.random() < 0.93 else nie(r)
            owner = legal
            re = True
        mail_local = strip_acc(trade.lower()).replace(" ", "").replace("'", "").replace(".", "")[:20]
        email = r.choice([f"{mail_local}@gmail.com", f"{mail_local}@gmail.com", f"info@{mail_local}.com",
                          f"{strip_acc(f.lower())}.{strip_acc(l1.lower())}@hotmail.com", f"botiga@{mail_local}.cat" if cat else f"tienda@{mail_local}.es"])
        size = r.choices(["S", "M", "L"], [5, 4, 1])[0]
        pay = r.choices(["tarjeta", "transferencia", "credito30"], [4, 3, 3])[0]
        out.append({
            "code": f"C{i:03d}", "trade_name": trade, "legal_name": legal, "nif": nif, "type": "sociedad" if sl else "autonomo",
            "recargo_equivalencia": re, "owner": owner, "address": addr, "postcode": cp[:3] + f"{int(cp[3:]) + r.randint(0, 9):02d}"[-2:],
            "city": city, "province": prov, "region": region, "lang": "ca" if cat else "es", "email": email,
            "phone": phone_es(r, region),
            "size": size, "payment": pay, "account_manager": r.choice(["ga11", "ga11", "ga12"]),
            "ps_id_customer": 120 + i * 3 + r.randint(0, 2), "holded_id": oid24(r),
            "account": f"4300{i:04d}", "since": D(r.randint(2012, 2025), r.randint(1, 12), r.randint(1, 28)).isoformat(),
            "key_account": False, "active": True, "bank_payer": "",
        })
    # key accounts (chains) — orders typed in PrestaShop back office from their purchase orders
    keys = [("K01", "Llar Plus", "Cadena Llar Plus, S.L.", "Granollers", "Barcelona", "08401", "CAT", "ca", "compres@llarplus.cat"),
            ("K02", "Hogarama Bazares", "Hogarama Bazares, S.L.", "Paterna", "Valencia", "46980", "VAL", "es", "compras@hogarama.es"),
            ("K03", "Ferreterías del Ebro", "Ferreterías Unidas del Ebro, S. Coop.", "Zaragoza", "Zaragoza", "50014", "ARA", "es", "central@ferreteriasebro.es")]
    for j, (code, trade, legal, city, prov, cp, region, lang, email) in enumerate(keys):
        r = rr("key", code)
        out.append({
            "code": code, "trade_name": trade, "legal_name": legal, "nif": cif("F" if "Coop" in legal else "B", r, cp[:2]) if "Coop" not in legal else cif("F", r, cp[:2]),
            "type": "sociedad", "recargo_equivalencia": False, "owner": "", "address": r.choice(STREETS_CA if lang == "ca" else STREETS_ES) + f", {r.randint(10, 90)}, nave {r.randint(1, 12)}",
            "postcode": cp, "city": city, "province": prov, "region": region, "lang": lang, "email": email,
            "phone": phone_es(r, region), "size": "K", "payment": "credito60", "account_manager": "ga11",
            "ps_id_customer": 40 + j, "holded_id": oid24(r), "account": f"4309{j + 1:04d}",
            "since": D(2016 + j * 2, 3 + j, 1).isoformat(), "key_account": True, "active": True, "bank_payer": "",
        })
    return out


CLI = build_customers()
CLID = {c["code"]: c for c in CLI}
# Traps on customer identity
CLID["C017"]["bank_payer"] = "personal"     # pays from the owner's personal account
CLID["C044"]["legal_name"] = CLID["C044"]["legal_name"]  # (holded name differs, see holded_name)
for c in CLI:
    c["holded_name"] = c["legal_name"].upper() if c["type"] == "sociedad" else c["legal_name"]
    c["ps_company"] = c["trade_name"]
# a shop that is an S.L. but Holded has the RE flag on (trap RE-1) and an autonomo with RE switched off (trap RE-2)
TRAP_RE_WRONG_ON = next(c["code"] for c in CLI if c["type"] == "sociedad" and not c["key_account"] and c["size"] != "S")
TRAP_RE_OFF = next(c["code"] for c in CLI if c["type"] == "autonomo" and c["size"] == "M" and c["payment"] == "transferencia")
TRAP_RE_OFF_FROM = D(2026, 7, 13)


# ------------------------------------------------------------------ helpers for orders
def ps_reference(r):
    return "".join(r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(9))


def amazon_id(r):
    return f"40{r.randint(2, 8)}-{r.randint(1000000, 9999999)}-{r.randint(1000000, 9999999)}"


def tod(r, h0=8, h1=20):
    return dt.time(r.randint(h0, h1 - 1), r.randint(0, 59), r.randint(0, 59))


# ------------------------------------------------------------------ B2B orders (PrestaShop)
def gen_b2b():
    orders, lines = [], []
    oid = 24813
    used_refs = set()
    for c in CLI:
        r = rr("b2b-cli", c["code"])
        if c["key_account"]:
            interval, val = (4, 7), (5200, 9800)
        else:
            interval = {"S": (22, 40), "M": (14, 26), "L": (8, 15)}[c["size"]]
            val = {"S": (520, 1300), "M": (1200, 2900), "L": (2600, 5200)}[c["size"]]
        d = add_bd(P0, r.randint(0, interval[1]))
        if c["code"] in ("C063", "C098", "C121"):   # three shops that stopped ordering in summer
            stop = D(2026, 8, 1)
        else:
            stop = P1
        while d <= min(P1, stop):
            dd_ = d
            if not is_bd(dd_) and r.random() < 0.7:
                dd_ = nbd(dd_)
            if dd_ > P1:
                break
            seas = Decimal("1.0") + (Decimal("0.35") if dd_.month in (10, 11) else ZERO) - (Decimal("0.25") if dd_.month == 8 else ZERO)
            target = Decimal(r.uniform(*val)) * seas
            orders.append({"_cli": c["code"], "_date": dd_, "_target": target, "_r": r.random()})
            d = add_bd(d, r.randint(*interval))
    orders.sort(key=lambda o: (o["_date"], o["_cli"]))
    out = []
    for o in orders:
        r = rr("b2b-order", o["_cli"], o["_date"])
        c = CLID[o["_cli"]]
        ref = ps_reference(r)
        while ref in used_refs:
            ref = ps_reference(r)
        used_refs.add(ref)
        t = dt.datetime.combine(o["_date"], tod(r, 7, 21))
        total, ls = ZERO, []
        prods = r.sample(PROD, k=min(len(PROD), 40))
        for p in prods:
            if total >= o["_target"] and ls:
                break
            packs = r.choices([1, 1, 1, 2, 2, 3, 4], k=1)[0]
            if c["key_account"]:
                packs *= r.choice([2, 3, 4])
            q = p["pack"] * packs
            price = p["price_b2b"]
            disc = Decimal("0.05") if c["key_account"] else ZERO
            ls.append({"ref": p["ref"], "qty": q, "unit_price": price, "discount": disc})
            total += m2(price * q * (1 - disc))
        net = sum(m2(l["unit_price"] * l["qty"] * (1 - l["discount"])) for l in ls)
        shipping = ZERO if net >= 300 else Decimal("12.00")
        oid += 1
        state_payment = {"tarjeta": "Redsys (tarjeta)", "transferencia": "Transferencia bancaria",
                         "credito30": "Pago aplazado 30 días", "credito60": "Pago aplazado 60 días"}[c["payment"]]
        o2 = {"id_order": oid, "reference": ref, "customer": c["code"], "date_add": t, "payment": state_payment,
              "net_products": net, "shipping": shipping, "employee": "ga11" if c["key_account"] else "",
              "customer_po": (f"{'LP' if c['code'] == 'K01' else 'PO' if c['code'] == 'K02' else 'FUE'}-{2600 + oid % 997}" if c["key_account"] else ""),
              "lines": ls}
        out.append(o2)
    for i, o in enumerate(out):
        for n, l in enumerate(o["lines"], 1):
            lines.append({"id_order": o["id_order"], "line": n, **l})
    return out


B2B = gen_b2b()
B2BD = {o["id_order"]: o for o in B2B}


# ------------------------------------------------------------------ Amazon orders
def gen_amazon():
    out = []
    used = set()
    pop = AMZ_PROD
    wts = [3 if p["family"] == "Orden y almacenaje" else 2 if "Sartén" in p["name_es"] or "recipientes" in p["name_es"] else 1 for p in pop]
    for d in days(P0, P1):
        r = rr("amz-day", d)
        base = 27 if d.weekday() < 5 else 33
        if d.month == 11:
            base = int(base * 1.35)
        if D(2026, 11, 23) <= d <= D(2026, 11, 30):
            base = int(base * 2.1)
        if d.month == 8:
            base = int(base * 0.85)
        n = max(5, int(r.gauss(base, base ** 0.5)))
        for k in range(n):
            ro = rr("amz", d, k)
            aid = amazon_id(ro)
            while aid in used:
                aid = amazon_id(ro)
            used.add(aid)
            t = dt.datetime.combine(d, tod(ro, 0, 24))
            items = []
            for p in ro.choices(pop, wts, k=1 if ro.random() < 0.86 else 2):
                if any(i["ref"] == p["ref"] for i in items):
                    continue
                items.append({"ref": p["ref"], "qty": 1 if ro.random() < 0.9 else 2, "price": p["pvp_amazon"]})
            gross = sum(i["price"] * i["qty"] for i in items)
            ship = Decimal("3.99") if gross < 25 and ro.random() < 0.6 else ZERO
            town = ro.choices(TOWNS + [("Sevilla", "Sevilla", "41003", "RES", 2), ("Madrid", "Madrid", "28045", "MAD", 6),
                                       ("Barcelona", "Barcelona", "08025", "CAT", 4)],
                              [t_[4] for t_ in TOWNS] + [2, 6, 4])[0]
            out.append({"order_id": aid, "purchase": t, "items": items, "shipping_price": ship, "city": town[0],
                        "province": town[1], "postcode": town[2][:3] + f"{ro.randint(0, 40):02d}", "business": ro.random() < 0.03,
                        "_r": ro.random(), "_r2": ro.random(), "_r3": ro.random()})
    out.sort(key=lambda o: o["purchase"])
    return out


AMZ = gen_amazon()


# ------------------------------------------------------------------ carriers and tariffs
TARIFF = {
    "T01": {"name": "TransVallès", "fuel": Decimal("0.04"), "bands": [(3, Decimal("9.80")), (8, Decimal("16.50")), (999, Decimal("38.00"))], "unit": "bultos"},
    "T02": {"name": "MesetaPack", "fuel": Decimal("0.06"), "bands": [(2, Decimal("4.10")), (5, Decimal("4.95")), (10, Decimal("6.40")), (20, Decimal("9.20"))],
            "extra_kg": Decimal("0.42"), "baleares": Decimal("2.10"), "unit": "kg"},
    "T03": {"name": "Xpress Llevant", "fuel": Decimal("0.05"), "bands": [(2, Decimal("3.55")), (5, Decimal("4.30")), (10, Decimal("5.80")), (20, Decimal("8.40"))],
            "extra_kg": Decimal("0.38"), "baleares": Decimal("2.30"), "unit": "kg"},
}


def carrier_price(car, kg, bultos, province):
    t = TARIFF[car]
    if t["unit"] == "bultos":
        base = next(p for lim, p in t["bands"] if bultos <= lim)
    else:
        if kg <= 20:
            base = next(p for lim, p in t["bands"] if kg <= lim)
        else:
            base = t["bands"][-1][1] + t["extra_kg"] * (kg - 20).to_integral_value(rounding="ROUND_CEILING")
        if province == "Illes Balears":
            base = m2(base * t["baleares"])
    fuel = m2(base * t["fuel"])
    return base, fuel


TRACK_N = defaultdict(int)


def tracking(car, d, r):
    TRACK_N[car] += 1
    if car == "T01":
        return f"TV26{TRACK_N[car] + 40210:06d}"
    if car == "T02":
        return f"MSP{d:%y%m}{r.randint(10000000, 99999999)}"
    return f"XLL{r.randint(1000000000, 9999999999)}"


# ------------------------------------------------------------------ build everything: orders -> shipments -> invoices
INVOICES = []        # issued invoices (Verifactu)
INV_LINES = []
SHIPMENTS = []
EVENTS = []
FACTS = []           # hechos for traps


def ev(date, kind, desc, ref="", trap=""):
    EVENTS.append({"fecha": date.isoformat() if isinstance(date, dt.date) else date, "tipo": kind, "descripcion": desc,
                   "referencia": ref, "trampa": trap})


SER = {"F": 821, "FS": 5313, "R": 35, "RS": 112}


def next_num(serie):
    n = SER[serie]
    SER[serie] += 1
    if serie == "F":
        return f"F2026-{n:04d}"
    if serie == "FS":
        return f"FS2026-{n:05d}"
    if serie == "R":
        return f"R2026-{n:03d}"
    return f"RS2026-{n:03d}"


def add_invoice(serie, tipo, date, tm, customer, origin, order_ref, lines, re_on, rect_of=None, note="", trap="",
                f3_of=None, rect_kind=""):
    """lines: list of dicts ref, desc, qty, unit_price (net, or gross for simplified), discount. Returns invoice dict."""
    num = next_num(serie)
    simplified = tipo in ("F2", "R5")
    base = ZERO
    rows = []
    for n, l in enumerate(lines, 1):
        if simplified:
            gross = m2(l["unit_price"] * l["qty"])
            net = m2(gross / Decimal("1.21"))
        else:
            net = m2(l["unit_price"] * l["qty"] * (1 - l.get("discount", ZERO)))
        base += net
        rows.append({"invoice": num, "line": n, "ref": l["ref"], "description": l["desc"], "qty": l["qty"],
                     "unit_price": l["unit_price"], "discount": l.get("discount", ZERO), "net": net})
    if simplified:
        total = sum(m2(l["unit_price"] * l["qty"]) for l in lines)
        vat = total - base
        recargo = ZERO
    else:
        vat = m2(base * Decimal("0.21"))
        recargo = m2(base * Decimal("0.052")) if re_on else ZERO
        total = base + vat + recargo
    inv = {"number": num, "series": serie, "type": tipo, "date": date, "time": tm, "customer": customer, "origin": origin,
           "order_ref": order_ref, "base": base, "vat_rate": Decimal("21"), "vat": vat,
           "re_rate": Decimal("5.2") if (re_on and not simplified) else ZERO, "re": recargo, "total": total,
           "rectifies": rect_of or "", "rect_kind": rect_kind, "replaces_simplified": f3_of or "", "note": note, "trap": trap,
           "status": "emitida"}
    INVOICES.append(inv)
    INV_LINES.extend(rows)
    return inv


def ship_b2b():
    """Shipping and invoicing for PrestaShop orders, with cancellations and the B2B traps."""
    cancelled = set()
    for o in B2B:
        r = rr("ship-b2b", o["id_order"])
        c = CLID[o["customer"]]
        o["states"] = []
        o["cancelled"] = False
        t0 = o["date_add"]
        if c["payment"] == "tarjeta":
            o["states"].append(("Pago aceptado", t0 + TD(minutes=1)))
            paid_at = t0
        elif c["payment"] == "transferencia":
            o["states"].append(("En espera de pago por transferencia bancaria", t0))
            lag = r.choice([0, 1, 1, 1, 2, 2, 3])
            pd_ = add_bd(t0.date(), lag) if lag else t0.date()
            paid_at = dt.datetime.combine(pd_, dt.time(10, r.randint(0, 59)))
            o["states"].append(("Pago aceptado", dt.datetime.combine(add_bd(pd_, 0) if lag == 0 else pd_, dt.time(11, r.randint(0, 59)))))
        else:
            o["states"].append(("Crédito aprobado (pago aplazado)", t0 + TD(minutes=r.randint(20, 300))))
            paid_at = None
        o["paid_at"] = paid_at
        if r.random() < 0.018 and o["date_add"].date() < D(2026, 11, 20):
            o["cancelled"] = True
            cd = o["states"][-1][1] + TD(hours=r.randint(2, 30))
            o["states"].append(("Cancelado", cd))
            o["cancel_date"] = cd.date()
            cancelled.add(o["id_order"])
            continue
        base_day = (paid_at.date() if paid_at else t0.date())
        sd = add_bd(base_day, r.choice([1, 1, 1, 2, 2, 3]))
        if sd > P1:
            o["states"].append(("Preparación en curso", dt.datetime.combine(min(add_bd(base_day, 0), P1), dt.time(9, 15))))
            o["shipped"] = None
            continue
        o["states"].append(("Preparación en curso", dt.datetime.combine(add_bd(sd, -1) if add_bd(sd, -1) >= base_day else base_day, dt.time(8, r.randint(5, 50)))))
        kg = sum(PRODD[l["ref"]]["weight_kg"] * l["qty"] for l in o["lines"])
        bultos = max(1, int((sum(l["qty"] / PRODD[l["ref"]]["pack"] for l in o["lines"])) / 2.5 + 0.99))
        car = "T01" if c["region"] == "CAT" else "T02"
        pallet = car == "T01" and (bultos > 8)
        tr = tracking(car, sd, r)
        base, fuel = carrier_price(car, kg, bultos if not pallet else 999, c["province"])
        deliv = add_bd(sd, 1 if car == "T01" else r.choice([1, 2, 2, 3]) + (2 if c["province"] == "Illes Balears" else 0))
        sh = {"shipment": f"ENV-{sd:%y%m%d}-{len(SHIPMENTS) + 1:05d}", "carrier": car, "tracking": tr, "channel": "B2B",
              "order": o["reference"], "id_order": o["id_order"], "pickup_date": sd, "bultos": bultos, "kg": m2(kg),
              "pallet": pallet, "postcode": c["postcode"], "city": c["city"], "province": c["province"],
              "consignee": c["trade_name"], "price": base, "fuel": fuel, "status": "entregado" if deliv <= P1 else "en tránsito",
              "delivered": deliv if deliv <= EXPORT else "", "picked_up": True, "label_voided": False}
        SHIPMENTS.append(sh)
        o["shipped"] = sd
        o["tracking"] = tr
        o["carrier"] = car
        o["states"].append(("Enviado", dt.datetime.combine(sd, dt.time(r.randint(15, 18), r.randint(0, 59)))))
        if deliv <= P1:
            o["states"].append(("Entregado", dt.datetime.combine(deliv, dt.time(r.randint(9, 19), r.randint(0, 59)))))
        # invoice at shipping (Holded connector)
        re_on = c["recargo_equivalencia"]
        if c["code"] == TRAP_RE_WRONG_ON:
            re_on = True
        if c["code"] == TRAP_RE_OFF and sd >= TRAP_RE_OFF_FROM:
            re_on = False
        lines_ = [{"ref": l["ref"], "desc": PRODD[l["ref"]]["name_es"], "qty": l["qty"], "unit_price": l["unit_price"],
                   "discount": l["discount"]} for l in o["lines"]]
        if o["shipping"]:
            lines_.append({"ref": "PORTES", "desc": "Portes", "qty": 1, "unit_price": o["shipping"], "discount": ZERO})
        o["invoice"] = None
        o["_lines_inv"] = lines_
        o["_re_on"] = re_on
    return cancelled


def ship_amazon():
    """Merchant-fulfilled Amazon orders: label and pickup, shipment confirmation, simplified invoice."""
    for o in AMZ:
        r = rr("ship-amz", o["order_id"])
        d0 = o["purchase"].date()
        o["status"] = "Shipped"
        o["cancel_before_ship"] = o["_r"] < 0.012
        if o["cancel_before_ship"]:
            o["status"] = "Cancelled"
            o["shipped"] = None
            continue
        sd = add_bd(d0, 1) if o["purchase"].hour >= 13 or not is_bd(d0) else nbd(d0)
        if sd > P1:
            o["status"] = "Unshipped"
            o["shipped"] = None
            continue
        car = "T02" if sd < D(2026, 9, 1) else "T03"
        kg = sum(PRODD[i["ref"]]["weight_kg"] * i["qty"] for i in o["items"]) + Decimal("0.15")
        tr = tracking(car, sd, r)
        base, fuel = carrier_price(car, kg, 1, o["province"])
        deliv = add_bd(sd, r.choice([1, 1, 2, 2, 3]) + (2 if o["province"] == "Illes Balears" else 0))
        SHIPMENTS.append({"shipment": f"ENV-{sd:%y%m%d}-{len(SHIPMENTS) + 1:05d}", "carrier": car, "tracking": tr,
                          "channel": "Amazon", "order": o["order_id"], "id_order": "", "pickup_date": sd, "bultos": 1,
                          "kg": m2(kg), "pallet": False, "postcode": o["postcode"], "city": o["city"], "province": o["province"],
                          "consignee": "Cliente Amazon", "price": base, "fuel": fuel,
                          "status": "entregado" if deliv <= P1 else "en tránsito", "delivered": deliv if deliv <= EXPORT else "",
                          "picked_up": True, "label_voided": False})
        o["shipped"] = sd
        o["tracking"] = tr
        o["carrier"] = car
        o["delivered"] = deliv


ship_b2b()
ship_amazon()

# ---- Amazon traps
amz_shipped = [o for o in AMZ if o["shipped"]]
# T-A1: shipped but the shipment confirmation never reached Amazon -> order auto-cancelled, never paid
_win = sorted([o for o in amz_shipped if D(2026, 7, 6) <= o["shipped"] <= D(2026, 10, 30)], key=lambda o: o["_r2"])[:7]
A_UNCONFIRMED = sorted(_win, key=lambda o: o["purchase"])
for o in A_UNCONFIRMED:
    o["status"] = "Cancelled"
    o["auto_cancel"] = True
# T-A2: connector re-sync on 14/09/2026 creates a second simplified invoice for 4 orders
A_DOUBLE = sorted(sorted([o for o in amz_shipped if o["shipped"] in (D(2026, 9, 10), D(2026, 9, 11)) and not o.get("auto_cancel")],
                          key=lambda o: o["_r3"])[:4], key=lambda o: o["purchase"])
# refunds: ~3.5% of shipped orders
for o in amz_shipped:
    o["refund"] = None
    if o.get("auto_cancel"):
        continue
    rr_ = rr("refund", o["order_id"])
    if rr_.random() < 0.036 and o["shipped"] <= D(2026, 11, 6):
        partial = rr_.random() < 0.25
        it = o["items"][0]
        amt = m2(it["price"] * it["qty"] * (Decimal("0.5") if partial else 1))
        o["refund"] = {"date": min(add_bd(o["shipped"], rr_.randint(4, 18)), D(2026, 11, 25)), "amount": amt,
                       "ref": it["ref"], "qty": it["qty"], "partial": partial,
                       "reason": rr_.choice(["CustomerReturn", "CustomerReturn", "Damaged", "NotAsDescribed", "CustomerReturn"])}
# T-A3: refunds without a credit note (Oct-Nov, Laura's team stopped issuing them while Txell was off)
A_REFUND_NO_RECT = [o for o in amz_shipped if o["refund"] and D(2026, 10, 19) <= o["refund"]["date"] <= D(2026, 11, 13)][:9]
NO_RECT_IDS = {o["order_id"] for o in A_REFUND_NO_RECT}
# T-A4: an A-to-z claim granted on an order delivered (Amazon refunds and debits Garbí), with a credit note
# (kept as a normal refund with reason 'A-to-z Guarantee Claim' on the first Oct refund not in NO_RECT)
for o in amz_shipped:
    if o["refund"] and o["order_id"] not in NO_RECT_IDS and o["refund"]["date"].month == 10:
        o["refund"]["reason"] = "A-to-z Guarantee Claim"
        A_TOZ = o
        break

# ---- B2B traps
b2b_shipped = [o for o in B2B if o.get("shipped")]
# T-B1: order shipped but never invoiced (connector error: missing NIF after the customer edited the address)
B_NOINV = next(o for o in b2b_shipped if o["shipped"].month == 10 and CLID[o["customer"]]["payment"] == "credito30"
               and CLID[o["customer"]]["type"] == "autonomo" and o["customer"] not in (TRAP_RE_OFF,) and o["net_products"] > 900)
# T-B2: order invoiced twice: connector + a manual invoice by Núria
B_DOUBLE = next(o for o in b2b_shipped if o["shipped"].month == 8 and CLID[o["customer"]]["payment"] == "credito30"
                and o["customer"] != B_NOINV["customer"] and o["net_products"] > 1200)
# T-B3: invoice rejected by the AEAT (NIF not in the census): kept as 'Aceptada con errores' then corrected
B_NIFERR = next(o for o in b2b_shipped if o["shipped"].month == 7 and CLID[o["customer"]]["type"] == "autonomo" and CLID[o["customer"]]["nif"][0] in "XY") \
    if any(o for o in b2b_shipped if o["shipped"].month == 7 and CLID[o["customer"]]["nif"][0] in "XY") else None

# ---- issue invoices in time order (chain)
issue = []
for o in B2B:
    if o.get("shipped") and o is not B_NOINV:
        r = rr("inv-time", o["id_order"])
        issue.append((dt.datetime.combine(o["shipped"], dt.time(r.randint(16, 19), r.randint(0, 59), r.randint(0, 59))), "B2B", o))
for o in AMZ:
    if o.get("shipped"):
        r = rr("inv-time", o["order_id"])
        issue.append((dt.datetime.combine(o["shipped"], dt.time(r.randint(17, 21), r.randint(0, 59), r.randint(0, 59))), "AMZ", o))
        if o in A_DOUBLE:
            issue.append((dt.datetime(2026, 9, 14, 10, r.randint(2, 9), r.randint(0, 59)), "AMZ2", o))
        if o["refund"] and o["order_id"] not in NO_RECT_IDS:
            issue.append((dt.datetime.combine(add_bd(o["refund"]["date"], r.choice([0, 1, 2])), dt.time(r.randint(9, 13), r.randint(0, 59))), "AMZR", o))
issue.append((dt.datetime(2026, 8, 24, 12, 41, 7), "B2B-MANUAL", B_DOUBLE))
# B2B returns (damaged goods / wrong items): ~12 credit notes
B_RETURNS = []
for o in b2b_shipped:
    r = rr("b2b-ret", o["id_order"])
    if r.random() < 0.013 and o["shipped"] <= D(2026, 11, 16) and o is not B_NOINV:
        l = r.choice(o["lines"])
        q = max(1, l["qty"] // r.choice([2, 3, 4, 6]))
        B_RETURNS.append((o, l, q, r.choice(["Rotura en transporte", "Error de preparación (referencia equivocada)", "Defecto de fabricación"])))
        issue.append((dt.datetime.combine(add_bd(o["shipped"], r.randint(5, 12)), dt.time(10, r.randint(0, 59))), "B2BR", (o, l, q)))
# F3: Amazon business buyers ask for a full invoice in replacement of the simplified one
AMZ_F3 = [o for o in AMZ if o.get("shipped") and o["business"] and o["order_id"] not in NO_RECT_IDS and not o.get("auto_cancel")][:26]
for o in AMZ_F3:
    r = rr("f3", o["order_id"])
    issue.append((dt.datetime.combine(add_bd(o["shipped"], r.randint(2, 6)), dt.time(9, r.randint(0, 59))), "AMZF3", o))
# manual invoices: re-billed transport for a key account, sale of end-of-line stock to an outlet
MANUAL_EXTRA = [
    (dt.datetime(2026, 7, 31, 13, 5, 22), "K02", [("PORTES-ESP", "Portes urgentes pedidos julio (3 envíos fuera de ruta)", 1, Decimal("186.00"))], "Refacturación de portes"),
    (dt.datetime(2026, 9, 30, 12, 18, 40), "K01", [("MARKETING", "Participación en folleto Llar Plus otoño 2026", 1, Decimal("1250.00"))], ""),
    (dt.datetime(2026, 11, 27, 11, 2, 9), "K03", [("PORTES-ESP", "Portes palets campaña Navidad (2 expediciones)", 1, Decimal("142.00"))], "Refacturación de portes"),
]
OUTLET = {"code": "C900", "trade_name": "Stocks i Oportunitats", "legal_name": "Stocks i Oportunitats Vallès, S.L.",
          "nif": cif("B", rr("outlet"), "08"), "type": "sociedad", "recargo_equivalencia": False, "owner": "",
          "address": "Carrer de Sant Ferran 40, nau 3", "postcode": "08191", "city": "Rubí", "province": "Barcelona",
          "region": "CAT", "lang": "ca", "email": "compres@stocksioportunitats.cat", "phone": "+34 936 97 12 40", "size": "M",
          "payment": "transferencia", "account_manager": "ga11", "ps_id_customer": "", "holded_id": "6c9e01a77d3b5e20f1c4d8a2",
          "account": "43009900", "since": "2026-10-05", "key_account": False, "active": True, "bank_payer": "",
          "holded_name": "STOCKS I OPORTUNITATS VALLES SL", "ps_company": ""}
CLI.append(OUTLET)
CLID["C900"] = OUTLET
MANUAL_EXTRA.append((dt.datetime(2026, 10, 9, 16, 30, 5), "C900",
                     [(p["ref"], p["name_es"] + " (fin de serie)", p["pack"] * 10, m2(p["cost_2026"] * Decimal("0.9")))
                      for p in PROD if p["name_es"].startswith("Delantal") or p["name_es"].startswith("Molinillo")], "Liquidación de fin de serie"))
for tm, code, ls, note in MANUAL_EXTRA:
    issue.append((tm, "MANUAL", (code, ls, note)))
issue.sort(key=lambda x: (x[0], str(x[1])))

AMZ_INV = defaultdict(list)
B2B_INV = defaultdict(list)
for tm, kind, o in issue:
    if kind == "B2B":
        inv = add_invoice("F", "F1", tm.date(), tm.time(), o["customer"], "PrestaShop", o["reference"], o["_lines_inv"], o["_re_on"],
                          trap=("RE-1" if o["customer"] == TRAP_RE_WRONG_ON else "RE-2" if (o["customer"] == TRAP_RE_OFF and tm.date() >= TRAP_RE_OFF_FROM) else ""))
        o["invoice"] = inv["number"]
        B2B_INV[o["reference"]].append(inv["number"])
        if B_NIFERR is not None and o is B_NIFERR:
            inv["status"] = "aceptada con errores"
            inv["trap"] = "VF-NIF"
        if o is B_DOUBLE:
            inv["trap"] = "B-DOBLE"
    elif kind == "B2B-MANUAL":
        inv = add_invoice("F", "F1", tm.date(), tm.time(), o["customer"], "Holded (manual)", o["customer_po"] or "", o["_lines_inv"], o["_re_on"],
                          note=f"Pedido web {o['reference']}", trap="B-DOBLE")
        B2B_INV[o["reference"]].append(inv["number"])
    elif kind == "B2BR":
        oo, l, q = o
        orig = oo["invoice"]
        inv = add_invoice("R", "R1", tm.date(), tm.time(), oo["customer"], "Holded (manual)", oo["reference"],
                          [{"ref": l["ref"], "desc": PRODD[l["ref"]]["name_es"], "qty": -q, "unit_price": l["unit_price"], "discount": l["discount"]}],
                          oo["_re_on"], rect_of=orig, rect_kind="I", note="Devolución")
    elif kind in ("AMZ", "AMZ2"):
        lines_ = [{"ref": i["ref"], "desc": PRODD[i["ref"]]["name_es"], "qty": i["qty"], "unit_price": i["price"]} for i in o["items"]]
        if o["shipping_price"]:
            lines_.append({"ref": "ENVIO", "desc": "Gastos de envío", "qty": 1, "unit_price": o["shipping_price"]})
        inv = add_invoice("FS", "F2", tm.date(), tm.time(), "AMAZON", "Amazon (conector)", o["order_id"], lines_, False,
                          trap=("A-DOBLE" if o in A_DOUBLE else "A-SINCOBRO" if o.get("auto_cancel") else ""))
        AMZ_INV[o["order_id"]].append(inv["number"])
    elif kind == "AMZR":
        rf = o["refund"]
        p = PRODD[rf["ref"]]
        unit = m2(rf["amount"] / rf["qty"])
        inv = add_invoice("RS", "R5", tm.date(), tm.time(), "AMAZON", "Amazon (conector)", o["order_id"],
                          [{"ref": rf["ref"], "desc": p["name_es"] + (" (reembolso parcial)" if rf["partial"] else ""), "qty": -rf["qty"], "unit_price": unit}],
                          False, rect_of=AMZ_INV[o["order_id"]][0], rect_kind="I", note="Reembolso Amazon")
        rf["credit_note"] = inv["number"]
    elif kind == "AMZF3":
        lines_ = [{"ref": i["ref"], "desc": PRODD[i["ref"]]["name_es"], "qty": i["qty"], "unit_price": m2(i["price"] / Decimal("1.21")), "discount": ZERO}
                  for i in o["items"]]
        if o["shipping_price"]:
            lines_.append({"ref": "ENVIO", "desc": "Gastos de envío", "qty": 1, "unit_price": m2(o["shipping_price"] / Decimal("1.21")), "discount": ZERO})
        inv = add_invoice("F", "F3", tm.date(), tm.time(), f"AMZB-{o['order_id']}", "Holded (manual)", o["order_id"], lines_, False,
                          f3_of=AMZ_INV[o["order_id"]][0], note="Factura completa en sustitución de la simplificada")
        AMZ_INV[o["order_id"]].append(inv["number"])
        o["f3"] = inv["number"]
    elif kind == "MANUAL":
        code, ls, note = o
        inv = add_invoice("F", "F1", tm.date(), tm.time(), code, "Holded (manual)", "",
                          [{"ref": a, "desc": b, "qty": q, "unit_price": pr, "discount": ZERO} for a, b, q, pr in ls], False, note=note)

INVD = {i["number"]: i for i in INVOICES}

# Amazon business buyers (F3): fictional companies
AMZB = {}
for o in AMZ_F3:
    r = rr("amzb", o["order_id"])
    nm = r.choice(["Reformes", "Apartaments", "Hostal", "Interiorisme", "Casa Rural", "Gestoría", "Clínica Dental", "Oficina"]) + " " + \
        r.choice(LAST_CA + LAST_ES) + (" S.L." if r.random() < 0.6 else "")
    AMZB[f"AMZB-{o['order_id']}"] = {"name": nm, "nif": cif("B", r, o["postcode"][:2]) if nm.endswith("S.L.") else dni(r),
                                     "city": o["city"], "postcode": o["postcode"], "province": o["province"]}


# ------------------------------------------------------------------ Verifactu registry (chain of hashes)
TZ_OFF = lambda d: "+02:00" if D(2026, 3, 29) <= d < D(2026, 10, 25) else "+01:00"  # noqa: E731
PREV = {"num": "RS2026-111", "date": "29-05-2026", "hash": hashlib.sha256(b"garbi-verifactu-may-2026-last-record").hexdigest().upper()}
VF_REC = []


def vf_amount(x):
    return f"{x:.2f}"


def build_verifactu():
    prev = dict(PREV)
    n = 0
    for inv in sorted(INVOICES, key=lambda i: (i["date"], i["time"], i["number"])):
        n += 1
        ts = dt.datetime.combine(inv["date"], inv["time"]) + TD(seconds=rr("vfts", inv["number"]).randint(1, 9))
        tss = ts.strftime("%Y-%m-%dT%H:%M:%S") + TZ_OFF(inv["date"])
        cuota = inv["vat"] + inv["re"]
        s = (f"IDEmisorFactura={NIF}&NumSerieFactura={inv['number']}&FechaExpedicionFactura={inv['date']:%d-%m-%Y}"
             f"&TipoFactura={inv['type']}&CuotaTotal={vf_amount(cuota)}&ImporteTotal={vf_amount(inv['total'])}"
             f"&Huella={prev['hash']}&FechaHoraHusoGenRegistro={tss}")
        hh = hashlib.sha256(s.encode("utf-8")).hexdigest().upper()
        rec = {"n": n, "invoice": inv["number"], "type": inv["type"], "date": inv["date"], "generated": tss, "cuota_total": cuota,
               "importe_total": inv["total"], "prev_invoice": prev["num"], "prev_date": prev["date"], "prev_hash": prev["hash"],
               "hash": hh, "aeat_status": "Correcto" if inv["status"] == "emitida" else "AceptadoConErrores",
               "aeat_error": ("1104 - El NIF del destinatario no está identificado en el censo de la AEAT" if inv["status"] != "emitida" else ""),
               "csv_aeat": "A-" + hashlib.sha1(hh.encode()).hexdigest()[:14].upper()}
        inv["hash"] = hh
        inv["vf_generated"] = tss
        inv["vf_prev_hash"] = prev["hash"]
        inv["vf_prev"] = prev["num"]
        VF_REC.append(rec)
        prev = {"num": inv["number"], "date": f"{inv['date']:%d-%m-%Y}", "hash": hh}


build_verifactu()

# ------------------------------------------------------------------ carrier traps on shipments
# T-C1: MesetaPack August: 6 labels printed for B2B orders cancelled before pickup; never left, but billed
voided = []
for o in AMZ:
    if o["cancel_before_ship"] and o["purchase"].month == 8 and len(voided) < 6:
        r = rr("void", o["order_id"])
        d = nbd(o["purchase"].date())
        kg = sum(PRODD[i["ref"]]["weight_kg"] * i["qty"] for i in o["items"]) + Decimal("0.15")
        base, fuel = carrier_price("T02", kg, 1, o["province"])
        tr = tracking("T02", d, r)
        o["voided_label"] = tr
        voided.append({"shipment": f"ENV-{d:%y%m%d}-V{len(voided) + 1:03d}", "carrier": "T02", "tracking": tr, "channel": "Amazon",
                       "order": o["order_id"], "id_order": "", "pickup_date": d, "bultos": 1, "kg": m2(kg),
                       "pallet": False, "postcode": o["postcode"], "city": o["city"], "province": o["province"],
                       "consignee": "Cliente Amazon", "price": base, "fuel": fuel, "status": "anulada",
                       "delivered": "", "picked_up": False, "label_voided": True})
SHIPMENTS.extend(voided)
SHIPMENTS.sort(key=lambda s: (s["pickup_date"], s["carrier"], s["shipment"]))

# manifests: one per carrier and pickup day
MANIF = {}
for s in SHIPMENTS:
    if not s["picked_up"]:
        s["manifest"] = ""
        continue
    k = (s["carrier"], s["pickup_date"])
    if k not in MANIF:
        pre = {"T01": "MR-TV", "T02": "MAN-MP", "T03": "XL-REC"}[s["carrier"]]
        MANIF[k] = f"{pre}-{s['pickup_date']:%Y%m%d}"
    s["manifest"] = MANIF[k]

# ------------------------------------------------------------------ carrier invoices (monthly, with per-shipment detail)
CINV, CINV_LINES = [], []


def carrier_invoices():
    by = defaultdict(list)
    for s in SHIPMENTS:
        by[(s["carrier"], s["pickup_date"].year, s["pickup_date"].month)].append(s)
    nums = {"T01": 1870, "T02": 61204, "T03": 9811}
    for (car, y, m), ships in sorted(by.items()):
        r = rr("cinv", car, y, m)
        idate = nbd(D(y, m, 1) + TD(days=31)).replace(day=1)
        idate = add_bd(month_end(y, m), {"T01": 2, "T02": 1, "T03": 3}[car])
        num = {"T01": f"FV-{y % 100}/{nums[car]:05d}", "T02": f"MP{y}{nums[car]:07d}", "T03": f"XL-{y}-{nums[car]:05d}"}[car]
        nums[car] += r.randint(1, 3) if car == "T01" else r.randint(40, 90)
        lines = []
        for s in ships:
            lines.append({"tracking": s["tracking"], "date": s["pickup_date"], "postcode": s["postcode"], "city": s["city"],
                          "bultos": s["bultos"], "kg": s["kg"], "base": s["price"], "fuel": s["fuel"], "ref_client": s["order"],
                          "trap": "C-ANULADA" if s["label_voided"] else ""})
        # T-C2: TransVallès October bills one shipment twice
        if car == "T01" and m == 10:
            dup = dict(lines[len(lines) // 2])
            dup["trap"] = "C-DUPLICADO"
            lines.insert(len(lines) // 2 + 1, dup)
        # T-C3: Xpress Llevant November bills 3 shipments of another customer
        if car == "T03" and m == 11:
            for k in range(3):
                rk = rr("foreign", k)
                d = add_bd(D(2026, 11, 9), k * 4)
                lines.append({"tracking": f"XLL{rk.randint(1000000000, 9999999999)}", "date": d, "postcode": rk.choice(["46980", "03690", "12530"]),
                              "city": rk.choice(["Paterna", "Sant Vicent del Raspeig", "Burriana"]), "bultos": 1,
                              "kg": Decimal(str(round(rk.uniform(1.2, 8.5), 2))), "base": Decimal("4.30"), "fuel": Decimal("0.22"),
                              "ref_client": rk.choice(["", "PED-88213", "WEB-55120"]), "trap": "C-AJENO"})
            lines.sort(key=lambda l: l["date"])
        base = sum(l["base"] for l in lines)
        fuel = sum(l["fuel"] for l in lines)
        sub = base + fuel
        vat = m2(sub * Decimal("0.21"))
        inv = {"number": num, "carrier": car, "date": idate, "month": f"{y}-{m:02d}", "shipments": len(lines), "base": base,
               "fuel": fuel, "subtotal": sub, "vat": vat, "total": sub + vat,
               "due": idate + TD(days=SUPD[car]["terms_days"]),
               "trap": ";".join(sorted({l["trap"] for l in lines if l["trap"]}))}
        CINV.append(inv)
        for n, l in enumerate(lines, 1):
            CINV_LINES.append({"invoice": num, "carrier": car, "line": n, **l})


carrier_invoices()

# ------------------------------------------------------------------ purchases: purchase orders and supplier invoices
PO, PO_LINES, SINV, SINV_LINES = [], [], [], []


def purchases():
    sold = defaultdict(lambda: defaultdict(int))  # supplier -> (ref) -> qty by week
    for o in B2B:
        if o.get("shipped"):
            for l in o["lines"]:
                sold[(PRODD[l["ref"]]["supplier"], o["shipped"].isocalendar()[1])][l["ref"]] += l["qty"]
    for o in AMZ:
        if o.get("shipped"):
            for i in o["items"]:
                sold[(PRODD[i["ref"]]["supplier"], o["shipped"].isocalendar()[1])][i["ref"]] += i["qty"]
    po_n = 412
    sinv_counter = defaultdict(lambda: 0)
    for s in SUP:
        if s["kind"] != "mercaderia":
            continue
        r = rr("po-sup", s["code"])
        every = r.choice([3, 4, 4, 5])
        wk = 23 + r.randint(0, every - 1)
        while wk <= 48:
            d = nbd(D.fromisocalendar(2026, wk, r.choice([1, 2, 3])))
            if d > D(2026, 11, 24):
                break
            need = defaultdict(int)
            for w in range(wk, wk + every):
                for ref, q in sold[(s["code"], w)].items():
                    need[ref] += q
            items = []
            for ref, q in sorted(need.items()):
                p = PRODD[ref]
                packs = max(1, -(-int(q * 1.1) // p["pack"]))
                items.append((ref, packs * p["pack"]))
            if not items:
                wk += every
                continue
            po_n += 1
            pon = f"PC-2026-{po_n:04d}"
            deliv = add_bd(d, r.choice([4, 5, 6, 8, 10]) if s["code"] != "P08" else r.choice([12, 15]))
            po_lines = []
            for ref, q in items:
                p = PRODD[ref]
                price = cost_at(p, d)  # price on Garbí's tariff (what Xavier types in the order)
                po_lines.append({"po": pon, "ref": ref, "supplier_ref": p["supplier_ref"], "qty": q, "unit_price": price,
                                 "net": m2(price * q)})
            PO.append({"po": pon, "supplier": s["code"], "date": d, "expected": deliv, "created_by": "ga08",
                       "net": sum(l["net"] for l in po_lines), "lines": len(po_lines)})
            PO_LINES.extend(po_lines)
            # supplier invoice for this PO
            idate = deliv if s["code"] not in ("P08",) else add_bd(deliv, -2)
            sinv_counter[s["code"]] += 1
            k = sinv_counter[s["code"]]
            num = {"P01": f"2026/{310 + k * 7:04d}", "P02": f"F26-{150 + k * 11}", "P03": f"FA{2026}{520 + k * 13:05d}",
                   "P04": f"V-{6120 + k * 17}", "P05": f"26.{1400 + k * 23}", "P06": f"A26/{8800 + k * 61:06d}",
                   "P07": f"{440 + k * 9}/26", "P08": f"ZE2026{3300 + k * 29}", "P09": f"HU-26-{2210 + k * 37}",
                   "P10": f"T{2026}-{180 + k * 5:04d}", "P11": f"{2026}{75 + k * 3:04d}", "P12": f"MHN/{26}/{1200 + k * 19}"}[s["code"]]
            lines = []
            trap = ""
            for pl in po_lines:
                p = PRODD[pl["ref"]]
                price = cost_at(p, idate, invoiced=True)
                if s["code"] in ("P02", "P06") and INCREASES[s["code"]][0] <= idate and d < INCREASES[s["code"]][0]:
                    price = pl["unit_price"]  # orders placed before the new tariff keep the old price
                vat_rate = Decimal("21")
                tt = ""
                if price != pl["unit_price"]:
                    tt = "S-SUBIDA-SIN-AVISO"
                lines.append({"invoice": num, "supplier": s["code"], "ref": pl["ref"], "supplier_ref": p["supplier_ref"],
                              "desc": p["name_ca"] if s["lang"] == "ca" else p["name_es"], "qty": pl["qty"], "unit_price": price,
                              "vat_rate": vat_rate, "net": m2(price * pl["qty"]), "po_price": pl["unit_price"], "trap": tt})
            SINV.append({"number": num, "supplier": s["code"], "date": idate, "po": pon, "lines": lines})
            wk += every
    # traps on supplier invoices
    def find(sup, month):
        return next(i for i in SINV if i["supplier"] == sup and i["date"].month == month)
    # S-IVA: Vidres del Maresme bills two lines at 10% VAT (in Catalan)
    v = find("P04", 9)
    for l in v["lines"][:2]:
        l["vat_rate"] = Decimal("10")
        l["trap"] = "S-IVA10"
    # S-PRECIO: Cistelleria Empordà bills two lines above the PO price (not a tariff change: an error)
    c = find("P11", 7)
    for l in c["lines"][:2]:
        l["unit_price"] = m2(l["po_price"] * Decimal("1.12"))
        l["net"] = m2(l["unit_price"] * l["qty"])
        l["trap"] = "S-PRECIO-PEDIDO"
    # S-QTY: Teixits Bages invoices more units than ordered/delivered on one line
    t = find("P10", 10)
    t["lines"][0]["qty"] += 12
    t["lines"][0]["net"] = m2(t["lines"][0]["unit_price"] * t["lines"][0]["qty"])
    t["lines"][0]["trap"] = "S-CANTIDAD"
    for i in SINV:
        i["base"] = sum(l["net"] for l in i["lines"])
        i["vat"] = sum(m2(l["net"] * l["vat_rate"] / 100) for l in i["lines"])
        i["total"] = i["base"] + i["vat"]
        i["due"] = i["date"] + TD(days=SUPD[i["supplier"]]["terms_days"])
        i["trap"] = ";".join(sorted({l["trap"] for l in i["lines"] if l["trap"]}))
        for n, l in enumerate(i["lines"], 1):
            l["line"] = n
            SINV_LINES.append(l)
    # S-DUP: Plàstics Montcada sends the same invoice twice (resent as reminder); booked twice in Holded and paid twice
    dup = find("P05", 8)
    dup["booked_twice"] = True


purchases()

# service and packaging invoices (monthly)
SERV = []


def services():
    for (y, m) in months(P0.year, P0.month, P1.year, P1.month):
        r = rr("serv", y, m)
        me = month_end(y, m)
        def add(code, num, d, lines, irpf=ZERO, due=None):
            base = sum(a for _, a in lines)
            vat = m2(base * Decimal("0.21"))
            ret = m2(base * irpf)
            SERV.append({"number": num, "supplier": code, "date": d, "month": f"{y}-{m:02d}", "concept": lines[0][0],
                         "lines": lines, "base": base, "vat": vat, "irpf": ret, "total": base + vat - ret,
                         "due": due or d})
        add("S01", f"LL-{y}-{m:02d}", D(y, m, 1), [(f"Lloguer nau industrial Carrer del Teler 18 - {['gener','febrer','març','abril','maig','juny','juliol','agost','setembre','octubre','novembre','desembre'][m-1]} {y}", Decimal("14800.00"))],
            irpf=Decimal("0.19"), due=nbd(D(y, m, 5)))
        kwh = r.randint(14200, 19800) + (2500 if m in (7, 8) else 0)
        add("S02", f"EV{y}{m:02d}{r.randint(100000, 999999)}", add_bd(me, 6), [(f"Subministrament elèctric {m:02d}/{y} ({kwh} kWh)", m2(Decimal(kwh) * Decimal("0.1385") + Decimal("312.40")))],
            due=add_bd(me, 16))
        add("S03", f"{y}/{m:02d}{r.randint(10, 99)}", add_bd(me, 2), [(f"Gestió laboral i nòmines {m:02d}/{y} (52 treballadors)", Decimal("1185.00"))], due=add_bd(me, 17))
        add("S04", f"R-{y}{m:02d}-0331", D(y, m, 1), [("Renting 4 carretons elevadors i 2 transpaletes elèctriques", Decimal("2140.00"))], due=nbd(D(y, m, 10)))
        add("S05", f"NI-{y}-{m:02d}{r.randint(10, 99)}", me if is_bd(me) else add_bd(me, -1), [("Neteja nau i oficines", Decimal("1460.00"))], due=add_bd(me, 22))
        add("S06", f"LF{y}{m:02d}{r.randint(10000, 99999)}", D(y, m, 1), [("Fibra 1 Gb + centralita virtual + 14 líneas móviles", Decimal("486.30"))], due=nbd(D(y, m, 8)))
        add("S07", f"SV/{y}/{r.randint(1000, 9999)}", D(y, m, 1), [("Conexión central receptora de alarmas y mantenimiento CCTV", Decimal("214.00"))], due=nbd(D(y, m, 6)))
        boxes = r.randint(5200, 7800) + (2400 if m == 11 else 0)
        add("P13", f"ER{y % 100}-{m:02d}{r.randint(100, 999)}", add_bd(me, -2), [(f"Caixes de cartró i precinte ({boxes} u.)", m2(Decimal(boxes) * Decimal("0.38")))], due=add_bd(me, 28))


services()

# ------------------------------------------------------------------ opening balances (31/05/2026)
OPEN = []


def openings():
    r = rr("open")
    credit = [c for c in CLI if c["payment"] in ("credito30", "credito60") and c["code"] != "C900"]
    n = 420
    for c in credit:
        k = 2 if c["key_account"] else 1
        for j in range(k):
            d = add_bd(D(2026, 4, 20), r.randint(0, 28)) if c["payment"] == "credito60" else add_bd(D(2026, 5, 4), r.randint(0, 19))
            base = m2(Decimal(r.uniform(700, 3200 if not c["key_account"] else 8200)))
            tot = base + m2(base * Decimal("0.21")) + (m2(base * Decimal("0.052")) if c["recargo_equivalencia"] else ZERO)
            n += 1
            OPEN.append({"kind": "cliente", "party": c["code"], "document": f"F2026-{n:04d}", "date": d, "total": tot,
                         "due": d + TD(days=60 if c["payment"] == "credito60" else 30)})
    for s in SUP:
        if s["kind"] in ("mercaderia",):
            for j in range(2):
                d = add_bd(D(2026, 4, 8), r.randint(0, 36))
                base = m2(Decimal(r.uniform(2500, 9500)))
                OPEN.append({"kind": "proveedor", "party": s["code"], "document": f"(abril-mayo) {s['code']}-{j + 1}", "date": d,
                             "total": base + m2(base * Decimal("0.21")), "due": d + TD(days=s["terms_days"])})
    # Amazon settlement deposited in June for May sales, carriers of May
    OPEN.append({"kind": "amazon", "party": "AMAZON", "document": "Liquidación 15/05-29/05/2026", "date": D(2026, 5, 29),
                 "total": Decimal("5218.44"), "due": D(2026, 6, 2)})
    for car, amt in (("T01", Decimal("6311.20")), ("T02", Decimal("8104.66"))):
        OPEN.append({"kind": "proveedor", "party": car, "document": f"Factura mayo {car}", "date": D(2026, 6, 2), "total": amt,
                     "due": D(2026, 6, 2) + TD(days=SUPD[car]["terms_days"])})


openings()
OPENIDS = [o["document"] for o in OPEN if o["kind"] == "cliente"]
SER["F"] = SER["F"]  # numbering of June invoices continues after the opening ones (F2026-0821 onwards)

# ------------------------------------------------------------------ Amazon settlements
SETTLE = []
SROWS = []


def settlements():
    starts = [D(2026, 5, 29) + TD(days=14 * k) for k in range(14)]
    sid = 11873402561
    for st in starts:
        en = st + TD(days=14)
        if en > P1:
            break
        r = rr("settle", st)
        sid += r.randint(110000, 190000)
        rows = []
        for o in AMZ:
            if not o.get("shipped") or o.get("auto_cancel"):
                continue
            if st <= o["shipped"] < en:
                pdt = dt.datetime.combine(o["shipped"], dt.time(rr("pt", o["order_id"]).randint(16, 22), rr("pt2", o["order_id"]).randint(0, 59)))
                for i in o["items"]:
                    p = PRODD[i["ref"]]
                    gross = m2(i["price"] * i["qty"])
                    comm = max(m2(gross * Decimal("0.15")), Decimal("0.30"))
                    dst = m2(comm * Decimal("0.03"))
                    oic = str(rr("oic", o["order_id"], i["ref"]).randint(10**13, 10**14 - 1))
                    base = {"transaction-type": "Order", "order-id": o["order_id"], "merchant-order-id": "", "adjustment-id": "",
                            "shipment-id": "D" + oic[:9], "marketplace-name": "Amazon.es", "fulfillment-id": "MFN", "posted": pdt,
                            "order-item-code": oic, "sku": p["amazon_sku"], "qty": i["qty"]}
                    rows.append({**base, "amount-type": "ItemPrice", "amount-description": "Principal", "amount": gross})
                    rows.append({**base, "amount-type": "ItemFees", "amount-description": "Commission", "amount": -comm})
                    rows.append({**base, "amount-type": "ItemFees", "amount-description": "DigitalServicesFee", "amount": -dst})
                if o["shipping_price"]:
                    rows.append({**base, "amount-type": "ItemPrice", "amount-description": "Shipping", "amount": o["shipping_price"]})
            rf = o.get("refund")
            if rf and st <= rf["date"] < en:
                p = PRODD[rf["ref"]]
                comm = max(m2(rf["amount"] * Decimal("0.15")), Decimal("0.30"))
                rc = min(m2(comm * Decimal("0.20")), Decimal("5.00"))
                pdt = dt.datetime.combine(rf["date"], dt.time(rr("rt", o["order_id"]).randint(8, 20), 12))
                adj = str(rr("adj", o["order_id"]).randint(10**13, 10**14 - 1))
                base = {"transaction-type": "Refund", "order-id": o["order_id"], "merchant-order-id": "", "adjustment-id": "A" + adj[:12],
                        "shipment-id": "", "marketplace-name": "Amazon.es", "fulfillment-id": "MFN", "posted": pdt,
                        "order-item-code": "", "sku": p["amazon_sku"], "qty": ""}
                rows.append({**base, "amount-type": "ItemPrice", "amount-description": "Principal", "amount": -rf["amount"]})
                rows.append({**base, "amount-type": "ItemFees", "amount-description": "Commission", "amount": comm})
                rows.append({**base, "amount-type": "ItemFees", "amount-description": "RefundCommission", "amount": -rc})
                if rf["reason"] == "A-to-z Guarantee Claim":
                    for rw in rows[-3:]:
                        rw["transaction-type"] = "Chargeback Refund" if False else "A-to-z Guarantee Claim"
                rf["settlement"] = sid
        # monthly subscription and advertising
        for d in days(st, en - TD(days=1)):
            if d.day == 1:
                rows.append({"transaction-type": "other-transaction", "order-id": "", "merchant-order-id": "", "adjustment-id": "",
                             "shipment-id": "", "marketplace-name": "Amazon.es", "fulfillment-id": "", "posted": dt.datetime.combine(d, dt.time(6, 2)),
                             "order-item-code": "", "sku": "", "qty": "", "amount-type": "other-transaction",
                             "amount-description": "Subscription Fee", "amount": Decimal("-39.00")})
            if d.weekday() == 0:
                amt = m2(Decimal(rr("ads", d).uniform(180, 340)) * (Decimal("1.8") if d.month == 11 else 1))
                rows.append({"transaction-type": "other-transaction", "order-id": "", "merchant-order-id": "", "adjustment-id": "",
                             "shipment-id": "", "marketplace-name": "Amazon.es", "fulfillment-id": "", "posted": dt.datetime.combine(d, dt.time(4, 31)),
                             "order-item-code": "", "sku": "", "qty": "", "amount-type": "Cost of Advertising",
                             "amount-description": "TransactionTotalAmount", "amount": -amt})
        total = sum(rw["amount"] for rw in rows)
        dep = add_bd(en - TD(days=1), 1)
        for rw in rows:
            rw["settlement-id"] = sid
        SETTLE.append({"settlement_id": sid, "start": st, "end": en, "deposit_date": dep, "total": total,
                       "orders": len({rw["order-id"] for rw in rows if rw["transaction-type"] == "Order"}), "rows": len(rows)})
        SROWS.extend(rows)
        for o in AMZ:
            if o.get("shipped") and not o.get("auto_cancel") and st <= o["shipped"] < en:
                o["settlement"] = sid


settlements()
OPEN_SETTLEMENT = {"start": D(2026, 11, 27), "end": D(2026, 12, 11)}

# ------------------------------------------------------------------ TPV (card payments of B2B orders)
TPV = []
TPV_LIQ = []
TPV_RATE = Decimal("0.0040")
TPV_RATE_APPLIED_FROM = (D(2026, 9, 1), Decimal("0.0060"))


def tpv():
    for o in B2B:
        if CLID[o["customer"]]["payment"] != "tarjeta":
            continue
        r = rr("tpv", o["id_order"])
        total = o["net_products"] + o["shipping"]
        c = CLID[o["customer"]]
        re_ = c["recargo_equivalencia"] or c["code"] == TRAP_RE_WRONG_ON
        if c["code"] == TRAP_RE_OFF and o["date_add"].date() >= TRAP_RE_OFF_FROM:
            re_ = False
        gross = m2(total * Decimal("1.21")) + (m2(total * Decimal("0.052")) if re_ else ZERO)
        # the card is charged the order total; the invoice total is computed line by line (same within 1-2 cents)
        d = o["date_add"]
        card = r.choice(["VISA", "VISA", "MASTERCARD", "MASTERCARD", "VISA EMPRESA", "MC BUSINESS"])
        TPV.append({"op": f"{r.randint(100000, 999999)}", "datetime": d + TD(seconds=40), "order": o["reference"], "id_order": o["id_order"],
                    "amount": gross, "card": card,
                    "pan": f"{'4' if 'VISA' in card else '5'}{r.randint(100, 999)} **** **** {r.randint(1000, 9999)}", "auth": f"{r.randint(100000, 999999)}",
                    "type": "Venta"})
        if o["cancelled"]:
            TPV.append({"op": f"{r.randint(100000, 999999)}", "datetime": dt.datetime.combine(o["cancel_date"], dt.time(12, 30)),
                        "order": o["reference"], "id_order": o["id_order"], "amount": -gross, "card": TPV[-1]["card"], "pan": TPV[-1]["pan"],
                        "auth": "", "type": "Devolución"})
    TPV.sort(key=lambda t: t["datetime"])
    by = defaultdict(list)
    for t in TPV:
        by[t["datetime"].date()].append(t)
    for d, ops in sorted(by.items()):
        rate = TPV_RATE_APPLIED_FROM[1] if d >= TPV_RATE_APPLIED_FROM[0] else TPV_RATE
        gross = sum(t["amount"] for t in ops)
        comm_app = sum(max(m2(abs(t["amount"]) * rate), Decimal("0.05")) for t in ops if t["type"] == "Venta")
        comm_ctr = sum(max(m2(abs(t["amount"]) * TPV_RATE), Decimal("0.05")) for t in ops if t["type"] == "Venta")
        for t in ops:
            t["commission"] = max(m2(abs(t["amount"]) * rate), Decimal("0.05")) if t["type"] == "Venta" else ZERO
            t["commission_contract"] = max(m2(abs(t["amount"]) * TPV_RATE), Decimal("0.05")) if t["type"] == "Venta" else ZERO
        val = add_bd(d, 1)
        TPV_LIQ.append({"date": d, "value_date": val, "operations": len(ops), "gross": gross, "commission": comm_app,
                        "commission_contract": comm_ctr, "net": gross - comm_app, "rate_applied": rate})


tpv()

# ------------------------------------------------------------------ collections (B2B transfers), payments, bank
BANK = []
COBROS = []
PAGOS = []


def bank(d, amt, comun, propio, concept, ref1="", ref2="", link="", extra=""):
    BANK.append({"date": d, "value": d, "amount": amt, "comun": comun, "propio": propio, "concept": concept,
                 "ref1": ref1, "ref2": ref2, "link": link, "extra": extra})


def cobros_b2b():
    for o in B2B:
        c = CLID[o["customer"]]
        if c["payment"] == "transferencia" and o.get("paid_at") and not (o["cancelled"] and o["paid_at"] is None):
            r = rr("cob", o["id_order"])
            gross = m2((o["net_products"] + o["shipping"]) * Decimal("1.21"))
            re_ = c["recargo_equivalencia"] or c["code"] == TRAP_RE_WRONG_ON
            if c["code"] == TRAP_RE_OFF and o["date_add"].date() >= TRAP_RE_OFF_FROM:
                re_ = False
            if re_:
                gross += m2((o["net_products"] + o["shipping"]) * Decimal("0.052"))
            d = o["paid_at"].date()
            if d > P1:
                continue
            concept = r.choice([f"PEDIDO {o['reference']}", f"{o['reference']}", f"Pedido {o['reference']} {c['trade_name']}",
                                f"COMANDA {o['reference']}", f"pago pedido web {o['reference']}"])
            payer = c["owner"].upper() if (c["bank_payer"] == "personal" or c["type"] == "autonomo") else c["legal_name"].upper()
            COBROS.append({"date": d, "customer": c["code"], "payer": payer, "amount": gross, "channel": "transferencia anticipada",
                           "concept": concept, "documents": o["reference"], "kind": "pedido"})
            if o["cancelled"]:
                PAGOS.append({"date": add_bd(o["cancel_date"], 1), "party": c["code"], "amount": gross, "channel": "transferencia",
                              "concept": f"DEVOLUCION PEDIDO {o['reference']}", "documents": o["reference"], "kind": "devolucion_cliente"})
    # credit customers: pay invoices by transfer around the due date (some late, some never)
    by_c = defaultdict(list)
    for inv in INVOICES:
        if inv["series"] in ("F", "R") and inv["customer"] in CLID and CLID[inv["customer"]]["payment"] in ("credito30", "credito60", "transferencia") \
                and inv["origin"] != "PrestaShop" or (inv["series"] in ("F", "R") and inv["customer"] in CLID and CLID[inv["customer"]]["payment"] in ("credito30", "credito60")):
            by_c[inv["customer"]].append(inv)
    for code, invs in by_c.items():
        c = CLID[code]
        r = rr("cred", code)
        late = r.random() < 0.18
        for inv in sorted(invs, key=lambda i: i["number"]):
            if inv["series"] == "R":
                continue
            days_ = 60 if c["payment"] == "credito60" else 30
            if c["payment"] == "transferencia":
                days_ = 15
            due = inv["date"] + TD(days=days_)
            inv["due"] = due
            pay = add_bd(due, r.randint(-2, 3) + (r.randint(12, 35) if late else 0))
            if code == "C900":
                pay = D(2026, 10, 23)
            if inv["trap"] == "B-DOBLE" and inv["origin"] == "Holded (manual)":
                continue  # the duplicate is never paid: it sits open in Holded
            # T-COB: three credit customers stop paying from September
            if code in STOP_PAYERS and inv["date"] >= STOP_FROM:
                continue
            if pay > P1:
                continue
            credits = [x for x in invs if x["series"] == "R" and x["rectifies"] == inv["number"]]
            amt = inv["total"] + sum(x["total"] for x in credits)
            COBROS.append({"date": pay, "customer": code, "payer": (c["owner"].upper() if c["bank_payer"] == "personal" else c["holded_name"]),
                           "amount": amt, "channel": "transferencia", "concept": inv["number"], "documents": "|".join([inv["number"]] + [x["number"] for x in credits]),
                           "kind": "factura"})
    # opening receivables
    for op in OPEN:
        if op["kind"] == "cliente":
            c = CLID[op["party"]]
            pay = add_bd(op["due"], rr("opc", op["document"]).randint(-1, 6))
            if pay < P0:
                pay = add_bd(P0, rr("opc2", op["document"]).randint(0, 8))
            COBROS.append({"date": pay, "customer": c["code"], "payer": c["holded_name"], "amount": op["total"], "channel": "transferencia",
                           "concept": op["document"], "documents": op["document"], "kind": "saldo_inicial"})


STOP_PAYERS = [c["code"] for c in CLI if c["payment"] == "credito30" and c["size"] in ("M", "L")][3:6]
STOP_FROM = D(2026, 8, 10)
cobros_b2b()

# group transfers: some shops pay two invoices in one transfer (merge consecutive same-day same-customer)
_merged = []
for cb in sorted(COBROS, key=lambda x: (x["date"], x["customer"], x["concept"])):
    if _merged and _merged[-1]["customer"] == cb["customer"] and _merged[-1]["date"] == cb["date"] and cb["kind"] == "factura" and _merged[-1]["kind"] == "factura":
        _merged[-1]["amount"] += cb["amount"]
        _merged[-1]["documents"] += "|" + cb["documents"]
        _merged[-1]["concept"] += " " + cb["concept"]
    else:
        _merged.append(dict(cb))
COBROS = _merged
for i, cb in enumerate(COBROS, 1):
    cb["id"] = f"COB-{i:04d}"


def supplier_payments():
    docs = []
    for i in SINV:
        docs.append(("mercaderia", i["supplier"], i["number"], i["date"], i["due"], i["total"]))
        if i.get("booked_twice"):
            docs.append(("mercaderia", i["supplier"], i["number"] + " (2)", i["date"], i["due"], i["total"]))
    for s in SERV:
        docs.append(("servicio", s["supplier"], s["number"], s["date"], s["due"], s["total"]))
    for c in CINV:
        docs.append(("transporte", c["carrier"], c["number"], c["date"], c["due"], c["total"]))
    for op in OPEN:
        if op["kind"] == "proveedor":
            docs.append(("saldo_inicial", op["party"], op["document"], op["date"], op["due"], op["total"]))
    for kind, sup, num, d, due, tot in docs:
        s = SUPD[sup]
        if s["payment"] == "domiciliación":
            pay = nbd(due)
        else:
            # payment runs on the 10th and 25th
            pay = None
            for cand in sorted([D(y, m, dd_) for y, m in months(2026, 6, 2026, 12) for dd_ in (10, 25)]):
                if cand >= due:
                    pay = nbd(cand)
                    break
            if pay and pay < P0:
                pay = nbd(D(2026, 6, 10))
        if pay is None or pay > P1:
            continue
        PAGOS.append({"date": pay, "party": sup, "amount": tot, "channel": s["payment"], "concept": num, "documents": num, "kind": kind})


supplier_payments()

# payroll and taxes
NOMINAS = []
TAXES = []


def payroll_and_taxes():
    for y, m in months(P0.year, P0.month, P1.year, P1.month):
        r = rr("nom", y, m)
        heads = 50 + (6 if m == 11 else 3 if m in (10,) else 0)  # seasonal warehouse staff
        gross = m2(Decimal(heads) * Decimal(r.uniform(2150, 2210)))
        if m == 7:
            gross += m2(Decimal(50) * Decimal("1890.00"))  # paga extra de verano
        ss_emp = m2(gross * Decimal("0.0647"))
        irpf = m2(gross * Decimal("0.128"))
        net = gross - ss_emp - irpf
        ss_co = m2(gross * Decimal("0.3140"))
        NOMINAS.append({"month": f"{y}-{m:02d}", "headcount": heads, "gross": gross, "ss_employee": ss_emp, "irpf": irpf, "net": net,
                        "ss_company": ss_co, "pay_date": add_bd(month_end(y, m) + TD(days=1), -1) if not is_bd(month_end(y, m)) else month_end(y, m),
                        "ss_pay_date": None})
    for i, n in enumerate(NOMINAS):
        y, m = map(int, n["month"].split("-"))
        n["ss_pay_date"] = add_bd(month_end(*add_months(y, m, 1)) + TD(days=1), -1)
    # May Seguridad Social (paid 30/06) as opening
    TAXES.append({"model": "TC1 Seguridad Social", "period": "2026-05", "date": D(2026, 6, 30), "amount": Decimal("47281.17"), "result": "a ingresar"})
    for n in NOMINAS:
        if n["ss_pay_date"] <= P1:
            TAXES.append({"model": "TC1 Seguridad Social", "period": n["month"], "date": n["ss_pay_date"], "amount": n["ss_company"] + n["ss_employee"], "result": "a ingresar"})


payroll_and_taxes()

# VAT returns (modelo 303) Q2 and Q3; Q2 includes April-May (pre-period aggregates)
PRE_Q2 = {"base_21": Decimal("901544.18"), "vat_21": Decimal("189324.28"), "base_re": Decimal("248117.02"), "re": Decimal("12902.09"),
          "base_ded": Decimal("611207.45"), "vat_ded": Decimal("128353.56")}


def vat_returns():
    for q, (mm0, mm1), filed in (("2T", (4, 6), D(2026, 7, 20)), ("3T", (7, 9), D(2026, 10, 20))):
        base = vat = rb = rc = bd = vd = ZERO
        for inv in INVOICES:
            if mm0 <= inv["date"].month <= mm1 and inv["type"] != "F3":
                base += inv["base"]
                vat += inv["vat"]
                if inv["re"]:
                    rb += inv["base"]
                    rc += inv["re"]
        for i in SINV:
            if mm0 <= i["date"].month <= mm1:
                bd += i["base"] * (2 if i.get("booked_twice") else 1)
                vd += i["vat"] * (2 if i.get("booked_twice") else 1)
        for s in SERV:
            if mm0 <= s["date"].month <= mm1:
                bd += s["base"]
                vd += s["vat"]
        for c in CINV:
            if mm0 <= c["date"].month <= mm1:
                bd += c["subtotal"]
                vd += c["vat"]
        if q == "2T":
            base += PRE_Q2["base_21"]
            vat += PRE_Q2["vat_21"]
            rb += PRE_Q2["base_re"]
            rc += PRE_Q2["re"]
            bd += PRE_Q2["base_ded"]
            vd += PRE_Q2["vat_ded"]
        dev = vat + rc
        res = dev - vd
        TAXES.append({"model": "303", "period": f"2026-{q}", "date": filed, "amount": res, "result": "a ingresar",
                      "base_21": base, "vat_21": vat, "base_re": rb, "re_52": rc, "total_devengado": dev,
                      "base_deducible": bd, "vat_deducible": vd})
        # 111 (payroll + professionals) and 115 (rent) of the quarter
        irpf = sum(n["irpf"] for n in NOMINAS if mm0 <= int(n["month"][5:]) <= mm1)
        if q == "2T":
            irpf += Decimal("29884.31")  # April-May
        rent = sum(s["irpf"] for s in SERV if s["supplier"] == "S01" and mm0 <= s["date"].month <= mm1)
        if q == "2T":
            rent += Decimal("5624.00")
        TAXES.append({"model": "111", "period": f"2026-{q}", "date": filed, "amount": irpf, "result": "a ingresar"})
        TAXES.append({"model": "115", "period": f"2026-{q}", "date": filed, "amount": rent, "result": "a ingresar"})
    TAXES.append({"model": "202", "period": "2026-2P", "date": D(2026, 10, 20), "amount": Decimal("18640.00"), "result": "a ingresar"})


vat_returns()

# ------------------------------------------------------------------ bank movements (Norma 43 source)
OPENING_BALANCE = Decimal("212486.31")


def build_bank():
    for cb in COBROS:
        bank(cb["date"], cb["amount"], "02", "099", f"TRANSFERENCIA DE {cb['payer'][:30]}", ref2=cb["concept"][:16],
             link=cb["id"], extra=cb["concept"])
    for l in TPV_LIQ:
        bank(l["value_date"], l["net"], "12", "043", f"LIQUIDACION TPV COMERCIO {EMPRESA['tpv_merchant_code']}",
             ref1=f"{l['date']:%d%m%y}", link=f"TPV-{l['date']}", extra=f"OPER {l['operations']} IMP {l['gross']} COM {l['commission']}")
    for s in SETTLE:
        bank(s["deposit_date"], s["total"], "02", "099", "TRANSFERENCIA DE AMAZON PAYMENTS EUROPE SCA", ref2=str(s["settlement_id"])[:16],
             link=f"SET-{s['settlement_id']}", extra=f"AMAZON.ES SETTLEMENT {s['settlement_id']}")
    for op in OPEN:
        if op["kind"] == "amazon":
            bank(op["due"], op["total"], "02", "099", "TRANSFERENCIA DE AMAZON PAYMENTS EUROPE SCA", ref2="11873291044",
                 link="OPEN-AMZ", extra="AMAZON.ES SETTLEMENT 11873291044")
    for p in PAGOS:
        if p["kind"] == "devolucion_cliente":
            bank(p["date"], -p["amount"], "04", "001", f"TRANSF. A {CLID[p['party']]['legal_name'].upper()[:28]}", ref2=p["concept"][:16], link=p["documents"])
            continue
        s = SUPD[p["party"]]
        if p["channel"] == "domiciliación":
            bank(p["date"], -p["amount"], "03", "006", f"RECIBO {s['name'].upper().replace(',', '')[:30]}", ref1=s["nif"], ref2=p["concept"][:16], link=p["documents"])
        else:
            bank(p["date"], -p["amount"], "04", "001", f"TRANSF. A {s['name'].upper().replace(',', '')[:28]}", ref2=p["concept"][:16], link=p["documents"])
    for n in NOMINAS:
        bank(n["pay_date"], -n["net"], "04", "002", f"PAGO NOMINAS {n['month'][5:]}/{n['month'][:4]} ({n['headcount']} TRANSF.)", link=f"NOM-{n['month']}")
    for t in TAXES:
        if t["date"] > P1:
            continue
        if t["model"].startswith("TC1"):
            bank(t["date"], -t["amount"], "03", "010", "TGSS COTIZACION REGIMEN GENERAL", ref2=t["period"].replace("-", ""), link=f"SS-{t['period']}")
        else:
            bank(t["date"], -t["amount"], "03", "011", f"AEAT MODELO {t['model']} {t['period'][5:]} 2026", ref1=NIF, link=f"AEAT-{t['model']}-{t['period']}")
    # bank fees and TPV terminal fee
    for y, m in months(P0.year, P0.month, P1.year, P1.month):
        bank(month_end(y, m) if is_bd(month_end(y, m)) else add_bd(month_end(y, m), -1), Decimal("-38.50"), "17", "020",
             "COMISION MANTENIMIENTO CUENTA", link="FEE")
        bank(nbd(D(y, m, 3)), Decimal("-24.20"), "17", "021", "CUOTA TPV VIRTUAL 348921075", link="FEE-TPV")
    BANK[:] = [b for b in BANK if b["date"] <= P1]  # e.g. the TPV settlement of 30/11 is credited on 1/12
    BANK.sort(key=lambda b: (b["date"], -b["amount"] if b["amount"] > 0 else 0, b["concept"]))
    bal = OPENING_BALANCE
    for i, b in enumerate(BANK, 1):
        bal += b["amount"]
        b["balance"] = bal
        b["id"] = f"BAN-{i:05d}"
        b["doc"] = f"{rr('bdoc', i).randint(0, 9999999999):010d}"


build_bank()

# ------------------------------------------------------------------ events and traps
FACTS = [
    ("H01", "2026-06-11", "compras@", "Ceràmica Bisbal anuncia por email (en catalán) la nueva tarifa con +6% desde el 1/9/2026; adjunta la tarifa.", "P02"),
    ("H02", "2026-07-02", "administracion@", "El banco comunica 'actualización de condiciones' del TPV virtual: la tasa pasa al 0,60% desde el 1/9. Nadie la acepta ni la discute; el contrato firmado dice 0,40%.", "TPV"),
    ("H03", "2026-07-21", "pedidos@", "La tienda (RE-2) cambia de grupo en PrestaShop al actualizar su ficha; desde el 13/7 sus facturas salen sin recargo de equivalencia.", TRAP_RE_OFF),
    ("H04", "2026-08-24", "administracion@", "Carla pide a Núria la factura de un pedido 'que no aparece'; Núria la hace a mano en Holded sin ver que el conector ya la había emitido.", B_DOUBLE["reference"]),
    ("H05", "2026-09-03", "compras@", "Menaje Ibérica envía la tarifa 2026-B: +4,5% desde el 1/10.", "P06"),
    ("H06", "2026-09-14", "administracion@", "Sergi reconecta el conector de Amazon en Holded; la resincronización vuelve a facturar 4 pedidos del 10-11/9.", "|".join(o["order_id"] for o in A_DOUBLE)),
    ("H07", "2026-10-07", "pedidos@", "La tienda cambia su NIF de autónomo a S.L. en la web; el conector falla y el pedido sale sin factura.", B_NOINV["reference"]),
    ("H08", "2026-11-04", "administracion@", "Marc comenta que MesetaPack cobró en agosto etiquetas anuladas; nadie reclama.", "T02"),
]


def traps():
    ev(P0, "contexto", "Inicio del período generado (junio-noviembre 2026). Verifactu activo desde el 2/1/2026 por Holded.")
    ev(D(2026, 7, 13), "trampa", f"Desde esta fecha las facturas de {CLID[TRAP_RE_OFF]['trade_name']} ({TRAP_RE_OFF}, autónomo en recargo de equivalencia) salen sin recargo.", TRAP_RE_OFF, "RE-2")
    ev(P0, "trampa", f"{CLID[TRAP_RE_WRONG_ON]['legal_name']} ({TRAP_RE_WRONG_ON}) es sociedad y se le cobra recargo de equivalencia en todas sus facturas.", TRAP_RE_WRONG_ON, "RE-1")
    for o in A_UNCONFIRMED:
        ev(o["shipped"], "trampa", f"Pedido Amazon {o['order_id']} enviado ({o['tracking']}) sin confirmar en Seller Central; Amazon lo cancela y nunca lo paga. Tiene factura simplificada {AMZ_INV[o['order_id']][0]} sin rectificar.", o["order_id"], "A-SINCOBRO")
    for o in A_DOUBLE:
        ev(D(2026, 9, 14), "trampa", f"Pedido Amazon {o['order_id']} facturado dos veces: {' y '.join(AMZ_INV[o['order_id']])}.", o["order_id"], "A-DOBLE")
    for o in A_REFUND_NO_RECT:
        ev(o["refund"]["date"], "trampa", f"Reembolso Amazon de {o['refund']['amount']} EUR en el pedido {o['order_id']} sin factura rectificativa.", o["order_id"], "A-REEMBOLSO")
    ev(B_DOUBLE["shipped"], "trampa", f"Pedido web {B_DOUBLE['reference']} facturado dos veces: {' y '.join(B2B_INV[B_DOUBLE['reference']])}.", B_DOUBLE["reference"], "B-DOBLE")
    ev(B_NOINV["shipped"], "trampa", f"Pedido web {B_NOINV['reference']} enviado y entregado sin factura.", B_NOINV["reference"], "B-SINFACTURA")
    if B_NIFERR is not None:
        ev(B_NIFERR["shipped"], "trampa", f"Factura {B_NIFERR['invoice']} aceptada con errores por la AEAT (NIF no identificado).", B_NIFERR["invoice"], "VF-NIF")
    for c in CINV:
        if c["trap"]:
            ev(c["date"], "trampa", f"Factura {c['number']} de {SUPD[c['carrier']]['name']}: {c['trap']}.", c["number"], c["trap"])
    for i in SINV:
        if i["trap"]:
            ev(i["date"], "trampa", f"Factura {i['number']} de {SUPD[i['supplier']]['name']}: {i['trap']}.", i["number"], i["trap"])
        if i.get("booked_twice"):
            ev(i["date"], "trampa", f"Factura {i['number']} de {SUPD[i['supplier']]['name']} registrada y pagada dos veces.", i["number"], "S-DUPLICADA")
    ev(TPV_RATE_APPLIED_FROM[0], "trampa", "El TPV liquida al 0,60% en lugar del 0,40% del contrato.", "TPV", "TPV-COMISION")
    for code in STOP_PAYERS:
        ev(STOP_FROM, "trampa", f"{CLID[code]['trade_name']} ({code}) deja de pagar sus facturas desde el 10/8.", code, "COB-IMPAGO")
    ev(D(2026, 9, 1), "contexto", "Los pedidos de Amazon pasan de MesetaPack a Xpress Llevant (tarifa más barata).")
    ev(D(2026, 11, 27), "contexto", "Black Friday: pico de pedidos de Amazon. Liquidación 27/11-11/12 abierta a la fecha de exportación.")
    for code in ("C063", "C098", "C121"):
        ev(D(2026, 8, 1), "contexto", f"{CLID[code]['trade_name']} ({code}) deja de comprar en verano.", code)
    EVENTS.sort(key=lambda e: e["fecha"])


traps()


# ------------------------------------------------------------------ write
def iso(x):
    return x.isoformat() if isinstance(x, (dt.date, dt.datetime)) else x


def wcsv(folder, name, rows):
    fields = []
    for r_ in rows:
        for k in r_:
            if k not in fields and not k.startswith("_"):
                fields.append(k)
    return write_csv(folder, name, rows, fields)


def main():
    os.makedirs(OUT, exist_ok=True)
    write_json(OUT, "empresa.json", EMPRESA)
    wcsv(OUT, "proveedores.csv", SUP)
    wcsv(OUT, "productos.csv", PROD)
    wcsv(OUT, "clientes.csv", CLI)
    wcsv(OUT, "personas_extra.csv", [{"id": a, "name": b, "role": c} for a, b, c in UNNAMED])
    wcsv(OUT, "tarifas_proveedores.csv", [
        {"supplier": p["supplier"], "ref": p["ref"], "supplier_ref": p["supplier_ref"], "tariff": "2026", "valid_from": "2026-01-01", "price": p["cost_2026"]}
        for p in PROD] + [
        {"supplier": p["supplier"], "ref": p["ref"], "supplier_ref": p["supplier_ref"], "tariff": "2026-B", "valid_from": INCREASES[p["supplier"]][0].isoformat(),
         "price": m2(p["cost_2026"] * (1 + INCREASES[p["supplier"]][1]))}
        for p in PROD if p["supplier"] in INCREASES and INCREASES[p["supplier"]][2]])
    wcsv(OUT, "subidas_precio.csv", [
        {"supplier": s, "name": SUPD[s]["name"], "from": d.isoformat(), "pct": str(pct * 100), "announced": a,
         "scope": "sábanas y fundas nórdicas" if s == "P01" else "toda la tarifa"} for s, (d, pct, a) in sorted(INCREASES.items())])
    # orders
    ords = []
    for o in B2B:
        ords.append({"id_order": o["id_order"], "reference": o["reference"], "customer": o["customer"], "date_add": o["date_add"].isoformat(sep=" "),
                     "payment": o["payment"], "net_products": o["net_products"], "shipping": o["shipping"],
                     "state": o["states"][-1][0], "states": [f"{s}@{t:%Y-%m-%d %H:%M}" for s, t in o["states"]],
                     "shipped": iso(o.get("shipped")), "carrier": o.get("carrier", ""), "tracking": o.get("tracking", ""),
                     "invoices": B2B_INV.get(o["reference"], []), "employee": o["employee"], "customer_po": o["customer_po"],
                     "trap": ("B-SINFACTURA" if o is B_NOINV else "B-DOBLE" if o is B_DOUBLE else "")})
    wcsv(OUT, "pedidos_b2b.csv", ords)
    wcsv(OUT, "pedidos_b2b_lineas.csv", [{"id_order": o["id_order"], "line": n, **l} for o in B2B for n, l in enumerate(o["lines"], 1)])
    am = []
    for o in AMZ:
        am.append({"order_id": o["order_id"], "purchase": o["purchase"].isoformat(sep=" "), "status": o["status"],
                   "items": [f"{i['ref']}x{i['qty']}@{i['price']}" for i in o["items"]], "gross": sum(i["price"] * i["qty"] for i in o["items"]) + o["shipping_price"],
                   "shipping_price": o["shipping_price"], "city": o["city"], "province": o["province"], "postcode": o["postcode"],
                   "business": o["business"], "shipped": iso(o.get("shipped")), "carrier": o.get("carrier", ""), "tracking": o.get("tracking", ""),
                   "settlement": o.get("settlement", ""), "invoices": AMZ_INV.get(o["order_id"], []),
                   "refund_date": iso(o["refund"]["date"]) if o.get("refund") else "", "refund_amount": o["refund"]["amount"] if o.get("refund") else "",
                   "refund_reason": o["refund"]["reason"] if o.get("refund") else "",
                   "refund_credit_note": (o["refund"].get("credit_note", "") if o.get("refund") else ""),
                   "trap": ("A-SINCOBRO" if o.get("auto_cancel") else "A-DOBLE" if o in A_DOUBLE else "A-REEMBOLSO" if o["order_id"] in NO_RECT_IDS else "")})
    wcsv(OUT, "pedidos_amazon.csv", am)
    wcsv(OUT, "amazon_compradores_empresa.csv", [{"customer": k, **v} for k, v in AMZB.items()])
    wcsv(OUT, "facturas_emitidas.csv", [{**{k: iso(v) for k, v in i.items()}} for i in INVOICES])
    wcsv(OUT, "facturas_emitidas_lineas.csv", INV_LINES)
    wcsv(OUT, "verifactu_registros.csv", [{k: iso(v) for k, v in r.items()} for r in VF_REC])
    wcsv(OUT, "envios.csv", [{k: iso(v) for k, v in s.items()} for s in SHIPMENTS])
    wcsv(OUT, "facturas_transportistas.csv", [{k: iso(v) for k, v in c.items()} for c in CINV])
    wcsv(OUT, "facturas_transportistas_lineas.csv", [{k: iso(v) for k, v in c.items()} for c in CINV_LINES])
    wcsv(OUT, "pedidos_compra.csv", [{k: iso(v) for k, v in p.items()} for p in PO])
    wcsv(OUT, "pedidos_compra_lineas.csv", PO_LINES)
    wcsv(OUT, "facturas_recibidas.csv", [{"number": i["number"], "supplier": i["supplier"], "date": iso(i["date"]), "po": i["po"],
                                                "base": i["base"], "vat": i["vat"], "total": i["total"], "due": iso(i["due"]),
                                                "booked_twice": bool(i.get("booked_twice")), "trap": i["trap"]} for i in SINV])
    wcsv(OUT, "facturas_recibidas_lineas.csv", SINV_LINES)
    wcsv(OUT, "facturas_servicios.csv", [{"number": s["number"], "supplier": s["supplier"], "date": iso(s["date"]), "month": s["month"],
                                               "concept": s["concept"], "base": s["base"], "vat": s["vat"], "irpf": s["irpf"], "total": s["total"],
                                               "due": iso(s["due"])} for s in SERV])
    wcsv(OUT, "saldos_iniciales.csv", [{k: iso(v) for k, v in o.items()} for o in OPEN])
    wcsv(OUT, "amazon_liquidaciones.csv", [{k: iso(v) for k, v in s.items()} for s in SETTLE])
    wcsv(OUT, "amazon_liquidaciones_lineas.csv", [{"settlement-id": r_["settlement-id"], "transaction-type": r_["transaction-type"],
                                                         "order-id": r_["order-id"], "adjustment-id": r_["adjustment-id"], "shipment-id": r_["shipment-id"],
                                                         "posted": r_["posted"].isoformat(sep=" "), "order-item-code": r_["order-item-code"], "sku": r_["sku"],
                                                         "qty": r_["qty"], "amount-type": r_["amount-type"], "amount-description": r_["amount-description"],
                                                         "amount": r_["amount"]} for r_ in SROWS])
    wcsv(OUT, "tpv_operaciones.csv", [{k: (v.isoformat(sep=" ") if isinstance(v, dt.datetime) else v) for k, v in t.items()} for t in TPV])
    wcsv(OUT, "tpv_liquidaciones.csv", [{k: iso(v) for k, v in l.items()} for l in TPV_LIQ])
    wcsv(OUT, "cobros.csv", [{k: iso(v) for k, v in c.items()} for c in COBROS])
    wcsv(OUT, "pagos.csv", [{k: iso(v) for k, v in p.items()} for p in PAGOS])
    wcsv(OUT, "banco_movimientos.csv", [{k: iso(v) for k, v in b.items()} for b in BANK])
    wcsv(OUT, "nominas_resumen.csv", [{k: iso(v) for k, v in n.items()} for n in NOMINAS])
    wcsv(OUT, "impuestos.csv", [{k: iso(v) for k, v in t.items()} for t in TAXES])
    wcsv(OUT, "eventos.csv", EVENTS)
    wcsv(OUT, "hechos_correo.csv", [{"id": a, "fecha": b, "buzon": c, "hecho": d, "ref": e} for a, b, c, d, e in FACTS])
    write_json(OUT, "_resumen.json", resumen())


def resumen():
    out = {}
    def s(xs):
        return str(sum(xs, ZERO))
    by_m = defaultdict(lambda: defaultdict(Decimal))
    for i in INVOICES:
        k = i["date"].strftime("%Y-%m")
        ch = "amazon" if i["series"] in ("FS", "RS") or i["type"] == "F3" else "b2b"
        if i["type"] == "F3":
            continue  # replaces a simplified invoice already counted
        by_m[k][ch] += i["base"]
    out["ventas_netas_por_mes"] = {k: {a: str(b) for a, b in v.items()} for k, v in sorted(by_m.items())}
    sales = [i for i in INVOICES if i["type"] != "F3"]
    out["ventas_netas_periodo"] = s(i["base"] for i in sales)
    out["ventas_netas_b2b"] = s(i["base"] for i in sales if i["series"] in ("F", "R"))
    out["ventas_netas_amazon"] = s(i["base"] for i in sales if i["series"] in ("FS", "RS"))
    out["facturas_emitidas"] = {t: sum(1 for i in INVOICES if i["type"] == t) for t in ("F1", "F2", "F3", "R1", "R5")}
    out["pedidos_b2b"] = len(B2B)
    out["pedidos_b2b_cancelados"] = sum(1 for o in B2B if o["cancelled"])
    out["pedidos_b2b_enviados"] = sum(1 for o in B2B if o.get("shipped"))
    out["pedidos_amazon"] = len(AMZ)
    out["pedidos_amazon_enviados"] = sum(1 for o in AMZ if o.get("shipped"))
    out["amazon_pendientes_liquidacion_abierta"] = sum(1 for o in AMZ if o.get("shipped") and not o.get("settlement") and not o.get("auto_cancel"))
    out["amazon_enviados_sin_cobro"] = [o["order_id"] for o in A_UNCONFIRMED]
    out["amazon_enviados_sin_cobro_importe"] = s(sum((i["price"] * i["qty"] for i in o["items"]), ZERO) + o["shipping_price"] for o in A_UNCONFIRMED)
    out["amazon_facturados_dos_veces"] = {o["order_id"]: AMZ_INV[o["order_id"]] for o in A_DOUBLE}
    out["amazon_reembolsos_sin_rectificativa"] = {o["order_id"]: str(o["refund"]["amount"]) for o in A_REFUND_NO_RECT}
    out["amazon_reembolsos_sin_rectificativa_total"] = s(o["refund"]["amount"] for o in A_REFUND_NO_RECT)
    out["amazon_liquidaciones"] = len(SETTLE)
    out["amazon_depositado_total"] = s(x["total"] for x in SETTLE)
    out["clientes_b2b_con_pedidos"] = len({o["customer"] for o in B2B})
    out["proveedores"] = len(SUP)
    out["envios"] = sum(1 for x in SHIPMENTS if x["picked_up"])
    out["envios_por_transportista"] = {c: sum(1 for x in SHIPMENTS if x["carrier"] == c and x["picked_up"]) for c in ("T01", "T02", "T03")}
    out["etiquetas_anuladas"] = [x["tracking"] for x in SHIPMENTS if x["label_voided"]]
    out["transportistas_cobros_indebidos"] = {c["number"]: {"trap": c["trap"],
                                                            "importe_base": str(sum(l["base"] + l["fuel"] for l in CINV_LINES if l["invoice"] == c["number"] and l["trap"]))}
                                              for c in CINV if c["trap"]}
    out["tpv_comision_cobrada_de_mas"] = s(l["commission"] - l["commission_contract"] for l in TPV_LIQ)
    out["compras_netas_mercaderia"] = s(i["base"] for i in SINV)
    out["iva"] = {t["period"]: {k: str(v) for k, v in t.items() if k not in ("model", "period", "date", "result")} for t in TAXES if t["model"] == "303"}
    out["banco_saldo_inicial"] = str(OPENING_BALANCE)
    out["banco_saldo_final"] = str(BANK[-1]["balance"])
    out["banco_movimientos"] = len(BANK)
    open_rec = []
    paid_docs = set()
    for cb in COBROS:
        paid_docs.update(cb["documents"].split("|"))
    for i in INVOICES:
        if i["series"] == "F" and i["customer"] in CLID and i["number"] not in paid_docs and CLID[i["customer"]]["payment"] in ("credito30", "credito60"):
            age = (P1 - i.get("due", i["date"])).days
            open_rec.append((i["number"], i["customer"], str(i["total"]), iso(i.get("due", "")), age))
    out["facturas_b2b_pendientes_cobro_30_11"] = len(open_rec)
    out["facturas_b2b_vencidas_mas_60_dias"] = [x for x in open_rec if x[4] > 60]
    out["impagos_desde_septiembre"] = STOP_PAYERS
    out["archivos_previstos_nota"] = "see ficha §8"
    return out


if __name__ == "__main__":
    main()
    print(json.dumps(resumen(), ensure_ascii=False, indent=1, default=str)[:4000])
