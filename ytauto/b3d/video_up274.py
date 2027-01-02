"""274 «Messi solo o la selección de México»: parque acuático; cada título es un bloque y el que se queda corto se hunde con flotador.
Guion: guiones/274_messi_titulos_mexico.yaml. Motor: duelo.py.
México 18 = 13 de la Concacaf + Confederaciones 1999 + Liga de Naciones 2025 + Copa Concacaf 2015 + 2 NAFC. Messi 46 = 35 + 4 + 4 + 3."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

CEL, VER = (30, 120, 210), (0, 120, 70)
XA, XB = 1.5, -1.5                            # Messi a la izquierda en cámara
BH, RB = 0.36, 0.92                           # alto y medio ancho del bloque
HUNDE = -2.2                                  # altura (en bloques) a la que queda flotando

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes
    from .famosos import MESSI
    from .video_iberia import fiesta
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza
    from .video_up199 import _mar, bote, contra, general, medio, palmera, picado, pila, pp
    from .video_up201 import numero
    from .video_up273 import dos, mexicano, ppm

    def tobogan(n, x, y, z, r, vueltas, col, col2, sent=1):
        """Tobogán de tubo en espiral con soportes."""
        ms = [mat(f"tob{col}", srgb(*col), .25, coat=.6), mat(f"tob{col2}", srgb(*col2), .25, coat=.6)]
        N = int(vueltas * 20)
        ant = None
        for k in range(N + 1):
            a = sent * k * 2 * math.pi / 20
            p = Vector((x + r * math.cos(a), y + r * math.sin(a), z * (1 - k / N) + .3))
            if ant is not None:
                _cilindro(f"{n}{k}", tuple(ant), tuple(p + (p - ant) * .12), .62, ms[(k // 4) % 2], None, 16)
            ant = p
        for k in range(4):
            a = k * math.pi / 2
            _cilindro(f"{n}s{k}", (x + r * 1.0 * math.cos(a), y + r * math.sin(a), -1), (x + r * math.cos(a), y + r * math.sin(a), z * .95), .12, mat("sop", srgb(250, 250, 252), .4))
        _torno(f"{n}t", [(0, z + 2.6), (r * .95, z + 1.5), (r * .95, z + 1.35), (0, z + 1.6)], ms[0], 24, (x, y, 0))
        _cilindro(f"{n}p", (x, y, -1), (x, y, z + 2), .2, mat("sop", srgb(250, 250, 252), .4))

    def flotador(n, r=.56, g=.17, cols=((240, 50, 70), (250, 250, 250))):
        v = _vacio(n)
        for k in range(8):
            a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
            m = mat(f"flo{cols[k % 2]}", srgb(*cols[k % 2]), .3, coat=.5)
            vs, fs = [], []
            for i in range(7):
                a = a0 + (a1 - a0) * i / 6
                for j in range(14):
                    b = 2 * math.pi * j / 14
                    vs.append(((r + g * math.cos(b)) * math.cos(a), (r + g * math.cos(b)) * math.sin(a), g * math.sin(b)))
                    if i < 6:
                        j2 = (j + 1) % 14
                        fs.append((i * 14 + j, (i + 1) * 14 + j, (i + 1) * 14 + j2, i * 14 + j2))
            me = bpy.data.meshes.new(f"{n}{k}")
            me.from_pydata(vs, [], fs)
            me.materials.append(m)
            for p in me.polygons:
                p.use_smooth = True
            o = bpy.data.objects.new(f"{n}{k}", me)
            bpy.context.scene.collection.objects.link(o)
            o.parent = v
        return v

    def pato(n, x, y, s, dur, f0):
        """Pato hinchable que se mece."""
        am, na, ng = mat("pato", srgb(255, 212, 40), .3, coat=.5), mat("pico", srgb(255, 120, 30), .4), mat("ojo_p", srgb(20, 20, 26), .3)
        v = _vacio(n, (x, y, 0))
        esfera(n + "c", (0, 0, .35 * s), (.8 * s, 1.05 * s, .55 * s), am, v)
        esfera(n + "h", (0, .6 * s, 1.15 * s), (.48 * s,) * 3, am, v)
        esfera(n + "q", (0, 1.1 * s, 1.08 * s), (.22 * s, .22 * s, .09 * s), na, v)
        esfera(n + "r", (0, -1.0 * s, .65 * s), (.3 * s, .35 * s, .25 * s), am, v)
        for q in (-1, 1):
            esfera(f"{n}o{q}", (q * .2 * s, 1.0 * s, 1.3 * s), (.06 * s,) * 3, ng, v, 10)
            esfera(f"{n}a{q}", (q * .75 * s, -.1 * s, .5 * s), (.18 * s, .6 * s, .32 * s), am, v)
        for f in range(1, fr(dur) + 12, 10):
            key(v, f, location=(x, y, .08 * math.sin(f * .08 + f0)), rotation_euler=(.07 * math.sin(f * .07 + f0), .07 * math.sin(f * .09 + f0), .3 * math.sin(f * .02 + f0)))

    def mundo(dur):
        degradado([(0.0, (30, 160, 190)), (0.49, (220, 248, 250)), (0.56, (130, 214, 245)), (0.72, (50, 150, 235)), (1.0, (26, 90, 210))], 0.95)
        _caja("agua", (0, -6, -.2), (26, 40, .2), _mar())
        bo, bo2, ar = mat("borde", srgb(250, 250, 252), .5, coat=.3), mat("borde2", srgb(40, 130, 220), .4, coat=.4), mat("deck", srgb(248, 214, 160), .9)
        _caja("deck", (0, -58, .05), (200, 78, .5), ar)
        for s in (-1, 1):
            _caja(f"deck{s}", (s * 53, 0, .05), (90, 60, .5), ar)
        for k in range(40):                                     # bordillo de azulejo
            _caja(f"bz{k}", (-12.6 + k * .65, -18.8, .22), (.62, .7, .4), bo if k % 2 else bo2, bisel=.04)
        for s in (-1, 1):
            for k in range(30):
                _caja(f"bl{s}{k}", (s * 8.3, -18.4 + k * .7, .22), (.7, .67, .4), bo if k % 2 else bo2, bisel=.04)
        rng = random.Random(8)
        tobogan("ta", -7.4, -27, 11, 2.7, 2.6, (255, 70, 120), (255, 214, 50))
        tobogan("tb", 8.0, -29, 14, 3.0, 3.0, (60, 200, 120), (255, 150, 40), -1)
        tobogan("tc", .6, -38, 17, 3.3, 3.2, (130, 80, 230), (60, 200, 240))
        for i, x in enumerate((-16, -12.5, 13, 17, -20, 21)):
            palmera(f"pl{i}", x, -22 - 2 * (i % 3), .2, rng.uniform(5.5, 8), rng)
        cols = [(240, 60, 90), (40, 140, 230), (255, 190, 40), (60, 190, 120)]
        for i in range(12):                                     # sombrillas a los lados
            s, k = (1 if i % 2 else -1), i // 2
            x, y = s * (9.9 + .9 * (k % 2)), -17 + k * 3.1
            m = mat(f"som{i % 4}", srgb(*cols[i % 4]), .6)
            _cilindro(f"sop{i}", (x, y, .2), (x, y, 2.9), .06, bo)
            for q in range(8):
                o = _torno(f"som{i}{q}", [(0, 3.2), (1.5, 2.6)], m if q % 2 else bo, 2, (x, y, 0))
                o.data.clear_geometry()
                a0, a1 = q * math.pi / 4, (q + 1) * math.pi / 4
                o.data.from_pydata([(0, 0, 3.25), (1.5 * math.cos(a0), 1.5 * math.sin(a0), 2.65), (1.5 * math.cos(a1), 1.5 * math.sin(a1), 2.65)], [], [(0, 1, 2)])
            _caja(f"tum{i}", (x - s * .2, y + 1.2, .5), (.8, 1.7, .14), mat(f"tum{i % 3}", srgb(*cols[(i + 1) % 4]), .7), bisel=.05)
        pato("pa", -4.7, -7.5, 1.15, dur, 0)
        pato("pb", 5.0, -9.5, 1.35, dur, 2)
        pato("pc", .3, -13, 1.1, dur, 4)
        for i, (x, y) in enumerate(((-3.4, 2.2), (3.6, 1.7), (2.2, -5.2), (-5.9, -2.2))):
            f = flotador(f"fs{i}", .5, .15, (cols[i], (250, 250, 250)))
            for q in range(1, fr(dur) + 12, 10):
                key(f, q, location=(x + .1 * math.sin(q * .03 + i), y, .05 + .05 * math.sin(q * .08 + i)), rotation_euler=(.06 * math.sin(q * .07 + i), .06 * math.sin(q * .06), q * .004))
        nubes(18, ((-34, 34), (-70, -46), (16, 36)), 9, (255, 255, 255), (1.4, 3))

    TA = [(4, (120, 200, 250)), (7, (30, 50, 130)), (11, (255, 130, 190)), (99, (170, 20, 60))]
    TBAR = [(10, (170, 20, 60)), (17, (20, 60, 160)), (99, (245, 180, 40))]
    TTOT = [(10, (170, 20, 60)), (17, (20, 60, 160)), (35, (245, 180, 40)), (39, (120, 200, 250)), (42, (30, 50, 130)), (99, (255, 130, 190))]
    TMEX = [(13, (0, 130, 76)), (14, (245, 245, 248)), (15, (210, 36, 54)), (99, (245, 180, 40))]

    def torre(n, x, tramos, alt, maxi, dur):
        """Torre que sale del agua: cuelga de la plataforma, y el bloque a ras de agua lleva el número por el que va. alt = [(t, bloques fuera)]."""
        bl, oro = mat("num_b", srgb(255, 255, 255), .5), mat("oro_b", srgb(255, 190, 50), .22, coat=.7)
        ca = _vacio(f"{n}_ca", (x, 0, 0))
        ca["fisica"] = True
        _caja(f"{n}_pl", (0, 0, -.07), (RB * 2 + .3, RB * 2 + .3, .14), oro, ca, bisel=.05)
        for k in range(maxi):
            col = next(c for h, c in tramos if k < h)
            g = _vacio(f"{n}_g{k}", (0, 0, -.14 - (k + .5) * BH))
            g.parent = ca
            g.rotation_euler = (0, 0, .07 * math.sin(k * 2.4))
            _caja(f"{n}_b{k}", (0, 0, 0), (RB * 2, RB * 2, BH - .03), mat(f"blq{col}", srgb(*col), .35, coat=.5), g, bisel=.05)
            t = numero(f"{n}_n{k}", str(k + 1), (0, RB + .012, 0), .33, mat("num_n", srgb(30, 30, 50), .5) if sum(col) > 560 else bl)
            if t is not None:
                t.parent = g
        z = lambda t: .14 + valor(alt, t) * BH
        for f in range(1, fr(dur) + 8):
            t = (f - 1) / FPS
            zz = z(t)
            m = max(0, min(1, (.3 - zz) / .6))                     # hundida: se mece
            key(ca, f, location=(x, 0, zz + m * .05 * math.sin(t * 4 + x)), rotation_euler=(m * .05 * math.sin(t * 3), m * .05 * math.sin(t * 2.6 + 1), 0))
        rng = random.Random(int(x * 10))                           # espuma alrededor
        es = mat("espuma", srgb(245, 253, 255), .7)
        for i in range(22):
            a = i * 2 * math.pi / 22
            s = rng.uniform(.08, .15)
            o = esfera(f"{n}_e{i}", (x + 1.28 * math.cos(a), 1.28 * math.sin(a), 0), (s, s, s * .5), es, seg=14)
            for f in range(1, fr(dur) + 8, 7):
                q = 1 + .35 * math.sin(f * .3 + i)
                key(o, f, scale=(s * q, s * q, s * .5 * q))
        return ca, lambda t: Vector((x, 0, z(t)))

    def montar(sc, nombre, dur, ca, cb, aa=None, ab=None, ta=TA, etq="MESSI SOLO", marcador=True):
        """ca/cb: contadores; aa/ab: bloques fuera del agua (si no, los del contador)."""
        e = Escena(sc, nombre, dur, CEL, VER, etq, "SELECCIÓN DE MÉXICO")
        mundo(dur)
        aa, ab = aa or ca, ab or cb
        e.ca, e.sa = torre("a", XA, ta, aa, int(max(v for _, v in aa)) + 8, dur)
        e.cb, e.sb = torre("b", XB, TMEX, ab, int(max(v for _, v in ab)) + 6, dur)
        e.a, e.b = _alto(MESSI("messi"), 1.7), _alto(mexicano(), 1.72)
        for i, (p, c) in enumerate(((e.a, e.ca), (e.b, e.cb))):
            p.root.parent = c
            p.root["fisica"] = True
            p.place((0, 0, 0), math.pi, 1)
            p.reposo(1)
            p.base = (0, 0, 0)
            vida(p, dur, 11 * i + 3)
        e.sg = lambda t: Vector((0, 0, max(e.sa(t).z, e.sb(t).z)))
        e.sl = lambda t: Vector((0, 0, min(e.sa(t).z, e.sb(t).z)))
        for s, x, al in ((e.sa, XA, aa), (e.sb, XB, ab)):           # flotador cuando se hunde
            if min(v for _, v in al) < -1:
                fl = flotador(f"flot{x}")
                fl["fisica"] = True
                den = False
                for f in range(1, fr(dur) + 8):
                    t = (f - 1) / FPS
                    h = s(t).z < -.35
                    if h != den or f == 1:
                        if f > 1:
                            key(fl, f - 1, scale=(1, 1, 1) if den else (.001,) * 3)
                        key(fl, f + (0 if f == 1 or not h else 2), scale=(1, 1, 1) if h else (.001,) * 3)
                        if h and f > 1:
                            salpicon_agua(t, x, .5, int(abs(x) * 10) + f)
                        den = h
                    key(fl, f, location=(x, 0, .07 + .05 * math.sin(t * 4 + x)), rotation_euler=(.05 * math.sin(t * 3), .05 * math.sin(t * 2.6 + 1), 0))
        if marcador:
            e.marcador(ca, cb)
        return e

    def salpicon_agua(t, x, y, sem, n=26):
        rng = random.Random(sem)
        m = mat("gota_a", srgb(215, 245, 255), .15, coat=.6)
        for i in range(n):
            s = rng.uniform(.05, .13)
            o = esfera(f"sa{sem}_{i}", (0, 0, -30), (s,) * 3, m, seg=8)
            a, v, w = rng.uniform(0, 6.28), rng.uniform(1.2, 2.4), rng.uniform(3, 6.5)
            key(o, fr(t) - 1, location=(x + .9 * math.cos(a), .9 * math.sin(a), -1))
            for k in range(0, 40, 2):
                u = k / FPS
                key(o, fr(t) + k, location=(x + (.9 + v * u) * math.cos(a), (.9 + v * u) * math.sin(a), max(-1, w * u - 4.9 * u * u)))

    def flota(t, s, lado=.3):
        """A ras de agua: el que flota, de cintura para arriba."""
        return dict(t=t, sigue=s, de=((lado, 4.5, 1.95), (lado * .5, 4.1, 1.9)), mira=((0, 0, 1.5), (0, 0, 1.5)), lente=36)

    def s_gancho(sc, dur):
        """títulos .55 · Messi 1,15 · solo 1,53 · selección 2,23 · México 2,67 · historia 3,33."""
        e = montar(sc, "gancho", dur, [(0, 6), (dur + .5, 15)], [(0, 7), (dur + .5, 14)], marcador=False)
        e.a.expresion(1, "grito")
        e.b.expresion(1, "feliz")
        bote(e.b, 0, 1.2)
        bote(e.a, 0, 1.0)
        jarras(e.a, fr(1.15))
        e.a.expresion(fr(1.15), "picaro")
        e.b.expresion(fr(2.2), "grito")
        bote(e.b, 2.3, dur + .2)
        e.titulo("¿QUIÉN TIENE", "MÁS TÍTULOS?")
        e.chapa(1.15, 2.15, "MESSI, ÉL SOLO", e.a.root, 2.3, CEL)
        e.cifra(2.25, 9, "¿O MÉXICO?", "", "verde", y=1130)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([dos(0, e, 8.8), pp(1.1, e.sa, .3), contra(1.7, e.sa, -1), ppm(2.2, e.sb, .3), medio(2.95, e.sb, -.9)], latigos=[1.1, 2.2], temblores=[(0, 8, .05)])
        return e

    def s_mexico(sc, dur):
        """13 .67 · Concacaf 1,13 · Confederaciones 1,97 · Liga de Naciones 2,65 · 3 copas 3,69 · 18 4,49."""
        c = [(0, 0), (.4, 0), (1.5, 13), (1.75, 13), (2.1, 14), (2.55, 14), (2.9, 15), (3.6, 15), (4.35, 18)]
        e = montar(sc, "mexico", dur, [(0, 0)], c)
        e.b.expresion(1, "grito")
        bote(e.b, .4, 1.6)
        e.b.expresion(fr(1.7), "picaro")
        jarras(e.b, fr(1.75))
        e.b.expresion(fr(3.5), "grito")
        bote(e.b, 3.6, dur + .2)
        e.a.expresion(1, "picaro")
        jarras(e.a, 1)
        e.a.expresion(fr(3.0), "sorpresa")
        e.cifra(.65, 1.7, "{}", "DE LA CONCACAF", "verde", [(.65, 0), (1.5, 13)], y=1110)
        e.cifra(1.75, 2.5, "+1", "CONFEDERACIONES 1999", "blanco", y=1110)
        e.cifra(2.58, 3.5, "+1", "LIGA DE NACIONES 2025", "rojo", y=1110)
        e.cifra(3.62, 4.38, "+3", "COPAS MÁS", "amarillo", y=1110)
        e.cifra(4.45, 9, "18", "TODOS SUS TÍTULOS", "verde", y=1110)
        e.fx("golpe", t0=4.47, dur=.3)
        e.planos([ppm(0, e.sb, -.3), pila(.6, e.sb, -1.2), ppm(1.7, e.sb, .3), picado(2.5, e.sb, -1), contra(3.5, e.sb, 1), dos(4.3, e, 11.4)], latigos=[0], temblores=[(.65, 14, .03), (4.47, 8, .05)])
        return e

    def s_messi(sc, dur):
        """Argentina .47 · 4 .89 · París 1,55 · 3 1,91 · Miami 2,53 · 4 2,79 · 11 3,31 · al agua 3,87. Su torre no llega y se hunde."""
        c = [(0, 0), (.45, 0), (1.05, 4), (1.5, 4), (2.05, 7), (2.45, 7), (2.95, 11)]
        al = c + [(3.5, 11), (3.93, HUNDE)]
        e = montar(sc, "messi", dur, c, [(0, 18)], al)
        a = e.a
        a.expresion(1, "grito")
        bote(a, .4, 2.6)
        a.expresion(fr(2.9), "feliz")
        a.expresion(fr(3.45), "sorpresa")
        brazos_arriba(a, fr(3.55), 1.0)
        e.b.expresion(1, "picaro")
        jarras(e.b, 1)
        e.b.expresion(fr(3.4), "grito")
        e.cifra(.5, 1.45, "+{}", "CON ARGENTINA", "celeste", [(.5, 0), (1.0, 4)], y=1110)
        e.cifra(1.52, 2.4, "+{}", "CON EL PARÍS", "blanco", [(1.52, 0), (2.0, 3)], y=1110)
        e.cifra(2.48, 3.2, "+{}", "INTER MIAMI", "blanco", [(2.48, 0), (2.9, 4)], y=1110)
        e.cifra(3.28, 3.84, "11", "NO LE LLEGA", "rojo", y=1110)
        e.cifra(3.87, 9, "¡AL AGUA!", "", "rojo", y=1180)
        e.planos([pp(0, e.sa, .3), pila(.45, e.sa), medio(1.15, e.sa, .9), contra(1.75, e.sa, -1), pila(2.45, e.sa, -1.2), dos(3.1, e, 12), flota(3.87, lambda t: Vector((XA, 0, -.65)))],
                 latigos=[0], temblores=[(.5, 8, .03), (1.55, 8, .03), (2.5, 8, .03), (3.95, 8, .06)])
        return e

    def s_raro(sc, dur):
        """raro .85 · falta el Barça 1,31-1,63 · 10 Ligas 2,19 · 7 Copas 2,85 · 4 Champions 3,81 · 21 4,71."""
        c = [(0, 0), (2.1, 0), (2.7, 10), (2.85, 10), (3.4, 17), (3.75, 17), (4.3, 21)]
        al = [(0, HUNDE), (1.85, HUNDE), (2.1, 0), (2.7, 10), (2.85, 10), (3.4, 17), (3.75, 17), (4.3, 21)]
        e = montar(sc, "raro", dur, c, [(0, 18)], al, None, TBAR, "MESSI, SOLO CON EL BARÇA")
        a = e.a
        a.expresion(1, "triste")
        a.expresion(fr(.8), "picaro")
        jarras(a, 1)
        a.expresion(fr(1.9), "grito")
        bote(a, 2.2, dur + .2)
        e.b.expresion(1, "feliz")
        jarras(e.b, 1)
        e.b.expresion(fr(2.9), "sorpresa")
        e.b.cabeza(fr(3.6), .5, 0)
        manos_cabeza(e.b, fr(4.0))
        e.cifra(1.3, 2.1, "¡FALTA EL BARÇA!", "", "amarillo", y=1130)
        e.cifra(2.17, 2.8, "10", "LIGAS", "rojo", y=1110)
        e.cifra(2.85, 3.72, "+7", "COPAS DEL REY", "celeste", y=1110)
        e.cifra(3.78, 4.62, "+4", "CHAMPIONS", "amarillo", y=1110)
        e.cifra(4.68, 9, "21", "¡LE GANA!", "amarillo", y=1110)
        e.fx("golpe", t0=4.7, dur=.3)
        fa = lambda t: Vector((XA, 0, -.65))
        e.planos([dict(t=0, sigue=fa, de=((.3, 4.6, 1.95), (.12, 3.5, 1.8)), mira=((0, 0, 1.5), (0, 0, 1.55)), lente=38), flota(1.28, fa, -.5),
                  pila(2.1, e.sa), picado(2.8, e.sa, 1), ppm(3.35, e.sb, -.3), contra(3.78, e.sa, -1), dos(4.5, e, 9.2)],
                 latigos=[1.28], temblores=[(2.15, 14, .04), (3.8, 8, .04), (4.7, 8, .05)])
        return e

    def s_solo(sc, dur):
        """un solo club .37 · ya le gana .73 · un país 1,53."""
        e = montar(sc, "solo", dur, [(0, 21)], [(0, 18)], None, None, TBAR, "MESSI, SOLO CON EL BARÇA")
        e.a.expresion(1, "grito")
        bote(e.a, 0, dur + .2, .2)
        e.b.expresion(1, "sorpresa")
        e.b.cabeza(1, .5, .2)
        manos_cabeza(e.b, fr(.8))
        e.b.expresion(fr(1.5), "triste")
        e.cifra(.3, 1.2, "1 CLUB", "", "amarillo", y=1130)
        e.cifra(1.25, 9, "1 PAÍS", "", "verde", y=1130)
        e.planos([pp(0, e.sa, .3), medio(.65, e.sa, -.9), ppm(1.2, e.sb, -.3)], latigos=[1.2], temblores=[(0, 7, .04)])
        return e

    def s_cierre(sc, dur):
        """14 más .55 · México 18 1,29 · Messi 2,27 · 46 2,43. México se hunde."""
        c = [(0, 21), (.35, 21), (1.1, 35), (1.9, 35), (2.45, 46)]
        e = montar(sc, "cierre", dur, c, [(0, 18)], None, [(0, 18), (2.6, 18), (3.15, HUNDE)], TTOT)
        e.a.expresion(1, "grito")
        bote(e.a, 0, 1.2)
        e.a.expresion(fr(1.3), "picaro")
        bote(e.a, 2.4, dur + .2, .2)
        e.a.expresion(fr(2.3), "grito")
        e.b.expresion(1, "sorpresa")
        e.b.cabeza(1, .5, .4)
        brazos_arriba(e.b, fr(2.6), .9)
        e.b.expresion(fr(3.5), "triste")
        confeti_desde((XA, .6, e.sa(5).z), 2.7, 4.3, 170, fr(2.45), fr(dur) + 20, 21)
        e.cifra(.5, 1.2, "+14", "TAMBIÉN CON EL BARÇA", "blanco", y=1110)
        e.cifra(1.27, 2.15, "18", "MÉXICO", "verde", y=1110)
        e.cifra(2.4, 9, "46", "MESSI, ÉL SOLO", "amarillo", y=1110)
        e.fx("golpe", t0=2.43, dur=.35)
        e.planos([pila(0, e.sa), contra(.6, e.sa, -1), ppm(1.22, e.sb, -.3), pila(1.9, e.sa, -1.2), pp(2.38, e.sa, .3), flota(3.12, lambda t: Vector((XB, 0, -.65)), -.3), general(3.7, e.sg, 7.6, -.3)],
                 latigos=[1.22], temblores=[(.1, 20, .03), (2.43, 9, .06), (3.1, 8, .05)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
