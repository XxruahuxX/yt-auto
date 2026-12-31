"""244 «¿Cuántos goles llevaba Cristiano el día que nació Lamine?»: bolas de nieve, una por jugador.
Guion: guiones/244_cuando_nacio_lamine.yaml. 13-7-2007: Cristiano 72, Messi 32. Al cerrar 2026: Lamine 75, Cristiano 992 (+920)."""
from . import duelo as du
from .duelo import bpy

LAM, HOY = 75, 992

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    GRB_, F, N = (164, 22, 60), (AZU, ROJ), "244"

    def base(sc, n, dur, ls, cols, etq=("LAMINE", "CRISTIANO"), ca=None, cb=None, **k):
        m = nieve(sc, n, dur, ls, etq, F, cols, **k)
        if ca:
            m.e.marcador(ca, cb)
        return m

    def ancha(t, m, d=9.6, z=2.8, mz=2.1, x=0.0, lente=26):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), sigue=m.centro, lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1 = w("lamine") - .3
        m = base(sc, "gancho", dur, [[(0, 5), (dur, 60)], [(0, 0)]], (ROJ, GRB_), sep=2.9)
        c, l = m.monta("cr_utd", 0, 4), m.monta("lamine_bar", 1, 2, alto=.95)
        caras(c, (0, "picaro"), (w("día"), "sorpresa"))
        caras(l, (0, "feliz"), (t1 + .3, "grito"))
        e = m.e
        e.titulo("¿GOLES DE CRISTIANO", "CUANDO NACIÓ LAMINE?")
        nombre(e, .62, w("día") - .1, "CRISTIANO", c, ROJ)
        nombre(e, t1 + .1, 99, "LAMINE", l, GRB_)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, .45, 1.86), carrera(.55, l, -1, 1.1, .7, 3.0, 3.6), busto(w("cristiano") - .1, c, .7), toma(t1, (.5, 3.0, 1.1), (.35, 2.7, 1.05), (0, 0, .75), sigue=l.pos, lente=32)], latigos=[.55, w("cristiano") - .1, t1], temblores=[(0, 9, .05)])
        return e

    def s_bebe(sc, dur):
        w = Reloj(N, "bebe")
        t1, t2 = w("trece"), w("cero")
        m = base(sc, "bebe", dur, [[(0, 0)]], (GRB_,), ca=[(0, -1), (t2 - .05, -1), (t2, 0)], cb=[(0, -1)])
        l = m.monta("lamine_bar", 0, 2, alto=.95)
        caras(l, (0, "sorpresa"), (w("nace"), "feliz"), (t2, "picaro"))
        e = m.e
        e.cifra(t1, w("nace") - .1, "13 JULIO 2007", "", "blanco")
        nombre(e, w("nace"), t2 - .1, "NACE LAMINE", l, GRB_)
        e.cifra(t2, 99, "0", "GOLES, CLARO", "amarillo")
        e.planos([toma(0, (.9, 3.4, .3), (.5, 3.0, .3), (0, 0, .55), sigue=l.pos, lente=24), toma(w("dos") - .05, (.8, 2.7, 2.3), (.4, 2.4, 2.2), (0, 0, .45), sigue=l.pos, lente=24), dict(toma(w("nace") - .1, (.5, 3.0, 1.1), (.35, 2.6, 1.05), (0, 0, .72), sigue=l.pos, lente=32), fin=3.467),
                  toma(t2 - .05, (-.4, 2.2, .95), (-.25, 1.9, .92), (0, 0, .76), sigue=l.pos, lente=32)], latigos=[w("nace") - .1])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t1, t2 = w("veinte"), w("treinta")
        cl = [(0, 0), (t2 - .3, 14), (t2 + .5, 32)]
        m = base(sc, "messi", dur, [cl, [(0, 0)]], (CEL, GRB_), ("LAMINE", "MESSI"), [(0, 0)], cl, sep=2.8)
        a, l = m.monta("messi_bar", 0, 3), m.monta("lamine_bar", 1, 2, alto=.95)
        caras(a, (0, "feliz"), (t2, "grito"))
        caras(l, (0, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .1, "20 AÑOS", "RECIÉN CUMPLIDOS", "blanco")
        e.cifra(t2, 99, "32", "MESSI", "celeste")
        e.planos([dict(busto(0, a, .7, 4.2), fin=2.333), cara(w("cumplir") - .1, a, -.45), ancha(t2 - .15, m, 7.8, 2.5, 1.95)], latigos=[0, t2 - .15])
        return e

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t1, t2 = w("veintidós"), w("setenta")
        cl = [(0, 4), (t2 - .2, 40), (t2 + .6, 72)]
        m = base(sc, "cris", dur, [cl, [(0, 0)]], (ROJ, GRB_), ca=[(0, 0)], cb=cl, k=.022, sep=3.3)
        c, l = m.monta("cr_utd", 0, 4), m.monta("lamine_bar", 1, 2, alto=.95)
        caras(c, (0, "picaro"), (t2, "grito"))
        caras(l, (0, "feliz"), (t2, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .1, "22 AÑOS", "", "blanco")
        e.cifra(t2, 99, "72", "CRISTIANO", "rojo")
        e.fx("golpe", t0=t2 + .5, dur=.3)
        e.planos([dict(busto(0, c, .7, 4.2), fin=1.7), cara(t1 - .1, c, -.45), ancha(t2 - .15, m, 9.0, 2.7, 2.6)], latigos=[0, t2 - .15], temblores=[(t2 + .5, 8, .05)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2 = w("setenta"), w("más")
        cl = [(0, 0), (w("lamine"), 10), (t1, 55), (t1 + .5, LAM)]
        m = base(sc, "raro", dur, [cl, [(0, 72)]], (GRB_, ROJ), ca=cl, cb=[(0, 72)], k=.02)
        l, c = m.monta("lamine_bar", 0, 2), m.monta("cr_utd", 1, 4)
        caras(l, (0, "enfadado"), (w("lamine"), "feliz"), (t1, "grito"))
        caras(c, (0, "picaro"), (t1 + .3, "sorpresa"))
        manos_cabeza(c, fr(t2 + .1))
        e = m.e
        e.cifra(w("diecinueve"), t1 - .1, "19 AÑOS", "", "blanco")
        e.cifra(t1, t2 - .1, str(LAM), "LAMINE", "rojo")
        e.cifra(t2, 99, f"{LAM} A 72", "¡MÁS QUE AQUEL CRISTIANO!", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([busto(0, c, -.7, 4.2), dict(busto(w("lamine") - .15, l, .7, 4.4), fin=3.167), rodando(w("diecinueve") - .05, l, 1, -1.0, 4.4), cara(w("ya") - .05, l, -.45), rodando(t1 + .25, l, 1, -2.3, 4.8), carrera(w("cinco") + .15, l, 1), cara(t2 - .05, c, -.45), ancha(w("aquel") + .05, m, 10.2, 2.9, 2.9)],
                 latigos=[w("lamine") - .15, w("diecinueve") - .05, t1 + .25, t2 - .05], temblores=[(t2, 9, .06)])
        return e

    def s_cierre(sc, dur):
        """La bola de Cristiano crece hasta ser un edificio al lado de la de Lamine."""
        w = Reloj(N, "cierre")
        t1 = w("novecientos")
        cl = [(0, 72), (t1 - .3, 180), (t1 + .8, HOY), (dur, HOY)]
        m = base(sc, "cierre", dur, [[(0, LAM)], cl], (GRB_, ROJ), ca=[(0, LAM)], cb=cl, k=.0036, r0=.35, parada=t1 + .8)
        l, c = m.monta("lamine_bar", 0, 2), m.monta("cr", 1, 4)
        caras(l, (0, "feliz"), (t1, "sorpresa"))
        caras(c, (0, "picaro"), (t1, "grito"), (t1 + 1.2, "feliz"))
        manos_cabeza(l, fr(t1 + .9))
        bota(c, t1 + 1.0, dur, .24)
        confeti_desde((m.xs[1], m.yt(dur) + 1.6, 7.2), 2.4, 3.2, 150, fr(t1 + .8), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, 99, "+{}", "DESDE AQUEL DÍA", "amarillo", [(t1, 300), (t1 + .8, HOY - 72)])
        e.fx("golpe", t0=t1 + .8, dur=.35)
        e.planos([busto(0, c, -.7, 4.4), esquina(t1 - .3, l, 1, 2.9, 4.2, .6, 2.5, 2.7, lente=17), cara(t1 + .85, c, -.45), toma(t1 + 1.5, (.5, 16.0, 3.6), (.4, 17.5, 4.0), (-.3, 0, 6.2), sigue=m.centro, lente=25)], latigos=[0, t1 - .3, t1 + .85], temblores=[(t1 - .2, 34, .04)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
