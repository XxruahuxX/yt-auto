"""242 «Messi solo contra equipos enteros»: Liga 2011-12; cada gol, un palmo de columna; el agua sube hasta los 50 de Messi.
Guion: guiones/242_messi_vs_equipos.yaml. 13 equipos por debajo de 50: del Athletic (49) al Racing (28). Campeón, el Real Madrid (121 goles)."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, F, ETQ, D = "242", (GRB, VER), ("MESSI", "EQUIPO ENTERO"), .07
    R, B, V, A = (212, 28, 40), BLA, (0, 142, 84), (30, 90, 190)
    EQ = {k: (lambda k=k, v=v: jug(k, v[0], v[1], v[2], v[3], v[4], **v[5])) for k, v in {
        "athletic": (R, "9", "rapado", "negro", "clara", dict(pan=(24, 24, 30), med=(24, 24, 30), ray=(B, 9), bar=True)),
        "sevilla": (B, "7", "rapado", "negro", "oscura", dict(rib=R)),
        "betis": (V, "10", "pinchos", "castano", "clara", dict(pan=B, med=V, ray=(B, 9))),
        "sociedad": (A, "8", "raya", "rubio", "clara", dict(pan=B, med=A, ray=(B, 7))),
        "espanyol": ((70, 140, 220), "6", "rapado", "negro", "media", dict(pan=(70, 140, 220), med=B, ray=(B, 7))),
        "osasuna": (R, "5", "raya", "negro", "clara", dict(pan=(24, 32, 80), med=(24, 24, 30), bar=True)),
        "mallorca": ((226, 30, 40), "11", "pinchos", "negro", "morena", dict(pan=(24, 24, 30), med=(24, 24, 30))),
        "sporting": (R, "4", "rapado", "castano", "clara", dict(pan=(30, 60, 160), med=R, ray=(B, 7))),
        "getafe": ((24, 70, 170), "3", "raya", "negro", "media", dict()),
        "villarreal": ((252, 220, 40), "2", "pinchos", "rubio", "clara", dict()),
        "zaragoza": (B, "10", "raya", "rubio", "clara", dict(pan=(30, 60, 160), med=(30, 60, 160), rib=(30, 60, 160))),
        "granada": (R, "9", "rapado", "negro", "negra", dict(pan=A, med=B, ray=(B, 7))),
        "racing": (B, "7", "pinchos", "negro", "clara", dict(pan=(24, 24, 30), med=(24, 24, 30), rib=V))}.items()}

    def agua(sc, n, dur, ls, cl, ca=None, cb=None, D=D, **k):
        k.setdefault("tema", "glaciar")
        m = inundacion(sc, n, dur, ls, cl, D, ETQ, F, col=(24, 140, 190), **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t = [w("equipos"), w("menos"), w("messi") - .15]
        m = agua(sc, "gancho", dur, [(36, AZU, "ZARAGOZA"), (28, VER, "RACING"), (50, GRB, "MESSI"), (35, NAR, "GRANADA"), (49, ROJ, "ATHLETIC")], [(0, -4), (dur, 2)], sep=1.62)
        ps = [m.sobre(q, i, 11 + i, alto=1.8) for i, q in enumerate((EQ["zaragoza"], EQ["racing"], "messi_bar", EQ["granada"], EQ["athletic"]))]
        for p, x in zip(ps, ("sorpresa", "enfadado", "picaro", "sorpresa", "enfadado")):
            p.expresion(1, x)
        caras(ps[2], (t[2] + .1, "grito"))
        brazos_arriba(ps[2], fr(t[2] + .15), 2.3)
        e = m.e
        e.titulo("¿MENOS GOLES", "QUE MESSI SOLO?")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, ps[2], .45, 1.74), busto(t[0], ps[1], .8), busto(t[1], ps[4], -.8), dict(busto(t[2], ps[2], .5, 4.3, 1.62), fin=4.567), toma(w("solo") - .05, (.5, 5.4, 4.2), (.2, 5.0, 4.0), (0, 0, -.2), sigue=ps[2].pos, lente=20)], latigos=t + [w("solo") - .05], temblores=[(0, 9, .05)])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t1, t2 = w("cincuenta"), w("sube")
        m = agua(sc, "messi", dur, [(36, AZU, "ZARAGOZA"), (50, GRB, "MESSI"), (35, NAR, "GRANADA")], [(0, 2), (t2, 3), (dur, 12)], [(0, 0), (t1 - .5, 0), (t1 + .3, 50)], sep=1.85)
        a, l, b = m.sobre(EQ["zaragoza"], 0, 11, alto=1.8), m.sobre("messi_bar", 1, 3), m.sobre(EQ["granada"], 2, 13, alto=1.8)
        caras(l, (0, "picaro"), (t1, "grito"))
        for p in (a, b):
            caras(p, (0, "enfadado"), (t2, "sorpresa"))
        e = m.e
        e.cifra(w("dos"), t1 - .15, "LIGA 2011-12", "", "blanco")
        e.cifra(t1, t2 - .1, "50", "GOLES DE MESSI", "amarillo")
        e.grito(t2, 99, "¡SUBE EL AGUA!", "celeste", 1100)
        e.planos([dict(busto(0, l, .5, 4.2), fin=3.667), subiendo(w("once") - .05, l), cara(w("messi") - .1, l, -.45), toma(t1, (.5, 4.8, 3.7), (.2, 4.4, 3.5), (0, 0, -.4), sigue=l.pos, lente=20), toma(t2 - .15, (-2.2, 8.0, 3.0), (-1.8, 7.4, 3.4), (0, 0, 2.8), lente=24)], latigos=[w("once") - .05, t1, t2 - .15])
        return e

    def s_caen(sc, dur):
        w = Reloj(N, "caen")
        t = [w("veintiocho"), w("treinta"), w("treinta", 2), w("al")]
        m = agua(sc, "caen", dur, [(28, VER, "RACING"), (35, NAR, "GRANADA"), (36, AZU, "ZARAGOZA")], [(0, 14), (t[3] - .4, 24), (t[3] + .1, 37.5), (dur, 39)], [(0, 50)],
                 [(0, 0), (t[0] - .3, 0), (t[0], 28), (t[1] - .1, 28), (t[1] + .1, 35), (t[2], 35), (t[2] + .1, 36)])
        ps = [m.sobre(EQ[q], i, 11 + i, cae=t[3] - .2 + .1 * i, alto=1.8, cara="enfadado") for i, q in enumerate(("racing", "granada", "zaragoza"))]
        e = m.e
        for i, (x, y, v, tx) in enumerate(((t[0], w("granada") - .05, "28", "RACING"), (t[1], w("zaragoza") - .05, "35", "GRANADA"), (t[2], t[3] - .1, "36", "ZARAGOZA"))):
            e.cifra(x, y, v, tx, ("verde", "naranja", "celeste")[i])
            caras(ps[i], (x, "picaro"))
        e.grito(t[3], 99, "¡AL AGUA!", "amarillo", 1100)
        e.planos([busto(0, ps[0], .8, 4.2), busto(w("granada") - .08, ps[1], .5, 4.2), busto(w("zaragoza") - .08, ps[2], -.7, 4.2), toma(t[3] - .35, (.3, 7.8, 4.4), (.2, 7.2, 4.2), (0, .4, 2.75), lente=24)],
                 latigos=[w("granada") - .08, w("zaragoza") - .08, t[3] - .35], temblores=[(t[3] + .3, 12, .05)])
        return e

    def s_athletic(sc, dur):
        w = Reloj(N, "athletic")
        t = [w("betis"), w("sevilla"), w("al"), w("athletic"), w("cuarenta"), w("por")]
        m = agua(sc, "athletic", dur, [(47, VER, "BETIS"), (48, ROJ, "SEVILLA"), (49, NAR, "ATHLETIC"), (50, GRB, "MESSI")], [(0, 44), (t[2] - .2, 46.4), (t[2] + .1, 48.4), (t[4], 48.6), (t[5] - .1, 49.4), (dur, 49.6)],
                 [(0, 50)], [(0, 47), (t[1], 47), (t[1] + .1, 48), (t[4] - .1, 48), (t[4] + .1, 49)], D=.3, z0=-11.0, sep=1.75)
        ps = [m.sobre(EQ["betis"], 0, 11, cae=t[2] - .1, alto=1.8), m.sobre(EQ["sevilla"], 1, 12, cae=t[2] + .02, alto=1.8), m.sobre(EQ["athletic"], 2, 13, cae=t[5] - .1, alto=1.82), m.sobre("messi_bar", 3, 3, cara="picaro")]
        caras(ps[2], (0, "feliz"), (t[2] + .2, "picaro"), (t[4], "enfadado"))
        caras(ps[3], (t[5], "grito"))
        z = m.z0 + 49 * m.D
        e = m.e
        e.grito(t[2], t[3] - .1, "¡AL AGUA!", "amarillo", 1100)
        e.cifra(t[4], t[5] - .1, "49", "ATHLETIC", "rojo")
        e.cifra(t[5], 99, "¡POR 1 GOL!", "49 CONTRA 50", "amarillo")
        e.fx("golpe", t0=t[5], dur=.35)
        e.planos([toma(0, (.6, 8.6, z + 1.8), (.3, 8.0, z + 1.7), (0, 0, z + .8), lente=24), busto(t[3] - .1, ps[2], -.6, 4.2), toma(t[5] - .3, (-1.4, 6.8, z + 1.8), (-1.3, 6.3, z + 1.7), (-1.5, .3, z + .8), lente=25)],
                 latigos=[t[3] - .1, t[5] - .3], temblores=[(t[2] + .3, 10, .05), (t[5] + .3, 9, .05)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2 = w("no"), w("ganó", 2)
        m = agua(sc, "raro", dur, [(50, GRB, "MESSI"), (121, AZU, "MADRID")], [(0, 6), (dur, 8)], [(0, 50)], [(0, -1), (t2 - .01, -1), (t2, 60), (t2 + .6, 121)], D=.034, sep=2.3)
        l, c = m.sobre("messi_bar", 0, 3), m.sobre("cr_mad", 1, 4)
        premios(c, "liga", 1, t2, dur, s=1.7)
        caras(l, (0, "feliz"), (t1, "triste"), (t2, "sorpresa"))
        caras(c, (0, "picaro"), (t2, "grito"))
        brazos_arriba(c, fr(t2 + .1), 2.3)
        e = m.e
        e.cifra(t1, t2 - .1, "NI LA LIGA", "SE LLEVÓ", "rojo")
        e.cifra(t2, 99, "121", "GOLES DEL MADRID", "amarillo")
        e.planos([dict(busto(0, l, .6, 4.2), fin=2.8), cara(t1 - .05, l, -.45), toma(t2 - .15, (.5, 9.4, 4.0), (.3, 8.8, 4.2), (0, 0, 3.75), lente=24)], latigos=[0, t2 - .15])
        return e

    def s_cierre(sc, dur):
        """Los trece, asomando uno a uno alrededor de la columna de Messi."""
        w = Reloj(N, "cierre")
        t1, t2 = w("solo"), w("trece", 2)
        m = agua(sc, "cierre", dur, [(50, GRB, "MESSI")], [(0, 47)], z0=-1.6)
        l = m.sobre("messi_bar", 0, 3, cara="picaro")
        caras(l, (t1, "grito"), (t2, "feliz"))
        jarras(l, 1)
        ts = [.12 + (t1 - .1) * i / 12 for i in range(13)]
        sitios = [(-2.9, -.9), (2.9, -.9), (-1.75, -1.3), (1.75, -1.3), (-3.1, .5), (3.1, .5), (-1.95, .35), (1.95, .35), (-2.5, 1.75), (2.5, 1.75), (-1.25, 1.75), (1.25, 1.75), (-.95, -2.3)]
        for i, (k, (x, y)) in enumerate(zip(EQ, sitios)):
            def pos(t, i=i, x=x, y=y):
                u = max(0, min(1, (t - ts[i]) / .3))
                return Vector((x, y, m.nv(t) - 1.05 - 1.4 * (1 - u) + .35 * math.sin(u * PI) + .06 * math.sin(t * 5 + i)))
            p = pon(m.e, EQ[k], pos, dur, 20 + i, alto=1.8, cara=("sorpresa", "enfadado", "triste")[i % 3])
            agita(p, ts[i], dur, .16)
        e = m.e
        e.cifra(.1, t2 - .1, "{}", "EQUIPOS ENTEROS", "blanco", [(0, 0), (.12, 0), (ts[-1], 13)])
        e.cifra(t2, 99, "¡13!", "CONTRA UNO SOLO", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        z = m.alt(0, 0)
        e.planos([toma(0, (.6, 10.8, z + 3.2), (.2, 9.6, z + 2.9), (0, 0, z - .1), lente=25), busto(w("un") - .1, l, .5, 4.4), toma(t2 - .15, (0, 9.2, z + 3.0), (0, 10.0, z + 3.2), (0, 0, z + .0), lente=25)], latigos=[w("un") - .1, t2 - .15], temblores=[(t2, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
