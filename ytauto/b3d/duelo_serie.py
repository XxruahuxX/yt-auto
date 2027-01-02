"""Piezas comunes de los duelos 280-299: más jugadores, un montador de planos que nunca deja uno de más de segundo y medio, y las pruebas
de la cuerda (`Soga`) y la balanza (`Pesa`) con equipos de uno a seis. Cada vídeo pone sus cifras, su escena rara y su final."""
from __future__ import annotations

import copy
import math

from .duelo import bpy, fr, sin_cortos


def mil(n):
    return f"{n:,}".replace(",", ".")


def cuenta(ts, vs, v0=0, sube=.5):
    """Claves de un contador que suma vs[i] cuando se dice ts[i]. v0=-1: «¿?» hasta la primera cifra."""
    cl, v = [(0, v0)], max(0, v0)
    for t, x in zip(ts, vs):
        cl += [(t - .05, v0 if v0 < 0 and len(cl) == 1 else v), (t - .04, v), (t + sube, v + x)]
        v += x
    return cl + [(99, v)]


def jala(x0, ts, paso, t=.5):
    """Claves de la cuerda o de la balanza: parte de x0 y da un paso en cada ts."""
    cl, x = [(0, x0)], x0
    for u in ts:
        cl += [(u, x), (u + t, x + paso)]
        x += paso
    return cl + [(99, x)]


def separa(*ts, m=.42):
    """Empuja cada tiempo para que queden al menos m segundos entre uno y el siguiente: así cada nombre tiene su plano."""
    fuera = [ts[0]]
    for t in ts[1:]:
        fuera.append(max(t, fuera[-1] + m))
    return fuera


