"""253 «¿La zurda de Messi o todos los goles de Pelé?»: cohetes; cada gol, un poco más arriba. Messi solo cuenta con la bota de oro.
Guion: guiones/253_zurda_de_messi.yaml. Zurda de Messi 788 (de 937); Benzema 524, Lewandowski 711, Pelé 762."""
from . import duelo as du
from .duelo import bpy, valor

Z, BEN, LEW, PEL = 788, 524, 711, 762

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D, F = "253", .024, (CEL, VER)

    def base(sc, n, dur, ls, ca=None, cb=None, etq=("ZURDA DE MESSI", "PELÉ"), fondos=F, D=D, **k):
        k.setdefault("marcas", tuple(range(100, 1000, 100)))
        m = cohetes(sc, n, dur, ls, D, etq, fondos, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def messi(m, i=0, **k):
        p = de_pie(m, "messi", i, 3, **k)
        bota_oro(p)
        return p

    def con(m, i=0, x=0.0):
        return lambda t: Vector((x, 0, m.zs[i](t)))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("messi") - .1, w("zurda") - .12, w("todos") - .1
        a, b = [(0, 20), (.5, 60), (dur, 560)], [(0, 24), (.5, 60), (t3, 330), (dur, 600)]
        m = base(sc, "gancho", dur, [(a, CEL), (b, VER)], sep=2.7)
        l, p = messi(m, 0, cara="picaro"), de_pie(m, "pele", 1, 1, cara="feliz")
        caras(l, (t2, "grito"))
        caras(p, (t3, "grito"))
        patea(l, t2)
        e = m.e
        e.titulo("¿LA ZURDA DE MESSI", "O TODO PELÉ?")
        nombre(e, t1 + .06, t2 - .05, "MESSI", l, CEL)
        nombre(e, w("pelé") - .1, 99, "PELÉ", p, VER)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, .45, 1.74), toma(.5, (.4, 10.4, 1.6), (.2, 9.8, 2.0), (0, 0, 3.0), sigue=con(m), lente=25), busto(t1, l, .7, 4.2), pie(t2, l), busto(t3, p, -.6, 4.4), esquina(w("goles", 2), p, -1, 2.9, 3.9, 1.5, 1.9, .7)],
                 latigos=[.5, t1, t2, t3], temblores=[(0, 200, .02)])
        return e

    def s_benzema(sc, dur):
        w = Reloj(N, "benzema")
        t1, t2 = w("pasa") - .1, w("quinientos")
        cl = [(0, 300), (t1, 440), (t2, BEN), (t2 + .5, 545), (dur, 575)]
        m = base(sc, "benzema", dur, [(cl, CEL), ([(0, BEN)], MOR)], cl, [(0, BEN)], ("ZURDA DE MESSI", "BENZEMA"), (CEL, MOR), sep=2.7)
        l, b = messi(m, 0, cara="enfadado"), de_pie(m, "benzema", 1, 5, cara="picaro")
        caras(l, (t2 - .1, "grito"))
        caras(b, (t2, "sorpresa"), (t2 + .9, "triste"))
        patea(l, w("zurda") - .1)
        e = m.e
        nombre(e, w("benzema") - .05, t2 - .05, "BENZEMA", b, MOR)
        e.cifra(t2, 99, "524", "TODO BENZEMA", "morado")
        e.planos([pie(0, l, 1, 2.5), subiendo(w("messi") - .05, l, 1), busto(w("a") - .05, b, -.6, 4.4), toma(t2 - .1, (.5, 9.4, 3.4), (.3, 8.8, 3.6), (0, 0, 3.1), sigue=con(m, 1), lente=25), cara(t2 + .75, b, -.45, 1.5)],
                 latigos=[0, w("a") - .05], temblores=[(0, 200, .02)])
        return e

    def s_lewa(sc, dur):
        w = Reloj(N, "lewa")
        t1, t2 = w("setecientos"), w("con")
        cl = [(0, 575), (t1, 690), (t1 + .5, LEW), (t2, 722), (dur, 735)]
        m = base(sc, "lewa", dur, [(cl, CEL), ([(0, LEW)], ROJ)], cl, [(0, LEW)], ("ZURDA DE MESSI", "LEWANDOWSKI"), (CEL, ROJ), sep=2.7)
        l, b = messi(m, 0, cara="grito"), de_pie(m, "lewa", 1, 6, cara="picaro")
        caras(b, (t1 + .3, "sorpresa"))
        caras(l, (t2, "picaro"))
        patea(l, t2 + .05)
        e = m.e
        nombre(e, .1, t1 - .05, "LEWANDOWSKI", b, ROJ)
        e.cifra(t1, t2 - .05, "711", "TODO LEWANDOWSKI", "rojo")
        e.planos([busto(0, b, -.6, 4.6), toma(t1 - .1, (-.4, 9.2, 2.4), (-.2, 8.6, 3.0), (0, 0, 3.1), sigue=con(m, 1), lente=25), pie(t2 - .08, l)], latigos=[0, t2 - .08], temblores=[(0, 200, .02)])
        return e

    def s_pele(sc, dur):
        """Pelé con las dos y de cabeza: toca un balón con cada cosa cuando la voz la dice."""
        w = Reloj(N, "pele")
        t1, t2, t3 = w("setecientos"), w("dos", 2), w("cabeza")
        cl = [(0, 735), (dur, 745)]
        m = base(sc, "pele", dur, [(cl, CEL), ([(0, PEL)], VER)], cl, [(0, -1), (t1 - .01, -1), (t1, PEL)], sep=2.7)
        l, p = messi(m, 0, cara="enfadado"), de_pie(m, "pele", 1, 1, cara="picaro")
        caras(p, (t1, "feliz"), (t3, "grito"))
        caras(l, (t3, "sorpresa"))
        o = pelota("toques", .16)
        z = p.pos(0)
        pts = [(t2 - .5, (-.2, .9, .9)), (t2 - .05, (.17, .62, .5)), (t2 + .22, (0, .7, 1.1)), (t2 + .45, (-.17, .62, .5)), (t3 - .35, (0, .5, 2.7)), (t3 + .02, (0, .14, 2.06)), (dur + .2, (0, .5, 2.9))]
        key(o, 1, location=(0, 0, -70))
        key(o, fr(pts[0][0]) - 1, location=(0, 0, -70))
        for (ta, a), (tb, b) in zip(pts, pts[1:]):
            for f in range(fr(ta), fr(tb) + 1):
                u = (f - fr(ta)) / max(1, fr(tb) - fr(ta))
                key(o, f, location=z + Vector(a).lerp(Vector(b), u) + Vector((0, 0, .25 * math.sin(u * PI))), rotation_euler=(f * .2, 0, f * .1))
        for t, q in ((t2 - .05, 0), (t2 + .45, 1)):
            h = [0, 0]
            h[q] = -.9
            p.pose(fr(t) - 5, hips=(0, 0), knees=(.05, .05), shoulders=((0, .4), (0, -.4)), elbows=(-.3, -.3))
            p.pose(fr(t), hips=tuple(h), knees=(.3, .3), shoulders=((.2, .6), (.2, -.6)), elbows=(-.3, -.3), lean=-.06)
            p.pose(fr(t) + 6, hips=(0, 0), knees=(.05, .05), shoulders=((0, .4), (0, -.4)), elbows=(-.3, -.3))
        e = m.e
        nombre(e, .1, t1 - .1, "PELÉ", p, VER)
        e.cifra(t1, 99, "762", "TODO PELÉ", "verde")
        e.planos([busto(0, p, -.6, 4.4), toma(t1 - .1, (.4, 9.0, 3.4), (.2, 8.5, 3.4), (0, 0, 3.1), sigue=con(m, 1), lente=25), busto(w("con") - .05, p, -.5, 4.6, 1.35), cara(w("de") - .08, p, .45, 1.72)], latigos=[0, w("con") - .05], temblores=[(0, 200, .015)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("setecientos"), w("ochenta")
        cl = [(0, 745), (t1, 752), (t2, PEL), (t2 + .6, Z), (dur, Z)]
        m = base(sc, "cierre", dur, [(cl, CEL), ([(0, PEL)], VER)], cl, [(0, PEL)], D=.06, techo=46, sep=2.7, marcas=(700, 750, 800))
        l, p = messi(m, 0, cara="enfadado"), de_pie(m, "pele", 1, 1, cara="picaro")
        caras(l, (t1, "grito"), (t2 + .6, "feliz"))
        caras(p, (t2, "sorpresa"))
        manos_cabeza(p, fr(t2 + .35))
        confeti_desde((1.35, 1.6, 1.6 + Z * .06), 2.0, 3.2, 130, fr(t2 + .5), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, 99, "{}", "SOLO CON LA ZURDA", "celeste", cl)
        e.fx("golpe", t0=t2 + .6, dur=.35)
        e.planos([pie(0, l), dict(toma(t1 - .1, (.3, 10.0, 3.2), (.1, 9.6, 3.6), (0, 0, 3.4), sigue=con(m, 1), lente=25)), toma(t2 + .5, (2.6, 6.6, 3.0), (2.2, 6.2, 3.3), (0, 0, 2.9), sigue=con(m, 0, .6), lente=25)], latigos=[0, t1 - .1], temblores=[(0, 90, .02), (t2 + .6, 10, .06)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1 = w("ciento")
        m = base(sc, "raro", dur, [([(0, Z)], CEL), ([(0, PEL)], VER)], [(0, Z)], [(0, PEL)], D=.06, techo=46, sep=2.7, marcas=(700, 750, 800))
        l, p = messi(m, 0, cara="picaro"), de_pie(m, "pele", 1, 1, cara="sorpresa")
        caras(l, (t1, "feliz"))
        brazos_arriba(l, fr(t1), 2.3)
        for i in range(9):                                                      # los que le sobran, girando a su alrededor
            o = pelota(f"sobra{i}", .15)
            key(o, 1, location=(0, 0, -70))
            key(o, fr(t1 + .05 * i) - 1, location=(0, 0, -70))
            for f in range(fr(t1 + .05 * i), fr(dur) + 4, 2):
                t = (f - 1) / FPS
                g = 2 * PI * i / 9 + t * 1.5
                key(o, f, location=l.pos(t) + Vector((1.02 * math.cos(g), 1.02 * math.sin(g) * .8, 2.35 + .1 * math.sin(t * 4 + i))), rotation_euler=(t * 2, 0, t * 3))
        e = m.e
        e.cifra(t1, 99, "+149", "DERECHA Y CABEZA", "amarillo")
        e.planos([cara(0, l, .45, 1.74), busto(w("le") - .05, l, .6, 4.8, 1.75), toma(w("nueve") + .05, (-.5, 8.8, 3.6), (-.3, 8.4, 3.7), (0, 0, 3.5), sigue=con(m, 0), lente=25)], latigos=[0], temblores=[])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
