"""Brote Sur (01): the routine status calls with retainer clients (33 of the 45 meetings in reuniones.csv).

Each call is built from the client's grilla on the day of the call (clientes.month_rows): what went out the week before,
with metrics read part of the way (a piece published two days earlier has not reached its month-end numbers yet), what
goes out this week, the comments the client left in the grilla, the next month's grilla (sent and approval dates from
cli_banks) and the monthly report when one was sent around the call. SPEC holds what is particular to each call (written
by hand: a request, a doubt, a date that moves). The amount of optional talk is chosen so each call lasts 8 to 15 minutes
(R('st-len', mid)); everything is deterministic."""
import datetime as dt
import re

from . import cli_banks as CB
from . import clientes as CL
from .base import MESES, PEOPLE, R
from .correo import at
from .meet import Meeting, timeline

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

# client: title name, call time, main contact (full, spoken), second contact, networks for reels
CLIENT = {
    "R1": dict(title="Lácteos del Plata", hora="11:00", c=("Gabriela Funes", "Gabi"), d=("Diego Arce", "Diego"),
               tt=True, aka={"Gabi": "C", "Gabriela": "C", "Diego Arce": "D", "Diego": "D"}),
    "R2": dict(title="Cuesta Alta", hora="10:30", c=("Ramiro Lucero", "Ramiro"), d=("Elena Godoy", "Elena"),
               tt=False, aka={"Ramiro": "C", "Elena": "D"}),
    "R3": dict(title="Grupo Ribera", hora="10:00", c=("Lorena Báez", "Lorena"), d=None, tt=False,
               aka={"Lorena": "C"}),
    "R4": dict(title="Ferretería Ombú", hora="09:00", c=("Héctor Gaitán", "Héctor"), d=("Marta Quiroga", "Marta"),
               tt=False, aka={"Héctor": "C", "Marta": "D"}),
    "R5": dict(title="Tienda Maleva", hora="15:30", c=("Martina Quiroga", "Martina"), d=None, tt=True,
               aka={"Martina": "C"}),
    "R6": dict(title="Sonrisa Norte", hora="13:30", c=("Andrés Villar", "Andrés"), d=("Romina Aguilar", "Romina"),
               tt=False, aka={"Andrés": "C", "Romina": "D"}),
    "R7": dict(title="Lupular", hora="12:00", c=("Nahuel Echeverry", "Nahuel"), d=("Malena Quintana", "Male"),
               tt=True, aka={"Nahuel": "C", "Male": "D"}),
    "R8": dict(title="Puentes Verdes", hora="10:00", c=("Inés Saravia", "Inés"), d=None, tt=False,
               aka={"Inés": "C"}),
}
# third parties who comment in the grilla, as they are named on a call
THIRD = {"Ing. Ferrero": "el ingeniero Ferrero", "Silvia (Legales)": "Silvia, de Legales", "Martín Rivarola":
         "Martín Rivarola", "Sofía (Legales)": "Sofía, de Legales", "Martín (Comercial)": "Martín, de Comercial",
         "Diego Arce": "Diego", "Male": "Male", "Elena": "Elena", "Romina": "Romina", "Marta": "Marta"}
COPY = {"bs11"}                       # the copywriter talks about copy; the others about the visual
FMT = {"Post": "el post", "Carrusel": "el carrusel", "Reel": "el reel", "Historias": "las historias",
       "Newsletter": "el newsletter"}

