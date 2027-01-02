"""240 «Rojas: Ramos contra Zidane, Cristiano y Messi»: una balanza; cada tarjeta pesa lo mismo.
Guion: guiones/240_tarjetas_rojas.yaml. Ramos 30; Zidane 14, Cristiano 14 y Messi 4: 32."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo import _caja
    from .duelo_kit import *
    from .duelo_mundos import *
    from .manos import PALMA

    F, ETQ = (ROJ, AZU), ("RAMOS", "LOS TRES")

    def base(sc, n, dur, giro, ca=None, cb=None):
        m = balanza(sc, n, dur, giro, ETQ, F)
        if ca:
            m.e.marcador(ca, cb or [(0, 0)])
        return m

    def cara_de(t, p, lado=.8, d=4.0, z=1.45, lente=32):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.75), (lado * .7, d - .4, 1.7)), mira=((0, 0, z), (0, 0, z)), lente=lente)

    def plato(t, m, n, lado=.6, d=5.0, z=2.2, mz=1.1, lente=26):
        """El plato entero, siguiéndolo cuando sube o baja."""
        return dict(t=t, sigue=m.en(n), de=((lado, d, z), (lado * .7, d - .4, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def ancha(t, x=0.0, d=9.6, z=2.4, mz=2.15):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), lente=24)

    def tres(m, hasta=3, **k):
        return [m.sube(q, "b", dx, 11 + i, dy=dy, **k) for i, (q, dx, dy) in enumerate((("zidane", .84, -.12), ("cr", -.84, -.12), ("messi", 0, .42))[:hasta])]

    def s_gancho(sc, dur):
        """Ramos solo 1,81 · Zidane 3,47 · Cristiano 4,05 · Messi 4,57."""
        m = base(sc, "gancho", dur, [(0, .3), (1.6, .3), (2.6, -.16), (3.6, .1), (dur, 0)])
        r, (z, c, l) = m.sube("ramos", "a", 0, 4, cara="enfadado"), tres(m)
        m.carga("a", 30, 0, 0)
        m.carga("b", 20, 0, 0, semilla=2)
        caras(r, (1.7, "grito"))
        for p, x in ((z, "enfadado"), (c, "grito"), (l, "picaro")):
            p.expresion(1, x)
        e = m.e
        e.titulo("¿QUIÉN TIENE", "MÁS ROJAS?")
        nombre(e, 1.75, 2.7, "RAMOS", r, ROJ)
        nombre(e, 3.4, 3.98, "ZIDANE", z, AZU)
        nombre(e, 4.0, 4.5, "CRISTIANO", c, AZU)
        nombre(e, 4.54, 9, "MESSI", l, AZU)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([ancha(0), cara_de(1.7, r, -.7), ancha(2.7, 0, 9.0), cara_de(3.38, z, .8), cara_de(3.98, c, -.8), cara_de(4.52, l, .4)], latigos=[1.7, 3.38, 3.98, 4.52], temblores=[(0, 9, .05)])
        return e

    def s_ramos(sc, dur):
        """treinta 1,03 · la balanza se hunde 2,33."""
        m = base(sc, "ramos", dur, [(0, 0), (.4, 0), (1.4, .24), (2.2, .32), (2.45, .42), (dur, .4)], [(0, 0), (.35, 0), (1.6, 30)])
        r = m.sube("ramos", "a", 0, 4, cara="picaro")
        m.carga("a", 30, .3, 1.5)
        caras(r, (.9, "grito"), (2.2, "sorpresa"))
        e = m.e
        e.cifra(1.0, 2.2, "30", "TARJETAS ROJAS", "rojo")
        e.fx("golpe", t0=2.42, dur=.3)
        e.planos([plato(0, m, "a", -.7, 4.8), ancha(1.75, .3, 8.8)], latigos=[0], temblores=[(2.42, 10, .07)])
        return e

    def s_zidane(sc, dur):
        """catorce .85 · la última, en la final 2,21 de un Mundial."""
        m = base(sc, "zidane", dur, [(0, .4), (.4, .4), (1.4, .24), (dur, .22)], [(0, 30)], [(0, 0), (.5, 0), (1.15, 14)])
        r = m.sube("ramos", "a", 0, 4, cara="feliz")
        m.carga("a", 30, 0, 0)
        z = m.sube("zidane", "b", .84, 11, t0=.05, dy=-.12, cara="enfadado")
        m.carga("b", 14, .45, 1.1, semilla=2)
        caras(r, (1.2, "enfadado"))
        caras(z, (2.1, "triste"))
        cp = copa_mundo("copa_f", (0, 0, -60), 1.5)
        for f in range(fr(1.95), fr(dur) + 4, 2):
            t = (f - 1) / FPS
            s = min(1, (t - 1.95) / .25)
            key(cp, f, location=m.en("b")(t) + Vector((-.55, .2, 1.3 + .05 * math.sin(t * 4))), scale=(1.5 * max(.01, s),) * 3, rotation_euler=(0, 0, t * 1.5))
        e = m.e
        nombre(e, .1, .8, "ZIDANE", z, AZU)
        e.cifra(.83, 1.85, "14", "ZIDANE", "celeste")
        e.cifra(2.0, 9, "LA ÚLTIMA", "FINAL DEL MUNDIAL", "amarillo")
        e.planos([plato(0, m, "b", .5, 4.8), ancha(1.15, 0, 9.2), plato(1.95, m, "b", .5, 4.4, 1.9, 1.35)], latigos=[1.95], temblores=[(.39, 9, .05)])
        return e

    def s_cris(sc, dur):
        """otras catorce 1,31 · veintiocho 2,23 · ¡Casi! 3,51."""
        m = base(sc, "cris", dur, [(0, .22), (.6, .22), (1.8, .05), (dur, .035)], [(0, 30)], [(0, 14), (.8, 14), (1.6, 28)])
        r = m.sube("ramos", "a", 0, 4, cara="enfadado")
        m.carga("a", 30, 0, 0)
        z, c = m.sube("zidane", "b", .84, 11, dy=-.12, cara="enfadado"), m.sube("cr", "b", -.84, 12, t0=.1, dy=-.12, cara="grito")
        m.carga("b", 14, 0, 0, semilla=2)
        m.carga("b", 14, .8, 1.5, semilla=3, hay=14)
        caras(r, (1.8, "sorpresa"))
        caras(c, (2.2, "picaro"), (3.4, "enfadado"))
        e = m.e
        nombre(e, .15, 1.2, "CRISTIANO", c, AZU)
        e.cifra(1.28, 2.15, "+14", "CRISTIANO", "celeste")
        e.cifra(2.2, 3.4, "28", "ENTRE LOS DOS", "celeste")
        e.cifra(3.48, 9, "¡CASI!", "", "amarillo")
        e.planos([plato(0, m, "b", -.5, 4.8), ancha(1.75, 0, 9.0), cara_de(3.3, r, -.6)], latigos=[3.3], temblores=[(.44, 9, .05)])
        return e

    def s_raro(sc, dur):
        """A Messi 1,55 lo echaron el día que debutó 2,75 · duró menos de un minuto 4,05: el árbitro, a su lado, con la roja en alto."""
        m = base(sc, "raro", dur, [(0, .035), (1.4, .035), (2.0, .01), (dur, 0)])
        r = m.sube("ramos", "a", 0, 4, cara="picaro")
        m.carga("a", 30, 0, 0)
        l = m.sube("messi", "b", .45, 13, t0=1.2, dy=.1, cara="feliz")
        a = m.sube(lambda: jug("arbitro", (30, 30, 36), " ", "rapado", "negro", "media", rib=(250, 214, 30)), "b", -.62, 14, t0=3.2, dy=.0, alto=1.84, cara="enfadado")
        ta = _caja("roja_g", tuple(PALMA["R"] + Vector((0, 0, -.27))), (.38, .035, .54), mat("roja", srgb(232, 22, 40), .4, coat=.5, emit=.3), a.el["R"], bisel=.012)
        a.reposo(fr(3.7))
        for t, x in ((3.92, -3.0), (4.1, -2.75), (4.3, -2.85)):
            a.pose(fr(t), shoulders=((.05, .12), (x, .5)), elbows=(-.2, -.1), lean=.03)
        caras(l, (3.9, "sorpresa"), (4.6, "triste"))
        caras(a, (3.9, "grito"))
        manos_cabeza(l, fr(4.4))
        e = m.e
        nombre(e, 1.5, 2.65, "MESSI", l, AZU)
        e.cifra(2.72, 3.85, "DEBUT", "CON ARGENTINA", "celeste")
        e.cifra(4.02, 9, "< 1 MINUTO", "Y A LA CALLE", "rojo")
        e.fx("golpe", t0=3.95, dur=.35)
        e.planos([cara_de(0, r, -.6), plato(1.1, m, "b", .7, 4.6, 1.9, 1.3), plato(3.1, m, "b", -.3, 4.5, 1.8, 1.45)], latigos=[1.1], temblores=[(1.54, 9, .05), (3.95, 9, .06)])
        return e

    def s_cierre(sc, dur):
        """cuatro .71 · treinta 2,63 · treinta y dos 3,57: la balanza cae del otro lado y Ramos sale volando."""
        gi = [(0, .035), (.5, .035), (1.4, 0), (2.4, .02), (3.2, -.05), (3.5, -.1), (3.75, -.44), (dur, -.4)]
        m = base(sc, "cierre", dur, gi, [(0, 30)], [(0, 28), (.6, 28), (1.2, 32)])
        r = m.sube("ramos", "a", 0, 4, cara="enfadado")
        g = tres(m)
        m.carga("a", 30, 0, 0)
        m.carga("b", 28, 0, 0, semilla=2)
        m.carga("b", 4, .55, 1.1, semilla=5, hay=28)
        caras(r, (3.5, "sorpresa"))
        manos_cabeza(r, fr(3.75))
        for p in g:
            caras(p, (0, "enfadado"), (1.0, "grito"), (3.7, "feliz"))
            brazos_arriba(p, fr(3.8), 2.2)
        confeti_desde((-2.3, 1.8, 0), 2.0, 3.4, 130, fr(3.75), fr(dur) + 20, 21)
        e = m.e
        e.cifra(.7, 2.4, "+4", "MESSI", "celeste")
        e.cifra(2.6, 3.45, "30", "RAMOS", "rojo")
        e.cifra(3.55, 9, "¡32!", "LOS TRES", "amarillo")
        e.fx("golpe", t0=3.7, dur=.35)
        e.planos([plato(0, m, "b", .4, 5.0, 2.1, 1.25), ancha(1.6, 0, 9.0), cara_de(2.5, r, -.6), ancha(3.4, 0, 9.4)], latigos=[0, 2.5, 3.4], temblores=[(3.7, 12, .08)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
