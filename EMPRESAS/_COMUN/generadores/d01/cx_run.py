"""Runner for Brote Sur's contractual documents: one sample per type, or the full set."""
import os

from . import cx_prov as P, cx_serv as V, cx_ofi as O, cx_soc as S, cx_cli as C
from .cx_base import REGISTRY


def samples():
    """(type label, callable) — one document per type, built in its real Drive folder."""
    ots = P.ot_rows()
    s18 = V.recs("S18")[6]
    return [
        ("Proveedores · Contrato marco freelancer (firma electrónica)", lambda: P.build_marco("S03")),
        ("Proveedores · Contrato marco freelancer firmado solo por Brote Sur [TRAMPA]", lambda: P.build_marco("S02")),
        ("Proveedores · Contrato marco freelancer escaneado (cesión de voz)", lambda: P.build_marco("S06")),
        ("Proveedores · Locación de servicios mensual (ajuste anticipado en sep-2025) [TRAMPA]", lambda: P.build_mensual("S09")),
        ("Proveedores · Locación de servicios mensual vencida y pagada en 2026 [TRAMPA]", lambda: P.build_mensual("S05")),
        ("Proveedores · Orden de trabajo firmada", lambda: P.build_ot(ots[0])),
        ("Proveedores · NDA suelto con freelancer", lambda: P.build_nda_free("S07")),
        ("Estudio contable · Propuesta de honorarios", lambda: P.build_estudio("propuesta")),
        ("Estudio contable · Carta de honorarios BORRADOR (.docx) [TRAMPA]", lambda: P.build_estudio("borrador")),
        ("Estudio contable · Carta de honorarios firmada (versión final)", lambda: P.build_estudio("carta")),
        ("Estudio contable · Adenda de ajuste 2026", lambda: P.build_estudio("adenda")),
        ("Rental · Condiciones generales firmadas", lambda: V.build_rental_cg()),
        ("Rental · Presupuesto aceptado", lambda: V.build_rental_presupuesto(s18)),
        ("Rental · Remito de entrega firmado", lambda: V.build_remito(s18, "entrega")),
        ("Rental · Remito de devolución firmado", lambda: V.build_remito(s18, "devolucion")),
        ("Productora · Contrato marco de producción", lambda: V.build_faro_marco()),
        ("Productora · Presupuesto de producción aceptado", lambda: V.build_faro_presupuesto(V.recs("S15")[6])),
        ("Imprenta · Presupuesto aceptado", lambda: V.build_imp_presupuesto(V.recs("S16")[0])),
        ("Limpieza · Contrato (factura por encima de lo pactado) [TRAMPA]", lambda: V.build_limpieza()),
        ("Limpieza · Certificado ART con nómina y no repetición", lambda: V.build_art(V.ART_DATES[0])),
        ("Internet y telefonía · Solicitud de alta + débito", lambda: V.build_fibra_solicitud()),
        ("Internet y telefonía · Condiciones generales del servicio", lambda: V.build_fibra_condiciones()),
        ("Proveedores · Formulario de alta de proveedor", lambda: V.build_alta("S18")),
        ("Seguros · Póliza de caución del alquiler", lambda: O.build_caucion()),
        ("Seguros · Póliza integral de comercio", lambda: O.build_integral(2025)),
        ("Oficina · Nota del locador: actualización del alquiler", lambda: O.build_nota(2025)),
        ("Oficina · Recibo de depósito en garantía", lambda: O.build_recibo()),
        ("Societario · Contrato social 2016", lambda: S.build_contrato_social()),
        ("Societario · Acta: aprobación del balance 2024 (abril 2025)", lambda: S.build_acta(22)),
        ("Societario · Acta: distribución de utilidades 96 M (20/01/2026)", lambda: S.build_acta(23)),
        ("Societario · Acta: aprobación del balance 2025", lambda: S.build_acta(25)),
        ("Societario · Acta: reforma y designación de gerente (marzo 2026)", lambda: S.build_acta(24)),
        ("Societario · Acuerdo de socios (factura de la abogada, marzo 2026)", lambda: S.build_acuerdo_socios()),
        ("Societario · Poder especial a Julieta Sosa", lambda: S.build_poder()),
        ("Personal · Carta oferta Luciano (firma electrónica)", lambda: S.build_oferta("bs04")),
        ("Personal · Carta oferta escaneada (2024)", lambda: S.build_oferta("bs10")),
        ("Personal · Convenio marco de pasantías", lambda: S.build_pasantia("marco")),
        ("Personal · Renovación de pasantía Bruno Castro [TRAMPA]", lambda: S.build_pasantia("prorroga")),
        ("Personal · Confidencialidad y uso de equipos (empleado)", lambda: S.build_nda_emp("bs12")),
        ("Personal · Alta de personal Luciano", lambda: S.build_alta_luciano()),
        ("Clientes · Adenda de cambio de alcance (reel extra Cuesta Alta)", lambda: C.build_adenda_r2()),
        ("Clientes · Nota de ajuste de honorarios", lambda: C.build_nota_ajuste("R1", "2025-07")),
        ("Clientes · Orden de compra abierta (abono)", lambda: C.build_oc("R1", C.oc_list("R1")[0])),
        ("Clientes · Orden de compra de proyecto", lambda: C.build_oc("R3", C.oc_list("R3")[1])),
        ("Clientes · Presupuesto de proyecto aceptado y firmado", lambda: C.build_presupuesto("P-26-08")),
        ("Clientes · Nota de renovación (pendiente)", lambda: C.build_renovacion("R1")),
        ("Clientes · Ombú: rechazo de la factura de agosto", lambda: C.build_ombu("reclamo")),
        ("Clientes · Respuesta a Ombú con la nota de crédito", lambda: C.build_ombu("respuesta")),
    ]


