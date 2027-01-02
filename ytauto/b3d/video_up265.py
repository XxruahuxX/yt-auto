"""265 «¿Qué equipos de España tienen más títulos que Messi?»: el agua sube con los 46 títulos de Messi, que flota encima, y va tragándose clubes.
Guion: guiones/265_clubes_vs_titulos_messi.yaml. Sevilla 15, Valencia 23, Atlético 34, Athletic 36, Barça 104 (35 con Messi) y Madrid 106."""
from . import duelo as du
from .duelo import bpy

MES = 46
T = dict(sevilla=15, valencia=23, atleti=34, athletic=36, xavi=104, raul_mad=106)

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D, F, ETQ = "265", .05, (CEL, NAR), ("MESSI", "EL CLUB")
    C = dict(sevilla=(ROJ, "SEVILLA"), valencia=(NAR, "VALENCIA"), atleti=(AZU, "ATLÉTICO"), athletic=(NEG, "ATHLETIC"), xavi=(GRB, "BARÇA"), raul_mad=(MOR, "MADRID"))

    def base(sc, n, dur, qu, agua, ca=None, cb=None, sep=1.72, xm=-3.4, ym=.8, caen=None, vals=None, mes="picaro", etq=ETQ, cara="picaro"):
        ls = [((vals or {}).get(q, T[q]), *C[q]) for q in qu]
        m = inundacion(sc, n, dur, ls, agua, D, etq, F, "laguna", DIA, sep=sep, col=(20, 140, 200))
        ps = {q: m.sobre(q, i, 11 + i, cae=(caen or {}).get(q), cara=cara) for i, q in enumerate(qu)}
        l = balsa(m, "messi", xm, 4, ym, (255, 206, 60), cara=mes)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m, ps, l

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = max(.95, w("cuarenta") - .1), w("qué") - .1
        m, ps, l = base(sc, "gancho", dur, list(T), [(0, 3), (dur, 10)], sep=1.5, xm=.75, ym=3.0)
        caras(l, (t1, "grito"), (t2, "picaro"))
        for q in ("sevilla", "atleti"):
            caras(ps[q], (t2, "sorpresa"))
        premios(l, "liga", 5, t1, dur, cada=.06, t1=t2)
        e = m.e
        e.titulo("¿QUIÉN TIENE MÁS", "TÍTULOS QUE MESSI?")
        e.cifra(t1 + .1, t2 - .05, "46", "TÍTULOS DE MESSI", "celeste")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, -.45, 1.7), toma(.5, (.6, 12.4, 3.6), (.3, 11.8, 3.6), (0, 0, 3.1), lente=24), busto(t1, l, .6, 4.6, 1.8), toma(t2, (4.6, 6.4, 3.0), (-.4, 6.6, 3.6), (3.4, 0, 2.2), (-1.0, 0, 3.0), lente=24), toma(w("españa") - .05, (-3.2, 6.8, 5.6), (-3.0, 6.4, 5.8), (-2.9, 0, 5.9), lente=24)],
                 latigos=[.5, t1, t2], temblores=[(0, 9, .05)])
        return e

    def caen_dos(sc, n, dur, a, b, ta, tb, tc, ag, qu, txt):
        """Dos clubes con sus títulos; en tc el agua los tapa, uno detrás de otro."""
        m, ps, l = base(sc, n, dur, qu, [(0, ag), (tc - .3, ag + .5), (tc, T[a] + 1), (tc + .4, T[b] + 2), (99, T[b] + 2)], [(0, MES)], pasos((0, -1), (ta, T[a]), (tb, T[b])),
                        caen={a: tc - .1, b: tc + .22}, etq=("MESSI", txt))
        caras(ps[a], (ta, "grito"))
        caras(ps[b], (tb, "grito"))
        caras(l, (tc, "feliz"))
        bota(l, tc, dur, .24)
        e = m.e
        return m, ps, l, e

    def s_sevilla(sc, dur):
        w = Reloj(N, "sevilla")
        t1, u2, t2, t3 = w("quince"), w("valencia") - .12, w("veintitrés"), w("agua") - .2
        m, ps, l, e = caen_dos(sc, "sevilla", dur, "sevilla", "valencia", t1, t2, t3, 9, ("sevilla", "valencia", "atleti"), "EL CLUB")
        caras(ps["atleti"], (t3, "sorpresa"))
        e.cifra(t1, u2 - .05, "15", "SEVILLA", "rojo")
        e.cifra(t2, t3 - .05, "23", "VALENCIA", "naranja")
        e.cifra(t3, 99, "¡AL AGUA!", "", "celeste")
        e.planos([busto(0, ps["sevilla"], .6, 4.6, 1.5), cara(t1 - .04, ps["sevilla"], -.45, 1.45), busto(u2, ps["valencia"], -.6, 4.6, 1.5), cara(t2 - .04, ps["valencia"], .45, 1.45), toma(t3 - .1, (1.5, 6.2, 3.4), (1.2, 5.8, 3.4), (.5, 0, 2.35), lente=24)], latigos=[0, u2, t3 - .1], temblores=[(t3, 16, .04)])
        return e

    def s_atletico(sc, dur):
        w = Reloj(N, "atletico")
        t1, u2, t2, t3 = w("treinta"), w("athletic") - .12, w("treinta", 2), w("tampoco") - .05
        m, ps, l, e = caen_dos(sc, "atletico", dur, "atleti", "athletic", t1, t2, t3, 26, ("atleti", "athletic"), "EL CLUB")
        e.cifra(t1, u2 - .05, "34", "ATLÉTICO", "rojo")
        e.cifra(t2, t3 - .05, "36", "ATHLETIC", "blanco")
        e.cifra(t3, 99, "¡TAMPOCO!", "", "celeste")
        e.planos([busto(0, ps["atleti"], .6, 4.6, 1.5), cara(t1 - .04, ps["atleti"], -.45, 1.45), busto(u2, ps["athletic"], -.6, 4.6, 1.5), cara(t2 - .04, ps["athletic"], .45, 1.45), toma(t3 - .1, (.8, 6.4, 4.1), (.5, 6.0, 4.0), (-.4, 0, 3.0), lente=24)], latigos=[0, u2, t3 - .1], temblores=[(t3, 16, .04)])
        return e

    def s_quedan(sc, dur):
        w = Reloj(N, "quedan")
        t0, t1, u2, t2 = w("barça") - .12, w("ciento"), w("madrid") - .12, w("ciento", 2)
        m, ps, l = base(sc, "quedan", dur, ("xavi", "raul_mad"), [(0, 39), (t0, MES), (99, MES)], [(0, MES)], pasos((0, -1), (t1, 104), (t2, 106)), sep=2.3, xm=0, ym=2.3, cara="feliz")
        for i, (q, x, y) in enumerate((("sevilla", 3.5, 2.6), ("valencia", 2.3, 4.0), ("atleti", -3.5, 2.6), ("athletic", -2.3, 4.0))):
            flota(m, q, x, y, 31 + i, cara="triste")
        caras(l, (t1, "enfadado"), (t2, "sorpresa"))
        caras(ps["xavi"], (t1, "grito"))
        caras(ps["raul_mad"], (t2, "grito"))
        e = m.e
        e.cifra(t1, u2 - .05, "104", "BARÇA", "rojo")
        e.cifra(t2, 99, "106", "REAL MADRID", "morado")
        e.planos([toma(0, (.5, 13.4, 5.0), (.3, 12.6, 5.0), (0, 0, 4.2), lente=24), busto(t0, ps["xavi"], .6, 4.6, 1.5), toma(u2, (-3.6, 6.4, 4.0), (-3.3, 6.0, 4.4), (-.9, 0, 6.0), lente=22), busto(t2 - .05, ps["raul_mad"], -.6, 4.6, 1.5), toma(t2 + .65, (.4, 12.6, 5.0), (.2, 12.0, 5.0), (0, 0, 4.2), lente=24)], latigos=[0, t0, u2])
        return e

    def s_raro(sc, dur):
        """La columna del Barça baja los 35 que ganó con Messi."""
        w = Reloj(N, "raro")
        t1, t2 = w("ciento"), w("treinta")
        cl = [(0, 104), (t2, 104), (t2 + .8, 67.5), (t2 + .95, 69), (99, 69)]
        m, ps, l = base(sc, "raro", dur, ("xavi", "raul_mad"), [(0, MES)], [(0, 104), (t2, 104), (t2 + .8, 69), (99, 69)], pasos((0, -1), (t2, 35)), sep=2.3, xm=3.3, vals=dict(xavi=cl), etq=("BARÇA SIN MESSI", "CON MESSI"))
        premios(l, "liga", 6, t2 + .1, dur, por=3, cada=.1)
        caras(l, (t2, "grito"), (t2 + .9, "picaro"))
        caras(ps["xavi"], (t2, "sorpresa"), (t2 + 1.0, "triste"))
        caras(ps["raul_mad"], (t2 + .3, "feliz"))
        e = m.e
        e.cifra(t1, t2 - .1, "104", "TÍTULOS DEL BARÇA", "rojo")
        e.cifra(t2, 99, "35", "CON MESSI", "celeste")
        e.planos([busto(0, ps["xavi"], .6, 4.8, 1.55), toma(t1 + .35, (4.8, 6.0, 3.4), (4.5, 5.7, 3.8), (1.9, 0, 4.9), lente=22), toma(t2 - .1, (1.9, 11.2, 4.8), (1.7, 10.6, 4.6), (1.4, 0, 4.4), lente=24), busto(t2 + .95, l, -.6, 5.0, 1.95)], latigos=[0, t2 - .1], temblores=[(t2, 24, .04)])
        return e

    def s_cierre(sc, dur):
        """Tres columnas del Barça iguales: una es de Messi."""
        w = Reloj(N, "cierre")
        t1, t2 = w("tres"), w("ciento")
        m = inundacion(sc, "cierre", dur, [(34, GRB, "1957"), (34, AZU, "MESSI"), (34, GRB, "1992")], [(0, 18)], D, ETQ, F, "laguna", DIA, sep=1.9, col=(20, 140, 200))
        a, l, b = m.sobre("kubala", 0, 11, cara="feliz"), m.sobre("messi_bar", 1, 4, cara="picaro"), m.sobre("koeman", 2, 13, cara="feliz")
        for p, t in ((a, .15), (l, .45), (b, .3)):
            premios(p, "liga", 1, t, dur, s=1.5)
        caras(l, (t1 - .1, "grito"), (t2, "feliz"))
        for p in (a, b):
            caras(p, (t1, "sorpresa"))
        bota(l, t1, dur, .25)
        confeti_desde((0, 1.8, 0), 2.0, 3.6, 120, fr(t1), fr(dur) + 20, 21)
        e = m.e
        e.titulo("DE LOS TÍTULOS", "DEL BARÇA")
        e.cifra(w("uno"), t2 - .1, "1 DE CADA 3", "LOS GANÓ CON MESSI", "amarillo")
        e.cifra(t2, 99, "127 AÑOS", "DE HISTORIA DEL BARÇA", "blanco")
        e.planos([toma(0, (.6, 9.6, 3.6), (.3, 9.0, 3.5), (0, 0, 3.0), lente=25), busto(t1 - .05, l, .6, 4.8, 1.7), toma(t2 - .1, (-2.6, 8.2, 2.4), (-2.2, 7.8, 2.6), (0, 0, 3.1), lente=24), busto(w("años") - .05, l, -.6, 4.8, 1.7)], latigos=[0, t1 - .05, t2 - .1])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
