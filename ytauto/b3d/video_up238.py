"""238 «Cristiano antes de los 30 contra Cristiano después»: dos bolas de nieve; cada gol las hace crecer.
Guion: guiones/238_cristiano_antes_despues.yaml. 463 goles hasta el 5-feb-2015; desde entonces, 529 (992 al cerrar 2026)."""
from . import duelo as du
from .duelo import bpy

ANTES, DESPUES = 463, 529

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    F, ETQ, N = (ROJ, AMA), ("ANTES DE LOS 30", "DESPUÉS"), "238"
    SPO = lambda: tinte(CR7("cr7" if "cr7_codoL" not in bpy.data.objects else "cr7s"), (0, 134, 82), (24, 24, 30), (0, 134, 82), BLA)

    def base(sc, n, dur, ls, cols=(ROJ, NAR), ca=None, cb=None, **k):
        m = nieve(sc, n, dur, ls, ETQ, F, cols, r0=.42, k=.0036, **k)
        if ca:
            m.e.marcador(ca, cb)
        return m

    def ancha(t, m, d=9.6, z=2.8, mz=2.1, x=0.0, lente=26):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), sigue=m.centro, lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        m = base(sc, "gancho", dur, [[(0, 60), (dur, 330)], [(0, 60), (dur, 330)]])
        a, b = m.monta("cr_utd", 0, 1), m.monta("cr_nas", 1, 4)
        caras(a, (0, "feliz"), (w("antes"), "grito"))
        caras(b, (0, "enfadado"), (w("después"), "picaro"))
        e = m.e
        e.titulo("¿CUÁNDO METIÓ MÁS", "CRISTIANO?")
        t1, t2 = w("antes"), w("después") - .35
        nombre(e, t1, t2 - .05, "ANTES DE LOS 30", a, ROJ)
        nombre(e, t2 + .05, 99, "DESPUÉS", b, NAR)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, b, -.45, 1.84), carrera(.6, a, 1, 1.4, .8), rodando(1.2, b, -1, -1.0, 4.4, .5), busto(t1 - .1, a, .8), busto(t2, b, -.8)], latigos=[.6, 1.2, t1 - .1, t2], temblores=[(0, 9, .05)])
        return e

    def s_joven(sc, dur):
        """Tres camisetas en trece temporadas: la bola no para de crecer."""
        w = Reloj(N, "joven")
        t = [w("trece"), w("sporting"), w("united"), w("madrid"), w("cuatrocientos")]
        cl = [(0, 4), (t[1], 6), (t[2], 60), (t[3], 220), (t[4] + .7, ANTES), (dur, ANTES)]
        m = base(sc, "joven", dur, [cl], (ROJ,), [(0, 0)] + cl[1:], [(0, -1)])
        ps = [m.monta(SPO, 0, 1, t1=t[2], alto=1.8), m.monta("cr_utd", 0, 2, t0=t[2], t1=t[3]), m.monta("cr_mad", 0, 3, t0=t[3])]
        for x in t[2:4]:
            humo((m.xs[0], m.yt(x) + .4, 2 * m.rad[0](x)), x - .1, r=.9, semilla=int(x * 9))
        caras(ps[0], (0, "feliz"))
        caras(ps[1], (0, "picaro"))
        caras(ps[2], (0, "grito"), (t[4] + .8, "feliz"))
        e = m.e
        e.cifra(t[0], t[1] - .05, "13", "TEMPORADAS", "blanco")
        for x, y, tx in ((t[1], t[2], "SPORTING"), (t[2], t[3], "UNITED"), (t[3], t[4], "REAL MADRID")):
            e.cifra(x, y - .05, tx, "", "blanco")
        e.cifra(t[4], 99, "{}", "GOLES", "rojo", [(t[4], 400), (t[4] + .7, ANTES)])
        e.planos([dict(busto(0, ps[0], .8, 4.6), fin=2.633), cara(t[0] - .05, ps[0], -.45), rodando(t[1] - .05, ps[0], 1, -.35, 4.2, .5), busto(t[2] - .05, ps[1], -.7, 4.6), busto(t[3] - .05, ps[2], .7, 4.6), rodando(t[4], ps[2], -1, -1.8, 4.8, .3), ancha(w("sesenta"), m, 9.8, 3.0, 3.3)],
                 latigos=[t[2] - .05, t[3] - .05, t[4]])
        return e

    def s_viejo(sc, dur):
        w = Reloj(N, "viejo")
        t = [w("cero"), w("madrid"), w("juventus"), w("united")]
        cl = [(0, 0), (t[1] - .2, 4), (t[2], 110), (t[3], 220), (dur, 250)]
        m = base(sc, "viejo", dur, [[(0, ANTES)], cl], (ROJ, NAR), [(0, ANTES)], cl)
        a = m.monta("cr_utd", 0, 1)
        ps = [m.monta("cr_mad", 1, 2, t1=t[2]), m.monta("cr_juv", 1, 3, t0=t[2], t1=t[3]), m.monta("cr_utd", 1, 5, t0=t[3])]
        for x in t[2:4]:
            humo((m.xs[1], m.yt(x) + .4, 2 * m.rad[1](x)), x - .1, r=.8, semilla=int(x * 9))
        caras(a, (0, "picaro"))
        caras(ps[0], (0, "sorpresa"), (t[1] - .3, "enfadado"))
        caras(ps[1], (0, "grito"))
        caras(ps[2], (0, "grito"))
        e = m.e
        e.cifra(t[0], t[1] - .1, "0", "OTRA VEZ, CON 30 AÑOS", "naranja")
        for x, y, tx in ((t[1], t[2], "MÁS MADRID"), (t[2], t[3], "JUVENTUS"), (t[3], 99, "UNITED OTRA VEZ")):
            e.cifra(x, y - .05, tx, "", "blanco")
        e.planos([ancha(0, m, 10.2, 2.8, 3.0), dict(busto(t[0] - .25, ps[0], -.7, 4.4), fin=3.133), carrera(w("años") - .05, ps[0], -1, 1.5, 1.5, 3.9, 5.0), cara(t[1] - .12, ps[0], .45), busto(t[2] - .05, ps[1], .7, 4.6), ancha(t[3] - .05, m, 10.2, 2.8, 3.0)], latigos=[t[0] - .25, t[2] - .05, t[3] - .05])
        return e

    def s_empate(sc, dur):
        w = Reloj(N, "empate")
        t = [w("arabia"), w("cuatrocientos"), w("cuatrocientos", 2), w("empatados")]
        cl = [(0, 250), (t[1], 330), (t[1] + .5, 400), (t[2], 410), (t[3] - .1, ANTES), (dur, ANTES)]
        m = base(sc, "empate", dur, [[(0, ANTES)], cl], (ROJ, NAR), [(0, ANTES)], cl)
        a, b = m.monta("cr_utd", 0, 1), m.monta("cr_nas", 1, 4)
        caras(a, (0, "picaro"), (t[1], "sorpresa"), (t[3], "enfadado"))
        caras(b, (0, "enfadado"), (t[1], "grito"), (t[3], "picaro"))
        e = m.e
        e.cifra(t[0], t[1] - .1, "ARABIA", "", "naranja")
        e.cifra(t[1], t[2] - .05, "400", "", "blanco")
        e.cifra(t[2], t[3] - .05, "463", "", "blanco")
        e.cifra(t[3], 99, "¡EMPATE!", "463 A 463", "amarillo")
        e.fx("golpe", t0=t[3], dur=.35)
        e.planos([busto(0, b, -.7, 4.4), rodando(t[1] - .1, b, -1), carrera(t[2] - .07, a, 1), carrera(w("sesenta") + .25, b, -1), cara(w("tres") - .05, b, -.45), ancha(t[3] - .1, m, 10.0, 3.0, 3.0)], latigos=[t[1] - .1, t[2] - .07, w("sesenta") + .25, t[3] - .1], temblores=[(t[3], 10, .07)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t2, t3 = w("dos"), w("tres")
        m = base(sc, "raro", dur, [[(0, ANTES)], [(0, ANTES)]])
        a, b = m.monta("cr_utd", 0, 1), m.monta("cr_nas", 1, 4)
        premios(a, "champions", 2, t2 - .15, dur, s=.9, paso=.62)
        premios(b, "champions", 3, t3 - .1, dur, s=.9, paso=.62)
        caras(a, (0, "enfadado"), (w("joven"), "feliz"), (t3, "sorpresa"))
        caras(b, (0, "picaro"), (t3, "grito"))
        e = m.e
        e.cifra(t2, w("el", 2) - .05, "2", "CHAMPIONS, EL JOVEN", "rojo")
        e.cifra(t3, 99, "¡3!", "CHAMPIONS, EL VIEJO", "naranja")
        e.fx("golpe", t0=t3, dur=.35)
        e.planos([ancha(0, m, 10.4, 3.0, 2.9), busto(w("joven") - .2, a, .7, 4.8, 1.75), busto(w("el", 2) - .05, b, -.7, 4.8, 1.75)], latigos=[w("joven") - .2, w("el", 2) - .05], temblores=[(t3, 9, .06)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("cuatrocientos"), w("después"), w("quinientos")
        cl = [(0, ANTES), (t2, ANTES), (t3 + .7, DESPUES), (dur, DESPUES)]
        m = base(sc, "cierre", dur, [[(0, ANTES)], cl], (ROJ, NAR), [(0, ANTES)], cl, parada=t3 + 1.0)
        a, b = m.monta("cr_utd", 0, 1), m.monta("cr_nas", 1, 4)
        caras(a, (0, "picaro"), (t3, "sorpresa"))
        caras(b, (0, "enfadado"), (t2, "grito"), (t3 + .9, "feliz"))
        manos_cabeza(a, fr(t3 + 1.15))
        bota(b, t3 + 1.2, dur, .24)
        confeti_desde((m.xs[1], m.yt(dur) + 1.6, 3.6), 2.0, 3.0, 130, fr(t3 + .7), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, t2 - .1, "463", "ANTES DE LOS 30", "rojo")
        e.cifra(t3 - .05, 99, "{}", "DESPUÉS DE LOS 30", "amarillo", [(t3 - .05, ANTES), (t3 + .7, DESPUES)])
        e.fx("golpe", t0=t3 + .7, dur=.35)
        e.planos([dict(busto(0, a, .7, 4.4), fin=2.533), rodando(t1 - .06, a, 1, -1.8), cara(w("sesenta") + .1, a, -.45), busto(t2 - .15, b, -.7, 4.4), rodando(t3 - .1, b, -1, -1.8), carrera(w("veintinueve") + .15, b, -1), ancha(t3 + 1.3, m, 11.2, 3.2, 3.5)], latigos=[t2 - .15, t3 - .1, w("veintinueve") + .15], temblores=[(t3 + .7, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
