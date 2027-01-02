"""260 «¿Y si borro el Barça a Messi y el Madrid a Cristiano?»: bolas de nieve; la bola es sus goles y se deshace al borrar el club.
Guion: guiones/260_borro_barca_y_madrid.yaml. Messi 937 - 672 = 265; Cristiano 992 - 450 = 542; Benzema, 524 en toda su carrera."""
from . import duelo as du
from .duelo import bpy

MES, M0, CRI, C0, BEN = 937, 265, 992, 542, 524

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "260", (CEL, ROJ), ("MESSI SIN BARÇA", "CR7 SIN MADRID")

    def base(sc, n, dur, ls, cols, ca=None, cb=None, etq=ETQ, fondos=F, k=.0021, **kk):
        m = nieve(sc, n, dur, ls, etq, fondos, cols, k=k, **kk)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def ancha(t, m, d=9.6, z=2.8, mz=2.1, x=0.0, lente=26):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), sigue=m.centro, lente=lente)

    def rompe(m, i, t, n=34):
        """La bola revienta en trozos de nieve al perder los goles del club."""
        y, r = m.yt(t), m.rad[i](t - .1)
        for j, (dx, dz) in enumerate(((0, 1.0), (.7, .6), (-.7, .6))):
            salpica((m.xs[i] + dx * r, y + r * .8, r * (1 + dz * .5)), t + .03 * j, (250, 252, 255), n // 3, 1.1, 5 + j + i)
        humo((m.xs[i], y + r * .6, r), t, (250, 252, 255), 14, r * 1.1, 3 + i)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("barça"), w("madrid"), w("quién") - .1
        m = base(sc, "gancho", dur, [[(0, 700), (dur, 850)], [(0, 740), (dur, 900)]], (GRB, MOR), sep=4.6)
        l, c = m.monta("messi_bar", 0, 3, cara="picaro"), m.monta("cr_mad", 1, 4, cara="enfadado")
        caras(l, (t1 - .1, "sorpresa"))
        caras(c, (t2 - .1, "sorpresa"))
        aspa("xb", lambda t: l.pos(t) + Vector((0, .5, 1.0)), t1, t3, dur, .8)
        aspa("xm", lambda t: c.pos(t) + Vector((0, .5, 1.0)), t2, t3 + .2, dur, .8)
        e = m.e
        e.titulo("BORRO EL BARÇA", "Y EL MADRID")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, .45, 1.74), ancha(.5, m, 10.6, 3.0, 2.5), busto(max(.9, w("barça") - .25), l, .6, 4.3), busto(w("y", 2) - .05, c, -.6, 4.3), carrera(t3, c, -1, 1.2, .5)], latigos=[.5, max(.9, w("barça") - .25), w("y", 2) - .05, t3], temblores=[(0, 9, .05), (t1 + .02, 7, .05), (t2 + .02, 7, .05)])
        return e

    def borra(sc, n, dur, i, a, b, club, pais, sem, t0, tq, tc, tx, col, color, ca, cb, etq):
        """Una sola bola: la cifra de hoy, fuera el club, y lo que queda ya con la camiseta de su selección."""
        cl = [(0, a * .8), (t0, a), (tq + .2, a), (tq + .5, b), (99, b)]
        m = base(sc, n, dur, [cl], (col,), ca, cb, etq)
        tr = tq + .24
        p, q = m.monta(club, 0, sem, t1=tr, cara="picaro"), m.monta(pais, 0, sem, t0=tr, cara="sorpresa")
        caras(p, (t0, "grito"), (tq, "sorpresa"))
        rompe(m, 0, tr)
        e = m.e
        e.cifra(t0, tq - .05, str(a), tx, color)
        e.fx("golpe", t0=tr, dur=.35)
        return m, e, p, q, tr

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t0, tq, tc = w("novecientos"), w("fuera"), w("doscientos")
        m, e, p, q, tr = borra(sc, "messi", dur, 0, MES, M0, "messi_bar", "messi", 3, t0, tq, tc, "MESSI", GRB, "celeste", [(0, -1), (t0 - .01, -1), (t0, MES), (tq + .2, MES), (tq + .8, M0), (99, M0)], [(0, CRI)], ("MESSI", "CRISTIANO"))
        caras(q, (tc, "triste"))
        aspa("xb", lambda t: p.pos(min(t, tr)) + Vector((0, .5, 1.0)), tq - .02, tr + .1, dur, .8)
        e.cifra(tc, 99, "265", "SIN EL BARÇA", "celeste")
        e.planos([busto(0, p, .6, 4.2), rodando(t0 - .05, p, 1, -1.9, 4.8), ancha(tq - .15, m, 8.6, 2.6, 2.4), toma(tq + .85, (1.2, 4.6, 1.3), (1.0, 4.3, 1.3), (0, 0, .6), sigue=q.pos, lente=25), busto(tc + .55, q, -.6, 3.9, 1.5)], latigos=[0, tq - .15], temblores=[(tr, 12, .07)])
        return e

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t0, tq, tc = w("novecientos"), w("fuera"), w("quinientos")
        m, e, p, q, tr = borra(sc, "cris", dur, 1, CRI, C0, "cr_mad", "cr", 4, t0, tq, tc, "CRISTIANO", ROJ, "rojo", [(0, M0)], [(0, -1), (t0 - .01, -1), (t0, CRI), (tq + .2, CRI), (tq + .8, C0), (99, C0)], ETQ)
        caras(q, (tc - .1, "grito"), (tc + .8, "feliz"))
        aspa("xm", lambda t: p.pos(min(t, tr)) + Vector((0, .5, 1.0)), tq - .02, tr + .1, dur, .8)
        e.cifra(tc, 99, "542", "SIN EL MADRID", "amarillo")
        e.planos([busto(0, p, -.6, 4.2), rodando(t0 - .05, p, -1, -1.9, 4.8), ancha(tq - .15, m, 9.0, 2.7, 2.5), busto(tq + .85, q, .6, 3.9, 1.6), toma(tc + .45, (-1.5, 5.4, 1.2), (-1.2, 5.0, 1.2), (0, 0, .4), sigue=q.pos, lente=24)], latigos=[0, tq - .15], temblores=[(tr, 12, .07)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2, t3 = w("más") - .05, w("benzema") - .12, w("quinientos")
        m = base(sc, "raro", dur, [[(0, C0)], [(0, BEN)]], (ROJ, MOR), [(0, C0)], pasos((0, -1), (t3, BEN)), ("CR7 SIN MADRID", "TODO BENZEMA"), (ROJ, MOR), sep=3.6)
        c, b = m.monta("cr", 0, 4, cara="picaro"), m.monta("benzema", 1, 5, cara="enfadado")
        caras(c, (t1, "grito"), (t3 + .3, "feliz"))
        caras(b, (t3, "sorpresa"), (t3 + .8, "triste"))
        e = m.e
        nombre(e, t2 + .05, t3 - .05, "BENZEMA", b, MOR)
        e.cifra(t3, 99, "524", "TODA SU CARRERA", "morado")
        e.planos([busto(0, c, .6, 4.2), carrera(t1, c, 1, 1.2, .5), busto(t2, b, -.6, 4.2), ancha(t3 - .1, m, 8.8, 2.6, 2.3)], latigos=[0, t1, t2])
        return e

    def s_cierre(sc, dur):
        """La bola pequeña, pero con la copa."""
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("queda") - .05, w("nadie") - .1, w("mundial") - .1
        m = base(sc, "cierre", dur, [[(0, M0)], [(0, C0)]], (CEL, ROJ), [(0, M0)], [(0, C0)], sep=3.4, parada=t3 + .1)
        l, c = m.monta("messi", 0, 3, cara="triste"), m.monta("cr", 1, 4, cara="picaro")
        caras(l, (t1, "picaro"), (t3, "grito"), (t3 + .5, "feliz"))
        caras(c, (t3 + .1, "sorpresa"), (t3 + .9, "triste"))
        premios(l, "mundial", 1, t3, dur, s=2.0)
        bota(l, t3 + .35, dur, .25)
        y = m.yt(dur)
        confeti_desde((1.7, y + 1.6, 0), 2.0, 3.6, 130, fr(t3 + .1), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t3, 99, "EL MUNDIAL", "ESO NO SE BORRA", "amarillo")
        e.fx("golpe", t0=t3, dur=.35)
        e.planos([ancha(0, m, 9.0, 2.5, 2.2), busto(t1, l, .6, 4.2), busto(t2, c, -.6, 4.2), toma(t3 - .05, (.9, 5.8, 1.7), (.7, 5.3, 1.7), (0, 0, 1.15), sigue=l.pos, lente=25), toma(t3 + .95, (.3, 8.4, 2.6), (.1, 7.9, 2.5), (.2, 0, 2.55), sigue=m.centro, lente=26)], latigos=[t1, t2, t3 - .05], temblores=[(t3, 10, .05)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
