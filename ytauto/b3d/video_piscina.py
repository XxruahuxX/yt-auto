"""«¿Quién tiene más Eurocopas?»: seis selecciones de pie en pedestales dentro de un estadio inundado. El agua
sube y se hunden por orden: cuantas menos Eurocopas, más bajo el pedestal y antes al agua.

Formato: reto de eliminación con agua que sube (pedestales con el número de títulos, flotador, burbujas,
rótulos grandes abajo y subtítulo arriba). Personajes y estilo propios del canal («vinilo», estilo.py).

Uso: B3D_ESTILO=vinilo python -m ytauto.b3d.video_piscina SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
Guion y voz: guiones/095_eurocopas_piscina.yaml. Los rótulos se añaden después con
`python -m ytauto.b3d.video_piscina --rotulos SALIDA_DIR ESCENA` (ver ROTULOS)."""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from .core import all_fcurves, key, mat, smooth, srgb
from .escenario import GY, HALF_W, cesped, cielo, gradas, lineas, vallas
from .famosos import FAMOSOS
from .personaje import Personaje
from .pulido import finalizar
from .video_penalti import FPS, F, camera, vida

OUT = "/tmp"

# ------------------------------------------------------------------ datos (comprobados el 3-dic-2026)
# Eurocopas: España 1964, 2008, 2012, 2024 · Alemania 1972, 1980, 1996 · Italia 1968, 2020 ·
# Francia 1984, 2000 · Portugal 2016 · Inglaterra ninguna (perdió las finales de 2020 y 2024).
Y0 = GY + 3.0            # fila de pedestales, 3 m por delante de la línea de gol (la portería no se pone)


def _y(x):
    return Y0 - 0.8 * (1 - (x / 3.2) ** 2)          # arco: los del centro un poco más atrás


EQUIPOS = {  # clave: (cartel, títulos, x, color del cartel)
    "inglaterra": ("INGLATERRA", 0, 3.0, (24, 30, 72)),      # la cámara mira a −y: +x sale a la izquierda
    "portugal": ("PORTUGAL", 1, 1.8, (200, 16, 46)),
    "francia": ("FRANCIA", 2, 0.6, (22, 36, 92)),
    "italia": ("ITALIA", 2, -0.6, (20, 90, 190)),
    "alemania": ("ALEMANIA", 3, -1.8, (30, 30, 34)),
    "espana": ("ESPAÑA", 4, -3.0, (190, 18, 32)),
}


def alto(titulos):
    """Altura del pedestal: más títulos, más alto (Inglaterra no tiene: va en flotador)."""
    return 0.55 + 0.33 * titulos


def jugador(clave):
    if clave == "inglaterra":
        return FAMOSOS["kane"]()
    if clave == "portugal":
        return FAMOSOS["cr7"]()
    if clave == "francia":
        return FAMOSOS["mbappe"]()
    if clave == "espana":
        return FAMOSOS["lamine"]()
    if clave == "italia":
        return Personaje("italia", kit=(20, 90, 190), num="10", pelo="raya", pelo_col=(40, 28, 20), piel=(226, 180, 140),
                         ojos=(60, 40, 24), pantalon=(246, 246, 250), medias=(20, 90, 190),
                         ribete=(246, 246, 250)).build()
    return Personaje("alemania", kit=(246, 246, 250), num="8", pelo="pinchos", pelo_col=(214, 176, 104),
                     piel=(250, 214, 190), ojos=(70, 110, 150), pantalon=(22, 22, 26), medias=(246, 246, 250),
                     ribete=(22, 22, 26)).build()


# ------------------------------------------------------------------ escenario
def estadio_inundado():
    """Estadio de siempre sin porterías: el agua lo cubre todo hasta las gradas."""
    cielo()
    cesped()
    lineas()
    vallas(OUT)
    gradas()


