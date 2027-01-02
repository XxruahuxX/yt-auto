"""Caricaturas 3D de jugadores conocidos (parodia respetuosa: sin escudos ni logos, colores de selección).
Uso hoja: python -m ytauto.b3d.famosos SALIDA_DIR"""
from __future__ import annotations

import math
import sys

import bpy
import bmesh
from mathutils import Vector

from .core import attach, mat, smooth, sphere, srgb
from .personaje import HEAD_C, HEAD_R, Personaje


# ------------------------------------------------------------------ piezas
def _recorta(bm, f):
    """Deja la parte de la malla con f(co) < 0 y lleva su borde justo a f = 0, para que no haga escalones."""
    bmesh.ops.triangulate(bm, faces=bm.faces[:])                    # así todo vértice de fuera toca a uno de dentro
    val = {v: f(v.co) for v in bm.verts}
    borde = {}
    for v in bm.verts:
        if val[v] < 0:
            continue
        dentro = [e.other_vert(v) for e in v.link_edges if val[e.other_vert(v)] < 0]
        if not dentro:
            continue
        w = min(dentro, key=lambda q: val[v] / (val[v] - val[q]))
        a, b = 0.0, 1.0                                             # a: fuera; b: dentro
        for _ in range(12):
            t = (a + b) / 2
            a, b = (t, b) if f(v.co.lerp(w.co, t)) >= 0 else (a, t)
        borde[v] = v.co.lerp(w.co, b)
    bmesh.ops.delete(bm, geom=[k for k in bm.faces if all(val[v] >= 0 for v in k.verts)], context="FACES_ONLY")
    for v, co in borde.items():
        v.co = co
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def barba(p, col, grosor=0.018, bigote=True, perilla=False, densa=True):
    """Concha de barba sobre la mandíbula con hueco redondeado para la boca, que va por encima."""
    c, R = HEAD_C, HEAD_R
    me = bpy.data.meshes.new(p.n + "_barba")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=1.0)

    def fuera(co):
        x, y, z = abs(co.x), co.y, co.z
        # la línea de la mejilla baja de la patilla y vuelve a subir hacia el bigote
        if densa:
            top = -0.1 - 0.15 * math.exp(-((x - 0.52) / 0.2) ** 2)
        else:                                               # barba fina: solo mentón y bigote
            t = min(1.0, max(0.0, (x - 0.3) / 0.36))
            top = -0.3 - 0.42 * t * t * (3 - 2 * t)
        d = max(z - top, y - 0.35)
        if y < 0:                                               # boca
            d = max(d, 1 - (x / 0.31) ** 3 - (abs(z + 0.51) / 0.215) ** 3)
        return d

    _recorta(bm, fuera)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(p.n + "_barba", me)
    bpy.context.collection.objects.link(o)
    o.location, o.scale = tuple(c), (R + 0.012, R + 0.012, R + 0.012)
    m = mat(p.n + "_barba_m", srgb(*col), 0.7)
    o.data.materials.append(m)
    attach(o, p.neck)
    smooth(o)
    sol = o.modifiers.new("grosor", "SOLIDIFY")
    sol.thickness = grosor / (R + 0.012)
    for b in getattr(p, "mouth", ()):                           # la boca, encima de la barba: antes le comía las comisuras
        b.location.y -= 0.013
    if bigote:
        for sx in (-1, 1):
            b = sphere(f"{p.n}_bigote{sx}", (sx * 0.05, -R + 0.006, c.z - 0.098), (0.06, 0.022, 0.018), m, p.neck)
            b.rotation_euler = (0, math.radians(sx * 12), 0)
    if perilla:
        sphere(p.n + "_perilla", (0, -R + 0.03, c.z - 0.27), (0.05, 0.035, 0.04), m, p.neck)
    return o


def tupe_cr(p, col):
    """Pelo corto en los lados y arriba más largo, peinado hacia arriba y atrás."""
    c, R = HEAD_C, HEAD_R
    m = mat(p.n + "_tupe_m", srgb(*col), 0.45)
    t = sphere(p.n + "_tupe", (0.0, 0.0, c.z + R - 0.05), (0.27, 0.29, 0.1), m, p.neck)
    t.rotation_euler = (math.radians(-12), 0, 0)
    f = sphere(p.n + "_tupe_frente", (0.0, -0.17, c.z + R - 0.05), (0.23, 0.11, 0.11), m, p.neck)
    f.rotation_euler = (math.radians(-38), 0, 0)


