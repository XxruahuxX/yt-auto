"""251 «¿Y si no contaran los Mundiales ganados en casa?»: cada columna mide sus Mundiales y baja un piso por cada uno ganado en casa.
Guion: guiones/251_mundiales_en_casa.yaml. Uruguay 2→1, Argentina 3→2, Italia y Alemania 4→3, Brasil 5, Inglaterra 1→0."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, D, F, ETQ = "251", .82, (ORO, ROJ), ("MUNDIALES", "SIN LOS DE CASA")
    URU = lambda: jug("suarez", (120, 190, 236), "9", "pinchos", "negro", "media", pan=(20, 20, 26), med=(20, 20, 26))
    ITA = lambda: jug("italia", (24, 84, 190), "10", "raya", "negro", "clara", pan=BLA, med=(24, 84, 190))
    ALE = lambda: jug("alemania", (246, 246, 248), "13", "raya", "rubio", "clara", pan=(20, 20, 26), med=(246, 246, 248), rib=(20, 20, 26))
    PAIS = dict(uru=(URU, 1.81, CEL, "URUGUAY"), arg=("messi", None, (96, 178, 236), "ARGENTINA"), ita=(ITA, 1.82, AZU, "ITALIA"), ale=(ALE, 1.84, NEG, "ALEMANIA"),
                bra=("nazario", None, (0, 140, 74), "BRASIL"), ing=("kane", None, ROJ, "INGLATERRA"))

    def base(sc, n, dur, cols, quienes, ca=None, cb=None, sep=1.9, caen=None, agua=.42, **k):
        """cols: valor o claves de cada columna, en el orden de quienes."""
        m = inundacion(sc, n, dur, [(v, PAIS[q][2], PAIS[q][3]) for v, q in zip(cols, quienes)], [(0, agua)], D, ETQ, F, "laguna", TARDE, sep=sep, col=(24, 130, 190))
        ps = []
        for i, q in enumerate(quienes):
            a = {} if PAIS[q][1] is None else dict(alto=PAIS[q][1])
            ps.append(m.sobre(PAIS[q][0], i, 11 + i, cae=(caen or {}).get(q), **a, **k))
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m, ps

    def baja(v, t):
        """La columna aguanta un instante, tiembla y baja un piso."""
        return [(0, v), (t, v), (t + .12, v + .1), (t + .45, v - 1.12), (t + .62, v - .94), (t + .78, v - 1), (99, v - 1)]

    def copas(p, n, dur, se_va=99.0, t0=-1.0, s=1.3, por=3):
        premios(p, "mundial", n, t0, dur, por=por, s=s, paso=.48, t1=[se_va] + [99] * (n - 1))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("casa"), w("quién") - .1
        m, ps = base(sc, "gancho", dur, [2, 4, 5, 3, 1], ["uru", "ale", "bra", "arg", "ing"], sep=1.62)
        for p, x in zip(ps, ("feliz", "picaro", "grito", "feliz", "picaro")):
            caras(p, (0, x), (t2, "sorpresa"))
        for p, n in zip(ps, (2, 4, 5, 3, 1)):
            premios(p, "mundial", 1, -1, dur, s=1.3)
        e = m.e
        e.titulo("¿Y SIN LOS MUNDIALES", "GANADOS EN CASA?")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, ps[2], .45, 1.8), toma(.5, (.6, 11.6, 3.4), (.3, 11.0, 3.6), (0, 0, 2.9), lente=25), toma(w("ganados") - .1, (-5.2, 6.4, 2.2), (-4.8, 6.1, 2.6), (-.35, 0, 3.0), lente=22), busto(t2, ps[4], -.7, 4.6, 1.7), cara(w("sin") - .05, ps[4], .45, 1.74)], latigos=[.5, t2], temblores=[(0, 9, .05)])
        return e

    def s_uruguay(sc, dur):
        w = Reloj(N, "uruguay")
        t1, t2 = w("casa"), w("uno")
        t2 = t2 if t2 > w("de") else w("uno", 2)
        m, (a, u, b) = base(sc, "uruguay", dur, [3, baja(2, t2 - .15), 1], ["arg", "uru", "ing"], [(0, 2)], [(0, -1), (t2 - .01, -1), (t2, 1)])
        copas(u, 2, dur, t2 - .05)
        copas(a, 3, dur)
        copas(b, 1, dur)
        caras(u, (t1, "picaro"), (t2 - .1, "sorpresa"), (t2 + .6, "triste"))
        e = m.e
        e.cifra(w("primero"), w("de") - .1, "1930", "EN CASA", "blanco")
        e.cifra(t2 - .05, 99, "2 → 1", "URUGUAY", "celeste")
        e.planos([busto(0, u, .6, 5.0, 1.8), cara(w("primero") - .1, u, -.45, 1.74), toma(w("de") - .1, (.5, 8.6, 3.0), (.3, 8.0, 2.8), (0, 0, 2.5), (0, 0, 2.2), lente=25)], latigos=[0, w("de") - .1], temblores=[(t2 + .28, 9, .07)])
        return e

    def s_argentina(sc, dur):
        w = Reloj(N, "argentina")
        t1, t2 = w("dos"), w("tres", 2)
        m, (i, a, g) = base(sc, "argentina", dur, [baja(4, t2 - .2), baja(3, t1 - .15), baja(4, t2 - .05)], ["ita", "arg", "ale"],
                            [(0, 3), (w("italia") - .05, 3), (w("italia"), 4)], [(0, -1), (t1 - .01, -1), (t1, 2), (w("italia") - .05, 2), (w("italia") - .04, -1), (t2 - .01, -1), (t2, 3)])
        copas(i, 4, dur, t2 - .1, por=2)
        copas(a, 3, dur, t1 - .05)
        copas(g, 4, dur, t2 + .05, por=2)
        caras(a, (0, "picaro"), (t1 - .1, "sorpresa"), (t1 + .6, "triste"))
        for p, t in ((i, t2 - .15), (g, t2)):
            caras(p, (0, "feliz"), (t, "sorpresa"), (t + .7, "triste"))
        e = m.e
        e.cifra(t1 - .05, w("italia") - .1, "3 → 2", "ARGENTINA", "celeste")
        e.cifra(t2 - .1, 99, "4 → 3", "ITALIA Y ALEMANIA", "blanco")
        e.planos([busto(0, a, .5, 5.0, 1.85), toma(t1 - .2, (-1.2, 7.6, 4.4), (-.9, 7.2, 4.0), (0, 0, 3.7), (0, 0, 3.4), lente=25), busto(w("italia") - .1, i, .6, 5.0, 1.8), busto(w("alemania") - .1, g, -.6, 5.0, 1.8), toma(w("cuatro") - .1, (.4, 9.8, 4.6), (.2, 9.0, 4.2), (0, 0, 4.0), (0, 0, 3.4), lente=25)], latigos=[0, w("italia") - .1], temblores=[(t1 + .28, 9, .06), (t2 + .3, 12, .07)])
        return e

    def s_raro(sc, dur):
        """Brasil: dos Mundiales en casa, ninguno ganado; la columna tiembla y no baja."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("dos"), w("ninguno"), w("cinco")
        v = [(0, 5), (t1, 5)] + [(t1 + .1 * k, 5 + (.05 if k % 2 else -.05)) for k in range(1, max(2, int((t2 - t1) / .1)))] + [(t2, 5), (99, 5)]
        m, (a, b, c) = base(sc, "raro", dur, [2, v, 3], ["arg", "bra", "ita"], [(0, 5)], [(0, -1), (t3 - .01, -1), (t3, 5)])
        copas(b, 5, dur)
        copas(a, 2, dur)
        copas(c, 3, dur)
        caras(b, (0, "picaro"), (t1, "sorpresa"), (t2 + .2, "picaro"), (t3 - .1, "grito"))
        for p in (a, c):
            caras(p, (0, "triste"), (t3, "sorpresa"))
        bota(b, t3, dur, .24)
        e = m.e
        e.cifra(t1, t2 - .1, "2", "MUNDIALES EN CASA", "amarillo")
        e.cifra(t2, w("se") - .05, "0", "GANADOS EN CASA", "rojo")
        e.cifra(t3, 99, "5", "NO PIERDE NINGUNO", "amarillo")
        e.planos([busto(0, b, .6, 4.8, 1.8), cara(w("raro") - .1, b, -.45, 1.74), toma(w("organizó") - .05, (.5, 9.4, 5.4), (.3, 8.6, 5.4), (0, 0, 4.7), lente=25), toma(w("mundiales") - .05, (2.6, 4.6, 2.4), (2.3, 4.3, 2.8), (0, 0, 4.4), lente=20),
                  busto(w("y", 2) - .05, b, .6, 4.4, 1.8), toma(w("se") - .05, (-1.4, 7.6, 2.6), (-1.0, 7.0, 3.0), (0, 0, 4.4), lente=22), busto(t3 - .15, b, -.6, 5.2, 1.95)], latigos=[0, w("organizó") - .05, t3 - .15], temblores=[(t1, int((t2 - t1) * 30), .03)])
        return e

    def s_inglaterra(sc, dur):
        w = Reloj(N, "inglaterra")
        t1 = w("uno")
        m, (a, b, c) = base(sc, "inglaterra", dur, [3, 1, 3], ["ale", "ing", "ita"], [(0, -1), (t1 - .01, -1), (t1, 1)], [(0, -1)])
        copas(b, 1, dur, t0=t1, s=1.6)
        caras(b, (0, "picaro"), (t1, "feliz"))
        for p in (a, c):
            caras(p, (0, "picaro"))
        e = m.e
        e.cifra(t1, 99, "1", "INGLATERRA", "blanco")
        e.planos([busto(0, b, -.6, 4.6, 1.75), toma(w("solo") - .1, (1.6, 7.2, 1.6), (1.2, 6.7, 1.8), (0, 0, 2.75), lente=24)], latigos=[0])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("casa"), w("cero")
        v = [(0, 1), (t1, 1)] + [(t1 + .08 * k, 1 + (.05 if k % 2 else -.04)) for k in range(1, max(2, int((t2 - t1 - .1) / .08)))] + [(t2 - .1, 1), (t2 + .3, -.6), (99, -.6)]
        m, (a, b, c) = base(sc, "cierre", dur, [3, v, 3], ["ale", "ing", "ita"], [(0, 1)], [(0, -1), (t2 - .01, -1), (t2, 0)], caen={"ing": t2 - .05})
        copas(b, 1, dur, t2 - .1, s=1.6)
        for p in (a, c):
            caras(p, (0, "picaro"), (t2 + .1, "grito"))
            p.cabeza(fr(t2 + .3), 0, 0, 0)
        caras(b, (0, "picaro"), (t1, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .15, "1966", "EN CASA", "blanco")
        e.cifra(t2, 99, "¡CERO!", "INGLATERRA", "rojo")
        e.fx("golpe", t0=t2 + .2, dur=.35)
        e.planos([busto(0, b, -.6, 4.6, 1.75), toma(t2 - .2, (.5, 9.0, 2.6), (.3, 8.6, 2.5), (0, 0, 2.0), (0, 0, 1.2), lente=25)], latigos=[0, t2 - .2], temblores=[(t2 + .25, 12, .08)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
