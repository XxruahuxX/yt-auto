"""272 «El corte de pelo más feo de la historia era un truco»: Ronaldo Nazario, Mundial 2002, en seis escenas.
Guion: guiones/272_corte_de_pelo_ronaldo.yaml. Gol a Turquía en semifinales, dos a Alemania en la final, campeón."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from ..reloj import Reloj
    from .duelo_historia import *
    from .duelo_kit import _BR
    from .manos import agarra

    N, F, ETQ = "272", (AMA, VER), ("BRASIL", "RIVAL")
    TRAJE = (34, 40, 66)
    NAZ = lambda: jug("nazario", AMA, "9", "calvo", "negro", "morena", **_BR)
    SEN = lambda: jug("nazariot", TRAJE, "", "calvo", "negro", "morena", pan=TRAJE, med=TRAJE, rib=BLA)
    TUR = lambda: jug("rustu", (30, 34, 46), "1", "raya", "negro", "media", rib=(214, 24, 40), bar=False, mel=.3)
    KAH = lambda: jug("kahn", (150, 158, 176), "1", "raya", "rubio", "clara", pan=NEG2, med=(150, 158, 176), rib=NEG2)
    RIV = lambda: jug("rivaldo", AMA, "10", "raya", "negro", "media", **_BR)
    PRENSA = (lambda: jug("pr1", (70, 120, 200), "", "raya", "castano", "clara", pan=(60, 60, 80)), lambda: jug("pr2", (200, 90, 60), "", "rizos", "negro", "oscura", pan=(50, 54, 70)),
              lambda: jug("pr3", (70, 160, 120), "", "pinchos", "rubio", "clara", pan=(60, 60, 80)), lambda: jug("pr4", (150, 90, 180), "", "raya", "negro", "media", pan=(50, 54, 70), mel=.42))
    SIT = ((1.55, .55, .95), (-1.55, .55, -.95), (2.35, 1.35, .75), (-2.35, 1.35, -.75))

    def sala(e):
        """Sala de prensa: panel de colores, mesa y micros."""
        degradado(DIA, .9)
        caja("pn", (0, -1.7, 1.9), (9, .16, 4.6), mat("panel_r", srgb(24, 120, 80), .7))
        for i in range(-4, 5):
            for j in range(4):
                if (i + j) % 2:
                    caja(f"pn{i}{j}", (i * .95, -1.6, .55 + j * 1.0), (.62, .04, .42), mat(f"pnl{j % 2}", srgb(*((250, 214, 50) if j % 2 else (250, 250, 250))), .6), bisel=.05)
        for i in range(-5, 6):
            caja(f"sp{i}", (i * 1.4, 1, -.06), (1.38, 7, .12), mat(f"spm{i % 2}", srgb(*((70, 84, 130) if i % 2 else (78, 94, 142))), .9))
        mesa(0, .55, 1.7, (236, 238, 244), "mp")
        for i, c in enumerate(((220, 40, 50), (40, 110, 220), (250, 200, 40), (40, 170, 90), (150, 80, 200))):
            x = -.5 + .25 * i
            cilindro(f"ms{i}", (x, .62, .9), (x * .8, .42, 1.14), .016, mat("mic_m", srgb(36, 38, 48), .4), None, 8)
            esfera(f"mb{i}", (x * .8, .4, 1.17), (.055, .05, .06), mat(f"mic{c}", srgb(*c), .7), None, 14)

    def prensa(e, caraq, t0=0.0):
        ps = []
        for i, ((x, y, g), q) in enumerate(zip(SIT, PRENSA)):
            lado = "L" if x < 0 else "R"                                             # el micro, en la mano que da a la mesa
            p = sale(e, q, (x, y, 0), 20 + i, [lambda p, l=lado, c=((220, 40, 50), (40, 110, 220), (250, 200, 40), (40, 170, 90))[i]: micro(p, l, c)], alto=1.72 + .03 * i, cara=caraq, giro=PI + (1 if x > 0 else -1) * 1.15)
            for t in (0, e.dur):
                acerca_micro(p, t, lado)
            ps.append(p)
        return ps

    def globo(n, texto, x, y, z, t0, t1, dur, col, s=1.0):
        """Cartel que salta encima de un periodista."""
        v = vacio(f"gl{n}", (0, 0, 0))
        cartel(f"gc{n}", texto, (0, 0, 0), col, .165, v)
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            u = 0 if t < t0 or t > t1 else min(1, (t - t0) / .12)
            g = max(.001, s * (u + .3 * math.sin(u * PI)))
            key(v, f, location=(x, y, z + .03 * math.sin(6 * t + n)), scale=(g,) * 3, rotation_euler=(0, .05 * math.sin(5 * t + n), 0))

    def globos(txt, ts, t1, dur, col):
        for i, t in enumerate(ts):
            x, y, z = ((.95, .2, 2.5), (-.95, .2, 2.6), (.92, .2, 2.95), (-.94, .2, 3.05), (0, -.2, 3.4))[i % 5]
            globo(i + (10 if col == ROJ else 0), txt, x, y, z, t, t1, dur, col)

    def s_gancho(sc, dur):
        w = Reloj(N, "gancho")
        t1, t2 = w("historia") - .1, w("truco") - .1
        e = Escena(sc, "gancho", dur, *F, *ETQ)
        estadio(e, DIA, cols=((250, 214, 50), (20, 140, 80), (250, 250, 250), (40, 110, 220)), focos=False)
        g = lambda t: PI + .75 * math.sin(min(1, max(0, (t - .55) / 1.5)) * 2 * PI)
        p = sale(e, NAZ, (0, -.6, 0), 2, [flequillo], alto=1.82, cara="picaro", giro=g)
        caras(p, (w("feo"), "feliz"), (t2 - .25, "picaro"))
        for i, (x, q) in enumerate(((1.5, "ronaldinho_bra"), (-1.5, RIV))):
            c = sale(e, q, (x, -1.5, 0), 20 + i, cara="sorpresa", giro=PI - (.5 if x > 0 else -.5))
            manos_cabeza(c, fr(w("feo")))
        e.titulo("EL CORTE MÁS FEO", "DE LA HISTORIA")
        e.cifra(t2 + .05, 99, "ERA UN TRUCO", "", "amarillo")
        e.fx("golpe", t0=0, dur=.35)
        e.planos([cara(0, p, .3, 1.84, 2.6), toma(.5, (.9, 5.4, 1.9), (.7, 4.9, 1.9), (0, -1, 1.55), lente=27), cara(w("feo") - .05, p, -.5, 1.86, 2.5), toma(t1, (.6, 2.1, 2.75), (.3, 1.8, 2.7), (0, -.6, 2.0), lente=30), cara(t2, p, .35, 1.66, 2.8)], latigos=[.5, t2], temblores=[(0, 9, .05)])
        return e

    def s_lesion(sc, dur):
        w = Reloj(N, "lesion")
        t1, t2, t3 = w("ronaldo") - .1, w("prensa") - .12, w("preguntaba") - .05
        e = Escena(sc, "lesion", dur, *F, *ETQ)
        sala(e)
        p = sale(e, NAZ, (0, -.15, 0), 2, [melenita], alto=1.82, cara="picaro")
        caras(p, (w("molestias") - .1, "dolor"), (t2 + .2, "triste"), (t3 + .5, "enfadado"))
        p.cabeza(fr(t2), .35, 0)
        p.cabeza(fr(t3), .35, 0)
        p.cabeza(fr(t3) + 8, -.35, 0)
        ps = prensa(e, "picaro")
        for q in ps:
            caras(q, (t2, "grito"))
        globos("¿LA LESIÓN?", [t2 + .25, t3, t3 + .22, t3 + .44, t3 + .66], 99, dur, ROJ)
        e.cifra(.1, t1 - .05, "2002", "MUNDIAL", "blanco")
        nombre(e, t1 + .05, t2 - .05, "RONALDO", p, NAR)
        e.cifra(t3 + .1, 99, "¿Y LA LESIÓN?", "", "rojo")
        e.planos([toma(0, (.9, 6.6, 2.2), (.6, 6.0, 2.1), (0, 0, 1.7), lente=26), busto(t1, p, .5, 3.9, 1.55), cara(w("molestias") - .15, p, -.4, 1.72, 2.9), toma(t2, (-2.6, 4.2, 2.1), (-2.4, 3.9, 2.1), (.7, .3, 1.6), lente=26), toma(t3, (.3, 5.3, 1.9), (.1, 4.7, 1.9), (0, 0, 1.95), lente=27)], latigos=[t1, t2, t3])
        return e

    def s_corte(sc, dur):
        """La maquinilla pasa franja a franja, de delante atrás, y queda la media luna."""
        w = Reloj(N, "corte")
        t1, t2, t3 = w("rapó") - .25, w("todo") + .35, w("menos") - .08
        e = Escena(sc, "corte", dur, *F, *ETQ)
        degradado(DIA, .9)
        az, az2 = mat("azul_a", srgb(150, 212, 236), .25, coat=.6), mat("azul_b", srgb(232, 246, 252), .25, coat=.6)
        for i in range(-5, 6):
            for j in range(7):
                caja(f"az{i}{j}", (i * .8, -1.6, .4 + j * .8), (.77, .12, .77), az if (i + j) % 2 else az2, bisel=.02)
        for i in range(-5, 6):
            caja(f"sb{i}", (i * .9, .6, -.06), (.88, 6, .12), az2 if i % 2 else mat("sb", srgb(200, 222, 232), .3, coat=.5))
        caja("lv", (0, .5, .84), (1.7, .6, .18), mat("loza", srgb(252, 252, 254), .15, coat=1), bisel=.07)
        caja("lv2", (0, .55, .4), (1.5, .45, .78), mat("mueble", srgb(70, 120, 170), .5), bisel=.03)
        pn, maq = [], {}

        def maquinilla(p):
            v = vacio(f"{p.n}mq", (0, 0, 0))
            caja("mq1", (0, -.13, .1), (.085, .09, .3), mat("maq", srgb(36, 40, 54), .35, coat=.5), v, (-.7, 0, 0), bisel=.02)
            caja("mq2", (0, -.005, -.02), (.12, .05, .05), mat("maq_c", srgb(220, 226, 236), .2, coat=.8), v, (-.7, 0, 0), bisel=.01)
            maq["v"] = pega(v, p)
        p = sale(e, NAZ, (0, -.2, 0), 2, [flequillo, melenita, maquinilla], alto=1.82, cara="picaro")
        orden, n = (3, 1, 4, 0, 5, 2), 6
        dt = (t2 - t1) / n
        rng = random.Random(4)
        pelo = mat("pelo_r9", srgb(*PELO_R), .8)
        esc = p.h / 1.8 * p.root.scale[0] if abs(p.root.scale[0] - 1) < 1e-4 else p.root.scale[0]
        mundo = lambda v: Vector((-v.x * esc, -v.y * esc - .2, v.z * esc))
        for k, i in enumerate(orden):
            b, a0 = -1.3 + 2.6 * (i + .5) / n, t1 + k * dt
            for f in range(fr(a0), fr(a0 + dt) + 1, 1):
                u = (f - fr(a0)) / max(1, fr(a0 + dt) - fr(a0))
                a = .95 - 2.3 * u
                key(maq["v"], f, location=HEAD_C + .385 * Vector((math.sin(b), -math.cos(b) * math.sin(a), math.cos(b) * math.cos(a))), rotation_euler=(-a + .2, b * .7, 0))
            o = p.franjas[i]
            key(o, 1, scale=(1, 1, 1))
            key(o, fr(a0 + dt * .7) - 1, scale=(1, 1, 1))
            key(o, fr(a0 + dt * .7), scale=(.001,) * 3)
            for q in range(7):                                                      # mechones que caen
                m = esfera(f"mc{k}{q}", (0, 0, -60), (.035, .025, .012), pelo, None, 8)
                s = mundo(HEAD_C + .4 * Vector((math.sin(b), -rng.uniform(-.5, .8), rng.uniform(.5, 1)))) + Vector((0, .1, 0))
                f0, vx = fr(a0 + dt * rng.uniform(.2, .9)), rng.uniform(-.5, .5)
                key(m, 1, location=(0, 0, -60))
                key(m, f0 - 1, location=(0, 0, -60))
                for h in range(0, 24, 3):
                    u = h / FPS
                    key(m, f0 + h, location=s + Vector((vx * u, .7 * u, .9 * u - 4.2 * u * u)), rotation_euler=(h * .4, h * .3, 0))
                key(m, f0 + 25, location=(0, 0, -60))
        key(maq["v"], 1, location=HEAD_C + Vector((.34, -.42, -.1)), rotation_euler=(-.9, 0, 0))
        key(maq["v"], fr(t1) - 4, location=HEAD_C + Vector((.34, -.42, -.1)), rotation_euler=(-.9, 0, 0))
        key(maq["v"], fr(t2 + .25), location=HEAD_C + Vector((.62, -.35, -.35)), rotation_euler=(-.9, 0, 0))
        caras(p, (t1 + .1, "sorpresa"), (t2 - .1, "picaro"), (t3 + .2, "feliz"))
        e.cifra(t1 + .2, t3 - .05, "FUERA PELO", "", "blanco")
        e.cifra(t3 + .1, 99, "MENOS ESTO", "", "amarillo")
        e.fx("golpe", t0=t3, dur=.3)
        e.planos([toma(0, (.9, 4.6, 1.9), (.6, 4.2, 1.85), (0, 0, 1.6), lente=28), cara(t1 - .05, p, -.35, 1.84, 2.8), toma(w("todo") - .05, (-.9, 2.3, 2.7), (-.5, 2.1, 2.7), (0, -.2, 1.98), lente=30), toma(t3, (.3, 2.3, 2.4), (.1, 1.75, 2.35), (0, -.2, 1.78), lente=32)], latigos=[t3], temblores=[(t1, int((t2 - t1) * 30), .012)])
        return e

    def s_raro(sc, dur):
        """La misma sala: se acaban las preguntas de antes y saltan otras."""
        w = Reloj(N, "raro")
        t0, t1, t2, t3 = w("nadie") - .1, w("lesión"), w("solo") - .1, w("pelo") - .1
        e = Escena(sc, "raro", dur, *F, *ETQ)
        sala(e)
        p = sale(e, NAZ, (0, -.15, 0), 2, [flequillo], alto=1.82, cara="picaro")
        caras(p, (w("funcionó"), "feliz"), (t0 + .4, "picaro"), (t2, "feliz"))
        ps = prensa(e, "sorpresa")
        for q in ps:
            caras(q, (t2, "grito"))
        globos("¿LA LESIÓN?", [-1, -1, -1, -1], t0 + .25, dur, ROJ)
        globos("¿ESE PELO?", [t2 + .1 + .16 * i for i in range(5)], 99, dur, MOR)
        e.cifra(t0 + .2, t2 - .05, "0 PREGUNTAS", "SOBRE LA LESIÓN", "verde")
        e.cifra(t3, 99, "¿Y ESE PELO?", "", "amarillo")
        e.planos([toma(0, (.3, 5.6, 1.9), (.1, 5.1, 1.9), (0, 0, 1.95), lente=27), cara(t0, p, .35, 1.78, 2.8), toma(w("preguntar") - .05, (2.6, 4.2, 2.1), (2.4, 3.9, 2.1), (-.7, .3, 1.6), lente=26), toma(t2, (.3, 5.2, 1.9), (.1, 4.6, 1.9), (0, 0, 1.95), lente=27), cara(t3 + .1, p, -.3, 1.68, 2.7)], latigos=[t0, t2])
        return e

    def s_goles(sc, dur):
        """Uno a Turquía, dos a Alemania y la copa."""
        w = Reloj(N, "goles")
        g1, t2, g2, t3 = max(.95, w("semifinal") + .15), w("dos") - .1, w("final") - .15, w("campeón") - .1
        g3 = min(g2 + .5, t3 - .25)
        A, G, H = 9.0, -2.0, -11.5
        e = Escena(sc, "goles", dur, *F, *ETQ)
        estadio(e, cols=((250, 214, 50), (20, 140, 80), (250, 250, 250), (40, 110, 220)), ancho=18)
        tk = g1 - .42
        p = sale(e, NAZ, lambda t: Vector((A, -2.0 + 1.6 * min(1, t / tk), 0)), 2, [flequillo], alto=1.82, t1=t3, cara="enfadado")
        corre(p, 0, tk - .34, 2.8)
        chuta(p, tk)
        caras(p, (tk, "grito"))
        o = pelota("bal", .18)
        vuela(o, [(0, (A - .15, -1.0, .18)), (max(.02, tk - .25), (A - .15, .1, .18)), (tk, (A - .15, .15, .18)), (tk + .17, (A - 1.0, 3.8, 1.2))])

        def gol(n, x, tg, lado, z, quien, h, t9, t0=-1.0):
            b = pelota(f"bg{n}", .18)
            a = tg - .32
            key(b, 1, location=(0, 0, -50))
            key(b, fr(a) - 1, location=(0, 0, -50))
            vuela(b, [(a, (x - lado * 1.6, 4.2, .5)), (tg, (x + lado * 2.1, -6.2, z)), (tg + .1, (x + lado * 2.2, -7.35, z)), (tg + .5, (x + lado * 2.1, -7.0, .18)), (dur + .3, (x + lado * 2.0, -6.8, .18))], antes=False)
        r1, r2 = porteria(G), porteria(H)
        gol(1, G, g1, 1, .7, None, 0, 0)
        gol(2, H, g2, -1, .5, None, 0, 0)
        gol(3, H, g3, 1, 1.5, None, 0, 0)
        sacude(r1, g1 + .05)
        sacude(r2, g2 + .05)
        k1 = sale(e, TUR, salto(G, -5.7, g1 - .28, 1, 1.0), 7, alto=1.85, cara="sorpresa")
        estira(k1, g1 - .28, 1)
        k2 = sale(e, KAH, salto(H, -5.7, g2 - .28, -1, 1.1), 8, alto=1.88, cara="sorpresa")
        estira(k2, g2 - .28, -1)
        # la copa
        C = 4.0
        q = sale(e, NAZ, (C, -1.2, 0), 2, [flequillo], alto=1.82, cara="feliz")
        k = copa_mundo("mundial", (0, 0, -60), 2.3)
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            key(k, f, location=(C, -1.05, 2.42 + .04 * math.sin(6 * t)) if t >= t3 else (0, 0, -60), rotation_euler=(0, 0, .5 * math.sin(2 * t)))
        for t in (t3 - .1, dur):
            brazos_arriba(q, fr(t), 2.75)
        caras(q, (t3, "grito"), (t3 + .8, "feliz"))
        for i, (x, j) in enumerate(((1.2, "ronaldinho_bra"), (-1.2, RIV))):
            bota(sale(e, j, (C + x, -2.0, 0), 20 + i, cara="feliz"), t3, dur, .25)
        confeti_desde((C, .4, 0), 2.8, 3.8, 150, fr(t3), fr(dur) + 20, 21)
        e.cifra(g1, t2 - .03, "1 - 0", "SEMIFINAL, TURQUÍA", "blanco")
        e.cifra(g2, g3 - .03, "1 - 0", "FINAL, ALEMANIA", "blanco")
        e.cifra(g3, t3 - .03, "2 - 0", "FINAL, ALEMANIA", "amarillo")
        e.cifra(t3 + .1, 99, "¡CAMPEÓN!", "DEL MUNDO", "amarillo")
        e.fx("golpe", t0=t3, dur=.35)
        e.planos([toma(0, (A + .9, 4.6, 1.2), (A + .8, 4.3, 1.1), (A, -.6, 1.2), lente=26), toma(tk + .1, (G - .8, 2.2, 1.5), (G - .5, 1.3, 1.5), (G + .3, -6.5, 1.35), lente=27), toma(t2, (H + .8, 2.2, 1.5), (H + .4, .6, 1.5), (H, -6.5, 1.35), lente=27), toma(t3, (C + .5, 4.6, 1.8), (C + .3, 4.1, 1.9), (C, -1.2, 2.05), lente=27), busto(t3 + .9, q, .5, 4.4, 2.15)],
                 latigos=[tk + .1, t2, t3], temblores=[(g1 + .03, 9, .06), (g2 + .03, 7, .05), (g3 + .03, 7, .05)])
        return e

    def s_cierre(sc, dur):
        """Los niños con el mismo corte, sus madres con los brazos en jarras y él, de traje, pidiendo perdón."""
        w = Reloj(N, "cierre")
        t1, t2, t3, t4 = w("perdón") - .1, w("madres") - .15, w("niños") - .1, w("copiaron") - .15
        e = Escena(sc, "cierre", dur, *F, *ETQ)
        degradado(DIA, 1.0)
        suelo((120, 196, 104), -.02)
        caja("acera", (0, .2, -.04), (30, 5, .08), mat("acera", srgb(232, 222, 206), .9))
        for i, c in enumerate(((250, 170, 120), (130, 200, 230), (250, 214, 120), (190, 160, 230), (150, 214, 160))):
            x = -8 + 4 * i
            caja(f"ca{i}", (x, -7.5, 1.6), (3.5, 2.6, 3.2), mat(f"ca{i}", srgb(*c), .8), bisel=.05)
            torno(f"te{i}", [(0, 0), (2.7, 0), (0, 1.5)], mat("teja", srgb(206, 92, 70), .8), 4, (x, -7.5, 3.2)).rotation_euler = (0, 0, PI / 4)
            caja(f"pu{i}", (x - .8, -6.18, .8), (.8, .06, 1.6), mat("puerta", srgb(120, 76, 50), .7), bisel=.03)
            caja(f"ve{i}", (x + .7, -6.18, 1.9), (1.0, .06, .9), mat("vent_c", srgb(190, 232, 255), .2, coat=.8), bisel=.03)
        arboleda("redondo", 7, ((-9, 9), (-4.6, -3.9)), 4, (1.1, 1.6))
        nubes(10, ((-24, 24), (-34, -24), (9, 16)), 4, (255, 255, 255), (1.2, 2.6))
        R = 9.0                                                                     # Ronaldo, en otro tramo de la acera
        p = sale(e, SEN, (R, -.3, 0), 2, alto=1.82, cara="triste")
        for t in (0, dur):
            p.pose(fr(t), shoulders=((-.95, -.42), (-.95, .42)), elbows=(-1.15, -1.15), lean=.1)
        caras(p, (t1, "dolor"), (t1 + .7, "triste"))
        xs = (1.65, .55, -.55, -1.65)
        pieles = (("clara", (250, 250, 250)), ("oscura", (250, 214, 50)), ("media", (120, 200, 250)), ("morena", (250, 150, 90)))
        ninos = [sale(e, (lambda i=i, a=a: jug(f"nino{i}", a[1], "9", "calvo", "negro", a[0], pan=(50, 80, 160))), (x, .35, 0), 30 + i, [flequillo], alto=1.12, cara="feliz") for i, (x, a) in enumerate(zip(xs, pieles))]
        madres = [sale(e, (lambda i=i, a=a: jug(f"madre{i}", ((200, 70, 110), (80, 150, 130), (110, 90, 180), (220, 120, 60))[i], "", "raya", "castano" if i % 2 else "negro", a[0], pan=(70, 74, 104), mel=.5)), (x, -.75, 0), 40 + i, alto=1.7, cara="enfadado") for i, (x, a) in enumerate(zip(xs, pieles))]
        for i, m in enumerate(madres):
            jarras(m, 1)
            jarras(m, fr(dur))
            m.cabeza(fr(.2 * i), 0, -.12)
        for i, c in enumerate(ninos):
            bota(c, t3 + .1 * i, t3 + 1.2, .25)
        caras(ninos[1], (t4, "picaro"))
        e.titulo("PIDIÓ PERDÓN", "POR EL CORTE")
        e.cifra(t1 + .1, t2 - .05, "PERDÓN", "", "blanco")
        e.cifra(t4 + .1, 99, "¿TÚ TE LO HICISTE?", "", "amarillo")
        e.planos([busto(0, p, .5, 4.2), cara(t1, p, -.35, 1.74, 2.9), toma(t2, (.6, 5.6, 1.9), (.4, 5.1, 1.8), (0, -.4, 1.45), lente=26), toma(t3, (1.1, 3.9, 1.0), (.3, 3.5, 1.0), (.2, 0, 1.0), lente=26), cara(t4, ninos[1], .3, 1.02, 2.0)], latigos=[t2, t4])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
