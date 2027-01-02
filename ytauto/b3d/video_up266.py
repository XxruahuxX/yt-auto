"""266 «La carta que un chico le escribió a Messi»: Enzo Fernández, 2016-2022, en seis escenas.
Guion: guiones/266_carta_de_enzo.yaml. Carta de 2016 (15 años), pase de Messi y gol de Enzo a México (2-0) en Catar, y campeones."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_historia import *
    from .duelo_kit import _A

    N, F, ETQ = "266", (CEL, VER), ("ARGENTINA", "MÉXICO")
    NINO = lambda: jug("enzon", BLA, "10", "raya", "negro", "media", pan=NEG2, med=BLA, rib=(214, 24, 40))
    ENZO = lambda: jug("enzo", ALB, "24", "raya", "negro", "media", **_A)
    OCH = lambda: jug("ochoa", (44, 50, 72), "13", "rizos", "castano", "media", rib=(20, 130, 70), mel=.34)
    CHI = lambda: jug("chile", (214, 30, 44), "9", "pinchos", "negro", "media", pan=(30, 60, 160), med=BLA)
    CARTA = ("LEO:", "QUÉDATE.", "JUEGA PARA", "DIVERTIRTE.", "ENZO, 15 AÑOS")
    H = 1.38

    def escribe(p, t0, t1):
        """La mano corre por el papel."""
        k, t = 0, t0
        while t < t1:
            p.pose(fr(t), shoulders=((-.95, .1 - .12 * (k % 4)), (-.75, -.2)), elbows=(-.75, -.8), lean=.16)
            k, t = k + 1, t + .13

    def lapiz(p):
        h = world(bpy.data.objects[f"{p.n}_manoL"]).translation
        o = cilindro(f"{p.n}lz", h + Vector((.01, -.05, -.16)), h + Vector((-.02, .03, .2)), .02, mat("lapiz", srgb(250, 190, 40), .5), None, 8)
        o.parent = p.el["L"]
        o.matrix_parent_inverse = world(p.el["L"]).inverted()

    def estudio(e, x=0.0, **k):
        """El cuarto de Enzo con su mesa y los folios."""
        cuarto(x, **k)
        mesa(x)
        for i, (dx, dy, g) in enumerate(((.1, .78, .1), (-.55, .66, -.3), (.62, .7, .4))):
            caja(f"fo{x}{i}", (x + dx, dy, .912 + .004 * i), (.34, .44, .006), mat("papel", srgb(255, 250, 232), .9, emit=.15), None, (0, 0, g))

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2, t3 = w("carta") - .15, w("messi") - .05, w("mira") - .08
        e = Escena(sc, "gancho", dur, *F, *ETQ)
        degradado(NOCHE, 1.7)
        estudio(e)
        p = sale(e, NINO, (0, .12, 0), 4, [lapiz], alto=H, cara="picaro")
        escribe(p, 0, t2)
        p.cabeza(1, 0, -.22)
        p.cabeza(fr(t2) - 4, 0, -.22)
        p.cabeza(fr(t2) + 3, 0, 0)
        caras(p, (t2, "feliz"), (t3, "picaro"))
        c = hoja("carta", CARTA, 1.0, 1.25, .13)
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            u = max(0, min(1, (t - t1) / .3))
            key(c, f, location=(.95, .95, .2 + 1.45 * (1 - (1 - u) ** 2)) if t >= t1 else (0, 0, -60), rotation_euler=(-.05, 0, .12 + .03 * math.sin(3 * t)))
        brazo = ((-1.2, .75), (-.5, -.25))
        p.pose(fr(t2), shoulders=brazo, elbows=(-.3, -.6))
        p.pose(fr(dur), shoulders=brazo, elbows=(-.3, -.6))
        e.titulo("LA CARTA DE UN", "CHICO A MESSI")
        e.cifra(w("quince"), t1 - .05, "15 AÑOS", "", "amarillo")
        e.cifra(t3, 99, "¿CÓMO ACABÓ?", "", "amarillo")
        e.planos([cara(0, p, -.4, 1.7, 2.9), toma(.5, (1.6, 6.2, 2.6), (1.1, 5.6, 2.4), (0, 0, 1.25), lente=27), toma(w("quince") - .05, (-.9, 3.6, 2.2), (-.6, 3.3, 2.1), (0, .3, 1.2), lente=28), toma(t1, (.9, 3.9, 1.75), (.6, 3.5, 1.7), (.45, .4, 1.5), lente=29), toma(t3, (.3, 4.3, 1.8), (.2, 3.9, 1.75), (.3, .3, 1.45), lente=29)],
                 latigos=[.5, t1], temblores=[])
        return e

    def s_adios(sc, dur):
        """Chile celebra al fondo; Messi, sentado y llorando, se levanta y se va."""
        w = Reloj(N, "adios")
        t1, t2, t3 = w("pierde") - .05, w("dice") - .05, w("selección") - .1
        tv = t2 + .25
        e = Escena(sc, "adios", dur, *F, *ETQ)
        estadio(e, cols=((120, 190, 236), (250, 250, 250), (214, 30, 44), (30, 60, 160)))
        m = sale(e, "messi", lambda t: Vector((.3 - 1.0 * max(0, t - tv) * .5, -.3 - 1.5 * max(0, t - tv), -.4 * max(0, min(1, (tv - t) / .2)))), 3, [llanto(0, dur)], cara="triste",
                 giro=lambda t: PI if t < tv else PI + 2.75)
        sentado(m, 0)
        sentado(m, tv - .2)
        m.cabeza(1, 0, -.25)
        corre(m, tv + .02, dur, 1.5, .6)
        ch = [sale(e, CHI, (x, -4.3 - .3 * (i % 2), 0), 20 + i, alto=1.78, cara="feliz") for i, x in enumerate((2.6, 1.5, -1.6, -2.7))]
        for p in ch:
            bota(p, 0, dur, .25)
        k = trofeo("champions", "copa_am")
        for f in range(1, fr(dur) + 6, 2):
            key(k, f, location=(2.05, -4.3, 2.15 + .06 * math.sin(f * .2)), scale=(.9,) * 3)
        confeti_desde((0, -4.8, 0), 3.2, 3.4, 110, 1, fr(dur) + 20, 21)
        e.titulo("MESSI DEJA", "LA SELECCIÓN")
        e.cifra(.1, t1 - .05, "2016", "", "blanco")
        e.cifra(t1 + .1, t2 - .05, "OTRA FINAL", "PERDIDA", "rojo")
        e.cifra(t2 + .1, 99, "ME VOY", "", "celeste")
        e.planos([cara(0, m, .45, 1.74), toma(w("dos") + .75, (.9, 5.4, 1.5), (.7, 4.9, 1.4), (.2, -1, 1.15), lente=27), toma(t1 + .7, (3.0, .4, 1.7), (2.8, .1, 1.7), (1.9, -4.3, 1.7), lente=28), toma(t2, (.9, 4.8, 1.6), (.7, 4.6, 1.6), (.1, -1, 1.1), lente=27), toma(t3, (.5, 2.6, 1.9), (.3, 1.8, 1.9), (-.6, -3, 1.2), lente=27)],
                 latigos=[w("dos") + .75, t1 + .7, t2])
        return e

    def s_carta(sc, dur):
        """El cuarto de Enzo y, al otro lado del corte, el salón de Messi: la carta llega hecha un avión."""
        w = Reloj(N, "carta")
        t1, t2, t3 = w("escribe") - .1, w("quédate") - .05, w("juega") - .1
        X = -22
        e = Escena(sc, "carta", dur, *F, *ETQ)
        degradado(NOCHE, 1.7)
        estudio(e)
        p = sale(e, NINO, (0, .12, 0), 4, [lapiz], alto=H, cara="picaro")
        escribe(p, 0, t3)
        caras(p, (t1, "feliz"))
        c = hoja("carta", CARTA, 1.0, 1.25, .13)
        c.location, c.rotation_euler = (0, -.9, 30.0), (0, 0, 0)
        caja("fondo_c", (0, -1.2, 30.0), (6, .1, 6), mat("mad_c", srgb(150, 96, 56), .7))
        cuarto(X, (232, 150, 110), (120, 84, 60), True, "sa")
        so = mat("sofa", srgb(60, 110, 190), .9, sheen=.4)
        caja("so1", (X, -.9, .32), (2.5, .95, .5), so, bisel=.1)
        caja("so2", (X, -1.35, .85), (2.5, .3, .95), so, bisel=.12)
        for s in (-1, 1):
            caja(f"so3{s}", (X + s * 1.25, -.9, .5), (.3, 1.0, .7), so, bisel=.1)
        m = sale(e, "messi", (X, -.72, -.06), 3, cara="triste")
        m.pose(1, hips=(-1.4, -1.4), knees=(1.35, 1.35), shoulders=((-.35, .2), (-.35, -.2)), elbows=(-.5, -.5))
        a = avion("av", 1.0)
        tl = t3 + .75
        A, B = Vector((X + 3.2, 2.2, 2.7)), Vector((X + .66, -.2, 1.72))
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            u = max(0, min(1, (t - t3) / (tl - t3)))
            key(a, f, location=A.lerp(B, u) + Vector((0, 0, .5 * math.sin(u * PI))), rotation_euler=(0, .25 - .5 * u, PI + .6))
        m.pose(fr(tl) - 4, hips=(-1.4, -1.4), knees=(1.35, 1.35), shoulders=((-.35, .2), (-.35, -.2)), elbows=(-.5, -.5))
        m.pose(fr(tl) + 3, hips=(-1.4, -1.4), knees=(1.35, 1.35), shoulders=((-1.9, .5), (-.5, -.2)), elbows=(-.8, -.5))
        caras(m, (t3 + .35, "sorpresa"), (tl + .25, "feliz"))
        nombre(e, .08, t1 - .05, "ENZO", p, ROJ)
        e.cifra(w("juvenil"), t1 - .03, "JUVENIL", "DE RIVER", "blanco")
        e.planos([busto(0, p, .6, 4.3), toma(w("juvenil") - .05, (-1.5, 4.2, 2.3), (-1.2, 3.9, 2.2), (0, .3, 1.15), lente=28), cara(t1, p, .4, 1.6, 2.9), toma(t2, (.25, 1.9, 30.1), (.05, 1.3, 30.02), (0, -.9, 29.98), lente=30), toma(t3, (X + 1.1, 4.6, 1.9), (X + .8, 4.1, 1.8), (X + .1, -.5, 1.35), lente=27), busto(tl + .2, m, .5, 3.7)],
                 latigos=[t2, t3], temblores=[])
        return e

    def s_gol(sc, dur):
        """Pase de Messi, control de Enzo y a la escuadra."""
        w = Reloj(N, "gol")
        t1, tp, te, tg = w("messi") - .1, w("pasa"), w("enzo"), w("gol") + .02
        tk = min(tg - .42, te + .5)
        A, G = 7.0, -6.5
        e = Escena(sc, "gol", dur, *F, *ETQ)
        estadio(e, cols=((120, 190, 236), (250, 250, 250), (20, 130, 70), (120, 190, 236)))
        e.marcador(pasos((0, 1), (tg, 2)), [(0, 0)])
        m = sale(e, "messi", (A + 1.7, -1.0, 0), 3, cara="enfadado", giro=lambda t: PI - .85)
        z = sale(e, ENZO, lambda t: Vector((A - 1.5, -2.2 + 1.5 * min(1, t / tk), 0)), 6, alto=1.78, cara="enfadado", giro=lambda t: PI + (.7 if t < tk - .3 else .1))
        corre(z, 0, tk - .34, 2.0)
        chuta(m, tp, "L")
        chuta(z, tk, "L")
        caras(m, (tp, "picaro"), (tg, "grito"))
        caras(z, (tk, "grito"))
        o = pelota("bal", .18)
        vuela(o, [(0, (A + 1.45, -.55, .18)), (tp, (A + 1.45, -.55, .18)), (tk, (A - 1.65, -.3, .18)), (tk + .17, (A - 2.6, 3.4, 1.3))])
        r = porteria(G)
        b = pelota("bal2", .18)
        key(b, 1, location=(0, 0, -50))
        key(b, fr(tk + .16) - 1, location=(0, 0, -50))
        vuela(b, [(tk + .16, (G + 2.4, 5.5, .5)), (tg, (G - 2.2, -6.2, 2.0), .35), (tg + .1, (G - 2.3, -7.35, 1.9)), (tg + .55, (G - 2.2, -7.0, .18)), (dur + .3, (G - 2.1, -6.8, .18))], antes=False)
        sacude(r, tg + .05)
        k = sale(e, OCH, salto(G - .1, -5.7, tg - .3, -1, 1.2), 7, alto=1.85, cara="sorpresa")
        estira(k, tg - .3, -1)
        confeti_desde((G, -2.4, 0), 3.0, 3.6, 110, fr(tg + .15), fr(dur) + 20, 21)
        e.cifra(.1, w("mundial") - .05, "6 AÑOS", "DESPUÉS", "blanco")
        e.cifra(w("mundial"), t1 - .05, "2022", "MUNDIAL DE CATAR", "amarillo")
        nombre(e, t1 + .05, tp + .1, "MESSI", m, CEL)
        nombre(e, tp + .15, tk + .1, "ENZO", z, CEL)
        e.cifra(tg, 99, "¡GOL!", "DE ENZO", "amarillo")
        e.fx("golpe", t0=tg, dur=.35)
        e.planos([busto(0, z, -.5, 4.2), toma(w("mundial") - .05, (A + .6, 7.4, 2.0), (A + .4, 6.8, 1.9), (A, -1, 1.5), lente=26), busto(t1, m, .6, 4.0), toma(tp - .15, (A + .9, 5.2, 1.5), (A + .1, 4.9, 1.4), (A + .4, -1, 1.0), (A - .9, -1, 1.1), lente=27), toma(tk + .17, (G + .8, 2.4, 1.6), (G + .5, 1.5, 1.6), (G - .3, -6.5, 1.5), lente=27), toma(tg + .6, (G - 3.0, -1.2, 1.3), (G - 2.8, -1.6, 1.3), (G - 1.0, -6.4, 1.3), lente=25)],
                 latigos=[w("mundial") - .05, t1, tk + .17], temblores=[(tg + .03, 12, .08)])
        return e

    def s_copa(sc, dur):
        w = Reloj(N, "copa")
        t1, t2 = w("juntos") - .15, w("mundo") - .1
        e = Escena(sc, "copa", dur, *F, *ETQ)
        estadio(e, cols=((120, 190, 236), (250, 250, 250), (120, 190, 236), (250, 214, 60)))
        m, z = sale(e, "messi", (.56, -.6, 0), 3, cara="feliz"), sale(e, ENZO, (-.56, -.6, 0), 6, alto=1.78, cara="feliz")
        k = copa_mundo("mundial", (0, 0, -60), 2.3)
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            u = max(0, min(1, (t - t1) / .3))
            key(k, f, location=(0, -.25, 1.0 + 1.15 * u * (2 - u) + .03 * math.sin(5 * t)), rotation_euler=(0, 0, .4 * math.sin(2 * t)))
        for p, a, b in ((m, (-.9, -.55), (-2.7, -.35)), (z, (-.9, .55), (-2.7, .35))):        # cada uno, con el brazo del lado de la copa
            i = 1 if p is m else 0
            for t, q in ((0, a), (t1 - .05, a), (t1 + .28, b), (dur + .1, b)):
                s = [(.05, .25), (.05, -.25)]
                s[i] = q
                p.pose(fr(t), shoulders=tuple(s), elbows=(-.3, -.3))
        caras(m, (t1, "grito"), (t2 + .2, "feliz"))
        caras(z, (t1, "grito"), (t2 + .2, "feliz"))
        confeti_desde((0, .8, 0), 2.8, 3.8, 170, fr(t1), fr(dur) + 20, 21)
        e.titulo("CAMPEONES", "DEL MUNDO")
        e.cifra(t1 + .1, 99, "JUNTOS", "MESSI Y ENZO", "amarillo")
        e.fx("golpe", t0=t1 + .2, dur=.35)
        e.planos([toma(0, (1.1, 4.6, 1.5), (.8, 4.3, 1.5), (0, -.6, 1.45), lente=29), toma(t1 - .05, (.4, 5.6, 1.5), (.2, 5.2, 1.7), (0, -.6, 1.7), lente=27), toma(t2, (-.9, 4.3, 1.5), (-.7, 3.9, 1.6), (0, -.6, 1.75), lente=29)], latigos=[t1 - .05], temblores=[(t1 + .2, 9, .05)])
        return e

    def s_cierre(sc, dur):
        """Enzo, ya mayor, lo cuenta con un micro delante; y se ve al chico copiando de la pantalla."""
        w = Reloj(N, "cierre")
        t1, t2, t3 = w("confesó") - .1, w("media") - .1, w("copió") - .1
        X = -22
        e = Escena(sc, "cierre", dur, *F, *ETQ)
        degradado(NOCHE, 1.7)
        caja("pl", (X, -1.6, 2), (9, .2, 5), mat("plato", srgb(40, 90, 190), .7))
        caja("pl2", (X, 0, -.06), (9, 6, .12), mat("plato2", srgb(230, 232, 240), .5, coat=.3))
        for i in range(5):
            torno(f"pf{i}", [(0, 0), (.42, 0), (.42, .05), (0, .05)], mat(f"pf{i % 2}", srgb(*((250, 200, 60) if i % 2 else (240, 90, 110))), .5, emit=.5), 32, (X - 3 + 1.5 * i, -1.45, 2.5 + .5 * (i % 2))).rotation_euler = (-PI / 2, 0, 0)
        z = sale(e, ENZO, (X, -.3, 0), 6, [lambda p: micro(p, "L", (230, 50, 60))], alto=1.78, cara="picaro")
        for t in (0, dur):
            z.pose(fr(t), shoulders=((-1.5, -.18), (.1, -.25)), elbows=(-1.35, -.3))
        caras(z, (t1, "picaro"), (t1 + .5, "feliz"))
        estudio(e)
        p = sale(e, NINO, (-.15, .12, 0), 4, [lapiz], alto=H, cara="picaro")
        escribe(p, t2 - .3, dur)
        for t in range(0, 9):
            p.cabeza(fr(t2 + .45 * t), (-.45, 0)[t % 2], -.12)
        v = vacio("pant", (.98, .78, 1.42))
        caja("pa1", (0, 0, 0), (1.12, .07, .8), mat("pant_m", srgb(40, 44, 58), .4, coat=.4), v, bisel=.03)
        caja("pa2", (0, .04, 0), (1.02, .02, .7), mat("pant_b", srgb(250, 252, 255), .4, emit=.9), v)
        caja("pa3", (0, .055, .2), (.9, .02, .15), mat("pant_g", srgb(214, 222, 236), .5, emit=.5), v, bisel=.05)
        numero("pa4", "CARTA PARA MESSI", (0, .07, .2), .085, mat("pant_t", srgb(30, 36, 60), .6), parent=v)
        for i in range(4):
            caja(f"pa5{i}", (.06 * (i % 2), .055, .03 - .1 * i), (.8 - .12 * (i % 2), .02, .045), mat(f"pant_l{i % 2}", srgb(*((70, 130, 240) if i % 2 == 0 else (170, 178, 196))), .5, emit=.4), v)
        cilindro("pa6", (0, -.02, -.52), (0, -.02, -.38), .06, mat("pant_m", srgb(40, 44, 58), .4), v)
        v.rotation_euler = (0, 0, -.22)
        caras(p, (t3, "feliz"), (w("google") + .1, "picaro"))
        e.cifra(t1 + .05, t2 - .05, "CONFESIÓN", "", "blanco")
        e.cifra(t2 + .05, 99, "MEDIA CARTA", "COPIADA DE INTERNET", "amarillo")
        e.planos([busto(0, z, .6, 4.1), cara(t1, z, -.4, 1.68, 2.9), toma(t2, (.9, 5.0, 2.0), (.7, 4.5, 1.9), (.35, .3, 1.3), lente=28), toma(t3, (1.5, 2.9, 1.6), (1.35, 2.6, 1.58), (.9, .7, 1.42), lente=29), cara(w("google") - .05, p, -.35, 1.72, 3.0)], latigos=[t2, t3], temblores=[])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
