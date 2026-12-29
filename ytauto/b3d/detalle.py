"""Detalle de los personajes, sin tocar sus piezas: iris con borde y brillo, colorete difuminado, pliegues en la ropa,
piel con zonas más rosadas y párpado de abajo que solo sale cuando la cara lo pide. Lo llama pulido.finalizar() al final."""
from __future__ import annotations

import math
import re

import bpy
import numpy as np

from .fondos import Nodos


PELOS = ("_pelo", "_tupe_m", "_coleta_m", "_melena", "_coronilla", "_barba_m")


def _bsdf(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None


def _color_de(b):
    """Lo que entra ahora en el color base: un enlace o un valor."""
    s = b.inputs["Base Color"]
    return s.links[0].from_socket if s.is_linked else tuple(s.default_value)[:3]


def _iris(m, b):
    """Degradado de dibujo: borde oscuro, centro del color del ojo y media luna clara abajo."""
    k = Nodos(m.node_tree)
    c = _color_de(b)
    if not isinstance(c, tuple):
        return
    p = k.sep(k.n("ShaderNodeTexCoord").outputs["Generated"])
    x, z = k.m("SUBTRACT", p[0], 0.5), k.m("SUBTRACT", p[2], 0.5)
    r = k.m("MULTIPLY", k.m("SQRT", k.m("ADD", k.m("MULTIPLY", x, x), k.m("MULTIPLY", z, z))), 2.0)
    a = k.m("ARCTAN2", z, x)
    fibra = k.n("ShaderNodeTexNoise", k.xyz(k.m("MULTIPLY", a, 5.0), k.m("MULTIPLY", r, 1.4), 0.0))
    fibra.inputs["Scale"].default_value = 2.2
    claro = tuple(min(1.0, v * 2.6 + 0.05) for v in c)
    abajo = k.suave(k.m("MULTIPLY", z, -1.0), -0.12, 0.42)
    f = k.m("MULTIPLY", abajo, k.m("ADD", 0.55, k.m("MULTIPLY", fibra.outputs[0], 0.8)), tope=True)
    col = k.mezcla(f, c, claro)
    col = k.mezcla(k.suave(r, 0.76, 0.97), col, tuple(v * 0.12 for v in c))
    k.pon(b, "Base Color", col)
    k.pon(b, "Emission Color", col)                                   # un punto de luz propia: el ojo no se apaga en sombra
    b.inputs["Emission Strength"].default_value = 0.18


def _colorete(m, b):
    """Mancha suave en vez de pegatina."""
    k = Nodos(m.node_tree)
    p = k.sep(k.n("ShaderNodeTexCoord").outputs["Generated"])
    x, z = k.m("SUBTRACT", p[0], 0.5), k.m("SUBTRACT", p[2], 0.5)
    r = k.m("MULTIPLY", k.m("SQRT", k.m("ADD", k.m("MULTIPLY", x, x), k.m("MULTIPLY", z, z))), 2.0)
    b.inputs["Base Color"].default_value = (0.86, 0.17, 0.13, 1)
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Coat Weight"].default_value = 0.0
    k.pon(b, "Alpha", k.m("MULTIPLY", k.m("SUBTRACT", 1.0, k.suave(r, 0.05, 0.98)), 0.55))


def _tela(m, b, escala=4.2, fuerza=0.38):
    """Pliegues anchos y blandos por encima de la trama que ya tiene."""
    k = Nodos(m.node_tree)
    s = b.inputs["Normal"]
    antes = s.links[0].from_socket if s.is_linked else None
    co = k.v("MULTIPLY", k.n("ShaderNodeTexCoord").outputs["Object"], (1.0, 1.0, 0.62))
    no = k.n("ShaderNodeTexNoise", co)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = escala, 1.5, 1.6
    bu = k.n("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = fuerza, 0.05
    k.pon(bu, "Height", no.outputs[0])
    if antes is not None:
        k.pon(bu, "Normal", antes)
    k.pon(b, "Normal", bu.outputs[0])


def _en_metros(k):
    """Coordenadas del objeto sin deformar por su escala: el mechón mide lo mismo en un rizo que en un flequillo."""
    t = k.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="talla")
    return k.v("MULTIPLY", k.n("ShaderNodeTexCoord").outputs["Object"], t.outputs["Vector"])


def _peinado(m, b, fuerza=0.55):
    """Mechones peinados de delante atrás. Los anillos de antes, de cerca, parecían huellas dactilares."""
    k = Nodos(m.node_tree)
    co = k.v("MULTIPLY", _en_metros(k), (38.0, 4.0, 26.0))
    no = k.n("ShaderNodeTexNoise", co)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 1.0, 1.0, 0.5
    bu = k.n("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = fuerza, 0.03
    k.pon(bu, "Height", no.outputs[0])
    k.pon(b, "Normal", bu.outputs[0])
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value = 0.46, 0.12


def _barba(m, b):
    """Pelo corto que cae: sombras finas de arriba abajo y tono que cambia un poco."""
    k = Nodos(m.node_tree)
    c = _color_de(b)
    co = k.v("MULTIPLY", _en_metros(k), (42.0, 42.0, 13.0))
    no = k.n("ShaderNodeTexNoise", co)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Distortion"].default_value = 1.0, 2.0, 0.7
    if isinstance(c, tuple):
        k.pon(b, "Base Color", k.mezcla(k.suave(no.outputs[0], 0.3, 0.7), tuple(v * 0.72 for v in c), tuple(min(1.0, v * 1.22) for v in c)))
    bu = k.n("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.5, 0.02
    k.pon(bu, "Height", no.outputs[0])
    k.pon(b, "Normal", bu.outputs[0])


def _cejas():
    """Las cejas, un tono más oscuro que el pelo: en una sorpresa suben hasta el flequillo y, del mismo color, se perdían."""
    for o in bpy.data.objects:
        if o.type != "CURVE" or "_ceja" not in o.name or not o.data.materials or o.data.materials[0] is None:
            continue
        m = o.data.materials[0]
        n = m.name.split(".")[0]
        if not n.endswith("_pelo") or _bsdf(m) is None:
            continue
        q = bpy.data.materials.get(n[:-5] + "_cejas_m")
        if q is None:
            q = m.copy()
            q.name = n[:-5] + "_cejas_m"
            b = _bsdf(q)
            for c in ("Normal", "Base Color"):
                for e in list(b.inputs[c].links):
                    q.node_tree.links.remove(e)
            r, g, a = tuple(_bsdf(m).inputs["Base Color"].default_value)[:3]
            k = 0.5 if 0.3 * r + 0.6 * g + 0.1 * a > 0.03 else 0.8
            b.inputs["Base Color"].default_value = (r * k, g * k, a * k, 1)
            b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value = 0.55, 0.0
        o.data.materials[0] = q


def materiales():
    from . import fx                                                  # aquí y no arriba: fx importa vida, y vida importa esto
    _cejas()
    for o in bpy.data.objects:
        if o.type in ("MESH", "CURVE") and any(s.material and s.material.name.split(".")[0].endswith(PELOS) for s in o.material_slots):
            o["talla"] = [float(v) for v in o.scale]
    for m in list(bpy.data.materials):
        if m.get("detalle"):
            continue
        b = _bsdf(m)
        if b is None:
            continue
        n = m.name.split(".")[0]
        if re.fullmatch(r"(llama|fuego)\d", n):                       # los tres tonos lisos de antes salían rosas
            fx.llama(m, int(n[-1]))
        elif n.endswith("_iris"):
            _iris(m, b)
        elif n.endswith("_colorete"):
            _colorete(m, b)
        elif n.endswith(("_cam", "_pant")):
            _tela(m, b)
        elif n.endswith(PELOS[:-1]):
            _peinado(m, b)
        elif n.endswith("_barba_m"):
            _barba(m, b)
        elif n.endswith("_dientes"):                                  # blancos aunque les rebote el verde del césped
            b.inputs["Emission Color"].default_value = (1.0, 0.97, 0.92, 1)
            b.inputs["Emission Strength"].default_value = 0.3
        m["detalle"] = True


def parpados(lids_lo, n, cortes, lee, escribe):
    """El párpado de abajo en reposo hace de ojera: se mete dentro del ojo salvo cuando sube (risa, enfado, pícaro)."""
    for o in lids_lo:
        if o is None:
            continue
        g = np.degrees(lee(o, "rotation_euler", n)[:, 0])
        k = np.clip((57.0 - g) / 14.0, 0, 1)
        k = 0.835 + (0.905 - 0.835) * k * k * (3 - 2 * k)
        escribe(o, "delta_scale", np.repeat(k[:, None], 3, axis=1), cortes)