if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_kit import _A, _BR, _u
    from .duelo_kit2 import _B2
    from .duelo_mundos import *

    LIQ = dict(barro=(104, 66, 40), tiburones=(90, 200, 240), pintura=(236, 60, 150))
    _MX = dict(pan=BLA, med=(206, 24, 36), rib=BLA)                                  # México
    _PO = dict(pan=(20, 100, 60), med=POR, rib=(20, 110, 60))                         # Portugal
    G.update({
        "cavani": (lambda: jug("cavani", CEL2, "21", "raya", "negro", "media", pan=NEG2, med=NEG2, mel=.34, bar=False), 1.84),
        "chicharito": (lambda: jug("chicharito", (0, 112, 72), "14", "pinchos", "negro", "media", **_MX), 1.75),
        "jimenez": (lambda: jug("jimenez", (0, 112, 72), "9", "raya", "negro", "media", bar=True, **_MX), 1.87),
        "borgetti": (lambda: jug("borgetti", (0, 112, 72), "19", "rapado", "negro", "media", **_MX), 1.82),
        "pauleta": (lambda: jug("pauleta", POR, "9", "raya", "negro", "media", bar=True, **_PO), 1.80),
        "nuno": (lambda: jug("nuno", POR, "21", "raya", "negro", "clara", mel=.3, **_PO), 1.81),
        "muller": (lambda: jug("muller", BLA, "13", "rizos", "negro", "clara", pan=NEG2, med=BLA, rib=NEG2), 1.76),
        "neymar_bra": (lambda: jug("neymar", AMA, "10", "cresta", (60, 40, 24), (196, 140, 100), bar=False, **_BR), 1.75),
        "gerrard": (lambda: jug("gerrard", (200, 16, 46), "8", "raya", "castano", "clara"), 1.83),
        "liverpool": (lambda: jug("liverpool", (200, 16, 46), "4", "raya", "castano", "clara", bar=True), 1.90),
        "cr_spo": (lambda: tinte(CR7(_u("cr7")), (0, 128, 74), NEG2, (0, 128, 74), BLA), 1.66),
        "chelsea": (lambda: jug("chelsea", (26, 62, 176), "8", "raya", "castano", "clara", med=BLA), 1.83),
        "ajax": (lambda: jug("ajax", BLA, "14", "raya", "castano", "clara", med=BLA, ray=((214, 24, 40), 3)), 1.79),
        "psg": (lambda: jug("psg", (18, 30, 78), "10", "rizos", "negro", "morena", rib=(214, 24, 40)), 1.78),
        "malaga": (lambda: jug("malaga", (110, 190, 240), "10", "pinchos", "negro", "media", pan=BLA, med=(110, 190, 240), ray=(BLA, 9)), 1.77),
        "alaves": (lambda: jug("alaves", (24, 74, 190), "9", "raya", "castano", "clara", ray=(BLA, 7), bar=True), 1.84),
        "levante": (lambda: jug("levante", (30, 62, 160), "7", "rizos", "negro", "media", ray=((176, 20, 50), 5)), 1.79),
        "racing": (lambda: jug("racing", BLA, "9", "raya", "rubio", "clara", pan=NEG2, med=NEG2, rib=(0, 130, 74)), 1.82),
        "kaka_bra": (lambda: jug("kaka", AMA, "8", "raya", "castano", "clara", **_BR), 1.84),
        "arbitro": (lambda: jug("arbitro", (255, 226, 60), "", "raya", "cano", "clara", pan=NEG2, med=NEG2, rib=NEG2), 1.80),
        "messi_psg": (lambda: jug("messi", (18, 30, 78), "30", "raya", (92, 58, 32), (238, 192, 158), bar=True, rib=(214, 24, 40)), 1.70),
        "getafe": (lambda: jug("getafe", (20, 74, 190), "8", "rapado", "negro", "media", rib=BLA, bar=True), 1.82),
        "argentina": (lambda: jug("argentina", ALB, "5", "raya", "castano", "clara", **_A), 1.80),
        "brasil": (lambda: jug("brasil", AMA, "9", "rizos", "negro", "morena", **_BR), 1.81),
        "paraguay": (lambda: jug("paraguay", (214, 24, 40), "4", "raya", "negro", "media", pan=(30, 60, 170), med=(30, 60, 170), ray=(BLA, 7)), 1.83),
        "chile": (lambda: jug("chile", (214, 24, 40), "8", "cresta", "negro", "media", pan=(30, 60, 170), med=BLA, bar=False), 1.78),
        "peru": (lambda: jug("peru", BLA, "9", "pinchos", "negro", "morena", rib=(214, 24, 40), ray=((214, 24, 40), 3)), 1.84),
        "colombia": (lambda: jug("colombia", AMA, "10", "rizos", "castano", "media", pan=(24, 50, 150), med=(206, 24, 36), rib=(24, 50, 150)), 1.79),
        "bolivia": (lambda: jug("bolivia", (20, 130, 74), "10", "raya", "negro", "morena", pan=BLA, med=(20, 130, 74)), 1.75),
        "uruguay": (lambda: jug("uruguay", CEL2, "3", "raya", "castano", "clara", pan=NEG2, med=NEG2, bar=True), 1.86),
    })

    # ------------------------------------------------------------------ montaje
    def pl(f, *a, **k):
        """Plano sin fecha: pl(busto, p, .6)(t) = busto(t, p, .6)."""
        return lambda t: f(t, *a, **k)

    def monta(e, cortes, pool, temblores=(), maxi=1.6):
        """cortes: [(t, plano) o (t, plano, 1)], con plano = pl(…); el 1 pone un latigazo. Si entre dos cortes pasan más de `maxi`
        segundos, mete planos de `pool`, por orden: al medir la voz real los tiempos cambian y así ninguno se eterniza."""
        cs = sin_cortos([dict(t=max(0, c[0]), f=c[1], l=len(c) > 2) for c in sorted(cortes, key=lambda c: c[0])], e.dur, .36)
        tomas, k, ant = [], 0, None
        for i, c in enumerate(cs):
            t1 = cs[i + 1]["t"] if i + 1 < len(cs) else e.dur
            n = max(1, math.ceil((t1 - c["t"]) / maxi - 1e-6))
            for j in range(n):
                f = c["f"]
                if j:
                    f = pool[k % len(pool)]
                    k += 1
                    if f is ant:
                        f = pool[k % len(pool)]
                        k += 1
                tomas.append(f(round(c["t"] + (t1 - c["t"]) * j / n, 3)))
                ant = f
        e.planos(tomas, latigos=[c["t"] for c in cs if c["l"]], temblores=temblores)
        return e

    # ------------------------------------------------------------------ tira y afloja
    class Soga:
        """A, B: [(quién, rótulo, cifra)], el primero junto al foso. A (lado 1) sale a la izquierda."""

        def __init__(s, N, F, etq, tema, A, B):
            s.N, s.F, s.etq, s.tema, s.E = N, F, etq, tema, {1: A, -1: B}

        def escena(v, sc, n, dur, dx, ca=None, cb=None, etq=None):
            s = copy.copy(v)
            s.m = cuerda(sc, n, dur, dx, etq or v.etq, v.F, v.tema)
            s.e, s.dur, s.g, s.tb = s.m.e, dur, {}, []
            if ca or cb:
                s.e.marcador(ca or [(0, -1)], cb or [(0, -1)])
            return s

        def pon(s, lado, i, u=None, cara="enfadado", t1=99.0):
            """u: segundo en que se dice su nombre; cae del cielo en ese momento."""
            t0 = -1.0 if u is None else max(.03, u - .05)
            p = s.g[lado, i] = s.m.tira(s.E[lado][i][0], lado, i, (3 if lado > 0 else 21) + i, t0=t0, t1=t1, cara=cara)
            if u is not None:
                polvo(s.m, lado, i, t0)
                s.tb.append((t0 + .34, 9, .05))
            return p

        def toda(s, lado, ids=None, cara=("enfadado", "grito", "picaro")):
            return [s.pon(lado, i, cara=cara if isinstance(cara, str) else cara[i % len(cara)]) for i in (ids if ids is not None else range(len(s.E[lado])))]

        def uno(s, lado, i=0, **k):
            return pl(tirando, s.g[lado, i], lado, **k)

        def tras(s, lado, **k):
            return pl(detras, s.m, lado, **k)

        def fila(s, lado, **k):
            n = max(0, len(s.E[lado]) - 3)                                      # de cuatro en adelante, más abierto para que quepa el último
            k = dict(dict(x=1.2 - .25 * n, y=3.3 + .25 * n, mx=1.9 + .42 * n, lente=22 - 1.2 * n), **k)
            return pl(enfila, s.m, lado, **k)

        def suma(s, lado, ids, us, ts, color, fin=99.0, pre="+"):
            """Caen uno por nombre (us) y suman al decir su cifra (ts). Devuelve los cortes."""
            cor, us = [], list(us)
            for j, (i, u, t) in enumerate(zip(ids, us, ts)):
                u = us[j] = .08 if j == 0 and u < .6 else u                            # que la escena no empiece con el sitio vacío
                p = s.pon(lado, i, u, "grito")
                caras(p, (t + .3, "feliz"))
                sig = us[j + 1] if j + 1 < len(us) else fin
                s.e.cifra(t, sig - .06, pre + mil(s.E[lado][i][2]), s.E[lado][i][1], color)
                cor += [(0, s.tras(-lado))] if j == 0 and u > .1 else []
                cor += [(max(0, u - .08), s.uno(lado, i, d=3.8), 1), (max(t + .3, u + .75), (s.tras(-lado, lejos=5.3, alto=2.4), s.fila(lado))[j % 2])]
            return cor

        def pool(s):
            return [s.tras(1, alto=2.3), s.fila(-1), s.tras(-1, lejos=5.4, alto=2.4), s.fila(1, mx=1.4)]

        def hunde(s, ts, x=-.4):
            for k, t in enumerate(ts):
                salpica((x, .4, -.1), t, LIQ[s.tema], 26, 1.1, 5 + k)

        def fin(s, cortes, tb=(), **k):
            monta(s.e, cortes, s.pool(), s.tb + list(tb), **k)
            return s.e

    # ------------------------------------------------------------------ balanza
    def plato(t, m, n, lado=.6, d=5.2, z=2.3, mz=1.2, lente=26):
        return dict(t=t, sigue=m.en(n), de=((lado, d, z), (lado * .7, d - .4, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def ancha(t, x=0.0, d=9.5, z=2.4, mz=2.15):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), lente=24)

    def lado_a(t, z=2.8):
        """En diagonal desde el plato de la izquierda: él delante y los otros al fondo."""
        return toma(t, (4.5, 5.2, z), (4.2, 4.9, z), (.47, 0, 1.92), lente=22)

    def lado_b(t, z=2.8):
        return toma(t, (-4.3, 5.2, z), (-4.0, 4.9, z), (-.4, 0, 1.92), lente=22)

    def reparte(m, tipo, n, cuantos, t0, t1, s, radio=1.14, arco=1.9):
        """Trofeos que caen en el borde de delante del plato, uno a uno. t0 <= 0: ya estaban."""
        for i in range(cuantos):
            o, t = trofeo(tipo, f"{tipo}{n}{i}"), t0 + (t1 - t0) * i / max(1, cuantos - 1)
            g = PI / 2 + (i - (cuantos - 1) / 2) * (arco / max(cuantos, 4))
            d = Vector((math.cos(g) * radio, math.sin(g) * radio, .06))
            for f in range(1, fr(m.e.dur) + 6):
                u = ((f - 1) / FPS - t) / .3
                key(o, f, location=m.en(n)((f - 1) / FPS) + d + Vector((0, 0, 3.6 * (1 - min(1, u) ** 2))) if u >= 0 or t0 <= 0 else (0, 0, -60), scale=(s,) * 3, rotation_euler=(0, 0, .3 * i))

    class Pesa:
        """A, B: [(quién, rótulo, cifra)]; A, en el plato de la izquierda. De cuatro en adelante, los de atrás van subidos a un cajón."""
        SITIO = {1: [(0, .1, 0)], 2: [(.52, .12, 0), (-.52, .12, 0)], 3: [(.84, -.12, 0), (-.84, -.12, 0), (0, .42, 0)],
                 4: [(.5, .42, 0), (-.5, .42, 0), (.82, -.46, 1), (-.82, -.46, 1)],
                 6: [(.92, .32, 0), (0, .56, 0), (-.92, .32, 0), (.88, -.5, 1), (-.88, -.5, 1), (0, -.56, 1)]}
        CAJON = .62

        def __init__(s, N, F, etq, A, B, tema="templo", col=(190, 34, 60)):
            s.N, s.F, s.etq, s.E, s.tema, s.col = N, F, etq, dict(a=A, b=B), tema, col

        def escena(v, sc, n, dur, giro, ca=None, cb=None, etq=None):
            s = copy.copy(v)
            s.m = balanza(sc, n, dur, giro, etq or v.etq, v.F, v.tema, v.col)
            s.e, s.dur, s.g, s.tb = s.m.e, dur, {}, []
            for q in "ab":
                if len(v.E[q]) > 3:
                    o = caja(f"cajon{q}", (0, 0, 0), (2.3, .62, s.CAJON), metal("cajon", (232, 176, 60), .35), bisel=.06)
                    o.parent, o.location = s.m.pl[q], (0, -.52, s.CAJON / 2 - .02)
            if ca or cb:
                s.e.marcador(ca or [(0, -1)], cb or [(0, -1)])
            return s

        def pon(s, q, i, u=None, cara="feliz", t1=99.0, t0=None, talla=1.0):
            dx, dy, alto = s.SITIO[len(s.E[q])][i]
            b, t0 = s.m.en(q), t0 if t0 is not None else -1.0 if u is None else max(.03, u - .05)

            def pos(t):
                p = b(t) + Vector((dx, dy, s.CAJON * alto))
                if u is not None and t0 <= t < t0 + .34:
                    p.z += 3.6 * (1 - ((t - t0) / .34) ** 2)
                return p
            p = s.g[q, i] = pon(s.e, s.E[q][i][0], pos, s.dur, (3 if q == "a" else 11) + i, t0, t1, alto=G[s.E[q][i][0]][1] * (.95 if len(s.E[q]) > 3 else 1) * talla, cara=cara)
            if u is not None:
                s.tb.append((t0 + .34, 8, .05))
            return p

        def toda(s, q, ids=None, cara=("enfadado", "picaro", "feliz")):
            return [s.pon(q, i, cara=cara if isinstance(cara, str) else cara[i % len(cara)]) for i in (ids if ids is not None else range(len(s.E[q])))]

        def uno(s, q, i=0, lado=None, d=4.3, **k):
            return pl(busto, s.g[q, i], lado if lado is not None else (.6 if i % 2 else -.6), d, **k)

        def suma(s, q, ids, us, ts, color, fin=99.0, pre="+"):
            cor, us = [], list(us)
            for j, (i, u, t) in enumerate(zip(ids, us, ts)):
                u = us[j] = .08 if j == 0 and u < .6 else u
                p = s.pon(q, i, u, "grito")
                caras(p, (t + .3, "feliz"))
                sig = us[j + 1] if j + 1 < len(us) else fin
                s.e.cifra(t, sig - .06, pre + mil(s.E[q][i][2]), s.E[q][i][1], color)
                cor += [(0, pl(ancha))] if j == 0 and u > .1 else []
                cor += [(max(0, u - .08), s.uno(q, i), 1), (max(t + .3, u + .75), (pl(ancha), pl(lado_a if q == "b" else lado_b))[j % 2])]
            return cor

        def pool(s):
            return [pl(ancha, d=9.2), pl(plato, s.m, "b", .7, 5.5, 2.4, 1.35), pl(lado_a), pl(plato, s.m, "a", -.6, 5.2, 2.3, 1.25), pl(lado_b)]

        def fin(s, cortes, tb=(), **k):
            monta(s.e, cortes, s.pool(), s.tb + list(tb), **k)
            return s.e

    # ------------------------------------------------------------------ cohetes y tubos
    def con(m, i=0, x=0.0):
        """Punto que sigue la altura del cohete i."""
        return lambda t: Vector((x, 0, m.zs[i](t)))

    def junto(t, m, i, d=9.6, z=3.4, mz=3.1, x=0.0, lado=.5, lente=25):
        """Plano ancho a la altura del cohete i."""
        return toma(t, (x + lado, d, z), (x + lado * .6, d - .6, z + .2), (x, 0, mz), sigue=con(m, i), lente=lente)

    def arriba(t, m, i, d=8.4, dz=1.6, lado=.6, mz=.7, lente=25, x=None):
        """El borde de lo que hay en el tubo i y quien va encima, subiendo con él."""
        x = m.xs[i] if x is None else x
        return dict(t=t, sigue=lambda u: Vector((x, 0, m.nivel[i](u))), de=((lado, d, dz + .5), (lado * .7, d - .6, dz + .4)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def relevo(m, i, quienes, ts, dur, sem=4, cara="grito"):
        """Uno detrás de otro encima del tubo i: en cada ts desaparece el que está y aparece el siguiente entre humo."""
        ps = []
        for k, q in enumerate(quienes):
            a, b = (-1.0 if k == 0 else ts[k - 1]), (ts[k] if k < len(ts) else 99.0)
            p = m.encima(q, i, sem + k, t0=a, t1=b, cara=cara)
            if k:
                humo(Vector(p.pos(a)) + Vector((0, .25, .9)), a, (250, 250, 250), 14, .9, 11 + k)
            ps.append(p)
        return ps

    # ------------------------------------------------------------------ puente y nieve
    def alta(t, m, v, z=8.5, dy=4.8, x=.3, q=.6):
        """El puente desde arriba, a la altura de la tabla v."""
        return toma(t, (x + .9, v * m.D + dy, z), (x, v * m.D + dy - q, z - .5), (0, v * m.D - 2.8, -.4), lente=26)

    def frente(t, p, lado=1, d=4.3, z=1.9, mz=1.05, dx=0.0, lente=24):
        """Corriendo hacia la cámara, de tres cuartos."""
        return toma(t, (lado * 1.5, d, z), (lado * 1.1, d - .3, z - .1), (dx, 0, mz), sigue=p.pos, lente=lente)

    def bolas(t, m, d=9.6, z=2.8, mz=2.1, x=0.0, lente=26):
        """Todas las bolas de nieve de frente, rodando hacia la cámara."""
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), sigue=m.centro, lente=lente)
