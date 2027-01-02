"""285 «¿Qué equipo ha sufrido más a Messi y Cristiano?»: bolas de nieve que crecen con cada gol encajado.
Guion: guiones/285_equipo_que_mas_sufrio.yaml. Getafe 44 (21 de Messi y 23 de Cristiano), Atlético 57 (32 y 25) y Sevilla 65 (38 y 27)."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N = "285"
    TRES = (("GETAFE", AZU), ("ATLÉTICO", ROJ), ("SEVILLA", NEG))
    T = (44, 57, 65)

    def base(sc, n, dur, ls, cols, cont=None, k=.019, **kk):
        m = nieve(sc, n, dur, ls, ("", ""), (CEL, ROJ), cols, k=k, **kk)
        if cont:
            m.e.contadores([(x, cl, c, 99) for (x, c), cl in zip(TRES, cont)])
        return m

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = separa(w("messi") - .1, w("cristiano") - .1, w("sumamos") - .1)
        m = base(sc, "gancho", dur, [[(0, 10), (dur, 38)], [(0, 14), (dur, 60)], [(0, 8), (dur, 30)]], (CEL, NEG, ROJ), sep=2.7)
        l, s, c = m.monta("messi", 0, 3, cara="picaro"), m.monta("sevilla", 1, 7, cara="sorpresa"), m.monta("cr", 2, 4, cara="picaro")
        caras(l, (t1, "grito"), (t3, "feliz"))
        caras(c, (t2, "grito"), (t3, "feliz"))
        caras(s, (t1, "triste"), (t3, "sorpresa"))
        m.e.titulo("¿QUÉ EQUIPO HA SUFRIDO", "MÁS A LOS DOS?")
        nombre(m.e, t1 + .05, t2 - .04, "MESSI", l, CEL)
        nombre(m.e, t2 + .05, t3 - .04, "CRISTIANO", c, ROJ)
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, s, -.45, 1.84)), (.5, pl(bolas, m, 10.2, 2.4, 2.2), 1), (w("sufrido"), pl(busto, s, .6, 4.3)), (t1, pl(busto, l, .6, 4.2), 1), (t2, pl(busto, c, -.6, 4.3), 1), (t3, pl(bolas, m, 10.4, 2.0, 2.5), 1), (w("dos") - .1, pl(rodando, s, 1))], [pl(carrera, l, 1), pl(bolas, m, 10.0, 2.6, 2.4)], [(0, 9, .05)])

    def crece(sc, n, dur, j, t, k=.03):
        """La bola del club j crece hasta sus goles; a su lado, las de antes."""
        cl = [[(0, T[i])] for i in range(j)] + [[(0, 6), (t - .3, 14), (t + .6, T[j]), (99, T[j])]]
        co = [[(0, T[i])] for i in range(j)] + [[(0, -1), (t - .01, -1), (t, 18), (t + .6, T[j]), (99, T[j])]] + [[(0, -1)]] * (2 - j)
        m = base(sc, n, dur, cl, tuple(c for _, c in TRES[:j + 1]), co, .019)
        ps = [m.monta(q, i, 5 + i, cara="triste") for i, q in enumerate(("getafe", "atleti", "sevilla")[:j + 1])]
        caras(ps[j], (t, "sorpresa"))
        return m, ps

    def s_getafe(sc, dur):
        w = Reloj(N, "getafe")
        t, t2 = w("cuarenta"), w("pobrecillo") - .08
        m, (g,) = crece(sc, "getafe", dur, 0, t)
        caras(g, (t2, "triste"))
        m.e.cifra(t, t2 - .05, "44", "GOLES AL GETAFE", "celeste")
        m.e.cifra(t2, 99, "21 + 23", "DE MESSI Y DE CRISTIANO", "blanco")
        return monta(m.e, [(0, pl(busto, g, .6, 4.3)), (t - .05, pl(toma, (.9, 7.8, 1.9), (.7, 7.2, 1.8), (0, 0, 1.95), sigue=m.centro, lente=25), 1), (t2, pl(busto, g, -.6, 4.1, 1.5), 1)], [pl(rodando, g, 1, -.9), pl(busto, g, .5, 4.2)], [(t + .2, 12, .04)])

    def s_atleti(sc, dur):
        w = Reloj(N, "atleti")
        t, t2, t3 = w("cincuenta"), w("treinta"), w("veinticinco")
        m, (g, a) = crece(sc, "atleti", dur, 1, t)
        caras(g, (t + .2, "feliz"))
        caras(a, (t2, "triste"), (t3, "sorpresa"))
        m.e.cifra(t, t2 - .05, "57", "GOLES AL ATLÉTICO", "rojo")
        m.e.cifra(t2, t3 - .05, "32", "DE MESSI", "celeste")
        m.e.cifra(t3, 99, "25", "DE CRISTIANO", "rojo")
        return monta(m.e, [(0, pl(busto, a, -.6, 4.3)), (t - .05, pl(bolas, m, 9.0, 2.2, 2.0), 1), (t2 - .05, pl(busto, a, .6, 4.1, 1.5), 1), (t3 - .05, pl(busto, a, -.6, 3.9, 1.5), 1)], [pl(carrera, a, -1, 1.3, .6), pl(bolas, m, 9.4, 2.4, 2.1)], [(t + .2, 14, .04)])

    def s_sevilla(sc, dur):
        w = Reloj(N, "sevilla")
        t = w("sesenta")
        m, (g, a, s) = crece(sc, "sevilla", dur, 2, t)
        for p in (g, a):
            caras(p, (t + .2, "feliz"))
        m.e.cifra(t, 99, "¡65!", "GOLES AL SEVILLA", "amarillo")
        m.e.fx("golpe", t0=t + .5, dur=.35)
        return monta(m.e, [(0, pl(busto, s, -.6, 4.3)), (t - .1, pl(bolas, m, 11.0, 2.4, 2.1), 1), (t + 1.0, pl(busto, s, .6, 4.1, 1.5))], [pl(carrera, s, -1), pl(bolas, m, 10.6, 2.6, 2.2)], [(t + .2, 20, .05)])

    def s_raro(sc, dur):
        """Messi y Cristiano, cada uno con su bola, señalan al mismo."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("víctima") - .1, w("messi") - .1, w("también") - .1
        m = base(sc, "raro", dur, [[(0, 38)], [(0, 65)], [(0, 27)]], (CEL, NEG, ROJ), None, .016, sep=2.9)
        l, s, c = m.monta("messi", 0, 3, cara="picaro"), m.monta("sevilla", 1, 7, cara="triste"), m.monta("cr", 2, 4, cara="picaro")
        m.e.meta["nombres"] = ["DE MESSI", "DE CRISTIANO"]
        m.e.marcador([(0, -1)], [(0, -1)])
        caras(l, (t2, "grito"), (t3, "feliz"))
        caras(c, (t3, "grito"))
        caras(s, (t1, "sorpresa"), (t3 + .3, "triste"))
        m.e.cifra(t1, t2 - .05, "SU VÍCTIMA", "FAVORITA", "blanco")
        m.e.cifra(t2, t3 - .05, "DE MESSI", "", "celeste")
        m.e.cifra(t3, 99, "Y DE CRISTIANO", "DE LOS DOS, EL SEVILLA", "amarillo")
        return monta(m.e, [(0, pl(busto, s, .6, 4.3)), (w("raro") - .2, pl(bolas, m, 10.0, 2.2, 2.0)), (t1, pl(busto, s, -.6, 4.0, 1.5), 1), (t2, pl(busto, l, .6, 4.1, 1.5), 1), (t3, pl(busto, c, -.6, 4.2, 1.5), 1)], [pl(bolas, m, 10.2, 2.4, 2.1), pl(carrera, l, 1)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("treinta"), w("veintisiete"), w("tu") - .28
        a, b = [(0, 8), (t1 - .1, 10), (t1 + .5, 38), (99, 38)], [(0, 8), (t2 - .1, 10), (t2 + .5, 27), (99, 27)]
        m = base(sc, "cierre", dur, [a, b], (CEL, ROJ), None, .034, sep=3.3)
        m.e.meta["nombres"] = ["GOLES DE MESSI", "GOLES DE CRISTIANO"]
        m.e.marcador([(0, -1), (t1 - .01, -1), (t1, 14), (t1 + .5, 38), (99, 38)], [(0, -1), (t2 - .01, -1), (t2, 12), (t2 + .5, 27), (99, 27)])
        l, c = m.monta("messi", 0, 3, cara="picaro"), m.monta("cr", 1, 4, cara="picaro")
        caras(l, (t1, "grito"), (t1 + .6, "feliz"))
        caras(c, (t2, "grito"), (t2 + .6, "picaro"))
        m.e.cifra(t1, t2 - .05, "38", "DE MESSI AL SEVILLA", "celeste")
        m.e.cifra(t2, t3 - .05, "27", "DE CRISTIANO AL SEVILLA", "rojo")
        m.e.cifra(t3, 99, "¿Y AL TUYO?", "DÍMELO ABAJO", "amarillo")
        m.e.fx("golpe", t0=t1, dur=.3)
        return monta(m.e, [(0, pl(busto, l, .6, 4.2, 1.5)), (t1 + .4, pl(bolas, m, 9.4, 2.4, 2.2)), (t2 - .05, pl(busto, c, -.6, 4.2, 1.5), 1), (t3, pl(bolas, m, 9.0, 2.2, 2.1), 1), (t3 + .8, pl(carrera, l, 1))], [pl(busto, c, .6, 4.1, 1.5), pl(bolas, m, 9.4, 2.4, 2.2)], [(t1, 9, .05), (t2, 9, .05)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
