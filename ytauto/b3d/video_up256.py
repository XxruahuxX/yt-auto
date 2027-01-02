"""256 «¿Quién tiene más Mundiales: Europa o Sudamérica?»: tira y afloja; cada Mundial, un tirón hacia quien lo gana.
Guion: guiones/256_mundiales_europa_sudamerica.yaml. 1950: 2-2; 1990: 7-7; 2002: 8-9; 2018: 12-9; 2022: 12-10; 2026: 13-10."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, F, ETQ = "256", (AZU, NAR), ("EUROPA", "SUDAMÉRICA")
    ITA = lambda: jug("italia", (24, 84, 190), "10", "raya", "negro", "clara", pan=BLA, med=(24, 84, 190))
    ALE = lambda: jug("alemania", (246, 246, 248), "13", "raya", "rubio", "clara", pan=NEG2, med=(246, 246, 248), rib=NEG2)
    EU, SA = ("lamine", "zidane", ALE, ITA, "kane"), ("messi", "nazario", "maradona", "pele", "suarez_uru")
    NOM = dict(lamine="ESPAÑA", zidane="FRANCIA", ale="ALEMANIA", ita="ITALIA")

    def base(sc, n, dur, dx, ce=None, cs=None, nn=(5, 5)):
        m = cuerda(sc, n, dur, dx, ETQ, F, "barro")
        eu = [m.tira(q, 1, i, 11 + i, cara="enfadado", **(dict(alto=1.82) if callable(q) else {})) for i, q in enumerate(EU[:nn[0]])]
        sa = [m.tira(q, -1, i, 21 + i, cara="enfadado") for i, q in enumerate(SA[:nn[1]])]
        if ce:
            m.e.marcador(ce, cs)
        return m, eu, sa

    def pasos(*ps):
        """[(t, v)] → marcador a saltos."""
        r, v0 = [], None
        for t, v in ps:
            if v0 is not None:
                r.append((t - .01, v0))
            r.append((t, v))
            v0 = v
        return r

    def copa(p, t0, dur, t1=99.0):
        premios(p, "mundial", 1, t0, dur, s=1.7, t1=t1)

    def cara_de(t, p, lado, d=3.5, z=1.55):
        """Tres cuartos del que tira, con sitio encima para su copa."""
        return dict(t=t, sigue=p.pos, de=((-lado * .9, d, 1.7), (-lado * .7, d - .35, 1.65)), mira=((0, 0, z), (0, 0, z + .02)), lente=31)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("europa") - .1, w("sudamérica") - .12
        m, eu, sa = base(sc, "gancho", dur, [(0, -.1), (t1, .05), (t1 + .5, .3), (t2, .2), (dur, -.25)])
        for p in eu + sa:
            caras(p, (0, "grito"))
        caras(sa[0], (t2 + .2, "grito"))
        e = m.e
        e.titulo("¿MÁS MUNDIALES?", "EUROPA O SUDAMÉRICA")
        nombre(e, t1 + .06, t2 - .05, "EUROPA", eu[0], AZU)
        nombre(e, t2 + .06, 99, "SUDAMÉRICA", sa[0], NAR)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, sa[0], -.45, 1.6), detras(.5, m, 1), detras(w("más") + .15, m, -1), cara_de(t1, eu[0], 1, 3.6, 1.7), cara_de(t2, sa[0], -1, 3.6, 1.7)], latigos=[.5, t1, t2], temblores=[(0, 9, .05), (.5, 30, .02)])
        return e

    def s_inicio(sc, dur):
        w = Reloj(N, "inicio")
        t1, t2, t3, t4 = w("uruguay"), w("dos"), w("uruguay", 2), w("empata")
        m, eu, sa = base(sc, "inicio", dur, [(0, 0), (t1, -.05), (t1 + .35, -.45), (t2 - .1, -.35), (t2 + .6, .5), (t4, .45), (t4 + .5, 0)],
                         pasos((0, 0), (t2, 1), (t2 + .35, 2)), pasos((0, 0), (t1, 1), (t4, 2)))
        u, it = sa[4], eu[3]
        copa(u, t1, dur)
        premios(it, "mundial", 2, t2, dur, s=1.6, cada=.35)
        caras(u, (t1 - .05, "grito"), (t1 + .6, "feliz"), (t4, "grito"))
        caras(it, (w("italia") - .1, "picaro"), (t2, "grito"))
        e = m.e
        e.cifra(t1, w("italia") - .1, "1930", "URUGUAY", "celeste")
        e.cifra(t2, t3 - .1, "1934 Y 1938", "ITALIA", "celeste")
        e.cifra(t4, 99, "2 A 2", "1950, MARACANÁ", "amarillo")
        e.planos([cara_de(0, u, -1, 4.4, 1.9), cara_de(w("italia") - .1, it, 1, 4.4, 1.9), detras(t2 + .5, m, 1), cara_de(t3 - .08, u, -1, 4.4, 1.9), detras(t4 + .25, m, -1, 5.0, 2.3)], latigos=[0, w("italia") - .1, t3 - .08], temblores=[(t1, 8, .04), (t4, 12, .04)])
        return e

    def s_empate(sc, dur):
        w = Reloj(N, "empate")
        t1, t2, t3, t4 = w("tres"), w("otro"), w("noventa"), w("siete")
        m, eu, sa = base(sc, "empate", dur, [(0, 0), (t1 - .2, 0), (t1 + .5, -.4), (t2 - .1, -.3), (t2 + .4, -.6), (t3, -.5), (t4, -.2), (t4 + .4, 0)],
                         pasos((0, 2), (t1, 4), (t2, 6), (t4, 7)), pasos((0, 2), (t1, 5), (t2, 7)))
        pe, di, al = sa[3], sa[2], eu[2]
        premios(pe, "mundial", 3, w("pelé"), dur, s=1.5, cada=.16)
        copa(di, t2 - .1, dur)
        premios(al, "mundial", 3, t3 - .2, dur, s=1.5, cada=.14)
        caras(pe, (.3, "feliz"))
        caras(di, (w("maradona") - .1, "grito"))
        caras(al, (t3 - .2, "grito"))
        e = m.e
        nombre(e, .1, t1 - .06, "PELÉ", pe, NAR, 1.34)
        e.cifra(t1, w("maradona") - .1, "3", "PELÉ", "amarillo")
        e.cifra(t2, w("y") - .05, "1986", "MARADONA", "amarillo")
        e.cifra(w("mil"), t4 - .1, "1990", "GANA ALEMANIA", "celeste")
        e.cifra(t4, 99, "7 A 7", "", "amarillo")
        e.fx("golpe", t0=t4, dur=.35)
        e.planos([cara_de(0, pe, -1, 4.4, 1.9), cara_de(w("maradona") - .08, di, -1, 4.4, 1.85), cara_de(w("en") - .1, al, 1, 4.4, 1.95), detras(t4 - .1, m, 1, 5.0, 2.3)], latigos=[0, w("maradona") - .08, w("en") - .1, t4 - .1], temblores=[(t2, 8, .04), (t4, 10, .05)])
        return e

    def s_dosmildos(sc, dur):
        w = Reloj(N, "dosmildos")
        t1, t2 = w("pone"), w("nueve")
        m, eu, sa = base(sc, "dosmildos", dur, [(0, 0), (t1, 0), (t1 + .6, -.5), (t2, -.55), (dur, -.75)], [(0, 8)], pasos((0, 8), (t1, 9)))
        r = sa[1]
        premios(r, "mundial", 1, t1, dur, s=1.9)
        caras(r, (t1 - .1, "grito"), (t2, "feliz"))
        for p in eu:
            caras(p, (t1 + .2, "sorpresa"))
        salpica((.75, .4, -.1), t1 + .7, (120, 78, 48), 22, .8, 5)
        e = m.e
        e.cifra(.15, w("ronaldo") - .05, "2002", "", "blanco")
        nombre(e, w("ronaldo"), t1 - .05, "RONALDO", r, NAR)
        e.cifra(t2, 99, "9 A 8", "GANA SUDAMÉRICA", "naranja")
        e.planos([cara_de(0, r, -1, 4.2, 1.8), detras(t1 + .15, m, -1, 5.0, 2.3), cara_de(w("delante") - .05, eu[0], 1, 3.6, 1.6), toma(t2 - .05, (-1.1, 6.9, 2.0), (-1.0, 6.4, 1.9), (-.9, 0, 1.35), lente=24)], latigos=[0, t1 + .15], temblores=[(t1 + .1, 9, .05)])
        return e

    def s_raro(sc, dur):
        w = Reloj(N, "raro")
        t = [w("italia"), w("españa"), w("alemania"), w("francia")]
        t5 = w("cuatro")
        dx = [(0, -.7), (t[0], -.7)]
        for k, (a, v) in enumerate(zip(t, (-.35, 0, .4, .8))):
            dx += [(a + .35, v), ((t[k + 1] if k < 3 else dur), v + .02)]
        m, eu, sa = base(sc, "raro", dur, dx, pasos((0, 8), (t[0], 9), (t[1], 10), (t[2], 11), (t[3], 12)), [(0, 9)])
        for p, a in ((eu[3], t[0]), (eu[0], t[1]), (eu[2], t[2]), (eu[1], t[3])):
            copa(p, a, dur)
            caras(p, (a - .05, "grito"))
        for i, p in enumerate(sa):
            caras(p, (0, "feliz"), (t[1] + .1 * i, "sorpresa"), (t[3], "grito"))
        e = m.e
        for a, b, y, x in zip(t, t[1:] + [t5 - .05], ("2006", "2010", "2014", "2018"), ("ITALIA", "ESPAÑA", "ALEMANIA", "FRANCIA")):
            e.cifra(a, b - .04, y, x, "celeste")
        e.cifra(t5, 99, "4 SEGUIDOS", "12 A 9", "amarillo")
        e.planos([cara_de(0, sa[0], -1, 3.7, 1.6)] + [cara_de(a - .1, p, 1, 4.3, 1.9) for a, p in zip(t, (eu[3], eu[0], eu[2], eu[1]))] + [enfila(t5 - .1, m, 1), detras(t5 + .75, m, 1, 5.0, 2.3)], latigos=[t[0] - .1, t5 - .1], temblores=[(a, 6, .04) for a in t])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2, t3, t4 = w("catar"), w("dos"), w("españa"), w("trece")
        m, eu, sa = base(sc, "cierre", dur, [(0, .8), (w("tira"), .8), (t1 + .3, .35), (t2, .3), (t3, .4), (t3 + .5, 1.2), (t4 + .5, 2.2), (dur, 2.4)], pasos((0, 12), (t3, 13)), pasos((0, 9), (t1, 10)))
        l, y = sa[0], eu[0]
        copa(l, t1, dur, t3)
        premios(y, "mundial", 1, t3, dur, s=1.9)
        caras(l, (w("tira") - .1, "grito"), (t1 + .5, "feliz"), (t3, "sorpresa"), (t4, "triste"))
        caras(y, (t3 - .1, "grito"), (t4 + .3, "feliz"))
        for i, p in enumerate(sa[1:]):
            caras(p, (t3 + .1 * i, "sorpresa"))
        for i, t in ((0, t4 + .1), (1, t4 + .5)):
            salpica((-.4, .4, -.1), t, (120, 78, 48), 26, 1.0, 6 + i)
        confeti_desde((3.0, 2.0, 0), 2.0, 3.4, 130, fr(t4 + .2), fr(dur) + 20, 21)
        e = m.e
        nombre(e, .1, t1 - .05, "MESSI", l, NAR)
        e.cifra(t1, w("pero") - .05, "2022", "ARGENTINA", "celeste")
        e.cifra(t2, t4 - .08, "2026", "ESPAÑA", "rojo")
        e.cifra(t4, 99, "13 A 10", "GANA EUROPA", "amarillo")
        e.fx("golpe", t0=t4 + .1, dur=.35)
        e.planos([cara_de(0, l, -1, 3.9, 1.75), cara_de(w("pero") - .05, y, 1, 3.9, 1.75), detras(t3 + .2, m, -1, 5.0, 2.3), detras(t4 + .1, m, 1, 5.0, 2.2, mz=.5, q=.7)], latigos=[0, w("pero") - .05, t3 + .2], temblores=[(t1, 8, .04), (t4 + .1, 16, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
