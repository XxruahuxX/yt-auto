"""«La maldición del 22 de junio»: una escalera gigante de rondas (GRUPOS → FINAL) en el estadio. La Roja sube
escalón a escalón y, al llegar a CUARTOS, cae del cielo una hoja de calendario «22 JUNIO»: el golpe la tira
escaleras abajo (1986, 1996, 2002). En 2008, Casillas para dos, un chut rompe el calendario y sube hasta la final.

Formato: escalera de rondas (escalones con cartel, banderas del rival que salen al oír su nombre, calendario
que cae, rótulos grandes abajo y subtítulo arriba). Personajes y estilo propios del canal («vinilo»).

Uso: B3D_ESTILO=vinilo python -m ytauto.b3d.video_maldicion SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_maldicion --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/096_maldicion_22_junio.yaml (tiempos de las palabras medidos con Whisper)."""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from .core import key, mat, smooth, srgb
from .escenario import GY, balon, cesped, cielo, gradas, lineas, vallas
from .famosos import FAMOSOS
from .personaje import Personaje
from .pulido import finalizar
from .video_penalti import FPS, F, chute, vida
from .video_piscina import brazos_arriba

OUT = "/tmp"

# ------------------------------------------------------------------ datos (comprobados el 3-dic-2026)
# 22-6-1986 Bélgica 1-1 España (5-4 pen., Puebla) · 22-6-1996 España 0-0 Inglaterra (2-4 pen., Wembley) ·
# 22-6-2002 España 0-0 Corea del Sur (3-5 pen., Gwangju) · 22-6-2008 España 0-0 Italia (4-2 pen., Viena:
# Casillas para a De Rossi y Di Natale, Cesc marca el último). Luego Eurocopa 2008, Mundial 2010, Eurocopa 2012.
RONDAS = ["GRUPOS", "OCTAVOS", "CUARTOS", "SEMIS", "FINAL"]
COL_RONDA = [(126, 150, 178), (70, 150, 225), (246, 186, 32), (242, 118, 40), (214, 34, 48)]
YS = GY + 3.2              # centro de la escalera (la cámara mira a −y: +x sale a la izquierda)
ANCHO, FONDO, PASO = 1.3, 2.0, 0.45
YP = YS + 0.35             # por donde pisa la gente: un poco hacia la cámara
YCAL = YS - 0.55           # calendario: mitad de atrás del escalón de cuartos
YAW_SUBE = -2.35           # de tres cuartos, mirando escalera arriba (−x) y un poco a cámara
BAND = None                # mástil del rival: en el escalón de semis (se fija abajo, cuando existen X y H)
SENT = 0.48                # sentado: la raíz baja esto respecto a la superficie


def X(i):
    return 2.6 - ANCHO * i if i >= 0 else 2.6 + 1.5


def H(i):
    return PASO * (i + 1) if i >= 0 else 0.0


def P(i, dz=0.0):
    return Vector((X(i), YP, H(i) + dz))


BAND = (X(3) + 0.45, YS - 0.35, H(3))       # el rival «tapa» el paso a semis


# ------------------------------------------------------------------ texturas (PIL)
def _fuente(size):
    from PIL import ImageFont
    f = next((f for f in ("/usr/share/fonts/opentype/inter/Inter-Black.otf",
                          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/ariblk.ttf")
              if os.path.exists(f)), None)
    return ImageFont.truetype(f, size)


def _png_ronda(i):
    from PIL import Image, ImageDraw
    w, h = 700, 190
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 4, h - 4), 60, fill=(252, 252, 250, 255), outline=(20, 22, 30, 255), width=9)
    size = 112
    f = _fuente(size)
    while d.textlength(RONDAS[i], font=f) > w - 90:
        size -= 4
        f = _fuente(size)
    col = tuple(max(0, int(c * 0.55)) for c in COL_RONDA[i])
    d.text((w / 2, h / 2 + 4), RONDAS[i], font=f, fill=col if i != 2 else (200, 20, 30), anchor="mm")
    p = os.path.join(OUT, f"ronda_{i}.png")
    im.save(p)
    return p


def _png_calendario():
    from PIL import Image, ImageDraw
    w, h = 900, 1080
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 50, fill=(250, 249, 244, 255))
    d.rounded_rectangle((0, 0, w - 1, 300), 50, fill=(212, 28, 40, 255))
    d.rectangle((0, 250, w - 1, 300), fill=(212, 28, 40, 255))
    d.text((w / 2, 170), "JUNIO", font=_fuente(170), fill=(255, 255, 255), anchor="mm")
    for k in range(6):                                  # agujeros de la espiral
        d.ellipse((95 + k * 140, 40, 135 + k * 140, 80), fill=(120, 14, 22, 255))
    d.text((w / 2, 700), "22", font=_fuente(560), fill=(22, 22, 30), anchor="mm")
    p = os.path.join(OUT, "calendario.png")
    im.save(p)
    return p


