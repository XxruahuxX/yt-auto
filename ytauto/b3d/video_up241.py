"""241 «¿Quién llegó antes a 50 goles en la Champions?»: cuatro cohetes; la altura son los goles y el reloj, los partidos.
Guion: guiones/241_cincuenta_champions.yaml. Haaland 49 partidos, Messi 66, Mbappé 79, Cristiano 91. Totales: Messi 129, Cristiano 140."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, D, F, ETQ = "241", .17, (NEG, AZU), ("PARTIDOS", "GOLES")
    CO, XS = (CEL, GRB, AZU, ROJ), [3.0, 1.0, -1.0, -3.0]           # Haaland, Messi, Mbappé, Cristiano
    QUIEN = ("haaland_cit", "messi_bar", "mbappe_mad", "cr_mad")

    def carrera(sc, n, dur, cls, ca=None, cb=None, etq=ETQ, F=F, caras_=("feliz",) * 4, **k):
        k.setdefault("marcas", (25,))
        k.setdefault("meta", (50, "50 GOLES"))
        m = cohetes(sc, n, dur, list(zip(cls, CO)), D, etq, F, xs=XS, **k)
        ps = [m.piloto(q, i, 1 + i, cara=c) for i, (q, c) in enumerate(zip(QUIEN, caras_))]
        if ca:
            m.e.marcador(ca, cb)
        return m, ps

    def con(m, i):
        return lambda t: Vector((0, 0, m.zs[i](t)))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t = [w("messi") - .1, w("cristiano") - .08, w("mbappé") - .08, w("haaland") - .1]
        cl = [(0, 1), (dur, 30)]
        m, ps = carrera(sc, "gancho", dur, [cl] * 4, caras_=("feliz", "picaro", "feliz", "enfadado"))
        e = m.e
        e.titulo("¿QUIÉN LLEGÓ ANTES", "A 50 EN CHAMPIONS?")
        for i, a, b, tx in ((1, t[0], t[1], "MESSI"), (3, t[1], t[2], "CRISTIANO"), (2, t[2], t[3], "MBAPPÉ"), (0, t[3], 99, "HAALAND")):
            caras(ps[i], (a, "grito"))
            nombre(e, a + .06, b - .04, tx, ps[i], CO[i])
        e.fx("golpe", t0=0, dur=.35)
        e.planos([toma(0, (.3, 7.2, .5), (.1, 6.7, .5), (0, 0, 2.3), (0, 0, 2.6), lente=19), cara(.62, ps[3], -.4, 1.74), esquina(1.25, ps[3], -1, 3.2, 3.0, 1.8, 2.2, 1.6, lente=20), esquina(2.05, ps[0], 1, 3.2, 3.0, 1.8, 2.2, 1.6, lente=20), busto(t[0], ps[1], .5), busto(t[1], ps[3], -.6), busto(t[2], ps[2], .5), busto(t[3], ps[0], .6)],
                 latigos=[.62, 1.25, 2.05] + t, temblores=[(0, 100, .02)])
        return e

    def s_haaland(sc, dur):
        w = Reloj(N, "haaland")
        t1, t2 = w("cuarenta"), w("más")
        m, ps = carrera(sc, "haaland", dur, [[(0, 26), (t1 + .5, 50), (t2 + .3, 56), (dur, 57)], [(0, 24), (dur, 40)], [(0, 21), (dur, 34)], [(0, 18), (dur, 28)]],
                        [(0, 25), (t1 + .5, 49)], [(0, 26), (t1 + .5, 50)], caras_=("picaro", "enfadado", "enfadado", "enfadado"))
        caras(ps[0], (t1, "grito"), (t2 + .3, "feliz"))
        for p in ps[1:]:
            caras(p, (t1 + .6, "sorpresa"))
        bota(ps[0], t2 + .1, dur, .24)
        e = m.e
        nombre(e, .1, t1 - .1, "HAALAND", ps[0], CEL)
        e.cifra(t1, t2 - .1, "49", "PARTIDOS", "celeste")
        e.cifra(t2, 99, "50 EN 49", "MÁS DE UNO POR PARTIDO", "amarillo")
        e.fx("golpe", t0=t1 + .5, dur=.35)
        e.planos([busto(0, ps[0], .7), dict(toma(t1 - .15, (.6, 11.0, 3.4), (.4, 10.4, 3.0), (.4, 0, 2.3), (.4, 0, 1.4), sigue=con(m, 0), lente=24), fin=4.5), bajo(w("partidos") + .05, ps[0], 1.3, 3.7, -1.3, 24), cara(t2 - .05, ps[0], .45), esquina(w("partido") - .15, ps[0], 1, 3.2, 3.1, 2.3, 1.6, -.5, lente=20)], latigos=[0, t1 - .15, t2 - .05, w("partido") - .15], temblores=[(t1 + .5, 9, .06)])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t1, t2, t3 = w("sesenta"), w("mbappé"), w("setenta")
        m, ps = carrera(sc, "messi", dur, [[(0, 57)], [(0, 41), (t1 + .4, 50), (dur, 56)], [(0, 34), (t2, 42), (t3 + .4, 50), (dur, 53)], [(0, 29), (dur, 41)]],
                        [(0, 50), (t1 + .4, 66), (t2, 67), (t3 + .4, 79)], [(0, 41), (t1 + .4, 50), (t2, 50), (t2 + .02, 42), (t3 + .4, 50)], caras_=("picaro", "enfadado", "enfadado", "enfadado"))
        caras(ps[1], (t1, "grito"), (t2, "feliz"))
        caras(ps[2], (t3, "grito"))
        caras(ps[3], (t3, "sorpresa"))
        e = m.e
        nombre(e, .1, t1 - .05, "MESSI", ps[1], GRB)
        e.cifra(t1, t2 - .1, "66", "MESSI", "rojo")
        e.cifra(t3, 99, "79", "MBAPPÉ", "celeste")
        e.planos([busto(0, ps[1], .6, 4.4), toma(t1 + .1, (.8, 9.6, 3.4), (.6, 9.2, 3.0), (.9, 0, 2.0), sigue=con(m, 1), lente=25), busto(t2 - .05, ps[2], -.5, 4.6), toma(t3 + .15, (0, 11.4, 3.6), (0, 11.0, 3.2), (0, 0, 1.9), sigue=con(m, 2), lente=24)],
                 latigos=[0, t2 - .05], temblores=[(t1 + .4, 7, .04), (t3 + .4, 7, .04)])
        return e

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t1, t2 = w("noventa"), w("último")
        m, ps = carrera(sc, "cris", dur, [[(0, 57)], [(0, 56)], [(0, 54)], [(0, 42), (t1 + .5, 50), (dur, 51)]], [(0, 80), (t1 + .5, 91)], [(0, 42), (t1 + .5, 50)], caras_=("feliz", "picaro", "feliz", "enfadado"))
        caras(ps[3], (t1, "grito"), (t2, "triste"))
        e = m.e
        nombre(e, .1, t1 - .1, "CRISTIANO", ps[3], ROJ)
        e.cifra(t1, t2 - .15, "91", "PARTIDOS", "rojo")
        e.cifra(t2, 99, "¡EL ÚLTIMO!", "", "rojo")
        e.planos([busto(0, ps[3], -.6), bajo(t1 - .1, ps[3], -1.3, 3.7, -1.3, 24), toma(w("uno") - .15, (-.4, 11.6, 3.8), (-.2, 11.0, 3.6), (0, 0, 2.6), sigue=con(m, 3), lente=24), cara(t2 - .05, ps[3], -.4), esquina(w("los") + .05, ps[3], -1, 3.2, 3.0, 1.8, 2.2, 1.6, lente=20)], latigos=[0, t1 - .1, t2 - .05, w("los") + .05], temblores=[(t1 + .5, 7, .04)])
        return e

    def s_raro(sc, dur):
        """Los otros se quedan atrás: Cristiano sigue subiendo hasta el espacio."""
        w = Reloj(N, "raro")
        t = [w("ya"), w("setenta"), w("cien"), w("ciento")]
        cl = [(0, 51), (t[0], 54), (t[1], 70), (t[2], 100), (t[3], 118), (dur, 126)]
        m, ps = carrera(sc, "raro", dur, [[(0, 57), (dur, 62)], [(0, 56), (dur, 70)], [(0, 54), (dur, 60)], cl], [(0, -1)], cl, ("MESSI", "CRISTIANO"), (GRB, ROJ), marcas=(75, 100, 125), techo=26, caras_=("feliz", "picaro", "feliz", "enfadado"))
        caras(ps[3], (t[0], "picaro"), (t[1], "grito"))
        for p in ps[:3]:
            caras(p, (t[0] + .2, "sorpresa"))
        e = m.e
        e.cifra(t[1], t[2] - .05, "70", "", "rojo")
        e.cifra(t[2], t[3] - .05, "100", "", "rojo")
        e.cifra(t[3], 99, "120", "", "rojo")
        e.planos([esquina(0, ps[3], -1, 3.2, 3.0, 1.8, 2.2, 1.4, lente=20), cara(w("raro") - .1, ps[3], -.45), busto(t[0] - .1, ps[3], -.6, 4.4), toma(t[1] + .1, (-1.4, 9.0, .6), (-1.8, 8.4, 1.0), (-2.4, 0, 2.3), sigue=con(m, 3), lente=26), busto(t[3] - .1, ps[3], .7, 4.6)],
                 latigos=[t[0] - .1, t[3] - .1], temblores=[(t[1], 90, .03)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("ciento"), w("ciento", 2), w("nadie")
        cl = [(0, 121), (t1, 122), (t2 - .2, 128), (t2 + .6, 140), (dur, 140)]
        m = cohetes(sc, "cierre", dur, [([(0, 129)], GRB), (cl, ROJ)], .3, ("MESSI", "CRISTIANO"), (GRB, ROJ), xs=[1.7, -1.7], techo=36, marcas=(130, 140))
        a, c = m.piloto("messi_bar", 0, 2, cara="picaro"), m.piloto("cr_mad", 1, 4, cara="enfadado")
        m.e.marcador([(0, 129)], cl)
        premios(c, "champions", 1, t3, dur, s=1.5)
        caras(a, (t2, "sorpresa"))
        manos_cabeza(a, fr(t2 + .4))
        caras(c, (t2 - .1, "grito"), (t3, "feliz"))
        bota(c, t3 + .1, dur, .24)
        confeti_desde((m.xs[1], 1.6, .55 + 140 * .3), 1.8, 3.0, 130, fr(t2 + .6), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, w("cristiano") - .05, "129", "MESSI", "celeste")
        e.cifra(t2, 99, "{}", "CRISTIANO", "amarillo", [(t2 - .1, 129), (t2 + .6, 140)])
        e.fx("golpe", t0=t2 + .6, dur=.35)
        e.planos([dict(busto(0, a, .6), fin=2.1), cara(t1, a, -.45), busto(w("cristiano") - .1, c, -.6), dict(toma(t2 - .1, (0, 10.4, 3.8), (0, 9.8, 4.2), (0, 0, 3.6), sigue=con(m, 0), lente=25), fin=5.5), cara(t3 - .05, c, .45), esquina(w("más") + .1, a, 1, 3.4, 4.4, .6, 2.6, 1.6, lente=20)], latigos=[0, w("cristiano") - .1, t2 - .1], temblores=[(t2 + .6, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
