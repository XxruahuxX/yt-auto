"""286 «¿Cristiano o los tres mejores de México?»: tira y afloja sobre un foso con tiburones.
Guion: guiones/286_cristiano_vs_tres_mexicanos.yaml. Chicharito 52, Raúl Jiménez 47 y Borgetti 46: 145. Cristiano, 146."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N = "286"
    V = Soga(N, (ROJ, VER), ("CRISTIANO", "LOS 3 DE MÉXICO"), "tiburones", [("cr", "CRISTIANO", 146)],
             [("chicharito", "CHICHARITO", 52), ("jimenez", "RAÚL JIMÉNEZ", 47), ("borgetti", "BORGETTI", 46)])
    TRES, CRI = 145, 146

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cristiano") - .1, w("tres") - .1, w("méxico") - .1
        s = V.escena(sc, "gancho", dur, [(0, .1), (t1, -.1), (t1 + .6, .25), (t2, .1), (dur, -.3)])
        c, = s.toda(1, cara="grito")
        g = s.toda(-1, cara=("picaro", "grito", "enfadado"))
        caras(c, (t2 + .2, "sorpresa"))
        caras(g[0], (t2, "grito"))
        s.e.titulo("¿CRISTIANO SOLO", "O LOS 3 DE MÉXICO?")
        nombre(s.e, t1 + .05, t2 - .05, "CRISTIANO", c, ROJ)
        nombre(s.e, t2 + .05, t3 - .03, "CHICHARITO", g[0], VER)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, c, -.45, 1.84)), (.5, s.tras(1), 1), (w("goles"), s.fila(-1)), (t1, s.uno(1), 1), (t2, s.uno(-1, 0), 1), (t2 + .55, s.fila(-1)), (t3 + .1, s.tras(1, lejos=4.8, alto=1.8, lente=22), 1)], [(0, 9, .05), (t2, 24, .02)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [w("chicharito"), w("raúl")], [w("cincuenta"), w("cuarenta")]
        s = V.escena(sc, "dos", dur, jala(.45, ts, -.25), cb=cuenta(ts, (52, 47)))
        c, = s.toda(1, cara="picaro")
        caras(c, (ts[1], "sorpresa"))
        return s.fin(s.suma(-1, (0, 1), us, ts, "verde"))

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        u, t, t2, t3 = w("borgetti"), w("cuarenta"), w("ciento"), w("tres")
        s = V.escena(sc, "tres", dur, jala(-.05, [t, t2], -.25), cb=cuenta([t], [46], 99))
        c, = s.toda(1, cara="enfadado")
        caras(c, (t2, "sorpresa"))
        g = s.toda(-1, (0, 1), cara="picaro")
        cor = s.suma(-1, [2], [u], [t], "verde", t2)
        for p in g:
            caras(p, (t2, "grito"))
        s.e.cifra(t2, 99, "145", "ENTRE LOS TRES", "amarillo")
        s.e.fx("golpe", t0=t2, dur=.35)
        return s.fin(cor + [(t2 - .08, s.fila(-1), 1), (t3 - .2, pl(cara, c, -.45, 1.6))], [(t2 + .1, 12, .05)])

    def s_raro(sc, dur):
        """Cae la camiseta del Madrid: los dos, compañeros en 2014-15, con la Champions encima."""
        w = Reloj(N, "raro")
        t1, t2, t3, t4 = w("chicharito") - .1, w("cristiano") - .1, w("compañeros") - .1, w("madrid")
        s = V.escena(sc, "raro", dur, [(0, -.5), (t2, -.4), (t3, .05), (99, .05)], cb=[(0, TRES)])
        c, = s.toda(1, cara="enfadado")
        g = s.toda(-1, cara="picaro")
        caras(c, (t3, "picaro"), (t4, "feliz"))
        caras(g[0], (t1, "feliz"), (t3, "picaro"), (t4, "feliz"))
        for p in g[1:]:
            caras(p, (t3, "sorpresa"))
        nombre(s.e, t1 + .05, t2 - .05, "CHICHARITO", g[0], VER)
        nombre(s.e, t2 + .05, t3 - .05, "CRISTIANO", c, ROJ)
        s.e.cifra(t3, 99, "COMPAÑEROS", "REAL MADRID, 2014-2015", "amarillo")
        return s.fin([(0, pl(cara, g[1], .45, 1.8)), (w("raro") - .2, s.fila(-1)), (t1, pl(busto, g[0], .6, 3.7), 1), (t2, pl(busto, c, -.6, 3.9), 1), (t3, pl(toma, (.25, 6.6, 1.9), (.15, 6.0, 1.8), (0, 0, 1.2), sigue=lambda t: Vector((s.m.x(t), 0, 0)), lente=25), 1), (t4 - .05, pl(cara, g[0], -.45, 1.5))])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("cristiano") - .1, w("ciento"), w("gana") - .08, w("un")
        s = V.escena(sc, "cierre", dur, [(0, -.4), (t1, -.35), (t1 + .6, .15), (t2, .6), (t3, 1.7), (t3 + .6, 2.4), (99, 2.6)], [(0, -1), (t1 - .01, -1), (t1, 90), (t1 + .6, CRI), (99, CRI)], [(0, TRES)])
        c, = s.toda(1, cara="enfadado")
        g = s.toda(-1, cara="grito")
        caras(c, (t1, "grito"), (t3 + .2, "feliz"))
        for i, p in enumerate(g):
            caras(p, (t2 + .1 * i, "sorpresa"), (t3 + .4, "triste"))
        s.hunde((t3 - .1, t3 + .35), .4)
        confeti_desde((3.6, 2.0, 0), 2.0, 3.4, 130, fr(t3 + .1), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "{}", "CRISTIANO SOLO", "rojo", [(t1, 90), (t1 + .6, CRI)])
        s.e.cifra(t2, 99, "¡POR 1 GOL!", "GANA CRISTIANO", "amarillo")
        s.e.fx("golpe", t0=t3 - .1, dur=.35)
        return s.fin([(0, s.tras(-1)), (t0, s.uno(1), 1), (t1 + .1, s.tras(1)), (t2, s.fila(-1), 1), (t3, s.tras(-1, alto=2.5, q=.85)), (t3 + .7, pl(cara, c, -.45, 1.55))], [(t3 - .1, 20, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
