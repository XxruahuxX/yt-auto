"""234 «Penaltis de Cristiano o todos los goles de Beckham»: dos puentes, una tabla por gol, y la otra orilla a 186.
Guion: guiones/234_penaltis_vs_beckham.yaml. Pruebas: duelo_mundos.py. Beckham 85 + 20 + 20 + 21 = 146; penaltis de Cristiano, 186."""
from . import duelo as du
from .duelo import bpy, valor

if bpy is not None:
    from .duelo_kit import *
    from .duelo_mundos import *

    D, F, ETQ = .095, (AZU, ROJ), ("BECKHAM · TODOS", "CRISTIANO · PENALTIS")
    YF = 186 * D

    def base(sc, n, dur, cb, cc, marca=True):
        m = puente(sc, n, dur, [(cb, AZU), (cc, ROJ)], D, ETQ, F, "selva", sep=2.7, marcas=20, final=186)
        if marca:
            m.e.marcador(cb, cc)
        return m

    def alta(t, v, z=10.0, dy=5.0, x=1.0):
        return toma(t, (x, v * D + dy, z), (x * .3, v * D + dy - .6, z - .6), (0, v * D - 3.4, -.6), lente=26)

    def cerca(t, p, lado=1.6, z=1.9):
        return toma(t, (lado, 3.6, z), (lado * .75, 3.4, z - .1), (0, 0, 1.02), sigue=p.pos, lente=24)

    def s_gancho(sc, dur):
        """Todos los goles de Beckham .89-2,0 · penaltis 2,83 · Cristiano 3,43."""
        cb, cc = [(0, 20), (dur, 58)], [(0, 20), (dur, 58)]
        m = base(sc, "gancho", dur, cb, cc, False)
        b, c = m.anda("beckham", 0, 1), m.anda("cr", 1, 4)
        caras(b, (0, "enfadado"), (1.3, "feliz"))
        caras(c, (0, "grito"), (2.6, "picaro"), (3.4, "grito"))
        e = m.e
        e.titulo("¿QUÉ ES MÁS?", "TODOS O PENALTIS")
        nombre(e, 1.0, 2.05, "TODO BECKHAM", b, AZU)
        nombre(e, 2.7, 9, "SOLO PENALTIS", c, ROJ)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([toma(0, (0, 5.5, 2.5), (0, 5.0, 2.4), (0, -.4, 1.6), sigue=m.frente, lente=24), pp(.95, b), alta(2.05, 42, 7.0, 4.2), pp(2.65, c, -.3), cerca(3.4, c, -1.6)],
                 latigos=[.95, 2.65], temblores=[(0, 9, .05)])
        return e

    def s_beckham(sc, dur):
        """85 .89 United 2,13 · 20 2,77 Madrid 3,23 · 20 3,87 Los Ángeles 4,39. Cambia de camiseta sin parar de correr."""
        cb = [(0, 0), (.35, 0), (2.05, 85), (2.7, 85), (3.3, 105), (3.85, 105), (4.5, 125)]
        m = base(sc, "beckham", dur, cb, [(0, 0)])
        a = m.anda("beckham", 0, 1, t1=2.68)
        b = m.anda(G["beckham_mad"][0], 0, 2, t0=2.68, t1=3.8, alto=1.82)
        c = m.anda(lambda: jug("beckham", BLA, "23", "pinchos", "rubio", "clara", mel=.16, rib=(24, 40, 110), pan=(24, 40, 110), med=BLA), 0, 3, t0=3.8, alto=1.82)
        for t, v in ((2.68, 85), (3.8, 105)):
            humo((m.xs[0], v * D - .3, .2), t - .12, r=.8, semilla=int(v))
        caras(a, (0, "enfadado"), (.9, "grito"))
        caras(b, (0, "feliz"))
        caras(c, (0, "picaro"), (4.3, "grito"))
        e = m.e
        nombre(e, .05, .8, "BECKHAM", a, AZU)
        e.cifra(.88, 2.6, "85", "MANCHESTER UNITED", "rojo")
        e.cifra(2.75, 3.75, "+20", "REAL MADRID", "blanco")
        e.cifra(3.87, 9, "+20", "LOS ÁNGELES", "celeste")
        e.planos([pp(0, a), cerca(.75, a, -1.7), alta(1.5, 80, 6.5, 4.4), pp(2.62, b, -.3), cerca(3.3, b, 1.6), pp(3.76, c, .3)], latigos=[0, 2.62, 3.76], temblores=[(.75, 40, .02)])
        return e

    def s_total(sc, dur):
        """Inglaterra .23 · 146 1,39-2,3 · en toda su carrera 2,61."""
        cb = [(0, 125), (.2, 125), (1.75, 146)]
        m = base(sc, "total", dur, cb, [(0, 0)])
        b = m.anda("beckham_ing", 0, 1)
        humo((m.xs[0], 125 * D - .3, .4), .0, r=1.0, semilla=4)
        caras(b, (0, "grito"), (1.8, "feliz"), (2.7, "picaro"))
        bota(b, 1.95, 2.6, .2)
        jarras(b, fr(2.9))
        e = m.e
        nombre(e, .1, 1.3, "INGLATERRA", b, AZU)
        e.cifra(1.39, 9, "146", "TODA SU CARRERA", "amarillo")
        e.fx("golpe", t0=1.39, dur=.35)
        e.planos([cerca(0, b, 1.6), pp(.7, b, -.3), alta(1.38, 143, 6.5, 4.6), pp(2.5, b)], latigos=[0, 1.38], temblores=[(1.39, 9, .06)])
        return e

    def s_cris(sc, dur):
        """solo de penalti 1,39 · 50 2,73 · 100 3,21 · le pisa los talones 3,93-4,9."""
        cc = [(0, 0), (.6, 0), (2.7, 50), (3.25, 100), (3.9, 128), (dur, 139)]
        m = base(sc, "cris", dur, [(0, 146)], cc)
        c, b = m.anda("cr", 1, 4), m.anda("beckham_ing", 0, 1, atras=.6, cara="picaro")
        caras(c, (0, "enfadado"), (1.4, "picaro"), (2.7, "grito"))
        caras(b, (3.5, "sorpresa"))
        e = m.e
        nombre(e, .1, 1.3, "CRISTIANO", c, ROJ)
        e.cifra(1.39, 2.6, "PENALTIS", "SOLO DE PENALTI", "rojo")
        e.cifra(2.72, 3.18, "50", "", "rojo")
        e.cifra(3.21, 3.85, "100", "", "rojo")
        e.cifra(3.93, 9, "¡CASI!", "", "amarillo")
        e.planos([pp(0, c), cerca(.85, c, 1.7), toma(1.75, (m.xs[1] * .5, 30 * D + 4.6, 5.4), (m.xs[1] * .5, 34 * D + 4.4, 5.0), (m.xs[1] * .75, 32 * D - 2.0, .5), lente=26), pp(2.65, c, -.3), cerca(3.2, c, -1.6),
                  toma(3.88, (-.6, 146 * D + 4.6, 2.6), (-.4, 146 * D + 4.2, 2.4), (.1, 143 * D, 1.0), lente=25)], latigos=[0, 2.65, 3.88], temblores=[(.85, 90, .02)])
        return e

    def s_raro(sc, dur):
        """quítale 1,53 todos los penaltis 2,47 · aún le quedan 2,99 · 806 3,79-4,5. Se va su puente y aparece otro más largo."""
        cc = [(0, 806)]
        m = puente(sc, "raro", dur, [(cc, ROJ)], .035, ("CRISTIANO", ""), F, "selva", sep=2.7, marcas=100, cada=4, final=806)
        c = m.anda("cr", 0, 4, atras=.6)
        caras(c, (0, "picaro"), (1.5, "sorpresa"), (3.7, "grito"))
        jarras(c, 1)
        manos_cabeza(c, fr(1.7))
        c.reposo(fr(3.0))
        brazos_arriba(c, fr(3.75), 2.3)
        bota(c, 3.9, dur, .2)
        e = m.e
        e.cifra(1.53, 2.95, "-186", "PENALTIS", "rojo")
        e.cifra(3.0, 9, "{}", "SIN CONTAR PENALTIS", "amarillo", [(2.9, 992), (3.85, 806)])
        e.fx("golpe", t0=3.85, dur=.35)
        Y = 806 * .035
        e.planos([dict(t=0, sigue=c.pos, de=((.3, 3.7, 1.7), (.12, 2.6, 1.6)), mira=((0, 0, 1.55), (0, 0, 1.6)), lente=38), pp(1.45, c, -.3),
                  toma(2.3, (.5, Y + 3.5, 5.5), (.5, Y + 6.5, 13.0), (0, Y - 5, 0), (0, Y - 11, -1), lente=25), pp(3.7, c)], latigos=[1.45, 3.7], temblores=[(3.85, 9, .06)])
        return e

    def s_cierre(sc, dur):
        """146 .75-1,8 · los penaltis 1,99 · 186 3,17-4,7. Lo pasa y llega a la otra orilla."""
        cc = [(0, 139), (1.9, 142), (2.5, 147), (4.0, 186)]
        m = base(sc, "cierre", dur, [(0, 146)], cc)
        c = pon(m.e, "cr", lambda t: Vector((m.xs[1], valor(cc, t) * D - .45 + max(0, min(1, (t - 4.0) / .4)) * 1.1, .02)), dur, 4)
        corre(c, 0, 4.35, lambda t: 3.0 if 1.9 < t < 4.3 else .5)
        b = m.anda("beckham_ing", 0, 1, atras=.6, cara="picaro")
        caras(c, (0, "enfadado"), (2.4, "grito"), (4.1, "feliz"))
        caras(b, (2.3, "sorpresa"), (3.4, "triste"))
        manos_cabeza(b, fr(2.6))
        bota(c, 4.5, dur, .22)
        confeti_desde((m.xs[1], YF + 1.5, 0), 2.4, 3.8, 150, fr(4.05), fr(dur) + 20, 21)
        e = m.e
        e.cifra(.72, 1.9, "146", "BECKHAM", "celeste")
        e.cifra(3.15, 9, "{}", "SOLO PENALTIS", "amarillo", [(2.5, 147), (4.0, 186)])
        e.fx("golpe", t0=4.0, dur=.35)
        e.planos([pp(0, b), toma(.9, (-.9, 146 * D + 5.0, 2.6), (-.6, 146 * D + 4.6, 2.4), (.1, 143 * D, 1.0), lente=25), pp(1.95, c, -.3), cerca(2.75, c, 1.6),
                  toma(3.45, (-.5, YF + 5.6, 2.3), (-.5, YF + 5.0, 2.1), (-.5, YF - 1.0, 1.15), lente=24)], latigos=[0, 1.95], temblores=[(2.2, 50, .02), (4.0, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