def _fcurves_lineales(o):
    for fc in all_fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def agua(niveles):
    """Lámina de agua turquesa entre las gradas. niveles: [(fotograma, z)] (lineal entre claves)."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, niveles[0][1]))
    o = bpy.context.active_object
    o.name = "agua"
    y0, y1 = GY - 5.85, GY + 110
    o.scale = (2 * (HALF_W + 5.9), y1 - y0, 1)
    o.location.y = (y0 + y1) / 2
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = sub.render_levels = 0
    m = bpy.data.materials.new("agua")
    m.use_nodes = True
    nt, ln = m.node_tree.nodes, m.node_tree.links
    b = nt["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(30, 185, 225), 1)
    b.inputs["Roughness"].default_value = 0.09
    b.inputs["IOR"].default_value = 1.33
    b.inputs["Transmission Weight"].default_value = 0.45
    b.inputs["Coat Weight"].default_value = 0.25
    # oleaje: ruido 4D que avanza con el tiempo
    tc = nt.new("ShaderNodeTexCoord")
    nz = nt.new("ShaderNodeTexNoise")
    nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 2.6
    nz.inputs["Detail"].default_value = 4
    nz.inputs["Roughness"].default_value = 0.55
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    fc = nz.inputs["W"].driver_add("default_value")
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = "frame / 36"
    bu = nt.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value = 0.5
    bu.inputs["Distance"].default_value = 0.08
    ln.new(nz.outputs["Fac"], bu.inputs["Height"])
    ln.new(bu.outputs["Normal"], b.inputs["Normal"])
    o.data.materials.append(m)
    for f, z in niveles:
        o.location.z = z
        o.keyframe_insert("location", index=2, frame=f)
    _fcurves_lineales(o)
    return o


def nivel(niveles, f):
    """Altura del agua en el fotograma f (misma interpolación lineal que las claves)."""
    if f <= niveles[0][0]:
        return niveles[0][1]
    for (fa, za), (fb, zb) in zip(niveles, niveles[1:]):
        if fa <= f <= fb:
            return za + (zb - za) * (f - fa) / max(1, fb - fa)
    return niveles[-1][1]


def _cartel_png(clave, txt, n, col):
    from PIL import Image, ImageDraw, ImageFont
    w, h = 760, 230
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 4, h - 4), 46, fill=(*col, 255), outline=(255, 255, 255, 255), width=10)
    fuente = next((f for f in ("/usr/share/fonts/opentype/inter/Inter-Black.otf",
                               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(f)), None)
    size = 92
    f = ImageFont.truetype(fuente, size)
    while d.textlength(txt, font=f) > w - 300 and size > 40:
        size -= 4
        f = ImageFont.truetype(fuente, size)
    d.text((40, h / 2), txt, font=f, fill=(255, 255, 255), anchor="lm", stroke_width=6, stroke_fill=(10, 10, 14))
    # píldora negra con el número en amarillo
    d.rounded_rectangle((w - 220, 30, w - 34, h - 30), 34, fill=(14, 14, 18), outline=(255, 214, 0), width=8)
    fn = ImageFont.truetype(fuente, 140)
    d.text((w - 127, h / 2 + 4), str(n), font=fn, fill=(255, 214, 0), anchor="mm")
    p = os.path.join(OUT, f"cartel_{clave}.png")
    im.save(p)
    return p


def _mat_cartel(clave, png):
    m = bpy.data.materials.new("cartel_" + clave)
    m.use_nodes = True
    nt, ln = m.node_tree.nodes, m.node_tree.links
    b = nt["Principled BSDF"]
    tx = nt.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(png)
    tx.extension = "CLIP"
    ln.new(tx.outputs["Color"], b.inputs["Base Color"])
    ln.new(tx.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.35
    ln.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.3
    return m


def _cilindro(nombre, loc, r, h, m, parent, vert=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=vert)
    o = bpy.context.active_object
    o.name = nombre
    o.data.materials.append(m)
    smooth(o)
    bv = o.modifiers.new("bisel", "BEVEL")
    bv.width, bv.segments = min(0.04, h * 0.3), 3
    bv.limit_method = "ANGLE"
    o.parent = parent
    return o


def _parche(nombre, r, ang, alto_, zc, m, n=24):
    """Trozo de cilindro (radio r, ángulo ang en grados) mirando a +y, con UV para un cartel."""
    verts, faces = [], []
    for i in range(n + 1):
        a = math.radians(ang / 2 - ang * i / n)          # de +x (izquierda vista desde +y) a −x
        x, y = r * math.sin(a), r * math.cos(a)
        verts += [(x, y, zc - alto_ / 2), (x, y, zc + alto_ / 2)]
    for i in range(n):
        faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uv.data[li].uv = ((vi // 2) / n, vi % 2)
        poly.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def pedestal(clave):
    """Columna blanca con banda del color del equipo, tapa de césped y cartel con el número de Eurocopas."""
    txt, n, x, col = EQUIPOS[clave]
    y, h = _y(x), alto(n)
    bpy.ops.object.empty_add(location=(x, y, 0))
    root = bpy.context.active_object
    root.name = "ped_" + clave
    m_pie = mat("ped_piedra", srgb(242, 240, 234), 0.42, coat=0.3)
    m_banda = mat("ped_banda_" + clave, srgb(*col), 0.4, coat=0.4)
    m_tapa = mat("ped_cesped", srgb(76, 178, 64), 0.75)
    _cilindro("ped_col_" + clave, (0, 0, h / 2 - 3.0), 0.55, h + 6.0, m_pie, root)    # baja hasta el fondo
    _cilindro("ped_banda_" + clave, (0, 0, h - 0.2), 0.565, 0.16, m_banda, root)
    _cilindro("ped_tapa_" + clave, (0, 0, h + 0.03), 0.575, 0.08, m_tapa, root)
    c = _parche("ped_cartel_" + clave, 0.59, 118, 0.37, h * 0.55, _mat_cartel(clave, _cartel_png(clave, txt, n, col)))
    c.parent = root
    return root, h


def flotador(nombre, loc, r=0.42, grosor=0.12):
    """Flotador de rayas rojas y blancas."""
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=grosor, major_segments=56, minor_segments=18,
                                     location=loc)
    o = bpy.context.active_object
    o.name = nombre
    smooth(o)
    m = bpy.data.materials.get("flotador_m")
    if m is None:
        m = bpy.data.materials.new("flotador_m")
        m.use_nodes = True
        nt, ln = m.node_tree.nodes, m.node_tree.links
        b = nt["Principled BSDF"]
        tc = nt.new("ShaderNodeTexCoord")
        gr = nt.new("ShaderNodeTexGradient")
        gr.gradient_type = "RADIAL"
        ln.new(tc.outputs["Object"], gr.inputs["Vector"])
        mu = nt.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        mu.inputs[1].default_value = 8.0
        md = nt.new("ShaderNodeMath")
        md.operation = "MODULO"
        md.inputs[1].default_value = 2.0
        gt = nt.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 1.0
        mx = nt.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["A"].default_value = (*srgb(250, 250, 250), 1)
        mx.inputs["B"].default_value = (*srgb(232, 28, 36), 1)
        ln.new(gr.outputs["Fac"], mu.inputs[0])
        ln.new(mu.outputs[0], md.inputs[0])
        ln.new(md.outputs[0], gt.inputs[0])
        ln.new(gt.outputs[0], mx.inputs["Factor"])
        ln.new(mx.outputs["Result"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.35
        b.inputs["Coat Weight"].default_value = 0.6
    o.data.materials.append(m)
    return o


def _mat_burbuja():
    m = bpy.data.materials.get("burbuja")
    if m is None:
        m = bpy.data.materials.new("burbuja")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*srgb(225, 245, 255), 1)
        b.inputs["Roughness"].default_value = 0.02
        b.inputs["Transmission Weight"].default_value = 0.92
        b.inputs["IOR"].default_value = 1.15
        b.inputs["Coat Weight"].default_value = 1.0
    return m


def burbujas(centro, f0, z_agua, n=26, dur=1.3, radio=0.38, semilla=1):
    """Burbujas que salen del agua, suben bamboleándose y explotan (escala a 0)."""
    rng = random.Random(semilla)
    me = bpy.data.meshes.get("burbuja_me")
    if me is None:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1)
        tmp = bpy.context.active_object
        smooth(tmp)
        me = tmp.data
        me.name = "burbuja_me"
        me.materials.append(_mat_burbuja())
        bpy.data.objects.remove(tmp)
    c = Vector(centro)
    for i in range(n):
        o = bpy.data.objects.new(f"burbuja_{semilla}_{i}", me)
        bpy.context.scene.collection.objects.link(o)
        r = rng.uniform(0.025, 0.075)
        a, d = rng.uniform(0, 2 * math.pi), radio * math.sqrt(rng.random())
        x0, y0 = c.x + d * math.cos(a), c.y + d * math.sin(a)
        fa = f0 + int(rng.uniform(0, 0.55) * FPS)
        fb = fa + int(rng.uniform(0.6, 1.0) * dur * FPS)
        sube = rng.uniform(0.35, 1.1)
        o.scale = (0, 0, 0)
        o.keyframe_insert("scale", frame=fa - 1)
        for k in range(5):
            u = k / 4
            f = int(fa + u * (fb - fa))
            o.location = (x0 + 0.05 * math.sin(7 * u + i), y0 + 0.03 * math.cos(5 * u + i), z_agua + 0.02 + sube * u)
            o.keyframe_insert("location", frame=f)
            s = r * (0.6 + 0.4 * u)
            o.scale = (s, s, s * 0.92)
            o.keyframe_insert("scale", frame=f)
        o.scale = (0, 0, 0)
        o.keyframe_insert("scale", frame=fb + 2)        # ¡plop!


def espuma(centro, f0, z_agua, r=0.6):
    """Anillo de espuma que se abre en la superficie al caer al agua."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.06, major_segments=48, minor_segments=8,
                                     location=(centro[0], centro[1], z_agua))
    o = bpy.context.active_object
    o.name = "espuma"
    smooth(o)
    o.data.materials.append(mat("espuma_m", srgb(250, 252, 255), 0.6))
    o.scale = (0.01, 0.01, 0.01)
    o.keyframe_insert("scale", frame=f0 - 1)
    o.scale = (r * 0.5, r * 0.5, 1.2)
    o.keyframe_insert("scale", frame=f0 + 3)
    o.scale = (r * 1.9, r * 1.9, 0.0)
    o.keyframe_insert("scale", frame=f0 + 20)
    return o


