"""270 «Solo uno de estos gigantes nunca ha bajado a Segunda»: cinco columnas sobre el hielo; se hunde la del que bajó.
Guion: guiones/270_gigantes_a_segunda.yaml. River 2011, Milan 1980 y 1982, United 1974, Juventus 2006; Flamengo, nunca."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D, F, ETQ = "270", .8, (ROJ, VER), ("YA BAJARON", "QUEDAN")
    C = dict(river=((226, 30, 48), "RIVER"), milan=((24, 24, 30), "MILAN"), united=(ROJ, "UNITED"), buffon=((90, 96, 112), "JUVENTUS"), flamengo=((206, 20, 36), "FLAMENGO"))

    def hunde(t, v=3, hasta=-1.3):
        """Aguanta, tiembla y se va al fondo."""
        return [(0, v), (t - .3, v), (t - .22, v + .07), (t - .14, v - .07), (t - .06, v + .05), (t, v), (t + .5, hasta), (99, hasta)]

    def base(sc, n, dur, qu, baja=None, t=0, van=None, sep=1.9, vals=None, flotan=(), cae=None, **k):
        ls = [((vals or {}).get(q) or (hunde(t) if q == baja else 3), *C[q]) for q in qu]
        m = inundacion(sc, n, dur, ls, [(0, .6)], D, ETQ, F, "glaciar", FRIO, sep=sep, col=(40, 120, 190))
        ps = {q: m.sobre(q, i, 11 + i, cae=(cae or t) if q == baja else None, **k) for i, q in enumerate(qu)}
        for i, q in enumerate(flotan):
            ps[q] = flota(m, q, ((1, -1)[i % 2]) * (2.7 + .5 * (i // 2)), 1.6 + 1.3 * (i // 2), 31 + i, cara="triste")
        if van is not None:
            m.e.marcador(pasos((0, van), (t, van + 1)) if baja else [(0, van)], pasos((0, 5 - van), (t, 4 - van)) if baja else [(0, 5 - van)])
        return m, ps

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        qu = list(C)
        ts = [max(.5, w("milan") - .1), w("united") - .1, w("juventus") - .1, w("flamengo") - .1]
        t5, t6 = w("solo") - .1, w("segunda") - .1
        m, ps = base(sc, "gancho", dur, qu, sep=1.62, cara="picaro")
        for q in qu:
            caras(ps[q], (t6, "sorpresa"))
        e = m.e
        e.titulo("¿CUÁL NUNCA", "BAJÓ A SEGUNDA?")
        for q, a, b in zip(qu[1:], ts, ts[1:] + [t5]):
            nombre(e, a + .04, b - .04, C[q][1], ps[q], C[q][0])
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, ps["river"], .45, 1.74)] + [busto(t, ps[q], (.7, -.7)[i % 2], 4.3, 1.6) for i, (q, t) in enumerate(zip(qu[1:], ts))] + [toma(t5, (.6, 11.6, 3.6), (.3, 11.0, 3.7), (0, 0, 3.0), lente=25), toma(t6 - .35, (-3.6, 6.0, 1.5), (-3.2, 5.7, 1.7), (-.3, 0, 2.7), lente=22), cara(w("cuál") - .08, ps["flamengo"], -.45, 1.74)],
                 latigos=ts + [t5], temblores=[(0, 9, .05)])
        return e

    def s_river(sc, dur):
        w = Reloj(N, "river")
        t = w("cayó") + .1
        m, ps = base(sc, "river", dur, ("milan", "river", "united"), "river", t, 0, cara="picaro")
        caras(ps["river"], (w("no") - .05, "enfadado"))
        for q in ("milan", "united"):
            caras(ps[q], (t + .2, "sorpresa"))
        e = m.e
        e.cifra(w("dos"), 99, "2011", "RIVER, A SEGUNDA", "rojo")
        e.planos([busto(0, ps["river"], .6, 4.4, 1.6), toma(t - .25, (.5, 8.6, 3.0), (.3, 8.2, 2.8), (0, 0, 2.6), (0, 0, 2.0), lente=25), toma(t + .9, (1.2, 5.6, 2.4), (1.0, 5.2, 2.3), (0, 1.0, 1.15), lente=27)], latigos=[0, t - .25], temblores=[(t, 12, .06)])
        return e

    def s_milan(sc, dur):
        """Se hunde, vuelve a subir y se vuelve a hundir."""
        w = Reloj(N, "milan")
        t, t2 = w("bajó"), w("ochenta") - .1
        v = [(0, 3), (t - .2, 3), (t - .12, 3.07), (t, 3), (t + .4, .75), (t + .6, .75), (t2 - .2, 2.5), (t2 - .1, 2.5), (t2 + .35, -1.3), (99, -1.3)]
        m, ps = base(sc, "milan", dur, ("united", "milan", "buffon"), "milan", t, 1, vals=dict(milan=v), flotan=("river",), cae=t2, cara="picaro")
        caras(ps["milan"], (t - .1, "sorpresa"), (t + .7, "feliz"), (t2 - .15, "sorpresa"))
        for q in ("buffon", "united"):
            caras(ps[q], (t + .2, "sorpresa"))
        e = m.e
        e.cifra(t, t2 - .05, "1980", "A SEGUNDA", "rojo")
        e.cifra(t2, 99, "1982", "¡OTRA VEZ!", "rojo")
        e.planos([busto(0, ps["milan"], .6, 4.4, 1.6), toma(t - .2, (.5, 8.8, 2.9), (.3, 8.0, 2.7), (.2, 0, 2.4), lente=25), toma(t2 - .15, (-1.6, 6.4, 2.6), (-1.3, 6.0, 2.4), (0, .4, 1.9), lente=25)], latigos=[0, t - .2], temblores=[(t, 12, .05), (t2 + .1, 12, .05)])
        return e

    def s_united(sc, dur):
        w = Reloj(N, "united")
        t, t1, t2, t3 = w("cayó") + .05, w("mil") - .05, w("seis") - .1, w("copa") - .1
        m, ps = base(sc, "united", dur, ("buffon", "united", "flamengo"), "united", t, 2, flotan=("river", "milan"), cara="picaro")
        u = ps["united"]
        premios(u, "champions", 1, t2 + .05, dur, s=1.3)
        for q in ("buffon", "flamengo"):
            caras(ps[q], (t + .2, "sorpresa"))
        caras(u, (t2, "triste"))
        e = m.e
        e.cifra(t1, t2 - .05, "1974", "UNITED, A SEGUNDA", "rojo")
        e.cifra(t3, 99, "1968", "CAMPEÓN DE EUROPA", "amarillo")
        e.planos([toma(0, (.5, 8.6, 3.0), (.3, 8.0, 2.8), (0, 0, 2.6), (0, 0, 2.1), lente=25), toma(t + .75, (-1.3, 5.6, 2.5), (-1.1, 5.2, 2.4), (0, 1.1, 1.15), lente=26), cara(w("setenta") - .05, ps["buffon"], .45, 1.74), busto(t2, u, .6, 4.6, 2.2), toma(t3, (.8, 6.4, 2.9), (.6, 6.0, 2.8), (0, .6, 1.5), lente=25)], latigos=[0, t2], temblores=[(t, 12, .06)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t, t2, t3 = w("dos"), w("buffon") - .15, w("campeón") - .05
        m, ps = base(sc, "raro", dur, ("buffon", "flamengo"), "buffon", t, 3, flotan=("river", "milan", "united"), cara="picaro")
        b = ps["buffon"]
        premios(b, "mundial", 1, t3, dur, s=2.0)
        caras(ps["flamengo"], (t + .2, "sorpresa"))
        caras(b, (t2, "triste"))
        e = m.e
        e.cifra(t, t2 - .05, "2006", "JUVENTUS, A SEGUNDA", "rojo")
        nombre(e, t2 + .1, t3 - .05, "BUFFON", b, NEG)
        e.cifra(t3, 99, "CAMPEÓN", "DEL MUNDO ESE VERANO", "amarillo")
        e.planos([busto(0, b, .6, 4.5, 1.6), toma(t - .2, (.5, 8.6, 3.0), (.3, 8.0, 2.8), (.3, 0, 2.6), (.3, 0, 2.0), lente=25), busto(t2, b, -.6, 4.4, 1.9), toma(t3 - .05, (1.9, 6.2, 2.6), (1.6, 5.8, 2.5), (.6, .6, 1.5), lente=25)], latigos=[0, t - .2, t2], temblores=[(t, 12, .06)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("nunca"), w("y") - .1
        m, ps = base(sc, "cierre", dur, ("flamengo",), None, 0, 4, flotan=("river", "milan", "united", "buffon"), cara="picaro")
        f = ps["flamengo"]
        caras(f, (t1 - .05, "grito"), (t2, "picaro"))
        bota(f, t1, t2, .25)
        confeti_desde((0, 1.8, 0), 2.0, 3.6, 120, fr(t1), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, t2 - .05, "NUNCA", "HA BAJADO", "verde")
        e.cifra(t2 + .1, 99, "¿Y TU EQUIPO?", "", "amarillo")
        e.planos([busto(0, f, .6, 4.5, 1.6), toma(t1 - .1, (.5, 9.4, 3.4), (.3, 8.8, 3.2), (0, 0, 2.5), lente=25), busto(t2, f, -.6, 3.9, 1.6)], latigos=[0, t1 - .1, t2])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
