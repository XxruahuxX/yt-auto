"""202 «Messi o Mbappé en los Mundiales»: escalan una pared de hielo; cada gol es un nudo de la soga. Guion: guiones/202_messi_mbappe.yaml.
Motor: duelo.py. Messi 1+0+4+1+7+8 = 21. Mbappé 4+8+10 = 22 (los dos últimos, en su último partido de 2026)."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

CEL, AZ = (40, 130, 215), (24, 48, 150)
P = 0.8                                       # metros por gol
GI = 0.95                                     # giro del cuerpo hacia su soga
XA, XB, YE = 1.2, -1.2, 0.52                  # carriles y separación de la pared (+x sale a la izquierda)
CIMA = 22 * P + 1.15
DX, YS = 0.42 * math.sin(GI), YE + 0.42 * math.cos(GI)   # dónde cuelga la soga respecto a su carril

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes, pelota
    from .famosos import MBAPPE, MESSI
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde, copa_mundo
    from .video_penalti import vida

    def _rel(x, z):
        """Relieve de la pared: liso en los carriles, abrupto a los lados."""
        a = abs(x)
        n = math.sin(x * 1.7 + z * .9) * math.sin(z * 1.3 - x * .6) + .6 * math.sin(x * 3.1 - z * 2.3)
        k = max(0.0, min(1.0, (a - 2.0) / 1.6))
        return -.12 + .07 * n + k * (.55 + .55 * n) + max(0, a - 4) * .35

    def mundo():
        degradado([(0.0, (90, 150, 190)), (0.42, (200, 226, 240)), (0.52, (255, 214, 190)), (0.6, (120, 170, 235)),
                   (1.0, (24, 50, 130))], 0.95)
        hi, hi2 = mat("hielo_p", srgb(126, 196, 236), .3, coat=.5), mat("hielo_p2", srgb(168, 220, 246), .35, coat=.5)
        ro, nv = mat("roca_p", srgb(92, 98, 132), .85), mat("nieve_p", srgb(248, 251, 255), .8)
        rng = random.Random(8)
        nx, nz, x0, x1, z0, z1 = 44, 64, -13, 13, -9.0, CIMA
        vs, fs, mi = [], [], []
        for j in range(nz + 1):
            for i in range(nx + 1):
                x = x0 + (x1 - x0) * i / nx + (rng.uniform(-.16, .16) if 0 < i < nx else 0)
                z = z0 + (z1 - z0) * j / nz + (rng.uniform(-.1, .1) if 0 < j < nz else 0)
                vs.append((x, _rel(x, z), z))
        for j in range(nz):
            for i in range(nx):
                a = j * (nx + 1) + i
                x, z = vs[a][0], vs[a][2]
                q = math.sin(x * .9 + z * .35) + math.sin(z * .8 - x * .5) + rng.uniform(-.5, .5)
                for tri in ((a, a + 1, a + nx + 2), (a, a + nx + 2, a + nx + 1)):
                    fs.append(tri)
                    mi.append(2 if abs(x) > 2.6 and q > .9 else (3 if abs(x) > 2.3 and q < -1.0 else (0 if (i + j + (tri[1] == a + 1)) % 2 else 1)))
        me = bpy.data.meshes.new("pared")
        me.from_pydata(vs, [], fs)
        for m in (hi, hi2, ro, nv):
            me.materials.append(m)
        for p, k in zip(me.polygons, mi):
            p.material_index = k
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("pared", me))
        # cumbre nevada
        _caja("cumbre", (0, -4.0, CIMA - .5), (26, 8.1, 1.0), nv, bisel=.2)
        for i in range(12):
            x = rng.uniform(-12, 12)
            if abs(x) > 2.6:
                esfera(f"mont{i}", (x, rng.uniform(-3, -.8), CIMA), (rng.uniform(.8, 1.8), 1, rng.uniform(.4, 1)), nv, seg=14)
        # repisas de nieve y carámbanos a los lados
        for i in range(34):
            s = rng.choice((-1, 1))
            x, z = s * rng.uniform(3.1, 9), rng.uniform(-5, CIMA - 1)
            w = rng.uniform(.6, 1.3)
            y = _rel(x, z)
            esfera(f"rep{i}", (x, y, z), (w, .5, .2), nv, seg=14)
            for k in range(4):
                h = rng.uniform(.3, .8)
                _torno(f"cb{i}{k}", [(0, 0), (.07, 0), (0, -h)], hi2, 7, (x + (k - 1.5) * w * .42, y + .28, z - .08))
        # dos sogas de colores que cuelgan de la cumbre: un nudo por gol
        for n, x, c in (("a", XA - DX, CEL), ("b", XB + DX, (240, 60, 80))):
            so, nu = mat(f"soga{n}", srgb(236, 206, 150), .9), mat(f"nudo{n}", srgb(*c), .5, coat=.3)
            _cilindro(f"so{n}", (x, YS, -9), (x, YS, CIMA + .3), .045, so, None, 14)
            _cilindro(f"viga{n}", (x, -1.6, CIMA + .3), (x, YS + .15, CIMA + .3), .09, mat("viga", srgb(120, 74, 44), .8), None, 14)
            esfera(f"vig{n}", (x, YS, CIMA + .3), (.14, .14, .14), nu, seg=14)
            for k in range(-6, 23):
                esfera(f"nd{n}{k}", (x, YS, k * P + 1.75), (.095, .095, .075), nu, seg=14)
        # tablillas con la altura, inclinadas hacia arriba para la cámara de altura
        for v in range(0, 23):
            if v % 5 and v != 22:
                continue
            e = _vacio(f"tab{v}", (0, .12, v * P + 1.5))
            e.rotation_euler = (math.radians(38), 0, 0)
            _caja(f"tb{v}", (0, 0, 0), (.95, .1, .62), mat("tabla_o" if v == 22 else "tabla_m", srgb(*((255, 190, 40) if v == 22 else (110, 66, 40))), .6), e, bisel=.05)
            _caja(f"tn{v}", (0, 0, .34), (1.0, .16, .1), nv, e, bisel=.04)
            numero(f"tx{v}", str(v), (0, .065, -.02), .42, mat("tabla_t", srgb(255, 244, 214), .5), parent=e)
        # valle muy abajo: lago, bosque, pueblo y cumbres
        _caja("valle", (0, 60, -34), (420, 260, .4), mat("valle_m", srgb(110, 176, 104), .95))
        esfera("lago", (-9, 26, -33.8), (15, 10, .12), mat("lago_m", srgb(40, 140, 210), .1, coat=.7))
        base = _torno("pino", [(0, -.6), (.12, -.6), (.12, 0), (.8, 0), (.35, .8), (.6, .8), (0, 2.1)], mat("pino_m", srgb(36, 104, 72), .9), 8, (0, 0, -90))
        for i in range(190):
            x, y = rng.uniform(-60, 60), rng.uniform(5, 85)
            if (x + 9) ** 2 / 270 + (y - 26) ** 2 / 130 < 1:
                continue
            s = rng.uniform(1.2, 2.4)
            copia(base, f"pi{i}", (x, y, -33.2), (s, s, s))
        for i in range(14):
            x, y = 13 + rng.uniform(-7, 7), 22 + rng.uniform(-6, 6)
            _caja(f"cas{i}", (x, y, -33), (1.7, 1.7, 1.6), mat("casa_m", srgb(255, 240, 214), .8))
            _torno(f"tej{i}", [(0, 0), (1.55, 0), (0, 1.3)], mat("teja_m", srgb(214, 74, 56), .8), 4, (x, y, -32.2)).rotation_euler = (0, 0, math.pi / 4)
        for i in range(12):
            a = math.pi * (i + .5) / 12
            x, y, h = 120 * math.cos(a), 30 + 105 * math.sin(a), rng.uniform(34, 58)
            _torno(f"alp{i}", [(0, 0), (h * .8, 0), (h * .32, h * .62), (0, h)], ro, 7, (x, y, -36)).rotation_euler = (0, 0, i)
            _torno(f"alpn{i}", [(0, 0), (h * .30, 0), (0, h * .36)], nv, 7, (x, y, -36 + h * .655)).rotation_euler = (0, 0, i)
        nubes(12, ((-30, 30), (12, 50), (-20, -9)), 4, tam=(1.8, 3.4))
        nubes(8, ((-40, 40), (40, 80), (4, 22)), 7, tam=(2.5, 4.5))
        # águilas dando vueltas
        ag = mat("aguila", srgb(60, 44, 40), .8)
        for i in range(3):
            c = _vacio(f"agu{i}", (0, 0, 0))
            esfera(f"agc{i}", (0, 0, 0), (.1, .3, .1), ag, c, seg=10)
            esfera(f"agh{i}", (0, .3, .05), (.09, .12, .09), nv, c, seg=10)
            al = [esfera(f"aga{i}{s}", (s * .42, 0, .04), (.42, .16, .03), ag, c, seg=10) for s in (-1, 1)]
            for f in range(1, 200, 4):
                a = f * .03 + i * 2.1
                key(c, f, location=(4.2 * math.cos(a) * (1 + .3 * i), 7 + 2.6 * math.sin(a), 3 + 6 * i), rotation_euler=(0, .3, a))
                for o, s in zip(al, (-1, 1)):
                    key(o, f, rotation_euler=(0, -s * .45 * math.sin(f * .5), 0))

    def nieve(e):
        """Copos cerca de la cámara, alrededor de los escaladores."""
        rng = random.Random(3)
        m = mat("copo", srgb(255, 255, 255), .6, emit=.6)
        h = e.zm(0)
        for i in range(110):
            x, y, z = rng.uniform(-5, 5), rng.uniform(.8, 7), h + rng.uniform(-7, 11)
            s = rng.uniform(.02, .05)
            o = esfera(f"copo{i}", (0, 0, 0), (s,) * 3, m, seg=6)
            for f in range(1, 200, 40):
                key(o, f, location=(x + .5 * math.sin(f * .04 + i), y, z - f * .03))

    def esquirlas(x, z, t, n, sem, col=(200, 236, 252)):
        rng = random.Random(sem)
        m = mat(f"esq{col[0]}", srgb(*col), .3, coat=.4)
        for i in range(n):
            s = rng.uniform(.03, .1)
            o = _caja(f"es{sem}_{i}", (0, 0, -80), (s, s, s * 1.4), m)
            vx, vy, vz = rng.uniform(-1.6, 1.6), rng.uniform(1.2, 3), rng.uniform(0, 3)
            key(o, fr(t) - 1, location=(0, 0, -80))
            for k in range(0, 34, 2):
                u = k / FPS
                key(o, fr(t) + k, location=(x + vx * u, .3 + vy * u, z + vz * u - 4.9 * u * u), rotation_euler=(u * 9 + i, u * 7, 0))

    def montar(sc, nombre, dur, ca, cb, tope=99.0):
        """ca / cb = goles de Messi / Mbappé. tope: a partir de ahí las poses las pone la escena."""
        e = Escena(sc, nombre, dur, CEL, AZ, "MESSI", "MBAPPÉ")
        mundo()
        e.a, e.b = _alto(MESSI("messi"), 1.7), _alto(MBAPPE("mbappe"), 1.76)
        for p, c, x, f0 in ((e.a, ca, XA, 0.0), (e.b, cb, XB, 1.7)):
            p.root["fisica"] = True
            x_, g = x, (1 if p is e.a else -1)
            for f in range(1, fr(min(dur, tope)) + 6, 2):
                t = (f - 1) / FPS
                v = valor(c, t)
                rit = abs(valor(c, t + .05) - valor(c, t - .05)) * 10
                am = min(1.0, .35 + rit * .3)
                q = math.sin(math.pi * v + f0 + (.35 * math.sin(t * 2.2 + f0) if rit < .1 else 0))
                p.pose(f, hips=(-.95 - .3 * q * am, -.95 + .3 * q * am), knees=(1.25 + .3 * q * am, 1.25 - .3 * q * am),
                       shoulders=((-2.1 - .4 * q * am, -.5), (-2.1 + .4 * q * am, .5)), elbows=(-.35 + .3 * q * am, -.35 - .3 * q * am), lean=.04)
                p.cabeza(f, .1 * math.sin(t * 1.7 + f0) - g * .6, -.2)
                key(p.root, f, location=(x_ + .05 * q * am, YE, v * P), rotation_euler=(0, .06 * q * am, math.pi + g * GI))
            p.expresion(1, "enfadado")
            vida(p, dur, 5 if p is e.a else 31)
        e.sa = lambda t: Vector((XA, YE, valor(ca, t) * P))
        e.sb = lambda t: Vector((XB, YE, valor(cb, t) * P))
        e.sm = lambda t: Vector((0, YE, (valor(ca, t) + valor(cb, t)) / 2 * P))
        e.zm = lambda t: e.sm(t).z
        nieve(e)
        e.marcador(ca, cb)
        return e

    # --- tomas
    def alto(t, s, lado=.4, d=1.0):
        """Desde arriba, con el abismo debajo: se les ve la cara."""
        return dict(t=t, sigue=s, de=((lado, 2.7 * d, 1.5 + 1.75 * d), (lado * .5, 2.5 * d, 1.5 + 1.55 * d)), mira=((0, .0, 1.12), (0, .0, 1.15)), lente=33)

    def cara(t, s, lado=.3, sube=0.1):
        return dict(t=t, sigue=s, de=((lado, 2.6, 2.35), (lado * .5, 2.3, 2.2)), mira=((0, 0, 1.38 + sube), (0, 0, 1.4 + sube)), lente=36)

    def bajo(t, s, lado=.8):
        return dict(t=t, sigue=s, de=((lado, 2.9, -1.7), (lado * .6, 2.7, -1.5)), mira=((0, 0, 1.5), (0, 0, 1.6)), lente=26)

    def lateral(t, s, sg):
        return dict(t=t, sigue=s, de=((sg * 2.7, 2.6, 2.5), (sg * 2.4, 2.4, 2.4)), mira=((0, 0, 1.05), (0, 0, 1.05)), lente=28)

    def dos(t, s, lado=.6, d=1.0):
        return dict(t=t, sigue=s, de=((lado, 4.9 * d, 1.2 + 2.6 * d), (lado * .4, 4.6 * d, 1.2 + 2.3 * d)), mira=((0, 0, .95), (0, 0, 1.0)), lente=28)

    def s_gancho(sc, dur):
        e = montar(sc, "gancho", dur, [(0, 5), (dur + .4, 15)], [(0, 4.4), (dur + .4, 15.6)])
        e.meta["marcador"] = None
        e.titulo("¿QUIÉN TIENE MÁS", "GOLES EN MUNDIALES?")
        e.a.expresion(1, "grito")
        e.b.expresion(fr(2.6), "picaro")
        for k in range(6):
            esquirlas((XA, XB)[k % 2], (5 + k) * P + 2.3, .1 + k * .5, 5, 50 + k)
        e.chapa(2.0, 2.6, "MESSI", e.a.root, .85, CEL)
        e.chapa(2.66, 9, "MBAPPÉ", e.b.root, .85, AZ)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([dos(0, e.sm, .2, 1.05), bajo(1.05, e.sm), cara(1.98, e.sa, .3, .22), cara(2.62, e.sb, -.3, .22)], latigos=[1.98, 2.62], temblores=[(0, 9, .05)])
        return e

    def s_uno(sc, dur):
        c = [(0, 0), (.55, 0), (.85, 1), (1.7, 1), (1.85, 1.35), (1.98, 1.35), (2.12, .95), (2.2, 1.0)]
        e = montar(sc, "uno", dur, c, [(0, 0)])
        e.marcador([(0, 0), (.55, 0), (.85, 1)], [(0, 0)])
        e.b.expresion(1, "picaro")
        e.a.expresion(fr(1.95), "sorpresa")
        e.a.expresion(fr(2.6), "dolor")
        esquirlas(XA, 1.35 * P + 2.4, 1.98, 16, 60)
        # alud pequeño: se le queda un montón de nieve en la cabeza
        nv = mat("nieve_p", srgb(248, 251, 255), .8)
        cab = bpy.data.objects["messi_cabeza"]
        g = esfera("gorro_n", (0, 0, 0), (.3, .3, .16), nv, seg=18)
        for t, z in ((0, 40), (2.3, 40), (2.31, 5.6), (2.52, 2.16 + P), (2.58, 2.1 + P), (3.2, 2.1 + P)):
            key(g, fr(t), location=(XA, YE, z))
        esquirlas(XA, P + 2.2, 2.54, 16, 61, (250, 252, 255))
        e.chapa(.1, .8, "MESSI", e.a.root, 2.5, CEL)
        e.cifra(.66, 1.45, "1", "ALEMANIA 2006", "celeste", y=1130)
        e.cifra(1.55, 9, "0", "SUDÁFRICA 2010", "blanco", y=1130)
        e.fx("golpe", t0=2.54, dur=.25)
        e.planos([alto(0, e.sa, .7, 1.25), lateral(.95, e.sa, 1), cara(1.6, e.sa), alto(2.35, e.sa, .3, 1.0)], latigos=[0], temblores=[(.66, 7, .04), (2.54, 9, .07)])
        return e

    def s_trece(sc, dur):
        c = [(0, 1), (.08, 1), (.6, 5), (.95, 5), (1.12, 6), (1.72, 6), (2.55, 13)]
        e = montar(sc, "trece", dur, c, [(0, 0)])
        e.a.expresion(1, "grito")
        e.a.expresion(fr(2.62), "feliz")
        for k, t in enumerate((.2, 1.0, 1.85, 2.2)):
            esquirlas(XA, valor(c, t) * P + 2.3, t, 7, 70 + k)
        e.cifra(.16, .85, "+4", "BRASIL 2014", "blanco", y=1130)
        e.cifra(.96, 1.7, "+1", "RUSIA 2018", "blanco", y=1130)
        e.cifra(1.82, 2.6, "+{}", "CATAR 2022", "celeste", [(1.82, 0), (2.5, 7)], y=1130)
        e.cifra(2.66, 9, "13", "MESSI", "celeste", y=1130)
        e.planos([bajo(0, e.sa), cara(.6, e.sa), lateral(1.2, e.sa, 1), alto(1.8, e.sa, .4, 1.3), cara(2.5, e.sa, .2)], latigos=[0],
                 temblores=[(.16, 7, .04), (1.0, 6, .03), (2.55, 8, .05)])
        return e

    def s_mbappe(sc, dur):
        c = [(0, 0), (.6, 0), (1.1, 4), (1.42, 4), (2.15, 12)]
        e = montar(sc, "mbappe", dur, [(0, 13)], c)
        e.b.expresion(1, "enfadado")
        e.b.expresion(fr(.66), "grito")
        e.b.expresion(fr(2.5), "picaro")
        e.a.expresion(1, "picaro")
        e.a.expresion(fr(2.2), "sorpresa")
        for k, t in enumerate((.7, 1.5, 1.8, 2.1)):
            esquirlas(XB, valor(c, t) * P + 2.3, t, 7, 80 + k)
        e.chapa(.1, .65, "MBAPPÉ", e.b.root, 2.5, AZ)
        e.cifra(.68, 1.4, "+4", "RUSIA 2018", "blanco", y=1130)
        e.cifra(1.46, 2.15, "+{}", "CATAR 2022", "blanco", [(1.46, 0), (2.0, 8)], y=1130)
        e.cifra(2.2, 3.05, "12", "MBAPPÉ", "amarillo", y=1130)
        e.cifra(3.1, 9, "¡EN 2!", "MUNDIALES", "amarillo", y=1130)
        e.planos([cara(0, e.sb, -.3), bajo(.68, e.sb, -.8), alto(1.42, e.sb, -.5, 1.3), dos(2.18, e.sm, .2, 1.05), cara(2.8, e.sa), alto(3.35, e.sb, -.4)],
                 latigos=[0, 1.42], temblores=[(.68, 8, .04), (1.5, 8, .04)])
        return e

    def s_raro(sc, dur):
        e = montar(sc, "raro", dur, [(0, 13)], [(0, 12)])
        a, b = e.a, e.b
        b.expresion(1, "picaro")
        b.expresion(fr(1.6), "grito")
        b.expresion(fr(2.4), "feliz")
        b.expresion(fr(3.0), "sorpresa")
        b.expresion(fr(3.6), "triste")
        a.expresion(1, "enfadado")
        a.expresion(fr(3.2), "feliz")
        # tres goles: tres balones se clavan en el hielo, uno tras otro
        for i, t in enumerate((1.6, 1.8, 2.0)):
            o = pelota(f"tri{i}", .24)
            d = Vector((XB - .75, .2, 12 * P + .75 + i * .55))
            key(o, fr(t) - 6, location=d + Vector((-1.2, 5, 2.5)), scale=(.24,) * 3)
            key(o, fr(t) - 7, scale=(.001,) * 3)
            key(o, fr(t), location=d, rotation_euler=(7, 2, 0))
            esquirlas(d.x, d.z, t, 8, 90 + i)
        # la Copa baja ante él... y se va con Messi
        cop = copa_mundo("copa", (0, 0, 60), 1.0)
        zb, za = 12 * P + 1.0, 13 * P + 1.15
        for t, x, y, z, s in ((0, XB, 1.1, zb + 6, .01), (2.2, XB, 1.1, zb + 6, .01), (2.22, XB + .75, .75, zb + 3, 1.0), (2.45, XB + .75, .75, zb, 1.0),
                              (3.1, XB + .75, .75, zb, 1.0), (3.3, 0, 1.5, za + .7, 1.0), (3.5, XA - .8, .6, za - .3, 1.0), (5, XA - .8, .6, za - .3, 1.0)):
            key(cop, fr(t), location=(x, y, z), scale=(s,) * 3, rotation_euler=(-.35, 0, t * 4))
        e.cifra(1.62, 2.35, "{}", "GOLES", "amarillo", [(1.6, 1), (1.79, 1), (1.8, 2), (1.99, 2), (2.0, 3)], y=1130)
        e.cifra(2.42, 3.5, "3 GOLES", "EN UNA FINAL", "amarillo", y=1130)
        e.cifra(3.56, 9, "¡Y PERDIÓ!", "", "rojo", y=1130)
        c0 = dict(t=0, sigue=e.sb, de=((-.4, 3.0, 2.6), (-.25, 2.45, 2.3)), mira=((0, 0, 1.58), (0, 0, 1.68)), lente=36)
        e.planos([c0, alto(1.1, e.sb, -.5, 1.1), alto(2.2, e.sb, .6, 1.0), dos(3.02, e.sm, .2, 1.0), cara(3.52, e.sb, -.2)], latigos=[1.1],
                 temblores=[(1.6, 6, .04), (1.8, 6, .05), (2.0, 8, .06)])
        return e

    def s_ocho(sc, dur):
        c = [(0, 13), (.95, 13), (2.05, 21)]
        cb = [(0, 12), (.3, 12), (1.9, 20)]
        e = montar(sc, "ocho", dur, c, cb)
        a = e.a
        a.expresion(1, "enfadado")
        a.expresion(fr(1.0), "grito")
        a.expresion(fr(2.15), "feliz")
        e.b.expresion(fr(2.2), "sorpresa")
        for k, t in enumerate((1.1, 1.4, 1.7, 2.0)):
            esquirlas(XA, valor(c, t) * P + 2.3, t, 7, 100 + k)
        # bandera en el 21
        bd = _vacio("bandera", (XA + .72, .15, 21 * P - .1))
        bd.rotation_euler = (-.35, 0, 0)
        _cilindro("bd_p", (0, 0, 0), (0, 0, 1.35), .025, mat("acero_p", srgb(210, 220, 232), .25, coat=.5), bd)
        _caja("bd_t", (.33, 0, 1.1), (.62, .03, .42), mat("band_c", srgb(255, 190, 40), .5, emit=.3), bd)
        numero("bd_n", "21", (.33, .03, 1.1), .3, mat("band_t", srgb(60, 30, 10), .5), parent=bd)
        key(bd, 1, scale=(.001,) * 3)
        key(bd, fr(2.1), scale=(.001,) * 3)
        key(bd, fr(2.2), scale=(1.15,) * 3)
        key(bd, fr(2.3), scale=(1,) * 3)
        e.cifra(.21, .95, "2026", "", "blanco", y=1130)
        e.cifra(1.38, 2.08, "+{}", "GOLES", "celeste", [(1.38, 3), (1.95, 8)], y=1130)
        e.cifra(2.12, 9, "21", "¡RÉCORD!", "celeste", y=1130)
        e.fx("golpe", t0=2.12, dur=.3)
        e.planos([dos(0, e.sm, .2, 1.05), cara(.92, e.sa), bajo(1.4, e.sa), alto(2.05, e.sa, .5, 1.15)], latigos=[0, .92], temblores=[(2.12, 9, .06)])
        return e

    def s_cierre(sc, dur):
        c = [(0, 20), (1.65, 20), (1.85, 21), (2.1, 21), (2.35, 22)]
        e = montar(sc, "cierre", dur, [(0, 21)], c)
        a, b = e.a, e.b
        a.expresion(1, "feliz")
        a.expresion(fr(1.9), "sorpresa")
        a.expresion(fr(3.3), "triste")
        b.expresion(1, "enfadado")
        b.expresion(fr(1.65), "grito")
        from .core import all_fcurves
        t1 = 2.55                                                  # se encarama a la cumbre
        for o in [b.root, b.torso, b.pelvis, b.neck] + list(b.sh.values()) + list(b.el.values()) + list(b.hip.values()) + list(b.knee.values()):
            for fc in all_fcurves(o):
                for kp in [kp for kp in fc.keyframe_points if kp.co.x > fr(t1)][::-1]:
                    fc.keyframe_points.remove(kp, fast=True)
                fc.update()
        fin = Vector((XB - .35, -.62, CIMA))
        key(b.root, fr(t1 + .14), location=(XB - .2, .5, CIMA + .35), rotation_euler=(0, 0, math.pi - .6))
        key(b.root, fr(t1 + .28), location=(XB - .3, -.2, CIMA + .5), rotation_euler=(0, 0, math.pi - .2))
        key(b.root, fr(t1 + .4), location=fin, rotation_euler=(0, 0, math.pi))
        b.cabeza(fr(t1 + .3), 0, 0)
        b.reposo(fr(t1 + .4))
        b.expresion(fr(t1 + .4), "feliz")
        fiesta(b, fr(t1 + .45), fr(dur) + 5, tuple(fin), math.pi, .2)
        for k, t in enumerate((1.7, 2.15)):
            esquirlas(XB, valor(c, t) * P + 2.3, t, 9, 110 + k)
        confeti_desde((XB, .1, CIMA), 2.6, 4.4, 170, fr(2.75), fr(dur) + 20, 21)
        e.chapa(.3, 1.0, "MBAPPÉ", b.root, 2.5, AZ)
        e.cifra(1.05, 1.6, "1 PARTIDO", "LE QUEDABA", "blanco", y=1130)
        e.cifra(1.74, 2.42, "+{}", "GOLES", "amarillo", [(1.74, 1), (2.14, 1), (2.15, 2)], y=1130)
        e.cifra(2.5, 9, "22", "¡EL RÉCORD ES SUYO!", "amarillo", y=1130)
        e.fx("golpe", t0=2.5, dur=.35)
        cz = lambda t: Vector((XB - .35, -.62, CIMA))
        e.planos([alto(0, e.sa, .4), cara(.7, e.sb, -.3), bajo(1.62, e.sb, -.8), alto(2.12, e.sb, -.5, 1.2),
                  dict(t=2.75, sigue=cz, de=((.5, 4.4, 1.9), (.3, 3.7, 1.7)), mira=((0, 0, 1.05), (0, 0, 1.1)), lente=32),
                  cara(3.45, e.sa), dict(t=3.95, sigue=cz, de=((1.5, 5.2, 2.6), (1.2, 4.7, 2.3)), mira=((.35, 0, .55), (.35, 0, .6)), lente=29)],
                 latigos=[0], temblores=[(1.72, 8, .05), (2.15, 8, .05), (2.95, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
