"""236 «Cristiano contra siete galácticos»: tira y afloja sobre barro, un kilo por gol con el Real Madrid.
Guion: guiones/236_cristiano_vs_galacticos.yaml. Pruebas: duelo_mundos.py. Los siete, 382; Cristiano, 450 en 438 partidos."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_kit import *
    from .duelo_mundos import *

    F, ETQ = (MOR, NAR), ("LOS SIETE", "CRISTIANO")
    SIETE = (("zidane_mad", "ZIDANE"), ("figo", "FIGO"), ("beckham_mad", "BECKHAM"), ("nazario_mad", "RONALDO"), ("kaka", "KAKÁ"), ("owen", "OWEN"), ("bale", "BALE"))

    def base(sc, n, dur, dx, cg=None, cc=None):
        m = cuerda(sc, n, dur, dx, ETQ, F, "barro")
        if cg:
            m.e.marcador(cg, cc or [(0, -1)])
        return m

    def equipo(m, hasta, desde=0, **k):
        return [m.tira(q, 1, i, 11 + i, **k) for i, (q, _) in enumerate(SIETE[:hasta]) if i >= desde]

    def fila(t, x=0.0, cam=(-1.0, 3.7, 2.1), z=.8):
        """Desde el foso, a lo largo de la cuerda: caben los siete."""
        return toma(t, (cam[0] + x, cam[1], cam[2]), (cam[0] + .5 + x, cam[1] - .2, cam[2] - .1), (2.6 + x, 0, z), lente=20)

    def frente(t, x=0.0, d=6.4):
        return toma(t, (x, d - .5, 1.9), (x, d - 1.0, 1.8), (x, 0, 1.0), lente=24)

    def cara_de(t, p, lado=1, d=3.3, z=1.5):
        return dict(t=t, sigue=p.pos, de=((-lado * .9, d, 1.65), (-lado * .7, d - .35, 1.6)), mira=((0, 0, z), (0, 0, z + .02)), lente=34)

    def s_gancho(sc, dur):
        """Cristiano solo 2,05 · siete galácticos 3,05."""
        m = base(sc, "gancho", dur, [(0, 0), (1.9, .12), (3.0, -.1), (dur, .3)])
        c = m.tira("cr_mad", -1, 0, 4, cara="grito")
        g = equipo(m, 7, cara="enfadado")
        for p in g[1::2]:
            caras(p, (0, "grito"))
        caras(c, (0, "grito"), (2.0, "enfadado"), (3.2, "sorpresa"))
        e = m.e
        e.titulo("¿MÁS GOLES", "CON EL MADRID?")
        nombre(e, 2.0, 2.95, "CRISTIANO", c, NAR)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.68), enfila(.6, m, 1), detras(1.25, m, -1), cara_de(1.95, c, -1, 3.5, 1.72), fila(2.98), detras(3.95, m, -1, 4.7, 1.5, lente=22)],
                 latigos=[.6, 1.25, 1.95, 2.98], temblores=[(0, 9, .04), (1.25, 20, .03)])
        return e

    def s_tres(sc, dur):
        """Zidane 49 .15 · Figo 58 1,57 · Beckham 20 2,89. Caen del cielo y la cuerda se va un poco cada vez."""
        cg = [(0, 0), (.45, 0), (.85, 49), (1.8, 49), (2.2, 107), (3.2, 107), (3.55, 127)]
        m = base(sc, "tres", dur, [(0, -.1), (.45, -.1), (.9, .1), (1.9, .12), (2.3, .3), (3.2, .3), (3.6, .38)], cg)
        c = m.tira("cr_mad", -1, 0, 4, cara="picaro")
        caras(c, (1.95, "enfadado"))
        ps = [m.tira(q, 1, i, 11 + i, t0=t, cara="grito") for i, ((q, _), t) in enumerate(zip(SIETE, (.05, 1.5, 2.85)))]
        e = m.e
        for p, t, t1, (_, tx), v, i in zip(ps, (.05, 1.5, 2.85), (1.45, 2.8, 9), SIETE, ("49", "58", "20"), range(3)):
            humo((1.75 + i * 1.16 + m.x(t + .34), .3, .1), t + .32, (214, 190, 160), 10, .6, 3 + i)
            e.cifra(t + .42, t1, "+" + v, tx, "blanco")
        e.planos([cara_de(0, ps[0], 1, 3.8), frente(.95, .5, 5.6), cara_de(1.52, ps[1], 1, 3.8), cara_de(2.86, ps[2], 1, 3.8)], latigos=[1.52, 2.86], temblores=[(.39, 9, .05), (1.84, 9, .05), (3.19, 9, .05)])
        return e

    def s_seis(sc, dur):
        """Ronaldo 104 .15 · Kaká 29 1,49 · Owen 16 2,79."""
        cg = [(0, 127), (.45, 127), (.95, 231), (1.75, 231), (2.15, 260), (3.05, 260), (3.4, 276)]
        m = base(sc, "seis", dur, [(0, .38), (.45, .38), (.95, .55), (1.75, .55), (2.2, .6), (3.1, .6), (3.5, .64)], cg)
        c = m.tira("cr_mad", -1, 0, 4, cara="enfadado")
        caras(c, (.9, "grito"))
        equipo(m, 3, cara="feliz")
        ts = (.05, 1.42, 2.75)
        ps = [m.tira(q, 1, 3 + i, 14 + i, t0=t, cara="grito") for i, ((q, _), t) in enumerate(zip(SIETE[3:], ts))]
        e = m.e
        for p, t, t1, (_, tx), v, i in zip(ps, ts, (1.37, 2.7, 9), SIETE[3:], ("104", "29", "16"), range(3)):
            humo((1.75 + (3 + i) * 1.16 + m.x(t + .34), .3, .1), t + .32, (214, 190, 160), 10, .6, 3 + i)
            e.cifra(t + .42, t1, "+" + v, tx, "blanco")
        e.planos([cara_de(0, ps[0], 1, 3.8), cara_de(.85, c, -1, 3.5), cara_de(1.44, ps[1], 1, 3.8), cara_de(2.77, ps[2], 1, 3.8), fila(3.35, .5)], latigos=[1.44, 2.77], temblores=[(.39, 9, .06), (1.76, 9, .05), (3.09, 9, .05)])
        return e

    def s_bale(sc, dur):
        """Bale 106 .59 · 382 2,17 · tiran todos a la vez 3,71."""
        cg = [(0, 276), (.75, 276), (1.4, 382)]
        m = base(sc, "bale", dur, [(0, .64), (.8, .64), (1.3, .78), (3.6, .8), (4.0, 1.02), (dur, 1.05)], cg)
        c = m.tira("cr_mad", -1, 0, 4, cara="grito")
        caras(c, (3.65, "sorpresa"))
        g = equipo(m, 6, cara="grito")
        b = m.tira("bale", 1, 6, 17, t0=.38, cara="grito")
        humo((1.75 + 6 * 1.16 + m.x(.72), .3, .1), .7, (214, 190, 160), 10, .6, 3)
        salpica((-.85, .3, -.1), 3.95, (120, 78, 48), 22, .8, 5)
        e = m.e
        e.cifra(.8, 2.05, "+106", "BALE", "blanco")
        e.cifra(2.17, 3.6, "382", "ENTRE LOS SIETE", "morado")
        e.cifra(3.7, 9, "¡TODOS A LA VEZ!", "", "amarillo")
        e.fx("golpe", t0=2.17, dur=.3)
        e.planos([cara_de(0, b, 1, 4.2), fila(1.3, .6), cara_de(2.9, c, -1, 3.4), toma(3.62, (-.9, 4.6, 1.5), (-.9, 4.1, 1.4), (-.55, 0, .85), lente=25)], latigos=[1.3, 3.62], temblores=[(.72, 9, .05), (3.95, 12, .05)])
        return e

    def s_raro(sc, dur):
        """438 partidos 1,93 · ¡Marcó más goles que partidos! 3,93-5,6."""
        m = base(sc, "raro", dur, [(0, .5), (3.6, .5), (4.3, .1), (dur, -.1)])
        c = m.tira("cr_mad", -1, 0, 4, cara="enfadado")
        g = equipo(m, 5, cara="enfadado")
        caras(c, (1.4, "picaro"), (3.9, "grito"))
        for p in g[:3]:
            caras(p, (4.0, "sorpresa"))
        e = m.e
        e.cifra(1.9, 3.85, "438", "PARTIDOS", "blanco")
        e.cifra(3.92, 9, "450", "GOLES", "amarillo")
        e.fx("golpe", t0=3.92, dur=.35)
        e.planos([cara_de(0, c, -1, 3.8), frente(1.3, -.6, 5.6), cara_de(1.95, c, -1, 3.0), fila(3.1, .2), cara_de(3.88, c, -1, 3.0), detras(4.75, m, -1)], latigos=[0, 3.88], temblores=[(3.92, 9, .06)])
        return e

    def s_cierre(sc, dur):
        """382 1,13 · Cristiano 2,53 · 450 3,07-4,2: tira y los mete de cabeza en el barro."""
        cc = [(0, 0), (2.5, 0), (3.5, 450)]
        m = base(sc, "cierre", dur, [(0, .1), (1.1, .5), (2.4, .85), (2.9, .5), (3.4, -.9), (3.9, -2.2), (dur, -2.45)], [(0, 382)], cc)
        c = m.tira("cr_mad", -1, 0, 4, cara="enfadado")
        g = equipo(m, 7, cara="grito")
        caras(c, (2.5, "grito"), (3.9, "feliz"))
        for i, p in enumerate(g):
            caras(p, (.3, "feliz"), (3.0 + .08 * i, "sorpresa"))
        for i, t in ((0, 3.38), (1, 3.62), (2, 3.95)):
            salpica((.5, .4, -.1), t, (120, 78, 48), 26, 1.0, 6 + i)
        confeti_desde((-3.6, 2.0, 0), 2.0, 3.4, 130, fr(3.7), fr(dur) + 20, 21)
        e = m.e
        e.cifra(1.1, 2.4, "382", "LOS SIETE", "morado")
        e.cifra(3.05, 9, "{}", "CRISTIANO SOLO", "amarillo", [(2.5, 0), (3.5, 450)])
        e.fx("golpe", t0=3.38, dur=.35)
        e.planos([fila(0, .3), cara_de(1.1, g[0], 1, 3.8), cara_de(2.42, c, -1, 3.2), detras(3.0, m, -1, 5.3, 2.5, .3, .5, q=.85), cara(3.88, c, -.45, 1.6), detras(4.4, m, -1, 5.1, 2.1, .4, .3, q=1)], latigos=[1.1, 2.42], temblores=[(3.38, 24, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
