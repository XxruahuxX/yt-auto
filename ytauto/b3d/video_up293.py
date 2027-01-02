"""293 «Seguidores: ¿Cristiano solo o los ocho clubes más grandes?»: cohetes que suben con millones de seguidores.
Guion: guiones/293_seguidores_cristiano_vs_clubes.yaml. Madrid 181, Barça 149, PSG 67, United 66, Juventus 59, City 57, Liverpool 48 y Bayern 46: 674 millones. Cristiano, 680."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, OCHO, CRI = "293", .021, 674, 680
    CLUB = (("mbappe_mad", "REAL MADRID", 181, MOR), ("lamine_bar", "BARÇA", 149, GRB), ("psg", "PSG", 67, AZU), ("united", "UNITED", 66, ROJ), ("juve", "JUVENTUS", 59, NEG),
            ("haaland_cit", "CITY", 57, CEL), ("liverpool", "LIVERPOOL", 48, ROJ), ("bayern", "BAYERN", 46, ROJ))

    def base(sc, n, dur, ls, ca=None, cb=None, etq=("CRISTIANO", "LOS 8 CLUBES"), F=(NAR, AZU), **k):
        k.setdefault("marcas", tuple(range(100, 800, 100)))
        k.setdefault("sep", 2.7)
        m = cohetes(sc, n, dur, ls, D, etq, F, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cristiano") - .1, w("ocho") - .1, w("mundo") - .15
        m = base(sc, "gancho", dur, [([(0, 20), (.5, 90), (dur, 300)], MOR), ([(0, 30), (.5, 110), (dur, 320)], NAR), ([(0, 15), (.5, 80), (dur, 290)], GRB)], sep=2.5)
        a, c, b = (de_pie(m, q, i, 3 + i, cara=x) for i, (q, x) in enumerate((("mbappe_mad", "picaro"), ("cr_nas", "grito"), ("lamine_bar", "feliz"))))
        caras(c, (t1, "grito"), (t2 + .3, "sorpresa"))
        for p in (a, b):
            caras(p, (t2, "grito"))
        m.e.titulo("SEGUIDORES: ¿CRISTIANO", "O LOS 8 MAYORES CLUBES?")
        nombre(m.e, t1 + .05, t2 - .05, "CRISTIANO", c, NAR)
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, c, -.45, 1.86)), (.5, pl(junto, m, 1, 10.6, 2.6, 3.2), 1), (w("seguidores") - .1, pl(esquina, a, 1)), (t1, pl(busto, c, -.6, 4.3), 1), (t2, pl(busto, a, .6, 4.3), 1), (t2 + .7, pl(busto, b, -.6, 4.3)), (t3, pl(junto, m, 1, 10.4, 2.6, 3.1))],
                     [pl(subiendo, c, 1), pl(junto, m, 1, 10.6, 3.0, 3.1)], [(0, 200, .02)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        us, ts = [0, w("barça") - .15], [w("ciento"), w("ciento", 2)]
        cl = [[(0, 20), (max(.05, t - .4), 30), (t + .5, q[2]), (99, q[2])] for t, q in zip(ts, CLUB)]
        m = base(sc, "dos", dur, [(c, q[3]) for c, q in zip(cl, CLUB)], [(0, -1)], cuenta(ts, (181, 149)))
        ps = [de_pie(m, q[0], i, 3 + i, cara="picaro") for i, q in enumerate(CLUB[:2])]
        cor = []
        for i, (p, q, u, t, t9) in enumerate(zip(ps, CLUB, us, ts, [us[1], 99])):
            caras(p, (t - .1, "grito"), (t + .6, "feliz"))
            m.e.cifra(t, t9 - .05, f"{q[2]} M", q[1], ("morado", "rojo")[i])
            cor += [(u, pl(busto, p, (.6, -.6)[i], 4.3), 1), (max(t + .3, u + .8), pl(junto, m, i, 9.2, 3.0, 2.8))]
        return monta(m.e, cor, [pl(esquina, ps[0], 1), pl(subiendo, ps[1], -1)], [(t + .45, 7, .05) for t in ts])

    def s_ocho(sc, dur):
        """Seis clubes más, uno por nombre, y el contador del grupo hasta 674."""
        w = Reloj(N, "ocho")
        nn = ("psg", "united", "juventus", "city", "liverpool", "bayern")
        ts, t9 = separa(*[w(x) for x in nn], m=.38), w("seiscientos")
        cl = [[(0, 12), (max(.05, t - .25), 16), (t + .3, q[2]), (99, q[2])] for t, q in zip(ts, CLUB[2:])]
        m = base(sc, "ocho", dur, [(c, q[3]) for c, q in zip(cl, CLUB[2:])], [(0, -1)], cuenta(ts, [q[2] for q in CLUB[2:]], 330, .25), sep=1.75, marcas=(50, 100))
        ps = [de_pie(m, q[0], i, 3 + i, cara="picaro") for i, q in enumerate(CLUB[2:])]
        for p, t in zip(ps, ts):
            caras(p, (t - .05, "grito"), (t9, "grito"))
        for (q, t, u) in zip(CLUB[2:], ts, ts[1:] + [t9]):
            m.e.cifra(t, u - .03, f"+{q[2]} M", q[1], "blanco")
        m.e.cifra(t9, 99, "674 M", "ENTRE LOS OCHO", "amarillo")
        m.e.fx("golpe", t0=t9, dur=.35)
        cor = [(0, pl(junto, m, 2, 13.6, 2.8, 2.9), 1)] + [(t - .06, pl(busto, p, (.5, -.5)[i % 2], 4.0), 1) for i, (p, t) in enumerate(zip(ps, ts))]
        return monta(m.e, cor + [(t9 - .05, pl(junto, m, 2, 13.4, 2.6, 2.6), 1), (t9 + .95, pl(esquina, ps[0], 1))], [pl(esquina, ps[5], -1), pl(junto, m, 2, 13.0, 2.8, 2.7)], [(t9 + .1, 10, .05)])

    def s_raro(sc, dur):
        """Doce personas en la plataforma: una salta y se pone dorada."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("cristiano") - .1, w("una") - .1, w("doce") - .05
        m = base(sc, "raro", dur, [([(0, 0), (99, 0)], NAR)], [(0, -1)], [(0, OCHO)], marcas=())
        c = de_pie(m, "cr_nas", 0, 4, cara="enfadado")
        caras(c, (t1, "picaro"), (t3, "feliz"))
        pi = [mat(f"gp{i}", srgb(*x), .5) for i, x in enumerate(((250, 206, 178), (206, 152, 112), (112, 72, 48)))]
        ro, oro = mat("gr", srgb(150, 158, 178), .6), mat("go", srgb(255, 200, 40), .35, emit=.5)
        for i in range(12):
            g = PI / 2 + (i - 5.5) * .235
            v = vacio(f"gente{i}", (0, 0, 0))
            torno(f"gc{i}", [(0, 0), (.2, 0), (.24, .25), (.15, .6), (0, .66)], oro if i == 6 else ro, 20, (0, 0, 0)).parent = v
            esfera(f"gh{i}", (0, 0, .84), (.21,) * 3, pi[i % 3], v, 18)
            for s in (-1, 1):
                esfera(f"gj{i}{s}", (s * .08, .18, .88), (.045, .03, .06), mat("gj", srgb(20, 16, 20), .3), v, 10)
            for f in range(1, fr(dur) + 6):
                t = (f - 1) / FPS
                z = .45 * abs(math.sin((t - t3) * 7)) if i == 6 and t > t3 else .05 * abs(math.sin(t * 5 + i))
                key(v, f, location=(3.5 * math.cos(g), 3.5 * math.sin(g) - .4, .12 + z))
        m.e.cifra(t3, 99, "1 DE CADA 12", "PERSONAS DEL PLANETA", "amarillo")
        med = lambda t: Vector((0, 0, 0))
        return monta(m.e, [(0, pl(busto, c, -.6, 4.2)), (t1, pl(toma, (.8, 10.6, 3.4), (.5, 10.0, 3.3), (0, 0, 2.9), lente=25), 1), (t2, pl(toma, (4.4, 5.0, 1.6), (3.9, 5.3, 1.5), (.3, 2.9, .85), (-.3, 2.9, .9), lente=27), 1), (t3 + .35, pl(toma, (.1, 10.0, 2.5), (0, 9.4, 2.4), (0, 0, 2.1), lente=25))],
                     [pl(busto, c, .6, 4.1), pl(toma, (-.8, 9.8, 3.0), (-.5, 9.2, 2.9), (0, 0, 2.6), lente=25)], [(t3, 7, .03)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("seiscientos"), w("gana") - .05, w("solo") - .05
        cl = [(0, 430), (t1 - .1, 520), (t1 + .8, CRI), (99, CRI)]
        m = base(sc, "cierre", dur, [(cl, NAR), ([(0, OCHO)], AZU)], [(0, -1), (t1 - .11, -1), (t1 - .1, 520), (t1 + .8, CRI), (99, CRI)], [(0, OCHO)])
        c, a = de_pie(m, "cr_nas", 0, 4, cara="enfadado"), de_pie(m, "mbappe_mad", 1, 3, cara="picaro")
        caras(c, (t1, "grito"), (t2 + .2, "feliz"))
        caras(a, (t1 + .6, "sorpresa"), (t2 + .4, "triste"))
        bota(c, t2, dur, .24)
        confeti_desde((1.35, 1.5, .55 + CRI * D + 1.5), 2.0, 3.4, 130, fr(t1 + .8), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "{} M", "CRISTIANO SOLO", "naranja", cl[1:])
        m.e.cifra(t2, 99, "¡GANA ÉL SOLO!", "680 CONTRA 674 MILLONES", "amarillo")
        m.e.fx("golpe", t0=t1 + .7, dur=.35)
        return monta(m.e, [(0, pl(subiendo, c, 1)), (t1, pl(junto, m, 1, 9.4, 3.0, 2.7), 1), (t2, pl(busto, c, .6, 4.1, 1.55), 1), (t3 + .35, pl(junto, m, 1, 9.0, 3.0, 2.8))], [pl(esquina, c, 1), pl(busto, a, -.6, 4.2)], [(t1 + .7, 12, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
