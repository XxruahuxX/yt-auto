"""255 «¿Y si borro la pierna buena de Messi y de Cristiano?»: dos tubos llenos de balones que se vacían al tachar la bota de oro.
Guion: guiones/255_borro_pierna_buena.yaml. Messi 937 - 788 = 149; Cristiano 992 - 638 = 354; Maradona, 345."""
from . import duelo as du
from .duelo import bpy, valor

MES, CRI, M0, C0, MAR = 937, 992, 149, 354, 345

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D, F, ETQ = "255", .0112, (CEL, ROJ), ("MESSI", "CRISTIANO")

    def base(sc, n, dur, ls, ca=None, cb=None, etq=ETQ, fondos=F, D=D, **k):
        k.setdefault("marcas", 100)
        k.setdefault("alto", 15.5)
        k.setdefault("sep", 2.3)
        m = tubos(sc, n, dur, ls, D, etq, fondos, (40, 92, 110), **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def arriba(t, m, i, d=8.6, dz=.6, lado=.6, mz=-.6, lente=25, x=0.0):
        """El borde de los balones, siguiendo el nivel del tubo i."""
        c = lambda t: Vector((x, 0, m.nivel[i](t)))
        return dict(t=t, sigue=c, de=((lado, d, dz + .5), (lado * .7, d - .6, dz + .4)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def tacha(p, lado, t, dur, t1=99.0):
        """La bota de oro se esfuma con una X y él se queda a la pata coja."""
        bota_oro(p, lado)
        o = bpy.data.objects[f"{p.n}_bota{lado}"]
        s = tuple(o.scale)
        key(o, max(1, fr(t) - 1), scale=s)
        key(o, fr(t) + 4, scale=tuple(v * 1.35 for v in s))
        key(o, fr(t) + 8, scale=(.001,) * 3)
        x = .15 * (-1 if lado == ZUR else 1)
        patea(p, t - .32, lado)
        sitio = lambda u: p.pos(u) + Vector((.5 * x, 1.0, .52))
        aspa(f"x{p.n}", sitio, t, min(t1, t + .5), dur, .42)
        humo(sitio(t) + Vector((0, -.1, 0)), t + .2, (255, 236, 170), 6, .26, 5)
        pata_coja(p, t + .6, dur, lado)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("zurda"), w("derecha"), w("quién") - .08
        m = base(sc, "gancho", dur, [([(0, MES)], CEL), ([(0, CRI)], ROJ)])
        l, c = m.encima("messi", 0, 3, cara="picaro"), m.encima("cr", 1, 4, cara="enfadado")
        caras(l, (t1, "sorpresa"))
        caras(c, (t2 - .1, "sorpresa"))
        tacha(l, ZUR, t1 + .05, dur)
        tacha(c, DER, t2 + .05, dur)
        e = m.e
        e.titulo("BORRO SU", "PIERNA BUENA")
        nombre(e, .1, .48, "MESSI", l, CEL)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, .45, 1.74), arriba(.5, m, 0, 7.6, 1.6, mz=.6), pie(t1 - .2, l, 1, 3.1), pie(w("cristiano") + .02, c, -1, 3.1), arriba(t3, m, 1, 7.6, 1.8, -.5, mz=.7)], latigos=[.5, t1 - .2, w("cristiano") + .02], temblores=[(0, 9, .05), (t1 + .05, 7, .05), (t2 + .05, 7, .05)])
        return e

    def caida(sc, n, dur, quien, sem, lado, a, b, col, color, tx, t0, tq, tc):
        """Un solo tubo: la cifra de hoy, la X y el nivel que se desploma con él encima. t0: dice la cifra; tq: la pierna; tc: lo que queda."""
        cl = [(0, a), (tc - .35, a), (tc + .75, b), (99, b)]
        i = 0 if lado == ZUR else 1
        m = base(sc, n, dur, [(cl, col)], *(([(0, -1), (t0 - .01, -1), (t0, a)] + cl[1:], [(0, CRI)]) if i == 0 else ([(0, M0)], [(0, -1), (t0 - .01, -1), (t0, a)] + cl[1:])))
        p = m.encima(quien, 0, sem, cara="picaro")
        caras(p, (tq, "sorpresa"), (tc - .3, "grito"), (tc + .8, "triste"))
        tacha(p, lado, tq + .05, dur)
        e = m.e
        nombre(e, .06, t0 - .05, tx, p, col)
        e.cifra(t0, tq - .05, str(a), tx, color)
        e.cifra(tc, 99, "{}", "LE QUEDAN", color, cl)
        e.fx("golpe", t0=tc + .7, dur=.35)
        s = 1 if i == 0 else -1
        e.planos([busto(0, p, .6 * s, 4.2), arriba(t0 - .05, m, 0, 8.2, .9, .5 * s), pie(tq - .2, p, s, 3.1), dict(t=tc - .35, sigue=lambda t: Vector((0, 0, m.nivel[0](t))), de=((1.5 * s, 5.4, 3.4), (1.2 * s, 5.0, 3.2)), mira=((0, 0, .5), (0, 0, .6)), lente=22),
                  busto(tc + .85, p, -.5 * s, 4.4, 1.6)], latigos=[0, t0 - .05, tq - .2, tc - .35], temblores=[(tq + .05, 7, .05), (tc - .3, 30, .04), (tc + .72, 9, .07)])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        return caida(sc, "messi", dur, "messi", 3, ZUR, MES, M0, CEL, "celeste", "MESSI", w("novecientos"), w("zurda"), w("ciento"))

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        return caida(sc, "cris", dur, "cr", 4, DER, CRI, C0, ROJ, "rojo", "CRISTIANO", w("novecientos"), w("derecha"), w("trescientos"))

    def s_como(sc, dur):
        """Un toque con la zurda y otro de cabeza, cada uno cuando se dice."""
        w = Reloj(N, "como")
        t1, t2, tz, tc = w("ciento"), w("ciento", 2), w("zurda"), w("cabeza")
        m = base(sc, "como", dur, [([(0, M0)], CEL), ([(0, C0)], ROJ)], [(0, M0)], [(0, C0)], D=.02)
        l, c = m.encima("messi", 0, 3, cara="triste"), m.encima("cr", 1, 4, cara="picaro")
        caras(c, (tz, "grito"), (t2 - .1, "picaro"), (tc, "grito"))
        caras(l, (tz, "sorpresa"))
        o, z = pelota("toques", .17), c.pos(0)
        pts = [(tz - .45, (-.1, .55, 1.5)), (tz, (-.17, .5, .5)), (tz + .35, (-.1, .5, 1.5)), (t2, (-.1, .5, 1.2)), (tc - .3, (0, .42, 2.6)), (tc, (0, .1, 2.1)), (dur + .2, (0, .4, 3.0))]
        key(o, 1, location=(0, 0, -70))
        key(o, fr(pts[0][0]) - 1, location=(0, 0, -70))
        for (ta, a), (tb, b) in zip(pts, pts[1:]):
            for f in range(fr(ta), fr(tb) + 1):
                u = (f - fr(ta)) / max(1, fr(tb) - fr(ta))
                key(o, f, location=z + Vector(a).lerp(Vector(b), u), rotation_euler=(f * .2, 0, f * .1))
        c.pose(fr(tz) - 5, hips=(0, 0), knees=(.05, .05), shoulders=((0, .4), (0, -.4)), elbows=(-.3, -.3))
        c.pose(fr(tz), hips=(0, -.95), knees=(.1, .3), shoulders=((.2, .6), (.2, -.6)), elbows=(-.3, -.3), lean=-.06)
        c.pose(fr(tz) + 7, hips=(0, 0), knees=(.05, .05), shoulders=((0, .4), (0, -.4)), elbows=(-.3, -.3))
        e = m.e
        e.cifra(t1, t2 - .08, "189", "CON LA ZURDA", "rojo")
        e.cifra(t2, 99, "162", "DE CABEZA", "amarillo")
        e.planos([cara(0, l, .45, 1.74), busto(t1 - .05, c, -.6, 4.6, 1.4), arriba(w("la") + .02, m, 1, 8.0, .9, -.5), cara(t2 + .1, c, -.4, 1.5, 3.5)], latigos=[t1 - .05], temblores=[(tc, 6, .03)])
        return e

    def s_cierre(sc, dur):
        """A la misma altura casi: Maradona entero contra Cristiano sin la buena."""
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("trescientos"), w("cristiano") - .1, w("sin")
        a, b = [(0, 250), (t1, 320), (t1 + .6, MAR), (99, MAR)], [(0, 330), (t2, 338), (t2 + .9, C0), (99, C0)]
        m = base(sc, "cierre", dur, [(a, NAR), (b, ROJ)], [(0, -1), (t1 - .01, -1), (t1, 320), (t1 + .6, MAR)], [(0, C0)], ("MARADONA", "CR7 SIN LA BUENA"), (NAR, ROJ), D=.03, marcas=50)
        d, c = m.encima("maradona", 0, 1, cara="picaro"), m.encima("cr", 1, 4, cara="enfadado")
        pata_coja(c, .1, dur, DER)
        o = bpy.data.objects[f"{c.n}_bota{DER}"]
        o.scale = (.001,) * 3
        caras(c, (t2, "grito"), (t3, "feliz"))
        caras(d, (t1, "feliz"), (t2 + .5, "sorpresa"), (t3 + .6, "triste"))
        e = m.e
        nombre(e, .06, t1 - .05, "MARADONA", d, NAR)
        e.cifra(t1, t2 - .05, "345", "CON LAS DOS", "naranja")
        e.cifra(t2, 99, "354", "SIN LA BUENA", "amarillo")
        e.fx("golpe", t0=t2 + .8, dur=.35)
        e.planos([busto(0, d, .6, 4.2), arriba(t1 - .1, m, 0, 8.0, .9), busto(t2, c, -.6, 4.4, 1.6), arriba(w("gana") + .05, m, 1, 7.6, 1.2, -.5, -.3), cara(w("la") + .05, c, -.45, 1.7)], latigos=[0, t1 - .1, t2], temblores=[(t2 + .8, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
