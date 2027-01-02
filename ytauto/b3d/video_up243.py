"""243 «¿Qué tridente era mejor?»: tira y afloja sobre un foso con tiburones; primero tiran los goles y luego las Champions.
Guion: guiones/243_tridentes.yaml. De 2014 a 2017: Messi-Suárez-Neymar 364, Bale-Benzema-Cristiano 268; Champions 1 y 2 (4 en total para los del Madrid)."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit import *
    from .duelo_mundos import *

    N, F, GOL, CHA = "243", (GRB, AZU), ("GOLES BARÇA", "GOLES MADRID"), ("CHAMPIONS BARÇA", "CHAMPIONS MADRID")
    MSN, BBC = ("messi_bar", "suarez", "neymar_bar"), ("cr_mad", "benzema", "bale")

    def base(sc, n, dur, dx, ca=None, cb=None, etq=GOL, izq="grito", der="grito", **k):
        m = cuerda(sc, n, dur, dx, etq, F, "tiburones", **k)
        a = [m.tira(q, 1, i, 11 + i, cara=izq) for i, q in enumerate(MSN)]
        b = [m.tira(q, -1, i, 4 + i, cara=der) for i, q in enumerate(BBC)]
        if ca:
            m.e.marcador(ca, cb)
        return m, a, b

    def cara_de(t, p, lado=1, d=3.5, z=1.55):
        return dict(t=t, sigue=p.pos, de=((lado * -.9, d, 1.65), (lado * -.7, d - .35, 1.6)), mira=((0, 0, z), (0, 0, z + .02)), lente=34)

    def equipo(t, m, s, d=4.9, z=1.05, h=1.9, lente=23):
        """Los tres de un lado, con el foso asomando."""
        c = lambda t: Vector((m.x(t) + s * 2.75, 0, 0))
        return dict(t=t, sigue=c, de=((-s * 1.6, d, h), (-s * 1.1, d - .4, h - .1)), mira=((0, 0, z), (0, 0, z)), lente=lente)

    def frente(t, d=6.3, z=.75, h=2.0):
        return toma(t, (.2, d, h), (0, d - .6, h - .1), (0, 0, z), lente=22)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("messi") - .1, w("bale") - .1
        m, a, b = base(sc, "gancho", dur, [(0, .15), (t1, -.2), (t2, .25), (dur, -.1)])
        e = m.e
        e.titulo("¿QUÉ TRIDENTE", "ERA MEJOR?")
        t3 = [w("messi"), w("suárez"), w("neymar"), w("bale"), w("benzema"), w("cristiano")]
        for i, (tx, p, c) in enumerate((("MESSI", a[0], GRB), ("SUÁREZ", a[1], GRB), ("NEYMAR", a[2], GRB), ("BALE", b[2], AZU), ("BENZEMA", b[1], AZU), ("CRISTIANO", b[0], AZU))):
            nombre(e, t3[i], t2 if i < 3 else 99, tx, p, c, 1.42)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, a[0], .45, 1.62), cara(.48, b[0], -.45, 1.66), detras(.96, m, -1), equipo(t1, m, 1), equipo(t2, m, -1)], latigos=[.48, .96, t1, t2], temblores=[(0, 9, .04)])
        return e

    def s_barca(sc, dur):
        w = Reloj(N, "barca")
        t1 = w("trescientos")
        cl = [(0, 0), (t1 - .9, 0), (t1 + 1.1, 364)]
        m, a, b = base(sc, "barca", dur, [(0, 0), (t1 - .2, .05), (t1 + .9, .62), (dur, .58)], cl, [(0, 0)], izq="enfadado")
        for p in a:
            caras(p, (t1, "grito"))
        for p in b:
            caras(p, (t1 + .7, "sorpresa"))
        e = m.e
        e.cifra(w("tres") - .05, t1 - .15, "3", "TEMPORADAS JUNTOS", "blanco")
        e.cifra(t1, 99, "{}", "GOLES", "rojo", cl)
        e.planos([dict(equipo(0, m, 1), fin=2.833), enfila(w("tres") - .05, m, 1), cara(w("juntos") - .05, a[1], .45, 1.62, 3.1), cara_de(t1 - .05, a[0], 1, 3.7), detras(t1 + .75, m, -1)], latigos=[t1 - .05], temblores=[(t1 + .9, 9, .05)])
        return e

    def s_madrid(sc, dur):
        w = Reloj(N, "madrid")
        t1, t2 = w("doscientos"), w("casi")
        cl = [(0, 0), (t1 - .5, 0), (t1 + 1.0, 268)]
        m, a, b = base(sc, "madrid", dur, [(0, .58), (t1, .6), (t1 + .8, .25), (t2, .3), (t2 + .5, .62)], [(0, 364)], cl, izq="picaro", der="enfadado")
        for p in b:
            caras(p, (t1, "grito"), (t2 + .3, "triste"))
        for p in a:
            caras(p, (t1 + .3, "enfadado"), (t2, "grito"))
        e = m.e
        e.cifra(t1, t2 - .1, "{}", "GOLES", "celeste", cl)
        e.cifra(t2, 99, "96 MENOS", "", "amarillo")
        e.planos([dict(equipo(0, m, -1), fin=2.167), enfila(w("mismas") + .1, m, -1), cara_de(t1 - .05, b[0], -1, 3.7), detras(t2 - .15, m, 1)], latigos=[t1 - .05, t2 - .15], temblores=[(t2 + .4, 9, .05)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t1, t2 = w("una"), w("dos")
        m, a, b = base(sc, "raro", dur, [(0, .6), (t1, .6), (t2, .5), (t2 + .6, -.1), (dur, -.15)], [(0, 0), (t1, 0), (t1 + .05, 1)], [(0, 0), (t2 - .1, 0), (t2 + .15, 2)], CHA, izq="picaro", der="enfadado")
        premios(a[1], "champions", 1, t1, dur, s=.8)
        premios(b[1], "champions", 2, t2 - .05, dur, s=.8, paso=.62)
        for p in a:
            caras(p, (t2 + .2, "sorpresa"))
        for p in b:
            caras(p, (t2 - .1, "grito"))
        e = m.e
        e.cifra(t1, w("madrid") - .05, "1", "CHAMPIONS", "rojo")
        e.cifra(t2, 99, "2", "CHAMPIONS", "celeste")
        e.planos([dict(cara_de(0, b[0], -1, 3.7), fin=2.6), detras(w("en") - .08, m, 1), dict(equipo(w("barça") - .1, m, 1, 5.3, 1.4), fin=4.4), cara_de(w("champions") - .05, a[1], 1, 4.4, 1.85), equipo(w("madrid") - .1, m, -1, 5.3, 1.4)], latigos=[w("barça") - .1, w("madrid") - .1], temblores=[(t2, 9, .05)])
        return e

    def s_total(sc, dur):
        w = Reloj(N, "total")
        t1 = w("cuatro")
        m, a, b = base(sc, "total", dur, [(0, -.15), (t1, -.2), (t1 + .5, -.62)], [(0, 1)], [(0, 2), (t1, 2), (t1 + .3, 4)], CHA, izq="enfadado")
        premios(b[1], "champions", 2, -1, dur, s=.8, paso=.62)
        premios(b[1], "champions", 2, t1, dur, s=.8, paso=.62, sube=.6)
        premios(a[1], "champions", 1, -1, dur, s=.8)
        caras(a[0], (t1 + .3, "sorpresa"))
        e = m.e
        e.cifra(t1, 99, "¡4!", "CHAMPIONS JUNTOS", "celeste")
        e.planos([dict(equipo(0, m, -1, 5.5, 1.55), fin=1.767), cara_de(w("madrid") + .1, b[1], -1, 5.4, 2.08), detras(t1 + .35, m, 1, 5.6, 2.6, mz=1.2)], latigos=[0], temblores=[(t1 + .4, 9, .06)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("más", 2) - .1, w("madrid"), w("con") - .1
        m, a, b = base(sc, "cierre", dur, [(0, .1), (.5, .5), (t1, .5), (t2, -.45), (t3, -.4), (t3 + .5, 0), (dur, .05)])
        premios(b[1], "champions", 4, t2 - .3, dur, por=2, s=.8, paso=.62)
        premios(a[1], "champions", 1, t2 - .3, dur, s=.8)
        for p in b:
            caras(p, (.5, "enfadado"), (t2 - .2, "grito"))
        for p in a:
            caras(p, (t2 - .2, "enfadado"), (t3, "grito"))
        e = m.e
        e.cifra(.15, t1 - .05, "364", "GOLES BARÇA", "rojo")
        e.cifra(t1 + .1, t3 - .05, "4", "CHAMPIONS MADRID", "celeste")
        e.cifra(t3, 99, "¿CON CUÁL?", "", "amarillo")
        e.fx("golpe", t0=t3 + .1, dur=.3)
        e.planos([equipo(0, m, 1), equipo(t1, m, -1, 5.5, 1.55), detras(t3, m, -1, 5.4, 2.6, mz=1.1), detras(t3 + .8, m, 1, 5.4, 2.6, mz=1.1)], latigos=[t1, t3], temblores=[(t3, 60, .02)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
