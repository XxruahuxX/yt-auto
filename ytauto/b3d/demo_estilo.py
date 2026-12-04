"""Plano de prueba del estilo visual: dos jugadores en primer plano delante de la grada del fondo.

Uso: B3D_ESTILO=vinilo python -m ytauto.b3d.demo_estilo SALIDA.png [ancho alto muestras]
Sin B3D_ESTILO sale el estilo de siempre (sirve para la hoja antes/después)."""
from __future__ import annotations

import math
import os
import sys
import time

import bpy
from mathutils import Vector

from .core import setup_render
from .escenario import GY, balon, estadio
from .personaje import Personaje

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/estilo.png"
W = int(sys.argv[2]) if len(sys.argv) > 2 else 540
H = int(sys.argv[3]) if len(sys.argv) > 3 else 960
MUESTRAS = int(sys.argv[4]) if len(sys.argv) > 4 else 16


def main():
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    tmp = os.path.dirname(os.path.abspath(OUT))
    estadio(tmpdir=tmp)
    balon((0.55, GY + 2.6, 0.11))
    a = Personaje("yo", kit=(250, 210, 30), num="5", pelo="pinchos", pantalon=(30, 60, 160),
                  medias=(250, 250, 250), piel=(200, 140, 100)).build()
    a.place((-0.42, GY + 2.2, 0), yaw=math.pi - 0.35)
    a.expresion(1, "sorpresa")
    a.mirar(1, -0.35, 0.0)
    a.pose(1, shoulders=((-0.3, 0.3), (-0.3, -0.3)), elbows=(-0.6, -0.6))
    b = Personaje("rival", kit=(25, 25, 30), num="10", pelo="rizos", pelo_col=(20, 14, 10),
                  piel=(150, 95, 65), pantalon=(25, 25, 30), ribete=(220, 40, 50)).build()
    b.place((0.5, GY + 2.0, 0), yaw=math.pi + 0.3)
    b.expresion(1, "grito")
    b.mirar(1, 0.3, 0.05)
    b.pose(1, shoulders=((-0.9, 0.2), (-1.4, -0.4)), elbows=(-0.9, -0.3), lean=0.08)
    setup_render(sc, W, H, 24, 1, MUESTRAS)
    bpy.ops.object.camera_add(location=(0.15, GY + 5.6, 2.55))
    cam = bpy.context.active_object
    cam.data.lens = 32
    cam.rotation_euler = (Vector((0.05, GY + 1.6, 1.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    if os.environ.get("B3D_ESTILO"):
        from . import estilo
        estilo.aplicar(sc)
        estilo.confeti((0.0, GY + 2.4, 0.0), radio=2.2, alto=3.2, n=180, f0=-30, f1=40)
    sc.frame_set(1)
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
    print("total", round(time.time() - t0, 1), "s")


if __name__ == "__main__":
    main()