def rayas(p, a, b, n=16):
    """Camiseta a rayas verticales (a/b en sRGB 0-255)."""
    m = p.m_shirt
    nt, ln = m.node_tree.nodes, m.node_tree.links
    bsdf = nt["Principled BSDF"]
    tc = nt.new("ShaderNodeTexCoord")
    sep = nt.new("ShaderNodeSeparateXYZ")
    mul = nt.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = n
    sn = nt.new("ShaderNodeMath")
    sn.operation = "SINE"
    gt = nt.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.0
    mix = nt.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*srgb(*a), 1)
    mix.inputs["B"].default_value = (*srgb(*b), 1)
    ln.new(tc.outputs["Object"], sep.inputs[0])
    ln.new(sep.outputs["X"], mul.inputs[0])
    ln.new(mul.outputs[0], sn.inputs[0])
    ln.new(sn.outputs[0], gt.inputs[0])
    ln.new(gt.outputs[0], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


# ------------------------------------------------------------------ jugadores
def CR7(n="cr7"):
    p = Personaje(n, kit=(200, 16, 46), num="7", pelo="rapado", pelo_col=(38, 26, 18), piel=(222, 168, 128),
                  ojos=(70, 45, 25), pantalon=(0, 105, 62), medias=(200, 16, 46), ribete=(0, 105, 62)).build()
    tupe_cr(p, (38, 26, 18))
    return p


def MESSI(n="messi"):
    p = Personaje(n, kit=(245, 245, 250), num="10", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158),
                  ojos=(80, 55, 30), pantalon=(22, 22, 30), medias=(245, 245, 250), ribete=(120, 185, 235)).build()
    rayas(p, (245, 245, 250), (120, 185, 235), n=15)
    barba(p, (102, 66, 38), densa=True)
    return p


def NEYMAR(n="ney"):
    p = Personaje(n, kit=(252, 214, 30), num="10", pelo="rizos", pelo_col=(48, 32, 20), piel=(196, 140, 100),
                  ojos=(60, 40, 24), pantalon=(20, 60, 160), medias=(250, 250, 250), ribete=(0, 140, 70)).build()
    barba(p, (40, 28, 18), grosor=0.01, densa=False, perilla=True)
    return p


def MARADONA(n="diego"):
    """Rizos negros abundantes, albiceleste con el 10, bajito (1,65 en _alto)."""
    p = Personaje(n, kit=(245, 245, 250), num="10", pelo="rizos", pelo_col=(16, 12, 10), piel=(214, 164, 124),
                  ojos=(40, 26, 16), pantalon=(22, 22, 30), medias=(245, 245, 250), ribete=(120, 185, 235)).build()
    rayas(p, (245, 245, 250), (120, 185, 235), n=15)
    return p


def LAMINE(n="lamine"):
    return Personaje(n, kit=(190, 18, 32), num="19", pelo="rizos", pelo_col=(16, 12, 10), piel=(132, 84, 54),
                     ojos=(45, 28, 18), pantalon=(20, 30, 80), medias=(20, 30, 80), ribete=(250, 196, 0)).build()


def MBAPPE(n="mbappe"):
    return Personaje(n, kit=(22, 36, 92), num="10", pelo="rapado", pelo_col=(28, 20, 16), piel=(118, 76, 50),
                     ojos=(40, 26, 16), pantalon=(245, 245, 250), medias=(200, 20, 40), ribete=(200, 20, 40)).build()


def HAALAND(n="haaland"):
    p = Personaje(n, kit=(200, 18, 38), num="9", pelo="rapado", pelo_col=(236, 202, 125), piel=(252, 214, 190),
                  ojos=(70, 110, 150), pantalon=(245, 245, 250), medias=(20, 34, 90), ribete=(20, 34, 90)).build()
    coleta_larga(p, (236, 202, 125))
    return p


