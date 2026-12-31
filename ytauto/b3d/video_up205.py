"""205 «Primero a mil goles»: carrera por una pista de atletismo suspendida sobre las nubes; cada gol es un tramo y la pista se
desmorona por detrás. Guion: guiones/205_primero_a_mil.yaml. Motor: duelo.py.
Pelé 762; Messi 565 a los 30 y 937 hoy; Cristiano 463 a los 30 y 992 hoy (28-12-2026)."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

ROJ, CEL, VER = (214, 26, 48), (40, 130, 215), (16, 140, 80)
D = 0.055                                     # metros por gol
XC, XM, XP = 1.75, 0.0, -1.75                 # calles (+x sale a la izquierda en cámara)
LOSA = 25                                     # goles por losa

if bpy is not None:
    from mathutils import Vector

    from .core import all_fcurves, key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes
    from .famosos import CR7, MESSI
    from .personaje import Personaje
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_temblor import jarras, manos_cabeza

    def pele():
        return Personaje("pele", kit=(252, 214, 30), num="10", pelo="rapado", pelo_col=(18, 14, 12), piel=(98, 62, 40), ojos=(40, 26, 16),
                         pantalon=(30, 90, 200), medias=(250, 250, 250), ribete=(0, 140, 70)).build()

    def globo(i, x, y, z, s, c1, c2, dur):
        """Globo aerostático a gajos que flota despacio."""
        e = _vacio(f"glo{i}", (x, y, z))
        for k in range(10):
            a = 2 * math.pi * k / 10
            o = esfera(f"glo{i}g{k}", (.34 * s * math.cos(a), .34 * s * math.sin(a), 0), (.72 * s, .4 * s, 1.18 * s), mat(f"tg{(c1, c2)[k % 2]}", srgb(*(c1, c2)[k % 2]), .6), e, 14)
            o.rotation_euler = (0, 0, a)
        _torno(f"glo{i}c", [(0, 0), (.2 * s, 0), (.25 * s, .3 * s), (0, .3 * s)], mat("cesta", srgb(140, 84, 44), .9), 12, (0, 0, -1.95 * s), e)
        for q in (-1, 1):
            _cilindro(f"glo{i}s{q}", (q * .2 * s, 0, -1.7 * s), (q * .55 * s, 0, -.7 * s), .015 * s, mat("cuerda", srgb(90, 60, 40), .9), e, 6)
        for f in range(1, fr(dur) + 8, 8):
            key(e, f, location=(x + .4 * math.sin(f * .02 + i), y, z + .35 * math.sin(f * .03 + i * 2)))

    def arco(nombre, v, texto, col, grande=False):
        y = v * D
        h = 5.0 if grande else 4.4
        po = mat("poste_o" if grande else "poste_b", srgb(*((255, 190, 40) if grande else (248, 248, 252))), .3, coat=.5)
        for s in (-1, 1):
            _cilindro(f"{nombre}p{s}", (s * 3.35, y, -.2), (s * 3.35, y, h), .11, po)
            esfera(f"{nombre}b{s}", (s * 3.35, y, h + .1), (.2, .2, .2), po, seg=14)
        _caja(f"{nombre}t", (0, y, h - .45), (6.6, .12, 1.1 if grande else .85), mat(f"{nombre}m", srgb(*col), .5), bisel=.05)
        numero(f"{nombre}n", texto, (0, y + .09, h - .47), .72 if grande else .6, mat("arco_t", srgb(255, 255, 255), .4))
        numero(f"{nombre}n2", texto, (0, y - .09, h - .47), .72 if grande else .6, mat("arco_t", srgb(255, 255, 255), .4), yaw=math.pi)

    def mundo(vmin, vmax, dur, suelo):
        """Pista entre vmin y vmax goles. `suelo(t)` = gol por el que va el último: las losas de detrás se caen."""
        degradado([(0.0, (70, 150, 235)), (0.40, (170, 214, 248)), (0.47, (255, 236, 214)), (0.5, (255, 216, 170)), (0.58, (252, 178, 140)), (0.72, (150, 170, 226)),
                   (1.0, (60, 100, 200))], 1.0)
        ta, tb, li = mat("tartan", srgb(206, 52, 38), .85), mat("tartan2", srgb(186, 40, 32), .85), mat("linea", srgb(255, 250, 244), .6)
        fi = mat("filo", srgb(120, 24, 26), .7)
        rng = random.Random(3)
        k0, k1 = int(vmin // LOSA) - 6, int(vmax // LOSA) + 5
        for k in range(k0, k1):
            for c, x in enumerate((XC, XM, XP)):
                if x == XP and k * LOSA >= 762:                 # la calle de Pelé se acaba
                    continue
                if k * LOSA >= 1050:
                    continue
                L = LOSA * D
                e = _vacio(f"lo{k}_{c}", (x, (k + .5) * L, 0))
                _caja(f"lt{k}_{c}", (0, 0, -.11), (1.72, L - .02, .2), (ta, tb)[k % 2], e, bisel=.02)
                _caja(f"lf{k}_{c}", (0, 0, -.28), (1.6, L - .1, .16), fi, e, bisel=.03)
                for s in (-1, 1):
                    _caja(f"ll{k}_{c}{s}", (s * .83, 0, -.006), (.06, L, .02), li, e)
                t = 0.0                                         # ¿cuándo pasa el último?
                while suelo(t) < (k + 1) * LOSA + 22 and t < dur + 1:
                    t += 1 / FPS
                if t == 0.0:
                    e.location.z = -60
                elif t < dur + .5:
                    t += rng.uniform(0, .12)
                    r = [rng.uniform(-3, 3) for _ in range(3)]
                    l = e.location.copy()
                    key(e, fr(t), location=l, rotation_euler=(0, 0, 0))
                    for q in range(3, 34, 3):
                        u = q / FPS
                        key(e, fr(t) + q, location=l + Vector((r[0] * .2 * u, 0, -9 * u * u)), rotation_euler=(r[0] * u, r[1] * u, r[2] * .3 * u))
        for v in range(100, 1000, 100):
            if vmin - 90 < v < vmax + 160:
                arco(f"ar{v}", v, str(v), ((130, 60, 200), (20, 150, 140), (240, 120, 30), (30, 110, 220), (220, 40, 110))[v // 100 % 5])
        if vmax > 820:
            arco("meta", 1000, "META 1.000", (24, 24, 44), True)
            for i in range(12):
                for j in range(2):
                    _caja(f"aj{i}{j}", (-2.4 + i * .436, 1000 * D + j * .43, .012), (.43, .43, .02), mat("aj_b", srgb(250, 250, 250), .6) if (i + j) % 2 else mat("aj_n", srgb(24, 24, 30), .6))
        ym = (vmin + vmax) / 2 * D
        a, b = ym - 60, ym + 34
        nubes(26, ((-34, 34), (a, b), (-13, -5)), 2, (255, 240, 230), (2.2, 4.6))
        nubes(16, ((-40, -9), (a, b), (-2, 12)), 8, (255, 236, 222), (1.4, 3.2))
        nubes(16, ((9, 40), (a, b), (-2, 12)), 11, (255, 236, 222), (1.4, 3.2))
        esfera("sol", (-16, ym - 95, 15), (7, 1, 7), mat("sol_m", srgb(255, 240, 190), .5, emit=3))
        cs = [((220, 40, 60), (255, 210, 60)), ((40, 110, 220), (250, 250, 250)), ((30, 160, 90), (255, 220, 60)), ((130, 60, 200), (255, 150, 60))]
        for i in range(11):
            s = 1 if i % 2 else -1
            globo(i, s * rng.uniform(7, 17), vmin * D - 26 + i * ((vmax - vmin) * D + 34) / 11, rng.uniform(1, 9), rng.uniform(.9, 1.5), *cs[i % 4], dur)

    def montar(sc, nombre, dur, cp=None, cm=None, cc=None, apaga=-1.0, foto=False):
        """cp, cm, cc: claves de Pelé, Messi y Cristiano (None: no sale)."""
        e = Escena(sc, nombre, dur, CEL, ROJ, "A", "B")
        van = [c for c in (cp, cm, cc) if c]
        suelo = lambda t: min(valor(c, t) for c in van)
        mundo(min(valor(c, 0) for c in van), max(valor(c, dur) for c in van), dur, suelo)
        for nm, f, h, c, x, f0 in (("p", pele, 1.74, cp, XP, .5), ("m", lambda: MESSI("messi"), 1.7, cm, XM, 1.6), ("c", lambda: CR7("cr7"), 1.84, cc, XC, 0.0)):
            if not c:
                continue
            p = _alto(f(), h)
            p.root["fisica"] = True
            p.reposo(1)
            fase, y0, quieto = f0, valor(c, 0) * D, True
            for q in range(1, fr(dur) + 4, 2):
                t = (q - 1) / FPS
                y = valor(c, t) * D
                v = (valor(c, t + .04) - valor(c, t - .04)) * D / .08
                fase += min(.62, max(0, y - y0) / .8)
                y0 = y
                if v > .5:
                    p.zancada(q, fase, amp=min(1.35, .7 + v / 14), inclina=min(.3, .06 + v * .014))
                    quieto = False
                elif not quieto:
                    p.reposo(q + 5)
                    quieto = True
                key(p.root, q, location=(x, y, 0), rotation_euler=(0, 0, math.pi))
            p.expresion(1, "enfadado")
            vida(p, dur, int(f0 * 10) + 4)
            p.c, p.x = c, x
            p.pos = lambda t, c=c, x=x: Vector((x, valor(c, t) * D, 0))
            setattr(e, nm, p)
        e.contadores([("PELÉ", cp or [(0, 762)], VER, apaga), ("MESSI", cm or [(0, 937)], CEL, 99), ("CRISTIANO", cc or [(0, 992)], ROJ, 99)], 1000)
        return e

    def limpiar(p, t0):
        """Quita las claves de carrera a partir de t0."""
        for o in [p.root, p.torso, p.pelvis, p.neck] + list(p.sh.values()) + list(p.el.values()) + list(p.hip.values()) + list(p.knee.values()):
            for fc in all_fcurves(o):
                for kp in [kp for kp in fc.keyframe_points if kp.co.x > fr(t0)][::-1]:
                    fc.keyframe_points.remove(kp, fast=True)
                fc.update()

    def rayas_vel(pos, t0, t1, n=26, sem=1):
        """Líneas de velocidad que cruzan junto al corredor."""
        rng = random.Random(sem)
        m = mat("raya_v", srgb(255, 255, 255), .5, emit=1.2)
        for i in range(n):
            t = rng.uniform(t0, t1)
            a = rng.uniform(0, 6.28)
            o = _caja(f"rv{sem}{i}", (0, 0, -60), (.02, rng.uniform(1.2, 2.6), .02), m)
            q = pos(t)
            x, z = q.x + 1.25 * math.cos(a) * rng.uniform(1, 1.5), 1.1 + 1.1 * math.sin(a)
            for k in (-1, 0, 5, 6):
                key(o, fr(t) + k, location=(x, q.y + (4 - 1.7 * k), z if z > .15 and 0 <= k <= 5 else -60))

    # --- tomas (cámara por delante, +y)
    def pp(t, p, lado=.35, sube=0.13):
        return dict(t=t, sigue=p.pos, de=((lado, 3.5, 1.6), (lado * .5, 2.95, 1.55)), mira=((0, 0, 1.36 + sube), (0, 0, 1.38 + sube)), lente=38)

    def medio(t, p, lado=.8, d=5.4):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.5), (lado * .5, d - .6, 1.4)), mira=((0, 0, 1.0), (0, 0, 1.0)), lente=30)

    def lateral(t, p, lado):
        return dict(t=t, sigue=p.pos, de=((lado, 2.4, .9), (lado * .95, 1.6, .9)), mira=((0, .1, 1.0), (0, .1, 1.0)), lente=27)

    def grupo(t, s, lado=.6, d=7.2, z=2.3):
        return dict(t=t, sigue=s, de=((lado, d, z), (lado * .4, d - .7, z - .2)), mira=((0, 0, 1.0), (0, 0, 1.0)), lente=27)

    def espalda(t, s, d=5.0, sube=0.0):
        return dict(t=t, sigue=s, de=((.3, -d, 2.5), (0, -d + .8, 2.3)), mira=((0, 5, 1.7 + sube), (0, 5, 1.7 + sube)), lente=25)

    def alta(t, s, d=5.5):
        return dict(t=t, sigue=s, de=((2.0, d, 8.0), (1.6, d - .6, 7.6)), mira=((0, -1.6, 0), (0, -1.6, 0)), lente=27)

    def s_gancho(sc, dur):
        r = lambda v: [(0, v), (dur + .5, v + 330)]
        e = montar(sc, "gancho", dur, r(330), r(345), r(352))
        e.meta["contadores"] = None
        e.titulo("¿QUIÉN LLEGA", "A LOS 1.000?")
        e.c.expresion(1, "grito")
        e.p.expresion(1, "feliz")
        e.chapa(2.0, 2.72, "CRISTIANO", e.c.root, 2.45, ROJ)
        e.chapa(2.78, 3.4, "MESSI", e.m.root, 2.35, CEL)
        e.chapa(3.5, 9, "PELÉ", e.p.root, 2.4, VER)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([grupo(0, e.m.pos, .9, 6.2, 1.7), espalda(1.0, e.m.pos), pp(1.96, e.c, .35, .16), pp(2.74, e.m, -.3, .16), pp(3.44, e.p, -.35, .16)],
                 latigos=[1.0, 1.96, 2.74, 3.44], temblores=[(0, 9, .05)])
        return e

    def s_salida(sc, dur):
        e = montar(sc, "salida", dur, [(0, 0), (.15, 0), (dur + .3, 330)], [(0, 0), (.15, 0), (dur + .3, 128)], [(0, 0), (.15, 0), (dur + .3, 120)])
        e.p.expresion(fr(.3), "grito")
        e.c.expresion(fr(1.6), "sorpresa")
        e.cifra(.15, .85, "¡YA!", "", "amarillo", y=1130)
        e.cifra(1.35, 9, "OFICIALES", "SOLO ESTOS GOLES", "blanco", y=1130)
        rayas_vel(e.p.pos, 1.1, 2.6, 22, 2)
        mid = lambda t: Vector((0, (e.p.pos(t).y + e.m.pos(t).y) / 2, 0))
        e.planos([grupo(0, e.m.pos, .5, 6.4, 1.5), alta(.75, mid, 7.5), medio(1.4, e.p, -.8), pp(2.05, e.c, .4)], latigos=[0, 1.4], temblores=[(.15, 8, .05)])
        return e

    def s_pele(sc, dur):
        """Pelé (0,15) 762 (0,79) … y se queda sin pista (1,91-2,9)."""
        c = [(0, 330), (1.55, 750), (1.85, 762), (2.2, 778), (3.4, 790)]
        e = montar(sc, "pele", dur, c, [(0, 128), (dur, 262)], [(0, 120), (dur, 256)], 2.35)
        e.contadores([("PELÉ", [(0, 330), (1.55, 750), (1.8, 762)], VER, 2.45), ("MESSI", e.m.c, CEL, 99), ("CRISTIANO", e.c.c, ROJ, 99)], 1000)
        p = e.p
        p.expresion(1, "feliz")
        p.expresion(fr(1.75), "sorpresa")
        p.expresion(fr(2.75), "feliz")
        t0 = 2.0                                                # se acaba la calle: sigue corriendo en el aire y cae
        limpiar(p, t0)
        y0 = p.pos(t0).y
        for k in range(8):
            p.zancada(fr(t0) + k * 2, k * .5, amp=1.4)
        ab = 2.55                                               # abre el paracaídas
        zz = 0.0
        for f in range(fr(t0), fr(dur) + 4):
            t = (f - 1) / FPS
            z = -4.0 * max(0, t - 2.18) ** 2 * 2.2 if t < ab else None
            if z is None:
                z = zz - .55 * (t - ab)
            else:
                zz = z
            key(p.root, f, location=(XP, y0 + min(1.5, 1.9 * (t - t0)), z), rotation_euler=(0, .08 * math.sin(t * 5), math.pi))
        p.pose(fr(ab) + 3, hips=(-.3, .2), knees=(.5, .4), shoulders=((-.3, 2.7), (-.3, -2.7)), elbows=(-.2, -.2))
        pa = _vacio("para", (0, 0, 0))
        pa.parent = p.root
        for k in range(12):
            a = 2 * math.pi * k / 12
            vs = []
            for i in range(7):
                b = i / 6 * math.pi / 2
                for da in (0, math.pi / 6):
                    vs.append((1.75 * math.sin(b) * math.cos(a + da), 1.75 * math.sin(b) * math.sin(a + da), 3.6 + 1.05 * math.cos(b)))
            me = bpy.data.meshes.new(f"gajo{k}")
            me.from_pydata(vs, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)])
            me.materials.append(mat(f"gajo{k % 3}", srgb(*((30, 160, 80), (255, 220, 40), (40, 90, 210))[k % 3]), .6))
            o = bpy.data.objects.new(f"gajo{k}", me)
            bpy.context.scene.collection.objects.link(o)
            o.parent = pa
            _cilindro(f"cord{k}", (1.75 * math.cos(a), 1.75 * math.sin(a), 3.6), (.3 * (1 if math.cos(a) > 0 else -1), 0, 1.5), .012, mat("cuerda_p", srgb(250, 250, 250), .7), pa, 6)
        key(pa, 1, scale=(.001,) * 3)
        key(pa, fr(ab) - 1, scale=(.001,) * 3)
        key(pa, fr(ab) + 4, scale=(.8, .8, 1.15))
        key(pa, fr(ab) + 9, scale=(1, 1, 1))
        rayas_vel(p.pos, 0, 1.5, 30, 3)
        e.chapa(.1, .75, "PELÉ", p.root, 2.4, VER)
        e.cifra(.82, 1.88, "762", "PELÉ", "amarillo", y=1130)
        e.cifra(2.5, 9, "SIN PISTA", "", "rojo", y=1180)
        fin = lambda t: Vector((XP, 762 * D, 0))
        e.planos([pp(0, p, -.35, .34), lateral(.75, p, -3.6), espalda(1.4, p.pos, 4.2),
                  dict(t=1.98, sigue=fin, de=((-3.6, 5.6, 1.3), (-3.3, 5.3, 1.0)), mira=((0, .9, .75), (0, 1.1, -.1)), lente=27),
                  dict(t=2.6, sigue=lambda t: Vector((XP, y0 + 1.1, zz - .55 * (t - ab))), de=((.8, 6.6, 1.6), (.5, 6.2, 1.5)), mira=((0, 0, 2.15), (0, 0, 2.15)), lente=28)],
                 latigos=[0], temblores=[(1.9, 8, .05)])
        return e

    def s_treinta(sc, dur):
        """Quedan dos .15 · treinta 1,17 · Messi 1,93 · más de 100 2,63 · 565 3,33 · 463 4,97."""
        cm = [(0, 270), (2.9, 555), (3.3, 565), (dur, 565)]
        cc = [(0, 266), (1.5, 372), (2.9, 455), (3.3, 463), (dur, 463)]
        e = montar(sc, "treinta", dur, None, cm, cc)
        m, c = e.m, e.c
        m.expresion(fr(1.9), "grito")
        m.expresion(fr(3.4), "feliz")
        m.expresion(fr(4.3), "picaro")
        jarras(m, fr(3.75))
        c.expresion(fr(2.4), "sorpresa")
        c.expresion(fr(4.6), "dolor")
        for k in range(5):                                      # Cristiano, sin aire, manos a las rodillas
            c.pose(fr(3.75 + k * .5), hips=(-.45, -.45), knees=(.55, .55), shoulders=((-.75 + .1 * (k % 2), .1), (-.75 + .1 * (k % 2), -.1)), elbows=(-.25, -.25),
                   lean=.5 + .08 * (k % 2), pelvis_z=-.12)
            c.cabeza(fr(3.75 + k * .5), 0, -.35)
        e.chapa(.1, .8, "MESSI", m.root, 2.35, CEL)
        e.chapa(.1, .8, "CRISTIANO", c.root, 2.45, ROJ)
        e.cifra(1.17, 1.9, "30", "AÑOS", "amarillo", y=1130)
        e.cifra(2.65, 3.28, "+{}", "MESSI POR DELANTE", "celeste", [(2.65, 85), (3.1, 102)], y=1130)
        e.cifra(3.35, 4.7, "565", "MESSI A LOS 30", "celeste", y=1130)
        e.cifra(5.0, 9, "463", "CRISTIANO A LOS 30", "rojo", y=1130)
        rayas_vel(m.pos, 1.9, 3.0, 20, 4)
        mid = lambda t: Vector((.9, (m.pos(t).y + c.pos(t).y) / 2, 0))
        e.planos([grupo(0, mid, .4, 5.8, 1.7), lateral(1.0, c, 3.7), pp(1.88, m, -.3), alta(2.6, mid, 7.5), medio(3.32, m, -.7, 4.6), pp(4.1, m, .3),
                  medio(4.72, c, .8, 4.8), pp(5.4, c, .3)], latigos=[0, 1.88, 4.72], temblores=[(3.35, 7, .04)])
        return e

    def s_raro(sc, dur):
        """raro .63 · treinta 1,41 · me(ssi) 1,75 · 372 2,77 · Cristiano 4,45 · 529 5,07."""
        cm = [(0, 565), (1.6, 565), (3.7, 937), (dur, 937)]
        cc = [(0, 463), (4.1, 463), (5.95, 992), (dur, 992)]
        e = montar(sc, "raro", dur, None, cm, cc)
        m, c = e.m, e.c
        c.expresion(1, "picaro")
        c.expresion(fr(4.1), "grito")
        c.expresion(fr(6.05), "feliz")
        jarras(c, fr(.1))
        m.expresion(fr(1.7), "grito")
        m.expresion(fr(3.8), "feliz")
        m.expresion(fr(5.3), "sorpresa")
        m.cabeza(fr(5.2), .9, 0)
        e.chapa(1.65, 2.35, "MESSI", m.root, 2.35, CEL)
        e.cifra(2.3, 3.85, "+{}", "MESSI DESDE LOS 30", "celeste", [(1.7, 0), (3.6, 372)], y=1130)
        e.chapa(4.0, 4.6, "CRISTIANO", c.root, 2.45, ROJ)
        e.cifra(4.7, 9, "+{}", "CRISTIANO DESDE LOS 30", "rojo", [(4.1, 0), (5.9, 529)], y=1130)
        rayas_vel(m.pos, 1.9, 3.5, 30, 5)
        rayas_vel(c.pos, 4.4, 5.8, 50, 6)
        cara = dict(t=0, sigue=c.pos, de=((.3, 3.7, 1.75), (.15, 2.35, 1.65)), mira=((0, 0, 1.55), (0, 0, 1.63)), lente=40)
        e.planos([cara, medio(1.45, m, -.7), lateral(2.2, m, -3.6), pp(3.0, m, -.3), pp(3.9, c, .35), lateral(4.5, c, 3.6), espalda(5.05, c.pos, 4.4),
                  pp(5.55, c, .3), grupo(6.05, lambda t: Vector((.9, c.pos(t).y - 1, 0)), .5, 7.0, 2.0)], latigos=[1.45, 3.9, 5.05],
                 temblores=[(1.7, 7, .04), (4.15, 14, .05), (5.1, 12, .05)])
        return e

    def s_cierre(sc, dur):
        """41 .27 · Cristiano 1,53 · 992 2,23 · faltan 3,75 · ocho 4,03."""
        e = montar(sc, "cierre", dur, None, [(0, 937)], [(0, 940), (1.9, 985), (2.3, 992), (dur, 992)])
        m, c = e.m, e.c
        c.expresion(1, "grito")
        c.expresion(fr(2.5), "feliz")
        m.expresion(1, "sorpresa")
        manos_cabeza(m, fr(.6))
        c.reposo(fr(2.75))
        q = c.pos(dur)
        fiesta(c, fr(3.7), fr(dur) + 6, tuple(q), math.pi, .2)
        confeti_desde((XC - .8, q.y + .5, 0), 2.8, 4.4, 150, fr(3.95), fr(dur) + 20, 21)
        e.cifra(.28, 1.4, "41", "AÑOS", "amarillo", y=1130)
        e.cifra(2.25, 2.93, "992", "CRISTIANO", "rojo", y=1130)
        e.cifra(4.02, 9, "8", "¡LE FALTAN!", "amarillo", y=1130)
        e.fx("golpe", t0=4.02, dur=.35)
        rayas_vel(c.pos, 0, 1.8, 26, 7)
        e.planos([pp(0, c, .35), lateral(.75, c, 3.5), espalda(1.5, c.pos, 6.0, 1.5), pp(2.2, c, .3), pp(2.95, m, -.3),
                  espalda(3.45, c.pos, 6.4, 1.6), medio(4.0, c, .5, 5.0)], latigos=[0, 2.95], temblores=[(2.25, 7, .04), (4.02, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
