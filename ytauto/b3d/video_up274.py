"""274 «¿Más goles en Champions: Cristiano solo o seis Balones de Oro juntos?»: una balanza y un kilo por gol.
Guion: guiones/274_cristiano_vs_balones_de_oro.yaml. Zidane 14, Ronaldo 14, Ronaldinho 18, Figo 24, Rivaldo 27 y Kaká 30: 127. Cristiano, 140."""
from . import duelo as du
from .duelo import bpy

GOLES = (14, 14, 18, 24, 27, 30)
TRES, SEIS, CRI = sum(GOLES[:3]), sum(GOLES), 140

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F = "274", (ROJ, AZU)
    # quién, rótulo y sitio en el plato: tres delante y tres detrás, subidos a un cajón, como en la foto de un equipo
    SEL = (("zidane_mad", "ZIDANE", -.92, .32), ("nazario_mad", "RONALDO", 0, .56), ("ronaldinho_bar", "RONALDINHO", .92, .32),
           ("figo", "FIGO", -.88, -.5), ("rivaldo", "RIVALDO", .88, -.5), ("kaka_mil", "KAKÁ", 0, -.56))
    CAJON = .62

    def base(sc, n, dur, giro, cb=None, ca=None):
        m = balanza(sc, n, dur, giro, ("CRISTIANO", "6 BALONES DE ORO"), F, "templo", (36, 74, 170))
        o = caja("cajon", (0, 0, 0), (2.36, .62, CAJON), metal("cajon", (232, 176, 60), .35), bisel=.06)
        o.parent = m.pl["b"]
        o.location = (0, -.54, CAJON / 2 - .02)
        if cb:
            m.e.marcador(ca or [(0, -1)], cb)
        return m

    def leyenda(m, i, t0=-1.0, **k):
        q, _, dx, dy = SEL[i]
        b, dz = m.en("b"), CAJON if i > 2 else 0.0

        def pos(t):
            p = b(t) + Vector((dx, dy, dz))
            if t0 > 0 and t0 <= t < t0 + .34:
                p.z += 3.6 * (1 - ((t - t0) / .34) ** 2)
            return p
        return pon(m.e, q, pos, m.e.dur, 11 + i, t0, alto=G[q][1] * .93, **k)

    def plato(t, m, n, lado=.6, d=5.2, z=2.3, mz=1.2, lente=26):
        return dict(t=t, sigue=m.en(n), de=((lado, d, z), (lado * .7, d - .4, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def ancha(t, x=0.0, d=9.6, z=2.4, mz=2.15):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), lente=24)

    def lado_a(t, z=2.8):
        return toma(t, (4.5, 5.2, z), (4.2, 4.9, z), (.47, 0, 1.92), lente=22)

    def reparte(m, tipo, n, cuantos, t0, t1, s):
        """Trofeos que caen en el borde de delante del plato, uno a uno."""
        for i in range(cuantos):
            o, t = trofeo(tipo, f"{tipo}{n}{i}"), t0 + (t1 - t0) * i / max(1, cuantos - 1)
            g = PI / 2 + (i - (cuantos - 1) / 2) * (1.9 / max(cuantos, 4))
            d = Vector((math.cos(g) * 1.14, math.sin(g) * 1.14, .06))
            for f in range(1, fr(m.e.dur) + 6):
                u = ((f - 1) / FPS - t) / .3
                key(o, f, location=m.en(n)((f - 1) / FPS) + d + Vector((0, 0, 3.6 * (1 - min(1, u) ** 2))) if u >= 0 or t0 <= 0 else (0, 0, -60), scale=(s,) * 3, rotation_euler=(0, 0, .3 * i))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("cristiano") - .1, w("seis") - .1, w("oro") - .1
        m = base(sc, "gancho", dur, [(0, .15), (t1, .05), (t1 + .4, .2), (t2, .1), (t2 + .5, -.15), (dur, .05)])
        c, g = m.sube("cr", "a", 0, 4, cara="enfadado"), [leyenda(m, i, cara=("picaro", "feliz")[i % 2]) for i in range(6)]
        m.carga("a", 7, 0, 0, "balon")
        reparte(m, "balon", "b", 6, 0, 0, .9)
        caras(c, (t1, "grito"))
        for p in g[:3]:
            caras(p, (t2, "grito"))
        e = m.e
        e.titulo("¿CRISTIANO SOLO", "O 6 BALONES DE ORO?")
        nombre(e, t1 + .06, t2 - .05, "CRISTIANO", c, ROJ)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, c, -.45, 1.84), ancha(.5), busto(t1, c, -.7), plato(t2, m, "b", .7, 5.4, 2.4, 1.35), busto(t3, g[2], .7, 3.9, 1.7), ancha(t3 + .75)], latigos=[.5, t1, t2, t3], temblores=[(0, 9, .05)])
        return e

    def caen(sc, n, dur, ids, ts, giro, v0):
        """Caen uno por cifra y el plato baja con cada uno."""
        cl = [(0, v0)]
        for i, t in zip(ids, ts):
            cl += [(t - .05, v0), (t + .4, v0 + GOLES[i])]
            v0 += GOLES[i]
        m = base(sc, n, dur, giro, cl + [(99, v0)])
        c = m.sube("cr", "a", 0, 4, cara="picaro")
        m.carga("a", 7, 0, 0, "balon")
        g = [leyenda(m, i, t0=max(.03, t - .5), cara="grito") for i, t in zip(ids, ts)]
        for p, i, t, t1 in zip(g, ids, ts, [x - .5 for x in ts[1:]] + [99]):
            caras(p, (t + .3, "feliz"))
            m.e.cifra(t, t1, "+" + str(GOLES[i]), SEL[i][1], "celeste")
        return m, c, g

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        t = [w("catorce"), w("catorce", 2), w("dieciocho")]
        m, c, g = caen(sc, "tres", dur, (0, 1, 2), t, [(0, .43), (t[0], .43), (t[0] + .5, .38), (t[1], .38), (t[1] + .5, .33), (t[2], .33), (t[2] + .5, .27), (dur, .27)], 0)
        u = [w("ronaldo") - .1, w("ronaldinho") - .1]
        m.e.planos([busto(0, g[0], .7, 4.3), ancha(t[0] + .35, 0, 9.2), busto(u[0], g[1], -.6, 4.3), lado_a(t[1] + .3), busto(u[1], g[2], -.7, 4.3), ancha(t[2] + .4, 0, 9.0)], latigos=[0] + u, temblores=[(max(.03, x - .5) + .34, 8, .05) for x in t])
        return m.e

    def s_seis(sc, dur):
        w = Reloj(N, "seis")
        t, t4 = [w("veinticuatro"), w("veintisiete"), w("treinta")], w("ciento")
        m, c, g = caen(sc, "seis", dur, (3, 4, 5), t, [(0, .27), (t[0], .27), (t[0] + .5, .17), (t[1], .17), (t[1] + .5, .05), (t[2], .05), (t[2] + .5, -.08), (t4, -.1), (t4 + .5, -.2), (dur, -.22)], TRES)
        v = [leyenda(m, i, cara="feliz") for i in range(3)]
        caras(c, (t[1], "enfadado"), (t4, "sorpresa"))
        for p in v:
            caras(p, (t4, "grito"))
        e = m.e
        e.meta["cifras"][-1][1] = t4 - .08
        e.cifra(t4, 99, "127", "ENTRE LOS SEIS", "amarillo")
        e.fx("golpe", t0=t4, dur=.35)
        u = [w("rivaldo") - .1, w("kaká") - .12]
        e.planos([busto(0, g[0], .7, 4.5), ancha(t[0] + .4, 0, 9.2), busto(u[0], g[1], -.7, 4.5), lado_a(t[1] + .4), busto(u[1], g[2], .5, 4.6), plato(t4 - .05, m, "b", .8, 5.6, 2.5, 1.4), ancha(t4 + .8, 0, 9.0)], latigos=[0] + u + [t4 - .05], temblores=[(max(.03, x - .5) + .34, 8, .05) for x in t] + [(t4 + .1, 10, .05)])
        return e

    def s_raro(sc, dur):
        """Cinco copas a cada plato: se queda en equilibrio."""
        w = Reloj(N, "raro")
        t1, t2, t3, t4 = w("cinco"), w("cristiano") - .1, w("cinco", 2), w("solo") - .15
        m = base(sc, "raro", dur, [(0, -.22), (t1, -.22), (t1 + .6, -.3), (t3, -.28), (t3 + .7, 0), (dur, .0)])
        m.e.meta["nombres"] = ["CHAMPIONS DE CR7", "CHAMPIONS DE LOS 6"]
        m.e.marcador([(0, -1), (t3 - .01, -1), (t3, 5)], [(0, -1), (t1 - .01, -1), (t1, 5)])
        c, g = m.sube("cr", "a", 0, 4, cara="enfadado"), [leyenda(m, i, cara="feliz") for i in range(6)]
        reparte(m, "champions", "b", 5, t1 - .2, t1 + .35, .62)
        reparte(m, "champions", "a", 5, t3 - .2, t3 + .35, .62)
        caras(c, (t2, "picaro"), (t4, "grito"))
        for p in g:
            caras(p, (t1, "grito"), (t3 + .2, "sorpresa"))
        e = m.e
        e.cifra(t1, t2 - .05, "5 CHAMPIONS", "ENTRE LOS SEIS", "celeste")
        e.cifra(t3, 99, "5 CHAMPIONS", "ÉL SOLO", "amarillo")
        e.planos([cara(0, c, -.45, 1.84), busto(w("raro") - .2, g[1], .6, 4.4), plato(w("seis") - .1, m, "b", .7, 5.6, 2.5, 1.35), toma(t1 + .6, (-3.9, 4.7, 2.7), (-3.6, 4.4, 2.6), (-.6, 0, 1.35), lente=22), busto(t2, c, -.7, 4.4, 1.35), ancha(t4, 0, 9.0, 2.6, 1.25)], latigos=[w("seis") - .1, t2, t4], temblores=[(t1, 12, .04), (t3, 12, .04)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("ciento"), w("gana") - .05
        cl = [(0, -1), (t1 - .06, -1), (t1 - .05, 60), (t1 + .5, SEIS), (t1 + .95, CRI), (99, CRI)]
        m = base(sc, "cierre", dur, [(0, -.2), (t1 - .1, -.2), (t1 + .5, 0), (t1 + .95, .14), (t1 + 1.15, .32), (dur, .32)], [(0, SEIS)], cl)
        c, g = m.sube("cr", "a", 0, 4, cara="enfadado"), [leyenda(m, i, cara="picaro") for i in range(6)]
        m.carga("a", 7, 0, 0, "balon")
        m.carga("a", 7, t1, t1 + .8, "balon", 4, 7)
        caras(c, (t1 - .1, "grito"), (t1 + .95, "feliz"))
        bota(c, t1 + .95, dur, .22)
        for p in g:
            caras(p, (t1 + .5, "sorpresa"), (t2 + .4, "triste"))
        confeti_desde((2.3, 1.8, 0), 2.0, 3.4, 130, fr(t1 + .9), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, 99, "{}", "CRISTIANO SOLO", "amarillo", cl[2:])
        e.fx("golpe", t0=t1 + .95, dur=.35)
        e.planos([cara(0, c, -.45, 1.84), ancha(t1 - .1, 0, 9.4), busto(t1 + 1.1, c, -.6, 4.3, 1.55), plato(t2 + .4, m, "b", .7, 5.6, 2.5, 1.35), lado_a(t2 + 1.2)], latigos=[0, t1 - .1, t2 + .4], temblores=[(t1 + .95, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
