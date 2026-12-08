"""Aggregations over the books (the vouchers of the ground truth)."""
from collections import defaultdict
from decimal import Decimal

from .base import V, VOUCHERS, Z

ACCOUNT = V.ACCOUNT


def vouchers(co):
    return [v for v in VOUCHERS if v["company"] == co]


def opening(co):
    """Balance per account at 31 May 2026 (after closing FY 2025/26)."""
    out = defaultdict(lambda: Z)
    for v in V.VOUCHERS:
        if v["company"] == co and v["date"] <= V.OPEN_DATE:
            for l in v["lines"]:
                out[l["account"]] += l["amount"]
    return {a: x for a, x in out.items() if x}


def movements(co, d0, d1, skip=()):
    out = defaultdict(lambda: Z)
    for v in V.VOUCHERS:
        if v["company"] == co and d0 <= v["date"] <= d1 and v["src"] not in skip and v["src"] not in ("IB", "YE"):
            for l in v["lines"]:
                out[l["account"]] += l["amount"]
    return out


def balance(co, d):
    out = defaultdict(lambda: Z, opening(co))
    for a, x in movements(co, V.START, d).items():
        out[a] += x
    return out


def is_pl(co, a):
    return V.GROUP_NAME[ACCOUNT[co][a][1]][3] == "RR"


def name(co, a):
    return ACCOUNT[co][a][0]


def partner_balance(co, partner, d, accounts=None):
    t = Z
    for v in V.VOUCHERS:
        if v["company"] == co and v["date"] <= d:
            for l in v["lines"]:
                if l["partner"] == partner and (accounts is None or l["account"] in accounts):
                    t += l["amount"]
    return t
