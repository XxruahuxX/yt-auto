"""287 «¿Qué clubes tienen más Balones de Oro que Messi solo?»: un puente con una tabla por cada Balón de Oro.
Guion: guiones/287_clubes_vs_balones_messi.yaml. Messi 8. United 4, Bayern 6, Juventus 8, Milan 8, Madrid 12 y Barça 12 (seis, de Messi)."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, MES = "287", .95, 8
    F, ETQ = (CEL, NAR), ("MESSI", "EL CLUB")
    C = dict(united=(ROJ, "UNITED"), bayern=(ROJ, "BAYERN"), juve=(NEG, "JUVENTUS"), kaka_mil=(ROJ, "MILAN"), zidane_mad=(MOR, "MADRID"), ronaldinho_bar=(GRB, "BARÇA"), messi=(CEL, "MESSI"))

    def base(sc, n, dur, ls, ca=None, cb=None, sep=3.1, sin=(), **kk):
        """ls: [(quién, claves)] de izquierda a derecha."""
        m = puente(sc, n, dur, [(cl, C[q][0]) for q, cl in ls], D, ETQ, F, "canon", sep=sep, cada=1, marcas=2, final=12.6, ancho=2.2)
        ps = {q: m.anda(q, i, 3 + i, **kk.get(q, {})) for i, (q, _) in enumerate(ls) if q not in sin}
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m, ps

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("ocho") - .05, w("qué") - .1, w("él") - .1
        m, ps = base(sc, "gancho", dur, [("united", [(0, 1), (dur, 4)]), ("messi", [(0, 2), (dur, 7)]), ("juve", [(0, 1), (dur, 5)])])
        l = ps["messi"]
        caras(l, (.05, "grito"), (t2, "picaro"), (t3, "feliz"))
        for q in ("united", "juve"):
            caras(ps[q], (t2, "grito"))
        premios(l, "balon", 8, t1 - .1, dur, 4, cada=.05, t1=t2)
        m.e.titulo("¿QUÉ CLUBES TIENEN MÁS", "BALONES DE ORO QUE MESSI?")
        m.e.cifra(t1, t2 - .05, "8", "BALONES DE MESSI", "celeste")
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, l, -.45, 1.72)), (.5, pl(alta, m, 3, 8.6, 5.4), 1), (t1 - .1, pl(busto, l, .6, 4.9, 1.85), 1), (t2, pl(frente, ps["juve"], -1, 4.6), 1), (w("enteros") - .1, pl(alta, m, 4.5, 9.2, 5.8)), (t3, pl(busto, l, -.6, 4.0), 1)], [pl(frente, ps["united"], 1, 4.6), pl(alta, m, 5, 9.2, 5.8)], [(0, 9, .05)])

    def dos_clubes(sc, n, dur, a, b, va, vb, ta, ub, tb, tc, fin, grito, sub, cae=False):
        """Dos clubes, uno a cada lado de Messi, corren hasta sus tablas."""
        cl = lambda t, v: [(0, 0), (max(.05, t - .45), .6), (t + .45, v), (99, v)]
        k = {a: dict(cae=tc + .12), b: dict(cae=tc + .28)} if cae else {}
        m, ps = base(sc, n, dur, [(a, cl(ta, va)), ("messi", [(0, MES)]), (b, cl(tb, vb))], [(0, MES)], pasos((0, -1), (ta, va), (tb, vb)), **k)
        caras(ps[a], (ta, "grito"), (tc, "sorpresa" if cae else "feliz"))
        caras(ps[b], (tb, "grito"), (tc, "sorpresa" if cae else "feliz"))
        caras(ps["messi"], (tc, "feliz" if cae else "sorpresa"))
        m.e.cifra(ta, ub - .05, str(va), C[a][1], "blanco")
        m.e.cifra(tb, tc - .05, str(vb), C[b][1], "blanco")
        m.e.cifra(tc, 99, grito, sub, "amarillo")
        return monta(m.e, [(0, pl(frente, ps[a], 1, 4.5)), (ta + .25, pl(alta, m, max(va, 6), 8.0, 5.2)), (ub, pl(frente, ps[b], -1, 4.5), 1), (tc - .05, pl(alta, m, max(va, vb, 8) - .5, 7.6, 5.0), 1), (tc + .9, pl(busto, ps["messi"], .6, 4.1))], [pl(alta, m, 8, 8.4, 5.4), pl(busto, ps["messi"], -.6, 4.2)], [(ta + .4, 7, .03), (tb + .4, 7, .03)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        return dos_clubes(sc, "dos", dur, "united", "bayern", 4, 6, w("cuatro"), w("bayern") - .1, w("seis"), w("no") - .05, True, "¡NO LLEGAN!", "MESSI TIENE OCHO", True)

    def s_ocho(sc, dur):
        w = Reloj(N, "ocho")
        return dos_clubes(sc, "ocho", dur, "juve", "kaka_mil", 8, 8, w("ocho"), w("milan") - .1, w("ocho", 2), w("empatan") - .05, False, "¡EMPATAN!", "UN CLUB ENTERO = MESSI")

    def s_doce(sc, dur):
        w = Reloj(N, "doce")
        t0, u1, t1, u2, t2 = w("solo") - .05, w("madrid") - .1, w("doce"), w("barça") - .1, w("doce", 2)
        cl = lambda t: [(0, 2), (max(.05, t - .5), 7.4), (t + .4, 12), (99, 12)]
        m, ps = base(sc, "doce", dur, [("zidane_mad", cl(t1)), ("messi", [(0, MES)]), ("ronaldinho_bar", cl(t2))], [(0, MES)], pasos((0, -1), (t1, 12)))
        caras(ps["messi"], (t1, "sorpresa"), (t2 + .2, "picaro"))
        caras(ps["zidane_mad"], (t1, "grito"), (t1 + .6, "feliz"))
        caras(ps["ronaldinho_bar"], (t2, "grito"), (t2 + .5, "feliz"))
        m.e.cifra(t0 + .05, u1 - .05, "SOLO 2", "LO PASAN", "amarillo")
        m.e.cifra(t1, u2 - .05, "12", "REAL MADRID", "morado")
        m.e.cifra(t2, 99, "12", "BARÇA", "rojo")
        return monta(m.e, [(0, pl(busto, ps["messi"], .6, 4.2)), (u1, pl(frente, ps["zidane_mad"], 1, 4.5), 1), (t1 + .2, pl(alta, m, 11.5, 8.6, 5.6)), (u2, pl(frente, ps["ronaldinho_bar"], -1, 4.5), 1), (t2 + .35, pl(alta, m, 11.5, 8.0, 5.2))], [pl(alta, m, 10, 8.8, 5.6), pl(busto, ps["messi"], -.6, 4.1)], [(t1 + .35, 8, .04), (t2 + .35, 8, .04)])

    def s_raro(sc, dur):
        """En el puente del Barça, al lado de Ronaldinho, está Messi con seis de los doce."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("seis") - .05, w("barça") - .1, w("messi") - .1
        m, ps = base(sc, "raro", dur, [("zidane_mad", [(0, 12)]), ("ronaldinho_bar", [(0, 12)])], [(0, MES)], [(0, 12)], sep=3.3, sin=("ronaldinho_bar",))
        r, l = m.anda("ronaldinho_bar", 1, 5, dx=-.55), m.anda("messi_bar", 1, 9, dx=.55)
        caras(r, (t1, "picaro"), (t3, "sorpresa"))
        caras(l, (t1, "picaro"), (t3, "grito"), (t3 + .6, "feliz"))
        caras(ps["zidane_mad"], (t3, "sorpresa"))
        premios(l, "balon", 6, t1, dur, 3, cada=.07)
        m.e.cifra(t1, t3 - .05, "6 DE 12", "BALONES DEL BARÇA", "amarillo")
        m.e.cifra(t3, 99, "¡DE MESSI!", "LOS OTROS SEIS, DE CINCO JUGADORES", "celeste")
        return monta(m.e, [(0, pl(busto, r, -.6, 4.2)), (t1 - .02, pl(busto, l, .6, 4.9, 1.9), 1), (t2, pl(frente, l, -1, 5.4, 2.3, 1.45)), (t3, pl(busto, l, -.5, 4.5, 1.85), 1)], [pl(frente, l, 1, 5.6, 2.3, 1.4), pl(busto, l, .5, 4.6, 1.85)], [(t1 + .2, 7, .03)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("seis"), w("solo") - .05, w("puede") - .05
        m, ps = base(sc, "cierre", dur, [("ronaldinho_bar", [(0, 6)]), ("messi", [(0, MES)]), ("zidane_mad", [(0, 8), (t2, 8.4), (t2 + .6, 12), (99, 12)])], [(0, MES)], [(0, 12), (t1 - .05, 12), (t1 + .25, 6), (t2, 6), (t2 + .6, 12), (99, 12)])
        r, l, z = ps["ronaldinho_bar"], ps["messi"], ps["zidane_mad"]
        caras(r, (t1, "triste"))
        caras(l, (t1, "feliz"), (t2 + .3, "enfadado"))
        caras(z, (t2, "grito"), (t2 + .7, "feliz"))
        m.e.cifra(t1, t2 - .05, "6", "EL BARÇA SIN MESSI", "rojo")
        m.e.cifra(t2, 99, "SOLO EL MADRID", "12 CONTRA 8", "amarillo")
        m.e.fx("golpe", t0=t2 + .5, dur=.3)
        confeti_desde((-3.1, 12 * D + 1.2, 0), 2.0, 3.2, 120, fr(t2 + .5), fr(dur) + 20, 21)
        return monta(m.e, [(0, pl(busto, r, -.6, 4.3)), (t1 + .1, pl(alta, m, 7.6, 8.0, 5.2)), (t2, pl(frente, z, -1, 4.5), 1), (t3, pl(alta, m, 11.2, 8.4, 5.4), 1), (t3 + .8, pl(busto, z, .6, 4.1))], [pl(busto, l, .6, 4.1), pl(alta, m, 10.5, 8.8, 5.6)], [(t2 + .5, 9, .05)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
