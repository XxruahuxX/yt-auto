"""276 «Pelé solo o los cuatro cracks»: columnas sobre un mar de nubes; cada Mundial jugado es una estrella hueca y cada Mundial
ganado, una de oro que sube la columna. Guion: guiones/276_pele_contra_cuatro.yaml. Motor: duelo.py.
Pelé 3 (1958, 1962, 1970) de 4 jugados. Mbappé 1 (2018) y Messi 1 (2022); Cristiano 6 jugados, Messi 6, Neymar 4, Mbappé 3 = 19."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

AZU, AMA = (70, 60, 190), (226, 160, 10)
XC, XP = 1.62, -1.62                          # los cuatro a la izquierda en cámara
SUBE = .95                                    # metros por Mundial
X1, X2 = 11.0, 17.0                           # columnas sueltas para presentar a cada uno

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes
    from .famosos import CR7, MBAPPE, MESSI, NEYMAR
    from .video_iberia import fiesta
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza
    from .video_up199 import contra, medio, picado, pila, pp
    from .video_up205 import pele
    from .video_up273 import dos

    def malla_estrella(n, m, hueca=False):
        """Estrella de cinco puntas con relieve, de radio 1, de cara a la cámara."""
        R1, R2, g = 1.0, .47, .17
        ps = [((R1 if k % 2 == 0 else R2) * math.sin(k * math.pi / 5), (R1 if k % 2 == 0 else R2) * math.cos(k * math.pi / 5)) for k in range(10)]
        vs, fs = [], []
        if hueca:
            for y in (-g, g):
                vs += [(x, y, z) for x, z in ps] + [(x * .66, y, z * .66) for x, z in ps]
            for k in range(10):
                j = (k + 1) % 10
                fs += [(20 + k, 20 + j, 30 + j, 30 + k), (k, 10 + k, 10 + j, j), (k, j, 20 + j, 20 + k), (10 + k, 30 + k, 30 + j, 10 + j)]
        else:
            vs = [(x, 0, z) for x, z in ps] + [(0, g * 1.9, 0), (0, -g * 1.9, 0)]
            for k in range(10):
                j = (k + 1) % 10
                fs += [(k, j, 10), (j, k, 11)]
        me = bpy.data.meshes.new(n)
        me.from_pydata(vs, [], fs)
        me.materials.append(m)
        o = bpy.data.objects.new(n, me)
        bpy.context.scene.collection.objects.link(o)
        bv = o.modifiers.new("b", "BEVEL")
        bv.width, bv.segments = .05, 2
        o.location = (0, 0, -60)
        return o

    def _bases():
        oro = mat("oro_e", srgb(255, 190, 40), .2, coat=.8, emit=.5)
        oro.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .35
        pl = mat("plata_e", srgb(70, 90, 210), .3, coat=.6, emit=.15)
        return malla_estrella("eo", oro), malla_estrella("eh", pl, True)

    def mundo(dur):
        degradado([(0.0, (255, 190, 150)), (0.5, (255, 226, 170)), (0.56, (255, 190, 160)), (0.68, (150, 150, 235)), (0.84, (70, 90, 205)), (1.0, (40, 50, 160))], 1.0)
        rng = random.Random(3)
        cs = [mat(f"nub{i}", srgb(*c), .9, emit=.2) for i, c in enumerate(((255, 250, 246), (255, 226, 214), (236, 222, 250)))]
        ba = [esfera(f"nb{i}", (0, 0, -80), (1, 1, 1), c) for i, c in enumerate(cs)]
        gr = [_vacio(f"ng{i}") for i in range(4)]
        for i, g in enumerate(gr):                                  # el mar de nubes se mece
            for f in range(1, fr(dur) + 16, 15):
                key(g, f, location=(.25 * math.sin(f * .02 + i), 0, .14 * math.sin(f * .035 + i * 1.6)))
        for i in range(620):
            y = 4.5 - 75 * (i / 620) ** 1.5
            w = 22 - y * .85
            x = rng.uniform(-w, w) + 5
            r = rng.uniform(1.0, 2.0) * (1 - y * .022)
            copia(rng.choice(ba), f"nm{i}", (x, y, -2.9 - r * .25 + rng.uniform(-.25, .3)), (r * 1.25, r, r * .72), gr[i % 4])
        nubes(16, ((-46, 56), (-80, -45), (13, 36)), 5, (255, 240, 236), (1.6, 3.4))
        # sol bajo con halo
        for k, (r, e) in enumerate(((9, 3.0), (13, .9), (18, .4))):
            m = mat(f"sol{k}", srgb(255, 240 - 14 * k, 190 - 30 * k), .5, emit=e)
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = (1, .3, .18)[k]
            esfera(f"sol{k}", (4, -130 - 3 * k, 12), (r, .5, r), m, seg=40)
        # templos en islas de nube
        ma, or_ = mat("marmol", srgb(250, 244, 236), .4, coat=.4), mat("oro_c", srgb(255, 196, 70), .25, coat=.7)
        ro = mat("roca_i", srgb(176, 140, 170), .9)
        for j, (x, y, z, s) in enumerate(((-9, -26, 2.0, 1.0), (10.5, -30, 3.4, 1.15), (23, -27, 1.6, 1.0), (-22, -42, 6, 1.5), (34, -46, 6, 1.5))):
            v = _vacio(f"te{j}", (x, y, z))
            v.scale = (s, s, s)
            for f in range(1, fr(dur) + 16, 15):
                key(v, f, location=(x, y, z + .22 * math.sin(f * .03 + j)))
            _torno(f"te{j}r", [(0, -4.2), (1.3, -3.0), (2.9, -1.1), (4.3, -.2), (4.3, 0), (0, 0)], ro, 11, parent=v)
            for k in range(3):
                _caja(f"te{j}e{k}", (0, 0, .15 + .28 * k), (6.8 - .6 * k, 5.0 - .6 * k, .28), ma, v, bisel=.04)
            for c in range(6):
                for q in (-1, 1):
                    _cilindro(f"te{j}c{c}{q}", (-2.4 + c * .96, q * 1.5, .85), (-2.4 + c * .96, q * 1.5, 3.9), .25, ma, v)
            _caja(f"te{j}a", (0, 0, 4.1), (5.9, 4.0, .4), or_, v, bisel=.04)
            me = bpy.data.meshes.new(f"te{j}f")
            me.from_pydata([(-3.1, -2.1, 4.3), (3.1, -2.1, 4.3), (0, -2.1, 5.8), (-3.1, 2.1, 4.3), (3.1, 2.1, 4.3), (0, 2.1, 5.8)], [], [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)])
            me.materials.append(ma)
            o = bpy.data.objects.new(f"te{j}f", me)
            bpy.context.scene.collection.objects.link(o)
            o.parent = v
        # palomas
        bl = mat("paloma", srgb(255, 255, 255), .7)
        for i in range(8):
            g = _vacio(f"pal{i}")
            esfera(f"pv{i}", (0, 0, 0), (.14, .32, .13), bl, g, 10)
            al = [_vacio(f"pa{i}{s}") for s in (-1, 1)]
            for s, w in zip((-1, 1), al):
                w.parent = g
                esfera(f"pw{i}{s}", (s * .42, 0, 0), (.42, .17, .03), bl, w, 10)
            x0, y0, z0 = rng.uniform(-9, 20), rng.uniform(-12, -5), rng.uniform(3, 9)
            for f in range(1, fr(dur) + 8, 4):
                key(g, f, location=(x0 + f * .045 * (1 if i % 2 else -1), y0, z0 + .4 * math.sin(f * .05 + i)))
                for s, w in zip((-1, 1), al):
                    key(w, f, rotation_euler=(0, -s * .55 * math.sin(f * .45 + i), 0))

    def columna(n, x, r, claves, dur, col):
        """Columna estriada de mármol que sale de las nubes y sube con cada Mundial."""
        ma, or_ = mat("marmol", srgb(250, 244, 236), .4, coat=.4), mat("oro_c", srgb(255, 196, 70), .25, coat=.7)
        v = _vacio(f"{n}_v", (x, 0, 0))
        v["fisica"] = True
        N = 20
        vs, fs = [], []
        for z in (-9, -.55):
            for k in range(N * 2):
                a = math.pi * k / N
                q = r * (.86 if k % 2 else .78)
                vs.append((q * math.cos(a), q * math.sin(a), z))
        for k in range(N * 2):
            j = (k + 1) % (N * 2)
            fs.append((k, j, N * 2 + j, N * 2 + k))
        me = bpy.data.meshes.new(f"{n}_f")
        me.from_pydata(vs, [], fs)
        me.materials.append(ma)
        o = bpy.data.objects.new(f"{n}_f", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = v
        _torno(f"{n}_c", [(r * .86, -.55), (r * .98, -.42), (r * .98, -.34), (r * .9, -.3), (r * 1.06, -.12), (r * 1.06, 0), (0, 0)], ma, 48, parent=v)
        _torno(f"{n}_o", [(r * .99, -.43), (r * 1.02, -.38), (r * .99, -.33)], or_, 48, parent=v)
        _torno(f"{n}_p", [(r * .9, .002), (r * .9, .016), (r * 1.02, .016), (r * 1.02, .002)], mat(f"ar{col}", srgb(*col), .4, coat=.5), 48, parent=v)
        for k in range(4):                                       # anillas de oro: una por Mundial que cabe en la columna
            _torno(f"{n}_a{k}", [(r * .84, -1.35 - k * SUBE), (r * .92, -1.35 - k * SUBE), (r * .92, -1.22 - k * SUBE), (r * .84, -1.22 - k * SUBE)], or_, 48, parent=v)
        z = lambda t: valor(claves, t) * SUBE
        for f in range(1, fr(dur) + 8):
            key(v, f, location=(x, 0, z((f - 1) / FPS)))
        return v, lambda t: Vector((x, 0, z(t)))

    def brilla(o, f0, r, loc, dur):
        """Estrella que aparece de golpe y gira."""
        key(o, max(0, f0 - 1), scale=(.001,) * 3, location=loc, rotation_euler=(0, 0, 0))
        key(o, f0 + 4, scale=(r * 1.25,) * 3)
        key(o, f0 + 7, scale=(r,) * 3)
        for f in range(f0, fr(dur) + 10, 8):
            key(o, f, rotation_euler=(0, 0, .5 * math.sin((f - f0) * .09)))

    def hilera(n, padre, total, t0, paso, tf, dur, gana=(), z=2.6, r=.17, sep=.42, ds=(0, 0)):
        """Una estrella hueca por Mundial jugado; en tf las perdidas se caen y las ganadas pasan a oro."""
        eo, eh = ds
        for i in range(total):
            x = (i - (total - 1) / 2) * -sep
            o = copia(eh, f"{n}{i}", (x, .25, z), None, padre)
            f0, f1 = fr(t0 + i * paso), fr(tf)
            key(o, max(0, f0 - 1), scale=(.001,) * 3, location=(x, .25, z), rotation_euler=(0, 0, 0))
            key(o, f0 + 3, scale=(r * 1.3,) * 3)
            key(o, f0 + 6, scale=(r,) * 3)
            if i in gana:
                key(o, f1, scale=(r,) * 3)
                key(o, f1 + 1, scale=(.001,) * 3)
                g = copia(eo, f"{n}g{i}", (x, .25, z), None, padre)
                key(g, f1, scale=(.001,) * 3, location=(x, .25, z))
                key(g, f1 + 1, scale=(r * 1.2,) * 3)
                key(g, f1 + 7, scale=(.42,) * 3, location=(0, .25, z + .22))
                for f in range(f1 + 7, fr(dur) + 10, 8):
                    key(g, f, rotation_euler=(0, 0, .5 * math.sin((f - f1) * .09)))
            else:
                key(o, f1 + i, location=(x, .25, z), rotation_euler=(0, 0, 0))
                for k in range(3, 31, 3):
                    u = k / FPS
                    key(o, f1 + i + k, location=(x * (1 + .5 * u), .25 + 1.1 * u, z + 1.2 * u - 7 * u * u), rotation_euler=(k * .2, k * .12 * (1 if i % 2 else -1), 0))

    def pon(f, h, v, loc, dur, sem):
        p = _alto(f(), h)
        p.root.parent = v
        p.root["fisica"] = True
        p.place(loc, math.pi, 1)
        p.reposo(1)
        p.base = loc
        vida(p, dur, sem)
        return p

    def bote(p, t0, t1, alto=.15):
        fiesta(p, fr(t0), fr(t1), p.base, math.pi, alto)

    LOS4 = ((MESSI, 1.7, (-.52, .5, 0)), (CR7, 1.8, (.52, .5, 0)), (NEYMAR, 1.75, (-.5, -.62, 1.05)), (MBAPPE, 1.78, (.5, -.62, 1.05)))

    def montar(sc, nombre, dur, ca, cb, cuatro=None, pl=None, marcador=True):
        """cuatro/pl: claves de las columnas de los cuatro y de Pelé, si salen en la escena."""
        e = Escena(sc, nombre, dur, AZU, AMA, "LOS CUATRO JUNTOS", "PELÉ SOLO")
        mundo(dur)
        e.ds = _bases()
        if cuatro:
            e.vc, e.sa = columna("c4", XC, 1.28, cuatro, dur, (90, 80, 230))
            _caja("grada4", (0, -.66, .525), (2.0, .8, 1.05), mat("marmol", srgb(250, 244, 236), .4, coat=.4), e.vc, bisel=.05)
            e.c4 = [pon(f, h, e.vc, l, dur, 5 * i + 2) for i, (f, h, l) in enumerate(LOS4)]
        if pl:
            e.vp, e.sb = columna("pe", XP, .95, pl, dur, (250, 200, 30))
            e.p = pon(pele, 1.74, e.vp, (0, 0, 0), dur, 31)
        if cuatro and pl:
            e.sg = lambda t: Vector((0, 0, max(e.sa(t).z, e.sb(t).z)))
            e.sl = lambda t: Vector((0, 0, min(e.sa(t).z, e.sb(t).z)))
        if marcador:
            e.marcador(ca, cb)
        return e

    def estr(t, s, lado=.4, d=5.0):
        """Medio cuerpo con aire arriba para las estrellas."""
        return dict(t=t, sigue=s, de=((lado, d, 1.9), (lado * .5, d - .5, 1.85)), mira=((0, 0, 1.72), (0, 0, 1.76)), lente=31)

    def medio4(t, s, lado=.5):
        """Los cuatro, con las dos filas de cabezas enteras."""
        return dict(t=t, sigue=s, de=((lado, 6.0, 2.4), (lado * .5, 5.5, 2.3)), mira=((0, 0, 1.7), (0, 0, 1.72)), lente=32)

    def s_gancho(sc, dur):
        """Mundiales .61 · Pelé 1,35 · solo 1,69 · Messi 2,39 · Cristiano 2,91 · Neymar 3,45 · Mbappé 3,93 · juntos 4,31."""
        e = montar(sc, "gancho", dur, [(0, 0)], [(0, 0)], [(0, .6), (dur, 1.5)], [(0, .9), (dur, 1.5)], False)
        m, c, n, k = e.c4
        for i, p in enumerate(e.c4):
            p.expresion(1, ("grito", "feliz")[i % 2])
            bote(p, .08 * i, 1.2)
        e.p.expresion(1, "feliz")
        bote(e.p, 0, 1.0)
        jarras(e.p, fr(1.3))
        e.p.expresion(fr(1.35), "picaro")
        for p, t in ((m, 2.4), (c, 2.9), (n, 3.45), (k, 3.93)):
            jarras(p, fr(1.9))
            p.expresion(fr(2.0), "neutral")
            p.expresion(fr(t), "picaro")
            bote(p, t, t + .5, .12)
        rng = random.Random(2)
        for i in range(16):                                       # lluvia de estrellas de fondo
            o = copia(e.ds[0], f"ll{i}", (0, 0, -60))
            x, y, t = rng.uniform(-5, 5), rng.uniform(-9, -3), rng.uniform(-.5, dur - .8)
            r = rng.uniform(.12, .3)
            for q in range(0, 31, 3):
                if fr(t) + q > 0:
                    key(o, fr(t) + q, location=(x - q * .11, y, 9 - q * .36), rotation_euler=(0, q * .15, q * .1), scale=(r,) * 3)
        e.titulo("¿QUIÉN TIENE", "MÁS MUNDIALES?")
        e.chapa(1.35, 2.3, "PELÉ, ÉL SOLO", e.p.root, 2.35, AMA)
        for p, t, t1, tx, h in ((m, 2.39, 2.9, "MESSI", 2.3), (c, 2.91, 3.45, "CRISTIANO", 2.4), (n, 3.45, 3.93, "NEYMAR", 2.35), (k, 3.93, 4.3, "MBAPPÉ", 2.35)):
            e.chapa(t, t1, tx, p.root, h, AZU)
        e.cifra(4.3, 9, "¿LOS CUATRO?", "", "celeste", y=1130)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([dos(0, e, 8.6), pp(1.3, e.sb, .3), medio4(2.33, e.sa, .9), medio4(3.42, e.sa, -.9)], latigos=[1.3, 2.33], temblores=[(0, 8, .05)])
        return e

    def s_ceros(sc, dur):
        """Cristiano jugó .71 seis 1,01 · cero 1,89 · Neymar 2,39 cuatro 2,99 · cero 3,57."""
        e = montar(sc, "ceros", dur, [(0, 0)], [(0, 0)])
        v, s = columna("k1", X1, .95, [(0, 0)], dur, (214, 26, 48))
        w, q = columna("k2", X2, .95, [(0, 0)], dur, (250, 200, 30))
        c, n = pon(CR7, 1.8, v, (0, 0, 0), dur, 3), pon(NEYMAR, 1.75, w, (0, 0, 0), dur, 8)
        hilera("h1", v, 6, .35, .11, 1.75, dur, ds=e.ds)
        hilera("h2", w, 4, 2.55, .11, 3.4, dur, ds=e.ds)
        for p, t, tt in ((c, 0, 1.75), (n, 2.3, 3.4)):
            p.expresion(1, "picaro")
            jarras(p, 1)
            p.expresion(fr(tt), "sorpresa")
            p.expresion(fr(tt + .35), "triste")
            p.cabeza(fr(tt - .3), 0, .12)
            p.cabeza(fr(tt + .4), 0, -.15)
        manos_cabeza(c, fr(2.0))
        manos_cabeza(n, fr(3.7))
        e.cifra(.98, 1.85, "6", "MUNDIALES JUGADOS", "blanco", y=1110)
        e.cifra(1.88, 2.38, "0", "GANADOS", "rojo", y=1110)
        e.cifra(2.97, 3.52, "4", "MUNDIALES JUGADOS", "blanco", y=1110)
        e.cifra(3.55, 9, "0", "GANADOS", "rojo", y=1110)
        e.planos([estr(0, s), contra(.95, s, -1), pp(1.72, s, .3), estr(2.34, q, -.4), pp(3.42, q, -.3)], latigos=[0, 2.34], temblores=[(1.88, 7, .05), (3.57, 7, .05)])
        return e

    def s_dos(sc, dur):
        """Mbappé .25 · uno .69 · 19 años 1,21 · Messi 2,61 · otro 2,77 · 35 3,47 · van dos 4,49."""
        c = [(0, 0), (.6, 0), (.85, 1), (2.75, 1), (3.0, 2)]
        e = montar(sc, "dos", dur, c, [(0, 0)], [(0, 1), (3.6, 1), (4.3, 2)], [(0, 0)])
        v, s = columna("k1", X1, .95, [(0, 0), (.65, 0), (1.05, 1)], dur, (40, 70, 190))
        w, q = columna("k2", X2, .95, [(0, 0), (2.8, 0), (3.2, 1)], dur, (110, 190, 240))
        a, b = pon(MBAPPE, 1.78, v, (0, 0, 0), dur, 3), pon(MESSI, 1.7, w, (0, 0, 0), dur, 8)
        hilera("h1", v, 3, 0, .06, .6, dur, (0,), ds=e.ds)
        hilera("h2", w, 6, 2.0, .05, 2.72, dur, (4,), ds=e.ds)
        for p, t, t1 in ((a, .65, 1.9), (b, 2.8, 3.9)):
            p.expresion(1, "picaro")
            p.expresion(fr(t), "grito")
            bote(p, t, t1, .2)
        jarras(b, 1)
        for p in e.c4:
            p.expresion(1, "feliz")
            bote(p, 3.9, dur + .2, .16)
        e.p.expresion(1, "picaro")
        jarras(e.p, 1)
        e.cifra(.66, 1.15, "1", "MBAPPÉ, 2018", "amarillo", y=1110)
        e.cifra(1.2, 2.2, "19 AÑOS", "", "blanco", y=1130)
        e.cifra(2.74, 3.42, "1", "MESSI, 2022", "amarillo", y=1110)
        e.cifra(3.45, 4.2, "35 AÑOS", "", "blanco", y=1130)
        e.cifra(4.25, 9, "2", "ENTRE LOS CUATRO", "celeste", y=1110)
        e.planos([estr(0, s), contra(.72, s, 1), estr(1.3, s, -.3, 4.6), estr(2.0, q, -.4), contra(2.95, q, -1), estr(3.45, q, .3, 4.6), dos(4.15, e, 9.0)],
                 latigos=[2.0], temblores=[(.7, 8, .05), (2.8, 8, .05)])
        return e

    def s_pele(sc, dur):
        """turno .15 · primero 1,09 · 17 años 1,89 · segundo 3,35 · casi sin jugar 3,67 · se lesionó 4,73."""
        c = [(0, 0), (1.05, 0), (1.35, 1), (3.3, 1), (3.6, 2)]
        e = montar(sc, "pele", dur, [(0, 2)], c, [(0, 2)], c)
        p = e.p
        p.expresion(1, "picaro")
        jarras(p, 1)
        p.expresion(fr(1.05), "grito")
        bote(p, 1.1, 2.6, .22)
        p.expresion(fr(2.7), "feliz")
        for f0, x in ((1.05, .34), (3.3, -.34)):
            o = copia(e.ds[0], f"po{x}", (0, 0, 0), None, e.vp)
            brilla(o, fr(f0), .32, (x, .25, 2.62), dur)
        # se duele de la pierna: a la pata coja
        for k, t in enumerate((3.75, 4.05, 4.35, 4.65, 4.95, 5.25, 5.55)):
            p.pose(fr(t), hips=(0, -1.0), knees=(.15 if k % 2 else .3, 1.5), shoulders=((-.3, 1.1), (-.9, -.35)), elbows=(-.4, -.9), lean=.12, pelvis_z=-.02 * (k % 2))
            key(p.root, fr(t), location=(0, 0, .07 * (k % 2)))
        p.expresion(fr(3.7), "sorpresa")
        p.expresion(fr(4.6), "triste")
        for q in e.c4:
            q.expresion(1, "picaro")
            q.expresion(fr(3.4), "sorpresa")
        e.chapa(.15, .95, "PELÉ", p.root, 2.35, AMA)
        e.cifra(1.07, 1.85, "1", "1958", "amarillo", y=1110)
        e.cifra(1.88, 3.1, "17 AÑOS", "", "blanco", y=1130)
        e.cifra(3.32, 4.1, "2", "1962", "amarillo", y=1110)
        e.cifra(4.7, 9, "¡SE LESIONÓ!", "EN EL SEGUNDO PARTIDO", "rojo", y=1110)
        e.fx("golpe", t0=1.08, dur=.3)
        e.planos([pp(0, e.sb, -.3), estr(.98, e.sb, .4, 5.3), contra(1.85, e.sb, 1), pp(2.5, e.sb, .3), estr(3.22, e.sb, -.4, 5.3), medio(4.0, e.sb, .8), pp(4.68, e.sb, -.3)],
                 latigos=[0], temblores=[(1.08, 8, .05), (3.35, 8, .05)])
        return e

    def s_raro(sc, dur):
        """raro .75 · ellos 1,29 · 19 1,81 · los cuatro 3,35 · Pelé 3,87 · solo 4 4,23."""
        e = montar(sc, "raro", dur, [(0, 2)], [(0, 2)], [(0, 2)], [(0, 2)])
        e.p.expresion(1, "picaro")
        jarras(e.p, 1)
        g = _vacio("corro")
        g.parent = e.vc
        for i in range(19):                                        # 19 estrellas en corro alrededor de los cuatro
            fila, k, n = (0, i, 10) if i < 10 else (1, i - 10, 9)
            a = 2 * math.pi * (k + .5 * fila) / n
            o = copia(e.ds[1], f"co{i}", (1.75 * math.cos(a), 1.75 * math.sin(a), .55 + 2.1 * fila), None, g)
            f0 = fr(1.3 + i * .045)
            key(o, f0 - 1, scale=(.001,) * 3)
            key(o, f0 + 4, scale=(.26,) * 3)
            key(o, f0 + 7, scale=(.2,) * 3)
            o.rotation_euler = (0, 0, a - math.pi / 2)
        for f, r in ((1, 0), (fr(dur) + 8, dur * .7)):
            key(g, f, rotation_euler=(0, 0, r))
        for p in e.c4:
            p.expresion(1, "picaro")
            p.expresion(fr(2.0), "sorpresa")
            p.expresion(fr(3.0), "triste")
        manos_cabeza(e.c4[0], fr(2.9))
        manos_cabeza(e.c4[3], fr(2.9))
        for i in range(4):
            x = (i - 1.5) * -.42
            o = copia(e.ds[1], f"pj{i}", (x, .25, 2.62), None, e.vp)
            brilla(o, fr(3.85 + i * .07), .18, (x, .25, 2.62), dur)
        e.p.expresion(fr(3.9), "grito")
        bote(e.p, 3.95, dur + .2, .1)
        e.cifra(1.78, 3.0, "{}", "MUNDIALES JUGADOS", "celeste", [(1.78, 8), (2.2, 19)], y=1110)
        e.cifra(3.05, 3.82, "19", "ENTRE LOS CUATRO", "celeste", y=1110)
        e.cifra(4.1, 9, "4", "PELÉ, ÉL SOLO", "amarillo", y=1110)
        cara = dict(t=0, sigue=e.sb, de=((-.3, 3.9, 1.8), (-.12, 2.7, 1.75)), mira=((0, 0, 1.5), (0, 0, 1.56)), lente=40)
        e.planos([cara, dict(t=1.25, sigue=e.sa, de=((.9, 7.0, 2.3), (.3, 6.4, 2.1)), mira=((0, 0, 1.6), (0, 0, 1.6)), lente=29), contra(2.3, e.sa, -1), medio4(3.02, e.sa, .5), estr(3.8, e.sb, -.4, 5.3)],
                 latigos=[1.25, 3.8], temblores=[(1.4, 24, .02), (4.2, 7, .04)])
        return e

    def s_cierre(sc, dur):
        """último .89 · tres 1,49 · un solo hombre 2,05 · más Mundiales 2,75 · cuatro cracks 3,93."""
        c = [(0, 2), (1.4, 2), (1.75, 3)]
        e = montar(sc, "cierre", dur, [(0, 2)], c, [(0, 2)], c)
        p = e.p
        p.expresion(1, "enfadado")
        p.expresion(fr(1.4), "grito")
        jarras(p, 1)
        bote(p, 1.5, dur + .2, .22)
        for i, x in enumerate((.68, -.68, 0)):
            o = copia(e.ds[0], f"po{i}", (0, 0, 0), None, e.vp)
            brilla(o, 1 if i < 2 else fr(1.42), (.28, .28, .42)[i], (x, .2, (2.5, 2.5, 2.72)[i]), dur)
        for q in e.c4:
            q.expresion(1, "sorpresa")
            q.expresion(fr(2.4), "triste")
            q.cabeza(fr(1.4), .4, .1)
        for q in e.c4[:2]:
            manos_cabeza(q, fr(1.9))
        confeti_desde((XP, .6, 3 * SUBE), 2.8, 4.4, 170, fr(1.5), fr(dur) + 20, 21)
        e.cifra(.3, 1.4, "1970", "SU ÚLTIMO MUNDIAL", "blanco", y=1110)
        e.cifra(1.47, 2.6, "¡3!", "MUNDIALES", "amarillo", y=1110)
        e.cifra(2.72, 9, "3 A 2", "¡GANA PELÉ!", "amarillo", y=1110)
        e.fx("golpe", t0=1.48, dur=.35)
        e.planos([pp(0, e.sb, -.3), estr(.8, e.sb, .4, 5.4), contra(1.95, e.sb, -1), dos(2.68, e, 8.8), medio4(3.5, e.sa, -.5), estr(4.25, e.sb, .3, 4.8)],
                 latigos=[3.5, 4.25], temblores=[(1.48, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
