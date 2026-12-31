"""245 «¿Qué país ha jugado más Mundiales sin ganar ninguno?»: cada Mundial, un tramo de cielo; la copa sigue arriba.
Guion: guiones/245_mundiales_sin_ganar.yaml. Países Bajos 12 (tres finales), Bélgica 15, México 18; ocho de sus últimos nueve, en octavos."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, D, F, ETQ = "245", .62, (VER, NEG), ("MUNDIALES JUGADOS", "GANADOS")
    HOL = lambda: jug("holanda", (250, 118, 20), "14", "pinchos", "rubio", "clara", med=(250, 118, 20))
    BEL = lambda: jug("belgica", (206, 24, 40), "7", "raya", (200, 120, 50), "clara", rib=(24, 24, 30), bar=False)
    MEX = lambda: jug("mexico", (0, 122, 74), "9", "raya", "negro", "morena", pan=BLA, med=(200, 24, 40), bar=False)
    COPA = 22

    def con(m, i=0):
        return lambda t: Vector((0, 0, m.zs[i](t)))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("mundiales") - .1, w("ganar")
        m = cohetes(sc, "gancho", dur, [([(0, 0), (.2, 0), (dur, 8)], NAR), ([(0, 0), (.2, 0), (dur, 8)], VER), ([(0, 0), (.2, 0), (dur, 8)], ROJ)], D, ETQ, F, sep=2.35)
        ps = [m.piloto(q, i, 1 + i, cara=c, alto=1.82) for i, (q, c) in enumerate(((HOL, "feliz"), (MEX, "grito"), (BEL, "picaro")))]
        for p in ps:
            caras(p, (t2, "sorpresa"))
        cp = copa_mundo("copa_g", (0, 0, -70), 2.6)
        for f in range(1, fr(dur) + 4, 2):
            t = (f - 1) / FPS
            key(cp, f, location=(0, -.6, m.zs[1](t) + 5.0 + .1 * math.sin(t * 4)), rotation_euler=(0, 0, t * 1.4))
        e = m.e
        e.titulo("¿MÁS MUNDIALES", "SIN GANAR NINGUNO?")
        e.fx("golpe", t0=.2, dur=.35)
        e.planos([cara(0, ps[1], .45, 1.8), toma(.5, (.4, 11.6, 3.4), (.2, 11.0, 3.4), (0, 0, 2.9), sigue=con(m), lente=26), esquina(t1, ps[2], -1, 3.2, 3.0, 1.8, 2.2, 1.6, lente=20), toma(t2 - .1, (.2, 10.6, 3.6), (0, 9.8, 3.8), (0, 0, 3.4), sigue=con(m), lente=26)], latigos=[.5, t1, t2 - .1], temblores=[(.2, 70, .03)])
        return e

    def s_holanda(sc, dur):
        w = Reloj(N, "holanda")
        t1, t2, t3 = w("doce"), w("tres"), w("perdió")
        cl = [(0, 1), (t1 + .4, 12), (t3, 13.2), (dur, 12)]
        m = cohetes(sc, "holanda", dur, [(cl, NAR)], D, ETQ, F, techo=12, marcas=(5, 10, 15))
        p = m.piloto(HOL, 0, 1, cara="feliz", alto=1.82)
        premios(p, "mundial", 3, t2 - .1, dur, por=3, t1=[t3 + .25, t3 + .45, t3 + .65], paso=.66)
        caras(p, (t1, "grito"), (t2, "feliz"), (t3 + .1, "sorpresa"), (t3 + .9, "triste"))
        e = m.e
        e.marcador([(0, 1), (t1 + .4, 12)], [(0, 0)])
        e.cifra(t1, w("llegó") - .1, "12", "PAÍSES BAJOS", "naranja")
        e.cifra(t2, t3 - .1, "3 FINALES", "", "amarillo")
        e.grito(t3 + .1, 99, "¡PERDIDAS!", "rojo", 1100)
        e.planos([toma(0, (1.0, 8.0, 1.0), (.8, 7.4, 1.4), (0, 0, 2.2), sigue=con(m), lente=26), busto(w("llegó") - .1, p, .6, 5.0, 1.85), busto(t3 - .1, p, -1.5, 4.4, 1.9)], latigos=[w("llegó") - .1, t3 - .1], temblores=[(0, 40, .03)])
        return e

    def s_belgica(sc, dur):
        w = Reloj(N, "belgica")
        t1, t2 = w("quince"), w("tercer")
        cl = [(0, 3), (t1 + .4, 15), (dur, 15.2)]
        m = cohetes(sc, "belgica", dur, [(cl, ROJ), ([(0, 12)], NAR)], D, ETQ, F, techo=12, marcas=(5, 10, 15), sep=2.8)
        p, h = m.piloto(BEL, 0, 2, cara="feliz", alto=1.84), m.piloto(HOL, 1, 1, cara="triste", alto=1.82)
        caras(p, (t1, "grito"), (t2 - .4, "enfadado"))
        e = m.e
        e.marcador([(0, 3), (t1 + .4, 15)], [(0, 0)])
        e.cifra(t1, w("lo") - .1, "15", "BÉLGICA", "rojo")
        e.cifra(t2, 99, "TERCERA", "SU MEJOR PUESTO", "blanco")
        e.planos([busto(0, p, .6, 4.6), toma(t1 - .1, (.3, 9.8, 1.8), (.2, 9.2, 2.0), (0, 0, 2.0), sigue=con(m), lente=25), busto(w("lo") - .1, p, -.6, 4.4), cara(t2 - .05, p, .45, 1.74)], latigos=[0, t1 - .1, w("lo") - .1], temblores=[(0, 50, .03)])
        return e

    def s_mexico(sc, dur):
        w = Reloj(N, "mexico")
        t1, t2 = w("dieciocho"), w("más")
        cl = [(0, 9), (t1 - .1, 13), (t1 + .6, 18), (dur, 18.2)]
        m = cohetes(sc, "mexico", dur, [([(0, 15)], ROJ), (cl, VER), ([(0, 12)], NAR)], D, ETQ, F, techo=12, marcas=(10, 15, 18), sep=2.5)
        b, p, h = m.piloto(BEL, 0, 2, cara="picaro", alto=1.84), m.piloto(MEX, 1, 3, cara="enfadado", alto=1.8), m.piloto(HOL, 2, 1, cara="triste", alto=1.82)
        caras(p, (t1, "grito"), (t2 + .3, "feliz"))
        caras(b, (t1 + .3, "sorpresa"))
        bota(p, t1 + .6, t2 + .6, .24)
        e = m.e
        e.marcador([(0, 9), (t1 - .1, 13), (t1 + .6, 18)], [(0, 0)])
        e.cifra(t1, t2 - .1, "¡18!", "MÉXICO", "verde")
        e.cifra(w("españa"), 99, "UNO MÁS", "QUE ESPAÑA, FRANCIA E INGLATERRA", "amarillo")
        e.fx("golpe", t0=t1 + .6, dur=.35)
        e.planos([busto(0, p, .6, 4.4), toma(t1 - .1, (.2, 11.8, 2.4), (.1, 11.2, 2.4), (0, 0, 1.7), sigue=con(m, 1), lente=26), busto(w("españa") - .1, p, -.6, 4.6), vertigo(w("francia") - .05, p, 1)], latigos=[0, t1 - .1, w("españa") - .1], temblores=[(t1 + .6, 9, .06)])
        return e

    def s_raro(sc, dur):
        """Ocho despegues que chocan, uno tras otro, con el mismo techo: OCTAVOS."""
        w = Reloj(N, "raro")
        t0, t1 = w("nueve") - .5, w("octavos")
        paso, cl, ca = (t1 - t0) / 8, [(0, 15.4)], []
        for i in range(8):
            cl += [(t0 + paso * i, 15.4), (t0 + paso * (i + .62), 17.0), (t0 + paso * (i + .72), 16.8)]
            ca += [(t0 + paso * (i + .61), i), (t0 + paso * (i + .62), i + 1)]
        cl += [(t1 + .02, 15.4), (t1 + .5, 15.0), (dur, 15.0)]
        m = cohetes(sc, "raro", dur, [(cl, VER)], D, ETQ, F, techo=12, marcas=(), meta=(19.0, "OCTAVOS"))
        p = m.piloto(MEX, 0, 3, cara="enfadado", alto=1.8)
        caras(p, (t0, "grito"), (t1 - .6, "sorpresa"), (t1 + .2, "triste"))
        for i in range(8):
            x = t0 + paso * (i + .62)
            humo((0, .5, 0.55 + 17.0 * D + 3.0), x, (255, 236, 170), 6, .5, 40 + i)
        fijo = Vector((0, 0, 16.4 * D))
        e = m.e
        e.cifra(t0 + paso * .62, t1 - .05, "{}", "VECES", "amarillo", [(0, 0)] + ca)
        e.cifra(t1, 99, "OCTAVOS", "8 DE LOS ÚLTIMOS 9", "rojo")
        e.fx("golpe", t0=t1, dur=.35)
        e.planos([busto(0, p, .6, 4.4), cara(w("raro") - .1, p, -.45, 1.74), toma(t0 - .1, (1.0, 8.6, 1.8), (.6, 8.0, 2.0), (0, 0, 2.5), sigue=lambda t: fijo, lente=26),
                  toma(w("acabaron") - .05, (2.9, 4.4, .9), (2.6, 4.1, 1.1), (0, 0, 2.6), sigue=lambda t: fijo, lente=22), toma(w("mismo") - .05, (-1.0, 4.4, 2.9), (-.7, 4.1, 2.8), (0, 0, 2.5), sigue=lambda t: fijo, lente=24), busto(t1 - .05, p, .6, 4.8, 1.9)],
                 latigos=[t0 - .1, w("acabaron") - .05, t1 - .05], temblores=[(t0 + paso * (i + .62), 4, .05) for i in range(8)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("y"), w("decimonovena") - .3
        cl = [(0, 14.5), (t1, 18), (t2, 18), (dur, 18.9)]
        m = cohetes(sc, "cierre", dur, [(cl, VER)], D, ETQ, F, techo=12, marcas=(15, 18), copa=22.4)
        p = m.piloto(MEX, 0, 3, cara="enfadado", alto=1.8)
        caras(p, (t1, "sorpresa"), (t2, "grito"))
        brazos_arriba(p, fr(t2), 2.6)
        e = m.e
        e.marcador([(0, 18)], [(0, 0)])
        e.cifra(.15, t1 - .1, "18", "DESPEGUES", "verde")
        e.cifra(w("sigue"), t2 - .05, "AHÍ SIGUE", "", "blanco")
        e.cifra(t2, 99, "¿A LA 19.ª?", "", "amarillo")
        e.planos([busto(0, p, .6, 4.6), toma(t1 - .05, (.8, 9.4, 3.0), (.5, 9.2, 4.2), (0, 0, 3.0), (0, 0, 4.1), sigue=lambda t: Vector((0, 0, 18 * D)), lente=25),
                  toma(w("ahí") - .05, (1.0, 3.4, 6.6), (.7, 3.2, 6.8), (0, 0, 2.6), sigue=lambda t: Vector((0, 0, 18 * D)), lente=20), subiendo(t2 - .05, p, -1), cara(w("decimonovena") + .6, p, .45, 1.74)], latigos=[0, t1 - .05, t2 - .05], temblores=[(t2, 40, .03)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
