"""257 «¿Más asistencias de Messi o goles de Ronaldo Nazario?»: dos puentes; en el de Messi, cada tabla son cuatro pases de gol.
Guion: guiones/257_asistencias_de_messi.yaml. Messi, 428 asistencias; Ronaldinho 299, Maradona 345 y Ronaldo 414 goles."""
from . import duelo as du
from .duelo import bpy, valor

ASI, GOL, DIN, MAR, RON = 428, 937, 299, 345, 414

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_kit2 import *
    from .duelo_mundos import *

    N, D = "257", .036

    def base(sc, n, dur, cm, cr, rival, col, ca=None, cb=None, D=D, sep=2.9, **k):
        m = puente(sc, n, dur, [(cm, CEL), (cr, col)], D, ("PASES DE MESSI", rival), (CEL, col), "selva", sep=sep, cada=4, marcas=100, ancho=1.9, **k)
        if ca:
            m.e.marcador(ca, cb or [(0, -1)])
        return m

    def alta(t, m, v, z=8.5, dy=4.8, x=.3):
        """Desde arriba y por delante: se ve cuál llega más lejos."""
        return toma(t, (x + .9, v * m.D + dy, z), (x, v * m.D + dy - .6, z - .5), (0, v * m.D - 2.8, -.4), lente=26)

    def frente(t, p, lado=1, d=3.9, z=1.9, mz=1.05, lente=24):
        """De cara mientras corre, con el puente detrás."""
        return toma(t, (lado * 1.5, d, z), (lado * 1.1, d - .3, z - .1), (0, 0, mz), sigue=p.pos, lente=lente)

    def pase(m, p, t, dur):
        """Un balón que sale de su pie hacia la cámara: un pase de gol."""
        o = pelota(f"pase{t:.2f}", .17)
        key(o, 1, location=(0, 0, -70))
        key(o, max(1, fr(t) - 1), location=(0, 0, -70))
        a = p.pos(t) + Vector((-.15, .35, .18))
        for k in range(0, 22):
            u = k / 21
            key(o, fr(t) + k, location=a + Vector((-.9 * u, 6.5 * u, 1.9 * math.sin(u * PI))), rotation_euler=(-u * 12, 0, 0))
        key(o, fr(t) + 22, location=(0, 0, -70))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("messi") - .1, w("goles") - .1, w("ronaldo") - .08
        m = base(sc, "gancho", dur, [(0, 40), (dur, 150)], [(0, 48), (dur, 142)], "GOLES DE RONALDO", AMA)
        l, r = m.anda("messi", 0, 3, cara="picaro"), m.anda("nazario", 1, 2, cara="enfadado")
        caras(l, (t1, "grito"))
        caras(r, (t3, "grito"))
        pase(m, l, w("pases"), dur)
        e = m.e
        e.titulo("¿PASES DE MESSI", "O GOLES DE RONALDO?")
        nombre(e, t1 + .05, t2 - .05, "MESSI", l, CEL)
        nombre(e, t3 + .05, 99, "RONALDO", r, NAR)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, l, .45, 1.74), frente(.5, l, -1, 4.4, 1.5), pp(t1, l), alta(t2, m, 96), pp(t3, r, -.3)], latigos=[.5, t1, t2, t3], temblores=[(0, 9, .05)])
        return e

    def rival(sc, n, dur, quien, sem, tx, col, color, v, v0, t0, t1, t2, tit):
        """El rival espera al final de su puente con su cifra; Messi viene por detrás y lo pasa cuando la voz dice «Messi ha dado más»."""
        cm = [(0, v0), (t1, v - 52), (t2, v), (dur, v + 30)]
        m = base(sc, n, dur, cm, [(0, v)], tit, col, cm, [(0, -1), (t0 - .01, -1), (t0, v)])
        r, l = m.anda(quien, 1, sem, atras=.7, cara="picaro"), m.anda("messi", 0, 3, cara="enfadado")
        caras(r, (t0, "feliz"), (t2 - .1, "sorpresa"), (t2 + .5, "triste"))
        caras(l, (t1, "grito"), (t2 + .3, "feliz"))
        pase(m, l, t2 + .1, dur)
        e = m.e
        nombre(e, .06, t0 - .06, tx, r, col)
        e.cifra(t0, t1 - .1, str(v), "GOLES DE " + tx, color)
        e.cifra(t2, 99, "¡MÁS!", "PASES DE GOL", "celeste")
        e.planos([busto(0, r, -.6, 4.2), alta(t0 + .1, m, v - 18), frente(t1 - .1, l, 1), toma(t2 - .1, (.6, v * D + 5.6, 2.5), (.3, v * D + 5.4, 2.4), (0, v * D - .2, 1.0), lente=24)], latigos=[0, t1 - .1], temblores=[(t1 - .1, 40, .02)])
        return e

    def s_ronaldinho(sc, dur):
        w = Reloj(N, "ronaldinho")
        return rival(sc, "ronaldinho", dur, "ronaldinho_bra", 5, "RONALDINHO", VER, "verde", DIN, 200, w("doscientos"), w("messi"), w("dado"), "GOLES DE RONALDINHO")

    def s_maradona(sc, dur):
        w = Reloj(N, "maradona")
        return rival(sc, "maradona", dur, "maradona", 1, "MARADONA", NAR, "naranja", MAR, 262, w("trescientos"), w("messi"), w("dado"), "GOLES DE MARADONA")

    def s_ronaldo(sc, dur):
        w = Reloj(N, "ronaldo")
        t1, t2 = w("cuatrocientos"), w("toda")
        cr, cm = [(0, 330), (t1, 372), (t1 + .8, RON), (99, RON)], [(0, 330), (dur, 372)]
        m = base(sc, "ronaldo", dur, cm, cr, "GOLES DE RONALDO", AMA, cm, [(0, -1), (t1 - .01, -1), (t1, 372), (t1 + .8, RON)])
        l, r = m.anda("messi", 0, 3, cara="enfadado"), m.anda("nazario", 1, 2, cara="enfadado")
        caras(r, (t1, "grito"), (t1 + .9, "feliz"))
        caras(l, (t1 + .9, "sorpresa"))
        bota(r, t1 + 1.0, dur, .24)
        e = m.e
        nombre(e, .1, t1 - .08, "RONALDO", r, NAR)
        e.cifra(t1, 99, "{}", "GOLES DE RONALDO", "amarillo", cr)
        e.fx("golpe", t0=t1 + .8, dur=.3)
        e.planos([pp(0, r, -.3), frente(w("ronaldo") + .35, r, -1), alta(t1 + .2, m, 402), busto(t2 - .05, r, -.6, 4.4, 1.6)], latigos=[0, t2 - .05], temblores=[(0, 60, .02)])
        return e

    def s_cierre(sc, dur):
        """La otra orilla está a 428 tablas de gol: a Ronaldo le faltan catorce."""
        w = Reloj(N, "cierre")
        t1, t2 = w("cuatrocientas"), w("asistencias")
        cm = [(0, 372), (t1, 400), (t2 - .5, RON), (t2, ASI), (99, ASI)]
        m = base(sc, "cierre", dur, cm, [(0, RON)], "GOLES DE RONALDO", AMA, cm, [(0, RON)], D=.06, final=ASI)
        yf = ASI * .06
        l = pon(m.e, "messi", lambda t: Vector((m.xs[0], valor(cm, t) * .06 - .45 + max(0, min(1, (t - t2) / .4)) * 1.0, .02)), dur, 3, cara="grito")
        corre(l, 0, t2 + .35, lambda t: 3.0 if t < t2 + .2 else 0)
        bota(l, t2 + .45, dur, .22)
        r = m.anda("nazario", 1, 2, atras=.55, cara="picaro")
        caras(l, (t2, "feliz"))
        caras(r, (t2 - .5, "sorpresa"), (t2 + .3, "triste"))
        manos_cabeza(r, fr(t2 + .1))
        confeti_desde((m.xs[0], yf + 1.8, 0), 2.4, 3.8, 150, fr(t2), fr(dur) + 20, 21)
        e = m.e
        nombre(e, .1, t1 - .05, "MESSI", l, CEL)
        e.cifra(t1, 99, "{}", "ASISTENCIAS", "amarillo", cm)
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([pp(0, l), frente(t1 - .1, l, 1), toma(w("veintiocho") - .15, (.5, yf + 6.0, 2.6), (.3, yf + 5.6, 2.4), (.1, yf - .6, .9), lente=24)], latigos=[0, t1 - .1], temblores=[(0, 60, .02), (t2, 10, .06)])
        return e

    def s_raro(sc, dur):
        """Y de regalo, los suyos: le llueven balones alrededor."""
        w = Reloj(N, "raro")
        t1 = w("novecientos")
        m = base(sc, "raro", dur, [(0, ASI)], [(0, RON)], "GOLES DE RONALDO", AMA, [(0, ASI)], [(0, RON)], D=.06, final=ASI)
        yf = ASI * .06
        l = pon(m.e, "messi", (m.xs[0], yf + .75, .02), dur, 3, cara="picaro")
        r = m.anda("nazario", 1, 2, atras=.55, cara="triste")
        caras(l, (t1, "feliz"))
        caras(r, (t1 + .1, "sorpresa"))
        brazos_arriba(l, fr(t1), 2.3)
        rng = random.Random(4)
        for i in range(34):
            o, t = pelota(f"gol{i}", .17), t1 - .15 + .03 * i
            g, d = rng.uniform(0, 2 * PI), rng.uniform(.75, 1.7)
            x, y = m.xs[0] + d * math.cos(g), yf + .95 + .9 * abs(d * math.sin(g)) * (1 if math.sin(g) > -.3 else -.2)
            key(o, 1, location=(0, 0, -70))
            key(o, fr(t) - 1, location=(0, 0, -70))
            for k in range(0, 13, 3):
                u = k / 12
                key(o, fr(t) + k, location=(x, y, .19 + 4.5 * (1 - u * u)), rotation_euler=(u * 4, u * 3, 0))
            key(o, fr(t) + 15, location=(x, y, .34))
            key(o, fr(t) + 18, location=(x, y, .19))
        e = m.e
        e.cifra(t1, 99, "937", "Y ADEMÁS, GOLES", "amarillo")
        e.planos([cara(0, l, .45, 1.74), busto(w("además") - .05, l, .6, 4.6, 1.6), toma(t1 - .05, (1.9, yf + 5.6, 2.6), (1.7, yf + 5.2, 2.4), (.9, yf + .3, 1.3), lente=24)], latigos=[0, t1 - .05], temblores=[(t1 + .3, 20, .02)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