def coleta_larga(p, col):
    """Pelo largo peinado hacia atrás, recogido en una coleta gruesa que cae por la espalda."""
    from .core import cone_to
    c, R = HEAD_C, HEAD_R
    m = mat(p.n + "_coleta_m", srgb(*col), 0.45)
    t = sphere(p.n + "_pelo_arriba", (0.0, 0.03, c.z + R - 0.06), (0.3, 0.32, 0.1), m, p.neck)
    t.rotation_euler = (math.radians(-8), 0, 0)
    for sx in (-1, 1):                                  # mechones laterales peinados hacia atrás
        lado = sphere(f"{p.n}_lado{sx}", (sx * 0.27, 0.06, c.z + 0.08), (0.08, 0.24, 0.14), m, p.neck)
        lado.rotation_euler = (math.radians(-20), 0, 0)
    sphere(p.n + "_goma", (0, R + 0.03, c.z + 0.08), (0.08, 0.05, 0.08), mat("goma", srgb(30, 30, 35), 0.4), p.neck)
    cone_to(p.n + "_coleta", c + Vector((0, R + 0.04, 0.1)), c + Vector((0, R + 0.2, -0.38)), 0.13, m, p.neck)
    sphere(p.n + "_coleta_base", (0, R + 0.07, c.z + 0.06), (0.12, 0.1, 0.12), m, p.neck)


def KANE(n="kane"):
    return Personaje(n, kit=(246, 246, 250), num="9", pelo="raya", pelo_col=(140, 100, 62), piel=(250, 206, 178),
                     ojos=(70, 95, 120), pantalon=(24, 30, 72), medias=(246, 246, 250), ribete=(24, 30, 72)).build()


def VINI(n="vini"):
    return Personaje(n, kit=(252, 214, 30), num="7", pelo="rizos", pelo_col=(20, 14, 10), piel=(112, 72, 48),
                     ojos=(40, 26, 16), pantalon=(20, 60, 160), medias=(250, 250, 250), ribete=(0, 140, 70)).build()


# ------------------------------------------------------------------ piezas nuevas (porteros, cracks, entrenadores)
def _pon_mat(p, nombres, m):
    for nm in nombres:
        for lado in ("L", "R"):
            o = bpy.data.objects.get(f"{p.n}_{nm}{lado}")
            if o and o.type == "MESH":
                o.data.materials.clear()
                o.data.materials.append(m)


def manga_larga(p, m=None):
    """Brazos cubiertos (manga larga, sudadera o chaqueta); manos al aire."""
    _pon_mat(p, ("brazo", "codoesf", "antebrazo"), m or p.m_shirt)


def pantalon_largo(p, m=None):
    """Pernera hasta el tobillo: muslo, rodilla y media con la tela del pantalón; fuera la banda de la media."""
    _pon_mat(p, ("muslo", "rodillaesf", "media"), m or p.m_shorts)
    for lado in ("L", "R"):
        b = bpy.data.objects.get(f"{p.n}_banda{lado}")
        if b:
            b.hide_render = b.hide_viewport = True


def sin_dorsal(p):
    for lado in ("d", "p"):
        o = bpy.data.objects.get(f"{p.n}_num{lado}")
        if o:
            o.hide_render = o.hide_viewport = True


def ropa_calle(p):
    """Entrenador: manga y pantalón largos, sin dorsal, zapatos negros."""
    manga_larga(p)
    pantalon_largo(p)
    sin_dorsal(p)


def traje(p, camisa=(245, 245, 248), corbata=(30, 34, 60)):
    """Chaqueta (color del kit) con camisa, solapas y corbata."""
    ropa_calle(p)
    torso = p.torso
    mc = mat(p.n + "_camisa", srgb(*camisa), 0.5)
    pe = sphere(p.n + "_pechera", (0, -0.235, 1.4), (0.1, 0.03, 0.14), mc, torso)
    pe.rotation_euler = (math.radians(-14), 0, 0)
    p.m_trim.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(*camisa), 1)
    if corbata:
        from .core import cone_to
        mt = mat(p.n + "_corbata", srgb(*corbata), 0.35, sheen=0.4)
        sphere(p.n + "_nudo", (0, -0.268, 1.49), (0.028, 0.018, 0.026), mt, torso)
        cone_to(p.n + "_corbata", Vector((0, -0.268, 1.48)), Vector((0, -0.275, 1.16)), 0.035, mt, torso)
    oscuro = mat(p.n + "_solapa", srgb(*[int(v * 0.75) for v in p.kit]), 0.55, sheen=0.3)
    for sx in (-1, 1):
        so = sphere(f"{p.n}_solapa{sx}", (sx * 0.1, -0.245, 1.36), (0.05, 0.02, 0.17), oscuro, torso)
        so.rotation_euler = (math.radians(-12), math.radians(sx * 18), 0)
    for i, z in enumerate((1.16, 1.05)):
        sphere(f"{p.n}_boton{i}", (0, -0.282, z), (0.014, 0.008, 0.014), oscuro, torso, 12, 6)


