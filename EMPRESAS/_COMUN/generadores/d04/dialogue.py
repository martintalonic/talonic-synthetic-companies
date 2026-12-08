"""Phrase engine for the Teams transcripts: sentences are composed from fragments and data (names, dates, figures),
and a global counter refuses any sentence of more than four words that was already said three times in all the
transcripts. Short acknowledgements ("Oui.", "D'accord.") may repeat freely. Deterministic: one seeded generator per
meeting and a fixed meeting order."""
import re
from collections import Counter

from . import base as B

USED = Counter()
MAXREP = 3


def reset():
    USED.clear()


def sents(t):
    return [s for s in re.split(r"(?<=[.!?])\s+", t.strip()) if s]


def long_(s):
    return len(s.split()) > 4


def norm(s):
    return s.strip()


QUAL = ["si je me souviens bien de l'échange du {d}", "d'après le relevé du {d}", "en tout cas sur la base de la version {v}",
        "c'est ce qui ressort de la page {p} du support", "à vérifier sur la ligne {p} du tableau", "selon le point fait il y a {n} jours",
        "pour reprendre ce qu'on s'était dit le {d}", "à {n} près", "si on en croit l'extraction de la semaine {w}",
        "comme le montre l'onglet {p}", "à confirmer d'ici le {d}", "dans la version {v} qu'on vous a envoyée"]


def qualify(rr, s):
    q = rr.choice(QUAL).format(d=f"{rr.randint(1, 28):02d}/{rr.randint(6, 11):02d}", v=f"{rr.randint(2, 9)}.{rr.randint(0, 9)}",
                                p=rr.randint(3, 64), n=rr.randint(2, 19), w=rr.randint(23, 48))
    core = s.rstrip(".!?")
    end = s[len(core):] or "."
    return f"{core}, {q}{end}"


class Talk:
    def __init__(self, seed):
        self.rr = B.R("talk", seed)
        self.cues = []

    def ok(self, t):
        return all(USED[norm(s)] < MAXREP for s in sents(t) if long_(s))

    def say(self, spk, gen, tries=40):
        rr = self.rr
        t = None
        for _ in range(tries):
            t = gen(rr) if callable(gen) else (rr.choice(gen) if isinstance(gen, (list, tuple)) else gen)
            if self.ok(t):
                break
        else:
            parts = []
            for s in sents(t):
                k = 0
                while long_(s) and USED[norm(s)] >= MAXREP and k < 10:
                    s = qualify(rr, s)
                    k += 1
                parts.append(s)
            t = " ".join(parts)
        for s in sents(t):
            if long_(s):
                USED[norm(s)] += 1
        self.cues.append((spk, t))
        return t

    def ack(self, spk):
        self.cues.append((spk, self.rr.choice(ACK)))


ACK = ["Oui.", "D'accord.", "Très bien.", "Je vois.", "Ok.", "Exactement.", "Tout à fait.", "Hmm.", "Oui, oui.", "C'est noté.",
       "Bien sûr.", "Effectivement.", "Ah oui.", "Parfait.", "Merci.", "Absolument.", "Oui, c'est ça.", "Entendu.", "Ah, d'accord.",
       "Bon.", "Voilà.", "Ok, merci.", "Ça marche.", "Oui, tout à fait.", "Je note.", "Vas-y.", "Allez-y.", "Pardon ?",
       "Mm-hmm.", "Non, non.", "Oui, vas-y.", "Ah bon ?", "C'est clair.", "Ok, super."]


def P(rr, items):
    return rr.choice(items)


def lc(s):
    return s[0].lower() + s[1:] if s else s


def num(rr, a, b, dec=0):
    x = rr.uniform(a, b)
    return B.D.num(x, dec, " ", ",") if dec else str(int(round(x)))


def date_fr(d):
    return f"{'1er' if d.day == 1 else d.day} {B.MOIS[d.month - 1]}"
