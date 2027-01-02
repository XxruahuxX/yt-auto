"""284 «¿Messi solo con el Barça o Cristiano con tres equipos?»: dos tubos que se llenan con un balón por cada grupo de goles.
Guion: guiones/284_messi_barca_vs_cristiano_tres_equipos.yaml. Messi, 672. Cristiano: Madrid 450, United 145 y Juventus 101: 696."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, MES, MAD, DOS, TRES = "284", .0155, 672, 450, 595, 696
    F, ETQ = (GRB, MOR), ("MESSI", "CRISTIANO")

    def base(sc, n, dur, a, b, ca=None, cb=None):
        m = tubos(sc, n, dur, [(a, GRB), (b, MOR)], D, ETQ, F, (70, 60, 150), sep=2.4, alto=14.6, marcas=100)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def los_dos(t, v, d=9.6, lado=.6, dz=.8, mz=.3):
        """Los dos tubos a la altura de v goles."""
        z = .34 + v * D
        return toma(t, (lado, d, z + dz), (lado * .6, d - .6, z + dz), (0, 0, z + mz), lente=25)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3, t4 = w("messi") - .1, w("barça") - .1, w("cristiano") - .1, w("tres") - .1
        m = base(sc, "gancho", dur, [(0, 40), (dur, 300)], [(0, 60), (t1, 150), (dur, 280)])
        l = m.encima("messi_bar", 0, 3, cara="picaro")
        c = relevo(m, 1, ("cr_mad", "cr_utd", "cr_juv"), (t4 + .1, t4 + .6), dur, cara="enfadado")
        caras(l, (t1, "grito"), (t3, "picaro"))
        caras(c[0], (t3, "grito"))
        m.e.titulo("¿MESSI SOLO CON EL BARÇA", "O CRISTIANO CON 3?")
        nombre(m.e, t1 + .05, t3 - .05, "MESSI", l, GRB)
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, c[0], -.45, 1.86)), (.5, pl(toma, (.6, 9.6, 2.6), (.3, 9.0, 3.2), (0, 0, 2.4), (0, 0, 3.4), lente=25), 1), (w("goles"), pl(subiendo, c[0], -1)), (t1, pl(busto, l, .6, 4.2), 1), (t2 + .2, pl(subiendo, l, 1)), (t3, pl(busto, c[0], -.6, 4.3), 1), (t4, pl(arriba, m, 1, 6.6, 1.2, -.5, .75), 1)], [pl(arriba, m, 0, 8.6, 1.6, .5, .3, x=0)], [(0, 9, .05)])

    def s_messi(sc, dur):
        w = Reloj(N, "messi")
        t0, t1 = w("una") - .1, w("seiscientos")
        cl = [(0, 180), (t1 - .2, 420), (t1 + .7, MES), (99, MES)]
        m = base(sc, "messi", dur, cl, [(0, 0)], [(0, -1), (t1 - .21, -1), (t1 - .2, 420), (t1 + .7, MES), (99, MES)])
        l = m.encima("messi_bar", 0, 3, cara="picaro")
        caras(l, (t1, "grito"), (t1 + .8, "feliz"))
        bota(l, t1 + .8, dur, .24)
        m.e.cifra(t0, t1 - .05, "1 CAMISETA", "LA DEL BARÇA", "rojo")
        m.e.cifra(t1, 99, "{}", "GOLES DE MESSI", "amarillo", cl[1:])
        m.e.fx("golpe", t0=t1 + .6, dur=.3)
        return monta(m.e, [(0, pl(busto, l, .6, 4.2)), (t0 + .2, pl(subiendo, l, 1), 1), (t1 + .05, pl(arriba, m, 0, 8.2, 1.3, .6, .35, x=.5), 1)], [pl(busto, l, -.6, 4.0, 1.55), pl(vertigo, l, 1)], [(t1 + .6, 10, .05)])

    def s_cris(sc, dur):
        w = Reloj(N, "cris")
        t1, u2, t2 = w("cuatrocientos"), w("united") - .15, w("ciento")
        cb = [(0, 0), (t1 - .2, 250), (t1 + .6, MAD), (t2 - .1, MAD), (t2 + .5, DOS), (99, DOS)]
        m = base(sc, "cris", dur, [(0, MES)], cb, [(0, MES)], [(0, -1), (t1 - .2, -1), (t1 - .19, 250)] + cb[2:])
        l, c = m.encima("messi_bar", 0, 3, cara="picaro"), relevo(m, 1, ("cr_mad", "cr_utd"), (u2 + .1,), dur, cara="enfadado")
        caras(c[0], (t1, "grito"), (t1 + .7, "feliz"))
        caras(c[1], (t2 + .5, "feliz"))
        caras(l, (t2 + .2, "sorpresa"))
        m.e.cifra(t1, u2 - .05, "450", "CON EL MADRID", "morado")
        m.e.cifra(t2, 99, "+145", "CON EL UNITED", "rojo")
        return monta(m.e, [(0, pl(busto, c[0], -.6, 4.3)), (t1, pl(arriba, m, 1, 8.6, 1.3, -.6, .35), 1), (u2 - .05, pl(busto, c[1], .6, 4.3), 1), (t2 + .1, pl(los_dos, 620), 1)], [pl(subiendo, c[0], -1), pl(busto, l, .6, 4.2)], [(t1 + .5, 8, .04), (t2 + .4, 8, .04)])

    def s_raro(sc, dur):
        """La distancia entre los dos tubos, con una regla."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("dos") - .1, w("todavía") - .05, w("setenta")
        m = base(sc, "raro", dur, [(0, MES)], [(0, DOS)], [(0, MES)], [(0, DOS)])
        l, c = m.encima("messi_bar", 0, 3, cara="picaro"), m.encima("cr_utd", 1, 4, cara="enfadado")
        caras(l, (t2, "feliz"))
        caras(c, (t2, "triste"), (t3 + .8, "enfadado"))
        oro = mat("regla", srgb(255, 214, 40), .4, emit=1.5)
        a, b = .34 + DOS * D, .34 + MES * D
        v = vacio("regla", (0, 0, 0))
        cilindro("rg", (0, .5, a), (0, .5, b), .05, oro, v, 12)
        for z in (a, b):
            caja(f"rt{z:.2f}", (0, .5, z), (.5, .07, .07), oro, v, bisel=.02)
        key(v, 1, location=(0, 0, -70))
        key(v, fr(t3) - 1, location=(0, 0, -70))
        key(v, fr(t3), location=(0, 0, 0))
        m.e.cifra(w("ojo") - .05, t1 - .02, "¡OJO!", "", "amarillo")
        m.e.cifra(t3, 99, "POR 77", "TODAVÍA GANA MESSI", "rojo", y=1120)
        return monta(m.e, [(0, pl(busto, c, -.6, 4.3)), (t1, pl(cara, c, -.45, 1.84), 1), (t2, pl(busto, l, .6, 4.1), 1), (t3 - .05, pl(los_dos, 640, 8.6, .5, 1.1, .85), 1)], [pl(esquina, c, -1), pl(los_dos, 640, 9.0, -.5, 1.1, .85)], [(t3, 8, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t0, t1, t2, t3 = w("juventus") - .1, w("ciento"), w("gana") - .08, w("veinticuatro")
        cb = [(0, DOS), (t1, DOS), (t1 + .9, TRES), (99, TRES)]
        m = base(sc, "cierre", dur, [(0, MES)], cb, [(0, MES)], cb)
        l, c = m.encima("messi_bar", 0, 3, cara="picaro"), relevo(m, 1, ("cr_utd", "cr_juv"), (t0 + .1,), dur, cara="enfadado")
        caras(l, (t1 + .5, "sorpresa"), (t3, "triste"))
        caras(c[1], (t1, "grito"), (t2 + .2, "feliz"))
        bota(c[1], t2 + .2, dur, .24)
        confeti_desde((-1.2, 1.4, .34 + TRES * D + .4), 1.8, 3.0, 120, fr(t2), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "+101", "CON LA JUVENTUS", "blanco")
        m.e.cifra(t2, 99, "¡POR 24!", "GANA CRISTIANO", "amarillo")
        m.e.fx("golpe", t0=t2, dur=.35)
        return monta(m.e, [(0, pl(busto, c[0], -.6, 4.3)), (t0, pl(cara, c[1], .45, 1.84), 1), (t1 + .1, pl(los_dos, 680, 8.8, .5, 1.1, .85), 1), (t2, pl(arriba, m, 1, 7.4, 1.2, -.5, .6), 1), (t3, pl(los_dos, 690, 8.4, .5, 1.1, .85))], [pl(busto, c[1], -.6, 4.1, 1.55), pl(busto, l, .6, 4.1)], [(t2, 12, .06)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
