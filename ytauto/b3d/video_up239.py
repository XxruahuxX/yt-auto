"""239 «Messi o Maradona, Batistuta y Crespo»: dos puentes de tablas, una por gol, y la otra orilla a 126 tablas.
Guion: guiones/239_messi_vs_tres_argentinos.yaml. Pruebas: duelo_mundos.py. Maradona 32, Crespo 35, Batistuta 56: 123. Messi, 126."""
from . import duelo as du
from .duelo import bpy, valor

if bpy is not None:
    from .duelo_kit import *
    from .duelo_mundos import *

    D, F, ETQ = .11, (NAR, CEL), ("LOS TRES", "MESSI")

    def base(sc, n, dur, ct, cm, marca=True):
        m = puente(sc, n, dur, [(ct, NAR), (cm, CEL)], D, ETQ, F, "canon", sep=3.3, marcas=20, final=126, ancho=2.15)
        if marca:
            m.e.marcador(ct, cm)
        return m

    def alta(t, m, v, z=10.5, dy=5.0):
        """Desde arriba y por delante: se ve el largo de los dos puentes."""
        return toma(t, (1.2, v * D + dy, z), (.4, v * D + dy - .6, z - .6), (0, v * D - 3.6, -.6), lente=26)

    def s_gancho(sc, dur):
        """Messi 1,89 · Maradona 2,75 · Batistuta 3,29 · Crespo 3,91."""
        ct, cm = [(0, 22), (dur, 58)], [(0, 22), (dur, 58)]
        m = base(sc, "gancho", dur, ct, cm, False)
        a, b, c = m.anda("maradona", 0, 1, dx=.72), m.anda("batistuta", 0, 2, dy=-.7), m.anda("crespo", 0, 3, dx=-.72)
        x = m.anda("messi", 1, 4)
        caras(x, (0, "enfadado"), (1.9, "grito"))
        caras(a, (0, "grito"), (2.7, "picaro"))
        caras(b, (0, "enfadado"), (3.2, "grito"))
        caras(c, (0, "feliz"), (3.9, "picaro"))
        e = m.e
        e.titulo("¿MÁS GOLES", "CON ARGENTINA?")
        nombre(e, 1.89, 2.7, "MESSI", x, CEL)
        nombre(e, 2.75, 3.25, "MARADONA", a, NAR)
        nombre(e, 3.29, 3.85, "BATISTUTA", b, NAR)
        nombre(e, 3.91, 9, "CRESPO", c, NAR)
        e.fx("golpe", t0=0, dur=.35)
        fr_ = lambda t: m.frente(t)
        e.planos([toma(0, (.12, 6.4, 2.6), (.12, 6.0, 2.5), (.12, -.4, 1.75), sigue=fr_, lente=24), alta(1.0, m, 34), pp(1.85, x), pp(2.7, a), pp(3.24, b, -.3), pp(3.86, c, -.3)],
                 latigos=[1.0, 1.85, 2.7], temblores=[(0, 9, .05)])
        return e

    def s_dos(sc, dur):
        """Maradona .5 · 32 1,17 · Crespo 2,19 · 35 2,67."""
        ct = [(0, 0), (.45, 0), (1.75, 32), (2.15, 32), (3.1, 67)]
        m = base(sc, "dos", dur, ct, [(0, 0)])
        a, c = m.anda("maradona", 0, 1, dx=.62, tramo=(0, 1.8)), m.anda("crespo", 0, 3, dx=-.62, tramo=(0, 99), t0=1.95)
        x = m.anda("messi", 1, 4, cara="picaro")
        caras(a, (0, "grito"), (1.8, "feliz"))
        bota(a, 2.0, dur, .24)
        caras(c, (0, "enfadado"), (2.6, "grito"))
        e = m.e
        nombre(e, .05, 1.1, "MARADONA", a, NAR)
        e.cifra(1.15, 2.1, "32", "GOLES", "naranja")
        nombre(e, 2.1, 2.65, "CRESPO", c, NAR)
        e.cifra(2.67, 9, "+35", "", "naranja")
        e.planos([pp(0, a), toma(.6, (-1.7, 3.6, 1.9), (-1.3, 3.4, 1.8), (0, 0, 1.0), sigue=a.pos, lente=24), alta(1.35, m, 24, 8.5, 4.5), pp(2.05, c, -.3), toma(2.62, (1.6, 3.6, 1.9), (1.2, 3.4, 1.8), (0, 0, 1.0), sigue=c.pos, lente=24)],
                 latigos=[0, 2.05], temblores=[(.6, 34, .02)])
        return e

    def s_bati(sc, dur):
        """Batistuta .23 · 56 .65-1,3 · 123 1,53-2,4 · los tres 2,85."""
        ct = [(0, 67), (.35, 67), (2.35, 123)]
        m = base(sc, "bati", dur, ct, [(0, 0)])
        b = m.anda("batistuta", 0, 2, atras=.4)
        a, c = m.anda("maradona", 0, 1, dx=.68, dy=-1.0), m.anda("crespo", 0, 3, dx=-.68, dy=-1.0)
        caras(b, (0, "enfadado"), (.6, "grito"), (2.4, "sorpresa"))
        for p in (a, c):
            caras(p, (0, "grito"), (2.4, "feliz"))
            bota(p, 2.5, dur, .22)
        e = m.e
        nombre(e, .05, .6, "BATISTUTA", b, NAR)
        e.cifra(.65, 1.45, "+56", "BATISTUTA", "naranja")
        e.cifra(1.55, 9, "123", "ENTRE LOS TRES", "amarillo")
        e.fx("golpe", t0=1.55, dur=.35)
        e.planos([pp(0, b), toma(.62, (1.8, 3.9, 2.1), (1.4, 3.6, 2.0), (0, -.2, 1.0), sigue=b.pos, lente=24), alta(1.5, m, 108, 10, 5.5), toma(2.3, (.6, 4.6, 1.7), (.2, 4.2, 1.6), (0, -.6, 1.2), sigue=b.pos, lente=27)],
                 latigos=[0, 1.5], temblores=[(1.55, 9, .06)])
        return e

    def s_messi(sc, dur):
        """sale solo .53 · 50 1,55 · 80 2,07 · 100 2,81 · ¿le llega? 3,39."""
        cm = [(0, 0), (.5, 0), (1.55, 50), (2.15, 80), (2.9, 100), (3.4, 106), (dur, 108)]
        m = base(sc, "messi", dur, [(0, 123)], cm)
        x = m.anda("messi", 1, 4)
        b = m.anda("batistuta", 0, 2, atras=.6, cara="picaro")
        a, c = m.anda("maradona", 0, 1, dx=.68, dy=-1.1, cara="feliz"), m.anda("crespo", 0, 3, dx=-.68, dy=-1.1, cara="feliz")
        caras(x, (0, "enfadado"), (1.5, "grito"))
        for p in (a, b, c):
            p.expresion(fr(3.2), "sorpresa")
        e = m.e
        nombre(e, .05, .7, "MESSI", x, CEL)
        e.cifra(1.5, 2.02, "50", "", "celeste")
        e.cifra(2.05, 2.75, "80", "", "celeste")
        e.cifra(2.8, 3.32, "100", "", "celeste")
        e.cifra(3.38, 9, "¿LE LLEGA?", "", "amarillo")
        e.planos([pp(0, x), toma(.75, (-1.7, 3.6, 1.8), (-1.3, 3.4, 1.7), (0, 0, 1.0), sigue=x.pos, lente=24), alta(1.5, m, 56, 9, 6), toma(2.1, (1.6, 3.5, 2.0), (1.2, 3.3, 1.9), (0, 0, 1.0), sigue=x.pos, lente=24), pp(2.75, x, -.3),
                  toma(3.32, (2.6, 126 * D + 5.5, 4.2), (2.2, 126 * D + 5.0, 4.0), (0, 116 * D, .6), lente=26)], latigos=[0, 2.75], temblores=[(.75, 70, .02)])
        return e

    def s_raro(sc, dur):
        """en Mundiales 1,35 · ganan ellos 1,85 · 22 2,79 · 21 3,35."""
        m = base(sc, "raro", dur, [(0, 123)], [(0, 108)], False)
        x = m.anda("messi", 1, 4)
        b = m.anda("batistuta", 0, 2, atras=.6)
        a, c = m.anda("maradona", 0, 1, dx=.68, dy=-.9), m.anda("crespo", 0, 3, dx=-.68, dy=-.9)
        caras(x, (0, "picaro"), (1.3, "sorpresa"), (3.3, "triste"))
        for p, s in ((a, .0), (b, .1), (c, .05)):
            caras(p, (0, "picaro"), (1.8, "grito"), (2.8, "feliz"))
            bota(p, 1.9 + s, dur, .23)
        manos_cabeza(x, fr(3.4))
        cp = copa_mundo("copa_m", (m.xs[0], 123 * D - .55, 2.6), 1.25)
        for f in range(1, fr(dur) + 5, 2):
            key(cp, f, location=(m.xs[0], 123 * D - .55, 2.62 + .05 * math.sin(f * .2)) if f >= fr(1.75) else (0, 0, -60), rotation_euler=(0, 0, f * .06))
        e = m.e
        e.meta["nombres"] = ["LOS TRES · MUNDIALES", "MESSI · MUNDIALES"]
        e.marcador([(0, -1), (2.75, -1), (2.8, 22)], [(0, -1), (3.33, -1), (3.36, 21)])
        e.cifra(1.35, 2.7, "EN MUNDIALES", "", "blanco")
        e.cifra(2.8, 9, "22 A 21", "GANAN ELLOS", "naranja")
        g = lambda t: Vector((m.xs[0], 123 * D - .9, 0))
        e.planos([dict(t=0, sigue=x.pos, de=((.3, 3.7, 1.6), (.12, 2.6, 1.55)), mira=((0, 0, 1.5), (0, 0, 1.56)), lente=38), toma(1.2, (0, 5.4, 1.9), (0, 5.0, 1.8), (0, 0, 1.75), sigue=g, lente=25), pp(2.75, b, .3, .5, 4.6), pp(3.3, x)],
                 latigos=[1.2, 3.3])
        return e

    def s_cierre(sc, dur):
        """123 1,05-1,8 · contra 1,87 · 126 2,25-3,4 · por tres goles 3,57. Al puente de los tres le faltan tres tablas."""
        cm = [(0, 108), (.3, 109), (1.85, 121), (2.2, 123), (2.95, 126)]
        m = base(sc, "cierre", dur, [(0, 123)], cm)
        m.e.marcador([(0, 123)], [(0, 108), (1.9, 119), (2.25, 123), (2.95, 126)])
        yf = 126 * D

        x = pon(m.e, "messi", lambda t: Vector((m.xs[1], valor(cm, t) * D - .45 + (max(0, min(1, (t - 2.95) / .4)) * .95), .02)), dur, 4)
        corre(x, 0, 3.3, lambda t: 2.2 if t < 3.2 else 0)
        b = m.anda("batistuta", 0, 2, atras=.6)
        a, c = m.anda("maradona", 0, 1, dx=.68, dy=-1.1), m.anda("crespo", 0, 3, dx=-.68, dy=-1.1)
        caras(x, (0, "enfadado"), (2.2, "grito"), (3.0, "feliz"))
        bota(x, 3.45, dur, .22)
        for p in (a, b, c):
            caras(p, (0, "picaro"), (2.0, "sorpresa"), (3.1, "dolor"))
            manos_cabeza(p, fr(3.15))
        confeti_desde((m.xs[1], yf + 1.6, 0), 2.4, 3.8, 150, fr(2.95), fr(dur) + 20, 21)
        e = m.e
        e.cifra(1.05, 1.85, "123", "LOS TRES", "naranja")
        e.cifra(2.25, 3.5, "{}", "MESSI", "celeste", [(2.2, 123), (2.95, 126)])
        e.cifra(3.55, 9, "¡POR 3!", "LE FALTAN 3 TABLAS", "amarillo")
        e.fx("golpe", t0=2.95, dur=.35)
        e.planos([pp(0, x), toma(.95, (2.6, yf + 4.4, 3.4), (2.2, yf + 4.0, 3.2), (m.xs[0] * .6, yf - 1.6, .5), lente=26), pp(1.85, x, -.3),
                  toma(2.4, (-1.2, yf + 5.0, 2.8), (-1.0, yf + 4.6, 2.6), (-.9, yf - .3, .7), lente=25), toma(3.5, (-.5, yf + 7.0, 2.3), (-.4, yf + 6.6, 2.1), (-.2, yf - .2, .8), lente=25)],
                 latigos=[0, 1.85], temblores=[(2.95, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
