"""250 «¿Quién ha metido más goles de falta?»: cada tubo se llena de balones, uno por gol de falta directa.
Guion: guiones/250_goles_de_falta.yaml. Cristiano 64, Juninho 72, Messi 76 (50 con el Barça), Marcelinho Carioca 78."""
from . import duelo as du
from .duelo import bpy

CRI, JUN, MES, MAR = 64, 72, 76, 78

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, D = "250", .098
    SOMBRA = lambda: jug("sombra", (104, 100, 150), "?", "rapado", (92, 88, 138), (128, 124, 172), pan=(92, 88, 138), rib=(150, 146, 200))

    def base(sc, n, dur, ls, ca=None, cb=None, etq=("MESSI", "CRISTIANO"), F=(CEL, ROJ), D=D, **k):
        k.setdefault("marcas", 10)
        k.setdefault("alto", 12.2)
        m = tubos(sc, n, dur, ls, D, etq, F, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def cima(m, i):
        return lambda t: Vector((m.xs[i], 0, m.nivel[i](t)))

    def arriba(t, m, i, d=8.6, dz=.6, lado=.6, mz=-.6, lente=25, x=0.0):
        """El borde de arriba de los tubos, siguiendo el nivel del tubo i."""
        c = lambda t: Vector((x, 0, m.nivel[i](t)))
        return dict(t=t, sigue=c, de=((lado, d, dz + .5), (lado * .7, d - .6, dz + .4)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("messi") - .1, w("cristiano") - .1
        a, b = [(0, 8), (t1, 40), (t2, 46), (dur, 58)], [(0, 14), (t1, 36), (t2, 50), (dur, 60)]
        m = base(sc, "gancho", dur, [(a, CEL), (b, ROJ)], sep=2.4)
        l, c = m.encima("messi", 0, 3, cara="picaro"), m.encima("cr", 1, 4, cara="enfadado")
        caras(l, (t1, "grito"))
        caras(c, (t2, "grito"))
        e = m.e
        e.titulo("¿MÁS GOLES", "DE FALTA?")
        nombre(e, t1 + .06, t2 - .05, "MESSI", l, CEL)
        nombre(e, t2 + .06, 99, "CRISTIANO", c, ROJ)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, .45, 1.8), arriba(.5, m, 0, 8.4), esquina(w("goles") - .05, c, -1), busto(t1, l, .6, 4.4), busto(t2, c, -.7, 4.4)], latigos=[.5, t1, t2], temblores=[(0, 60, .015)])
        return e

    def s_cris(sc, dur):
        """Su postura de siempre: piernas abiertas, brazos separados y a respirar."""
        w = Reloj(N, "cris")
        t1, t2, t3 = w("piernas"), w("respira"), w("sesenta")
        cl = [(0, 20), (t3 - .2, 20), (t3 + .6, CRI), (dur, CRI)]
        m = base(sc, "cris", dur, [(cl, ROJ)], [(0, -1)], [(0, 0), (t3 - .2, 0), (t3 + .6, CRI)])
        c = m.encima("cr", 0, 4, cara="enfadado")
        f = fr(t1)
        c.pose(f - 4, hips=(0, 0), knees=(0, 0), shoulders=((0, .1), (0, -.1)), elbows=(0, 0), lean=0)
        c.pose(f + 3, hips=(0, 0), knees=(0, 0), hips_ab=(.34, -.34), shoulders=((0, .62), (0, -.62)), elbows=(-.1, -.1), lean=0, pelvis_z=-.04) if "hips_ab" in c.pose.__code__.co_varnames else c.pose(f + 3, hips=(.3, -.3), knees=(.12, .12), shoulders=((0, .62), (0, -.62)), elbows=(-.1, -.1), lean=0, pelvis_z=-.05)
        caras(c, (t2, "triste"), (t2 + .5, "enfadado"), (t3 - .1, "grito"))
        humo(c.pos(t2) + Vector((0, .55, 1.32)), t2 + .1, (255, 255, 255), 8, .5, 7)
        e = m.e
        e.cifra(t3, 99, "{}", "CRISTIANO", "rojo", cl)
        e.fx("golpe", t0=t3 + .6, dur=.35)
        z = m.nivel[0](0)
        e.planos([cara(0, c, -.45, 1.74), toma(t1 - .08, (.5, 5.6, z + 1.2), (.35, 4.8, z + 1.25), (0, 0, z + .95), (0, 0, z + 1.1), lente=28), busto(t2 - .05, c, -.5, 3.4, 1.62), arriba(t3 - .15, m, 0, 7.6)], latigos=[t2 - .05, t3 - .15], temblores=[(t3 + .6, 9, .06)])
        return e

    def s_juninho(sc, dur):
        w = Reloj(N, "juninho")
        t1 = w("setenta")
        cl = [(0, 24), (t1 - .5, 50), (t1 + .6, JUN), (dur, JUN)]
        m = base(sc, "juninho", dur, [([(0, CRI)], ROJ), (cl, AZU)], [(0, -1)], [(0, CRI)], sep=2.3)
        c, j = m.encima("cr", 0, 4, cara="picaro"), m.encima("juninho", 1, 7, cara="picaro")
        caras(j, (t1 - .1, "grito"), (t1 + .8, "feliz"))
        caras(c, (t1 + .1, "sorpresa"), (t1 + 1.0, "triste"))
        # la falta con efecto: un balón que serpentea hacia la cámara
        o = pelota("falta", .15)
        t0 = w("imposibles")
        for k in range(0, 24):
            u = k / 23
            v = j.pos(t0) + Vector((.9 * math.sin(u * 9) * (1 - .3 * u), .7 + 3.0 * u, .3 + 2.6 * u - 1.2 * u * u))
            key(o, fr(t0) + k, location=v, rotation_euler=(u * 3, 0, u * 9))
        key(o, 1, location=(0, 0, -70))
        key(o, fr(t0) - 1, location=(0, 0, -70))
        key(o, fr(t0) + 24, location=(0, 0, -70))
        e = m.e
        nombre(e, .1, t0 - .1, "JUNINHO", j, AZU)
        e.cifra(t1, 99, "{}", "JUNINHO", "celeste", cl)
        e.planos([busto(0, j, .7, 4.8), toma(t0 - .1, (-1.3, 5.6, .5), (-1.0, 5.3, .7), (0, 0, 1.35), sigue=j.pos, lente=25), arriba(t1 - .35, m, 1, 8.4)], latigos=[0, t1 - .35], temblores=[(t1 + .6, 8, .05)])
        return e

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t1, t2 = w("setenta"), w("cincuenta")
        cl = [(0, 34), (t1 - .2, 44), (t1 + .6, MES), (dur, MES)]
        m = base(sc, "messi", dur, [([(0, CRI)], ROJ), (cl, CEL), ([(0, JUN)], AZU)], [(0, 0), (t1 - .2, 0), (t1 + .6, MES)], [(0, CRI)], sep=2.15)
        c, l, j = m.encima("cr", 0, 4, cara="triste"), m.encima("messi", 1, 3, cara="picaro"), m.encima("juninho", 2, 7, cara="feliz")
        caras(l, (t1, "grito"), (t2, "feliz"))
        caras(j, (t1 + .4, "sorpresa"))
        bota(l, t1 + .7, t2 + .3, .24)
        e = m.e
        e.cifra(t1, t2 - .15, "{}", "MESSI", "celeste", cl)
        e.cifra(t2, 99, "50", "SOLO CON EL BARÇA", "amarillo")
        e.fx("golpe", t0=t1 + .6, dur=.35)
        e.planos([busto(0, l, .6, 4.4), arriba(t1 - .1, m, 1, 9.2), busto(t2 - .1, l, -.6, 4.6, 1.55), cara(w("con") - .05, l, .45, 1.5)], latigos=[0, t1 - .1, t2 - .1], temblores=[(t1 + .6, 9, .06)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2 = w("récord"), w("casi")
        m = base(sc, "raro", dur, [([(0, MES)], CEL), ([(0, 30), (t1 - .2, 34), (t1 + .5, 60), (dur, 72)], (120, 120, 140))], [(0, MES)], [(0, -1)], ("MESSI", "¿QUIÉN?"), (CEL, NEG), sep=2.3)
        l, s = m.encima("messi", 0, 3, cara="feliz"), m.encima(SOMBRA, 1, 9, alto=1.72, cara="picaro")
        caras(l, (t1 + .1, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .1, "RÉCORD", "", "amarillo")
        e.cifra(t2, 99, "¿QUIÉN ES?", "", "blanco")
        e.planos([busto(0, l, .5, 4.4), cara(w("raro") - .1, l, -.45, 1.74), arriba(t1 - .15, m, 1, 9.0, .8), busto(t2 - .1, s, -.6, 4.2)], latigos=[t1 - .15, t2 - .1], temblores=[(t1, 40, .03)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("setenta"), w("dos"), w("sigue")
        cl = [(0, 72), (t1 - .1, 73), (t1 + .5, MAR), (dur, MAR)]
        m = base(sc, "cierre", dur, [([(0, MES)], CEL), (cl, NAR)], [(0, MES)], [(0, 72), (t1 - .1, 73), (t1 + .5, MAR)], ("MESSI", "MARCELINHO"), (CEL, NAR), sep=2.2)
        l, c = m.encima("messi", 0, 3, cara="sorpresa"), m.encima("marcelinho", 1, 9, cara="feliz")
        caras(c, (t1, "grito"), (t2, "picaro"), (t3 + .2, "sorpresa"))
        caras(l, (t2 - .1, "enfadado"), (t3, "grito"))
        agita(l, t3, dur)
        for i in range(2):                                                   # los dos que le faltan
            o = pelota(f"falta{i}", .19)
            key(o, 1, location=(0, 0, -70))
            key(o, fr(t2) - 1 + 3 * i, location=(0, 0, -70))
            for f in range(fr(t2) + 3 * i, fr(dur) + 4, 2):
                t = (f - 1) / FPS
                key(o, f, location=l.pos(t) + Vector((.28 - .56 * i, -.1, 2.62 + .06 * math.sin(t * 6 + i))), rotation_euler=(t * 2, 0, t * 3))
        e = m.e
        nombre(e, .1, t1 - .1, "MARCELINHO CARIOCA", c, NAR)
        e.cifra(t1, w("messi") - .1, "78", "EL RÉCORD", "naranja")
        e.cifra(t2, t3 - .05, "FALTAN 2", "", "celeste")
        e.cifra(t3, 99, "¡Y SIGUE!", "FALTAN 2", "amarillo")
        e.planos([busto(0, c, -.6, 4.6), arriba(t1 + .3, m, 1, 7.8, .8), busto(w("messi") - .1, l, .5, 4.8, 1.75), arriba(t3 - .05, m, 1, 7.0, .7), cara(w("jugando") + .3, l, -.45, 1.74)], latigos=[0, w("messi") - .1], temblores=[(t1 + .5, 8, .05), (t3, 50, .02)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
