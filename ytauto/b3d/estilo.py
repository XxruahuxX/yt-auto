"""Estilo «vinilo»: caricatura 3D tipo figura de vinilo/plastilina (cabeza grande, ojos enormes y brillantes,
piel mate con textura suave), estadio con grada llena y colorida, luz cálida y saturada y confeti.

Se aplica DESPUÉS de montar la escena, sin tocar cada guion:

    from . import estilo
    ...                      # estadio(), Personaje(...).build(), cámaras, animación
    estilo.aplicar(sc)       # pulido.finalizar() ya lo aplica solo (por defecto; B3D_ESTILO=clasico lo apaga)

Todo usa delta_location / delta_scale, que se suman a las claves de animación: no rompe expresiones,
miradas ni poses ya animadas. Los rótulos 2D van aparte, en rotulos.py.
"""
from __future__ import annotations

import math
import os
import random

import bpy
from mathutils import Vector

from .core import srgb

# proporciones (sobre el personaje de siempre)
CABEZA = 1.28            # escala de toda la cabeza (pelo, cara y orejas incluidos)
OJO = (1.3, 1.15, 1.3)   # ojo más grande y algo saltón
OJO_DX = 0.022           # ojos un poco más separados (unidades de cabeza)
OJO_DZ = 0.012
CEJA_DZ = 0.05           # cejas más arriba para dejar sitio al ojo grande
CEJA = (1.25, 1.25, 1.35)
NARIZ = 1.4              # nariz de bola


def _bsdf(m):
    if m is None or not m.use_nodes:
        return None
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def _vivo(p):
    try:
        return p.root.name in bpy.data.objects
    except ReferenceError:
        return False


# ------------------------------------------------------------------ personajes
def _brillo_extra(p, lk, sx):
    from .core import mat, sphere
    m = mat(p.n + "_brillo", (1, 1, 1), 0.1, emit=3.0)
    o = sphere(f"{p.n}_brillo2{sx}", (-0.2, -1.12, -0.16), (0.07, 0.03, 0.07), m, None, 16, 8)
    o.parent = lk


def personaje(p):
    p.neck.delta_scale = (CABEZA,) * 3
    for sx, er, lk in zip((-1, 1), p.eyes, p.look):
        er.delta_scale = OJO
        er.delta_location = (sx * OJO_DX, -0.012, OJO_DZ)
        for o in lk.children:
            nm = o.name
            if "_iris" in nm:
                o.delta_scale = (0.88, 1.0, 0.9)          # iris algo menor: se ve más blanco, mirada más loca
            elif "_pupila" in nm:
                o.delta_scale = (1.3, 1.1, 1.3)           # pupila grande y negra
                o.delta_location = (0, -0.035, 0)          # por delante del iris, si no queda tapada
            elif "_brillo" in nm:
                o.delta_scale = (1.5, 1.2, 1.5)
                o.delta_location = (0.02, -0.04, 0.0)
        if not any("_brillo2" in o.name for o in lk.children):
            _brillo_extra(p, lk, sx)
    for pv in p.brows:
        pv.delta_location = (0, -0.012, CEJA_DZ)
        pv.delta_scale = CEJA
    nz = bpy.data.objects.get(p.n + "_nariz")
    if nz is not None:
        nz.delta_scale = (NARIZ,) * 3
    for o in p.lids_up + p.lids_lo:
        o.delta_scale = (0.92, 0.92, 0.92)            # párpado pegado al ojo: sin «gafas» de piel alrededor


def _piel(m):
    """Piel de plastilina: mate, con subsurface y un punteado fino (como la textura de las figuras)."""
    b = _bsdf(m)
    if b is None or m.get("vinilo"):
        return
    nt, ln = m.node_tree.nodes, m.node_tree.links
    b.inputs["Roughness"].default_value = 0.62
    for k, v in (("Subsurface Weight", 0.35), ("Coat Weight", 0.0), ("Sheen Weight", 0.25),
                 ("Specular IOR Level", 0.35)):
        try:
            b.inputs[k].default_value = v
        except KeyError:
            pass
    base = tuple(b.inputs["Base Color"].default_value)
    # punteado: manchitas algo más oscuras (poros / barba incipiente muy suave)
    vo = nt.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 520
    ramp = nt.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[1].position = 0.22
    mix = nt.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[6].default_value = (base[0] * 0.78, base[1] * 0.72, base[2] * 0.7, 1)
    mix.inputs[7].default_value = base
    ln.new(vo.outputs["Distance"], ramp.inputs[0])
    ln.new(ramp.outputs[0], mix.inputs["Factor"])
    ln.new(mix.outputs[2], b.inputs["Base Color"])
    if not b.inputs["Normal"].is_linked:
        bu = nt.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value = 0.12
        bu.inputs["Distance"].default_value = 0.002
        ln.new(ramp.outputs[0], bu.inputs["Height"])
        ln.new(bu.outputs["Normal"], b.inputs["Normal"])
    m["vinilo"] = True


