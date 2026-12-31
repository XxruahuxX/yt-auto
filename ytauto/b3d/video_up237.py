"""237 «¿Cuántos de los 1.283 goles de Pelé eran de verdad?»: un tubo lleno de balones del que se van sacando los que no cuentan.
Guion: guiones/237_goles_de_pele.yaml. 757 oficiales, 14 con el ejército, 446 amistosos con el Santos y 67 exhibiciones. Messi 937, Cristiano 992."""
from . import duelo as du
from .duelo import bpy

TODOS, OFI, MES, CRI = 1283, 757, 937, 992

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, D = "237", .0071
    INT = lambda: jug("inter", (24, 70, 170), "10", "raya", "castano", "clara", pan=(20, 20, 26), med=(20, 20, 26), ray=((20, 20, 26), 7))
    BAR = lambda: jug("barsa", AZB, "8", "rapado", "negro", "clara", **_B_)
    _B_ = dict(pan=AZB, med=AZB, rib=ORO, ray=(GRB, 9))

    def base(sc, n, dur, ls, ca=None, cb=None, etq=("PELÉ", "OFICIALES"), F=(NAR, VER), D=D, **k):
        m = tubos(sc, n, dur, ls, D, etq, F, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def tubo(t, i, m, d=9.8, x=.5, lente=24, mz=4.3, z=4.4):
        return toma(t, (m.xs[i] + x, d, z), (m.xs[i] + x * .7, d - .7, z), (m.xs[i], 0, mz), lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("mil"), w("verdad") - .5
        cl = [(0, 300), (t1, 640), (w("goles"), TODOS), (dur, TODOS)]
        m = base(sc, "gancho", dur, [(cl, NAR)])
        p = m.encima("pele_san", 0, 1)
        caras(p, (0, "feliz"), (t1, "grito"), (t2, "sorpresa"))
        e = m.e
        e.titulo("¿PELÉ METIÓ", "1.283 GOLES?")
        e.cifra(t1, w("cuántos") - .1, "1283", "SEGÚN PELÉ", "amarillo")
        e.cifra(t2, 99, "¿DE VERDAD?", "", "blanco")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([busto(0, p, .8, 4.4, 1.6), subiendo(t1 - .15, p, y=3.6), torre(w("doscientos") + .2, 5.0), vertigo(w("ochenta") + .2, p), busto(t2 - .1, p, -.6, 4.0, 1.6)], latigos=[t1 - .15, w("ochenta") + .2, t2 - .1], temblores=[(0, 9, .05)])
        return e

    def saca(m, t, n=16, col=(250, 250, 252), semilla=3):
        """Balones que salen disparados del tubo hacia la cámara y a los lados."""
        rng = random.Random(semilla)
        for i in range(n):
            o = pelota(f"fu{semilla}{i}", .205)
            a, v = rng.uniform(-.5 * PI, 1.5 * PI), rng.uniform(2.4, 5.2)
            vx, vy, vz = math.cos(a) * v, abs(math.sin(a)) * v * .8 + .6, rng.uniform(3, 7)
            ti = t + rng.uniform(0, .45)
            z0 = m.nivel[0](ti) - rng.uniform(0, .8)
            key(o, 1, location=(0, 0, -70))
            key(o, fr(ti) - 1, location=(0, 0, -70))
            for k in range(0, 40, 2):
                u = k / FPS
                key(o, fr(ti) + k, location=(m.xs[0] + vx * u, .5 + vy * u, z0 + vz * u - 6.5 * u * u), rotation_euler=(9 * u, 5 * u, 0))
            key(o, fr(ti) + 41, location=(0, 0, -70))

    def s_ejercito(sc, dur):
        w = Reloj(N, "ejercito")
        t1, t2 = w("catorce"), w("fuera")
        cl = [(0, TODOS), (t2, TODOS), (t2 + .3, TODOS - 14)]
        m = base(sc, "ejercito", dur, [(cl, NAR)], cl)
        p = m.encima(lambda: jug("pele", (96, 112, 66), "10", "rapado", "negro", "negra", rib=(60, 72, 40)), 0, 1, alto=1.73)
        saca(m, t2, 9, semilla=4)
        caras(p, (0, "feliz"), (t1 + .5, "picaro"), (t2, "sorpresa"))
        e = m.e
        e.cifra(t1, w("contra") - .05, "14", "CON EL EJÉRCITO", "verde")
        e.cifra(w("contra"), t2 - .1, "14", "CONTRA SOLDADOS", "verde")
        e.grito(t2, 99, "¡FUERA!", "rojo", 1100)
        e.fx("golpe", t0=t2, dur=.35)
        z = m.nivel[0](0)
        e.planos([dict(busto(0, p, .8, 4.2, 1.6), fin=2.233), cara(w("contra") - .05, p, -.45), toma(t2 - .3, (1.0, 7.4, z + .9), (.8, 6.8, z + .8), (0, 0, z + .35), lente=25)], latigos=[0, t2 - .3], temblores=[(t2, 10, .06)])
        return e

    def s_amistosos(sc, dur):
        w = Reloj(N, "amistosos")
        t1, t2 = w("cuatrocientos"), w("fuera")
        cl = [(0, TODOS - 14), (t2 - .1, TODOS - 14), (t2 + .75, 823), (dur, 823)]
        m = base(sc, "amistosos", dur, [(cl, NAR)], cl)
        p = m.encima("pele_san", 0, 1)
        saca(m, t2 - .05, 30, semilla=5)
        caras(p, (0, "feliz"), (t1, "picaro"), (t2 - .1, "sorpresa"))
        agita(p, t2 - .05, t2 + .9)
        e = m.e
        e.cifra(t1, t2 - .15, "+400", "AMISTOSOS DEL SANTOS", "blanco")
        e.grito(t2, 99, "¡FUERA!", "rojo", 1100)
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([busto(0, p, -.7, 4.4, 1.6), vertigo(t1 + .5, p, -1), toma(w("el"), (.9, 12.6, 5.6), (.7, 11.6, 5.4), (0, 0, 6.9), (0, 0, 5.8), lente=24)], latigos=[0, t1 + .5], temblores=[(t2, 26, .06)])
        return e

    def s_oficiales(sc, dur):
        w = Reloj(N, "oficiales")
        t1 = w("setecientos")
        cl = [(0, 823), (t1 - .5, 800), (t1 + .3, OFI), (dur, OFI)]
        m = base(sc, "oficiales", dur, [(cl, NAR)], cl, [(0, -1), (t1 - .01, -1), (t1, 700), (t1 + .5, OFI)])
        p = m.encima("pele", 0, 1)
        saca(m, .1, 8, semilla=6)
        caras(p, (0, "sorpresa"), (w("oficiales"), "enfadado"), (t1 + .2, "grito"))
        jarras(p, fr(w("oficiales")))
        e = m.e
        e.cifra(t1, 99, str(OFI), "OFICIALES", "verde")
        e.fx("golpe", t0=t1 + .2, dur=.35)
        e.planos([toma(0, (.9, 9.4, 4.2), (.7, 8.8, 4.2), (0, 0, 4.6), lente=24), busto(t1 - .15, p, .6, 4.6, 1.6)], latigos=[t1 - .15], temblores=[(t1 + .2, 9, .05)])
        return e

    def s_raro(sc, dur):
        """Los amistosos: siete al Inter y cinco al Barça, cada gol un piso de balones."""
        w = Reloj(N, "raro")
        t0, t1, t2 = w("metieron"), w("siete"), w("cinco")
        a, b = [(0, 0), (t1 - .1, 0), (t1 + .5, 7)], [(0, 0), (t2 - .15, 0), (t2 + .4, 5)]
        m = base(sc, "raro", dur, [(a, AZU), ([(0, 0), (t1 - .1, 0), (t1 + .5, 7), (t2 - .15, 7), (t2 + .4, 12)], NAR), (b, GRB)], D=.42, sep=2.25, marcas=1)
        i, p, c = m.encima(INT, 0, 11, alto=1.8), m.encima("pele_san", 1, 1), m.encima(BAR, 2, 12, alto=1.8)
        caras(p, (0, "picaro"), (t1, "grito"), (t2 + .4, "feliz"))
        caras(i, (0, "enfadado"), (t1, "sorpresa"), (t1 + 1.2, "triste"))
        caras(c, (0, "enfadado"), (t2, "sorpresa"), (t2 + .9, "triste"))
        e = m.e
        e.cifra(t1 - .05, w("inter") + .4, "7", "AL INTER", "celeste")
        e.cifra(t2 - .05, 99, "5", "AL BARÇA", "rojo")
        e.planos([dict(busto(0, p, .7, 4.0), fin=2.667), cara(w("esos") - .05, p, -.45), toma(t0 - .15, (4.9, 4.4, 3.2), (4.6, 4.2, 3.8), (.2, 0, 2.2), (.2, 0, 3.1), lente=20), toma(t2 - .15, (-4.8, 4.6, 4.8), (-4.4, 4.4, 5.2), (.6, 0, 3.7), (.6, 0, 4.2), lente=20)], latigos=[0, t0 - .15, t2 - .15])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("setecientos"), w("novecientos"), w("novecientos", 2)
        ls = [([(0, 500), (t1, 640), (t1 + .5, OFI)], NAR), ([(0, 300), (t2 - .2, 560), (t2 + .5, MES)], CEL), ([(0, 300), (t3 - .3, 700), (t3 + .7, CRI)], ROJ)]
        tarde = lambda cl: [(0, -1), (cl[1][0] - .01, -1)] + cl[1:]
        m = base(sc, "cierre", dur, ls, tarde(ls[1][0]), tarde(ls[2][0]), ("MESSI", "CRISTIANO"), (CEL, ROJ), sep=2.2, D=.0066)
        a, b, c = m.encima("pele", 0, 1), m.encima("messi", 1, 3), m.encima("cr", 2, 4)
        caras(a, (0, "feliz"), (t2, "enfadado"), (t3, "sorpresa"))
        caras(b, (0, "enfadado"), (t2, "grito"), (t3 + .4, "sorpresa"))
        caras(c, (0, "picaro"), (t3, "grito"), (t3 + .9, "feliz"))
        bota(c, t3 + .8, dur, .24)
        confeti_desde((m.xs[2], 1.6, m.nivel[2](dur)), 1.8, 2.8, 120, fr(t3 + .7), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, w("messi") - .05, str(OFI), "PELÉ", "naranja")
        e.cifra(t2, w("cristiano") - .05, str(MES), "MESSI", "celeste")
        e.cifra(t3, 99, "{}", "CRISTIANO", "amarillo", [(t3, 900), (t3 + .7, CRI)])
        e.fx("golpe", t0=t3 + .7, dur=.35)
        e.planos([busto(0, a, .7, 4.4, 1.6), dict(busto(w("messi") - .1, b, .5, 4.4, 1.6), fin=3.4), cara(t2 + .05, b, -.45), esquina(w("cristiano") - .1, c, -1), subiendo(t3 - .25, c, -1), cara(w("noventa") - .1, c, .45), toma(w("dos") + .15, (.2, 11.6, 5.2), (.1, 11.0, 5.6), (0, 0, 5.6), (0, 0, 6.0), lente=25)],
                 latigos=[0, w("messi") - .1, w("cristiano") - .1, t3 - .25, w("dos") + .15], temblores=[(t3 + .7, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
