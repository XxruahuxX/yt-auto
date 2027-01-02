"""297 «¿Cuánto costó Messi en toda su carrera?»: una bola de nieve por jugador, con los millones de sus traspasos.
Guion: guiones/297_cuanto_costo_messi.yaml. Cristiano 19 + 94 + 117 + 17 = 247; Neymar 88 + 222 + 90 = 400; Messi, 0."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, CRI, NEY = "297", 247, 400
    TRES = (("CRISTIANO", ROJ), ("NEYMAR", NAR), ("MESSI", CEL))

    def base(sc, n, dur, ls, cols, cont=None, k=.0046, **kk):
        kk.setdefault("noche", True)
        m = nieve(sc, n, dur, ls, ("", ""), (CEL, ROJ), cols, k=k, **kk)
        if cont:
            m.e.contadores([(x, cl, c, 99) for (x, c), cl in zip(TRES, cont)])
        return m

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = separa(w("cristiano") - .1, w("neymar") - .1, w("messi") - .1)
        m = base(sc, "gancho", dur, [[(0, 20), (dur, 150)], [(0, 0)], [(0, 40), (dur, 230)]], (ROJ, CEL, NAR), sep=2.5)
        c, l, n = m.monta("cr", 0, 4, cara="picaro"), m.monta("messi", 1, 3, cara="picaro"), m.monta("neymar_bra", 2, 8, cara="picaro")
        for p, x, t, t9, q in ((c, "CRISTIANO", t1, t2, ROJ), (n, "NEYMAR", t2, t3, NAR), (l, "MESSI", t3, 99, CEL)):
            caras(p, (t, "grito"))
            nombre(m.e, t + .05, t9 - .04, x, p, q)
        m.e.titulo("¿CUÁNTO COSTÓ MESSI", "EN TODA SU CARRERA?")
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, l, -.45, 1.72)), (.5, pl(bolas, m, 9.8, 2.4, 2.0), 1), (w("clubes") - .1, pl(carrera, c, 1)), (t1, pl(busto, c, .6, 4.3), 1), (t2, pl(busto, n, -.6, 4.2), 1), (t3, pl(busto, l, .6, 4.2), 1)], [pl(bolas, m, 10.0, 2.6, 2.1), pl(rodando, n, -1, -1.2)], [(0, 9, .05)])

    def s_cris(sc, dur):
        """Cuatro traspasos: cuatro tirones."""
        w = Reloj(N, "cris")
        t1, t2 = w("cuatro") - .05, w("doscientos")
        ts, vs = [t1 + i * max(.18, (t2 - .1 - t1) / 4) for i in range(4)], (19, 113, 230, CRI)
        cl = [(0, 0)] + [x for t, a, b in zip(ts, (0,) + vs, vs) for x in ((t, a), (t + .14, b))] + [(99, CRI)]
        m = base(sc, "cris", dur, [cl], (ROJ,), [[(0, 0)] + cl[1:], [(0, -1)], [(0, -1)]], .0066)
        c = m.monta("cr", 0, 4, cara="picaro")
        caras(c, (t1, "sorpresa"), (t2, "grito"), (t2 + .7, "feliz"))
        m.e.cifra(t1, t2 - .05, "4 TRASPASOS", "19 + 94 + 117 + 17", "blanco")
        m.e.cifra(t2, 99, "247 M€", "CRISTIANO", "rojo")
        m.e.fx("golpe", t0=t2, dur=.3)
        return monta(m.e, [(0, pl(busto, c, .6, 4.3)), (t1, pl(toma, (1.0, 7.4, 1.9), (.8, 6.9, 1.8), (0, 0, 1.5), sigue=m.centro, lente=25), 1), (t2, pl(busto, c, -.6, 4.1, 1.5), 1)], [pl(rodando, c, 1, -1.8), pl(toma, (-1.0, 7.8, 2.1), (-.8, 7.2, 2.0), (0, 0, 1.7), sigue=m.centro, lente=25)], [(t, 5, .04) for t in ts])

    def s_ney(sc, dur):
        w = Reloj(N, "ney")
        ts, t9 = [w("ochenta"), w("doscientos"), w("noventa")], w("cuatrocientos")
        cl = cuenta(ts, (88, 222, 90), 0, .35)
        m = base(sc, "ney", dur, [[(0, CRI)], cl], (ROJ, NAR), [[(0, CRI)], cl, [(0, -1)]], .0046)
        c, n = m.monta("cr", 0, 4, cara="picaro"), m.monta("neymar_bra", 1, 8, cara="picaro")
        caras(n, (ts[1], "grito"), (t9, "feliz"))
        caras(c, (ts[1] + .2, "sorpresa"))
        for t, t8, v, q in zip(ts, ts[1:] + [t9], (88, 222, 90), ("AL BARÇA, 2013", "AL PSG, 2017", "AL HILAL, 2023")):
            m.e.cifra(t, t8 - .05, f"+{v} M€", q, "blanco")
        m.e.cifra(t9, 99, "400 M€", "NEYMAR", "naranja")
        m.e.fx("golpe", t0=t9, dur=.35)
        return monta(m.e, [(0, pl(busto, n, -.6, 4.3)), (ts[0] + .1, pl(bolas, m, 8.8, 2.2, 1.9), 1), (ts[1], pl(busto, n, .6, 4.2, 1.5), 1), (ts[2] - .05, pl(bolas, m, 9.6, 2.4, 2.2), 1), (t9, pl(busto, n, -.6, 4.0, 1.5), 1)], [pl(carrera, n, -1), pl(bolas, m, 9.8, 2.4, 2.3)], [(t + .1, 8, .05) for t in ts])

    def s_raro(sc, dur):
        """Messi cambia de camiseta y su bola no crece."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("barça") - .1, w("psg") - .05, w("miami") - .1
        t1, t2, t3 = separa(t1, t2, t3)
        m = base(sc, "raro", dur, [[(0, 0)]], (CEL,), [[(0, CRI)], [(0, NEY)], [(0, -1)]], .0046)
        ps = [m.monta("messi_bar", 0, 3, t1=t2, cara="picaro"), m.monta("messi_psg", 0, 3, t0=t2, t1=t3, cara="sorpresa"), m.monta("messi_mia", 0, 3, t0=t3, cara="picaro")]
        for p, t in zip(ps[1:], (t2, t3)):
            humo(Vector(p.pos(t)) + Vector((0, .5, .9)), t, (250, 250, 250), 14, .9, 12)
        m.e.cifra(t1, t2 - .05, "BARÇA", "DESDE LA CANTERA", "rojo")
        m.e.cifra(t2, t3 - .05, "PSG", "SIN TRASPASO", "celeste")
        m.e.cifra(t3, 99, "MIAMI", "SIN TRASPASO", "blanco")
        return monta(m.e, [(0, pl(busto, ps[0], .6, 4.2)), (t1, pl(toma, (.8, 6.4, 1.7), (.6, 5.9, 1.6), (0, 0, 1.25), sigue=m.centro, lente=26), 1), (t2 + .02, pl(busto, ps[1], -.6, 4.2, 1.5), 1), (t3 + .02, pl(busto, ps[2], .6, 4.1, 1.5), 1)], [pl(rodando, ps[0], 1, -.3, 4.2), pl(toma, (-.8, 6.2, 1.6), (-.6, 5.8, 1.5), (0, 0, 1.25), sigue=m.centro, lente=26)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("cero"), w("nunca") - .08, w("traspaso") - .1
        m = base(sc, "cierre", dur, [[(0, CRI)], [(0, 0)], [(0, NEY)]], (ROJ, CEL, NAR), [[(0, CRI)], [(0, NEY)], pasos((0, -1), (t1, 0))], .0038, sep=3.2)
        c, l, n = m.monta("cr", 0, 4, cara="picaro"), m.monta("messi", 1, 3, cara="picaro"), m.monta("neymar_bra", 2, 8, cara="picaro")
        caras(l, (t1, "feliz"), (t3, "grito"))
        for p in (c, n):
            caras(p, (t1 + .1, "sorpresa"))
        confeti_desde((0, m.yt(t1) + 2.5, 0), 2.6, 3.4, 130, fr(t1), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "¡0 €!", "MESSI", "amarillo")
        m.e.cifra(t2, 99, "0 TRASPASOS", "PAGADOS POR MESSI", "celeste")
        m.e.fx("golpe", t0=t1, dur=.35)
        return monta(m.e, [(0, pl(bolas, m, 9.6, 2.2, 1.9)), (t2, pl(busto, l, .6, 4.1, 1.5), 1), (t3, pl(bolas, m, 9.0, 1.8, 1.9), 1)], [pl(busto, l, -.6, 3.9, 1.5), pl(carrera, c, 1)], [(t1, 10, .05)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
