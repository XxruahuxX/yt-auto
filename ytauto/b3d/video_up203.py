"""203 «Cristiano solo o toda Argentina»: empujan un balón gigante sobre un iceberg; cada título lo mueve un poco y el que
pierde acaba en el agua. Guion: guiones/203_cristiano_argentina.yaml. Motor: duelo.py.
Argentina 23 = 16 Copas América + 3 Mundiales + 4 copas. Cristiano 38 = 1 + 10 + 5 + 3 + 3 + 16."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

CEL, ROJO = (40, 130, 215), (214, 26, 48)
K = 0.15                                      # metros por título
R = 1.15                                      # radio del balón gigante
BORDE = 5.35

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, pelota
    from .famosos import CR7, MARADONA, MESSI, rayas
    from .personaje import Personaje
    from .video_iberia import fiesta
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def tercero():
        p = Personaje("arg3", kit=(245, 245, 250), num="11", pelo="pinchos", pelo_col=(40, 26, 18), piel=(236, 190, 156),
                      ojos=(60, 44, 28), pantalon=(22, 22, 30), medias=(245, 245, 250), ribete=(120, 185, 235)).build()
        rayas(p, (245, 245, 250), (120, 185, 235), n=15)
        return p

    def _ping(n, col):
        """Pingüino base, lejos de cámara; se copia."""
        ng, bl, na = mat("pin_n", srgb(28, 34, 58), .5, coat=.3), mat("pin_b", srgb(255, 255, 255), .6), mat("pin_o", srgb(255, 150, 20), .5)
        bu = mat(f"buf{n}", srgb(*col), .8)
        ps = [esfera(f"pin{n}a", (0, 0, 0), (.3, .27, .44), ng, seg=16), esfera(f"pin{n}b", (0, .08, -.04), (.23, .22, .36), bl, seg=16),
              esfera(f"pin{n}c", (0, .0, .48), (.22, .21, .2), ng, seg=16), esfera(f"pin{n}d", (0, .22, .45), (.06, .12, .04), na, seg=10),
              esfera(f"pin{n}e", (0, .02, .33), (.24, .23, .07), bu, seg=16)]
        for s in (-1, 1):
            ps.append(esfera(f"pin{n}o{s}", (s * .085, .17, .53), (.045, .04, .055), bl, seg=10))
            ps.append(esfera(f"pin{n}p{s}", (s * .085, .205, .53), (.022, .02, .03), ng, seg=8))
            ps.append(esfera(f"pin{n}l{s}", (s * .31, 0, .02), (.05, .12, .27), ng, seg=10))
            ps.append(esfera(f"pin{n}f{s}", (s * .12, .12, -.43), (.1, .16, .04), na, seg=10))
        for o in ps:
            o["rel"] = tuple(o.location)
            o.location.z -= 60
        return ps

    def mundo():
        degradado([(0.0, (20, 60, 110)), (0.49, (150, 225, 235)), (0.54, (70, 160, 215)), (0.68, (40, 80, 180)),
                   (1.0, (22, 26, 96))], 0.95)
        ag = mat("agua_f", srgb(16, 86, 140), .08, coat=.6)
        _caja("agua", (0, -30, -3.1), (300, 260, .2), ag)
        nv, hi, hi2 = mat("nieve_n", srgb(246, 250, 255), .8), mat("hielo", srgb(130, 205, 240), .22, coat=.6), mat("hielo2", srgb(84, 165, 225), .25, coat=.6)
        # el iceberg: losa de nieve con costados de hielo facetados
        _caja("losa", (0, 0, -.14), (2 * BORDE, 5.0, .28), nv, bisel=.12)
        _caja("losa2", (0, 0, -.9), (2 * BORDE - .3, 4.7, 1.3), hi, bisel=.3)
        _caja("losa3", (0, 0, -2.4), (2 * BORDE - 1.4, 4.0, 2.2), hi2, bisel=.5)
        rng = random.Random(12)
        for i in range(24):                                 # carámbanos
            x = -BORDE + .4 + i * (2 * BORDE - .8) / 23
            h = rng.uniform(.3, .9)
            _torno(f"car{i}", [(0, 0), (.09, 0), (0, -h)], hi, 8, (x, 2.42, -.24))
        for v in range(-30, 31, 5):                         # marcas en la nieve
            if abs(v * K) < BORDE - .2:
                _caja(f"mar{v}", (v * K, 1.75, .005), (.07 if v else .16, .8 if v else 1.5, .02), mat("marca", srgb(70, 150, 230), .6) if v else mat("marca0", srgb(255, 60, 90), .6))
        for i, (x, y, h) in enumerate(((-17, -30, 13), (-5, -40, 17), (9, -36, 14), (22, -30, 15), (-29, -38, 16), (33, -44, 19), (1, -58, 23))):
            for k in range(3):
                r = h * (.62 - .16 * k)
                _torno(f"mon{i}{k}", [(0, 0), (r, 0), (r * .5, h * .55), (0, h)], (hi, nv, hi2)[k], 6 + k,
                       (x + rng.uniform(-3, 3) * k, y + k * 2, -3.2 - k * .8)).rotation_euler = (0, 0, k + i)
        # témpanos con pingüinos
        cols = [(255, 70, 90), (255, 200, 40), (70, 210, 130), (120, 190, 250)]
        base = [_ping(i, c) for i, c in enumerate(cols)]
        for j, (tx, ty, tr) in enumerate(((-6.0, -6.2, 2.6), (0.2, -7.2, 3.0), (6.2, -6.4, 2.7), (-12, -11, 3.2), (12, -12, 3.4), (4, -14, 3.4), (-4.5, -14, 3))):
            _torno(f"tem{j}", [(0, -.5), (tr * .9, -.5), (tr, .1), (tr * .93, .3), (0, .34)], nv if j % 2 else hi, 9, (tx, ty, -2.9)).rotation_euler = (0, 0, j)
            for q in range(7 if j < 3 else 4):
                a, r = q * 2.4, tr * .72 * math.sqrt((q + .5) / 7)
                x, y = tx + r * math.cos(a), ty + r * math.sin(a)
                pr = _vacio(f"pr{j}{q}", (x, y, -2.1))
                f0 = rng.uniform(0, 6)
                for f in range(1, 230, 4):
                    key(pr, f, location=(x, y, -2.1 + .28 * abs(math.sin(f * .17 + f0))), rotation_euler=(0, .16 * math.sin(f * .17 + f0), rng.uniform(-.02, .02)))
                for k, o in enumerate(base[(j + q) % 4]):
                    copia(o, f"pc{j}{q}{k}", o["rel"], padre=pr)
        # auroras
        for i, c in enumerate(((60, 255, 170), (120, 130, 255), (60, 230, 230))):
            m = mat(f"aur{i}", srgb(*c), .5, emit=1.1)
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .30
            vs, fs = [], []
            for k in range(41):
                x = -46 + k * 2.3
                y, z = -72 + 5 * math.sin(k * .35 + i * 2), 17 + i * 6 + 3 * math.sin(k * .22 + i)
                vs += [(x, y, z), (x, y - 2, z + 6 + 1.5 * math.sin(k * .9 + i))]
                if k:
                    fs.append((2 * k - 2, 2 * k, 2 * k + 1, 2 * k - 1))
            me = bpy.data.meshes.new(f"aurora{i}")
            me.from_pydata(vs, [], fs)
            me.materials.append(m)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"aurora{i}", me))
        # copos
        cp = mat("copo", srgb(255, 255, 255), .6, emit=.6)
        for i in range(90):
            x, y, z = rng.uniform(-8, 8), rng.uniform(-9, 4.6), rng.uniform(0, 9)
            s = rng.uniform(.025, .05)
            o = esfera(f"copo{i}", (0, 0, 0), (s,) * 3, cp, seg=6)
            for f in range(1, 240, 40):
                key(o, f, location=(x + .4 * math.sin(f * .03 + i), y, z - f * .02))

    def salpicon(t, x, y, n=22, sem=1):
        rng = random.Random(sem)
        m = mat("gota", srgb(190, 235, 255), .15, coat=.6)
        for i in range(n):
            s = rng.uniform(.06, .17)
            o = esfera(f"got{sem}_{i}", (0, 0, -30), (s,) * 3, m, seg=8)
            a, v, w = rng.uniform(0, 6.28), rng.uniform(.5, 2.0), rng.uniform(4, 8.5)
            key(o, fr(t) - 1, location=(x, y, -5))
            for k in range(0, 44, 2):
                u = k / FPS
                key(o, fr(t) + k, location=(x + v * u * math.cos(a), y + v * u * math.sin(a), max(-5, -3 + w * u - 4.9 * u * u)))

    def montar(sc, nombre, dur, ca, cc, extra=None, cae=None):
        """ca = títulos de Argentina, cc = de Cristiano. extra: empujón final solo visual. cae: el balón no sigue más allá."""
        e = Escena(sc, nombre, dur, CEL, ROJO, "TODA ARGENTINA", "CRISTIANO SOLO")
        mundo()
        ex = extra or [(0, 0)]

        def xb(t):
            return -(valor(ca, t) - valor(cc, t) - valor(ex, t)) * K

        g = pelota("gigante", R)
        giro = 0.0
        ant = xb(0)
        for f in range(1, fr(dur) + 6):
            t = (f - 1) / FPS
            giro += (xb(t) - ant) / R
            ant = xb(t)
            key(g, f, location=(xb(t), 0, R), rotation_euler=(.35, giro, 0))
        e.cr = _alto(CR7("cr7"), 1.8)
        e.ar = [_alto(MESSI("messi"), 1.7), _alto(MARADONA("diego"), 1.66), _alto(tercero(), 1.78)]
        ps = [(e.cr, -1, 0)] + [(p, 1, i) for i, p in enumerate(e.ar)]
        for p, sg, i in ps:
            p.root["fisica"] = True
            p.sg, p.off = sg, sg * (R + .38 + i * 1.12)
            p.yw = 2.15 if sg < 0 else -2.15
            p.yy = .12 - .1 * (i % 2)
            fase, a0 = i * 1.3, xb(0)
            p.reposo(1)
            for f in range(1, fr(dur) + 4, 2):
                t = (f - 1) / FPS
                v = (xb(t + .05) - xb(t - .05)) / .1
                av = v * -sg                                  # avance en el sentido en que empuja
                fase += (xb(t) - a0) * -sg / .32
                a0 = xb(t)
                p.zancada(f, fase, amp=min(1.0, .3 + abs(v) / 3), inclina=.24 if av > -.2 else -.05)
                for nm, s in (("L", 1), ("R", -1)):          # manos en el balón
                    key(p.sh[nm], f, rotation_euler=(-1.45 + .05 * math.sin(f), s * .12, 0))
                    key(p.el[nm], f, rotation_euler=(-.15, 0, 0))
                key(p.root, f, location=(xb(t) + p.off, p.yy, 0), rotation_euler=(0, 0, p.yw))
            vida(p, dur, 9 * i + (3 if sg < 0 else 40))
        e.xb = xb
        e.sb = lambda t: Vector((xb(t), 0, 0))
        e.sc_ = lambda t: Vector((xb(t) + e.cr.off, e.cr.yy, 0))
        e.s0 = lambda t: Vector((xb(t) + e.ar[0].off, .1, 0))
        e.s1 = lambda t: Vector((xb(t) + e.ar[1].off, .1, 0))
        e.marcador(ca, cc)
        return e

    def suelta(p, t0):
        """Borra las claves de empuje a partir de t0 para posar libremente."""
        from .core import all_fcurves
        for o in [p.root, p.torso, p.pelvis, p.neck] + list(p.sh.values()) + list(p.el.values()) + list(p.hip.values()) + list(p.knee.values()):
            for fc in all_fcurves(o):
                for kp in [kp for kp in fc.keyframe_points if kp.co.x > fr(t0)][::-1]:
                    fc.keyframe_points.remove(kp, fast=True)
                fc.update()

    def al_agua(p, t, x0, sem):
        """Resbala por el borde y cae al agua; devuelve el instante del chapuzón."""
        suelta(p, t)
        s = 1 if x0 > 0 else -1
        for k in range(0, 24, 1):
            u = k / FPS
            x = x0 + s * ((.7 + 1.15 * (sem - 40)) * u * 1.3)
            z = -4.9 * max(0, u - .1) ** 2 * 1.3
            key(p.root, fr(t) + 1 + k, location=(x, p.yy, max(-3.9, z)), rotation_euler=(0, s * min(.9, u * 1.5), p.yw))
        for k in range(4):
            a = 1 if k % 2 else -1
            p.pose(fr(t + .08 + k * .12), hips=(.6 * a, -.6 * a), knees=(.8, .8), shoulders=((-.4, 1.9 + a * .5), (-.4, -1.9 + a * .5)), elbows=(-.3, -.3))
        p.expresion(fr(t + .05), "sorpresa")
        ts = t + .1 + math.sqrt(3.0 / (4.9 * 1.3))
        salpicon(ts, x0 + s * (.65 + 1.05 * (sem - 40)), p.yy, 24, sem)
        return ts

    # --- tomas
    def pp(t, s, lado, x=0.0):
        return dict(t=t, sigue=s, de=((x + lado * 1.3, 3.5, 1.75), (x + lado * 1.0, 3.2, 1.75)), mira=((x, 0, 1.55), (x, 0, 1.58)), lente=38)

    def medio(t, s, lado, d=5.4):
        return dict(t=t, sigue=s, de=((lado, d, 1.9), (lado * .5, d - .5, 1.8)), mira=((0, 0, 1.0), (0, 0, 1.0)), lente=28)

    def bajo(t, s, lado):
        return dict(t=t, sigue=s, de=((lado, 4.4, .35), (lado * .7, 4.0, .45)), mira=((0, 0, 1.25), (0, 0, 1.25)), lente=25)

    def general(t, s, d=9.6, z=3.0, x=0.0):
        return dict(t=t, sigue=s, de=((x + .5, d, z), (x - .3, d - .8, z - .2)), mira=((x, 0, .5), (x, 0, .5)), lente=29)

    def borde(t, s, sg):
        """Desde fuera del borde, con el agua debajo."""
        return dict(t=t, sigue=None, de=((sg * (BORDE + 2.6), 4.6, 1.0), (sg * (BORDE + 2.2), 4.3, .9)), mira=((sg * (BORDE - .8), 0, .25),) * 2, lente=25)

    def picado(t, s, x=0.0):
        return dict(t=t, sigue=s, de=((x, 5.0, 6.2), (x, 4.7, 5.8)), mira=((x, .2, .3), (x, .2, .3)), lente=27)

    def cruce(e, f0=0):
        for p, c in zip(e.ar, ("enfadado", "grito", "enfadado")):
            p.expresion(1, c)

    def s_gancho(sc, dur):
        e = montar(sc, "gancho", dur, [(0, 6), (1.1, 14), (2.1, 10), (dur + .3, 19)], [(0, 6)])
        e.meta["marcador"] = None
        e.titulo("¿QUIÉN TIENE", "MÁS TÍTULOS?")
        cruce(e)
        e.cr.expresion(1, "grito")
        e.cr.expresion(fr(2.1), "enfadado")
        e.cr.expresion(fr(2.7), "sorpresa")
        e.chapa(1.15, 2.05, "ARGENTINA", e.ar[0].root, 2.45, CEL)
        e.chapa(2.15, 2.7, "CRISTIANO", e.cr.root, 2.55, ROJO)
        e.cifra(1.45, 2.05, "¿TODA?", "", "celeste", y=1130)
        e.cifra(2.6, 9, "ÉL SOLO", "", "rojo", y=1130)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, e.sb, 7.6, 2.4), medio(1.15, e.s1, 1.2, 5.2), pp(2.1, e.sc_, 1), borde(2.65, None, -1)], latigos=[1.15, 2.1],
                 temblores=[(0, 9, .06)])
        return e

    def s_copas(sc, dur):
        c = [(0, 0), (.6, 0), (2.1, 16)]
        e = montar(sc, "copas", dur, c, [(0, 0)])
        cruce(e)
        e.ar[0].expresion(fr(1.2), "grito")
        e.cr.expresion(1, "picaro")
        e.cr.expresion(fr(.8), "sorpresa")
        e.cr.expresion(fr(1.5), "grito")
        e.cifra(1.2, 9, "{}", "COPAS AMÉRICA", "celeste", [(1.2, 0), (2.0, 16)], y=1130)
        e.planos([general(0, e.sb, 8.0), bajo(.65, e.s0, .8), pp(1.25, e.sc_, 1), picado(1.8, e.sb)], latigos=[0], temblores=[(.65, 8, .05)])
        return e

    def s_mundiales(sc, dur):
        c = [(0, 16), (.15, 16), (.8, 19), (1.15, 19), (1.9, 23)]
        e = montar(sc, "mundiales", dur, c, [(0, 0)])
        cruce(e)
        e.ar[1].expresion(1, "feliz")
        cr = e.cr
        cr.expresion(1, "enfadado")
        cr.expresion(fr(1.0), "sorpresa")
        suelta(cr, 1.75)                                    # se queda en el mismísimo borde, haciendo equilibrios
        for k in range(8):
            s = 1 if k % 2 else -1
            cr.pose(fr(1.85 + k * .15), hips=(.1, -.5 * (k % 2)), knees=(.15, .7 * (k % 2)), shoulders=((-.3, 1.8 + s * .6), (-.3, -1.8 + s * .6)),
                    elbows=(-.3, -.3), lean=-.16 + .1 * s)
            key(cr.root, fr(1.9 + k * .15), location=(e.xb(3) + cr.off, cr.yy, 0), rotation_euler=(0, .07 * s, cr.yw))
        e.cifra(.15, 1.05, "+3", "MUNDIALES", "blanco", y=1130)
        e.cifra(1.2, 2.0, "+4", "COPAS MÁS", "blanco", y=1130)
        e.cifra(2.3, 9, "23", "TODA ARGENTINA", "celeste", y=1130)
        e.fx("golpe", t0=2.3, dur=.3)
        e.planos([pp(0, e.s1, -1), medio(.65, e.sb, .5, 6.0), borde(1.2, None, -1), pp(2.05, e.sc_, 1), general(2.6, e.sb, 8.0)],
                 temblores=[(.15, 8, .05), (1.9, 9, .07)])
        return e

    def s_cris(sc, dur):
        c = [(0, 0), (1.0, 0), (1.3, 1), (2.1, 1), (2.95, 11), (3.2, 11), (3.9, 16)]
        e = montar(sc, "cris", dur, [(0, 23)], c)
        cruce(e)
        for p in e.ar:
            p.expresion(1, "picaro")
            p.expresion(fr(2.3), "sorpresa")
            p.expresion(fr(3.2), "dolor")
        e.cr.expresion(1, "enfadado")
        e.cr.expresion(fr(1.1), "grito")
        e.chapa(.1, 1.0, "CRISTIANO", e.cr.root, 2.55, ROJO)
        e.cifra(1.1, 2.0, "+1", "SPORTING", "blanco", y=1130)
        e.cifra(2.18, 3.15, "+{}", "CON EL UNITED", "rojo", [(2.18, 0), (2.85, 10)], y=1130)
        e.cifra(3.25, 9, "+{}", "CON LA JUVENTUS", "blanco", [(3.25, 0), (3.8, 5)], y=1130)
        e.planos([medio(0, e.sc_, 1.2, 5.0), pp(.8, e.sc_, 1), bajo(1.5, e.sc_, 1.0), general(2.15, e.sb, 7.6), pp(2.8, e.s0, -1), picado(3.25, e.sb),
                  bajo(3.8, e.sc_, 1.0)], latigos=[0], temblores=[(1.1, 8, .05), (2.2, 8, .05), (3.3, 8, .05)])
        return e

    def s_cris2(sc, dur):
        c = [(0, 16), (.15, 16), (.8, 19), (1.15, 19), (1.95, 22)]
        e = montar(sc, "cris2", dur, [(0, 23)], c)
        cruce(e)
        for p in e.ar:
            p.expresion(1, "sorpresa")
            p.expresion(fr(2.3), "grito")
        e.cr.expresion(1, "grito")
        e.cr.expresion(fr(2.4), "enfadado")
        e.cifra(.15, 1.05, "+3", "CON PORTUGAL", "blanco", y=1130)
        e.cifra(1.2, 1.95, "+3", "EN ARABIA", "blanco", y=1130)
        e.cifra(2.05, 2.8, "22", "", "rojo", y=1130)
        e.cifra(2.95, 9, "22 - 23", "¡A UNO DEL EMPATE!", "amarillo", y=1130)
        e.fx("golpe", t0=2.05, dur=.3)
        e.planos([bajo(0, e.sc_, 1.0), medio(.7, e.s1, -1, 5.4), pp(1.2, e.sc_, 1), picado(1.95, e.sb), pp(2.8, e.s0, -1), general(3.4, e.sb, 7.6)],
                 temblores=[(.2, 8, .05), (1.2, 8, .05), (2.05, 8, .06)])
        return e

    def s_raro(sc, dur):
        c = [(0, 22)]
        e = montar(sc, "raro", dur, [(0, 23)], c)
        cr = e.cr
        suelta(cr, 0)
        x = e.xb(0) + cr.off
        cr.place((x - .15, cr.yy, 0), 2.75, 1)
        cr.reposo(1)
        jarras(cr, 1)
        jarras(cr, fr(4.2))
        cr.expresion(1, "picaro")
        cr.expresion(fr(4.4), "grito")
        fiesta(cr, fr(4.45), fr(dur) + 5, (x - .15, cr.yy, 0), 2.75, .18)
        # Argentina congelada: tres bloques de hielo que aparecen de golpe
        ice = bpy.data.materials.new("cubito")
        ice.use_nodes = True
        b = ice.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*srgb(150, 220, 250), 1)
        b.inputs["Roughness"].default_value, b.inputs["Alpha"].default_value = .08, .38
        for i, p in enumerate(e.ar):
            p.expresion(1, "enfadado")
            p.expresion(fr(1.7), "sorpresa")
            q = e.xb(0) + p.off
            cu = _caja(f"cubo{i}", (q, p.yy, 1.2), (.86, 1.15, 2.4), ice, bisel=.1)
            t = 1.75 + i * .15
            key(cu, 1, scale=(.001,) * 3)
            key(cu, fr(t), scale=(.001,) * 3)
            key(cu, fr(t + .1), scale=(1.1,) * 3)
            key(cu, fr(t + .2), scale=(1,) * 3)
            _caja(f"gorro{i}", (q, p.yy, 2.45), (.8, 1.0, .18), mat("nieve_n", srgb(246, 250, 255), .8), bisel=.08)
            gg = bpy.data.objects[f"gorro{i}"]
            for tt, zz in ((0, 40), (t + .3, 40), (t + .31, 3.6), (t + .5, 2.47)):
                key(gg, fr(tt), location=(q, p.yy, zz))
        for k in range(14):                                 # copas que caen alrededor de Cristiano
            from .video_up199 import COL, _pieza
            pz = _pieza("r", k, COL[k % 6])
            a = math.pi * (.95 + 1.1 * k / 13)
            px, py = x - .15 + 1.0 * math.cos(a) * (1 + .25 * (k % 2)), -.55 + .75 * math.sin(a)
            t = 4.4 + k * .045
            for tt, zz in ((0, 40), (t, 40), (t + .02, 4.5), (t + .22, 0), (t + .27, .12), (t + .33, 0)):
                key(pz, fr(tt), location=(px, py, zz))
            pz.scale = (.62,) * 3
        e.cifra(1.85, 2.75, "{}", "AÑOS", "celeste", [(1.85, 0), (2.4, 28)], y=1130)
        e.cifra(2.85, 3.8, "0", "TÍTULOS DE ARGENTINA", "blanco", y=1130)
        e.cifra(4.9, 9, "{}", "TÍTULOS DE CRISTIANO", "rojo", [(4.7, 0), (5.2, 34)], y=1130)
        e.fx("destello", t0=1.75, dur=.16)
        cara = dict(t=0, sigue=e.sc_, de=((1.2, 3.4, 1.75), (.8, 2.35, 1.7)), mira=((-.15, 0, 1.55), (-.15, 0, 1.58)), lente=42)
        e.planos([cara, medio(1.15, e.s1, -.9, 5.6), pp(2.15, e.s0, -.6), picado(2.8, e.s1), medio(3.4, e.s1, .9, 5.0), pp(3.95, e.sc_, 1),
                  medio(4.65, e.sc_, .8, 5.2)], latigos=[1.15, 3.95], temblores=[(1.8, 8, .06), (4.6, 8, .06)])
        return e

    def s_cierre(sc, dur):
        c = [(0, 22), (.35, 22), (1.35, 32), (3.0, 34), (3.6, 38)]
        ex = [(0, 0), (3.45, 0), (4.5, 16)]                    # empujón final, solo visual
        e = montar(sc, "cierre", dur, [(0, 23)], c, ex)
        for p in e.ar:
            p.expresion(1, "sorpresa")
            p.expresion(fr(1.9), "dolor")
            p.expresion(fr(3.0), "grito")
        cr = e.cr
        cr.expresion(1, "grito")
        ult = []
        for i in (2, 1, 0):                                  # van cayendo de atrás hacia delante
            p = e.ar[i]
            t = 0.0
            while e.xb(t) + p.off < BORDE + .1 and t < 6:
                t += 1 / FPS
            if t < 6:
                ult.append(al_agua(p, t, e.xb(t) + p.off, 40 + i))
        tf = 4.45
        suelta(cr, tf)
        x = e.xb(tf) + cr.off
        cr.expresion(fr(tf), "feliz")
        fiesta(cr, fr(tf) + 2, fr(dur) + 5, (x, cr.yy, 0), 2.75, .22)
        confeti_desde((x, .8, 0), 2.6, 4.5, 160, fr(4.3), fr(dur) + 20, 21)
        e.cifra(.55, 1.75, "+16", "CON EL REAL MADRID", "rojo", y=1130)
        e.cifra(2.0, 2.95, "23", "TODA ARGENTINA", "celeste", y=1130)
        e.cifra(3.55, 9, "38", "CRISTIANO, ÉL SOLO", "rojo", y=1130)
        e.fx("golpe", t0=3.6, dur=.35)
        print("caen al agua en", [round(u, 2) for u in ult])
        e.planos([bajo(0, e.sc_, 1.0), general(.7, e.sb, 7.6), pp(1.4, e.s0, -1), borde(1.95, None, 1), pp(2.4, e.sc_, 1), borde(2.9, None, 1),
                  medio(4.6, e.sc_, .8, 5.2)], latigos=[0], temblores=[(.6, 8, .05), (3.6, 9, .08)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
