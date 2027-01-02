"""298 «Messi vs Cristiano: ¿quién ganó más cara a cara?»: tres cohetes, uno por resultado.
Guion: guiones/298_messi_cristiano_cara_a_cara.yaml. 36 partidos: Messi 16, Cristiano 11 y 9 empates. Goles: 22 y 21."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D = "298", .62
    TRES = (("MESSI", GRB), ("EMPATES", NEG), ("CRISTIANO", MOR))

    def base(sc, n, dur, ls, cont=None, **k):
        k.setdefault("marcas", tuple(range(5, 30, 5)))
        k.setdefault("sep", 2.5)
        m = cohetes(sc, n, dur, ls, D, ("", ""), (GRB, MOR), **k)
        if cont:
            m.e.contadores([(x, cl, c, 99) for (x, c), cl in zip(TRES, cont)])
        return m

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cristiano") - .1, w("treinta"), w("quién") - .1
        m = base(sc, "gancho", dur, [([(0, 1), (.5, 3), (dur, 12)], GRB), ([(0, 1), (.5, 2.6), (dur, 11.4)], MOR)], sep=2.9)
        l, c = de_pie(m, "messi_bar", 0, 3, cara="enfadado"), de_pie(m, "cr_mad", 1, 4, cara="enfadado")
        caras(l, (t2, "grito"))
        caras(c, (t1, "grito"), (t3, "picaro"))
        m.e.titulo("MESSI VS CRISTIANO", "¿QUIÉN GANÓ MÁS?")
        m.e.cifra(t2, t3 - .05, "36 PARTIDOS", "CARA A CARA", "blanco")
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, l, .45, 1.74)), (w("cristiano") - .1, pl(cara, c, -.45, 1.86), 1), (w("se") - .05, pl(junto, m, 0, 9.4, 2.8, 2.9), 1), (t3, pl(esquina, l, 1), 1), (t3 + .6, pl(esquina, c, -1))], [pl(junto, m, 0, 9.8, 3.0, 2.9), pl(subiendo, c, 1)], [(0, 200, .02)])

    def sube(sc, n, dur, w, i, v, t, hechos, quien, sem, color, sub):
        """El cohete i sube a v cuando se dice t; los de `hechos` ya están arriba."""
        T = {0: 16, 1: 9, 2: 11}
        cl = [[(0, T[j])] if j in hechos else [(0, 1), (max(.05, t - .35), 1.6), (t + .45, v), (99, v)] if j == i else [(0, .6)] for j in range(3)]
        co = [[(0, T[j])] if j in hechos else pasos((0, -1), (t, v)) if j == i else [(0, -1)] for j in range(3)]
        m = base(sc, n, dur, [(c, x[1]) for c, x in zip(cl, TRES)], co)
        ps = [de_pie(m, q, j, 3 + j, cara="picaro") for j, q in enumerate(("messi_bar", "arbitro", "cr_mad"))]
        caras(ps[i], (t, "grito"), (t + .7, "feliz"))
        m.e.cifra(t, 99, str(v), sub, color)
        return m, ps

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t = w("once")
        m, ps = sube(sc, "cris", dur, w, 2, 11, t, (), "cr_mad", 4, "morado", "VICTORIAS DE CRISTIANO")
        caras(ps[0], (t, "enfadado"))
        return monta(m.e, [(0, pl(busto, ps[2], -.6, 4.3)), (t - .05, pl(subiendo, ps[2], -1), 1)], [pl(junto, m, 2, 10.4, 3.0, 2.8), pl(busto, ps[2], .6, 4.2, 1.55)], [(t + .4, 8, .05)])

    def s_empates(sc, dur):
        w = Reloj(N, "empates")
        t = w("nueve")
        m, ps = sube(sc, "empates", dur, w, 1, 9, max(.3, t), (2,), "arbitro", 5, "blanco", "EMPATES")
        return monta(m.e, [(0, pl(busto, ps[1], .6, 4.3)), (.55, pl(junto, m, 1, 10.4, 3.0, 2.8))], [pl(subiendo, ps[1], 1), pl(junto, m, 1, 10.8, 3.2, 2.9)], [(t + .4, 8, .05)])

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t = w("dieciséis")
        m, ps = sube(sc, "messi", dur, w, 0, 16, t, (1, 2), "messi_bar", 3, "amarillo", "VICTORIAS DE MESSI")
        caras(ps[2], (t + .2, "sorpresa"))
        bota(ps[0], t + .5, dur, .24)
        m.e.fx("golpe", t0=t + .3, dur=.35)
        return monta(m.e, [(0, pl(busto, ps[0], .6, 4.2)), (t - .1, pl(junto, m, 0, 11.4, 2.6, 1.2), 1), (t + .9, pl(busto, ps[0], -.5, 4.0, 1.55))], [pl(vertigo, ps[0], 1), pl(subiendo, ps[0], 1)], [(t + .3, 12, .06)])

    def s_raro(sc, dur):
        """Los mismos cohetes, ahora con los goles: 22 y 21."""
        w = Reloj(N, "raro")
        t0, t1, t2 = w("goles") - .05, w("veintidós"), w("veintiuno")
        a, b = [(0, 16), (t0, 16), (t1 + .3, 22), (99, 22)], [(0, 11), (t0, 11), (t2 + .2, 21), (99, 21)]
        m = base(sc, "raro", dur, [(a, GRB), (b, MOR)], sep=2.9)
        m.e.meta["nombres"] = ["GOLES DE MESSI", "GOLES DE CR7"]
        m.e.marcador(pasos((0, -1), (t1, 22)), pasos((0, -1), (t2, 21)))
        l, c = de_pie(m, "messi_bar", 0, 3, cara="picaro"), de_pie(m, "cr_mad", 1, 4, cara="enfadado")
        caras(l, (t1, "grito"), (t2, "sorpresa"))
        caras(c, (t2, "grito"))
        m.e.cifra(t1, t2 - .05, "22", "GOLES DE MESSI", "rojo")
        m.e.cifra(t2, 99, "21", "GOLES DE CRISTIANO", "morado")
        return monta(m.e, [(0, pl(busto, c, -.6, 4.2)), (w("raro") - .2, pl(busto, l, .6, 4.2)), (t0, pl(junto, m, 0, 9.4, 3.0, 2.6), 1), (t2 - .05, pl(subiendo, c, -1), 1)], [pl(junto, m, 0, 9.8, 3.0, 2.8), pl(esquina, c, -1)], [(t1 + .3, 7, .04), (t2 + .2, 7, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("treinta"), w("separa") - .1, w("solo") - .05
        m = base(sc, "cierre", dur, [([(0, 22)], GRB), ([(0, 21)], MOR)], sep=2.9)
        m.e.meta["nombres"] = ["GOLES DE MESSI", "GOLES DE CR7"]
        m.e.marcador([(0, 22)], [(0, 21)])
        l, c = de_pie(m, "messi_bar", 0, 3, cara="picaro"), de_pie(m, "cr_mad", 1, 4, cara="picaro")
        caras(l, (t3, "grito"), (t3 + .7, "feliz"))
        caras(c, (t2, "sorpresa"), (t3 + .3, "enfadado"))
        bota(l, t3 + .2, dur, .24)
        confeti_desde((1.45, 1.5, .55 + 22 * D + 1.5), 2.0, 3.4, 130, fr(t3), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "36 PARTIDOS", "CARA A CARA", "blanco")
        m.e.cifra(t3, 99, "¡1 GOL!", "MESSI 22, CRISTIANO 21", "amarillo")
        m.e.fx("golpe", t0=t3, dur=.35)
        return monta(m.e, [(0, pl(junto, m, 0, 9.4, 3.0, 2.8)), (t2, pl(busto, c, -.6, 4.2, 1.55), 1), (t3, pl(junto, m, 0, 8.8, 2.9, 2.7), 1), (t3 + .8, pl(busto, l, .6, 4.1, 1.55))], [pl(esquina, l, 1), pl(junto, m, 0, 9.8, 3.1, 2.8)], [(t3, 12, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
