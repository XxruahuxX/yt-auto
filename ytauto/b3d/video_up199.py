"""199 «Messi solo o Portugal con Cristiano»: torres de copas que crecen desde el mar; cada título es una copa más.
Guion: guiones/199_messi_portugal.yaml. Motor: duelo.py.
Portugal 3 + Cristiano en clubes 35 (Madrid 16, United 10, Juventus 5, Al-Nassr 3, Sporting 1) = 38. Messi 46 = 35 + 3 + 4 + 4."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

ROJO, CEL = (214, 26, 48), (30, 120, 210)
H = 0.42                                      # alto de cada copa
XP, XM = 1.45, -1.45                          # +x sale a la izquierda en cámara
Z0 = 0.35

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes
    from .famosos import CR7, MESSI
    from .personaje import Personaje
    from .video_iberia import fiesta
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def compa(n, pelo, col, num):
        return Personaje(n, kit=(200, 16, 46), num=num, pelo=pelo, pelo_col=col, piel=(226, 176, 138), ojos=(60, 90, 60),
                         pantalon=(0, 105, 62), medias=(200, 16, 46), ribete=(0, 105, 62)).build()

    def _mar():
        m = mat("mar", srgb(20, 170, 200), .08, coat=.5)
        nt = m.node_tree
        no, bu, tc = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = .55, 2
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = .35, .6
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        nt.links.new(mp.outputs[0], no.inputs["Vector"])
        nt.links.new(no.outputs[0], bu.inputs["Height"])
        nt.links.new(bu.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
        for f, y in ((1, 0), (300, 7)):
            mp.inputs["Location"].default_value = (y * .4, y, y * .2)
            mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        return m

    def palmera(n, x, y, z, h, rng):
        tr, ho = mat("tronco_p", srgb(170, 116, 66), .8), mat("hoja_p", srgb(50, 170, 70), .7)
        ant, inc = Vector((x, y, z)), rng.uniform(-.5, .5)
        for k in range(6):
            q = Vector((x + inc * ((k + 1) / 6) ** 2 * h * .4, y, z + h * (k + 1) / 6))
            _cilindro(f"{n}_t{k}", tuple(ant), tuple(q), .2 - .015 * k, tr)
            ant = q
        for i in range(8):
            a = i * math.pi / 4 + rng.uniform(-.2, .2)
            for k in range(4):
                r = .35 + k * .5
                o = esfera(f"{n}_h{i}{k}", ant + Vector((r * math.cos(a), r * math.sin(a), .25 + .22 * k - .17 * k * k)),
                           (.36, .2 - .03 * k, .05), ho, seg=10)
                o.rotation_euler = (0, -.35 + k * .33, a)
        for i in range(3):
            esfera(f"{n}_c{i}", ant + Vector((.2 * math.cos(i * 2.1), .2 * math.sin(i * 2.1), -.1)), (.14,) * 3, tr, seg=10)

    def barco(x, y):
        ma, ve = mat("casco", srgb(120, 66, 36), .7), mat("vela", srgb(255, 246, 230), .8)
        r = _vacio("barco", (x, y, 0))
        c = esfera("b_casco", (0, 0, .9), (4.6, 1.5, 1.9), ma, r)
        _caja("b_cub", (0, 0, 1.75), (7.4, 2.3, .9), ma, r, bisel=.2)
        for i, (mx, mh) in enumerate(((-1.9, 7), (1.4, 8.4))):
            _cilindro(f"b_m{i}", (mx, 0, 2), (mx, 0, 2 + mh), .14, ma, r)
            for k in range(2):
                v = esfera(f"b_v{i}{k}", (mx, .35, 3.9 + k * 2.5), (1.6 - .35 * k, .32, 1.1), ve, r)
        _caja("b_ban", (1.4 + .75, 0, 10.1), (1.4, .06, .8), mat("negra", srgb(20, 20, 26), .6), r)
        for f in range(1, 260, 12):
            key(r, f, rotation_euler=(.04 * math.sin(f * .05), .05 * math.sin(f * .04), .25), location=(x + f * .012, y, .12 * math.sin(f * .06)))
        return c

    def mundo():
        degradado([(0.0, (30, 160, 190)), (0.49, (255, 244, 214)), (0.57, (150, 226, 240)), (0.72, (60, 170, 240)),
                   (1.0, (30, 100, 220))], 0.95)
        _caja("mar_p", (0, -40, -.2), (400, 300, .2), _mar())
        rng = random.Random(6)
        ar, ve = mat("arena", srgb(250, 220, 150), .95), mat("selva", srgb(70, 175, 80), .9)
        for i, (x, y, r) in enumerate(((-10, -19, 6), (12, -24, 7.5), (-24, -40, 10), (27, -46, 11), (2, -62, 13))):
            esfera(f"isla{i}", (x, y, -.6), (r, r * .7, 1.3), ar)
            esfera(f"selva{i}", (x, y - .5, .1), (r * .62, r * .45, r * .42), ve)
            for k in range(3):
                palmera(f"pal{i}{k}", x + rng.uniform(-.65, .65) * r, y + r * .45 + rng.uniform(-.6, .3), .3, rng.uniform(4.2, 6), rng)
        barco(8.5, -15)
        nubes(24, ((-30, 30), (-42, -14), (7, 30)), 9)
        # aletas de tiburón dando vueltas
        gr = mat("tiburon", srgb(96, 110, 134), .4)
        for i in range(3):
            pv = _vacio(f"giro{i}", (0, 0, 0))
            a = _torno(f"aleta{i}", [(0, 0), (.42, 0), (.3, .3), (.05, .72), (0, .74)], gr, 12, (3.4 + i * .9, 0, -.16), pv)
            a.scale = (.28, 1, 1)
            for f in (1, 260):
                key(pv, f, rotation_euler=(0, 0, i * 2.1 + f * .02 * (1 if i % 2 else -1)))
        # gaviotas
        bl = mat("gaviota", srgb(255, 255, 255), .7)
        for i in range(7):
            g = _vacio(f"gav{i}", (0, 0, 0))
            esfera(f"gv{i}", (0, 0, 0), (.13, .3, .12), bl, g, 10)
            al = [_vacio(f"ala{i}{s}", (0, 0, 0)) for s in (-1, 1)]
            for s, w in zip((-1, 1), al):
                w.parent = g
                esfera(f"al{i}{s}", (s * .42, 0, 0), (.42, .15, .03), bl, w, 10)
            x0, y0, z0 = rng.uniform(-9, 9), rng.uniform(-9, -4), rng.uniform(3, 20)
            for f in range(1, 230, 4):
                key(g, f, location=(x0 + f * .05 * (1 if i % 2 else -1), y0, z0 + .4 * math.sin(f * .05 + i)))
                for s, w in zip((-1, 1), al):
                    key(w, f, rotation_euler=(0, -s * .55 * math.sin(f * .45 + i), 0))

    COL = [(214, 26, 48), (30, 120, 210), (255, 255, 255), (250, 170, 30), (0, 130, 80), (120, 70, 200)]

    def _pieza(n, k, col):
        """Copa dorada de asas sobre un tambor de color."""
        o = mat("oro_c", srgb(255, 194, 40), .22, coat=.6)
        o.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .55
        r = _vacio(f"pz{n}{k}", (0, 0, 0))
        _torno(f"pz{n}{k}t", [(0, 0), (.62, 0), (.62, .13), (0, .13)], mat(f"tam{col}", srgb(*col), .4, coat=.4), 28, parent=r)
        _torno(f"pz{n}{k}c", [(0, .13), (.2, .13), (.12, .19), (.14, .23), (.42, .3), (.52, H), (0, H)], o, 28, parent=r)
        for s in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=.1, minor_radius=.028, location=(s * .5, 0, .3), rotation=(math.pi / 2, 0, 0),
                                             major_segments=16, minor_segments=8)
            a = bpy.context.active_object
            a.data.materials.append(o)
            a.parent = r
        return r

    def torre(n, x, col, claves, dur, tramos):
        """Torre de copas. tramos = [(hasta, color del tambor)]. Devuelve (carro de la plataforma, z(t))."""
        base = _vacio("torre" + n, (x, 0, 0))
        fin, ini = int(round(max(v for _, v in claves))), int(round(valor(claves, 0)))
        ma = mat("roca_m", srgb(120, 110, 120), .9)
        _torno(f"rocab{n}", [(0, -.5), (1.25, -.5), (1.0, .1), (.8, Z0), (0, Z0)], ma, 9, (x, 0, 0))

        def z(t):
            return Z0 + valor(claves, t) * H

        rng = random.Random(len(n) + fin)
        f = 0
        for k in range(fin):
            c = next(cc for hasta, cc in tramos if k < hasta)
            p = _pieza(n, k, c)
            p.parent = base
            fp = Vector((rng.uniform(-.03, .03), rng.uniform(-.03, .03), Z0 + k * H))
            p.location = fp
            p.rotation_euler = (0, 0, rng.uniform(-.4, .4))
            if k >= ini:
                while valor(claves, f / 120) < k + .93 and f / 120 < dur + 1:
                    f += 1
                f0, s = fr(f / 120), 1 if k % 2 else -1
                a = fp + Vector((s * 3.4, .7, -.5))
                key(p, max(0, f0 - 10), scale=(.001,) * 3, location=a)
                for u in range(1, 10):
                    key(p, f0 - 10 + u, scale=(1,) * 3, location=a.lerp(fp, (u / 9) ** 1.3) + Vector((0, 0, 1.4 * (u / 9) * (1 - u / 9))))
        carro = _vacio("carro" + n, (0, 0, 0))
        carro.parent = base
        carro["fisica"] = True
        _torno(f"plat{n}", [(0, 0), (1.3, 0), (1.36, .06), (1.36, .16), (1.3, .2), (0, .2)], mat("madera_p", srgb(196, 132, 72), .7), 40, parent=carro)
        _torno(f"plat2{n}", [(1.12, .2), (1.12, .215), (1.25, .215), (1.25, .2)], mat("aro_p" + n, srgb(*col), .4, coat=.4), 40, parent=carro)
        for g in range(1, fr(dur) + 8):                     # la torre se cimbrea más cuanto más alta
            t = (g - 1) / FPS
            am = min(.022, valor(claves, t) * .0005)
            key(carro, g, location=(0, 0, z(t)))
            key(base, g, rotation_euler=(am * math.sin(t * 2.3), am * math.sin(t * 2.9 + x), 0))

        def pos(t):
            am = min(.022, valor(claves, t) * .0005)
            zz = z(t) + .2
            return Vector((x + zz * math.sin(am * math.sin(t * 2.9 + x)), 0, zz))
        return carro, pos

    TP = [(3, (0, 130, 80)), (19, (255, 255, 255)), (29, (214, 26, 48)), (99, (250, 170, 30))]
    TM = [(4, (120, 200, 250)), (7, (30, 50, 130)), (11, (255, 130, 190)), (99, (170, 20, 60))]

    def montar(sc, nombre, dur, ca, cb, cris=True, compas=1, marcador=True):
        e = Escena(sc, nombre, dur, ROJO, CEL, "PORTUGAL + CRISTIANO", "MESSI SOLO")
        mundo()
        cp, sp = torre("p", XP, (0, 130, 80), ca, dur, TP)
        cm, sm = torre("m", XM, (90, 180, 250), cb, dur, TM)
        e.cp, e.cm, e.sa, e.sb = cp, cm, sp, sm
        e.b = _alto(MESSI("messi"), 1.7)
        e.a = _alto(CR7("cr7"), 1.8) if cris else None
        e.c = [_alto(compa(f"co{i}", *d), 1.75) for i, d in enumerate((("rizos", (30, 20, 14), "10"), ("pinchos", (120, 80, 44), "4"))[:compas])]
        ps = [(e.b, cm, (0, 0, .2))]
        if cris:
            ps.append((e.a, cp, (-.6, .1, .2) if compas else (0, 0, .2)))
        for i, q in enumerate(e.c):
            ps.append((q, cp, (.6 if cris or i == 0 else -.6, -.05, .2)))
        for i, (p, c, l) in enumerate(ps):
            p.root.parent = c
            p.root["fisica"] = True
            p.place(l, math.pi, 1)
            p.reposo(1)
            p.base = l
            vida(p, dur, 11 * i + 3)
        e.sg = lambda t: Vector((0, 0, max(sp(t).z, sm(t).z)))
        e.sl = lambda t: Vector((0, 0, min(sp(t).z, sm(t).z)))
        if marcador:
            e.marcador(ca, cb)
        return e

    def bote(p, t0, t1, alto=.15):
        fiesta(p, fr(t0), fr(t1), p.base, math.pi, alto)

    # --- tomas (origen: pies del personaje)
    def pp(t, s, lado=.35, x=0.0):
        return dict(t=t, sigue=s, de=((x + lado, 3.7, 1.8), (x + lado * .5, 3.3, 1.8)), mira=((x, 0, 1.6), (x, 0, 1.64)), lente=40)

    def medio(t, s, lado=.9):
        return dict(t=t, sigue=s, de=((lado, 5.3, 2.0), (lado * .4, 4.8, 1.9)), mira=((0, 0, .95), (0, 0, 1.0)), lente=28)

    def contra(t, s, lado=1.0):
        return dict(t=t, sigue=s, de=((lado, 4.6, -1.5), (lado * .5, 4.3, -1.2)), mira=((0, 0, .35), (0, 0, .4)), lente=24)

    def picado(t, s, lado=1.0):
        return dict(t=t, sigue=s, de=((lado, 3.6, 4.9), (lado * .6, 3.3, 4.6)), mira=((0, .3, .3), (0, .3, .3)), lente=25)

    def pila(t, s, lado=1.2):
        """La torre creciendo justo debajo de la plataforma."""
        return dict(t=t, sigue=s, de=((lado, 6.1, .2), (lado * .6, 5.7, .3)), mira=((0, 0, .3), (0, 0, .35)), lente=31)

    def general(t, s, d=10.0, dz=0.0):
        return dict(t=t, sigue=s, de=((.6, d, 2.2 + dz), (-.4, d - .8, 2.0 + dz)), mira=((0, 0, .1 + dz), (0, 0, .1 + dz)), lente=29)

    def s_gancho(sc, dur):
        ca, cb = [(0, 5), (dur + .5, 27)], [(0, 3), (dur + .5, 29)]
        e = montar(sc, "gancho", dur, ca, cb, marcador=False)
        a, b, c = e.a, e.b, e.c[0]
        e.titulo("¿QUIÉN TIENE", "MÁS TÍTULOS?")
        a.expresion(1, "grito")
        bote(a, 0, 1.3)
        b.expresion(1, "sorpresa")
        b.expresion(fr(1.4), "picaro")
        jarras(b, 1)
        jarras(b, fr(1.4))
        c.expresion(1, "feliz")
        c.expresion(fr(2.4), "grito")
        bote(c, 2.3, dur + .2)
        jarras(a, fr(2.4))
        jarras(a, fr(3.3))
        a.expresion(fr(3.3), "picaro")
        e.cifra(1.7, 2.3, "ÉL SOLO", "", "celeste", y=1130)
        e.chapa(1.32, 2.3, "MESSI", e.cm, 2.85, CEL)
        e.chapa(2.4, 3.3, "PORTUGAL", e.cp, 2.85, (0, 130, 80))
        e.cifra(3.5, 9, "+ CRISTIANO", "", "rojo", y=1130)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, e.sg, 8.6), pp(1.3, e.sb), contra(2.3, e.sa, -1), pp(3.35, e.sa, .3, -.6)], latigos=[1.3, 2.3], temblores=[(0, 8, .05)])
        return e

    def s_portugal(sc, dur):
        c = [(0, 0), (.6, 0), (.95, 1), (1.4, 1), (2.0, 3)]
        e = montar(sc, "portugal", dur, c, [(0, 0)], False, 2)
        for i, q in enumerate(e.c):
            q.expresion(1, "feliz")
            q.expresion(fr(1.45), "grito")
            bote(q, .8 + i * .12, dur + .2, .16)
        jarras(e.b, 1)
        e.b.expresion(1, "picaro")
        e.cifra(.75, 1.4, "+1", "EUROCOPA", "blanco", y=1100)
        e.cifra(1.47, 2.35, "+2", "LIGAS DE NACIONES", "blanco", y=1100)
        e.cifra(2.45, 9, "3", "TODA LA HISTORIA DE PORTUGAL", "verde", y=1100)
        e.chapa(.05, .7, "PORTUGAL", e.cp, 2.85, (0, 130, 80))
        e.planos([medio(0, e.sa), pila(.7, e.sa), picado(1.4, e.sa), pp(2.1, e.sa, .3, .6)], latigos=[0], temblores=[(.9, 7, .04), (1.9, 7, .04)])
        return e

    def s_cris(sc, dur):
        c = [(0, 3), (.9, 3), (1.9, 19), (2.3, 19), (3.1, 29)]
        e = montar(sc, "cris", dur, c, [(0, 0)])
        a, q = e.a, e.c[0]
        x, y, z = a.base
        for t, dz in ((0, 3.6), (.12, 2.6), (.24, 1.2), (.34, 0), (.42, 0)):      # cae del cielo en la plataforma
            key(a.root, fr(t), location=(x, y, z + dz), rotation_euler=(0, 0, math.pi))
        a.expresion(1, "grito")
        brazos_arriba(a, 1, 2.2)
        a.pose(fr(.36), hips=(-.5, -.5), knees=(1.0, 1.0), shoulders=((.4, .8), (.4, -.8)), pelvis_z=-.12)
        jarras(a, fr(.65))
        a.expresion(fr(.6), "picaro")
        a.expresion(fr(1.2), "grito")
        bote(a, 1.2, dur + .2)
        q.expresion(1, "sorpresa")
        q.expresion(fr(.8), "feliz")
        bote(q, 1.0, dur + .2, .12)
        e.b.expresion(1, "neutral")
        e.b.cabeza(1, 0, 0)
        e.chapa(.4, .95, "CRISTIANO", a.root, 2.45, ROJO)
        e.cifra(1.0, 2.25, "+{}", "CON EL REAL MADRID", "blanco", [(1.0, 0), (1.8, 16)], y=1100)
        e.cifra(2.35, 9, "+{}", "CON EL UNITED", "rojo", [(2.35, 0), (3.0, 10)], y=1100)
        e.planos([medio(0, e.sa), pila(.95, e.sa), pp(1.55, e.sa, .3, -.6), picado(2.2, e.sa, -1), contra(2.75, e.sa)],
                 latigos=[0], temblores=[(.34, 9, .09), (1.0, 8, .04)])
        return e

    def s_cris2(sc, dur):
        c = [(0, 29), (.2, 29), (2.2, 38)]
        e = montar(sc, "cris2", dur, c, [(0, 0)])
        a, q = e.a, e.c[0]
        a.expresion(1, "grito")
        bote(a, 0, 1.6)
        q.expresion(1, "feliz")
        jarras(a, fr(2.1))
        a.expresion(fr(2.3), "picaro")
        bote(q, 0, dur + .2, .12)
        e.b.cabeza(1, .5, .5)
        e.b.expresion(1, "sorpresa")
        e.cifra(.2, .72, "+5", "JUVENTUS", "blanco", y=1100)
        e.cifra(1.3, 1.72, "+3", "EN ARABIA", "blanco", y=1100)
        e.cifra(1.77, 2.35, "+1", "SPORTING", "blanco", y=1100)
        e.cifra(2.45, 9, "38", "PORTUGAL + CRISTIANO", "rojo", y=1100)
        e.fx("golpe", t0=2.45, dur=.3)
        e.planos([pila(0, e.sa, -1.2), medio(.75, e.sa, -.9), dict(t=1.3, sigue=e.sb, de=((-.9, 3.6, 1.3), (-.7, 3.3, 1.3)), mira=((0, 0, 1.55),) * 2, lente=34),
                  picado(1.8, e.sa), pp(2.4, e.sa, .3, -.6)], temblores=[(.2, 8, .04), (2.45, 8, .05)])
        return e

    def s_messi(sc, dur):
        c = [(0, 0), (1.45, 0), (2.1, 4), (2.55, 4), (3.05, 7), (3.5, 7), (4.2, 11)]
        e = montar(sc, "messi", dur, [(0, 38)], c)
        b = e.b
        b.expresion(1, "neutral")
        b.cabeza(1, .4, .5)
        b.cabeza(fr(.5), 0, 0)
        b.expresion(fr(1.0), "picaro")
        jarras(b, fr(1.0))
        b.expresion(fr(1.7), "grito")
        bote(b, 1.6, dur + .2)
        e.a.expresion(1, "picaro")
        e.a.cabeza(1, -.5, -.4)
        e.chapa(.45, 1.4, "MESSI", e.cm, 2.85, CEL)
        e.cifra(1.55, 2.5, "+{}", "CON ARGENTINA", "celeste", [(1.55, 0), (2.0, 4)], y=1100)
        e.cifra(2.62, 3.45, "+{}", "CON EL PARÍS", "blanco", [(2.62, 0), (3.0, 3)], y=1100)
        e.cifra(3.58, 9, "+{}", "INTER MIAMI", "blanco", [(3.58, 0), (4.1, 4)], y=1100)
        e.planos([dict(t=0, sigue=e.sb, de=((1.0, 3.0, 1.0), (.8, 2.8, 1.1)), mira=((.3, 0, 2.2), (.3, 0, 2.4)), lente=22),
                  pp(.8, e.sb), pila(1.5, e.sb), medio(2.2, e.sb, -.9), picado(2.8, e.sb), contra(3.5, e.sb, -1), pp(4.2, e.sb, -.3)],
                 latigos=[.8], temblores=[(1.6, 8, .04), (3.6, 8, .04)])
        return e

    def s_raro(sc, dur):
        e = montar(sc, "raro", dur, [(0, 38)], [(0, 11)])
        a, b, q = e.a, e.b, e.c[0]
        b.expresion(1, "picaro")
        jarras(b, 1)
        jarras(b, fr(1.5))
        b.expresion(fr(2.2), "feliz")
        brazos_arriba(b, fr(2.4), 2.0)
        brazos_arriba(b, fr(dur), 2.0)
        b.expresion(fr(3.2), "grito")
        for p in (a, q):
            p.expresion(1, "picaro")
            p.expresion(fr(4.2), "sorpresa")
            p.expresion(fr(5.4), "triste")
        manos_cabeza(q, fr(4.4))
        manos_cabeza(q, fr(dur))
        a.cabeza(fr(4.2), 0, 0)
        a.cabeza(fr(4.6), -.5, -.3)
        gi = _vacio("giro6", (0, 0, 0))                     # seis copas en corro alrededor de Messi, por encima del borde
        gi.parent = e.cm
        for i in range(6):
            p = _pieza("g", i, COL[i])
            p.parent = gi
            an = i * math.pi / 3
            t = 2.1 + i * .13
            key(p, 1, scale=(.001,) * 3, location=(1.45 * math.cos(an), 1.45 * math.sin(an), 1.0))
            key(p, fr(t), scale=(.001,) * 3)
            key(p, fr(t + .12), scale=(1.15,) * 3)
            key(p, fr(t + .22), scale=(.9,) * 3)
        for f, v in ((1, 0), (fr(dur) + 5, dur * 1.1)):
            key(gi, f, rotation_euler=(0, 0, v))
        e.cifra(1.42, 2.1, "2009", "", "amarillo", y=1130)
        e.cifra(2.2, 3.0, "{}", "TÍTULOS DE MESSI", "celeste", [(2.2, 1), (2.8, 6)], y=1100)
        e.cifra(3.12, 4.0, "6", "EN UN SOLO AÑO", "celeste", y=1100)
        e.cifra(4.1, 4.95, "EL DOBLE", "", "amarillo", y=1130)
        e.cifra(5.02, 9, "3", "PORTUGAL EN TODA SU HISTORIA", "rojo", y=1100)
        e.fx("golpe", t0=3.12, dur=.3)
        cara = dict(t=0, sigue=e.sb, de=((.25, 3.6, 1.75), (.1, 2.45, 1.7)), mira=((0, 0, 1.55), (0, 0, 1.58)), lente=42)
        e.planos([cara, medio(1.35, e.sb), contra(2.15, e.sb, 1), picado(3.05, e.sb, -1), pp(4.05, e.sb, .3), medio(4.65, e.sa, .9), pp(5.4, e.sa, .3, -.6)],
                 latigos=[1.35, 4.65], temblores=[(3.12, 8, .06)])
        return e

    def s_cierre(sc, dur):
        c = [(0, 11), (.4, 11), (1.9, 32), (3.3, 38), (3.7, 38), (4.6, 46)]
        e = montar(sc, "cierre", dur, [(0, 38)], c)
        a, b, q = e.a, e.b, e.c[0]
        b.expresion(1, "enfadado")
        b.expresion(fr(.7), "grito")
        jarras(b, 1)
        bote(b, 3.9, dur + .2, .22)
        a.expresion(1, "picaro")
        jarras(a, 1)
        jarras(a, fr(2.4))
        a.expresion(fr(3.0), "sorpresa")
        a.cabeza(fr(2.6), 0, 0)
        a.cabeza(fr(3.0), -.55, 0)
        a.cabeza(fr(4.5), -.55, .5)
        manos_cabeza(a, fr(4.3))
        manos_cabeza(a, fr(dur))
        q.expresion(1, "feliz")
        q.expresion(fr(3.0), "sorpresa")
        q.cabeza(fr(3.0), -.5, 0)
        q.cabeza(fr(4.5), -.5, .5)
        confeti_desde((XM, .6, e.sb(5).z), 2.85, 4.5, 170, fr(4.4), fr(dur) + 20, 21)
        e.cifra(.8, 1.9, "+35", "CON EL BARCELONA", "celeste", y=1100)
        e.cifra(2.75, 3.6, "38", "PORTUGAL + CRISTIANO", "rojo", y=1100)
        e.cifra(4.22, 9, "46", "MESSI, ÉL SOLO", "celeste", y=1100)
        e.fx("golpe", t0=4.3, dur=.35)
        e.planos([pp(0, e.sb), pila(.6, e.sb, -1.2), contra(1.25, e.sb, -1), medio(1.95, e.sa), pp(2.75, e.sa, .3, -.6), general(3.45, e.sl, 8.6),
                  pp(4.35, e.sb, -.3), general(5.1, e.sg, 9.6, -1.0)], latigos=[0, 1.95], temblores=[(.6, 8, .04), (4.3, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
