"""292 «Mundiales: ¿Messi solo o Cristiano + Neymar?»: dos puentes con una tabla por gol.
Guion: guiones/292_mundiales_messi_vs_cristiano_neymar.yaml. Messi 21; Cristiano 11 y Neymar 9: 20."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, MES, CRI, DOS = "292", .62, 21, 11, 20
    F, ETQ = (CEL, NAR), ("MESSI", "CRISTIANO + NEYMAR")

    def base(sc, n, dur, a, b, ca=None, cb=None, pareja=True, cn=None, **kk):
        m = puente(sc, n, dur, [(a, CEL), (b, NAR)], D, ETQ, F, "selva", sep=3.3, cada=1, marcas=5, final=22.4, ancho=2.3)
        l = m.anda("messi", 0, 3, **kk.get("l", {}))
        c = m.anda("cr", 1, 4, dx=.55 if pareja else 0, **kk.get("c", {}))
        y = m.anda("neymar_bra", 1, 8, dx=-.55, **(cn or {})) if pareja else None
        if ca or cb:
            m.e.marcador(ca or [(0, -1)], cb or [(0, -1)])
        return m, l, c, y

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = separa(w("messi") - .1, w("cristiano") - .1, w("neymar") - .1)
        m, l, c, y = base(sc, "gancho", dur, [(0, 2), (dur, 11)], [(0, 3), (dur, 11.5)])
        for p, x, t, t9, q in ((l, "MESSI", t1, t2, CEL), (c, "CRISTIANO", t2, t3, ROJ), (y, "NEYMAR", t3, 99, VER)):
            caras(p, (0, "picaro"), (t, "grito"))
            nombre(m.e, t + .05, t9 - .04, x, p, q)
        m.e.titulo("GOLES EN MUNDIALES: ¿MESSI", "O CRISTIANO + NEYMAR?")
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, l, -.45, 1.72)), (.5, pl(alta, m, 5, 8.6, 5.4), 1), (w("goles") - .05, pl(frente, c, -1, 5.0, 2.0, 1.1, -.5)), (t1, pl(busto, l, .6, 4.2), 1), (t2, pl(busto, c, -.6, 4.2), 1), (t3, pl(busto, y, .6, 4.2), 1)], [pl(alta, m, 8, 9.0, 5.8), pl(frente, l, 1, 4.6)], [(0, 9, .05)])

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t1, t2, t3 = w("once"), w("jugó") - .05, w("seis")
        cb = [(0, 0), (.1, 1), (t1 + .45, CRI), (99, CRI)]
        m, l, c, y = base(sc, "cris", dur, [(0, 0)], cb, None, [(0, -1), (t1 - .01, -1), (t1, 8), (t1 + .45, CRI), (99, CRI)], False)
        caras(c, (t1, "grito"), (t2, "picaro"))
        m.e.cifra(t1, t2 - .03, "11", "CRISTIANO", "rojo")
        m.e.cifra(t3, 99, "6 MUNDIALES", "DE 2006 A 2026", "blanco")
        return monta(m.e, [(0, pl(frente, c, -1, 4.5)), (t1, pl(alta, m, 10, 8.4, 5.4), 1), (t2, pl(busto, c, -.6, 4.1), 1)], [pl(busto, c, .6, 4.2), pl(frente, c, 1, 4.6)], [(t1 + .4, 8, .04)])

    def s_ney(sc, dur):
        w = Reloj(N, "ney")
        t1, t2 = w("nueve"), w("veinte")
        cb = [(0, CRI), (max(.05, t1 - .3), CRI), (t2 + .1, DOS), (99, DOS)]
        m, l, c, y = base(sc, "ney", dur, [(0, 0)], cb, None, [(0, CRI), (t1, CRI), (t2 + .1, DOS), (99, DOS)])
        caras(y, (t1, "grito"), (t2 + .3, "feliz"))
        caras(c, (0, "picaro"), (t2, "grito"))
        m.e.cifra(t1, t2 - .05, "+9", "NEYMAR", "verde")
        m.e.cifra(t2, 99, "20", "ENTRE LOS DOS", "amarillo")
        m.e.fx("golpe", t0=t2, dur=.35)
        return monta(m.e, [(0, pl(busto, y, .6, 4.2)), (t1 + .05, pl(frente, c, -1, 5.0, 2.0, 1.1, -.5), 1), (t2 - .05, pl(alta, m, 19, 8.6, 5.6), 1), (t2 + .9, pl(busto, c, -.6, 4.2))], [pl(busto, y, -.6, 4.1), pl(alta, m, 18, 9.0, 5.8)], [(t2 + .1, 10, .05)])

    def s_raro(sc, dur):
        """Messi, con una sola tabla; los otros, allá lejos."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("dos") - .05, w("messi") - .1, w("uno") - .05
        m, l, c, y = base(sc, "raro", dur, [(0, 0), (t3 - .1, 0), (t3 + .1, 1), (99, 1)], [(0, DOS)], pasos((0, -1), (t3, 1)), [(0, DOS)])
        caras(l, (0, "picaro"), (t2, "sorpresa"), (t3 + .2, "triste"))
        for p in (c, y):
            caras(p, (0, "picaro"), (t3, "feliz"))
        m.e.cifra(t1, t3 - .05, "2006 Y 2010", "SUS DOS PRIMEROS", "celeste")
        m.e.cifra(t3, 99, "1 GOL", "EN DOS MUNDIALES", "rojo")
        return monta(m.e, [(0, pl(busto, c, -.6, 4.2)), (t1, pl(frente, l, 1, 4.5), 1), (t3, pl(alta, m, 2, 7.0, 5.4), 1)], [pl(busto, l, -.6, 4.1), pl(alta, m, 19, 9.0, 5.8)], [(t3, 7, .03)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("veintiuno"), w("messi") - .08, w("un", 1)
        ca = [(0, 1), (.1, 3), (t1 - .15, 14), (t1 + .45, MES), (99, MES)]
        m, l, c, y = base(sc, "cierre", dur, ca, [(0, DOS)], [(0, -1), (t1 - .16, -1), (t1 - .15, 14), (t1 + .45, MES), (99, MES)], [(0, DOS)])
        caras(l, (0, "enfadado"), (t1, "grito"), (t2, "feliz"))
        for p in (c, y):
            caras(p, (0, "picaro"), (t1 + .3, "sorpresa"), (t3, "triste"))
        confeti_desde((1.65, MES * D + 1.0, 0), 2.0, 3.2, 130, fr(t1 + .4), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "¡21!", "MESSI SOLO", "celeste")
        m.e.cifra(t2, 99, "¡POR 1 GOL!", "21 CONTRA 20", "amarillo")
        m.e.fx("golpe", t0=t1 + .35, dur=.35)
        return monta(m.e, [(0, pl(frente, l, 1, 4.5)), (t1 - .02, pl(alta, m, 20, 8.6, 5.6), 1), (t2, pl(busto, l, .6, 4.1), 1), (t3 - .1, pl(toma, (.8, MES * D + 5.6, 3.2), (.5, MES * D + 5.0, 3.0), (0, MES * D - 1.4, 1.15), lente=25), 1)], [pl(busto, c, -.6, 4.2), pl(alta, m, 20, 8.2, 5.4)], [(t1 + .35, 12, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
