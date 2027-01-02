"""268 «Con la edad de Lamine, ¿cuántos goles tenían Messi y Cristiano?»: bolas de nieve de noche; un palmo por gol.
Guion: guiones/268_con_la_edad_de_lamine.yaml. Con 19 años y 3 meses: Cristiano 10, Messi 13, Lamine 70. Mundial: Lamine con 19, Messi con 35, Pelé con 17."""
from . import duelo as du
from .duelo import bpy

CRI, MES, LAM = 10, 13, 70

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, TRES = "268", (("CRISTIANO", ROJ), ("MESSI", CEL), ("LAMINE", GRB))

    def base(sc, n, dur, ls, cols, cont=None, k=.02, **kk):
        kk.setdefault("noche", True)
        m = nieve(sc, n, dur, ls, ("", ""), (CEL, ROJ), cols, k=k, **kk)
        if cont:
            m.e.contadores([(x, cl, c, 99) for (x, c), cl in zip(TRES, cont)])
        return m

    def ancha(t, m, d=9.6, z=2.8, mz=2.1, x=0.0, lente=26):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), sigue=m.centro, lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("lamine") - .1, w("messi") - .1, w("cristiano") - .1
        m = base(sc, "gancho", dur, [[(0, 4), (dur, 26)], [(0, 8), (dur, 40)], [(0, 5), (dur, 24)]], (ROJ, GRB, CEL), sep=2.4)
        c, l, a = m.monta("cr_utd", 0, 4, cara="picaro"), m.monta("lamine_bar", 1, 2, cara="picaro"), m.monta("messi_bar", 2, 3, cara="picaro")
        caras(l, (t1, "grito"))
        caras(a, (t2, "sorpresa"))
        caras(c, (t3, "sorpresa"))
        e = m.e
        e.titulo("CON LA EDAD DE LAMINE", "¿CUÁNTOS GOLES?")
        for p, x, q, t, t9 in ((l, "LAMINE", GRB, max(.55, t1), w("cuántos") - .05), (a, "MESSI", CEL, t2, t3), (c, "CRISTIANO", ROJ, t3, 99)):
            nombre(e, t + .05, t9 - .04, x, p, q)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, .45, 1.74), ancha(.5, m, 9.4, 2.4, 1.9), carrera(w("cuántos") - .05, l, 1), busto(t2, a, -.6, 4.2), busto(t3, c, .6, 4.2)], latigos=[.5, t2, t3], temblores=[(0, 9, .05)])
        return e

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t1, t2, t3 = w("diecinueve"), w("cristiano") - .1, w("diez")
        cl = [(0, 0), (t3 - .05, 0), (t3 + .4, CRI), (99, CRI)]
        m = base(sc, "cris", dur, [cl], (ROJ,), [[(0, -1), (t3 - .05, -1), (t3 - .04, 0), (t3 + .4, CRI)], [(0, -1)], [(0, -1)]])
        c = m.monta("cr_utd", 0, 4, cara="picaro")
        caras(c, (t2, "feliz"), (t3, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .05, "19 AÑOS", "Y TRES MESES", "blanco")
        nombre(e, t2 + .05, t3 - .05, "CRISTIANO", c, ROJ)
        e.cifra(t3, 99, "10", "CRISTIANO", "rojo")
        e.planos([busto(0, c, .6, 4.4), carrera(w("tres") - .1, c, 1, 1.3, .6), busto(t2, c, -.6, 4.0), toma(t3 - .1, (1.0, 5.8, 1.7), (.8, 5.3, 1.6), (0, 0, .75), sigue=c.pos, lente=25)], latigos=[0, t2], temblores=[(t3, 6, .03)])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t1, t2 = w("trece"), w("solo") - .08
        cl = [(0, 0), (t1 - .05, 0), (t1 + .35, MES), (99, MES)]
        m = base(sc, "messi", dur, [[(0, CRI)], cl], (ROJ, CEL), [[(0, CRI)], [(0, -1), (t1 - .05, -1), (t1 - .04, 0), (t1 + .35, MES)], [(0, -1)]], sep=2.6)
        c, a = m.monta("cr_utd", 0, 4, cara="picaro"), m.monta("messi_bar", 1, 3, cara="picaro")
        caras(a, (t1, "grito"), (t2, "sorpresa"))
        caras(c, (t1, "sorpresa"))
        e = m.e
        e.cifra(t1, 99, "13", "MESSI", "celeste")
        e.planos([busto(0, a, -.6, 4.2), toma(t1 + .1, (-.6, 6.6, 1.9), (-.4, 6.1, 1.8), (0, 0, 1.55), sigue=m.centro, lente=26), busto(t2, a, .6, 3.8, 1.55)], latigos=[0, t2])
        return e

    def s_lamine(sc, dur):
        """La bola de Lamine les saca tres cuerpos."""
        w = Reloj(N, "lamine")
        t1 = w("setenta")
        cl = [(0, 0), (t1 - .25, 6), (t1 + .55, LAM), (99, LAM)]
        m = base(sc, "lamine", dur, [[(0, CRI)], cl, [(0, MES)]], (ROJ, GRB, CEL), [[(0, CRI)], [(0, MES)], [(0, -1), (t1 - .05, -1), (t1, 26), (t1 + .55, LAM)]], sep=2.55)
        c, l, a = m.monta("cr_utd", 0, 4, cara="picaro"), m.monta("lamine_bar", 1, 2, cara="picaro"), m.monta("messi_bar", 2, 3, cara="picaro")
        caras(l, (t1 - .1, "grito"), (t1 + .8, "feliz"))
        for p in (c, a):
            caras(p, (t1 + .2, "sorpresa"))
        e = m.e
        e.cifra(t1, 99, "70", "LAMINE", "amarillo")
        e.fx("golpe", t0=t1 + .5, dur=.35)
        e.planos([busto(0, l, .6, 4.2), ancha(t1 - .2, m, 10.4, 2.8, 2.5)], latigos=[0, t1 - .2], temblores=[(t1, 24, .05)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2, t3 = w("campeón"), w("messi") - .12, w("treinta")
        m = base(sc, "raro", dur, [[(0, 30)], [(0, 13)]], (ROJ, CEL), sep=3.0)
        l, a = m.monta("lamine", 0, 2, cara="picaro"), m.monta("messi", 1, 3, cara="triste")
        premios(l, "mundial", 1, t1, dur, s=2.0)
        premios(a, "mundial", 1, t3, dur, s=2.0)
        caras(l, (t1, "grito"), (t3, "picaro"))
        caras(a, (t2, "enfadado"), (t3, "feliz"))
        e = m.e
        e.titulo("CAMPEÓN DEL MUNDO", "¿CON QUÉ EDAD?")
        e.cifra(w("diecinueve"), t2 - .05, "19 AÑOS", "LAMINE, 2026", "amarillo")
        e.cifra(t3, 99, "35 AÑOS", "MESSI, 2022", "celeste")
        e.planos([busto(0, l, .6, 4.4, 1.6), toma(t1 - .1, (1.1, 5.6, 1.5), (.9, 5.2, 1.5), (0, 0, 1.25), sigue=l.pos, lente=25), busto(t2, a, -.6, 4.4, 1.6), ancha(t3 - .1, m, 8.6, 2.5, 2.4)], latigos=[0, t2], temblores=[(t1, 7, .04), (t3, 7, .04)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("pelé") - .12, w("diecisiete")
        m = base(sc, "cierre", dur, [[(0, 30)], [(0, 12), (t2 - .1, 12), (t2 + .4, 52)]], (ROJ, VER), sep=3.3, parada=t2 + .5)
        l, p = m.monta("lamine", 0, 2, cara="picaro"), m.monta("pele", 1, 1, cara="picaro")
        premios(l, "mundial", 1, -1, dur, s=1.6)
        premios(p, "mundial", 1, t2 - .1, dur, s=1.8)
        caras(l, (w("problema"), "sorpresa"), (t2 + .2, "triste"))
        caras(p, (t1, "feliz"), (t2, "grito"))
        bota(p, t2 + .6, dur, .25)
        e = m.e
        e.titulo("CAMPEÓN DEL MUNDO", "¿CON QUÉ EDAD?")
        nombre(e, t1 + .05, t2 - .05, "PELÉ", p, VER)
        e.cifra(t2, 99, "17 AÑOS", "PELÉ, 1958", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([busto(0, l, .6, 5.3, 2.0), busto(t1, p, -.6, 4.2), ancha(t2 - .1, m, 8.8, 2.6, 2.4), busto(t2 + .95, p, .6, 5.6, 2.0)], latigos=[0, t1, t2 - .1], temblores=[(t2, 12, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