# ------------------------------------------------------------------ personajes: gestos
def brazos_arriba(p, f, abre=2.6, sw=0.0):
    for nm, sg in (("L", 1), ("R", -1)):
        key(p.sh[nm], f, rotation_euler=(-0.2, sg * (abre + sw), 0))
        key(p.el[nm], f, rotation_euler=(-0.4, 0, 0))


def nervioso(p, f0, f1, seed=0):
    """Mira al agua, se encoge y vuelve a mirar al frente: no las tiene todas consigo."""
    rng = random.Random(seed)
    t = f0
    while t < f1:
        p.mirar(t, rng.uniform(-0.25, 0.25), -0.35)
        p.cabeza(t, 0.0, -0.18, rng.uniform(-0.08, 0.08))
        t2 = t + int(rng.uniform(0.6, 1.0) * FPS)
        p.mirar(min(t2, f1), rng.uniform(-0.15, 0.15), 0.0)
        p.cabeza(min(t2, f1), rng.uniform(-0.15, 0.15), 0.05, 0.0)
        t = t2 + int(rng.uniform(0.4, 0.8) * FPS)


def hundir(p, ped, x, y, h, f0, niveles, prof=3.2, dur=1.15, semilla=1):
    """Pedestal y jugador se van abajo a la vez (como una trampilla), con susto, burbujas y espuma."""
    z_agua = nivel(niveles, f0)
    p.expresion(f0 - 8, "sorpresa")
    p.mirar(f0 - 8, 0.0, -0.4)
    p.expresion(f0, "sorpresa")          # boca en O: con «grito» parece que se ríe
    p.mirar(f0, 0.0, 0.2)
    brazos_arriba(p, f0 - 2, 2.2)
    brazos_arriba(p, f0 + 4, 2.9, 0.15)
    brazos_arriba(p, f0 + 9, 2.5, -0.15)
    brazos_arriba(p, f0 + 14, 2.9, 0.15)
    f1 = f0 + int(dur * FPS)
    fm = f0 + int(0.45 * FPS)
    for o, z0 in ((p.root, h), (ped, 0.0)):
        key(o, f0, location=Vector((o.location.x, o.location.y, z0)))
        key(o, f0 + 3, location=Vector((o.location.x, o.location.y, z0 + 0.06)))     # pequeño respingo
        key(o, fm, location=Vector((o.location.x, o.location.y, z0 - 0.75)))         # despacio: se le ve el susto
        key(o, f1, location=Vector((o.location.x, o.location.y, z0 - prof)))
    espuma((x, y), f0 + int(0.25 * dur * FPS), z_agua)
    burbujas((x, y), f0 + int(0.45 * dur * FPS), z_agua, semilla=semilla)


