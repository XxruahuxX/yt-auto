"""283 «¿Messi solo o Suárez + Cavani?»: una balanza y un kilo por gol con la selección.
Guion: guiones/283_messi_vs_suarez_cavani.yaml. Suárez 69 y Cavani 58: 127. Messi, 126."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, DOS, MES = "283", 127, 126
    V = Pesa(N, (CEL, AZU), ("MESSI", "SUÁREZ + CAVANI"), [("messi", "MESSI", MES)], [("suarez_uru", "SUÁREZ", 69), ("cavani", "CAVANI", 58)], col=(70, 150, 214))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = separa(w("messi") - .1, w("suárez") - .1, w("cavani") - .1)
        s = V.escena(sc, "gancho", dur, [(0, .15), (.7, -.1), (t1, .05), (t1 + .5, .2), (t2, .1), (t2 + .6, -.15), (dur, .02)])
        l, = s.toda("a", cara="picaro")
        a, b = s.toda("b", cara="enfadado")
        for q, k in (("a", 1), ("b", 2)):
            s.m.carga(q, 7, 0, 0, "balon", k)
        caras(l, (t1, "grito"), (t2 + .3, "sorpresa"))
        caras(a, (t2, "grito"))
        caras(b, (t3, "grito"))
        s.e.titulo("¿MESSI SOLO", "O SUÁREZ + CAVANI?")
        for p, x, t, t9, c in ((l, "MESSI", t1, t2, CEL), (a, "SUÁREZ", t2, t3, AZU), (b, "CAVANI", t3, 99, AZU)):
            nombre(s.e, t + .05, t9 - .04, x, p, c)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, l, -.45, 1.7)), (.5, pl(ancha), 1), (w("goles"), pl(lado_a)), (t1, s.uno("a"), 1), (t2, s.uno("b", 0), 1), (t3, s.uno("b", 1), 1), (t3 + .7, pl(ancha))], [(0, 9, .05)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts, t3 = [w("luis"), w("cavani")], [w("sesenta"), w("cincuenta")], w("ciento")
        s = V.escena(sc, "dos", dur, [(0, .3), (ts[0], .3), (ts[0] + .5, .02), (ts[1], .02), (ts[1] + .5, -.2), (t3, -.2), (t3 + .4, -.3), (99, -.3)], cb=cuenta(ts, (69, 58)))
        l, = s.toda("a", cara="picaro")
        caras(l, (ts[1], "enfadado"), (t3, "sorpresa"))
        cor = s.suma("b", (0, 1), us, ts, "celeste", t3)
        s.e.cifra(t3, 99, "127", "ENTRE LOS DOS", "amarillo")
        s.e.fx("golpe", t0=t3, dur=.35)
        for i in (0, 1):
            caras(s.g["b", i], (t3, "grito"))
        return s.fin(cor + [(t3 - .06, pl(plato, s.m, "b", .7, 5.0, 2.2, 1.2), 1), (t3 + .95, pl(ancha))], [(t3 + .1, 10, .05)])

    def s_raro(sc, dur):
        """Los dos, de bebés: nacieron en Salto con tres semanas de diferencia."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("nacieron") - .05, w("misma"), w("veintiún") - .1
        s = V.escena(sc, "raro", dur, [(0, -.3), (t1, -.3), (t1 + .4, -.12), (99, -.12)], cb=[(0, DOS)])
        l, = s.toda("a", cara="picaro")
        a, b = s.pon("b", 0, cara="picaro", t1=t1), s.pon("b", 1, cara="picaro", t1=t1)
        x, y = s.pon("b", 0, cara="feliz", t0=t1, talla=.55), s.pon("b", 1, cara="sorpresa", t0=t1, talla=.55)
        caras(l, (t1, "sorpresa"), (t2 + .5, "feliz"))
        caras(x, (t3, "grito"))
        caras(y, (t2, "feliz"), (t3, "picaro"))
        for i, p in enumerate((a, b)):
            humo(Vector(p.pos(t1)) + Vector((0, .2, .8)), t1, (250, 250, 250), 14, .9, 7 + i)
        s.e.cifra(t2, t3 - .05, "EN SALTO", "URUGUAY, LOS DOS", "celeste")
        s.e.cifra(t3, 99, "21 DÍAS", "24 DE ENERO Y 14 DE FEBRERO DE 1987", "amarillo")
        return s.fin([(0, pl(cara, l, -.45, 1.7)), (w("raro") - .2, pl(plato, s.m, "b", .7, 5.0, 2.2, 1.2), 1), (t1 + .45, pl(plato, s.m, "b", -.5, 4.0, 1.9, .75)), (t3, pl(busto, x, .5, 3.1, .78), 1), (t3 + .75, pl(busto, y, -.5, 3.1, .8))], [(t1, 8, .04)])

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t0, t1, t2, t3 = w("messi") - .1, w("cincuenta"), w("cien"), w("no") - .05
        cl = [(0, 0), (t1 - .1, 20), (t1 + .15, 50), (t2 - .1, 78), (t2 + .15, 100), (t3, 104), (t3 + .6, 118), (99, 121)]
        s = V.escena(sc, "messi", dur, [(0, -.38), (t1 - .1, -.33), (t1 + .3, -.24), (t2, -.16), (t2 + .3, -.1), (t3 + .6, -.04), (99, -.03)], cl, [(0, DOS)])
        l, = s.toda("a", cara="enfadado")
        a, b = s.toda("b", cara="picaro")
        s.m.carga("a", 14, max(.1, t0), t3 + .5, "balon", 4)
        caras(l, (t1, "grito"), (t3 + .3, "feliz"))
        caras(a, (t2, "sorpresa"))
        caras(b, (t1 + .2, "sorpresa"))
        s.e.cifra(t1, t2 - .05, "50", "MESSI SOLO", "celeste")
        s.e.cifra(t2, t3 - .05, "100", "MESSI SOLO", "celeste")
        return s.fin([(0, s.uno("a")), (t1 - .05, pl(ancha), 1), (t2 - .05, pl(plato, s.m, "a", -.7, 4.8, 2.0, 1.1), 1), (t3, pl(lado_b), 1)], [(t1 + .1, 7, .04), (t2 + .1, 7, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3, t4 = w("ciento"), w("ciento", 2), w("uruguay") - .08, w("un")
        s = V.escena(sc, "cierre", dur, [(0, -.03), (t1 + .5, .03), (t2, .02), (t2 + .5, -.05), (t3, -.06), (t3 + .45, -.33), (99, -.33)], [(0, 121), (t1, 121), (t1 + .4, MES), (99, MES)], [(0, DOS)])
        l, = s.toda("a", cara="grito")
        a, b = s.toda("b", cara="enfadado")
        for q, n in (("a", 14), ("b", 7)):
            s.m.carga(q, n, 0, 0, "balon", n)
        caras(l, (t2 + .2, "sorpresa"), (t3 + .4, "triste"))
        for p in (a, b):
            caras(p, (t3, "grito"), (t4 + .3, "feliz"))
            bota(p, t3 + .5, dur, .25)
        confeti_desde((-2.3, 1.8, 0), 2.0, 3.4, 130, fr(t3 + .2), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "126", "MESSI", "celeste")
        s.e.cifra(t2, t3 - .05, "127", "SUÁREZ + CAVANI", "blanco")
        s.e.cifra(t3, 99, "¡POR 1 GOL!", "GANA URUGUAY", "amarillo")
        s.e.fx("golpe", t0=t3 + .1, dur=.35)
        return s.fin([(0, pl(cara, l, -.45, 1.55)), (t1 + .55, pl(ancha)), (t2 - .05, pl(plato, s.m, "b", .7, 5.0, 2.2, 1.2), 1), (t3, pl(ancha), 1), (t4 + .2, pl(plato, s.m, "b", -.6, 4.6, 2.1, 1.1))], [(t3 + .1, 12, .07)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
