"""261 «¿Cuántas Champions tendrían el Barça sin Messi y el Madrid sin Cristiano?»: cada columna mide sus Champions y baja al borrar las de la estrella.
Guion: guiones/261_champions_sin_ellos.yaml. Barça 5 - 4 = 1 (1992, gol de Koeman); Madrid 15 - 4 = 11; Milan 7."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D, F, ETQ = "261", .4, (GRB, MOR), ("BARÇA", "MADRID")

    def base(sc, n, dur, b=5, r=15, ca=None, cb=None, mes="picaro", cri="picaro", etq=ETQ):
        m = inundacion(sc, n, dur, [(b, GRB, "BARÇA"), (r, MOR, "MADRID")], [(0, .5)], D, etq, F, "laguna", TARDE, sep=2.2, col=(24, 130, 190))
        ps = [m.sobre("koeman", 0, 11, cara="feliz"), m.sobre("raul_mad", 1, 12, cara="feliz")]
        l = balsa(m, "messi_bar", 3.05, 4, .6, (90, 190, 250), cara=mes) if mes else None
        c = balsa(m, "cr_mad", -3.05, 5, .6, cara=cri) if cri else None
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m, *ps, l, c

    def baja(a, b, t0, t1):
        """La columna baja de a a b, una Champions cada vez."""
        n, cl = a - b, [(0, a), (t0, a)]
        for i in range(1, n + 1):
            t = t0 + (t1 - t0) * i / n
            cl += [(t - .04, a - i - .12), (t + .05, a - i)]
        return cl + [(99, b)]

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3, t4 = w("barça") - .1, w("messi") - .12, w("madrid") - .1, w("cristiano") - .12
        m, k, r, l, c = base(sc, "gancho", dur)
        for p, t in ((l, t2), (c, t4)):
            caras(p, (t, "sorpresa"))
            aspa(f"x{p.n}", lambda u, p=p: p.pos(u) + Vector((0, .5, 1.0)), t + .12, 99, dur, .8)
        caras(k, (t2 + .2, "sorpresa"))
        e = m.e
        e.titulo("CHAMPIONS SIN", "MESSI Y CRISTIANO")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.74), toma(.5, (.5, 12.6, 4.2), (.2, 11.9, 4.2), (0, 0, 3.7), lente=24), busto(t1, k, .6, 4.4, 1.7), busto(t2, l, .7, 4.3, 1.5), busto(t3, r, -.6, 4.4, 1.7), busto(t4, c, -.7, 4.3, 1.5)],
                 latigos=[.5, t1, t3], temblores=[(0, 9, .05), (t2 + .14, 7, .05), (t4 + .14, 7, .05)])
        return e

    def s_hoy(sc, dur):
        w = Reloj(N, "hoy")
        t1, t2, t3 = w("quince"), w("barça") - .12, w("cinco")
        m, k, r, l, c = base(sc, "hoy", dur, 5, 15, pasos((0, -1), (t3, 5)), pasos((0, -1), (t1, 15)))
        premios(r, "champions", 15, t1 - .55, dur, cada=.05)
        premios(k, "champions", 5, t2 + .1, dur, cada=.08)
        caras(r, (t1, "grito"))
        caras(k, (t3, "grito"))
        e = m.e
        e.cifra(t1, t2 - .05, "15", "REAL MADRID", "morado")
        e.cifra(t3, 99, "5", "BARÇA", "rojo")
        e.planos([busto(0, r, -.6, 5.6, 2.1), toma(t1 - .05, (-2.9, 6.6, 3.4), (-2.6, 6.2, 3.8), (-.6, 0, 6.2), lente=22), busto(t2, k, .6, 5.2, 2.0)], latigos=[0, t2])
        return e

    def borra(sc, n, dur, quien, a, b, txt, col):
        """Las cuatro de la estrella se van de la columna a su flotador y la columna baja cuatro pisos."""
        w = Reloj(N, n)
        t0, t1, t2 = w("borro") + .1, w("cuatro"), w("una" if quien == "b" else "once")
        cl = baja(a, b, t1, t2 - .15)
        m, k, r, l, c = base(sc, n, dur, cl if quien == "b" else 5 - 4, cl if quien == "r" else 15,
                             *((cl, [(0, 15)]) if quien == "b" else ([(0, 1)], cl)), mes="picaro" if quien == "b" else None, cri="picaro" if quien == "r" else None)
        p, s, lado = (k, l, 1) if quien == "b" else (r, c, -1)
        premios(p, "champions", a, -1, dur, por=5, t1=[t1 + (t2 - .15 - t1) * i / 4 for i in range(4)] + [99] * (a - 4))
        premios(s, "champions", 4, t1 + .15, dur, por=2, cada=.16)
        caras(s, (t1, "grito"))
        caras(p, (t1, "sorpresa"), (t2, "triste"))
        e = m.e
        e.cifra(t1, t2 - .2, "-4", "LAS DE MESSI" if quien == "b" else "LAS DE CRISTIANO", "rojo")
        e.cifra(t2, 99, str(b), txt, col)
        e.fx("golpe", t0=t2, dur=.3)
        return m, e, p, s, lado, t1, t2, w

    def s_barca(sc, dur):
        m, e, p, s, lado, t1, t2, w = borra(sc, "barca", dur, "b", 5, 1, "BARÇA SIN MESSI", "amarillo")
        e.planos([busto(0, s, .7, 4.6, 1.7), toma(t1 - .1, (2.6, 8.2, 2.7), (2.4, 7.8, 2.6), (1.7, 0, 2.5), lente=24), busto(w("barça") - .05, p, .6, 5.0, 1.8), toma(t2 - .08, (1.6, 6.2, 1.9), (1.4, 5.8, 1.9), (1.2, 0, 1.75), lente=25)],
                 latigos=[0, t1 - .1], temblores=[(t1, int((t2 - t1) * 30), .03), (t2, 9, .05)])
        return e

    def s_madrid(sc, dur):
        m, e, p, s, lado, t1, t2, w = borra(sc, "madrid", dur, "r", 15, 11, "MADRID SIN CRISTIANO", "amarillo")
        e.planos([busto(0, s, -.7, 4.6, 1.7), toma(w("con") - .05, (-4.6, 5.6, 2.0), (-4.3, 5.3, 2.4), (-1.7, 0, 3.8), lente=21), toma(t1 - .1, (-2.2, 11.6, 4.6), (-2.0, 11.0, 4.5), (-1.5, 0, 4.1), lente=24), busto(w("quedan") - .1, p, -.6, 5.4, 2.1), toma(t2 - .08, (.6, 10.0, 4.6), (.3, 9.4, 4.6), (-.6, 0, 4.4), lente=24)],
                 latigos=[0, t1 - .1], temblores=[(t1, int((t2 - t1) * 30), .03), (t2, 9, .05)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2, t3 = w("milan") - .12, w("siete"), w("sigue") - .1
        m = inundacion(sc, "raro", dur, [(7, ROJ, "MILAN"), (11, MOR, "MADRID")], [(0, .5)], D, ("MILAN", "MADRID SIN CR7"), (ROJ, MOR), "laguna", TARDE, sep=2.2, col=(24, 130, 190))
        g, r = m.sobre("milan", 0, 11, cara="picaro"), m.sobre("raul_mad", 1, 12, cara="triste")
        c = balsa(m, "cr_mad", -3.05, 5, .6, cara="picaro")
        m.e.marcador(pasos((0, -1), (t2, 7)), [(0, 11)])
        premios(g, "champions", 7, t2 - .4, dur, por=4, cada=.05)
        premios(r, "champions", 11, -1, dur)
        caras(r, (t1, "sorpresa"), (t2 + .2, "picaro"), (t3, "grito"))
        caras(g, (t3, "triste"))
        caras(c, (t3, "feliz"))
        bota(r, t3, dur, .24)
        e = m.e
        e.cifra(t2, t3 - .05, "7", "MILAN", "rojo")
        e.cifra(t3, 99, "1º", "SIGUE PRIMERO", "amarillo")
        e.planos([busto(0, r, -.6, 5.4, 2.1), busto(t1, g, .6, 5.0, 2.0), toma(t2 - .1, (.5, 10.6, 4.6), (.2, 10.0, 4.6), (0, 0, 4.3), lente=24), busto(t3, r, .6, 5.4, 2.1)], latigos=[0, t1, t3])
        return e

    def s_cierre(sc, dur):
        """Koeman, de naranja como en Wembley: falta, cañonazo y copa."""
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("mil"), w("el") - .1, w("gol") + .12
        m = inundacion(sc, "cierre", dur, [(1, (250, 120, 24), "BARÇA")], [(0, .5)], D, ("BARÇA SIN MESSI", "MADRID SIN CR7"), F, "laguna", TARDE, col=(24, 130, 190))
        k = m.sobre("koeman_nar", 0, 11, cara="enfadado")
        l = balsa(m, "messi_bar", 2.5, 4, -.4, (90, 190, 250), cara="picaro")
        m.e.marcador([(0, 1)], [(0, 11)])
        z = k.pos(0).z
        b = pelota("falta", .2)
        key(b, 1, location=(-.16, .6, z + .2), rotation_euler=(0, 0, 0))
        key(b, fr(t3) - 1, location=(-.16, .6, z + .2), rotation_euler=(0, 0, 0))
        for i in range(1, 12):
            u = i / 11
            key(b, fr(t3) + i, location=(-.16 - 2.0 * u, .6 + 10 * u, z + .2 + 2.6 * u), rotation_euler=(-9 * u, 0, 5 * u))
        patea(k, t3 - .2, DER)
        premios(k, "champions", 1, t3 + .35, dur, s=.9)
        caras(k, (t3, "grito"), (t3 + .5, "feliz"))
        caras(l, (t3, "sorpresa"), (t3 + .5, "feliz"))
        humo((-.16, .7, z + .15), t3, n=8, r=.4, semilla=3)
        confeti_desde((1.6, 1.6, 0), 2.0, 3.4, 110, fr(t3 + .3), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, t2 - .05, "1992", "LA PRIMERA DEL BARÇA", "amarillo")
        e.cifra(t3 + .2, 99, "KOEMAN", "WEMBLEY, 1992", "naranja")
        e.fx("golpe", t0=t3, dur=.35)
        e.planos([busto(0, l, .6, 4.4, 1.5), toma(w("única") - .05, (-1.4, 6.2, 2.4), (-1.1, 5.8, 2.2), (.1, 0, 1.75), lente=25), cara(t1 - .05, k, .45, 1.5), toma(w("noventa") - .05, (1.5, 3.2, 1.15), (1.3, 3.0, 1.15), (0, 0, 1.55), lente=23), busto(t2, k, -.6, 4.6, 1.5), toma(t3 + .5, (.9, 6.4, 2.3), (.7, 6.0, 2.2), (.35, 0, 1.95), lente=25)],
                 latigos=[0, t1 - .05, t2], temblores=[(t3, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
