"""Fondos vivos: estadio cerrado con dos anillos de público que salta por su cuenta, banderas, vallas LED, techo con focos,
césped a franjas y cielos por ambiente (día, tarde, noche, rosa, tormenta, retro).

El público va por instancias (geometry nodes): cada aficionado bota, se inclina y sube los brazos con su propio desfase sin una
sola clave de animación. Montarlo cuesta menos de un segundo; el de antes, 25.

    fondos.publico(cols, asientos, brazos, botes)   # lo llama video_temblor.publico(): los guiones no cambian
    fondos.final(sc, fps, n)                        # lo llama pulido.finalizar(): cielo, césped, bruma y luz del ambiente

El ambiente se elige por módulo (AMBIENTES) o en el propio guion: AMBIENTE = "noche", o AMBIENTE = {"gancho": "tarde", "": "dia"}.
B3D_FONDOS=0 vuelve al estadio de antes."""
from __future__ import annotations

import math
import os
import random
import sys
import zlib

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from .core import srgb

# contorno del campo por dentro de las vallas (rectángulo de esquinas redondeadas)
X0, Y0, Y1, R0 = 32.0, -17.0, 36.0, 14.0
FILAS, FILAS2 = 9, 8


def activo():
    return os.environ.get("B3D_FONDOS", "1") != "0"


# ------------------------------------------------------------------ ambientes
#   cielo: colores del horizonte al cénit; nubes: (luz, sombra, cantidad 0-1); sol: (color, energía); mundo: luz de relleno;
#   clave: (color, energía) de la luz pegada a la cámara; contra: dos contraluces (color, energía); led: brillo de vallas y focos
AMBIENTES = {
    "dia": dict(cielo=((206, 236, 255), (126, 200, 252), (58, 140, 236), (24, 84, 196)), nubes=((255, 255, 255), (176, 204, 236), 0.52),
                sol=((255, 240, 214), 4.6), mundo=((168, 206, 250), 0.62), clave=((255, 238, 220), 1.15),
                contra=(((190, 222, 255), 3.4), ((255, 226, 180), 2.6)), bruma=((168, 210, 250), 0.34), led=1.5, focos=2.0, publico=1.0),
    "tarde": dict(cielo=((255, 214, 140), (255, 150, 98), (206, 96, 152), (70, 62, 156)), nubes=((255, 206, 168), (178, 84, 132), 0.56),
                  sol=((255, 224, 184), 4.4), mundo=((206, 178, 226), 0.60), clave=((255, 236, 218), 1.2),
                  contra=(((255, 150, 96), 5.0), ((255, 122, 176), 3.4)), bruma=((255, 160, 150), 0.30), led=1.9, focos=6.0, publico=1.0),
    "noche": dict(cielo=((92, 84, 190), (44, 42, 126), (20, 20, 74), (8, 8, 36)), nubes=((92, 82, 170), (28, 26, 82), 0.40), estrellas=1.0,
                  sol=((236, 240, 255), 4.8), mundo=((132, 140, 226), 0.78), clave=((255, 240, 226), 2.3), relleno=1.5,
                  contra=(((130, 200, 255), 9.0), ((255, 130, 214), 6.0)), bruma=((70, 62, 170), 0.46), led=2.6, focos=16.0, publico=0.95, techo=1),
    "rosa": dict(cielo=((255, 214, 206), (255, 158, 190), (166, 122, 226), (74, 84, 190)), nubes=((255, 236, 236), (222, 132, 196), 0.58),
                 sol=((255, 222, 206), 4.2), mundo=((220, 176, 232), 0.60), clave=((255, 234, 226), 1.2),
                 contra=(((255, 160, 214), 4.6), ((150, 200, 255), 3.8)), bruma=((248, 176, 214), 0.30), led=1.8, focos=5.0, publico=0.95),
    "tormenta": dict(cielo=((150, 158, 196), (92, 98, 146), (52, 54, 98), (30, 30, 62)), nubes=((150, 154, 190), (46, 46, 84), 0.72),
                     sol=((206, 216, 255), 3.2), mundo=((130, 140, 196), 0.55), clave=((246, 240, 255), 1.3),
                     contra=(((150, 190, 255), 6.0), ((180, 160, 255), 3.6)), bruma=((98, 104, 156), 0.52), led=2.2, focos=9.0, publico=0.85, techo=1),
    "retro": dict(cielo=((255, 232, 176), (240, 206, 150), (146, 184, 180), (86, 132, 160)), nubes=((255, 246, 220), (206, 176, 138), 0.55),
                  sol=((255, 214, 150), 4.6), mundo=((226, 206, 170), 0.58), clave=((255, 230, 200), 1.15),
                  contra=(((255, 200, 130), 4.0), ((214, 226, 236), 2.4)), bruma=((236, 208, 160), 0.36), led=0.0, focos=2.0, publico=0.92),
}

POR_MODULO = {
    "video_once": {"gancho": "noche", "": "noche"},
    "video_dosmetros": {"": "tarde"},
    "video_ochenta": {"": "rosa"},
    "video_caida": {"": "dia"},
    "video_noventa": {"": "retro"},
    "video_nacer": {"": "tarde"},
    "video_elementos": {"gancho": "tormenta", "hielo": "noche", "fuego": "tarde", "choque": "tormenta", "lluvia": "tormenta", "": "rosa"},
    "video_guantes_delanteros": {"kane": "noche", "falta": "noche", "giroud": "tarde", "semana": "tarde", "pele": "retro", "": "dia"},
    "video_robots": {"cristiano": "tarde", "paradas": "tarde", "esquina": "tarde", "": "noche"},
    "video_olimpicos": {"neymar": "rosa", "mundial": "retro", "rey": "noche", "": "dia"},
    "video_leyendas": {"gancho": "rosa", "neymar": "dia", "messi": "rosa", "juntos": "noche", "": "tarde"},
    "video_cabeza": {"final": "noche", "cristiano": "tarde", "klose": "rosa", "cierre": "tarde", "": "dia"},
    "video_vecinos": {"vecina": "tarde", "noche": "noche", "cierre": "noche", "": "dia"},
    "video_dieces": {"diez": "tarde", "guarda": "retro", "bus": "noche", "cierre": "rosa", "": "dia"},
    "video_airlines": {"embarque": "tarde", "genova": "noche", "larguero": "noche", "madrid": "rosa", "cierre": "tarde", "": "dia"},
    "video_barca": {"cancelado": "tarde", "goles": "noche", "banda": "tarde", "cierre": "rosa", "": "dia"},
    "video_madrid": {"oferta": "tarde", "falta": "noche", "goles": "rosa", "cierre": "noche", "": "dia"},
    "video_neymar": {"partidos": "tormenta", "goles": "noche", "rodar": "tarde", "cierre": "rosa", "": "dia"},
    "video_argentino": {"asado": "tarde", "penalti": "noche", "goles": "dia", "copa": "rosa", "cierre": "tarde", "": "dia"},
    "video_cr7portero": {"salto": "tarde", "penalti": "noche", "corner": "rosa", "cierre": "tarde", "": "dia"},
    "video_mexicano": {"muro": "tarde", "culpable": "retro", "salsa": "noche", "adios": "tarde", "cierre": "rosa", "": "dia"},
    "video_roma": {"harpastum": "retro", "messi": "tarde", "cristiano": "tarde", "": "dia"},
    "video_pruebas": {"gancho": "noche", "cabeza": "tarde", "lejos": "rosa", "falta": "noche", "": "dia"},
    "video_up151": {"penaltis": "noche", "quita": "noche", "cierre": "rosa", "": "tarde"},
}


