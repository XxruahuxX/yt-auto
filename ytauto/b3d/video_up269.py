"""269 «¿Más Champions España o Italia y Alemania juntas?»: una balanza y un kilo por cada Champions.
Guion: guiones/269_champions_espana_italia_alemania.yaml. Milan 7, Inter 3, Juventus 2; Bayern 6, Dortmund 1, Hamburgo 1 = 20. Barça 5 y Madrid 15 = 20."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "269", (ROJ, AZU), ("ESPAÑA", "ITALIA+ALEMANIA")
    SIT = ((.84, -.12), (-.84, -.12), (0, .42))

    def base(sc, n, dur, giro, ca=None, cb=None):
        m = balanza(sc, n, dur, giro, ETQ, F, "estadio", (40, 90, 200))
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def ancha(t, x=0.0, d=9.6, z=2.4, mz=2.15):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), lente=24)

    def en(m, pl, i, quien, **k):
        return m.sube(quien, pl, SIT[i][0], (4 if pl == "a" else 11) + i, dy=SIT[i][1], **k)

    def copa(p, n, t0, dur, por=4, t1=99.0):
        premios(p, "champions", n, t0, dur, por=por, cada=.05, t1=t1)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("españa") - .1, w("italia") - .1, w("alemania") - .1
        m = base(sc, "gancho", dur, [(0, .22), (t1, -.1), (t1 + .5, .2), (t2, .05), (dur, -.2)])
        r, b = m.sube("raul_mad", "a", -.5, 4, cara="enfadado"), m.sube("xavi", "a", .5, 5, cara="picaro")
        g = [en(m, "b", 0, "milan", cara="picaro"), en(m, "b", 1, "bayern", cara="enfadado"), en(m, "b", 2, "inter", cara="picaro")]
        caras(r, (t1, "grito"))
        caras(g[2], (t2, "grito"))
        caras(g[1], (t3, "grito"))
        copa(r, 1, -1, dur)
        copa(g[2], 1, -1, dur)
        e = m.e
        e.titulo("¿ESPAÑA SOLA", "O ITALIA Y ALEMANIA?")
        nombre(e, t1 + .05, w("o") - .03, "ESPAÑA", b, ROJ)
        nombre(e, t2 + .05, t3 - .03, "ITALIA", g[0], AZU)
        nombre(e, t3 + .05, 99, "ALEMANIA", g[1], NEG)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, r, -.45, 1.74), ancha(.5), busto(t1, b, .7, 4.4), busto(t2, g[0], .7, 4.3), busto(t3, g[1], -.7, 4.3), ancha(w("juntas") - .05, 0, 9.0)], latigos=[.5, t1, t2, t3], temblores=[(0, 9, .05)])
        return e

    def caen(sc, n, dur, ids, ns, ts, us, v0, giro, tt, tot, sub, col, viejo=None):
        """Van cayendo en el plato b, cada uno con sus copas."""
        cl, v = [(0, v0)], v0
        for t, k in zip(ts, ns):
            cl += [(t - .01, v), (t + .05 * k, v + k)]
            v += k
        m = base(sc, n, dur, giro, [(0, -1)], cl + [(99, v)])
        r, b = m.sube("raul_mad", "a", -.5, 4, cara="picaro"), m.sube("xavi", "a", .5, 5, cara="picaro")
        if viejo:
            m.sube(viejo, "b", 0, 10, dy=-.72, cara="feliz")
        ps = [en(m, "b", i, q, t0=max(.04, u), cara="grito") for i, (q, u) in enumerate(zip(ids, us))]
        for p, k, t in zip(ps, ns, ts):
            copa(p, k, t - .1, dur)
            caras(p, (t + .3, "feliz"))
        caras(r, (ts[-1], "sorpresa"))
        caras(b, (ts[-1] + .1, "sorpresa"))
        e = m.e
        e.cifra(tt, 99, str(tot), sub, col)
        e.fx("golpe", t0=tt, dur=.3)
        return m, e, ps, r, b

    def s_italia(sc, dur):
        w = Reloj(N, "italia")
        ts, us = [w("siete"), w("tres"), w("dos")], [.04, w("inter") - .3, w("juventus") - .3]
        tt = w("doce")
        m, e, ps, r, b = caen(sc, "italia", dur, ("milan", "inter", "juve"), (7, 3, 2), ts, us, 0, [(0, .3), (.38, .3), (.5, .1), (us[1] + .36, .08), (us[1] + .6, -.08), (us[2] + .36, -.1), (us[2] + .6, -.2), (tt, -.24), (dur, -.26)], tt, 12, "ITALIA", "celeste")
        for t, t9, x, q in zip(ts, us[1:] + [tt - .05], ("7", "3", "2"), ("MILAN", "INTER", "JUVENTUS")):
            e.cifra(t, t9 - .03, x, q, "blanco")
        e.planos([busto(0, ps[0], .7, 5.0, 2.0), busto(us[1] + .05, ps[1], -.7, 5.0, 2.0), busto(us[2] + .05, ps[2], .4, 5.0, 2.0), ancha(tt - .1, 0, 9.4)], latigos=[0, us[1] + .05, us[2] + .05, tt - .1], temblores=[(u + .34, 8, .05) for u in us])
        return e

    def s_alemania(sc, dur):
        w = Reloj(N, "alemania")
        t1, t2, t3, tt = w("seis"), w("dortmund"), w("hamburgo"), w("veinte")
        us = [.04, t2 - .3, t3 - .3]
        m, e, ps, r, b = caen(sc, "alemania", dur, ("bayern", "dortmund", "hamburgo"), (6, 1, 1), [t1, t2 + .15, t3 + .15], us, 12, [(0, -.2), (.38, -.2), (.55, -.3), (tt, -.36), (tt + .4, -.43), (dur, -.43)], tt, 20, "ENTRE LOS DOS PAÍSES", "amarillo", viejo="milan")
        e.cifra(t1, us[1] - .03, "6", "BAYERN", "blanco")
        nombre(e, t2 + .1, t3 - .2, "DORTMUND", ps[1], (200, 150, 0))
        nombre(e, t3 + .1, w("una") - .05, "HAMBURGO", ps[2], AZU)
        e.planos([busto(0, ps[0], .7, 5.0, 2.0), busto(us[1] + .05, ps[1], -.7, 4.8, 1.8), busto(us[2] + .05, ps[2], .4, 4.8, 1.8), toma(w("una") - .05, (-4.4, 5.0, 3.2), (-4.1, 4.7, 3.2), (-1.5, 0, 1.9), lente=23), ancha(tt - .1, 0, 9.6), busto(w("entre") - .05, r, .6, 4.6, 1.5)], latigos=[0, us[1] + .05, us[2] + .05, tt - .1], temblores=[(u + .34, 8, .05) for u in us])
        return e

    def grupo(m, cara="picaro"):
        return [en(m, "b", i, q, cara=cara) for i, q in enumerate(("milan", "bayern", "inter"))]

    def s_barca(sc, dur):
        """El Barça cae en el plato vacío y la balanza apenas se entera."""
        w = Reloj(N, "barca")
        t0, t1, t2 = w("barça") - .3, w("cinco"), w("ni") - .1
        m = base(sc, "barca", dur, [(0, -.43), (t0 + .34, -.43), (t0 + .42, -.37), (t0 + .6, -.41), (t1, -.41), (t1 + .3, -.37), (t1 + .6, -.4), (dur, -.4)], pasos((0, 0), (t1, 5)), [(0, 20)])
        x, g = m.sube("xavi", "a", 0, 5, t0=t0, cara="grito"), grupo(m)
        copa(x, 5, t1 - .1, dur, 5)
        caras(x, (t1, "feliz"), (t2 + .1, "sorpresa"), (t2 + .7, "triste"))
        for p in g:
            caras(p, (t2, "feliz"))
        e = m.e
        e.cifra(t1, t2 - .03, "5", "BARÇA", "rojo")
        e.planos([ancha(0, 0, 9.6), busto(t0 + .1, x, .6, 5.0, 2.0), toma(t2, (3.9, 4.9, 3.9), (3.6, 4.6, 3.8), (.5, 0, 2.75), lente=22)], latigos=[t0 + .1, t2], temblores=[(t0 + .34, 8, .05)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2 = max(.04, w("madrid") - .3), w("quince"), w("veinte") - .05
        cl = [(0, 5), (t1 - .01, 5), (t1 + .75, 20), (99, 20)]
        m = base(sc, "cierre", dur, [(0, -.4), (t0 + .34, -.4), (t0 + .45, -.3), (t1, -.3), (t1 + .8, .03), (t2 + .4, -.015), (t2 + .8, 0), (dur, 0)], cl, [(0, 20)])
        x, r = m.sube("xavi", "a", .55, 5, cara="triste"), m.sube("raul_mad", "a", -.5, 4, t0=t0, cara="grito")
        g = grupo(m)
        copa(r, 15, t1 - .05, dur, 5)
        caras(r, (t1 + .5, "feliz"))
        caras(x, (t1 + .2, "sorpresa"), (t2, "grito"))
        for p in g:
            caras(p, (t1 + .2, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .03, "15", "REAL MADRID", "morado")
        e.cifra(t2, 99, "20 A 20", "¡EMPATE!", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([busto(0, r, -.6, 5.6, 2.1), cara(w("solo") - .05, x, .45, 1.68), busto(w("pone") - .05, r, -.6, 5.6, 2.1), toma(t1 + .05, (4.2, 6.2, 3.0), (3.9, 5.9, 3.0), (.6, 0, 2.7), lente=23), ancha(t2 - .08, 0, 9.4)], latigos=[0, t2 - .08], temblores=[(t0 + .34, 9, .05), (t2, 9, .05)])
        return e

    def s_raro(sc, dur):
        """Una Champions grande baja entre los dos platos y todos la miran."""
        w = Reloj(N, "raro")
        t1, t2 = w("próxima") - .1, w("quién") - .1
        m = base(sc, "raro", dur, [(0, 0), (t2, .05), (t2 + .6, -.05), (dur, .04)], [(0, 20)], [(0, 20)])
        x, r, g = m.sube("xavi", "a", .5, 5, cara="picaro"), m.sube("raul_mad", "a", -.5, 4, cara="picaro"), grupo(m)
        c = trofeo("champions", "gorda")
        for f in range(1, fr(dur) + 6, 2):
            t = (f - 1) / FPS
            u = max(0, min(1, (t - t1) / .5))
            key(c, f, location=(0, .5, 9 - (9 - 2.5) * (1 - (1 - u) ** 3) + .05 * math.sin(t * 4)), rotation_euler=(0, 0, t * 2.2), scale=(1.7,) * 3)
        for p in (x, r, *g):
            caras(p, (t1 + .1, "sorpresa"), (t2, "grito"))
        e = m.e
        e.cifra(.1, t1 - .05, "20 A 20", "", "blanco")
        e.cifra(t2 + .1, 99, "¿QUIÉN LA GANA?", "", "amarillo")
        e.planos([busto(0, r, .6, 4.6, 1.6), ancha(t1, 0, 9.0, 2.6, 2.5), busto(w("desempata") - .05, g[1], -.6, 4.4, 1.6), toma(t2, (.5, 6.4, 2.4), (.3, 5.9, 2.4), (0, 0, 2.45), lente=25)], latigos=[0, t1, t2])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
