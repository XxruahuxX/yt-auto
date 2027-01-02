"""271 «La selección a la que Brasil nunca ha ganado»: la bola de nieve de Noruega crece en cada partido.
Guion: guiones/271_noruega_nunca_perdio_brasil.yaml. 1-1 (1988), 4-2 (1997), 2-1 (Mundial 1998), 1-1 (2006) y 2-1 (Mundial 2026, dos de Haaland)."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "271", (AMA, ROJ), ("BRASIL", "NORUEGA")
    _N = dict(pan=BLA, med=(20, 40, 110), rib=(20, 40, 110))
    FLO = lambda: jug("flo", (214, 30, 44), "9", "raya", "rubio", "clara", **_N)
    REK = lambda: jug("rekdal", (214, 30, 44), "10", "pinchos", "castano", "clara", **_N)
    NEY = lambda: jug("neymar", (255, 216, 40), "10", "pinchos", (48, 32, 20), (196, 140, 100), pan=(0, 90, 190), med=BLA, rib=(0, 140, 74), bar=False)

    def base(sc, n, dur, b, r, ca=None, cb=None, sep=3.2, k=.16, **kk):
        """Radio según los goles que lleva cada una en sus cruces."""
        m = nieve(sc, n, dur, [b, r], ETQ, F, (AMA, ROJ), k=k, sep=sep, **kk)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def ancha(t, m, d=9.6, z=2.8, mz=2.1, x=0.0, lente=26):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), sigue=m.centro, lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cinco") - .05, w("hay") - .1, w("nunca") - .05
        m = base(sc, "gancho", dur, [(0, 3)], [(0, 1), (t2, 1), (dur, 7)])
        b = m.monta("nazario", 0, 2, cara="picaro")
        r = m.monta("haaland", 1, 6, cara="enfadado")
        premios(b, "mundial", 5, t1, dur, s=1.3, por=5, t1=99)
        caras(b, (t1, "grito"), (t2, "sorpresa"))
        caras(r, (t3, "grito"))
        e = m.e
        e.titulo("BRASIL NUNCA", "LES HA GANADO")
        e.cifra(t1, t2 - .05, "5", "MUNDIALES", "amarillo")
        e.cifra(t3, 99, "NUNCA", "LE HA GANADO", "rojo")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, b, .45, 1.74), toma(.5, (1.0, 6.0, 1.7), (.8, 5.6, 1.7), (0, 0, 1.2), sigue=b.pos, lente=25), carrera(t2, r, -1), ancha(t3, m, 9.4, 2.7, 2.4)], latigos=[.5, t2, t3], temblores=[(0, 9, .05)])
        return e

    def s_empate(sc, dur):
        w = Reloj(N, "empate")
        t1, t2, t3 = w("mil"), w("empate") - .05, w("uno")
        m = base(sc, "empate", dur, [(0, 0), (t3, 0), (t3 + .3, 1)], [(0, 0), (t3, 0), (t3 + .3, 1)], pasos((0, 0), (t3, 1)), pasos((0, 0), (t3, 1)))
        b, r = m.monta("romario", 0, 2, cara="picaro"), m.monta(REK, 1, 6, alto=1.86, cara="picaro")
        caras(r, (.1, "grito"), (t3, "feliz"))
        caras(b, (t2, "sorpresa"), (t3 + .2, "enfadado"))
        e = m.e
        nombre(e, .08, t1 - .05, "NORUEGA", r, ROJ)
        e.cifra(t1, t2 - .05, "1988", "AMISTOSO", "blanco")
        e.cifra(t3 - .1, 99, "1 - 1", "EMPATE", "amarillo")
        e.planos([busto(0, r, -.6, 4.2), carrera(t1 - .05, r, -1, 1.3, .6), busto(w("ochenta") - .05, b, .6, 4.2), ancha(t2, m, 8.0, 2.3, 1.9)], latigos=[0, t1 - .05, t2])
        return e

    def s_noventa(sc, dur):
        w = Reloj(N, "noventa")
        t1, t2, t3, t4 = w("noventa"), w("cuatro"), w("mundial") - .1, w("dos", 2)
        m = base(sc, "noventa", dur, [(0, 1), (t2 + .2, 1), (t2 + .5, 3), (t4 + .2, 3), (t4 + .4, 4)], [(0, 1), (t2 - .05, 1), (t2 + .4, 5), (t4 - .05, 5), (t4 + .4, 7)],
                 pasos((0, -1), (t2 + .2, 2), (t3, 0), (t4 + .25, 1)), pasos((0, -1), (t2, 4), (t3, 0), (t4, 2)), sep=3.6)
        b, r = m.monta("nazario", 0, 2, cara="picaro"), m.monta(FLO, 1, 6, alto=1.93, cara="enfadado")
        caras(r, (t2 - .1, "grito"), (t3, "picaro"), (t4, "grito"))
        caras(b, (t2, "sorpresa"), (t3, "enfadado"), (t4 + .1, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .05, "1997", "AMISTOSO", "blanco")
        e.cifra(t2, t3 - .05, "4 - 2", "GANA NORUEGA", "rojo")
        e.cifra(w("noventa", 2), t4 - .05, "1998", "MUNDIAL DE FRANCIA", "blanco")
        e.cifra(t4, 99, "2 - 1", "GANA NORUEGA", "rojo")
        e.planos([busto(0, r, -.6, 4.2), ancha(t2 - .15, m, 8.6, 2.5, 2.2), busto(t3, b, .6, 4.2), carrera(w("noventa", 2) - .05, r, -1, 1.2, .5), ancha(t4 - .1, m, 9.4, 2.7, 2.4)], latigos=[0, t2 - .15, t3, t4 - .1], temblores=[(t2, 14, .04), (t4, 14, .04)])
        return e

    def s_raro(sc, dur):
        """Haaland marca dos; la bola de Noruega arrolla y Brasil sale rodando."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("haaland") - .1, w("dos", 2), w("brasil") - .05
        m = base(sc, "raro", dur, [(0, 5)], [(0, 7.5), (t2, 7.5), (t2 + .2, 8.5), (t2 + .45, 8.5), (t2 + .65, 10)], pasos((0, 0), (t3, 1)), pasos((0, 0), (t2, 1), (t2 + .4, 2)), sep=4.0, k=.14)
        r = m.monta("haaland", 1, 6, cara="enfadado")
        fuera = lambda t: max(0, t - t3 - .1)

        def pos(t):
            u = fuera(t)
            return Vector((m.xs[0] + 4.5 * u, m.yt(t) - 1.0 * u, 1.97 * m.rad[0](t) - .02 + 5.2 * u - 7.5 * u * u))
        b = pon(m.e, NEY, pos, dur, 2, alto=1.75, cara="picaro")
        corre(b, 0, t3, 3.4)
        agita(b, t3, dur, .13)
        caras(r, (t1, "grito"), (t2 + .5, "feliz"), (t3, "grito"))
        caras(b, (t2, "sorpresa"), (t3, "grito"))
        salpica((m.xs[0], m.yt(t3) + .8, 1.8), t3 + .1, (250, 252, 255), 26, 1.1, 5)
        e = m.e
        e.cifra(w("octavos") - .6, t1 - .05, "2026", "OCTAVOS DEL MUNDIAL", "blanco")
        nombre(e, t1 + .05, t2 - .05, "HAALAND", r, ROJ)
        e.cifra(t2, t3 - .05, "2 GOLES", "DE HAALAND", "rojo")
        e.cifra(t3 + .1, 99, "¡A CASA!", "BRASIL, ELIMINADA", "amarillo")
        e.fx("golpe", t0=t3 + .1, dur=.35)
        e.planos([ancha(0, m, 9.8, 2.8, 2.6), busto(w("veintiséis") - .05, b, .6, 4.2), busto(t1, r, -.6, 4.4), rodando(t2 - .05, r, -1, -1.6, 4.9), ancha(t3 - .1, m, 9.6, 3.0, 2.9)], latigos=[w("veintiséis") - .05, t1, t3 - .1], temblores=[(t2, 7, .04), (t2 + .4, 7, .04), (t3 + .1, 10, .07)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3, t4 = w("cinco"), w("ninguno") - .2, w("ronaldo") - .15, w("neymar") - .15
        m = nieve(sc, "cierre", dur, [[(0, 3)], [(0, 10)], [(0, 3)]], ETQ, F, (AMA, ROJ, AMA), k=.13, sep=2.6, parada=t4 + .5)
        a, r, b = m.monta("nazario", 0, 2, cara="enfadado"), m.monta("haaland", 1, 6, cara="picaro"), m.monta(NEY, 2, 5, alto=1.75, cara="enfadado")
        m.e.marcador([(0, 0)], [(0, 3)])
        m.e.meta["nombres"] = ["GANA BRASIL", "GANA NORUEGA"]
        caras(r, (t2, "grito"), (t4, "picaro"))
        caras(a, (t3, "triste"))
        caras(b, (t4, "triste"))
        e = m.e
        e.cifra(t1, t2 - .05, "5", "PARTIDOS", "blanco")
        e.cifra(t2 + .1, t3 - .05, "0", "VICTORIAS DE BRASIL", "rojo")
        nombre(e, t3 + .05, t4 - .05, "RONALDO", a, NAR)
        nombre(e, t4 + .05, 99, "NEYMAR", b, NAR)
        e.planos([ancha(0, m, 10.4, 2.8, 2.4), busto(t2, r, -.6, 4.3), busto(t3, a, .6, 4.2), busto(t4, b, -.6, 4.2), ancha(t4 + .85, m, 10.2, 2.8, 2.4)], latigos=[t2, t3, t4])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
