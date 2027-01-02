"""246 «Balones de Oro: Messi solo contra países enteros»: cada balón, un tramo de columna; el agua sube hasta los 8 de Messi.
Guion: guiones/246_balones_messi_vs_paises.yaml. España 4, Italia 5, Brasil 5, Portugal 7, Alemania 7, Argentina sin Messi 0, Francia 8."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo import _cilindro, _vacio, esfera
    from .duelo_kit import *
    from .duelo_mundos import *

    F, ETQ = (CEL, VER), ("MESSI", "PAÍS ENTERO")
    ESP = lambda: jug("espana", (204, 20, 36), "6", "pinchos", "negro", "clara", pan=(26, 44, 120), med=(204, 20, 36), rib=ORO)
    ITA = lambda: jug("italia", (36, 92, 200), "10", "rapado", "negro", "media", pan=BLA, med=(36, 92, 200))
    BRA = lambda: jug("brasil", AMA, "11", "rapado", "negro", "oscura", pan=(30, 90, 200), med=BLA, rib=(0, 140, 70))
    ALE = lambda: jug("alemania", (246, 246, 248), "5", "raya", "rubio", "clara", pan=(24, 24, 30), med=(246, 246, 248), rib=(24, 24, 30))
    PLA = lambda: jug("platini", (34, 60, 170), "10", "raya", "castano", "clara", pan=BLA, med=(206, 30, 40), mel=.2)
    BEN = lambda: jug("benzema", (34, 60, 170), "19", "rapado", "negro", "media", pan=BLA, med=(206, 30, 40), bar=True)
    DEM = lambda: jug("dembele", (34, 60, 170), "7", "pinchos", "negro", "negra", pan=BLA, med=(206, 30, 40))
    D = .42

    def cara_de(t, p, lado=.9, d=4.0, z=1.45, lente=32):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.75), (lado * .7, d - .4, 1.7)), mira=((0, 0, z), (0, 0, z)), lente=lente)

    def balones(m, i, n, t0, dur, cada=.1):
        """Balones de oro en abanico sobre la cabeza del jugador de la columna i."""
        for k in range(n):
            o = _vacio(f"bo{i}{k}", (0, 0, -70))
            esfera(f"bob{i}{k}", (0, 0, 0), (.15,) * 3, metal("oro_bola", (255, 200, 50), .22), o, 20)
            _cilindro(f"bop{i}{k}", (0, 0, -.26), (0, 0, -.12), .1, metal("oro_pie", (214, 150, 40), .35), o, 16)
            a = PI * (.5 + ((n - 1) / 2 - k) / max(1, n - 1) * .82) if n > 1 else PI / 2
            t1 = t0 + cada * k
            key(o, 1, scale=(.001,) * 3)
            for f in range(fr(t1), fr(dur) + 4, 3):
                t = (f - 1) / FPS
                u = min(1, (t - t1) / .22)
                s = u + .4 * math.sin(u * PI)
                key(o, f, scale=(s,) * 3, location=(m.xs[i] - 1.1 * math.cos(a), .1, m.z0 + m.ls[i][0] * m.D + 1.72 + .98 * math.sin(a) + .03 * math.sin(t * 5 + k)))

    def mundo(sc, n, dur, ls, agua, sep=1.95, z0=.5):
        m = inundacion(sc, n, dur, ls, agua, D, ETQ, F, "estadio", sep=sep, z0=z0, col=(20, 140, 190))
        m.ls = ls
        return m

    def s_gancho(sc, dur):
        """¿Qué países enteros… · que Messi él solo ~2,6."""
        m = mundo(sc, "gancho", dur, [(5, VER, "ITALIA"), (4, ROJ, "ESPAÑA"), (8, CEL, "MESSI"), (5, NAR, "BRASIL"), (7, MOR, "PORTUGAL")], [(0, -.4), (dur, .1)], 1.62)
        ps = [m.sobre(q, i, 11 + i, alto=1.8) for i, q in enumerate((ITA, ESP, "messi", BRA, "cr"))]
        me = ps[2]
        for p, c in zip(ps, ("enfadado", "sorpresa", "picaro", "sorpresa", "enfadado")):
            p.expresion(1, c)
        caras(me, (2.4, "grito"))
        brazos_arriba(me, fr(2.45), 2.3)
        e = m.e
        e.titulo("¿MÁS BALONES DE ORO", "QUE MESSI SOLO?")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, me, .45, 1.74), toma(.5, (.6, 11.4, 3.2), (.3, 10.8, 3.4), (0, 0, 2.65), lente=25), cara_de(1.05, ps[1], .8), cara_de(1.7, ps[4], -.8), cara_de(2.4, me, .5, 4.4, 1.62)],
                 latigos=[.5, 1.05, 1.7, 2.4], temblores=[(0, 9, .05)])
        return e

    def s_messi(sc, dur):
        """ocho .7 · el agua 1,27 sube hasta ahí."""
        m = mundo(sc, "messi", dur, [(4, ROJ, "ESPAÑA"), (8, CEL, "MESSI"), (5, NAR, "BRASIL")], [(0, .1), (1.1, .2), (dur, 1.1)])
        a, me, b = m.sobre(ESP, 0, 11, alto=1.8), m.sobre("messi", 1, 3), m.sobre(BRA, 2, 13, alto=1.8)
        balones(m, 1, 8, .3, dur, .05)
        caras(me, (0, "picaro"), (.7, "feliz"))
        for p in (a, b):
            caras(p, (0, "enfadado"), (1.3, "sorpresa"))
        e = m.e
        e.marcador([(0, 0), (.25, 0), (.75, 8)], [(0, -1)])
        e.cifra(.68, 1.25, "8", "BALONES DE ORO", "amarillo")
        e.planos([cara_de(0, me, .4, 4.8, 1.55), toma(1.22, (-2.2, 7.8, 3.0), (-1.8, 7.3, 3.4), (0, 0, 2.9), (0, 0, 3.1), lente=24)], latigos=[1.22])
        return e

    def s_caen(sc, dur):
        """España cuatro .71 · Italia cinco 1,65 · Brasil cinco 2,51 · ¡Al agua! 2,97."""
        m = mundo(sc, "caen", dur, [(4, ROJ, "ESPAÑA"), (5, VER, "ITALIA"), (5, NAR, "BRASIL")], [(0, 1.0), (2.2, 3.6), (2.9, 5.2), (dur, 5.5)])
        a, b, c = m.sobre(ESP, 0, 11, cae=2.72, alto=1.8), m.sobre(ITA, 1, 12, cae=2.86, alto=1.82), m.sobre(BRA, 2, 13, cae=2.98, alto=1.8)
        for p in (a, b, c):
            caras(p, (0, "picaro"), (1.4, "enfadado"))
        e = m.e
        e.marcador([(0, 8)], [(0, 0), (.4, 0), (.7, 4), (1.4, 4), (1.62, 5)])
        e.cifra(.68, 1.14, "4", "ESPAÑA", "rojo")
        e.cifra(1.62, 2.02, "5", "ITALIA", "verde")
        e.cifra(2.48, 2.8, "5", "BRASIL", "amarillo")
        e.grito(2.95, 9, "¡AL AGUA!", "amarillo", 1100)
        e.planos([cara_de(0, a, .8, 4.2), cara_de(1.16, b, .6, 4.2), cara_de(2.04, c, -.8, 4.2), toma(2.6, (.3, 7.6, 4.2), (.2, 7.0, 4.0), (0, .4, 2.7), lente=24)],
                 latigos=[1.16, 2.04, 2.6], temblores=[(3.1, 12, .05)])
        return e

    def s_portugal(sc, dur):
        """Portugal siete .73 · cinco 1,29 son de Cristiano · Alemania siete 2,99 · ¡También caen! 3,67."""
        m = mundo(sc, "portugal", dur, [(7, MOR, "PORTUGAL"), (7, NEG, "ALEMANIA"), (8, CEL, "MESSI")], [(0, 5.3), (2.6, 6.4), (3.5, 7.3), (dur, 7.5)])
        a, b, me = m.sobre("cr", 0, 4, cae=3.42), m.sobre(ALE, 1, 12, cae=3.55, alto=1.86), m.sobre("messi", 2, 3, cara="picaro")
        balones(m, 0, 5, 1.2, 3.3, .07)
        for k in range(5):
            key(bpy.data.objects[f"bo0{k}"], fr(3.36), scale=(1, 1, 1))
            key(bpy.data.objects[f"bo0{k}"], fr(3.42), scale=(.001,) * 3)
        caras(a, (0, "enfadado"), (1.25, "picaro"))
        caras(b, (0, "enfadado"), (2.4, "picaro"))
        caras(me, (3.5, "feliz"))
        e = m.e
        e.marcador([(0, 8)], [(0, 0), (.4, 0), (.7, 7)])
        e.cifra(.7, 1.24, "7", "PORTUGAL", "rojo")
        e.cifra(1.27, 2.35, "5", "SON DE CRISTIANO", "amarillo")
        e.cifra(2.96, 3.5, "7", "ALEMANIA", "blanco")
        e.grito(3.6, 9, "¡TAMBIÉN!", "amarillo", 1100)
        e.planos([dict(cara_de(0, a, .6, 4.9, 1.6), fin=2.367), toma(1.2, (-1.0, 4.9, 1.0), (-.6, 4.4, 1.0), (0, 0, 1.95), sigue=a.pos, lente=26), cara_de(2.38, b, .5, 4.2), toma(3.2, (.5, 7.8, 5.0), (.3, 7.2, 4.8), (0, .4, 3.55), lente=24)], latigos=[2.38, 3.2], temblores=[(3.75, 12, .05)])
        return e

    def s_raro(sc, dur):
        """Argentina 1,31, sin contar a Messi · ¡cero! 2,97: la columna que no asoma."""
        m = mundo(sc, "raro", dur, [(0, AZU, "ARGENTINA"), (8, CEL, "MESSI")], [(0, -.6), (2.2, -.4), (3.0, .5), (dur, .8)], 2.2)
        d, me = m.sobre("maradona", 0, 5, cae=2.8), m.sobre("messi", 1, 3)
        caras(d, (0, "picaro"), (1.8, "enfadado"))
        caras(me, (0, "enfadado"), (2.2, "sorpresa"))
        e = m.e
        e.marcador([(0, 8)], [(0, -1), (2.85, -1), (2.86, 0)])
        e.cifra(1.3, 2.75, "ARGENTINA", "SIN CONTAR A MESSI", "celeste")
        e.cifra(2.95, 9, "¡CERO!", "", "amarillo")
        e.fx("golpe", t0=2.95, dur=.35)
        e.planos([cara_de(0, me, .5, 4.0), cara_de(1.2, d, .8, 4.2), toma(2.3, (.9, 8.2, 3.4), (.7, 7.6, 3.2), (0, .3, 2.35), lente=24)], latigos=[1.2], temblores=[(3.0, 10, .06)])
        return e

    def s_cierre(sc, dur):
        """Francia .61 · Zidane 1,15 · Platini 1,63 · Benzema 2,13 · Dembélé 2,59 · ocho 3,05 · ¡Empate con uno solo! 3,79."""
        m = mundo(sc, "cierre", dur, [(8, AZU, "FRANCIA"), (8, CEL, "MESSI")], [(0, 6.6), (3.0, 7.4), (3.9, 7.9), (dur, 8.05)], 2.3)
        ts = [-1.0, 1.58, 2.08, 2.55, 99.0]
        ps = [m.sobre(q, 0, 11 + i, alto=a, t0=ts[i], t1=ts[i + 1], cara=c) for i, (q, a, c) in
              enumerate((("zidane", 1.84, "enfadado"), (PLA, 1.78, "feliz"), (BEN, 1.84, "picaro"), (DEM, 1.78, "grito")))]
        z = m.z0 + 8 * D
        for i, t in enumerate(ts[1:4]):
            humo((m.xs[0], .3, z + .3), t - .08, n=10, r=.8, semilla=3 + i)
        me = m.sobre("messi", 1, 3)
        caras(me, (0, "enfadado"), (3.0, "sorpresa"), (4.4, "picaro"))
        caras(ps[3], (3.8, "sorpresa"), (4.4, "feliz"))
        jarras(me, fr(4.3))
        confeti_desde((0, 1.6, z), 2.4, 2.8, 120, fr(3.8), fr(dur) + 20, 21)
        e = m.e
        e.marcador([(0, 8)], [(0, -1), (1.05, -1), (1.06, 1), (1.6, 1), (1.7, 4), (2.1, 4), (2.15, 5), (2.57, 5), (2.62, 6), (2.95, 6), (3.05, 8)])
        for t0, t1, tx in ((1.1, 1.55, "ZIDANE"), (1.6, 2.05, "PLATINI"), (2.1, 2.52, "BENZEMA"), (2.57, 3.0, "DEMBÉLÉ")):
            e.cifra(t0, t1, tx, "", "blanco")
        e.cifra(3.05, 3.72, "8", "TODA FRANCIA", "celeste")
        e.cifra(3.78, 9, "¡EMPATE!", "CON UNO SOLO", "amarillo")
        e.fx("golpe", t0=3.78, dur=.35)
        e.planos([dict(cara_de(0, ps[0], .7, 4.2), fin=2.967)] + [cara_de(t, p, .7 * (-1) ** i, 3.9) for i, (t, p) in enumerate(zip(ts[1:4], ps[1:]), 1)] + [toma(2.95, (.3, 7.2, z + 1.5), (.2, 6.6, z + 1.4), (0, 0, z + .75), lente=25), cara_de(4.28, me, .5, 4.0, 1.5)], latigos=[0, 2.95, 4.28], temblores=[(3.78, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
