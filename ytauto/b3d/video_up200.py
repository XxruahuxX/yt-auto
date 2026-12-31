"""200 «Cristiano solo de cabeza o todos los de Zidane»: cada gol pone una tabla en un puente sobre la lava; la otra orilla
está a 160. Guion: guiones/200_cabeza_zidane.yaml. Motor: duelo.py.
Zidane 156 = Cannes 6 + Burdeos 39 + Juventus 31 + Real Madrid 49 + Francia 31. Cristiano 162 de cabeza."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

ROJO, AZUL = (214, 26, 48), (30, 70, 190)
P = 0.25                                      # metros por gol
XC, XZ = 1.25, -1.25                          # +x sale a la izquierda en cámara
META = 160

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, pelota
    from .famosos import CR7, ZIDANE
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde, copa_mundo
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def _lava():
        m = bpy.data.materials.new("lava")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        tc, no, cr = (nt.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeValToRGB"))
        mp = nt.nodes.new("ShaderNodeMapping")
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = .33, 2.5
        e = cr.color_ramp.elements
        e[0].position, e[0].color = .40, (*srgb(120, 20, 10), 1)
        e[1].position, e[1].color = .62, (*srgb(255, 214, 60), 1)
        x = e.new(.5)
        x.color = (*srgb(255, 90, 10), 1)
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        nt.links.new(mp.outputs[0], no.inputs["Vector"])
        nt.links.new(no.outputs[0], cr.inputs[0])
        nt.links.new(cr.outputs[0], b.inputs["Base Color"])
        nt.links.new(cr.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.25
        for f, y in ((1, 0), (300, 9)):                     # la lava corre
            mp.inputs["Location"].default_value = (0, y, 0)
            mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        return m

    def mundo():
        degradado([(0.0, (120, 40, 40)), (0.49, (255, 176, 90)), (0.55, (255, 120, 90)), (0.68, (190, 70, 130)),
                   (1.0, (70, 40, 130))], 0.95)
        _caja("lava_p", (0, 20, -7), (90, 220, .2), _lava())
        rng = random.Random(5)
        ro = [mat(f"roca{i}", srgb(*c), .9) for i, c in enumerate(((176, 84, 58), (150, 66, 56), (200, 108, 66), (120, 52, 60)))]
        for lado in (-1, 1):
            for i in range(26):                             # paredes del cañón, a estratos
                y = -34 + i * 4.2
                x, h = lado * rng.uniform(10, 13), rng.uniform(8, 15)
                for k in range(4):
                    r = rng.uniform(3.0, 4.0) * (1 - .1 * k)
                    _torno(f"pared{lado}_{i}_{k}", [(0, 0), (r, 0), (r * .93, h / 4), (0, h / 4)], ro[(i + k) % 4], 8,
                           (x + rng.uniform(-.5, .5), y + rng.uniform(-.5, .5), -7.2 + k * h / 4))
            for i in range(9):                              # agujas de piedra
                y, h = -20 + i * 9 + rng.uniform(-2, 2), rng.uniform(4, 7.5)
                _torno(f"aguja{lado}_{i}", [(0, 0), (1.0, 0), (.55, h * .55), (.8, h * .8), (.45, h), (0, h)], ro[i % 4], 9,
                       (lado * rng.uniform(5.6, 7.4), y, -7.2))
        # volcán al fondo con ríos de lava
        _torno("volcan", [(0, 0), (26, 0), (13, 13), (6, 23), (4.4, 22), (0, 21)], mat("volcan", srgb(104, 46, 66), .95), 28, (3, -78, -8))
        fu = mat("fuego", srgb(255, 130, 20), .5, emit=4)
        esfera("crater", (3, -78, 14.3), (4.6, 4.6, .7), fu)
        for a in (1.2, 1.75, 2.2):
            ant = None
            for k in range(8):
                r, z = 6 + k * 1.9, 14.6 - k * 2.6
                q = (3 + r * math.cos(a + .08 * math.sin(k * 2)), -78 + r * math.sin(a), z)
                if ant:
                    _cilindro(f"rio{a}_{k}", ant, q, .6, fu)
                ant = q
        hu = mat("humo", srgb(130, 80, 110), 1)
        for i in range(9):
            r = 3 + i * .55
            esfera(f"humo{i}", (3 + i * 1.7 + rng.uniform(-1, 1), -80, 18 + i * 2.1), (r, r, r * .8), hu)
        # chispas que suben
        ch = mat("chispa", srgb(255, 180, 50), .5, emit=6)
        for i in range(70):
            x, y, f0 = rng.uniform(-6, 6), rng.uniform(-14, 46), rng.randint(-120, 60)
            s = rng.uniform(.03, .065)
            o = esfera(f"chispa{i}", (x, y, -7), (s,) * 3, ch, seg=6)
            for k in range(6):
                key(o, f0 + k * 50, location=(x + math.sin(i + k) * .7, y + math.cos(i * 2 + k) * .5, -7 + (k * 50) * .055))
        # orillas
        ti, ce = mat("tierra", srgb(150, 70, 52), .95), mat("cesped", srgb(120, 190, 60), .9)
        for n, y in (("sal", -4.0), ("lle", META * P + 4.0)):
            _caja(n + "_t", (0, y, -4.1), (9, 8, 7.4), ti, bisel=.5)
            _caja(n + "_c", (0, y, -.2), (9.2, 8.1, .4), ce, bisel=.15)
        ba = mat("meta_b", srgb(255, 250, 245), .5)
        ne = mat("meta_n", srgb(24, 22, 34), .5)
        am = mat("meta_a", srgb(255, 200, 30), .4, coat=.5)
        ym = META * P + 1.2
        for sx in (-1, 1):
            _cilindro(f"arco{sx}", (sx * 3.4, ym, 0), (sx * 3.4, ym, 4.6), .16, am)
        for i in range(14):
            for j in range(2):
                _caja(f"arcb{i}_{j}", (-3.15 + i * .485, ym, 4.1 + j * .485), (.485, .25, .485), ba if (i + j) % 2 else ne)

    def puente(n, x, col, claves, dur):
        """Tablas que aparecen con cada gol; devuelve (carro, función y(t)). El jugador va 0,75 m por detrás del borde."""
        md = [mat(f"tabla{n}{k}", srgb(*c), .6, coat=.2) for k, c in enumerate((col, tuple(min(255, int(v * .55 + 115)) for v in col)))]
        cu = mat("cuerda", srgb(250, 230, 180), .8)
        fin = int(round(max(v for _, v in claves)))
        ini = int(round(valor(claves, 0)))
        base = [_caja(f"tb{n}{k}", (0, 0, -60), (1.7, P * .86, .13), md[k], bisel=.03) for k in (0, 1)]
        po = _cilindro(f"po{n}", (0, 0, -60), (0, 0, -59.25), .055, cu)
        bo = esfera(f"bo{n}", (0, 0, -60), (.09,) * 3, mat(f"bo{n}", srgb(255, 220, 120), .4, emit=2.5), seg=10)
        # instante en que el contador llega a cada tabla
        tt, f = {}, 0
        for k in range(ini, fin):
            while valor(claves, f / 120) < k + .5 and f / 120 < dur + 1:
                f += 1
            tt[k] = f / 120
        for k in range(fin):
            y = (k + .5) * P
            pz = [copia(base[(k // 5) % 2], f"t{n}{k}", (x, y, -.065))]
            if k % 6 == 0:
                for s in (-1, 1):
                    pz.append(copia(po, f"p{n}{k}{s}", (x + s * .82, y, .32)))
                    pz.append(copia(bo, f"b{n}{k}{s}", (x + s * .82, y, .74)))
            if k in tt:
                f0 = fr(tt[k])
                for o in pz:
                    q, l = o.scale.copy(), o.location.copy()
                    key(o, max(0, f0 - 5), scale=(.001,) * 3, location=l + Vector((0, .5, 1.1)))
                    key(o, f0 - 1, scale=q * 1.15, location=l + Vector((0, 0, .12)))
                    key(o, f0 + 2, scale=q, location=l)
        for v in range(20, META, 20):                       # carteles cada 20
            if v <= max(fin, ini) + 30:
                s = 1 if x > 0 else -1
                _cilindro(f"cp{n}{v}", (x + s * 1.25, v * P, -7), (x + s * 1.25, v * P, .5), .07, cu)
                _caja(f"cc{n}{v}", (x + s * 1.25, v * P, .75), (.85, .1, .5), mat("cartel", srgb(66, 40, 90), .5), bisel=.05)
                numero(f"cn{n}{v}", str(v), (x + s * 1.25, v * P + .07, .75), .36, mat("cartel_n", srgb(255, 240, 200), .5))
        c = _vacio("carro" + n, (x, 0, 0))
        c["fisica"] = True

        def y(t):
            v = valor(claves, t)
            return v * P - .75 + max(0, v - META) * .6

        for f in range(1, fr(dur) + 8):
            key(c, f, location=(x, y((f - 1) / FPS), 0))
        return c, y

    def correr(p, y, dur, quieto=None):
        """Zancadas acordes a lo que avanza; cuando no avanza deja de poner claves (poses sueltas)."""
        fase, ant = 0.0, y(0)
        corre = False
        for f in range(1, fr(dur) + 1, 2):
            t = (f - 1) / FPS
            v = (y(t + .04) - y(t - .04)) / .08
            fase += max(0, y(t) - ant) / 2.9
            ant = y(t)
            if v > .8:
                p.zancada(f, fase, amp=min(1.25, .5 + v / 9), inclina=min(.3, v / 30))
                corre = True
            elif corre:
                p.reposo(f + 4)
                corre = False

    def cabezazos(c, t0, t1, n, sem=1, alto=2.12):
        """Balones que llegan a la frente y salen hacia delante a poner tablas."""
        rng = random.Random(sem)
        for i in range(n):
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            b = pelota(f"cab{sem}_{i}", .19)
            b.parent = c
            s = 1 if i % 2 else -1
            a = Vector((s * rng.uniform(1.6, 2.6), rng.uniform(1.4, 2.4), 3.6))
            h = Vector((0, .62, alto))
            d = Vector((s * .3, rng.uniform(2.4, 3.2), .1))
            f0 = fr(t) - 9
            key(b, f0 - 1, scale=(.001,) * 3, location=a)
            for k in range(0, 10, 1):
                key(b, f0 + k, scale=(.19,) * 3, location=a.lerp(h, k / 9), rotation_euler=(k * .5, k * .3, 0))
            for k in range(1, 9):
                u = k / 8
                key(b, f0 + 9 + k, location=h.lerp(d, u) + Vector((0, 0, 1.6 * u * (1 - u))), rotation_euler=(-k * .8, 0, 0))
            key(b, f0 + 18, scale=(.001,) * 3)

    def cabeceo(p, t, salto=.35):
        """Salto y golpe de frente en el instante t."""
        f = fr(t)
        for d, z in ((-9, 0), (-4, salto * .8), (0, salto), (4, salto * .7), (9, 0)):
            key(p.root, f + d, location=(0, 0, z))
        p.cabeza(f - 6, 0, .38)
        p.cabeza(f, 0, -.32)
        p.cabeza(f + 8, 0, 0)
        p.pose(f - 5, hips=(.3, -.2), knees=(.7, .5), shoulders=((-.6, .8), (-.6, -.8)), elbows=(-.8, -.8), lean=-.18)
        p.pose(f, hips=(-.2, -.3), knees=(.6, .8), shoulders=((.7, .6), (.7, -.6)), elbows=(-.8, -.8), lean=.22)
        p.pose(f + 9, shoulders=((.05, .12), (.05, -.12)), elbows=(-.2, -.2))

    def chutes(c, t0, t1, n, sem=1):
        """Balones de Zidane: caen por delante y se convierten en tablas."""
        rng = random.Random(sem)
        for i in range(n):
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            b = pelota(f"chu{sem}_{i}", .19)
            b.parent = c
            s = 1 if i % 2 else -1
            a, d = Vector((s * rng.uniform(1.5, 3), rng.uniform(2.5, 4.5), 4.2)), Vector((s * .25, rng.uniform(1.3, 2.1), .1))
            f0 = fr(t)
            key(b, f0 - 1, scale=(.001,) * 3, location=a)
            for k in range(0, 14, 2):
                key(b, f0 + k, scale=(.19,) * 3, location=a.lerp(d, k / 12), rotation_euler=(k * .5, k * .3, 0))
            key(b, f0 + 15, scale=(.001,) * 3)

    def montar(sc, nombre, dur, ca, cb):
        e = Escena(sc, nombre, dur, ROJO, AZUL, "CRISTIANO DE CABEZA", "ZIDANE EN TOTAL")
        mundo()
        cc, yc = puente("c", XC, (226, 40, 56), ca, dur)
        cz, yz = puente("z", XZ, (44, 96, 226), cb, dur)
        a, b = _alto(CR7("cr7"), 1.8), _alto(ZIDANE("zidane"), 1.82)
        for p, c, y in ((a, cc, yc), (b, cz, yz)):
            p.root.parent = c
            p.root["fisica"] = True
            p.place((0, 0, 0), math.pi, 1)
            p.reposo(1)
            correr(p, y, dur)
            vida(p, dur, 31 if p is a else 17)
        e.a, e.b, e.cc, e.cz = a, b, cc, cz
        e.sa = lambda t: Vector((XC, yc(t), 0))
        e.sb = lambda t: Vector((XZ, yz(t), 0))
        e.sm = lambda t: Vector((0, max(yc(t), yz(t)), 0))
        return e

    # --- tomas relativas al jugador (mira a +y)
    def pp(t, s, lado=.35):
        return dict(t=t, sigue=s, de=((lado, 3.75, 1.85), (lado * .5, 3.35, 1.85)), mira=((0, 0, 1.55), (0, 0, 1.58)), lente=38)

    def frente(t, s, lado=.9, d=5.6):
        return dict(t=t, sigue=s, de=((lado, d, 2.3), (lado * .4, d - .6, 2.1)), mira=((0, 0, 1.05), (0, 0, 1.1)), lente=28)

    def bajo(t, s, lado=1.0):
        return dict(t=t, sigue=s, de=((lado, 5.0, .55), (lado * .5, 4.5, .6)), mira=((0, 0, 1.3), (0, 0, 1.3)), lente=26)

    def picado(t, s, lado=1.0):
        return dict(t=t, sigue=s, de=((lado, 5.2, 5.4), (lado * .6, 5.0, 5.0)), mira=((0, .9, .3), (0, .9, .3)), lente=26)

    def espalda(t, s, lado=.6):
        return dict(t=t, sigue=s, de=((lado, -4.6, 3.1), (lado * .5, -4.2, 2.9)), mira=((0, 2.0, .8), (0, 2.2, .8)), lente=25)

    def lateral(t, s, sg):
        return dict(t=t, sigue=s, de=((sg * 5.2, 2.6, 1.5), (sg * 4.8, 2.4, 1.4)), mira=((0, .7, .95), (0, .7, .95)), lente=28)

    def general(t, s, d=8.0):
        return dict(t=t, sigue=s, de=((.5, d, 3.6), (-.3, d - .8, 3.4)), mira=((0, 0, .7), (0, 0, .7)), lente=30)

    def s_gancho(sc, dur):
        ca, cb = [(0, 24), (dur + .5, 104)], [(0, 28), (dur + .5, 98)]
        e = montar(sc, "gancho", dur, ca, cb)
        e.titulo("¿QUÉ ES MÁS?", "¿CABEZA O TODO?")
        e.a.expresion(1, "grito")
        e.b.expresion(1, "enfadado")
        e.b.expresion(fr(2.7), "sorpresa")
        cabezazos(e.cc, .25, 3.9, 13, 3)
        for t in (1.6, 2.2):
            cabeceo(e.a, t)
        chutes(e.cz, .1, 3.6, 13, 4)
        e.cifra(1.95, 2.68, "DE CABEZA", "", "rojo", y=1130)
        e.cifra(3.1, 9, "¿TODOS?", "", "celeste", y=1130)
        e.chapa(1.35, 1.92, "CRISTIANO", e.cc, 2.75, ROJO)
        e.chapa(2.75, 3.4, "ZIDANE", e.cz, 2.5, AZUL)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, e.sm, 7.4), pp(1.3, e.sa), lateral(1.95, e.sa, 1), pp(2.7, e.sb, -.35), picado(3.4, e.sm)],
                 latigos=[1.3, 2.7], temblores=[(0, 8, .05), (1.6, 6, .05)])
        return e

    def s_francia(sc, dur):
        c = [(0, 0), (1.0, 0), (2.5, 45)]
        e = montar(sc, "francia", dur, [(0, 0)], c)
        e.marcador([(0, 0)], c)
        e.b.expresion(1, "neutral")
        e.b.expresion(fr(.7), "enfadado")
        e.b.expresion(fr(1.6), "grito")
        jarras(e.a, 1)
        e.a.expresion(1, "picaro")
        e.a.cabeza(fr(1), 0, 0)
        e.a.cabeza(fr(1.5), .5, 0)
        chutes(e.cz, .8, 2.3, 16, 5)
        e.chapa(.05, .95, "ZIDANE", e.cz, 2.5, AZUL)
        e.cifra(1.25, 9, "{}", "CANNES + BURDEOS", "celeste", [(1.25, 0), (2.3, 45)], y=1100)
        e.planos([frente(0, e.sb, -.9, 5.0), espalda(.72, e.sb, -.8), bajo(1.3, e.sb, -1), pp(2.0, e.sb), picado(2.6, e.sb, -1)],
                 latigos=[0], temblores=[(1.0, 8, .04)])
        return e

    def s_grandes(sc, dur):
        c = [(0, 45), (.3, 45), (1.1, 76), (1.6, 76), (2.6, 125)]
        e = montar(sc, "grandes", dur, [(0, 0)], c)
        e.marcador([(0, 0)], c)
        e.b.expresion(1, "enfadado")
        e.b.expresion(fr(1.7), "grito")
        chutes(e.cz, .05, 2.4, 24, 6)
        e.cifra(.4, 1.55, "+{}", "CON LA JUVENTUS", "blanco", [(.4, 0), (1.0, 31)], y=1100)
        e.cifra(1.72, 9, "+{}", "CON EL REAL MADRID", "celeste", [(1.72, 0), (2.5, 49)], y=1100)
        e.planos([lateral(0, e.sb, -1), bajo(.65, e.sb, 1), pp(1.35, e.sb, -.3), espalda(1.8, e.sb, .7), frente(2.45, e.sb)],
                 temblores=[(1.7, 8, .04)])
        return e

    def s_seleccion(sc, dur):
        c = [(0, 125), (.2, 125), (1.3, 156)]
        e = montar(sc, "seleccion", dur, [(0, 0)], c)
        e.marcador([(0, 0)], c)
        b = e.b
        b.expresion(1, "grito")
        b.expresion(fr(1.3), "sorpresa")
        for k in range(5):                                  # frena en el borde y hace equilibrios
            s = 1 if k % 2 else -1
            b.pose(fr(1.5 + k * .16), hips=(0, -.7), knees=(.1, .9), shoulders=((-.2, 1.7 + s * .5), (-.2, -1.7 + s * .5)),
                   elbows=(-.3, -.3), lean=.18 * s)
        jarras(b, fr(2.5))
        b.expresion(fr(2.5), "feliz")
        chutes(e.cz, .0, 1.1, 10, 7)
        e.cifra(.35, 1.45, "+{}", "CON FRANCIA", "blanco", [(.35, 0), (1.0, 31)], y=1100)
        e.cifra(1.9, 9, "156", "TODOS LOS DE ZIDANE", "celeste", y=1100)
        e.fx("golpe", t0=1.9, dur=.3)
        e.planos([frente(0, e.sb, -.9), espalda(.6, e.sb, -.5), lateral(1.35, e.sb, -1), pp(1.95, e.sb, .3), frente(2.6, e.sb, -1.3, 4.7)],
                 temblores=[(1.3, 9, .06)])
        return e

    def s_madrid(sc, dur):
        c = [(0, 0), (2.4, 0), (3.75, 70)]
        e = montar(sc, "madrid", dur, c, [(0, 156)])
        e.marcador(c, [(0, 156)])
        a = e.a
        a.expresion(1, "picaro")
        jarras(a, 1)
        jarras(a, fr(.7))
        a.expresion(fr(1.3), "enfadado")
        cabezazos(e.cc, 1.62, 1.63, 1, 8, 2.45)
        cabeceo(a, 1.62)
        a.expresion(fr(1.65), "grito")
        cabezazos(e.cc, 2.45, 3.7, 14, 9)
        e.chapa(.05, .9, "CRISTIANO", e.cc, 2.5, ROJO)
        e.cifra(1.62, 2.35, "¡SOLO CABEZA!", "", "rojo", y=1130)
        e.cifra(2.95, 9, "{}", "CON EL REAL MADRID", "rojo", [(2.95, 0), (3.7, 70)], y=1100)
        e.fx("golpe", t0=1.62, dur=.3)
        e.planos([frente(0, e.sa, .9, 5.0), pp(.9, e.sa), lateral(1.4, e.sa, 1), espalda(2.2, e.sa, .7), bajo(2.9, e.sa), pp(3.5, e.sa, -.3)],
                 latigos=[0], temblores=[(1.62, 8, .07), (2.45, 8, .04)])
        return e

    def s_united(sc, dur):
        c = [(0, 70), (.1, 70), (1.1, 94), (1.6, 94), (2.6, 122)]
        e = montar(sc, "united", dur, c, [(0, 156)])
        e.marcador(c, [(0, 156)])
        a = e.a
        a.expresion(1, "enfadado")
        a.expresion(fr(1.7), "grito")
        cabezazos(e.cc, .15, 2.5, 22, 10)
        jarras(a, fr(3.0))
        a.expresion(fr(3.0), "picaro")
        e.cifra(.15, 1.5, "+{}", "CON EL UNITED", "blanco", [(.15, 0), (.8, 24)], y=1100)
        e.cifra(1.75, 2.95, "+{}", "CON PORTUGAL", "blanco", [(1.75, 0), (2.4, 28)], y=1100)
        e.cifra(3.15, 9, "122", "DE CABEZA", "rojo", y=1100)
        e.fx("golpe", t0=3.15, dur=.3)
        e.planos([frente(0, e.sa), picado(.75, e.sa), pp(1.45, e.sa, -.3), espalda(1.95, e.sa, -.6), lateral(2.6, e.sa, 1), pp(3.1, e.sa)],
                 temblores=[(.1, 8, .04), (1.7, 8, .04)])
        return e

    def s_raro(sc, dur):
        e = montar(sc, "raro", dur, [(0, 122)], [(0, 156)])
        e.marcador([(0, 122)], [(0, 156)])
        b, a = e.b, e.a
        b.expresion(1, "enfadado")
        jarras(b, 1)
        jarras(b, fr(1.5))
        b.cabeza(fr(1.0), 0, 0)
        a.expresion(1, "sorpresa")
        for k, t in enumerate((3.15, 3.65)):
            cabezazos(e.cz, t, t + .01, 1, 11 + k, 2.45)
            cabeceo(b, t, .3)
        b.expresion(fr(3.1), "grito")
        cop = copa_mundo("copa", (XZ, 0, 40), 1.9)
        gl = bpy.data.objects["copa_globo"]
        gl.scale, gl.location = (1.55,) * 3, (0, 0, .64)
        bpy.data.objects["copa_cuerpo"].scale = (1.25, 1.25, 1)
        yb = 156 * P - .75
        for t, z, s in ((0, 40, 1.9), (2.0, 40, 1.9), (2.03, 3.6, .01), (2.25, 2.75, 1.9), (2.95, 2.75, 1.9), (3.05, 5, .01)):
            key(cop, fr(t), location=(XZ, yb + .2, z), scale=(s,) * 3, rotation_euler=(0, 0, t * 3))
        # maniquí de entrenamiento que recibe el cabezazo; nada de personas
        mq = _vacio("maniqui", (XZ, yb + 1.3, 0))
        ma = mat("maniqui", srgb(250, 250, 255), .4, coat=.4)
        esfera("mq_c", (0, 0, 1.75), (.3, .3, .33), ma, mq)
        esfera("mq_t", (0, 0, 1.0), (.36, .27, .52), mat("maniqui_a", srgb(70, 150, 240), .4, coat=.4), mq)
        _cilindro("mq_p", (0, 0, 0), (0, 0, .6), .07, ma, mq)
        _cilindro("mq_b", (0, 0, 0), (0, 0, .08), .36, ma, mq)
        _caja("isla_m", (0, 0, -.07), (1.3, .8, .12), mat("tablaz0", srgb(44, 96, 226), .6, coat=.2), mq, bisel=.03)
        tc = 5.0
        key(mq, 1, location=(XZ, yb + 1.3, 30))
        key(mq, fr(4.1), location=(XZ, yb + 1.3, 30))
        key(mq, fr(4.1) + 1, location=(XZ, yb + 1.45, 0), rotation_euler=(0, 0, 0))
        key(mq, fr(tc), location=(XZ, yb + 1.45, 0), rotation_euler=(0, 0, 0))
        for k in range(1, 20):
            u = k / FPS
            key(mq, fr(tc) + k, location=(XZ - .8 * u, yb + 1.45 + 4.2 * u, 2.6 * u - 4.9 * u * u), rotation_euler=(-5 * u, 0, 0))
        f = fr(tc)
        b.expresion(fr(4.3), "enfadado")
        b.cabeza(f - 9, 0, .3)
        b.cabeza(f, 0, -.5)
        b.cabeza(f + 12, 0, 0)
        b.pose(f - 9, shoulders=((.3, .3), (.3, -.3)), elbows=(-.4, -.4), lean=-.18)
        b.pose(f, shoulders=((.8, .4), (.8, -.4)), elbows=(-.5, -.5), lean=.5)
        b.pose(f + 14, shoulders=((.05, .12), (.05, -.12)), elbows=(-.2, -.2))
        for d, y in ((-9, 0), (0, .42), (12, .1)):
            key(b.root, f + d, location=(0, y, 0))
        tj = _caja("roja", (XZ - .1, yb, 30), (.62, .06, .9), mat("roja", srgb(235, 16, 36), .4, emit=.5), bisel=.04)
        for t, z in ((0, 30), (tc + .18, 30), (tc + .2, 4.2), (tc + .34, 2.95), (tc + .42, 3.05)):
            key(tj, fr(t), location=(XZ, yb + .3, z), rotation_euler=(0, .12, 0))
        e.chapa(1.62, 2.05, "ZIDANE", e.cz, 2.5, AZUL)
        e.cifra(2.2, 2.95, "1998", "CAMPEÓN DEL MUNDO", "amarillo", y=1130)
        e.cifra(3.15, 4.05, "2", "DE CABEZA EN LA FINAL", "celeste", y=1130)
        e.cifra(4.3, 4.95, "2006", "LA OTRA FINAL", "blanco", y=1130)
        e.grito(5.08, 9, "¡ROJA!", "rojo", 1130)
        e.fx("golpe", t0=5.0, dur=.35)
        e.fx("destello", t0=5.0, dur=.14)
        cara = dict(t=0, sigue=e.sb, de=((.25, 3.6, 1.8), (.1, 2.5, 1.8)), mira=((0, 0, 1.68), (0, 0, 1.72)), lente=42)
        e.planos([cara, frente(1.55, e.sb, -.9, 5.2), dict(t=2.1, sigue=e.sb, de=((-.9, 5.2, 1.5), (-.4, 4.8, 1.6)), mira=((0, 0, 1.9),) * 2, lente=28),
                  lateral(3.0, e.sb, -1), pp(3.5, e.sb, .3), lateral(4.15, e.sb, -1),
                  dict(t=5.1, sigue=e.sb, de=((-.7, 4.6, 1.7), (-.4, 4.1, 1.8)), mira=((0, 0, 1.85), (0, 0, 1.9)), lente=30)],
                 latigos=[1.55, 4.15], temblores=[(3.15, 6, .05), (3.65, 6, .05), (5.0, 9, .1)])
        return e

    def s_cierre(sc, dur):
        c = [(0, 122), (2.1, 122), (3.5, 162)]
        e = montar(sc, "cierre", dur, c, [(0, 156)])
        e.marcador(c, [(0, 156)])
        a, b = e.a, e.b
        b.expresion(1, "feliz")
        jarras(b, 1)
        jarras(b, fr(1.3))
        b.expresion(fr(2.5), "sorpresa")
        b.cabeza(fr(2.0), 0, 0)
        b.cabeza(fr(2.6), .6, 0)
        b.cabeza(fr(3.6), -.5, 0)
        manos_cabeza(b, fr(3.6))
        manos_cabeza(b, fr(dur))
        b.expresion(fr(4.3), "triste")
        a.expresion(1, "enfadado")
        a.expresion(fr(2.2), "grito")
        cabezazos(e.cc, 2.05, 3.2, 12, 14)
        fiesta(a, fr(3.65), fr(dur) + 6, (0, 0, 0), math.pi, .2)
        confeti_desde((XC, META * P + .5, 0), 3.0, 4.5, 170, fr(3.45), fr(dur) + 20, 21)
        e.chapa(.05, .85, "ZIDANE", e.cz, 2.5, AZUL)
        e.chapa(2.02, 2.7, "CRISTIANO", e.cc, 2.75, ROJO)
        e.cifra(.98, 1.95, "156", "ZIDANE EN TOTAL", "celeste", y=1100)
        e.cifra(3.05, 9, "{}", "CRISTIANO DE CABEZA", "rojo", [(3.05, 122), (3.5, 162)], y=1100)
        e.fx("golpe", t0=3.5, dur=.35)
        # la otra orilla se ve por detrás; al llegar, plano de lado con Zidane a cuatro tablas
        e.planos([frente(0, e.sb, -.9, 5.2), lateral(.95, e.sb, -1), pp(1.95, e.sa), espalda(2.55, e.sa, -.5), general(3.25, e.sm, 6.5),
                  pp(4.1, e.sa, -.3), general(4.75, e.sm, 6.8)], latigos=[0, 1.95], temblores=[(3.5, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
