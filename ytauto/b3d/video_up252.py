"""252 «¿Quién metió más goles: los cuatro GOAT o cinco máquinas?»: tira y afloja, un kilo de fuerza por gol.
Guion: guiones/252_cuatro_goat_cinco_maquinas.yaml. Lewandowski 711, Suárez 617, Ibrahimović 561, Kane 529, Benzema 524 = 2.942.
Cristiano 992, Messi 937, Pelé 762, Maradona 345 = 3.036."""
from . import duelo as du
from .duelo import bpy

LEW, SUA, IBR, KAN, BEN = 711, 617, 561, 529, 524
CRI, MES, PEL, MAR = 992, 937, 762, 345
CINCO, TRES, CUATRO = LEW + SUA + IBR + KAN + BEN, CRI + MES + PEL, CRI + MES + PEL + MAR

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "252", (MOR, NAR), ("5 MÁQUINAS", "4 GOAT")
    MAQ = (("lewa", "LEWANDOWSKI", LEW), ("suarez_uru", "SUÁREZ", SUA), ("ibra", "IBRAHIMOVIĆ", IBR), ("kane", "KANE", KAN), ("benzema", "BENZEMA", BEN))
    GOA = (("cr", "CRISTIANO", CRI), ("messi", "MESSI", MES), ("pele", "PELÉ", PEL), ("maradona", "MARADONA", MAR))

    def base(sc, n, dur, dx, ca=None, cb=None, tema="barro"):
        m = cuerda(sc, n, dur, dx, ETQ, F, tema)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def maq(m, i, **k):
        return m.tira(MAQ[i][0], 1, i, 11 + i, **k)

    def goa(m, i, **k):
        return m.tira(GOA[i][0], -1, i, 21 + i, **k)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cuatro") - .1, w("cinco") - .1, w("máquinas") + .1
        m = base(sc, "gancho", dur, [(0, 0), (t1, .1), (t1 + .6, -.2), (t2, -.1), (dur, .3)])
        g, q = [goa(m, i, cara="grito") for i in range(4)], [maq(m, i, cara=("grito", "enfadado")[i % 2]) for i in range(5)]
        caras(g[0], (t3, "sorpresa"))
        e = m.e
        e.titulo("¿4 GOAT", "O 5 MÁQUINAS?")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, g[0], -.45, 1.68), detras(.5, m, 1), enfila(t1, m, -1, x=1.0), tirando(t1 + .95, g[1], -1, 3.6, 1.65), enfila(t2, m, 1), detras(t3, m, -1, 4.8, 1.8, lente=22)], latigos=[.5, t1, t2], temblores=[(0, 9, .05), (t2, 30, .02)])
        return e

    def caen(sc, n, dur, ids, ts, dx, v0, ca, viejos=(), frente=None, us=None):
        """Van cayendo del cielo, uno por cifra, y la cuerda cede un poco con cada uno."""
        m = base(sc, n, dur, dx, ca)
        for i in viejos:
            maq(m, i, cara="grito")
        c = goa(m, 0, cara="picaro")
        caras(c, (ts[-1], "sorpresa"))
        t0s = [max(.03, min(t - .55, u + .02)) for t, u in zip(ts, us or ts)]
        ps = [maq(m, i, t0=t0, cara="grito") for i, t0 in zip(ids, t0s)]
        e = m.e
        for p, i, t, t0, t1 in zip(ps, ids, ts, t0s, [x - .6 for x in ts[1:]] + [99]):
            polvo(m, 1, i, t0)
            e.cifra(t, t1, "+" + str(MAQ[i][2]), MAQ[i][1], "blanco")
        return m, c, ps

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        t = [w("setecientos"), w("seiscientos"), w("quinientos")]
        ca = [(0, 0), (t[0] - .05, 0), (t[0] + .5, LEW), (t[1] - .05, LEW), (t[1] + .5, LEW + SUA), (t[2] - .05, LEW + SUA), (t[2] + .5, LEW + SUA + IBR)]
        m, c, ps = caen(sc, "tres", dur, (0, 1, 2), t, [(0, -.3), (t[0], -.3), (t[0] + .5, -.1), (t[1], -.1), (t[1] + .5, .1), (t[2], .1), (t[2] + .5, .35), (dur, .4)], 0, ca, us=[0, 99, 99])
        u = [0, w("suárez") - .12, w("ibrahimović") - .12]
        m.e.planos([tirando(0, ps[0], 1, 3.8), enfila(t[0] + .55, m, 1, x=.9), tirando(u[1], ps[1], 1, 3.8), detras(t[1] + .55, m, 1, 5.0, 2.3), tirando(u[2], ps[2], 1, 4.0, 1.6), enfila(t[2] + .6, m, 1)], latigos=u, temblores=[(.37, 9, .05)] + [(x - .21, 9, .05) for x in t[1:]])
        return m.e

    def s_cinco(sc, dur):
        w = Reloj(N, "cinco")
        t, t3, v0 = [w("quinientos"), w("quinientos", 2)], w("casi"), LEW + SUA + IBR
        ca = [(0, v0), (t[0] - .05, v0), (t[0] + .5, v0 + KAN), (t[1] - .05, v0 + KAN), (t[1] + .5, CINCO)]
        m, c, ps = caen(sc, "cinco", dur, (3, 4), t, [(0, .4), (t[0], .4), (t[0] + .5, .6), (t[1], .6), (t[1] + .5, .8), (t3 + .4, 1.0), (dur, 1.05)], v0, ca, (0, 1, 2))
        e = m.e
        e.meta["cifras"][-1][1] = t3 - .08
        e.cifra(t3, 99, "2942", "ENTRE LOS CINCO", "morado")
        e.fx("golpe", t0=t3, dur=.35)
        salpica((-.85, .3, -.1), t3 + .3, (120, 78, 48), 22, .8, 5)
        e.planos([tirando(0, ps[0], 1, 3.9), enfila(t[0] + .5, m, 1, mx=3.0), tirando(w("benzema") - .1, ps[1], 1, 3.9), enfila(t[1] + .6, m, -1, x=.9), detras(t3 - .1, m, -1, 4.9, 1.9)], latigos=[0, w("benzema") - .1, t3 - .1], temblores=[(max(.03, x - .55) + .34, 9, .05) for x in t] + [(t3 + .2, 12, .05)])
        return e

    def s_goat(sc, dur):
        w = Reloj(N, "goat")
        t = [w("novecientos"), w("novecientos", 2), w("setecientos")]
        u = [0, w("messi") - .12, w("pelé") - .12]
        cb = [(0, 0), (t[0] - .05, 0), (t[0] + .5, CRI), (t[1] - .05, CRI), (t[1] + .5, CRI + MES), (t[2] - .05, CRI + MES), (t[2] + .5, TRES)]
        m = base(sc, "goat", dur, [(0, 1.0), (t[0], 1.0), (t[0] + .5, .7), (t[1], .7), (t[1] + .5, .4), (t[2], .4), (t[2] + .5, .15), (dur, .1)], [(0, CINCO)], cb)
        q = [maq(m, i, cara="enfadado") for i in range(5)]
        g = [goa(m, i, cara="enfadado") for i in range(3)]
        for p, a in zip(g, t):
            caras(p, (a - .1, "grito"))
        caras(q[0], (t[1], "sorpresa"))
        e = m.e
        for i, (p, a, b) in enumerate(zip(g, t, [u[1], u[2], 99])):
            e.cifra(a, b - .05, "+" + str(GOA[i][2]), GOA[i][1], ("naranja", "celeste", "verde")[i])
        e.planos([tirando(0, g[0], -1, 3.5), detras(t[0] + .55, m, -1, 5.0, 2.3), tirando(u[1], g[1], -1, 3.5), enfila(t[1] + .6, m, 1), tirando(u[2], g[2], -1, 3.5), detras(t[2] + .6, m, 1, 4.9, 2.1)], latigos=u, temblores=[(x, 8, .04) for x in t])
        return e

    def s_raro(sc, dur):
        """Se queda quieta la cuerda y cae Maradona cuando la voz lo nombra."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("doscientos"), w("solo") - .1, w("maradona")
        m = base(sc, "raro", dur, [(0, .15), (t2, .25), (dur, .2)], [(0, CINCO)], [(0, TRES)])
        q, g = [maq(m, i, cara="picaro") for i in range(5)], [goa(m, i, cara="enfadado") for i in range(3)]
        d = goa(m, 3, t0=t3 - .25, cara="enfadado")
        polvo(m, -1, 3, t3 - .25)
        caras(d, (t3 + .3, "grito"))
        caras(q[0], (t3, "sorpresa"))
        caras(g[2], (t2, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .05, "FALTAN 251", "PARA EMPATAR", "blanco")
        nombre(e, t3 + .12, 99, "MARADONA", d, NAR)
        e.planos([tirando(0, g[0], -1, 3.6), detras(t1 - .05, m, -1, 5.1, 2.4), tirando(t1 + .95, g[1], 1, 3.6), tirando(t2, q[0], 1, 3.7), enfila(w("queda") + .2, m, -1, mx=2.9), tirando(t3 - .2, d, -1, 3.9)], latigos=[t1 + .95, t2, t3 - .2], temblores=[(t3 + .1, 9, .06)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("trescientos"), w("ganan")
        cb = [(0, TRES), (t1, TRES), (t2 - .1, CINCO + 20), (t2 + .3, CUATRO), (99, CUATRO)]
        m = base(sc, "cierre", dur, [(0, .2), (t1, .15), (t2 - .2, -.2), (t2 + .4, -1.3), (t2 + 1.0, -2.3), (dur + .5, -2.5)], [(0, CINCO)], cb)
        q, g = [maq(m, i, cara="enfadado") for i in range(5)], [goa(m, i, cara="grito") for i in range(4)]
        for i, p in enumerate(q):
            caras(p, (t2 - .2 + .08 * i, "sorpresa"))
        for p in g:
            caras(p, (t2 + .8, "feliz"))
        for i, t in ((0, t2 + .25), (1, t2 + .6), (2, t2 + 1.0)):
            salpica((.5, .4, -.1), t, (120, 78, 48), 26, 1.0, 6 + i)
        confeti_desde((-3.4, 2.0, 0), 2.0, 3.4, 130, fr(t2 + .3), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, t2 - .08, "+345", "MARADONA", "naranja")
        e.cifra(t2, 99, "3036", "LOS CUATRO", "amarillo")
        e.fx("golpe", t0=t2 + .1, dur=.35)
        e.planos([tirando(0, g[3], -1, 3.6), detras(t2 - .25, m, -1, 5.3, 2.5, .3, .5, q=.85), cara(t2 + .95, g[0], -.45, 1.5)], latigos=[0, t2 - .25], temblores=[(t2 + .1, 24, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
