"""273 «Messi y Cristiano juntos o todo México»: desierto de saguaros al atardecer; cada uno sube sobre una torre de balones.
Guion: guiones/273_dos_contra_mexico.yaml. Motor: duelo.py.
Cristiano 992 (450 con el Madrid) + Messi 937 (672 con el Barça) = 1.929. México 1.844 en 1.040 partidos desde 1923 (eloratings.net)."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

MOR, VER = (110, 50, 190), (0, 120, 70)
XD, XM = 1.62, -1.62                          # +x sale a la izquierda en cámara
H, Z0 = 0.0062, 0.1                           # metros por gol
RB = .2                                       # radio de los balones de la torre
CAPA = .345

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes, pelota
    from .famosos import CR7, MESSI
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .video_iberia import fiesta
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza
    from .video_up199 import bote, contra, general, medio, picado, pila, pp

    def mexicano(n="mex"):
        """Jugador de verde con sombrero de charro y bigote."""
        p = Personaje(n, kit=(0, 120, 70), num="10", pelo="corto", pelo_col=(26, 18, 14), piel=(206, 150, 108), ojos=(50, 32, 20),
                      pantalon=(250, 250, 250), medias=(200, 30, 46), ribete=(250, 250, 250)).build()
        bpy.context.view_layer.update()
        inv = p.neck.matrix_world.inverted()
        r, z = HEAD_R, HEAD_C.z + HEAD_R * .62
        pa, or_ = mat("sombrero", srgb(232, 184, 96), .8), mat("sombrero_o", srgb(200, 30, 60), .6)
        ne = mat("bigote_m", srgb(26, 18, 14), .6)
        a = _torno(n + "_ala", [(0, 0), (r * 1.0, 0), (r * 1.75, .03), (r * 2.05, .13), (r * 2.05, .16), (r * 1.72, .065), (r * .95, .04), (0, .04)], pa, 40, (HEAD_C.x, HEAD_C.y, z))
        b = _torno(n + "_cop", [(r * .98, .02), (r * .9, .2), (r * .55, .46), (r * .3, .52), (0, .53)], pa, 32, (HEAD_C.x, HEAD_C.y, z))
        c = _torno(n + "_cin", [(r * 1.0, .03), (r * 1.0, .1), (r * .95, .1), (r * .95, .03)], or_, 32, (HEAD_C.x, HEAD_C.y, z))
        d = _torno(n + "_rib", [(r * 2.03, .12), (r * 2.08, .145), (r * 2.03, .17)], or_, 40, (HEAD_C.x, HEAD_C.y, z))
        big = [esfera(f"{n}_bg{s}", (HEAD_C.x + s * .075, HEAD_C.y + r * .97, HEAD_C.z - r * .3), (.085, .03, .032), ne) for s in (-1, 1)]
        for s, o in zip((-1, 1), big):
            o.rotation_euler = (0, s * .35, 0)
        for o in (a, b, c, d, *big):
            o.parent = p.neck
            o.matrix_parent_inverse = inv
        return p

    def saguaro(n, x, y, h, rng, m, m2):
        r = h * .085
        _torno(n, [(r * .9, 0), (r, h * .3), (r, h * .85), (r * .7, h * .96), (0, h)], m, 14, (x, y, 0))
        for s in rng.sample((-1, 1), rng.choice((1, 2, 2))):
            z, q = h * rng.uniform(.35, .5), h * rng.uniform(.18, .26)
            _cilindro(f"{n}b{s}", (x, y, z), (x + s * q, y, z + .05 * h), r * .6, m)
            esfera(f"{n}c{s}", (x + s * q, y, z + .05 * h), (r * .62,) * 3, m, seg=12)
            _cilindro(f"{n}d{s}", (x + s * q, y, z + .05 * h), (x + s * q, y, z + h * .33), r * .6, m)
            esfera(f"{n}e{s}", (x + s * q, y, z + h * .33), (r * .6, r * .6, r * .8), m, seg=12)
        esfera(n + "f", (x, y, h * 1.0), (r * .5, r * .5, r * .35), m2, seg=10)

    def mundo(dur):
        degradado([(0.0, (210, 110, 70)), (0.5, (255, 214, 130)), (0.55, (255, 160, 90)), (0.66, (240, 96, 120)), (0.82, (130, 70, 170)), (1.0, (56, 44, 130))], 1.0)
        _caja("suelo", (0, -40, -.1), (400, 260, .2), mat("arena_d", srgb(232, 158, 92), .95))
        rng = random.Random(12)
        ve, fl = mat("saguaro", srgb(54, 142, 84), .7), mat("flor", srgb(255, 80, 150), .6)
        for i in range(26):
            s = 1 if i % 2 else -1
            y = -6 - i * 1.5
            saguaro(f"sg{i}", s * rng.uniform(4.2, 7 + i * .9), y, rng.uniform(3, 6.4), rng, ve, fl)
        ag = mat("agave", srgb(70, 170, 160), .6)                 # hileras de agaves
        ho = _torno("hoja", [(0, 0), (.07, .12), (.06, .5), (0, .95)], ag, 6, (0, 0, -60))
        for i in range(34):
            x, y = (1 if i % 2 else -1) * (3.4 + (i // 2 % 4) * 1.5), 1.2 - (i // 8) * 2.2
            for k in range(9):
                o = copia(ho, f"ag{i}{k}", (x, y, 0), (1, .5, rng.uniform(.8, 1.1)))
                o.rotation_euler = (rng.uniform(.45, .95), 0, k * 2 * math.pi / 9)
        ro, ro2 = mat("mesa_r", srgb(206, 92, 62), .95), mat("mesa_r2", srgb(232, 130, 82), .95)
        for i, (x, y, r, h) in enumerate(((-26, -70, 11, 15), (22, -84, 14, 21), (-4, -120, 17, 17), (54, -96, 12, 25), (-60, -104, 16, 24))):
            for k in range(4):                                     # estratos
                _torno(f"me{i}{k}", [(0, 0), (r * (1.25 - .1 * k), 0), (r * (1.17 - .1 * k), h / 4), (0, h / 4)], ro if k % 2 else ro2, 11, (x, y, h * k / 4))
        esfera("sol", (-16, -150, 20), (13, 1, 13), mat("sol_d", srgb(255, 240, 170), .5, emit=3))
        nubes(20, ((-50, 50), (-90, -45), (12, 42)), 4, (255, 206, 190), (1.6, 3.4))
        # zopilotes planeando en círculo
        ne = mat("zopi", srgb(50, 34, 54), .8)
        for i in range(5):
            pv = _vacio(f"zv{i}", (rng.uniform(-6, 6), -20, 6 + i * 3.2))
            for s in (-1, 1):
                esfera(f"za{i}{s}", (4 + s * .5, 0, .12), (.6, .2, .05), ne, pv, 10).rotation_euler = (0, -s * .25, 0)
            esfera(f"zc{i}", (4, 0, 0), (.15, .38, .13), ne, pv, 10)
            for f in (1, 260):
                key(pv, f, rotation_euler=(0, 0, i * 1.4 + f * .012))

    def torre(n, x, r, col, claves, dur):
        """Torre de balones con aros dorados; sube con el contador. Devuelve (plataforma, pos(t))."""
        oro = mat("oro_t", srgb(255, 190, 50), .22, coat=.7)
        z = lambda t: Z0 + valor(claves, t) * H
        fin = z(99)
        nc = int((fin - Z0) / CAPA) + 1
        por = int(2 * math.pi * (r - RB) / (2 * RB))
        for c in range(nc):
            zc = Z0 + RB * .8 + c * CAPA
            if zc + RB * .9 > fin:
                break
            g = _vacio(f"{n}_c{c}", (x, 0, zc))
            g.rotation_euler = (0, 0, (c % 2) * math.pi / por)
            for i in range(por):
                a = 2 * math.pi * i / por
                b = pelota(f"{n}_b{c}_{i}", RB)
                b.location = ((r - RB) * math.cos(a), (r - RB) * math.sin(a), 0)
                b.rotation_euler = (i * 1.3 + c, c * .7, i * .9)
                b.parent = g
            if c % 7 == 6:
                _torno(f"{n}_a{c}", [(r, -.05), (r + .05, -.05), (r + .05, .05), (r, .05), (r, -.05)], oro, 40, (0, 0, CAPA / 2), g)
            if z(0) < zc + RB * .9:                                # aparece al pasar el nivel por ella
                f = 1
                while z((f - 1) / FPS) < zc + RB * .9:
                    f += 1
                key(g, f - 1, scale=(.001,) * 3)
                key(g, f, scale=(1,) * 3)
        _torno(f"{n}_nuc", [(0, 0), (r - RB * 1.5, 0), (r - RB * 1.5, 1), (0, 1)], mat("nucleo", srgb(90, 60, 70), .9), 24, (x, 0, 0)).name = f"{n}_nucleo"
        nu = bpy.data.objects[f"{n}_nucleo"]
        ca = _vacio(f"{n}_carro", (x, 0, z(0)))
        ca["fisica"] = True
        _torno(f"{n}_pl", [(0, 0), (r + .1, 0), (r + .16, .06), (r + .16, .16), (r + .1, .2), (0, .2)], mat("tabla", srgb(196, 120, 66), .7), 44, parent=ca)
        _torno(f"{n}_pa", [(r - .1, .2), (r - .1, .216), (r + .06, .216), (r + .06, .2)], mat("ar" + n, srgb(*col), .4, coat=.5), 44, parent=ca)
        for f in range(1, fr(dur) + 8):
            t = (f - 1) / FPS
            key(ca, f, location=(x, 0, z(t)))
            key(nu, f, scale=(1, 1, max(.05, z(t))))
        return ca, lambda t: Vector((x, 0, z(t) + .2))

    def montar(sc, nombre, dur, ca, cb, marcador=True):
        e = Escena(sc, nombre, dur, MOR, VER, "MESSI + CRISTIANO", "MÉXICO")
        mundo(dur)
        e.cd, e.sd = torre("d", XD, 1.3, (160, 90, 240), ca, dur)
        e.cm, e.sm = torre("m", XM, 1.1, (0, 150, 84), cb, dur)
        e.a, e.b, e.m = _alto(CR7("cr7"), 1.8), _alto(MESSI("messi"), 1.7), _alto(mexicano(), 1.72)
        for i, (p, c, l) in enumerate(((e.a, e.cd, (.66, 0, .2)), (e.b, e.cd, (-.66, .05, .2)), (e.m, e.cm, (0, 0, .2)))):
            p.root.parent = c
            p.root["fisica"] = True
            p.place(l, math.pi, 1)
            p.reposo(1)
            p.base = l
            vida(p, dur, 11 * i + 3)
        e.sg = lambda t: Vector((0, 0, max(e.sd(t).z, e.sm(t).z)))
        e.sl = lambda t: Vector((0, 0, min(e.sd(t).z, e.sm(t).z)))
        if marcador:
            e.marcador(ca, cb)
        return e

    def caen(c, t0, t1, n, sem, r):
        """Balones que entran por los lados, justo bajo la plataforma y sin pasar por delante de nadie."""
        rng = random.Random(sem)
        for i in range(n):
            t, s = t0 + (t1 - t0) * i / max(1, n - 1), 1 if i % 2 else -1
            b = pelota(f"caen{sem}_{i}", RB * .9)
            b.parent = c
            d = Vector((s * (r - .15), rng.uniform(-.1, .5), -.35))
            a = d + Vector((s * rng.uniform(1.6, 2.6), rng.uniform(.4, 1.6), rng.uniform(-1.3, -.3)))
            key(b, fr(t) - 1, scale=(.001,) * 3, location=a)
            key(b, fr(t), scale=(RB * .9,) * 3)
            for k in range(0, 11, 2):
                u = k / 10
                key(b, fr(t) + k, location=a.lerp(d, u) + Vector((0, 0, 2.4 * u * (1 - u))), rotation_euler=(u * 9 + i, u * 5, 0))
            key(b, fr(t) + 11, scale=(.001,) * 3)

    def ppm(t, s, lado=-.3):
        """Primer plano de México, con sitio para el sombrero."""
        return dict(t=t, sigue=s, de=((lado, 4.7, 1.85), (lado * .5, 4.3, 1.85)), mira=((0, 0, 1.62), (0, 0, 1.64)), lente=38)

    def dos(t, e, d):
        """Las dos plataformas a la vez, cada una a su altura."""
        return dict(t=t, sigue=lambda q: (e.sg(q) + e.sl(q)) / 2, de=((.6, d, 1.9), (-.4, d - .7, 1.7)), mira=((0, 0, .9), (0, 0, .9)), lente=29)

    def s_gancho(sc, dur):
        """Messi 1,01 · Cristiano 1,41 · juntos 1,77 · México 2,43 · historia 3,35."""
        ca, cb = [(0, 260), (dur + .5, 560)], [(0, 230), (dur + .5, 560)]
        e = montar(sc, "gancho", dur, ca, cb, False)
        caen(e.cd, .05, dur, 22, 1, 1.3)
        caen(e.cm, .05, dur, 22, 2, 1.1)
        e.a.expresion(1, "grito")
        e.b.expresion(1, "feliz")
        e.m.expresion(1, "grito")
        bote(e.a, 0, .9)
        bote(e.m, 0, 1.2)
        jarras(e.b, 1)
        e.b.expresion(fr(1.0), "picaro")
        jarras(e.a, fr(1.3))
        e.a.expresion(fr(1.3), "picaro")
        bote(e.m, 2.4, dur + .2)
        e.titulo("¿QUIÉN TIENE", "MÁS GOLES?")
        e.chapa(1.0, 1.75, "MESSI", e.b.root, 2.3, (160, 30, 70))
        e.chapa(1.38, 1.75, "CRISTIANO", e.a.root, 2.55, (200, 30, 44))
        e.cifra(1.76, 2.4, "JUNTOS", "", "amarillo", y=1130)
        e.chapa(2.43, 9, "TODO MÉXICO", e.cm, 2.95, VER)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, e.sg, 8.8), pp(.97, e.sd, .3, -.3), medio(1.72, e.sd, .9), contra(2.38, e.sm, -.9), ppm(3.1, e.sm, -.3)],
                 latigos=[.97, 2.38], temblores=[(0, 8, .05)])
        return e

    def s_cris(sc, dur):
        """450 .65 · Madrid 2,07 · México tardó 2,57 · 53 años 3,17."""
        c = [(0, 0), (.3, 0), (1.9, 450)]
        e = montar(sc, "cris", dur, c, [(0, 0)])
        caen(e.cd, .2, 1.75, 26, 3, 1.3)
        e.a.expresion(1, "grito")
        bote(e.a, .2, 1.9)
        e.a.expresion(fr(2.0), "picaro")
        jarras(e.a, fr(2.1))
        e.b.expresion(1, "feliz")
        jarras(e.b, 1)
        e.m.expresion(1, "neutral")
        e.m.expresion(fr(2.5), "sorpresa")
        e.m.cabeza(fr(2.4), .4, .5)
        manos_cabeza(e.m, fr(3.0))
        e.m.expresion(fr(3.5), "triste")
        e.chapa(.05, .62, "CRISTIANO", e.a.root, 2.45, (200, 30, 44))
        e.cifra(.65, 2.4, "{}", "SOLO CON EL MADRID", "blanco", [(.65, 0), (1.9, 450)], y=1110)
        e.cifra(3.15, 9, "53 AÑOS", "TARDÓ MÉXICO EN METERLOS", "verde", y=1110)
        e.planos([pp(0, e.sd, .3, .6), pila(.62, e.sd), picado(1.3, e.sd), pp(1.95, e.sd, .3, .6), medio(2.5, e.sm, -.9), ppm(3.12, e.sm, -.3), dos(3.95, e, 9.4)],
                 latigos=[0, 2.5], temblores=[(.65, 8, .04), (1.9, 7, .04)])
        return e

    def s_messi(sc, dur):
        """672 .65 · Barça 1,93 · 1.122 2,73."""
        c = [(0, 450), (.3, 450), (1.9, 1122)]
        e = montar(sc, "messi", dur, c, [(0, 0)])
        caen(e.cd, .2, 1.75, 30, 4, 1.3)
        e.b.expresion(1, "grito")
        bote(e.b, .2, 1.9)
        e.b.expresion(fr(2.0), "picaro")
        jarras(e.b, fr(2.05))
        e.a.expresion(1, "picaro")
        jarras(e.a, 1)
        e.a.expresion(fr(2.6), "grito")
        bote(e.a, 2.6, dur + .2)
        e.m.expresion(1, "sorpresa")
        e.chapa(.05, .62, "MESSI", e.b.root, 2.35, (160, 30, 70))
        e.cifra(.65, 2.6, "+{}", "CON EL BARÇA", "blanco", [(.65, 0), (1.9, 672)], y=1110)
        e.cifra(2.72, 9, "1.122", "LOS DOS JUNTOS", "amarillo", y=1110)
        e.fx("golpe", t0=2.73, dur=.3)
        e.planos([pp(0, e.sd, -.3, -.6), contra(.62, e.sd, -1), pila(1.25, e.sd, -1.2), pp(1.95, e.sd, -.3, -.6), medio(2.65, e.sd, .8), dos(3.35, e, 11.6)],
                 latigos=[0], temblores=[(.65, 8, .04), (2.73, 8, .05)])
        return e

    def s_mexico(sc, dur):
        """Mundiales .91 · eliminatorias 1,41 · Copas Oro 2,15 · amistosos 2,71 · 1.844 3,37."""
        c = [(0, 0), (.85, 0), (1.3, 72), (1.4, 72), (2.1, 520), (2.15, 520), (2.65, 800), (2.7, 800), (3.5, 1844)]
        e = montar(sc, "mexico", dur, [(0, 1122)], c)
        caen(e.cm, .8, 3.3, 44, 5, 1.1)
        e.m.expresion(1, "picaro")
        jarras(e.m, 1)
        e.m.expresion(fr(.85), "grito")
        bote(e.m, .9, 3.1)
        brazos_arriba(e.m, fr(3.3), 1.2)
        for p in (e.a, e.b):
            p.expresion(1, "picaro")
            p.expresion(fr(2.9), "sorpresa")
        manos_cabeza(e.a, fr(3.4))
        for q, (t, tx) in enumerate(((.9, "MUNDIALES"), (1.4, "ELIMINATORIAS"), (2.13, "COPAS ORO"), (2.7, "AMISTOSOS"))):
            e.cifra(t, (1.36, 2.08, 2.66, 3.3)[q], "+" + tx, "", "blanco", y=1130)
        e.cifra(3.37, 9, "1.844", "¡VA GANANDO!", "verde", y=1110)
        e.fx("golpe", t0=3.37, dur=.35)
        e.planos([ppm(0, e.sm, -.3), pila(.85, e.sm, -1.2), picado(1.38, e.sm, -1), contra(2.1, e.sm, 1), pila(2.68, e.sm, 1.2), ppm(3.3, e.sm, -.3), dos(3.95, e, 10.2)],
                 latigos=[0, 1.38], temblores=[(.95, 8, .04), (3.37, 9, .06)])
        return e

    def s_raro(sc, dur):
        """raro .61 · México necesitó 1,07 · cien años 2,17 · 1.040 partidos 2,99."""
        e = montar(sc, "raro", dur, [(0, 1122)], [(0, 1844)])
        e.m.expresion(1, "picaro")
        jarras(e.m, 1)
        e.m.expresion(fr(1.1), "sorpresa")
        e.m.cabeza(fr(1.1), 0, 0)
        manos_cabeza(e.m, fr(2.2))
        e.m.expresion(fr(3.0), "triste")
        for p in (e.a, e.b):
            p.expresion(1, "sorpresa")
            p.expresion(fr(1.0), "picaro")
            jarras(p, fr(1.0))
        # reloj que gira detrás de él: los años pasan volando
        re = _vacio("reloj", (XM, -1.5, e.sm(0).z + 1.75))
        re["fisica"] = True
        bl, ne, oro = mat("esfera_r", srgb(255, 250, 236), .4, emit=.3), mat("aguja", srgb(40, 30, 60), .4), mat("oro_t", srgb(255, 190, 50), .22, coat=.7)
        for nom, pf, m in (("cara", [(0, 0), (1.5, 0), (1.5, .06), (0, .06)], bl), ("aro", [(1.5, -.05), (1.68, -.05), (1.68, .12), (1.5, .12)], oro)):
            _torno("re_" + nom, pf, m, 48, parent=re).rotation_euler = (-math.pi / 2, 0, 0)
        for k in range(12):
            a = k * math.pi / 6
            _caja(f"re_m{k}", (1.3 * math.sin(a), .09, 1.3 * math.cos(a)), (.08, .04, .2), ne, re).rotation_euler = (0, a, 0)
        for nom, l, w, v in (("h", .8, .1, 2.0), ("m", 1.15, .06, 24)):
            g = _vacio("re_g" + nom, (0, .12, 0))
            g.parent = re
            _caja("re_a" + nom, (0, 0, l / 2), (w, .04, l), ne, g)
            for f in (1, fr(dur) + 6):
                key(g, f, rotation_euler=(0, -v * f / fr(dur), 0))
        e.cifra(2.15, 2.95, "+100", "AÑOS", "blanco", y=1110)
        e.cifra(2.98, 9, "1.040", "PARTIDOS", "blanco", y=1110)
        cara = dict(t=0, sigue=e.sm, de=((-.3, 5.0, 1.85), (-.12, 4.1, 1.8)), mira=((0, 0, 1.62), (0, 0, 1.66)), lente=38)
        e.planos([cara, pp(1.05, e.sd, .3, 0), medio(1.85, e.sm, -.9), picado(2.9, e.sm, 1), ppm(3.5, e.sm, .3)], latigos=[1.05], temblores=[(2.17, 8, .04), (2.99, 8, .04)])
        return e

    def s_resto(sc, dur):
        """Cristiano sube 1,25 · 992 1,85 · Messi 3,09 · 937 3,43."""
        c = [(0, 1122), (1.2, 1122), (2.4, 1664), (3.05, 1664), (3.95, 1900)]      # el último tramo, al compás del cierre
        e = montar(sc, "resto", dur, c, [(0, 1844)])
        caen(e.cd, 1.05, 2.3, 24, 6, 1.3)
        caen(e.cd, 2.9, 3.85, 16, 7, 1.3)
        e.a.expresion(1, "picaro")
        e.b.expresion(1, "picaro")
        jarras(e.a, 1)
        jarras(e.b, 1)
        e.a.expresion(fr(1.2), "grito")
        bote(e.a, 1.2, 2.7)
        e.b.expresion(fr(3.0), "grito")
        bote(e.b, 3.05, dur + .2)
        e.m.expresion(1, "feliz")
        e.m.expresion(fr(2.4), "sorpresa")
        e.cifra(1.8, 2.95, "{}", "GOLES DE CRISTIANO", "rojo", [(1.8, 450), (2.4, 992)], y=1110)
        e.cifra(3.4, 9, "{}", "GOLES DE MESSI", "celeste", [(3.4, 672), (3.95, 937)], y=1110)
        e.planos([medio(0, e.sd, .9), ppm(.65, e.sm, -.3), pila(1.2, e.sd), pp(1.82, e.sd, .3, .6), dos(2.45, e, 9.0), pp(3.05, e.sd, -.3, -.6), contra(3.75, e.sd, -1)],
                 latigos=[1.2, 3.05], temblores=[(1.3, 20, .02), (3.1, 20, .02)])
        return e

    def s_cierre(sc, dur):
        """Total .15 · 1.929 .93 · dos hombres 2,27 · más goles 2,95 · país 3,59."""
        c = [(0, 1900), (.2, 1900), (1.0, 1929)]
        e = montar(sc, "cierre", dur, c, [(0, 1844)])
        caen(e.cd, .0, .7, 10, 8, 1.3)
        for p in (e.a, e.b):
            p.expresion(1, "sorpresa")
            p.expresion(fr(.9), "grito")
        bote(e.a, .9, dur + .2, .18)
        bote(e.b, 1.0, dur + .2, .22)
        e.m.expresion(1, "sorpresa")
        e.m.cabeza(1, .5, 0)
        e.m.expresion(fr(1.4), "triste")
        manos_cabeza(e.m, fr(.9))
        confeti_desde((XD, .6, e.sd(5).z), 2.85, 4.5, 170, fr(.95), fr(dur) + 20, 21)
        e.cifra(.9, 2.2, "1.929", "¡GANAN ELLOS!", "amarillo", y=1110)
        e.cifra(2.27, 9, "+85", "GOLES MÁS QUE UN PAÍS", "amarillo", y=1110)
        e.fx("golpe", t0=.93, dur=.35)
        e.planos([pila(0, e.sd), medio(.85, e.sd, .9), ppm(1.55, e.sm, -.3), pp(2.22, e.sd, .3, .6), pp(2.75, e.sd, -.3, -.6), general(3.35, e.sg, 9.4)],
                 latigos=[2.22], temblores=[(.93, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