# segunda afición: media grada para cada equipo
AFICION = {
    "video_once": [(206, 28, 40), (0, 120, 70), (206, 28, 40), (250, 206, 60), (206, 28, 40), (250, 250, 252)],
    "video_ochenta": [(206, 28, 40), (0, 120, 70), (206, 28, 40), (250, 206, 60), (206, 28, 40), (250, 250, 252)],
    "video_elementos": [(206, 28, 40), (0, 120, 70), (206, 28, 40), (250, 206, 60), (206, 28, 40), (250, 250, 252)],
}


def _modulo():
    m = sys.modules.get("__main__")
    sp = getattr(m, "__spec__", None)
    return m, (sp.name.rsplit(".", 1)[-1] if sp else "")


def _escena():
    ar = [a for a in sys.argv[1:] if not a.startswith("--")]
    return ar[1] if len(ar) > 1 else ""


def ambiente():
    """Nombre del ambiente de esta escena: B3D_AMBIENTE, AMBIENTE del guion, POR_MODULO o «dia»."""
    m, nombre = _modulo()
    a = os.environ.get("B3D_AMBIENTE") or getattr(m, "AMBIENTE", None) or POR_MODULO.get(nombre, "dia")
    if isinstance(a, dict):
        a = a.get(_escena(), a.get("", "dia"))
    return a if a in AMBIENTES else "dia"


