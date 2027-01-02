"""288 «¿Qué leyendas metieron menos goles que los tripletes de Cristiano?»: el agua sube con los goles de sus 67 tripletes.
Guion: guiones/288_tripletes_de_cristiano.yaml. Cristiano, 214 goles en tripletes. Beckham 146, Zidane 156, Figo 169 y Gerrard 212. Messi, 62 tripletes."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, TRI = "288", .031, 214
    F, ETQ = (ROJ, AZU), ("SOLO CON TRIPLETES", "TODA SU CARRERA")
    C = dict(beckham=(146, ROJ, "BECKHAM"), zidane=(156, AZU, "ZIDANE"), figo=(169, MOR, "FIGO"), gerrard=(212, ROJ, "GERRARD"))

    def base(sc, n, dur, qu, agua, cb=None, sep=2.1, caen=None, xc=-3.0, yc=1.2, cara="picaro", cc="picaro"):
        m = inundacion(sc, n, dur, [C[q] for q in qu], agua, D, ETQ, F, "estadio", TARDE, sep=sep, col=(20, 140, 200))
        ps = {q: m.sobre(q, i, 11 + i, cae=(caen or {}).get(q), cara=cara) for i, q in enumerate(qu)}
        c = balsa(m, "cr", xc, 4, yc, (255, 206, 60), cara=cc)
        if cb:
            m.e.marcador([(0, TRI)], cb)
        return m, ps, c

    def nivel(t, m, v, d=8.6, x=0.0, dz=1.5, mz=.7, lente=25):
        z = m.z0 + v * D
        return toma(t, (x + .5, d, z + dz), (x + .2, d - .5, z + dz), (x, 0, z + mz), lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t0, t1, t2, t3 = w("tripletes") - .1, w("doscientos"), w("quién") - .1, w("toda") - .1
        m, ps, c = base(sc, "gancho", dur, ("beckham", "zidane", "figo", "gerrard"), [(0, 20), (dur, 110)], sep=1.8, xc=.9, yc=2.8)
        caras(c, (.05, "grito"), (t1, "feliz"), (t2, "picaro"))
        for i, p in enumerate(ps.values()):
            caras(p, (t2 + .1 * i, "sorpresa"))
        for i in range(3):                                                       # los tres balones de un triplete dan vueltas sobre él
            b = pelota(f"hat{i}", .2)
            for f in range(1, fr(dur) + 6):
                t = (f - 1) / FPS
                g = 2.6 * t + 2 * PI * i / 3
                key(b, f, location=c.pos(t) + Vector((.62 * math.cos(g), .62 * math.sin(g) * .6, c.h * 1.32 + .05 * math.sin(4 * t + i))) if t0 <= t < t2 else (0, 0, -60), rotation_euler=(5 * t, 3 * t, 0))
        m.e.titulo("SOLO SUS TRIPLETES", "O TODA UNA CARRERA")
        m.e.cifra(t1, t2 - .05, "214 GOLES", "SOLO EN TRIPLETES", "rojo")
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, c, -.45, 1.86)), (.5, pl(nivel, m, 110, 12.4, 0, 1.4, -.6), 1), (t0, pl(busto, c, -.6, 4.8, 1.75), 1), (t2, pl(toma, (3.6, 6.6, 6.2), (-.6, 6.6, 7.0), (2.6, 0, 5.4), (-1.6, 0, 6.2), lente=25), 1), (t3, pl(busto, ps["figo"], -.6, 4.4), 1)], [pl(nivel, m, 130, 11.6, 0, 1.6, .2), pl(busto, c, .6, 4.6, 1.7)], [(0, 9, .05)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        t1, u2, t2, t3 = w("ciento"), w("zidane") - .12, w("ciento", 2), w("agua") - .2
        m, ps, c = base(sc, "dos", dur, ("beckham", "zidane"), [(0, 96), (t3 - .35, 112), (t3 + .2, 172), (99, 178)], pasos((0, -1), (t1, 146), (t2, 156)), caen=dict(beckham=t3 - .1, zidane=t3 + .15), sep=2.2)
        caras(ps["beckham"], (t1, "grito"))
        caras(ps["zidane"], (t2, "grito"))
        caras(c, (t3, "feliz"))
        m.e.cifra(t1, u2 - .05, "146", "BECKHAM", "rojo")
        m.e.cifra(t2, t3 - .05, "156", "ZIDANE", "celeste")
        m.e.cifra(t3, 99, "¡AL AGUA!", "", "amarillo")
        return monta(m.e, [(0, pl(busto, ps["beckham"], .6, 4.6)), (t1 + .3, pl(cara, ps["beckham"], -.45, 1.68)), (u2, pl(busto, ps["zidane"], -.6, 4.6), 1), (t2 + .35, pl(cara, ps["zidane"], .45, 1.68)), (t3 - .12, pl(nivel, m, 155, 8.4, -.4, 2.2, .9), 1)], [pl(busto, c, -.6, 4.4), pl(nivel, m, 165, 8.8, -.6, 2.2, .9)], [(t3, 16, .04)])

    def s_figo(sc, dur):
        w = Reloj(N, "figo")
        t1, t2 = w("ciento"), w("también") - .1
        m, ps, c = base(sc, "figo", dur, ("figo",), [(0, 128), (t2 - .3, 140), (t2 + .2, 186), (99, 190)], pasos((0, -1), (t1, 169)), caen=dict(figo=t2), xc=-2.3, yc=.8)
        caras(ps["figo"], (t1, "grito"))
        caras(c, (t2, "feliz"))
        bota(c, t2, dur, .24)
        m.e.cifra(t1, t2 - .05, "169", "FIGO", "morado")
        m.e.cifra(t2, 99, "¡TAMBIÉN!", "", "amarillo")
        return monta(m.e, [(0, pl(busto, ps["figo"], .6, 4.6)), (t1 + .35, pl(cara, ps["figo"], -.45, 1.66)), (t2 - .1, pl(nivel, m, 168, 7.6, -.9, 2.0, .9), 1)], [pl(busto, c, -.6, 4.3), pl(busto, ps["figo"], -.6, 4.4)], [(t2, 14, .04)])

    def s_gerrard(sc, dur):
        """Le faltan dos: el agua lo pilla en el último palmo."""
        w = Reloj(N, "gerrard")
        t1, t2 = w("doscientos"), w("por") - .1
        m, ps, c = base(sc, "gerrard", dur, ("gerrard",), [(0, 178), (t1, 186), (t2 - .1, 207), (t2 + .5, 217), (99, 218)], pasos((0, -1), (t1, 212)), caen=dict(gerrard=t2 + .15), xc=-2.3, yc=.8)
        caras(ps["gerrard"], (t1, "feliz"), (t2 - .1, "sorpresa"))
        caras(c, (t1, "sorpresa"), (t2 + .2, "feliz"))
        m.e.cifra(t1, t2 - .05, "212", "GERRARD", "rojo")
        m.e.cifra(t2, 99, "¡POR 2 GOLES!", "212 CONTRA 214", "amarillo")
        m.e.fx("golpe", t0=t2 + .15, dur=.3)
        return monta(m.e, [(0, pl(busto, ps["gerrard"], .6, 4.6)), (t1 + .35, pl(busto, c, -.6, 4.3)), (t2 - .1, pl(nivel, m, 212, 7.4, -.9, 1.9, .8), 1), (t2 + .9, pl(busto, c, .6, 4.1))], [pl(nivel, m, 212, 8.0, -.9, 2.0, .9), pl(cara, ps["gerrard"], -.45, 1.55)], [(t2 + .15, 14, .05)])

    def s_raro(sc, dur):
        """Cinco balones, dos veces."""
        w = Reloj(N, "raro")
        t1, t2 = w("dos") - .1, w("cinco") - .05
        m, ps, c = base(sc, "raro", dur, ("gerrard",), [(0, 218), (99, 218)], [(0, 212)], caen=dict(gerrard=-3.0), xc=-1.2, yc=1.2)
        caras(c, (t1, "picaro"), (t2, "grito"), (t2 + .6, "feliz"))
        for i in range(10):
            b, t0 = pelota(f"cin{i}", .19), t1 + .1 + .09 * i
            col, fila = i % 5, i // 5
            for f in range(1, fr(dur) + 6):
                t = (f - 1) / FPS
                u = min(1, max(0, (t - t0) / .25))
                key(b, f, location=c.pos(t) + Vector(((2 - col) * .44, 0, c.h * 1.5 + fila * .44 + 2.5 * (1 - u) ** 2 + .03 * math.sin(5 * t + i))) if t >= t0 else (0, 0, -60), rotation_euler=(3 * t, 2 * t, 0))
        m.e.cifra(t1, t2 - .05, "2 DÍAS", "GRANADA Y ESPANYOL, 2015", "celeste")
        m.e.cifra(t2, 99, "5 GOLES", "EN UN SOLO PARTIDO", "amarillo")
        return monta(m.e, [(0, pl(busto, c, .6, 4.2)), (t1, pl(busto, c, -.6, 5.2, 2.05), 1), (t2, pl(busto, c, .5, 4.9, 1.95), 1)], [pl(nivel, m, 218, 8.0, -.9, 2.0, 1.3), pl(busto, c, -.5, 4.7, 1.9)], [(t2, 9, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("sesenta"), w("messi") - .1, w("sesenta", 2)
        m, ps, c = base(sc, "cierre", dur, (), [(0, 214), (99, 214)], None, xc=1.1, yc=1.2, cc="grito")
        l = balsa(m, "messi", -1.2, 3, 1.2, (120, 200, 255), cara="enfadado")
        m.e.meta["nombres"] = ["TRIPLETES DE CR7", "TRIPLETES DE MESSI"]
        m.e.marcador([(0, -1), (t1 - .01, -1), (t1, 40), (t1 + .4, 67), (99, 67)], [(0, -1), (t3 - .01, -1), (t3, 40), (t3 + .4, 62), (99, 62)])
        caras(c, (t1, "grito"), (t1 + .5, "feliz"))
        caras(l, (t3, "picaro"), (t3 + .6, "triste"))
        bota(c, t3 + .5, dur, .24)
        confeti_desde((1.1, 1.8, m.nv(1)), 2.0, 3.4, 120, fr(t3 + .4), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "67", "TRIPLETES DE CRISTIANO", "rojo")
        m.e.cifra(t3, 99, "62", "TRIPLETES DE MESSI", "celeste")
        m.e.fx("golpe", t0=t1, dur=.3)
        return monta(m.e, [(0, pl(busto, c, -.6, 4.2)), (t1 + .5, pl(nivel, m, 214, 8.0, 0, 1.9, .9)), (t2, pl(busto, l, .6, 4.1), 1), (t3 + .45, pl(nivel, m, 214, 7.6, 0, 1.8, .9), 1)], [pl(busto, c, .6, 4.0), pl(nivel, m, 214, 8.2, 0, 2.0, 1.0)], [(t1, 9, .05)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
