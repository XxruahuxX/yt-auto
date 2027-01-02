"""277 «¿Quién ha ido a más Mundiales?»: un cenote con cascadas; cada uno sobre una columna de piedra, y el que se queda en
cinco se hunde con flotador. Guion: guiones/277_mas_mundiales.yaml. Motor: duelo.py.
Seis: Messi, Cristiano y Ochoa (2006-2026; Ochoa jugó en 2014, 2018, 2022 y 2026). Cinco: Matthäus, Buffon, Modrić, Carbajal, Márquez, Guardado."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

CEL, ROJ, VER = (40, 130, 215), (214, 26, 48), (0, 130, 76)
XS = (2.05, 0.0, -2.05)                       # de izquierda a derecha en cámara
ALTO, FLOTA = 1.15, -.66                      # pies sobre el agua: de pie en su columna y flotando

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes
    from .famosos import CR7, MESSI, MODRIC, manga_larga
    from .personaje import Personaje
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza
    from .video_up199 import _mar
    from .video_up206 import ochoa
    from .video_up273 import mexicano
    from .video_up274 import flotador, salpicon_agua

    def _f(n, **k):
        return Personaje(n, **k).build()

    def matthaus():
        return _f("matt", kit=(248, 248, 250), num="10", pelo="rizos", pelo_col=(112, 74, 42), piel=(240, 196, 164), ojos=(80, 110, 130),
                  pantalon=(22, 22, 26), medias=(248, 248, 250), ribete=(22, 22, 26))

    def buffon():
        p = _f("buffon", kit=(250, 190, 20), num="1", pelo="pinchos", pelo_col=(58, 38, 24), piel=(232, 184, 148), ojos=(70, 90, 60),
               pantalon=(30, 30, 36), medias=(250, 190, 20), ribete=(30, 30, 36), guantes=True)
        manga_larga(p)
        return p

    def carbajal():
        p = _f("carba", kit=(70, 90, 130), num="1", pelo="raya", pelo_col=(22, 18, 18), piel=(222, 172, 132), ojos=(54, 36, 24),
               pantalon=(28, 30, 40), medias=(70, 90, 130), ribete=(240, 240, 244), guantes=True)
        manga_larga(p)
        return p

    def marquez():
        return _f("rafa", kit=(0, 120, 70), num="4", pelo="raya", pelo_col=(44, 28, 20), piel=(222, 172, 134), ojos=(60, 76, 50),
                  pantalon=(250, 250, 250), medias=(200, 30, 46), ribete=(250, 250, 250))

    def guardado():
        return _f("guard", kit=(0, 120, 70), num="18", pelo="pinchos", pelo_col=(34, 22, 16), piel=(230, 180, 140), ojos=(60, 40, 26),
                  pantalon=(250, 250, 250), medias=(200, 30, 46), ribete=(250, 250, 250))

    def mundo(dur):
        degradado([(0.0, (250, 226, 190)), (0.5, (236, 240, 216)), (0.58, (150, 225, 235)), (0.72, (70, 170, 230)), (1.0, (30, 100, 210))], 1.3)
        a = _mar()
        a.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(20, 190, 190), 1)
        _caja("agua", (0, -4, -.2), (60, 60, .2), a)
        rng = random.Random(15)
        ro = [mat(f"caliza{i}", srgb(*c), .95) for i, c in enumerate(((226, 196, 150), (206, 168, 124), (186, 150, 118), (236, 210, 170)))]
        ve = [mat(f"selva{i}", srgb(*c), .85) for i, c in enumerate(((40, 150, 70), (70, 180, 70), (24, 120, 74), (110, 200, 80)))]
        bol = [esfera(f"bv{i}", (0, 0, -60), (1, 1, 1), m, seg=12) for i, m in enumerate(ve)]
        # paredes del cenote: pilares de caliza irregulares en herradura, con selva arriba
        for fila, (r0, h0, n) in enumerate(((11.5, 3.4, 30), (13.2, 6.6, 32), (15.2, 10.0, 34))):
            for i in range(n):
                an = math.pi * (1.0 + (i + .5 * (fila % 2)) / (n - 1)) if n > 1 else 0
                an = math.pi * .93 + (math.pi * 1.14) * i / (n - 1)
                r, h = r0 + rng.uniform(-.5, .5), h0 + rng.uniform(-.8, .9)
                x, y, w = r * math.cos(an), r * math.sin(an), rng.uniform(.95, 1.35)
                _torno(f"pa{fila}{i}", [(w * 1.1, -1), (w * 1.12, h * .25), (w * .95, h * .5), (w * 1.06, h * .8), (w * .8, h), (0, h + .1)], ro[rng.randrange(4)], 9, (x, y, 0)).rotation_euler = (0, 0, rng.uniform(0, 3))
                if rng.random() < (.55, .6, 1)[fila]:
                    for k in range((1, 2, 3)[fila]):
                        s = rng.uniform(.6, 1.1) * (1 + .25 * fila)
                        copia(rng.choice(bol), f"se{fila}{i}{k}", (x + rng.uniform(-.8, .8), y + rng.uniform(-.5, .8), h + s * .35), (s, s, s * .75))
                if fila and rng.random() < .6:                      # lianas
                    L = rng.uniform(1.5, h * .6)
                    lx, ly = x - 1.1 * math.cos(an), y - 1.1 * math.sin(an)
                    _cilindro(f"li{fila}{i}", (lx, ly, h), (lx + rng.uniform(-.2, .2), ly, h - L), .05, ve[2], None, 6)
                    for k in range(4):
                        copia(bol[k % 4], f"lh{fila}{i}{k}", (lx, ly, h - L * (k + .6) / 4), (.17, .17, .24))
        # cascadas con hilos que bajan
        ag, es = mat("cascada", srgb(200, 244, 250), .2, emit=.35), mat("espuma", srgb(245, 253, 255), .7)
        for j, (x, y, z, w) in enumerate(((-6.2, -9.6, 7.0, 1.5), (5.9, -9.8, 9.4, 1.9), (.6, -12.2, 10.6, 1.3))):
            _caja(f"ca{j}", (x, y, z / 2 - .2), (w, .25, z + .4), ag, bisel=.1)
            g = [_vacio(f"cg{j}{q}", (x, y + .17, 0)) for q in range(3)]
            for k in range(42):
                L = rng.uniform(.5, 1.3)
                _caja(f"ch{j}{k}", (rng.uniform(-w * .48, w * .48), rng.uniform(-.02, .08), rng.uniform(0, z + 1.6)), (rng.uniform(.04, .1), .05, L), es, g[k % 3])
            for q, e in enumerate(g):
                for f in range(1, fr(dur) + 4):
                    key(e, f, location=(x, y + .17, -((f * .16 + q * .55) % 1.6)))
            for k in range(12):
                s = rng.uniform(.25, .5)
                o = esfera(f"ce{j}{k}", (x + rng.uniform(-w * .7, w * .7), y + rng.uniform(.1, .9), 0), (s, s, s * .6), es, seg=10)
                for f in range(1, fr(dur) + 8, 7):
                    q = 1 + .3 * math.sin(f * .35 + k)
                    key(o, f, scale=(s * q, s * q, s * .6 * q))
        # rayos de sol
        ha = mat("rayo", srgb(255, 250, 210), .5, emit=1.0)
        ha.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .07
        for i, (x, y, r) in enumerate(((-2.5, -6, 1.3), (1.6, -7.5, 1.7), (4.6, -5.5, 1.0))):
            _torno(f"ray{i}", [(r * .5, 44), (r * 1.3, 0)], ha, 20, (x, y, 0)).rotation_euler = (.05, .1, 0)
        # nenúfares, rocas y guacamayas
        ne = mat("nenufar", srgb(90, 200, 90), .5, coat=.3)
        for i, (x, y, r) in enumerate(((-3.9, 1.0, .6), (4.0, .4, .7), (-4.6, -2.8, .9), (4.9, -3.2, .9), (1.1, -4.6, .8), (-1.4, -5.6, .9))):
            _torno(f"nf{i}", [(0, .03), (r * .94, .03), (r, .07), (r * .98, 0), (0, 0)], ne, 26, (x, y, 0))
        for i in range(5):
            g = _vacio(f"gu{i}")
            c = ((230, 40, 50), (30, 120, 220), (250, 190, 30))
            esfera(f"gc{i}", (0, 0, 0), (.14, .34, .15), mat(f"plu{i % 3}", srgb(*c[i % 3]), .6), g, 10)
            _caja(f"gt{i}", (0, .55, -.02), (.1, .6, .04), mat(f"plu{(i + 1) % 3}", srgb(*c[(i + 1) % 3]), .6), g)
            al = [_vacio(f"ga{i}{s}") for s in (-1, 1)]
            for s, w in zip((-1, 1), al):
                w.parent = g
                esfera(f"gw{i}{s}", (s * .4, 0, 0), (.42, .17, .03), mat(f"plu{(i + 1) % 3}", srgb(*c[(i + 1) % 3]), .6), w, 10)
            x0, y0, z0 = rng.uniform(-7, 7), rng.uniform(-8, -4), rng.uniform(4, 8)
            sg = 1 if i % 2 else -1
            for f in range(1, fr(dur) + 8, 4):
                key(g, f, location=(x0 + f * .05 * sg, y0, z0 + .4 * math.sin(f * .05 + i)), rotation_euler=(0, 0, -sg * math.pi / 2 + math.pi))
                for s, w in zip((-1, 1), al):
                    key(w, f, rotation_euler=(0, -s * .55 * math.sin(f * .45 + i), 0))
        nubes(8, ((-26, 26), (-60, -40), (20, 36)), 4, (255, 255, 255), (1.6, 3))

    def columna(n, x, num, dur, cae=None, sube=None, alto=ALTO):
        """Columna de piedra con hierba y un medallón con su cifra. cae: t en que se hunde; sube: t en que emerge."""
        pi, ce, or_ = mat("piedra_c", srgb(232, 206, 164), .85), mat("hierba", srgb(80, 190, 80), .8), mat("oro_m", srgb(255, 190, 50), .22, coat=.7)
        v = _vacio(f"{n}_v", (x, 0, 0))
        v["fisica"] = True
        _torno(f"{n}_c", [(.72, -5), (.7, -1.1), (.78, -.75), (.72, -.6), (.84, -.18), (.86, -.1), (0, -.1)], pi, 18, parent=v)
        _torno(f"{n}_h", [(.84, -.14), (.9, -.08), (.86, .0), (0, .0)], ce, 30, parent=v)
        for k in range(26):
            a = 2 * math.pi * k / 26
            _torno(f"{n}_b{k}", [(.06, 0), (.045, -.1), (0, -.22)], ce, 6, (.87 * math.cos(a), .87 * math.sin(a), -.05), v)
        if num:
            m = _vacio(f"{n}_m", (0, .86, -.58))
            m.parent = v
            _torno(f"{n}_ma", [(0, 0), (.36, 0), (.4, .04), (.36, .09), (0, .09)], or_, 32, parent=m).rotation_euler = (-math.pi / 2, 0, 0)
            numero(f"{n}_mn", num, (0, .13, 0), .46, mat("num_m", srgb(120, 30, 40), .5), parent=m)
        cl = [(0, alto)]
        if cae is not None:
            cl = [(0, alto), (cae, alto), (cae + .42, FLOTA)]
        if sube is not None:
            cl = [(0, -3.0), (sube, -3.0), (sube + .5, alto)]
        z = lambda t: valor(cl, t)
        for f in range(1, fr(dur) + 8):
            t = (f - 1) / FPS
            m = 1 if z(t) < -.3 and cae is not None else 0
            key(v, f, location=(x, 0, z(t) + m * .05 * math.sin(t * 4 + x)), rotation_euler=(m * .05 * math.sin(t * 3), m * .05 * math.sin(t * 2.6 + 1), 0))
        es = mat("espuma", srgb(245, 253, 255), .7)
        rng = random.Random(int(x * 10) + 50)
        for i in range(16):
            a = i * 2 * math.pi / 16
            s = rng.uniform(.07, .13)
            o = esfera(f"{n}_e{i}", (x + .86 * math.cos(a), .86 * math.sin(a), 0), (s, s, s * .5), es, seg=12)
            for f in range(1, fr(dur) + 8, 7):
                q = 1 + .35 * math.sin(f * .3 + i)
                key(o, f, scale=(s * q, s * q, s * .5 * q))
        if cae is not None:
            fl = flotador(f"{n}_fl", .56, .17, ((240, 50, 70), (250, 250, 250)) if x else ((250, 180, 30), (250, 250, 250)))
            fl["fisica"] = True
            f0 = fr(cae + .33)
            key(fl, f0 - 1, scale=(.001,) * 3)
            key(fl, f0 + 1, scale=(1,) * 3)
            for f in range(1, fr(dur) + 8):
                t = (f - 1) / FPS
                key(fl, f, location=(x, 0, .07 + .05 * math.sin(t * 4 + x)), rotation_euler=(.05 * math.sin(t * 3), .05 * math.sin(t * 2.6 + 1), 0))
            salpicon_agua(cae + .33, x, 0, int(x * 10) + 400, 22)
        if sube is not None:
            salpicon_agua(sube + .28, x, 0, int(x * 10) + 700, 30)
        return v, lambda t: Vector((x, 0, z(t)))

    def montar(sc, nombre, dur, cs=None, etq="¿?"):
        e = Escena(sc, nombre, dur, CEL, VER, "A", "B")
        e.meta["contadores"] = None
        mundo(dur)
        if cs:
            e.contadores([("MESSI", cs[0], CEL, 99), ("CRISTIANO", cs[1], ROJ, 99), (etq, cs[2], VER, 99)])
        return e

    def pon(f, h, x, num, dur, sem, **k):
        v, s = columna(f"k{sem}", x, num, dur, **k)
        p = _alto(f(), h)
        p.root.parent = v
        p.root["fisica"] = True
        p.place((0, 0, 0), math.pi, 1)
        p.reposo(1)
        p.base, p.s, p.v = (0, 0, 0), s, v
        vida(p, dur, sem)
        cae = k.get("cae")
        if cae is not None:
            p.expresion(fr(cae - .15), "sorpresa")
            brazos_arriba(p, fr(cae + .1), 2.3)
            brazos_arriba(p, fr(cae + .6), 1.3)
            p.expresion(fr(cae + .9), "triste")
        return p

    def bote(p, t0, t1, alto=.16):
        fiesta(p, fr(t0), fr(t1), p.base, math.pi, alto)

    # --- tomas (seguimiento suave: la cámara no cae con él, va a la altura que se le diga)
    def pp(t, x, z, lado=.3, d=3.9, alto=1.52):
        c = Vector((x, 0, z))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, alto + .25), (lado * .5, d - .4, alto + .2)), mira=((0, 0, alto), (0, 0, alto + .04)), lente=38)

    def medio(t, x, z, lado=.9, d=5.6):
        c = Vector((x, 0, z))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, 1.7), (lado * .4, d - .6, 1.6)), mira=((0, 0, .75), (0, 0, .78)), lente=30)

    def bajo(t, x, z, lado=-.9):
        c = Vector((x, 0, z))
        return dict(t=t, sigue=lambda _: c, de=((lado, 4.4, -.7), (lado * .6, 4.0, -.6)), mira=((0, 0, .95), (0, 0, 1.0)), lente=27)

    def general(t, d=8.2, lado=.7, z=2.6, alto=1.55):
        c = Vector((0, 0, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, z), (-lado * .4, d - .7, z - .2)), mira=((0, 0, alto), (0, 0, alto)), lente=28)

    def trio(t, xs, z, lado=.5, d=6.6):
        c = Vector((sum(xs) / len(xs), 0, z))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, 1.9), (lado * .4, d - .5, 1.8)), mira=((0, 0, 1.05), (0, 0, 1.05)), lente=28)

    Q = [(0, -1)]

    def s_gancho(sc, dur):
        """más .59 · Messi 1,51 · Cristiano 2,01 · un mexicano 2,93."""
        e = montar(sc, "gancho", dur)
        a = pon(MESSI, 1.7, XS[0], "?", dur, 3)
        b = pon(mexicano, 1.72, XS[1], "?", dur, 9)
        c = pon(CR7, 1.8, XS[2], "?", dur, 15)
        for p, x in ((a, "grito"), (b, "feliz"), (c, "grito")):
            p.expresion(1, x)
            bote(p, .1, 1.3)
        for p, t in ((a, 1.5), (c, 2.0), (b, 2.9)):
            jarras(p, fr(t))
            p.expresion(fr(t), "picaro")
        e.titulo("¿QUIÉN FUE A", "MÁS MUNDIALES?")
        e.chapa(1.5, 2.0, "MESSI", a.root, 2.3, CEL)
        e.chapa(2.02, 2.7, "CRISTIANO", c.root, 2.4, ROJ)
        e.cifra(2.72, 9, "¿UN MEXICANO?", "", "verde", y=1130)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, 8.4), pp(1.45, XS[0], ALTO), pp(1.98, XS[2], ALTO, -.3), pp(2.65, XS[1], ALTO, .3, 4.7, 1.6)], latigos=[1.45, 1.98, 2.65], temblores=[(0, 8, .05)])
        return e

    def s_cinco(sc, dur):
        """Matthäus .15 · Buffon .83 · Modrić 1,17 · cinco 1,87 · al agua 2,39."""
        e = montar(sc, "cinco", dur, (Q, Q, Q))
        ps = [pon(f, h, x, "5", dur, s, cae=t) for f, h, x, s, t in ((matthaus, 1.72, XS[0], 3, 2.2), (buffon, 1.82, XS[1], 9, 2.27), (MODRIC, 1.7, XS[2], 15, 2.34))]
        for p in ps:
            p.expresion(1, "picaro")
            jarras(p, 1)
            p.expresion(fr(1.8), "feliz")
        e.chapa(.1, .8, "MATTHÄUS", ps[0].root, 2.35, (60, 60, 74))
        e.chapa(.83, 1.17, "BUFFON", ps[1].root, 2.45, (40, 100, 200))
        e.chapa(1.19, 1.8, "MODRIC", ps[2].root, 2.3, ROJ)
        e.cifra(1.84, 2.34, "5", "MUNDIALES CADA UNO", "blanco", y=1110)
        e.cifra(2.37, 9, "¡AL AGUA!", "", "rojo", y=640)
        e.planos([pp(0, XS[0], ALTO), pp(.78, XS[1], ALTO, -.3), pp(1.15, XS[2], ALTO, .3), general(1.75, 8.0)], latigos=[0, .78, 1.15], temblores=[(2.55, 10, .07)])
        return e

    def s_mex(sc, dur):
        """Carbajal .15 · 5 .71 · primero 1,61 · Rafa 2,51 · Guardado 3,23 · también cinco 4,05 · al agua 4,45."""
        e = montar(sc, "mex", dur, (Q, Q, Q))
        ps = [pon(f, h, x, "5", dur, s, cae=t) for f, h, x, s, t in ((carbajal, 1.76, XS[0], 3, 4.38), (marquez, 1.78, XS[1], 9, 4.45), (guardado, 1.68, XS[2], 15, 4.52))]
        for p in ps:
            p.expresion(1, "picaro")
            jarras(p, 1)
        ps[0].expresion(fr(1.5), "grito")
        bote(ps[0], 1.5, 2.3)
        ps[1].expresion(fr(2.7), "feliz")
        ps[2].expresion(fr(3.3), "feliz")
        e.chapa(.1, 1.4, "CARBAJAL", ps[0].root, 2.4, (70, 90, 130))
        e.cifra(1.55, 2.4, "EL PRIMERO", "EN IR A CINCO MUNDIALES", "amarillo", y=1110)
        e.chapa(2.5, 3.15, "RAFA MÁRQUEZ", ps[1].root, 2.4, VER)
        e.chapa(3.2, 3.9, "GUARDADO", ps[2].root, 2.3, VER)
        e.cifra(4.0, 4.44, "5", "TAMBIÉN", "blanco", y=1110)
        e.cifra(4.5, 9, "¡AL AGUA!", "", "rojo", y=640)
        e.planos([pp(0, XS[0], ALTO, -.3), bajo(.72, XS[0], ALTO), medio(1.5, XS[0], ALTO, .8), pp(2.44, XS[1], ALTO, .3), pp(3.17, XS[2], ALTO, -.3), general(3.85, 8.0)],
                 latigos=[2.44, 3.17], temblores=[(4.75, 10, .07)])
        return e

    def s_raro(sc, dur):
        """raro .69 · cinco Mundiales 1,33 · tres mexicanos 2,35 · falta otro 3,29-3,75. Los tres, en remojo; al lado, una columna vacía."""
        e = montar(sc, "raro", dur, (Q, Q, Q))
        ps = [pon(f, h, x, "5", dur, s, cae=-2.0) for f, h, x, s in ((carbajal, 1.76, XS[0], 3), (marquez, 1.78, XS[1], 9), (guardado, 1.68, XS[2], 15))]
        for i, p in enumerate(ps):
            p.expresion(1, "picaro")
            brazos_arriba(p, 1, 1.2)
            p.expresion(fr(1.2 + .1 * i), "feliz")
            p.expresion(fr(2.3), "grito")
            brazos_arriba(p, fr(2.35), 2.3)
            p.expresion(fr(3.2), "sorpresa")
        v, s = columna("vacia", 7.5, "?", dur)
        g = _vacio("interr", (0, 0, 1.5))
        g.parent = v
        numero("int", "?", (0, 0, 0), 1.9, mat("oro_m", srgb(255, 190, 50), .22, coat=.7), parent=g)
        for f in range(1, fr(dur) + 8, 4):
            key(g, f, location=(0, 0, 1.5 + .08 * math.sin(f * .16)), rotation_euler=(0, 0, .35 * math.sin(f * .1)))
        e.cifra(1.3, 2.25, "5", "MUNDIALES", "blanco", y=1110)
        e.cifra(2.33, 3.2, "¡3 MEXICANOS!", "", "verde", y=1130)
        e.cifra(3.27, 9, "¿OTRO?", "", "amarillo", y=1130)
        e.fx("golpe", t0=3.27, dur=.3)
        c = lambda _: Vector((XS[1], 0, FLOTA))
        e.planos([dict(t=0, sigue=c, de=((.3, 4.8, 1.95), (.12, 3.7, 1.8)), mira=((0, 0, 1.45), (0, 0, 1.5)), lente=38), trio(1.2, XS, FLOTA, .6, 7.6), pp(2.3, XS[0], FLOTA, .3, 4.4), pp(2.75, XS[2], FLOTA, -.3, 4.4), medio(3.22, 7.5, ALTO, .8)],
                 latigos=[3.22], temblores=[(2.35, 7, .04)])
        return e

    def s_seis(sc, dur):
        """Messi .15 seis .65 · Cristiano 1,25 seis 1,95 · solo queda uno 2,83 · en toda la historia 4,09."""
        m, c = [(0, -1), (.6, -1), (.64, 6)], [(0, -1), (1.9, -1), (1.94, 6)]
        e = montar(sc, "seis", dur, (m, c, Q))
        a = pon(MESSI, 1.7, XS[0], "6", dur, 3)
        b = pon(CR7, 1.8, XS[2], "6", dur, 15)
        for p, t in ((a, .6), (b, 1.9)):
            p.expresion(1, "picaro")
            jarras(p, 1)
            p.expresion(fr(t), "grito")
            bote(p, t, t + .9, .2)
            p.expresion(fr(3.1), "sorpresa")
            p.cabeza(fr(2.7), 0, 0)
        a.cabeza(fr(3.0), .5, -.1)                                # miran al hueco de en medio
        b.cabeza(fr(3.0), -.5, -.1)
        a.cabeza(fr(3.0), -.5, -.1)
        b.cabeza(fr(3.0), .5, -.1)
        bb = mat("burb", srgb(225, 250, 255), .15, coat=.6)
        for i in range(30):                                       # burbujas donde va a salir
            s = .06 + .1 * ((i * 7) % 5) / 5
            t = 2.6 + (i * .061)
            an = i * 2.4
            r = .55 * math.sqrt((i % 10 + .5) / 10)
            o = esfera(f"bu{i}", (r * math.cos(an), r * math.sin(an), 0), (s, s, s), bb, seg=10)
            key(o, fr(t) - 1, scale=(.001,) * 3)
            key(o, fr(t) + 5, scale=(s,) * 3)
            key(o, fr(t) + 9, scale=(s * 1.3,) * 3)
            key(o, fr(t) + 10, scale=(.001,) * 3)
        e.cifra(.62, 1.2, "6", "MUNDIALES DE MESSI", "celeste", y=1110)
        e.cifra(1.92, 2.65, "6", "MUNDIALES DE CRISTIANO", "rojo", y=1110)
        e.cifra(2.8, 9, "¿QUIÉN FALTA?", "", "amarillo", y=1130)
        e.planos([pp(0, XS[0], ALTO), bajo(.6, XS[0], ALTO), pp(1.2, XS[2], ALTO, -.3), bajo(1.88, XS[2], ALTO, .9), general(2.7, 7.8), medio(3.6, 0, .1, .7, 5.6)],
                 latigos=[1.2], temblores=[(.65, 7, .05), (1.95, 7, .05), (3.6, 30, .02)])
        return e

    def s_cierre(sc, dur):
        """Memo Ochoa .15-.55 · convocado 1,17 · seis 1,79 · solo jugó 2,95 en cuatro 3,47. Sale del agua entre los dos."""
        k = [(0, -1), (1.7, -1), (1.74, 6)]
        e = montar(sc, "cierre", dur, ([(0, 6)], [(0, 6)], k), "MEMO OCHOA")
        a = pon(MESSI, 1.7, XS[0], "6", dur, 3)
        b = pon(CR7, 1.8, XS[2], "6", dur, 15)
        o = pon(ochoa, 1.74, 0, "6", dur, 9, sube=-.18, alto=ALTO + .35)
        o.expresion(1, "grito")
        brazos_arriba(o, 1, 2.3)
        brazos_arriba(o, fr(.7), 2.3)
        jarras(o, fr(1.1))
        o.expresion(fr(1.1), "picaro")
        o.expresion(fr(1.75), "grito")
        bote(o, 1.75, 2.7, .2)
        o.expresion(fr(2.9), "picaro")
        o.pose(fr(2.95), shoulders=((-.3, .5), (-.3, -.5)), elbows=(-1.9, -1.9))     # encoge los hombros
        bote(o, 3.7, dur + .2, .16)
        for p, yaw in ((a, -.5), (b, .5)):
            p.expresion(1, "sorpresa")
            p.cabeza(1, yaw, 0)
            p.expresion(fr(1.9), "feliz")
            bote(p, 2.2, dur + .2)
        confeti_desde((0, .6, ALTO), 2.8, 4.4, 160, fr(.4), fr(dur) + 20, 21)
        e.cifra(.3, 1.6, "¡MEMO OCHOA!", "", "verde", y=1130)
        e.cifra(1.72, 2.85, "6", "CONVOCATORIAS", "amarillo", y=1110)
        e.cifra(3.0, 9, "JUGÓ EN 4", "DE SUS 6 MUNDIALES", "blanco", y=1110)
        e.fx("golpe", t0=.3, dur=.35)
        e.planos([medio(0, 0, ALTO + .2, .7, 5.8), pp(.85, 0, ALTO + .35, .3), bajo(1.7, 0, ALTO + .35), pp(2.6, 0, ALTO + .35, -.3), general(3.5, 7.9)], latigos=[3.5], temblores=[(.05, 10, .07), (1.75, 7, .04)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
