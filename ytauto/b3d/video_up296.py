"""296 «Títulos: ¿Messi solo o Pelé + Maradona?»: dos tubos que se llenan de copas.
Guion: guiones/296_titulos_messi_vs_pele_maradona.yaml. Pelé 29 y Maradona 11: 40. Messi, 46 (35 con el Barcelona)."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, MES, PEL, DOS, BAR = "296", .2, 46, 29, 40, 35

    def base(sc, n, dur, a, b, ca=None, cb=None):
        m = tubos(sc, n, dur, [(a, CEL), (b, VER)], D, ("MESSI", "PELÉ + MARADONA"), (CEL, VER), (120, 44, 90), sep=2.4, alto=13.2, marcas=10, pieza="copa")
        if ca or cb:
            m.e.marcador(ca or [(0, -1)], cb or [(0, -1)])
        return m

    def los_dos(t, v, d=9.6, lado=.6, dz=.8, mz=.3):
        z = .34 + v * D
        return toma(t, (lado, d, z + dz), (lado * .6, d - .6, z + dz), (0, 0, z + mz), lente=25)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = separa(w("messi") - .1, w("pelé") - .1, w("maradona") - .1, m=.5)
        m = base(sc, "gancho", dur, [(0, 3), (dur, 22)], [(0, 4), (t2, 12), (dur, 21)])
        l = m.encima("messi", 0, 3, cara="picaro")
        p, d = relevo(m, 1, ("pele", "maradona"), (t3 + .08,), dur, 5, "enfadado")
        caras(l, (t1, "grito"), (t2 + .3, "picaro"))
        caras(p, (t2, "grito"))
        caras(d, (t3, "grito"))
        m.e.titulo("TÍTULOS: ¿MESSI SOLO", "O PELÉ + MARADONA?")
        for q, x, t, t9, c in ((l, "MESSI", t1, t2, CEL), (p, "PELÉ", t2, t3, VER), (d, "MARADONA", t3 + .1, 99, CEL)):
            nombre(m.e, t + .05, t9 - .04, x, q, c)
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, l, -.45, 1.74)), (.5, pl(toma, (.6, 9.6, 2.6), (.3, 9.0, 3.2), (0, 0, 2.4), (0, 0, 3.2), lente=25), 1), (t1, pl(busto, l, .6, 4.2), 1), (t2, pl(busto, p, -.6, 4.2), 1), (t3, pl(busto, d, .6, 4.1, 1.45), 1)], [pl(arriba, m, 0, 9.0, 1.6, .5, .3, x=0), pl(subiendo, l, 1)], [(0, 9, .05)])

    def s_pele(sc, dur):
        w = Reloj(N, "pele")
        t1, t2, t3 = w("veintinueve"), w("tres") - .1, w("mundiales")
        cb = [(0, 2), (t1 - .2, 10), (t1 + .5, PEL), (99, PEL)]
        m = base(sc, "pele", dur, [(0, 0)], cb, None, [(0, -1), (t1 - .21, -1), (t1 - .2, 10)] + cb[2:])
        p = m.encima("pele", 1, 5, cara="grito")
        caras(p, (t1 + .5, "feliz"), (t2, "picaro"), (t3, "feliz"))
        premios(p, "mundial", 3, t2, dur)
        m.e.cifra(t1, t2 - .05, "29", "TÍTULOS DE PELÉ", "verde")
        m.e.cifra(t3, 99, "3 MUNDIALES", "1958, 1962 Y 1970", "amarillo")
        return monta(m.e, [(0, pl(busto, p, -.6, 4.2)), (t1, pl(arriba, m, 1, 8.2, 1.3, -.6, .35), 1), (t2, pl(busto, p, .6, 4.6, 1.8), 1)], [pl(busto, p, -.5, 4.4, 1.75), pl(subiendo, p, -1)], [(t1 + .4, 8, .05)])

    def s_mara(sc, dur):
        w = Reloj(N, "mara")
        t1, t2 = w("once"), w("cuarenta")
        cb = [(0, PEL), (t1 - .1, PEL), (t1 + .5, DOS), (99, DOS)]
        m = base(sc, "mara", dur, [(0, 0)], cb, None, cb)
        d = m.encima("maradona", 1, 6, cara="grito")
        caras(d, (t1 + .5, "feliz"), (t2, "grito"))
        m.e.cifra(t1, t2 - .05, "+11", "MARADONA", "celeste")
        m.e.cifra(t2, 99, "40", "ENTRE LOS DOS", "amarillo")
        m.e.fx("golpe", t0=t2, dur=.35)
        return monta(m.e, [(0, pl(busto, d, -.6, 4.1, 1.45)), (t1 - .05, pl(arriba, m, 1, 8.2, 1.3, -.6, .35), 1), (t2, pl(toma, (.8, 11.5, 2.6), (.6, 10.8, 3.2), (0, 0, 5.0), (0, 0, 5.6), lente=18), 1)], [pl(busto, d, .6, 4.1, 1.45)], [(t2 + .1, 10, .05)])

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2, t3 = w("messi") - .1, w("barça") - .1, w("treinta")
        ca = [(0, 4), (t3 - .2, 18), (t3 + .5, BAR), (99, BAR)]
        m = base(sc, "raro", dur, ca, [(0, DOS)], [(0, -1), (t3 - .21, -1), (t3 - .2, 18)] + ca[2:], [(0, DOS)])
        l, d = m.encima("messi_bar", 0, 3, cara="picaro"), m.encima("maradona", 1, 6, cara="picaro")
        caras(l, (t2, "feliz"), (t3, "grito"))
        caras(d, (t3 + .2, "sorpresa"))
        nombre(m.e, t1 + .05, t3 - .05, "MESSI, EN EL BARÇA", l, GRB)
        m.e.cifra(t3, 99, "35", "SOLO CON EL BARÇA", "rojo")
        return monta(m.e, [(0, pl(busto, d, -.6, 4.1, 1.45)), (t1, pl(busto, l, .6, 4.2), 1), (t3 - .05, pl(arriba, m, 0, 8.6, 1.4, .6, .35, x=.3), 1)], [pl(subiendo, l, 1), pl(busto, l, -.5, 4.1, 1.5)], [(t3 + .4, 8, .05)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("cuarenta"), w("les") - .05, w("dos") - .05
        ca = [(0, BAR), (t1 - .05, BAR), (t1 + .6, MES), (99, MES)]
        m = base(sc, "cierre", dur, ca, [(0, DOS)], ca, [(0, DOS)])
        l = m.encima("messi", 0, 3, cara="enfadado")
        p, d = m.encima("pele", 1, 5, cara="picaro", dx=.34), m.encima("maradona", 1, 6, cara="picaro", dx=-.34)
        caras(l, (t1, "grito"), (t2, "feliz"))
        for q in (p, d):
            caras(q, (t1 + .4, "sorpresa"), (t3 + .2, "triste"))
        bota(l, t2, dur, .24)
        confeti_desde((1.2, 1.4, .34 + MES * D + .4), 1.8, 3.0, 120, fr(t1 + .6), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "46", "TÍTULOS DE MESSI", "celeste")
        m.e.cifra(t2, 99, "¡LES GANA!", "46 CONTRA 40", "amarillo")
        m.e.fx("golpe", t0=t1 + .5, dur=.35)
        return monta(m.e, [(0, pl(busto, l, .6, 4.2)), (t1 + .05, pl(los_dos, 43, 9.0, .5, 1.1, .85), 1), (t2, pl(busto, l, -.6, 4.1, 1.5), 1), (t3, pl(los_dos, 43, 8.6, .5, 1.1, .85))], [pl(arriba, m, 1, 7.6, 1.4, -.5, .5), pl(busto, l, .6, 4.0, 1.5)], [(t1 + .5, 12, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
