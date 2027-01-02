"""259 «La polilla que se posó en Cristiano»: final de la Eurocopa 2016, contada en seis escenas.
Guion: guiones/259_polilla_de_cristiano.yaml. París, 10-7-2016: lesión en el 25, gol de Éder en el 109, Portugal 1-0 Francia."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_historia import *
    from .video_maldicion import copa_euro

    N, F, ETQ = "259", (ROJ, AZU), ("PORTUGAL", "FRANCIA")
    FRA = lambda: jug("francia", (30, 60, 170), "8", "rizos", "negro", "oscura", pan=BLA, med=(206, 24, 36), rib=(206, 24, 36))
    LLO = lambda: jug("lloris", (250, 214, 50), "1", "raya", "castano", "clara", pan=(250, 214, 50), med=(250, 214, 50), rib=NEG2)
    EDE = lambda: jug("eder", (196, 20, 40), "9", "rapado", "negro", "negra", pan=(20, 110, 60), med=(196, 20, 40), rib=(20, 110, 60))
    COM = lambda: jug("compa", (196, 20, 40), "3", "raya", "negro", "media", pan=(20, 110, 60), med=(196, 20, 40), rib=(20, 110, 60), bar=True)
    MIS = lambda: jug("mister", (34, 38, 54), "", "raya", "cano", "clara", pan=(34, 38, 54), med=(34, 38, 54), rib=(34, 38, 54))

    def posada(t0, t1, dur, desde=(-1.3, -1.7, 2.7), s=.56, fin=(.0, -.405, 1.862)):
        """Polilla que llega a la cara entre t0 y t1 y se queda en la nariz."""
        def x(p):
            v, al = polilla(f"{p.n}pol", s)
            pega(v, p)
            a, b = Vector(desde), Vector(fin)
            for f in range(1, fr(dur) + 6):
                t = (f - 1) / FPS
                u = max(0, min(1, (t - t0) / max(.01, t1 - t0)))
                u = u * u * (3 - 2 * u)
                q = a.lerp(b, u) + (1 - u) * Vector((.22 * math.sin(t * 9), .12 * math.sin(t * 7), .2 * math.sin(t * 11)))
                key(v, f, location=q, rotation_euler=(0, .35 * (1 - u) * math.sin(t * 8), 0))
            aletea(al, 0, t1)
            reposa(al, t1 + .08, dur)
        return x

    def venda(p, lado="R"):
        """Rodillera blanca."""
        k = p.knee[lado]
        c = world(k).translation
        for z in (-.05, .02, .09):
            bpy.ops.mesh.primitive_torus_add(major_radius=.105, minor_radius=.045, location=c + Vector((0, 0, z)), major_segments=24, minor_segments=8)
            o = bpy.context.active_object
            o.data.materials.append(mat("venda", srgb(252, 252, 252), .9))
            o.parent = k
            o.matrix_parent_inverse = world(k).inverted()

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("polilla") - .35, w("posó"), w("cara") - .1
        e = Escena(sc, "gancho", dur, *F, *ETQ)
        estadio(e)
        c = sale(e, "cr", (0, -.6, -.43), 4, [llanto(0, dur), posada(t1, t2, dur)], cara="triste")
        sentado(c, 0)
        c.cabeza(1, 0, .1)
        caras(c, (t1 + .2, "sorpresa"), (t2 + .05, "enfadado"), (t3 + .25, "sorpresa"))
        for lk in (fr(t2),):
            c.mirar(lk - 6, 0, 0)
            c.mirar(lk, 0, -.3)
        enjambre(30, ((-5, 5), (-6.5, -2), (1.2, 4.6)), dur, 2, 1.2)
        e.titulo("LA POLILLA QUE SE", "POSÓ EN CRISTIANO")
        e.planos([cara(0, c, -.45, 1.78), toma(.5, (1.2, 5.6, 1.5), (.9, 5.0, 1.4), (0, 0, 1.15), sigue=c.pos, lente=27), cara(w("final") - .05, c, .5, 1.74, 3.1), toma(t1, (1.5, 3.0, 1.75), (1.1, 2.5, 1.7), (0, 0, 1.72), sigue=c.pos, lente=30), cara(t3, c, -.2, 1.76, 2.1)],
                 latigos=[.5, t1], temblores=[(t2, 6, .03)])
        return e

    def s_lesion(sc, dur):
        """Choque, al suelo y fuera."""
        w = Reloj(N, "lesion")
        t1, t2, t3, t4 = w("portugal") - .1, w("minuto") - .1, w("lesionado") - .1, w("fuera") - .12
        ch = t2 + .45
        e = Escena(sc, "lesion", dur, *F, *ETQ)
        estadio(e)
        e.marcador([(0, 0)], [(0, 0)])
        yc = lambda t: min(t, ch) - ch
        c = sale(e, "cr", lambda t: Vector((.35, -1.0 + 1.5 * yc(t), 0 if t < ch + .12 else -.43 * min(1, (t - ch - .12) / .16) if t < t4 else 0)) + Vector((1.5 * max(0, t - t4), 0, 0)), 4, [llanto(t3, dur)],
                 cara="enfadado", giro=lambda t: PI if t < t4 else PI / 2 + .5)
        f = sale(e, FRA, lambda t: Vector((-.5 - 1.7 * max(0, ch - t) ** 1.0 + (-.9 * min(1, max(0, t - ch) / .6)), -1.0 + 1.0 * yc(t), 0)), 6, alto=1.76, cara="enfadado", giro=lambda t: PI if t < .01 else PI - .9 * (1 if t < ch else .3))
        corre(c, 0, ch - .04, 3.2)
        corre(f, 0, ch, 3.6)
        sentado(c, ch + .26, .5, .1)
        sentado(c, t4 - .06, .5, .1)
        corre(c, t4, dur, 1.5, .6)
        caras(c, (ch - .03, "dolor"), (t3, "triste"))
        caras(f, (ch, "sorpresa"))
        f.reposo(fr(ch + .1))
        c.cabeza(fr(t4), 0, -.35)
        o = pelota("bal", .17)
        vuela(o, [(0, (.2, -1.0 - 1.5 * ch + .75, .17)), (ch, (.2, -.3, .17)), (ch + .9, (2.6, 2.6, .17), .7)])
        humo((.05, -.6, .5), ch, n=10, r=.5, semilla=3)
        e.cifra(.15, t1 - .05, "2016", "FINAL DE LA EUROCOPA", "blanco")
        e.cifra(w("veinticinco"), t3 - .03, "MIN 25", "", "amarillo")
        e.cifra(t3 + .05, 99, "FUERA", "LESIONADO", "rojo")
        e.fx("golpe", t0=ch, dur=.35)
        e.planos([toma(0, (1.0, 5.6, 1.7), (.8, 5.0, 1.6), (0, 0, 1.25), sigue=c.pos, lente=26), cara(w("dieciséis") - .05, c, .5, 1.7, 3.2), busto(t1, c, .6, 4.2), busto(w("francia") - .1, f, -.6, 4.2), toma(t2, (.7, 5.4, 1.5), (.5, 5.0, 1.3), (.1, -1, 1.05), lente=27), toma(t3, (.5, 2.4, 1.35), (.3, 2.0, 1.3), (.35, -1, 1.15), lente=29), toma(t4, (3.4, 5.6, 1.6), (3.2, 5.3, 1.5), (1.0, -1, 1.25), lente=27)],
                 latigos=[t1, t2, t3, t4], temblores=[(ch, 9, .08)])
        return e

    def s_raro(sc, dur):
        """Los focos, llenos de polillas; luego, la misma luz la noche de antes, con el campo vacío."""
        w = Reloj(N, "raro")
        t1, t2, t3 = w("polillas") + .1, w("dejaron") - .1, w("toda") - .1
        e = Escena(sc, "raro", dur, *F, *ETQ)
        estadio(e, focos=False)
        l = torre_luz(-2.6, -7.9, 6.4, "a")
        torre_luz(5.2, -15, 11, "b")
        enjambre(60, ((-5, 5), (-6.5, -1.6), (.8, 5)), dur, 2, 1.25)
        enjambre(46, ((0, 0),) * 3, dur, 3, 1.3, tuple(l))
        c = sale(e, "cr", (.3, -.6, 0), 4, cara="sorpresa")
        k = 0
        for q in range(0, int(dur / .28) + 1):                                     # manotazos
            k = 1 - k
            c.pose(fr(q * .28), shoulders=((-1.9 - .5 * k, .5), (-1.9 - .5 * (1 - k), -.5)), elbows=(-.9, -.9))
        caras(c, (t2, "enfadado"))
        e.titulo("¿POR QUÉ HABÍA", "MILES DE POLILLAS?")
        e.cifra(t3, 99, "TODA LA NOCHE", "CON LOS FOCOS ENCENDIDOS", "amarillo")
        e.planos([busto(0, c, .6, 4.2), toma(w("miles") - .1, (.6, 6.8, 1.9), (.3, 6.2, 2.0), (0, -1, 2.0), lente=25), toma(t2, (-1.6, 1.2, 4.4), (-1.9, .4, 5.0), (-2.6, -8, 6.9), lente=28), toma(w("encendidos") - .1, (-1.9, -2.6, 6.4), (-2.3, -3.4, 6.6), (-2.6, -8, 7.2), lente=27)],
                 latigos=[w("miles") - .1, t2], temblores=[])
        return e

    def s_banda(sc, dur):
        """Con la rodilla vendada, a saltitos por la banda y dando órdenes al lado del entrenador."""
        w = Reloj(N, "banda")
        t1, t2, t3 = w("cojeando") - .05, w("gritando") - .05, w("otro") - .1
        e = Escena(sc, "banda", dur, *F, *ETQ)
        estadio(e)
        e.marcador([(0, 0)], [(0, 0)])
        caja("banda2", (0, .9, .006), (60, .13, .012), mat("cal", srgb(250, 250, 250), .8))
        # banquillo
        bq = mat("banq", srgb(190, 26, 44), .6)
        caja("bq", (0, -3.3, .42), (6.4, .6, .12), bq, bisel=.03)
        caja("bq2", (0, -3.75, 1.3), (6.8, .12, 2.5), mat("banq_v", srgb(150, 190, 220), .2, coat=.6), bisel=.05)
        caja("bq3", (0, -3.3, 2.55), (6.9, 1.2, .1), bq, bisel=.03)
        sup = [sale(e, q, (x, -3.0, -.22), 20 + i, alto=1.8, cara="sorpresa") for i, (q, x) in enumerate(((COM, 2.3), (EDE, 1.1), (COM, -2.3)))]
        for p in sup:
            p.pose(1, hips=(-1.4, -1.4), knees=(1.4, 1.4), shoulders=((-.5, .15), (-.5, -.15)), elbows=(-.5, -.5))
        m = sale(e, MIS, (-1.15, -.5, 0), 8, alto=1.76, cara="enfadado")
        x = lambda t: 2.6 - 2.1 * min(1, t / (t2 + .1))
        c = sale(e, "cr", lambda t: Vector((x(t), -.3, 0)), 4, [lambda p: venda(p)], cara="enfadado", giro=lambda t: PI + (-.95 if t < t2 else -.1))
        pata_coja(c, 0, t2, "R")
        caras(c, (t2, "grito"), (t2 + .9, "enfadado"), (t3, "grito"))
        k, t = 0, t2 + .05
        while t < dur + .2:                                                         # señala, abre los brazos y vuelve a señalar
            c.pose(fr(t), shoulders=(((-1.5, .5), (-.3, -1.0)), ((-.4, 1.3), (-.4, -1.3)), ((-.3, 1.0), (-1.6, -.4)))[k % 3], elbows=(-.15, -.15), lean=(.14, -.05, .14)[k % 3])
            m.pose(fr(t + .12), shoulders=(((-.4, 1.2), (-.4, -1.2)), ((-.3, .8), (-1.6, -.3)), ((-1.5, .5), (-.3, -.9)))[k % 3], elbows=(-.3, -.3))
            k, t = k + 1, t + .3
        caras(m, (t2 + .2, "sorpresa"), (t3, "grito"))
        enjambre(16, ((-5, 5), (-2.6, -1.6), (2.2, 4.2)), dur, 2, 1.0)
        e.cifra(w("entrenador") - .05, 99, "¡DOS MÍSTERS!", "", "amarillo")
        nombre(e, .1, t1 - .03, "CRISTIANO", c, ROJ)
        e.planos([toma(0, (1.4, 5.6, 1.6), (.9, 5.2, 1.5), (0, 0, 1.3), sigue=c.pos, lente=27), toma(t1, (.9, 2.5, .5), (.7, 2.3, .5), (0, 0, .3), sigue=c.pos, lente=27), busto(t2, c, .6, 4.0), toma(t3, (.3, 6.4, 1.8), (.0, 5.8, 1.6), (-.35, -.4, 1.3), lente=26)], latigos=[t1, t2, t3], temblores=[(t2, 8, .03)])
        return e

    def s_gol(sc, dur):
        w = Reloj(N, "gol")
        t1, t2 = w("éder") - .1, w("gol")
        tg = t2 + .02
        tk = tg - .5
        e = Escena(sc, "gol", dur, *F, *ETQ)
        estadio(e, ancho=18)
        e.marcador(pasos((0, 0), (tg, 1)), [(0, 0)])
        r = porteria()
        # el disparo se ve en otra zona del campo, de cara
        d = sale(e, EDE, lambda t: Vector((14, -3.4 + 2.6 * min(1, t / tk), 0)), 5, alto=1.88, cara="enfadado")
        corre(d, 0, tk - .34, 3.2)
        chuta(d, tk)
        caras(d, (tk, "grito"))
        o = pelota("bal", .2)
        vuela(o, [(0, (13.85, -1.9, .2)), (tk - .3, (13.85, -.2, .2)), (tk, (13.85, -.15, .2)), (tk + .17, (12.9, 3.5, 1.2))])
        b = pelota("bal2", .2)
        key(b, 1, location=(0, 0, -50))
        key(b, fr(tk + .16) - 1, location=(0, 0, -50))
        vuela(b, [(tk + .16, (-1.6, 6.5, .5)), (tg, (1.95, -6.2, .6)), (tg + .12, (2.05, -7.5, .7)), (tg + .5, (1.8, -7.1, .2)), (dur + .3, (1.7, -6.9, .2))], antes=False)
        sacude(r, tg + .05)
        p = sale(e, LLO, salto(.1, -5.7, tg - .3, 1, 1.25), 7, alto=1.86, cara="sorpresa")
        estira(p, tg - .3, 1)
        confeti_desde((0, -2.0, 0), 3.0, 3.6, 120, fr(tg + .15), fr(dur) + 20, 21)
        e.cifra(.1, t1 - .05, "MIN 109", "PRÓRROGA", "blanco")
        nombre(e, t1 + .06, tk + .05, "ÉDER", d, ROJ)
        e.cifra(tg, 99, "¡GOL!", "DE PORTUGAL", "amarillo")
        e.fx("golpe", t0=tg, dur=.35)
        e.planos([toma(0, (1.2, 5.6, 1.4), (.9, 5.2, 1.3), (0, 0, 1.2), sigue=d.pos, lente=27), toma(min(t1, tk - .45), (14.9, 3.6, .7), (14.7, 3.4, .7), (13.9, -.8, 1.15), lente=24), toma(tk + .18, (-.9, 2.6, 1.5), (-.6, 1.6, 1.5), (.3, -6.5, 1.35), lente=27), toma(tg + .55, (3.4, -.9, 1.1), (3.1, -1.3, 1.1), (.9, -6.4, 1.15), lente=25)],
                 latigos=[min(t1, tk - .45), tk + .18], temblores=[(tg + .03, 12, .08)])
        return e

    def s_cierre(sc, dur):
        w = Reloj(N, "cierre")
        t1, t2 = w("esta") - .1, w("copa") - .25
        e = Escena(sc, "cierre", dur, *F, *ETQ)
        estadio(e)
        e.marcador([(0, 1)], [(0, 0)])
        c = sale(e, "cr", (0, -.6, 0), 4, [llanto(0, dur), lambda p: venda(p), posada(t2 + .5, t2 + 1.15, dur, (-1.2, -1.5, 2.9))], cara="triste")
        q = [sale(e, x, (sx, -1.5, 0), 20 + i, alto=h, cara="feliz") for i, (x, sx, h) in enumerate(((EDE, 1.15, 1.88), (COM, -1.15, 1.84)))]
        for p in q:
            bota(p, t1, dur, .25)
        k = copa_euro("euro", (0, 0, -60), 1.0)
        for o in k.children:
            o.data.materials[0] = mat("plata_euro", srgb(216, 222, 236), .25, coat=.7, emit=.08)
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            u = max(0, min(1, (t - t2) / .25))
            key(k, f, location=(0, -.5, 2.12 + .03 * math.sin(t * 5) + 2.5 * (1 - u) ** 2) if t >= t2 else (0, 0, -60), scale=(1.6,) * 3, rotation_euler=(0, 0, .3 * math.sin(t * 2)))
        c.pose(fr(t2) - 6, shoulders=((.05, .2), (.05, -.2)), elbows=(-.2, -.2))
        for t in (t2 + .05, dur):
            brazos_arriba(c, fr(t), 2.75)
        caras(c, (t1, "picaro"), (t2, "feliz"), (t2 + 1.2, "sorpresa"))
        confeti_desde((0, 1.0, 0), 2.6, 3.6, 150, fr(t2), fr(dur) + 20, 21)
        enjambre(16, ((-4, 4), (-6, -2.6), (1.6, 4.4)), dur, 2, 1.1)
        e.cifra(t2 + .1, 99, "¡CAMPEÓN!", "EUROCOPA 2016", "amarillo")
        e.fx("golpe", t0=t2, dur=.35)
        e.planos([cara(0, c, .45, 1.76), toma(t1, (1.1, 5.8, 1.5), (.9, 5.4, 1.5), (0, -1, 1.45), lente=26), toma(t2 - .03, (.5, 5.4, 1.9), (.3, 4.9, 1.9), (0, -1, 1.95), lente=26), busto(t2 + .95, c, -.5, 4.7, 2.0)], latigos=[t1, t2 - .03], temblores=[(t2, 9, .05)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
