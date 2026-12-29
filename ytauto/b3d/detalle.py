"""Detalle de los personajes, sin tocar sus piezas: iris con borde y brillo, colorete difuminado, pliegues en la ropa,
piel con zonas más rosadas y párpado de abajo que solo sale cuando la cara lo pide. Lo llama pulido.finalizar() al final."""
from __future__ import annotations

import math

import bpy
import numpy as np

from .fondos import Nodos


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


def materiales():
    for m in list(bpy.data.materials):
        if m.get("detalle"):
            continue
        b = _bsdf(m)
        if b is None:
            continue
        n = m.name.split(".")[0]
        if n.endswith("_iris"):
            _iris(m, b)
        elif n.endswith("_colorete"):
            _colorete(m, b)
        elif n.endswith(("_cam", "_pant")):
            _tela(m, b)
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
