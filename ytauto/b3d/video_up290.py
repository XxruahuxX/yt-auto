"""290 «¿Quién cobra más: Cristiano solo o cinco equipos de la Liga?»: dos tubos que se llenan de monedas.
Guion: guiones/290_sueldo_cristiano_vs_equipos.yaml. Límites de plantilla 2026-27: Sevilla 20,1, Málaga 33,6, Alavés 43,2, Levante 45,5 y Racing 53,1: 195,5 M€. Cristiano, unos 200."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, CRI = "290", .052, 200
    EQ = (("sevilla", "SEVILLA", 20, ROJ), ("malaga", "MÁLAGA", 34, CEL), ("alaves", "ALAVÉS", 43, AZU), ("levante", "LEVANTE", 45, GRB), ("racing", "RACING", 53, VER))
    TOT = 195

    def base(sc, n, dur, a, b, ca=None, cb=None):
        m = tubos(sc, n, dur, [(a, NAR), (b, AZU)], D, ("CRISTIANO", "5 EQUIPOS"), (NAR, AZU), (30, 110, 84), sep=2.4, alto=14.2, marcas=50, pieza="moneda")
        if ca or cb:
            m.e.marcador(ca or [(0, -1)], cb or [(0, -1)])
        return m

    def los_dos(t, v, d=9.6, lado=.6, dz=.8, mz=.3):
        z = .34 + v * D
        return toma(t, (lado, d, z + dz), (lado * .6, d - .6, z + dz), (0, 0, z + mz), lente=25)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cristiano") - .1, w("cinco") - .1, w("liga") - .15
        m = base(sc, "gancho", dur, [(0, 10), (dur, 80)], [(0, 14), (t2, 50), (dur, 84)])
        c, g = m.encima("cr_nas", 0, 4, cara="picaro"), relevo(m, 1, ("sevilla", "malaga", "racing"), (t2 + .35, t2 + .85), dur, cara="grito")
        caras(c, (t1, "grito"), (t2 + .3, "picaro"))
        m.e.titulo("SUELDO: ¿CRISTIANO SOLO", "O 5 EQUIPOS DE LA LIGA?")
        nombre(m.e, t1 + .05, t2 - .05, "CRISTIANO", c, NAR)
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, c, -.45, 1.86)), (.5, pl(toma, (.6, 9.6, 2.6), (.3, 9.0, 3.2), (0, 0, 2.4), (0, 0, 3.4), lente=25), 1), (t1, pl(busto, c, -.6, 4.3), 1), (t2, pl(arriba, m, 1, 6.6, 1.2, -.5, .75), 1), (t3, pl(arriba, m, 0, 9.0, 1.6, .5, .3, x=0))], [pl(subiendo, c, 1), pl(arriba, m, 0, 9.0, 1.6, .5, .3, x=0)], [(0, 9, .05)])

    def equipos(sc, n, dur, ids, us, ts, v0, fin=99.0):
        """Un jugador por club encima del tubo, que se cambia con cada nombre."""
        us = [0] + list(us[1:])
        cb = cuenta(ts, [EQ[i][2] if i != 4 else 53 for i in ids], v0, .4)
        m = base(sc, n, dur, [(0, 0)], cb, None, cb)
        ps = relevo(m, 1, [EQ[i][0] for i in ids], [u + .06 for u in us[1:]], dur, 5)
        cor = []
        for k, (i, p, u, t) in enumerate(zip(ids, ps, us, ts)):
            caras(p, (t + .35, "feliz"))
            m.e.cifra(t, (us[k + 1] if k + 1 < len(us) else fin) - .05, f"+{EQ[i][2]} M€", EQ[i][1], "blanco")
            cor += [(u, pl(busto, p, (-.6, .6)[k % 2], 4.3), 1), (max(t + .2, u + .7), pl(arriba, m, 1, 7.8, 1.3, -.5, .45))]
        return m, ps, cor

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        t0 = w("plantilla")
        us, ts = separa(w("sevilla") - .1, w("málaga") - .1, w("alavés") - .1), [w("veinte"), w("treinta"), w("cuarenta")]
        m, ps, cor = equipos(sc, "tres", dur, (0, 1, 2), us, ts, 0)
        caras(ps[0], (0, "picaro"), (us[0], "grito"))
        m.e.cifra(w("gastar") - .05, us[0] - .03, "¿CUÁNTO?", "EN TODA SU PLANTILLA", "amarillo")
        return monta(m.e, [(0, pl(toma, (.6, 9.6, 2.4), (.3, 9.0, 2.5), (0, 0, 2.2), lente=25)), (t0 - .5, pl(cara, ps[0], -.45, 1.55)), (us[0], cor[0][1], 1)] + cor[1:], [pl(subiendo, ps[0], -1), pl(arriba, m, 1, 8.6, 1.5, .4, .4, x=0)])

    def s_cinco(sc, dur):
        w = Reloj(N, "cinco")
        us, ts, t3 = [w("levante") - .1, w("racing") - .1], [w("cuarenta"), w("cincuenta")], w("ciento")
        m, ps, cor = equipos(sc, "cinco", dur, (3, 4), us, ts, 97, t3)
        caras(ps[1], (t3, "grito"))
        m.e.cifra(t3, 99, "195 M€", "LOS CINCO EQUIPOS", "amarillo")
        m.e.fx("golpe", t0=t3, dur=.35)
        return monta(m.e, cor + [(t3 - .05, pl(toma, (.8, 11.5, 2.6), (.6, 10.8, 3.4), (0, 0, 5.6), (0, 0, 6.4), lente=18), 1), (t3 + 1.1, pl(busto, ps[1], .6, 4.1, 1.5))], [pl(arriba, m, 1, 8.6, 1.5, .4, .4, x=0), pl(subiendo, ps[1], -1)], [(t3 + .1, 10, .05)])

    def s_raro(sc, dur):
        """A un lado, una grada de futbolistas; al otro, uno."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("más") - .1, w("aquí", 2) - .08, w("uno")
        m = base(sc, "raro", dur, [(0, 6)], [(0, TOT)], [(0, -1)], [(0, TOT)])
        c = m.encima("cr_nas", 0, 4, cara="enfadado")
        g = [pon(m.e, EQ[i][0], Vector((-.55 - 1.0 * (k % 3) + (.5 if k > 2 else 0), 3.0 - 1.15 * (k > 2), 0)), dur, 20 + k, cara=("picaro", "feliz")[k % 2]) for k, i in enumerate((0, 1, 2, 3, 4))]
        for p in g:
            caras(p, (t1, "grito"), (t2 + .2, "sorpresa"))
        caras(c, (t2, "picaro"), (t3, "feliz"))
        m.e.cifra(t1, t2 - .05, "+100", "FUTBOLISTAS", "celeste")
        m.e.cifra(t3, 99, "1", "CRISTIANO", "naranja")
        return monta(m.e, [(0, pl(busto, c, .6, 4.2)), (w("raro") - .2, pl(toma, (-.6, 8.4, 1.9), (-.9, 7.8, 1.8), (-1.2, 2.4, 1.15), lente=26)), (t1, pl(toma, (.9, 6.4, 1.5), (-2.4, 6.4, 1.5), (-.4, 2.7, 1.3), (-2.0, 2.7, 1.3), lente=27), 1), (t2, pl(busto, c, -.6, 4.3), 1), (t3, pl(cara, c, .45, 1.72), 1)], [pl(toma, (-.2, 8.0, 2.4), (-.5, 7.4, 2.3), (-.8, 1.6, 1.4), lente=25)], [(t3, 7, .03)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("doscientos"), w("él") - .05, w("cada") - .05
        cl = [(0, 6), (.2, 20), (t1, 130), (t1 + .8, CRI), (99, CRI)]
        m = base(sc, "cierre", dur, cl, [(0, TOT)], [(0, -1), (t1 - .01, -1), (t1, 130), (t1 + .8, CRI), (99, CRI)], [(0, TOT)])
        c, g = m.encima("cr_nas", 0, 4, cara="enfadado"), m.encima("racing", 1, 9, cara="picaro")
        caras(c, (t1, "grito"), (t2, "feliz"))
        caras(g, (t1 + .6, "sorpresa"), (t3, "triste"))
        bota(c, t2, dur, .24)
        confeti_desde((1.2, 1.4, .34 + CRI * D + .4), 1.8, 3.0, 120, fr(t1 + .8), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "200 M€", "UNOS 200, SEGÚN LA PRENSA", "naranja")
        m.e.cifra(t2, 99, "¡ÉL SOLO!", "Y CADA AÑO", "amarillo")
        m.e.fx("golpe", t0=t1 + .7, dur=.35)
        return monta(m.e, [(0, pl(subiendo, c, 1)), (t1 + .1, pl(los_dos, 190, 9.0, .5, 1.1, .85), 1), (t2, pl(busto, c, .6, 4.1, 1.55), 1), (t3, pl(los_dos, 192, 8.6, .5, 1.1, .85))], [pl(arriba, m, 0, 8.0, 1.4, .6, .4), pl(busto, g, -.6, 4.2)], [(t1 + .7, 12, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
