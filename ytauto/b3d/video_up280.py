"""280 «¿Messi + Cristiano o cinco leyendas?»: tira y afloja sobre un foso de barro.
Guion: guiones/280_dos_contra_cinco_leyendas.yaml. Pelé 762, Ronaldo 414, Maradona 345, Ronaldinho 299 y Zidane 156: 1.976. Cristiano 992 y Messi 937: 1.929."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N = "280"
    V = Soga(N, (CEL, NAR), ("MESSI + CR7", "5 LEYENDAS"), "barro", [("cr", "CRISTIANO", 992), ("messi", "MESSI", 937)],
             [("pele", "PELÉ", 762), ("nazario", "RONALDO", 414), ("maradona", "MARADONA", 345), ("ronaldinho", "RONALDINHO", 299), ("zidane", "ZIDANE", 156)])
    T3, T5, T2 = 1521, 1976, 1929

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3, t4 = separa(w("messi") - .1, w("cristiano") - .1, w("cinco") - .1, w("juntas") - .1)
        s = V.escena(sc, "gancho", dur, [(0, .1), (.5, -.15), (t1, .2), (t2 + .4, .35), (t3, .1), (dur, -.35)])
        c, l = s.toda(1, cara="grito")
        g = s.toda(-1, cara=("grito", "enfadado", "picaro"))
        caras(l, (t3 + .2, "sorpresa"))
        s.e.titulo("¿MESSI + CRISTIANO", "O 5 LEYENDAS?")
        nombre(s.e, t1 + .05, t2 - .04, "MESSI", l, CEL)
        nombre(s.e, t2 + .05, t3 - .04, "CRISTIANO", c, ROJ)
        s.e.fx("golpe", t0=0, dur=.35)
        return s.fin([(0, pl(cara, g[2], .45, 1.66)), (.5, s.tras(1, lejos=6.2), 1), (w("metió"), s.fila(-1)), (t1, s.uno(1, 1), 1), (t2, s.uno(1, 0), 1), (t3, s.fila(-1), 1), (t4, s.tras(1, lejos=6.2, alto=2.1))], [(0, 9, .05), (t3, 24, .02)])

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        us, ts = [w("pelé"), w("ronaldo"), w("maradona")], [w("setecientos"), w("cuatrocientos"), w("trescientos")]
        s = V.escena(sc, "tres", dur, jala(.5, ts, -.2), cb=cuenta(ts, (762, 414, 345)))
        c, l = s.toda(1, cara="picaro")
        caras(c, (ts[1], "sorpresa"))
        caras(l, (ts[0] + .5, "sorpresa"))
        return s.fin(s.suma(-1, (0, 1, 2), us, ts, "naranja"))

    def s_cinco(sc, dur):
        w = Reloj(N, "cinco")
        us, ts, t3 = [w("ronaldinho"), w("zidane")], [w("doscientos"), w("ciento")], w("casi")
        s = V.escena(sc, "cinco", dur, jala(-.1, ts + [t3], -.17), cb=cuenta(ts, (299, 156), T3))
        c, l = s.toda(1, cara="enfadado")
        caras(c, (t3, "sorpresa"))
        caras(l, (t3 + .1, "sorpresa"))
        v = s.toda(-1, (0, 1, 2), cara="picaro")
        cor = s.suma(-1, (3, 4), us, ts, "naranja", t3)
        for p in v:
            caras(p, (t3, "grito"))
        s.e.cifra(t3, 99, "1.976", "ENTRE LOS CINCO", "amarillo")
        s.e.fx("golpe", t0=t3, dur=.35)
        return s.fin(cor + [(t3 - .08, s.fila(-1), 1), (t3 + .9, s.tras(1, lejos=6.2))], [(t3 + .1, 12, .05)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [w("cristiano"), w("messi")], [w("novecientos"), w("novecientos", 2)]
        s = V.escena(sc, "dos", dur, jala(-.6, ts, .32), cuenta(ts, (992, 937), -1), [(0, T5)])
        g = s.toda(-1, cara="picaro")
        cor = s.suma(1, (0, 1), us, ts, "celeste")
        for p in g[:3]:
            caras(p, (ts[1] + .3, "sorpresa"))
        return s.fin(cor)

    def s_raro(sc, dur):
        """Una X sobre Zidane, desaparece y la cuerda se va al otro lado."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("quita") - .1, w("zidane") + .25, w("ganan") - .05
        s = V.escena(sc, "raro", dur, [(0, 0), (t2, -.05), (t3, .15), (t3 + .6, .55), (99, .6)], [(0, T2)], [(0, T5), (t2, T5), (t2 + .4, T5 - 156), (99, T5 - 156)])
        c, l = s.toda(1, cara="enfadado")
        g = s.toda(-1, (0, 1, 2, 3), cara="picaro")
        z = s.pon(-1, 4, cara="picaro", t1=t2 + .2)
        caras(z, (t1 + .1, "sorpresa"))
        aspa("equis", lambda t: z.pos(t) + Vector((0, .5, 1.35)), t1 + .15, t2 + .2, dur, 1.0)
        humo(Vector(z.pos(t2)) + Vector((0, .2, .9)), t2 + .2, (250, 250, 250), 16, 1.0, 9)
        for p in g:
            caras(p, (t3, "sorpresa"))
        for p in (c, l):
            caras(p, (t3, "feliz"))
        s.e.cifra(t2 + .1, t3 - .05, "SIN ZIDANE", "1.820 GOLES", "naranja")
        s.e.cifra(t3, 99, "¡GANAN!", "1.929 CONTRA 1.820", "celeste")
        return s.fin([(0, pl(cara, g[2], -.45, 1.6)), (w("raro") - .2, s.fila(-1)), (t1, pl(busto, z, -.5, 3.8), 1), (t3, s.tras(1, lejos=6.2), 1), (t3 + .8, s.uno(1, 0))], [(t2 + .2, 9, .05)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("con"), w("no") - .05, w("ganan") - .05, w("cuarenta")
        s = V.escena(sc, "cierre", dur, [(0, .6), (t0 + .3, .55), (t1, .1), (t2, -.7), (t2 + .6, -1.9), (t3, -2.5), (99, -2.7)], [(0, T2)], [(0, T5 - 156), (t0 + .1, T5 - 156), (t0 + .5, T5), (99, T5)])
        c, l = s.toda(1, cara="enfadado")
        g = s.toda(-1, (0, 1, 2, 3), cara="grito") + [s.pon(-1, 4, t0, "grito")]
        caras(c, (t1, "sorpresa"), (t3, "triste"))
        caras(l, (t2 - .1, "sorpresa"), (t3 + .2, "triste"))
        for p in g:
            caras(p, (t3 - .1, "feliz"))
        s.hunde((t2 + .25, t2 + .7, t3 + .1))
        confeti_desde((-4.4, 2.0, 0), 2.4, 3.4, 140, fr(t3), fr(dur) + 20, 21)
        s.e.cifra(t1, t2 - .05, "¡NO LLEGAN!", "1.929 CONTRA 1.976", "naranja")
        s.e.cifra(t3, 99, "¡POR 47!", "GANAN LAS LEYENDAS", "amarillo")
        s.e.fx("golpe", t0=t2 + .1, dur=.35)
        return s.fin([(0, pl(cara, g[1], -.45, 1.6)), (t0 - .12, s.uno(-1, 4, d=3.8), 1), (t1, pl(cara, c, -.45, 1.6), 1), (t2, s.tras(1, lejos=6.0, alto=2.5, q=.85), 1), (t3, s.fila(-1), 1), (t3 + .9, pl(cara, g[2], -.45, 1.5))], [(t2 + .1, 24, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
