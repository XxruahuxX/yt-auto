"""281 «¿Qué clubes enteros tienen menos Champions que Cristiano solo?»: el agua sube hasta la altura de sus cinco.
Guion: guiones/281_clubes_vs_champions_cristiano.yaml. Juventus 2, Chelsea 2, United 3, Inter 3, Ajax 4, Barça 5, Liverpool 6, Bayern 6, Milan 7 y Madrid 15."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_serie import *

    N, D, CRI = "281", .78, 5
    F, ETQ = (ROJ, AZU), ("CRISTIANO", "EL CLUB")
    C = dict(juve=(2, NEG, "JUVENTUS"), chelsea=(2, AZU, "CHELSEA"), united=(3, ROJ, "UNITED"), inter=(3, AZU, "INTER"), ajax=(4, ROJ, "AJAX"), xavi=(5, GRB, "BARÇA"),
             liverpool=(6, ROJ, "LIVERPOOL"), bayern=(6, ROJ, "BAYERN"), milan=(7, NEG, "MILAN"), ramos_mad=(15, MOR, "MADRID"), cr_mad=(5, NAR, "CRISTIANO"))

    def base(sc, n, dur, qu, agua, ca=None, cb=None, sep=1.9, caen=None, cara="picaro", tema="laguna"):
        m = inundacion(sc, n, dur, [C[q] for q in qu], agua, D, ETQ, F, tema, DIA, sep=sep, col=(20, 140, 200))
        ps = {q: m.sobre(q, i, 11 + i, cae=(caen or {}).get(q), cara=cara) for i, q in enumerate(qu)}
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m, ps

    def nivel(t, m, v, d=8.6, x=0.0, dz=1.5, mz=.7, lente=25):
        """Las columnas de frente, a la altura de v copas."""
        z = m.z0 + v * D
        return toma(t, (x + .5, d, z + dz), (x + .2, d - .5, z + dz), (x, 0, z + mz), lente=lente)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3, t4 = w("cinco"), w("qué") - .1, w("menos") - .1, w("él") - .1
        m, ps = base(sc, "gancho", dur, ("ajax", "juve", "cr_mad", "united", "ramos_mad"), [(0, .2), (dur, 1.6)], sep=1.75)
        c = ps["cr_mad"]
        caras(c, (.05, "grito"), (t2, "picaro"), (t4, "feliz"))
        for q in ("juve", "united", "ajax"):
            caras(ps[q], (t3, "sorpresa"))
        premios(c, "champions", 5, t1 - .1, dur, cada=.07, t1=t2, sube=.14)
        m.e.titulo("¿QUÉ CLUBES TIENEN", "MENOS CHAMPIONS QUE ÉL?")
        m.e.cifra(t1 + .05, t2 - .05, "5", "CHAMPIONS DE CRISTIANO", "naranja")
        m.e.fx("golpe", t0=0, dur=.35)
        return monta(m.e, [(0, pl(cara, c, -.45, 1.86)), (.5, pl(nivel, m, 4, 11.2, 0, 2.2, .4), 1), (t1 - .1, pl(busto, c, -.6, 4.6, 1.85), 1), (t2, pl(toma, (3.0, 7.2, 5.6), (.4, 7.2, 5.5), (2.2, 0, 4.0), (-.6, 0, 4.0), lente=25), 1), (t3, pl(busto, ps["juve"], .6, 4.4), 1), (t4, pl(busto, c, .6, 4.3), 1)], [pl(nivel, m, 4, 10.8, 0, 2.0, .4)], [(0, 9, .05)])

    def caen_dos(sc, n, dur, a, b, ta, ub, tb, tc, ag, v, grito):
        """Dos clubes con sus copas; en tc el agua los tapa. Cristiano, seco en su columna."""
        m, ps = base(sc, n, dur, (a, "cr_mad", b), [(0, ag), (tc - .35, ag + .25), (tc + .1, v + .45), (99, v + .55)], [(0, CRI)], pasos((0, -1), (ta, v)), caen={a: tc - .1, b: tc + .15})
        caras(ps[a], (ta, "grito"))
        caras(ps[b], (tb, "grito"))
        caras(ps["cr_mad"], (tc, "feliz"))
        premios(ps[a], "champions", v, ta - .05, dur, t1=ub + .3, sube=.14)
        premios(ps[b], "champions", v, tb - .05, dur, t1=tc - .2, sube=.14)
        m.e.cifra(ta, ub - .05, str(v), C[a][2], "blanco")
        m.e.cifra(tb, tc - .05, str(v), C[b][2], "celeste")
        m.e.cifra(tc, 99, grito, "TIENEN MENOS QUE ÉL", "amarillo")
        return monta(m.e, [(0, pl(busto, ps[a], .6, 4.7, 1.75)), (ub - .05, pl(busto, ps[b], -.6, 4.7, 1.75), 1), (tc - .12, pl(nivel, m, v, 8.2, 0, 2.0, .9), 1), (tc + .9, pl(busto, ps["cr_mad"], -.6, 4.4))],
                     [pl(nivel, m, v, 8.6, 0, 2.2, 1.0), pl(busto, ps["cr_mad"], .6, 4.4)], [(tc, 16, .04)])

    def s_dos(sc, dur):
        w = Reloj(N, "dos")
        return caen_dos(sc, "dos", dur, "juve", "chelsea", w("dos"), w("chelsea") - .15, w("dos", 2), w("agua") - .2, .5, 2, "¡AL AGUA!")

    def s_tres(sc, dur):
        w = Reloj(N, "tres")
        return caen_dos(sc, "tres", dur, "united", "inter", w("tres"), w("inter") - .1, w("tres", 2), w("tampoco") - .05, 1.6, 3, "¡TAMPOCO!")

    def s_ajax(sc, dur):
        w = Reloj(N, "ajax")
        t1, t2 = w("cuatro"), w("una") - .15
        m, ps = base(sc, "ajax", dur, ("ajax", "cr_mad"), [(0, 3.1), (t2 - .2, 3.5), (t2 + .2, 4.5), (99, 4.6)], [(0, CRI)], pasos((0, -1), (t1, 4)), sep=2.4, caen=dict(ajax=t2))
        caras(ps["ajax"], (t1, "grito"))
        caras(ps["cr_mad"], (t1, "sorpresa"), (t2 + .1, "feliz"))
        premios(ps["ajax"], "champions", 4, t1 - .1, dur, t1=t2 - .1, sube=.14)
        m.e.cifra(t1, t2 - .05, "4", "AJAX", "rojo")
        m.e.cifra(t2, 99, "¡POR UNA!", "CUATRO CONTRA CINCO", "amarillo")
        return monta(m.e, [(0, pl(busto, ps["ajax"], .6, 4.7, 1.8)), (t2 - .1, pl(nivel, m, 4, 7.6, .2, 1.9, .9), 1), (t2 + .85, pl(busto, ps["cr_mad"], -.6, 4.3))], [pl(nivel, m, 4, 8.2, 0, 2.0, 1.0)], [(t2, 14, .04)])

    def s_raro(sc, dur):
        """El Barça y Cristiano, a la misma altura exacta."""
        w = Reloj(N, "raro")
        t1, t2, t3, t4 = w("barça") - .1, w("toda") - .1, w("cinco"), w("empata") - .08
        m, ps = base(sc, "raro", dur, ("xavi", "cr_mad"), [(0, 4.5), (dur, 4.72)], [(0, CRI)], pasos((0, -1), (t3, 5)), sep=2.3)
        b, c = ps["xavi"], ps["cr_mad"]
        caras(b, (t3, "grito"), (t4 + .2, "sorpresa"))
        caras(c, (t3, "sorpresa"), (t4, "feliz"))
        premios(b, "champions", 5, t3 - .1, dur, cada=.06, s=.56, paso=.42)
        premios(c, "champions", 5, t4, dur, cada=.06, s=.56, paso=.42)
        m.e.cifra(t3, t4 - .05, "5", "BARÇA, EN TODA SU HISTORIA", "rojo")
        m.e.cifra(t4 + .05, 99, "¡EMPATE!", "UN CLUB = UN JUGADOR", "amarillo")
        return monta(m.e, [(0, pl(cara, c, -.45, 1.84)), (t1, pl(busto, b, .6, 4.5), 1), (t3 - .05, pl(busto, b, -.5, 4.8, 1.85), 1), (t4, pl(nivel, m, 5, 7.6, 0, 1.9, 1.35), 1)], [pl(nivel, m, 5, 8.0, 0, 2.0, 1.2), pl(busto, b, -.6, 4.4)], [(t4 + .3, 9, .04)])

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3, t4, t5 = w("cuatro"), w("liverpool") - .1, w("bayern") - .1, w("milan") - .1, w("quince")
        t3, t4 = separa(t2, t3, t4)[1:]
        m, ps = base(sc, "cierre", dur, ("liverpool", "bayern", "milan", "ramos_mad"), [(0, 4.8), (dur, 5.1)], [(0, CRI)], pasos((0, -1), (t2, 6), (t4, 7), (t5, 15)), sep=1.85)
        for q, t in (("liverpool", t2), ("bayern", t3), ("milan", t4)):
            caras(ps[q], (t, "grito"))
        r = ps["ramos_mad"]
        caras(r, (t5, "grito"), (t5 + .5, "feliz"))
        bota(r, t5, dur, .24)
        confeti_desde((m.xs[3], 1.4, m.z0 + 15 * D), 2.0, 3.2, 120, fr(t5), fr(dur) + 20, 21)
        m.e.cifra(t1, t2 - .05, "SOLO 4", "TIENEN MÁS", "amarillo")
        for t, t9, v, q in ((t2, t3, 6, "liverpool"), (t3, t4, 6, "bayern"), (t4, w("madrid") - .15, 7, "milan"), (t5, 99, 15, "ramos_mad")):
            m.e.cifra(t, t9 - .04, str(v), C[q][2] if v < 15 else "REAL MADRID", "blanco" if v < 15 else "amarillo")
        m.e.fx("golpe", t0=t5, dur=.35)
        alto = m.z0 + 15 * D
        return monta(m.e, [(0, pl(nivel, m, 6, 9.6, .6, 2.0, .9)), (t2, pl(busto, ps["liverpool"], .6, 4.4), 1), (t3, pl(busto, ps["bayern"], -.6, 4.4), 1), (t4, pl(busto, ps["milan"], .6, 4.4), 1), (w("madrid") - .15, pl(toma, (.4, 9.2, m.z0 + 8 * D), (-1.2, 8.6, alto + 1.0), (-1.2, 0, m.z0 + 7.6 * D), (-2.6, 0, alto + .6), lente=24, frena=True), 1), (t5 + .75, pl(busto, r, -.6, 4.2, 1.5))],
                     [pl(vertigo, r, 1), pl(busto, r, .6, 4.4, 1.55)], [(t5, 10, .05)])

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