def build_all():
    out = []
    for c in P.FREELANCERS:
        out.append(P.build_marco(c) if P.FREELANCERS[c][0] == "marco" else P.build_mensual(c))
    out += [P.build_ot(o) for o in P.ot_rows()]
    out += [P.build_nda_free(c) for c in P.NDAS]
    out += [P.build_estudio(w) for w in ("propuesta", "borrador", "carta", "adenda")]
    out.append(V.build_rental_cg())
    for r in V.recs("S18"):
        out += [V.build_rental_presupuesto(r), V.build_remito(r, "entrega"), V.build_remito(r, "devolucion")]
    out.append(V.build_faro_marco())
    out += [V.build_faro_presupuesto(r) for r in V.recs("S15")]
    out += [V.build_imp_presupuesto(r) for r in V.recs("S16")]
    out.append(V.build_limpieza())
    out += [V.build_art(d) for d in V.ART_DATES]
    out += [V.build_fibra_solicitud(), V.build_fibra_condiciones()]
    out += [V.build_alta(c) for c in V.ALTA]
    out += [O.build_caucion(), O.build_integral(2025), O.build_integral(2026), O.build_nota(2024), O.build_nota(2025),
            O.build_recibo()]
    out += [S.build_contrato_social(), S.build_acta(22), S.build_acta(23), S.build_acta(24), S.build_acta(25), S.build_acuerdo_socios(),
            S.build_poder()]
    out += [S.build_oferta(p) for p in S.OFFERS]
    out += [S.build_pasantia(w) for w in ("marco", "individual", "prorroga")]
    out += [S.build_nda_emp(p) for p in S.STAFF]
    out.append(S.build_alta_luciano())
    out.append(C.build_adenda_r2())
    for code in ("R1", "R3"):
        out += [C.build_nota_ajuste(code, p) for p in C.adjustment_periods(code)]
        out += [C.build_oc(code, o) for o in C.oc_list(code)]
    out += [C.build_presupuesto(p) for p in C.KEY_PROJECTS]
    out += [C.build_renovacion(c) for c in C.RENEWALS]
    out += [C.build_ombu("reclamo"), C.build_ombu("respuesta")]
    return out
