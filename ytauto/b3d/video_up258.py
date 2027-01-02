"""258 «¿Cristiano solo o los tres máximos goleadores de España?»: una balanza y un kilo por cada gol con la selección.
Guion: guiones/258_cristiano_vs_espana.yaml. Villa 59, Raúl 44 y Torres 38: 141 en 310 partidos. Cristiano, 146 en 234."""
from . import duelo as du
from .duelo import bpy

CRI, VIL, RAU, TOR = 146, 59, 44, 38
DOS, TRES = VIL + RAU, VIL + RAU + TOR

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F = "258", (VER, ROJ)
    TRIO = (("villa", .84, -.12), ("raul", -.84, -.12), ("torres", 0, .42))

    def base(sc, n, dur, giro, cb=None, ca=None, etq=("CRISTIANO", "LOS TRES")):
        m = balanza(sc, n, dur, giro, etq, F, "templo", (190, 34, 60))
        if cb:
            m.e.marcador(ca or [(0, -1)], cb)
        return m

    def plato(t, m, n, lado=.6, d=5.0, z=2.2, mz=1.1, lente=26):
        return dict(t=t, sigue=m.en(n), de=((lado, d, z), (lado * .7, d - .4, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def ancha(t, x=0.0, d=9.6, z=2.4, mz=2.15):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), lente=24)

    def lado_a(t, z=2.8):
        """En diagonal desde el plato de Cristiano: él delante y los tres al fondo."""
        return toma(t, (4.5, 5.2, z), (4.2, 4.9, z), (.47, 0, 1.92), lente=22)

    def lado_b(t, z=2.6):
        return toma(t, (-3.7, 4.7, z), (-3.4, 4.4, z), (.4, 0, 1.92), lente=22)

    def esp(m, i, **k):
        q, dx, dy = TRIO[i]
        return m.sube(q, "b", dx, 11 + i, dy=dy, **k)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t = [w("cristiano") - .1] + [w("tres") - .1 + .59 * k for k in range(3)]                  # Villa, Raúl y Torres, a partes iguales
        m = base(sc, "gancho", dur, [(0, .2), (.7, -.1), (t[0], .12), (t[1], -.12), (dur, .1)])
        c, g = m.sube("cr", "a", 0, 4, cara="enfadado"), [esp(m, i, cara=x) for i, x in enumerate(("picaro", "feliz", "picaro"))]
        m.carga("a", 7, 0, 0, "balon")
        m.carga("b", 7, 0, 0, "balon", 2)
        caras(c, (t[0], "grito"))
        caras(g[0], (t[1], "grito"))
        caras(g[2], (t[3], "grito"))
        e = m.e
        e.titulo("¿CRISTIANO SOLO", "O LOS 3 DE ESPAÑA?")
        nombre(e, t[0] + .06, t[1] - .05, "CRISTIANO", c, VER)
        nombre(e, t[1] + .06, t[2] - .03, "VILLA", g[0], ROJ)
        nombre(e, t[2] + .04, t[3] - .03, "RAÚL", g[1], ROJ)
        nombre(e, t[3] + .04, 99, "TORRES", g[2], ROJ)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.84), ancha(.5), busto(t[0], c, -.7), busto(t[1], g[0], .8), busto(t[2], g[1], -.8), busto(t[3], g[2], .4, 3.8)], latigos=[.5] + t, temblores=[(0, 9, .05)])
        return e

    def s_villa(sc, dur):
        w = Reloj(N, "villa")
        t0, t1, t2 = .1, w("cincuenta"), w("nadie")
        cl = [(0, 0), (t1 - .05, 0), (t1 + .7, VIL)]
        m = base(sc, "villa", dur, [(0, .43), (t0 + .3, .43), (t0 + .42, .37), (t0 + .7, .42), (t1, .42), (t1 + .8, .3), (dur, .3)], cl)
        c, p = m.sube("cr", "a", 0, 4, cara="picaro"), esp(m, 0, t0=t0, cara="grito")
        m.carga("a", 7, 0, 0, "balon")
        m.carga("b", 6, t1 - .1, t1 + .6, "balon", 2)
        caras(p, (t1 - .1, "feliz"))
        caras(c, (t2, "picaro"))
        e = m.e
        nombre(e, t0 + .4, t1 - .06, "DAVID VILLA", p, ROJ)
        e.cifra(t1, 99, "{}", "VILLA", "rojo", cl)
        e.planos([plato(0, m, "b", .7, 5.0, 2.1), ancha(t1 + .3, 0, 9.2), busto(t2 + .1, p, .8, 4.2, 1.6), lado_a(w("más") + .05)], latigos=[0, t2 + .1], temblores=[(t0 + .34, 9, .05)])
        return e

    def s_raul(sc, dur):
        w = Reloj(N, "raul")
        t0, t1, t2, t3, t4 = .05, w("cuarenta"), w("y", 2) - .1, w("treinta"), w("ciento")
        cl = [(0, VIL), (t1, VIL), (t1 + .4, DOS), (t3, DOS), (t3 + .4, TRES), (99, TRES)]
        m = base(sc, "raul", dur, [(0, .3), (t1, .3), (t1 + .6, .17), (t3, .15), (t3 + .7, .03), (t4, .0), (t4 + .6, -.1), (dur, -.12)], cl)
        c, v = m.sube("cr", "a", 0, 4, cara="picaro"), esp(m, 0, cara="feliz")
        r, f = esp(m, 1, t0=t0, cara="grito"), esp(m, 2, t0=t2 + .05, cara="grito")
        m.carga("a", 7, 0, 0, "balon")
        m.carga("b", 6, 0, 0, "balon", 2)
        m.carga("b", 7, t1, t3 + .4, "balon", 5, 7)
        caras(r, (t1, "feliz"))
        caras(f, (t3, "feliz"), (t4, "grito"))
        caras(c, (t3, "enfadado"), (t4, "sorpresa"))
        e = m.e
        nombre(e, t0 + .38, t1 - .03, "RAÚL", r, ROJ)
        e.cifra(t1, t2 - .05, "+44", "RAÚL", "rojo")
        nombre(e, t2 + .42, t3 - .05, "FERNANDO TORRES", f, ROJ)
        e.cifra(t3, t4 - .1, "+38", "TORRES", "rojo")
        e.cifra(t4, 99, "141", "ENTRE LOS TRES", "amarillo")
        e.planos([busto(0, r, -.7, 4.4), ancha(w("cuatro") - .1, 0, 9.2), busto(t2, f, .4, 4.6), lado_a(t3 + .25), ancha(t4 - .05, 0, 9.0)], latigos=[0, t2, t4 - .05], temblores=[(t0 + .34, 8, .05), (t2 + .39, 8, .05), (t4 + .2, 10, .05)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2, t3 = w("trescientos"), w("cristiano") - .1, w("doscientos")
        m = base(sc, "raro", dur, [(0, -.12), (t2, -.14), (dur, -.1)])
        m.e.meta["nombres"] = ["PARTIDOS DE CR7", "PARTIDOS DE LOS TRES"]
        m.e.marcador([(0, -1), (t3 - .01, -1), (t3, 234)], [(0, -1), (t1 - .01, -1), (t1, 310)])
        c, g = m.sube("cr", "a", 0, 4, cara="enfadado"), [esp(m, i, cara="feliz") for i in range(3)]
        m.carga("a", 7, 0, 0, "balon")
        m.carga("b", 13, 0, 0, "balon", 2)
        caras(c, (.2, "picaro"), (t3, "feliz"))
        for p in g:
            caras(p, (t1, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .05, "310", "PARTIDOS ENTRE LOS TRES", "blanco")
        e.cifra(t3, 99, "234", "PARTIDOS DE CRISTIANO", "verde")
        e.planos([cara(0, c, -.45, 1.7), plato(w("los") - .08, m, "b", .7, 5.0, 2.2), lado_b(t1 + .45), busto(t2, c, -.7, 4.2, 1.6)], latigos=[w("los") - .08, t2])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1 = w("ciento")
        cl = [(0, -1), (t1 - .06, -1), (t1 - .05, 90), (t1 + .55, TRES), (t1 + 1.1, CRI), (99, CRI)]
        m = base(sc, "cierre", dur, [(0, -.14), (t1 - .1, -.14), (t1 + .55, 0), (t1 + 1.1, .12), (t1 + 1.3, .3), (dur, .3)], [(0, TRES)], cl)
        c, g = m.sube("cr", "a", 0, 4, cara="enfadado"), [esp(m, i, cara="picaro") for i in range(3)]
        m.carga("a", 7, 0, 0, "balon")
        m.carga("a", 7, t1, t1 + .9, "balon", 4, 7)
        m.carga("b", 13, 0, 0, "balon", 2)
        caras(c, (t1 - .1, "grito"), (t1 + 1.1, "feliz"))
        bota(c, t1 + 1.1, dur, .22)
        for p in g:
            caras(p, (t1 + .5, "sorpresa"), (t1 + 1.3, "triste"))
        confeti_desde((2.3, 1.8, 0), 2.0, 3.4, 130, fr(t1 + 1.0), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, 99, "{}", "CRISTIANO SOLO", "amarillo", cl[2:])
        e.fx("golpe", t0=t1 + 1.1, dur=.35)
        e.planos([cara(0, c, -.45, 1.84), ancha(t1 - .1, 0, 9.4), lado_a(t1 + 1.35)], latigos=[0, t1 - .1], temblores=[(t1 + 1.1, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
