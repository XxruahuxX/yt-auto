"""282 «¿Quién tuvo el mejor año de la historia?»: un cohete por cada año de récord.
Guion: guiones/282_mejor_ano_de_la_historia.yaml. Mbappé 66 (2025), Lewandowski 69 (2021), Cristiano 69 (2013), Pelé 75 (1958), Müller 85 (1972) y Messi 91 (2012)."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D = "282", .17

    def base(sc, n, dur, ls, ca=None, cb=None, etq=("", ""), F=(AZU, ROJ), **k):
        k.setdefault("marcas", tuple(range(10, 100, 10)))
        k.setdefault("sep", 2.6)
        m = cohetes(sc, n, dur, ls, D, etq, F, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("más") - .1, w("solo") - .1, w("primero") - .1
        ls = [([(0, 4), (.5, 12), (dur, v)], c) for v, c in ((34, AZU), (40, CEL), (36, ROJ), (32, VER))]
        m = base(sc, "gancho", dur, ls, sep=2.1)
        b, l, c, p = (de_pie(m, q, i, 3 + i, cara=x) for i, (q, x) in enumerate((("mbappe", "picaro"), ("messi", "enfadado"), ("cr", "grito"), ("pele", "feliz"))))
        for q in (b, l, c, p):
            caras(q, (t3, "grito"))
        caras(l, (t1, "picaro"), (t3, "picaro"))
        m.e.titulo("EL MEJOR AÑO", "DE LA HISTORIA")
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, c, -.45, 1.86)), (.5, pl(junto, m, 1, 11.0, 2.6, 3.3), 1), (t1, pl(busto, b, .6, 4.3), 1), (t2, pl(busto, p, -.6, 4.3), 1), (w("año") + .1, pl(junto, m, 1, 10.2, 2.0, 3.0)), (t3, pl(subiendo, l, 1), 1), (t3 + .8, pl(busto, l, -.6, 4.0))],
                     [pl(junto, m, 1, 10.6, 3.2, 3.2), pl(esquina, c, -1)], [(0, 200, .02)])

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        us, ts = [0, w("lewandowski") - .1, w("cristiano") - .1], [w("sesenta"), w("sesenta", 2), w("sesenta", 3)]
        Q = (("mbappe", "MBAPPÉ", 66, AZU, "2025", "celeste"), ("lewa", "LEWANDOWSKI", 69, NAR, "2021", "naranja"), ("cr_mad", "CRISTIANO", 69, MOR, "2013", "morado"))
        cl = [[(0, 30), (max(.05, t - .4), 36), (t + .25, q[2]), (99, q[2])] for t, q in zip(ts, Q)]
        m = base(sc, "tres", dur, [(c, q[3]) for c, q in zip(cl, Q)], sep=2.5)
        m.e.contadores([(q[1] if i != 1 else "LEWA", pasos((0, -1), (t, q[2])), q[3], 99) for i, (q, t) in enumerate(zip(Q, ts))])
        ps = [de_pie(m, q[0], i, 3 + i, cara="picaro") for i, q in enumerate(Q)]
        for p, q, t, t9 in zip(ps, Q, ts, us[1:] + [99]):
            caras(p, (t - .2, "grito"), (t + .5, "feliz"))
            m.e.cifra(t, t9 - .05, str(q[2]), q[1] + ", " + q[4], q[5])
        cor = []
        for i, (u, t) in enumerate(zip(us, ts)):
            cor += [(u, pl(busto, ps[i], (.6, .6, -.6)[i], 4.3), 1), (max(t + .25, u + .8), (pl(subiendo, ps[i], (1, -1, 1)[i]), pl(junto, m, 1, 10.6, 3.2, 2.9), pl(junto, m, 2, 10.6, 3.2, 2.9))[i])]
        return monta(m.e, cor, [pl(junto, m, 1, 10.6, 3.0, 2.9), pl(esquina, ps[2], -1)], [(t + .2, 7, .05) for t in ts])

    def s_pele(sc, dur):
        w = Reloj(N, "pele")
        t1, t2, t3 = w("setenta"), w("empezó") - .1, w("diecisiete")
        m = base(sc, "pele", dur, [([(0, 50), (.1, 50), (t1 + .3, 75), (99, 75)], VER), ([(0, 69)], MOR)], pasos((0, -1), (t1, 75)), [(0, 69)], ("PELÉ, 1958", "CRISTIANO, 2013"), (VER, MOR))
        p, c = de_pie(m, "pele_san", 0, 5, cara="grito"), de_pie(m, "cr_mad", 1, 4, cara="picaro")
        caras(p, (t1 + .5, "feliz"), (t2, "picaro"), (t3, "feliz"))
        caras(c, (t1, "sorpresa"), (t3, "sorpresa"))
        m.e.cifra(t1, t2 - .05, "75", "PELÉ, 1958", "verde")
        m.e.cifra(t3, 99, "17 AÑOS", "AL EMPEZAR 1958", "amarillo")
        return monta(m.e, [(0, pl(busto, p, .6, 4.3)), (t1 - .05, pl(junto, m, 0, 9.0, 3.0, 2.8), 1), (t2, pl(busto, p, -.5, 3.9, 1.55), 1), (t3, pl(cara, p, .45, 1.5))], [pl(esquina, p, 1), pl(busto, c, -.6, 4.3)], [(t1 + .25, 8, .05)])

    def s_muller(sc, dur):
        """Marca de 1972 y calendario corriendo hasta 2012."""
        w = Reloj(N, "muller")
        t0, t1, t2, t3 = w("müller") - .1, w("ochenta"), w("cuarenta") - .05, w("nadie") - .1
        m = base(sc, "muller", dur, [([(0, 75)], VER), ([(0, 50), (.1, 50), (t1 + .3, 85), (99, 85)], NEG)], [(0, 75)], pasos((0, -1), (t1, 85)), ("PELÉ, 1958", "MÜLLER, 1972"), (VER, NEG))
        p, g = de_pie(m, "pele_san", 0, 5, cara="picaro"), de_pie(m, "muller", 1, 6, cara="enfadado")
        caras(g, (t1 - .1, "grito"), (t2, "picaro"), (t3, "feliz"))
        caras(p, (t1, "sorpresa"), (t3, "triste"))
        m.e.cifra(t1, t2 - .05, "85", "GERD MÜLLER, 1972", "blanco")
        m.e.cifra(t2 + .05, 99, "{}", "Y NADIE LO PASA", "amarillo", [(t2 + .05, 1972), (dur - .35, 2011), (99, 2011)])
        return monta(m.e, [(0, pl(busto, p, .6, 4.3)), (t0, pl(busto, g, -.6, 4.3), 1), (t1 + .05, pl(junto, m, 1, 9.0, 3.0, 2.8)), (t2, pl(busto, g, .5, 4.1, 1.5), 1), (t3, pl(esquina, g, -1))], [pl(cara, g, -.45, 1.5), pl(junto, m, 1, 9.4, 3.0, 2.8)], [(t1 + .25, 8, .05)])

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t0, t1, t2 = w("dos") - .05, w("messi") - .1, w("noventa")
        cl = [(0, 50), (t1, 62), (t2 - .1, 84), (t2 + .35, 91), (99, 91)]
        m = base(sc, "messi", dur, [(cl, CEL), ([(0, 85)], NEG)], [(0, -1), (t2 - .11, -1), (t2 - .1, 84), (t2 + .35, 91), (99, 91)], [(0, 85)], ("MESSI, 2012", "MÜLLER, 1972"), (CEL, NEG))
        l, g = de_pie(m, "messi_bar", 0, 3, cara="enfadado"), de_pie(m, "muller", 1, 6, cara="picaro")
        caras(l, (t1, "grito"), (t2 + .5, "feliz"))
        caras(g, (t2, "sorpresa"))
        bota(l, t2 + .4, dur, .24)
        confeti_desde((1.3, 1.5, .55 + 91 * D + 1.5), 2.0, 3.4, 130, fr(t2 + .2), fr(dur) + 20, 21)
        m.e.cifra(t0, t1 - .03, "2012", "", "blanco")
        m.e.cifra(t2, 99, "¡91!", "MESSI, 2012", "amarillo")
        m.e.fx("golpe", t0=t2 + .1, dur=.35)
        return monta(m.e, [(0, pl(busto, g, -.6, 4.2)), (t1, pl(subiendo, l, 1), 1), (t2 - .05, pl(junto, m, 0, 9.0, 3.0, 2.8), 1), (t2 + .9, pl(busto, l, .6, 4.0, 1.55))], [pl(esquina, l, 1), pl(junto, m, 0, 9.6, 3.2, 2.8)], [(t2 + .1, 14, .06)])

    def s_cierre(sc, dur):
        """Balones que pasan cayendo junto al cohete, uno por cada cuatro días."""
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("cada"), w("durante") - .05, w("entero")
        m = base(sc, "cierre", dur, [([(0, 78), (dur, 91)], CEL)], [(0, 91)], [(0, 85)], ("MESSI, 2012", "EL SEGUNDO"), (CEL, NEG))
        l = de_pie(m, "messi_bar", 0, 3, cara="picaro")
        caras(l, (t1, "feliz"), (t3, "grito"))
        rng = random.Random(5)
        for i in range(26):
            o, t, x, y = pelota(f"gol{i}", .22), -.5 + i * .17, rng.choice((-1, 1)) * rng.uniform(1.0, 2.1), rng.uniform(-1.2, .9)
            for f in range(1, fr(dur) + 6):
                u = (f - 1) / FPS - t
                key(o, f, location=(x, y, .55 + m.zs[0]((f - 1) / FPS) + 6.2 - 5.5 * u) if 0 < u < 1.9 else (3 * i, 0, -70), rotation_euler=(5 * u, 3 * u, 0))
        m.e.cifra(t1, t2 - .05, "CADA 4 DÍAS", "UN GOL DE MESSI", "celeste")
        m.e.cifra(t3, 99, "91 GOLES", "EN UN SOLO AÑO", "amarillo")
        return monta(m.e, [(0, pl(busto, l, .6, 4.2)), (t2, pl(subiendo, l, -1), 1), (t3, pl(cara, l, -.45, 1.5), 1)], [pl(junto, m, 0, 8.4, 3.2, 2.9), pl(busto, l, -.6, 3.9)], [(t3, 9, .04)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
