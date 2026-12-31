"""232 «¿Qué pesa más: Cristiano solo o Mbappé, Haaland y Lamine juntos?»: una balanza y un kilo por gol.
Guion: guiones/232_cristiano_vs_jovenes.yaml. Al cerrar 2026: Cristiano 992, Messi 937, Mbappé 465, Haaland 385, Lamine 75."""
from . import duelo as du
from .duelo import bpy

CRI, MES, MBA, HAA, LAM = 992, 937, 465, 385, 75
DOS, TRES = MBA + HAA, MBA + HAA + LAM

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, F = "232", (ORO, CEL)
    TRIO = (("mbappe_mad", .84, -.12), ("haaland_cit", -.84, -.12), ("lamine_bar", 0, .42))

    def base(sc, n, dur, giro, cb=None, ca=None, etq=("CRISTIANO", "LOS TRES")):
        m = balanza(sc, n, dur, giro, etq, F, "estadio", (230, 170, 30))
        if cb:
            m.e.marcador(ca or [(0, -1)], cb)
        return m

    def plato(t, m, n, lado=.6, d=5.0, z=2.2, mz=1.1, lente=26):
        return dict(t=t, sigue=m.en(n), de=((lado, d, z), (lado * .7, d - .4, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def ancha(t, x=0.0, d=9.6, z=2.4, mz=2.15):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), lente=24)

    def lado_a(t, z=2.8):
        """La balanza en diagonal desde el plato de Cristiano (o Messi): él delante y los jóvenes al fondo."""
        return toma(t, (4.5, 5.2, z), (4.2, 4.9, z), (.47, 0, 1.92), lente=22)

    def lado_b(t):
        return toma(t, (-3.7, 4.7, 2.6), (-3.4, 4.4, 2.6), (.4, 0, 1.92), lente=22)

    def joven(m, i, **k):
        q, dx, dy = TRIO[i]
        return m.sube(q, "b", dx, 11 + i, dy=dy, **k)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t = [w("mbappé") - .12, w("haaland") - .1, w("lamine") - .08, w("cristiano") - .1]
        m = base(sc, "gancho", dur, [(0, .22), (.7, -.12), (t[0], .1), (t[3], -.06), (dur, .1)])
        c, g = m.sube("cr_nas", "a", 0, 4, cara="enfadado"), [joven(m, i, cara=x) for i, x in enumerate(("feliz", "grito", "feliz"))]
        m.carga("a", 14, 0, 0, "balon")
        m.carga("b", 7, 0, 0, "balon", 2)
        caras(c, (t[3] - .05, "grito"))
        e = m.e
        e.titulo("¿QUÉ PESA", "MÁS?")
        for p, a, b, x, col in ((g[0], t[0], t[1], "MBAPPÉ", AZU), (g[1], t[1], t[2], "HAALAND", CEL), (g[2], t[2], t[3], "LAMINE", GRB), (c, t[3], 99, "CRISTIANO", ORO)):
            nombre(e, a + .06, b - .04, x, p, col)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.84), ancha(.5), busto(t[0], g[0], .8), busto(t[1], g[1], -.8), busto(t[2], g[2], .4, 3.8), busto(t[3], c, -.7)], latigos=[.5] + t, temblores=[(0, 9, .05)])
        return e

    def s_mbappe(sc, dur):
        w = Reloj(N, "mbappe")
        t0, t1, t2 = .12, w("cuatrocientos"), w("cristiano")
        cl = [(0, 0), (t0 + .35, 0), (t1 + .9, MBA)]
        m = base(sc, "mbappe", dur, [(0, .43), (t0 + .3, .43), (t0 + .42, .37), (t0 + .7, .42), (dur, .42)], cl)
        c = m.sube("cr_nas", "a", 0, 4, cara="picaro")
        p = joven(m, 0, t0=t0, cara="grito")
        m.carga("a", 14, 0, 0, "balon")
        m.carga("b", 7, t1 - .2, t1 + .9, "balon", 2)
        caras(p, (t1 - .1, "feliz"), (t2 + .3, "sorpresa"))
        e = m.e
        nombre(e, t0 + .45, t1 - .1, "MBAPPÉ", p, AZU)
        e.cifra(t1, t2 - .1, "{}", "GOLES", "celeste", cl)
        e.cifra(t2 + .1, 99, "NI SE MUEVE", "", "amarillo")
        e.planos([plato(0, m, "b", .7, 5.0, 2.1), ancha(t1 + .45, 0, 9.2), busto(t2 - .05, c, -.7)], latigos=[0, t2 - .05], temblores=[(t0 + .34, 9, .06)])
        return e

    def s_haaland(sc, dur):
        w = Reloj(N, "haaland")
        t0, t1, t2, t3 = .1, w("trescientos"), w("ochocientos"), w("esto")
        cl = [(0, MBA), (t2 - .5, MBA), (t2 + .6, DOS)]
        m = base(sc, "haaland", dur, [(0, .42), (t2 - .4, .4), (t2 + .6, .22)] + [(t3 + .18 * i, .16 + .05 * (-1) ** i) for i in range(9)], cl)
        c = m.sube("cr_nas", "a", 0, 4, cara="picaro")
        q, p = joven(m, 0, cara="feliz"), joven(m, 1, t0=t0, cara="grito")
        m.carga("a", 14, 0, 0, "balon")
        m.carga("b", 7, 0, 0, "balon", 2)
        m.carga("b", 6, t1, t1 + .8, "balon", 5, 7)
        caras(p, (t1, "picaro"), (t3, "grito"))
        caras(c, (t2, "enfadado"), (t3, "sorpresa"))
        e = m.e
        nombre(e, t0 + .4, t1 - .1, "HAALAND", p, CEL)
        e.cifra(t1, w("entre") - .1, str(HAA), "GOLES", "celeste")
        e.cifra(t2, 99, str(DOS), "ENTRE LOS DOS", "amarillo")
        e.planos([busto(0, p, -.7, 4.6), plato(t1 + .1, m, "b", .6, 5.2, 2.2), dict(ancha(w("entre") - .1, 0, 9.4), fin=4.433), lado_b(t2 + .1), busto(t3 - .05, c, -.7)], latigos=[0, w("entre") - .1, t3 - .05], temblores=[(t0 + .34, 9, .06), (t3, 60, .03)])
        return e

    def s_lamine(sc, dur):
        w = Reloj(N, "lamine")
        t0, t1, t2 = .1, w("setenta"), w("novecientos")
        cl = [(0, DOS), (t2 - .3, DOS), (t2 + .6, TRES)]
        m = base(sc, "lamine", dur, [(0, .18), (t2 - .2, .16), (t2 + .6, .05), (dur, .03)], cl)
        c = m.sube("cr_nas", "a", 0, 4, cara="enfadado")
        for i in (0, 1):
            caras(joven(m, i, cara="feliz"), (t2, "grito"))
        p = joven(m, 2, t0=t0, cara="feliz")
        m.carga("a", 14, 0, 0, "balon")
        m.carga("b", 13, 0, 0, "balon", 2)
        m.carga("b", 1, t1 + .1, t1 + .2, "balon", 5, 13)
        caras(c, (t2 + .4, "sorpresa"))
        e = m.e
        e.cifra(t1, w("con") - .05, str(LAM), "LAMINE", "rojo")
        e.cifra(w("diecinueve"), t2 - .1, "19 AÑOS", "", "blanco")
        e.cifra(t2, 99, "{}", "LOS TRES", "amarillo", cl)
        e.planos([busto(0, p, .5, 4.4), dict(plato(w("con") - .1, m, "b", .6, 5.0, 2.2), fin=2.833), cara(w("años") - .1, p, -.45), dict(ancha(t2 - .1, 0, 9.4), fin=4.833), lado_a(w("entre") - .1)], latigos=[0, t2 - .1], temblores=[(t0 + .34, 7, .04)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2, t3, t4 = w("baja") + .2, w("sube"), w("novecientos"), w("tampoco")
        m = base(sc, "raro", dur, [(0, .03), (t1, .03), (t1 + .45, -.4), (t2 + .3, -.4), (t2 + .75, .02), (t3 + .8, .04), (t4 + .3, .2), (dur, .22)], [(0, TRES)], [(0, -1), (t3 - .06, -1), (t3 - .05, 850), (t3 + .9, MES)], ("MESSI", "LOS TRES"))
        c = m.sube("cr_nas", "a", 0, 4, t1=t1, cara="picaro")
        l = m.sube("messi_mia", "a", 0, 6, t0=t2, cara="grito")
        g = [joven(m, i, cara="feliz") for i in range(3)]
        m.carga("a", 14, 0, 0, "balon")
        m.carga("b", 14, 0, 0, "balon", 2)
        humo(m.en("a")(t1) + Vector((0, .3, 1)), t1, (255, 246, 230), 16, .9, 4)
        caras(l, (t3, "picaro"), (t4, "feliz"))
        for p in g:
            caras(p, (t1 + .2, "grito"), (t2 + .5, "enfadado"), (t4 + .1, "triste"))
        e = m.e
        nombre(e, t2 + .45, t3 - .1, "MESSI", l, GRB)
        e.cifra(t3, t4 - .1, "{}", "MESSI", "celeste", [(t3 - .05, 850), (t3 + .9, MES)])
        e.cifra(t4, 99, "¡TAMPOCO!", f"{TRES} CONTRA {MES}", "amarillo")
        e.planos([dict(busto(0, c, -.7), fin=1.767), cara(w("raro") - .1, c, .45), ancha(w("baja") - .25, 0, 9.4), busto(t2 + .1, l, -.7, 4.4), dict(ancha(t3 + .5, 0, 9.0), fin=6.333), lado_a(t4 - .1, 1.6)], latigos=[0, w("baja") - .25, t2 + .1, t4 - .1], temblores=[(t2 + .34, 9, .06), (t4 + .25, 9, .05)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("novecientos"), w("él")
        cl = [(0, -1), (t1 - .06, -1), (t1 - .05, 900), (t1 + .8, CRI)]
        m = base(sc, "cierre", dur, [(0, -.2), (t1 - .1, -.2), (t1 + .8, .1), (t1 + 1.0, .47), (t1 + 1.3, .42), (dur, .43)], [(0, TRES)], cl)
        c, g = m.sube("cr_nas", "a", 0, 4, cara="enfadado"), [joven(m, i, cara="grito") for i in range(3)]
        m.carga("a", 14, 0, 0, "balon")
        m.carga("b", 14, 0, 0, "balon", 2)
        caras(c, (t1 - .1, "grito"), (t2, "feliz"))
        brazos_arriba(c, fr(t2), 2.4)
        for p in g:
            caras(p, (t1 + .9, "sorpresa"), (t2 + .8, "triste"))
        confeti_desde((2.3, 1.8, 0), 2.0, 3.4, 130, fr(t1 + 1.0), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, t2 - .1, "{}", "CRISTIANO", "amarillo", [(t1 - .05, 900), (t1 + .8, CRI)])
        e.cifra(t2 + .1, 99, "1 > 3", f"{CRI} CONTRA {TRES}", "amarillo")
        e.fx("golpe", t0=t1 + 1.0, dur=.35)
        e.planos([dict(busto(0, c, -.7), fin=1.933), cara(w("cristiano") - .05, c, .45), ancha(t1 + .1, 0, 9.4), plato(t2 - .1, m, "a", -.6, 5.2, 2.3, 1.2), dict(ancha(w("los") - .2, 0, 9.0), fin=5.733), lado_a(w("tres") + .25)], latigos=[0, t1 + .1, t2 - .1], temblores=[(t1 + 1.0, 12, .08)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
