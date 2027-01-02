"""254 «¿La pierna mala de Cristiano o todos los goles de una leyenda?»: el agua sube con cada gol suyo con la zurda y él flota encima.
Guion: guiones/254_pierna_mala_cristiano.yaml. Zurda 189, derecha 638; Beckham 146, Zidane 156, Figo 169 y Luis Suárez 617."""
from . import duelo as du
from .duelo import bpy

MALA, BUENA, BEC, ZID, FIG, SUA = 189, 638, 146, 156, 169, 617

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D, F, ETQ = "254", .03, (AMA, MOR), ("ZURDA DE CR7", "LEYENDA")
    LS = [(BEC, ROJ, "BECKHAM"), (ZID, AZU, "ZIDANE"), (FIG, VER, "FIGO")]
    QU = ("beckham", "zidane", "figo")
    XB = -3.45                                                                  # Cristiano flota a la derecha de las tres columnas

    def base(sc, n, dur, agua, ca=None, cb=None, caen=(None, None, None), ls=LS, qu=QU, D=D, etq=ETQ, xb=XB, buena=False, **k):
        m = inundacion(sc, n, dur, ls, agua, D, etq, F, "laguna", TARDE, sep=1.72, col=(24, 130, 190))
        ps = [m.sobre(q, i, 11 + i, cae=c, cara="picaro") for i, (q, c) in enumerate(zip(qu, caen))]
        c = balsa(m, "cr", xb, 4, **k)
        if buena:
            bota_oro(c, DER)
        else:
            bota_de(c, ZUR, (150, 96, 58), 1.6, 0, "bota_vieja")
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m, ps, c

    def ancha(t, z0=3.4, z1=3.4, mz=3.3, d=11.6, x=-.85):
        return toma(t, (x + .4, d, z0), (x + .1, d - .6, z1), (x, 0, mz), lente=24)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cristiano") - .1, w("pierna") - .12, w("todos") - .1
        m, (b, z, g), c = base(sc, "gancho", dur, [(0, 30), (dur, 62)], cara="picaro")
        caras(c, (t2, "triste"), (t3, "picaro"))
        patea(c, t2)
        caras(g, (t3, "grito"))
        caras(z, (w("leyenda") - .2, "feliz"))
        e = m.e
        e.titulo("¿SU PIERNA MALA", "O TODA UNA LEYENDA?")
        nombre(e, t1 + .06, t2 - .05, "CRISTIANO", c, NAR)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.74), ancha(.5), busto(t1, c, -.6, 4.4), pie(t2, c, -1), busto(t3, g, .6, 4.4), toma(w("una") - .05, (1.9, 6.6, 6.4), (1.6, 6.2, 6.2), (.3, 0, 5.4), lente=23)], latigos=[.5, t1, t2, t3], temblores=[(0, 9, .05)])
        return e

    def s_beckham(sc, dur):
        w = Reloj(N, "beckham")
        t1 = w("ciento")
        m, (b, z, g), c = base(sc, "beckham", dur, [(0, 62), (dur, 80)], [(0, -1)], [(0, -1), (t1 - .01, -1), (t1, BEC)], etq=("ZURDA DE CR7", "BECKHAM"))
        caras(b, (t1, "feliz"))
        e = m.e
        nombre(e, .1, t1 - .1, "BECKHAM", b, ROJ)
        e.cifra(t1, 99, "146", "TODA SU CARRERA", "rojo")
        e.planos([busto(0, b, .6, 4.2), toma(t1 - .15, (2.7, 7.0, 5.0), (2.4, 6.5, 5.0), (.9, 0, 4.6), lente=24)], latigos=[0, t1 - .15])
        return e

    def s_zidane(sc, dur):
        w = Reloj(N, "zidane")
        t1, t2, t3 = w("ciento"), w("figo") - .1, w("ciento", 2)
        m, (b, z, g), c = base(sc, "zidane", dur, [(0, 80), (dur, 104)], [(0, -1)], [(0, -1), (t1 - .01, -1), (t1, ZID), (t3 - .01, ZID), (t3, FIG)], etq=("ZURDA DE CR7", "ZIDANE · FIGO"))
        caras(z, (t1, "feliz"))
        caras(g, (t2, "grito"), (t3 + .5, "feliz"))
        e = m.e
        nombre(e, .08, t1 - .06, "ZIDANE", z, AZU)
        e.cifra(t1, t2 - .05, "156", "ZIDANE", "celeste")
        nombre(e, t2 + .05, t3 - .06, "FIGO", g, VER)
        e.cifra(t3, 99, "169", "FIGO", "verde")
        e.planos([busto(0, z, -.6, 4.2), toma(t1 + .1, (-1.0, 6.4, 5.8), (-.7, 6.0, 5.7), (0, 0, 5.2), lente=24), busto(t2, g, -.5, 4.2), toma(t3 + .1, (-4.6, 7.4, 3.6), (-4.2, 7.0, 3.8), (-2.0, 0, 4.4), lente=23)], latigos=[0, t2])
        return e

    def s_raro(sc, dur):
        """El agua sube con la cuenta y se van cayendo de menos a más."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("solo") - .1, w("lleva"), w("ciento")
        cl = [(0, 104), (t2, 128), (t3 + .05, BEC), (t3 + .3, ZID), (t3 + .55, FIG), (t3 + 1.0, MALA), (99, MALA)]
        m, ps, c = base(sc, "raro", dur, cl, [(0, 0), (t1, 0), (t1 + .1, 60), (t2, 128)] + cl[2:], [(0, FIG)], (t3, t3 + .25, t3 + .5), etq=("ZURDA DE CR7", "FIGO"), cara="picaro")
        caras(c, (t1, "enfadado"), (t3, "grito"), (t3 + .9, "feliz"))
        patea(c, t1 + .1)
        bota(c, t3 + .5, dur, .22)
        e = m.e
        e.cifra(w("diestro"), t1 - .05, "DIESTRO", "", "blanco")
        e.cifra(t3, 99, "{}", "CON LA MALA", "amarillo", cl)
        e.fx("golpe", t0=t3 + 1.0, dur=.3)
        e.planos([busto(0, c, -.6, 4.2), pie(t1, c, -1), ancha(t2 - .1, 5.0, 5.6, 4.9, 11.2), toma(t3 + .75, (-1.6, 6.6, 7.0), (-1.9, 6.0, 7.0), (-2.4, 0, 6.3), lente=23)], latigos=[0, t1, t2 - .1], temblores=[(t3, 30, .03)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("seiscientos"), w("más"), w("suárez")
        cl = [(0, MALA), (t1 - .3, 200), (t2 - .2, 540), (t3, SUA), (t3 + .5, BUENA), (99, BUENA)]
        m, (s,), c = base(sc, "cierre", dur, cl, cl, [(0, -1), (t2 - .1, -1), (t2, SUA)], (t3 + .1,), [(SUA, CEL, "SUÁREZ")], ("suarez_uru",), D=.0085, etq=("DERECHA DE CR7", "SUÁREZ"), xb=-2.2, buena=True, cara="picaro")
        caras(c, (w("buena") - .1, "grito"), (t3 + .4, "feliz"))
        patea(c, w("buena") - .15, DER)
        bota(c, t3 + .4, dur, .22)
        e = m.e
        e.cifra(t1, 99, "638", "CON LA BUENA", "amarillo")
        e.fx("golpe", t0=t3 + .2, dur=.35)
        q = lambda t: Vector((-.9, 0, m.nv(t)))
        e.planos([busto(0, c, -.6, 4.4), pie(w("la") - .05, c, -1), toma(t1 - .05, (-1.4, 9.0, 2.6), (-1.1, 8.6, 2.2), (0, 0, 1.9), sigue=q, lente=24), toma(t2 - .1, (1.0, 8.4, 3.0), (.6, 7.8, 2.4), (0, 0, 1.2), sigue=q, lente=24), cara(t3 + .75, c, -.45, 1.74)], latigos=[0, t1 - .05, t2 - .1], temblores=[(t3 + .1, 12, .05)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
