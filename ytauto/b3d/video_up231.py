"""231 «Goles de 2026: Messi, Cristiano o Lamine»: tres bolas de nieve, y aparece una cuarta.
Guion: guiones/231_goles_2026.yaml. Año natural 2026: Lamine 35 (30 + 5), Cristiano 35, Messi 41, Kane 56 y Balón de Oro."""
from . import duelo as du
from .duelo import bpy

BARCA, ESPANA, CRIS, MESSI_, KANE_ = 30, 5, 35, 41, 56

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, GRA_ = "231", (164, 22, 60)

    def base(sc, n, dur, ls, cols, etq=("LAMINE", "CRISTIANO"), ca=None, cb=None, F=(AZU, NAR), **k):
        k.setdefault("k", .03)
        m = nieve(sc, n, dur, ls, etq, F, cols, **k)
        if ca:
            m.e.marcador(ca, cb)
        return m

    def ancha(t, m, d=9.6, z=2.8, mz=2.1, x=0.0, lente=26):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), sigue=m.centro, lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        m = base(sc, "gancho", dur, [[(0, 3), (dur, 22)]] * 3, (CEL, ROJ, GRA_), sep=2.35)
        a, b, c = m.monta("messi_mia", 0, 1), m.monta("cr_nas", 1, 4), m.monta("lamine_bar", 2, 2)
        caras(a, (0, "picaro"), (w("messi"), "grito"))
        caras(b, (0, "enfadado"), (w("cristiano"), "picaro"))
        caras(c, (0, "feliz"), (w("lamine"), "grito"))
        e = m.e
        e.titulo("¿QUIÉN METIÓ MÁS", "GOLES EN 2026?")
        t = [w("messi") - .1, w("cristiano") - .08, w("lamine") - .15]
        for p, x, y, tx, col in ((a, t[0], t[1], "MESSI", (236, 110, 160)), (b, t[1], t[2], "CRISTIANO", NAR), (c, t[2], 99, "LAMINE", GRA_)):
            nombre(e, x + .06, y - .05, tx, p, col)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, b, -.45, 1.84), carrera(.55, a, 1, 1.4, .9), rodando(1.1, b, 1, -.6, 4.2, .7), carrera(1.62, c, -1, 1.4, .9), busto(t[0], a, .7), busto(t[1], b, .4), busto(t[2], c, -.7)], latigos=[.55, 1.1, 1.62] + t, temblores=[(0, 9, .05)])
        return e

    def s_lamine(sc, dur):
        w = Reloj(N, "lamine")
        t0, t1, t2, t3 = w("diecinueve"), w("treinta"), w("cinco"), w("treinta", 2)
        cl = [(0, 1), (t1, 16), (t1 + .5, BARCA), (t2, BARCA), (t2 + .4, BARCA + ESPANA)]
        m = base(sc, "lamine", dur, [cl], (GRA_,), ca=[(0, 0)] + cl[1:], cb=[(0, -1)])
        a, b = m.monta("lamine_bar", 0, 2, t1=t2), m.monta("lamine", 0, 3, t0=t2)
        humo((m.xs[0], m.yt(t2) + .4, 2 * m.rad[0](t2)), t2 - .1, r=.8, semilla=5)
        caras(a, (0, "feliz"), (t1, "grito"))
        caras(b, (0, "grito"), (t3, "feliz"))
        e = m.e
        e.cifra(t0, t1 - .1, "19 AÑOS", "", "blanco")
        e.cifra(t1, t2 - .05, str(BARCA), "CON EL BARÇA", "rojo")
        e.cifra(t2, t3 - .05, f"+{ESPANA}", "CON ESPAÑA", "amarillo")
        e.cifra(t3, 99, str(BARCA + ESPANA), "LAMINE", "rojo")
        e.planos([busto(0, a, .7, 4.2), busto(t1 - .1, a, -.7, 5.2, 1.3), busto(t2 - .05, b, .6, 4.4), ancha(t3 - .1, m, 8.4, 2.6, 2.4)], latigos=[0, t2 - .05, t3 - .1])
        return e

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t0, t1, t2 = w("cuarenta"), w("también"), w("empate")
        cl = [(0, 1), (t1, 18), (t1 + .7, CRIS)]
        m = base(sc, "cris", dur, [[(0, 35)], cl], (GRA_, NAR), ca=[(0, 35)], cb=[(0, 0)] + cl[1:])
        l, c = m.monta("lamine", 0, 2), m.monta("cr_nas", 1, 4)
        caras(l, (0, "picaro"), (t1 + .5, "sorpresa"))
        caras(c, (0, "enfadado"), (t1, "grito"), (t2 + .6, "picaro"))
        e = m.e
        e.cifra(t0, t1 - .1, "41 AÑOS", "", "blanco")
        e.cifra(t1, t2 - .1, str(CRIS), "CRISTIANO", "naranja")
        e.cifra(t2, 99, "¡EMPATE!", "19 AÑOS CONTRA 41", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([busto(0, c, -.7, 4.2), rodando(t1 - .1, c, -1, -1.2), ancha(w("y", 2) - .05, m, 9.6, 2.7, 2.5), carrera(t2 - .1, c, -1), busto(w("uno", 2) - .1, l, .6, 4.2), ancha(w("dobla") - .15, m, 9.2, 2.7, 2.5)], latigos=[0, w("uno", 2) - .1, w("dobla") - .15], temblores=[(t2, 9, .06)])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t0, t1, t2 = w("treinta"), w("cuarenta"), w("pasa")
        cl = [(0, 1), (t1 - .2, 24), (t1 + .5, MESSI_)]
        m = base(sc, "messi", dur, [[(0, 35)], cl, [(0, 35)]], (GRA_, CEL, NAR), ("LOS OTROS DOS", "MESSI"), [(0, 35)], [(0, 0)] + cl[1:], sep=2.95, F=(AZU, CEL))
        l, a, c = m.monta("lamine", 0, 2), m.monta("messi_mia", 1, 1), m.monta("cr_nas", 2, 4)
        caras(a, (0, "picaro"), (t1, "grito"))
        for p in (l, c):
            caras(p, (0, "picaro"), (t1 + .2, "sorpresa"))
        manos_cabeza(l, fr(t2 + .1))
        e = m.e
        e.cifra(t0, t1 - .1, "39 AÑOS", "", "blanco")
        e.cifra(t1, t2 - .15, str(MESSI_), "MESSI", "celeste")
        e.cifra(t2 - .1, 99, "¡A LOS DOS!", f"{MESSI_} CONTRA 35", "amarillo")
        e.fx("golpe", t0=t1 + .45, dur=.35)
        e.planos([busto(0, a, .6, 4.2), rodando(t1 - .15, a, 1), carrera(w("los") - .1, l, 1), ancha(w("dos") - .1, m, 11.4, 3.0, 3.0)], latigos=[0, t1 - .15, w("los") - .1], temblores=[(t1 + .45, 9, .06)])
        return e

    def s_raro(sc, dur):
        """Los tres se miran: algo enorme les hace sombra por detrás."""
        w = Reloj(N, "raro")
        t1 = w("ninguno")
        m = base(sc, "raro", dur, [[(0, 35)], [(0, 41)], [(0, 35)]], (GRA_, CEL, NAR), sep=2.95)
        ps = [m.monta("lamine", 0, 2), m.monta("messi_mia", 1, 1), m.monta("cr_nas", 2, 4)]
        for p, x in zip(ps, ("feliz", "picaro", "enfadado")):
            caras(p, (0, x), (t1 - .1, "sorpresa"), (t1 + .7, "triste"))
        e = m.e
        e.cifra(t1, 99, "¡NINGUNO!", "", "rojo")
        e.fx("golpe", t0=t1, dur=.35)
        e.planos([ancha(0, m, 11.0, 3.0, 2.9), busto(w("raro") - .1, ps[1], .6, 4.0), ancha(t1 - .1, m, 10.4, 3.4, 2.9)], latigos=[w("raro") - .1, t1 - .1], temblores=[(t1, 9, .06)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("cincuenta"), w("balón")
        cl = [(0, 41), (t1 - .1, 44), (t1 + .5, KANE_)]
        m = base(sc, "cierre", dur, [[(0, 41)], cl], (CEL, ROJ), ("MESSI", "HARRY KANE"), [(0, 41)], [(0, 0), (t1 - .2, 30), (t1 + .5, KANE_)], parada=t2 - .1, F=(CEL, ROJ))
        a, k = m.monta("messi_mia", 0, 1), m.monta("kane", 1, 6)
        caras(a, (0, "enfadado"), (t1, "sorpresa"), (t2 + .8, "triste"))
        caras(k, (0, "picaro"), (t1, "grito"), (t2, "feliz"))
        bota(k, t2 + .2, dur, .24)
        premios(k, "balon", 1, t2 - .05, dur, s=1.7, sube=.1)
        confeti_desde((m.xs[1], m.yt(dur) + 1.6, 4.2), 2.0, 3.0, 130, fr(t2), fr(dur) + 20, 21)
        e = m.e
        nombre(e, w("harry"), t1 - .1, "HARRY KANE", k, ROJ)
        e.cifra(t1, t2 - .15, str(KANE_), "HARRY KANE", "rojo")
        e.cifra(t2, 99, "BALÓN DE ORO", "", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([busto(0, k, -.7, 4.2), rodando(t1 - .1, k, -1, -1.9), carrera(w("seis") + .1, k, -1), busto(t2 - .1, k, -.6, 5.6, 1.95)], latigos=[0, w("seis") + .1, t2 - .1], temblores=[(t1 + .45, 9, .05), (t2, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
