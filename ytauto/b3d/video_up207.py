"""207 «Lamine, Iniesta o un portero»: canchita de barrio entre casas de colores; cada gol es un balón de verdad que cae al montón.
Guion: guiones/207_lamine_iniesta_portero.yaml. Motor: duelo.py.
Lamine 75 (25-12-2026); Iniesta poco más de 100; Jorge Campos 46; Rogério Ceni 131 (69 de penalti, 61 de falta, 1 en jugada)."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

AZU, ROJ, NEG = (120, 24, 70), (200, 28, 44), (34, 34, 44)
R = 0.19                                      # radio de cada balón del montón

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes, pelota
    from .famosos import INIESTA, LAMINE
    from .personaje import Personaje
    from .video_iberia import fiesta
    from .video_maldicion import confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def campos():
        """Uniforme chillón de colores, como los que se diseñaba."""
        p = Personaje("campos", kit=(255, 60, 150), num="1", pelo="corto", pelo_col=(22, 16, 14), piel=(176, 118, 80), ojos=(46, 30, 20),
                      pantalon=(0, 190, 190), medias=(255, 220, 40), ribete=(255, 220, 40), guantes=True).build()
        return p

    def ceni():
        return Personaje("ceni", kit=(30, 30, 38), num="1", pelo="corto", pelo_col=(34, 24, 18), piel=(228, 178, 142), ojos=(70, 46, 28),
                         pantalon=(30, 30, 38), medias=(30, 30, 38), ribete=(220, 40, 50), guantes=True).build()

    def huecos():
        """Sitios de los balones en pirámide de base 7×7 (49+36+25+16+5): 131 justos."""
        out = []
        for c, n in enumerate((7, 6, 5, 4)):
            capa = [((i - (n - 1) / 2) * 2 * R, (j - (n - 1) / 2) * 2 * R, R + c * R * 1.42) for i in range(n) for j in range(n)]
            random.Random(c).shuffle(capa)
            out += capa
        return out + [(s * 1.72, y, R) for s in (-1, 1) for y in (-.5, .45)] + [(1.72, 1.0, R)]

    HUE = huecos()
    ARR = R + 3 * R * 1.42 + R                                  # altura de la cima plana

    def monton(n, x, y, claves, dur, sem=1):
        """Un balón por gol, cayendo a su sitio cuando el contador lo cuenta."""
        rng = random.Random(sem)
        t = 0.0
        i = 0
        while i < 131 and t < dur + .4:
            while i < 131 and valor(claves, t) >= i + .5:
                hx, hy, hz = HUE[i]
                b = pelota(f"m{n}{i}", R)
                b.rotation_euler = [rng.uniform(0, 6) for _ in range(3)]
                f = fr(t)
                if t > 0:
                    key(b, f - 10, location=(x + hx, y + hy, -40))
                    for k in range(-9, 1, 3):
                        u = (k + 9) / 9
                        key(b, f + k, location=(x + hx * (1 + .5 * (1 - u)), y + hy, hz + 5.5 * (1 - u * u)))
                    key(b, f + 3, location=(x + hx, y + hy, hz + .16))
                    key(b, f + 6, location=(x + hx, y + hy, hz))
                else:
                    b.location = (x + hx, y + hy, hz)
                i += 1
            t += 1 / FPS / 2

    def mundo(dur):
        degradado([(0.0, (255, 214, 190)), (0.5, (255, 196, 170)), (0.6, (252, 160, 160)), (0.75, (190, 130, 200)), (1.0, (96, 90, 190))], 1.0)
        ve, ve2, li = mat("pista", srgb(24, 150, 120), .7, coat=.15), mat("pista2", srgb(214, 96, 60), .8), mat("lin", srgb(250, 250, 244), .6)
        _caja("suelo", (0, -1, -.1), (11, 13, .2), ve)
        _caja("suelo2", (0, -1, -.13), (40, 34, .2), ve2)
        for s in (-1, 1):
            _caja(f"banda{s}", (s * 5.2, -1, .004), (.1, 12.4, .012), li)
            _caja(f"fondo{s}", (0, -1 + s * 6.2, .004), (10.4, .1, .012), li)
        for k in range(48):
            a, b = 2 * math.pi * k / 48, 2 * math.pi * (k + 1) / 48
            _cilindro(f"cir{k}", (2.6 * math.cos(a), 2.6 * math.sin(a), 0), (2.6 * math.cos(b), 2.6 * math.sin(b), 0), .035, li, None, 6)
        rng = random.Random(7)
        cols = [(250, 180, 40), (40, 150, 200), (240, 90, 80), (60, 180, 130), (180, 90, 190), (250, 130, 60), (240, 220, 200), (30, 110, 150)]
        vi, ma, te = mat("vidrio", srgb(255, 230, 150), .3, emit=.35), mat("marco", srgb(255, 250, 240), .6), mat("teja", srgb(180, 80, 56), .8)
        ve0 = _caja("ven_v", (0, 0, -60), (.7, .06, .9), vi, bisel=.02)
        ve1 = _caja("ven_m", (0, 0, -60), (.94, .05, 1.14), ma, bisel=.03)

        def casa(i, x, y, an, al, giro):
            e = _vacio(f"casa{i}", (x, y, 0))
            e.rotation_euler = (0, 0, giro)
            _caja(f"casa{i}c", (0, -1.2, al / 2), (an, 2.4, al), mat(f"casa_{i % 8}", srgb(*cols[i % 8]), .85), e, bisel=.05)
            _caja(f"casa{i}t", (0, -1.1, al + .1), (an + .3, 2.8, .22), te if i % 3 else ma, e, bisel=.05)
            for px in range(int(an // 1.3)):
                for pz in range(int((al - .8) // 1.7)):
                    q = (-an / 2 + .85 + px * 1.35, .03, 1.7 + pz * 1.7)
                    copia(ve1, f"vm{i}{px}{pz}", q, padre=e)
                    copia(ve0, f"vv{i}{px}{pz}", (q[0], .06, q[2]), padre=e)
            if i % 2:
                _caja(f"toldo{i}", (0, .45, 1.0), (an * .7, .9, .1), mat(f"toldo{i % 3}", srgb(*cols[(i + 3) % 8]), .7), e).rotation_euler = (-.35, 0, 0)

        x = -12.5
        for i in range(8):
            an = rng.choice((2.9, 3.2, 3.6))
            casa(i, x + an / 2, -8.2 - .3 * (i % 2), an, rng.uniform(4.6, 7.6), 0)
            x += an + .05
        for s in (-1, 1):
            for i in range(4):
                casa(10 + i + (4 if s > 0 else 0), s * 7.2, -5.2 + i * 3.5, 3.3, rng.uniform(4.2, 7), s * math.pi / 2)
        # muro bajo de colores
        for i in range(16):
            _caja(f"muro{i}", (-6 + i * .8, -7.2, .55), (.78, .2, 1.1), mat(f"muro{i % 4}", srgb(*((250, 250, 244), (255, 200, 50), (30, 160, 180), (236, 80, 120))[i % 4]), .8), bisel=.02)
        # porterías pequeñas
        for s in (-1, 1):
            po = mat("poste", srgb(250, 250, 252), .3, coat=.5)
            g = _vacio(f"por{s}", (s * 4.9, -2.4, 0))
            g.rotation_euler = (0, 0, s * math.pi / 2)
            for q in (-1, 1):
                _cilindro(f"po{s}{q}", (q * 1.4, 0, 0), (q * 1.4, 0, 1.9), .06, po, g)
            _cilindro(f"po{s}l", (-1.4, 0, 1.9), (1.4, 0, 1.9), .06, po, g)
            for k in range(11):
                _cilindro(f"rd{s}{k}", (-1.4 + k * .28, 0, 1.9), (-1.4 + k * .28, -.7, 0), .01, po, g, 6)
            for k in range(6):
                _cilindro(f"rh{s}{k}", (-1.4, -.7 * k / 6, 1.9 - 1.9 * k / 6), (1.4, -.7 * k / 6, 1.9 - 1.9 * k / 6), .01, po, g, 6)
        # guirnaldas de banderines que se mecen
        cu = mat("cuerda", srgb(250, 245, 235), .8)
        for g in range(5):
            y0, z0 = -5.6 + g * 1.5, 5.3 + .35 * (g % 2)
            e = _vacio(f"guir{g}", (0, y0, z0))
            for f in range(1, fr(dur) + 10, 10):
                key(e, f, rotation_euler=(.12 * math.sin(f * .07 + g), 0, 0))
            ant = None
            for k in range(25):
                x = -7 + k * 14 / 24
                p = Vector((x, 0, -1.0 * (1 - (x / 7) ** 2)))
                if ant is not None:
                    _cilindro(f"gc{g}{k}", ant, p, .012, cu, e, 6)
                me = bpy.data.meshes.new(f"gb{g}{k}")
                me.from_pydata([(p.x - .22, 0, p.z), (p.x + .22, 0, p.z), (p.x, 0, p.z - .5)], [], [(0, 1, 2)])
                me.materials.append(mat(f"ban{(k + g) % 6}", srgb(*((255, 70, 110), (255, 214, 50), (40, 190, 180), (250, 250, 250), (120, 90, 220), (255, 140, 50))[(k + g) % 6]), .7))
                o = bpy.data.objects.new(f"gb{g}{k}", me)
                bpy.context.scene.collection.objects.link(o)
                o.parent = e
                ant = p
        nubes(10, ((-26, 26), (-34, -20), (7, 15)), 3, (255, 226, 214), (1.4, 3))

    CL = {"l": [(0, 75)], "i": [(0, 101)], "p": [(0, 0)]}

    def montar(sc, nombre, dur, l=((0, 0),), i=((0, 0),), p=((0, 0),), etq="PORTERO", off=99):
        e = Escena(sc, nombre, dur, AZU, ROJ, "A", "B")
        mundo(dur)
        e.contadores([("LAMINE", list(l), AZU, off), ("INIESTA+", list(i), ROJ, 99), (etq, list(p), NEG, 99)])
        return e

    def pon(e, f, h, x, y, dur, sem, z=0.0, giro=0.0):
        p = _alto(f(), h)
        p.root["fisica"] = True
        p.reposo(1)
        key(p.root, 1, location=(x, y, z), rotation_euler=(0, 0, math.pi + giro))
        vida(p, dur, sem)
        q = Vector((x, y, z))
        p.pos = lambda t: q
        p.q = q
        return p

    def tira(p, t0, t1, n, sem, alto=2.4):
        """Dispara un balón tras otro hacia un lado de la cámara."""
        q = p.q
        for i in range(n):
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            s = 1 if i % 2 else -1
            b = pelota(f"tir{sem}_{i}", .17)
            pie = q + Vector((s * .2, .66, .17))
            al = q + Vector((s * 2.4, 8.5, alto + (i % 3) * .5))
            key(b, fr(t) - 8, location=(0, 0, -40))
            key(b, fr(t) - 7, location=pie)
            key(b, fr(t), location=pie, rotation_euler=(0, 0, 0))
            for k in range(2, 13, 2):
                u = k / 12
                key(b, fr(t) + k, location=pie.lerp(al, u) + Vector((0, 0, 1.0 * math.sin(math.pi * u))), rotation_euler=(-k * .8, 0, k * .2))
            key(b, fr(t) + 13, location=(0, 0, -40))
            p.pose(fr(t) - 4, hips=((.7, 0) if s < 0 else (0, .7)), knees=((1.0, .2) if s < 0 else (.2, 1.0)), shoulders=((-.3, 1.0), (-.3, -1.0)), elbows=(-.4, -.4), lean=.12)
            p.pose(fr(t) + 1, hips=((-1.15, .1) if s < 0 else (.1, -1.15)), knees=(.12, .12), shoulders=((-.5, 1.2), (-.5, -1.2)), elbows=(-.4, -.4), lean=-.08)
        p.reposo(fr(t1) + 9)

    def salto(p, t, alto=.55):
        for k, z in ((-3, 0), (0, .2), (4, alto), (9, .15), (11, 0)):
            key(p.root, fr(t) + k, location=p.q + Vector((0, 0, z)))

    # --- tomas
    def pp(t, p, lado=.35, sube=.13):
        return dict(t=t, sigue=p.pos, de=((lado, 3.5, 1.65), (lado * .5, 2.95, 1.6)), mira=((0, 0, 1.38 + sube), (0, 0, 1.4 + sube)), lente=38)

    def medio(t, p, lado=.7, d=5.2):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.5), (lado * .5, d - .6, 1.4)), mira=((0, 0, 1.05), (0, 0, 1.05)), lente=30)

    def bajo(t, p, lado=.9):
        return dict(t=t, sigue=p.pos, de=((lado, 3.9, .35), (lado * .8, 3.6, .4)), mira=((0, 0, 1.15), (0, 0, 1.2)), lente=26)

    def pila(t, x, y, lado=1.6, d=5.6, z=2.6, alto=.6):
        c = Vector((x, y, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, z), (lado * .7, d - .7, z - .2)), mira=((0, 0, alto), (0, 0, alto)), lente=28)

    def general(t, d=8.2, lado=.7, z=2.1, y=-1.4, alto=1.25):
        c = Vector((0, y, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, z), (lado * .4, d - .8, z - .2)), mira=((0, 0, alto), (0, 0, alto)), lente=28)

    def s_gancho(sc, dur):
        """Lamine 1,21 · Iniesta 2,19 · portero 3,07."""
        e = montar(sc, "gancho", dur)
        e.meta["contadores"] = None
        a, b, c = pon(e, LAMINE, 1.72, 1.3, 0, dur, 3), pon(e, campos, 1.72, 0, .3, dur, 9), pon(e, INIESTA, 1.7, -1.3, 0, dur, 15)
        monton("g", 0, -3.0, [(0, 60), (.6, 131)], dur)
        a.expresion(1, "grito")
        b.expresion(1, "sorpresa")
        c.expresion(1, "feliz")
        jarras(b, 1)
        tira(a, .3, 1.0, 2, 1)
        c.expresion(fr(2.2), "enfadado")
        b.expresion(fr(3.1), "picaro")
        brazos_arriba(b, fr(3.1), .7)
        e.titulo("¿QUIÉN METIÓ", "MÁS GOLES?")
        e.chapa(1.21, 2.1, "LAMINE YAMAL", a.root, 2.35, AZU)
        e.chapa(2.19, 3.0, "INIESTA", c.root, 2.35, ROJ)
        e.chapa(3.07, 9, "¿UN PORTERO?", b.root, 2.4, NEG)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, 8.0, .5, 1.8), pp(1.17, a, .35, .34), pp(2.14, c, -.35, .34), pp(3.03, b, .25, .34)], latigos=[1.17, 2.14, 3.03], temblores=[(0, 9, .05)])
        return e

    def s_lamine(sc, dur):
        """19 años .69 · 75 1,67."""
        c = [(0, 0), (.25, 0), (1.7, 75)]
        e = montar(sc, "lamine", dur, c)
        a = pon(e, LAMINE, 1.72, 0, 0, dur, 3)
        monton("l", 0, -2.6, c, dur)
        a.expresion(1, "grito")
        a.expresion(fr(1.72), "feliz")
        tira(a, .35, 1.35, 3, 2)
        brazos_arriba(a, fr(1.9), .6)
        e.cifra(.67, 1.4, "19", "AÑOS", "blanco", y=1130)
        e.cifra(1.65, 9, "75", "GOLES YA", "amarillo", y=1130)
        e.planos([medio(0, a, .7), pila(.68, 0, -2.6, 3.6, 5.0), pp(1.6, a, .35)], latigos=[0], temblores=[(.7, 28, .02), (1.67, 7, .05)])
        return e

    def s_iniesta(sc, dur):
        """gol del Mundial .95-1,25 · cien 2,27 · va primero 3,73."""
        c = [(0, 0), (.4, 0), (2.35, 101)]
        e = montar(sc, "iniesta", dur, [(0, 75)], c)
        a = pon(e, INIESTA, 1.7, 0, 0, dur, 15)
        monton("i", 0, -2.6, c, dur, 2)
        a.expresion(1, "enfadado")
        a.expresion(fr(.95), "grito")
        a.expresion(fr(2.4), "sorpresa")
        a.expresion(fr(3.6), "feliz")
        tira(a, .5, 1.9, 4, 3)
        fiesta(a, fr(3.65), fr(dur) + 6, tuple(a.q), math.pi, .2)
        e.chapa(.1, .8, "INIESTA", a.root, 2.35, ROJ)
        e.cifra(.92, 1.75, "¡GOL!", "FINAL DEL MUNDIAL", "amarillo", y=1130)
        e.cifra(2.25, 3.4, "+100", "GOLES", "rojo", y=1130)
        e.cifra(3.72, 9, "1º", "DE MOMENTO", "amarillo", y=1130)
        confeti_desde((0, .5, 0), 2.6, 4.2, 120, fr(3.7), fr(dur) + 20, 21)
        e.planos([pp(0, a, .3, .34), bajo(.85, a, -.9), pila(1.65, 0, -2.6, -3.6, 5.0), pp(2.25, a, -.3), pila(2.95, 0, -2.6, 3.6, 4.4, 2.2), medio(3.6, a, .5, 5.0)],
                 latigos=[0, 3.6], temblores=[(1.6, 20, .02), (2.27, 7, .05), (3.73, 8, .04)])
        return e

    def s_campos(sc, dur):
        """portero .29 · Campos 1,07 · delantero 2,09 · ni a 50 3,35."""
        c = [(0, 0), (1.3, 0), (3.0, 46)]
        e = montar(sc, "campos", dur, [(0, 75)], [(0, 101)], c, "CAMPOS")
        a = pon(e, campos, 1.72, 0, 0, dur, 9)
        monton("c", 0, -2.6, c, dur, 3)
        a.expresion(1, "picaro")
        a.expresion(fr(1.4), "grito")
        a.expresion(fr(3.2), "sorpresa")
        a.expresion(fr(3.6), "triste")
        jarras(a, 1)
        tira(a, 1.5, 2.7, 3, 4)
        manos_cabeza(a, fr(3.3))
        e.chapa(.95, 1.75, "JORGE CAMPOS", a.root, 2.35, (230, 40, 130))
        e.cifra(1.98, 2.7, "¡DELANTERO!", "", "blanco", y=1130)
        e.cifra(3.1, 9, "¡TAMPOCO!", "", "rojo", y=1130)
        e.planos([pp(0, a, -.3), medio(.9, a, .8), bajo(1.8, a, .9), pila(2.5, 0, -2.6, 3.6, 4.6, 2.2, .5), pp(3.12, a, .3)], latigos=[0], temblores=[(3.15, 8, .05)])
        return e

    def s_raro(sc, dur):
        """raro .67 · falta otro 1,15 · Rogério Ceni 2,55 · Brasil 3,67. Sale de detrás del montón de Iniesta."""
        e = montar(sc, "raro", dur, [(0, 75)], [(0, 101)], [(0, 0)], "CENI")
        a = pon(e, ceni, 1.8, 0, 0, dur, 21)
        monton("r", 2.7, -2.6, [(0, 101)], dur, 2)
        i = pon(e, INIESTA, 1.7, 2.3, -.4, dur, 15, giro=.35)
        i.expresion(1, "feliz")
        i.expresion(fr(1.3), "sorpresa")
        i.cabeza(fr(1.2), 0, 0)
        i.cabeza(fr(1.5), -.8, 0)
        a.expresion(1, "picaro")
        a.expresion(fr(2.5), "enfadado")
        jarras(a, 1)
        e.cifra(1.15, 2.4, "¿OTRO?", "PORTERO", "blanco", y=1130)
        e.chapa(2.55, 9, "ROGÉRIO CENI", a.root, 2.45, NEG)
        e.fx("golpe", t0=2.55, dur=.35)
        cara = dict(t=0, sigue=a.pos, de=((.3, 3.5, 1.8), (.12, 2.3, 1.7)), mira=((0, 0, 1.55), (0, 0, 1.62)), lente=40)
        e.planos([cara, pp(1.13, i, .3), bajo(1.85, a, -.9), medio(2.5, a, .6, 4.8), pp(3.4, a, -.3, .3)], latigos=[1.13, 2.5], temblores=[(2.55, 8, .05)])
        return e

    def s_ceni(sc, dur):
        """69 .15 de penalti 1,11 · 61 1,67 de falta 2,49 · 1 3,21 en jugada 3,89."""
        c = [(0, 0), (.1, 0), (1.45, 69), (1.62, 69), (2.8, 130), (3.2, 130), (3.3, 131)]
        e = montar(sc, "ceni", dur, [(0, 75)], [(0, 101)], c, "CENI")
        a = pon(e, ceni, 1.8, 0, 0, dur, 21)
        monton("k", 0, -2.6, c, dur, 5)
        a.expresion(1, "grito")
        a.expresion(fr(3.35), "feliz")
        tira(a, .3, 1.3, 3, 5)
        tira(a, 1.8, 2.6, 3, 6, 3.6)
        brazos_arriba(a, fr(3.4), .9)
        e.cifra(.12, 1.6, "{}", "DE PENALTI", "amarillo", [(.1, 0), (1.45, 69)], y=1130)
        e.cifra(1.66, 3.0, "{}", "DE FALTA", "amarillo", [(1.62, 0), (2.75, 61)], y=1130)
        e.cifra(3.2, 9, "1", "EN JUGADA", "verde", y=1130)
        e.planos([bajo(0, a, .9), pila(.75, 0, -2.6, 3.6, 5.0), medio(1.62, a, -.7), pila(2.3, 0, -2.6, -3.6, 4.8, 2.4, .8), pp(3.15, a, .3), general(3.9, 6.6, .6, 1.8)],
                 latigos=[0, 1.62], temblores=[(.8, 24, .025), (2.3, 18, .025), (3.21, 7, .05)])
        return e

    def s_cierre(sc, dur):
        """Iniesta .15 · +100 1,21 · portero 1,77 · 131 2,27. Ceni, de pie en la cima del suyo."""
        e = montar(sc, "cierre", dur, [(0, 75)], [(0, 101)], [(0, 131)], "CENI")
        monton("x", 2.2, -2.9, [(0, 101)], dur, 2)
        monton("y", -1.75, -2.4, [(0, 131)], dur, 5)
        i = pon(e, INIESTA, 1.7, 1.75, .1, dur, 15)
        a = pon(e, ceni, 1.8, -1.75, -2.4, dur, 21, ARR)
        i.expresion(1, "feliz")
        i.expresion(fr(1.7), "sorpresa")
        jarras(i, 1)
        manos_cabeza(i, fr(1.9))
        a.expresion(1, "picaro")
        a.expresion(fr(2.2), "grito")
        a.expresion(fr(3.0), "feliz")
        jarras(a, 1)
        fiesta(a, fr(2.27), fr(dur) + 6, tuple(a.q), math.pi, .12)
        confeti_desde((-1.75, -1.6, ARR), 2.8, 4.4, 150, fr(2.27), fr(dur) + 20, 22)
        e.cifra(1.0, 1.6, "+100", "INIESTA", "rojo", y=1130)
        e.cifra(2.25, 9, "131", "UN PORTERO", "amarillo", y=1130)
        e.fx("golpe", t0=2.27, dur=.35)
        e.planos([pp(0, i, .3), medio(.9, i, .6, 5.0), bajo(1.6, a, -.8), pp(2.22, a, -.3), pila(2.95, -1.75, -2.4, -.8, 6.6, 2.3, 1.35), general(3.7, 9.0, .3, 2.2)],
                 latigos=[0, 1.6], temblores=[(2.27, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