def cremallera(p, col=(220, 220, 225)):
    """Línea de cremallera de chándal y cuello alto."""
    m = mat(p.n + "_cremallera", srgb(*col), 0.3, coat=0.4)
    o = sphere(p.n + "_cremallera", (0, -0.272, 1.18), (0.008, 0.012, 0.32), m, p.torso, 12, 8)
    o.rotation_euler = (math.radians(-6), 0, 0)


def gafas(p, col=(25, 25, 30), grosor=0.012):
    """Montura redonda delante de los ojos con puente y patillas."""
    from .core import limb
    c = HEAD_C
    m = mat(p.n + "_gafas", srgb(*col), 0.25, coat=0.8)
    vid = mat(p.n + "_cristal", srgb(220, 235, 245), 0.05)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(location=(sx * 0.13, c.y - 0.33, c.z + 0.05), major_radius=0.105,
                                         minor_radius=grosor, rotation=(math.radians(90), 0, 0))
        t = bpy.context.active_object
        t.name = f"{p.n}_montura{sx}"
        t.data.materials.append(m)
        smooth(t)
        attach(t, p.neck)
        limb(f"{p.n}_patilla_g{sx}", (sx * 0.235, c.y - 0.32, c.z + 0.06), (sx * 0.33, c.y + 0.02, c.z + 0.06), grosor,
             m, p.neck)
    limb(p.n + "_puente", (-0.03, c.y - 0.335, c.z + 0.07), (0.03, c.y - 0.335, c.z + 0.07), grosor, m, p.neck)
    del vid


def gorra(p, col=(22, 22, 26), visera=(22, 22, 26)):
    from .core import dome
    c, R = HEAD_C, HEAD_R
    m = mat(p.n + "_gorra", srgb(*col), 0.6, sheen=0.3)
    cp = dome(p.n + "_gorra", (0, 0.01, c.z + 0.07), (R + 0.03, R + 0.03, R + 0.02), m, p.neck, "top")
    cp.rotation_euler = (math.radians(-8), 0, 0)
    v = sphere(p.n + "_visera", (0, -R - 0.08, c.z + 0.12), (0.22, 0.16, 0.018), mat(p.n + "_visera_m", srgb(*visera), 0.5),
               p.neck)
    v.rotation_euler = (math.radians(8), 0, 0)
    sphere(p.n + "_boton_gorra", (0, 0.0, c.z + R + 0.08), (0.03, 0.03, 0.02), m, p.neck, 12, 6)


def coronilla(p, col):
    """Calvo con pelo solo en los lados y la nuca (Zidane, Ancelotti mayor...)."""
    c, R = HEAD_C, HEAD_R
    m = mat(p.n + "_coronilla", srgb(*col), 0.55)
    for sx in (-1, 1):
        o = sphere(f"{p.n}_lado_pelo{sx}", (sx * (R - 0.03), 0.06, c.z + 0.04), (0.05, 0.2, 0.12), m, p.neck)
        o.rotation_euler = (math.radians(-10), 0, 0)
    o = sphere(p.n + "_nuca_pelo", (0, R - 0.04, c.z + 0.02), (0.24, 0.06, 0.14), m, p.neck)


