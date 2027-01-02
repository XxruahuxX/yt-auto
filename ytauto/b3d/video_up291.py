"""291 «¿El Cristiano del Madrid o los otros cinco Cristianos?»: tira y afloja sobre un foso de pintura.
Guion: guiones/291_cinco_cristianos.yaml. Madrid 450; Portugal 146, United 145, Al Nassr 145, Juventus 101 y Sporting 5: 542."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, MAD = "291", 450
    V = Soga(N, (MOR, NAR), ("EL DEL MADRID", "LOS OTROS 5"), "pintura", [("cr_mad", "MADRID", MAD)],
             [("cr", "PORTUGAL", 146), ("cr_utd", "UNITED", 145), ("cr_nas", "AL NASSR", 145), ("cr_juv", "JUVENTUS", 101), ("cr_spo", "SPORTING", 5)])

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("madrid") - .15, w("todos") - .1, w("juntos") - .1
        s = V.escena(sc, "gancho", dur, [(0, .1), (.6, -.1), (t1, .2), (t2, .1), (dur, -.3)])
        c, = s.toda(1, cara="grito")
        g = s.toda(-1, cara=("grito", "picaro", "enfadado"))
        caras(c, (t2 + .2, "sorpresa"))
        s.e.titulo("¿EL CRISTIANO DEL MADRID", "O LOS OTROS 5?")
        nombre(s.e, t1 + .05, t2 - .05, "MADRID", c, MOR)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, c, -.45, 1.84)), (.5, s.tras(1, lejos=5.4), 1), (w("metió"), s.fila(-1)), (t1, s.uno(1), 1), (t2, s.fila(-1), 1), (t3, s.tras(1, lejos=4.9, alto=1.9))], [(0, 9, .05), (t2, 24, .02)])

    def s_madrid(sc, dur):
        w = Reloj(N, "madrid")
        t1, t2, t3 = w("cuatrocientos"), w("solo") - .1, w("nueve")
        s = V.escena(sc, "madrid", dur, [(0, -.2), (t1, -.1), (t1 + .5, .4), (99, .45)], [(0, -1), (t1 - .01, -1), (t1, 200), (t1 + .6, MAD), (99, MAD)], [(0, -1)])
        c, = s.toda(1, cara="grito")
        g = s.toda(-1, cara="sorpresa")
        caras(c, (t1 + .6, "picaro"), (t3, "feliz"))
        caras(g[0], (0, "picaro"), (t1, "sorpresa"))
        premios(c, "champions", 4, t2, dur)
        s.e.cifra(t1, t2 - .05, "{}", "CON EL MADRID", "morado", [(t1, 200), (t1 + .6, MAD)])
        s.e.cifra(t3, 99, "9 TEMPORADAS", "Y 4 CHAMPIONS", "blanco")
        return s.fin([(0, s.uno(1)), (t1 + .1, s.tras(1, lejos=5.2)), (t2, pl(busto, c, -.6, 4.4, 1.75), 1)], [(t1 + .5, 10, .05)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [w("portugal"), w("united")], [w("ciento"), w("ciento", 2)]
        s = V.escena(sc, "dos", dur, jala(.45, ts, -.2), [(0, MAD)], cuenta(ts, (146, 145)))
        c, = s.toda(1, cara="picaro")
        caras(c, (ts[1], "sorpresa"))
        return s.fin(s.suma(-1, (0, 1), us, ts, "naranja"))

    def s_raro(sc, dur):
        """El de Arabia y el del United, con la misma cifra: se miran."""
        w = Reloj(N, "raro")
        u, t, t2 = w("arabia"), w("ciento"), w("los") - .08
        s = V.escena(sc, "raro", dur, jala(.05, [t], -.2), [(0, MAD)], cuenta([t], [145], 291))
        c, = s.toda(1, cara="enfadado")
        g = s.toda(-1, (0, 1), cara="picaro")
        cor = s.suma(-1, [2], [u], [t], "naranja", t2)
        a = s.g[-1, 2]
        caras(a, (t2, "sorpresa"))
        caras(g[1], (t2, "sorpresa"))
        g[1].cabeza(fr(t2) + 4, .5, 0, 0)
        a.cabeza(fr(t2) + 4, -.5, 0, 0)
        s.e.cifra(t2, 99, "145 = 145", "AL NASSR Y UNITED", "amarillo")
        med = lambda t: (g[1].pos(t) + a.pos(t)) / 2
        return s.fin([(0, pl(cara, c, -.45, 1.84)), (w("raro") - .2, s.fila(-1))] + cor[:1] + [(t + .55, s.fila(-1)), (t2, pl(toma, (.5, 4.9, 1.75), (.35, 4.4, 1.7), (0, 0, 1.45), sigue=med, lente=27), 1)], [(t2, 8, .03)])

    def s_juve(sc, dur):
        w = Reloj(N, "juve")
        us, ts = [w("juventus"), w("niño")], [w("ciento"), w("cinco")]
        s = V.escena(sc, "juve", dur, jala(-.15, ts, -.15), [(0, MAD)], cuenta(ts, (101, 5), 436))
        c, = s.toda(1, cara="enfadado")
        caras(c, (ts[0], "sorpresa"), (ts[1], "picaro"))
        s.toda(-1, (0, 1, 2), cara="picaro")
        cor = s.suma(-1, (3, 4), us, ts, "naranja")
        caras(s.g[-1, 4], (ts[1] - .1, "enfadado"))
        return s.fin(cor[:2] + [(us[1] - .1, pl(busto, s.g[-1, 4], -.5, 3.6, 1.35), 1), (ts[1] + .55, s.fila(-1))])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("quinientos"), w("ganan") - .08, w("otros") - .05
        s = V.escena(sc, "cierre", dur, [(0, -.3), (t1, -.4), (t2, -.8), (t2 + .6, -1.8), (t3 + .4, -2.35), (99, -2.5)], [(0, MAD)], [(0, 542)])
        c, = s.toda(1, cara="grito")
        g = s.toda(-1, cara="grito")
        caras(c, (t1 + .2, "sorpresa"), (t3 + .2, "triste"))
        for p in g:
            caras(p, (t2 + .3, "feliz"))
        s.hunde((t2 + .35, t2 + .8))
        confeti_desde((-4.2, 2.0, 0), 2.4, 3.4, 140, fr(t2 + .3), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "542", "LOS OTROS 5", "naranja")
        s.e.cifra(t2, 99, "¡POR 92!", "GANAN LOS OTROS CINCO", "amarillo")
        s.e.fx("golpe", t0=t2 + .2, dur=.35)
        return s.fin([(0, s.fila(-1)), (t1 + .6, pl(cara, c, -.45, 1.6)), (t2, s.tras(1, lejos=5.2, alto=2.5, q=.85), 1), (t3 + .45, s.fila(-1))], [(t2 + .2, 24, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