def en_pie(clave, niveles, dur, expr="neutral", seed=0, nervios=True):
    """Pedestal + jugador encima, mirando a la cámara."""
    ped, h = pedestal(clave)
    _, _, x, _ = EQUIPOS[clave]
    y = _y(x)
    p = jugador(clave)
    p.place((x, y, h), math.pi, 1)
    p.reposo(1)
    p.expresion(1, expr)
    vida(p, dur, 300 + seed)
    if nervios:
        nervioso(p, F(0.3), F(dur), seed)
    return p, ped, x, y, h


def en_flotador(niveles, dur, fl_nombre="flotador_kane", desinfla=None, hunde=None):
    """Kane sentado en el flotador (Inglaterra no tiene pedestal: cero Eurocopas)."""
    _, _, x, _ = EQUIPOS["inglaterra"]
    y = _y(x) + 0.2
    p = jugador("inglaterra")
    k = p.root.scale.z
    fl = flotador(fl_nombre, (x, y, nivel(niveles, 1)))
    n = F(dur)
    hunde_f = hunde if hunde is not None else n + 999
    for f in range(1, n + 1, 2):
        z = nivel(niveles, f)
        bob = 0.035 * math.sin(2 * math.pi * f / (1.7 * FPS))
        if f <= hunde_f:
            key(fl, f, location=Vector((x, y, z + 0.02 + bob)), rotation_euler=(0.06 * math.sin(f / 9), 0, 0))
            key(p.root, f, location=Vector((x, y, z - 0.6 * k + bob)), rotation_euler=(0, 0, math.pi))
        if f < hunde_f:
            p.pose(f, hips=(-1.45, -1.35), knees=(1.35, 1.25), shoulders=((-0.25, 1.15), (-0.25, -1.15)),
                   elbows=(-0.25, -0.25), lean=-0.05)
    p.expresion(1, "triste")
    vida(p, dur, 77)
    if desinfla is not None:                        # «pfff»: el flotador se queda sin aire
        key(fl, desinfla, scale=(1, 1, 1))
        key(fl, desinfla + 10, scale=(0.82, 0.82, 0.35))
        p.expresion(desinfla, "sorpresa")
        p.mirar(desinfla, 0.0, -0.45)
    if hunde is not None:
        z = nivel(niveles, hunde)
        p.expresion(hunde, "sorpresa")
        p.mirar(hunde, 0.0, 0.25)
        brazos_arriba(p, hunde + 1, 2.4)
        brazos_arriba(p, hunde + 7, 2.9, 0.2)
        brazos_arriba(p, hunde + 13, 2.5, -0.2)
        key(p.root, hunde, location=Vector((x, y, z - 0.6 * k)))
        key(p.root, hunde + int(0.45 * FPS), location=Vector((x, y, z - 0.6 * k - 0.7)))
        key(p.root, hunde + int(1.1 * FPS), location=Vector((x, y, z - 3.4)))
        key(fl, hunde, location=Vector((x, y, z + 0.02)))
        key(fl, hunde + int(0.6 * FPS), location=Vector((x, y, z - 0.03)))
        espuma((x, y), hunde + 4, z)
        burbujas((x, y), hunde + 8, z, semilla=11)
    return p, fl