def melena(p, col, largo=0.22, flequillo=True):
    """Pelo hasta la mandíbula o los hombros, con raya al medio (Modric, Ronaldinho)."""
    c, R = HEAD_C, HEAD_R
    m = mat(p.n + "_melena", srgb(*col), 0.5)
    for sx in (-1, 1):
        o = sphere(f"{p.n}_melena{sx}", (sx * (R - 0.06), 0.07, c.z - largo * 0.3), (0.07, 0.22, 0.16 + largo * 0.45), m,
                   p.neck)
        o.rotation_euler = (math.radians(-8), math.radians(sx * 6), 0)
    sphere(p.n + "_melena_nuca", (0, R - 0.02, c.z - largo * 0.4), (0.3, 0.1, 0.2 + largo * 0.5), m, p.neck)
    if flequillo:
        for sx in (-1, 1):
            o = sphere(f"{p.n}_flequi{sx}", (sx * 0.12, -0.2, c.z + R - 0.1), (0.16, 0.12, 0.08), m, p.neck)
            o.rotation_euler = (math.radians(-35), math.radians(sx * 25), 0)


def diadema(p, col=(250, 250, 250)):
    c, R = HEAD_C, HEAD_R
    bpy.ops.mesh.primitive_torus_add(location=(0, 0.02, c.z + 0.18), major_radius=R + 0.03, minor_radius=0.02,
                                     rotation=(math.radians(-18), 0, 0))
    t = bpy.context.active_object
    t.name = p.n + "_diadema"
    t.scale = (1, 1, 0.35)
    t.data.materials.append(mat(p.n + "_diadema_m", srgb(*col), 0.6))
    smooth(t)
    attach(t, p.neck)


