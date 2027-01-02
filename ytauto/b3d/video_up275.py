"""275 «¿A qué portero le metió más goles Messi?»: laguna de noche con farolillos; cada portero va en un barril y cada gol es un
balón que le cae dentro y lo hunde. Guion: guiones/275_victima_de_messi.yaml. Motor: duelo.py.
Neuer 2 (misma noche), Courtois 9 (dos entre las piernas), Casillas 18 (17 con el Madrid y 1 con España), Diego Alves 21 en 17 partidos."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

AMA, NEG, VER, MOR = (226, 168, 20), (44, 46, 60), (70, 160, 40), (120, 50, 190)
XP, XM = 1.25, -1.55                          # portero a la izquierda en cámara; Messi a la derecha
RT = .98                                      # radio del barril
PESO = .034                                   # metros que se hunde por gol
RB = .165
ALP = 8.0                                     # balsa de las escenas con portería (fuera de plano el resto del tiempo)

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes, pelota
    from .famosos import CASILLAS, COURTOIS, CR7, MESSI, NEUER, manga_larga
    from .personaje import HEAD_C, Personaje
    from .video_iberia import fiesta
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza
    from .video_up199 import _mar
    from .video_up201 import numero
    from .video_up274 import salpicon_agua

    def alves(n="alves", tapado=True):
        p = Personaje(n, kit=(255, 110, 30), num="1", pelo="corto", pelo_col=(28, 20, 16), piel=(206, 152, 112), ojos=(54, 36, 22),
                      pantalon=(24, 24, 30), medias=(255, 110, 30), ribete=(24, 24, 30), guantes=True).build()
        manga_larga(p)
        if tapado:
            p.cubo = cubo(p)
        return p

    def cubo(p, n="cubo"):
        """Cubo de lata con «?» que le tapa la cabeza. Devuelve el vacío, colgado del cuello."""
        bpy.context.view_layer.update()
        inv = p.neck.matrix_world.inverted()
        v = _vacio(n, tuple(HEAD_C))
        la, ro = mat("lata", srgb(150, 110, 230), .3, coat=.6), mat("lata2", srgb(255, 200, 50), .3, coat=.6)
        _torno(n + "c", [(.56, -.42), (.47, .5), (0, .52)], la, 40, parent=v)
        for z, r in ((-.42, .575), (.5, .48)):
            _torno(f"{n}r{z}", [(r - .03, z - .04), (r + .03, z - .04), (r + .03, z + .04), (r - .03, z + .04), (r - .03, z - .04)], ro, 40, parent=v)
        t = numero(n + "q", "?", (0, -.55, .02), .62, ro)          # la cara mira a -y
        t.rotation_euler.z += math.pi
        t.parent = v
        v.parent = p.neck
        v.matrix_parent_inverse = inv
        return v

    def farol(n, x, y, z, col, r=.28):
        m = mat(f"farol{col}", srgb(*col), .5, emit=2.4)
        esfera(n, (x, y, z), (r, r, r * 1.15), m, seg=14)
        _cilindro(n + "a", (x, y, z + r * 1.05), (x, y, z + r * 1.3), r * .45, mat("farol_t", srgb(70, 40, 40), .6), None, 10)

    def mundo(dur):
        degradado([(0.0, (20, 60, 90)), (0.5, (70, 120, 170)), (0.56, (60, 70, 160)), (0.72, (36, 32, 110)), (1.0, (14, 12, 60))], .95)
        a = _mar()
        a.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(14, 110, 130), 1)
        _caja("agua", (0, -40, -.2), (300, 260, .2), a)
        rng = random.Random(4)
        # luna
        esfera("luna", (-9, -90, 27), (7.5, 1, 7.5), mat("luna", srgb(255, 244, 206), .6, emit=2.2))
        for i, (x, z, r) in enumerate(((-11, 29, 1.5), (-7, 25, 1.0), (-8, 31, .8))):
            esfera(f"cra{i}", (x, -88.9, z), (r, .2, r), mat("crater", srgb(240, 220, 170), .6, emit=1.5), seg=16)
        es = mat("estrella", srgb(255, 250, 220), .5, emit=5)
        b = esfera("est", (0, 0, -60), (1, 1, 1), es, seg=6)
        for i in range(90):
            s = rng.uniform(.08, .22)
            copia(b, f"es{i}", (rng.uniform(-60, 60), -95, rng.uniform(12, 70)), (s, s, s))
        # montes y selva de la orilla
        mo = [mat(f"monte{i}", srgb(*c), .95) for i, c in enumerate(((30, 70, 110), (24, 90, 100), (40, 60, 120)))]
        for i, (x, y, r, h) in enumerate(((-34, -72, 17, 15), (-12, -80, 15, 11), (14, -76, 16, 17), (38, -70, 18, 13))):
            _torno(f"mt{i}", [(0, -1), (r, -1), (r * .62, h * .5), (r * .25, h * .92), (0, h)], mo[i % 3], 14, (x, y, 0))
        ho = [mat(f"hojas{i}", srgb(*c), .9) for i, c in enumerate(((20, 120, 90), (30, 100, 110), (40, 140, 80)))]
        ba = [esfera(f"ho{i}", (0, 0, -60), (1, 1, 1), h, seg=12) for i, h in enumerate(ho)]
        for i in range(70):
            r = rng.uniform(1.6, 3.4)
            copia(rng.choice(ba), f"sv{i}", (rng.uniform(-40, 40), rng.uniform(-42, -30), r * .5), (r, r, r * 1.1))
        # palafitos con luz
        ma, te, lu = mat("madera_n", srgb(150, 92, 60), .8), mat("paja", srgb(214, 160, 84), .9), mat("ventana", srgb(255, 214, 110), .5, emit=3)
        for i, (x, y) in enumerate(((-7.5, -16), (7.8, -18), (-14, -24), (15, -25), (.5, -25))):
            for s in (-1, 1):
                for q in (-1, 1):
                    _cilindro(f"pf{i}{s}{q}", (x + s * 1.5, y + q * 1.2, -1), (x + s * 1.5, y + q * 1.2, 1.5), .13, ma)
            _caja(f"pp{i}", (x, y, 1.5), (4.2, 3.6, .2), ma, bisel=.04)
            _caja(f"pc{i}", (x, y - .2, 2.7), (3.0, 2.4, 2.3), mat(f"casa_p{i % 3}", srgb(*((220, 90, 80), (60, 150, 170), (240, 170, 60))[i % 3]), .8), bisel=.05)
            _torno(f"pt{i}", [(0, 6.1), (2.7, 3.7), (2.6, 3.6), (0, 5.8)], te, 4, (x, y, 0)).rotation_euler = (0, 0, math.pi / 4)
            for s in (-1, 1):
                _caja(f"pv{i}{s}", (x + s * .75, y + 1.02, 2.8), (.7, .06, .9), lu, bisel=.03)
            farol(f"pfl{i}", x - 1.7, y + 1.7, 2.9, (255, 170, 60))
        # nenúfares con flor
        ne, fl = mat("nenufar", srgb(60, 190, 110), .5, coat=.3), mat("loto", srgb(255, 120, 190), .5, emit=.5)
        for i, (x, y, r) in enumerate(((3.9, 1.3, .8), (-4.3, .9, .9), (.1, -3.0, .9), (3.4, -3.6, 1.1), (-3.6, -4.2, 1.0), (5.8, -1.3, .9), (-6.3, -2.2, 1.1))):
            _torno(f"nf{i}", [(0, .03), (r * .94, .03), (r, .07), (r * .98, .0), (0, 0)], ne, 26, (x, y, 0))
            for k in range(8):
                o = esfera(f"lo{i}{k}", (x + .17 * math.cos(k * .785), y + .17 * math.sin(k * .785), .2), (.17, .075, .05), fl, seg=10)
                o.rotation_euler = (0, -.75, k * .785)
        # farolillos que flotan y guirnalda
        cols = ((255, 120, 50), (255, 200, 60), (255, 80, 130), (90, 220, 200))
        for i in range(16):
            s = 1 if i % 2 else -1
            farol(f"fa{i}", s * rng.uniform(3.2, 9), -4 - i * .9, rng.uniform(3.2, 8.5), cols[i % 4], .34)
        # luciérnagas
        lz = mat("lucier", srgb(220, 255, 120), .5, emit=7)
        for i in range(40):
            x, y, z = rng.uniform(-6, 6), rng.uniform(-7, 1.5), rng.uniform(.5, 5)
            o = esfera(f"lz{i}", (x, y, z), (.032,) * 3, lz, seg=6)
            for f in range(1, fr(dur) + 16, 15):
                key(o, f, location=(x + .5 * math.sin(f * .03 + i), y, z + .35 * math.sin(f * .045 + i * 2)))

    def sitio(k):
        """Hueco del balón k dentro del barril: coronas de 11 alrededor del portero."""
        c, i = divmod(k, 11)
        a = 2 * math.pi * (i * 4 % 11 + .5 * (c % 2)) / 11
        return Vector((.74 * math.cos(a), .74 * math.sin(a), .1 + RB + c * .27))

    def barril(n, x, claves, dur, hunde=None):
        """Barril con balones; se hunde con cada gol. claves = contador; hunde = [(t, metros extra)]."""
        ma, ar = mat("duela", srgb(190, 112, 60), .7), mat("aro_b", srgb(255, 190, 60), .3, coat=.6)
        v = _vacio(f"{n}_v", (x, 0, 0))
        v["fisica"] = True
        _torno(f"{n}_c", [(0, -.5), (RT * .86, -.5), (RT, .1), (RT + .03, .62), (RT - .07, .62), (RT - .08, .1), (0, .1)], ma, 20, parent=v)
        for z, r in ((-.1, RT * .965), (.5, RT + .025)):
            _torno(f"{n}_a{z}", [(r, z - .05), (r + .04, z - .05), (r + .04, z + .05), (r, z + .05)], ar, 40, parent=v)
        hunde = hunde or [(0, 0)]
        z = lambda t: .02 - valor(claves, t) * PESO - valor(hunde, t)
        for f in range(1, fr(dur) + 8, 2):
            t = (f - 1) / FPS
            key(v, f, location=(x, 0, z(t) + .035 * math.sin(t * 2.4 + x)), rotation_euler=(.03 * math.sin(t * 2.0), .035 * math.sin(t * 2.6 + 1), 0))
        ini, fin = int(round(valor(claves, 0))), int(round(max(c for _, c in claves)))
        rng = random.Random(fin + int(x * 7))
        for k in range(fin):
            b = pelota(f"{n}_b{k}", RB)
            b.parent = v
            d = sitio(k)
            b.location = d
            b.rotation_euler = [rng.uniform(0, 6) for _ in range(3)]
            if k >= ini:
                f = 1
                while valor(claves, (f - 1) / FPS) < k + .6 and f < fr(dur) + 10:
                    f += 1
                a = Vector((XM - x + .5, .55, .95)) + Vector((0, 0, -z((f - 1) / FPS)))     # sale del pie de Messi
                key(b, f - 13, scale=(.001,) * 3, location=a)
                key(b, f - 12, scale=(RB,) * 3)
                for q in range(0, 13, 2):
                    u = q / 12
                    key(b, f - 12 + q, location=a.lerp(d, u) + Vector((0, 0, 7.6 * u * (1 - u))), rotation_euler=(u * 7 + k, u * 5, 0))
                key(b, f + 2, location=d + Vector((0, 0, .07)))
                key(b, f + 4, location=d)
        return v, lambda t: Vector((x, 0, z(t) + .1))

    def muelle(x):
        ma = mat("tabla_m", srgb(176, 110, 70), .8)
        for k in range(7):
            _caja(f"mu{k}", (x, -.9 + k * .3, .5), (1.9, .27, .12), ma, bisel=.03)
        for s in (-1, 1):
            for q in (-.8, .8):
                _cilindro(f"mp{s}{q}", (x + s * .8, q, -1), (x + s * .8, q, .75), .12, ma)
            farol(f"mf{s}", x + s * .82, -.85, 1.0, (255, 170, 60), .2)

    def balsa(x):
        """Balsa con portería para las escenas de paradas y de tiro entre las piernas."""
        ma, bl, re = mat("tronco_b", srgb(170, 104, 62), .8), mat("poste", srgb(250, 250, 252), .3, coat=.5), mat("red_n", srgb(230, 240, 250), .7)
        for k in range(9):
            _cilindro(f"bt{k}", (x - 2.2 + k * .55, -1.9, .0), (x - 2.2 + k * .55, 2.1, .0), .28, ma)
        for s in (-1, 1):
            _cilindro(f"bp{s}", (x + s * 1.7, -.7, .2), (x + s * 1.7, -.7, 2.6), .07, bl)
        _cilindro("bl", (x - 1.7, -.7, 2.6), (x + 1.7, -.7, 2.6), .07, bl)
        for k in range(13):
            q = x - 1.7 + k * 3.4 / 12
            _cilindro(f"br{k}", (q, -.7, 2.6), (q, -1.6, .28), .01, re, None, 6)
        for k in range(9):
            z = .28 + k * .28
            y = -1.6 + .9 * (z - .28) / 2.32
            _cilindro(f"bh{k}", (x - 1.7, y, z), (x + 1.7, y, z), .01, re, None, 6)

    def montar(sc, nombre, dur, cs=None, off=(99, 99, 99)):
        e = Escena(sc, nombre, dur, MOR, MOR, "A", "B")
        e.meta["contadores"] = None
        mundo(dur)
        if cs:
            e.contadores([(n, c, col, o) for (n, c, col), o in zip(cs, off)])
        return e

    def pon(f, h, loc, yaw, dur, sem, padre=None):
        p = _alto(f(), h)
        if padre is not None:
            p.root.parent = padre
        p.root["fisica"] = True
        p.place(loc, yaw, 1)
        p.reposo(1)
        p.base, p.yaw = loc, yaw
        vida(p, dur, sem)
        return p

    def messi(e, dur):
        muelle(XM)
        p = pon(MESSI, 1.7, (XM, 0, .56), 2.35, dur, 5)
        e.sm = lambda t: Vector((XM, 0, .56))
        return p

    def chuta(p, t0, t1, n):
        for i in range(n):
            f = fr(t0 + (t1 - t0) * i / max(1, n - 1))
            p.pose(f - 4, hips=(0, .7), knees=(.2, 1.0), shoulders=((-.3, 1.0), (-.3, -1.0)), elbows=(-.4, -.4), lean=.12)
            p.pose(f, hips=(.1, -1.15), knees=(.12, .12), shoulders=((-.5, 1.2), (-.5, -1.2)), elbows=(-.4, -.4), lean=-.08)
        p.reposo(fr(t1) + 9)

    # --- tomas
    def pp(t, s, lado=.35, sube=0.0, d=3.9):
        return dict(t=t, sigue=s, de=((lado, d, 1.75), (lado * .5, d - .4, 1.7)), mira=((0, 0, 1.5 + sube), (0, 0, 1.54 + sube)), lente=38)

    def medio(t, s, lado=.9, d=5.6):
        return dict(t=t, sigue=s, de=((lado, d, 1.9), (lado * .4, d - .6, 1.8)), mira=((0, 0, 1.0), (0, 0, 1.02)), lente=29)

    def picado(t, s, lado=.9):
        return dict(t=t, sigue=s, de=((lado, 3.5, 4.5), (lado * .6, 3.1, 4.3)), mira=((0, .1, .6), (0, .1, .6)), lente=27)

    def bajo(t, s, lado=-.9):
        return dict(t=t, sigue=s, de=((lado, 4.3, .55), (lado * .7, 3.9, .6)), mira=((0, 0, 1.2), (0, 0, 1.25)), lente=27)

    def pareja(t, d=7.0, lado=.3):
        c = Vector(((XP + XM) / 2, 0, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, 2.1), (-lado, d - .6, 1.9)), mira=((0, 0, 1.35), (0, 0, 1.35)), lente=27)

    def fijo(x, y=0, z=0.0):
        c = Vector((x, y, z))
        return lambda t: c

    def fila(e, dur, cl):
        """Los tres famosos en sus barriles, en fila."""
        ps = []
        for i, (f, x, h, n) in enumerate(((NEUER, 2.35, 1.82, cl[0]), (COURTOIS, 0, 1.9, cl[1]), (CASILLAS, -2.35, 1.76, cl[2]))):
            v, s = barril(f"f{i}", x, [(0, n)], dur)
            p = pon(f, h, (0, 0, .1), math.pi, dur, 7 * i + 2, v)
            p.s, p.v = s, v
            ps.append(p)
        return ps

    def s_gancho(sc, dur):
        """portero .43 · Messi 1,89 · Neuer 2,47 · Courtois 3,09 · Casillas 3,91."""
        e = montar(sc, "gancho", dur)
        a, b, c = fila(e, dur, (4, 4, 4))
        for i in range(14):                                         # le llueven balones a los tres, a los lados de sus barriles
            x = (2.35, 0, -2.35)[i % 3] + (1.18 if i % 2 else -1.18)
            o = pelota(f"ll{i}", .17)
            t = .0 + i * .15
            key(o, fr(t) - 1, location=(x, .5, 9))
            for k in range(0, 15, 2):
                key(o, fr(t) + k, location=(x, .5, 6.2 - 6.2 * (k / 14) ** 2), rotation_euler=(k * .4, i, 0))
            key(o, fr(t) + 15, location=(x, .5, -3))
            salpicon_agua(t + .47, x, .5, 300 + i, 6)
        a.expresion(1, "sorpresa")
        b.expresion(1, "grito")
        c.expresion(1, "sorpresa")
        manos_cabeza(a, 1)
        manos_cabeza(c, 1)
        brazos_arriba(b, 1, 1.6)
        for p, t in ((a, 2.4), (b, 3.05), (c, 3.8)):
            jarras(p, fr(t))
            p.expresion(fr(t), "picaro")
        e.titulo("¿A QUIÉN LE METIÓ", "MÁS GOLES MESSI?")
        e.chapa(2.47, 3.05, "NEUER", a.root, 2.4, AMA)
        e.chapa(3.09, 3.85, "COURTOIS", b.root, 2.4, NEG)
        e.chapa(3.9, 9, "CASILLAS", c.root, 2.4, VER)
        e.fx("golpe", t0=0, dur=.35)
        g = fijo(0)
        e.planos([dict(t=0, sigue=g, de=((.5, 8.6, 2.2), (.1, 7.8, 2.0)), mira=((0, 0, 1.25), (0, 0, 1.2)), lente=27), picado(1.2, b.s), pp(2.42, a.s, .3, .2), pp(3.04, b.s, -.3, .2), pp(3.84, c.s, .3, .2)],
                 latigos=[2.42, 3.04, 3.84], temblores=[(0, 8, .05)])
        return e

    def uno(sc, nombre, dur, f, h, cs, claves, off=(99,) * 3):
        e = montar(sc, nombre, dur, cs, off)
        v, s = barril("u", XP, claves, dur)
        p = pon(f, h, (0, 0, .1), math.pi, dur, 9, v)
        p.s, p.v = s, v
        return e, p, messi(e, dur)

    NE, CO, CA = ("NEUER", [(0, 2)], AMA), ("COURTOIS", [(0, 9)], NEG), ("CASILLAS", [(0, 18)], VER)
    CERO = [(0, 0)]

    def s_neuer(sc, dur):
        """dos .55 · misma noche 1,83."""
        c = [(0, 0), (.45, 0), (.6, 1), (.9, 1), (1.05, 2)]
        e, p, m = uno(sc, "neuer", dur, NEUER, 1.82, [("NEUER", c, AMA), ("COURTOIS", CERO, NEG), ("CASILLAS", CERO, VER)], c)
        p.expresion(1, "picaro")
        jarras(p, 1)
        p.expresion(fr(.6), "sorpresa")
        p.expresion(fr(1.5), "enfadado")
        m.expresion(1, "grito")
        chuta(m, .15, .6, 2)
        m.expresion(fr(1.1), "feliz")
        e.cifra(.55, 1.6, "2", "GOLES A NEUER", "amarillo", y=1110)
        e.cifra(1.65, 9, "LA MISMA NOCHE", "", "blanco", y=1130)
        e.planos([pareja(0), pp(.55, p.s, .3, .15), medio(1.55, p.s, -.9)], latigos=[0], temblores=[(.58, 7, .04), (1.03, 7, .04)])
        return e

    def s_courtois(sc, dur):
        """9 .73 · dos 1,45 · entre las piernas 1,97-2,33."""
        c = [(0, 0), (.25, 0), (1.15, 9)]
        e, p, m = uno(sc, "courtois", dur, COURTOIS, 1.9, [NE, ("COURTOIS", c, NEG), ("CASILLAS", CERO, VER)], c)
        p.expresion(1, "enfadado")
        p.expresion(fr(.5), "sorpresa")
        manos_cabeza(p, fr(.7))
        m.expresion(1, "grito")
        chuta(m, .1, 1.0, 4)
        balsa(ALP)
        q = pon(lambda: COURTOIS("cou2"), 1.9, (ALP, 0, .28), math.pi, dur, 4)
        q.expresion(1, "enfadado")
        q.expresion(fr(1.9), "sorpresa")
        q.pose(1, hips=(-.2, -.2), knees=(.35, .35), shoulders=((-.3, 1.3), (-.3, -1.3)), elbows=(-.4, -.4), pelvis_z=-.05)
        q.cabeza(fr(1.75), 0, 0)
        q.cabeza(fr(1.95), 0, -.35)
        for i, t in enumerate((1.45, 2.05)):
            b = pelota(f"cano{i}", .1)
            key(b, fr(t) - 1, location=(0, 0, -40))
            for k in range(0, 23, 2):
                u = k / 22
                key(b, fr(t) + k, location=(ALP, 5.5 - 6.7 * u, .39), rotation_euler=(k * .9, 0, 0))
        e.cifra(.72, 1.4, "9", "GOLES A COURTOIS", "blanco", y=1110)
        e.cifra(1.92, 9, "2 DE CAÑO", "", "amarillo", y=1190)
        s = fijo(ALP, 0, .28)
        e.planos([pareja(0), picado(.68, p.s), dict(t=1.42, sigue=s, de=((.5, 4.9, .55), (.3, 4.3, .5)), mira=((0, 0, .95), (0, 0, .9)), lente=29)],
                 latigos=[0], temblores=[(.4, 22, .025), (1.8, 7, .04), (2.3, 7, .04)])
        return e

    def s_casillas(sc, dur):
        """18 .63 · el doble 1,99."""
        c = [(0, 0), (.15, 0), (1.5, 18)]
        e, p, m = uno(sc, "casillas", dur, CASILLAS, 1.76, [NE, CO, ("CASILLAS", c, VER)], c)
        p.expresion(1, "sorpresa")
        brazos_arriba(p, fr(.3), 1.5)
        manos_cabeza(p, fr(1.4))
        p.expresion(fr(1.9), "triste")
        m.expresion(1, "grito")
        chuta(m, .05, 1.35, 5)
        fiesta(m, fr(1.6), fr(dur) + 6, m.base, m.yaw, .18)
        e.cifra(.6, 1.9, "{}", "GOLES A CASILLAS", "verde", [(.6, 0), (1.5, 18)], y=1110)
        e.cifra(1.98, 9, "¡EL DOBLE!", "", "amarillo", y=1130)
        e.planos([pp(0, p.s, .3, .15), pareja(.5), picado(1.2, p.s, -.9), pp(1.9, p.s, -.3, .15)], latigos=[0], temblores=[(.4, 30, .025), (1.99, 7, .04)])
        return e

    def s_raro(sc, dur):
        """raro 1,09 · más sufrió 1,95 · rey 2,63 · penaltis 2,99 · tres 4,09 · Cristiano 4,49 · uno 5,29 a Messi 5,53."""
        e = montar(sc, "raro", dur, [CO, CA, ("¿?", [(0, -1)], MOR)])
        balsa(ALP)
        p = pon(alves, 1.78, (ALP, 0, .28), math.pi, dur, 4)
        p.pose(1, hips=(-.3, -.3), knees=(.6, .6), shoulders=((-.5, .9), (-.5, -.9)), elbows=(-.6, -.6), pelvis_z=-.06)
        jarras(p, fr(1.2))
        z = .28
        fp = lambda t: p.pose(fr(t) - 8, hips=(-.35, -.35), knees=(.7, .7), shoulders=((-.5, .9), (-.5, -.9)), elbows=(-.6, -.6), pelvis_z=-.08)
        for i, (t, s) in enumerate(((2.9, 1), (3.6, -1), (4.15, 1), (5.15, -1))):      # paradas con la mano
            fp(t)
            dx = s * .55
            key(p.root, fr(t) - 7, location=(ALP, 0, z))
            key(p.root, fr(t), location=(ALP + dx, 0, z + .28))
            key(p.root, fr(t) + 5, location=(ALP + dx * .6, 0, z))
            key(p.root, fr(t) + 9, location=(ALP, 0, z))
            p.pose(fr(t), hips=(.1, .1), knees=(.2, .2), shoulders=((-1.5, 1.9), (-1.5, -1.9)) if i % 2 else ((-1.5, 1.9), (-1.5, -1.9)), elbows=(-.15, -.15))
            b = pelota(f"pen{i}", .17)
            f = fr(t)
            dz = Vector((ALP + s * 1.15, .95, z + 1.6))
            key(b, f - 13, location=(0, 0, -40))
            for k in range(0, 13, 2):
                key(b, f - 12 + k, location=Vector((ALP - s * .5, 7.5, .4)).lerp(dz, k / 12), rotation_euler=(-k * .6, 0, 0))
            for k in range(2, 17, 2):
                key(b, f + k, location=dz + Vector((s * .17 * k, .2 * k, .12 * k - .012 * k * k)), rotation_euler=(k * .5, k * .2, 0))
            key(b, f + 17, location=(0, 0, -40))
        # Cristiano y Messi, desesperados, en el muelle
        c = pon(CR7, 1.8, (XM, 0, .56), math.pi, dur, 12)
        muelle(XM)
        muelle_b = XM + 2.6
        for k in range(7):
            _caja(f"m2{k}", (muelle_b, -.9 + k * .3, .5), (1.9, .27, .12), mat("tabla_m", srgb(176, 110, 70), .8), bisel=.03)
        m = pon(MESSI, 1.7, (muelle_b, 0, .56), math.pi, dur, 15)
        for q in (c, m):
            q.expresion(1, "sorpresa")
            manos_cabeza(q, 1)
        c.expresion(fr(4.6), "enfadado")
        e.cifra(1.95, 2.55, "EL QUE MÁS SUFRIÓ", "", "blanco", y=1130)
        e.cifra(2.62, 4.0, "REY", "DE LOS PENALTIS", "amarillo", y=1110)
        e.cifra(4.07, 5.2, "3", "PARADOS A CRISTIANO", "rojo", y=1110)
        e.cifra(5.27, 9, "1", "PARADO A MESSI", "celeste", y=1110)
        e.fx("golpe", t0=1.05, dur=.3)
        s = fijo(ALP, 0, z)
        e.planos([dict(t=0, sigue=s, de=((.35, 4.4, 1.8), (.12, 3.1, 1.75)), mira=((0, 0, 1.55), (0, 0, 1.62)), lente=40), bajo(1.05, s), medio(2.5, s, .7, 6.0), bajo(3.4, s, .9),
                  pp(4.42, fijo(XM, 0, .56), .3), medio(5.0, s, -.6, 5.8), pp(5.42, fijo(muelle_b, 0, .56), -.3)],
                 latigos=[1.05, 4.42], temblores=[(2.9, 7, .05), (3.6, 7, .05), (4.15, 7, .05), (5.15, 7, .05)])
        return e

    def s_cuenta(sc, dur):
        """21 1,07 · en 1,77 · 17 2,27 · partidos 2,75."""
        c = [(0, 0), (.2, 0), (1.9, 21)]
        e, p, m = uno(sc, "cuenta", dur, alves, 1.78, [CO, CA, ("¿?", c, MOR)], c)
        brazos_arriba(p, fr(.4), 1.4)
        manos_cabeza(p, fr(1.5))
        jarras(p, fr(2.3))
        m.expresion(1, "picaro")
        m.expresion(fr(.3), "grito")
        chuta(m, .1, 1.75, 6)
        m.expresion(fr(2.1), "feliz")
        fiesta(m, fr(2.1), fr(dur) + 6, m.base, m.yaw, .18)
        e.cifra(1.05, 2.15, "{}", "GOLES", "amarillo", [(1.05, 11), (1.9, 21)], y=1110)
        e.cifra(2.25, 9, "17", "PARTIDOS", "blanco", y=1110)
        e.planos([pp(0, e.sm, -.3), pareja(.42), picado(1.15, p.s), medio(1.85, p.s, -.9, 4.9), pp(2.22, p.s, .3, .1), pareja(2.9, 6.6)], latigos=[.42], temblores=[(.4, 40, .025), (2.27, 7, .04)])
        return e

    def s_cierre(sc, dur):
        """víctima .29 · Diego Alves 1,29 · más de un gol 2,57 · por partido 3,05. Vuela el cubo y el barril se va a pique."""
        cl = [(0, 21)]
        e = montar(sc, "cierre", dur, [CO, CA, ("DIEGO ALVES", [(0, 21)], MOR)])
        v, s = barril("u", XP, cl, dur, [(0, 0), (2.5, 0), (3.1, .62)])
        p = pon(alves, 1.78, (0, 0, .1), math.pi, dur, 9, v)
        p.s = s
        m = messi(e, dur)
        cu = p.cubo
        z0 = cu.location.copy()
        for f, dz, dx, g in ((fr(1.2), 0, 0, 0), (fr(1.28), .5, .1, .3), (fr(1.45), 1.7, .7, 1.6), (fr(1.7), 3.0, 2.0, 4), (fr(2.0), 3.4, 4.0, 7), (fr(2.2), 2.5, 6.5, 9)):
            key(cu, f, location=z0 + Vector((dx, 0, dz)), rotation_euler=(0, g, 0))
        for f in range(1, fr(1.2), 2):
            key(cu, f, rotation_euler=(0, .06 * math.sin(f * 1.3), 0), location=z0)
        p.expresion(1, "sorpresa")
        p.expresion(fr(1.9), "triste")
        p.expresion(fr(2.6), "sorpresa")
        brazos_arriba(p, fr(1.3), 1.5)
        manos_cabeza(p, fr(1.9))
        brazos_arriba(p, fr(2.8), 1.7)
        m.expresion(1, "picaro")
        m.expresion(fr(1.3), "grito")
        fiesta(m, fr(1.4), fr(dur) + 6, m.base, m.yaw, .2)
        salpicon_agua(2.75, XP, 0, 77, 30)
        confeti_desde((XM, .6, .6), 2.7, 4.3, 140, fr(1.3), fr(dur) + 20, 21)
        e.chapa(.25, 1.1, "¿SU VÍCTIMA FAVORITA?", p.root, 2.75, MOR)
        e.cifra(1.28, 2.5, "¡DIEGO ALVES!", "", "amarillo", y=1130)
        e.cifra(2.56, 9, "21 EN 17", "MÁS DE UN GOL POR PARTIDO", "amarillo", y=1110)
        e.fx("golpe", t0=1.27, dur=.35)
        e.planos([dict(t=0, sigue=s, de=((.3, 4.7, 1.8), (.12, 3.9, 1.75)), mira=((0, 0, 1.5), (0, 0, 1.55)), lente=36), medio(1.2, s, -.6, 5.2), pp(1.85, s, .3, .1), pareja(2.5, 6.8), pp(3.35, e.sm, -.3)],
                 latigos=[3.35], temblores=[(.1, 32, .02), (1.27, 9, .06), (2.7, 9, .05)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
