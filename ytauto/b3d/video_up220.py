"""220 «Todos nacían con un número... menos yo»: historia en primera persona con secreto, giro y pregunta final.
Guion: guiones/220_pueblo_numeros.yaml. Motor de planos y rótulos: duelo.py. Los números del pecho son trazos pintados
que pueden dibujarse (`dibujar`) y derretirse con la lluvia (`derretir`)."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr

TINTA = (24, 20, 48)
AMA = (255, 200, 30)

if bpy is not None:
    from mathutils import Vector

    from .core import attach, key, mat, srgb
    from .duelo import Escena, _alto, _vacio, degradado, nubes, pelota
    from .famosos import CR7, MESSI, sin_dorsal
    from .personaje import Personaje
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida

    PI = math.pi

    # ------------------------------------------------------------------ piezas sin operadores (con cientos de objetos van mucho más rápido)
    _MALLAS = {}

    def _malla(clave, crea):
        me = _MALLAS.get(clave)
        try:
            if me is not None and me.name in bpy.data.meshes:
                return me
        except ReferenceError:
            pass
        import bmesh
        me = bpy.data.meshes.new(str(clave))
        bm = bmesh.new()
        crea(bmesh, bm)
        if clave[0] != "caja":
            for f in bm.faces:
                f.smooth = len(f.verts) < 5
        bm.to_mesh(me)
        bm.free()
        me.materials.append(None)
        _MALLAS[clave] = me
        return me

    def _pieza(nombre, me, m, padre):
        o = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(o)
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = m
        if padre is not None:
            o.parent = padre
        return o

    def _caja(nombre, loc, dims, m, parent=None, rot=(0, 0, 0), bisel=0.0):
        d = tuple(round(v, 4) for v in dims)

        def crea(bmesh, bm):
            bmesh.ops.create_cube(bm, size=1)
            for v in bm.verts:
                v.co = [c * k for c, k in zip(v.co, d)]
        o = _pieza(nombre, _malla(("caja", d), crea), m, parent)
        if bisel:
            b = o.modifiers.new("bisel", "BEVEL")
            b.width, b.segments = bisel, 2
        o.location, o.rotation_euler = loc, rot
        return o

    def _cilindro(nombre, a, b, r, m, parent=None, verts=16):
        a, b = Vector(a), Vector(b)
        d = b - a
        o = _pieza(nombre, _malla(("cil", verts), lambda q, bm: q.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=1, radius2=1, depth=1)), m, parent)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = d.to_track_quat("Z", "Y")
        o.location, o.scale = (a + b) / 2, (r, r, d.length)
        return o

    def esfera(nombre, loc, escala, m, padre=None, seg=24):
        o = _pieza(nombre, _malla(("esf", seg), lambda q, bm: q.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=1)), m, padre)
        o.location, o.scale = loc, escala
        return o

    def brazo(p, f, lado, x, y, z, codo):
        """Un brazo con giro hacia dentro: x − adelante, y abre, z cruza hacia el pecho (positivo en los dos lados)."""
        s = 1 if lado == "L" else -1
        key(p.sh[lado], f, rotation_euler=(x, s * y, s * z))
        key(p.el[lado], f, rotation_euler=(codo, 0, 0))

    # ------------------------------------------------------------------ números pintados
    def _arco(cx, cz, rx, rz, a0, a1, n=16):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(n + 1)]

    # cada cifra en una caja de ancho 0,6 y alto 1 (x de -0,3 a 0,3), como la escribiría una mano
    CIFRAS = {
        "0": [_arco(0, .5, .28, .5, 90, 450, 28)],
        "1": [[(-.2, .72), (.04, 1), (.04, 0)]],
        "2": [_arco(0, .72, .27, .28, 160, -35, 14) + [(-.28, 0), (.3, 0)]],
        "3": [_arco(-.02, .75, .26, .25, 150, -90, 14) + _arco(-.02, .25, .3, .25, 90, -150, 16)],
        "4": [[(.1, 1), (-.3, .32), (.32, .32)], [(.14, .62), (.14, 0)]],
        "5": [[(.26, 1), (-.2, 1), (-.23, .56)] + _arco(0, .31, .29, .31, 125, -150, 16)],
        "6": [[(.2, .98), (-.14, .62)] + _arco(0, .29, .28, .29, 150, 510, 24)],
        "7": [[(-.28, 1), (.29, 1), (-.06, 0)]],
        "8": [_arco(0, .75, .23, .25, -90, 270, 20) + _arco(0, .25, .29, .25, 90, -270, 22)],
        "9": [_arco(0, .71, .27, .29, 20, 380, 24) + [(.22, .5), (.08, 0)]],
    }
    CUERPO = ((0, 0, 1.06), (.33, .28, .52))

    def _denso(pts, paso=.03):
        out = [pts[0]]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / paso))
            out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(1, n + 1)]
        return out

    def _piel(x, z, el, hundido=.006):
        """Punto de la superficie delantera (-y) de un elipsoide."""
        (cx, cy, cz), (rx, ry, rz) = el
        q = max(.03, 1 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2)
        return (x, cy - ry * math.sqrt(q) + hundido, z)

    def _curva(nombre, trazos, el, grosor, m, padre, hundido=.006):
        cu = bpy.data.curves.new(nombre, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = grosor, 2, True
        for t in trazos:
            sp = cu.splines.new("POLY")
            sp.points.add(len(t) - 1)
            for p, (x, z) in zip(sp.points, t):
                p.co = (*_piel(x, z, el, hundido), 1)
        cu.materials.append(m)
        o = bpy.data.objects.new(nombre, cu)
        bpy.context.scene.collection.objects.link(o)
        attach(o, padre)
        return o

    class Numero:
        """Número pintado en el pecho. alto = altura de la cifra; el = elipsoide sobre el que se pinta."""

        def __init__(self, nombre, texto, padre, col=TINTA, alto=.42, z=1.13, el=CUERPO, grosor=.034):
            self.n, self.el, self.padre, self.g = nombre, el, padre, grosor
            self.m = mat(nombre + "_pinta", srgb(*col), .35, coat=.4)
            self.m["vinilo"] = True
            k = len(texto)
            an = alto * (.95 if k == 1 else .74)                 # dos cifras: más estrechas, para que no den la vuelta al cuerpo
            pasos = .62 * an + grosor * 1.3
            self.tr = []
            for i, c in enumerate(texto):
                x0 = (i - (k - 1) / 2) * pasos
                for t in CIFRAS[c]:
                    self.tr.append([(x0 + x * an, z + (y - .5) * alto) for x, y in _denso(t, .05)])
            self.o = _curva(nombre + "_num", self.tr, el, grosor, self.m, padre)

        def dibujar(self, f0, f1):
            c = self.o.data
            for f, v in ((f0 - 1, 0.0), (f0, 0.0), (f1, 1.0)):
                c.bevel_factor_end = v
                c.keyframe_insert("bevel_factor_end", frame=f)
            self.o.hide_render = True
            self.o.keyframe_insert("hide_render", frame=1)
            self.o.hide_render = False
            self.o.keyframe_insert("hide_render", frame=f0)

        def derretir(self, f0, f1, borra=None, semilla=1, n=7, baja=.33):
            """Se escurre de f0 a f1 y le caen churretes; con borra=(fa, fb) acaba en una mancha junto al bajo."""
            rng = random.Random(semilla)
            o, (c, r) = self.o, self.el
            suelo = c[2] - r[2] * .66
            fa = [rng.uniform(0, 6.28) for _ in range(3)]
            zb, zt = min(q[1] for t in self.tr for q in t), max(q[1] for t in self.tr for q in t)
            o.shape_key_add(name="Basis")
            for nm in ("chorro", "fuera"):
                sk = o.shape_key_add(name=nm)
                i = 0
                for t in self.tr:
                    for x, z in t:
                        w = .5 + .5 * math.sin(x * 26 + fa[0]) * math.sin(x * 11 + fa[1])
                        if nm == "chorro":
                            x2, z2 = x + .014 * math.sin(z * 30 + fa[2]), z - r[2] * (.04 + .34 * w) * (.2 + .8 * (z - zb) / (zt - zb))   # lo de arriba cae más
                        else:
                            x2, z2 = x * 1.12, suelo + (z - suelo) * .1 + .03 * w
                        sk.data[i].co = _piel(x2, max(suelo - .02, z2), self.el, .002 if nm == "chorro" else .02)
                        i += 1
            kb = o.data.shape_keys.key_blocks

            hecho = (borra[1] if borra else f1) < 1                 # ya venía derretido: estado fijo, sin claves

            def pon(nm, f, v):
                kb[nm].value = v
                if not hecho:
                    kb[nm].keyframe_insert("value", frame=f)
            pon("chorro", 1, 0), pon("chorro", f0, 0), pon("chorro", f1, 1)
            pon("fuera", 1, 0)
            if borra:
                pon("fuera", borra[0], 0), pon("fuera", borra[1], 1)
                pon("chorro", borra[0], 1), pon("chorro", borra[1], 0)
            pts = [p for t in self.tr for p in t]
            x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
            for i in range(0 if hecho and borra else n):
                x = x0 + (x1 - x0) * (i + rng.uniform(.25, .75)) / n
                cerca = [p for p in pts if abs(p[0] - x) < .03] or pts
                z = min(p[1] for p in cerca)
                fin = max(c[2] - r[2] * rng.uniform(.76, .9), z - r[2] * baja * rng.uniform(1.5, 3.4))
                if z - fin < .05:
                    continue
                g = _curva(f"{self.n}_gota{i}", [[(x + .004 * math.sin(k), z + (fin - z) * k / 12) for k in range(13)]], self.el,
                           self.g * rng.uniform(.5, .72), self.m, None, -.006)
                g.parent, g.matrix_parent_inverse = self.padre, o.matrix_parent_inverse.copy()      # el muñeco puede estar ya colocado
                for k, p in enumerate(g.data.splines[0].points):
                    p.radius = .8 + .55 * (k / 12) ** 3
                a = f0 + int((f1 - f0) * rng.uniform(.1, .6))
                b = a + int(FPS * rng.uniform(.4, .9))
                if hecho:
                    continue
                for f, v in ((a, 0.0), (b, 1.0)):
                    g.data.bevel_factor_end = v
                    g.data.keyframe_insert("bevel_factor_end", frame=f)
                if borra:                                            # al borrarse, los churretes acaban de escurrirse
                    for f, v in ((borra[0], 0.0), (borra[1], 1.0)):
                        g.data.bevel_factor_start = v
                        g.data.keyframe_insert("bevel_factor_start", frame=f)
                    g.hide_render = True
                    g.keyframe_insert("hide_render", frame=borra[1])
                g.hide_render = True
                g.keyframe_insert("hide_render", frame=1)
                g.hide_render = False
                g.keyframe_insert("hide_render", frame=a + 1)

    # ------------------------------------------------------------------ reparto
    def _con_numero(p, txt, col, esc, **kw):
        sin_dorsal(p)
        p.num3d = Numero(p.n, txt, p.torso, col, **kw) if txt else None
        p.esc = esc
        p.mirar = lambda f, yaw=0.0, pitch=0.0: Personaje.mirar(p, f, yaw, -pitch)      # aquí, pitch − = abajo (el original va al revés)
        p.root["fisica"] = True
        return _alto(p, 1.8 * esc)

    def yo(txt=""):
        """El protagonista: niño moreno de pelo pincho, camiseta amarilla y pecas."""
        p = Personaje("yo", kit=AMA, num="", pelo="pinchos", pelo_col=(58, 34, 24), piel=(246, 200, 164), ojos=(60, 130, 90),
                      pantalon=(40, 60, 130), medias=(250, 250, 250), ribete=(230, 90, 40)).build()
        pe = mat("pecas", srgb(206, 138, 100), .7)
        from .personaje import HEAD_C, HEAD_R
        for sx in (-1, 1):
            for dx, dz in ((.17, -.045), (.215, -.06), (.19, -.085)):
                y = -math.sqrt(HEAD_R ** 2 - dx * dx - dz * dz)
                q = esfera(f"peca{sx}{dx}", (sx * dx, y, HEAD_C.z + dz), (.011, .006, .011), pe, seg=10)
                attach(q, p.neck)
        for o in p.lids_lo:                                      # sin párpado inferior: mirada más despierta
            o.hide_render = True
        return _con_numero(p, txt, TINTA, .74)

    def messi(txt="10"):
        return _con_numero(MESSI("messi"), txt, TINTA, .96)

    def cris(txt="7"):
        return _con_numero(CR7("cr7"), txt, (255, 250, 240), 1.03)

    # número, camiseta, pinta, peinado, pelo, piel, escala
    GENTE = [("1", (60, 180, 120), TINTA, "raya", (40, 26, 18), (150, 100, 68), 1.0),
             ("99", (200, 170, 235), TINTA, "coleta", (225, 225, 232), (240, 200, 172), .86),
             ("5", (245, 130, 60), TINTA, "rizos", (30, 20, 16), (120, 78, 52), .98),
             ("3", (110, 200, 235), TINTA, "coleta", (214, 160, 70), (248, 208, 180), .78),
             ("8", (250, 250, 245), TINTA, "rapado", (60, 40, 26), (226, 176, 138), 1.02),
             ("4", (250, 150, 175), TINTA, "rizos", (160, 70, 34), (250, 212, 186), .92),
             ("11", (70, 100, 200), (255, 250, 240), "pinchos", (24, 18, 16), (196, 142, 102), .8),
             ("2", (240, 220, 110), TINTA, "raya", (210, 210, 216), (232, 188, 156), .95),
             ("6", (140, 210, 90), TINTA, "coleta", (40, 24, 20), (176, 122, 84), .94)]

    def vecino(i):
        t, k, c, pe, pc, pi, e = GENTE[i]
        p = Personaje(f"v{i}", kit=k, num="", pelo=pe, pelo_col=pc, piel=pi, ojos=[(70, 45, 25), (60, 110, 160), (70, 120, 70)][i % 3],
                      pantalon=[(50, 60, 110), (90, 60, 50), (60, 60, 70)][i % 3], medias=(250, 250, 250), ribete=(255, 255, 255)).build()
        return _con_numero(p, t, c, e)

    class Perro:
        """Perro sentado de cara a la cámara (cara a -y, como los personajes)."""

        def __init__(self, txt="12"):
            bl, ma = mat("can_b", srgb(250, 240, 222), .7), mat("can_m", srgb(168, 100, 56), .7)
            ne, oj = mat("can_n", srgb(24, 18, 22), .25, coat=.6), mat("can_o", srgb(252, 252, 252), .15, coat=.6)
            r = self.root = _vacio("perro")
            r["fisica"] = True
            el = ((0, 0, .46), (.235, .2, .36))
            esfera("can_pecho", el[0], el[1], bl, r, 32)
            esfera("can_culo", (0, .16, .24), (.29, .29, .24), ma, r, 28)
            for s in (-1, 1):
                esfera(f"can_pata{s}", (s * .12, -.17, .16), (.07, .07, .19), bl, r, 18)
                esfera(f"can_pie{s}", (s * .12, -.22, .045), (.085, .11, .055), bl, r, 18)
                esfera(f"can_tr{s}", (s * .28, -.02, .06), (.09, .17, .065), ma, r, 18)
            c = self.cab = _vacio("can_cab", (0, -.02, .8), r)
            c["fisica"] = True
            esfera("can_ca", (0, 0, .16), (.27, .25, .25), bl, c, 32)
            esfera("can_pa", (.12, -.13, .23), (.14, .13, .14), ma, c, 24)
            esfera("can_mo", (0, -.23, .08), (.135, .13, .095), bl, c, 24)
            esfera("can_na", (0, -.355, .125), (.05, .036, .038), ne, c, 18)
            le = esfera("can_le", (.03, -.31, -.012), (.045, .035, .075), mat("can_l", srgb(240, 110, 125), .5), c, 16)
            le.rotation_euler = (.35, 0, 0)
            self.ore = []
            for s in (-1, 1):
                esfera(f"can_oj{s}", (s * .1, -.205, .235), (.062, .045, .072), oj, c, 20)
                esfera(f"can_pu{s}", (s * .095, -.243, .235), (.036, .018, .044), ne, c, 16)
                esfera(f"can_br{s}", (s * .095 - .012, -.262, .255), (.012, .006, .012), oj, c, 10)
                o = _vacio(f"can_or{s}", (s * .22, 0, .3), c)
                o["fisica"] = True
                esfera(f"can_ore{s}", (s * .05, 0, -.13), (.075, .1, .19), ma, o, 20)
                self.ore.append(o)
            self.rabo = _vacio("can_ra", (0, .4, .3), r)
            self.rabo["fisica"] = True
            esfera("can_rab", (0, .06, .16), (.055, .06, .2), ma, self.rabo, 16)
            self.num3d = Numero("can", txt, r, TINTA, alto=.3, z=.47, el=el, grosor=.024) if txt else None

        def anima(self, dur, sacude=None):
            for f in range(1, fr(dur) + 4):
                t = f / FPS
                key(self.rabo, f, rotation_euler=(0, .6 * math.sin(t * 16), 0))
                s = 0
                if sacude and sacude[0] <= t <= sacude[1]:
                    s = math.sin((t - sacude[0]) * 34) * math.sin(PI * (t - sacude[0]) / (sacude[1] - sacude[0]))
                key(self.cab, f, rotation_euler=(.05 * math.sin(t * 2.4), .12 * math.sin(t * 1.9) + .45 * s, .35 * s))
                for o, sg in zip(self.ore, (-1, 1)):
                    key(o, f, rotation_euler=(0, -sg * (.08 + .05 * math.sin(t * 5)) + 1.1 * s, 0))

    # ------------------------------------------------------------------ poses
    def pon(p, x, y, yaw=0.0, f=1, z=0.0):
        """yaw 0 = de cara a la cámara (+y)."""
        p.place((x, y, z), PI + yaw, f)

    def senala(p, f, lado="R", sube=0.0):
        a = (-1.45 - sube, 0.1)
        q = (.1, .15)
        p.pose(f, shoulders=(q, (a[0], a[1])) if lado == "R" else ((a[0], -a[1]), (q[0], -q[1])),
               elbows=(-.3, -.05) if lado == "R" else (-.05, -.3), lean=.08)

    def tapa(p, f, k=0.0):
        """Se tapa el pecho con las dos manos."""
        p.pose(f, lean=.12, hips=(-.1, -.1), knees=(.2, .2))
        brazo(p, f, "L", -.5, .05, .85 - k, -1.45)
        brazo(p, f, "R", -.62, .05, .85 - k, -1.35)

    def asombro(p, f):
        p.pose(f, shoulders=((-.35, .75), (-.35, -.75)), elbows=(-1.3, -1.3), lean=-.1)

    def pintando(p, f, a=0.0, b=0.0):
        """Mano derecha con el rotulador sobre el pecho."""
        p.pose(f, shoulders=((.1, .2), (0, 0)), elbows=(-.3, 0), lean=-.03)
        brazo(p, f, "R", -.55 + a, .05, .62 + b, -1.35 + .3 * a)

    def chist(p, f):
        """Dedo a los labios."""
        p.pose(f, shoulders=((.1, .2), (0, 0)), elbows=(-.3, 0))
        brazo(p, f, "R", -2.1, 0, .67, -.3)

    def rotulador(p):
        """Rotulador negro en la mano derecha."""
        r = _vacio("rotu")
        ne, bl = mat("rotu_n", srgb(26, 24, 44), .3, coat=.6), mat("rotu_b", srgb(250, 250, 250), .4)
        _cilindro("rotu_c", (0, 0, 0), (0, 0, .24), .032, bl, r)
        _cilindro("rotu_t", (0, 0, .24), (0, 0, .3), .034, ne, r)
        _cilindro("rotu_p", (0, 0, -.06), (0, 0, 0), .02, ne, r)
        mano = bpy.data.objects[p.n + "_manoR"]
        from .core import world
        r.location = world(mano).translation + Vector((0, -.05, -.02))
        r.rotation_euler = (1.35, .25, 0)
        r.scale = (p.esc,) * 3
        attach(r, p.el["R"])
        return r

    def botar(p, x, y, dur, yaw=0.0, fase=0, alto=.14):
        fiesta(p, 1 - fase, fr(dur) + 8, (x, y, 0), PI + yaw, alto)

    # ------------------------------------------------------------------ escenarios
    def _tejado(n, x, z, an, fo, al, m, padre):
        a, b = an / 2 + .18, fo / 2 + .18
        vs = [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (0, -b, al), (0, b, al)]
        me = bpy.data.meshes.new(n)
        me.from_pydata([(v[0] + x, v[1], v[2] + z) for v in vs], [], [(0, 1, 4), (3, 5, 2), (1, 2, 5, 4), (0, 4, 5, 3), (0, 3, 2, 1)])
        me.materials.append(m)
        o = bpy.data.objects.new(n, me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = padre
        return o

    def _casa(i, x, y, yaw, col, tej, an=2.7, al=2.9, rng=random):
        e = _vacio(f"casa{i}", (x, y, 0))
        e.rotation_euler = (0, 0, yaw)
        bl, vi = mat("carp", srgb(255, 250, 238), .6), mat("vidrio", srgb(120, 196, 236), .15, coat=.6)
        pu = mat(f"puerta{i % 3}", srgb(*[(46, 120, 130), (150, 74, 44), (70, 84, 150)][i % 3]), .5, coat=.3)
        _caja(f"cs{i}", (0, 0, al / 2), (an, 2.4, al), mat(f"fach{i}", srgb(*col), .8), e, bisel=.05)
        _caja(f"zoc{i}", (0, .02, .18), (an + .06, 2.42, .36), mat("zocalo", srgb(150, 136, 130), .85), e)
        _tejado(f"te{i}", 0, al, an, 2.4, 1.25, mat(f"teja{i % 3}", srgb(*tej), .75), e)
        _caja(f"ch{i}", (an * .28, -.2, al + 1.0), (.34, .34, .9), mat("ladrillo", srgb(186, 96, 70), .85), e)
        _caja(f"pm{i}", (0, 1.21, .82), (.86, .08, 1.64), bl, e, bisel=.03)
        _caja(f"pt{i}", (0, 1.25, .78), (.66, .08, 1.5), pu, e, bisel=.03)
        esfera(f"pomo{i}", (.22, 1.32, .8), (.04, .04, .04), mat("laton", srgb(240, 190, 70), .3, coat=.5), e, 10)
        for k, (vx, vz) in enumerate(((-an * .3, 2.2), (an * .3, 2.2))):
            _caja(f"vm{i}{k}", (vx, 1.21, vz), (.66, .08, .8), bl, e, bisel=.03)
            _caja(f"vv{i}{k}", (vx, 1.24, vz), (.5, .06, .64), vi, e)
            _caja(f"vc{i}{k}", (vx, 1.28, vz), (.05, .03, .64), bl, e)
            for s in (-1, 1):
                _caja(f"co{i}{k}{s}", (vx + s * .47, 1.24, vz), (.24, .06, .84), pu, e, bisel=.02)
            _caja(f"jd{i}{k}", (vx, 1.33, vz - .5), (.7, .2, .16), mat("barro", srgb(196, 104, 66), .8), e, bisel=.03)
            for q in range(4):
                esfera(f"fl{i}{k}{q}", (vx - .26 + q * .17, 1.36, vz - .38), (.1, .09, .09),
                       mat(f"flor{(i + q) % 3}", srgb(*[(240, 70, 90), (255, 200, 60), (240, 120, 190)][(i + q) % 3]), .7), e, 10)

    def _baldosas(cols, m0, nx=26, ny=20, paso=.95, y0=-9.5):
        """Suelo de plaza: losas con junta, en una sola malla."""
        rng = random.Random(5)
        _caja("junta", (0, 0, -.13), (60, 50, .2), m0)
        vs, fs, mi = [], [], []
        for j in range(ny):
            for i in range(nx):
                x, y = (i - nx / 2) * paso + (paso / 2 if j % 2 else 0), y0 + j * paso
                g, b = .035, len(vs)
                for dx, dy in ((g, g), (paso - g, g), (paso - g, paso - g), (g, paso - g)):
                    vs.append((x + dx, y + dy, 0))
                fs.append((b, b + 1, b + 2, b + 3))
                mi.append(rng.randrange(len(cols)))
        me = bpy.data.meshes.new("losas")
        me.from_pydata(vs, [], fs)
        for c in cols:
            me.materials.append(c)
        for p, k in zip(me.polygons, mi):
            p.material_index = k
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("losas", me))

    def _banderines(n, a, b, cae, sem, k=13):
        cs = [(240, 70, 80), (255, 200, 40), (60, 170, 230), (90, 200, 120), (250, 250, 245)]
        a, b = Vector(a), Vector(b)
        P = lambda u: a.lerp(b, u) + Vector((0, 0, -cae * 4 * u * (1 - u)))
        for i in range(k):
            _cilindro(f"cu{n}{i}", P(i / k), P((i + 1) / k), .012, mat("cuerda", srgb(240, 236, 226), .8), None, 6)
            p = P((i + .5) / k)
            me = bpy.data.meshes.new(f"bd{n}{i}")
            me.from_pydata([(-.17, 0, 0), (.17, 0, 0), (0, 0, -.42)], [], [(0, 1, 2)])
            me.materials.append(mat(f"band{(i + sem) % 5}", srgb(*cs[(i + sem) % 5]), .7))
            o = bpy.data.objects.new(f"bd{n}{i}", me)
            bpy.context.scene.collection.objects.link(o)
            o.location = p
            o.rotation_euler = (.12 * math.sin(i * 2.1), 0, 0)

    CASAS = [((255, 214, 150), (206, 84, 56)), ((150, 216, 200), (170, 70, 60)), ((250, 170, 150), (196, 92, 60)),
             ((255, 240, 214), (206, 84, 56)), ((160, 196, 240), (170, 70, 60)), ((248, 200, 90), (196, 92, 60)), ((206, 180, 236), (206, 84, 56))]

    def pueblo(lluvia=False, final=False):
        """Plaza con casas de colores. final: campo de hierba con portería y pancarta. lluvia: cielo gris y suelo mojado."""
        if lluvia:
            degradado([(0.0, (112, 120, 136)), (.5, (176, 188, 206)), (.62, (124, 142, 172)), (1.0, (76, 92, 128))], 1.7)
            s = bpy.data.objects["sol"]
            s.name = "sol_gris"                                      # con otro nombre, el estilo no lo vuelve dorado
            s.data.energy, s.data.color, s.data.angle = 2.9, (1.0, .97, .95), math.radians(25)
        else:
            degradado([(0.0, (190, 220, 230)), (.5, (214, 240, 250)), (.6, (110, 190, 245)), (1.0, (30, 110, 220))], .95)
        ru = .16 if lluvia else .85
        if final:
            _caja("cesped", (0, 0, -.1), (60, 50, .2), mat("hierba_a", srgb(*((84, 134, 82) if lluvia else (70, 150, 66))), .3 if lluvia else .9))
            for i in range(-6, 7, 2):
                _caja(f"franja{i}", (0, i * 1.5, .004), (26, 1.5, .01), mat("hierba_b", srgb(*((104, 156, 98) if lluvia else (98, 180, 78))), .3 if lluvia else .9))
            cal = mat("cal", srgb(248, 250, 248), .7)
            _caja("linea", (0, -4.6, .012), (26, .12, .012), cal)
            _torno("circulo", [(2.95, .012), (3.07, .012), (3.07, .02), (2.95, .02)], cal, 48)
            po = mat("poste", srgb(250, 250, 250), .3, coat=.5)
            for a, b in (((3.6, -4.6, 0), (3.6, -4.6, 2.3)), ((.2, -4.6, 0), (.2, -4.6, 2.3)), ((3.6, -4.6, 2.3), (.2, -4.6, 2.3))):
                _cilindro(f"po{a[0]}{b[2]}{b[0]}", a, b, .07, po)
            for i in range(12):
                _cilindro(f"rv{i}", (.2 + 3.4 * i / 11, -4.65, 2.3), (.2 + 3.4 * i / 11, -5.5, 0), .01, po, None, 5)
            for i in range(7):
                u = i / 6
                _cilindro(f"rh{i}", (.2, -4.65 - .85 * u, 2.3 * (1 - u)), (3.6, -4.65 - .85 * u, 2.3 * (1 - u)), .01, po, None, 5)
            _caja("pancarta", (0, -5.75, 4.0), (5.2, .06, .95), mat("panc", srgb(226, 50, 60), .7), bisel=.03)
            numero("panc_t", "GRAN FINAL", (0, -5.7, 4.0), .62, mat("panc_l", srgb(255, 250, 235), .5))
            for s in (-1, 1):
                _cilindro(f"mast{s}", (s * 2.7, -5.8, 0), (s * 2.7, -5.8, 4.7), .06, mat("palo", srgb(130, 84, 54), .8))
        else:
            _baldosas([mat(f"losa{k}", srgb(*c), ru) for k, c in enumerate(((226, 206, 180), (214, 192, 166), (236, 218, 194)))],
                      mat("junta_m", srgb(170, 150, 130), .9))
            for k in range(3):
                _banderines(k, (-6.5, -5.5 + k * 2.2, 4.8), (6.5, -5.8 + k * 2.4, 4.6), .8, k)
            # fuente en el centro de la plaza
            pi = mat("piedra", srgb(196, 190, 188), .8)
            _torno("fuente", [(0, 0), (1.15, 0), (1.15, .5), (.98, .5), (.98, .3), (0, .3)], pi, 24, (3.1, -4.2, 0))
            _torno("fuente2", [(0, .3), (.16, .3), (.1, 1.1), (.5, 1.25), (.5, 1.33), (0, 1.33)], pi, 24, (3.1, -4.2, 0))
            esfera("bola_f", (3.1, -4.2, 1.55), (.24, .24, .24), mat("bronce", srgb(214, 160, 70), .3, coat=.5))
            _torno("agua_f", [(0, .4), (.98, .4)], mat("agua", srgb(80, 180, 230), .08, coat=.6), 24, (3.1, -4.2, 0))
        rng = random.Random(2)
        for i in range(7):
            a = math.radians(-54 + 18 * i)
            x, y = -11.6 * math.sin(a), 1.6 - 10.2 * math.cos(a)
            _casa(i, x, y, a * .8, *CASAS[i], an=2.7, al=2.7 + .5 * ((i * 3) % 3) / 2, rng=rng)
        # torre con reloj, colinas y árboles
        _caja("torre", (-2.0, -13.0, 3.6), (1.9, 1.9, 7.2), mat("torre_m", srgb(240, 222, 190), .8), bisel=.05)
        _torno("torre_t", [(0, 7.2), (1.55, 7.2), (0, 9.6)], mat("teja0", srgb(206, 84, 56), .75), 4, (-2.0, -13.0, 0)).rotation_euler = (0, 0, PI / 4)
        _cilindro("reloj", (-2.0, -12.0, 6.0), (-2.0, -11.98, 6.0), .62, mat("reloj_m", srgb(255, 252, 240), .5), None, 32)
        ag = mat("aguja", srgb(30, 26, 40), .5)
        _cilindro("ag1", (-2, -11.95, 6), (-2, -11.95, 6.45), .035, ag)
        _cilindro("ag2", (-2, -11.95, 6), (-2.3, -11.95, 6.1), .045, ag)
        for i, (x, y, r) in enumerate(((-14, -24, 9), (0, -28, 11), (13, -25, 10))):
            esfera(f"col{i}", (x, y, -2), (r * 1.5, r, r * .75), mat(f"col_m{i % 2}", srgb(*((104, 176, 96), (128, 192, 104))[i % 2]), .95), seg=32)
        for i, (x, y) in enumerate(((-6.6, -4.4), (6.9, -3.4), (-7.6, -1.2), (7.8, -.4))):
            _cilindro(f"tr{i}", (x, y, 0), (x, y, 1.5), .13, mat("tronco", srgb(120, 78, 50), .9))
            for k in range(4):
                esfera(f"cp{i}{k}", (x + .42 * math.cos(k * 2.1), y + .42 * math.sin(k * 2.1), 2.0 + .32 * (k % 2)), (.72, .72, .66),
                       mat(f"copa{k % 2}", srgb(*((74, 158, 76), (98, 180, 84))[k % 2]), .9), seg=16)
        nubes(7, ((-16, 16), (-34, -22), (9, 15)), 3, (150, 158, 176) if lluvia else (255, 252, 248), (1.4, 2.6))

    def lluvia(t0, dur, n=5200, semilla=4):
        """Cortina de gotas en una sola malla que baja sin parar desde t0 (antes no se ve)."""
        rng = random.Random(semilla)
        v = 13.0
        alto = v * (dur + 1.2) + 8
        vs, fs = [], []
        for i in range(n):
            x, y, z = rng.uniform(-5.5, 5.5), rng.uniform(-8, .9), rng.uniform(0, alto)
            k = .35 if y > -.7 else 1.0                              # cerca de la cámara, más finas
            w, h, b = k * rng.uniform(.006, .011), (.5 + .5 * k) * rng.uniform(.18, .36), len(vs)
            vs += [(x - w, y, z), (x + w, y, z), (x + w + .03, y, z + h), (x - w + .03, y, z + h)]
            fs.append((b, b + 1, b + 2, b + 3))
        me = bpy.data.meshes.new("lluvia")
        me.from_pydata(vs, [], fs)
        m = mat("gota_m", srgb(206, 226, 246), .3, emit=.55)
        m["vinilo"] = True
        me.materials.append(m)
        o = bpy.data.objects.new("lluvia", me)
        bpy.context.scene.collection.objects.link(o)
        o["fisica"] = True
        o.visible_shadow = False
        for f in range(1, fr(dur) + 4):
            key(o, f, location=(0, 0, 7.5 - v * max(0.0, (f - 1) / FPS - t0) if t0 > 0 else -v * (f - 1) / FPS))
        return o

    def _luz(loc, e, tam, col, mira=(0, 0, 1)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        o = bpy.context.active_object
        o.data.energy, o.data.size, o.data.color = e, tam, col
        o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return o

    def _fondo(col, fuerza):
        w = bpy.data.worlds.new("interior")
        bpy.context.scene.world = w
        w.use_nodes = True
        b = w.node_tree.nodes["Background"]
        b.inputs[0].default_value = (*srgb(*col), 1)
        b.inputs[1].default_value = fuerza

    def maternidad(x0=0.0, n=3, paso=2.2):
        """Pared de estrellas y cunas de mimbre en fila; devuelve el x de cada cuna (la primera, a la izquierda en cámara)."""
        pa, sue = mat("mat_p", srgb(142, 200, 226), .85), mat("mat_s", srgb(232, 206, 170), .6)
        _caja("mp", (x0, -1.6, 2.5), (16, .2, 6), pa)
        _caja("ms", (x0, 1.5, -.1), (16, 8, .2), sue)
        _caja("mz", (x0, -1.46, .5), (16, .08, 1.0), mat("mat_z", srgb(250, 246, 236), .7))
        rng = random.Random(6)
        for i in range(46):
            x, z = x0 + rng.uniform(-6, 6), rng.uniform(1.3, 4.6)
            r = rng.uniform(.05, .13)
            pts = [(r * (1 if k % 2 == 0 else .45) * math.cos(k * PI / 5 + .3), 0, r * (1 if k % 2 == 0 else .45) * math.sin(k * PI / 5 + .3)) for k in range(10)]
            me = bpy.data.meshes.new(f"est{i}")
            me.from_pydata(pts, [], [tuple(range(10))])
            me.materials.append(mat("estrella", srgb(255, 236, 150), .6, emit=.25))
            o = bpy.data.objects.new(f"est{i}", me)
            bpy.context.scene.collection.objects.link(o)
            o.location = (x, -1.48, z)
        xs = [x0 + ((n - 1) / 2 - i) * paso for i in range(n)]
        mi, mi2, co = mat("mimbre", srgb(214, 160, 92), .8), mat("mimbre2", srgb(190, 134, 72), .8), mat("colcha", srgb(255, 250, 244), .8)
        for i, x in enumerate(xs):
            for k in range(6):
                _torno(f"cu{x0}{i}{k}", [(.5 + k * .025, .1 + k * .09), (.545 + k * .025, .145 + k * .09), (.5 + k * .025, .19 + k * .09)], mi if k % 2 else mi2, 28, (x, 0, 0)).scale = (1.15, .85, 1)
            esfera(f"cl{x0}{i}", (x, 0, .56), (.66, .48, .13), co, None, 28)
            _torno(f"cb{x0}{i}", [(.6, .64), (.68, .69), (.6, .74), (.56, .69), (.6, .64)], mat(f"cinta{i % 3}", srgb(*[(120, 185, 235), (226, 60, 70), (255, 196, 60)][i % 3]), .7), 28, (x, 0, 0)).scale = (1.15, .85, 1)
        _luz((x0 + 2.5, 5, 4.5), 230, 3.5, (1, .95, .86), (x0, 0, .9))
        _luz((x0 - 3, 3.5, 3.5), 80, 3, (.8, .9, 1), (x0, 0, .9))
        return xs

    def cuarto():
        """Habitación del niño vista desde dentro del espejo."""
        _caja("cp", (0, -2.0, 2), (9, .2, 5), mat("cua_p", srgb(236, 150, 104), .85))
        _caja("cs", (0, 1, -.1), (9, 8, .2), mat("cua_s", srgb(170, 112, 72), .5))
        for i in range(-6, 7):
            _caja(f"tab{i}", (i * .7, 1, .002), (.015, 8, .006), mat("cua_j", srgb(120, 74, 46), .7))
        _caja("rod", (0, -1.87, .12), (9, .06, .24), mat("carp", srgb(255, 250, 238), .6))
        # cama a la derecha de la imagen, ventana con sol a la izquierda
        _caja("cama", (-1.75, -1.05, .28), (1.3, 1.7, .34), mat("cama_m", srgb(120, 78, 52), .6), bisel=.04)
        _caja("colch", (-1.75, -1.0, .52), (1.24, 1.62, .24), mat("edredon", srgb(70, 150, 200), .85), bisel=.1)
        _caja("almo", (-1.75, -1.55, .72), (.8, .36, .2), mat("colcha", srgb(255, 250, 244), .8), bisel=.08)
        _caja("vent_m", (1.35, -1.88, 1.75), (1.3, .08, 1.5), mat("carp", srgb(255, 250, 238), .6), bisel=.03)
        _caja("vent", (1.35, -1.84, 1.75), (1.1, .06, 1.3), mat("amanecer", srgb(255, 226, 150), .4, emit=1.5))
        _caja("vent_v", (1.35, -1.79, 1.75), (.06, .04, 1.3), mat("carp", srgb(255, 250, 238), .6))
        _caja("vent_h", (1.35, -1.782, 1.75), (1.1, .04, .06), mat("carp", srgb(255, 250, 238), .6))
        _caja("post", (-1.35, -1.88, 1.95), (.8, .03, 1.05), mat("poster", srgb(60, 170, 110), .6))
        b = pelota("post_b", .24)
        b.location = (-1.35, -1.8, 1.95)
        b.scale = (.27, .05, .27)
        # marco del espejo en primer término
        ma = mat("marco", srgb(120, 66, 40), .4, coat=.4)
        for nm, l, d in (("mi", (.76, 1.25, .99), (.6, .1, 3.4)), ("md", (-.76, 1.25, .99), (.6, .1, 3.4)),
                         ("ms", (0, 1.27, 2.04), (2.1, .1, .6)), ("mb", (0, 1.27, -.04), (2.1, .1, .6))):
            _caja("marco_" + nm, l, d, ma, bisel=.035)
        _luz((2.6, 3.4, 3.6), 260, 2.6, (1, .9, .74), (0, 0, 1))
        _luz((-2.6, 3.0, 2.6), 90, 2.6, (.8, .88, 1), (0, 0, 1))

    def estudio(dur):
        """Fondo de rayos que gira, para hablarle al espectador."""
        a, b = mat("ray_a", srgb(24, 150, 160), .8, emit=.25), mat("ray_b", srgb(16, 112, 132), .8, emit=.2)
        vs, fs, mi = [(0, 0, 0)], [], []
        n = 28
        for i in range(n + 1):
            t = 2 * PI * i / n
            vs.append((9 * math.cos(t), 0, 9 * math.sin(t)))
            if i:
                fs.append((0, i, i + 1))
                mi.append(i % 2)
        me = bpy.data.meshes.new("rayos")
        me.from_pydata(vs, [], fs)
        me.materials.append(a), me.materials.append(b)
        for p, k in zip(me.polygons, mi):
            p.material_index = k
        o = bpy.data.objects.new("rayos", me)
        bpy.context.scene.collection.objects.link(o)
        o["fisica"] = True
        for f in (1, fr(dur) + 4):
            key(o, f, location=(0, -3.2, 1.2), rotation_euler=(0, f * .012, 0))
        _caja("tarima", (0, 0, -.1), (14, 9, .2), mat("tarima_m", srgb(20, 74, 92), .35, coat=.3))
        _luz((2.5, 4.5, 4.2), 330, 2.4, (1, .93, .82), (0, 0, 1))
        _luz((-3, 2.5, 3), 120, 2.4, (.6, .9, 1), (0, 0, 1))
        _luz((0, -2.4, 3.6), 130, 2, (1, .8, .5), (0, 0, 1))

    # ------------------------------------------------------------------ planos
    def P(t, x, y, z, d, lente=32, dx=0.0, dz=.15, acerca=.12, mx=0.0):
        """Plano de frente al punto (x, y, z) a distancia d; dx/dz desplazan la cámara y `acerca` es el avance."""
        a, b = Vector((x + dx, y + d, z + dz)), Vector((x + dx * .8, y + d * (1 - acerca), z + dz * .85))
        return dict(t=t, de=(a, b), mira=((x + mx, y, z), (x + mx, y, z)), lente=lente)

    def escena(sc, nombre, dur):
        return Escena(sc, nombre, dur, AMA, AMA, "", "")

    # ------------------------------------------------------------------ escenas
    def s_gancho(sc, dur):
        e = escena(sc, "gancho", dur)
        pueblo()
        m, c, y = messi(), cris(), yo()
        sitios = [(1.95, -.3), (.98, -1.25), (-.02, -.75), (-1.0, -1.3), (-1.95, -.35), (2.7, -1.7), (0, -2.4), (-2.75, -1.75)]
        vs = [vecino(i) for i in (1, 0, 3, 2, 6, 4, 5, 7)]
        for i, (p, (x, yy)) in enumerate(zip(vs, sitios)):
            botar(p, x, yy, dur, 0, (i * 2) % 6, .12)
            p.expresion(1, ("feliz", "grito", "feliz")[i % 3])
            vida(p, dur, i)
        botar(m, .92, .5, dur, -.1, 0, .16)
        botar(c, -.92, .5, dur, .1, 3, .16)
        m.expresion(1, "feliz"), c.expresion(1, "feliz")
        d = Perro()
        key(d.root, 1, location=(.02, .95, 0), rotation_euler=(0, 0, PI), scale=(1.0,) * 3)
        d.anima(dur)
        # el niño entra solo en el último plano: camiseta lisa
        tc = 3.22
        pon(y, 30, 0, 0, 1), pon(y, 30, 0, 0, fr(tc) - 1), pon(y, 0, 3.1, 0, fr(tc)), pon(y, 0, 3.1, 0, fr(dur) + 4)
        y.pose(1), y.reposo(fr(tc)), y.reposo(fr(3.65))
        y.pose(fr(3.95), shoulders=((-.1, .7), (-.1, -.7)), elbows=(-1.2, -1.2))      # ¿y yo?
        y.expresion(1, "triste")
        y.cabeza(1, 0, .25), y.cabeza(fr(3.5), 0, .3), y.cabeza(fr(3.85), 0, -.05)
        y.mirar(1, 0, -.35), y.mirar(fr(3.5), 0, -.35), y.mirar(fr(3.8), 0, 0)
        confeti_desde((0, -.6, 0), 3.4, 5, 150, 1, fr(dur) + 10, 11)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([dict(t=0, de=((0, 5.6, 1.9), (0, 4.4, 1.7)), mira=((0, 0, 1.3), (0, 0, 1.25)), lente=28),
                  dict(t=1.3, de=((1.7, 3.5, 1.4), (.7, 3.4, 1.4)), mira=((1.7, 0, 1.25), (.7, 0, 1.25)), lente=33),
                  dict(t=2.25, de=((-1.7, 3.5, 1.4), (-.8, 3.4, 1.4)), mira=((-1.7, 0, 1.25), (-.8, 0, 1.25)), lente=33),
                  P(tc, 0, 3.1, .98, 2.5, 32, 0, .1, .2)], latigos=[1.3, 2.25, tc])
        return e

    def _bebe(p, x, f=1):
        p.place((x, 0, .36), PI, f)
        p.esc = .5
        p.root.scale = (p.root.scale[0] * .56,) * 3

    def s_cracks(sc, dur):
        e = escena(sc, "cracks", dur)
        _fondo((200, 224, 244), 1.0)
        xs = maternidad()
        m, c, d = messi(), cris(), Perro()
        _bebe(m, xs[0]), _bebe(c, xs[1])
        for p in (m, c):
            p.expresion(1, "neutral")
        for f in range(1, fr(dur) + 6, 6):                        # patalea contento
            s = .25 * (1 if (f // 6) % 2 else -1)
            m.pose(f, shoulders=((-1.0 + s, .9), (-1.0 - s, -.9)), elbows=(-.9 + s, -.9 - s))
        m.expresion(fr(.5), "feliz")
        c.pose(1, shoulders=((-.1, .2), (-.1, -.2)), elbows=(-.3, -.3))
        c.pose(fr(1.85), shoulders=((-2.2, .5), (-2.2, -.5)), elbows=(-.3, -.3))
        c.pose(fr(2.12), shoulders=((.45, .75), (.45, -.75)), elbows=(-.05, -.05), lean=-.12)       # su celebración, en la cuna
        c.expresion(fr(1.5), "picaro"), c.expresion(fr(2.1), "grito")
        vida(m, dur, 2)
        key(d.root, 1, location=(xs[2], .06, .52), rotation_euler=(0, 0, PI), scale=(.86,) * 3)
        d.anima(dur)
        e.planos([P(0, xs[0], 0, 1.0, 2.5, 33, .25, .2, .2), P(1.48, xs[1], 0, 1.02, 2.4, 33, -.25, .1, .2),
                  P(2.82, xs[2], 0, 1.05, 2.4, 33, .2, .15, .22)], latigos=[1.48, 2.82])
        return e

    def s_secreto(sc, dur):
        e = escena(sc, "secreto", dur)
        _fondo((214, 214, 236), .8)
        cuarto()
        x1 = maternidad(30, 1)[0]
        b = yo()                                                  # el bebé usa el mismo muñeco; se coloca por plano
        tc = 1.62
        k = b.root.scale[0]
        b.place((x1, 0, .3), PI, 1), b.place((x1, 0, .3), PI, fr(tc) - 1), b.place((0, 0, 0), PI, fr(tc)), b.place((0, 0, 0), PI, fr(dur) + 4)
        key(b.root, 1, scale=(k * .72,) * 3), key(b.root, fr(tc) - 1, scale=(k * .72,) * 3), key(b.root, fr(tc), scale=(k,) * 3)
        b.pose(1, shoulders=((-.2, .6), (-.2, -.6)), elbows=(-1.1, -1.1))
        b.pose(fr(.8), shoulders=((-.2, .6), (-.2, -.6)), elbows=(-1.1, -1.1))
        b.pose(fr(1.1), shoulders=((-.1, .95), (-.1, -.95)), elbows=(-1.0, -1.0))
        b.cabeza(1, 0, 0), b.cabeza(fr(.45), 0, .35), b.cabeza(fr(.95), 0, .35), b.cabeza(fr(1.2), 0, -.05)
        b.mirar(1), b.mirar(fr(.45), 0, -.4), b.mirar(fr(1.2), 0, 0)
        b.expresion(1, "neutral"), b.expresion(fr(.8), "triste"), b.expresion(fr(tc), "neutral")
        # se pinta el 9
        n9 = Numero("yo9", "9", b.torso, TINTA)
        n9.o.parent = b.torso
        n9.o.matrix_parent_inverse = bpy.data.objects["yo_cuerpo"].matrix_parent_inverse.copy()
        n9.dibujar(fr(2.35), fr(3.35))
        ro = rotulador(b)
        ro.scale = (1, 1, 1) if ro.scale[0] > .99 else ro.scale
        ro.hide_render = True
        for o in ro.children:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=1)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=fr(tc))
        pintando(b, fr(tc), -.1, -.15), pintando(b, fr(2.3), -.12, .0)
        for i in range(9):
            a = 2 * PI * i / 6
            pintando(b, fr(2.35 + i * .125), -.12 + .12 * math.cos(a) + i * .022, .02 + .1 * math.sin(a))
        b.pose(fr(3.6), shoulders=((.1, .5), (-1.2, -.5)), elbows=(-1.3, -1.5))
        b.cabeza(fr(tc), .05, .12), b.cabeza(fr(3.3), -.05, .15), b.cabeza(fr(3.55), 0, -.05)
        b.mirar(fr(tc), 0, -.35), b.mirar(fr(3.3), 0, -.35), b.mirar(fr(3.5), 0, 0)
        b.expresion(fr(3.45), "picaro")
        vida(b, dur, 9, [(1.5, 3.4)])
        e.planos([P(0, x1, 0, 1.08, 2.4, 33, .15, .2, .2), P(tc, 0, 0, 1.02, 2.95, 30, 0, .02, .1),
                  P(2.6, 0, 0, .96, 1.95, 36, .4, .05, .1), P(3.42, 0, 0, 1.1, 2.0, 33, .1, .1, .15)], latigos=[tc])
        return e

    def s_trato(sc, dur):
        e = escena(sc, "trato", dur)
        _fondo((40, 120, 140), .7)
        estudio(dur)
        y = yo("9")
        pon(y, 0, .3)
        y.expresion(1, "enfadado"), y.expresion(fr(1.95), "enfadado"), y.expresion(fr(2.2), "picaro"), y.expresion(fr(3.2), "feliz")
        senala(y, 1), senala(y, fr(.35), sube=.12), senala(y, fr(.6)), senala(y, fr(.95))
        y.pose(fr(1.25), shoulders=((.1, .75), (-.5, -1.2)), elbows=(-1.6, -.25))        # señala el banquillo
        y.pose(fr(1.95), shoulders=((.1, .75), (-.5, -1.2)), elbows=(-1.6, -.25))
        chist(y, fr(2.3))          # dedo a la boca: secreto
        chist(y, fr(3.1))
        y.pose(fr(3.35), shoulders=((-.2, 2.25), (-.2, -2.25)), elbows=(-.4, -.4))
        y.cabeza(1, 0, .06), y.cabeza(fr(2.2), 0, 0), y.cabeza(fr(2.6), 0, 0, .14), y.cabeza(fr(3.3), 0, 0, 0)
        # banquillo que cae
        t0 = 1.36
        bk = _vacio("banco")
        ma, ac = mat("banco_m", srgb(196, 124, 70), .5, coat=.3), mat("banco_a", srgb(70, 78, 98), .4, coat=.4)
        for i in range(3):
            _caja(f"bt{i}", (0, -.15 + i * .15, .42), (1.25, .12, .06), ma, bk, bisel=.02)
        for s in (-1, 1):
            _caja(f"bp{s}", (s * .5, 0, .2), (.07, .4, .4), ac, bk, bisel=.02)
            _cilindro(f"bv{s}", (s * .56, -.24, 0), (s * .56, -.24, 1.62), .035, ac, bk)
        _caja("bl", (0, -.24, 1.42), (1.4, .06, .4), mat("banco_l", srgb(226, 50, 60), .5), bk, bisel=.04)
        numero("bl_t", "BANQUILLO", (0, -.2, 1.42), .2, mat("panc_l", srgb(255, 250, 235), .5), parent=bk)
        bk["fisica"] = True
        for f in range(1, fr(dur) + 4):
            t = (f - 1) / FPS
            z = 5.0 if t < t0 - .3 else (max(0, 4.6 * (1 - ((t - t0 + .3) / .3) ** 2)) if t < t0 else .14 * abs(math.sin((t - t0) * 15)) * math.exp(-(t - t0) * 7))
            key(bk, f, location=(-1.02 if t < 2.05 else 40, -.55, z), rotation_euler=(0, 0, .12))
        # botón rojo que aparece al final
        bo = _vacio("boton", (0, 1.0, .2))
        bo.rotation_euler = (-.12, 0, 0)
        _caja("bo_c", (0, 0, 0), (1.34, .12, .34), mat("boton_r", srgb(236, 24, 40), .35, coat=.5), bo, bisel=.055)
        numero("bo_t", "SUSCRÍBETE", (0, .07, -.01), .185, mat("panc_l", srgb(255, 250, 235), .5), parent=bo)
        for t, s in ((0, .001), (3.32, .001), (3.46, .8), (3.56, .67), (3.66, .7)):
            key(bo, fr(t), scale=(s,) * 3)
        vida(y, dur, 12)
        e.fx("golpe", t0=t0, dur=.3)
        e.planos([P(0, 0, .3, 1.12, 1.95, 32, .15, .02, .18), P(.97, -.45, .1, .98, 3.0, 30, .1, .2, .05),
                  P(2.08, 0, .3, 1.2, 1.75, 32, -.1, .02, .16), P(3.28, 0, .3, .95, 2.55, 31, 0, .1, .06)],
                 latigos=[.97, 2.08], temblores=[(t0, 9, .07)])
        return e

    def s_lluvia(sc, dur):
        e = escena(sc, "lluvia", dur)
        pueblo(True, True)
        y, m, c = yo("9"), messi(), cris()
        # carrera hacia la cámara con el balón
        y.correr(1, fr(1.02), (.1, -2.6, 0), (0, -.1, 0), PI, 2.8, FPS)
        m.correr(1, fr(1.02), (1.5, -3.6, 0), (1.35, -1.5, 0), PI, 2.6, FPS)
        c.correr(1, fr(1.02), (-1.4, -3.9, 0), (-1.35, -1.6, 0), PI, 2.6, FPS)
        for p, x, yy in ((m, 1.35, -1.5), (c, -1.35, -1.6)):
            p.place((x, yy, 0), PI, fr(dur) + 4)
            p.reposo(fr(1.3)), p.expresion(1, "enfadado")
        b = pelota("bal", .15)
        b["fisica"] = True
        for f in range(1, fr(dur) + 4):
            t = min(1.0, (f - 1) / FPS)
            key(b, f, location=(.12, -2.2 + 2.6 * t, .15 + .1 * abs(math.sin(t * 9))), rotation_euler=(-t * 14, 0, 0))
        y.place((0, -.1, 0), PI, fr(dur) + 4)
        y.reposo(fr(1.2))
        y.expresion(1, "feliz"), y.expresion(fr(1.1), "neutral"), y.expresion(fr(1.55), "sorpresa"), y.expresion(fr(2.95), "dolor")
        y.cabeza(fr(1.02), 0, 0), y.cabeza(fr(1.25), .1, -.4), y.cabeza(fr(1.9), 0, -.35), y.cabeza(fr(2.2), 0, .22), y.cabeza(fr(2.85), 0, .28), y.cabeza(fr(3.05), 0, -.02)
        y.mirar(fr(1.02)), y.mirar(fr(1.2), 0, .4), y.mirar(fr(1.95), 0, .3), y.mirar(fr(2.2), 0, -.4), y.mirar(fr(2.9), 0, -.4), y.mirar(fr(3.05), 0, 0)
        y.pose(fr(1.5), shoulders=((-.5, .5), (-.5, -.5)), elbows=(-1.1, -1.1), lean=-.08)     # palmas arriba: llueve
        y.pose(fr(2.05), shoulders=((-.4, .6), (-.4, -.6)), elbows=(-1.1, -1.1))
        y.pose(fr(2.9), shoulders=((-.2, .7), (-.2, -.7)), elbows=(-1.2, -1.2))
        y.pose(fr(3.12), shoulders=((-.2, 1.9), (-.2, -1.9)), elbows=(-1.0, -1.0), lean=-.08)
        y.num3d.derretir(fr(1.95), fr(2.7), (fr(2.6), fr(3.05)), 3, 7)
        lluvia(.55, dur)
        vida(y, dur, 3, [(1.9, 3.3)])
        e.planos([dict(t=0, de=((.5, 3.6, .9), (.35, 3.2, .85)), mira=((0, -1.6, 1.5), (0, -.8, 1.25)), lente=26),
                  dict(t=1.06, de=((.35, 2.1, 1.05), (.25, 1.9, 1.05)), mira=((0, -.1, 1.25), (0, -.1, 1.25)), lente=32),
                  P(2.0, 0, -.1, 1.06, 2.05, 34, -.15, .08, .12), P(2.92, 0, -.1, 1.12, 2.1, 32, .1, .05, .25)],
                 latigos=[1.06], temblores=[(3.0, 7, .03)])
        return e

    def _corro(ids, r=2.5, cx=0.0, cy=-.1, dur=4.0, abre=230, exp=("sorpresa", "grito", "enfadado")):
        """Vecinos en semicírculo mirando al centro; el hueco queda del lado de la cámara."""
        out = []
        for k, i in enumerate(ids):
            a = math.radians(-90 - abre / 2 + abre * k / (len(ids) - 1))
            p = vecino(i)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a) * .8
            yaw = math.atan2(cx - x, -(cy - y))
            p.place((x, y, 0), yaw, 1)
            p.reposo(1)
            p.expresion(1, exp[k % len(exp)])
            vida(p, dur, 40 + k)
            out.append((p, x, y, yaw))
        return out

    def s_pillado(sc, dur):
        e = escena(sc, "pillado", dur)
        pueblo(True, True)
        y, m, c, d = yo("9"), messi(), cris(), Perro()
        y.num3d.derretir(-40, -20, (-20, -10), 3, 7)
        pon(y, 0, .2)
        co = _corro([4, 1, 0, 2, 6, 3, 7], 2.7, 0, .2, dur, 220)
        for k, (p, x, yy, w) in enumerate(co):
            if k in (1, 3, 5):
                senala(p, 1), senala(p, fr(.4), sube=.12), senala(p, fr(.8)), senala(p, fr(1.6), sube=.1)
            else:
                asombro(p, 1)
        # el que grita, en primer término, solo para el primer plano
        g = co[1][0]
        g.expresion(1, "grito")
        g.place((.7, -.9, 0), PI, 1), g.place((.7, -.9, 0), PI, fr(1.42) - 1)
        g.place((co[1][1], co[1][2], 0), co[1][3], fr(1.42)), g.place((co[1][1], co[1][2], 0), co[1][3], fr(dur) + 4)
        pon(y, 30, 0, 0, 1), pon(y, 30, 0, 0, fr(1.42) - 1), pon(y, 0, .2, 0, fr(1.42))
        for p, x, yy, w in ((m, 3.3, .9, .9), (c, -3.3, .9, -.9)):
            pon(p, x, yy, w), p.reposo(1), p.expresion(1, "sorpresa")
        key(d.root, 1, location=(1.35, -.9, 0), rotation_euler=(0, 0, PI + .8))
        d.anima(dur)
        y.expresion(1, "dolor"), y.expresion(fr(3.2), "triste")
        tapa(y, 1), tapa(y, fr(2.2), .08), tapa(y, fr(2.8))
        for i in range(8):
            y.cabeza(fr(1.45 + i * .2), .45 * (1 if i % 2 else -1), .05)
            y.mirar(fr(1.45 + i * .2), .4 * (1 if i % 2 else -1), 0)
        y.cabeza(fr(3.0), 0, .02), y.mirar(fr(3.0), 0, 0)
        # tierra, trágame: se hunde
        ho = _torno("hoyo", [(0, .02), (.35, .02), (.4, .06), (.48, .012)], mat("tierra", srgb(74, 46, 34), .9), 28, (0, .2, 0))
        for t, s in ((0, .001), (2.95, .001), (3.15, 1.0)):
            key(ho, fr(t), scale=(s, s, 1))
        pon(y, 0, .2, 0, fr(3.08)), pon(y, 0, .2, 0, fr(3.2), -.12), pon(y, 0, .2, 0, fr(dur), -.95), pon(y, 0, .2, 0, fr(dur) + 4, -.98)
        lluvia(0, dur)
        e.grito(.15, 1.4, "¡NO TIENE NÚMERO!", "rojo", 250)
        e.fx("golpe", t0=0, dur=.35)
        cg = g.esc
        e.planos([P(0, .7, -.9, 1.42 * cg + .1, 2.1, 32, .1, .05, .25),
                  dict(t=1.42, de=((2.2, 2.6, 1.5), (-1.6, 2.7, 1.4)), mira=((.6, -1.5, 1.35), (-.5, -1.5, 1.3)), lente=28),
                  dict(t=2.2, de=((0, 3.7, 4.0), (0, 3.4, 3.7)), mira=((0, .5, .75), (0, .5, .75)), lente=31),
                  P(2.84, 0, .2, .95, 2.35, 32, .1, .3, .1)], latigos=[1.42, 2.84], temblores=[(.12, 8, .05), (3.1, 12, .025)])
        return e

    def s_giro(sc, dur):
        e = escena(sc, "giro", dur)
        pueblo(True, True)
        y, m = yo("9"), messi()
        y.num3d.derretir(-40, -20, (-20, -10), 3, 7)
        pon(y, -.7, .5, 0)
        pon(m, 1.0, -.6, 0)
        co = [vecino(i) for i in (2, 5, 0)]
        for p, x, w in zip(co, (-1.7, -.35, 2.3), (.1, 0, -.1)):
            pon(p, x, -2.1, w), p.reposo(1), p.expresion(1, "neutral")
            vida(p, dur, int(x * 10) + 50)
        tapa(y, 1), tapa(y, fr(.8))
        y.expresion(1, "triste"), y.expresion(fr(.55), "neutral")
        y.cabeza(1, 0, .1), y.cabeza(fr(.4), 0, 0), y.cabeza(fr(.7), -.6, -.08)
        y.mirar(1, 0, -.2), y.mirar(fr(.3), 0, 0), y.mirar(fr(.5), -.45, .1)
        m.reposo(1), m.reposo(fr(1.5))
        m.expresion(1, "neutral"), m.expresion(fr(1.75), "sorpresa"), m.expresion(fr(2.75), "dolor")
        m.cabeza(1), m.cabeza(fr(1.55), 0, 0), m.cabeza(fr(1.85), 0, .3), m.cabeza(fr(2.5), 0, .3), m.cabeza(fr(2.75), 0, 0)
        m.mirar(1), m.mirar(fr(1.5)), m.mirar(fr(1.75), 0, -.4), m.mirar(fr(2.5), 0, -.4)
        for i in range(5):
            m.mirar(fr(2.7 + i * .16), .45 * (1 if i % 2 else -1), 0)
        asombro(m, fr(2.0)), asombro(m, fr(2.5))
        m.pose(fr(2.85), shoulders=((-.3, .55), (-.3, -.55)), elbows=(-1.5, -1.5))
        m.num3d.derretir(fr(1.15), fr(2.6), None, 5, 9, .3)
        lluvia(0, dur)
        vida(m, dur, 8, [(1.4, 2.7)])
        e.planos([P(0, -.7, .5, 1.12, 1.85, 32, .1, .05, .15), P(.86, 1.0, -.6, 1.45, 2.6, 31, .1, .1, .15),
                  P(1.62, 1.0, -.6, 1.32, 2.25, 34, -.15, .05, .16), P(2.62, 1.0, -.6, 1.45, 2.3, 31, .1, .05, .18)],
                 latigos=[.86], temblores=[(1.64, 7, .03)])
        return e

    def s_todos(sc, dur):
        e = escena(sc, "todos", dur)
        pueblo(True, True)
        c, d, m, y = cris(), Perro(), messi(), yo("9")
        y.num3d.derretir(-40, -20, (-20, -10), 3, 7)
        m.num3d.derretir(-40, -10, None, 5, 9, .3)
        c.num3d.derretir(fr(.1), fr(1.0), None, 7, 7, .34)
        d.num3d.derretir(fr(1.75), fr(2.7), None, 9, 8, .3)
        pon(c, 0, 0), pon(m, .98, .1, -.05)
        pon(m, 30, 0, 0, 1), pon(m, 30, 0, 0, fr(2.98) - 1), pon(m, 1.0, .1, 0, fr(2.98))
        pon(c, 0, 0, 0, fr(2.98) - 1), pon(c, -1.0, .1, 0, fr(2.98))
        pon(y, 30, 0, 0, 1), pon(y, 30, 0, 0, fr(2.98) - 1), pon(y, 0, .55, 0, fr(2.98))
        c.expresion(1, "picaro"), c.expresion(fr(.45), "sorpresa"), c.expresion(fr(.95), "dolor")
        c.pose(1, shoulders=((.25, .75), (.25, -.75)), elbows=(-1.5, -1.5)), c.pose(fr(.4), shoulders=((.25, .75), (.25, -.75)), elbows=(-1.5, -1.5))
        asombro(c, fr(.7)), asombro(c, fr(1.3))
        c.cabeza(1), c.cabeza(fr(.35)), c.cabeza(fr(.55), 0, .3), c.cabeza(fr(.95), 0, .28), c.cabeza(fr(1.15), 0, 0)
        c.mirar(1), c.mirar(fr(.5), 0, -.4), c.mirar(fr(1.1), 0, 0)
        key(d.root, 1, location=(-30, 0, 0), rotation_euler=(0, 0, PI), scale=(1.0,) * 3)
        d.anima(dur, (2.35, 2.95))
        # todos se miran el pecho
        ids = (1, 0, 3, 2, 6, 5)
        for k, (i, (x, yy)) in enumerate(zip(ids, ((2.0, -.7), (.95, -1.7), (.0, -1.2), (-.95, -1.8), (-2.0, -.75), (0, -2.9)))):
            p = vecino(i)
            pon(p, x, yy)
            p.num3d.derretir(fr(2.6 + .08 * k), fr(3.7), None, 20 + k, 7, .3)
            p.reposo(1), asombro(p, fr(3.2 + .05 * k))
            p.expresion(1, "neutral"), p.expresion(fr(3.15 + .06 * k), ("sorpresa", "dolor")[k % 2])
            p.cabeza(1), p.cabeza(fr(3.05)), p.cabeza(fr(3.3 + .05 * k), 0, .3), p.cabeza(fr(3.9), .2 * (-1) ** k, 0)
            p.mirar(fr(3.05)), p.mirar(fr(3.3), 0, -.4), p.mirar(fr(3.9), 0, 0)
        for p in (m, c):
            asombro(p, fr(3.0)), p.cabeza(fr(3.0), 0, .3), p.cabeza(fr(3.7), 0, .3), p.cabeza(fr(3.9), 0, 0), p.expresion(fr(3.0), "sorpresa")
        y.reposo(1), y.expresion(1, "sorpresa"), y.reposo(fr(3.0)), asombro(y, fr(3.6))
        for i in range(5):
            y.cabeza(fr(3.0 + i * .28), .5 * (1 if i % 2 else -1), -.05)
        lluvia(0, dur)
        # el perro está en su propio sitio del campo hasta el plano general
        key(d.root, fr(1.62) - 1, location=(-30, 0, 0)), key(d.root, fr(1.62), location=(0, 1.9, 0)), key(d.root, fr(2.98) - 1, location=(0, 1.9, 0))
        key(d.root, fr(2.98), location=(.62, 1.25, 0)), key(d.root, fr(dur) + 4, location=(.62, 1.25, 0))
        e.planos([P(0, 0, 0, 1.45, 3.0, 32, .1, .05, .16), P(.62, 0, 0, 1.36, 2.35, 33, -.15, .05, .12),
                  P(1.62, 0, 1.9, .68, 1.75, 33, .15, .2, .2), P(2.2, 0, 1.9, .62, 1.35, 34, -.15, .08, .1),
                  dict(t=2.98, de=((0, 4.6, 2.1), (0, 5.2, 2.2)), mira=((0, 0, 1.15), (0, 0, 1.15)), lente=29)],
                 latigos=[1.62, 2.98], temblores=[(.4, 6, .03), (3.02, 8, .04)])
        return e

    def s_cierre(sc, dur):
        e = escena(sc, "cierre", dur)
        pueblo(False, True)                                       # ha salido el sol
        y, m, c, d = yo("9"), messi(), cris(), Perro()
        for o, s, n in ((y, 3, 7), (m, 5, 9), (c, 7, 7), (d, 9, 8)):
            o.num3d.derretir(-60, -40, (-30, -10), s, n)
        ids = (1, 0, 3, 2, 6, 5, 7)
        for k, (i, (x, yy)) in enumerate(zip(ids, ((2.0, -.7), (.95, -1.7), (.0, -1.3), (-.95, -1.8), (-2.0, -.75), (0, -2.9), (-2.8, -2.0)))):
            p = vecino(i)
            p.num3d.derretir(-60, -40, (-30, -10), 20 + k, 7, .3)
            botar(p, x, yy, dur, 0, (k * 2) % 6, .13)
            p.expresion(1, "feliz")
            vida(p, dur, 60 + k)
        botar(m, 1.05, .05, dur, -.08, 0, .15), botar(c, -1.05, .05, dur, .08, 3, .15)
        m.expresion(1, "feliz"), c.expresion(1, "feliz")
        key(d.root, 1, location=(.68, 1.0, 0), rotation_euler=(0, 0, PI - .15))
        d.anima(dur)
        pon(y, 0, .75)
        y.expresion(1, "feliz"), y.expresion(fr(1.9), "picaro"), y.expresion(fr(3.1), "feliz")
        rotulador(y)
        y.pose(1, shoulders=((-.2, 2.25), (-.2, -2.25)), elbows=(-.4, -.4))
        y.pose(fr(.4), shoulders=((-.2, 1.95), (-.2, -1.95)), elbows=(-.4, -.4)), y.pose(fr(.8), shoulders=((-.2, 2.25), (-.2, -2.25)), elbows=(-.4, -.4))
        y.pose(fr(1.7), shoulders=((-.2, 1.95), (-.2, -1.95)), elbows=(-.4, -.4))
        y.pose(fr(2.05), shoulders=((.15, .7), (-1.25, -.35)), elbows=(-1.5, -.5), lean=.1)      # ofrece el rotulador a cámara
        for i in range(6):
            y.pose(fr(2.4 + i * .28), shoulders=((.15, .7), (-1.25 - .1 * (i % 2), -.35)), elbows=(-1.5, -.5 - .15 * (i % 2)), lean=.1)
        y.cabeza(1), y.cabeza(fr(2.0), 0, .03), y.cabeza(fr(2.7), 0, .03, .13), y.cabeza(fr(3.6), 0, .03, -.08)
        vida(y, dur, 5)
        confeti_desde((0, -.4, 0), 3.2, 5, 150, 1, fr(dur) + 10, 23)
        e.planos([dict(t=0, de=((0, 5.4, 2.0), (0, 4.9, 1.8)), mira=((0, 0, 1.15), (0, 0, 1.15)), lente=29),
                  P(1.86, 0, .75, 1.08, 2.0, 32, .12, .05, .12), P(3.0, 0, .75, 1.15, 2.5, 31, -.15, .15, .08)], latigos=[1.86])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
