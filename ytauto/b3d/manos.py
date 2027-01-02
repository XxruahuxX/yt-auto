"""Manos que llegan a donde deben: cinemática inversa del brazo (hombro y codo).

    p.place(...); p.pose(f, ...)                      primero el cuerpo de ese fotograma
    agarra(p, f, L=punto, R=punto)                    y luego las palmas, a esos puntos del mundo

Si lo agarrado se mueve, llámalo en cada fotograma. Devuelve lo que se queda corta cada mano (m): 0 si llega."""
from __future__ import annotations

import numpy as np
from mathutils import Euler, Matrix, Vector

from .core import key, world

PALMA = {"L": Vector((-0.032, 0.0, -0.30)), "R": Vector((0.032, 0.0, -0.30))}         # respecto al codo


def _cadena(p, lado):
    """palma(ángulos): posición en el mundo con el hombro en (x, y, z) y el codo en c."""
    sh, el = p.sh[lado], p.el[lado]
    a = world(p.torso) @ sh.matrix_parent_inverse @ Matrix.Translation(sh.location)
    b = el.matrix_parent_inverse @ Matrix.Translation(el.location)

    def palma(q):
        return a @ Euler(q[:3], "XYZ").to_matrix().to_4x4() @ b @ Euler((q[3], 0, 0), "XYZ").to_matrix().to_4x4() @ PALMA[lado]
    return palma


def resuelve(p, lado, punto, codo_fuera=0.35, pasos=40):
    """Ángulos (hombro x, y, z, codo) que llevan la palma a `punto`, lo más cerca posible de una postura natural."""
    sg = 1.0 if lado == "L" else -1.0
    palma, t = _cadena(p, lado), np.array(punto, dtype=float)
    natural = np.array([-1.0, 0.25 * sg, codo_fuera * sg, -0.7])
    peso = np.array([0.004, 0.012, 0.02, 0.004])
    q = natural.copy()

    def error(q):
        return np.concatenate([np.array(palma(q)) - t, peso * (q - natural)])
    e = error(q)
    for _ in range(pasos):
        J = np.empty((7, 4))
        for i in range(4):
            d = np.zeros(4)
            d[i] = 1e-4
            J[:, i] = (error(q + d) - e) / 1e-4
        paso = np.linalg.lstsq(np.vstack([J, 0.02 * np.eye(4)]), np.concatenate([-e, np.zeros(4)]), rcond=None)[0]
        q = q + np.clip(paso, -0.5, 0.5)
        q[3] = min(-0.02, max(-2.6, q[3]))                              # el codo no se dobla al revés
        e = error(q)
        if np.abs(paso).max() < 1e-3:
            break
    return q, float(np.linalg.norm(e[:3]))


def agarra(p, f, codo_fuera=0.35, **manos):
    """Lleva las palmas (L=, R=) a puntos del mundo en el fotograma f."""
    falta = {}
    for lado, punto in manos.items():
        if punto is None:
            continue
        q, falta[lado] = resuelve(p, lado, punto, codo_fuera)
        key(p.sh[lado], f, rotation_euler=tuple(q[:3]))
        key(p.el[lado], f, rotation_euler=(q[3], 0, 0))
    return falta
