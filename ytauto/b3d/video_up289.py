"""289 «¿Messi + Cristiano o los cuatro máximos goleadores de Brasil?»: una balanza y un kilo por gol con la selección.
Guion: guiones/289_dos_contra_cuatro_brasil.yaml. Neymar 80, Pelé 77, Ronaldo 62 y Romário 55: 274. Cristiano 146 y Messi 126: 272."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, CUA, DOS = "289", 274, 272
    V = Pesa(N, (CEL, VER), ("MESSI + CR7", "4 DE BRASIL"), [("messi", "MESSI", 126), ("cr", "CRISTIANO", 146)],
             [("neymar_bra", "NEYMAR", 80), ("pele", "PELÉ", 77), ("nazario", "RONALDO", 62), ("romario", "ROMÁRIO", 55)], "feria", (0, 140, 80))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3, t4 = separa(w("messi") - .1, w("cristiano") - .1, w("cuatro") - .1, w("brasil") - .1)
        s = V.escena(sc, "gancho", dur, [(0, .15), (.7, -.1), (t1, .05), (t2 + .4, .2), (t3, .12), (t3 + .6, -.18), (dur, .02)])
        l, c = s.toda("a", cara="enfadado")
        g = s.toda("b", cara=("grito", "picaro", "feliz"))
        s.m.carga("a", 7, 0, 0, "balon")
        caras(l, (t1, "grito"), (t3 + .3, "sorpresa"))
        caras(c, (t2, "grito"))
        s.e.titulo("¿MESSI + CRISTIANO", "O 4 DE BRASIL?")
        nombre(s.e, t1 + .05, t2 - .04, "MESSI", l, CEL)
        nombre(s.e, t2 + .05, t3 - .04, "CRISTIANO", c, ROJ)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, g[0], .45, 1.66)), (.5, pl(ancha), 1), (w("goles"), pl(lado_b)), (t1, s.uno("a", 0), 1), (t2, s.uno("a", 1), 1), (t3, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3), 1), (t4, pl(ancha))], [(0, 9, .05)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [w("neymar"), w("pelé")], [w("ochenta"), w("setenta")]
        s = V.escena(sc, "dos", dur, jala(.4, ts, -.13), cb=cuenta(ts, (80, 77)))
        s.toda("a", cara="picaro")
        caras(s.g["a", 1], (ts[1], "sorpresa"))
        return s.fin(s.suma("b", (0, 1), us, ts, "verde"))

    def s_cuatro(sc, dur):
        w = Reloj(N, "cuatro")
        us, ts, t3 = [w("ronaldo"), w("romário")], [w("sesenta"), w("cincuenta")], w("doscientos")
        s = V.escena(sc, "cuatro", dur, jala(.14, ts + [t3], -.14), cb=cuenta(ts, (62, 55), 157))
        l, c = s.toda("a", cara="enfadado")
        caras(l, (t3, "sorpresa"))
        caras(c, (t3 + .1, "sorpresa"))
        g = s.toda("b", (0, 1), cara="picaro")
        cor = s.suma("b", (2, 3), us, ts, "verde", t3)
        for p in g:
            caras(p, (t3, "grito"))
        s.e.cifra(t3, 99, "274", "ENTRE LOS CUATRO", "amarillo")
        s.e.fx("golpe", t0=t3, dur=.35)
        return s.fin(cor + [(t3 - .06, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3), 1), (t3 + .9, pl(ancha))], [(t3 + .1, 10, .05)])

    def s_raro(sc, dur):
        """Seis Mundiales a un plato y uno al otro."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("seis"), w("messi") - .1, w("uno") - .05
        s = V.escena(sc, "raro", dur, [(0, -.26), (t1, -.26), (t1 + .6, -.36), (99, -.36)], [(0, -1), (t3 - .01, -1), (t3, 1)], [(0, -1), (t1 - .01, -1), (t1, 6)], ("MUNDIALES DE LOS DOS", "MUNDIALES DE LOS 4"))
        l, c = s.toda("a", cara="enfadado")
        g = s.toda("b", cara="picaro")
        reparte(s.m, "mundial", "b", 6, t1 - .25, t1 + .4, 1.15)
        reparte(s.m, "mundial", "a", 1, t3 - .2, t3, 1.3)
        for p in g:
            caras(p, (t1, "grito"), (t1 + .8, "feliz"))
        caras(l, (t2, "sorpresa"), (t3 + .1, "feliz"))
        caras(c, (t3 + .1, "triste"))
        s.e.cifra(t1, t2 - .05, "6 MUNDIALES", "PELÉ 3, RONALDO 2, ROMÁRIO 1", "verde")
        s.e.cifra(t3, 99, "1 MUNDIAL", "EL DE MESSI", "celeste")
        return s.fin([(0, pl(cara, c, -.45, 1.84)), (w("raro") - .2, s.uno("b", 1)), (w("suman") - .1, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3), 1), (t1 + .55, pl(ancha, mz=1.7)), (t2, pl(plato, s.m, "a", -.6, 4.9, 2.2, 1.15), 1)], [(t1, 12, .04), (t3, 7, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("goles"), w("doscientos"), w("gana") - .08, w("dos", 1)
        t3 = w("por") - .05
        cl = [(0, -1), (t1 - .06, -1), (t1 - .05, 126), (t1 + .6, DOS), (99, DOS)]
        s = V.escena(sc, "cierre", dur, [(0, -.3), (t1 - .1, -.3), (t1 + .6, .02), (t2, -.03), (t2 + .45, -.3), (99, -.3)], cl, [(0, CUA)])
        l, c = s.toda("a", cara="enfadado")
        g = s.toda("b", cara="picaro")
        s.m.carga("a", 7, 0, 0, "balon")
        s.m.carga("a", 7, t1 - .1, t1 + .5, "balon", 4, 7)
        for p in (l, c):
            caras(p, (t1, "grito"), (t2 + .3, "triste"))
        for p in g:
            caras(p, (t1 + .4, "sorpresa"), (t2 + .2, "feliz"))
        bota(g[0], t2 + .4, dur, .25)
        bota(g[1], t2 + .4, dur, .27)
        confeti_desde((-2.3, 1.8, 0), 2.0, 3.4, 130, fr(t2 + .2), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "{}", "MESSI + CRISTIANO", "celeste", cl[2:])
        s.e.cifra(t2, 99, "¡POR 2 GOLES!", "GANA BRASIL", "amarillo")
        s.e.fx("golpe", t0=t2 + .1, dur=.35)
        return s.fin([(0, pl(cara, l, -.45, 1.55)), (t0 + .3, pl(plato, s.m, "a", -.6, 5.0, 2.2, 1.15), 1), (t1 + .55, pl(ancha)), (t2, pl(ancha, d=8.9), 1), (t3 + .15, pl(plato, s.m, "b", .7, 5.2, 2.4, 1.3))], [(t2 + .1, 12, .07)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
