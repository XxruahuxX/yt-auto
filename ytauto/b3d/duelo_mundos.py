"""Las siete pruebas de los duelos 231-251. Cada función monta el escenario de una escena y devuelve un objeto con la Escena
de duelo.py (`.e`) y lo que hace falta para colocar jugadores: balanza, cuerda, tubos, agua, cohetes, nieve y puente."""
from __future__ import annotations

import math
import random

from .duelo import FPS, bpy, fr, valor
from .duelo_kit import PI

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes, pelota
    from .manos import agarra
    from .duelo_kit import (_torno, agita, arboleda, banderines, cartel, copa_mundo, corre, grada, humo, lamina, montes, numero, pon, salpica, suelo)

    DIA = [(0.0, (150, 206, 250)), (0.5, (222, 242, 255)), (0.6, (150, 210, 252)), (1.0, (40, 120, 226))]
    TARDE = [(0.0, (120, 160, 220)), (0.44, (255, 214, 170)), (0.52, (255, 190, 140)), (0.64, (232, 150, 160)), (1.0, (92, 96, 190))]
    NOCHE = [(0.0, (20, 26, 70)), (0.5, (62, 70, 150)), (0.62, (34, 40, 110)), (1.0, (10, 12, 44))]
    FRIO = [(0.0, (190, 220, 245)), (0.5, (232, 244, 255)), (0.62, (172, 212, 246)), (1.0, (84, 150, 226))]
    ROSA = [(0.0, (160, 190, 250)), (0.5, (255, 226, 236)), (0.6, (250, 190, 216)), (1.0, (130, 150, 240))]

    class M:
        """Bolsa de cosas del escenario."""

        def __init__(self, **k):
            self.__dict__.update(k)

    def metal(n, col, r=.25):
        m = mat(n, srgb(*col), r, coat=.3)
        m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .85
        return m

    def cristal(n="cristal_t", col=(214, 238, 255), a=.09):
        m = mat(n, srgb(*col), .06, coat=.9)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a
        return m

    # ================================================================== 1. balanza
    def balanza(sc, nombre, dur, giro, etq, fondos, tema="templo", col=(190, 34, 60), cielo=None):
        """giro: claves [(t, radianes)]; positivo, baja el plato de +x (izquierda de la pantalla)."""
        e = Escena(sc, nombre, dur, fondos[0], fondos[1], *etq)
        L, H, HANG, R = 2.35, 5.0, 3.5, 1.42
        oro, os_ = metal("oro_b", (250, 190, 60)), mat("cadena", srgb(210, 160, 60), .4, coat=.4)
        degradado(cielo or DIA, 1.0)
        # suelo y fondo
        if tema == "templo":
            a, b = mat("los_a", srgb(244, 236, 222), .35, coat=.4), mat("los_b", srgb(*col), .35, coat=.4)
            for i in range(-6, 7):
                for j in range(-6, 5):
                    _caja(f"lo{i}{j}", (i * 1.5, j * 1.5, -.06), (1.48, 1.48, .12), a if (i + j) % 2 else b)
            ma, te = mat("marmol", srgb(250, 246, 238), .4, coat=.3), mat("tela", srgb(*col), .8, sheen=.4)
            for i in range(-4, 5):
                x = i * 2.35 + (0 if i else 0)
                _torno(f"co{i}", [(0, 0), (.62, 0), (.62, .3), (.44, .4), (.36, .6), (.33, 6.6), (.44, 6.8), (.62, 7.0), (.62, 7.3), (0, 7.3)], ma, 24, (x, -6.4, 0))
                if i < 4:
                    o = _caja(f"te{i}", (x + 1.17, -6.9, 4.6), (1.3, .08, 4.2), te, bisel=.02)
                    numero(f"tb{i}", "★", (x + 1.17, -6.82, 5.0), .6, oro)
            _caja("friso", (0, -6.4, 7.7), (22, 1.3, .8), ma, bisel=.05)
            _torno("fr_t", [(0, 0), (11, 0), (0, 3.2)], ma, 4, (0, -6.6, 8.1)).scale = (1, .12, 1)
            montes((120, 190, 140), -40, 8, (5, 9))
            suelo((150, 206, 130), -.14)
        else:
            suelo((112, 190, 92), -.02)
            e.luego.append(lambda: grada(dur, -6.8, 5, 13))
            banderines(-6.0, 6.6, ((250, 210, 50), col, (250, 250, 250), (40, 130, 220)))
            montes((110, 176, 130), -40, 8, (6, 10))
            _torno("tarima", [(0, 0), (4.6, 0), (4.6, .14), (4.4, .18), (0, .18)], mat("tarima", srgb(236, 224, 206), .6), 48, (0, 0, 0))
        nubes(12, ((-24, 24), (-34, -24), (8, 18)), 4, (255, 255, 255), (1.2, 2.6))
        # la balanza
        _torno("pie", [(0, 0), (1.05, 0), (1.05, .16), (.7, .26), (.26, .5), (.15, .9), (.13, H - .4), (.24, H - .2), (.24, H + .1), (0, H + .3)], oro, 36, (0, -1.35, 0))
        esfera("bola_p", (0, -1.35, H + .5), (.26,) * 3, oro)
        viga = _vacio("viga", (0, -1.05, H))
        _cilindro("vg", (-L, 0, 0), (L, 0, 0), .1, oro, viga, 16)
        for s in (-1, 1):
            esfera(f"vb{s}", (s * L, 0, 0), (.17,) * 3, oro, viga)
        _cilindro("aguja", (0, .1, 0), (0, .1, -.9), .05, mat("aguja", srgb(220, 30, 40), .4), viga, 10)
        pl = {}
        for s, n in ((1, "a"), (-1, "b")):
            v = pl[n] = _vacio(f"plato_{n}", (s * L, 0, H - HANG))
            _torno(f"pl{n}", [(0, -.16), (R * .7, -.14), (R, 0), (R + .05, .08), (R - .05, .08), (R * .68, -.04), (0, -.05)], oro, 48, (0, 0, 0), v)
            for k in range(3):
                g = PI / 2 + 2 * PI * k / 3 + PI                                    # una cadena detrás y dos a los lados: la cara queda libre
                _cilindro(f"cd{n}{k}", (R * math.cos(g), R * math.sin(g), .05), (0, -1.05, HANG - .1), .028, os_, v, 8)

        def z(t):
            return valor(giro, t) + .02 * math.sin(t * 5.2) * math.exp(-((t * .7) % 3))

        def en(n):
            s = 1 if n == "a" else -1
            return lambda t: Vector((s * L * math.cos(z(t)), 0, H - HANG - s * L * math.sin(z(t))))
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            key(viga, f, rotation_euler=(0, z(t), 0))
            for n in "ab":
                key(pl[n], f, location=en(n)(t))
        m = M(e=e, pl=pl, en=en, H=H, R=R)

        def sube(quien, n, dx, sem, t0=-1.0, t1=99.0, dy=.1, salta=True, **k):
            """Jugador en el plato n; si aparece a mitad de escena, cae desde arriba."""
            b = en(n)

            def pos(t):
                p = b(t) + Vector((dx, dy, .0))
                if salta and t0 > 0 and t0 <= t < t0 + .34:
                    p.z += 3.6 * (1 - ((t - t0) / .34) ** 2)
                return p
            return pon(e, quien, pos, dur, sem, t0, t1, **k)
        m.sube = sube

        def carga(n, cuantas, t0, t1, tipo="tarjeta", semilla=1, hay=0):
            """Caen `cuantas` tarjetas, balones o copas en el plato n entre t0 y t1 (t1 <= 0: ya estaban). hay: sitio ya ocupado."""
            rng = random.Random(semilla)
            r = pl[n]
            for i in range(cuantas):
                j = i + hay
                if tipo == "tarjeta":
                    o = _caja(f"tj{n}{j}", (0, 0, -60), (.24, .34, .035), mat("roja", srgb(232, 22, 40), .4, coat=.5), r, bisel=.01)
                    g = PI / 2 + (-1.15, -.58, 0, .58, 1.15)[j % 5]
                    d = Vector((math.cos(g) * 1.12, math.sin(g) * 1.12, .07 + .045 * (j // 5)))
                    gz = g + PI / 2 + rng.uniform(-.25, .25)
                elif tipo == "balon":
                    o = pelota(f"bl{n}{j}", .17)
                    o.parent = r
                    g = PI / 2 + (j % 7 - 3) * .37
                    d = Vector((math.cos(g) * 1.12, math.sin(g) * 1.12, .2 + .28 * (j // 7)))
                    gz = rng.uniform(0, 6)
                else:
                    o = copa_mundo(f"cp{n}{j}", (0, 0, -60), 1.9)
                    o.parent = r
                    g = PI / 2 + (j - 2) * .42
                    d, gz = Vector((math.cos(g) * 1.05, math.sin(g) * 1.05, .08)), 0
                o["fisica"] = True
                if t1 <= 0:
                    o.location, o.rotation_euler = d, (0, 0, gz)
                    continue
                t = t0 + (t1 - t0) * i / max(1, cuantas - 1)
                key(o, 1, location=d + Vector((0, 0, 60)))
                key(o, fr(t) - 1, location=d + Vector((0, 0, 60)))
                for k in range(0, 10, 3):
                    u = k / 9
                    key(o, fr(t) + k, location=d + Vector((0, .2 * (1 - u), 4.2 * (1 - u * u))), rotation_euler=(3 * (1 - u), 2 * (1 - u), gz))
        m.carga = carga
        return m

    # ================================================================== 2. tira y afloja
    def cuerda(sc, nombre, dur, dx, etq, fondos, tema="barro", cielo=None, rompe=99.0):
        """rompe: segundo en que se parte la cuerda y los dos equipos acaban sentados. dx: claves [(t, metros)] de la cuerda; positivo, gana el equipo de +x (izquierda de la pantalla)."""
        e = Escena(sc, nombre, dur, fondos[0], fondos[1], *etq)
        P, ZC = 1.05, 1.2
        ti = dict(barro=((112, 190, 92), (104, 66, 40), DIA), tiburones=((232, 190, 116), (28, 150, 214), DIA),
                  pintura=((96, 176, 120), (236, 60, 150), TARDE))[tema]
        degradado(cielo or ti[2], 1.0)
        su, li, bo = mat("prado", srgb(*ti[0]), .95), mat("liq", srgb(*ti[1]), .18, coat=.7), mat("borde", srgb(250, 246, 238), .5)
        for x0, x1, y0, y1 in ((-80, -P, -60, 60), (P, 80, -60, 60), (-P, P, -60, -1.7), (-P, P, 1.7, 60)):
            _caja(f"su{x0}{y0}", ((x0 + x1) / 2, (y0 + y1) / 2, -.6), (x1 - x0, y1 - y0, 1.2), su)
        if tema == "tiburones":
            lamina(-.22, ti[1], (2 * P, 3.4), nombre="foso", fuerza=.7)
            gr = mat("tiburon", srgb(96, 116, 140), .4, coat=.4)
            for i in range(3):
                a = _torno(f"ale{i}", [(.22, 0), (.0, .52)], gr, 3, (0, 0, -.2))
                a.scale = (1, .28, 1)
                for f in range(1, fr(dur) + 6, 3):
                    u = f * .045 + i * 2.1
                    key(a, f, location=(.6 * math.cos(u), 1.0 * math.sin(u), -.24 + .05 * math.sin(u * 3)), rotation_euler=(0, 0, u + PI / 2))
        else:
            _caja("foso", (0, 0, -.5), (2 * P, 3.4, .6), li)
            rng = random.Random(4)
            for i in range(9):
                o = esfera(f"pompa{i}", (rng.uniform(-.8, .8), rng.uniform(-1.3, 1.4), -.2), (.1,) * 3, li, seg=14)
                f = rng.randrange(1, 20)
                while f < fr(dur) + 10:
                    r = rng.uniform(.08, .2)
                    key(o, f, scale=(.01,) * 3)
                    key(o, f + 9, scale=(r, r, r * .7))
                    key(o, f + 11, scale=(.01,) * 3)
                    f += rng.randrange(16, 34)
        for s in (-1, 1):
            _caja(f"bx{s}", (s * (P + .07), 0, .03), (.16, 3.72, .14), bo, bisel=.04)
            _caja(f"by{s}", (0, s * 1.78, .03), (2 * P + .3, .16, .14), bo, bisel=.04)
        if tema == "tiburones":
            arboleda("palma", 9, ((-13, 13), (-11, -5)), 3, (1.5, 2.3))
            lamina(.02, (40, 170, 224), (120, 60), -46, "mar")
            montes((90, 170, 120), -58, 6, (5, 11), semilla=7)
        else:
            e.luego.append(lambda: grada(dur, -4.6, 5, 8))
            banderines(-3.9, 5.4, ((250, 210, 50), (230, 40, 60), (250, 250, 250), (40, 130, 220)))
            arboleda("redondo", 12, ((-26, 26), (-20, -13)), 3, (1.8, 2.8))
            montes((120, 180, 140), -44, 8, (6, 11))
        nubes(12, ((-24, 24), (-36, -26), (8, 17)), 4, (255, 255, 255), (1.2, 2.6))
        # cuerda con el pañuelo en el centro; dos mitades, por si se rompe
        cu = {s: _vacio(f"cuerda{s}", (0, .36, 0)) for s in (-1, 1)}
        pa = _vacio("cuerda0", (0, .36, 0))
        c1, c2 = mat("soga", srgb(222, 178, 110), .9), mat("soga2", srgb(188, 138, 76), .9)
        for i in range(70):
            x0 = -10.5 + i * .3
            _cilindro(f"sg{i}", (x0, 0, ZC), (x0 + .3, 0, ZC), .042 if i % 2 else .046, c1 if i % 2 else c2, cu[1 if i >= 35 else -1], 8)
        _caja("panuelo", (0, .03, ZC - .24), (.2, .03, .42), mat("panuelo", srgb(232, 24, 44), .7), pa, bisel=.01)
        esfera("nudo", (0, 0, ZC), (.085,) * 3, mat("panuelo", srgb(232, 24, 44), .7), pa, 12)

        def x(t):
            return valor(dx, min(t, rompe)) + .035 * math.sin(min(t, rompe) * 9.4)

        def suelta(t):
            return 0.0 if t < rompe else 1.0 - math.exp(-(t - rompe) * 6)
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            for s in (-1, 1):
                key(cu[s], f, location=(x(t) + s * .75 * suelta(t), .36, -(ZC - .06) * min(1, max(0, t - rompe) / .3) ** 2))
            key(pa, f, location=(x(t), .36, -max(0, t - rompe) ** 2 * 9))
        m = M(e=e, x=x, P=P)

        def tira(quien, lado, i, sem, t0=-1.0, t1=99.0, sep=1.16, x0=1.75, **k):
            """Jugador número i (0 = el más cercano al foso) del equipo lado (1 = izquierda de la pantalla)."""
            b = lado * (x0 + i * sep)

            def pos(t):
                p = Vector((b + x(t) + lado * .4 * suelta(t), .03, 0))
                h = max(0.0, min(1.0, (P + .12 - abs(p.x)) / .35))
                p.z = -.4 * h * h * (3 - 2 * h)
                if t0 > 0 and t0 <= t < t0 + .34:
                    p.z += 3.2 * (1 - ((t - t0) / .34) ** 2)
                return p
            p = pon(e, quien, pos, dur, sem, t0, t1, giro=-lado * 2.65, **k)
            f, a, fin = 1 + sem % 7, 0, min(fr(dur) + 8, fr(rompe) - 1)

            def coge(f):
                """Las dos palmas, en la soga."""
                v = pos((f - 1) / FPS)
                p.root.location, p.root.rotation_euler = v, (0, 0, -lado * 2.65)
                pal = [(v.x - lado * d, .36, ZC - .08) for d in (.36, .1)]
                agarra(p, f, **dict(zip("RL" if lado > 0 else "LR", pal)))
            ini = [(1, 0)]
            while f < fin:
                ini.append((f, .1 if a % 2 else -.02))
                f, a = f + 7 + sem % 3, a + 1
            for f, u in ini:
                p.pose(f, hips=(-.55 - u, .15 + u), knees=(.55 + u, .35 + u), lean=-.2 - 1.4 * u, pelvis_z=-.09 - .3 * u)
                coge(f)
            if rompe < dur:
                r = fr(rompe)
                p.pose(r, hips=(-.6, .1), knees=(.5, .3), shoulders=((-1.3, -.1), (-1.3, .1)), elbows=(-.4, -.4), lean=-.3, pelvis_z=-.1)
                p.pose(r + 6, hips=(-1.2, -.9), knees=(.3, .5), shoulders=((-1.9, .7), (-1.9, -.7)), elbows=(-.2, -.2), lean=-.45, pelvis_z=-.42)
                p.pose(r + 11 + i, hips=(-1.45, -1.4), knees=(.2, .35), shoulders=((.45, .35), (.45, -.35)), elbows=(-.1, -.1), lean=-.22, pelvis_z=-.64)
            p.cabeza(1, -lado * .08, 0, 0)
            return p
        m.tira = tira
        return m

    # ================================================================== 3. tubos de balones
    def _pieza(tipo, nombre, r):
        """Moneda o copa de oro del tamaño de un balón de radio r."""
        b = bpy.data.objects.get("pieza_" + tipo)
        if b is None:
            pf = [(0, -.26), (1.2, -.26), (1.28, -.2), (1.28, .2), (1.2, .26), (1.0, .26), (.96, .18), (0, .18)] if tipo == "moneda" else \
                [(0, -1.2), (.62, -1.2), (.62, -.95), (.24, -.8), (.18, -.35), (.5, 0), (.78, .55), (.86, 1.2), (.74, 1.2), (.6, .5), (0, .1)]
            b = _torno("pieza_" + tipo, pf, metal("oro_pz", (255, 198, 50), .22), 24, (0, 0, -60))
        return copia(b, nombre, (0, 0, -60), (r * .82,) * 3)

    def tubos(sc, nombre, dur, ls, D, etq, fondos, col=(70, 60, 150), cielo=None, sep=2.05, alto=10.2, marcas=100, tope=None, pieza="balon"):
        """ls: [(claves, color)] de izquierda a derecha de la pantalla; cada unidad son D metros de nivel. pieza: "balon", "moneda" o "copa"."""
        e = Escena(sc, nombre, dur, fondos[0], fondos[1], *etq)
        degradado(cielo or NOCHE, 1.0)
        rng = random.Random(6)
        pared, tub = mat("pared", srgb(*col), .7), metal("tuberia", (236, 190, 90), .3)
        clr = tuple(min(255, int(c * 1.25 + 24)) for c in col)
        a, b = mat("ba_a", srgb(*clr), .4, coat=.5), mat("ba_b", srgb(*[int(c * .8) for c in col]), .4, coat=.5)
        for i in range(-7, 8):
            for j in range(-3, 5):
                _caja(f"lo{i}{j}", (i * 1.3, j * 1.3, -.06), (1.28, 1.28, .12), a if (i + j) % 2 else b)
        _caja("pared", (0, -3.9, 10), (30, .3, 24), pared)
        for i in range(-6, 7):
            _caja(f"pan{i}", (i * 1.9, -3.7, 9.6), (1.7, .12, 18.4), mat("panel", srgb(*clr), .6), bisel=.06)
        for k, z in enumerate((1.5, 5.3, 9.1, 12.9)):
            _cilindro(f"tb{k}", (-12, -3.3, z), (12, -3.3, z), .16, tub, None, 14)
            for i in range(-5, 6):
                esfera(f"tj{k}{i}", (i * 2.1 + k * .5, -3.3, z), (.23,) * 3, tub, seg=14)
        lz = [mat(f"luz{i}", srgb(*c), .4, emit=5) for i, c in enumerate(((255, 214, 60), (80, 230, 255), (255, 90, 150)))]
        for i in range(40):
            o = esfera(f"lz{i}", (rng.uniform(-7, 7), -3.55, rng.uniform(1, 15)), (.09,) * 3, lz[i % 3], seg=10)
            for f in range(1 + rng.randrange(8), fr(dur) + 8, 12):
                key(o, f, scale=(.09,) * 3)
                key(o, f + 5, scale=(.13,) * 3)
        n = len(ls)
        xs = [sep * ((n - 1) / 2 - i) for i in range(n)]
        R, r = .8, .205
        cr, an = cristal(), metal("anillo", (232, 236, 246), .2)
        capas = [(0, 0)] + [(.53 * math.cos(2 * PI * k / 6), .53 * math.sin(2 * PI * k / 6)) for k in range(6)]
        dz = .33
        nivel = []
        for i, (cl, c) in enumerate(ls):
            x = xs[i]
            _torno(f"bs{i}", [(0, 0), (1.0, 0), (1.0, .2), (.88, .3), (0, .3)], mat(f"base{c}", srgb(*c), .4, coat=.5), 40, (x, 0, 0))
            cil = _torno(f"cr{i}", [(R, .3), (R, alto)], cr, 40, (x, 0, 0))
            cil.visible_shadow = False
            for z in (.36, alto):
                bpy.ops.mesh.primitive_torus_add(major_radius=R + .02, minor_radius=.045, location=(x, 0, z), major_segments=40, minor_segments=8)
                bpy.context.active_object.data.materials.append(an)
            if marcas and D * marcas > .5:
                v = marcas
                while v * D < alto - .6:
                    _caja(f"mk{i}{v}", (x + R * .93, R * .42, .34 + v * D), (.2, .05, .045), mat("marca_t", srgb(255, 255, 255), .4, emit=.6))
                    v += marcas
            hz = max(valor(cl, q * dur / 60) for q in range(61))
            z0 = lambda t, cl=cl: .34 + valor(cl, t) * D
            nivel.append(z0)
            nc = int(hz * D / dz) + 1
            for k in range(nc):
                for q, (bx, by) in enumerate(capas):
                    zz = .34 + r + k * dz + (.0 if q else .1)
                    g = k * .52
                    o = pelota(f"p{i}_{k}_{q}", r) if pieza == "balon" else _pieza(pieza, f"p{i}_{k}_{q}", r)
                    px, py = x + bx * math.cos(g) - by * math.sin(g), bx * math.sin(g) + by * math.cos(g)
                    o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6)) if pieza != "copa" else (rng.uniform(-.4, .4), rng.uniform(-.4, .4), rng.uniform(0, 6))
                    lim = zz + r * .55                                            # visible mientras el nivel lo cubra
                    est, f = None, 1
                    while f <= fr(dur) + 4:
                        hay = z0((f - 1) / FPS) >= lim
                        if hay != est:
                            if f == 1:
                                key(o, 1, location=(px, py, zz if hay else zz + 60))
                            elif hay:
                                key(o, max(1, f - 7), location=(px, py, zz + 60))      # empujan desde abajo: si llovieran, atravesarían a quien va encima
                                for h in (6, 4, 2):                              # siempre por debajo del nivel de ese momento
                                    key(o, f - h, location=(px, py, min(zz, z0((f - h - 1) / FPS) - r * 1.35)))
                                key(o, f, location=(px, py, zz))
                            else:
                                key(o, f, location=(px, py, zz))
                                key(o, f + 5, location=(px, py + .1, zz - 60))
                            est = hay
                        f += 1
        m = M(e=e, xs=xs, nivel=nivel, R=R, alto=alto)

        def encima(quien, i, sem, t0=-1.0, t1=99.0, dx=0.0, dy=0.0, **k):
            """Jugador de pie sobre los balones del tubo i, dentro del cristal."""
            if not getattr(m, f"disco{i}", None):
                d = _torno(f"disco{i}", [(0, 0), (R - .06, 0), (R - .06, .09), (0, .09)], mat("disco", srgb(255, 236, 160), .4, emit=.4), 40)
                setattr(m, f"disco{i}", d)
                for f in range(1, fr(dur) + 6):
                    key(d, f, location=(xs[i], 0, nivel[i]((f - 1) / FPS) + .02))
            return pon(e, quien, lambda t: Vector((xs[i] + dx, dy, nivel[i](t) + .11)), dur, sem, t0, t1, **k)
        m.encima = encima
        return m

    # ================================================================== 4. el agua que sube
    def inundacion(sc, nombre, dur, ls, agua, D, etq, fondos, tema="laguna", cielo=None, sep=1.9, col=(26, 150, 214), z0=.5):
        """ls: [(valor, color, texto)] columnas de izquierda a derecha (valor: número, o claves si sube o baja); agua: claves [(t, valor)]. D metros por unidad."""
        e = Escena(sc, nombre, dur, fondos[0], fondos[1], *etq)
        degradado(cielo or DIA, 1.0)
        nv = lambda t: z0 + valor(agua, t) * D - .12
        o = lamina([(0, 0), (dur + .3, 0)], col, (150, 110), -30, "agua")
        o.animation_data_clear()
        for f in range(1, fr(dur) + 8):
            o.location.z = nv((f - 1) / FPS) + .03 * math.sin(f * .12)
            o.keyframe_insert("location", index=2, frame=f)
        n = len(ls)
        xs = [sep * ((n - 1) / 2 - i) for i in range(n)]
        cr = mat("canto", srgb(250, 246, 236), .6)
        def alt(i, t):
            v = ls[i][0]
            return z0 + (valor(v, t) if isinstance(v, list) else v) * D
        for i, (v, c, tx) in enumerate(ls):
            h, antes = alt(i, 0), set(bpy.data.objects)
            _cilindro(f"cl{i}", (xs[i], 0, -3 - (6 if isinstance(v, list) else 0)), (xs[i], 0, h - .1), .66, mat(f"col{c}", srgb(*c), .6, coat=.2), None, 36)
            for k in range(int((h + 2.4) / .9)):
                bpy.ops.mesh.primitive_torus_add(major_radius=.665, minor_radius=.04, location=(xs[i], 0, h - .55 - k * .9), major_segments=36, minor_segments=8)
                bpy.context.active_object.data.materials.append(cr)
            _torno(f"cp{i}", [(0, 0), (.8, 0), (.84, .06), (.8, .14), (0, .14)], cr, 36, (xs[i], 0, h - .14))
            if tx:
                cartel(f"ct{i}", tx, (xs[i], .74, h - .62), c, .3, ancho=1.42)
            if isinstance(v, list):                                        # columna que sube y baja: todo cuelga de un vacío
                j = _vacio(f"mueve{i}", (0, 0, 0))
                for o in set(bpy.data.objects) - antes - {j}:
                    if o.parent is None:
                        o.parent = j
                for f in range(1, fr(dur) + 8):
                    key(j, f, location=(0, 0, alt(i, (f - 1) / FPS) - h))
        if tema == "laguna":
            for k, (x, y, s) in enumerate(((-13, -17, 1.0), (12, -20, 1.2), (3, -34, 1.5))):
                esfera(f"isla{k}", (x, y, -1.0), (6 * s, 3.6 * s, 2.6), mat("arena", srgb(248, 224, 164), .95), seg=28)
                arboleda("palma", 5, ((x - 3 * s, x + 3 * s), (y - 1, y + 1.6)), 20 + k, (1.6, 2.6), 1.1)
            montes((86, 176, 120), -62, 8, (7, 15), semilla=5, ancho=60)
        elif tema == "estadio":
            e.luego.append(lambda: grada(dur, -8.5, 6, 11, z0=3.4, semilla=8))
            for s in (-1, 1):
                _cilindro(f"foco{s}", (s * 11, -15, 0), (s * 11, -15, 15), .3, mat("foco_p", srgb(210, 214, 226), .5))
                _caja(f"fpan{s}", (s * 11, -14.6, 15.4), (4.4, .4, 2.6), mat("foco_c", srgb(230, 234, 244), .5), bisel=.1)
                for q in range(12):
                    esfera(f"fl{s}{q}", (s * 11 - 1.6 + (q % 4) * 1.06, -14.3, 14.6 + (q // 4) * .8), (.34, .12, .34), mat("foco_l", srgb(255, 250, 226), .4, emit=9), seg=12)
        else:                                                            # glaciar
            montes((170, 206, 236), -40, 11, (8, 17), True, 5, ancho=56)
            rng = random.Random(3)
            hi = mat("hielo", srgb(222, 242, 255), .25, coat=.6)
            for k in range(14):
                b = _torno(f"ic{k}", [(rng.uniform(1, 2.6), 0), (rng.uniform(.6, 1.4), rng.uniform(.6, 1.6)), (0, rng.uniform(1.6, 3.2))], hi, 6, (rng.uniform(-16, 16), rng.uniform(-26, -7), 0))
                x, y = b.location.x, b.location.y
                for f in range(1, fr(dur) + 8, 4):
                    b.location = (x, y, nv((f - 1) / FPS) - .3 + .06 * math.sin(f * .08 + k))
                    b.keyframe_insert("location", frame=f)
        nubes(14, ((-30, 30), (-44, -30), (9, 20)), 4, (255, 255, 255), (1.4, 3.0))
        m = M(e=e, xs=xs, nv=nv, D=D, z0=z0, alt=alt)
        # tiburón de adorno: una aleta que ronda las columnas
        gr = mat("tiburon", srgb(96, 116, 140), .4, coat=.4)
        a = _torno("aleta", [(.26, 0), (0, .62)], gr, 3)
        a.scale = (1, .28, 1)
        for f in range(1, fr(dur) + 6, 2):
            u = f * .02
            key(a, f, location=(3.4 * math.cos(u), 2.0 + .35 * math.sin(2 * u), nv((f - 1) / FPS) - .06), rotation_euler=(0, 0, 0 if math.sin(u) < 0 else PI))

        def sobre(quien, i, sem, cae=None, **k):
            """Jugador en la columna i; cae: segundo en que se va al agua (salta y se queda flotando con la cabeza fuera)."""
            lado, h = -1 if i % 2 else 1, alt(i, cae or 0)

            def pos(t):
                if cae is None or t < cae:
                    return Vector((xs[i], 0, alt(i, t)))
                u = t - cae
                zc = h + 3.0 * u - 8.5 * u * u
                fl = nv(t) - 1.02 + .07 * math.sin(t * 5 + i)
                y = min(1.25, 3.2 * u)
                return Vector((xs[i] + .12 * lado * min(1, u * 3), y, max(zc, fl)))
            p = pon(e, quien, pos, dur, sem, **k)
            if cae is not None:
                agita(p, cae - .25, dur, .13)
                p.expresion(fr(cae - .3), "sorpresa")
                u = .2
                while h + 3.0 * u - 8.5 * u * u > nv(cae + u) - .3 and u < 2:
                    u += .02
                salpica((xs[i], 1.1, nv(cae + u)), cae + u, n=30, semilla=i + 1)
                p.chof = cae + u
            return p
        m.sobre = sobre
        return m

    # ================================================================== 5. cohetes
    def espacio(zmin, zmax, dur, techo=20.0, cielo=None):
        """Cielo que pasa de día a espacio según la altura media de la escena."""
        u = max(0.0, min(1.0, ((zmin + zmax) / 2) / techo))
        mz = lambda a, b: tuple(int(p + (q - p) * u) for p, q in zip(a, b))
        degradado(cielo or [(0.0, mz((150, 206, 250), (40, 34, 110))), (0.5, mz((222, 242, 255), (120, 70, 190))), (0.62, mz((150, 210, 252), (50, 34, 120))),
                            (1.0, mz((40, 120, 226), (12, 10, 46)))], 1.0)
        rng = random.Random(8)
        zc = (zmin + zmax) / 2
        if u > .25:
            es = mat("estrella", srgb(255, 250, 230), .4, emit=9)
            for i in range(150):
                s = rng.uniform(.03, .1)
                esfera(f"st{i}", (rng.uniform(-20, 20), rng.uniform(-30, -9), rng.uniform(zmin - 14, zmax + 18)), (s,) * 3, es, seg=6)
            for i, (x, dz, r, c, c2) in enumerate(((-7.5, 6, 2.3, (250, 170, 90), (255, 214, 140)), (8.0, -3, 1.5, (110, 200, 250), (230, 250, 255)), (6.2, 13, 1.2, (240, 120, 170), (255, 190, 210)))):
                esfera(f"pn{i}", (x, -17, zc + dz), (r,) * 3, mat(f"plan{i}", srgb(*c), .7), seg=32)
                bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.55, minor_radius=r * .09, location=(x, -17, zc + dz), rotation=(1.25, .3, 0), major_segments=48, minor_segments=8)
                o = bpy.context.active_object
                o.scale.z = .3
                o.data.materials.append(mat(f"plan_a{i}", srgb(*c2), .6))
        if zmin < techo * .8:
            nubes(int(22 * (1 - u)) + 6, ((-20, 20), (-26, -8), (max(3, zmin - 6), zmax + 9)), 3, (255, 255, 255), (1.0, 2.6))
        if zmin < 9:
            suelo((120, 190, 104), -.02)
            montes((104, 172, 128), -38, 9, (6, 12))
            arboleda("redondo", 12, ((-22, 22), (-18, -9)), 3, (1.4, 2.4))
            _torno("plataforma", [(0, 0), (5.4, 0), (5.4, .2), (5.0, .3), (0, .3)], mat("plataf", srgb(196, 202, 216), .6), 40, (0, 0, -.18))

    def cohetes(sc, nombre, dur, ls, D, etq, fondos, sep=2.5, techo=20.0, marcas=(), cielo=None, meta=None, copa=None, xs=None, dz=None):
        """ls: [(claves, color)] de izquierda a derecha; altura = valor × D. meta: (valor, texto). copa: valor donde flota el trofeo."""
        e = Escena(sc, nombre, dur, fondos[0], fondos[1], *etq)
        dz = dz or [0] * len(ls)                                          # dz: metros por debajo de su altura (cohetes apilados)
        zs = [(lambda t, cl=cl, q=q: valor(cl, t) * D + q) for (cl, _), q in zip(ls, dz)]
        todo = [z(q * dur / 24) for z in zs for q in range(25)]
        zmin, zmax = min(todo), max(todo)
        espacio(zmin, zmax, dur, techo, cielo)
        n = len(ls)
        xs = xs or [sep * ((n - 1) / 2 - i) for i in range(n)]
        bl, fu, na, na2 = mat("coh_b", srgb(248, 248, 252), .3, coat=.6), mat("tobera", srgb(70, 74, 92), .4, coat=.4), mat("llama", srgb(255, 150, 30), .4, emit=9), mat("llama2", srgb(255, 236, 130), .4, emit=14)
        ks = []
        for i, (cl, c) in enumerate(ls):
            v = _vacio(f"coh{i}", (xs[i], 0, 0))
            co = mat(f"coh{c}", srgb(*c), .35, coat=.6)
            _torno(f"cu{i}", [(.3, .1), (.5, .5), (.66, 1.1), (.72, 1.7), (.68, 2.16), (.6, 2.16), (.6, 1.5), (0, 1.5)], bl, 40, (0, 0, 0), v)
            for k, z in enumerate((.72, 2.1)):
                bpy.ops.mesh.primitive_torus_add(major_radius=(.58, .68)[k], minor_radius=.07, location=(0, 0, 0), major_segments=40, minor_segments=10)
                o = bpy.context.active_object
                o.data.materials.append(co)
                o.parent, o.location = v, (0, 0, z)
            _torno(f"ve{i}", [(0, 0), (.2, 0), (.2, .06), (0, .06)], mat("ventana", srgb(110, 210, 250), .1, coat=1), 24, (0, .7, 1.42), v).rotation_euler = (-PI / 2, 0, 0)
            for k in range(3):
                g = PI / 2 + 2 * PI * k / 3 + PI
                o = _caja(f"al{i}{k}", (.72 * math.cos(g), .72 * math.sin(g), .42), (.62, .09, .8), co, v, (0, .3, g), bisel=.04)
            _torno(f"to{i}", [(.2, .14), (.34, -.12), (.26, -.12), (.14, .1)], fu, 24, (0, 0, 0), v)
            ll = _torno(f"ll{i}", [(.27, 0), (.33, -.3), (.2, -.9), (0, -1.5)], na, 20, (0, 0, -.1), v)
            l2 = _torno(f"l2{i}", [(.15, 0), (.18, -.2), (.1, -.55), (0, -.9)], na2, 16, (0, .16, -.1), v)
            rng = random.Random(i + 2)
            for f in range(1, fr(dur) + 6, 2):
                t = (f - 1) / FPS
                vv = (zs[i](t + .05) - zs[i](t - .05)) / .1
                s = max(.02, min(1.35, .35 + vv / 9)) if vv > .15 or zs[i](t) - dz[i] > .3 else .02
                key(ll, f, scale=(min(1.1, s + .3), min(1.1, s + .3), s * rng.uniform(.8, 1.2)))
                key(l2, f, scale=(min(1.1, s + .3), min(1.1, s + .3), s * rng.uniform(.75, 1.2)))
            for f in range(1, fr(dur) + 6):
                t = (f - 1) / FPS
                vv = (zs[i](t + .05) - zs[i](t - .05)) / .1
                key(v, f, location=(xs[i] + .02 * math.sin(f * 1.7 + i) * min(1, abs(vv)), 0, .55 + zs[i](t) + (.05 * math.sin(f * .16 + i) if vv < .4 else 0)))
            ks.append(v)
            # estela de humo
            hu = mat("estela", srgb(250, 246, 240), .95, emit=.15)
            t = 0.0
            while t < dur:
                vv = (zs[i](t + .05) - zs[i](t - .05)) / .1
                if vv > 1.2:
                    o, f = esfera(f"es{i}{t:.2f}", (0, 0, -90), (.001,) * 3, hu, None, 8), fr(t)
                    p = Vector((xs[i] + rng.uniform(-.12, .12), rng.uniform(-.2, .1), zs[i](t) - 1.0))
                    key(o, max(1, f - 1), location=(0, 0, -90), scale=(.001,) * 3)
                    for q, s in ((0, .2), (5, .36), (12, .42), (20, .3), (27, .02)):
                        key(o, f + q, location=p + Vector((0, 0, -.02 * q)), scale=(s,) * 3)
                t += .11
        for v in marcas:
            z = .55 + v * D + 2.1
            if zmin - 9 < z < zmax + 14:
                for s in (-1, 1):
                    x = s * (max(xs) + 1.75)
                    cartel(f"mr{v}{s}", str(v), (x, -.6, z), (28, 30, 84), .42, tinta=(255, 220, 60))
                _cilindro(f"ml{v}", (-12, -1.2, z), (12, -1.2, z), .022, mat("linea_a", srgb(255, 236, 150), .4, emit=2.5), None, 6)
        if meta:
            z = .55 + meta[0] * D + 3.0
            for k in range(28):
                _caja(f"mt{k}", (-6.75 + .5 * k, -1.0, z), (.5, .1, .5), mat("mt_a" if k % 2 else "mt_b", srgb(*((24, 24, 30) if k % 2 else (250, 250, 250))), .5))
                _caja(f"mu{k}", (-6.75 + .5 * k, -1.0, z + .5), (.5, .1, .5), mat("mt_b" if k % 2 else "mt_a", srgb(*((250, 250, 250) if k % 2 else (24, 24, 30))), .5))
            cartel("mt_t", meta[1], (0, -.8, z + .25), (214, 26, 48), .62)
        if copa is not None:
            c = copa_mundo("copa", (0, -1.4, .55 + copa * D + 1.6), 4.0)
            for f in range(1, fr(dur) + 6, 3):
                key(c, f, location=(0, -1.4, .55 + copa * D + 1.6 + .16 * math.sin(f * .1)), rotation_euler=(0, 0, f * .03))
            _torno("halo", [(0, 0), (2.4, 0), (2.4, .02), (0, .02)], mat("halo", srgb(255, 214, 90), .5, emit=2.2), 48, (0, -2.6, .55 + copa * D + 2.7)).rotation_euler = (PI / 2, 0, 0)
        m = M(e=e, xs=xs, zs=zs, ks=ks, D=D)

        def piloto(quien, i, sem, t0=-1.0, t1=99.0, **k):
            """Jugador de medio cuerpo fuera de la cabina del cohete i."""
            return pon(e, quien, lambda t: Vector((xs[i], 0, .55 + zs[i](t) + 1.42)), dur, sem, t0, t1, **k)
        m.piloto = piloto
        return m

    # ================================================================== 6. bolas de nieve
    def nieve(sc, nombre, dur, ls, etq, fondos, cols=None, r0=.35, k=.026, vel=4.2, cielo=None, sep=None, parada=99.0, noche=False):
        """ls: [claves] de izquierda a derecha. Radio = r0 + k × valor. Todas ruedan hacia la cámara a `vel` m/s hasta `parada`."""
        e = Escena(sc, nombre, dur, fondos[0], fondos[1], *etq)
        degradado(cielo or (NOCHE if noche else FRIO), 1.0)
        rad = [(lambda t, cl=cl: r0 + k * max(0, valor(cl, t))) for cl in ls]
        n = len(ls)
        rm = [max(r(q * dur / 30) for q in range(31)) for r in rad]
        if sep:
            xs = [sep * ((n - 1) / 2 - i) for i in range(n)]
        else:                                                            # que nunca se toquen
            an = [max(1.0, r) for r in rm]
            xs, x = [], (sum(an) * 2 + .5 * (n - 1)) / 2
            for a in an:
                xs.append(x - a)
                x -= 2 * a + .5
        yt = lambda t: vel * min(t, parada) + (vel * .22 * (1 - math.exp(-(t - parada) / .22)) if t > parada else 0)
        blanco = mat("nieve", srgb(250, 252, 255), .9, sheen=.3)
        suelo((186, 212, 242), 0, 260)
        L = vel * min(dur, parada)
        pi, rng = (mat("pista", srgb(150, 186, 228), .8)), random.Random(4)
        for i in range(n):
            _caja(f"huella{i}", (xs[i], yt(0) - 14, .006), (max(.8, rm[i] * .9), 28 + 2 * L, .012), pi)
        anc = xs[0] + max(1.4, rm[0]) + 1.2
        for s in (-1, 1):
            for q in range(int((L + 34) / 3.4)):
                y = -24 + q * 3.4
                _cilindro(f"es{s}{q}", (s * anc, y, 0), (s * anc, y, 1.0), .05, mat(f"est{q % 2}", srgb(*((220, 30, 50) if q % 2 else (30, 110, 220))), .5), None, 10)
                esfera(f"ep{s}{q}", (s * anc, y, 1.04), (.09,) * 3, mat("est_p", srgb(255, 214, 40), .4), seg=10)
        arboleda("pino", 16, ((anc + 2, anc + 13), (-30, L + 2)), 5, (1.4, 2.8))
        arboleda("pino", 16, ((-anc - 13, -anc - 2), (-30, L + 2)), 6, (1.4, 2.8))
        montes((150, 186, 220), -52, 11, (10, 20), True, 3, ancho=60)
        nubes(10, ((-30, 30), (-50, -40), (16, 26)), 4, (255, 255, 255), (1.6, 3.2))
        bolas = []
        for i, cl in enumerate(ls):
            v = _vacio(f"bola{i}", (xs[i], 0, 0))
            o = esfera(f"bn{i}", (0, 0, 0), (1, 1, 1), blanco, v, 48)
            tx = bpy.data.textures.new(f"bult{i}", "CLOUDS")
            tx.noise_scale = .32
            d = o.modifiers.new("bultos", "DISPLACE")
            d.texture, d.strength, d.mid_level = tx, .05, .5
            if cols:                                                      # franja del color del jugador: se ve girar y crecer
                for h in (-.34, .34):
                    bpy.ops.mesh.primitive_torus_add(major_radius=math.sqrt(1 - h * h) + .004, minor_radius=.05, major_segments=48, minor_segments=8)
                    a = bpy.context.active_object
                    a.data.materials.append(mat(f"franja{cols[i]}", srgb(*cols[i]), .6))
                    a.parent, a.location, a.rotation_euler = v, (h, 0, 0), (0, PI / 2, 0)
            pd, pl = mat("piedra", srgb(110, 118, 136), .8), mat("palo", srgb(120, 80, 46), .9)
            for q in range(26):                                           # piedras y palos pegados: se ve que rueda
                a, b = rng.uniform(0, 2 * PI), math.acos(rng.uniform(-.93, .93))
                w = Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)))
                if q % 3:
                    esfera(f"pd{i}{q}", w * .99, (.05, .07, .045), pd, v, 8)
                else:
                    _cilindro(f"pq{i}{q}", w * .95, w * 1.13 + Vector((.05, .03, .02)), .02, pl, v, 6)
            g, y0 = 0.0, yt(0)
            for f in range(1, fr(dur) + 6):
                t = (f - 1) / FPS
                R, y = rad[i](t), yt(t)
                g -= (y - y0) / max(.2, R)
                y0 = y
                key(v, f, location=(xs[i], y, R * .97), scale=(R,) * 3, rotation_euler=(g, 0, 0))
            bolas.append(v)
        m = M(e=e, xs=xs, rad=rad, yt=yt, bolas=bolas)

        def monta(quien, i, sem, t0=-1.0, t1=99.0, corre_=True, **kk):
            """Jugador corriendo encima de la bola i."""
            p = pon(e, quien, lambda t: Vector((xs[i], yt(t), 1.97 * rad[i](t) - .02)), dur, sem, t0, t1, **kk)
            if corre_:
                corre(p, max(0, t0), min(dur, t1, parada) + .1, vel * .8)
            return p
        m.monta = monta
        m.centro = lambda t: Vector((0, yt(t), 0))
        return m

    # ================================================================== 7. puente de tablas
    def puente(sc, nombre, dur, ls, D, etq, fondos, tema="canon", cielo=None, sep=2.5, cada=1, marcas=20, final=None, ancho=1.5):
        """ls: [(claves, color)] de izquierda a derecha. Una tabla cada `cada` unidades, D metros por unidad, hacia la cámara.
        final: valor donde está la otra orilla (o None)."""
        e = Escena(sc, nombre, dur, fondos[0], fondos[1], *etq)
        cl_, roca, agua, veg = dict(canon=(TARDE, (206, 112, 66), (30, 190, 214), None), selva=(DIA, (110, 126, 96), (36, 170, 190), "palma"),
                                    nevado=(FRIO, (150, 168, 196), (60, 140, 200), "pino"))[tema]
        degradado(cielo or cl_, 1.0)
        n = len(ls)
        xs = [sep * ((n - 1) / 2 - i) for i in range(n)]
        ys = [(lambda t, cl=cl: valor(cl, t) * D) for cl, _ in ls]
        vmin = min(valor(cl, 0) for cl, _ in ls)
        vmax = max(valor(cl, q * dur / 30) for cl, _ in ls for q in range(31))
        rng = random.Random(5)
        ro, ro2 = mat("roca", srgb(*roca), .95), mat("roca2", srgb(*[int(c * .82) for c in roca]), .95)
        fin = (final if final is not None else vmax) * D
        # orilla de salida y paredes del cañón
        _caja("orilla", (0, -9.2, -4.1), (17, 18, 8), ro, bisel=.25)
        _caja("hierba_o", (0, -9.2, -.06), (17.1, 18.1, .14), mat("hierba_o", srgb(*((240, 247, 255) if tema == "nevado" else (128, 186, 88))), .95), bisel=.05)
        a, b = -8, fin + 26
        for s in (-1, 1):
            for q in range(int((b - a) / 3)):
                y, w, h = a + q * 3, rng.uniform(3, 5.5), rng.uniform(2, 9)
                _caja(f"pa{s}{q}", (s * (sep * (n - 1) / 2 + 5.8 + rng.uniform(0, 1.6)), y, -10 + h / 2 - 1), (w, 3.4, 20 + h * .6), (ro, ro2)[q % 2], None, (0, rng.uniform(-.06, .06), rng.uniform(-.2, .2)), bisel=.3)
                if veg and q % 2:
                    arboleda(veg, 1, ((s * (sep * (n - 1) / 2 + 6), s * (sep * (n - 1) / 2 + 7)), (y - 1, y + 1)), 100 + q * 2 + (s > 0), (1.3, 2.0), h * .8 - 2 + 1)
        lamina(-9.5, agua, (34, b - a + 90), (a + b) / 2 - 30, "rio")
        montes(tuple(min(255, int(c * .8 + 50)) for c in roca), -46, 9, (9, 18), tema == "nevado", 3, ancho=50)
        nubes(14, ((-30, 30), (-44, -26), (7, 18)), 4, (255, 255, 255), (1.4, 3.0))
        if final is not None:
            _caja("orilla2", (0, fin + 9.3, -4.1), (17, 18, 8), ro, bisel=.25)
            _caja("hierba_2", (0, fin + 9.3, -.06), (17.1, 18.1, .14), mat("hierba_o", srgb(128, 186, 88), .95), bisel=.05)
        ma, m2, so = mat("tabla", srgb(200, 142, 84), .8), mat("tabla2", srgb(176, 118, 66), .8), mat("soga_p", srgb(232, 200, 140), .9)
        paso = D * cada
        base = [_caja(f"tb{k}", (0, 0, -90), (ancho, paso * .86, .11), q, bisel=.02) for k, q in enumerate((ma, m2))]
        for i, (cl, c) in enumerate(ls):
            pm = mat(f"poste{c}", srgb(*c), .5, coat=.3)
            tot = max(valor(cl, q * dur / 30) for q in range(31))
            for k in range(int(round(tot / cada))):
                v = (k + 1) * cada
                y = (k + .5) * paso
                o = copia(base[k % 2], f"t{i}_{k}", (xs[i], y, -.06))
                o.rotation_euler = (0, 0, rng.uniform(-.035, .035))
                gr = None
                if marcas and v % marcas == 0:
                    gr = _vacio(f"g{i}_{k}", (xs[i], y, 0))
                    for s in (-1, 1):
                        _cilindro(f"po{i}{k}{s}", (s * (ancho / 2 + .05), 0, -.3), (s * (ancho / 2 + .05), 0, .72), .055, pm, gr, 10)
                        esfera(f"pe{i}{k}{s}", (s * (ancho / 2 + .05), 0, .76), (.09,) * 3, pm, gr, 10)
                    s = 1 if xs[i] >= 0 else -1
                    cartel(f"nm{i}{k}", str(v), (s * (ancho / 2 + .27), .05, .98), c, .3, gr)
                    if v > marcas or k:
                        for s in (-1, 1):
                            _cilindro(f"so{i}{k}{s}", (s * (ancho / 2 + .05), 0, .62), (s * (ancho / 2 + .05), -marcas * D, .62), .024, so, gr, 6)
                if valor(cl, 0) < v:                                      # la tabla aparece cuando le toca
                    t = 0.0
                    while valor(cl, t) < v - cada * .5 and t < dur + 1:
                        t += 1 / FPS
                    f = max(2, fr(t) - 5)
                    for ob, z in ((o, -.06), (gr, 0)):
                        if ob is None:
                            continue
                        l = Vector((ob.location.x, ob.location.y, z))
                        key(ob, 1, location=l + Vector((0, 0, -60)))
                        key(ob, f - 1, location=l + Vector((0, 0, -60)))
                        key(ob, f, location=l + Vector((0, .1, -2.2)))
                        key(ob, f + 4, location=l + Vector((0, 0, .07)))
                        key(ob, f + 6, location=l)
        m = M(e=e, xs=xs, ys=ys, D=D, fin=fin)

        def anda(quien, i, sem, atras=.45, dx=0.0, dy=0.0, t0=-1.0, t1=99.0, cae=None, tramo=(-9, 99), **k):
            """Jugador que corre por el puente i justo detrás de la última tabla; tramo: segundos entre los que avanza. cae: segundo en que se queda sin suelo."""
            yy = lambda t: max(-1.2, ys[i](max(tramo[0], min(tramo[1], t))) - atras) + dy

            def pos(t):
                z = 0.0
                if cae is not None and t > cae:
                    u = t - cae
                    z = -.4 * u - 7 * max(0, u - .32) ** 2
                return Vector((xs[i] + dx, yy(t), z))
            p = pon(e, quien, pos, dur, sem, t0, t1, **k)
            corre(p, max(0, t0), min(dur, t1), lambda t: (yy(t + .05) - yy(t - .05)) / .1)
            if cae is not None:
                agita(p, cae, min(dur, cae + 1.6), .12)
            return p
        m.anda = anda
        m.frente = lambda t: Vector((0, max(y(t) for y in ys), 0))
        return m