def flotador_suelto(nombre, x, y, niveles, dur, desinflado=False, semilla=0):
    """Flotador a la deriva (lo que queda tras un chapuzón)."""
    fl = flotador(nombre, (x, y, nivel(niveles, 1)))
    if desinflado:
        fl.scale = (0.82, 0.82, 0.35)
    for f in range(1, F(dur) + 1, 3):
        z = nivel(niveles, f) + (0.0 if desinflado else 0.02)
        bob = 0.03 * math.sin(2 * math.pi * f / (1.9 * FPS) + semilla)
        key(fl, f, location=Vector((x + 0.004 * f, y, z + bob)), rotation_euler=(0.05 * math.sin(f / 11 + semilla),
                                                                                0.04 * math.sin(f / 13), f * 0.004))
    return fl


# ------------------------------------------------------------------ escenas
def _niveles(dur, z0, z1, curva=None):
    """Agua de z0 a z1 en la escena; curva: [(segundo, z)] para tramos a medida."""
    pts = curva or [(0.0, z0), (dur, z1)]
    return [(F(t), z) for t, z in pts]


TODOS = ("inglaterra", "portugal", "francia", "italia", "alemania", "espana")


def _reparto(niveles, dur, quien, expr=None, sin_nervios=()):
    expr = expr or {}
    gente = {}
    for i, k in enumerate(quien):
        if k == "inglaterra":
            continue
        gente[k] = en_pie(k, niveles, dur, expr.get(k, "neutral"), seed=i, nervios=k not in sin_nervios)
    return gente