# ------------------------------------------------------------------ numbers and words
_U = ["cero", "una", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce", "trece",
      "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuna", "veintidós",
      "veintitrés", "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_T = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
_H = {1: "ciento", 2: "doscientas", 3: "trescientas", 4: "cuatrocientas", 5: "quinientas", 6: "seiscientas",
      7: "setecientas", 8: "ochocientas", 9: "novecientas"}


def _w999(n):
    if n < 30:
        return _U[n]
    if n < 100:
        return _T[n // 10] + (" y " + _U[n % 10] if n % 10 else "")
    if n == 100:
        return "cien"
    return _H[n // 100] + (" " + _w999(n % 100) if n % 100 else "")


def words(n):
    """Feminine cardinal (reproducciones, cuentas, personas)."""
    if n < 1000:
        return _w999(n)
    k, r = divmod(n, 1000)
    ks = "mil" if k == 1 else re.sub(r"veintiuna$", "veintiún", re.sub(r" una$", " un", _w999(k))) + " mil"
    return ks + (" " + _w999(r) if r else "")


def approx(n):
    """How a number is said on a call: 'más de cuarenta y dos mil', 'casi tres mil', 'mil y pico'."""
    if n >= 10000:
        k, r = divmod(n, 1000)
        return f"casi {words((k + 1) * 1000)}" if r >= 850 else f"más de {words(k * 1000)}"
    if n >= 1000:
        k, r = divmod(n, 1000)
        if r >= 800:
            return f"casi {words((k + 1) * 1000)}"
        if r >= 450:
            return f"{words(k * 1000)} quinientas y pico"
        return f"{words(k * 1000)} y pico" if r >= 120 else f"un poco más de {words(k * 1000)}"
    if n >= 100:
        h, r = divmod(n, 100)
        return f"casi {words((h + 1) * 100)}" if r >= 85 else f"más de {words(h * 100)}"
    return words(max(n, 1))


def num(n):
    """The same, as Gemini writes it in the notes."""
    if n >= 10000:
        k, r = divmod(n, 1000)
        return f"casi {(k + 1) * 1000:,}".replace(",", ".") if r >= 850 else f"más de {k * 1000:,}".replace(",", ".")
    if n >= 1000:
        k, r = divmod(n, 1000)
        if r >= 800:
            return f"casi {(k + 1) * 1000:,}".replace(",", ".")
        return f"más de {k * 1000 + (500 if r >= 450 else 0):,}".replace(",", ".")
    if n >= 100:
        h, r = divmod(n, 100)
        return f"casi {(h + 1) * 100}" if r >= 85 else f"más de {h * 100}"
    return str(n)


def partial(v, days, rnd):
    """A metric 'days' after publication, against its final value."""
    f = min(0.96, 1 - 0.62 * 0.55 ** max(days, 0.6)) * rnd.uniform(0.95, 1.01)
    return int(v * f)


# ------------------------------------------------------------------ speech helpers
_EMO = re.compile("[\U0001F000-\U0001FAFF☀-➿️‍]")
_KEEP = {"Día", "San", "Navidad", "Nochebuena", "Carnaval", "Pascua", "Vendimia", "Marta", "Tigre", "Ribera", "Lupular",
         "Mosqueta", "Maleva", "Ceibo", "Calden", "Ombú", "Bariloche", "Quilmes", "Arroyo", "Socios", "Raúl", "Hugo",
         "Lucas", "Abrigo", "Olmo", "Golden", "Porter", "APA", "IPA", "Lácteos", "Reggianito", "Sofía", "Elena",
         "Paula", "Escuelas", "Huertas", "Carmen", "Inés", "Primavera", "Black", "CyberMonday", "Rosado", "Cuesta",
         "Altura", "Primer", "Reserva", "Puentes", "Villa", "Lunes", "Sale", "Newsletter", "Administración", "Dra.",
         "Dr.", "Testimonio", "La", "El", "Mitos", "Fin", "Año", "8M", "1°", "25", "9", "Del", "Serie", "Ruda",
         "Brava", "Marea", "Musgo", "Casa", "Tula", "Pampa", "Corteza", "Gutiérrez", "Otto", "Male", "Nahuel",
         "Encuentro", "Hora", "Ley", "Sin", "Delta"}
_LOWER_OK = {"La", "El", "Los", "Las", "Mitos", "Fin", "Año", "Sin", "Lunes", "Primavera", "Sale", "Primer"}


def clean(t):
    t = _EMO.sub("", t).replace("«", "").replace("»", "")
    return re.sub(r"\s+", " ", t).strip()


def tema(o):
    """The piece's name as it is said: no year after a date name, lower case unless a proper name opens it."""
    t = clean(o["tema"])
    t = re.sub(r"^(.+?) 20\d\d: ", r"\1: ", t)
    t = re.sub(r" 20\d\d$", "", t)
    t = re.sub(r"^Newsletter N° (\d+): ", r"newsletter número \1, ", t)
    t = t.replace(": ", ", ")
    first = t.split(" ")[0]
    if first in _LOWER_OK or (first not in _KEEP and not first[:1].isdigit() and first[1:2].islower()):
        t = t[:1].lower() + t[1:]
    return t


def piece(o):
    return f"{FMT[o['formato']]} de {tema(o)}" if o["formato"] != "Newsletter" else tema(o)


def tod(hora):
    h = int(hora[:2])
    return "a la mañana" if h < 12 else "al mediodía" if h < 15 else "a la tarde" if h < 19 else "a la noche"


def when(x, d, rnd, hora=None):
    """A date said from the day of the call."""
    k = (x - d).days
    t = f" {tod(hora)}" if hora else ""
    if k == 0:
        return "hoy" + t
    if k == 1:
        return "mañana" + t
    if k == -1:
        return "ayer" + t
    if k == 2 and rnd.random() < 0.3:
        return "pasado mañana" + t
    if -6 <= k <= 6:
        same_week = (x.isocalendar()[1] == d.isocalendar()[1])
        if same_week and rnd.random() < 0.5:
            return f"el {DIAS[x.weekday()]}" + t
        return f"el {DIAS[x.weekday()]} {x.day}" + t
    return f"el {x.day}" if x.month == d.month else f"el {x.day} de {MESES[x.month - 1]}"


def ddmm(x):
    return f"{x.day}/{x.month}"


def visual_line(o):
    v = clean(o["visual"]).split(". ")[0].rstrip(".")
    m = re.match(r"(?:Reel|Video vertical) (\d+) s,?\s*(.*)", v)
    if m:
        return f"es un reel de {m.group(1)} segundos" + (f", {m.group(2)}" if m.group(2) else "")
    m = re.match(r"Carrusel (\d+) (placas|fotos)[:,]?\s*(.*)", v)
    if m:
        return f"son {m.group(1)} {m.group(2)}" + (f": {m.group(3)}" if m.group(3) else "")
    m = re.match(r"(?:Set de )?(\d+) (stories|videos|historias)[:,]?\s*(.*)", v)
    if m:
        rest = m.group(3).rstrip(".")
        rest = {"video": "en video", "números": "con los números", "fotos": "con fotos",
                "sticker encuesta": "con una encuesta", "sticker de encuesta": "con una encuesta"}.get(rest, rest)
        sep = " " if rest.startswith(("con ", "en ")) else ", "
        return f"son {m.group(1)} {'historias' if m.group(2) == 'stories' else m.group(2)}" + \
            (f"{sep}{rest}" if rest else "")
    for k, art in (("Foto", "una foto"), ("Placa", "una placa"), ("Gráfica", "una gráfica"), ("Retrato", "un retrato"),
                   ("Video", "un video"), ("Key visual", "el key visual"), ("Ilustración", "una ilustración")):
        if v.startswith(k):
            return f"es {art}{v[len(k):]}"
    return "va " + v[:1].lower() + v[1:]


def copy_line(o):
    c = clean(o["copy"])
    if c.startswith("Story 1") or not c:
        return None
    if c.startswith("Asunto:"):
        a = c.split("·")[-1].split(".")[0].strip() if "·" in c else c[7:].split(".")[0].strip()
        return f"el asunto es {a}"
    first = re.split(r"(?<=[.!?])\s", c)[0]
    if len(first.split()) < 5 and len(re.split(r"(?<=[.!?])\s", c)) > 1:
        first = " ".join(re.split(r"(?<=[.!?])\s", c)[:2])
    return f"{{}} {first.rstrip('.')}"


def end(t):
    t = t.rstrip()
    return t if t[-1:] in ".?!…" else t + "."


def hour_words(h):
    hh, mm = (int(x) for x in h.split(":"))
    n = {1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve",
         10: "diez", 11: "once", 12: "doce"}[hh % 12 or 12]
    part = "de la mañana" if hh < 12 else "del mediodía" if hh < 14 else "de la tarde" if hh < 20 else "de la noche"
    art = "a la" if hh % 12 == 1 else "a las"
    return f"{art} {n}" + (" y media" if mm == 30 else f" y {mm}" if mm else "") + f" {part}"


_OKSENT = re.compile(r"^(ok|okey|aprobad[oa]|perfecto|dale|genial|buenísimo|amo esta|me encanta|emocionante|el mejor|"
                     r"revisado|sin comentarios|sin observaciones|todo bien|está bien|corregido|ya está|va|bien|jaja|"
                     r"texto aprobado|me gusta|ok desde|ok de mi|ok con|sin cambios|aprobado sin cambios)\b[^.]{0,30}$", re.I)
_REQ = re.compile(r"\b(cambi\w*|agreg\w*|sum[aáe]\w*|sac\w*|correg\w*|corrij\w*|ojo|cheque\w*|revis\w*|prefiero|"
                  r"que salga|pasar[ií]a|usar|usen|nombrar|digas|aparezca|acort\w*|bajemos|mandame|pasame|etiquet\w*|"
                  r"actualiz\w*|aclarar|confirmar|pedir|guard\w*|cuidado|sin precio|sin nombr\w*|sin render|"
                  r"siempre)\b", re.I)
# comments that the rules above would say badly
_SAY = {
    "Gabi: OK sin precio, que varía por zona.": ("req", "va sin precio, que varía por zona"),
    "Sofía (Legales): «estimada».": ("req", "que diga posesión estimada"),
    "Sofía (Legales): «posesión estimada», siempre.": ("req", "siempre posesión estimada"),
    "Ing. Ferrero: la de caja NO tiene conservantes, está UAT. Corregido.": ("req", "la de caja no tiene conservantes, "
                                                                            "es UAT"),
    "Ing. Ferrero: 10 días, OK.": ("info", "los 10 días están bien"),
    "Gabi: el dato del 38% lo confirmó RR.HH. OK.": ("info", "el dato del 38% lo confirmó Recursos Humanos"),
    "Lorena: jaja sí, va.": ("ok", ""),
    "Martín (Comercial): m² totales y sin precios.": ("req", "metros cuadrados totales y sin precios"),
    "Martín (Comercial): dato al 15/6, ok.": ("info", "el dato es al 15 de junio"),
    "Martín (Comercial): el número cambia rápido, actualizar el día antes.": ("req", "hay que actualizar el número el "
                                                                                     "día antes, porque cambia rápido"),
    "Lorena: Paula confirma el dato al 30/9.": ("info", "Paula confirma el dato al 30 de septiembre"),
    "Martín (Comercial): ok, la familia firmó la autorización.": ("info", "la familia firmó la autorización"),
    "Ing. Ferrero: texto aprobado. Es la consulta que más llega al 0800.": ("info", "es la consulta que más llega al "
                                                                                    "cero ochocientos"),
}


def split_comment(com):
    """'Gabi: OK. Cambiar «súper» por «supermercado» en el copy.' -> ('Gabi', 'req', 'cambiar súper por ...')."""
    if not com or ":" not in com:
        return None
    who, text = com.split(":", 1)
    if com in _SAY:
        k, t = _SAY[com]
        return who.strip(), k, t
    text = re.split(r"\.\s+[A-ZÁÉÍÓÚ][a-záéíóú]+:\s", text)[0]           # another person's answer, appended
    keep = []
    for s in re.split(r"(?<=[.!])\s+", clean(text)):
        s = s.strip().rstrip(".")
        if re.match(r"^Aprobad[oa] \d", s):                               # a later approval date
            continue
        s2 = re.sub(r"^(ok|OK|Ok|okey|dale|perfecto|Perfecto|bien|va|aprobado|Aprobado),?\s*(pero\s+)?", "", s).strip()
        if not s2 or ((_OKSENT.match(s2) or _OKSENT.match(s)) and not _REQ.search(s2)):
            continue
        keep.append(s2.replace("NO ", "no ").replace("m²", "metros cuadrados"))
    t = ". ".join(keep)
    if not t:
        return who.strip(), "ok", ""
    if t.split(" ")[0] not in _KEEP and t[1:2].islower():
        t = t[:1].lower() + t[1:]
    return who.strip(), ("req" if (_REQ.search(t) or "?" in t) else "info"), t


_INF = re.compile(r"^(cambiar|agregar|sumar|sacar|corregir|usar|aclarar|confirmar|pedir|revisar|chequear|actualizar|"
                  r"pasar|guardar)\b")


def spoken_req(t):
    return ("habría que " + t) if _INF.match(t) else t


# ------------------------------------------------------------------ the call
COMMUNITY = {
    "R1": "Lo más repetido son consultas de dónde conseguir productos; las derivamos al cero ochocientos, como siempre.",
    "R2": "Entraron varias consultas por visitas y almuerzos; las derivamos al WhatsApp de reservas.",
    "R3": "Hubo consultas por unidades y por la entrega; todas derivadas a Comercial con el formulario.",
    "R4": "Las consultas son casi todas de precios y stock; las pasamos al mostrador, como acordamos.",
    "R5": "Las consultas son de talles y envíos; Lucía las responde con el link a la guía de talles.",
    "R6": "Entraron pedidos de turno por mensaje directo; los derivamos al WhatsApp de recepción.",
    "R7": "Lo que más preguntan es horarios del taproom y dónde se consigue cada estilo.",
    "R8": "Entraron consultas para sumarse como voluntario; las mandamos al formulario de la web.",
}
COMMUNITY2 = {
    "R1": "Por privado, lo de siempre: dónde comprar y algún reclamo, que va directo al cero ochocientos.",
    "R2": "Por privado, reservas y alguna consulta por envíos de vino; todo al WhatsApp.",
    "R3": "Por privado, alguna consulta de precios; respondemos que Comercial los contacta.",
    "R4": "Por privado, pedidos de presupuesto; los pasamos al mostrador, como siempre.",
    "R5": "Por privado, consultas de cambios; Lucía manda la política de cambios.",
    "R6": "Por privado, alguna consulta de precios; respondemos que se ven en la consulta, sin precios.",
    "R7": "Por privado, reservas para grupos; las pasamos al WhatsApp del taproom.",
    "R8": "Por privado, gente que quiere donar herramientas; les pasamos el mail de la Fundación.",
}
WHY = {
    "Reel": ["Los primeros dos segundos son los que mandan, y ese arranca fuerte.",
             "Se compartió mucho por mensaje directo, que es lo que más empuja el alcance.",
             "Casi todos lo miraron hasta el final, que es lo que el algoritmo premia.",
             "Ayudó el audio, que estaba en tendencia esa semana."],
    "Carrusel": ["Los carruseles útiles se guardan, por eso tantos guardados.",
                 "La primera placa con la pregunta hace que la gente deslice."],
    "Post": ["Para un post estático está bien, por encima de lo que suele hacer ese formato.",
             "Salió en buen horario, cuando hay más gente conectada.",
             "Las fotos con gente real rinden más que las de producto solo."],
    "Historias": ["La encuesta tuvo buena participación."],
    "Newsletter": ["El asunto corto funcionó."],
}


class Call:
    def __init__(self, mid, d, c, bs, spec):
        self.mid, self.d, self.c, self.cfg, self.spec = mid, d, c, CLIENT[c], spec
        self.a, self.b = PEOPLE[bs[0]], PEOPLE[bs[1]]
        self.b_copy = bs[1] in COPY
        self.who = {"A": self.a["name"], "B": self.b["name"], "C": self.cfg["c"][0]}
        self.first = {"A": self.a["first"], "B": self.b["first"], "C": self.cfg["c"][1]}
        if spec.get("d") and self.cfg["d"]:
            self.who["D"], self.first["D"] = self.cfg["d"]
        self.rows = self._rows()
        self.avg = self._avg()

    def _rows(self):
        ms = sorted({(x.year, x.month) for x in (self.d + dt.timedelta(days=k) for k in range(-12, 41))})
        out = []
        for y, m in ms:
            if (y, m) in CB.months(self.c):
                out += CL.month_rows(self.c, y, m)
        return sorted(out, key=lambda o: (o["fecha"], o["hora"], o["tema"]))

    def _avg(self):
        """Final values by format over the two months before the call, to say whether a piece is above average."""
        acc = {}
        x = self.d.replace(day=1)
        for _ in range(2):
            x = (x - dt.timedelta(days=1)).replace(day=1)
            if (x.year, x.month) in CB.months(self.c):
                for o in CL.month_rows(self.c, x.year, x.month):
                    if o["m"]:
                        acc.setdefault(o["formato"], []).append(self._val(o))
        return {k: sum(v) / len(v) for k, v in acc.items() if v}

    @staticmethod
    def _val(o):
        return o["m"]["repro"] if o["formato"] == "Reel" else o["m"]["alcance"]

    # -- building
    def build(self, level):
        self.rnd = R("st", self.mid, level)
        self.turns, self.details, self.steps = [], [], []
        self.hour_said, self.described = False, set()
        self.level = level
        self._open()
        self._last_week()
        self._special("early")
        self._this_week()
        self._rest_of_month()
        self._special("mid")
        self._next_month()
        self._report()
        self._special("end")
        self._close()

    def say(self, role, text):
        text = re.sub(r"\bde el\b", "del", re.sub(r"\ba el\b", "al", text))
        text = re.sub(r" #(\d+)", r" \1", text).replace(" vs. ", " contra ")
        text = re.sub(r"([?!])\.", r"\1", text)
        if self.turns and self.turns[-1][0] == self.who[role]:
            self.turns[-1] = (self.turns[-1][0], self.turns[-1][1] + " " + text)
        else:
            self.turns.append((self.who[role], text))
        return len(self.turns) - 1

    def pick(self, opts):
        i = self.rnd.randrange(len(opts))
        recent = {t for _, t in self.turns}
        for k in range(len(opts)):
            o = opts[(i + k) % len(opts)]
            if not isinstance(o, str) or not any(o in t for t in recent):
                return o
        return opts[i]

    def fmt(self, t):
        return t.format(**self.first)

    def _open(self):
        sp, d, F = self.spec, self.d, self.first
        hello = "Buen día" if int(sp.get("hora", self.cfg["hora"])[:2]) < 12 else "Buenas tardes"
        if sp.get("open"):
            for role, t in sp["open"]:
                self.say(role, self.fmt(t))
        else:
            self.say("A", self.pick([f"{hello}. ¿Me escuchan?", "Hola, hola. ¿Se escucha bien?",
                                     f"Hola, {F['C']}, ¿cómo estás? ¿Me escuchás bien?", f"{hello}. Ahí entré. ¿Me ven?"]))
            self.say("C", self.pick([f"Hola, {F['A']}. Sí, te escucho perfecto.", "Sí, se escucha bien.",
                                     "Hola. Sí, todo bien.", "Hola, sí. Perdón, vengo de otra reunión."]))
            for role, t in small_talk(self.c, d, self.rnd, self.level >= 3):
                self.say(role, self.fmt(t))
            if self.level >= 10:
                self.say("A", self.pick(["¿Y el resto del equipo cómo anda?", "¿Cerraron bien la semana pasada?"]))
                self.say("C", self.pick(["Bien, con mucho laburo, pero bien. Lo de siempre, todo para ayer.",
                                         "Sí, movida pero bien. Hoy a la tarde tengo otra reunión larga, así que "
                                         "vengo con todo anotado."]))
            if "D" in self.who:
                self.say("D", self.pick(["Hola, perdón la demora. Ya estoy.", "Hola, hola. Perdón, se me trabó el "
                                         "link.", "Hola a todos. Llegué."]))
            self.say("B", self.pick(["Hola. Perdón, estaba exportando un archivo.", "Hola, ¿qué tal?",
                                     "Hola a todos.", "Buenas. Ya estoy."]))
        nxt = self._next_month_name()
        extra = self.pick([f"y después {nxt}", f"y al final vemos {nxt}", f"y cerramos con {nxt}"]) if nxt else \
            "y lo que tengan de su lado"
        self.say("A", self.pick([
            f"Bueno, ¿arrancamos? Hacemos como siempre: lo que salió la semana pasada, lo que sale esta semana {extra}.",
            f"Dale. Si les parece, repaso rápido de la semana pasada, lo de esta semana {extra}.",
            f"Bueno, vamos con el orden de siempre: resultados de la semana pasada, lo que sale esta semana {extra}."]))
        for role, t in sp.get("agenda", []):
            self.say(role, self.fmt(t))

    def _next_month_name(self):
        y, m = (self.d.year + self.d.month // 12, self.d.month % 12 + 1)
        if (y, m) not in CB.months(self.c) and not self.spec.get("nogrilla"):
            return None
        return MESES[m - 1]

    # -- last week
    def _last_week(self):
        d, F, rnd, lv = self.d, self.first, self.rnd, self.level
        last = [o for o in self.rows if d - dt.timedelta(days=7) <= o["fecha"] < d and o["status"] == "Publicado"
                and o["m"]]
        if not last:
            return
        score = lambda o: self._val(o) * (0.3 if o["formato"] == "Reel" else 1) + o["m"].get("guardados", 0) * 20
        top = sorted(last, key=lambda o: -score(o))
        n_top = min(len(top), 2 + lv // 2 if lv < 5 else 8)
        idx0, said = None, []
        leads = ["Después,", "También anduvo bien", "Y"]
        for i, o in enumerate(top[:n_top]):
            k = (d - o["fecha"]).days
            mm = o["m"]
            w = when(o["fecha"], d, rnd)
            lead = "Lo que mejor anduvo fue" if i == 0 else leads[(i - 1) % 3]
            if o["formato"] == "Reel":
                v = partial(mm["repro"], k, rnd)
                nets = " entre Instagram y Tik Tok" if self.cfg["tt"] else ""
                t = f"{lead} {piece(o)}, que salió {w}: va por {approx(v)} reproducciones{nets}."
                said.append(f"{fmt_note(o)}: {num(v)} reproducciones")
            elif o["formato"] == "Newsletter":
                v = partial(mm["alcance"], k, rnd)
                t = (f"{'Lo más importante fue' if i == 0 else 'Después,'} el {tema(o)}, que salió {w}: lo abrieron "
                     f"{approx(v)} personas, sobre {approx(mm.get('subs', v * 2))} suscriptores, y van "
                     f"{words(max(1, partial(mm.get('clics', 0), k, rnd)))} clics.")
                said.append(f"{fmt_note(o)}: {num(v)} aperturas")
            else:
                v = partial(mm["alcance"], k, rnd)
                g = mm.get("guardados", 0)
                gs = f" y ya tiene {words(partial(g, k, rnd))} guardados" if o["formato"] == "Carrusel" and g >= 20 else ""
                if o["formato"] == "Historias":
                    lead = {"También anduvo bien": "También anduvieron bien"}.get(lead, lead)
                    t = f"{lead} {piece(o)}, {w}: las vieron {approx(v)} personas."
                    if lv >= 7 and mm.get("inter") and re.search(r"\?|encuesta|quiz|trivia|votá|elegí", o["tema"] +
                                                                 o["visual"], re.I):
                        t += f" Y respondieron {approx(partial(mm['inter'], k, rnd))}, que para historias es mucho."
                else:
                    t = f"{lead} {piece(o)}, {w}: llegó a {approx(v)} cuentas{gs}."
                    if lv >= 8 and i == 0 and mm.get("inter") and not gs:
                        t += f" Y tuvo {approx(partial(mm['inter'], k, rnd))} interacciones entre likes y comentarios."
                said.append(f"{fmt_note(o)}: {num(v)} de alcance")
            if i == 0:
                t = self.pick(["Arranco con la semana pasada. ", "Primero, lo de la semana pasada. ",
                               "La semana pasada. "]) + t
            j = self.say("A", t)
            idx0 = j if idx0 is None else idx0
            if i == 0:
                self._why(o, True)
            elif lv >= 1 + i or lv >= 5:
                self._why(o, False)
        rest = top[n_top:][:4]
        if rest:
            self.say("A", self.pick(["Lo demás estuvo en la media: ", "El resto, normal, en el promedio del mes: ",
                                     "Lo otro anduvo dentro de lo esperado: "]) + ", ".join(piece(o) for o in rest) + ".")
            if lv >= 3:
                self.say("C", self.pick(["Perfecto.", "Bien, bien.", "Dale."]))
        mtd = [o for o in self.rows if (o["fecha"].year, o["fecha"].month) == (d.year, d.month) and o["fecha"] < d
               and o["status"] == "Publicado" and o["m"]]
        if lv >= 3 and len(mtd) >= 4:
            tot = sum(partial(o["m"]["alcance"], (d - o["fecha"]).days, rnd) for o in mtd)
            rp = sum(partial(o["m"]["repro"], (d - o["fecha"]).days, rnd) for o in mtd if o["formato"] == "Reel")
            self.say("A", f"Y en lo que va de {MESES[d.month - 1]}, sumando las {words(len(mtd))} piezas que salieron, "
                          f"llevamos {approx(tot)} cuentas alcanzadas" +
                     (f" y {approx(rp)} reproducciones de reels." if rp else "."))
            self.say("C", self.pick(["¿Y eso viene mejor que el mes pasado?", "¿Eso es mucho o poco para esta altura?"]))
            prev = (d.replace(day=1) - dt.timedelta(days=1))
            pr = [o for o in CL.month_rows(self.c, prev.year, prev.month) if o["m"] and o["fecha"].day < d.day] \
                if (prev.year, prev.month) in CB.months(self.c) else []
            ptot = sum(o["m"]["alcance"] for o in pr)
            if ptot:
                r = tot / ptot
                self.say("A", "Viene un poco mejor que el mes pasado a esta altura." if r > 1.05 else
                         "Viene parecido al mes pasado a esta altura." if r > 0.92 else
                         "Viene un poco abajo del mes pasado, pero el mes pasado tuvo más piezas a esta altura.")
            else:
                self.say("A", "Está bien. El número completo va en el cierre del mes.")
            self.details.append((f"Acumulado de {MESES[d.month - 1]}", f"{len(mtd)} piezas publicadas en el mes, "
                                 f"{num(tot)} cuentas alcanzadas al día de la reunión.", len(self.turns) - 3))
        if lv >= 7:
            self._month_close()
        if lv >= 2:
            self.say("A", self.pick(["En comunidad, semana tranquila. ", "De comunidad, nada raro. ",
                                     "Comentarios y mensajes, todo normal. "]) + COMMUNITY[self.c])
            self.say("C", self.pick(["Bien.", "Perfecto, así está bien.", "Dale. Si aparece algo raro, avísenme."]))
            if lv >= 10:
                self.say("C", "¿Y por privado?")
                self.say("A", COMMUNITY2[self.c])
        if lv >= 6 and len(top) > 1:
            q, a = self.pick([("Una pregunta: ¿los números que me pasás son de las dos redes juntas?",
                               "Sí, es alcance sumado, sin duplicar. En el reporte va separado por red."),
                              ("¿Y eso es alcance o impresiones?", "Alcance, cuentas únicas. Impresiones son bastante "
                               "más, pero preferimos mirar esto.")])
            self.say("C", q)
            self.say("A", a)
        self.details.append(("Semana anterior", "Repasaron lo publicado la semana anterior: " + "; ".join(said[:3]) +
                             " (datos parciales al día de la reunión).", idx0))

    def _month_close(self):
        """Early in the month, for clients without a monthly report: how the previous month closed."""
        d, rnd = self.d, self.rnd
        if d.day > 15:
            return
        prev = d.replace(day=1) - dt.timedelta(days=1)
        if (prev.year, prev.month) not in CB.months(self.c) or (prev.year, prev.month) in CL.report_months(self.c) \
                and self.c != "R6":
            return
        pr = [o for o in CL.month_rows(self.c, prev.year, prev.month) if o["status"] == "Publicado" and o["m"]]
        if len(pr) < 4:
            return
        tot = sum(partial(o["m"]["alcance"], (d - o["fecha"]).days, rnd) for o in pr)
        best = max(pr, key=lambda o: self._val(o) * (0.3 if o["formato"] == "Reel" else 1))
        mes = MESES[prev.month - 1]
        j = self.say("A", f"Y un cierre rápido de {mes}, ya con el mes completo: salieron {words(len(pr))} piezas y "
                          f"sumamos {approx(tot)} cuentas alcanzadas. La que más anduvo fue {piece(best)}, el "
                          f"{best['fecha'].day}.")
        self.say("C", self.pick(["¿Eso me lo podés mandar por escrito? Para pasárselo a la dirección.",
                                 "Buenísimo. ¿Me lo pasás en un mail cortito?", "Bien. ¿Y eso cómo está?"]))
        if self.turns[-1][1].startswith("¿Y eso"):
            self.say("A", "Está bien, en línea con lo que venimos haciendo. Lo importante es que no bajó.")
        else:
            self.say("A", "Sí, te mando los números por mail hoy.")
            self.steps.append(("A", f"Enviar por mail los números de cierre de {mes}."))
        self.details.append((f"Cierre de {mes}", f"{len(pr)} piezas publicadas, {num(tot)} cuentas alcanzadas; la "
                             f"pieza con mejor resultado fue {fmt_note(best)} ({ddmm(best['fecha'])}).", j))

    def _why(self, o, first):
        """The client reacts and someone says why it worked, with the comparison against the last two months."""
        avg = self.avg.get(o["formato"])
        fin = self._val(o)
        if first:
            q = self.pick(["¿Y eso es bueno? Comparado con lo que venía haciendo, digo.", "Buenísimo. ¿Está arriba de lo "
                           "normal?", "Ah, mirá. ¿Y cómo viene contra los otros?"])
            self.say("C", q)
            if avg:
                r = fin / avg
                cmp = ("Sí, va a terminar bastante arriba del promedio de los últimos dos meses." if r > 1.25 else
                       "Sí, ya está arriba del promedio de los últimos meses." if r > 1.05 else
                       "Está en la media de los últimos meses, que está bien." if r > 0.9 else
                       "Está un poco abajo del promedio, pero todavía está sumando.")
            else:
                cmp = "Es de lo mejor que tuvimos este mes."
            self.say("A", cmp + " " + self.pick(WHY.get(o["formato"], WHY["Post"])))
            if self.level >= 3:
                self.say("B", self.pick(["Y la portada ayudó, la elegimos pensando en el celular.",
                                         "Lo armamos con material propio, que siempre rinde más que el de banco.",
                                         "Probamos un texto más corto en pantalla y se nota."]) if not self.b_copy else
                         self.pick(["Y el copy era corto, con una pregunta al final, eso trae comentarios.",
                                    "En el copy probamos arrancar con una pregunta y funcionó."]))
        else:
            self.say("C", self.pick(["Ese me gustó mucho.", "Ah, ese lo vi.", "Bien.", "Qué bueno."]))
            if avg and fin / avg > 1.1:
                self.say("A", self.pick(["Ese también va a quedar arriba del promedio.", "Ese también está arriba de "
                                         "lo normal.", "Ese también viene muy bien, arriba de la media."]) + " " + self.pick(
                    WHY.get(o["formato"], WHY["Post"])))

    def b_line(self, o):
        key = (o["fecha"], o["tema"])
        if key in self.described:
            return "Es el que les conté recién."
        self.described.add(key)
        out = self._b_line(o)
        if any(out in t for _, t in self.turns):
            out = "También " + out[:1].lower() + out[1:]
        return out

    def _b_line(self, o):
        cl = copy_line(o)
        if cl and "{}" in cl:
            cl = cl.replace("{}", self.pick(["el copy arranca:", "el texto dice:", "el copy dice:", "arranca con"]), 1)
        vl = visual_line(o)
        if self.b_copy and cl:
            return end(cl[:1].upper() + cl[1:])
        if len(vl.split()) < 6 and cl:
            return end(vl[:1].upper() + vl[1:] + ", y " + cl)
        return end(vl[:1].upper() + vl[1:])

    # -- this week
    def _this_week(self):
        d, F, rnd, lv = self.d, self.first, self.rnd, self.level
        wk = [o for o in self.rows if d <= o["fecha"] <= d + dt.timedelta(days=6)]
        if not wk:
            return
        items = [f"{when(o['fecha'], d, rnd, o['hora'])} {piece(o)}" for o in wk]
        chunks = [items[i:i + 4] for i in range(0, len(items), 4)]
        j0 = None
        for i, ch in enumerate(chunks):
            lead = self.pick(["Esta semana: ", "Vamos con esta semana. ", "Ahora, lo de esta semana: "]) if i == 0 else \
                self.pick(["Después, ", "Y ", "Sigo: "])
            body = ", ".join(ch[:-1]) + (" y " if len(ch) > 1 else "") + ch[-1] + "."
            if lead.endswith(". "):
                body = body[:1].upper() + body[1:]
            j = self.say("A", lead + body)
            j0 = j if j0 is None else j0
            if i < len(chunks) - 1:
                self.say("C", self.pick(["Ajá.", "Dale.", "Sí.", "Bien."]))
        notes = [f"{fmt_note(o)} ({ddmm(o['fecha'])})" for o in wk[:6]]
        tw = "Esta semana salen " + ", ".join(notes) + ("" if len(wk) <= 6 else f" y {len(wk) - 6} piezas más")
        pend = [o for o in wk if o["status"] != "Publicado" or o["apr"] == "Pendiente" or
                (o["apr"] and "/" in o["apr"] and self._apr_date(o) > d)]
        for o in wk:
            sc = split_comment(o["com"])
            if not sc:
                continue
            who, kind, txt = sc
            role = self.cfg["aka"].get(who)
            if role and role not in self.who:
                role = None
            if role and kind == "req":
                self.say(role, self.pick(["Ah, y sobre", "Una cosa sobre", "Y con respecto a"]) +
                         f" {piece(o)}: {spoken_req(txt)}.")
                self.say("A", (self.pick(["Sí, ya está aplicado.", "Sí, lo vimos, ya quedó así en la versión final.",
                                          f"Ya está, lo corrigió {F['B']}.", "Sí, sí, quedó así."])
                               if "?" not in txt else self.pick(["Sí, se puede. Va con esa.", "Sí, va así."])))
                self.steps.append(("B", f"Verificar en {fmt_note(o)} el cambio pedido ({txt}) antes de publicar el "
                                        f"{ddmm(o['fecha'])}."))
                tw += f". {self.who[role]} pidió en {fmt_note(o)}: {txt}"
            elif role and kind == "info":
                self.say(role, f"Sobre {piece(o)}: {txt}.")
                self.say("A", self.pick(["Perfecto, gracias.", "Buenísimo, gracias por avisar.", "Dale, anotado."]))
            elif role and kind == "ok" and lv >= 2:
                self.say(role, self.pick([f"El de {tema(o)} me encantó, eh.", f"El de {tema(o)} está muy bueno."]))
                self.say("B", self.pick(["Gracias.", "Qué bueno, gracias.", "Buenísimo, gracias."]))
            elif not role:
                name = THIRD.get(who, who)
                if kind == "req":
                    nm = name + "," if ", de " in name else name
                    self.say("A", f"En {piece(o)}, {nm} marcó: {txt}. Ya está aplicado.")
                    self.say("C", self.pick(["Perfecto.", "Bien.", "Genial, gracias."]))
                elif kind == "info" and lv >= 1:
                    nm = name + "," if ", de " in name else name
                    self.say("A", f"En {piece(o)}, {nm} nos confirmó que {txt}.")
                elif lv >= 2:
                    self.say("A", f"{piece(o)[:1].upper() + piece(o)[1:]} ya lo revisó {name}, dio el OK.")
        if pend and not self.spec.get("pend_said"):
            self.say("A", "De esta semana nos falta el OK de " + ", ".join(piece(o) for o in pend) +
                     self.pick([". ¿Lo pueden ver hoy?", ". Si lo pueden ver hoy, mejor."]))
            self.say("C", self.pick(["Sí, hoy a la tarde lo miro.", "Dale, lo veo hoy."]))
            tw += ". Falta la aprobación de " + ", ".join(clean(o["tema"]) for o in pend)
        nb = 0 if lv < 1 else 1 if lv < 3 else 2 if lv < 5 else 5 if lv < 7 else 8
        fmts = ("Reel", "Carrusel", "Post", "Newsletter") + (("Historias",) if lv >= 7 else ())
        cand = [o for o in wk if o["formato"] in fmts]
        cand.sort(key=lambda o: (o["formato"] != "Reel", o["formato"] != "Carrusel", o["fecha"]))
        for o in cand[:nb]:
            self.say("A", self.pick([f"{F['B']}, ¿querés contar {piece(o)}?", f"{F['B']}, contá {piece(o)}, así lo "
                                     "tienen en la cabeza.", f"{F['B']}, ¿les contás {piece(o)}?"]))
            self.say("B", "Sí. " + self.b_line(o))
            self.say("C", self.pick(["Me gusta.", "Buenísimo.", "Dale, perfecto.", "Bien. Me gusta cómo queda."]))
            if o["formato"] == "Reel" and lv >= 4 and not self.hour_said:
                self.hour_said = True
                self.say("A", f"Ese lo programamos {hour_words(o['hora'])}, que es cuando más se ve.")
        self.details.append(("Esta semana", tw + ".", j0))

    def _rest_of_month(self):
        """What is left of the current month after this week (approved already): dated pieces and reels."""
        d, F, rnd, lv = self.d, self.first, self.rnd, self.level
        if lv < 1 or self.spec.get("skip_rest"):
            return
        lim = d + dt.timedelta(days=6)
        rest = [o for o in self.rows if o["fecha"] > lim and (o["fecha"].year, o["fecha"].month) == (d.year, d.month)]
        if not rest:
            return
        dset = {x for x, _ in CB.dated(self.c, d.year, d.month)}
        key = [o for o in rest if o["fecha"] in dset and o["formato"] != "Historias"]
        more = [o for o in rest if o not in key and o["formato"] in ("Reel", "Carrusel", "Newsletter")]
        show = sorted((key + more)[:1 + lv // 2], key=lambda o: (o["fecha"], o["hora"]))
        if not show:
            return
        mes = MESES[d.month - 1]
        if lv >= 7:
            extra = [o for o in rest if o not in show and o["formato"] != "Historias"][:2]
            show = sorted(show + extra, key=lambda o: (o["fecha"], o["hora"]))
        j = self.say("A", self.pick([f"Del resto de {mes}, lo más importante: ", f"Y lo que queda de {mes}: ",
                                     f"Para el resto de {mes}, ya aprobado: "]) +
                     join_y([f"el {o['fecha'].day} {piece(o)}" for o in show]) + ".")
        if lv >= 3:
            o = show[0]
            self.say("C", self.pick([f"¿El de {tema(o)} ya está listo?", f"¿Cómo viene el de {tema(o)}?"]))
            self.say("B", "Sí, está terminado. " + self.b_line(o))
            self.say("C", self.pick(["Buenísimo.", "Me gusta.", "Dale."]))
            if lv >= 8 and len(show) > 1:
                o = show[1]
                self.say("C", self.pick([f"¿Y el de {tema(o)}?", f"¿Y el de {tema(o)} cómo quedó?"]))
                self.say("B", "También. " + self.b_line(o))
                self.say("C", self.pick(["Bien.", "Perfecto.", "Me gusta cómo queda."]))
        else:
            self.say("C", self.pick(["Bien.", "Perfecto.", "Dale."]))
        if lv >= 8:
            self._mix()
        self.details.append((f"Resto de {mes}", "Quedan programadas, ya aprobadas: " +
                             ", ".join(f"{fmt_note(o)} ({ddmm(o['fecha'])})" for o in show) + ".", j))

    def _mix(self):
        d = self.d
        mrows = [o for o in self.rows if (o["fecha"].year, o["fecha"].month) == (d.year, d.month) and o.get("p")]
        cnt = {}
        for o in mrows:
            cnt[o["p"]] = cnt.get(o["p"], 0) + 1
        if len(cnt) < 3:
            return
        top = sorted(cnt.items(), key=lambda kv: -kv[1])
        def pil(p):
            return p if p in ("Fechas",) or p[:1].isupper() and p.split()[0] in _KEEP else p.lower()
        self.say("C", self.pick([f"Una pregunta: ¿cómo quedó repartido {MESES[d.month - 1]}? Para ver que no quede todo "
                                 "en un solo tema.", "¿Y cómo viene el mes por temas? Me lo preguntaron acá."]))
        self.say("A", "Te digo: " + join_y([f"{words(n)} de {pil(p)}" for p, n in top[:4]]) +
                 (", y el resto de fechas especiales." if len(top) > 4 else "."))
        self.say("C", self.pick(["Está bien así.", "Me parece equilibrado.", "Bien, gracias."]))

    def _apr_date(self, o):
        dd, mm = (int(x) for x in o["apr"].split("/"))
        y = o["fecha"].year - (1 if mm > o["fecha"].month + 1 else 0)
        return dt.date(y, mm, dd)

    # -- next month
    def _next_month(self):
        d, F, rnd, sp, lv = self.d, self.first, self.rnd, self.spec, self.level
        if sp.get("skip_next"):
            return
        y, m = (d.year + d.month // 12, d.month % 12 + 1)
        mes = MESES[m - 1]
        if (y, m) not in CB.months(self.c):
            for role, t in sp.get("nogrilla", []):
                self.say(role, self.fmt(t))
            return
        s, a = CB.sent_date(self.c, y, m), CB.approve_date(self.c, y, m)
        nxt = sorted([o for o in self.rows if (o["fecha"].year, o["fecha"].month) == (y, m)],
                     key=lambda o: (o["fecha"], o["hora"]))
        dated = list(CB.dated(self.c, y, m))
        walk = []
        if d < s - dt.timedelta(days=9):
            j = self.say("A", self.pick([f"Para {mes} todavía estamos lejos: la grilla la mandamos a fin de mes, como "
                                         "siempre.", f"La grilla de {mes} sale a fin de mes, como siempre."]) +
                         (" Lo que ya tenemos en el radar: " + join_y(
                             [f"{dated_name(it)} el {x.day}" for x, it in dated[:3]]) + "." if dated else ""))
            prev_n = 0
            if lv >= 7 and nxt:
                dset0 = {x for x, _ in dated}
                pv = [o for o in nxt if o["formato"] in ("Reel", "Carrusel") and o["fecha"] not in dset0][:2 + (lv >= 9)]
                if pv:
                    self.say("A", "Igual ya estamos pensando algunas cosas: " + join_y(
                        [f"{piece(o)}" for o in pv]) + ". Todavía en borrador.")
                    self.say("C", self.pick(["¿Y el primero cómo lo imaginan?", "Contame un poco más del primero.",
                                             "¿El primero qué sería?"]))
                    self.say("B", self.b_line(pv[0]))
                    if lv >= 9 and len(pv) > 1:
                        self.say("C", self.pick(["¿Y el otro?", "Me gusta. ¿Y el segundo?"]))
                        self.say("B", self.b_line(pv[1]))
                    prev_n = len(pv)
            self.say("C", self.pick(["Dale. Si aparece algo de nuestro lado te aviso antes.",
                                     "Perfecto. Cualquier cosa que surja te escribo.", "Bien."]))
            self.details.append((f"Grilla de {mes}", f"Se envía a fin de mes ({ddmm(s)})." + (
                " Fechas previstas: " + ", ".join(f"{dated_name(it)} ({ddmm(x)})" for x, it in dated[:3]) + "."
                if dated else ""), j))
            self.steps.append(("A", f"Enviar la grilla de {mes} el {ddmm(s)}."))
        elif d < s:
            j = self.say("A", self.pick([f"Pasamos a {mes}. La grilla se las mando el {DIAS[s.weekday()]} {s.day} y "
                                         f"necesitaríamos el OK el {DIAS[a.weekday()]} {a.day} para programar con tiempo."
                                         " Les adelanto lo más importante.",
                                         f"Y {mes}: la grilla la tenemos casi lista. Sale el {DIAS[s.weekday()]} {s.day}"
                                         f" y el OK lo necesitamos para el {DIAS[a.weekday()]} {a.day}. Les cuento por "
                                         "arriba."]))
            self.details.append((f"Grilla de {mes}", f"Brote Sur envía la grilla el {ddmm(s)} para aprobar el "
                                 f"{ddmm(a)}.", j))
            if not nxt:
                self.turns[j] = (self.turns[j][0], self.turns[j][1].replace(" Les adelanto lo más importante.", "")
                                 .replace(" Les cuento por arriba.", ""))
            self.steps.append(("A", f"Enviar la grilla de {mes} el {ddmm(s)} para aprobación el {ddmm(a)}."))
            walk = nxt
        elif d <= a:
            j = self.say("A", self.pick([f"La grilla de {mes} se las mandamos el {DIAS[s.weekday()]}. ¿La pudieron ver?",
                                         f"Y la grilla de {mes}, que se las mandé el {s.day}: ¿la llegaron a mirar?"]))
            if d == a:
                self.say("C", self.pick(["Sí, la vi anoche. Está aprobada, te lo pongo por mail después de la reunión.",
                                         "Sí. Para mí está bien, te la apruebo hoy."]))
                self.steps.append(("C", f"Confirmar por mail la aprobación de la grilla de {mes}."))
            else:
                self.say("C", self.pick([f"La estoy mirando. Te la devuelvo aprobada el {DIAS[a.weekday()]}.",
                                         f"Empecé a verla. El {DIAS[a.weekday()]} te la apruebo."]))
                self.steps.append(("C", f"Aprobar la grilla de {mes} el {ddmm(a)}."))
            self.details.append((f"Grilla de {mes}", f"Brote Sur la envió el {ddmm(s)}; la aprobación queda para el "
                                 f"{ddmm(a)}.", j))
            walk = nxt
        if not walk:
            return
        lim = 2 + 2 * lv
        dset = {x for x, _ in dated}
        key = [o for o in walk if o["fecha"] in dset and o["formato"] != "Historias"]
        rest = [o for o in walk if o not in key and o["formato"] in ("Reel", "Carrusel", "Newsletter")]
        show = sorted((key + rest)[:lim], key=lambda o: (o["fecha"], o["hora"]))
        seen = d >= s
        com_rows = [o for o in walk if seen and split_comment(o["com"]) and
                    self.cfg["aka"].get(split_comment(o["com"])[0]) in self.who and split_comment(o["com"])[1] != "ok"]
        for o in com_rows:
            if o not in show:
                show.append(o)
        show.sort(key=lambda o: (o["fecha"], o["hora"]))
        for i, o in enumerate(show):
            t = f"{'El' if i == 0 else rnd.choice(['Después, el', 'El', 'Y el'])} {o['fecha'].day} va {piece(o)}."
            self.say("A", t)
            sc = split_comment(o["com"])
            role = self.cfg["aka"].get(sc[0]) if sc else None
            if seen and sc and role in self.who and sc[1] != "ok":
                rq = spoken_req(sc[2])
                if rq[:1].isupper() and rq.split()[0] not in _KEEP:
                    rq = rq[:1].lower() + rq[1:]
                self.say(role, ("Ahí, " if sc[1] == "req" else "Sobre ese: ") + rq + ".")
                self.say("A", self.pick(["Anotado.", "Dale, lo cambiamos.", "Perfecto, lo sumamos."]))
            elif lv >= 2 and rnd.random() < 0.5:
                self.say("C", self.pick(["¿Y el texto de ese?", "¿Y ese cómo lo pensaron?", "¿Qué dice ese?"]) if
                         self.b_copy else self.pick(["¿Ese con qué material va?", "¿Y ese cómo lo pensaron?",
                                                     "¿Qué fotos van ahí?"]))
                self.say("B", self.b_line(o))
            elif rnd.random() < 0.5:
                self.say("C", self.pick(["Bien.", "Me gusta.", "Dale.", "Perfecto.", "Ese me encanta."]))
        self.say("A", self.pick(["Lo demás, lo de siempre. Ya lo ven en la grilla.", "El resto lo ven en la grilla, "
                                 "no hay sorpresas.", "Y lo demás está en la grilla."]))

    # -- report
    def _report(self):
        d = self.d
        if self.spec.get("skip_report"):
            return
        best = None
        for y, m in CL.report_months(self.c):
            rs = CL.report_sent(self.c, y, m)
            if rs and d - dt.timedelta(days=12) <= rs <= d + dt.timedelta(days=7):
                best = (y, m, rs)
        if not best:
            return
        y, m, rs = best
        mes = MESES[m - 1]
        quarter = self.c == "R6"
        name = "el reporte del trimestre" if quarter else f"el reporte de {mes}"
        note = "reporte trimestral" if quarter else f"reporte de {mes}"
        rep = CB.bank(self.c).REPORT["months"].get((y, m), {})
        learn = [x for x in rep.get("learn", []) if "{" not in x[0] + x[1]]
        if rs > d:
            j = self.say("A", f"Y {name} sale el {DIAS[rs.weekday()]} {rs.day}.")
            self.details.append(("Reporte", f"El {note} se envía el {ddmm(rs)}.", j))
            self.steps.append(("A", f"Enviar {name} el {ddmm(rs)}."))
            return
        when_s = "hoy a la mañana" if rs == d else f"el {DIAS[rs.weekday()]}" if (d - rs).days < 6 else \
            f"el {DIAS[rs.weekday()]} {rs.day}"
        j = self.say("A", f"Una cosa más: {name} se los mandamos {when_s}. " + (
            "¿Lo pudieron ver?" if rs != d else "Cuando lo vean, cualquier duda me escriben."))
        if rs != d:
            self.say("C", self.pick(["Lo miré por arriba, sí.", "Lo abrí pero no lo leí entero todavía.",
                                     "Sí, lo leí. Está muy claro."]))
        if learn:
            t, txt = learn[0]
            self.say("A", f"Lo más importante: {t[:1].lower() + t[1:]}. {txt}")
            self.say("C", self.pick(["Tiene sentido.", "Sí, coincido.", "Me parece bien. Lo hablo acá también.",
                                     "Interesante. Después lo vemos con más tiempo."]))
            if self.level >= 3 and len(learn) > 1:
                t2, txt2 = learn[1]
                self.say("A", f"Y lo otro: {t2[:1].lower() + t2[1:]}. {txt2}")
                self.say("C", self.pick(["Sí, eso lo vi.", "Bien.", "Totalmente."]))
            self.details.append(("Reporte", f"El {note} se envió el {ddmm(rs)}. Punto principal: {t}.", j))
        else:
            self.details.append(("Reporte", f"El {note} se envió el {ddmm(rs)}.", j))

    # -- special and close
    def _special(self, pos):
        """The hand-written block of the call (and any extra blocks) placed at `pos`."""
        blocks = ([self.spec] if self.spec.get("turns") and self.spec.get("pos", "end") == pos else []) + \
            [b for b in self.spec.get("extra", []) if b["pos"] == pos]
        for sp in blocks:
            base = len(self.turns)
            for role, t in sp["turns"]:
                self.say(role, self.fmt(t))
            for title, text, pref in sp.get("details", []):
                pref = self.fmt(pref)
                i = next(i for i in range(max(0, base - 1), len(self.turns)) if self.turns[i][1].startswith(pref) or
                         (" " + pref) in self.turns[i][1])
                self.details.append((title, text, i))
            self.steps += sp.get("steps", [])

    def _close(self):
        d, F, lv = self.d, self.first, self.level
        if self.spec.get("close"):
            for role, t in self.spec["close"]:
                self.say(role, self.fmt(t))
            return
        self.say("A", self.pick(["Bueno, creo que eso es todo de mi lado. ¿Algo más de ustedes?",
                                 "Eso es todo lo que tenía. ¿Algo más?", f"Bueno, {F['C']}, eso es lo mío. ¿Algo de tu "
                                 "lado?"]))
        self.say("C", self.pick(["No, por mi lado está todo.", "No, todo bien. Gracias.", "Nada más. Bien ahí."]))
        if "D" in self.who:
            self.say("D", self.pick(["Nada de mi lado.", "Todo bien por acá."]))
        own = [spoken_step(t) for r, t in self.steps if r == "A" and t.startswith("Enviar")][:2]
        if lv >= 1 and own:
            self.say("A", "Entonces quedamos así: " + " y ".join(own) + ". Lo demás, como siempre, por mail.")
        if lv >= 9:
            self._next_call()
        fri = d.weekday() == 4
        self.say("C", self.pick(["Gracias, chicos. " + ("Buen finde." if fri else "Buena semana."),
                                 "Gracias. Nos vemos la semana que viene."]))
        self.say("B", self.pick(["Chau, gracias.", "Chau.", "Chau, " + ("buen finde." if fri else "buena semana.")]))
        self.say("A", self.pick(["Chau, chau.", "Chau. Gracias.", "Gracias, chau."]))

    # -- notes
    def _next_call(self):
        nd = self.d + dt.timedelta(days=7)
        self.say("C", self.pick([f"¿La semana que viene seguimos el {DIAS[nd.weekday()]} a la misma hora?",
                                 f"¿Mantenemos el {DIAS[nd.weekday()]} que viene a esta hora?"]))
        self.say("A", self.pick(["Sí, misma hora. Te queda la invitación de siempre.",
                                 "Sí, igual que siempre. Si hay que moverla te aviso."]))

    def summary(self):
        names = sorted(self.who.values())
        ppl = ", ".join(names[:-1]) + " y " + names[-1]
        s = f"{ppl} repasaron los resultados de la semana anterior y lo que se publica esta semana"
        y, m = (self.d.year + self.d.month // 12, self.d.month % 12 + 1)
        if any(t.startswith("Grilla de") for t, _, _ in self.details):
            s += f", y revisaron la grilla de {MESES[m - 1]}"
        s += "."
        if self.spec.get("summary"):
            s += " " + self.fmt(self.spec["summary"])
        return s


def spoken_step(t):
    t = re.sub(r" para aprobación el \d+/\d+", "", t.rstrip("."))
    t = re.sub(r"el (\d+)/\d+", r"el \1", t)
    return re.sub(r"^Enviar ", "les mando ", t)


def fmt_note(o):
    f = {"Historias": "las historias", "Newsletter": "el newsletter"}.get(o["formato"], "el " + o["formato"].lower())
    t = o["tema"].replace("«", "").replace("»", "")
    return f"{f} «{t}»" if o["formato"] != "Newsletter" else f"el {t}"


def dated_name(it):
    t = clean(it["tema"] if isinstance(it, dict) else str(it))
    m = re.match(r"Serie (.+?) cap\. (\d+)", t)
    if m:
        return f"el capítulo {m.group(2)} de {m.group(1)}"
    t = re.sub(r" 20\d\d(?=:|$)", "", t)
    t = t.split(": ")[0] if ": " in t else t
    first = t.split(" ")[0]
    if first in _LOWER_OK or (first not in _KEEP and not first[:1].isdigit() and t[1:2].islower()):
        t = t[:1].lower() + t[1:]
    return t


def join_y(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


def small_talk(c, d, rnd, long):
    m = d.month
    season = "ver" if m in (12, 1, 2) else "oto" if m in (3, 4, 5) else "inv" if m in (6, 7, 8) else "pri"
    pool = {
        "ver": [[("C", "¿Cómo están con este calor?"), ("A", "Derretidos. Ayer en la oficina el aire no daba abasto.")],
                [("A", "¿Cómo viene el verano por allá?"), ("C", "Tranquilo. Medio equipo está de vacaciones, así que "
                                                            "estoy cubriendo a todo el mundo.")],
                [("C", "¿Ustedes ya se tomaron vacaciones?"), ("A", "Algunos sí. Yo todavía no, a ver si me escapo unos "
                                                                   "días más adelante.")]],
        "oto": [[("C", "Por fin refrescó un poco."), ("A", "Sí, a la mañana ya hace falta campera.")],
                [("A", "¿Cómo arrancaron la semana?"), ("C", "Movida, con varias cosas a la vez. Lo normal.")]],
        "inv": [[("C", "Qué frío hace hoy."), ("A", "Terrible. Vine con bufanda y gorro y no alcanzó.")],
                [("A", "¿Cómo andan por allá con el frío?"), ("C", "Bien, abrigados. Ayer amaneció con escarcha.")]],
        "pri": [[("C", "Qué lindo día hoy."), ("A", "Sí, por fin primavera de verdad.")],
                [("A", "¿Cómo viene el mes?"), ("C", "Cargado, como siempre.")]],
    }[season]
    local = {
        "R7": {"inv": [("C", "Acá nevó toda la noche. La ciudad está llena de turistas."),
                       ("A", "Qué lindo. Acá solo frío y lluvia.")],
               "ver": [("C", "Acá arrancó la temporada, el taproom explota a la tarde."),
                       ("A", "Buenísimo. Eso se ve en los comentarios también.")]},
        "R2": {"inv": [("C", "Acá estamos con la poda, la finca está llena de gente."),
                       ("A", "Qué lindo. Eso da para historias.")],
               "ver": [("C", "Acá estamos mirando el cielo todos los días por el granizo."),
                       ("A", "Ojalá no caiga nada.")]},
        "R4": {"*": [("C", "Disculpen el ruido de fondo, estoy en el mostrador. Está entrando gente desde temprano."),
                     ("A", "No hay problema, te escuchamos bien.")]},
        "R6": {"*": [("C", "Tengo un paciente a las dos, así que si les parece vamos al grano."),
                     ("A", "Dale, lo hacemos corto.")]},
    }.get(c, {})
    first = local.get(season) or local.get("*")
    out = first if first else rnd.choice(pool)
    if long:
        extra = [p for p in pool if p != out and p[0][0] != out[-1][0]]
        if extra:
            out = out + rnd.choice(extra)
    return out


# ------------------------------------------------------------------ specials (hand-written, one per call)
from .meet_status_spec import SPEC  # noqa: E402


def build(mid, date, client, bs):
    """A status call: target length from R('st-len', mid), 8 to 15 minutes."""
    d = dt.date.fromisoformat(date)
    sp = SPEC.get(mid, {})
    call = Call(mid, d, client, bs, sp)
    target = R("st-len", mid).uniform(8.4, 14.6) * 60
    chosen = None
    for level in range(0, 11):
        call.build(level)
        _, dur = timeline(call.turns, mid)
        chosen = level
        if dur >= target:
            break
    if dur > 15.2 * 60 and chosen > 0:
        call.build(chosen - 1)
    org = (call.who["A"], PEOPLE[bs[0]]["email"])
    title = f"Brote Sur x {CLIENT[client]['title']} - Status semanal"
    m = Meeting(mid, title, at(d, sp.get("hora", CLIENT[client]["hora"])), org, sorted(call.who.values()),
                call.turns, call.summary(), call.details, [(call.who.get(r, r), t) for r, t in call.steps])
    m.client, m.confidencial = client, False
    return m


def status_meetings():
    """The 33 «Status semanal» calls of reuniones.csv: 32 from the engine and MEET-26, written by hand in meet_claves."""
    from .base import rows
    from .meet_claves import meet_06, meet_26
    hand = {"MEET-26": (meet_26, "R8"), "MEET-06": (meet_06, "R1")}
    out = []
    for t in rows("reuniones.csv"):
        if not t["hecho"].startswith("Status") and t["id"] not in hand:
            continue
        if t["id"] in hand:
            if not t["hecho"].startswith("Status"):
                continue
            fn, c = hand[t["id"]]
            m = fn()
            m.client, m.confidencial = c, False
        else:
            m = build(t["id"], t["fecha"], t["client"], t["participantes"].split("|"))
        out.append(m)
    return sorted(out, key=lambda m: m.start)
