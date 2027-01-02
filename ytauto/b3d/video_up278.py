"""278 «¿Más goles con su selección: Messi solo o las tres erres de Brasil?»: tira y afloja sobre un foso con tiburones.
Guion: guiones/278_messi_vs_tres_erres.yaml. Ronaldo 62, Rivaldo 35 y Ronaldinho 33: 130. Messi, 126."""
from . import duelo as du
from .duelo import bpy

RON, RIV, DIN, MES = 62, 35, 33, 126
DOS, TRES = RON + RIV, RON + RIV + DIN

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "278", (CEL, VER), ("MESSI", "LAS 3 R")
    ERR = (("nazario", "RONALDO", RON), ("rivaldo_bra", "RIVALDO", RIV), ("ronaldinho_bra", "RONALDINHO", DIN))
    AGUA = (90, 200, 240)

    def base(sc, n, dur, dx, cb=None, ca=None, cara="enfadado"):
        m = cuerda(sc, n, dur, dx, ETQ, F, "tiburones")
        if cb:
            m.e.marcador(ca or [(0, -1)], cb)
        return m, m.tira("messi", 1, 0, 11, cara=cara)

    def erre(m, i, **k):
        return m.tira(ERR[i][0], -1, i, 21 + i, **k)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("messi") - .1, w("tres") - .1, w("brasil") - .05
        m, c = base(sc, "gancho", dur, [(0, 0), (t1, -.1), (t1 + .6, .25), (t2, .15), (dur, -.3)], cara="grito")
        g = [erre(m, i, cara=("grito", "enfadado", "grito")[i]) for i in range(3)]
        caras(c, (t2 + .3, "sorpresa"))
        e = m.e
        e.titulo("¿MESSI SOLO", "O LAS 3 R DE BRASIL?")
        nombre(e, t2 + .06, t3 - .02, "RONALDO", g[0], VER)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, g[0], -.45, 1.84), detras(.5, m, 1), enfila(w("con") - .05, m, -1, x=.9), tirando(t1, c, 1, 3.5), enfila(t2, m, -1), detras(t3 + .1, m, 1, 4.8, 1.8, lente=22)], latigos=[.5, t1, t2], temblores=[(0, 9, .05), (t2, 30, .02)])
        return e

    def caen(e, m, i, t, cara="grito"):
        p = erre(m, i, t0=max(.03, t - .55), cara=cara)
        polvo(m, -1, i, max(.03, t - .55))
        return p

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        t, u = [w("sesenta"), w("treinta")], w("rivaldo") - .12
        cb = [(0, 0), (t[0] - .05, 0), (t[0] + .5, RON), (t[1] - .05, RON), (t[1] + .5, DOS)]
        m, c = base(sc, "dos", dur, [(0, .45), (t[0], .45), (t[0] + .5, .2), (t[1], .2), (t[1] + .5, -.1), (dur, -.1)], cb, cara="picaro")
        e = m.e
        g = [caen(e, m, i, t[i]) for i in range(2)]
        caras(c, (t[1], "sorpresa"))
        for i in range(2):
            e.cifra(t[i], (u if i == 0 else 99) - .04, "+" + str(ERR[i][2]), ERR[i][1], "verde")
        e.planos([tirando(0, g[0], -1, 3.7), detras(t[0] + .5, m, 1, 5.0, 2.3), tirando(u, g[1], -1, 3.8), enfila(t[1] + .5, m, -1, x=.9), tirando(t[1] + 1.6, c, 1, 3.6)], latigos=[0, u, t[1] + 1.6], temblores=[(max(.03, x - .55) + .34, 9, .05) for x in t])
        return e

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        t, t2 = w("treinta"), w("ciento")
        cb = [(0, DOS), (t - .05, DOS), (t + .5, TRES)]
        m, c = base(sc, "tres", dur, [(0, -.1), (t, -.1), (t + .5, -.35), (t2, -.35), (t2 + .5, -.55), (dur, -.55)], cb)
        e = m.e
        g = [erre(m, 0, cara="enfadado"), erre(m, 1, cara="grito"), caen(e, m, 2, t)]
        caras(g[2], (t2, "feliz"))
        caras(c, (t2 - .2, "sorpresa"))
        e.cifra(t, t2 - .08, "+33", "RONALDINHO", "verde")
        e.cifra(t2, 99, "130", "ENTRE LOS TRES", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        salpica((.85, .3, -.1), t2 + .25, AGUA, 22, .8, 5)
        e.planos([tirando(0, g[2], -1, 3.9), detras(t + .5, m, -1, 5.3, 2.3), enfila(t2 - .1, m, -1, x=1.0), tirando(t2 + .9, c, 1, 3.6)], latigos=[0, t2 - .1], temblores=[(max(.03, t - .55) + .34, 9, .05), (t2 + .1, 10, .05)])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t0, t1, t2, t3 = w("pasa"), w("ronaldinho"), w("rivaldo"), w("doble")
        ca = [(0, 0), (t0, 0), (t1, DIN), (t1 + .5, DIN), (t2, RIV), (t2 + .45, RIV), (t3 + .25, 2 * RON), (99, 2 * RON)]
        m, c = base(sc, "messi", dur, [(0, -.55), (t0, -.55), (t1 + .3, -.35), (t2, -.3), (t2 + .4, -.2), (t3, .05), (t3 + .5, .3), (dur, .3)], [(0, TRES)], ca, cara="grito")
        g = [erre(m, i, cara="picaro") for i in range(3)]
        caras(g[2], (t1, "sorpresa"))
        caras(g[1], (t2, "sorpresa"))
        caras(g[0], (t3 + .1, "sorpresa"))
        e = m.e
        e.cifra(t1, t1 + 1.0, "33", "COMO RONALDINHO", "celeste")
        e.cifra(t2, t3 - .1, "35", "COMO RIVALDO", "celeste")
        e.cifra(t3 + .2, 99, "124", "EL DOBLE QUE RONALDO", "amarillo")
        e.planos([tirando(0, c, 1, 3.5), detras(t0 + .35, m, 1, 4.9, 2.2), tirando(t1 + .25, g[2], -1, 3.7), tirando(t2 - .1, g[1], -1, 3.7), detras(t2 + .6, m, -1, 5.0, 2.2), tirando(t3 + .1, g[0], -1, 3.5), enfila(t3 + .95, m, 1, mx=1.4)], latigos=[t1 + .25, t2 - .1, t3 + .1], temblores=[(t3 + .2, 10, .05)])
        return e

    def s_raro(sc, dur):
        """Tres balones sobre la cabeza de Messi y uno para cada brasileño."""
        w = Reloj(N, "raro")
        t1, t2, t3, t4 = w("tres") - .05, w("brasil") - .05, w("mismo"), w("día") + .1
        m, c = base(sc, "raro", dur, [(0, .3), (t1, .2), (t2, .15), (t2 + .6, .5), (dur, .45)], [(0, TRES)], [(0, 2 * RON)], cara="picaro")
        g = [erre(m, i, cara="enfadado") for i in range(3)]
        for i, p in enumerate(g):
            caras(p, (t2 + .15 + .1 * i, "sorpresa"), (t3 + .2, "triste"))
        caras(c, (t1, "picaro"), (t3, "feliz"))
        for i in range(3):
            b, a = pelota(f"gol{i}", .2), t1 + .16 * i
            x = .48 * (i - 1)
            for f in range(1, fr(dur) + 6):
                t = (f - 1) / FPS
                u = (t - t2 - .14 * i) / .42
                p, q = c.pos(t) + Vector((-x, .05, c.h * 1.5 + .04 * math.sin(6 * t + i))), g[i].pos(t) + Vector((0, .15, g[i].h * 1.05))
                if t < a:
                    p = Vector((3 * i, 0, -60))
                elif 0 < u < 1:
                    p = p.lerp(q, u) + Vector((0, .3 * math.sin(u * PI), 1.0 * math.sin(u * PI)))
                elif u >= 1:
                    v = (u - 1) * .42
                    p = q + Vector((0, 1.3 * v, 1.9 * v - 4.9 * v * v))
                    p.z = max(.2, p.z)
                key(b, f, location=p, rotation_euler=(9 * t, 3 * t, 0))
        e = m.e
        e.cifra(t1, t2 - .03, "3 GOLES", "DE MESSI, ¿A QUIÉN?", "celeste")
        e.cifra(t3, 99, "EL MISMO DÍA", "ARGENTINA 4 - 3 BRASIL, 2012", "amarillo")
        e.planos([cara(0, g[1], .4, 1.84), busto(w("raro") - .25, c, .6, 4.1, 1.75), busto(w("esos") + .1, c, -.7, 3.7, 1.8), detras(t2 - .05, m, 1, 5.0, 2.4), enfila(t2 + .8, m, -1, x=1.0), tirando(t3 + .15, c, 1, 3.5)], latigos=[t2 - .05, t3 + .15], temblores=[(t2 + .45 + .14 * i, 6, .05) for i in range(3)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("ciento"), w("ciento", 2), w("ganan")
        ca = [(0, 2 * RON), (t1, 2 * RON), (t1 + .5, MES), (99, MES)]
        m, c = base(sc, "cierre", dur, [(0, .45), (t1, .4), (t2, .1), (t2 + .5, -.5), (t3, -.9), (t3 + .5, -1.7), (t3 + 1.0, -2.2), (dur + .5, -2.35)], [(0, TRES)], ca, cara="grito")
        g = [erre(m, i, cara="grito") for i in range(3)]
        caras(c, (t2 + .2, "sorpresa"), (t3 + .5, "triste"))
        for p in g:
            caras(p, (t3 + .4, "feliz"))
        salpica((-.3, .4, -.1), t3 + .35, AGUA, 30, 1.2, 6)
        salpica((-.5, .4, -.1), t3 + .8, AGUA, 22, .9, 7)
        confeti_desde((-3.6, 2.0, 0), 2.0, 3.4, 130, fr(t3 + .4), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, t2 - .2, "126", "MESSI SOLO", "celeste")
        e.cifra(t2, t3 - .06, "130", "LAS 3 R", "verde")
        e.cifra(t3, 99, "¡POR 4 GOLES!", "GANAN LAS 3 R", "amarillo")
        e.fx("golpe", t0=t3 + .1, dur=.35)
        e.planos([tirando(0, c, 1, 3.5), detras(t1 + .15, m, 1, 5.0, 2.3), enfila(t2 - .1, m, -1, x=1.0), detras(t3 - .1, m, 1, 5.2, 2.5, .3, .5, q=.85), cara(t3 + 1.1, g[2], -.45, 1.5)], latigos=[0, t2 - .1, t3 - .1], temblores=[(t3 + .1, 24, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
