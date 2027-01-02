"""299 «Balones de Oro: ¿Cristiano solo o todo Brasil?»: una balanza que acaba en equilibrio.
Guion: guiones/299_balones_cristiano_vs_brasil.yaml. Ronaldo 2, Rivaldo 1, Ronaldinho 1 y Kaká 1: 5. Cristiano, 5."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, TOT = "299", 5
    V = Pesa(N, (ROJ, VER), ("CRISTIANO", "TODO BRASIL"), [("cr", "CRISTIANO", 5)],
             [("nazario", "RONALDO", 2), ("rivaldo_bra", "RIVALDO", 1), ("ronaldinho_bra", "RONALDINHO", 1), ("kaka_bra", "KAKÁ", 1)], "feria", (0, 140, 80))

    def balon(s, q, i, n, t, x=0.0):
        """El trofeo, sobre la cabeza de quien lo ganó."""
        premios(s.g[q, i], "balon", n, t, s.dur, s=.85, paso=.42)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("cristiano") - .1, w("todo") - .1
        s = V.escena(sc, "gancho", dur, [(0, .15), (.7, -.1), (t1, .05), (t1 + .4, .2), (t2, .12), (t2 + .6, -.18), (dur, .02)])
        c, = s.toda("a", cara="enfadado")
        g = s.toda("b", cara=("grito", "picaro", "feliz"))
        reparte(s.m, "balon", "a", 3, 0, 0, .9)
        reparte(s.m, "balon", "b", 3, 0, 0, .9)
        caras(c, (t1, "grito"), (t2 + .3, "sorpresa"))
        caras(g[1], (t2, "grito"))
        s.e.titulo("BALONES DE ORO: ¿CRISTIANO", "O TODO BRASIL?")
        nombre(s.e, t1 + .05, t2 - .05, "CRISTIANO", c, ROJ)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, c, -.45, 1.84)), (.5, pl(ancha), 1), (w("balones"), pl(lado_a)), (t1, s.uno("a"), 1), (t2, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3), 1), (t2 + .9, pl(ancha))], [(0, 9, .05)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [w("ronaldo"), w("rivaldo")], [w("dos"), w("uno")]
        s = V.escena(sc, "dos", dur, jala(.38, ts, -.13), cb=cuenta(ts, (2, 1), sube=.15))
        c, = s.toda("a", cara="picaro")
        cor = s.suma("b", (0, 1), us, ts, "verde")
        balon(s, "b", 0, 2, ts[0])
        balon(s, "b", 1, 1, ts[1])
        caras(c, (ts[1], "enfadado"))
        return s.fin(cor)

    def s_cuatro(sc, dur):
        w = Reloj(N, "cuatro")
        us, ts, t3 = [w("ronaldinho"), w("kaká")], [w("uno"), w("uno", 2)], w("cinco")
        s = V.escena(sc, "cuatro", dur, jala(.12, ts + [t3], -.14), cb=cuenta(ts, (1, 1), 3, sube=.15))
        c, = s.toda("a", cara="enfadado")
        caras(c, (t3, "sorpresa"))
        g = s.toda("b", (0, 1), cara="picaro")
        cor = s.suma("b", (2, 3), us, ts, "verde", t3)
        for i, n, t in ((0, 2, 0), (1, 1, 0), (2, 1, ts[0]), (3, 1, ts[1])):
            balon(s, "b", i, n, t)
        for p in g:
            caras(p, (t3, "grito"))
        s.e.cifra(t3, 99, "5", "EN TODA LA HISTORIA", "amarillo")
        s.e.fx("golpe", t0=t3, dur=.35)
        return s.fin(cor + [(t3 - .06, pl(plato, s.m, "b", .7, 5.8, 2.5, 1.5), 1), (t3 + .9, pl(ancha))], [(t3 + .1, 10, .05)])

    def s_raro(sc, dur):
        """Pelé, en el suelo entre los dos platos, mira el trofeo que no pudo ganar."""
        w = Reloj(N, "raro")
        t1, t2, t3, t4 = w("pelé") - .1, w("ninguno") - .05, w("época") - .1, w("europeos") - .1
        s = V.escena(sc, "raro", dur, [(0, -.3), (99, -.3)], cb=[(0, TOT)])
        c, = s.toda("a", cara="enfadado")
        g = s.toda("b", cara="sorpresa")
        p = pon(s.e, "pele", lambda t: Vector((.15, 2.5, .18 + 3.4 * max(0, 1 - ((t - t1) / .34) ** 2) if t1 <= t < t1 + .34 else .18)), dur, 8, max(.03, t1), cara="picaro")
        caras(p, (t2, "triste"), (t3, "sorpresa"), (t4, "enfadado"))
        premios(p, "balon", 1, t1 + .1, dur, s=1.5, t1=t2 + .1)
        s.e.cifra(t2, t3 - .05, "0", "BALONES DE PELÉ", "rojo")
        s.e.cifra(t4, 99, "SOLO EUROPEOS", "HASTA 1995", "amarillo")
        return s.fin([(0, pl(busto, p, .5, 4.2, 1.75)), (t2 + .15, pl(cara, p, -.45, 1.45), 1), (t3, pl(medio, p, .8, 5.4, 1.8, 1.4), 1), (t4, pl(busto, p, -.5, 3.9, 1.4), 1)], [(t2, 8, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("cristiano") - .1, w("cinco"), w("empata") - .08, w("país") - .1
        s = V.escena(sc, "cierre", dur, [(0, -.32), (t1 - .2, -.32), (t1 + .5, 0), (t1 + .75, .05), (t1 + 1.0, -.02), (t1 + 1.2, 0), (99, 0)], [(0, -1), (t1 - .31, -1), (t1 - .3, 0), (t1 + .35, 5), (99, 5)], [(0, TOT)])
        c, = s.toda("a", cara="enfadado")
        g = s.toda("b", cara="picaro")
        reparte(s.m, "balon", "a", 5, t1 - .3, t1 + .3, 1.0)
        reparte(s.m, "balon", "b", 5, 0, 0, 1.0)
        caras(c, (t1, "grito"), (t2 + .3, "feliz"))
        bota(c, t2, dur, .25)
        for p in g:
            caras(p, (t1 + .3, "sorpresa"), (t3 + .2, "picaro"))
        confeti_desde((0, 1.8, 0), 3.0, 3.4, 130, fr(t2), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "5", "CRISTIANO SOLO", "rojo")
        s.e.cifra(t2, 99, "¡EMPATE!", "UN JUGADOR = UN PAÍS", "amarillo")
        s.e.fx("golpe", t0=t2, dur=.35)
        return s.fin([(0, pl(plato, s.m, "b", .7, 5.4, 2.4, 1.3)), (t0, s.uno("a"), 1), (t1 + .05, pl(ancha)), (t2, pl(ancha, d=8.9), 1), (t2 + .9, pl(busto, c, -.6, 4.1, 1.5)), (t3 + .2, pl(ancha, d=9.2))], [(t2, 12, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