def materiales():
    for m in list(bpy.data.materials):
        n = m.name
        b = _bsdf(m)
        if b is None or m.get("vinilo"):
            continue
        if n.endswith("_piel"):
            _piel(m)
            continue
        if n.endswith("_parpado_m"):
            b.inputs["Roughness"].default_value = 0.62
        elif n.endswith("_blanco"):            # esclera de porcelana: muy brillante
            b.inputs["Roughness"].default_value = 0.08
            b.inputs["Coat Weight"].default_value = 1.0
        elif n.endswith("_iris"):                # marrón cálido; poco barniz o refleja el césped y sale verde
            c = b.inputs["Base Color"].default_value
            b.inputs["Base Color"].default_value = (c[0] * 1.5 + 0.02, c[1] * 1.3 + 0.01, c[2], 1)
            b.inputs["Roughness"].default_value = 0.35
            b.inputs["Coat Weight"].default_value = 0.3
        elif n.endswith("_tinta"):               # pupila: satinada; si es espejo refleja el césped en verde
            b.inputs["Roughness"].default_value = 0.4
            b.inputs["Coat Weight"].default_value = 0.0
        elif n.endswith(("_cam", "_pant", "_medias", "_ribete")):
            b.inputs["Roughness"].default_value = 0.5      # tela de vinilo: algo de brillo
            b.inputs["Sheen Weight"].default_value = 0.2
            b.inputs["Coat Weight"].default_value = 0.25
        elif n.endswith("_pelo"):
            b.inputs["Roughness"].default_value = 0.45
            b.inputs["Coat Weight"].default_value = 0.35
        elif n == "grada":                     # asientos de colores, no gris azulado
            b.inputs["Base Color"].default_value = (*srgb(30, 90, 210), 1)
            b.inputs["Roughness"].default_value = 0.5
        elif n == "grada_hormigon":
            b.inputs["Base Color"].default_value = (*srgb(250, 205, 40), 1)
            b.inputs["Roughness"].default_value = 0.6
        elif n == "pared":
            b.inputs["Base Color"].default_value = (*srgb(25, 70, 170), 1)   # anillo superior azul, no muro blanco
        m["vinilo"] = True


# ------------------------------------------------------------------ estadio
def estadio():
    """Grada que llega hasta arriba: fuera techos oscuros; público más saturado."""
    techo = bpy.data.materials.get("techo")
    foco = bpy.data.materials.get("foco")
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] in (techo, foco) and techo is not None:
            o.hide_render = True
    m = bpy.data.materials.get("afic_camiseta")
    if m is not None and not m.get("vinilo"):
        ramp = next((n for n in m.node_tree.nodes if n.type == "VALTORGB"), None)
        if ramp is not None:
            cols = [(235, 25, 35), (255, 255, 255), (25, 95, 235), (255, 215, 0), (20, 160, 80), (255, 120, 0),
                    (0, 190, 230), (230, 40, 150)]
            for e, c in zip(ramp.color_ramp.elements, cols):
                e.color = (*srgb(*c), 1)
        b = _bsdf(m)
        b.inputs["Roughness"].default_value = 0.5
        m["vinilo"] = True


