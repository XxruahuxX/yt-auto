"""295 «Copas América: ¿Argentina sola o seis países juntos?»: tira y afloja sobre un foso con tiburones.
Guion: guiones/295_copas_america_argentina_vs_seis.yaml. Brasil 9, Paraguay 2, Chile 2, Perú 2, Colombia 1 y Bolivia 1: 17. Argentina 16; Uruguay, fuera del duelo, 15."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, ARG = "295", 16
    V = Soga(N, (CEL, VER), ("ARGENTINA", "6 PAÍSES"), "tiburones", [("messi", "ARGENTINA", ARG)],
             [("brasil", "BRASIL", 9), ("paraguay", "PARAGUAY", 2), ("chile", "CHILE", 2), ("peru", "PERÚ", 2), ("colombia", "COLOMBIA", 1), ("bolivia", "BOLIVIA", 1)])

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("argentina") - .1, w("seis") - .1, w("juntos") - .1
        s = V.escena(sc, "gancho", dur, [(0, .1), (.6, -.1), (t1, .2), (t2, .1), (dur, -.3)])
        c, = s.toda(1, cara="grito")
        g = s.toda(-1, cara=("grito", "picaro", "enfadado"))
        caras(c, (t2 + .2, "sorpresa"))
        s.e.titulo("COPAS AMÉRICA: ¿ARGENTINA", "O 6 PAÍSES JUNTOS?")
        nombre(s.e, t1 + .05, t2 - .05, "ARGENTINA", c, CEL)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, c, -.45, 1.7)), (.5, s.tras(1, lejos=5.4), 1), (w("más"), s.fila(-1)), (t1, s.uno(1, z=1.45), 1), (t2, s.fila(-1), 1), (t3, s.tras(1, lejos=4.9, alto=1.9))], [(0, 9, .05), (t2, 24, .02)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [w("brasil"), w("paraguay"), w("chile")], [w("nueve"), w("dos"), w("dos", 2)]
        s = V.escena(sc, "dos", dur, jala(.5, ts, -.18), cb=cuenta(ts, (9, 2, 2)))
        c, = s.toda(1, cara="picaro")
        caras(c, (ts[0], "sorpresa"), (ts[1], "picaro"))
        return s.fin(s.suma(-1, (0, 1, 2), us, ts, "verde"))

    def s_seis(sc, dur):
        w = Reloj(N, "seis")
        us, ts, t3 = [w("perú"), w("colombia"), w("bolivia")], [w("dos"), w("una"), w("una", 2)], w("diecisiete")
        s = V.escena(sc, "seis", dur, jala(-.05, ts + [t3], -.13), cb=cuenta(ts, (2, 1, 1), 13))
        c, = s.toda(1, cara="enfadado")
        caras(c, (t3, "sorpresa"))
        g = s.toda(-1, (0, 1, 2), cara="picaro")
        cor = s.suma(-1, (3, 4, 5), us, ts, "verde", t3)
        for p in g:
            caras(p, (t3, "grito"))
        s.e.cifra(t3, 99, "17", "ENTRE LOS SEIS", "amarillo")
        s.e.fx("golpe", t0=t3, dur=.35)
        return s.fin(cor + [(t3 - .08, s.fila(-1), 1), (t3 + .85, s.tras(1, lejos=5.2))], [(t3 + .1, 12, .05)])

    def s_raro(sc, dur):
        """Uruguay llega solo, al otro lado del foso, con sus quince copas encima."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("uruguay") - .1, w("él") - .1, w("quince")
        s = V.escena(sc, "raro", dur, [(0, -.5), (99, -.45)], [(0, -1)], [(0, 17)])
        c, = s.toda(1, cara="enfadado")
        g = s.toda(-1, cara="picaro")
        u = pon(s.e, "uruguay", lambda t: Vector((.1, 2.25, 0 + 3.4 * max(0, 1 - ((t - t1) / .34) ** 2) if t < t1 + .34 else 0)), dur, 8, t1, cara="picaro")
        caras(u, (t3, "grito"), (t3 + .6, "feliz"))
        caras(c, (t3, "sorpresa"))
        for p in g[:3]:
            caras(p, (t3, "sorpresa"))
        premios(u, "liga", 15, t2, dur, 8, .62, .05, paso=.34)
        nombre(s.e, t1 + .3, t2 - .05, "URUGUAY", u, CEL)
        s.e.cifra(t3, 99, "15", "COPAS DE URUGUAY", "celeste")
        return s.fin([(0, pl(cara, c, -.45, 1.6)), (t1, pl(busto, u, .5, 4.2), 1), (t2, pl(medio, u, .7, 5.6, 1.9, 1.75)), (t3, pl(busto, u, -.5, 4.6, 1.95), 1)], [(t1 + .34, 9, .05), (t3, 10, .03)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("argentina") - .1, w("dieciséis"), w("pierde") - .08, w("una") - .05
        s = V.escena(sc, "cierre", dur, [(0, -.3), (t1, -.2), (t1 + .5, .1), (t2, -.4), (t2 + .6, -1.6), (t3 + .5, -2.35), (99, -2.5)], [(0, -1), (t1 - .01, -1), (t1, 8), (t1 + .4, ARG), (99, ARG)], [(0, 17)])
        c, = s.toda(1, cara="grito")
        g = s.toda(-1, cara="grito")
        caras(c, (t2, "sorpresa"), (t3 + .2, "triste"))
        for p in g:
            caras(p, (t2 + .3, "feliz"))
        s.hunde((t2 + .4, t3 + .3))
        confeti_desde((-4.2, 2.0, 0), 2.4, 3.4, 140, fr(t2 + .3), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "16", "ARGENTINA SOLA", "celeste")
        s.e.cifra(t2, 99, "¡POR 1 COPA!", "GANAN LOS SEIS", "amarillo")
        s.e.fx("golpe", t0=t2 + .2, dur=.35)
        return s.fin([(0, s.uno(1, z=1.45)), (t1 + .15, s.tras(1, lejos=5.2)), (t2, s.tras(1, lejos=4.9, alto=2.5, q=.85), 1), (t3, s.fila(-1), 1), (t3 + .8, pl(cara, g[0], -.45, 1.55))], [(t2 + .2, 24, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
