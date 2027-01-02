"""263 «¿Con qué edad pasarían a Cristiano?»: cohetes que suben cincuenta goles por año hasta los 992 de Cristiano.
Guion: guiones/263_edad_para_pasar_a_cristiano.yaml. Mbappé 461 (28 años) → 38; Haaland 385 (26) → 38; Lamine 75 (19) → 37, en 2045."""
from . import duelo as du
from .duelo import bpy

CRI, MBA, HAA, LAM = 992, 461, 385, 75

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D, F = "263", .014, (AZU, ROJ)

    def base(sc, n, dur, ls, ca=None, cb=None, etq=("", "CRISTIANO"), fondos=F, **k):
        k.setdefault("marcas", tuple(range(100, 1000, 100)))
        k.setdefault("sep", 2.7)
        m = cohetes(sc, n, dur, ls, D, etq, fondos, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def con(m, i=0, x=0.0):
        return lambda t: Vector((x, 0, m.zs[i](t)))

    def junto(t, m, i, d=9.6, z=3.4, mz=3.1, x=0.0, lado=.5):
        return toma(t, (x + lado, d, z), (x + lado * .6, d - .6, z + .2), (x, 0, mz), sigue=con(m, i), lente=25)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3, t4 = w("cristiano") - .1, w("mbappé") - .1, w("haaland") - .1, w("lamine") - .1
        ls = [([(0, 30), (dur, 300)], AZU), ([(0, 30), (.5, 120), (dur, 480)], ROJ), ([(0, 20), (dur, 280)], CEL), ([(0, 10), (dur, 250)], GRB)]
        m = base(sc, "gancho", dur, [ls[0], ls[2], ls[3], ls[1]], sep=2.15)
        b, h, l, c = (de_pie(m, q, i, 3 + i, cara="picaro") for i, q in enumerate(("mbappe", "haaland", "lamine", "cr")))
        caras(c, (t1, "grito"))
        for p, t in ((b, t2), (h, t3), (l, t4)):
            caras(p, (t, "grito"))
        e = m.e
        e.titulo("¿CON QUÉ EDAD", "PASAN A CRISTIANO?")
        nombre(e, t1 + .05, t2 - .05, "CRISTIANO", c, ROJ)
        nombre(e, t2 + .05, t3 - .04, "MBAPPÉ", b, AZU)
        nombre(e, t3 + .05, t4 - .04, "HAALAND", h, NEG)
        nombre(e, t4 + .05, 99, "LAMINE", l, GRB)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.74), junto(.5, m, 0, 11.0, 2.6, 3.3), busto(t1, c, -.6, 4.3), busto(t2, b, .6, 4.3), busto(t3, h, .6, 4.5, 1.6), busto(t4, l, -.6, 4.3)], latigos=[.5, t1, t2, t3, t4], temblores=[(0, 200, .02)])
        return e

    def s_regla(sc, dur):
        """Cristiano aparca en 992; Mbappé enseña la regla: un tirón de cincuenta por año."""
        w = Reloj(N, "regla")
        t1, t2, t3 = w("novecientos"), w("pongamos") - .1, w("cincuenta")
        c_, b_ = [(0, 800), (t1, 930), (t1 + .6, CRI), (99, CRI)], [(0, MBA), (t3, MBA), (t3 + .3, MBA + 50), (t3 + .7, MBA + 50), (t3 + 1.0, MBA + 100), (99, MBA + 100)]
        m = base(sc, "regla", dur, [(b_, AZU), (c_, ROJ)])
        b, c = de_pie(m, "mbappe", 0, 3, cara="picaro"), de_pie(m, "cr", 1, 4, cara="enfadado")
        caras(c, (t1, "grito"), (t1 + .8, "picaro"))
        caras(b, (t3, "grito"))
        e = m.e
        e.titulo("CRISTIANO: 992", "ELLOS: +50 AL AÑO")
        e.cifra(t1, t2 - .05, "992", "GOLES DE CRISTIANO", "rojo")
        e.cifra(t3, 99, "+50", "GOLES CADA AÑO", "amarillo")
        e.planos([busto(0, c, -.6, 4.3), subiendo(t1 - .1, c, -1), busto(t1 + .9, c, .6, 4.3), busto(t2, b, .6, 4.3), junto(t3 - .1, m, 0, 8.6, 2.6, 2.7, 1.0)], latigos=[0, t2, t3 - .1], temblores=[(t3, 9, .05), (t3 + .7, 9, .05)])
        return e

    def sube(sc, n, dur, quien, sem, tx, col, color, v, ed0, ed1, t0, t1, t2, fin=None):
        """De sus goles de hoy a 992, con la edad corriendo en el centro. t0: dice la cifra; t1: arranca; t2: dice la edad."""
        cl = [(0, v), (t1, v), (t2, CRI - 30), (t2 + .35, CRI + 14), (99, CRI + 14)]
        ed = [(t1, ed0), (t2, ed1 - 1), (t2 + .1, ed1), (99, ed1)]
        m = base(sc, n, dur, [(cl, col), ([(0, CRI)], ROJ)], pasos((0, -1), (t0, v))[:-1] + [(t0, v), (t1, v), (t2, CRI - 30), (t2 + .35, 993), (99, 993)], [(0, CRI)], (tx, "CRISTIANO"), (col, ROJ))
        p, c = de_pie(m, quien, 0, sem, cara="picaro"), de_pie(m, "cr", 1, 4, cara="picaro")
        caras(p, (t1, "grito"), (t2 + .5, "feliz"))
        caras(c, (t2, "sorpresa"))
        e = m.e
        e.cifra(t0, t1 - .05, str(v), "GOLES DE " + tx, color)
        e.cifra(t1 + .1, 99 if fin is None else fin - .05, "{} AÑOS", "LO PASARÍA", "amarillo", ed)
        e.fx("golpe", t0=t2 + .2, dur=.3)
        return m, e, p, c

    def s_mbappe(sc, dur):
        w = Reloj(N, "mbappe")
        t0, t1, t2 = w("cuatrocientos"), w("lo") - .05, w("treinta")
        m, e, p, c = sube(sc, "mbappe", dur, "mbappe", 3, "MBAPPÉ", AZU, "celeste", MBA, 28, 38, t0, t1, t2)
        e.planos([busto(0, p, .6, 4.3), junto(t0 + .2, m, 0, 8.6, 2.0, 2.6, .9), subiendo(t1, p, 1), junto(t2 - .25, m, 0, 9.4, 3.2, 3.1), busto(t2 + .85, p, -.6, 4.3)], latigos=[0, t1, t2 - .25, t2 + .85], temblores=[(t1, int((t2 - t1 + .3) * 30), .03)])
        return e

    def s_haaland(sc, dur):
        w = Reloj(N, "haaland")
        t0, t1, t2 = w("trescientos"), w("también") - .05, w("treinta")
        m, e, p, c = sube(sc, "haaland", dur, "haaland", 5, "HAALAND", NEG, "blanco", HAA, 26, 38, t0, t1, t2)
        e.planos([busto(0, p, .6, 4.5, 1.6), junto(t0 + .1, m, 0, 8.6, 2.0, 2.6, .9), subiendo(t1, p, 1), junto(t2 - .15, m, 0, 9.4, 3.2, 3.1)], latigos=[0, t1, t2 - .15], temblores=[(t1, int((t2 - t1 + .3) * 30), .03)])
        return e

    def s_lamine(sc, dur):
        w = Reloj(N, "lamine")
        t0, t1, t2, t3 = w("setenta"), w("lo") - .05, w("treinta"), w("dos")
        m, e, p, c = sube(sc, "lamine", dur, "lamine", 6, "LAMINE", GRB, "rojo", LAM, 19, 37, t0, t1, t2, t3)
        caras(c, (t3, "enfadado"))
        caras(p, (t3, "grito"))
        e.cifra(t3, 99, "2045", "¡DIECIOCHO AÑOS MÁS!", "amarillo")
        e.planos([busto(0, p, .6, 4.3), junto(t0 - .05, m, 0, 8.6, 2.0, 2.6, .9), subiendo(t1, p, 1), junto(t2 - .15, m, 0, 9.4, 3.2, 3.1), busto(t3 - .05, p, .6, 4.3), junto(t3 + .7, m, 0, 9.0, 3.6, 3.1, 0, -.6)], latigos=[0, t1, t2 - .15, t3 - .05], temblores=[(t1, int((t2 - t1 + .3) * 30), .03)])
        return e

    def s_cierre(sc, dur):
        """Los dos llegan a su altura... y Cristiano vuelve a despegar."""
        w = Reloj(N, "cierre")
        t1, t2 = w("cuarenta"), w("sigue") - .05
        sub = [(0, CRI), (t2, CRI), (t2 + .5, CRI + 110), (dur, CRI + 330)]
        cerca = lambda q: ([(0, CRI - 160 - q), (t1, CRI - 20 - q), (99, CRI - 20 - q)])
        m = base(sc, "cierre", dur, [(cerca(0), AZU), (sub, ROJ), (cerca(20), GRB)], marcas=(), sep=2.5)
        b, c, l = de_pie(m, "mbappe", 0, 3, cara="grito"), de_pie(m, "cr", 1, 4, cara="picaro"), de_pie(m, "lamine", 2, 6, cara="grito")
        caras(c, (t2, "grito"), (t2 + .9, "feliz"))
        for p in (b, l):
            caras(p, (t1, "feliz"), (t2 + .15, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .05, "41 AÑOS", "CRISTIANO", "blanco")
        e.cifra(t2 + .05, 99, "¡Y SIGUE!", "", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        y0 = m.zs[1](0)
        e.planos([toma(0, (.5, 10.0, y0 + 2.6), (.3, 9.4, y0 + 2.9), (0, 0, y0 + 2.5), lente=25), busto(w("cristiano") - .1, c, -.6, 4.3), cara(t1 - .05, c, .45, 1.55), toma(t2 - .1, (.5, 10.2, y0 + 3.0), (.3, 9.8, y0 + 3.6), (0, 0, y0 + 3.0), (0, 0, y0 + 3.9), lente=25), subiendo(t2 + .75, c, 1)], latigos=[w("cristiano") - .1, t2 - .1], temblores=[(t2, 60, .04)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