def s_gancho(sc, dur):
    niv = _niveles(dur, 0.36, 0.5)
    agua(niv)
    en_flotador(niv, dur)
    g = _reparto(niv, dur, TODOS, {"portugal": "picaro", "francia": "neutral", "italia": "triste",
                                   "alemania": "picaro", "espana": "feliz"}, sin_nervios=("espana", "alemania"))
    from .video_penalti import brazos_cruzados, jarras
    brazos_cruzados(g["alemania"][0], 1)
    jarras(g["espana"][0], 1)
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    xk = EQUIPOS["inglaterra"][2]
    camera(sc, "c1", 0, dur, (xk - 0.3, GY + 3.9 + 1.5, 1.85), (-0.35, GY + 11.6, 4.2), (xk, _y(xk) + 0.2, 1.5),
           (-0.25, GY + 2.4, 2.2), lens=24)


def s_reglas(sc, dur):
    niv = _niveles(dur, 0.5, 0.62)
    agua(niv)
    en_flotador(niv, dur)
    g = _reparto(niv, dur, TODOS, {"portugal": "neutral", "francia": "sorpresa", "italia": "triste",
                                   "alemania": "picaro", "espana": "feliz"}, sin_nervios=("espana", "alemania"))
    from .video_penalti import brazos_cruzados, jarras
    brazos_cruzados(g["alemania"][0], 1)
    jarras(g["espana"][0], 1)
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    camera(sc, "c1", 0, dur, (2.6, GY + 6.6, 2.3), (-2.7, GY + 6.6, 3.3), (2.3, GY + 2.5, 1.95),
           (-2.7, GY + 2.5, 3.0), lens=30)


def s_inglaterra(sc, dur):
    niv = _niveles(dur, 0.62, 0.7)
    agua(niv)
    en_flotador(niv, dur, desinfla=F(1.85), hunde=F(2.55))
    _reparto(niv, dur, ("portugal", "francia"), {"portugal": "sorpresa", "francia": "sorpresa"})
    x = EQUIPOS["inglaterra"][2]
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    camera(sc, "c1", 0, dur, (x + 0.45, GY + 5.6, 2.0), (x + 0.35, GY + 5.3, 1.6), (x, _y(x) + 0.2, 1.8),
           (x, _y(x) + 0.2, 1.2), lens=36)


def s_portugal(sc, dur):
    # el agua llega a la tapa del pedestal (0,88 m) justo cuando dice «abajo»
    t_h = 3.2
    niv = _niveles(dur, 0.7, 0.93, [(0.0, 0.70), (t_h, alto(1) + 0.01), (dur, 0.93)])
    agua(niv)
    flotador_suelto("flotador_kane", 3.1, _y(3.0) + 0.5, niv, dur, desinflado=True)
    g = _reparto(niv, dur, ("portugal", "francia", "italia"), {"portugal": "picaro", "francia": "sorpresa",
                                                              "italia": "sorpresa"}, sin_nervios=("portugal",))
    from .video_penalti import jarras
    p, ped, x, y, h = g["portugal"]
    jarras(p, 1)
    jarras(p, F(2.2))
    p.expresion(F(2.2), "sorpresa")
    p.mirar(F(2.2), 0.0, -0.45)
    hundir(p, ped, x, y, h, F(t_h), niv, semilla=21)
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    camera(sc, "c1", 0, dur, (x + 0.45, GY + 5.9, 2.3), (x + 0.3, GY + 5.6, 2.0), (x, y, 2.3),
           (x, y, 1.75), lens=36)