def luz(sc):
    """Luz cálida y saturada: sol dorado, cielo más azul y una clave suave pegada a la cámara."""
    sol = bpy.data.objects.get("sol")
    if sol is not None:
        sol.data.color = (1.0, 0.86, 0.66)
        sol.data.energy = max(sol.data.energy, 5.2)
        sol.data.angle = math.radians(6)
    w = sc.world
    if w and w.use_nodes:
        bg = w.node_tree.nodes.get("Background")
        if bg is not None:
            bg.inputs[1].default_value *= 0.5      # con «Standard» el cielo se quema si no
    cam = sc.camera
    if cam is not None and bpy.data.objects.get("vinilo_clave") is None:
        # clave cálida que sigue a la cámara. Tipo sol: la misma luz en un primer plano que en un plano general
        # (con una luz de área pegada a la cámara, los primeros planos se quemaban)
        bpy.ops.object.light_add(type="SUN", location=(0, 0, 0))
        L = bpy.context.active_object
        L.name = "vinilo_clave"
        L.data.energy = 1.7
        L.data.angle = math.radians(30)     # sombra muy suave
        L.data.color = (1.0, 0.88, 0.74)
        L.visible_glossy = True             # brillo blanco grande en los ojos
        L.parent = cam
        L.rotation_euler = (math.radians(-14), math.radians(-16), 0)   # desde arriba a la izquierda del objetivo
    # «Standard» satura mucho más que AgX (colores de juguete); bajamos un poco la exposición para no quemar
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = -0.35


def confeti(centro=(0, 0, 0), radio=4.0, alto=5.0, n=260, f0=1, f1=96, semilla=3, colores=None):
    """Papelitos de colores cayendo y girando entre f0 y f1 alrededor de `centro`."""
    rng = random.Random(semilla)
    cols = colores or [(255, 215, 0), (235, 30, 45), (30, 110, 240), (30, 190, 90), (255, 255, 255), (255, 120, 0),
                       (230, 50, 160)]
    mats = []
    for i, c in enumerate(cols):
        m = bpy.data.materials.new(f"confeti{i}")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*srgb(*c), 1)
        b.inputs["Roughness"].default_value = 0.35
        m.use_backface_culling = False
        mats.append(m)
    me = []
    for m in mats:
        mm = bpy.data.meshes.new("confeti_" + m.name)
        mm.from_pydata([(-0.035, -0.02, 0), (0.035, -0.02, 0), (0.035, 0.02, 0), (-0.035, 0.02, 0)], [],
                       [(0, 1, 2, 3)])
        mm.materials.append(m)
        me.append(mm)
    col = bpy.data.collections.new("confeti")
    bpy.context.scene.collection.children.link(col)
    c = Vector(centro)
    for i in range(n):
        o = bpy.data.objects.new(f"confeti_{i}", me[i % len(me)])
        col.objects.link(o)
        x, y = rng.uniform(-radio, radio), rng.uniform(-radio, radio)
        z0 = c.z + rng.uniform(0.3, alto)
        caida = rng.uniform(0.6, 1.1) * (f1 - f0) / 24      # m que baja en el tramo
        r0 = Vector((rng.uniform(0, 6.3), rng.uniform(0, 6.3), rng.uniform(0, 6.3)))
        giro = Vector((rng.uniform(-8, 8), rng.uniform(-8, 8), rng.uniform(-3, 3)))
        for f, dz in ((f0, 0.0), (f1, caida)):
            t = (f - f0) / 24
            o.location = (c.x + x + 0.15 * math.sin(3 * t + i), c.y + y, max(z0 - dz, 0.01))
            o.rotation_euler = r0 + giro * t
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
        if o.animation_data and o.animation_data.action:
            for fc in _fcurves(o.animation_data.action):
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"
    return col


def _fcurves(action):
    if hasattr(action, "fcurves") and action.fcurves is not None:
        try:
            return list(action.fcurves)
        except TypeError:
            pass
    out = []                                   # Blender 5: acciones por capas
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    return out


# ------------------------------------------------------------------ entrada
def aplicar(sc=None, formas=True, look=True):
    """formas: proporciones de los personajes (antes de medir colisiones y encuadre).
    look: materiales, grada, luz y color (al final, cuando la cámara ya está decidida)."""
    sc = sc or bpy.context.scene
    if formas:
        from .personaje import REGISTRO
        for p in REGISTRO:
            if _vivo(p):
                personaje(p)
    if look:
        materiales()
        estadio()
        luz(sc)


def activo():
    """Desde el 5-dic-2026 «vinilo» es el estilo por defecto de todos los vídeos nuevos (ver docs/estilo_base.md).
    B3D_ESTILO=clasico lo apaga: solo para re-renderizar escenas de vídeos ya publicados con el aspecto antiguo."""
    return os.environ.get("B3D_ESTILO", "vinilo").strip().lower() not in ("clasico", "clásico", "0", "no")


def si_toca(sc=None, **kw):
    """Aplica el estilo salvo con B3D_ESTILO=clasico (por defecto, siempre)."""
    if activo():
        aplicar(sc, **kw)
        return True
    return False
