"""206 «Goles de Cristiano o goles a Memo Ochoa»: dos columnas que brotan del césped en un estadio con tormenta; cada gol las sube.
Guion: guiones/206_cristiano_memo_ochoa.yaml. Motor: duelo.py. Cristiano 992 (450+145+101+144+146+5 y uno más del 23-12-2026).
Ochoa en clubes 1.096 (América 525, Ajaccio 186, España 101, Bélgica 113, Italia 77, Portugal y Chipre 94); con México, más de 100."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

ROJ, AMA = (205, 26, 48), (214, 150, 0)
H = 0.0066                                    # metros por gol
XC, XO, RC = 1.75, -1.75, 1.12                # columnas (+x sale a la izquierda en cámara)

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, pelota
    from .famosos import CR7, diadema
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .video_iberia import fiesta
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def ochoa():
        """Melena de rizos con cinta, amarillo y guantes."""
        p = Personaje("ochoa", kit=(250, 196, 20), num="13", pelo="rizos", pelo_col=(36, 22, 14), piel=(224, 174, 134), ojos=(60, 40, 24),
                      pantalon=(24, 26, 34), medias=(250, 196, 20), ribete=(24, 26, 34), guantes=True).build()
        m = mat("ochoa_rizo", srgb(40, 25, 16), .55)
        bpy.context.view_layer.update()
        inv = p.neck.matrix_world.inverted()
        rng = random.Random(13)
        for i in range(44):
            a, el = rng.uniform(0, 6.28), rng.uniform(-.45, 1.2)
            d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
            if d.y < -.25 and el < .85:
                continue
            o = esfera(f"ochoa_r{i}", HEAD_C + d * (HEAD_R + .085), (rng.uniform(.1, .135),) * 3, m, None, 14)
            o.parent = p.neck
            o.matrix_parent_inverse = inv
        diadema(p, (250, 250, 250))
        return p

    def mundo(dur):
        degradado([(0.0, (10, 30, 40)), (0.5, (30, 66, 86)), (0.62, (22, 40, 72)), (1.0, (10, 14, 40))], 0.62)
        cs, cs2 = mat("cesped", srgb(34, 128, 78), .55, coat=.35), mat("cesped2", srgb(26, 106, 66), .5, coat=.35)
        for i in range(18):
            _caja(f"cs{i}", (0, 8 - i * 1.6, -.1), (30, 1.6, .2), (cs, cs2)[i % 2])
        li = mat("linea_c", srgb(236, 250, 244), .5)
        _torno("circulo", [(4.4, .004), (4.4, .012), (4.55, .012), (4.55, .004)], li, 64)
        _caja("medio", (0, 0, .004), (30, .14, .012), li)
        # charcos
        for i, (x, y, r) in enumerate(((3.6, 2.9, .7), (-3.3, 3.1, .9), (.4, 3.5, .6), (-.3, -2.8, 1.0), (4.6, -1.2, .8))):
            esfera(f"charco{i}", (x, y, .004), (r, r * .6, .008), mat("charco", srgb(90, 160, 190), .04, coat=1.0), seg=24)
        rng = random.Random(5)
        pcs = [(214, 60, 70), (60, 130, 220), (230, 180, 50), (240, 240, 244), (60, 170, 120), (150, 90, 210)]
        cu = [esfera(f"pb{i}", (0, 0, -40), (.3, .26, .42), mat(f"ropa{i}", srgb(*c), .8), seg=10) for i, c in enumerate(pcs)]
        ca = [esfera(f"ph{i}", (0, 0, -40), (.22, .22, .23), mat(f"cara{i}", srgb(*c), .7), seg=10) for i, c in enumerate(((240, 196, 160), (150, 100, 66), (210, 158, 118)))]
        gr = [_vacio(f"grupo{i}") for i in range(5)]
        for i, g in enumerate(gr):
            for f in range(1, fr(dur) + 6, 4):
                key(g, f, location=(0, 0, .2 * abs(math.sin(f * .17 + i * 1.3))))
        for fila in range(9):
            r = 13.5 + fila * 1.0
            _torno(f"grada{fila}", [(r - .5, -.3), (r - .5, .7 + fila * .8), (r + .5, .7 + fila * .8), (r + .5, -.3)], mat(f"grada{fila % 2}", srgb(*((18, 74, 84), (24, 92, 100))[fila % 2]), .8), 48)
            n = int(2 * math.pi * r / 1.0)
            for i in range(n):
                a = 2 * math.pi * i / n + fila * .2
                if math.sin(a) > .35:
                    continue
                g = rng.choice(gr)
                p = Vector((r * math.cos(a), r * math.sin(a), 1.1 + fila * .8))
                copia(rng.choice(cu), f"pu{fila}_{i}", p, padre=g)
                copia(rng.choice(ca), f"pc{fila}_{i}", p + Vector((0, 0, .54)), padre=g)
        _torno("valla", [(12.6, 0), (12.6, .8), (12.75, .8), (12.75, 0)], mat("valla", srgb(20, 130, 120), .4, emit=.35), 64)
        _torno("cubierta", [(17, 9.6), (24, 10.6), (24, 10.9), (17, 9.9)], mat("cubierta", srgb(200, 220, 230), .5), 48)
        # torres de focos con haz
        fo, ha = mat("foco", srgb(255, 250, 230), .4, emit=9), mat("haz", srgb(210, 235, 255), .5, emit=1.0)
        ha.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .05
        for i, x in enumerate((-10, -3.6, 3.6, 10)):
            y = -17 + abs(x) * .45
            _cilindro(f"torre{i}", (x, y, 0), (x, y, 12.5), .16, mat("torre", srgb(150, 165, 180), .5))
            _caja(f"panel{i}", (x, y + .1, 13.1), (2.5, .2, 1.5), mat("panel", srgb(40, 50, 64), .6))
            for k in range(8):
                esfera(f"fo{i}{k}", (x - .9 + (k % 4) * .6, y + .25, 12.8 + (k // 4) * .62), (.23, .1, .23), fo, seg=12)
            h = _torno(f"haz{i}", [(.7, 0), (3.6, -18)], ha, 24, (x, y + .3, 13))
            h.rotation_euler = (.75, 0, -math.atan2(-x, 17) * .6)
        # lluvia
        ll = mat("lluvia", srgb(200, 230, 250), .3, emit=.5)
        ll.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .5
        base = _caja("gota", (0, 0, -60), (.012, .012, .55), ll)
        gl = [_vacio(f"gl{i}") for i in range(6)]
        for i in range(620):
            copia(base, f"go{i}", (rng.uniform(-8, 8), rng.uniform(-9, 7), rng.uniform(0, 16)), padre=gl[i % 6])
        for i, g in enumerate(gl):
            for f in range(1, fr(dur) + 4):
                key(g, f, location=(0, 0, -(((f * .46 + i * .5) % 3.0))))

    TRAMOS_C = ((450, (250, 250, 252)), (595, (214, 30, 44)), (696, (30, 30, 36)), (840, (250, 210, 40)), (992, (0, 130, 80)))
    TRAMOS_O = ((525, (255, 214, 50)), (711, (220, 50, 50)), (812, (110, 190, 240)), (925, (200, 40, 40)), (1002, (130, 40, 60)), (1096, (40, 110, 220)), (1240, (0, 130, 80)))

    def columna(n, x, claves, tramos, dur, arcoiris=None):
        """Columna de discos de color (uno cada 24 goles) con filo dorado que sube con el contador."""
        r = _vacio(f"col{n}", (x, 0, 0))
        oro = mat("oro_col", srgb(255, 190, 50), .22, coat=.7)
        cs = mat("cesped_c", srgb(60, 170, 90), .8)
        _cilindro(f"{n}_tapa", (0, 0, -.16), (0, 0, -.02), RC + .12, oro, r, 56)
        _cilindro(f"{n}_ces", (0, 0, -.03), (0, 0, .012), RC + .02, cs, r, 56)
        paso = 24
        tot = tramos[-1][0]
        for k in range(tot // paso + 3):
            g = k * paso                                   # el disco k está a k*paso goles del suelo cuando se llega a esa altura
            col = next((c for v, c in tramos if g < v), tramos[-1][1])
            m = mat(f"d{n}{col}", srgb(*col), .35, coat=.5)
            _cilindro(f"{n}_d{k}", (0, 0, -.2 - k * paso * H - paso * H + .02), (0, 0, -.2 - k * paso * H), RC, m, r, 48)
            _cilindro(f"{n}_f{k}", (0, 0, -.2 - k * paso * H - .02), (0, 0, -.2 - k * paso * H + .015), RC + .045, oro, r, 48)
        z = lambda t: .22 + valor(claves, t) * H
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            key(r, f, location=(x, 0, z(t)))
        # tierra que salta en la base mientras sube
        rng = random.Random(len(n) + int(x * 10))
        ti = mat("tierra", srgb(96, 62, 40), .9)
        for i in range(26):
            a = 2 * math.pi * i / 26
            s = rng.uniform(.1, .24)
            esfera(f"{n}_t{i}", (x + (RC + .12) * math.cos(a), (RC + .12) * math.sin(a), 0), (s, s, s * .7), ti, seg=8)
        return r, z

    def porteria(n, padre):
        """Portería pequeña a su espalda, con red."""
        bl, re = mat("poste", srgb(250, 250, 252), .3, coat=.6), mat("red", srgb(230, 240, 250), .7)
        for s in (-1, 1):
            _cilindro(f"{n}p{s}", (s * .98, -.55, 0), (s * .98, -.55, 2.5), .05, bl, padre)
        _cilindro(f"{n}l", (-.98, -.55, 2.5), (.98, -.55, 2.5), .05, bl, padre)
        for i in range(9):
            x = -.98 + i * .245
            _cilindro(f"{n}r{i}", (x, -.6, 2.5), (x * .95, -1.0, .05), .009, re, padre, 6)
        for i in range(9):
            z = .1 + i * .29
            y = -1.0 + .4 * z / 2.5
            _cilindro(f"{n}h{i}", (-.96, y, z), (.96, y, z), .009, re, padre, 6)

    def le_meten(padre, t0, t1, n, sem):
        """Balones que llegan de frente y entran junto a él, sin tocarlo."""
        rng = random.Random(sem)
        for i in range(n):
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            s = 1 if i % 2 else -1
            b = pelota(f"gol{sem}_{i}", .15)
            b.parent = padre
            a = Vector((s * rng.uniform(1.4, 3.0), 6.5, rng.uniform(1.5, 4)))
            m = Vector((s * rng.uniform(.64, .8), .1, rng.uniform(.5, 2.2)))
            d = Vector((m.x * .95, -.86, m.z * .96))
            key(b, fr(t) - 1, scale=(.001,) * 3, location=a)
            key(b, fr(t), scale=(.15,) * 3)
            for k in range(0, 13, 2):
                key(b, fr(t) + k, location=a.lerp(m, k / 12), rotation_euler=(-k * .5, 0, k * .2))
            key(b, fr(t) + 14, location=d)
            for k, z in ((20, .55), (24, .17), (27, .26), (30, .16)):
                key(b, fr(t) + k, location=(d.x, d.y, max(.16, min(d.z, d.z * z + .1))))
            key(b, fr(t) + 40, scale=(.15,) * 3)
            key(b, fr(t) + 41, scale=(.001,) * 3)

    def mete(p, padre, t0, t1, n, sem):
        """Cristiano remata a la lluvia un balón tras otro."""
        for i in range(n):
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            s = 1 if i % 2 else -1
            b = pelota(f"tir{sem}_{i}", .16)
            b.parent = padre
            pie = Vector((s * .2, .62, .32))
            de = Vector((s * 2.6, 1.2, 1.6))
            al = Vector((s * 2.0, 8.0, 2.4 + i % 3))
            key(b, fr(t) - 9, scale=(.001,) * 3, location=de)
            key(b, fr(t) - 8, scale=(.16,) * 3)
            for k in range(-8, 1, 2):
                u = (k + 8) / 8
                key(b, fr(t) + k, location=de.lerp(pie, u))
            for k in range(2, 11, 2):
                key(b, fr(t) + k, location=pie.lerp(al, k / 10), rotation_euler=(k, 0, 0))
            key(b, fr(t) + 11, scale=(.001,) * 3)
            p.pose(fr(t), hips=((-1.2, .15) if s < 0 else (.15, -1.2)), knees=(.15, .15), shoulders=((-.5, 1.2), (-.5, -1.2)), elbows=(-.4, -.4), lean=-.1)
            p.pose(fr(t) + 4, hips=(.1, .1), knees=(.5, .5), shoulders=((-.1, .9), (-.1, -.9)), elbows=(-.4, -.4), lean=.06)
        p.reposo(fr(t1) + 12)

    def montar(sc, nombre, dur, cc, co):
        e = Escena(sc, nombre, dur, ROJ, AMA, "GOLES DE CRISTIANO", "GOLES A MEMO OCHOA")
        mundo(dur)
        e.kc, e.zc = columna("c", XC, cc, TRAMOS_C, dur)
        e.ko, e.zo = columna("o", XO, co, TRAMOS_O, dur)
        porteria("po", e.ko)
        e.c, e.o = _alto(CR7("cr7"), 1.84), _alto(ochoa(), 1.82)
        for p, k, z, x, sem in ((e.c, e.kc, e.zc, XC, 3), (e.o, e.ko, e.zo, XO, 17)):
            p.root["fisica"] = True
            p.reposo(1)
            for f in range(1, fr(dur) + 6):
                key(p.root, f, location=(x, .12, z((f - 1) / FPS) + .012), rotation_euler=(0, 0, math.pi))
            vida(p, dur, sem)
            p.pos = lambda t, z=z, x=x: Vector((x, .12, z(t)))
        e.mid = lambda t: Vector((0, 0, max(e.zc(t), e.zo(t))))
        e.marcador(cc, co)
        return e

    def guardia(p, t0, t1):
        """Portero en guardia, balanceándose y sacando las manos a un lado y a otro."""
        k = 0
        t = t0
        while t < t1:
            s = 1 if k % 2 else -1
            p.pose(fr(t), hips=(-.45, -.45), knees=(.75, .75), shoulders=((-.7, 1.1 + .6 * s), (-.7, -1.1 + .6 * s)), elbows=(-.4, -.4), lean=.12, pelvis_z=-.13, twist=.12 * s)
            t += .22
            k += 1

    def pp(t, p, lado=.35, sube=0.12):
        return dict(t=t, sigue=p.pos, de=((lado, 3.4, 1.65), (lado * .5, 2.9, 1.6)), mira=((0, 0, 1.38 + sube), (0, 0, 1.4 + sube)), lente=38)

    def medio(t, p, lado=.6, d=5.4):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.7), (lado * .5, d - .6, 1.6)), mira=((0, 0, .95), (0, 0, .95)), lente=30)

    def bajo(t, p, lado=.8):
        """Contrapicado con la columna subiendo hacia la tormenta."""
        return dict(t=t, sigue=p.pos, de=((lado, 4.4, -.3), (lado * .8, 4.1, -.2)), mira=((0, 0, 1.05), (0, 0, 1.1)), lente=27)

    def picado(t, p, lado=.8):
        return dict(t=t, sigue=p.pos, de=((lado, 3.9, 4.9), (lado * .7, 3.6, 4.6)), mira=((0, 0, .7), (0, 0, .7)), lente=27)

    def ambos(t, e, d=8.6, z=1.9, baja=0.0, lado=.6):
        return dict(t=t, sigue=e.mid, de=((lado, d, z), (lado * .3, d - .8, z - .2)), mira=((0, 0, .5 - baja), (0, 0, .5 - baja)), lente=27)

    def rayo(e, *ts):
        for t in ts:
            e.fx("destello", t0=t, dur=.16)

    def s_gancho(sc, dur):
        e = montar(sc, "gancho", dur, [(0, 180), (dur + .3, 420)], [(0, 150), (dur + .3, 440)])
        e.meta["marcador"] = None
        e.titulo("¿GOLES DE CR7", "O GOLES A OCHOA?")
        e.c.expresion(1, "grito")
        e.o.expresion(1, "grito")
        e.o.expresion(fr(2.4), "sorpresa")
        guardia(e.o, .1, 2.2)
        manos_cabeza(e.o, fr(2.55))
        mete(e.c, e.kc, .35, 1.4, 4, 1)
        le_meten(e.ko, .0, 2.6, 9, 2)
        e.chapa(1.28, 1.95, "CRISTIANO", e.c.root, 2.5, ROJ)
        e.chapa(2.6, 9, "MEMO OCHOA", e.o.root, 2.6, AMA)
        rayo(e, .06)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([ambos(0, e, 7.4), pp(1.25, e.c, .35, .34), medio(1.95, e.o, -.6), pp(2.6, e.o, -.3, .42)], latigos=[1.25, 1.95], temblores=[(0, 9, .06)])
        return e

    def s_madrid(sc, dur):
        e = montar(sc, "madrid", dur, [(0, 0), (.6, 0), (1.95, 450)], [(0, 0)])
        c = e.c
        c.expresion(1, "enfadado")
        c.expresion(fr(1.1), "grito")
        c.expresion(fr(2.0), "feliz")
        mete(c, e.kc, .85, 1.75, 4, 3)
        jarras(e.o, 1)
        e.o.expresion(1, "picaro")
        e.chapa(.1, .8, "CRISTIANO", c.root, 2.5, ROJ)
        e.cifra(.98, 9, "{}", "CON EL REAL MADRID", "blanco", [(.6, 0), (1.95, 450)], y=1130)
        e.planos([medio(0, c, .7), bajo(.7, c), picado(1.35, c), pp(1.95, c)], latigos=[0], temblores=[(.6, 26, .03), (1.95, 7, .05)])
        return e

    def s_total(sc, dur):
        c0 = [(0, 450), (.5, 450), (1.05, 595), (1.3, 595), (1.75, 696), (2.0, 696), (2.35, 840), (2.45, 840), (3.0, 986), (3.15, 992)]
        e = montar(sc, "total", dur, c0, [(0, 0)])
        c = e.c
        c.expresion(1, "grito")
        c.expresion(fr(3.15), "feliz")
        mete(c, e.kc, .55, 2.7, 8, 4)
        brazos_arriba(c, fr(3.35), 2.3)
        e.o.expresion(fr(1), "sorpresa")
        for t0, t1, tx, sub in ((.54, 1.28, "+145", "MANCHESTER UNITED"), (1.32, 2.0, "+101", "JUVENTUS"), (2.03, 2.4, "+144", "AL NASSR"), (2.43, 3.0, "+146", "PORTUGAL")):
            e.cifra(t0, t1, tx, sub, "blanco", y=1130)
        e.cifra(3.08, 9, "992", "Nº 1 DE LA HISTORIA", "rojo", y=1130)
        rayo(e, 3.08)
        e.fx("golpe", t0=3.08, dur=.35)
        e.planos([bajo(0, c, -.8), pp(.9, c), picado(1.35, c, -.7), bajo(2.0, c, .9), medio(2.5, c, .5, 4.8), pp(3.08, c, .3), ambos(3.75, e, 9.5, 2.2, 2.2)],
                 latigos=[0], temblores=[(.55, 14, .03), (1.35, 10, .03), (2.0, 24, .03), (3.08, 9, .07)])
        return e

    def s_memo(sc, dur):
        co = [(0, 0), (1.1, 0), (2.7, 525), (3.2, 525), (4.2, 711)]
        e = montar(sc, "memo", dur, [(0, 992)], co)
        o = e.o
        o.expresion(1, "enfadado")
        o.expresion(fr(1.4), "grito")
        o.expresion(fr(2.75), "dolor")
        o.expresion(fr(3.3), "grito")
        o.expresion(fr(4.3), "sorpresa")
        guardia(o, .9, 4.2)
        manos_cabeza(o, fr(4.4))
        le_meten(e.ko, .85, 2.5, 16, 5)
        le_meten(e.ko, 2.95, 4.0, 10, 6)
        e.chapa(.33, 1.0, "MEMO OCHOA", o.root, 2.6, AMA)
        e.cifra(1.66, 3.2, "{}", "LE METEN EN EL AMÉRICA", "amarillo", [(1.1, 0), (2.7, 525)], y=1130)
        e.cifra(3.3, 9, "+{}", "EN EL AJACCIO", "amarillo", [(3.2, 0), (4.15, 186)], y=1130)
        e.planos([medio(0, o, -.6), pp(.85, o, -.3, .16), bajo(1.45, o, -.8), picado(2.1, o, -.6), pp(2.72, o, .3, .16), medio(3.22, o, .6, 5.0), pp(4.2, o, -.25, .16)],
                 latigos=[0, 3.22], temblores=[(1.2, 44, .03), (3.3, 26, .03)])
        return e

    def s_clubes(sc, dur):
        co = [(0, 711), (.55, 711), (1.15, 812), (1.3, 812), (1.8, 925), (1.93, 925), (2.35, 1002), (2.45, 1002), (3.4, 1096)]
        e = montar(sc, "clubes", dur, [(0, 992)], co)
        o, c = e.o, e.c
        o.expresion(1, "grito")
        o.expresion(fr(3.45), "sorpresa")
        guardia(o, 0, 3.2)
        le_meten(e.ko, 0, 3.1, 26, 7)
        c.expresion(1, "picaro")
        c.expresion(fr(2.2), "sorpresa")
        c.cabeza(fr(1.9), 0, 0)
        c.cabeza(fr(2.2), -.8, 0)
        manos_cabeza(c, fr(3.0))
        for t0, t1, tx in ((.6, 1.3, "ESPAÑA"), (1.34, 1.93, "BÉLGICA"), (1.96, 2.45, "ITALIA"), (2.48, 2.92, "PORTUGAL"), (2.94, 3.42, "CHIPRE")):
            e.cifra(t0, t1, tx, "", "blanco", y=1130)
        e.cifra(3.47, 9, "1.096", "Y SOLO EN CLUBES", "amarillo", y=1130)
        rayo(e, 3.47)
        e.fx("golpe", t0=3.47, dur=.35)
        e.planos([bajo(0, o, -.8), medio(.6, o, .6, 5.0), picado(1.3, o, .6), ambos(1.9, e, 7.6, 2.0), pp(2.5, c, .3), bajo(2.95, o, .8), ambos(3.45, e, 7.2, 1.6), pp(4.1, o, -.3, .16)],
                 latigos=[0], temblores=[(.6, 80, .025), (3.47, 10, .07)])
        return e

    def s_raro(sc, dur):
        co = [(0, 1096), (2.7, 1096), (3.75, 1196)]
        e = montar(sc, "raro", dur, [(0, 992)], co)
        o, c = e.o, e.c
        o.expresion(1, "picaro")
        o.expresion(fr(1.15), "sorpresa")
        o.expresion(fr(2.75), "grito")
        guardia(o, 2.5, 3.8)
        le_meten(e.ko, 2.35, 3.4, 10, 8)
        c.expresion(1, "triste")
        c.expresion(fr(1.4), "sorpresa")
        e.cifra(1.18, 2.7, "¡FALTA MÉXICO!", "", "verde", y=1130)
        e.cifra(3.25, 9, "+100", "CON SU SELECCIÓN", "verde", y=1130)
        cara = dict(t=0, sigue=o.pos, de=((-.3, 3.6, 1.8), (-.12, 2.3, 1.65)), mira=((0, 0, 1.62), (0, 0, 1.72)), lente=38)
        e.planos([cara, medio(1.15, o, -.6, 5.0), pp(1.9, c, .3), bajo(2.6, o, -.8), picado(3.25, o, -.5), pp(3.7, o, .3, .16)], latigos=[1.15, 1.9], temblores=[(2.7, 30, .03), (3.75, 8, .05)])
        return e

    def s_cierre(sc, dur):
        e = montar(sc, "cierre", dur, [(0, 992)], [(0, 1196)])
        o, c = e.o, e.c
        c.expresion(1, "picaro")
        c.expresion(fr(1.6), "sorpresa")
        c.expresion(fr(2.3), "triste")
        jarras(c, 1)
        jarras(c, fr(1.3))
        manos_cabeza(c, fr(1.75))
        o.expresion(1, "sorpresa")
        o.expresion(fr(2.5), "feliz")
        fiesta(o, fr(2.55), fr(dur) + 6, tuple(o.pos(0)), math.pi, .2)
        confeti_desde((XO, .8, e.zo(0)), 2.6, 4.0, 150, fr(2.6), fr(dur) + 20, 21)
        e.cifra(.3, 1.5, "992", "CRISTIANO", "rojo", y=1130)
        e.cifra(1.66, 2.5, "¡PIERDE!", "", "rojo", y=1130)
        e.cifra(2.62, 9, "+{}", "LE METIERON A OCHOA", "amarillo", [(2.6, 1000), (2.9, 1196)], y=1130)
        rayo(e, 1.65, 2.62)
        e.fx("golpe", t0=2.62, dur=.35)
        e.planos([pp(0, c), bajo(.75, c), pp(1.6, c, .3), medio(2.35, o, -.5, 5.0), ambos(2.95, e, 8.0, 2.0, .3)], latigos=[0, 2.35], temblores=[(1.65, 8, .06), (2.62, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