def cuadros(p, a, b, n=9):
    """Camiseta a cuadros (Croacia)."""
    m = p.m_shirt
    nt, ln = m.node_tree.nodes, m.node_tree.links
    bsdf = nt["Principled BSDF"]
    tc = nt.new("ShaderNodeTexCoord")
    sep = nt.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs[0])
    senos = []
    for eje in ("X", "Z"):
        mul = nt.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = n
        sn = nt.new("ShaderNodeMath")
        sn.operation = "SINE"
        ln.new(sep.outputs[eje], mul.inputs[0])
        ln.new(mul.outputs[0], sn.inputs[0])
        senos.append(sn)
    pr = nt.new("ShaderNodeMath")
    pr.operation = "MULTIPLY"
    ln.new(senos[0].outputs[0], pr.inputs[0])
    ln.new(senos[1].outputs[0], pr.inputs[1])
    gt = nt.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.0
    ln.new(pr.outputs[0], gt.inputs[0])
    mix = nt.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*srgb(*a), 1)
    mix.inputs["B"].default_value = (*srgb(*b), 1)
    ln.new(gt.outputs[0], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def _p(n, **kw):
    return Personaje(n, **kw).build()


# ------------------------------------------------------------------ porteros (guantes de portero)
def COURTOIS(n="courtois"):
    p = _p(n, kit=(40, 40, 44), num="1", pelo="raya", pelo_col=(70, 48, 30), piel=(240, 200, 172), ojos=(80, 100, 120),
           pantalon=(40, 40, 44), medias=(40, 40, 44), ribete=(250, 210, 0), guantes=True)
    manga_larga(p)
    return p


def ALISSON(n="alisson"):
    p = _p(n, kit=(30, 160, 120), num="1", pelo="raya", pelo_col=(60, 40, 26), piel=(236, 196, 160), ojos=(90, 110, 80),
           pantalon=(30, 160, 120), medias=(30, 160, 120), ribete=(20, 20, 24), guantes=True)
    barba(p, (64, 42, 26), densa=True)
    manga_larga(p)
    return p


def NEUER(n="neuer"):
    p = _p(n, kit=(235, 200, 30), num="1", pelo="raya", pelo_col=(196, 160, 96), piel=(248, 212, 186), ojos=(70, 110, 160),
           pantalon=(20, 20, 24), medias=(235, 200, 30), ribete=(20, 20, 24), guantes=True)
    manga_larga(p)
    return p


def CASILLAS(n="casillas"):
    p = _p(n, kit=(120, 200, 60), num="1", pelo="pinchos", pelo_col=(50, 34, 22), piel=(236, 190, 150), ojos=(60, 40, 24),
           pantalon=(20, 20, 24), medias=(120, 200, 60), ribete=(20, 20, 24), guantes=True)
    manga_larga(p)
    return p


def UNAI(n="unai"):
    p = _p(n, kit=(250, 120, 20), num="23", pelo="rapado", pelo_col=(50, 36, 24), piel=(236, 196, 164), ojos=(70, 50, 30),
           pantalon=(250, 120, 20), medias=(250, 120, 20), ribete=(20, 20, 24), guantes=True)
    barba(p, (56, 40, 26), grosor=0.01, densa=True)
    manga_larga(p)
    return p


def BUFFON(n="buffon"):
    p = _p(n, kit=(60, 60, 70), num="1", pelo="raya", pelo_col=(46, 32, 22), piel=(232, 190, 152), ojos=(60, 44, 28),
           pantalon=(60, 60, 70), medias=(60, 60, 70), ribete=(120, 190, 240), guantes=True)
    barba(p, (60, 44, 30), grosor=0.008, densa=True)
    manga_larga(p)
    return p


# ------------------------------------------------------------------ jugadores
def MODRIC(n="modric"):
    p = _p(n, kit=(245, 245, 248), num="10", pelo="calvo", pelo_col=(196, 164, 110), piel=(248, 212, 186),
           ojos=(90, 110, 130), pantalon=(245, 245, 248), medias=(30, 50, 140), ribete=(220, 30, 40))
    cuadros(p, (245, 245, 248), (220, 30, 40), n=9)
    p.m_hair = mat(n + "_pelo2", srgb(196, 164, 110), 0.5)
    from .core import dome
    cap = dome(n + "_casco", (0, 0.015, HEAD_C.z + 0.01), (HEAD_R + 0.022,) * 2 + (HEAD_R + 0.03,), p.m_hair, p.neck,
               "top")
    cap.rotation_euler = (math.radians(-30), 0, 0)
    melena(p, (196, 164, 110), largo=0.3)
    return p


def BELLINGHAM(n="bellingham"):
    return _p(n, kit=(246, 246, 250), num="10", pelo="rapado", pelo_col=(20, 14, 10), piel=(150, 100, 70),
              ojos=(40, 26, 16), pantalon=(24, 30, 72), medias=(246, 246, 250), ribete=(24, 30, 72))


def PEDRI(n="pedri"):
    return _p(n, kit=(190, 18, 32), num="8", pelo="raya", pelo_col=(30, 20, 14), piel=(232, 188, 150), ojos=(50, 34, 20),
              pantalon=(20, 30, 80), medias=(20, 30, 80), ribete=(250, 196, 0))


def SALAH(n="salah"):
    p = _p(n, kit=(200, 20, 34), num="10", pelo="rizos", pelo_col=(22, 16, 12), piel=(176, 120, 84), ojos=(40, 26, 16),
           pantalon=(245, 245, 248), medias=(20, 20, 24), ribete=(245, 245, 248))
    barba(p, (24, 18, 12), grosor=0.024, densa=True)
    return p


def RAMOS(n="ramos"):
    p = _p(n, kit=(190, 18, 32), num="4", pelo="raya", pelo_col=(34, 24, 16), piel=(224, 176, 136), ojos=(60, 40, 24),
           pantalon=(20, 30, 80), medias=(20, 30, 80), ribete=(250, 196, 0))
    barba(p, (40, 28, 18), grosor=0.012, densa=True)
    return p


def RONALDINHO(n="ronaldinho"):
    p = _p(n, kit=(252, 214, 30), num="10", pelo="rizos", pelo_col=(20, 14, 10), piel=(120, 78, 50), ojos=(40, 26, 16),
           pantalon=(20, 60, 160), medias=(250, 250, 250), ribete=(0, 140, 70))
    melena(p, (20, 14, 10), largo=0.32, flequillo=False)
    diadema(p)
    return p


def ZIDANE(n="zidane"):
    p = _p(n, kit=(22, 36, 92), num="10", pelo="calvo", pelo_col=(60, 46, 34), piel=(226, 182, 146), ojos=(60, 44, 28),
           pantalon=(245, 245, 250), medias=(200, 20, 40), ribete=(200, 20, 40))
    coronilla(p, (60, 46, 34))
    return p


def INIESTA(n="iniesta"):
    """Muy pálido, entradas y coronilla (pelo castaño claro solo en los lados), roja de España con el 6."""
    p = _p(n, kit=(190, 18, 32), num="6", pelo="calvo", pelo_col=(120, 86, 56), piel=(246, 214, 192), ojos=(70, 50, 30),
           pantalon=(20, 30, 80), medias=(20, 30, 80), ribete=(250, 196, 0))
    coronilla(p, (120, 86, 56))
    return p


def LEWANDOWSKI(n="lewandowski"):
    return _p(n, kit=(245, 245, 248), num="9", pelo="raya", pelo_col=(60, 42, 28), piel=(244, 206, 178),
              ojos=(80, 100, 120), pantalon=(220, 30, 50), medias=(245, 245, 248), ribete=(220, 30, 50))


def DE_BRUYNE(n="debruyne"):
    return _p(n, kit=(200, 16, 30), num="7", pelo="raya", pelo_col=(214, 130, 60), piel=(252, 216, 192),
              ojos=(80, 130, 170), pantalon=(200, 16, 30), medias=(200, 16, 30), ribete=(250, 200, 0))


# ------------------------------------------------------------------ entrenadores
def GUARDIOLA(n="guardiola"):
    """Calvo, barba de pocos días gris y jersey fino gris oscuro."""
    p = _p(n, kit=(70, 72, 80), num="", pelo="calvo", pelo_col=(140, 140, 142), piel=(236, 196, 166), ojos=(70, 60, 50),
           pantalon=(30, 30, 36), medias=(30, 30, 36), ribete=(70, 72, 80))
    ropa_calle(p)
    return p


def ANCELOTTI(n="ancelotti"):
    """Pelo canoso peinado, traje azul marino, camisa blanca y corbata."""
    p = _p(n, kit=(26, 34, 64), num="", pelo="raya", pelo_col=(196, 196, 198), piel=(238, 198, 170), ojos=(60, 50, 40),
           pantalon=(26, 34, 64), medias=(26, 34, 64), ribete=(245, 245, 248))
    traje(p, corbata=(60, 70, 110))
    return p


def SIMEONE(n="simeone"):
    """Todo de negro: traje, camisa y corbata; pelo negro engominado hacia atrás."""
    p = _p(n, kit=(22, 22, 26), num="", pelo="raya", pelo_col=(14, 12, 12), piel=(226, 184, 150), ojos=(50, 36, 24),
           pantalon=(22, 22, 26), medias=(22, 22, 26), ribete=(22, 22, 26))
    traje(p, camisa=(30, 30, 34), corbata=(12, 12, 14))
    return p


def MOURINHO(n="mourinho"):
    """Canoso, traje gris oscuro sin corbata."""
    p = _p(n, kit=(56, 58, 66), num="", pelo="raya", pelo_col=(170, 170, 172), piel=(232, 190, 156), ojos=(60, 44, 30),
           pantalon=(40, 42, 48), medias=(40, 42, 48), ribete=(245, 245, 248))
    traje(p, corbata=None)
    return p


def KLOPP(n="klopp"):
    """Gorra, gafas, barba poblada y chándal negro."""
    p = _p(n, kit=(26, 26, 30), num="", pelo="rapado", pelo_col=(150, 120, 80), piel=(246, 208, 182), ojos=(70, 100, 130),
           pantalon=(26, 26, 30), medias=(26, 26, 30), ribete=(26, 26, 30))
    ropa_calle(p)
    cremallera(p)
    barba(p, (150, 124, 90), grosor=0.016, densa=True)
    gafas(p)
    gorra(p)
    return p


def DE_LA_FUENTE(n="delafuente"):
    """Seleccionador: chándal rojo con cremallera amarilla, pelo blanco corto."""
    p = _p(n, kit=(190, 18, 32), num="", pelo="rapado", pelo_col=(225, 225, 228), piel=(236, 194, 162), ojos=(60, 44, 30),
           pantalon=(20, 30, 80), medias=(20, 30, 80), ribete=(250, 196, 0))
    ropa_calle(p)
    cremallera(p, (250, 196, 0))
    return p


# estatura oficial aproximada (m): el muñeco base mide como uno de 1,80
ALTURAS = {"cr7": 1.87, "messi": 1.70, "neymar": 1.75, "lamine": 1.80, "mbappe": 1.78, "haaland": 1.95, "kane": 1.88,
           "vini": 1.76,
           "courtois": 2.00, "alisson": 1.93, "neuer": 1.93, "casillas": 1.85, "unai": 1.90, "buffon": 1.92,
           "modric": 1.72, "bellingham": 1.86, "pedri": 1.74, "salah": 1.75, "ramos": 1.84, "ronaldinho": 1.81,
           "zidane": 1.85, "lewandowski": 1.85, "debruyne": 1.81,
           "guardiola": 1.80, "ancelotti": 1.79, "simeone": 1.77, "mourinho": 1.74, "klopp": 1.93, "delafuente": 1.78}


def escala(p, clave):
    k = ALTURAS[clave] / 1.80
    p.root.scale = (k, k, k)
    return p


_FAMOSOS = {"cr7": CR7, "messi": MESSI, "neymar": NEYMAR, "lamine": LAMINE, "mbappe": MBAPPE, "haaland": HAALAND,
            "kane": KANE, "vini": VINI}
PORTEROS = {"courtois": COURTOIS, "alisson": ALISSON, "neuer": NEUER, "casillas": CASILLAS, "unai": UNAI,
            "buffon": BUFFON}
CRACKS = {"modric": MODRIC, "bellingham": BELLINGHAM, "pedri": PEDRI, "salah": SALAH, "ramos": RAMOS,
          "ronaldinho": RONALDINHO, "zidane": ZIDANE, "lewandowski": LEWANDOWSKI, "debruyne": DE_BRUYNE}
ENTRENADORES = {"guardiola": GUARDIOLA, "ancelotti": ANCELOTTI, "simeone": SIMEONE, "mourinho": MOURINHO,
                "klopp": KLOPP, "delafuente": DE_LA_FUENTE}
_FAMOSOS.update(PORTEROS)
_FAMOSOS.update(CRACKS)
_FAMOSOS.update(ENTRENADORES)
FAMOSOS = {k: (lambda k=k, fn=fn: escala(fn(), k)) for k, fn in _FAMOSOS.items()}


# ------------------------------------------------------------------ hoja de personajes
def main():
    """python -m ytauto.b3d.famosos SALIDA [grupo]; grupo: todos | porteros | cracks | entrenadores | clasicos."""
    from .core import setup_render
    from .demo_hoja import camara, estudio
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/famosos"
    grupo = sys.argv[2] if len(sys.argv) > 2 else "todos"
    sel = {"porteros": PORTEROS, "cracks": CRACKS, "entrenadores": ENTRENADORES}.get(grupo)
    claves = list(sel) if sel else (list(FAMOSOS)[:8] if grupo == "clasicos" else list(FAMOSOS))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    estudio()
    ex = {"cr7": "picaro", "messi": "feliz", "neymar": "feliz", "lamine": "picaro", "mbappe": "feliz",
          "haaland": "grito", "kane": "neutral", "guardiola": "neutral", "simeone": "neutral", "mourinho": "picaro",
          "ancelotti": "picaro", "courtois": "neutral", "ronaldinho": "feliz"}
    k0 = (len(claves) - 1) / 2
    paso = 1.05
    for i, k in enumerate(claves):
        p = FAMOSOS[k]()
        p.place(((i - k0) * paso, 0, 0), 0)
        p.reposo(1)
        p.expresion(1, ex.get(k, "feliz"))
    ancho = len(claves) * paso
    setup_render(sc, int(260 * len(claves)) + 100, 900, 24, 10, 32)
    sc.frame_set(1)
    camara((0, -max(8.6, ancho * 1.2), 1.3), (0, 0, 1.15), 40)
    sc.render.filepath = f"{out}/famosos_{grupo}.png"
    bpy.ops.render.render(write_still=True)
    if "--caras" in sys.argv:
        setup_render(sc, 600, 600, 24, 10, 32)
        for i, k in enumerate(claves):
            x = (i - k0) * paso
            camara((x + 0.25, -1.75, 2.0), (x, 0, 1.9), 55)
            sc.frame_set(1)
            sc.render.filepath = f"{out}/cara_{k}.png"
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
