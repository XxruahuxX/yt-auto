"""247 «Goles con la selección: Cristiano solo contra Pelé y Ronaldo Nazario juntos»: cohetes; cada gol, unos centímetros más arriba.
Guion: guiones/247_cristiano_vs_pele_ronaldo.yaml. Pelé 77 + Ronaldo 62 = 139; Cristiano, 146."""
from . import duelo as du
from .duelo import bpy, valor

if bpy is not None:
    from .duelo_kit import *
    from .duelo_mundos import *

    D, F, ETQ = .13, (VER, ROJ), ("PELÉ + RONALDO", "CRISTIANO")
    XS = [2.35, .15, -2.25]

    def base(sc, n, dur, cp, cr, cc, marca=None, D=D, **k):
        """Los dos de Brasil, a la izquierda; Cristiano, a la derecha. Un cohete en -99 no sale."""
        ls = [(c, col) for c, col in ((cp, VER), (cr, AMA), (cc, ROJ)) if c]
        xs = [x for c, x in zip((cp, cr, cc), XS) if c]
        k.setdefault("marcas", (50, 100, 150))
        m = cohetes(sc, n, dur, ls, D, ETQ, F, xs=xs, **k)
        if marca:
            m.e.marcador(*marca)
        return m

    def con(m, i=0, dz=0.0):
        return lambda t: Vector((0, 0, m.zs[i](t) + dz))

    def cara_de(t, p, lado=.8, d=4.1, z=1.55, lente=32):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.6), (lado * .7, d - .4, 1.55)), mira=((0, 0, z), (0, 0, z)), lente=lente)

    def s_gancho(sc, dur):
        """Cristiano solo 1,95 · Pelé 3,07 · Ronaldo 3,49."""
        cl = [(0, 2), (.5, 4), (dur, 74)]
        m = base(sc, "gancho", dur, cl, cl, [(0, 2), (.5, 4), (2.5, 40), (dur, 70)])
        a, b, c = m.piloto("pele", 0, 1), m.piloto("nazario", 1, 2), m.piloto("cr", 2, 4)
        for p, x in ((a, "feliz"), (b, "picaro"), (c, "grito")):
            p.expresion(1, x)
        caras(c, (1.8, "picaro"))
        caras(a, (3.0, "grito"))
        e = m.e
        e.titulo("¿MÁS GOLES CON", "SU SELECCIÓN?")
        nombre(e, 1.9, 2.9, "CRISTIANO", c, ROJ)
        nombre(e, 3.0, 3.42, "PELÉ", a, VER)
        nombre(e, 3.46, 9, "RONALDO", b, NAR)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([toma(0, (.3, 10.6, 2.6), (.1, 10.0, 2.6), (0, 0, 2.3), sigue=con(m), lente=26), cara_de(1.85, c, -.8), cara_de(2.95, a, .8), cara_de(3.43, b, .5)],
                 latigos=[1.85, 2.95, 3.43], temblores=[(0, 200, .025)])
        return e

    def s_pele(sc, dur):
        """setenta y siete .87 con Brasil."""
        cp = [(0, 0), (.25, 0), (1.5, 77), (dur, 78)]
        m = base(sc, "pele", dur, cp, None, None, ([(0, 0), (.25, 0), (1.45, 77)], [(0, 0)]))
        a = m.piloto("pele", 0, 1, cara="feliz")
        caras(a, (.8, "grito"))
        e = m.e
        nombre(e, .05, .8, "PELÉ", a, VER, 1.6)
        e.cifra(.86, 9, "77", "PELÉ", "verde")
        e.planos([cara_de(0, a, .7, 4.4), toma(.95, (-1.6, 8.0, .2), (-1.2, 7.4, .6), (1.3, 0, 2.2), sigue=con(m), lente=26)], latigos=[0], temblores=[(.3, 60, .035)])
        return e

    def s_ronaldo(sc, dur):
        """Ronaldo sesenta y dos .75 · ciento treinta y nueve 1,59 entre los dos: engancha su cohete y suben a la vez."""
        cp = [(0, 78), (.85, 80), (2.1, 139), (dur, 139.6)]
        m = base(sc, "ronaldo", dur, cp, [(0, 30), (.8, 80), (2.1, 139), (dur, 139.6)], None, ([(0, 77), (.85, 77), (2.05, 139)], [(0, 0)]))
        a, b = m.piloto("pele", 0, 1, cara="feliz"), m.piloto("nazario", 1, 2, cara="grito")
        caras(b, (.8, "picaro"), (1.6, "grito"))
        caras(a, (1.6, "grito"))
        e = m.e
        nombre(e, .05, .7, "RONALDO", b, NAR, 1.64)
        e.cifra(.74, 1.5, "+62", "RONALDO", "amarillo")
        e.cifra(1.58, 9, "139", "ENTRE LOS DOS", "verde")
        e.fx("golpe", t0=.82, dur=.3)
        e.planos([cara_de(0, b, .5, 4.2), toma(1.1, (.4, 7.6, 1.6), (.8, 6.8, 2.0), (1.0, 0, 2.3), sigue=con(m), lente=26)], latigos=[0], temblores=[(0, 90, .03)])
        return e

    def s_cris(sc, dur):
        """con Portugal ~1 · cincuenta 1,91 · cien 2,55 · no para 3,15."""
        cc = [(0, 0), (.7, 0), (1.95, 50), (2.6, 100), (3.2, 124), (dur, 132)]
        m = base(sc, "cris", dur, None, None, cc, ([(0, 139)], cc))
        c = m.piloto("cr", 0, 4, cara="enfadado")
        caras(c, (.6, "picaro"), (1.8, "grito"))
        e = m.e
        nombre(e, .1, .95, "CRISTIANO", c, ROJ)
        e.cifra(1.9, 2.45, "50", "", "rojo")
        e.cifra(2.53, 3.08, "100", "", "rojo")
        e.cifra(3.13, 9, "¡NO PARA!", "", "amarillo")
        e.planos([cara_de(0, c, -.7, 4.2), toma(1.0, (1.4, 8.4, .4), (1.0, 7.8, .8), (-1.4, 0, 2.3), sigue=con(m), lente=26), cara_de(2.5, c, .8, 4.6), toma(3.1, (-3.4, 5.4, 6.4), (-3.0, 5.2, 5.8), (-1.9, 0, 1.7), sigue=con(m), lente=25)],
                 latigos=[2.5], temblores=[(.72, 90, .03)])
        return e

    def s_raro(sc, dur):
        """Ellos, cinco Mundiales 1,99 · Cristiano 3,05, ninguno 3,47."""
        m = base(sc, "raro", dur, [(0, 139)], [(0, 139)], [(0, 132)], marcas=(100, 150))
        a, b, c = m.piloto("pele", 0, 1, cara="feliz"), m.piloto("nazario", 1, 2, cara="picaro"), m.piloto("cr", 2, 4, cara="enfadado")
        for i in range(5):
            o, t1 = copa_mundo(f"cm{i}", (0, 0, -90), 1.7), 1.75 + .1 * i
            for f in range(fr(t1), fr(dur) + 4, 2):
                t = (f - 1) / FPS
                u = min(1, (t - t1) / .25)
                key(o, f, location=(1.25 + (2 - i) * .62, .5, .55 + m.zs[0](t) + 4.05 + .22 * (2 - abs(i - 2)) + .05 * math.sin(t * 4 + i)), scale=(1.7 * (u + .3 * math.sin(u * PI)),) * 3, rotation_euler=(0, 0, t * 1.6))
        caras(c, (2.0, "sorpresa"), (3.2, "triste"))
        brazos_arriba(a, fr(1.95), 2.2)
        brazos_arriba(b, fr(2.05), 2.2)
        e = m.e
        e.marcador([(0, -1), (1.9, -1), (1.91, 0), (2.3, 5)], [(0, -1), (3.4, -1), (3.41, 0)])
        e.cifra(1.97, 3.0, "5 MUNDIALES", "PELÉ 3 · RONALDO 2", "amarillo")
        e.cifra(3.42, 9, "NINGUNO", "", "rojo")
        e.planos([cara_de(0, c, -.7, 4.0), toma(1.2, (.9, 7.8, 2.8), (1.1, 7.0, 2.9), (1.2, 0, 3.0), sigue=con(m), lente=26), cara_de(3.0, c, -.6, 3.9)], latigos=[1.2, 3.0])
        return e

    def s_cierre(sc, dur):
        """139 .93 · ¡ciento cuarenta y seis! 2,19-3,6: los adelanta."""
        cc = [(0, 131), (1.6, 133), (2.5, 140), (3.3, 146), (dur, 146)]
        m = base(sc, "cierre", dur, [(0, 139)], [(0, 139)], cc, ([(0, 139)], cc), D=.3, techo=44, marcas=(139, 146))
        a, b, c = m.piloto("pele", 0, 1, cara="picaro"), m.piloto("nazario", 1, 2, cara="feliz"), m.piloto("cr", 2, 4, cara="enfadado")
        for p in (a, b):
            caras(p, (2.4, "sorpresa"))
        manos_cabeza(b, fr(2.9))
        caras(c, (1.7, "grito"), (3.4, "feliz"))
        bota(c, 3.35, dur, .22)
        confeti_desde((-2.2, 1.6, .55 + 146 * .3), 2.0, 3.2, 130, fr(3.3), fr(dur) + 20, 21)
        e = m.e
        e.cifra(.9, 2.0, "139", "PELÉ + RONALDO", "verde")
        e.cifra(2.2, 9, "{}", "CRISTIANO SOLO", "amarillo", [(2.2, 138), (2.5, 140), (3.3, 146)])
        e.fx("golpe", t0=3.3, dur=.35)
        e.planos([toma(0, (1.6, 6.8, 2.6), (1.4, 6.3, 2.5), (1.2, 0, 2.4), sigue=con(m), lente=26), cara_de(1.45, c, -.7, 4.2), toma(2.35, (0, 10.6, 3.4), (0, 10.0, 3.6), (0, 0, 3.2), sigue=con(m), lente=25)],
                 latigos=[1.45], temblores=[(1.6, 50, .03), (3.3, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
