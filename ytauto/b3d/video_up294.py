"""294 «¿Cristiano solo o cuatro leyendas de Portugal?»: una balanza y un kilo por gol con la selección.
Guion: guiones/294_cristiano_vs_cuatro_portugueses.yaml. Pauleta 47, Eusébio 41, Figo 32 y Nuno Gomes 29: 149. Cristiano, 146."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, CUA, CRI = "294", 149, 146
    V = Pesa(N, (ROJ, VER), ("CRISTIANO", "4 LEYENDAS"), [("cr", "CRISTIANO", CRI)],
             [("pauleta", "PAULETA", 47), ("eusebio", "EUSÉBIO", 41), ("figo_por", "FIGO", 32), ("nuno", "NUNO GOMES", 29)], col=(0, 120, 70))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cristiano") - .1, w("cuatro") - .1, w("juntas") - .1
        s = V.escena(sc, "gancho", dur, [(0, .15), (.7, -.1), (t1, .05), (t1 + .4, .2), (t2, .12), (t2 + .6, -.18), (dur, .02)])
        c, = s.toda("a", cara="enfadado")
        g = s.toda("b", cara=("grito", "picaro", "feliz"))
        s.m.carga("a", 7, 0, 0, "balon")
        caras(c, (t1, "grito"), (t2 + .3, "sorpresa"))
        s.e.titulo("¿CRISTIANO SOLO", "O 4 LEYENDAS DE PORTUGAL?")
        nombre(s.e, t1 + .05, t2 - .05, "CRISTIANO", c, ROJ)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, c, -.45, 1.84)), (.5, pl(ancha), 1), (w("goles"), pl(lado_a)), (t1, s.uno("a"), 1), (t2, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3), 1), (t3, pl(ancha))], [(0, 9, .05)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [w("pauleta"), w("eusébio")], [w("cuarenta"), w("cuarenta", 2)]
        s = V.escena(sc, "dos", dur, jala(.4, ts, -.13), cb=cuenta(ts, (47, 41)))
        c, = s.toda("a", cara="picaro")
        caras(c, (ts[1] + .2, "enfadado"))
        return s.fin(s.suma("b", (0, 1), us, ts, "verde"))

    def s_cuatro(sc, dur):
        w = Reloj(N, "cuatro")
        us, ts, t3 = [w("figo"), w("nuno")], [w("treinta"), w("veintinueve")], w("ciento")
        s = V.escena(sc, "cuatro", dur, jala(.14, ts + [t3], -.14), cb=cuenta(ts, (32, 29), 88))
        c, = s.toda("a", cara="enfadado")
        caras(c, (t3, "sorpresa"))
        g = s.toda("b", (0, 1), cara="picaro")
        cor = s.suma("b", (2, 3), us, ts, "verde", t3)
        for p in g:
            caras(p, (t3, "grito"))
        s.e.cifra(t3, 99, "149", "ENTRE LOS CUATRO", "amarillo")
        s.e.fx("golpe", t0=t3, dur=.35)
        return s.fin(cor + [(t3 - .06, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3), 1), (t3 + .9, pl(ancha))], [(t3 + .1, 10, .05)])

    def s_raro(sc, dur):
        """Cero ligas de Portugal para Pauleta: una X sobre el trofeo."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("pauleta") - .1, w("nunca"), w("primera") - .1
        s = V.escena(sc, "raro", dur, [(0, -.28), (99, -.28)], cb=[(0, CUA)])
        c, = s.toda("a", cara="picaro")
        g = s.toda("b", cara="picaro")
        p = g[0]
        caras(p, (t1, "feliz"), (t2, "triste"), (t3 + .7, "picaro"))
        for q in g[1:]:
            caras(q, (t2, "sorpresa"))
        caras(c, (t2, "sorpresa"))
        nombre(s.e, t1 + .05, t2 - .05, "PAULETA", p, VER)
        s.e.cifra(t2, t3 - .05, "¡NUNCA!", "NI UN PARTIDO", "rojo")
        s.e.cifra(t3, 99, "0 PARTIDOS", "EN PRIMERA DE PORTUGAL", "amarillo")
        return s.fin([(0, pl(cara, c, -.45, 1.84)), (w("raro") - .2, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3)), (t1, pl(busto, p, .6, 3.9), 1), (t2, pl(cara, p, -.45, 1.5), 1), (t3, pl(plato, s.m, "b", -.5, 5.2, 2.3, 1.25), 1), (t3 + .9, pl(busto, p, .5, 3.7, 1.45))], [(t2, 8, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("cristiano") - .1, w("ciento"), w("le") - .08, w("tres")
        cl = [(0, -1), (t1 - .06, -1), (t1 - .05, 60), (t1 + .7, CRI), (99, CRI)]
        s = V.escena(sc, "cierre", dur, [(0, -.32), (t1 - .1, -.32), (t1 + .7, .02), (t2, -.02), (t2 + .45, -.28), (99, -.28)], cl, [(0, CUA)])
        c, = s.toda("a", cara="enfadado")
        g = s.toda("b", cara="picaro")
        s.m.carga("a", 14, t1 - .1, t1 + .6, "balon")
        caras(c, (t1, "grito"), (t2 + .2, "triste"), (t3 + .4, "enfadado"))
        for p in g:
            caras(p, (t1 + .4, "sorpresa"), (t2 + .2, "feliz"))
        bota(g[1], t2 + .4, dur, .25)
        confeti_desde((-2.3, 1.8, 0), 2.0, 3.4, 130, fr(t2 + .2), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "{}", "CRISTIANO SOLO", "rojo", cl[2:])
        s.e.cifra(t2, 99, "¡LE FALTAN 3!", "146 CONTRA 149", "amarillo")
        s.e.fx("golpe", t0=t2 + .1, dur=.35)
        return s.fin([(0, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3)), (t0, s.uno("a"), 1), (t1 + .1, pl(ancha)), (t2, pl(ancha, d=8.9), 1), (t3, pl(cara, c, -.45, 1.55), 1), (t3 + .8, pl(plato, s.m, "b", .7, 5.2, 2.4, 1.3))], [(t2 + .1, 12, .07)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
