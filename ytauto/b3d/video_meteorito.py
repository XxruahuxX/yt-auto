"""«Un meteorito va directo al estadio. ¿Quién lo para?»: comedia con Neymar, Mbappé, Messi y Cristiano.

Escenas: gancho, neymar (se tira antes de tiempo), mbappe (acaba en Egipto), messi (dos regates), cristiano (de cabeza a la
Luna), arbitro (fuera de juego) y cierre (mismo encuadre que el gancho).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_meteorito SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_meteorito --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/168_meteorito.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import random
import sys

try:
    import bpy
    from mathutils import Matrix, Vector, noise
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(meteorito=0.25, estadio=1.39, quien=1.93),
    "neymar": dict(tira=0.61, antes=1.07),
    "mbappe": dict(corre=0.77, ya=1.51, pais=2.13),
    "messi": dict(regatea=0.63, dos=1.31),
    "cristiano": dict(salta=0.71, cabeza=1.71, manda=2.49, luna=2.93),
    "arbitro": dict(pita=0.55, fuera=0.75),
    "cierre": dict(salvaria=0.39, ti=0.89),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, mat, smooth, sphere, srgb
    from .famosos import MBAPPE, NEYMAR
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import FRENTE, salto
    from .video_cabeza import esconder
    from .video_entrenadores import arbitro
    from .video_escorpion import bandera
    from .video_iberia import _mat, de_pie
    from .video_maldicion import aparecer, temblor
    from .video_penalti import FPS, F
    from .video_robots import campo as _campo, cr7, messi
    from .video_temblor import _alto, _vacio, jarras, manos_cabeza

OUT = "/tmp"
FILA = (("ney", 1.22, -5.9), ("messi", 0.5, -5.0), ("cr7", -0.5, -5.0), ("mbappe", -1.22, -5.9))
CAIDA = (-0.45, 0.25, -1.0)            # hacia dónde cae (la cola, al revés: arriba a la izquierda)
LEJOS = (0.8, -22.0, 14.6)            # dónde está el meteorito en el primer fotograma del vídeo
CAM0 = ((0.25, -0.5, 0.95), (0.0, -5.0, 2.55))
SOL_EGIPTO = Vector((0, 150, 0))         # lejos: la grada nueva llega hasta y = 54
LUNA = Vector((0, 150, 300))


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


def campo(**kw):
    """Estadio con el sol del cielo detrás de la cámara (delante quema media imagen)."""
    _campo(**kw)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)


def ney():
    return _alto(NEYMAR("ney"), 1.75)


def mbappe():
    return _alto(MBAPPE("mbappe"), 1.78)


# ------------------------------------------------------------------ el meteorito
def _roca():
    """Roca oscura con vetas de lava."""
    m = bpy.data.materials.new("meteorito_m")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.7
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 2.1
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (1.0, 0.52, 0.06, 1)
    e[1].position, e[1].color = 0.066, (0, 0, 0, 1)
    ramp.color_ramp.elements.new(0.026).color = (0.95, 0.10, 0.008, 1)          # la veta: amarilla dentro, roja en el borde
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nt.links.new(vo.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Base Color"].default_value = (*srgb(96, 62, 48), 1)
    m["vinilo"] = True
    return m


class Meteorito:
    """Roca con cara (mira a +y, hacia la cámara) y cola de fuego orientable."""

    def __init__(self, nombre="meteo", r=1.0, dur=4.0, luz=2500):
        self.n, self.R = nombre, r
        self.root = _vacio(nombre)
        self.cola = _vacio(nombre + "_cola", parent=self.root)
        self.cola.rotation_mode = "QUATERNION"
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0)
        o = bpy.context.active_object
        o.name = nombre + "_roca"
        for v in o.data.vertices:
            d = v.co.normalized()
            k = 1 + 0.16 * noise.noise(d * 1.7 + Vector((3, 1, 7))) + 0.07 * noise.noise(d * 4.5)
            for c in (Vector((0.6, 0.35, 0.72)), Vector((-0.75, 0.3, 0.55)), Vector((-0.2, 0.55, -0.8)), Vector((0.85, 0.3, -0.35))):
                a = d.angle(c)                          # cráteres
                if a < 0.34:
                    k += -0.1 * (1 - (a / 0.26) ** 2) if a < 0.26 else 0.035 * (1 - abs(a - 0.3) / 0.04)
            v.co = d * k
        o.data.materials.append(_roca())
        smooth(o)
        o.parent = self.root
        o.scale = (r, r, r)
        self._cara(r)
        self._fuego(r, F(dur) + 6)
        bpy.ops.object.light_add(type="POINT", location=(0, 0.3 * r, -1.3 * r))
        lz = bpy.context.active_object
        lz.name = nombre + "_luz"
        lz.data.energy, lz.data.color, lz.data.shadow_soft_size = luz, (1.0, 0.5, 0.16), r
        lz.parent = self.root

    def _cara(self, r):
        blanco, negro = _mat("met_blanco", (250, 250, 250), 0.2, 0.6), _mat("met_negro", (14, 12, 16), 0.2, 0.6)
        self.pupila, self.ceja = {}, {}
        for sx in (-1, 1):
            c = Vector((sx * 0.34 * r, 0.86 * r, 0.2 * r))
            sphere(f"{self.n}_ojo{sx}", c, (0.27 * r, 0.17 * r, 0.3 * r), blanco, self.root)
            self.pupila[sx] = sphere(f"{self.n}_pupila{sx}", c + Vector((-sx * 0.05 * r, 0.13 * r, -0.02 * r)),
                                     (0.115 * r, 0.06 * r, 0.13 * r), negro, self.root)
            self.ceja[sx] = cube(f"{self.n}_ceja{sx}", c + Vector((0, 0.12 * r, 0.33 * r)), (0.27 * r, 0.06 * r, 0.06 * r), negro,
                                 self.root, bevel=0.02 * r)
        self.p0 = {sx: p.location.copy() for sx, p in self.pupila.items()}
        self.c0 = {sx: p.location.copy() for sx, p in self.ceja.items()}
        self.boca = sphere(f"{self.n}_boca", (0, 0.93 * r, -0.36 * r), (0.3 * r, 0.09 * r, 0.12 * r), negro, self.root)

    def _fuego(self, r, f_fin):
        rng = random.Random(8)
        ms = [mat(f"fuego{i}", srgb(*c), 0.5, emit=e) for i, (c, e) in
              enumerate((((255, 60, 14), 3.0), ((255, 130, 20), 4.0), ((255, 214, 70), 5.0)))]
        for i in range(30):
            capa = i % 3
            a = rng.uniform(0, 2 * math.pi)
            d = (0.78, 0.56, 0.3)[capa] * r * rng.uniform(0.75, 1.1)
            largo = (3.0, 2.5, 1.9)[capa] * r * rng.uniform(0.7, 1.15)
            gordo = (0.42, 0.36, 0.3)[capa] * r
            bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=gordo, radius2=0.0, depth=largo)
            o = bpy.context.active_object
            o.name = f"{self.n}_llama{i}"
            o.data.transform(Matrix.Translation((0, 0, largo / 2)))
            o.data.materials.append(ms[capa])
            smooth(o)
            o.parent = self.cola
            o.location = (d * math.cos(a), d * math.sin(a), 0.15 * r)
            o.rotation_euler = (0.16 * math.sin(a), -0.16 * math.cos(a), 0)       # las puntas se juntan
            o.visible_shadow = False
            for f in range(1, f_fin + 1, 3):
                key(o, f, scale=(1, 1, rng.uniform(0.7, 1.2)))

    def mover(self, f, loc, hacia=None, giro=0.0, ladeo=0.0, s=1.0):
        """`hacia`: dirección de avance (la cola apunta al revés)."""
        key(self.root, f, location=Vector(loc), rotation_euler=(0, ladeo, giro), scale=(s, s, s))
        if hacia is not None:
            v = -Vector(hacia).normalized()
            v = Matrix.Rotation(-giro, 3, "Z") @ v
            self.cola.rotation_quaternion = v.to_track_quat("Z", "Y")
            self.cola.keyframe_insert("rotation_quaternion", frame=f)

    def cara(self, f, tipo="enfadado", mira=(0.0, 0.0)):
        """tipo: enfadado, sorpresa o mareado."""
        r = self.R
        for sx in (-1, 1):
            key(self.pupila[sx], f, location=self.p0[sx] + Vector((mira[0] * 0.09 * r, 0, mira[1] * 0.1 * r)))
            tilt, dz = {"enfadado": (0.42, -0.06), "sorpresa": (-0.25, 0.12), "mareado": (-0.4, 0.05)}[tipo]
            key(self.ceja[sx], f, rotation_euler=(0, -sx * tilt, 0), location=self.c0[sx] + Vector((0, 0, dz * r)))
        w, h = {"enfadado": (0.34, 0.1), "sorpresa": (0.17, 0.2), "mareado": (0.26, 0.07)}[tipo]
        key(self.boca, f, scale=(w * r, 0.09 * r, h * r))

    def ver(self, f0, f1=9999):
        """Solo se ve entre f0 y f1 (se manda bajo tierra: la luz también se va)."""
        for o in [self.root, *self.root.children_recursive]:
            if o.type == "EMPTY":
                continue
            for f, h in ((1, f0 > 1), (f0, False), (f1 + 1, True)):
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f)


def fogonazo(loc, f, tam=1.1, n=14, seed=1, r=0.09, vel=4.0):
    """Destello y trozos de roca que salen despedidos."""
    s = sphere(f"fogonazo{f}", loc, (0.001,) * 3, mat("fogonazo_m", srgb(255, 230, 150), 0.3, emit=14.0))
    s.visible_shadow = False
    for ff, k in ((1, 0.001), (f - 1, 0.001), (f + 1, tam), (f + 5, 0.001)):
        key(s, ff, scale=(k,) * 3)
    rng = random.Random(seed)
    m = mat("trozo_m", srgb(110, 74, 56), 0.8)
    for i in range(n):
        o = sphere(f"trozo{f}_{i}", loc, (0.001,) * 3, m, seg=8, rings=5)
        v = Vector((rng.uniform(-1, 1), rng.uniform(-0.3, 1), rng.uniform(-0.6, 1))).normalized() * vel * rng.uniform(0.5, 1.1)
        k = r * rng.uniform(0.5, 1.2)
        key(o, 1, scale=(0.001,) * 3)
        key(o, f - 1, scale=(0.001,) * 3, location=Vector(loc))
        for ff in range(f, f + 25, 4):
            t = (ff - f) / FPS
            key(o, ff, scale=(k * (1 - t * 0.6),) * 3, location=Vector(loc) + v * t - Vector((0, 0, 2.2 * t * t)),
                rotation_euler=(ff * 0.4, ff * 0.3, 0))
        key(o, f + 30, scale=(0.001,) * 3)


def fila(f0, f1):
    ps = {}
    crea = {"ney": ney, "messi": messi, "cr7": cr7, "mbappe": mbappe}
    for k, x, y in FILA:
        p = ps[k] = crea[k]()
        de_pie(p, (x, y, 0), math.pi)
        p.place((x, y, 0), math.pi, f1)
    del f0
    return ps


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """El meteorito crece sobre la grada; los cuatro miran arriba y después a la cámara."""
    t = T["gancho"]
    fq = F(t["quien"])
    ps = fila(1, F(dur) + 3)
    for i, (k, p) in enumerate(ps.items()):
        d = (0.12, 0.05, -0.05, -0.12)[i]
        p.expresion(1, "sorpresa")
        p.cabeza(1, d, -0.55)
        p.cabeza(fq - 2 + i, d, -0.55)
        p.cabeza(fq + 5 + i, 0.0, 0.0)
        p.pose(1, shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.2, -0.2))
    manos_cabeza(ps["ney"], 10)
    ps["ney"].expresion(fq + 5, "dolor")
    ps["mbappe"].expresion(fq + 5, "sorpresa")
    for k in ("messi", "cr7"):
        ps[k].expresion(fq + 5, "picaro" if k == "messi" else "enfadado")
    jarras(ps["cr7"], fq + 8)
    m = Meteorito(r=2.3, dur=dur, luz=9000)
    a, b = Vector(LEJOS), Vector((0.1, -13.0, 8.6))
    m.mover(1, a, CAIDA, ladeo=0.1)
    m.mover(F(t["estadio"]), a.lerp(b, 0.62), CAIDA, ladeo=-0.08)
    m.mover(F(dur), b, CAIDA, ladeo=0.06)
    m.cara(1, "enfadado", (0, -0.6))
    campo(brazos=0.7, botes=[(0.0, 99, 0.2)], porteria=False)
    cm = _planos(sc, [(24, [(1, *CAM0), (F(dur), (0.0, -0.2, 1.0), (0.0, -5.0, 2.65))])])
    for i, f in enumerate(range(2, F(dur) - 6, 14)):
        temblor(cm, f, 12, 0.012 + 0.004 * i, 11 + i)


def s_neymar(sc, dur):
    """Neymar cae sin que nadie lo toque y rueda hacia la cámara; el meteorito se queda parado mirándolo."""
    t = T["neymar"]
    ft = F(t["tira"])
    p = ney()
    e = _vacio("cuna")
    p.root.parent = e
    p.place((0, 0, 0), math.pi, 1)
    p.reposo(1)
    p.expresion(1, "picaro")
    p.cabeza(1, 0.0, -0.45)
    p.cabeza(ft - 4, 0.0, -0.35)
    p.cabeza(ft, 0.0, 0.1)
    key(e, 1, location=Vector((-0.2, -7.0, 0)), rotation_euler=(0, 0, 0))
    key(e, ft - 2, location=Vector((-0.2, -7.0, 0)), rotation_euler=(0, 0, 0))
    key(e, ft + 2, location=Vector((-0.55, -6.9, 0.55)), rotation_euler=(0, 0.75, 0))
    key(e, ft + 6, location=Vector((-1.05, -6.7, 0.36)), rotation_euler=(0, math.pi / 2, 0))
    fr = max(ft + 22, F(dur) - 7)                                   # acaba de rodar, de cara a la cámara, antes del corte
    vueltas = 2 if fr - ft >= 32 else 1
    key(e, fr, location=Vector((-1.05, -4.5, 0.36)), rotation_euler=(0, math.pi / 2, 0))
    p.place((0, 0, 0), math.pi, ft + 6)
    p.place((0, 0, 0), math.pi + 0.45 - 2 * vueltas * math.pi, fr)
    p.expresion(ft, "grito")
    p.expresion(ft + 10, "dolor")
    p.pose(ft, shoulders=((-2.4, 0.6), (-2.4, -0.6)), elbows=(-0.2, -0.2), hips=(0.4, -0.3), knees=(0.8, 0.5))
    p.pose(ft + 10, shoulders=((-1.0, 0.1), (-1.0, -0.1)), elbows=(-0.5, -0.5), hips=(-1.35, -0.1), knees=(1.7, 0.2))      # se agarra la rodilla
    m = Meteorito(r=0.95, dur=dur, luz=2500)
    q = Vector((0.35, -10.0, 5.1))
    fa = F(t["antes"])
    m.mover(1, q + Vector((0.6, -8, 4.5)), (-0.5, 0.4, -1), ladeo=0.1)
    m.mover(ft + 2, q + Vector((0.1, -2, 1.0)), (-0.5, 0.4, -1))
    m.mover(fa, q, (0, 0.2, -1), ladeo=0.0)
    m.mover(fa + 12, q + Vector((0, 0, 0.12)), (0, 0.1, -1), ladeo=0.16)
    m.mover(F(dur) + 3, q, (0, 0.1, -1), ladeo=0.22)
    m.cara(1, "enfadado", (0, -0.5))
    m.cara(ft + 4, "enfadado", (0, -0.6))
    m.cara(ft + 9, "sorpresa", (0, -0.9))
    campo(brazos=0.5, botes=[(t["antes"], 99, 0.12)], porteria=False)
    cm = _planos(sc, [(24, [(1, (0.35, -2.6, 1.25), (0.0, -7.0, 2.2)), (F(dur), (0.1, -0.9, 1.5), (0.0, -6.0, 2.3))])])
    temblor(cm, ft + 6, 5, 0.04, 21)


def egipto():
    """Arena con ondas, dunas altas que tapan el estadio, tres pirámides de bloques, palmeras y un camello que lo mira."""
    from . import decorado

    def sin_sombra(o):
        o.visible_shadow = False

    ar, pi = decorado.mat_arena(), decorado.mat_bloques("piramide_v")
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 122, 0.03))
    o = bpy.context.active_object
    o.name, o.scale = "arena", (300, 80, 1)
    o.data.materials.append(ar)
    for i, (x, y, b, h) in enumerate(((8.5, 126, 15, 14), (-10.5, 118, 17, 17), (0.5, 106, 9, 8.5))):
        capas = 15
        for k in range(capas):
            u = k / capas
            sin_sombra(cube(f"pir{i}_{k}", (x, y, h * (u + 0.5 / capas)), (b / 2 * (1 - u), b / 2 * (1 - u), h / capas / 2), pi))
        q = decorado.bola(f"pir_oro{i}", (x, y, h), (0.42, 0.42, 0.55), decorado._m("oro_pir", (255, 206, 70), 0.25, 0.5))
        sin_sombra(q)
    rng = random.Random(4)
    for i in range(9):                                       # dunas del fondo: más altas que la grada
        sin_sombra(decorado.bola(f"duna{i}", (-64 + 16 * i + rng.uniform(-3, 3), 92 + rng.uniform(-2, 2), -4), (19, 6, rng.uniform(21.5, 25.0)), ar, None, 32))
    for i in range(7):                                       # y otras bajas entre las pirámides
        sin_sombra(decorado.bola(f"dunita{i}", (-21 + 7 * i + rng.uniform(-2, 2), 130 + rng.uniform(-4, 4), -0.7), (6.5, 3.2, rng.uniform(1.3, 2.0)), ar, None, 24))
    q = SOL_EGIPTO
    decorado.palmera("palm1", q + Vector((3.5, -7.5, 0)), 5.4, -0.9, 1)
    decorado.palmera("palm2", q + Vector((4.6, -9.5, 0)), 4.2, 0.7, 2)
    decorado.palmera("palm3", q + Vector((-5.0, -13.0, 0)), 5.8, 0.9, 3)
    decorado.camello(q + Vector((-2.05, -7.2, 0)), 0.45, 0.95)


def s_mbappe(sc, dur):
    """Sale disparado hacia la cámara con el meteorito detrás; corte: está solo entre pirámides."""
    t = T["mbappe"]
    fc = F(t["ya"] - 0.08)
    p = mbappe()
    p.expresion(1, "grito")
    p.correr(1, fc - 1, (0.3, -8.8, 0), (-0.35, -2.2, 0), math.pi + 0.08, pasos_s=5.0, amp=1.15)
    p.place((-0.35, -2.0, 0), math.pi, fc - 1)
    q = SOL_EGIPTO
    p.correr(fc, fc + 11, tuple(q + Vector((1.9, -1.2, 0))), tuple(q), math.pi - 0.4, pasos_s=4.0, amp=1.0, frenada=0.25)
    p.place(tuple(q), math.pi, fc + 15)
    fp = F(t["pais"])
    p.reposo(fc + 16)
    p.expresion(fc + 14, "sorpresa")
    p.cabeza(fc + 16, 0.0, 0.0)
    p.cabeza(fc + 21, -0.75, -0.1)
    p.cabeza(fp, 0.7, -0.1)
    p.cabeza(fp + 8, 0.0, 0.0)
    p.pose(fp + 8, shoulders=((-0.35, 0.85), (-0.35, -0.85)), elbows=(-1.1, -1.1))
    m = Meteorito(r=1.3, dur=dur, luz=4000)
    v = Vector((-0.1, 1, -0.25))
    m.mover(1, (0.7, -14.0, 5.4), (-0.3, 0.6, -0.9), ladeo=0.1)
    m.mover(fc - 1, (0.2, -7.0, 3.6), (-0.3, 0.6, -0.9), ladeo=-0.1)
    m.mover(fc, (0, -7.5, -30), v)
    m.cara(1, "enfadado", (0, -0.4))
    egipto()
    campo(brazos=0.6, botes=[(0.0, 99, 0.2)], porteria=False)
    cm = _planos(sc, [(24, [(1, (0.5, -1.8, 0.95), (0.1, -8.0, 2.0)), (fc - 1, (0.4, 0.3, 1.0), (0.0, -5.0, 1.95))]),
                      (28, [(fc, tuple(q + Vector((-0.5, 3.9, 1.3))), tuple(q + Vector((0, 0, 1.8)))),
                            (F(dur), tuple(q + Vector((0.2, 4.7, 1.45))), tuple(q + Vector((0, 0, 1.95))))])])
    temblor(cm, 3, fc - 6, 0.03, 31)


def s_messi(sc, dur):
    """El meteorito le entra dos veces y Messi se aparta con el balón pegado al pie."""
    from .escenario import balon
    t = T["messi"]
    f1, f2 = F(t["regatea"] + 0.15), F(t["dos"] + 0.15)
    p = messi()
    b = balon((0, 0, 0), 0.19)
    Y = -5.2
    p.expresion(1, "picaro")
    pasos = ((1, 0.35), (f1 - 5, 0.35), (f1 + 1, -0.85), (f2 - 5, -0.85), (f2 + 1, 0.8), (F(dur) + 3, 0.8))
    for f, x in pasos:
        p.place((x, Y, 0), math.pi, f)
        key(b, f, location=Vector((x - 0.2, Y + 0.45, 0.19)), rotation_euler=(0, -x / 0.19, 0))
    for f, s in ((f1 - 2, -1), (f2 - 2, 1)):                 # el quiebro: se inclina y abre la pierna
        u = -0.25 if s < 0 else -0.02
        key(p.root, f, location=Vector((u, Y, 0.1)), rotation_euler=(0, 0.34 * s, math.pi))
        p.pose(f, hips=(-0.5, 0.35), knees=(0.7, 0.5), shoulders=((-0.3, 1.2), (-0.3, -1.2)), elbows=(-0.4, -0.4))
    for f in (1, f1 + 5, f2 - 7, f2 + 5):
        p.reposo(f)
    jarras(p, f2 + 10)
    p.expresion(f2 + 6, "feliz")
    p.cabeza(1, 0.0, 0.0)
    m = Meteorito(r=0.95, dur=dur, luz=2500)
    a, c, z = Vector((1.0, -17, 5.0)), Vector((0.9, -0.2, 1.3)), 1.35
    m.mover(1, a, (0, 1, -0.3), ladeo=0.1)
    m.mover(f1, (0.75, Y + 0.2, z), (0, 1, -0.2))
    m.mover(f1 + 5, c + Vector((0.5, 1.2, 0.3)), (0, 1, 0), giro=0.0)
    m.mover(f2 - 7, (-2.3, 0.6, 1.6), (0.2, -0.35, -1), giro=math.pi)
    m.mover(f2, (-1.2, Y + 0.1, z), (0.2, -0.35, -1), giro=math.pi)
    m.mover(f2 + 7, (-1.5, -9.6, 2.6), (0.2, -0.35, -1), giro=math.pi)
    m.mover(f2 + 13, (-1.3, -10.4, 3.2), (0, 0.1, -1), giro=0.0, ladeo=0.25)
    m.mover(F(dur) + 3, (-1.2, -10.4, 3.1), (0, 0.1, -1), giro=0.0, ladeo=-0.25)
    m.cara(1, "enfadado", (0, -0.3))
    m.cara(f2, "enfadado")
    m.cara(f2 + 8, "mareado", (0.6, 0.5))
    m.cara(F(dur), "mareado", (-0.6, -0.5))
    campo(brazos=0.6, botes=[(t["regatea"], 99, 0.2)], porteria=False)
    cm = _planos(sc, [(24, [(1, (-0.2, -1.0, 1.35), (0.05, Y, 1.75)), (F(dur), (0.15, -1.3, 1.4), (0.0, Y, 1.85))])])
    temblor(cm, f1, 6, 0.045, 41)
    temblor(cm, f2, 6, 0.045, 42)


def espacio_luna():
    """La Luna con cara, sobre un fondo de estrellas, lejos del estadio."""
    fondo = mat("espacio_m", srgb(12, 16, 44), 1.0, emit=0.6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=LUNA + Vector((0, -40, 0)), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object
    o.name, o.scale = "espacio", (140, 160, 1)
    o.data.materials.append(fondo)
    est = mat("estrella_m", srgb(255, 250, 230), 0.3, emit=9.0)
    rng = random.Random(9)
    for i in range(90):
        sphere(f"estrella{i}", LUNA + Vector((rng.uniform(-28, 28), -36, rng.uniform(-46, 46))), (rng.uniform(0.06, 0.2),) * 3, est, seg=8, rings=6)
    R = 6.0
    r = _vacio("luna")                                # se monta en el origen y al final se lleva a su sitio
    gris = mat("luna_m", srgb(236, 232, 214), 0.8, emit=0.35)
    sombra = mat("luna_c", srgb(196, 190, 172), 0.85, emit=0.2)
    sphere("luna_bola", (0, 0, 0), (R,) * 3, gris, r, 64, 32)
    for i, (x, z, k) in enumerate(((-3.6, 3.3, 0.9), (3.9, 2.6, 0.6), (4.1, -2.4, 0.95), (-4.2, -1.7, 0.7), (-0.3, 4.7, 0.65), (0.8, -4.7, 0.55))):
        y = math.sqrt(R * R - x * x - z * z)
        s = sphere(f"luna_crater{i}", (x, y, z), (k, k, 0.12), sombra, r)
        s.rotation_mode = "QUATERNION"
        s.rotation_quaternion = Vector((x, y, z)).to_track_quat("Z", "Y")
    blanco, negro = _mat("luna_ojo", (252, 252, 252), 0.2, 0.6), _mat("met_negro", (14, 12, 16), 0.2, 0.6)
    pup = {}
    for sx in (-1, 1):
        sphere(f"luna_ojo{sx}", (sx * 1.75, 5.35, 1.0), (1.05, 0.6, 1.25), blanco, r)
        pup[sx] = sphere(f"luna_pupila{sx}", (sx * 1.6, 5.88, 0.9), (0.45, 0.2, 0.52), negro, r)
    boca = sphere("luna_boca", (0, 5.55, -2.1), (1.3, 0.35, 0.25), negro, r)
    r.location = LUNA
    return r, pup, boca


def s_cristiano(sc, dur):
    """Salta, lo golpea con la frente y el meteorito acaba clavado en el ojo de la Luna."""
    t = T["cristiano"]
    fp, fc, fl = F(t["cabeza"] + 0.05), F(t["manda"] + 0.05), F(t["luna"] + 0.3)
    p = cr7()
    base = Vector((0, -5.6, 0))
    de_pie(p, base, math.pi)
    p.expresion(1, "enfadado")
    p.cabeza(1, 0.0, -0.4)
    fs = max(8, F(t["salta"]))
    p.cabeza(fs, 0.0, -0.45)
    salto(p, fs, fp, base, 0.95, f_fin=F(dur) + 4)
    p.cabeza(fp - 3, 0.0, -0.55)
    p.cabeza(fp + 1, 0.0, 0.25)
    p.expresion(fs, "grito")
    m = Meteorito(r=0.95, dur=dur, luz=450)          # la cara de Cristiano queda justo debajo
    z = 0.95 + FRENTE
    golpe = Vector((0.0, base.y + 0.55, z + 0.95))
    a = Vector((1.6, -13.0, 9.0))
    m.mover(1, a, CAIDA, ladeo=0.1)
    m.mover(fp, golpe, CAIDA)
    m.mover(fp + 3, golpe + Vector((0, 0.05, -0.05)), CAIDA)
    m.mover(fp + 5, golpe + Vector((-0.3, 0.0, 0.8)), (-0.9, -0.2, 1))
    m.mover(fc - 1, (-3.4, -8.0, 12.0), (-0.9, -0.2, 1), ladeo=0.6)
    m.cara(1, "enfadado", (0, -0.6))
    m.cara(fp - 1, "enfadado", (0, -0.6))
    m.cara(fp + 1, "sorpresa", (0, 0.6))
    # segundo plano: la Luna (la cola, abajo a la derecha en pantalla: no tapa la boca)
    sube = (0.8, -0.25, 0.7)
    ini, ojo = LUNA + Vector((-7.0, 24.0, -11.0)), LUNA + Vector((-1.75, 6.5, 1.0))
    m.mover(fc, ini, sube, ladeo=0.4, s=1.35)
    m.mover(fl, ojo, sube, ladeo=0.2, s=1.35)
    m.mover(fl + 3, ojo + Vector((0, -0.45, 0)), sube, ladeo=0.2, s=1.35)
    m.mover(F(dur) + 3, ojo + Vector((0, -0.45, 0)), sube, ladeo=0.1, s=1.35)
    m.cara(fl + 2, "mareado", (0.5, 0.3))
    r, pup, boca = espacio_luna()
    for f in (fc, fl - 1):
        for sx in (-1, 1):
            key(pup[sx], f, location=Vector((sx * 1.6 + 0.35, 5.88, 0.45)))
        key(boca, f, scale=(1.3, 0.35, 0.25))
    key(boca, fl + 2, scale=(0.95, 0.35, 1.15))
    key(pup[1], fl + 3, location=Vector((1.25, 5.88, 1.15)))
    for f, g in ((fl - 1, 0.0), (fl + 2, -0.13), (fl + 7, 0.05), (fl + 11, 0.0)):
        key(r, f, rotation_euler=(-abs(g) * 0.5, g, 0))
    fogonazo(golpe - Vector((0, 0, 0.85)), fp, 0.75, 14, 5)
    fogonazo(ojo + Vector((0, 0.5, -0.4)), fl, 2.2, 18, 6, r=0.28, vel=9.0)
    campo(brazos=0.6, botes=[(t["cabeza"], 99, 0.2)], porteria=False)
    cm = _planos(sc, [(24, [(1, (0.4, -1.2, 0.85), (0.0, -5.6, 2.55)), (fp, (0.1, -0.9, 1.1), (0.0, -5.6, 2.95)), (fc - 1, (-0.1, -0.7, 1.1), (0.0, -5.6, 3.3))]),
                      (28, [(fc, tuple(LUNA + Vector((1.0, 27.0, -1.0))), tuple(LUNA + Vector((0, 0, 0.4)))),
                            (F(dur), tuple(LUNA + Vector((0.0, 24.0, 0.0))), tuple(LUNA + Vector((0, 0, 0.5))))])])
    temblor(cm, fp + 1, 7, 0.06, 51)
    temblor(cm, fl + 1, 8, 0.3, 52)


def s_arbitro(sc, dur):
    """El árbitro, echando humo, pita y levanta la bandera; Cristiano no se lo cree."""
    t = T["arbitro"]
    fp, ff = F(t["pita"]), F(t["fuera"])
    a = arbitro("arb")
    ban = bandera(a, "L")
    ban.rotation_euler = (0, 0, math.pi / 2)          # la tela, de cara a la cámara
    aparecer(ban, ff - 1, 2.4)
    _alto(a, 1.78)
    c = cr7()
    pa, pc = Vector((0.36, -5.0, 0)), Vector((-0.72, -5.2, 0))
    a.place(pa, math.pi, 1)
    a.reposo(1)
    a.expresion(1, "enfadado")
    a.cabeza(1, 0.0, 0.0)
    oro = _mat("silbato", (250, 200, 40), 0.3, 0.6)
    cube("silbato", (0, -0.42, 1.77), (0.05, 0.08, 0.04), oro, a.neck, bevel=0.015)
    a.pose(fp, shoulders=((0.05, 0.12), (-0.6, -0.35)), elbows=(-0.2, -1.9), lean=0.12)
    a.pose(ff - 3, shoulders=((0.05, 0.3), (-0.6, -0.35)), elbows=(-0.2, -1.9), lean=0.0)
    a.pose(ff + 3, shoulders=((-0.1, 3.0), (0.05, -0.15)), elbows=(-0.05, -0.2), lean=-0.06)
    a.pose(ff + 6, shoulders=((-0.1, 2.85), (0.05, -0.15)), elbows=(-0.05, -0.2))
    a.place(pa, math.pi, F(dur) + 3)
    c.place(pc, math.pi + 0.1, 1)
    c.expresion(1, "feliz")
    c.pose(1, shoulders=((-0.2, 2.3), (-0.2, -2.3)), elbows=(-0.1, -0.1))
    c.pose(fp, shoulders=((-0.2, 2.2), (-0.2, -2.2)), elbows=(-0.1, -0.1))
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(fp + 2, 0.0, 0.0)
    c.cabeza(fp + 7, -0.8, 0.0)
    c.expresion(fp + 5, "sorpresa")
    c.pose(ff + 2, shoulders=((-0.6, 0.3), (-0.6, -0.3)), elbows=(-0.9, -0.9))
    c.pose(ff + 9, shoulders=((-0.4, 0.85), (-0.4, -0.85)), elbows=(-1.1, -1.1))
    c.expresion(ff + 6, "grito")
    c.cabeza(F(dur), -0.8, 0.05)
    c.place(pc, math.pi + 0.1, F(dur) + 3)
    from .decorado import vapor
    for sx in (-1, 1):                                                # echa humo por las orejas
        vapor(f"rabia{sx}", (pa.x + 0.30 * sx, pa.y, 1.62), 7, (232, 232, 240), 1.15, 0.16, 0.20, 0.75, 1.1, 6 + sx)
    campo(brazos=0.4, botes=[(t["fuera"], 99, 0.12)], porteria=False)
    cm = _planos(sc, [(28, [(1, (0.7, -1.7, 1.4), (0.2, -5.0, 1.85)), (ff - 1, (0.45, -1.5, 1.45), (0.1, -5.0, 1.95))]),
                      (28, [(ff, (0.25, -0.3, 1.4), (0.22, -5.0, 2.15)), (F(dur), (0.15, 0.0, 1.45), (0.2, -5.0, 2.2))])])
    temblor(cm, fp, 5, 0.02, 61)


def s_cierre(sc, dur):
    """Los cuatro miran a la cámara; vuelve a caer otro y levantan la cabeza: enlaza con el gancho."""
    t = T["cierre"]
    ft = F(t["ti"] + 0.35)
    ps = fila(1, F(dur) + 3)
    caras = {"ney": "feliz", "messi": "feliz", "cr7": "picaro", "mbappe": "feliz"}
    for i, (k, p) in enumerate(ps.items()):
        d = (0.12, 0.05, -0.05, -0.12)[i]
        p.expresion(1, caras[k])
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(ft - 2 + i, 0.0, 0.0)
        p.cabeza(ft + 6 + i, d, -0.55)
        p.expresion(ft + 4 + i, "sorpresa")
        p.pose(ft + 8, shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.2, -0.2))
        p.pose(ft - 2, shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.2, -0.2))
    for f in (5, F(t["ti"]) + 4):
        ps["messi"].pose(f, shoulders=((0.05, 0.2), (-1.35, -0.1)), elbows=(-0.2, -0.1))      # señalan a la cámara
        jarras(ps["cr7"], f)
        ps["mbappe"].pose(f, shoulders=((-1.35, 0.1), (0.05, -0.2)), elbows=(-0.1, -0.2))
        jarras(ps["ney"], f)
    m = Meteorito(r=2.3, dur=dur, luz=9000)
    b = Vector(LEJOS)
    v = Vector((0.1, -13.0, 8.6)) - b
    m.mover(1, b - v * 4, CAIDA)
    m.mover(ft - 4, b - v * 3.4, CAIDA)
    m.mover(F(dur), b, CAIDA, ladeo=0.1)
    m.cara(1, "enfadado", (0, -0.6))
    campo(brazos=0.5, botes=[(0.4, 99, 0.16)], porteria=False)
    _planos(sc, [(24, [(1, (-0.2, -1.0, 1.1), (0.0, -5.0, 2.15)), (ft, (0.05, -0.8, 1.05), (0.0, -5.0, 2.25)), (F(dur), *CAM0)])])


ESCENAS = {"gancho": s_gancho, "neymar": s_neymar, "mbappe": s_mbappe, "messi": s_messi, "cristiano": s_cristiano,
           "arbitro": s_arbitro, "cierre": s_cierre}
TOMAS = {"gancho": [(1.45, 9.0, "bajo", None)], "cierre": []}          # el meteorito, siempre a la vista
ROTULOS = {
    "gancho": [("¿QUIÉN LO PARA?", "amarillo", T["gancho"]["quien"], None)],
    "neymar": [("¡PISCINAZO!", "amarillo", T["neymar"]["antes"], None)],
    "mbappe": [("EGIPTO", "amarillo", T["mbappe"]["ya"] + 0.1, None)],
    "messi": [("UNO", "blanco", T["messi"]["regatea"], T["messi"]["dos"] - 0.12), ("¡Y DOS!", "amarillo", T["messi"]["dos"], None)],
    "cristiano": [("¡DE CABEZA!", "blanco", T["cristiano"]["cabeza"], T["cristiano"]["manda"] - 0.15),
                  ("¡A LA LUNA!", "amarillo", T["cristiano"]["luna"], None)],
    "arbitro": [("FUERA DE JUEGO", "rojo", T["arbitro"]["fuera"], None)],
    "cierre": [("¿QUIÉN?", "amarillo", 0.15, None)],
}


def main():
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], 24)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    _set_out(os.path.join(out, "tex_" + name))
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (540, 960)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False,
              hierba_en=((0, -5.5), (11, 11)) if name == "mbappe" else None)     # si no, sale entre las pirámides
    d = f"{out}/x_3d_{name}"
    if only:
        for fr in only:
            sc.frame_set(fr)
            sc.render.filepath = f"{d}/s_{fr:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = d + "/f_"
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
