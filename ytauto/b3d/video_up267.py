"""267 «Cinco goleadores del Madrid contra cinco del Barça»: tira y afloja sobre pintura, un kilo de fuerza por gol.
Guion: guiones/267_cinco_goleadores_madrid_barca.yaml. Barça: 672, 232, 198, 194 y 184 = 1.480. Madrid: 450, 354, 323, 308 y 290 = 1.725."""
from . import duelo as du
from .duelo import bpy

BAR, MAD = (672, 232, 198, 194, 184), (450, 354, 323, 308, 290)

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "267", (MOR, GRB), ("MADRID", "BARÇA")
    QM = (("cr_mad", "CRISTIANO"), ("benzema", "BENZEMA"), ("raul_mad", "RAÚL"), ("distefano_mad", "DI STÉFANO"), ("santillana", "SANTILLANA"))
    QB = (("messi_bar", "MESSI"), ("suarez", "SUÁREZ"), ("cesar", "CÉSAR"), ("kubala", "KUBALA"), ("samitier", "SAMITIER"))

    def base(sc, n, dur, dx, ca=None, cb=None):
        m = cuerda(sc, n, dur, dx, ETQ, F, "pintura")
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def mad(m, i, **k):
        return m.tira(QM[i][0], 1, i, 11 + i, **k)

    def bar(m, i, **k):
        return m.tira(QB[i][0], -1, i, 21 + i, **k)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("madrid") - .1, w("barça") - .1, w("quién") - .08
        m = base(sc, "gancho", dur, [(0, 0), (t1, .3), (t2, -.2), (dur, .1)])
        a, b = [mad(m, i, cara=("grito", "enfadado")[i % 2]) for i in range(5)], [bar(m, i, cara=("grito", "enfadado")[i % 2]) for i in range(5)]
        e = m.e
        e.titulo("¿5 DEL MADRID", "O 5 DEL BARÇA?")
        nombre(e, t1 + .05, t1 + .95, "CRISTIANO", a[0], MOR)
        nombre(e, t2 + .05, t3 - .04, "MESSI", b[0], GRB)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, a[0], .45, 1.68), detras(.5, m, -1), tirando(t1, a[0], 1, 3.6, 1.7), enfila(t1 + .95, m, -1), tirando(t2, b[0], -1, 3.6, 1.65), detras(t3, m, 1, 4.9, 2.1)], latigos=[.5, t1, t2, t3], temblores=[(0, 9, .05)])
        return e

    def s_barca(sc, dur):
        """Messi solo y, con cada nombre, uno más en la cuerda."""
        w = Reloj(N, "barca")
        t1, t5 = w("seiscientos"), w("mil")
        ts = [w("césar"), w("suárez"), w("kubala"), w("samitier")]
        v, cb = BAR[0], [(0, 0), (t1 - .05, 0), (t1 + .5, BAR[0])]
        for t, g in zip(ts, (BAR[1], BAR[2], BAR[3], BAR[4])):
            cb += [(t - .01, v), (t + .2, v + g)]
            v += g
        m = base(sc, "barca", dur, [(0, .2), (t1, .2), (t1 + .6, -.1), (ts[0], -.1), (t5, -.6), (dur, -.7)], [(0, -1)], cb)
        l, c = bar(m, 0, cara="enfadado"), mad(m, 0, cara="picaro")
        caras(l, (t1, "grito"))
        caras(c, (t5, "sorpresa"))
        ps = [bar(m, j, t0=t - .28, cara="grito") for j, t in zip((2, 1, 3, 4), ts)]
        for j, t in zip((2, 1, 3, 4), ts):
            polvo(m, -1, j, t - .28)
        e = m.e
        e.cifra(t1, ts[0] - .15, "672", "MESSI", "celeste")
        for p, t, t9, x in zip(ps, ts, ts[1:] + [t5], ("CÉSAR", "SUÁREZ", "KUBALA", "SAMITIER")):
            nombre(e, t + .08, t9 - .08, x, p, GRB)
        e.cifra(t5, 99, "1480", "ENTRE LOS CINCO", "celeste")
        e.fx("golpe", t0=t5, dur=.3)
        e.planos([tirando(0, l, -1, 3.5), detras(t1 + .55, m, -1, 5.0, 2.3), tirando(ts[0] - .25, ps[0], -1, 4.3, 1.75), tirando(ts[1] - .2, ps[1], -1, 4.3, 1.75), tirando(ts[2] - .2, ps[2], -1, 4.3, 1.75), tirando(ts[3] - .2, ps[3], -1, 4.3, 1.75), detras(t5 - .1, m, 1, 5.0, 2.3), enfila(t5 + 1.0, m, -1)], latigos=[0, ts[0] - .25, t5 - .1], temblores=[(t + .06, 7, .04) for t in ts])
        return e

    def s_madrid(sc, dur):
        w = Reloj(N, "madrid")
        t = [w("cuatrocientos"), w("trescientos"), w("trescientos", 2)]
        u = [0, w("benzema") - .12, w("raúl") - .12]
        ca, v = [(0, 0)], 0
        for a, g in zip(t, MAD):
            ca += [(a - .05, v), (a + .5, v + g)]
            v += g
        m = base(sc, "madrid", dur, [(0, -.7), (t[0], -.7), (t[0] + .5, -.55), (t[1], -.5), (t[1] + .5, -.35), (t[2], -.3), (t[2] + .5, -.15), (dur, -.1)], ca, [(0, sum(BAR))])
        g = [mad(m, i, cara="enfadado") for i in range(3)]
        b = [bar(m, i, cara="picaro") for i in range(5)]
        for p, a in zip(g, t):
            caras(p, (a - .1, "grito"))
        caras(b[0], (t[2], "enfadado"))
        e = m.e
        for i, (a, x) in enumerate(zip(t, [u[1], u[2], 99])):
            e.cifra(a, x - .05, "+" + str(MAD[i]), QM[i][1], ("amarillo", "blanco", "morado")[i])
        e.planos([tirando(0, g[0], 1, 3.5), detras(t[0] + .55, m, 1, 5.0, 2.3), tirando(u[1], g[1], 1, 3.5), detras(t[1] + .6, m, -1, 4.9, 2.1), tirando(u[2], g[2], 1, 3.5), enfila(t[2] + .6, m, 1)], latigos=u, temblores=[(x, 8, .04) for x in t])
        return e

    def s_vuelco(sc, dur):
        w = Reloj(N, "vuelco")
        t0, t1, t2, v = .05, w("santillana"), w("mil"), sum(MAD[:3])
        ca = [(0, v), (.35, v), (.8, v + MAD[3]), (t1 - .02, v + MAD[3]), (t1 + .45, sum(MAD)), (99, sum(MAD))]
        m = base(sc, "vuelco", dur, [(0, -.1), (.4, -.1), (.8, .1), (t1, .1), (t1 + .5, .4), (t2 + .6, .9), (dur, 1.0)], ca, [(0, sum(BAR))])
        g = [mad(m, i, cara="grito") for i in range(3)]
        d, s = mad(m, 3, t0=t0, cara="grito"), mad(m, 4, t0=t1 - .3, cara="grito")
        polvo(m, 1, 3, t0)
        polvo(m, 1, 4, t1 - .3)
        b = [bar(m, i, cara="enfadado") for i in range(5)]
        for i, p in enumerate(b):
            caras(p, (t2 + .07 * i, "sorpresa"))
        salpica((-.85, .3, -.1), t2 + .5, (236, 60, 150), 22, .8, 5)
        e = m.e
        nombre(e, t0 + .4, t1 - .35, "DI STÉFANO", d, MOR)
        nombre(e, t1 + .08, t2 - .05, "SANTILLANA", s, MOR)
        e.cifra(t2, 99, "1725", "GANA EL MADRID", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([tirando(0, d, 1, 4.1, 1.65), tirando(t1 - .25, s, 1, 4.1, 1.65), detras(t2 - .1, m, -1, 4.9, 1.9), enfila(t2 + .95, m, 1, mx=2.8)], latigos=[0, t1 - .25, t2 - .1], temblores=[(t0 + .34, 9, .05), (t1 + .04, 9, .05), (t2 + .4, 12, .05)])
        return e

    def fuera(m, p, t):
        """Se va con una nube y una X: no cuenta."""
        aspa(f"x{p.n}", lambda u: p.pos(min(u, t)) + Vector((0, .5, 1.1)), t - .3, t + .25, m.e.dur, .9)
        humo(p.pos(t) + Vector((0, .2, 1.0)), t, (255, 246, 230), 16, .9, 4)

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2, t3 = w("cristiano") + .25, w("messi") + .25, w("mil")
        m = base(sc, "raro", dur, [(0, .5), (t1, .5), (t2, -.1), (t3, .1), (dur, .3)], pasos((0, sum(MAD)), (t3, sum(MAD[1:]))), pasos((0, sum(BAR)), (t2, -1)))
        c, l = mad(m, 0, t1=t1, cara="feliz"), bar(m, 0, t1=t2, cara="triste")
        g, b = [mad(m, i, cara="enfadado") for i in range(1, 5)], [bar(m, i, cara="enfadado") for i in range(1, 5)]
        fuera(m, c, t1)
        fuera(m, l, t2)
        caras(c, (t1 - .35, "sorpresa"))
        caras(l, (t2 - .35, "sorpresa"))
        caras(g[0], (t1 + .1, "sorpresa"), (t3, "grito"))
        e = m.e
        e.cifra(t3, 99, "1275", "MADRID SIN CRISTIANO", "morado")
        e.planos([tirando(0, c, 1, 3.6), tirando(w("messi") - .12, l, -1, 3.6), enfila(t3 - .6, m, 1, mx=2.9), tirando(t3 + .5, g[0], 1, 3.6)], latigos=[w("messi") - .12, t3 - .6], temblores=[(t1, 7, .04), (t2, 7, .04)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1 = w("ochocientos")
        m = base(sc, "cierre", dur, [(0, .3), (t1 - .1, .5), (t1 + .4, 1.5), (t1 + .9, 2.4), (dur + .4, 2.6)], [(0, sum(MAD[1:]))], pasos((0, -1), (t1, sum(BAR[1:]))))
        g, b = [mad(m, i, cara="grito") for i in range(1, 5)], [bar(m, i, cara="enfadado") for i in range(1, 5)]
        for i, p in enumerate(b):
            caras(p, (t1 + .06 * i, "sorpresa"))
        for p in g:
            caras(p, (t1 + .7, "feliz"))
        for i, t in ((0, t1 + .35), (1, t1 + .7), (2, t1 + 1.0)):
            salpica((-.5, .4, -.1), t, (236, 60, 150), 26, 1.0, 6 + i)
        confeti_desde((3.4, 2.0, 0), 2.0, 3.4, 130, fr(t1 + .3), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, 99, "808", "BARÇA SIN MESSI", "rojo")
        e.fx("golpe", t0=t1 + .2, dur=.35)
        e.planos([tirando(0, b[0], -1, 3.6), detras(t1 - .1, m, 1, 5.2, 2.4, .4, .4, q=.8), enfila(t1 + 1.0, m, -1, mx=2.6, q=.95)], latigos=[0, t1 - .1], temblores=[(t1 + .3, 24, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
