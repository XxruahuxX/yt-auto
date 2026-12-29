"""204 «Pichichis»: circo con camas elásticas; cada título de máximo goleador es un aro que se atraviesa y se enciende.
Guion: guiones/204_pichichis.yaml. Motor: duelo.py. Benzema 1, Suárez 1, Ronaldinho 0, Neymar 0, Mbappé 2, Cristiano 3,
Hugo Sánchez 5, Zarra 6, Messi 8."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

ORO_C, ROJO = (214, 150, 20), (214, 26, 48)
Z1, PASO, RA = 3.55, 1.2, 0.98                # primer aro, separación y radio
LONA = 0.55                                   # altura de la cama elástica


def zaro(k):
    return Z1 + (k - 1) * PASO


if bpy is not None:
    from mathutils import Matrix, Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, pelota
    from .famosos import CR7, MBAPPE, MESSI, NEYMAR, RONALDINHO, barba, rayas
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .video_iberia import numero
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def benzema():
        p = Personaje("benzema", kit=(250, 250, 252), num="9", pelo="rapado", pelo_col=(26, 20, 16), piel=(206, 158, 118), ojos=(50, 34, 22),
                      pantalon=(250, 250, 252), medias=(250, 250, 252), ribete=(200, 160, 60)).build()
        barba(p, (28, 20, 16), densa=True)
        return p

    def suarez():
        p = Personaje("suarez", kit=(176, 20, 50), num="9", pelo="pinchos", pelo_col=(30, 22, 18), piel=(222, 174, 136), ojos=(50, 34, 22),
                      pantalon=(24, 40, 110), medias=(24, 40, 110), ribete=(250, 200, 40)).build()
        rayas(p, (176, 20, 50), (28, 50, 140), n=9)
        return p

    def zarra():
        p = Personaje("zarra", kit=(250, 250, 250), num="9", pelo="raya", pelo_col=(44, 32, 24), piel=(236, 194, 160), ojos=(60, 44, 28),
                      pantalon=(22, 22, 28), medias=(22, 22, 28), ribete=(214, 26, 48)).build()
        rayas(p, (250, 250, 250), (214, 26, 48), n=11)
        return p

    def hugo():
        """Hugo Sánchez con antifaz dorado, chistera y capa. Devuelve (personaje, pieza del disfraz, capa)."""
        p = Personaje("hugo", kit=(250, 250, 252), num="9", pelo="rizos", pelo_col=(24, 16, 12), piel=(212, 160, 118), ojos=(44, 30, 20),
                      pantalon=(250, 250, 252), medias=(250, 250, 252), ribete=(110, 60, 190)).build()
        c = HEAD_C
        dz = _vacio("disfraz", (0, 0, 0))
        bpy.context.view_layer.update()
        dz.parent = p.neck
        dz.matrix_parent_inverse = p.neck.matrix_world.inverted()
        am = mat("antifaz", srgb(255, 190, 40), .25, coat=.7)
        ng, cn = mat("chistera", srgb(30, 20, 60), .35, coat=.5), mat("cinta", srgb(240, 40, 90), .4)
        for s in (-1, 1):                                   # antifaz: aro grueso alrededor de cada ojo y pico hacia la sien
            bpy.ops.mesh.primitive_torus_add(major_radius=.118, minor_radius=.034, location=(s * .125, c.y - .285, c.z + .045), rotation=(math.pi / 2, 0, 0))
            o = bpy.context.active_object
            o.name = f"anti{s}"
            o.scale = (1.02, 1.12, 1)
            o.data.materials.append(am)
            for q in o.data.polygons:
                q.use_smooth = True
            o.parent = dz
            k = esfera(f"antip{s}", (s * .27, c.y - .215, c.z + .13), (.1, .03, .05), am, dz, 14)
            k.rotation_euler = (0, -s * .6, s * .7)
        esfera("antic", (0, c.y - .335, c.z + .06), (.05, .03, .05), am, dz, 12)
        ch = _vacio("chis", (0, .05, c.z + HEAD_R - .02))
        ch.parent = dz
        ch.rotation_euler = (.12, .1, 0)
        _torno("ch_t", [(0, 0), (.44, 0), (.46, .03), (.3, .06), (.27, .14), (.31, .5), (0, .52)], ng, 32, parent=ch)
        _torno("ch_c", [(.285, .08), (.3, .08), (.3, .18), (.285, .18)], cn, 32, parent=ch)
        # capa: malla curva a la espalda
        vs, fs = [], []
        for j in range(8):
            for i in range(11):
                u, v = i / 10 - .5, j / 7
                a = u * (1.9 + .8 * v)
                r = .32 + .22 * v + .03 * math.cos(i * 2.5) * v
                vs.append((r * math.sin(a), r * math.cos(a), 1.22 - .95 * v))
        for j in range(7):
            for i in range(10):
                a = j * 11 + i
                fs.append((a, a + 1, a + 12, a + 11))
        me = bpy.data.meshes.new("capa")
        me.from_pydata(vs, [], fs)
        me.materials.append(mat("capa_m", srgb(130, 30, 170), .5, coat=.3))
        for q in me.polygons:
            q.use_smooth = True
        ca = bpy.data.objects.new("capa", me)
        bpy.context.scene.collection.objects.link(ca)
        ca.parent = p.root
        return p, dz, ca

    LUZ = {}

    def mundo(xs, topes):
        """Carpa de noche con una cama elástica y una torre de aros por carril."""
        degradado([(0.0, (40, 16, 60)), (0.5, (70, 24, 96)), (1.0, (26, 12, 60))], 0.75)
        ar, ar2 = mat("arena_c", srgb(236, 180, 110), .95), mat("arena_b", srgb(206, 40, 70), .5, coat=.4)
        bl, oro = mat("blanco_c", srgb(255, 250, 240), .6), mat("oro_c", srgb(255, 190, 50), .25, coat=.6)
        _cilindro("pista", (0, 0, -.3), (0, 0, 0), 9.5, ar, None, 64)
        _torno("bordillo", [(9.2, 0), (9.2, .5), (9.9, .5), (9.9, 0)], ar2, 64)
        for i in range(48):
            a = 2 * math.pi * i / 48
            esfera(f"bom{i}", (9.55 * math.cos(a), 9.55 * math.sin(a), .56), (.1, .1, .1), mat("bombilla", srgb(255, 226, 150), .4, emit=5), seg=8)
        # carpa a rayas: gajos de tela, techo cónico y pared
        cols = [mat("tela_r", srgb(196, 24, 70), .85), mat("tela_a", srgb(255, 206, 90), .85)]
        N = 32
        for k in range(2):
            vs, fs = [], []
            for i in range(k, N, 2):
                a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
                b = len(vs)
                for r, z in ((17, -.3), (17, 9), (9, 15.5), (.6, 20)):
                    vs += [(r * math.cos(a0), r * math.sin(a0), z), (r * math.cos(a1), r * math.sin(a1), z)]
                for q in range(3):
                    fs.append((b + 2 * q, b + 2 * q + 1, b + 2 * q + 3, b + 2 * q + 2))
            me = bpy.data.meshes.new(f"carpa{k}")
            me.from_pydata(vs, [], fs)
            me.materials.append(cols[k])
            o = bpy.data.objects.new(f"carpa{k}", me)
            bpy.context.scene.collection.objects.link(o)
        # graderío lleno: filas de muñecos que botan
        rng = random.Random(5)
        pcs = [(255, 90, 90), (70, 160, 255), (90, 210, 120), (255, 200, 60), (200, 110, 240), (250, 250, 250)]
        pi = [(240, 196, 160), (150, 100, 66), (210, 158, 118)]
        cu = [esfera(f"pb{i}", (0, 0, -40), (.3, .26, .42), mat(f"ropa{i}", srgb(*c), .8), seg=12) for i, c in enumerate(pcs)]
        ca = [esfera(f"ph{i}", (0, 0, -40), (.23, .23, .24), mat(f"cara{i}", srgb(*c), .7), seg=12) for i, c in enumerate(pi)]
        gr = [_vacio(f"grupo{i}") for i in range(5)]
        for i, g in enumerate(gr):
            for f in range(1, 230, 4):
                key(g, f, location=(0, 0, .22 * abs(math.sin(f * .16 + i * 1.3))))
        for fila in range(6):
            r = 10.9 + fila * .95
            _torno(f"grada{fila}", [(r - .5, -.3), (r - .5, .35 + fila * .75), (r + .5, .35 + fila * .75), (r + .5, -.3)], mat(f"grada{fila % 2}", srgb(*((86, 40, 130), (110, 54, 156))[fila % 2]), .8), 48)
            n = int(2 * math.pi * r / .95)
            for i in range(n):
                a = 2 * math.pi * i / n + fila * .2
                if math.sin(a) > .55:                       # detrás de la cámara no hace falta
                    continue
                g = rng.choice(gr)
                p = Vector((r * math.cos(a), r * math.sin(a), .75 + fila * .75))
                copia(rng.choice(cu), f"pu{fila}_{i}", p, padre=g)
                copia(rng.choice(ca), f"pc{fila}_{i}", p + Vector((0, 0, .55)), padre=g)
        # guirnaldas de bombillas del mástil a la pared
        bo = esfera("bg", (0, 0, -40), (.1, .1, .1), mat("bombilla", srgb(255, 226, 150), .4, emit=5), seg=8)
        for i in range(14):
            a = math.pi + math.pi * (i + .5) / 14
            for k in range(13):
                u = k / 12
                r = 1.5 + 14.8 * u
                copia(bo, f"gu{i}_{k}", (r * math.cos(a), r * math.sin(a), 17 - 8.2 * u - 2.2 * math.sin(math.pi * u)))
        # focos: haces de luz de colores
        for i, (x, c) in enumerate(((-6.5, (120, 200, 255)), (-2.4, (255, 120, 200)), (2.4, (255, 220, 120)), (6.5, (150, 255, 190)))):
            m = mat(f"haz{i}", srgb(*c), .5, emit=1.0)
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .07
            h = _torno(f"haz{i}", [(.15, 0), (1.9, -14)], m, 24, (x, -6.5, 14))
            for f in range(1, 230, 10):
                key(h, f, rotation_euler=(.25 + .12 * math.sin(f * .05 + i), .2 * math.sin(f * .06 + i * 2), 0))
        # camas elásticas y torres
        LUZ.clear()
        for j, (x, n) in enumerate(zip(xs, topes)):
            _torno(f"cama{j}", [(.95, LONA - .1), (1.12, LONA - .1), (1.12, LONA + .06), (.95, LONA + .06)], mat(f"borde{j % 2}", srgb(*((40, 120, 230), (240, 60, 110))[j % 2]), .4, coat=.4), 40, (x, 0, 0))
            _cilindro(f"lona{j}", (x, 0, LONA - .05), (x, 0, LONA - .02), .96, mat("lona", srgb(36, 30, 66), .6), None, 40)
            for i in range(6):
                a = i * math.pi / 3 + .3
                _cilindro(f"pata{j}{i}", (x + 1.03 * math.cos(a), 1.03 * math.sin(a), 0), (x + 1.03 * math.cos(a), 1.03 * math.sin(a), LONA), .05, oro)
            if not n:
                continue
            zt = zaro(n) + .5
            _cilindro(f"mastil{j}", (x, -1.35, 0), (x, -1.35, zt), .07, bl)
            for k in range(1, n + 1):
                z = zaro(k)
                ap, en = mat("aro_off", srgb(96, 70, 130), .5), mat("aro_on", srgb(255, 170, 20), .3, emit=1.0)
                par = []
                for q, m in enumerate((ap, en)):
                    bpy.ops.mesh.primitive_torus_add(major_radius=RA, minor_radius=.06 + .012 * q, location=(x, 0, z), major_segments=48, minor_segments=12)
                    o = bpy.context.active_object
                    o.name = f"aro{j}_{k}_{q}"
                    o.data.materials.append(m)
                    for g in o.data.polygons:
                        g.use_smooth = True
                    par.append(o)
                key(par[1], 1, scale=(.001,) * 3)
                LUZ[(j, k)] = par[1]
                _cilindro(f"bra{j}{k}", (x, -1.35, z), (x, -RA, z), .04, bl)
                pl = _caja(f"plc{j}{k}", (x, -1.22, z + .34), (.52, .06, .5), mat("placa_c", srgb(60, 26, 110), .5), bisel=.05)
                numero(f"pln{j}{k}", str(k), (x, -1.18, z + .34), .36, mat("placa_n", srgb(255, 236, 170), .4, emit=.6))

    def enciende(j, k, t, golpe=True):
        o = LUZ[(j, k)]
        if o.get("ya"):
            return
        key(o, max(1, fr(t) - 1), scale=(.001,) * 3)
        key(o, fr(t), scale=(1.22, 1.22, 2.2) if golpe else (1, 1, 1))
        key(o, fr(t) + 6, scale=(1, 1, 1))

    def ya(j, n):
        """Aros ya encendidos al empezar la escena."""
        for k in range(1, n + 1):
            key(LUZ[(j, k)], 1, scale=(1, 1, 1))
            LUZ[(j, k)]["ya"] = True

    class Salto:
        """Trayectoria sobre la cama elástica: botecitos y un gran salto (t0, dur, altura, volteretas)."""

        def __init__(self, p, x, saltos, dur, alto_p, j=0, yaw=math.pi, fin="reposo"):
            self.x, self.saltos = x, saltos
            c = alto_p * .52
            for f in range(1, fr(dur) + 3):
                t = (f - 1) / FPS
                z, giro, u = self.z(t)
                th = -giro
                off = Vector((0, 0, c)) - Matrix.Rotation(yaw, 3, "Z") @ (Matrix.Rotation(th, 3, "X") @ Vector((0, 0, c)))
                key(p.root, f, location=Vector((x, 0, LONA + z)) + off, rotation_euler=(th, 0, yaw))
            p.reposo(1)
            for t0, d, h, v in saltos:
                f0 = fr(t0)
                p.pose(max(1, f0 - 5), hips=(-.7, -.7), knees=(1.2, 1.2), shoulders=((.7, .15), (.7, -.15)), elbows=(-.2, -.2), lean=.25, pelvis_z=-.2)
                p.pose(f0 + 2, shoulders=((-.2, 2.7), (-.2, -2.7)), elbows=(-.1, -.1), lean=-.05)
                if v:
                    a, b = fr(t0 + d * .2), fr(t0 + d * .78)
                    for g in (a, b):
                        p.pose(g, hips=(-1.7, -1.7), knees=(2.0, 2.0), shoulders=((-1.0, .2), (-1.0, -.2)), elbows=(-1.1, -1.1), lean=.35)
                else:
                    p.pose(fr(t0 + d * .5), hips=(-.5, .35), knees=(.9, .5), shoulders=((-.2, 2.2), (-.2, -2.2)), elbows=(-.2, -.2))
                p.pose(fr(t0 + d) - 2, hips=(-.15, -.1), shoulders=((-.2, 1.7), (-.2, -1.7)), elbows=(-.1, -.1))
                p.pose(fr(t0 + d) + 3, hips=(-.6, -.6), knees=(1.1, 1.1), shoulders=((-.2, 1.2), (-.2, -1.2)), elbows=(-.3, -.3), lean=.2, pelvis_z=-.16)
                p.reposo(fr(t0 + d) + 11)
                k = 1                                       # aros que atraviesa la cabeza
                for f in range(f0, fr(t0 + d * .5) + 1):
                    t = (f - 1) / FPS
                    while (j, k) in LUZ and LONA + self.z(t)[0] + alto_p > zaro(k) + .1:
                        enciende(j, k, t)
                        k += 1

        def z(self, t):
            for t0, d, h, v in self.saltos:
                if t0 <= t < t0 + d:
                    u = (t - t0) / d
                    w = max(0.0, min(1.0, (u - .12) / .74))
                    return h * 4 * u * (1 - u), 2 * math.pi * v * w * w * (3 - 2 * w), u
            return .10 * abs(math.sin(t * 5.2 + self.x)), 0.0, 0

        def pos(self, t):
            return Vector((self.x, 0, LONA + self.z(t)[0]))

    def altura(n, alto_p):
        """Altura de salto justa para atravesar n aros."""
        return zaro(n) + .42 - alto_p - LONA if n else zaro(1) - .28 - alto_p - LONA

    G = "gris"

    def montar(sc, nombre, dur, xs, topes, ran=None):
        e = Escena(sc, nombre, dur, ORO_C, ROJO, "A", "B")
        mundo(xs, topes)
        if ran:
            e.ranuras(ran)
        return e

    def pers(e, f, alto_p, x, j, saltos, dur, cara="feliz", sem=1):
        r = f() if callable(f) else f
        p = _alto(r, alto_p)
        p.root["fisica"] = True
        s = Salto(p, x, saltos, dur, alto_p, j)
        p.expresion(1, cara)
        vida(p, dur, sem)
        p.s = s
        return p

    # --- tomas (la cámara está en +y; +x sale a la izquierda)
    def pp(t, p, lado=.35, sube=0.0):
        return dict(t=t, sigue=p.s.pos, de=((lado, 3.2, 1.75), (lado * .5, 2.75, 1.7)), mira=((0, 0, 1.36 + sube), (0, 0, 1.38 + sube)), lente=38)

    def medio(t, p, lado=.6, d=5.2):
        return dict(t=t, sigue=p.s.pos, de=((lado, d, 1.6), (lado * .4, d - .5, 1.5)), mira=((0, 0, 1.0), (0, 0, 1.0)), lente=30)

    def cenital(t, p, lado=.4):
        """Sigue al que salta desde arriba, con la cama elástica abajo."""
        return dict(t=t, sigue=p.s.pos, de=((lado, 2.7, 4.2), (lado * .6, 2.5, 4.0)), mira=((0, 0, 1.0), (0, 0, 1.0)), lente=27)

    def desde_abajo(t, p, lado=.9):
        return dict(t=t, sigue=None, de=((p.s.x + lado, 3.9, .7), (p.s.x + lado * .8, 3.7, .7)), mira=((p.s.x, 0, 3.6), (p.s.x, 0, 4.4)), lente=22)

    def fijo(t, de, mira, lente=28, de2=None, mira2=None):
        return dict(t=t, sigue=None, de=(de, de2 or de), mira=(mira, mira2 or mira), lente=lente)

    X3 = (2.75, 0.0, -2.75)
    INI = [("MBAPPÉ", [(0, "?", G)]), ("CRISTIANO", [(0, "?", G)]), ("LA MÁSCARA", [(0, "?", G)])]

    def s_gancho(sc, dur):
        e = montar(sc, "gancho", dur, X3, (3, 3, 3))
        e.titulo("¿QUIÉN FUE MÁS VECES", "MÁXIMO GOLEADOR?")
        m = pers(e, lambda: MBAPPE("mbappe"), 1.76, X3[0], 0, [(.55, 1.35, altura(1, 1.76), 0)], dur, "feliz", 3)
        c = pers(e, lambda: CR7("cr7"), 1.82, X3[1], 1, [(.0, 1.7, altura(3, 1.82), 1)], dur, "grito", 8)
        c.expresion(fr(1.8), "picaro")
        h, dz, ca = hugo()
        h = pers(e, h, 1.74, X3[2], 2, [(.25, 1.55, altura(2, 1.74), 1)], dur, "picaro", 14)
        jarras(c, fr(2.45))
        jarras(h, fr(3.5))
        e.chapa(2.42, 3.05, "CRISTIANO", c.root, 2.35, ROJO)
        e.chapa(3.1, 3.7, "MBAPPÉ", m.root, 2.35, (24, 48, 150))
        e.cifra(3.92, 9, "¿Y ESTE?", "EL DE LA MÁSCARA", "amarillo", y=1130)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([fijo(0, (1.0, 10.8, 2.4), (0, 0, 3.4), 25, (.6, 10.2, 2.4)), cenital(1.0, c), fijo(1.6, (-1.2, 8.8, 4.6), (0, 0, 2.2), 26, (-.8, 8.4, 4.2)),
                  pp(2.38, c, .35, .2), pp(3.06, m, -.35, .2), medio(3.72, h, .5, 4.6), pp(4.05, h, .2, .2)], latigos=[2.38, 3.06, 3.72],
                 temblores=[(0, 8, .05), (4.05, 6, .04)])
        return e

    def s_cero(sc, dur):
        xs = (4.05, 1.35, -1.35, -4.05)
        e = montar(sc, "cero", dur, xs, (1, 1, 1, 1),
                   [("BENZEMA", [(0, "?", G), (.47, "1", "verde")]), ("LUIS SUÁREZ", [(0, "?", G), (1.41, "1", "verde")]),
                    ("DINHO Y NEYMAR", [(0, "?", G), (3.05, "0", "rojo")])])
        b = pers(e, benzema, 1.8, xs[0], 0, [(.12, .95, altura(1, 1.8), 0)], dur, "grito", 2)
        s = pers(e, suarez, 1.78, xs[1], 1, [(1.02, .95, altura(1, 1.78), 0)], dur, "feliz", 6)
        r = pers(e, lambda: RONALDINHO("dinho"), 1.78, xs[2], 2, [(1.95, .7, altura(0, 1.78), 0)], dur, "feliz", 9)
        n = pers(e, lambda: NEYMAR("ney"), 1.74, xs[3], 3, [(2.4, .7, altura(0, 1.74), 0)], dur, "picaro", 12)
        for p, t in ((r, 2.6), (n, 3.0)):
            p.expresion(fr(t), "sorpresa")
        manos_cabeza(r, fr(3.15))
        manos_cabeza(n, fr(3.2))
        for p, t0, t1, tx in ((b, .05, .7, "BENZEMA"), (s, 1.0, 1.7, "SUÁREZ"), (r, 1.95, 2.45, "RONALDINHO"), (n, 2.5, 3.0, "NEYMAR")):
            e.chapa(t0, t1, tx, p.root, 2.4, ORO_C)
        e.grito(3.08, 9, "¡NINGUNA!", "rojo", 1130)
        e.planos([medio(0, b, -.5, 5.0), cenital(.45, b), medio(1.0, s, .5, 5.0), cenital(1.4, s, -.4), medio(1.92, r, -.4, 4.9), medio(2.48, n, .4, 4.9),
                  fijo(3.02, (-2.7, 6.4, 1.9), (-2.7, 0, 1.55), 27, (-2.7, 5.8, 1.9))], latigos=[0, 1.0, 1.92, 2.48], temblores=[(3.05, 8, .05)])
        return e

    def s_mbappe(sc, dur):
        e = montar(sc, "mbappe", dur, X3, (3, 3, 3), [("MBAPPÉ", [(0, "?", G), (.67, "2", "verde")]), INI[1], INI[2]])
        m = pers(e, lambda: MBAPPE("mbappe"), 1.76, X3[0], 0, [(.15, 1.4, altura(2, 1.76), 1)], dur, "grito", 3)
        m.expresion(fr(1.6), "feliz")
        c = pers(e, lambda: CR7("cr7"), 1.82, X3[1], 1, [], dur, "picaro", 8)
        jarras(c, 1)
        e.chapa(.02, .5, "MBAPPÉ", m.root, 2.4, (24, 48, 150))
        e.cifra(.7, 1.6, "2", "VECES MÁXIMO GOLEADOR", "amarillo", y=1130)
        e.cifra(1.68, 9, "2 DE 2", "TEMPORADAS", "amarillo", y=1130)
        e.planos([medio(0, m, .4, 5.4), cenital(.55, m), desde_abajo(1.05, m, 1.0), pp(1.62, m)], latigos=[0], temblores=[(.7, 6, .03), (1.55, 7, .04)])
        return e

    def s_cris(sc, dur):
        e = montar(sc, "cris", dur, X3, (3, 3, 3), [("MBAPPÉ", [(0, "2", "verde")]), ("CRISTIANO", [(0, "?", G), (.43, "3", "verde")]), INI[2]])
        ya(0, 2)
        c = pers(e, lambda: CR7("cr7"), 1.82, X3[1], 1, [(-.12, 1.2, altura(3, 1.82), 1)], dur, "grito", 8)
        c.expresion(fr(1.05), "feliz")
        brazos_arriba(c, fr(1.5), 1.9)
        pers(e, lambda: MBAPPE("mbappe"), 1.76, X3[0], 0, [], dur, "triste", 3)
        h, dz, ca = hugo()
        h = pers(e, h, 1.74, X3[2], 2, [], dur, "picaro", 14)
        jarras(h, 1)
        e.cifra(.45, 1.2, "3", "CRISTIANO", "rojo", y=1130)
        e.planos([cenital(0, c), desde_abajo(.5, c, .9), pp(.95, c), pp(1.45, h, .3)], latigos=[1.45], temblores=[(.45, 6, .04)])
        return e

    def s_raro(sc, dur):
        e = montar(sc, "raro", dur, X3, (3, 3, 5), [("MBAPPÉ", [(0, "2", "verde")]), ("CRISTIANO", [(0, "3", "verde")]), INI[2]])
        ya(0, 2)
        ya(1, 3)
        h, dz, ca = hugo()
        h = pers(e, h, 1.74, X3[2], 2, [], dur, "picaro", 14)
        c = pers(e, lambda: CR7("cr7"), 1.82, X3[1], 1, [], dur, "feliz", 8)
        c.expresion(fr(2.4), "sorpresa")
        c.cabeza(fr(2.2), .7, 0)
        h.expresion(fr(1.8), "grito")
        # balones que llegan y salen al primer toque hacia los aros
        rng = random.Random(3)
        N, a, b = 17, 1.75, 4.75
        for i in range(N):
            t = a + (b - a) * i / (N - 1)
            s = 1 if i % 2 else -1
            pie = Vector((X3[2] + s * .3, .72, LONA + .42))
            o = pelota(f"vol{i}", .17)
            de = pie + Vector((s * 3.0, 2.2, 1.4))
            u1 = Vector((X3[2] + s * rng.uniform(1.6, 2.6), -7.5, rng.uniform(4.5, 9)))
            key(o, fr(t) - 10, location=de, scale=(.001,) * 3)
            key(o, fr(t) - 9, location=de, scale=(.17,) * 3)
            for k in range(-9, 1, 3):
                u = (k + 9) / 9
                key(o, fr(t) + k, location=de.lerp(pie, u) + Vector((0, 0, .8 * u * (1 - u))))
            for k in range(1, 13):
                u = k / 12
                key(o, fr(t) + k, location=pie.lerp(u1, u) + Vector((s * 1.1 * math.sin(math.pi * u), 0, 1.6 * u * (1 - u))), rotation_euler=(k, k * .7, 0))
            key(o, fr(t) + 13, scale=(.001,) * 3)
            p0 = [(-1.25, .1), (.1, -1.25)][i % 2]          # chuta con una pierna y con la otra
            h.pose(fr(t), hips=p0, knees=(.1, .1), shoulders=((-.5, 1.3), (-.5, -1.3)), elbows=(-.4, -.4), lean=-.1)
            h.pose(fr(t) + 3, hips=(.1, .1), knees=(.5, .5), shoulders=((-.2, 1.1), (-.2, -1.1)), elbows=(-.4, -.4))
        jarras(h, fr(4.98))
        jarras(h, 1)
        e.cifra(1.85, 3.3, "{}", "GOLES EN UNA LIGA", "amarillo", [(1.85, 0), (2.9, 38)], y=1130)
        e.cifra(3.36, 4.35, "38", "GOLES EN UNA LIGA", "amarillo", y=1130)
        e.cifra(4.42, 9, "1 TOQUE", "¡TODOS!", "amarillo", y=1130)
        cara = dict(t=0, sigue=h.s.pos, de=((.3, 3.6, 1.8), (.15, 2.5, 1.7)), mira=((0, 0, 1.45), (0, 0, 1.5)), lente=40)
        pie = dict(t=4.4, sigue=h.s.pos, de=((1.4, 4.5, 1.5), (1.1, 4.2, 1.4)), mira=((0, .2, 1.05), (0, .2, 1.05)), lente=29)
        e.planos([cara, medio(1.15, h, -.7, 5.6), pp(2.2, h, .3), fijo(2.85, (-1.0, 7.4, 2.8), (-1.7, 0, 1.7), 27, (-.8, 6.9, 2.6)), pp(3.4, c, .3),
                  medio(3.9, h, .8, 4.9), pie, pp(4.88, h, .2)], latigos=[1.15, 3.4], temblores=[(1.85, 7, .04), (4.42, 7, .05)])
        return e

    def s_quien(sc, dur):
        e = montar(sc, "quien", dur, X3, (3, 3, 5), [("MBAPPÉ", [(0, "2", "verde")]), ("CRISTIANO", [(0, "3", "verde")]),
                                                  ("HUGO SÁNCHEZ", [(0, "?", G), (2.5, "5", "verde")])])
        ya(0, 2)
        ya(1, 3)
        h, dz, ca = hugo()
        h = pers(e, h, 1.74, X3[2], 2, [(1.3, 2.0, altura(5, 1.74), 3)], dur, "picaro", 14)
        h.expresion(fr(.35), "feliz")
        # se quita el disfraz de golpe
        key(dz, 1, location=(0, 0, 0), rotation_euler=(0, 0, 0))
        key(dz, fr(.12), location=(0, 0, 0), rotation_euler=(0, 0, 0))
        for k in range(1, 12):
            u = k / 11
            key(dz, fr(.12) + k, location=(-1.6 * u, -.5 * u, 2.6 * u - .9 * u * u), rotation_euler=(-1.5 * u, -2.6 * u, 0))
        key(dz, fr(.12) + 11, scale=(1, 1, 1))
        key(dz, fr(.12) + 12, scale=(.001,) * 3)
        key(ca, fr(.15), location=(0, 0, 0), scale=(1, 1, 1))
        key(ca, fr(.45), location=(.4, 2.2, 1.8), scale=(1, 1, 1))
        key(ca, fr(.45) + 1, scale=(.001,) * 3)
        h.pose(fr(.12), shoulders=((-.3, .3), (-2.6, -.3)), elbows=(-.3, -.9))
        h.pose(fr(.35), shoulders=((-.3, .3), (-.3, -2.4)), elbows=(-.3, -.2))
        c = pers(e, lambda: CR7("cr7"), 1.82, X3[1], 1, [], dur, "sorpresa", 8)
        c.cabeza(1, .7, 0)
        e.chapa(.5, 1.25, "HUGO SÁNCHEZ", h.root, 2.4, (110, 60, 190))
        e.cifra(2.52, 9, "5", "HUGO SÁNCHEZ", "amarillo", y=1130)
        e.fx("destello", t0=.14, dur=.16)
        e.planos([pp(0, h, .25), medio(.75, h, .5, 5.0), desde_abajo(1.35, h, .8), cenital(1.8, h), dict(t=2.35, sigue=h.s.pos, de=((.7, 5.6, 2.0), (.5, 5.2, 1.9)), mira=((0, 0, .9), (0, 0, .9)), lente=30)],
                 latigos=[.75], temblores=[(.14, 7, .05), (2.52, 8, .05)])
        return e

    def s_cierre(sc, dur):
        xs = (4.05, 1.35, -1.35, -4.05)
        e = montar(sc, "cierre", dur, xs, (3, 5, 6, 8), [("HUGO SÁNCHEZ", [(0, "5", "verde")]), ("ZARRA", [(0, "?", G), (3.13, "6", "verde")]),
                                                       ("MESSI", [(0, "?", G), (4.23, "8", "verde")])])
        ya(0, 3)
        ya(1, 5)
        c = pers(e, lambda: CR7("cr7"), 1.82, xs[0], 0, [], dur, "triste", 8)
        c.expresion(fr(1.6), "sorpresa")
        h, dz, ca = hugo()
        for o in (dz, ca):
            key(o, 1, scale=(.001,) * 3)
        h = pers(e, h, 1.74, xs[1], 1, [(.75, 1.5, altura(2, 1.74), 2)], dur, "feliz", 14)
        h.expresion(fr(4.3), "sorpresa")
        z = pers(e, zarra, 1.78, xs[2], 2, [(2.35, 1.75, altura(6, 1.78), 1)], dur, "enfadado", 20)
        z.expresion(fr(2.4), "grito")
        m = pers(e, lambda: MESSI("messi"), 1.7, xs[3], 3, [(3.4, 2.3, altura(8, 1.7), 0)], dur, "picaro", 26)
        m.expresion(fr(3.4), "grito")
        m.expresion(fr(4.3), "feliz")
        e.cifra(.47, .95, "3", "CRISTIANO", "rojo", y=1130)
        e.cifra(1.45, 2.4, "5", "HUGO SÁNCHEZ", "amarillo", y=1130)
        e.cifra(3.15, 3.7, "6", "ZARRA", "blanco", y=1130)
        e.cifra(4.25, 9, "8", "MESSI", "celeste", y=1130)
        confeti_desde((xs[3], .4, zaro(8) + .5), 2.6, 3.5, 170, fr(4.2), fr(dur) + 20, 21)
        e.fx("golpe", t0=4.25, dur=.35)
        e.planos([medio(0, c, -.4, 4.9), medio(.95, h, .5, 5.2), pp(1.95, h, .3), medio(2.35, z, .5, 5.2), cenital(2.8, z), desde_abajo(3.42, m, 1.0),
                  cenital(3.8, m), dict(t=4.25, sigue=m.s.pos, de=((.5, 3.7, 1.9), (.3, 3.3, 1.8)), mira=((0, 0, 1.15), (0, 0, 1.15)), lente=33),
                  fijo(4.75, (-1.5, 14.5, 6.0), (-.6, 0, 5.6), 23, (-1.4, 14.0, 6.0))], latigos=[0, .95, 2.35, 3.42], temblores=[(3.15, 7, .04), (4.25, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
