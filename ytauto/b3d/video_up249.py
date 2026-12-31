"""249 «¿Brasil sin Pelé o Argentina sin Maradona?»: una balanza; cada Mundial flota sobre quien lo ganó y se va con él.
Guion: guiones/249_sin_pele_sin_maradona.yaml. Brasil 5 − 3 + 1 (1962, con Pelé lesionado) = 3; Argentina 3 − 1 − 1 = 1."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, F, ETQ = "249", (AMA, ALB), ("BRASIL SIN PELÉ", "ARGENTINA SIN MARADONA")
    ROM = lambda: jug("romario", AMA, "11", "rapado", "negro", "morena", **_BRA)
    GAR = lambda: jug("garrincha", AMA, "7", "raya", "negro", "morena", **_BRA)
    KEM = lambda: jug("kempes", ALB, "10", "raya", "castano", "clara", mel=.3, **_ARG)
    _BRA = dict(pan=(30, 90, 200), med=BLA, rib=(0, 140, 70))
    _ARG = dict(pan=(22, 22, 30), med=(245, 245, 250), rib=(120, 185, 235), ray=((120, 185, 235), 15))
    SITIO = dict(pele=("a", 0, .52), rom=("a", .84, -.12), naz=("a", -.84, -.12), gar=("a", 0, .42), diego=("b", 0, .42), kem=("b", -.84, -.12), messi=("b", .84, -.12))

    def base(sc, n, dur, giro, ca=None, cb=None):
        m = balanza(sc, n, dur, giro, ETQ, F, "templo", (24, 140, 92))
        if ca:
            m.e.marcador(ca, cb)
        return m

    def en(m, dur, quien, clave, sem, t0=-1.0, fuera=99.0, copas=1, tc=-1.0, **k):
        """Jugador en su plato con sus Mundiales encima; en `fuera` sale despedido hacia arriba y se los lleva."""
        n, dx, dy = SITIO[clave]
        b, s = m.en(n), 1 if n == "a" else -1

        def pos(t):
            p = b(t) + Vector((dx, dy, 0))
            if t0 > 0 and t0 <= t < t0 + .34:
                p.z += 3.6 * (1 - ((t - t0) / .34) ** 2)
            if t >= fuera:
                u = t - fuera
                p = b(fuera) + Vector((dx + s * 1.1 * u, dy + 1.2 * u, 7.5 * u - 1.5 * u * u))
            return p
        p = pon(m.e, quien, pos, dur, sem, t0, fuera + 1.0, **k)
        if copas:
            premios(p, "mundial", copas, tc, dur, por=3, s=1.35, paso=.5, t1=fuera + .9, sube=.55 if clave in ("pele", "diego", "gar") else 0)
        if fuera < dur:
            caras(p, (fuera - .05, "sorpresa"))
            agita(p, fuera, fuera + .9)
        return p

    def plato(t, m, n, lado=.6, d=5.4, z=2.3, mz=1.5, lente=25):
        return dict(t=t, sigue=m.en(n), de=((lado, d, z), (lado * .7, d - .4, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def ancha(t, x=0.0, d=9.4, z=2.4, mz=2.35):
        return toma(t, (x + .3, d, z), (x, d - .7, z), (x, 0, mz), lente=24)

    def lado_a(t, z=2.8):
        """La balanza en diagonal, desde el plato de Brasil."""
        return toma(t, (4.5, 5.2, z), (4.2, 4.9, z), (.47, 0, 1.92), lente=22)

    def lado_b(t, z=2.8):
        """Lo mismo, desde el plato de Argentina."""
        return toma(t, (-3.9, 6.2, z), (-3.6, 5.9, z), (-.75, 0, 2.0), lente=22)

    def brasil(m, dur, **k):
        return [en(m, dur, ROM, "rom", 2, alto=1.72, **k), en(m, dur, "nazario", "naz", 3, **k)]

    def argentina(m, dur, messi=True, **k):
        g = [en(m, dur, KEM, "kem", 5, alto=1.8, **k)]
        return g + ([en(m, dur, "messi", "messi", 6, **k)] if messi else [])

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("brasil") - .1, w("argentina") - .1
        m = base(sc, "gancho", dur, [(0, .3), (.7, -.1), (t1, .16), (t2, -.12), (dur, .02)])
        p, d = en(m, dur, "pele", "pele", 1, copas=3), en(m, dur, "maradona", "diego", 4, copas=1)
        brasil(m, dur)
        argentina(m, dur)
        caras(p, (t1, "grito"), (w("pelé"), "sorpresa"))
        caras(d, (t2, "grito"), (w("maradona"), "sorpresa"))
        e = m.e
        e.titulo("¿BRASIL SIN PELÉ O", "ARGENTINA SIN DIEGO?")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, p, -.45, 1.8), ancha(.5), plato(t1, m, "a", -.5), plato(t2, m, "b", .5), cara(w("maradona") - .05, d, .45, 1.8)], latigos=[.5, t1, t2], temblores=[(0, 9, .05)])
        return e

    def s_brasil(sc, dur):
        w = Reloj(N, "brasil")
        t1, t2, t3, t4 = w("cinco"), w("tres"), w("fuera"), w("dos")
        m = base(sc, "brasil", dur, [(0, .3), (t3, .3), (t3 + .35, -.2), (t3 + .8, -.15), (dur, -.14)], [(0, 0), (t1 - .15, 0), (t1 + .2, 5), (t3, 5), (t3 + .3, 2)], [(0, -1)])
        p = en(m, dur, "pele", "pele", 1, fuera=t3, copas=3, tc=t1, cara="feliz")
        g = brasil(m, dur, tc=t1 - .1)
        argentina(m, dur)
        en(m, dur, "maradona", "diego", 4, copas=1)
        for x in g:
            caras(x, (t3 + .1, "sorpresa"), (t4, "triste"))
        e = m.e
        e.cifra(t1, w("pero") - .05, "5", "MUNDIALES", "amarillo")
        e.cifra(t2, t3 - .08, "3", "CON PELÉ", "amarillo")
        e.grito(t3, t4 - .1, "¡FUERA!", "rojo", 1100)
        e.cifra(t4, 99, "2", "SIN PELÉ", "amarillo")
        e.fx("golpe", t0=t3, dur=.35)
        e.planos([plato(0, m, "a", -.5), busto(w("pero") - .05, p, -.5, 4.6, 1.8), ancha(t3 - .12), plato(t4 - .1, m, "a", -.4, 5.2)], latigos=[0, w("pero") - .05, t4 - .1], temblores=[(t3, 10, .07)])
        return e

    def s_argentina(sc, dur):
        w = Reloj(N, "argentina")
        t1, t2, t3, t4 = w("tres"), w("sin"), w("dos"), w("empate")
        m = base(sc, "argentina", dur, [(0, -.16), (t2 + .3, -.17), (t2 + .75, .08), (t3, -.03), (t4, 0)], [(0, 2)], [(0, 0), (t1 - .1, 0), (t1 + .2, 3), (t2 + .3, 3), (t2 + .5, 2)])
        brasil(m, dur)
        g = argentina(m, dur, tc=t1 - .1)
        d = en(m, dur, "maradona", "diego", 4, fuera=t2 + .3, copas=1, tc=t1, cara="grito")
        for x in g:
            caras(x, (t2 + .4, "sorpresa"), (t4, "enfadado"))
        e = m.e
        e.cifra(t1, t2 - .1, "3", "MUNDIALES", "celeste")
        e.cifra(t3, t4 - .1, "2", "SIN MARADONA", "celeste")
        e.cifra(t4, 99, "¡EMPATE!", "2 A 2", "blanco")
        e.fx("golpe", t0=t2 + .3, dur=.3)
        e.planos([plato(0, m, "b", .5), busto(t2 - .2, d, .5, 4.8, 1.8), ancha(t2 + .55, 0, 9.0), lado_b(t4 - .05)], latigos=[0, t2 - .2], temblores=[(t2 + .3, 9, .06)])
        return e

    def s_raro(sc, dur):
        """1962: Pelé se rompe en el segundo partido y la copa la gana Garrincha."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("sesenta"), w("lesionó"), w("ganaron")
        m = base(sc, "raro", dur, [(0, 0), (t2, .02), (t2 + .6, .06), (t3, 0), (t3 + .5, .1)], [(0, 2)], [(0, 2)])
        g = brasil(m, dur)
        argentina(m, dur)
        p = en(m, dur, "pele", "pele", 1, copas=0, fuera=t3 - .8, cara="feliz")
        q = en(m, dur, GAR, "gar", 7, t0=t3 - .02, tc=t3 + .33, alto=1.7, cara="grito")
        caras(p, (t2, "sorpresa"), (t2 + .5, "triste"))
        f = fr(t2)
        p.pose(f, hips=(0, 0), knees=(0, 0), lean=0)
        p.pose(f + 6, hips=(-.9, 0), knees=(1.5, .15), shoulders=((-.95, -.12), (-.95, .12)), elbows=(-.5, -.5), lean=.2)
        for i in range(1, 9):
            p.pose(f + 6 + 7 * i, hips=(-.9, -.12 * (i % 2)), knees=(1.5, .35 * (i % 2)), shoulders=((-.95, -.12), (-.95, .12)), elbows=(-.5, -.5), lean=.2 + .04 * (i % 2), pelvis_z=.07 * (i % 2))
        for x in g:
            caras(x, (t2 + .2, "sorpresa"), (t3 + .2, "grito"))
        e = m.e
        e.cifra(t1, t2 - .1, "1962", "MUNDIAL DE CHILE", "blanco")
        e.cifra(t2, t2 + .8, "LESIONADO", "", "rojo")
        e.cifra(t3 + .1, 99, "¡SIN ÉL!", "GARRINCHA Y COMPAÑÍA", "amarillo")
        e.planos([ancha(0), cara(w("raro") - .1, p, .45, 1.74), busto(t1 - .1, p, -.5, 4.2), toma(t2 - .05, (-.6, 3.9, 1.0), (-.4, 3.7, 1.0), (0, 0, 1.02), sigue=p.pos, lente=25), plato(t3 - .85, m, "a", -.4, 5.4), busto(w("sin") - .05, q, .5, 4.6, 1.85)], latigos=[t1 - .1, t3 - .85], temblores=[(t3 + .32, 9, .06)])
        return e

    def s_vuelve(sc, dur):
        w = Reloj(N, "vuelve")
        t1 = w("tres")
        m = base(sc, "vuelve", dur, [(0, .08), (t1 - .1, .08), (t1 + .3, .27), (dur, .22)], [(0, 2), (t1 - .1, 2), (t1 + .05, 3)], [(0, 2)])
        g = brasil(m, dur) + [en(m, dur, GAR, "gar", 7, alto=1.7, cara="feliz")]
        a = argentina(m, dur)
        for x in g:
            caras(x, (t1, "grito"))
        for x in a:
            caras(x, (t1 + .1, "enfadado"))
        e = m.e
        e.cifra(t1, 99, "3", "BRASIL SIN PELÉ", "amarillo")
        e.planos([plato(0, m, "a", -.5), cara(w("vuelve") - .1, g[2], .45, 1.8), ancha(w("brasil") - .05, 0, 9.0)], latigos=[0, w("brasil") - .05], temblores=[(t1 + .25, 9, .05)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("messi"), w("uno"), w("tres")
        m = base(sc, "cierre", dur, [(0, .2), (t1 + .3, .2), (t1 + .8, .36), (t3 - .1, .36), (t3 + .15, .48), (t3 + .5, .43), (dur, .43)], [(0, 3)], [(0, 2), (t1 + .3, 2), (t1 + .45, 1)])
        g = brasil(m, dur) + [en(m, dur, GAR, "gar", 7, alto=1.7, cara="feliz")]
        k = argentina(m, dur, messi=False)[0]
        l = en(m, dur, "messi", "messi", 6, fuera=t1 + .3, cara="picaro")
        caras(k, (t1 + .4, "sorpresa"), (t3 + .2, "triste"))
        for x in g:
            caras(x, (t1 + .5, "sorpresa"), (t3, "grito"))
            brazos_arriba(x, fr(t3 + .1), 2.4)
        confeti_desde((2.3, 1.8, 0), 2.0, 3.4, 120, fr(t3 + .1), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t2, t3 - .1, "1", "ARGENTINA", "celeste")
        e.cifra(t3, 99, "3 A 1", "BRASIL SIN PELÉ", "amarillo")
        e.fx("golpe", t0=t3 + .15, dur=.35)
        e.planos([busto(0, l, .5, 4.6, 1.75), cara(w("quitas") - .05, l, -.45, 1.74), ancha(t1 + .15, 0, 9.4), plato(w("solo") - .05, m, "b", .5, 5.4), ancha(t3 - .15, 0, 9.0), lado_a(w("uno", 2) + .1, 2.2)], latigos=[0, w("solo") - .05, t3 - .15], temblores=[(t1 + .3, 9, .06), (t3 + .15, 12, .08)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