def s_empate(sc, dur):
    t_h = 3.55
    niv = _niveles(dur, 0.93, 1.3, [(0.0, 0.93), (t_h, alto(2) + 0.01), (dur, 1.3)])
    agua(niv)
    flotador_suelto("flotador_kane", 3.0, _y(3.0) + 0.6, niv, dur, desinflado=True)
    g = _reparto(niv, dur, ("francia", "italia", "alemania", "espana"),
                 {"francia": "enfadado", "italia": "enfadado", "alemania": "picaro", "espana": "feliz"},
                 sin_nervios=("francia", "italia"))
    # el flotador en medio: los dos tiran de él
    fy = _y(0.0) + 0.75
    fl = flotador("flotador_pelea", (0, fy, nivel(niv, 1)))
    (pf, pedf, xf, yf, hf), (pi, pedi, xi, yi, hi) = g["francia"], g["italia"]
    n = F(dur)
    for f in range(1, n + 1, 2):
        t = (f - 1) / FPS
        z = nivel(niv, f)
        tira = 0.13 * math.sin(2 * math.pi * 1.6 * t) if t > 1.2 else 0.0
        key(fl, f, location=Vector((tira, fy, z + 0.02 + 0.02 * math.sin(f / 5))))
        if f < F(t_h) - 2:
            reach = min(1.0, max(0.0, (t - 0.9) / 0.4))
            for p, sg in ((pf, -1), (pi, 1)):
                # se inclinan hacia el flotador y tiran con los dos brazos
                p.pose(f, shoulders=((-0.5 - 1.0 * reach, 0.15 * sg), (-0.5 - 1.0 * reach, -0.15 * sg)),
                       elbows=(-0.2 - 0.5 * reach * (1 + math.sin(2 * math.pi * 1.6 * t + (0 if sg > 0 else math.pi))) / 2,
                               -0.2 - 0.5 * reach), lean=0.25 * reach, twist=-0.35 * sg * reach)
    for p, sg in ((pf, -1), (pi, 1)):
        p.cabeza(F(1.0), -0.5 * sg, -0.15, 0.0)
        p.mirar(F(1.0), -0.3 * sg, -0.3)
    hundir(pf, pedf, xf, yf, hf, F(t_h), niv, semilla=31)
    hundir(pi, pedi, xi, yi, hi, F(t_h) + 2, niv, semilla=32)
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    camera(sc, "c1", 0, dur, (0.05, GY + 6.3, 2.45), (0.0, GY + 5.85, 2.2), (0.0, _y(0.0) + 0.3, 2.35),
           (0.0, _y(0.0) + 0.3, 1.95), lens=33)


def s_alemania(sc, dur):
    t_h = 2.1
    niv = _niveles(dur, 1.3, 1.62, [(0.0, 1.30), (t_h, alto(3) + 0.01), (dur, 1.62)])
    agua(niv)
    flotador_suelto("flotador_pelea", -0.1, _y(0.0) + 0.8, niv, dur, semilla=2)
    g = _reparto(niv, dur, ("alemania", "espana"), {"alemania": "picaro", "espana": "feliz"},
                 sin_nervios=("alemania", "espana"))
    from .video_penalti import brazos_cruzados
    p, ped, x, y, h = g["alemania"]
    brazos_cruzados(p, 1)
    brazos_cruzados(p, F(t_h) - 10)
    hundir(p, ped, x, y, h, F(t_h), niv, semilla=41)
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    camera(sc, "c1", 0, dur, (x + 0.4, GY + 5.75, 2.75), (x + 0.3, GY + 5.4, 2.5), (x, y, 2.7), (x, y, 2.3),
           lens=36)


