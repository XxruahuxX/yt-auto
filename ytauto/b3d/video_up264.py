"""264 «¿Qué país tiene los dos mayores goleadores?»: un puente por país; cada tabla son diez goles de la pareja.
Guion: guiones/264_dos_goleadores_por_pais.yaml. Argentina 937+537 = 1.474; Brasil 762+756 = 1.518; Portugal 992+578 = 1.570, y llega a la otra orilla."""
from . import duelo as du
from .duelo import bpy

ARG, BRA, CRI, POR_T = 1474, 1518, 992, 1570

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D = "264", .0125
    PAIS = dict(arg=(CEL, "ARGENTINA", ("messi", "distefano")), bra=(AMA, "BRASIL", ("pele", "romario")), por=(ROJ, "PORTUGAL", ("cr", "eusebio")))

    def base(sc, n, dur, ls, ca=None, cb=None, quien=None, sep=3.1, **k):
        """ls: [(país, claves)]. quien: cuántos de la pareja salen (2 si no se dice)."""
        m = puente(sc, n, dur, [(cl, PAIS[p][0]) for p, cl in ls], D, tuple(PAIS[p][1] for p, _ in (ls + ls)[:2]), tuple(PAIS[p][0] for p, _ in (ls + ls)[:2]), "canon", sep=sep, cada=10, marcas=200, final=POR_T, ancho=2.2, **k)
        ps = {p: [m.anda(q, i, 3 + 2 * i + j, dx=(.5, -.5)[j] if (quien or {}).get(p, 2) == 2 else 0) for j, q in enumerate(PAIS[p][2][:(quien or {}).get(p, 2)])] for i, (p, _) in enumerate(ls)}
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m, ps

    def alta(t, m, v, z=8.5, dy=4.8, x=.3, q=.6):
        return toma(t, (x + .9, v * D + dy, z), (x, v * D + dy - q, z - .5), (0, v * D - 2.8, -.4), lente=26)

    def frente(t, p, lado=1, d=4.3, z=1.9, mz=1.05, dx=0.0, lente=24):
        return toma(t, (lado * 1.5, d, z), (lado * 1.1, d - .3, z - .1), (dx, 0, mz), sigue=p.pos, lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("argentina") - .1, w("brasil") - .1, w("portugal") - .1
        m, ps = base(sc, "gancho", dur, [("arg", [(0, 200), (dur, 560)]), ("bra", [(0, 230), (dur, 530)]), ("por", [(0, 180), (dur, 600)])], quien=dict(por=1))
        for p, t in (("arg", t1), ("bra", t2), ("por", t3)):
            for q in ps[p]:
                caras(q, (0, "picaro"), (t, "grito"))
        e = m.e
        e.titulo("¿QUÉ DOS GOLEADORES", "SUMAN MÁS GOLES?")
        nombre(e, t1 + .05, t2 - .04, "ARGENTINA", ps["arg"][0], CEL)
        nombre(e, t2 + .05, t3 - .04, "BRASIL", ps["bra"][0], VER)
        nombre(e, t3 + .05, 99, "PORTUGAL", ps["por"][0], ROJ)
        e.fx("golpe", t0=0, dur=.35)
        me, pe = ps["arg"][0], ps["bra"][0]
        e.planos([cara(0, ps["por"][0], -.45, 1.74), alta(.5, m, 250, 8.6, 5.4), frente(w("dos") - .05, pe, 1, 6.4, 2.2, 1.0, -.5, 22), alta(w("goleadores") - .05, m, 400, 9.6, 5.8), frente(t1, me, 1, 4.3, 1.9, 1.05, -.5), frente(t2, pe, 1, 4.3, 1.9, 1.05, -.5), frente(t3, ps["por"][0], -1, 4.0)],
                 latigos=[.5, t1, t2, t3], temblores=[(0, 9, .05)])
        return e

    def s_argentina(sc, dur):
        w = Reloj(N, "argentina")
        u1, u2, t = w("messi") - .1, w("di") - .1, w("mil")
        cl = [(0, 760), (t, 1180), (t + .7, ARG), (99, ARG)]
        m, ps = base(sc, "argentina", dur, [("arg", cl), ("bra", [(0, 900)])], [(0, -1), (t - .01, -1), (t, 1180), (t + .7, ARG), (99, ARG)], [(0, -1)])
        a, b = ps["arg"]
        caras(a, (0, "picaro"), (u1, "grito"), (t + .7, "feliz"))
        caras(b, (0, "feliz"), (u2, "grito"), (t + .7, "feliz"))
        for p in ps["bra"]:
            caras(p, (0, "picaro"), (t, "sorpresa"))
        e = m.e
        nombre(e, u1 + .04, u2 - .04, "MESSI", a, CEL)
        nombre(e, u2 + .04, t - .05, "DI STÉFANO", b, CEL)
        e.cifra(t, 99, "1474", "ENTRE LOS DOS", "celeste")
        e.planos([frente(0, a, 1, 4.6, 1.9, 1.05, -.5), busto(u1, a, .5, 3.7), busto(u2, b, -.5, 3.9), toma(t - .1, (.6, ARG * D + 5.5, 3.3), (.4, ARG * D + 4.9, 3.1), (.9, ARG * D - 1.6, .75), lente=25)], latigos=[0, t - .1], temblores=[(t, 20, .03)])
        return e

    def s_brasil(sc, dur):
        w = Reloj(N, "brasil")
        u1, u2, t = w("pelé") - .1, w("romário") - .1, w("mil")
        cl = [(0, 780), (t, 1250), (t + .8, BRA), (99, BRA)]
        m, ps = base(sc, "brasil", dur, [("arg", [(0, ARG)]), ("bra", cl)], [(0, ARG)], [(0, -1), (t - .01, -1), (t, 1250), (t + .8, BRA), (99, BRA)])
        a, b = ps["bra"]
        caras(a, (0, "picaro"), (u1, "grito"), (t + .8, "feliz"))
        caras(b, (0, "picaro"), (u2, "grito"), (t + .8, "feliz"))
        for p in ps["arg"]:
            caras(p, (0, "feliz"), (t + .5, "sorpresa"))
        e = m.e
        nombre(e, u1 + .04, u2 - .04, "PELÉ", a, VER)
        nombre(e, u2 + .04, t - .05, "ROMÁRIO", b, VER)
        e.cifra(t, 99, "1518", "ENTRE LOS DOS", "amarillo")
        e.planos([frente(0, a, 1, 4.6, 1.9, 1.05, -.5), busto(u1, a, .5, 3.8), busto(u2, b, -.5, 3.8), toma(t - .1, (-.6, BRA * D + 5.9, 3.4), (-.4, BRA * D + 5.3, 3.2), (-.2, BRA * D - 1.6, .75), lente=25)], latigos=[0, t - .1], temblores=[(t, 24, .03)])
        return e

    def s_raro(sc, dur):
        """Cristiano solo, se queda sin tablas a medio camino."""
        w = Reloj(N, "raro")
        u1, t, t2 = w("cristiano") - .1, w("novecientos"), w("le") - .1
        cl = [(0, 420), (t, 800), (t + .6, CRI), (99, CRI)]
        m, ps = base(sc, "raro", dur, [("bra", [(0, BRA)]), ("por", cl)], [(0, BRA)], [(0, 420), (t, 800), (t + .6, CRI), (99, CRI)], quien=dict(por=1))
        c = ps["por"][0]
        caras(c, (0, "enfadado"), (u1, "grito"), (t2, "sorpresa"))
        for p in ps["bra"]:
            caras(p, (0, "picaro"), (t2, "feliz"))
        e = m.e
        nombre(e, u1 + .04, t - .05, "CRISTIANO", c, ROJ)
        e.cifra(t, t2 - .05, "992", "CRISTIANO SOLO", "rojo")
        e.cifra(t2 + .1, 99, "FALTA UNO", "", "blanco")
        e.planos([frente(0, c, -1, 4.2), busto(u1, c, -.5, 3.8), alta(t - .1, m, 880, 9.0, 6.0), toma(t2, (-3.2, CRI * D + 3.6, 1.5), (-3.0, CRI * D + 3.3, 1.5), (-1.4, CRI * D - .5, .9), lente=24)], latigos=[0, u1, t2])
        return e

    def s_cierre(sc, dur):
        """Cae Eusébio a su lado y Portugal llega a la otra orilla."""
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("quinientos"), w("gana") - .05, w("cincuenta")
        cl = [(0, CRI), (t1, CRI), (t2, 1400), (t2 + .8, POR_T), (99, POR_T)]
        m, ps = base(sc, "cierre", dur, [("bra", [(0, BRA)]), ("por", cl)], [(0, BRA)], cl, quien=dict(por=1))
        c = ps["por"][0]
        y = lambda t: m.ys[1](t) - .45
        u = m.anda("eusebio", 1, 8, dx=-.95, cara="grito")
        caras(c, (0, "feliz"), (t1, "grito"), (t2 + .8, "feliz"))
        caras(u, (t2 + .8, "feliz"))
        for p in ps["bra"]:
            caras(p, (0, "picaro"), (t2 + .5, "sorpresa"), (t3 + .3, "triste"))
        for p in (c, u):
            bota(p, t2 + .95, dur, .25)
        confeti_desde((-1.6, POR_T * D + 1.5, 0), 2.0, 3.4, 130, fr(t2 + .7), fr(dur) + 20, 21)
        e = m.e
        nombre(e, .1, t1 - .05, "EUSÉBIO", u, VER)
        e.cifra(t1, t2 - .05, "+578", "EUSÉBIO", "verde")
        e.cifra(t2 + .2, 99, "1570", "GANA PORTUGAL", "amarillo")
        e.fx("golpe", t0=t2 + .8, dur=.35)
        e.planos([busto(0, u, .5, 3.9), frente(t1 - .1, c, -1, 4.6, 1.9, 1.05, -.5), toma(t2 - .1, (-.7, POR_T * D + 6.3, 3.4), (-.5, POR_T * D + 5.5, 3.2), (-.6, POR_T * D - 1.4, .85), lente=25), busto(t3, c, -.5, 4.2, 1.4)], latigos=[0, t1 - .1, t2 - .1], temblores=[(t2 + .78, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