# ------------------------------------------------------------------ nodos con menos letra
class Nodos:
    """Atajos para montar grafos de nodos (geometría o materiales) sin una línea por enlace."""

    def __init__(self, ng):
        self.ng, self.x = ng, 0

    def n(self, tipo, *ins, **props):
        nd = self.ng.nodes.new(tipo)
        nd.location = (self.x, 0)
        self.x += 180
        for k, v in props.items():
            setattr(nd, k, v)
        for i, v in enumerate(ins):
            self.pon(nd, i, v)
        return nd

    def pon(self, nd, clave, v):
        if v is None:
            return
        s = nd.inputs[clave]
        if isinstance(v, bpy.types.NodeSocket):
            self.ng.links.new(v, s)
        else:
            s.default_value = v

    def m(self, op, *a, tope=False):
        nd = self.n("ShaderNodeMath", *a, operation=op)
        nd.use_clamp = tope
        return nd.outputs[0]

    def v(self, op, *a):
        nd = self.n("ShaderNodeVectorMath", *a, operation=op)
        return nd.outputs["Value"] if op in ("LENGTH", "DOT_PRODUCT", "DISTANCE") else nd.outputs["Vector"]

    def xyz(self, x=0.0, y=0.0, z=0.0):
        return self.n("ShaderNodeCombineXYZ", x, y, z).outputs[0]

    def sep(self, v):
        return self.n("ShaderNodeSeparateXYZ", v).outputs

    def rampa(self, fac, puntos, modo="LINEAR"):
        nd = self.n("ShaderNodeValToRGB", fac)
        cr = nd.color_ramp
        cr.interpolation = modo
        while len(cr.elements) < len(puntos):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, puntos):
            e.position = p
        for e, (p, c) in zip(cr.elements, puntos):
            e.color = (*c, 1) if len(c) == 3 else c
        return nd.outputs[0]

    def suave(self, x, a, b):
        """0 por debajo de a, 1 por encima de b, con curva suave."""
        nd = self.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.pon(nd, "Value", x)
        k_min, k_max = nd.inputs["From Min"], nd.inputs["From Max"]
        for q, v in ((k_min, a), (k_max, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.ng.links.new(v, q)
            else:
                q.default_value = v
        return nd.outputs[0]

    def mezcla(self, fac, a, b, modo="MIX"):
        nd = self.n("ShaderNodeMix", data_type="RGBA", blend_type=modo)
        self.pon(nd, 0, fac)
        for i, c in ((6, a), (7, b)):
            self.pon(nd, i, (*c, 1) if isinstance(c, tuple) and len(c) == 3 else c)
        return nd.outputs[2]

    def attr(self, nombre, tipo="FLOAT"):
        nd = self.n("GeometryNodeInputNamedAttribute", data_type=tipo)
        nd.inputs["Name"].default_value = nombre
        return nd.outputs["Attribute"]


def _geo(nombre):
    ng = bpy.data.node_groups.new(nombre, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    k = Nodos(ng)
    return k, k.n("NodeGroupInput").outputs[0], ng.nodes.new("NodeGroupOutput")


def _pon_geo(o, k):
    md = o.modifiers.new("vivo", "NODES")
    md.node_group = k.ng
    return md


def _col(c):
    return tuple(srgb(*c))


def _lineal(o):
    """Curvas rectas y que siguen más allá de la última clave."""
    from .core import all_fcurves
    for fc in all_fcurves(o):
        fc.extrapolation = "LINEAR"
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def _atributo(me, nombre, vals, tipo="FLOAT", dominio="POINT"):
    a = me.attributes.new(nombre, tipo, dominio)
    vals = np.asarray(vals)
    a.data.foreach_set({"FLOAT": "value", "INT": "value", "FLOAT_VECTOR": "vector", "FLOAT_COLOR": "color", "FLOAT2": "vector"}[tipo], vals.ravel().astype(np.int32 if tipo == "INT" else np.float32))


def _objeto(nombre, me, col=None):
    o = bpy.data.objects.new(nombre, me)
    (col or bpy.context.scene.collection).objects.link(o)
    return o


# ------------------------------------------------------------------ materiales de fondo (con bruma)
def _material(nombre, monta, bruma=True):
    """monta(k) devuelve (color, rugosidad, emisión o None). El fondo se funde un poco con el horizonte según la distancia."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    k = Nodos(nt)
    col, rug, emi = monta(k)
    b = k.n("ShaderNodeBsdfPrincipled")
    k.pon(b, "Base Color", (*col, 1) if isinstance(col, tuple) else col)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Specular IOR Level"].default_value = 0.3
    if emi is not None:
        k.pon(b, "Emission Color", (*emi[0], 1) if isinstance(emi[0], tuple) else emi[0])
        k.pon(b, "Emission Strength", emi[1])
    sal = b.outputs[0]
    if bruma:
        c, cuanto = AMBIENTES[ambiente()]["bruma"]
        d = k.n("ShaderNodeCameraData").outputs["View Distance"]
        vista = k.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
        f = k.m("MULTIPLY", k.m("MULTIPLY", k.suave(d, 9.0, 62.0), cuanto), vista)
        e = k.n("ShaderNodeEmission", (*_col(c), 1), 0.9).outputs[0]
        sal = k.n("ShaderNodeMixShader", f, sal, e).outputs[0]
    k.n("ShaderNodeOutputMaterial", sal)
    m["vinilo"] = m["pulido"] = m["fondo"] = True
    m.use_backface_culling = False
    return m


def _al_azar(k, por=1.0):
    r = k.n("ShaderNodeObjectInfo").outputs["Random"]
    return r if por == 1.0 else k.m("FRACT", k.m("MULTIPLY", r, por))


# ------------------------------------------------------------------ aficionados
def _bola(bm, c, s, mi, rot=None, u=12, v=8):
    ret = bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    c, s = Vector(c), Vector(s)
    for x in ret["verts"]:
        p = Vector((x.co.x * s.x, x.co.y * s.y, x.co.z * s.z))
        x.co = c + (rot @ p if rot is not None else p)
    for f in {f for x in ret["verts"] for f in x.link_faces}:
        f.material_index, f.smooth = mi, True


def _aficionado(variante, pose, mats):
    """variante 0 pelo corto, 1 melena, 2 gorra, 3 gorro y bufanda. pose 0 (brazos abajo) a 5 (arriba del todo). Mira hacia +y."""
    bm = bmesh.new()
    CAM, PIEL, PELO, BLANCO, NEGRO, EXTRA = range(6)
    _bola(bm, (0, 0, 0.5), (0.27, 0.2, 0.46), CAM)
    _bola(bm, (0, 0.01, 1.12), (0.27, 0.255, 0.26), PIEL, u=16, v=10)
    if variante == 0:
        _bola(bm, (0, -0.045, 1.21), (0.285, 0.255, 0.22), PELO)
    elif variante == 1:
        _bola(bm, (0, -0.05, 1.2), (0.295, 0.26, 0.24), PELO)
        for s in (-1, 1):
            _bola(bm, (0.22 * s, -0.08, 0.98), (0.1, 0.13, 0.26), PELO)
    else:
        _bola(bm, (0, -0.03, 1.22), (0.29, 0.272, 0.2), EXTRA)
        if variante == 2:
            _bola(bm, (0, 0.25, 1.23), (0.18, 0.15, 0.022), EXTRA)
        else:
            _bola(bm, (0, -0.03, 1.45), (0.075, 0.075, 0.075), BLANCO)
            _bola(bm, (0, 0.02, 0.88), (0.23, 0.215, 0.075), EXTRA)
            _bola(bm, (0.1, 0.2, 0.7), (0.06, 0.03, 0.18), EXTRA)
    for s in (-1, 1):
        _bola(bm, (0.098 * s, 0.205, 1.16), (0.078, 0.06, 0.088), BLANCO, u=10, v=7)
        _bola(bm, (0.09 * s, 0.258, 1.155), (0.036, 0.02, 0.044), NEGRO, u=8, v=6)
    _bola(bm, (0, 0.235, 1.005), (0.085, 0.04, 0.022 + 0.011 * pose), NEGRO, u=10, v=6)          # cuanto más arriba, más grita
    a = math.radians(-72 + 29 * pose)
    for s in (-1, 1):
        h = Vector((0.23 * s, 0.02, 0.8))
        d = Vector((math.cos(a) * s * 0.75, 0.32 * math.cos(a * 0.7), math.sin(a))).normalized()
        q = d.to_track_quat("Z", "Y").to_matrix()
        _bola(bm, h + d * 0.2, (0.075, 0.075, 0.25), CAM, q, 8, 6)
        _bola(bm, h + d * 0.45, (0.078, 0.078, 0.085), PIEL, q, 8, 6)
    me = bpy.data.meshes.new(f"fan_{variante}{pose}")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    return me


def _materiales_fans(cols, cols2=None):
    amb = AMBIENTES[ambiente()]
    luz = amb["publico"]

    def camiseta(k):
        n = len(cols)
        a = k.rampa(_al_azar(k), [(i / n, _col(c)) for i, c in enumerate(cols)], "CONSTANT")
        if cols2:                                                     # media grada de cada equipo
            b = k.rampa(_al_azar(k), [(i / len(cols2), _col(c)) for i, c in enumerate(cols2)], "CONSTANT")
            at = k.n("ShaderNodeAttribute", attribute_name="bando", attribute_type="INSTANCER")
            a = k.mezcla(at.outputs["Fac"], a, b)
        return k.mezcla(1.0, a, (luz * 0.86,) * 3, "MULTIPLY"), 0.55, None

    def piel(k):
        return k.mezcla(1.0, k.rampa(_al_azar(k, 7.31), [(0.0, _col((120, 76, 50))), (0.35, _col((206, 150, 112))), (1.0, _col((246, 200, 168)))]), (luz,) * 3, "MULTIPLY"), 0.6, None

    def pelo(k):
        return k.rampa(_al_azar(k, 13.7), [(0.0, _col((30, 24, 24))), (0.4, _col((74, 46, 30))), (0.75, _col((206, 160, 84))), (0.9, _col((190, 84, 40)))], "CONSTANT"), 0.5, None

    def extra(k):
        cc = [c for c in cols if sum(c) < 740] or list(cols)
        a = k.rampa(_al_azar(k, 3.9), [(i / len(cc), _col(c)) for i, c in enumerate(cc)], "CONSTANT")
        if cols2:
            dd = [c for c in cols2 if sum(c) < 740] or list(cols2)
            b = k.rampa(_al_azar(k, 3.9), [(i / len(dd), _col(c)) for i, c in enumerate(dd)], "CONSTANT")
            a = k.mezcla(k.n("ShaderNodeAttribute", attribute_name="bando", attribute_type="INSTANCER").outputs["Fac"], a, b)
        return a, 0.6, None

    return [_material("fo_cam", camiseta), _material("fo_skin", piel), _material("fo_hair", pelo),
            _material("fo_ojo", lambda k: ((0.82 * luz,) * 3, 0.3, None)), _material("fo_negro", lambda k: ((0.012,) * 3, 0.4, None)), _material("fo_extra", extra)]


# ------------------------------------------------------------------ contorno y gradas
def _contorno(d, s=None, paso=None):
    """Puntos del contorno desplazado d metros hacia fuera. Devuelve x, y, nx, ny (normal hacia fuera) y s0 (arco medido en el borde del campo)."""
    lx, ly = 2 * (X0 - R0), (Y1 - Y0) - 2 * R0
    cy = (Y0 + Y1) / 2
    q = math.pi / 2
    tramos = []                                                       # (longitud a d, longitud a 0, tipo, datos)
    for i, l in enumerate((lx, ly, lx, ly)):
        tramos += [(l, l, "r", i), ((R0 + d) * q, R0 * q, "c", i)]
    L = sum(t[0] for t in tramos)
    if s is None:
        k = max(8, int(L / paso))
        s = (np.arange(k) + 0.5) * L / k
    s = np.asarray(s, dtype=float) % L
    x, y, nx, ny, s0 = (np.zeros(len(s)) for _ in range(5))
    a = a0 = 0.0
    for l, l0, tipo, i in tramos:
        m = (s >= a) & (s < a + l + 1e-9)
        u = s[m] - a
        ang = -math.pi / 2 + i * q                                    # normal del lado i: abajo, derecha, arriba, izquierda
        n = np.array([math.cos(ang), math.sin(ang)])
        t = np.array([-n[1], n[0]])
        medio = ly / 2 if i % 2 == 0 else lx / 2
        largo = lx if i % 2 == 0 else ly
        if tipo == "r":
            b = n * (medio + R0 + d)
            x[m], y[m] = b[0] + t[0] * (u - largo / 2), b[1] + t[1] * (u - largo / 2)
            nx[m], ny[m] = n
            s0[m] = a0 + u
        else:
            c = n * medio + t * largo / 2
            g = ang + u / (R0 + d)
            nx[m], ny[m] = np.cos(g), np.sin(g)
            x[m], y[m] = c[0] + nx[m] * (R0 + d), c[1] + ny[m] * (R0 + d)
            s0[m] = a0 + u * R0 / (R0 + d)
        a += l
        a0 += l0
    return x, y + cy, nx, ny, s0, L


def _barrido(nombre, perfil, mats, col=None, paso=2.0):
    """Superficie que recorre el contorno: perfil [(d, z, material del tramo que empieza aquí)]. UV = (arco, distancia sobre el perfil)."""
    ang = _contorno(0.0, paso=paso)[4]
    L0 = _contorno(0.0, paso=1.0)[5]
    s0 = np.unique(np.concatenate([np.arange(0, L0, paso), [L0]]))[:-1]
    M = len(s0)
    vs, us = [], []
    for d, z, _ in perfil:
        x, y, *_r = _contorno(d, s=_a_desplazado(s0, d))
        vs.append(np.stack([x, y, np.full(M, z)], axis=1))
    V = np.concatenate(vs)
    P = len(perfil)
    caras, mi, uv = [], [], []
    largo = np.concatenate([[0], np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(perfil, perfil[1:])])])
    for p in range(P - 1):
        if perfil[p][2] is None:
            continue
        for i in range(M):
            j = (i + 1) % M
            caras.append((p * M + i, p * M + j, (p + 1) * M + j, (p + 1) * M + i))
            mi.append(perfil[p][2])
            a, b = s0[i], s0[j] if j else L0
            uv += [(a, largo[p]), (b, largo[p]), (b, largo[p + 1]), (a, largo[p + 1])]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(V.tolist(), [], caras)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(mi, dtype=np.int32))
    lay = me.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", np.array(uv, dtype=np.float32).ravel())
    me.update()
    return _objeto(nombre, me, col)


def _a_desplazado(s0, d):
    """Pasa de arco medido en el borde del campo a arco medido en el contorno desplazado d."""
    lx, ly, q = 2 * (X0 - R0), (Y1 - Y0) - 2 * R0, math.pi / 2
    a = b = 0.0
    out = np.zeros(len(s0))
    for l in (lx, ly, lx, ly):
        for l0, l1 in ((l, l), (R0 * q, (R0 + d) * q)):
            m = (s0 >= a - 1e-9) & (s0 < a + l0 - 1e-9)
            out[m] = b + (s0[m] - a) * l1 / l0
            a += l0
            b += l1
    return out


def _fila(r, anillo):
    """(distancia, altura) del suelo de la fila r de cada anillo."""
    return (0.55 + 0.92 * r, 1.2 + 0.5 * r) if anillo == 0 else (8.3 + 0.86 * r, 8.0 + 0.64 * r)


def _puntos_publico(ocupacion, semilla, bandos):
    rng = np.random.default_rng(semilla)
    sal = []
    for anillo, filas in ((0, FILAS), (1, FILAS2)):
        for r in range(filas):
            d, z = _fila(r, anillo)
            x, y, nx, ny, s0, _ = _contorno(d, paso=0.60)
            v = (rng.random(len(x)) < ocupacion) & ((s0 + 4.0) % 12.0 > 0.9)      # pasillos cada doce metros
            k = int(v.sum())
            x, y, nx, ny, s0 = (q[v] for q in (x, y, nx, ny, s0))
            x, y = x + rng.normal(0, 0.05, k), y + rng.normal(0, 0.04, k)
            sal.append(np.stack([x, y, np.full(k, z - 0.12), np.arctan2(-ny, -nx) - math.pi / 2 + rng.normal(0, 0.16, k), rng.random(k), rng.uniform(0.9, 1.1, k),
                                 np.arctan2(y - (Y0 + Y1) / 2, x) / (2 * math.pi), rng.random(k)], axis=1))
    P = np.concatenate(sal)
    me = bpy.data.meshes.new("publico_puntos")
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P[:, :3].astype(np.float32).ravel())
    for i, nm in ((3, "giro"), (4, "fase"), (5, "tam"), (6, "ola"), (7, "gana")):
        _atributo(me, nm, P[:, i])
    _atributo(me, "bando", (P[:, 0] < 0).astype(float) if bandos else np.zeros(len(P)))
    me.update()
    return me


def _anima_publico(o, coleccion, brazos, botes, ola):
    """Cada aficionado bota a su aire; la «ola» recorre el estadio y los botes de la escena levantan a todos."""
    k, geo, sal = _geo("publico_vivo")
    t = k.n("GeometryNodeInputSceneTime").outputs["Seconds"]
    fase, gana, giro, tam, vuelta = (k.attr(a) for a in ("fase", "gana", "giro", "tam", "ola"))
    anima = min(1.0, 0.16 + 0.42 * brazos)                            # fracción que salta y levanta los brazos
    salta = k.m("LESS_THAN", gana, anima)
    env = 0.0
    for t0, t1, alto in botes:
        e = k.m("MULTIPLY", k.suave(t, t0 - 0.05, t0 + 0.25), k.m("SUBTRACT", 1.0, k.suave(t, t1 - 0.3, t1)))
        env = k.m("MAXIMUM", env, k.m("MULTIPLY", e, min(1.0, alto / 0.22)))
    fuerza = k.m("MAXIMUM", k.m("MULTIPLY", salta, 0.62 + 0.2 * min(1.0, brazos)), env)
    per = k.m("ADD", 0.40, k.m("MULTIPLY", fase, 0.16))
    bote = k.m("ABSOLUTE", k.m("SINE", k.m("MULTIPLY", k.m("ADD", k.m("DIVIDE", t, per), k.m("MULTIPLY", fase, 9.0)), math.pi)))
    if ola:
        paso = k.m("FRACT", k.m("SUBTRACT", k.m("MULTIPLY", vuelta, 1.0), k.m("MULTIPLY", t, ola)))      # vueltas por segundo
        cresta = k.m("SUBTRACT", 1.0, k.suave(k.m("ABSOLUTE", k.m("SUBTRACT", paso, 0.5)), 0.005, 0.05))
    else:
        cresta = 0.0
    z = k.m("ADD", k.m("MULTIPLY", k.m("MULTIPLY", bote, fuerza), 0.24), k.m("MULTIPLY", cresta, 0.34))
    lado = k.m("SINE", k.m("MULTIPLY", k.m("ADD", k.m("MULTIPLY", t, 0.75), fase), 2 * math.pi))
    incl = k.m("MULTIPLY", lado, 0.09)
    cabeceo = k.m("MULTIPLY", k.m("COSINE", k.m("MULTIPLY", k.m("ADD", k.m("MULTIPLY", t, 1.3), k.m("MULTIPLY", fase, 5.0)), 2 * math.pi)), 0.05)
    # brazos: 0 abajo … 5 arriba. Los animados los agitan; el resto aplaude o mira
    agita = k.m("ADD", 3.9, k.m("MULTIPLY", k.m("SINE", k.m("MULTIPLY", k.m("ADD", k.m("DIVIDE", t, per), k.m("MULTIPLY", fase, 5.0)), 2 * math.pi)), 1.1))
    quieto = k.m("ADD", 0.7, k.m("MULTIPLY", lado, 0.7))
    pose = k.n("ShaderNodeMix", data_type="FLOAT")
    k.pon(pose, 0, k.m("MAXIMUM", salta, k.m("GREATER_THAN", env, 0.35)) if botes else salta)
    k.pon(pose, 2, quieto)
    k.pon(pose, 3, agita)
    pose = k.m("MAXIMUM", pose.outputs[0], k.m("MULTIPLY", cresta, 5.0))
    pose = k.m("MINIMUM", 5.0, k.m("MAXIMUM", 0.0, k.m("ROUND", pose)))
    var = k.m("FLOOR", k.m("MULTIPLY", k.m("FRACT", k.m("MULTIPLY", fase, 17.3)), 3.999))
    indice = k.m("ADD", k.m("MULTIPLY", var, 6.0), pose)
    geo = k.n("GeometryNodeSetPosition")
    ent = next(n for n in k.ng.nodes if n.type == "GROUP_INPUT")
    k.pon(geo, "Geometry", ent.outputs[0])
    k.pon(geo, "Offset", k.xyz(0.0, 0.0, z))
    ci = k.n("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = coleccion
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    ip = k.n("GeometryNodeInstanceOnPoints")
    k.pon(ip, "Points", geo.outputs[0])
    k.pon(ip, "Instance", ci.outputs[0])
    ip.inputs["Pick Instance"].default_value = True
    k.pon(ip, "Instance Index", indice)
    k.pon(ip, "Rotation", k.xyz(cabeceo, incl, giro))
    k.pon(ip, "Scale", k.xyz(tam, tam, tam))
    k.pon(sal, 0, ip.outputs[0])
    return _pon_geo(o, k)


# ------------------------------------------------------------------ vallas LED, techo, focos y banderas
def _fuente(px):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/opentype/inter/Inter-Black.otf", "C:/Windows/Fonts/ariblk.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default(px)


def _tira_led(textos, h=128):
    """Imagen que se repite: bloques de color con texto propio (nada de marcas). Devuelve la imagen y su largo en altos."""
    from PIL import Image, ImageDraw
    f = _fuente(int(h * 0.74))
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    anchos = [d.textlength(t, font=f) for t, _, _ in textos]
    libre = h * 1.1
    w = int(sum(anchos) + libre * len(textos))
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 0.0
    for (t, bg, fg), a in zip(textos, anchos):
        d.rectangle((int(x), 0, int(x + a + libre), h), fill=bg)
        d.text((x + libre / 2, h * 0.5), t, font=f, fill=fg, anchor="lm")
        x += a + libre
    carpeta = os.path.join(os.environ.get("TMPDIR") or ("/tmp" if os.path.isdir("/tmp") else os.environ.get("TEMP", ".")), f"led_{os.getpid()}_{zlib.crc32(repr(textos).encode())}.png")
    im.save(carpeta)
    img = bpy.data.images.load(carpeta)
    img.pack()
    os.remove(carpeta)
    return img, w / h


def _mat_led(nombre, img, largo, alto, v0, vel, brillo):
    """El texto corre por la valla: vel en metros por segundo."""
    def monta(k):
        uv = k.sep(k.n("ShaderNodeUVMap").outputs[0])
        nd = k.n("ShaderNodeValue")
        nd.name = "corre"
        u = k.m("DIVIDE", k.m("SUBTRACT", nd.outputs[0], uv[0]), largo)      # visto desde el campo, el arco crece hacia la izquierda
        v = k.m("DIVIDE", k.m("SUBTRACT", uv[1], v0), alto)
        tx = k.n("ShaderNodeTexImage", k.xyz(u, v, 0.0), image=img)
        # puntos de la pantalla: solo se notan de cerca
        return k.mezcla(1.0, tx.outputs["Color"], (0.25,) * 3, "MULTIPLY"), 0.35, (tx.outputs["Color"], brillo)
    m = _material(nombre, monta, bruma=False)
    nt = m.node_tree
    s = nt.nodes["corre"].outputs[0]
    s.default_value = 0.0
    s.keyframe_insert("default_value", frame=1)
    s.default_value = vel * 10.0
    s.keyframe_insert("default_value", frame=241)                    # a 24 por segundo; vida.a_fps lo estira
    _lineal(nt)
    return m


def _bandera(cols, u, v, k):
    """Franjas lisas, sin escudos."""
    return k.rampa(v, [(i / len(cols), _col(c)) for i, c in enumerate(cols)], "CONSTANT")


def banderas(cols, cols2=None, cuantas=22, semilla=3, col=None):
    """Banderas grandes que ondean entre el público: una sola malla y un nodo de tiempo."""
    rng = random.Random(semilla)
    U, W = 14, 8
    V, F, uvs, fase, mi, palo = [], [], [], [], [], []
    paletas = [[c for c in cc] for cc in ((cols[:3], cols[1:4], cols[2:5]) if len(cols) >= 5 else (cols, cols, cols))]
    if cols2:
        paletas = paletas[:2] + [cols2[:3], cols2[1:4]]
    for b in range(cuantas):
        an = 0 if rng.random() < 0.72 else 1
        r = rng.randrange(1, 7)
        d, z = _fila(r, an)
        # sobre todo en el fondo, que es lo que más mira la cámara
        s0 = rng.uniform(0, 2 * (X0 - R0)) if rng.random() < 0.62 else rng.uniform(0, 190)
        x, y, nx, ny, _, _ = _contorno(d, s=_a_desplazado(np.array([s0]), d))
        p = Vector((x[0], y[0], z + 1.35 + rng.uniform(0, 0.5)))
        t = Vector((-ny[0], nx[0], 0)) * rng.choice((-1, 1))
        alto = rng.uniform(1.1, 1.7)
        largo = alto * 1.5
        up = (Vector((0, 0, 1)) + t * rng.uniform(-0.25, 0.25)).normalized()
        q, f0 = len(V), rng.random()
        pal = (0 if x[0] >= 0 else 2) + rng.randrange(2) if cols2 else rng.randrange(len(paletas))
        for j in range(W + 1):
            for i in range(U + 1):
                V.append(p + up * (0.9 + alto * j / W) + t * (largo * i / U))
                uvs.append((i / U, j / W))
                fase.append(f0)
                palo.append((*(t * 0.0), 0.0)[:3])
        for j in range(W):
            for i in range(U):
                a = q + j * (U + 1) + i
                F.append((a, a + 1, a + U + 2, a + U + 1))
                mi.append(pal)
        # palo
        q2 = len(V)
        for j in (0, 1):
            for c in range(6):
                g = 2 * math.pi * c / 6
                V.append(p + up * (-0.6 if j == 0 else 0.95 + alto) + Vector((math.cos(g), math.sin(g), 0)) * 0.03)
                uvs.append((0.0, 0.0))
                fase.append(f0)
        for c in range(6):
            F.append((q2 + c, q2 + (c + 1) % 6, q2 + 6 + (c + 1) % 6, q2 + 6 + c))
            mi.append(len(paletas))
    me = bpy.data.meshes.new("banderas")
    me.from_pydata([tuple(v) for v in V], [], F)
    _atributo(me, "u", [a for a, _ in uvs])
    _atributo(me, "v", [b for _, b in uvs])
    _atributo(me, "fase", fase)
    for i, pal in enumerate(paletas):
        def tela(k, pal=pal):
            v = k.n("ShaderNodeAttribute", attribute_name="v").outputs["Fac"]
            return k.rampa(v, [(j / len(pal), _col(c)) for j, c in enumerate(pal)], "CONSTANT"), 0.7, None
        me.materials.append(_material(f"fo_bandera{i}", tela))
    me.materials.append(_material("fo_palo", lambda k: (_col((226, 226, 232)), 0.4, None)))
    me.polygons.foreach_set("material_index", np.array(mi, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), dtype=bool))
    me.update()
    o = _objeto("banderas", me, col)
    k, geo, sal = _geo("ondea")
    t, u, v, f = k.n("GeometryNodeInputSceneTime").outputs["Seconds"], k.attr("u"), k.attr("v"), k.attr("fase")
    w = k.m("MULTIPLY", k.m("SUBTRACT", k.m("MULTIPLY", u, 1.25), k.m("ADD", k.m("MULTIPLY", t, 1.5), f)), 2 * math.pi)
    a = k.m("MULTIPLY", k.m("SINE", k.m("ADD", w, k.m("MULTIPLY", v, 0.9))), k.m("MULTIPLY", k.m("POWER", u, 0.7), 0.26))
    c = k.m("MULTIPLY", k.m("COSINE", k.m("MULTIPLY", w, 1.0)), k.m("MULTIPLY", u, 0.10))
    sp = k.n("GeometryNodeSetPosition")
    k.pon(sp, "Geometry", geo)
    nr = k.n("GeometryNodeInputNormal").outputs[0]
    # la normal de la tela en reposo es horizontal: se empuja en ese sentido y un poco hacia abajo
    k.pon(sp, "Offset", k.v("ADD", k.n("ShaderNodeVectorMath", nr, operation="SCALE").outputs[0], k.xyz(0.0, 0.0, c)))
    esc = next(n for n in k.ng.nodes if n.type == "VECT_MATH" and n.operation == "SCALE")
    k.pon(esc, "Scale", a)
    k.pon(sal, 0, sp.outputs[0])
    _pon_geo(o, k)
    return o


def _poste(nombre, a, b, r, m, col):
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=10, radius1=r, radius2=r, depth=d.length, cap_ends=True)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = _objeto(nombre, me, col)
    o.location, o.rotation_mode, o.rotation_quaternion = (a + b) / 2, "QUATERNION", d.to_track_quat("Z", "Y")
    return o


def _caja_v(nombre, c, medio, giro, m, col):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = _objeto(nombre, me, col)
    o.location, o.rotation_euler, o.scale = c, (0, 0, giro), medio
    return o


TEXTOS = [("DATOCRACK", (12, 18, 66), (255, 214, 40)), ("¡SUSCRÍBETE!", (214, 22, 46), (255, 255, 255)), ("DATOCRACK", (255, 206, 30), (20, 20, 40)), ("COMENTA TU EQUIPO", (18, 120, 70), (255, 255, 255))]


def _halo(col, brillo):
    """Resplandor redondo y transparente alrededor de un foco."""
    m = bpy.data.materials.new("fo_halo")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    k = Nodos(m.node_tree)
    uv = k.v("SUBTRACT", k.n("ShaderNodeUVMap").outputs[0], (0.5, 0.5, 0.0))
    r = k.v("LENGTH", uv)
    f = k.m("POWER", k.m("SUBTRACT", 1.0, k.suave(r, 0.0, 0.5)), 2.4)
    f = k.m("MULTIPLY", f, k.n("ShaderNodeLightPath").outputs["Is Camera Ray"])
    e = k.n("ShaderNodeEmission", (*_col(col), 1), k.m("MULTIPLY", f, brillo)).outputs[0]
    s = k.n("ShaderNodeAddShader", k.n("ShaderNodeBsdfTransparent").outputs[0], e).outputs[0]
    k.n("ShaderNodeOutputMaterial", s)
    m["vinilo"] = m["pulido"] = m["fondo"] = True
    return m


def gradas(cols, asientos, brazos=0.45, botes=(), cols2=None, semilla=7, ocupacion=0.94):
    """Estadio entero alrededor del campo. Devuelve la colección «publico»."""
    sc = bpy.context.scene
    cols2 = cols2 or AFICION.get(_modulo()[1])
    amb = AMBIENTES[ambiente()]
    pub = bpy.data.collections.new("publico")
    sc.collection.children.link(pub)
    obra = bpy.data.collections.new("estadio")
    sc.collection.children.link(obra)
    a1, a2, a3 = (_col(c) for c in asientos)
    luz = amb["publico"]
    esc = lambda c, f: tuple(min(1.0, x * f) for x in c)                # noqa: E731

    def asiento(k):
        s, v = k.sep(k.n("ShaderNodeUVMap").outputs[0])[:2]
        pasillo = k.m("LESS_THAN", k.m("FLOORED_MODULO", k.m("ADD", s, 4.0), 12.0), 0.9)
        bloque = k.m("FLOORED_MODULO", k.m("FLOOR", k.m("DIVIDE", k.m("ADD", s, 4.0), 12.0)), 2.0)
        c = k.mezcla(bloque, esc(a1, luz), esc(a2, luz))
        return k.mezcla(pasillo, c, esc(_col((214, 216, 224)), luz * 0.8)), 0.6, None

    hormigon = _material("fo_hormigon", lambda k: (esc(_col((158, 162, 176)), luz * 0.75), 0.85, None))
    seat = _material("fo_asiento", asiento)
    muro = _material("fo_muro", lambda k: (esc(a3, luz * 0.8), 0.6, None))

    def palcos(k):                                                    # cristaleras encendidas entre los dos anillos
        s, v = k.sep(k.n("ShaderNodeUVMap").outputs[0])[:2]
        hueco = k.m("GREATER_THAN", k.m("FLOORED_MODULO", s, 2.4), 0.22)
        w = k.n("ShaderNodeTexWhiteNoise", noise_dimensions="1D")
        k.pon(w, "W", k.m("FLOOR", k.m("DIVIDE", s, 2.4)))
        on = k.m("MULTIPLY", hueco, k.m("ADD", 0.35, k.m("MULTIPLY", w.outputs["Value"], 0.9)))
        return (0.02, 0.03, 0.06), 0.12, (_col((255, 190, 110)), k.m("MULTIPLY", k.m("POWER", on, 2.0), 0.10 + 0.10 * amb["focos"] ** 0.5))

    palco = _material("fo_palco", palcos)
    # anillo de abajo: muro, filas y pared de palcos
    p = [(0.0, 0.0, 0), (0.0, 1.2, 0), (0.12, 1.2, 0)]
    for r in range(FILAS):
        d, z = _fila(r, 0)
        p += [(d - 0.43, z, 1), (d + 0.49, z, 1)]
    dz = _fila(FILAS - 1, 0)
    p += [(dz[0] + 0.5, dz[1] + 0.05, 3), (dz[0] + 0.5, 6.9, None)]
    _barrido("grada_baja", p, [hormigon, seat, muro, palco], obra)
    p = [(8.75, 6.9, 0), (7.55, 6.9, 0), (7.5, 8.0, 0), (7.62, 8.0, 0)]
    for r in range(FILAS2):
        d, z = _fila(r, 1)
        p += [(d - 0.4, z, 1), (d + 0.46, z, 1)]
    dz = _fila(FILAS2 - 1, 1)
    cubierto = bool(amb.get("techo"))
    p += [(dz[0] + 0.5, dz[1], 2), (dz[0] + 0.6, 16.4 if cubierto else dz[1] + 1.1, None)]
    _barrido("grada_alta", p, [hormigon, seat, muro, palco], obra)
    # de noche, visera inclinada con vigas y focos en el borde; con luz de día, estadio abierto con torres para que se vea el cielo
    techo = _material("fo_techo", lambda k: (k.mezcla(k.m("LESS_THAN", k.m("FLOORED_MODULO", k.sep(k.n("ShaderNodeUVMap").outputs[0])[0], 6.0), 0.35), esc(_col((236, 240, 248)), 0.8 * luz), esc(a3, luz)), 0.5, None))
    borde = _material("fo_borde", lambda k: (_col((244, 246, 252)), 0.4, (_col((255, 250, 236)), 0.5 + 0.12 * amb["focos"])))
    if cubierto:
        _barrido("techo_v", [(15.2, 16.4, 0), (9.6, 17.6, 1), (9.55, 18.0, 0), (15.6, 17.2, None)], [techo, borde], obra)
    # vallas LED a ras de campo y cinta entre anillos
    if amb["led"]:
        img, prop = _tira_led(TEXTOS)
        _barrido("valla_led", [(-0.62, 0.06, 0), (-0.56, 1.0, 1), (-0.4, 1.02, 1), (-0.4, 0.0, None)],
                 [_mat_led("fo_led", img, 0.94 * prop, 0.94, 0.0, 1.7, amb["led"]), hormigon], obra)
        _barrido("cinta_led", [(7.44, 7.05, 0), (7.42, 7.95, None)], [_mat_led("fo_led2", img, 0.9 * prop, 0.9, 0.0, -2.4, amb["led"] * 0.9)], obra)
    # focos con su halo: bajo la visera cada tres metros, o en paneles sobre las torres
    foco = _material("fo_foco", lambda k: ((0.9, 0.9, 0.9), 0.4, (_col((255, 248, 230)), amb["focos"])), bruma=False)
    V, C, uv, mi = [], [], [], []
    piezas = []                                                       # (centro, tangente, hacia dentro, [(ancho, alto, dx, dz, material)])
    if cubierto:
        x, y, nx, ny, s0, _ = _contorno(9.9, paso=3.2)
        piezas = [(Vector((a, b, 17.35)), c, d, [(0.95, 0.26, 0, 0, 0), (3.4, 3.4, 0, 0, 1)]) for a, b, c, d in zip(x, y, nx, ny)]
    else:
        torre = _material("fo_torre", lambda k: (esc(_col((214, 220, 232)), 0.8 * luz), 0.4, None))
        for sx in (-11.5, 10.0, 34.0, -34.0):
            x, y, nx, ny, _, _ = _contorno(17.0, s=_a_desplazado(np.array([(sx + X0 - R0) % 190.0]), 17.0))
            c, d = float(nx[0]), float(ny[0])
            pie, t = Vector((float(x[0]), float(y[0]), 0)), Vector((-d, c, 0))
            for q in (-1, 1):
                _poste(f"torre{sx}{q}", pie + t * 1.1 * q, pie + t * 0.5 * q + Vector((0, 0, 22.0)), 0.16, torre, obra)
            _caja_v(f"panel{sx}", pie + Vector((0, 0, 23.6)) + Vector((c, d, 0)) * 0.25, (3.2, 0.15, 2.0), math.atan2(t.y, t.x), torre, obra)
            pz = [(1.02, 0.78, (i - 2) * 1.22, (j - 1.5) * 0.95, 0) for i in range(5) for j in range(4)]
            piezas.append((pie + Vector((0, 0, 23.6)), c, d, pz + [(13.0, 11.0, 0, 0, 1)]))
    for q0, c, d, trozos in piezas:
        t, n = Vector((-d, c, 0)), Vector((-c, -d, 0))
        mira = (n + Vector((0, 0, -0.75 if cubierto else -0.12))).normalized()
        up = mira.cross(t).normalized()
        for w, h, dx, dz_, m in trozos:
            q, dl = q0 + t * dx + up * dz_, 0.12 if m else 0.0
            if m == 1 and amb["focos"] < 4:
                continue                                              # de día, apagados
            i = len(V)
            V += [tuple(q + mira * dl + t * sx * w / 2 + up * sy * h / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            C.append((i, i + 1, i + 2, i + 3))
            uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
            mi.append(m)
    me = bpy.data.meshes.new("focos")
    me.from_pydata(V, [], C)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uv, dtype=np.float32).ravel())
    me.materials.append(foco)
    me.materials.append(_halo((255, 244, 224), min(2.2, 0.16 * amb["focos"])))
    me.polygons.foreach_set("material_index", np.array(mi, dtype=np.int32))
    me.update()
    fo = _objeto("focos", me, obra)
    fo.visible_shadow = fo.visible_diffuse = fo.visible_glossy = False
    # aficionados
    mats = _materiales_fans(cols, cols2)
    molde = bpy.data.collections.new("fans")
    for v in range(4):
        for q in range(6):
            molde.objects.link(bpy.data.objects.new(f"fan_{v}{q}", _aficionado(v, q, mats)))
    me = _puntos_publico(ocupacion, semilla, bool(cols2))
    o = _objeto("publico_vivo", me, pub)
    _anima_publico(o, molde, brazos, list(botes), 0.11 if brazos < 1.0 and not botes else 0.0)
    banderas(list(cols), list(cols2) if cols2 else None, col=pub)
    for o in [*obra.objects, *pub.objects, *molde.objects]:           # el sol está detrás: sin esto, la grada deja el campo a la sombra
        o.visible_shadow = False
    return pub


# ------------------------------------------------------------------ cielo
def cielo(sc, amb):
    """Degradado de cuatro colores con nubes que se mueven, estrellas de noche y halo donde está el sol."""
    w = bpy.data.worlds.new("cielo_v")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    k = Nodos(nt)
    d = k.v("NORMALIZE", k.n("ShaderNodeTexCoord").outputs["Generated"])
    x, y, z = k.sep(d)[:3]
    h = k.m("MAXIMUM", z, 0.0)
    cs = [_col(c) for c in amb["cielo"]]
    base = k.rampa(k.m("POWER", h, 0.75), [(0.0, cs[0]), (0.20, cs[1]), (0.50, cs[2]), (0.95, cs[3])], "EASE")
    corre = k.n("ShaderNodeValue")
    corre.name = "viento"
    if amb.get("estrellas"):
        vo = k.n("ShaderNodeTexVoronoi", k.v("MULTIPLY", d, (26.0, 26.0, 26.0)))
        vo.inputs["Scale"].default_value = 1.0
        cual = k.sep(vo.outputs["Color"])[0]                          # cada estrella, de un tamaño
        est = k.m("SUBTRACT", 1.0, k.suave(vo.outputs["Distance"], 0.015, k.m("ADD", 0.05, k.m("MULTIPLY", k.m("POWER", cual, 2.5), 0.11))))
        base = k.mezcla(k.m("MULTIPLY", k.m("MULTIPLY", est, k.suave(z, 0.10, 0.40)), 0.95), base, (1.0, 0.97, 0.88))
    # halo del sol o de la ciudad: detrás de la grada del fondo, a la izquierda de la cámara
    s = Vector((0.42, -0.86, 0.36)).normalized()
    g = k.m("MAXIMUM", k.v("DOT_PRODUCT", d, tuple(s)), 0.0)
    base = k.mezcla(k.m("MULTIPLY", k.m("POWER", g, 9.0), 0.55), base, tuple(min(1.0, c * 1.15) for c in cs[0]))
    luz, sombra, cuanta = amb["nubes"]
    den = k.m("ADD", k.m("MAXIMUM", z, 0.02), 0.16)
    p = k.xyz(k.m("ADD", k.m("DIVIDE", x, den), corre.outputs[0]), k.m("DIVIDE", y, den), 0.0)

    def fbm(v):
        nd = k.n("ShaderNodeTexNoise", v)
        nd.inputs["Scale"].default_value, nd.inputs["Detail"].default_value, nd.inputs["Roughness"].default_value = 1.35, 5.0, 0.47
        return nd.outputs[0]

    a, b = fbm(p), fbm(k.v("ADD", p, (0.10, -0.16, 0.0)))
    corte = 0.76 - 0.42 * cuanta
    masa = k.m("MULTIPLY", k.suave(a, corte, corte + 0.055), k.suave(z, 0.02, 0.16))
    claro = k.m("ADD", 0.5, k.m("MULTIPLY", k.m("SUBTRACT", a, b), 7.0), tope=True)
    lleno = k.suave(a, corte, corte + 0.24)                           # cuanto más gruesa, más sombra en la panza
    claro = k.m("MULTIPLY", claro, k.m("SUBTRACT", 1.0, k.m("MULTIPLY", lleno, 0.45)))
    nube = k.mezcla(k.suave(claro, 0.12, 0.62), _col(sombra), _col(luz))
    base = k.mezcla(k.m("MULTIPLY", masa, 0.95), base, nube)
    vista = k.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
    fv = k.n("ShaderNodeBackground", base, 1.0).outputs[0]
    ml, fz = amb["mundo"]
    fl = k.n("ShaderNodeBackground", (*_col(ml), 1), fz).outputs[0]
    k.n("ShaderNodeOutputWorld", k.n("ShaderNodeMixShader", vista, fl, fv).outputs[0])
    try:
        w.cycles.sampling_method = "NONE"                             # luz uniforme: no hace falta mapa de importancia
    except (AttributeError, TypeError):
        pass
    return w


def _viento(w, fps, n, vel=0.035):
    nd = w.node_tree.nodes["viento"]
    s = nd.outputs[0]
    base = (zlib.crc32((_modulo()[1] + _escena()).encode()) % 100) * 0.37     # nubes distintas en cada escena
    for f, v in ((1, base), (max(2, n), base + vel * (n - 1) / fps)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)
    _lineal(w.node_tree)


# ------------------------------------------------------------------ césped
def cesped(amb):
    """Franjas que se van hacia el fondo (dan profundidad), línea de banda delante de las vallas y hierba con manchas suaves."""
    m = bpy.data.materials.get("cesped")
    if m is None:
        return
    nt = m.node_tree
    nt.nodes.clear()
    k = Nodos(nt)
    pos = k.n("ShaderNodeNewGeometry").outputs["Position"]
    x, y, z = k.sep(pos)[:3]
    r = k.n("ShaderNodeTexNoise", pos)
    r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = 3.0, 3.0
    xx = k.m("ADD", x, k.m("MULTIPLY", k.m("SUBTRACT", r.outputs[0], 0.5), 0.10))
    fr = k.m("FLOORED_MODULO", k.m("ADD", xx, 40.85), 3.4)
    raya = k.m("SUBTRACT", k.suave(fr, 1.64, 1.76), k.suave(fr, 3.32, 3.40))
    frios = amb is AMBIENTES["noche"] or amb is AMBIENTES["tormenta"]
    c1, c2 = (((46, 122, 62), (84, 172, 84)) if frios else ((62, 134, 44), (116, 190, 70)))
    c = k.mezcla(raya, _col(c1), _col(c2))
    n1 = k.n("ShaderNodeTexNoise", pos)
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value = 1.1, 6.0, 0.62
    c = k.mezcla(1.0, c, k.rampa(n1.outputs[0], [(0.32, (0.74, 0.80, 0.66)), (0.70, (1.12, 1.08, 1.0))]), "MULTIPLY")
    # línea de banda y área: solo pintura
    linea = k.m("SUBTRACT", 1.0, k.suave(k.m("ABSOLUTE", k.m("SUBTRACT", y, -13.2)), 0.07, 0.09))
    c = k.mezcla(k.m("MULTIPLY", linea, 0.92), c, _col((246, 248, 244)))
    b = k.n("ShaderNodeBsdfPrincipled")
    k.pon(b, "Base Color", c)
    b.inputs["Roughness"].default_value = 0.85
    b.inputs["Specular IOR Level"].default_value = 0.25
    b.inputs["Sheen Weight"].default_value = 0.35
    b.inputs["Sheen Tint"].default_value = (0.75, 1.0, 0.6, 1)
    n2 = k.n("ShaderNodeTexNoise", pos)
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 90.0, 2.0
    bu = k.n("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.4
    k.pon(bu, "Height", n2.outputs[0])
    k.pon(b, "Normal", bu.outputs[0])
    k.n("ShaderNodeOutputMaterial", b.outputs[0])
    m["vinilo"] = m["pulido"] = True


# ------------------------------------------------------------------ luz
def luz(sc, amb):
    """Clave suave, dos contraluces de color solo para los personajes, y una exposición que no quema los blancos."""
    sol = bpy.data.objects.get("sol")
    if sol is not None:
        c, e = amb["sol"]
        sol.data.color, sol.data.energy, sol.data.angle = _col(c), e, math.radians(5)
    rim = bpy.data.objects.get("rim")
    if rim is not None:
        rim.hide_render = True
    cl = bpy.data.objects.get("vinilo_clave")
    if cl is not None:
        cl.data.color, cl.data.energy = _col(amb["clave"][0]), amb["clave"][1]
    contraluces(sc, amb["contra"], amb.get("relleno", 0.9))
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0


def enlaza(o):
    """Un clon (instancia de colección) solo recibe estas luces si su vacío también está en la lista."""
    col = bpy.data.collections.get("con_borde")
    if col is not None and o.name not in col.objects:
        col.objects.link(o)


def contraluces(sc, luces, relleno=0.9):
    """Dos soles pegados a la cámara, por detrás de los personajes: les dibujan el borde y no tocan el decorado.
    Y un relleno de frente sin sombra: una cara nunca se queda a oscuras porque otro le tape la luz."""
    from .vida import personajes
    cam = sc.camera
    if cam is None or bpy.data.objects.get("contra0") is not None:
        return
    col = bpy.data.collections.new("con_borde")
    for nm in personajes():
        r = bpy.data.objects[nm]
        for o in [r, *r.children_recursive]:
            if o.type in ("MESH", "CURVE", "FONT") and o.name not in col.objects:
                col.objects.link(o)
    for i, ((c, e), d) in enumerate(zip(luces, (Vector((0.72, -0.50, 0.95)), Vector((-0.78, -0.42, 0.95))))):
        L = bpy.data.lights.new(f"contra{i}", "SUN")
        L.energy, L.color, L.angle, L.use_shadow = e, _col(c), math.radians(12), False
        o = bpy.data.objects.new(f"contra{i}", L)
        sc.collection.objects.link(o)
        o.parent = cam
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = d.to_track_quat("-Z", "Y")            # en ejes de cámara: viene de detrás y de un lado
        o.light_linking.receiver_collection = col
    if relleno:
        L = bpy.data.lights.new("relleno", "SUN")
        L.energy, L.color, L.angle, L.use_shadow = relleno, (1.0, 0.95, 0.9), math.radians(40), False
        o = bpy.data.objects.new("relleno", L)
        sc.collection.objects.link(o)
        o.parent = cam
        o.rotation_euler = (math.radians(-10), math.radians(12), 0)
        o.visible_glossy = False
        o.light_linking.receiver_collection = col


def publico_en(puntos, cols, brazos=0.45, botes=(), semilla=7, variantes=(0, 1, 2, 3)):
    """Los mismos aficionados, en sitios dados [(x, y, z, giro)]: para gradas que no son las del estadio (un coliseo, una plaza).
    Con esto la escena cuenta como «de estadio» y final() le pone el cielo y la luz de su ambiente."""
    P = np.asarray(puntos, dtype=float)
    k = len(P)
    rng = np.random.default_rng(semilla)
    me = bpy.data.meshes.new("publico_puntos")
    me.vertices.add(k)
    me.vertices.foreach_set("co", P[:, :3].astype(np.float32).ravel())
    for nm, v in (("giro", P[:, 3]), ("fase", rng.random(k)), ("tam", rng.uniform(0.9, 1.1, k)), ("ola", np.arctan2(P[:, 1], P[:, 0]) / (2 * math.pi)),
                  ("gana", rng.random(k)), ("bando", np.zeros(k))):
        _atributo(me, nm, v)
    me.update()
    mats = _materiales_fans(cols)
    molde = bpy.data.collections.new("fans")
    for i, v in enumerate(variantes):
        for q in range(6):
            molde.objects.link(bpy.data.objects.new(f"fan_{i}{q}", _aficionado(v, q, mats)))
    o = _objeto("publico_vivo", me)
    _anima_publico(o, molde, brazos, list(botes), 0.0)
    for x in (o, *molde.objects):
        x.visible_shadow = False
    return o


# ------------------------------------------------------------------ entrada
def final(sc, fps, n):
    """Al final de pulido.finalizar(): si la escena es de estadio, pone el cielo, el césped y la luz de su ambiente."""
    if not activo() or bpy.data.objects.get("publico_vivo") is None:
        return None
    nombre = ambiente()
    amb = AMBIENTES[nombre]
    w = cielo(sc, amb)
    _viento(w, fps, n)
    cesped(amb)
    luz(sc, amb)
    print("fondo:", nombre, flush=True)
    return nombre
