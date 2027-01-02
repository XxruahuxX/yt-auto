"""262 «Clásicos: ¿quién marcó más, Messi o Cristiano?»: tubos que se llenan con un balón por gol.
Guion: guiones/262_messi_cristiano_clasicos.yaml. Messi 26 en 45; Cristiano 18 en 30; Di Stéfano 18; Benzema 16. Por partido: 0,58 y 0,60."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "262", (GRB, MOR), ("MESSI", "CRISTIANO")

    def base(sc, n, dur, ls, D=.25, ca=None, cb=None, etq=ETQ, fondos=F, **k):
        k.setdefault("marcas", 5)
        k.setdefault("alto", 15.5)
        k.setdefault("sep", 2.4)
        m = tubos(sc, n, dur, ls, D, etq, fondos, (70, 60, 150), **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def arriba(t, m, i, d=8.4, dz=1.6, lado=.6, mz=.7, lente=25, x=None):
        """El borde de los balones y quien va encima, siguiendo el nivel del tubo i."""
        x = m.xs[i] if x is None else x
        return dict(t=t, sigue=lambda u: Vector((x, 0, m.nivel[i](u))), de=((lado, d, dz + .5), (lado * .7, d - .6, dz + .4)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("quién") - .1, w("messi") - .1, w("cristiano") - .1
        m = base(sc, "gancho", dur, [([(0, 3), (dur, 15)], GRB), ([(0, 4), (t1, 9), (dur, 14)], MOR)])
        l, c = m.encima("messi_bar", 0, 3, cara="picaro"), m.encima("cr_mad", 1, 4, cara="enfadado")
        caras(l, (t2, "grito"))
        caras(c, (t3, "grito"))
        e = m.e
        e.titulo("¿QUIÉN MARCÓ MÁS", "EN LOS CLÁSICOS?")
        nombre(e, t2 + .05, t3 - .05, "MESSI", l, GRB)
        nombre(e, t3 + .05, 99, "CRISTIANO", c, MOR)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.74), toma(.5, (.6, 9.4, 2.4), (.3, 8.8, 2.8), (0, 0, 2.2), (0, 0, 2.9), lente=25), subiendo(t1, l, 1), busto(t2, l, .6, 4.2), busto(t3, c, -.6, 4.2)], latigos=[.5, t2, t3], temblores=[(0, 9, .05)])
        return e

    def s_otros(sc, dur):
        w = Reloj(N, "otros")
        ts, us = [w("dieciséis"), w("dieciocho"), w("dieciocho", 2)], [0, w("di") - .12, w("cristiano") - .12]
        vs, qs = (16, 18, 18), ("benzema", "distefano_mad", "cr_mad")
        nn = (("BENZEMA", "blanco", (90, 96, 112)), ("DI STÉFANO", "amarillo", NAR), ("CRISTIANO", "morado", MOR))
        cl = [[(0, 0), (t - .35, 0), (t + .35, v), (99, v)] for t, v in zip(ts, vs)]
        m = base(sc, "otros", dur, [(c, q[2]) for c, q in zip(cl, nn)], sep=2.3)
        m.e.contadores([(q[0], c, q[2], 99) for c, q in zip(cl, nn)])
        e, ps = m.e, [m.encima(q, i, 4 + i, cara="picaro") for i, q in enumerate(qs)]
        for p, t, v, q, t9 in zip(ps, ts, vs, nn, us[1:] + [99]):
            caras(p, (t - .3, "grito"), (t + .6, "feliz"))
            e.cifra(t, t9 - .05, str(v), "GOLES DE " + q[0], q[1])
        e.planos([busto(0, ps[0], .6, 4.2), arriba(ts[0] - .3, m, 0), busto(us[1], ps[1], .6, 4.2), arriba(ts[1] - .3, m, 1), busto(us[2], ps[2], -.6, 4.2), arriba(ts[2] - .3, m, 2, 9.6, 1.8, .4, .5, x=0)], latigos=us)
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t1, t2 = w("veintiséis"), w("nadie") - .1
        cl = [(0, 0), (.25, 0), (t1 - .1, 18), (t1 + .5, 26), (99, 26)]
        m = base(sc, "messi", dur, [(cl, GRB), ([(0, 18)], MOR)], ca=[(0, -1), (t1 - .01, -1), (t1, 20), (t1 + .5, 26), (99, 26)], cb=[(0, 18)])
        l, c = m.encima("messi_bar", 0, 3, cara="enfadado"), m.encima("cr_mad", 1, 4, cara="picaro")
        caras(l, (t1 - .1, "grito"), (t2, "feliz"))
        caras(c, (t1 + .1, "sorpresa"), (t2 + .4, "triste"))
        bota(l, t2, dur, .25)
        e = m.e
        e.cifra(t1, 99, "26", "GOLES DE MESSI", "rojo")
        e.fx("golpe", t0=t1 + .45, dur=.35)
        e.planos([busto(0, l, .6, 4.2), arriba(t1 - .2, m, 0, 8.6, 1.4, .6, .4, x=.5), busto(t2, l, .6, 3.8, 1.6), toma(w("más") - .1, (-.9, 9.4, 7.6), (-.6, 8.8, 7.6), (0, 0, 6.6), lente=25)], latigos=[0, t1 - .2, t2], temblores=[(t1 + .45, 9, .06)])
        return e

    def s_raro(sc, dur):
        """Los tubos se vacían y se llenan de partidos: Messi jugó quince más."""
        w = Reloj(N, "raro")
        t0, t1, t2, t3 = w("messi") - .1, w("cuarenta"), w("cristiano") - .1, w("treinta")
        a, b = [(0, 15), (t0, 18), (t1 + .5, 45), (99, 45)], [(0, 15), (t2, 15), (t3 + .4, 30), (99, 30)]
        m = base(sc, "raro", dur, [(a, GRB), (b, MOR)], .15, [(0, -1), (t1 - .01, -1), (t1, 45)], [(0, -1), (t3 - .01, -1), (t3, 30)], ("PARTIDOS DE MESSI", "PARTIDOS DE CR7"), marcas=10)
        l, c = m.encima("messi_bar", 0, 3, cara="feliz"), m.encima("cr_mad", 1, 4, cara="picaro")
        caras(l, (t1, "sorpresa"), (t3, "triste"))
        caras(c, (t3, "feliz"))
        e = m.e
        e.cifra(w("ojo") - .05, t0 - .02, "¡OJO!", "", "amarillo")
        e.cifra(t1, t2 - .05, "45", "CLÁSICOS DE MESSI", "rojo")
        e.cifra(t3, 99, "30", "CLÁSICOS DE CRISTIANO", "morado")
        e.planos([busto(0, c, -.6, 4.2, 1.5), subiendo(t0, l, 1), arriba(t1 - .05, m, 0, 8.4, 1.6, .6, .5), busto(t2, c, -.6, 4.4, 1.5), toma(t3 - .05, (-.9, 10.6, 6.4), (-.6, 10.0, 6.4), (0, 0, 5.9), lente=25)], latigos=[0, t0, t2], temblores=[(t1, 9, .04)])
        return e

    def s_cierre(sc, dur):
        """Centésimas: 58 contra 60, a la misma escala."""
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("messi") - .1, w("cincuenta"), w("cristiano") - .1, w("sesenta")
        a, b = [(0, 20), (t0, 30), (t1 + .3, 58), (99, 58)], [(0, 20), (t2, 34), (t3 - .05, 54), (t3 + .35, 60), (99, 60)]
        m = base(sc, "cierre", dur, [(a, GRB), (b, MOR)], .11, pasos((0, -1), (t1, 58)), pasos((0, -1), (t3, 60)), ("GOLES POR PARTIDO", "GOLES POR PARTIDO"), marcas=10)
        m.e.meta["centesimas"] = True
        l, c = m.encima("messi_bar", 0, 3, cara="picaro"), m.encima("cr_mad", 1, 4, cara="enfadado")
        caras(l, (t1, "feliz"), (t3, "sorpresa"))
        caras(c, (t3 - .05, "grito"), (t3 + .6, "feliz"))
        bota(c, t3 + .4, dur, .25)
        e = m.e
        e.cifra(t1, t2 - .05, "0,58", "MESSI", "rojo")
        e.cifra(t3, 99, "0,60", "CRISTIANO", "amarillo")
        e.fx("golpe", t0=t3 + .1, dur=.35)
        e.planos([toma(0, (.6, 9.4, 3.4), (.4, 8.9, 3.6), (0, 0, 3.0), (0, 0, 3.5), lente=25), busto(t0, l, .6, 4.2, 1.5), arriba(t1 - .05, m, 0, 8.4, 1.6, .6, .5), busto(t2, c, -.6, 4.2, 1.5), arriba(t3 - .1, m, 1, 8.0, 1.5, -.5, .5, x=0), busto(t3 + .95, c, -.6, 3.9, 1.6)], latigos=[t0, t2, t3 - .1], temblores=[(t3 + .1, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
