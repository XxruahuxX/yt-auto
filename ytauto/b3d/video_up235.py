"""235 «Messi solo contra países enteros en Mundiales»: cada gol, un palmo de columna; el agua sube hasta los 21 de Messi.
Guion: guiones/235_messi_vs_paises.yaml. Bolivia 1, Honduras 3, Irlanda 10, Ecuador 16, Perú 21, Costa Rica 22."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo import _vacio
    from .duelo_kit import *
    from .duelo_mundos import *

    F, ETQ = (CEL, ROJ), ("MESSI", "PAÍS ENTERO")
    BOL = lambda: jug("bolivia", (0, 132, 72), "10", "raya", "negro", "morena", pan=BLA, med=(0, 132, 72), rib=(250, 210, 50))
    HON = lambda: jug("honduras", (246, 248, 252), "9", "rapado", "negro", "oscura", rib=(40, 110, 220))
    IRL = lambda: jug("irlanda", (24, 152, 84), "8", "pinchos", (196, 88, 34), "clara", pan=BLA, med=(24, 152, 84), bar=False)
    ECU = lambda: jug("ecuador", (252, 214, 30), "13", "rapado", "negro", "negra", pan=(30, 70, 180), med=(210, 30, 40), rib=(30, 70, 180))
    PER = lambda: jug("peru", BLA, "9", "raya", "negro", "morena", rib=(214, 24, 40), pan=BLA, med=BLA, ray=((214, 24, 40), 5))
    CRI = lambda: jug("tica", (206, 24, 40), "10", "pinchos", "negro", "media", pan=(28, 56, 150), med=BLA, rib=BLA)

    def nivel(m, x=0.0, dz=0.0):
        return lambda t: Vector((x, 0, m.nv(t) + dz))

    def cara_de(t, p, lado=.9, d=4.0, z=1.45, lente=32):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.75), (lado * .7, d - .4, 1.7)), mira=((0, 0, z), (0, 0, z)), lente=lente)

    def s_gancho(sc, dur):
        """¿Cuántos países enteros… 0-2,6 · que Messi él solo 3,5."""
        m = inundacion(sc, "gancho", dur, [(16, NAR, "ECUADOR"), (3, AZU, "HONDURAS"), (21, CEL, "MESSI"), (1, ROJ, "BOLIVIA"), (10, VER, "IRLANDA")], [(0, -.4), (dur, .2)], .15, ETQ, F, sep=1.62)
        ps = [m.sobre(q, i, 11 + i, alto=1.8) for i, q in enumerate((ECU, HON, "messi", BOL, IRL))]
        me = ps[2]
        for p, c in zip(ps, ("sorpresa", "enfadado", "picaro", "sorpresa", "enfadado")):
            p.expresion(1, c)
        caras(me, (3.3, "grito"))
        brazos_arriba(me, fr(3.4), 2.3)
        e = m.e
        e.titulo("¿MENOS GOLES", "QUE MESSI SOLO?")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, me, .45, 1.74), toma(.5, (.6, 11.4, 3.0), (.3, 10.8, 3.2), (0, 0, 2.55), lente=25), cara_de(1.15, ps[3], -.9), cara_de(1.95, ps[1], .9), cara_de(2.7, ps[0], .9), cara_de(3.4, me, .5, 4.2, 1.62)],
                 latigos=[.5, 1.15, 1.95, 2.7, 3.4], temblores=[(0, 9, .05)])
        return e

    def s_messi(sc, dur):
        """21 .85 · el agua sube 1,95 · hasta ahí 2,83."""
        m = inundacion(sc, "messi", dur, [(16, NAR, "ECUADOR"), (21, CEL, "MESSI"), (10, VER, "IRLANDA")], [(0, .2), (1.7, .3), (dur, 1.0)], .15, ETQ, F, sep=1.75)
        a, me, c = m.sobre(ECU, 0, 11, alto=1.8), m.sobre("messi", 1, 3), m.sobre(IRL, 2, 13, alto=1.8)
        caras(me, (0, "picaro"), (2.7, "grito"))
        for p in (a, c):
            caras(p, (0, "enfadado"), (1.8, "sorpresa"))
        jarras(me, 1)
        r = _vacio("raya21", (0, 0, 0))
        bpy.ops.mesh.primitive_torus_add(major_radius=.86, minor_radius=.05, location=(m.xs[1], 0, m.z0 + 21 * m.D - .12), major_segments=40, minor_segments=10)
        o = bpy.context.active_object
        o.data.materials.append(mat("raya_m", srgb(255, 214, 0), .4, emit=.8))
        for t, s in ((0, .001), (2.6, .001), (2.75, 1.12), (2.85, 1)):
            key(o, fr(t), scale=(s, s, s))
        e = m.e
        e.marcador([(0, 0), (.4, 0), (1.0, 21)], [(0, -1)])
        e.cifra(.85, 1.85, "21", "GOLES EN MUNDIALES", "celeste")
        e.cifra(2.75, 9, "HASTA AQUÍ", "", "amarillo")
        e.planos([dict(cara_de(0, me, .5, 4.0), fin=1.8), cara(.82, me, -.45), toma(1.8, (-2.4, 7.8, 2.4), (-2.0, 7.3, 3.0), (0, 0, 2.7), (0, 0, 2.95), lente=24), toma(2.62, (1.0, 5.2, 4.6), (.8, 4.9, 4.7), (0, 0, 4.0), lente=25)], latigos=[1.8, 2.62])
        return e

    def s_caen(sc, dur):
        """Bolivia uno .67 ¡Al agua! 1,29 · Honduras tres 2,63 agua 3,35 · Irlanda diez 4,69 ¡También! 5,21."""
        m = inundacion(sc, "caen", dur, [(1, ROJ, "BOLIVIA"), (3, AZU, "HONDURAS"), (10, VER, "IRLANDA")], [(0, -.2), (1.05, .5), (1.4, 1.5), (2.7, 1.9), (3.4, 3.6), (4.3, 6.5), (5.2, 10.7), (dur, 11.2)], .15, ETQ, F, sep=1.95)
        b, h, i = m.sobre(BOL, 0, 11, cae=1.2, alto=1.78), m.sobre(HON, 1, 12, cae=3.25, alto=1.82), m.sobre(IRL, 2, 13, cae=5.05, alto=1.8)
        caras(h, (0, "enfadado"), (1.6, "sorpresa"))
        caras(i, (0, "picaro"), (3.6, "enfadado"))
        e = m.e
        e.marcador([(0, 21)], [(0, 0), (.4, 0), (.6, 1), (2.45, 1), (2.65, 3), (4.4, 3), (4.8, 10)])
        e.cifra(.62, 1.25, "1", "BOLIVIA", "rojo")
        e.grito(1.27, 1.95, "¡AL AGUA!", "amarillo", 1100)
        e.cifra(2.6, 3.3, "3", "HONDURAS", "celeste")
        e.grito(3.34, 4.05, "¡AL AGUA!", "amarillo", 1100)
        e.cifra(4.66, 5.18, "10", "IRLANDA", "verde")
        e.grito(5.2, 9, "¡TAMBIÉN!", "amarillo", 1100)
        A, B, C = m.xs
        e.planos([cara_de(0, b, 1.0, 4.4), toma(1.08, (A - .6, 6.0, 2.6), (A - .4, 5.6, 2.5), (A, .5, .9), lente=25), cara_de(1.98, h, .8, 4.4), toma(3.1, (B + .8, 6.2, 2.8), (B + .5, 5.8, 2.8), (B, .5, 1.1), lente=25),
                  cara_de(4.05, i, -.9, 4.4), toma(4.95, (C + .9, 6.2, 3.6), (C + .6, 5.8, 3.6), (C, .5, 1.95), lente=25)], latigos=[1.98, 4.05], temblores=[(1.5, 9, .05), (3.6, 9, .05), (5.35, 9, .05)])
        return e

    def s_ecuador(sc, dur):
        """dieciséis .95 en toda su historia · ¡Se queda a cinco! 3,25."""
        m = inundacion(sc, "ecuador", dur, [(10, VER, "IRLANDA"), (16, NAR, "ECUADOR"), (21, CEL, "MESSI")], [(0, 10.6), (1.4, 13), (2.5, 16.8), (dur, 17.2)], .15, ETQ, F, sep=1.95)
        i, p, me = m.sobre(IRL, 0, 13, alto=1.8, cae=.01), m.sobre(ECU, 1, 11, cae=2.45, alto=1.82), m.sobre("messi", 2, 3, cara="picaro")
        caras(p, (0, "picaro"), (1.3, "enfadado"))
        caras(me, (2.7, "grito"))
        e = m.e
        e.marcador([(0, 21)], [(0, 10), (.4, 10), (.95, 16)])
        e.cifra(.92, 2.4, "16", "ECUADOR, TODA SU HISTORIA", "amarillo")
        e.cifra(3.05, 9, "¡A CINCO!", "", "amarillo")
        e.planos([cara_de(0, p, -.9, 4.4), toma(1.45, (-.4, 7.0, 4.0), (-.4, 6.4, 4.2), (-.9, 0, 3.4), lente=25), cara_de(2.95, me, .5, 4.6)], latigos=[2.95], temblores=[(2.75, 9, .05)])
        return e

    def s_raro(sc, dur):
        """Perú 1,29 · en cinco Mundiales · veintiuno 3,09 · Empate 4,07."""
        m = inundacion(sc, "raro", dur, [(21, ROJ, "PERÚ"), (21, CEL, "MESSI")], [(0, 17.2), (2.6, 18.4), (3.6, 20.7), (dur, 21.05)], .3, ETQ, F, sep=2.15, z0=-3.0)
        p, me = m.sobre(PER, 0, 12, alto=1.78), m.sobre("messi", 1, 3)
        caras(p, (0, "enfadado"), (3.0, "grito"), (4.0, "sorpresa"))
        caras(me, (0, "picaro"), (3.2, "sorpresa"), (4.6, "picaro"))
        manos_cabeza(p, fr(4.15))
        jarras(me, fr(4.5))
        e = m.e
        e.marcador([(0, 21)], [(0, -1), (2.95, -1), (2.96, 5), (3.2, 21)])
        e.cifra(1.95, 3.0, "5", "MUNDIALES", "blanco")
        e.cifra(3.07, 4.0, "21", "TODO PERÚ", "rojo")
        e.cifra(4.05, 9, "¡EMPATE!", "CON UN SOLO JUGADOR", "amarillo")
        e.fx("golpe", t0=4.05, dur=.35)
        e.planos([cara_de(0, me, .6, 4.0), dict(cara_de(1.2, p, .7, 4.2), fin=2.9), cara(1.97, p, -.45), dict(toma(2.9, (.3, 6.6, 5.1), (.2, 6.1, 5.0), (0, 0, 4.35), lente=26), fin=4.767), cara_de(4.02, p, -.6, 4.0), cara_de(4.75, me, .5, 3.8)], latigos=[1.2, 4.75], temblores=[(4.05, 9, .06)])
        return e

    def s_cierre(sc, dur):
        """Costa Rica .23 · veintidós .89 · ¡Se salva 1,91 por un gol! 2,77."""
        m = inundacion(sc, "cierre", dur, [(21, CEL, "MESSI"), (22, NAR, "COSTA RICA"), (21, ROJ, "PERÚ")], [(0, 19.5), (1.7, 20.9), (dur, 21.1)], .42, ETQ, F, sep=2.0, z0=-5.5)
        me, c, p = m.sobre("messi", 0, 3), m.sobre(CRI, 1, 14, alto=1.8), m.sobre(PER, 2, 12, alto=1.78)
        caras(c, (0, "sorpresa"), (1.9, "grito"), (2.9, "feliz"))
        caras(me, (0, "picaro"), (2.0, "sorpresa"))
        caras(p, (0, "enfadado"), (2.0, "sorpresa"))
        bota(c, 2.0, dur, .24)
        confeti_desde((m.xs[1], 1.6, m.z0 + 22 * m.D), 1.6, 2.8, 120, fr(2.0), fr(dur) + 20, 21)
        e = m.e
        e.marcador([(0, 21)], [(0, -1), (.6, -1), (.61, 10), (.95, 22)])
        e.cifra(.86, 1.85, "22", "COSTA RICA", "naranja")
        e.cifra(1.9, 9, "¡POR 1 GOL!", "", "amarillo")
        e.fx("golpe", t0=1.95, dur=.35)
        z = m.z0 + 22 * m.D
        x, y = m.xs[0], m.xs[1]
        e.planos([cara_de(0, c, -.8, 4.2), dict(toma(1.55, (.4, 7.4, z + 1.6), (.2, 6.9, z + 1.5), (0, 0, z + .75), lente=25), fin=3.867), toma(2.4, (x + 1.9, 3.9, z + 1.45), (x + 1.6, 3.7, z + 1.45), (x - 1.4, 0, z + .35), lente=20),
                  toma(3.02, (y - 1.5, 3.7, z + .4), (y - 1.2, 3.3, z + .4), (y, 0, z + .95), lente=20)], latigos=[0, 2.4, 3.02], temblores=[(1.95, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