def s_espana(sc, dur):
    niv = _niveles(dur, 1.62, 1.72)
    agua(niv)
    flotador_suelto("flotador_pelea", -0.3, _y(0.0) + 0.9, niv, dur, semilla=2)
    flotador_suelto("flotador_kane", 2.6, _y(3.0) + 0.9, niv, dur, desinflado=True, semilla=5)
    g = _reparto(niv, dur, ("espana",), {"espana": "feliz"}, sin_nervios=("espana",))
    p, ped, x, y, h = g["espana"]
    n = F(dur)
    for f in range(1, n + 1, 2):                       # celebra: saltitos y brazos arriba
        t = (f - 1) / FPS
        fase = 2 * math.pi * 2.2 * t
        key(p.root, f, location=Vector((x, y, h + 0.1 * abs(math.sin(fase)))))
        p.pose(f, knees=(0.25 + 0.2 * abs(math.sin(fase)), 0.25 + 0.2 * abs(math.sin(fase))), hips=(-0.1, -0.1))
        brazos_arriba(p, f, 2.75, 0.22 * math.sin(fase * 2))
    p.mirar(1, 0.0, 0.15)
    from . import estilo
    estilo.confeti((x - 0.3, y + 0.6, h), radio=2.4, alto=3.4, n=220, f0=-20, f1=n + 10)
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    camera(sc, "c1", 0, dur, (x + 0.7, GY + 6.2, 2.7), (x + 0.3, GY + 5.6, 3.0), (x, y, 3.35), (x, y, 3.5),
           lens=34)


def s_cierre(sc, dur):
    niv = _niveles(dur, 1.72, 1.72)
    agua(niv)
    flotador_suelto("flotador_pelea", -1.4, _y(-1.4) + 1.1, niv, dur, semilla=2)
    g = _reparto(niv, dur, ("espana",), {"espana": "picaro"}, sin_nervios=("espana",))
    p, ped, x, y, h = g["espana"]
    # señala a cámara con la derecha: «¿y tú qué dices?»
    for f in (1, F(0.4), F(dur)):
        p.pose(f, shoulders=((0.05, 0.12), (-1.45, -0.25)), elbows=(-0.2, -0.15), lean=0.03)
    p.cabeza(1, 0.0, 0.05, 0.06)
    p.cabeza(F(dur), 0.0, 0.02, -0.04)
    p.mirar(1, 0.0, 0.1)
    from . import estilo
    estilo.confeti((x, y + 0.5, h), radio=2.0, alto=3.0, n=140, f0=-60, f1=F(dur) + 10, semilla=8)
    estadio_inundado()               # al final: con la grada ya puesta, cada bpy.ops va 10 veces más lento
    camera(sc, "c1", 0, dur, (x + 0.08, GY + 5.75, 3.7), (x + 0.04, GY + 5.45, 3.65), (x, y, 3.5), (x, y, 3.48),
           lens=40)


ESCENAS = {"gancho": s_gancho, "reglas": s_reglas, "inglaterra": s_inglaterra, "portugal": s_portugal,
           "empate": s_empate, "alemania": s_alemania, "espana": s_espana, "cierre": s_cierre}

# rótulo grande de cada escena: (texto, color, segundo en que entra)
ROTULOS = {
    "gancho": ("¿QUIÉN AGUANTA?", "amarillo", 0.25),
    "reglas": ("¡EL AGUA SUBE!", "blanco", 0.2),
    "inglaterra": ("¡GLUP!", "blanco", 2.6),
    "portugal": ("SOLO 1", "amarillo", 1.8),
    "empate": ("¡EMPATE A 2!", "amarillo", 0.5),
    "alemania": ("3 NO BASTAN", "rojo", 1.5),
    "espana": ("¡CAMPEONA!", "amarillo", 1.2),
    "cierre": ("¿LA QUINTA?", "verde", 0.15),
}


def rotular(d, escena, w=1080, h=1920):
    """Escala cada fotograma f_*.png de d a w×h y le pone el rótulo grande, que entra con un «pop»."""
    from PIL import Image

    from .rotulos import capa
    txt, col, t0 = ROTULOS[escena]
    lay = capa(w, h, grande=txt, color=col, alto_grande=0.7)
    bb = lay.getbbox()
    spr = lay.crop(bb)
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    fs = sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png"))
    for i, fn in enumerate(fs):
        t = i / FPS
        im = Image.open(os.path.join(d, fn)).convert("RGBA").resize((w, h), Image.LANCZOS)
        if t >= t0:
            u = min(1.0, (t - t0) / 0.25)
            s = 0.4 + 0.6 * u + 0.25 * math.sin(math.pi * u) * (1 - u)     # crece, se pasa un poco y asienta
            sp = spr if abs(s - 1) < 0.01 else spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))),
                                                         Image.BICUBIC)
            im.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))
        im.convert("RGB").save(os.path.join(d, fn))


def main():
    global OUT
    if sys.argv[1] == "--rotulos":
        rotular(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), sys.argv[3])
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