def _png_bandera(clave):
    from PIL import Image, ImageDraw
    w, h = 600, 400
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    if clave == "belgica":
        for k, c in enumerate(((10, 10, 10), (253, 218, 36), (239, 51, 64))):
            d.rectangle((k * w // 3, 0, (k + 1) * w // 3, h), fill=c)
    elif clave == "italia":
        for k, c in enumerate(((0, 146, 70), (244, 244, 240), (206, 43, 55))):
            d.rectangle((k * w // 3, 0, (k + 1) * w // 3, h), fill=c)
    elif clave == "inglaterra":
        r, t = (206, 17, 36), h // 5
        d.rectangle((0, (h - t) // 2, w, (h + t) // 2), fill=r)
        d.rectangle(((w - t) // 2, 0, (w + t) // 2, h), fill=r)
    elif clave == "corea":
        im = _corea(w, h)
    elif clave == "espana":
        d.rectangle((0, 0, w, h), fill=(198, 11, 30))
        d.rectangle((0, h // 4, w, 3 * h // 4), fill=(255, 196, 0))
    p = os.path.join(OUT, f"bandera_{clave}.png")
    im.save(p)
    return p


def _corea(w, h):
    """Taegukgi: círculo rojo y azul en el centro y los cuatro trigramas en las diagonales."""
    from PIL import Image, ImageDraw
    s = 4                                                # supermuestreo
    W, Hh = w * s, h * s
    im = Image.new("RGB", (W, Hh), (255, 255, 255))
    D = Hh / 2                                           # diámetro del círculo: mitad de la altura
    ang = math.degrees(math.atan2(Hh, W))                # eje del taeguk: diagonal de la bandera
    t = Image.new("RGBA", (int(D) + 4, int(D) + 4), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    R, c = D / 2, (D + 4) / 2
    rojo, azul = (205, 46, 58), (0, 71, 160)
    td.pieslice((c - R, c - R, c + R, c + R), 180, 360, fill=rojo)
    td.pieslice((c - R, c - R, c + R, c + R), 0, 180, fill=azul)
    td.ellipse((c - R, c - R / 2, c, c + R / 2), fill=azul)          # la «S»: cada mitad invade a la otra
    td.ellipse((c, c - R / 2, c + R, c + R / 2), fill=rojo)
    t = t.rotate(ang, resample=Image.BICUBIC)
    im.paste(t, (int(W / 2 - t.width / 2), int(Hh / 2 - t.height / 2)), t)
    u = Hh / 2                                           # unidad: la mitad de la altura
    bl, bw, gap = u / 2, u / 12, u / 24

    def trigrama(barras):                                # barras: 1 entera, 0 partida (de dentro a fuera)
        g = Image.new("RGBA", (int(bl) + 4, int(3 * bw + 2 * gap) + 4), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for k, b in enumerate(barras):
            y0 = 2 + k * (bw + gap)
            if b:
                gd.rectangle((2, y0, 2 + bl, y0 + bw), fill=(0, 0, 0))
            else:
                gd.rectangle((2, y0, 2 + bl / 2 - gap / 2, y0 + bw), fill=(0, 0, 0))
                gd.rectangle((2 + bl / 2 + gap / 2, y0, 2 + bl, y0 + bw), fill=(0, 0, 0))
        return g
    dist = u * 0.75 + (3 * bw + 2 * gap) / 2
    for barras, sx, sy in (((1, 1, 1), -1, -1), ((0, 0, 0), 1, 1), ((0, 1, 0), 1, -1), ((1, 0, 1), -1, 1)):
        a = math.atan2(sy * Hh, sx * W)
        cx, cy = W / 2 + dist * math.cos(a), Hh / 2 + dist * math.sin(a)
        g = trigrama(barras).rotate(-math.degrees(a) + 90, resample=Image.BICUBIC, expand=True)
        im.paste(g, (int(cx - g.width / 2), int(cy - g.height / 2)), g)
    return im.resize((w, h), Image.LANCZOS)


def _mat_img(nombre, png, emit=0.3, rough=0.35, alpha=True):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt, ln = m.node_tree.nodes, m.node_tree.links
    b = nt["Principled BSDF"]
    tx = nt.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(png)
    tx.extension = "CLIP"
    ln.new(tx.outputs["Color"], b.inputs["Base Color"])
    ln.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = rough
    if alpha:
        ln.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    return m


def _metal(nombre, col, rough=0.22):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(*col), 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    return m


def _plano(nombre, w, h, m, loc, rot=(math.pi / 2, 0, math.pi), u0=0.0, u1=1.0, parent=None):
    """Plano w×h mirando a +y (a cámara) con la imagen al derecho: u crece hacia −x, que en cámara es la derecha.
    u0 va en el borde izquierdo visto desde cámara y u1 en el derecho."""
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [],
                   [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in enumerate(((u0, 0), (u1, 0), (u1, 1), (u0, 1))):
        uv.data[li].uv = (u, v)
    me.materials.append(m)
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if parent is not None:
        o.parent = parent
    return o


# ------------------------------------------------------------------ atrezo
def escalera(copa_arriba=True):
    """Cinco escalones de colores con su cartel delante. Devuelve los materiales de los carteles."""
    carteles = []
    for i in range(5):
        x, h = X(i), H(i)
        bpy.ops.mesh.primitive_cube_add(location=(x, YS, h / 2))
        o = bpy.context.active_object
        o.name = f"escalon_{i}"
        o.scale = (ANCHO / 2, FONDO / 2, h / 2)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.data.materials.append(mat(f"esc_{i}", srgb(*COL_RONDA[i]), 0.42, coat=0.35))
        bv = o.modifiers.new("bisel", "BEVEL")
        bv.width, bv.segments = 0.05, 3
        m = _mat_img(f"cartel_ronda_{i}", _png_ronda(i), emit=0.35)
        _plano(f"cartel_{i}", 1.12, 0.304, m, (x, YS + FONDO / 2 + 0.006, h - 0.21))
        carteles.append(m)
    if copa_arriba:
        copa_euro("copa_meta", (X(4), YS - 0.45, H(4)), 1.0)
    return carteles


def calendario(nombre, loc, partido=False, escala=1.3):
    """Hoja de calendario «22 JUNIO» de pie (1,5 × 1,8 m por `escala`). Con partido=True son dos mitades."""
    png = _png_calendario()
    m_img = _mat_img(nombre + "_img", png, emit=0.25, alpha=False)
    m_lomo = mat("cal_lomo", srgb(236, 234, 226), 0.6)
    m_aro = _metal("cal_aro", (190, 190, 196), 0.3)
    bpy.ops.object.empty_add(location=loc)
    root = bpy.context.active_object
    root.name = nombre
    root.scale = (escala, escala, escala)
    mitades = []
    for k, (x0, x1) in enumerate(((-0.75, 0.0), (0.0, 0.75)) if partido else ((-0.75, 0.75),)):
        bpy.ops.object.empty_add(location=(0, 0, 0))
        e = bpy.context.active_object
        e.name = f"{nombre}_m{k}"
        e.parent = root
        e.location = ((x0 + x1) / 2, 0, 0.9)
        w = x1 - x0
        bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))
        c = bpy.context.active_object
        c.name = f"{nombre}_carton{k}"
        c.scale = (w / 2, 0.05, 0.9)
        c.data.materials.append(m_lomo)
        c.parent = e
        u0, u1 = (0.75 - x1) / 1.5, (0.75 - x0) / 1.5          # +x sale a la izquierda en cámara
        _plano(f"{nombre}_cara{k}", w, 1.8, m_img, (0, 0.052, 0), u0=u0, u1=u1, parent=e)
        for j in range(3):                                # aros de la espiral
            bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.012,
                                             location=(x0 + w * (j + 0.5) / 3 - (x0 + x1) / 2, 0, 0.9))
            a = bpy.context.active_object
            a.name = f"{nombre}_aro{k}{j}"
            a.rotation_euler = (0, math.pi / 2, 0)
            a.data.materials.append(m_aro)
            smooth(a)
            a.parent = e
        mitades.append(e)
    return root, mitades


def caer_calendario(root, f, desde=12.0):
    """El calendario cae del cielo y aterriza en f con un rebote de «¡pum!»."""
    loc, e = root.location.copy(), root.scale.x
    key(root, f - 9, location=loc + Vector((0, 0, desde)), scale=(e, e, e))
    key(root, f, location=loc, scale=(1.06 * e, 1.06 * e, 0.86 * e))
    key(root, f + 3, location=loc, scale=(0.97 * e, 0.97 * e, 1.05 * e))
    key(root, f + 7, location=loc, scale=(e, e, e))
    for fc in _fcs(root):
        for kp in fc.keyframe_points:
            if kp.co.x <= f:
                kp.interpolation = "QUAD"
                kp.easing = "EASE_IN"


def bandera(nombre, clave, loc, f_in, f_fuera=None):
    """Mástil con bandera ondeando que sale con un «pop» en f_in."""
    bpy.ops.object.empty_add(location=loc)
    root = bpy.context.active_object
    root.name = nombre
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=1.75, location=(0, 0, 0.875), vertices=16)
    pm = bpy.context.active_object
    pm.name = nombre + "_mastil"
    pm.data.materials.append(_metal("mastil", (215, 215, 220), 0.3))
    pm.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, 0, 1.77))
    bola_ = bpy.context.active_object
    bola_.data.materials.append(_metal("mastil_oro", (255, 200, 60), 0.25))
    smooth(bola_)
    bola_.parent = root
    nu, nv, w, h = 24, 14, 0.96, 0.64
    verts, faces = [], []
    for j in range(nv + 1):                         # ondea hacia −x (derecha en cámara): se ve el anverso
        for i in range(nu + 1):
            verts.append((-0.03 - w * i / nu, 0, 1.72 - h + h * j / nv))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    me = bpy.data.meshes.new(nombre + "_tela")
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uv.data[li].uv = ((vi % (nu + 1)) / nu, (vi // (nu + 1)) / nv)
    m = _mat_img("bandera_" + clave, _png_bandera(clave), emit=0.2, rough=0.6, alpha=False)
    m.use_backface_culling = False
    me.materials.append(m)
    tela = bpy.data.objects.new(nombre + "_tela", me)
    bpy.context.scene.collection.objects.link(tela)
    tela.parent = root
    vg = tela.vertex_groups.new(name="ondea")
    for vi, v in enumerate(verts):
        vg.add([vi], min(1.0, (abs(v[0]) / w) ** 1.2), "REPLACE")
    wv = tela.modifiers.new("ondea", "WAVE")
    wv.use_normal, wv.use_normal_x, wv.use_normal_z = True, False, False
    wv.use_normal_y = True
    wv.use_x, wv.use_y = True, False
    wv.height, wv.width, wv.narrowness, wv.speed = 0.07, 0.42, 1.4, 0.035
    wv.vertex_group = "ondea"
    if f_in > 1:
        key(root, f_in - 1, scale=(0.001, 0.001, 0.001))
        key(root, f_in + 4, scale=(1.15, 1.15, 1.15))
        key(root, f_in + 8, scale=(1, 1, 1))
    if f_fuera is not None:
        key(root, f_fuera, scale=(1, 1, 1))
        key(root, f_fuera + 5, scale=(0.001, 0.001, 0.001))
    return root


def _torno(nombre, perfil, m, segs=48, loc=(0, 0, 0), parent=None):
    """Sólido de revolución alrededor de z a partir de [(radio, z)]."""
    verts, faces = [], []
    n = len(perfil)
    for s in range(segs):
        a = 2 * math.pi * s / segs
        for r, z in perfil:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for s in range(segs):
        s2 = (s + 1) % segs
        for k in range(n - 1):
            faces.append((s * n + k, s2 * n + k, s2 * n + k + 1, s * n + k + 1))
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


def copa_euro(nombre, loc, s=1.0):
    """Copa de plata alta y lisa (trofeo de la Eurocopa, estilizado)."""
    bpy.ops.object.empty_add(location=loc)
    root = bpy.context.active_object
    root.name = nombre
    root.scale = (s, s, s)
    perfil = [(0.0, 0.0), (0.15, 0.0), (0.15, 0.05), (0.11, 0.07), (0.06, 0.12), (0.045, 0.24), (0.06, 0.32),
              (0.12, 0.44), (0.16, 0.58), (0.165, 0.64), (0.15, 0.645), (0.0, 0.645)]
    _torno(nombre + "_cuerpo", perfil, _metal("plata", (225, 228, 236), 0.16), parent=root)
    return root


def copa_mundo(nombre, loc, s=1.0):
    """Copa dorada con base de dos anillos verdes y un globo arriba (estilizada)."""
    bpy.ops.object.empty_add(location=loc)
    root = bpy.context.active_object
    root.name = nombre
    root.scale = (s, s, s)
    oro = _metal("oro", (255, 196, 70), 0.24)
    verde = mat("malaquita", srgb(20, 120, 70), 0.3, coat=0.6)
    _torno(nombre + "_base", [(0, 0), (0.13, 0), (0.13, 0.1), (0, 0.1)], oro, parent=root)
    for k, z in enumerate((0.03, 0.07)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.016, location=(0, 0, z))
        t = bpy.context.active_object
        t.name = f"{nombre}_anillo{k}"
        t.data.materials.append(verde)
        smooth(t)
        t.parent = root
    perfil = [(0.0, 0.1), (0.12, 0.1), (0.1, 0.16), (0.07, 0.26), (0.055, 0.36), (0.07, 0.44), (0.1, 0.5),
              (0.0, 0.5)]
    _torno(nombre + "_cuerpo", perfil, oro, parent=root)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.115, location=(0, 0, 0.6), segments=32, ring_count=16)
    g = bpy.context.active_object
    g.name = nombre + "_globo"
    g.data.materials.append(oro)
    smooth(g)
    g.parent = root
    return root


def aparecer(o, f, s=1.0):
    key(o, f - 1, scale=(0.001, 0.001, 0.001))
    key(o, f + 4, scale=(1.2 * s, 1.2 * s, 1.2 * s))
    key(o, f + 8, scale=(s, s, s))


def _fcs(o):
    from .core import all_fcurves
    return all_fcurves(o)


def oculto(o, f):
    """Lejos de cámara hasta el fotograma f (interpolación constante): para objetos que entran luego."""
    key(o, 1, location=Vector((0, 0, -30)))
    key(o, f, location=Vector((0, 0, -30)))
    for fc in _fcs(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


def confeti_desde(centro, radio, alto, n, f0, f1, semilla, colores=None):
    """Confeti de estilo.py, pero invisible antes de f0 (si no, se ve quieto en el aire desde el principio)."""
    from .estilo import confeti
    col = confeti(centro, radio, alto, n, f0, f1, semilla, colores)
    if f0 > 1:
        for o in col.objects:
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=1)
            o.keyframe_insert("hide_render", frame=f0 - 1)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f0)
    return col


# ------------------------------------------------------------------ personajes y movimientos
def roja():
    """La Roja: un jugador genérico de España (no es nadie en concreto)."""
    return Personaje("roja", kit=(200, 18, 34), num="10", pelo="raya", pelo_col=(40, 26, 18), piel=(234, 188, 150),
                     ojos=(70, 45, 25), pantalon=(20, 32, 96), medias=(20, 32, 96), ribete=(250, 204, 40)).build()


def de_pie(p, f, loc, yaw=YAW_SUBE):
    p.place(tuple(loc), yaw, f)
    p.reposo(f)


def saltar(p, f0, a, b, dur=10, alto=0.45, yaw=YAW_SUBE):
    """Se agacha (f0..f0+3), salta de a a b en `dur` fotogramas y amortigua. Devuelve el fotograma final."""
    a, b = Vector(a), Vector(b)
    p.place(tuple(a), yaw, f0)
    p.reposo(f0)
    p.pose(f0 + 3, hips=(-0.55, -0.55), knees=(1.0, 1.0), shoulders=((0.55, 0.3), (0.55, -0.3)),
           elbows=(-0.3, -0.3), lean=0.3, pelvis_z=-0.16)
    fa, fb = f0 + 3, f0 + 3 + dur
    fm = (fa + fb) // 2
    key(p.root, fa, location=a)
    key(p.root, fm, location=(a + b) / 2 + Vector((0, 0, alto + abs(b.z - a.z) / 2)))
    key(p.root, fb, location=b)
    p.pose(fa + 2, hips=(-0.2, -0.2), knees=(0.25, 0.25), shoulders=((-2.5, 0.35), (-2.5, -0.35)),
           elbows=(-0.2, -0.2), lean=0.05)
    p.pose(fm, hips=(-0.95, -0.55), knees=(1.4, 1.0), shoulders=((-2.2, 0.7), (-2.2, -0.7)), elbows=(-0.4, -0.4),
           lean=0.15)
    p.pose(fb, hips=(-0.5, -0.5), knees=(0.95, 0.95), shoulders=((0.3, 0.6), (0.3, -0.6)), elbows=(-0.3, -0.3),
           lean=0.25, pelvis_z=-0.15)
    p.reposo(fb + 5)
    return fb + 5


def caer_escaleras(p, f0, i, yaw=YAW_SUBE, seed=0):
    """El golpe le hace resbalar: cae sentado y baja de culo, botando escalón a escalón hasta el césped."""
    p.expresion(f0, "sorpresa")
    p.mirar(f0, 0.0, 0.3)
    key(p.root, f0, location=P(i), rotation_euler=(0, 0, yaw))
    p.pose(f0, shoulders=((-0.3, 0.4), (-0.3, -0.4)), elbows=(-0.3, -0.3))
    f = f0 + 3
    sent = dict(hips=(-1.5, -1.45), knees=(0.2, 0.3), lean=-0.12)
    key(p.root, f, location=P(i, -SENT))
    p.pose(f, shoulders=((-2.6, 0.5), (-2.6, -0.5)), elbows=(-0.3, -0.3), **sent)
    prev = P(i, -SENT)
    k = 0
    for j in range(i - 1, -2, -1):
        nxt = Vector((X(j), YP, H(j) - SENT)) if j >= 0 else Vector((X(-1), YP + 0.15, -SENT))
        key(p.root, f + 3, location=(prev + nxt) / 2 + Vector((0, 0, 0.16)))
        key(p.root, f + 6, location=nxt)
        sw = 0.5 if k % 2 else -0.5
        p.pose(f + 3, shoulders=((-2.4 + sw, 0.9), (-2.4 - sw, -0.9)), elbows=(-0.2, -0.2), **sent)
        p.pose(f + 6, shoulders=((-1.6 - sw, 0.6), (-1.6 + sw, -0.6)), elbows=(-0.4, -0.4), **sent)
        p.expresion(f + 6, "dolor" if k % 2 == 0 else "sorpresa")
        prev, f, k = nxt, f + 6, k + 1
    p.pose(f + 4, shoulders=((0.1, 0.25), (0.1, -0.25)), elbows=(-0.5, -0.5), **sent)
    p.expresion(f + 5, "triste")
    p.mirar(f + 5, 0.0, -0.25)
    p.cabeza(f + 5, 0.0, -0.2, 0.0)
    return f + 5


def temblor(cm, f0, n=10, amp=0.07, seed=1):
    """Golpe de cámara (sobre el movimiento que ya tenga, con delta_location)."""
    rng = random.Random(seed)
    key(cm, f0 - 1, delta_location=(0, 0, 0))
    for k in range(n):
        a = amp * (1 - k / n)
        key(cm, f0 + k, delta_location=(rng.uniform(-a, a), rng.uniform(-a, a) * 0.5, rng.uniform(-a, a)))
    key(cm, f0 + n, delta_location=(0, 0, 0))


def camara(sc, nm, claves, lens=30):
    """Cámara con varias claves [(t, posición, objetivo)] (Bézier entre claves)."""
    bpy.ops.object.camera_add()
    cm = bpy.context.active_object
    cm.name = nm
    cm.data.lens = lens
    bpy.ops.object.empty_add(location=claves[0][2])
    tr = bpy.context.active_object
    tr.name = nm + "_mira"
    c = cm.constraints.new("TRACK_TO")
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    c.target = tr
    for t, pos, tgt in claves:
        key(cm, F(t), location=Vector(pos))
        key(tr, F(t), location=Vector(tgt))
    sc.camera = cm
    return cm


def estadio():
    cielo()
    cesped()
    lineas()
    vallas(OUT)
    gradas()


def pulso_cartel(m, f, fuerza=2.2):
    """El cartel de una ronda se ilumina un momento."""
    b = m.node_tree.nodes["Principled BSDF"]
    s = b.inputs["Emission Strength"]
    for ff, v in ((f - 1, 0.35), (f + 3, fuerza), (f + 12, fuerza * 0.8), (f + 20, 0.35)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=ff)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    p = roja()
    de_pie(p, 1, Vector((3.4, YS + 1.5, 0)), math.pi - 0.45)      # al pie de la escalera, mirando a cámara
    p.expresion(1, "neutral")
    p.cabeza(F(2.9), 0.55, 0.18, 0.0)                             # «…y las tres»: mira escalera arriba
    p.mirar(F(2.9), 0.35, 0.2)
    p.expresion(F(4.85), "sorpresa")
    p.mirar(F(4.85), 0.3, 0.3)
    brazos_arriba(p, F(5.05), 2.2)
    brazos_arriba(p, F(5.4), 2.7, 0.15)
    vida(p, dur, 11, skip=((4.7, 5.6),))
    carteles = escalera()
    pulso_cartel(carteles[2], F(1.55))
    cal, _ = calendario("cal", (X(2), YCAL, H(2)))
    caer_calendario(cal, F(5.0))
    estadio()
    cm = camara(sc, "c1", [(0, (4.3, YS + 5.0, 1.9), (3.0, YS + 1.2, 1.7)),
                           (2.6, (4.2, YS + 5.6, 2.3), (2.2, YS + 0.6, 1.8)),
                           (dur, (3.6, YS + 6.8, 2.8), (1.6, YS - 0.1, 2.1))], lens=26)
    temblor(cm, F(5.0), 12, 0.09)


def _era(sc, dur, rival, i0, t_salto, t_rival, t_pum, cam, lens=28, seed=0, final=None):
    """Plantilla de 1986/1996/2002: sube hasta cuartos, sale la bandera del rival, cae el calendario y baja
    rodando. cam: claves de cámara. final: expresión del último tramo."""
    p = roja()
    de_pie(p, 1, P(i0))
    p.expresion(1, "feliz")
    f = F(t_salto)
    for i in range(i0, 2):
        f = saltar(p, f, P(i), P(i + 1))
        f += 2
    p.expresion(F(t_rival), "sorpresa")
    p.mirar(F(t_rival), 0.45, 0.05)
    p.cabeza(F(t_rival), 0.35, 0.0, 0.0)
    p.mirar(F(t_rival) + 12, 0.0, 0.0)
    p.cabeza(F(t_rival) + 12, 0.0, 0.0, 0.0)
    p.expresion(F(t_rival) + 12, "neutral")
    fin = caer_escaleras(p, F(t_pum) + 2, 2, seed=seed)
    if final:
        p.expresion(fin + 6, final)
    vida(p, dur, 20 + seed, skip=((t_pum - 0.3, dur),))
    escalera()
    bandera("band", rival, BAND, F(t_rival))
    cal, _ = calendario("cal", (X(2) - 0.05, YCAL, H(2)))
    caer_calendario(cal, F(t_pum))
    estadio()
    cm = camara(sc, "c1", cam, lens=lens)
    temblor(cm, F(t_pum), 12, 0.08, seed)


def s_y1986(sc, dur):
    _era(sc, dur, "belgica", 0, 0.75, 3.5, 4.25,
         [(0, (X(0) + 1.5, YS + 4.9, 2.7), (X(0) - 0.3, YP, 1.35)),
          (2.6, (X(1) + 1.0, YS + 5.2, 3.3), (X(1.8), YP, 2.1)),
          (4.3, (X(1) + 1.0, YS + 5.3, 3.3), (X(1.7), YP, 2.0)),
          (dur, (X(0) + 1.3, YS + 6.0, 2.7), (X(0) + 0.5, YP, 0.95))], lens=30, seed=1)


def s_y1996(sc, dur):
    _era(sc, dur, "inglaterra", 1, 0.6, 2.7, 3.45,
         [(0, (X(1) + 0.4, YS + 5.6, 2.3), (X(2) - 0.4, YP, 2.2)),
          (3.5, (X(1) + 0.5, YS + 5.7, 2.4), (X(2) - 0.3, YP, 2.15)),
          (dur, (X(0) + 0.9, YS + 6.3, 2.3), (X(0) + 0.7, YP, 0.95))], lens=29, seed=2)


def s_y2002(sc, dur):
    _era(sc, dur, "corea", 1, 0.5, 2.15, 3.05,
         [(0, (X(0) + 1.0, YS + 5.0, 1.1), (X(1.7), YP, 2.15)),
          (3.1, (X(0) + 1.0, YS + 5.0, 1.1), (X(1.7), YP, 2.1)),
          (dur, (X(0) + 2.4, YS + 4.7, 1.0), (X(0) + 1.15, YP, 0.85))], lens=27, seed=3, final="triste")


def s_y2008(sc, dur):
    p = roja()
    de_pie(p, 1, P(1))
    p.expresion(1, "neutral")
    f = saltar(p, F(0.85), P(1), P(2))
    p.expresion(f, "neutral")
    p.mirar(F(2.15), 0.45, 0.05)
    p.cabeza(F(2.15), 0.35, 0.0, 0.0)
    p.mirar(F(2.75), 0.0, 0.35)                    # «¿la fecha?»: mira arriba
    p.cabeza(F(2.75), 0.0, 0.25, 0.0)
    p.expresion(F(3.43), "sorpresa")
    brazos_arriba(p, F(3.5), 1.9)
    p.pose(F(4.0), shoulders=((0.2, 0.3), (0.2, -0.3)), elbows=(-0.4, -0.4))
    p.expresion(F(4.0), "triste")
    p.mirar(F(4.0), 0.0, 0.0)
    p.cabeza(F(4.0), 0.0, 0.0, 0.0)
    p.expresion(F(4.65), "enfadado")               # «penaltis…»: esta vez no
    p.pose(F(4.75), shoulders=((-0.6, 0.35), (-0.6, -0.35)), elbows=(-1.9, -1.9), lean=0.08)
    key(p.root, F(4.6), rotation_euler=(0, 0, YAW_SUBE))
    key(p.root, F(4.95), rotation_euler=(0, 0, math.pi - 0.35))      # se gira hacia la cámara
    vida(p, dur, 31, skip=((3.3, 3.9),))
    escalera()
    bandera("band", "italia", BAND, F(2.13))
    cal, _ = calendario("cal", (X(2) - 0.05, YCAL, H(2)))
    caer_calendario(cal, F(3.43))
    estadio()
    cm = camara(sc, "c1", [(0, (X(1) + 1.3, YS + 4.8, 2.9), (X(1.5), YP, 1.8)),
                           (2.6, (X(2) + 1.2, YS + 4.9, 3.0), (X(2) - 0.2, YP - 0.3, 2.3)),
                           (dur, (X(2) + 0.45, YP + 2.8, 2.85), (X(2) - 0.05, YP - 0.2, 2.55))], lens=30)
    temblor(cm, F(3.43), 12, 0.08, 4)


def s_rompe(sc, dur):
    p = roja()
    loc = P(2) + Vector((0.42, 0.05, 0))
    dx, dy = (X(2) - 0.05) - loc.x, YCAL - loc.y
    yaw_cal = math.atan2(dx, -dy)                   # mirando al calendario (de espaldas, un poco de lado)
    p.place(tuple(loc), math.pi - 0.35, 1)
    p.reposo(1)
    p.expresion(1, "enfadado")
    key(p.root, F(1.25), rotation_euler=(0, 0, math.pi - 0.35))
    key(p.root, F(1.6), rotation_euler=(0, 0, yaw_cal))
    chute(p, F(1.75), tuple(loc), yaw_cal)
    key(p.root, F(2.9), rotation_euler=(0, 0, yaw_cal))
    key(p.root, F(3.3), rotation_euler=(0, 0, math.pi - 0.2))
    p.expresion(F(3.25), "grito")
    brazos_arriba(p, F(3.35), 2.5)
    for k in range(5):
        brazos_arriba(p, F(3.55) + 5 * k, 2.9 if k % 2 else 2.4, 0.2 if k % 2 else -0.2)
        key(p.root, F(3.55) + 5 * k, location=loc + Vector((0, 0, 0.14 if k % 2 else 0.0)))
    vida(p, dur, 41)
    cas = FAMOSOS["casillas"]()
    cl = Vector((X(2) - 0.5, YS + 0.75, H(2)))          # a un lado: no tapa el calendario
    cas.place(tuple(cl), math.pi, 1)
    cas.pose(1, hips=(-0.25, -0.25), knees=(0.5, 0.5), shoulders=((-0.6, 0.6), (-0.6, -0.6)), elbows=(-0.5, -0.5),
             lean=0.25, pelvis_z=-0.08)
    cas.expresion(1, "enfadado")
    for t, lado in ((0.5, 1), (1.05, -1)):          # dos paradas: estirada a un lado y a otro
        f = F(t)
        key(cas.root, f - 4, location=cl, rotation_euler=(0, 0, math.pi))
        key(cas.root, f, location=cl + Vector((-0.25 * lado, 0, 0.12)), rotation_euler=(0, 0.45 * lado, math.pi))
        cas.pose(f, hips=(-0.1, -0.1), knees=(0.15, 0.15), shoulders=((-2.6, 0.9), (-2.6, -0.9)),
                 elbows=(-0.1, -0.1), lean=0.0)
        key(cas.root, f + 7, location=cl, rotation_euler=(0, 0, math.pi))
        cas.pose(f + 7, hips=(-0.25, -0.25), knees=(0.5, 0.5), shoulders=((-0.6, 0.6), (-0.6, -0.6)),
                 elbows=(-0.5, -0.5), lean=0.25, pelvis_z=-0.08)
    cas.expresion(F(3.25), "feliz")
    brazos_arriba(cas, F(3.4), 2.6)
    brazos_arriba(cas, F(3.8), 2.9, 0.2)
    vida(cas, dur, 42)
    for k, (t, lado) in enumerate(((0.5, 1), (1.05, -1))):     # balones que llegan y salen despejados
        b = balon((0, 0, -5))
        b.name = f"balon_parada{k}"
        mano = cl + Vector((-0.55 * lado, 0.35, 1.75))
        oculto(b, F(t) - 9)
        key(b, F(t) - 8, location=mano + Vector((-2.6 * lado, 2.2, -0.7)), rotation_euler=(0, 0, 0))
        key(b, F(t), location=mano, rotation_euler=(3, 1, 0))
        key(b, F(t) + 10, location=mano + Vector((-4.0 * lado, 3.0, 4.0)), rotation_euler=(6, 2, 0))
    b = balon((0, 0, -5))                           # el chut de Cesc: atraviesa el calendario
    b.name = "balon_cesc"
    pie = loc + Vector((0.05, -0.1, 0.11))
    key(b, F(1.75), location=pie, rotation_euler=(0, 0, 0))
    key(b, F(2.15), location=Vector((X(2) - 0.05, YCAL + 0.18, H(2) + 1.25)), rotation_euler=(-6, 0, 0))
    key(b, F(3.2), location=Vector((X(2) - 0.05, YCAL - 0.5, H(2) + 1.3)), rotation_euler=(-8, 0, 0))
    key(b, F(3.7), location=Vector((X(2) - 0.05, YCAL - 3.0, H(2) + 2.4)), rotation_euler=(-12, 0, 0))
    escalera()
    bandera("band", "italia", BAND, 1, F(3.3))
    cal, mitades = calendario("cal", (X(2) - 0.05, YCAL, H(2)), partido=True)
    for k, (e, lado) in enumerate(zip(mitades, (-1, 1))):
        x0 = e.location.copy()
        key(e, F(2.15), location=x0, rotation_euler=(0, 0, 0))
        key(e, F(2.3), location=x0 + Vector((0, -0.05, 0)), rotation_euler=(-0.06, 0, 0.03 * lado))   # «¡crac!»
        key(e, F(3.15), location=x0, rotation_euler=(0, 0, 0))
        key(e, F(3.6), location=x0 + Vector((0.75 * lado, -0.4, 0.25)), rotation_euler=(-0.4, 0.9 * lado, 0.5 * lado))
        key(e, F(4.3), location=x0 + Vector((1.5 * lado, -1.4, -2.6)), rotation_euler=(-1.4, 1.9 * lado, 1.2 * lado))
    confeti_desde((X(2), YS, H(2)), 3.0, 4.0, 220, F(3.3), F(dur) + 24, 5)
    estadio()
    cm = camara(sc, "c1", [(0, (X(2) + 0.25, YS + 5.8, 4.3), (X(2), YS - 0.3, 2.35)),
                           (dur, (X(2) + 0.15, YS + 5.3, 4.1), (X(2), YS - 0.3, 2.45))], lens=27)
    temblor(cm, F(3.2), 10, 0.06, 5)


def s_titulos(sc, dur):
    p = roja()
    de_pie(p, 1, P(2), YAW_SUBE)
    p.expresion(1, "feliz")
    f = saltar(p, F(0.25), P(2), P(3), dur=9)
    f = saltar(p, f, P(3), P(4), dur=9)
    key(p.root, f, rotation_euler=(0, 0, YAW_SUBE))
    key(p.root, f + 6, rotation_euler=(0, 0, math.pi - 0.3))
    p.expresion(f + 4, "grito")
    atras = Vector((X(4) - 0.15, YS - 0.35, H(4)))
    key(p.root, f + 2, location=P(4))
    key(p.root, f + 9, location=atras)               # se coloca detrás de las copas
    for k in range(9):
        fk = F(2.05) + 6 * k
        brazos_arriba(p, fk, 2.9 if k % 2 else 2.4, 0.2 if k % 2 else -0.2)
        key(p.root, fk, location=atras + Vector((0, 0, 0.16 if k % 2 else 0.0)))
    vida(p, dur, 51)
    escalera(copa_arriba=False)
    for nombre, fn, dx, t in (("copa2008", copa_euro, 0.45, 2.09), ("copa2010", copa_mundo, 0.0, 2.83),
                              ("copa2012", copa_euro, -0.45, 3.55)):
        c = fn(nombre, (X(4) + dx, YS + 0.55, H(4)), 1.0)
        aparecer(c, F(t))
    confeti_desde((X(4), YS, H(4)), 3.0, 4.5, 240, F(1.2), F(dur) + 24, 6)
    estadio()
    camara(sc, "c1", [(0, (X(2.5) + 0.8, YS + 5.6, 2.6), (X(3), YS, 2.2)),
                      (1.6, (X(4) + 1.0, YS + 5.0, 3.4), (X(4), YS - 0.1, 2.95)),
                      (dur, (X(4) + 0.8, YS + 4.6, 3.45), (X(4), YS - 0.1, 3.0))], lens=30)


def s_cierre(sc, dur):
    p = roja()
    p.place((X(4) - 0.15, YS - 0.35, H(4)), math.pi - 0.15, 1)
    p.reposo(1)
    p.expresion(1, "picaro")
    p.pose(F(0.9), shoulders=((0.1, 0.25), (-1.45, -0.12)), elbows=(-0.3, -0.08))     # señala a cámara
    p.cabeza(F(0.9), 0.0, 0.05, 0.12)
    p.expresion(F(1.6), "feliz")
    p.pose(F(2.6), shoulders=((0.1, 0.25), (-1.45, -0.12)), elbows=(-0.3, -0.08))
    vida(p, dur, 61)
    escalera(copa_arriba=False)
    for nombre, fn, dx in (("copa2008", copa_euro, 0.45), ("copa2010", copa_mundo, 0.0), ("copa2012", copa_euro, -0.45)):
        fn(nombre, (X(4) + dx, YS + 0.55, H(4)), 1.0)
    confeti_desde((X(4), YS, H(4)), 3.0, 4.5, 200, 1, F(dur) + 24, 7)
    estadio()
    camara(sc, "c1", [(0, (X(4) + 0.2, YS + 3.6, H(4) + 1.75), (X(4) - 0.1, YS - 0.35, H(4) + 1.45)),
                      (dur, (X(4) + 0.12, YS + 3.2, H(4) + 1.7), (X(4) - 0.12, YS - 0.35, H(4) + 1.5))], lens=34)


ESCENAS = {"gancho": s_gancho, "y1986": s_y1986, "y1996": s_y1996, "y2002": s_y2002, "y2008": s_y2008,
           "rompe": s_rompe, "titulos": s_titulos, "cierre": s_cierre}

# rótulos grandes de cada escena: [(texto, color, entra, sale)]
ROTULOS = {
    "gancho": [("22 DE JUNIO", "rojo", 5.0, None)],
    "y1986": [("1986 · BÉLGICA", "blanco", 0.2, 4.9), ("¡FUERA!", "rojo", 5.0, None)],
    "y1996": [("1996 · INGLATERRA", "blanco", 0.2, 4.0), ("¡FUERA!", "rojo", 4.1, None)],
    "y2002": [("2002 · COREA DEL SUR", "blanco", 0.2, 3.75), ("¡OTRA VEZ!", "rojo", 3.85, None)],
    "y2008": [("2008 · ITALIA", "blanco", 0.2, 3.3), ("22 DE JUNIO", "rojo", 3.45, None)],
    "rompe": [("CASILLAS PARA 2", "amarillo", 0.5, 1.7), ("¡MALDICIÓN ROTA!", "amarillo", 3.2, None)],
    "titulos": [("2008", "amarillo", 2.09, 2.75), ("2010", "amarillo", 2.83, 3.45), ("2012", "amarillo", 3.55, None)],
    "cierre": [("¿SÍ O NO?", "verde", 1.6, None)],
}


def main():
    global OUT
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], FPS)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (540, 960)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False)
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
