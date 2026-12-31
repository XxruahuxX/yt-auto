"""233 «Goles con el Barça: Messi solo contra cinco leyendas»: dos tubos; cada gol es un balón.
Guion: guiones/233_messi_vs_leyendas_barca.yaml. Ronaldinho 94, Neymar 105, Rivaldo 130, Eto'o 130 y Luis Suárez 198: 657. Messi, 672."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, D, F, ETQ = "233", .0128, (GRB, AZU), ("LAS CINCO LEYENDAS", "MESSI")

    def base(sc, n, dur, cl, cm, ca=None, cb=None, D=D, **k):
        m = tubos(sc, n, dur, [(cl, GRB), (cm, AZU)], D, ETQ, F, col=(38, 62, 128), sep=2.7, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def entran(m, gente, dur):
        """gente: [(quién, desde)]: cada uno releva al anterior encima de los balones, con una nube de humo."""
        ps = []
        for i, (q, t) in enumerate(gente):
            fin = gente[i + 1][1] if i + 1 < len(gente) else 99.0
            ps.append(m.encima(q, 0, 11 + i, t0=t if i else -1.0, t1=fin, cara="feliz"))
            if i:
                humo((m.xs[0], .4, m.nivel[0](t) + .5), t - .1, n=10, r=.8, semilla=3 + i)
        return ps

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t = [w("messi") - .1, w("ronaldinho") - .1, w("neymar") - .08, w("otras") - .1]
        cl = [(0, 150), (dur, 330)]
        m = base(sc, "gancho", dur, cl, cl)
        a, b, c = entran(m, [("ronaldinho_bar", 0), ("neymar_bar", t[2]), ("suarez", t[3] + .1)], dur)
        l = m.encima("messi_bar", 1, 3)
        caras(l, (0, "picaro"), (t[0], "grito"))
        caras(b, (t[2], "picaro"))
        caras(c, (t[3], "grito"))
        e = m.e
        e.titulo("¿MÁS GOLES", "CON EL BARÇA?")
        nombre(e, t[0] + .06, t[1] - .05, "MESSI", l, AZU)
        nombre(e, t[1] + .06, t[2] - .05, "RONALDINHO", a, GRB)
        nombre(e, t[2] + .06, t[3] - .05, "NEYMAR", b, GRB)
        e.cifra(w("tres"), 99, "5 CONTRA 1", "", "amarillo")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, -.45), toma(.6, (.3, 4.8, 6.6), (0, 4.5, 6.9), (0, 0, 2.3), (0, 0, 2.9), lente=22), esquina(1.2, a, 1), busto(t[0], l, .6, 4.2, 1.7), busto(t[1], a, -.6, 4.2, 1.7), esquina(t[3], l, -1)],
                 latigos=[.6, 1.2, t[0], t[1], t[3]], temblores=[(0, 9, .05)])
        return e

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        t1, t2, t3 = w("noventa"), w("neymar"), w("ciento")
        cl = [(0, 0), (t1 - .2, 30), (t1 + .5, 94), (t3 - .2, 94), (t3 + .5, 199)]
        m = base(sc, "dos", dur, cl, [(0, 0)], cl)
        a, b = entran(m, [("ronaldinho_bar", 0), ("neymar_bar", t2)], dur)
        l = m.encima("messi_bar", 1, 3, cara="picaro")
        caras(a, (t1, "grito"))
        caras(b, (t2, "picaro"), (t3, "grito"))
        e = m.e
        nombre(e, .1, t1 - .1, "RONALDINHO", a, GRB)
        e.cifra(t1, t2 - .1, "94", "RONALDINHO", "amarillo")
        nombre(e, t2 + .1, t3 - .1, "NEYMAR", b, GRB)
        e.cifra(t3, 99, "+105", "NEYMAR", "amarillo")
        e.planos([busto(0, a, .7, 4.6, 1.7), busto(t2 - .05, b, -.6, 4.6, 1.7), toma(t3 + .1, (.4, 9.4, 3.2), (.2, 8.8, 3.4), (0, 0, 2.9), lente=26)], latigos=[0, t2 - .05, t3 + .1])
        return e

    def s_cuatro(sc, dur):
        w = Reloj(N, "cuatro")
        t1, t2, t3, t4 = w("eto'o"), w("ciento"), w("ya"), w("cuatrocientos")
        cl = [(0, 199), (.25, 205), (t1, 329), (t1 + .25, 335), (t2 + .5, 459), (dur, 459)]
        m = base(sc, "cuatro", dur, cl, [(0, 0)], cl)
        a, b = entran(m, [("rivaldo", 0), ("etoo", t1)], dur)
        l = m.encima("messi_bar", 1, 3, cara="picaro")
        caras(l, (t3, "sorpresa"))
        caras(b, (t2, "grito"))
        e = m.e
        nombre(e, .1, t1 - .05, "RIVALDO", a, GRB)
        nombre(e, t1 + .1, t2 - .05, "ETO'O", b, GRB)
        e.cifra(t2, t3 - .1, "130", "CADA UNO", "amarillo")
        e.cifra(t4, 99, "459", "Y FALTA UNO", "blanco")
        e.planos([busto(0, a, .7, 4.6, 1.7), busto(t1 - .05, b, -.6, 4.6, 1.7), vertigo(t3 - .1, b), cara(w("cincuenta"), l, .45)], latigos=[0, t1 - .05, t3 - .1, w("cincuenta")])
        return e

    def s_suarez(sc, dur):
        w = Reloj(N, "suarez")
        t1, t2 = w("ciento"), w("seiscientos")
        cl = [(0, 459), (t1 - .2, 480), (t1 + .8, 657), (dur, 657)]
        m = base(sc, "suarez", dur, cl, [(0, 0)], cl)
        a = m.encima("suarez", 0, 15, cara="picaro")
        l = m.encima("messi_bar", 1, 3, cara="enfadado")
        caras(a, (t1, "grito"), (t2 + .4, "feliz"))
        caras(l, (t2, "sorpresa"))
        e = m.e
        nombre(e, .1, t1 - .1, "LUIS SUÁREZ", a, GRB)
        e.cifra(t1, t2 - .1, "+198", "LUIS SUÁREZ", "amarillo")
        e.cifra(t2, 99, "657", "ENTRE LOS CINCO", "rojo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([dict(busto(0, a, .7, 4.6, 1.7), fin=1.167), subiendo(t1 + .1, a), torre(w("ocho") + .15, 4.6), cara(t2, l, -.45), vertigo(w("siete") - .15, a)], latigos=[0, t1 + .1, t2, w("siete") - .15], temblores=[(t2, 9, .06)])
        return e

    def s_raro(sc, dur):
        """El pase: Ronaldinho golpea y el balón cae, en arco, donde Messi."""
        w = Reloj(N, "raro")
        t1, t2 = w("gol"), w("pase")
        m = base(sc, "raro", dur, [(0, 94)], [(0, 60), (t2 + .9, 60), (t2 + 1.1, 72)], D=.02, marcas=0)
        a, l = m.encima("ronaldinho_bar", 0, 11, cara="feliz"), m.encima("messi_bar", 1, 3, cara="feliz")
        o = pelota("pase", .24)
        p0, p1 = Vector((m.xs[0], .75, m.nivel[0](0) + .45)), Vector((m.xs[1], .75, m.nivel[1](0) + 1.2))
        for f in range(1, fr(dur) + 4):
            t = (f - 1) / FPS
            u = max(0, min(1, (t - t2 + .05) / .75))
            q = p0.lerp(p1, u) + Vector((0, 0, 2.3 * 4 * u * (1 - u) + (.16 * abs(math.sin(t * 6)) if not u else 0)))
            key(o, f, location=q, rotation_euler=(t * 8, 0, t * 5))
        a.pose(fr(t2 - .3), hips=(.7, 0), knees=(.9, .1), shoulders=((-.5, .5), (.4, -.5)), lean=-.05)
        a.pose(fr(t2), hips=(-1.1, .1), knees=(.1, .1), shoulders=((.5, .6), (-.6, -.6)), lean=-.12)
        a.reposo(fr(t2 + .5))
        brazos_arriba(l, fr(t2 + .95), 2.3)
        caras(a, (t2, "grito"), (t2 + .8, "feliz"))
        caras(l, (t1, "picaro"), (t2 + .2, "sorpresa"), (t2 + .9, "grito"))
        e = m.e
        e.cifra(t1, t2 - .1, "1.er GOL", "DE MESSI", "celeste")
        e.cifra(t2 + .1, 99, "PASE", "DE RONALDINHO", "amarillo")
        e.planos([busto(0, l, .6, 4.0, 1.6), toma(w("primer") - .1, (.3, 7.8, 3.0), (.1, 7.0, 3.1), (0, 0, 2.9), lente=26)], latigos=[0, w("primer") - .1], temblores=[(t2, 6, .04)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("quinientos"), w("seiscientos"), w("seiscientos", 2)
        cm = [(0, 1), (t1 - .3, 330), (t1 + .2, 500), (t2 - .1, 540), (t2 + .3, 600), (t3 - .1, 640), (t3 + .7, 672), (dur, 672)]
        m = base(sc, "cierre", dur, [(0, 657)], cm, [(0, 657)], cm, D=.0132)
        s, l = m.encima("suarez", 0, 15, cara="picaro"), m.encima("messi_bar", 1, 3, cara="enfadado")
        caras(s, (t2, "enfadado"), (t3 + .4, "sorpresa"))
        caras(l, (t1, "grito"), (t3 + .8, "feliz"))
        manos_cabeza(s, fr(t3 + .8))
        bota(l, t3 + .8, dur, .24)
        confeti_desde((m.xs[1], 1.6, m.nivel[1](dur)), 1.8, 2.8, 120, fr(t3 + .7), fr(dur) + 20, 21)
        e = m.e
        e.cifra(t1, t2 - .1, "500", "", "celeste")
        e.cifra(t2, t3 - .1, "600", "", "celeste")
        e.cifra(t3, 99, "{}", "MESSI SOLO", "amarillo", [(t3, 640), (t3 + .7, 672)])
        e.fx("golpe", t0=t3 + .7, dur=.35)
        e.planos([busto(0, l, -.6, 4.6, 1.7), subiendo(t1 - .3, l, -1), esquina(t2 + .3, l, -1), cara(t3 + .05, l, .45), toma(w("setenta") + .25, (0, 8.6, 9.6), (0, 7.8, 9.8), (0, 0, 9.7), lente=26)],
                 latigos=[0, t1 - .3, t2 + .3, w("setenta") + .25], temblores=[(t3 + .7, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
