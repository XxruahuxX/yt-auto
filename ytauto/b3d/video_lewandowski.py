"""Storytime «Me tocó marcar a LEWANDOWSKI en mi primer partido…». Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.video_lewandowski SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import apoyar_pies, cube, key, mat, srgb
from .escenario import GH, GW, GY, balon, estadio
from .famosos import FAMOSOS, cremallera, ropa_calle
from .personaje import Personaje
from .pulido import finalizar
from .video_penalti import FPS, F, bola, brazos_cruzados, camera, jarras, vida


def yo(n="yo"):
    """El protagonista: central de 17 años, generico (no es nadie real)."""
    return Personaje(n, kit=(210, 32, 44), num="4", pelo="raya", pelo_col=(150, 96, 50), piel=(250, 214, 188),
                     ojos=(70, 110, 70), pantalon=(245, 245, 245), medias=(210, 32, 44)).build()


def mister(n="mister"):
    p = Personaje(n, kit=(30, 40, 70), num="", pelo="rapado", pelo_col=(90, 90, 92), piel=(236, 196, 166),
                  pantalon=(30, 40, 70), medias=(30, 40, 70), ribete=(30, 40, 70)).build()
    ropa_calle(p)
    cremallera(p)
    return p


def portero(n="gk"):
    return Personaje(n, kit=(255, 140, 30), num="1", pelo="rizos", guantes=True, pelo_col=(20, 14, 10),
                     piel=(170, 110, 75)).build()


def lewa():
    return FAMOSOS["lewandowski"]()


def mesa_agua(loc):
    x, y, _ = loc
    m = mat("mesa_m", srgb(230, 230, 235), 0.5)
    cube("mesa", (x, y, 0.72), (0.35, 0.25, 0.02), m)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube(f"mesa_pata{sx}{sy}", (x + sx * 0.3, y + sy * 0.2, 0.36), (0.02, 0.02, 0.36), m)
    agua = mat("botella_m", srgb(60, 160, 255), 0.1)
    for i in range(4):
        cube(f"botella{i}", (x - 0.22 + 0.15 * i, y, 0.86), (0.035, 0.035, 0.12), agua, bevel=0.02)


def beber(p, f):
    """Mano a la boca (botella imaginaria)."""
    p.pose(f, shoulders=((0.05, 0.12), (-1.6, -0.1)), elbows=(-0.2, -2.1))
    p.cabeza(f, 0, 0.35, 0)


# ------------------------------------------------------------------ escenas
def s_mister(sc, dur):
    estadio_lleno()
    y, m, le = yo(), mister(), lewa()
    y.place((0.45, 1.2, 0), math.radians(-70), 1)
    y.reposo(1)
    y.expresion(1, "feliz")
    m.place((-0.55, 1.35, 0), math.radians(70), 1)
    m.reposo(1)
    m.expresion(1, "neutral")
    rotulo("txt_17", "TITULAR\n17 AÑOS", (0.35, 1.0, 2.35), F(0.9), size=0.16, col=(255, 210, 0))
    # «tú marcas a Lewandowski»: le señala a él y luego al fondo
    f1, f2 = F(dur * 0.45), F(dur * 0.62)
    m.pose(f1, shoulders=((0.05, 0.12), (-1.45, -0.05)), elbows=(-0.2, -0.1))
    m.expresion(f1, "enfadado")
    m.pose(f2, shoulders=((0.05, 0.12), (-1.2, -1.0)), elbows=(-0.2, -0.1))
    m.cabeza(f2, -0.5, 0, 0)
    y.cabeza(f2 + 3, -0.9, 0, 0)
    y.mirar(f2 + 3, -0.4, 0)
    y.expresion(f2 + 4, "sorpresa")
    y.expresion(F(dur * 0.85), "triste")
    # Lewandowski estira al fondo, tranquilo
    le.place((2.6, 5.5, 0), math.radians(-20), 1)
    le.reposo(1)
    le.expresion(1, "picaro")
    for i, f in enumerate(range(1, F(dur), 16)):
        le.pose(f, hips=(0.0, -0.9 if i % 2 else 0.0), knees=(0.05, 0.05 if i % 2 else 0.6),
                shoulders=((0.0, 2.6), (0.0, -2.6)) if i % 2 else ((0.05, 0.3), (0.05, -0.3)), elbows=(0, 0))
    for p, s in ((y, 700), (m, 701), (le, 702)):
        vida(p, dur, s)
    tc = dur * 0.66
    camera(sc, "c1", 0, tc, (0.15, -1.6, 1.55), (0.1, -1.2, 1.6), (0.0, 1.3, 1.45), lens=26)
    camera(sc, "c2", tc, dur, (1.5, -0.3, 1.5), (1.6, -0.1, 1.5), (2.6, 5.5, 1.2), lens=34)


def s_pegado(sc, dur):
    estadio_lleno()
    mesa_agua((1.6, 1.0, 0))
    y, le = yo(), lewa()
    le.expresion(1, "neutral")
    y.expresion(1, "enfadado")
    # Lewandowski camina hacia la mesa del agua; el chaval va pegado a su espalda
    ruta = [(-2.4, 2.6), (-0.6, 1.2), (1.6, 0.55)]
    fs = [1, F(dur * 0.4), F(dur * 0.62)]
    for (a, b), f0, f1 in zip(zip(ruta, ruta[1:]), fs, fs[1:]):
        d = Vector((b[0] - a[0], b[1] - a[1]))
        yaw = math.atan2(d.x, -d.y)
        le.correr(f0, f1, (a[0], a[1], 0), (b[0], b[1], 0), yaw=yaw, pasos_s=1.8, amp=0.45)
        off = -d.normalized() * 0.55
        y.correr(f0 + 3, f1 + 3, (a[0] + off.x, a[1] + off.y, 0), (b[0] + off.x, b[1] + off.y, 0), yaw=yaw,
                 pasos_s=1.8, amp=0.45)
    fb = F(dur * 0.62)
    le.place((1.6, 0.55, 0), 0, fb + 1)
    le.reposo(fb + 2)
    beber(le, fb + 8)
    y.place((1.25, 0.95, 0), math.radians(-20), fb + 4)
    beber(y, fb + 11)                                      # bebe también, a la vez
    le.reposo(F(dur * 0.85))
    le.cabeza(F(dur * 0.85), 0.9, 0, 0)                    # se gira y le mira
    le.expresion(F(dur * 0.85), "enfadado")
    y.reposo(F(dur * 0.88))
    y.expresion(F(dur * 0.88), "picaro")
    vida(le, dur, 710)
    vida(y, dur, 711)
    camera(sc, "c1", 0, dur, (0.2, -2.6, 1.6), (0.6, -2.0, 1.6), (-0.6, 1.4, 1.2), (1.4, 0.8, 1.4), lens=24)


def s_cero(sc, dur):
    estadio_lleno()
    y, le = yo(), lewa()
    le.place((-0.42, 1.4, 0), math.radians(12), 1)
    le.reposo(1)
    jarras(le, F(0.2))
    le.expresion(1, "enfadado")
    le.cabeza(F(0.5), 0.0, -0.1, -0.12)
    y.place((0.42, 1.45, 0), math.radians(-12), 1)
    y.reposo(1)
    brazos_cruzados(y, F(0.2))
    y.expresion(1, "feliz")
    rotulo("txt_cero", "0 TOQUES", (0.0, 1.2, 2.45), F(0.6), size=0.34, col=(255, 210, 0))
    ball = balon((-3.5, 3.4, 0.11))                         # el balón pasa de largo por detrás
    for i, f in enumerate(range(1, F(dur) + 1, 2)):
        u = f / F(dur)
        bola(ball, f, (-3.5 + 7.0 * u, 3.4, 0.11), (0, u * 40, 0))
    vida(le, dur, 720)
    vida(y, dur, 721)
    camera(sc, "c1", 0, dur, (0.0, -1.9, 1.5), (0.0, -1.5, 1.55), (0.0, 1.4, 1.5), lens=26)


def _duelo(y, le, ball, f0, fs, t_cross, fc=None):
    """Centro desde la derecha; los dos saltan. fs: fotograma del punto más alto."""
    A = Vector((0.0, GY + 5.0, 0))
    y.place((A.x - 0.3, A.y + 0.2, 0), math.radians(90), f0)
    le.place((A.x + 0.1, A.y - 0.15, 0), math.radians(90), f0)
    for p in (y, le):
        p.reposo(f0)
    y.expresion(f0, "enfadado")
    le.expresion(f0, "enfadado")
    # impulso
    for p, x, yy in ((y, A.x - 0.3, A.y + 0.2), (le, A.x + 0.1, A.y - 0.15)):
        fc = fs - 9 if fc is None else fc
        p.place((x, yy, 0), math.radians(90), fc)
        p.pose(fc, knees=(0.9, 0.9), hips=(-0.7, -0.7), shoulders=((0.6, 0.4), (0.6, -0.4)), elbows=(-0.4, -0.4),
               lean=0.25, pelvis_z=-0.15)
        p.place((x, yy, 0.62), math.radians(90), fs)
        p.pose(fs, knees=(0.2, 0.9), hips=(0.1, -0.5), shoulders=((-1.0, 1.4), (-1.0, -1.4)), elbows=(-0.6, -0.6),
               lean=-0.15)
    # centro: llega a la cabeza en fs
    tgt = Vector((A.x - 0.2, A.y + 0.05, 2.45))
    a = Vector((9.0, A.y + 3.0, 0.4))
    n = fs - t_cross
    for i in range(0, n + 1):
        u = i / n
        q = a.lerp(tgt, u)
        q.z += 2.2 * 4 * u * (1 - u)
        bola(ball, t_cross + i, tuple(q), (0, -u * 20, 0))
    return A, tgt


def s_salto(sc, dur):
    y, le, gk = yo(), lewa(), portero()
    ball = balon((9.0, GY + 8.0, 0.4))
    gk.place((0.0, GY + 0.45, 0), math.pi, 1)
    gk.pose(1, knees=(0.35, 0.35), shoulders=((0, 0.9), (0, -0.9)), elbows=(-0.3, -0.3), lean=0.25, pelvis_z=-0.08)
    gk.expresion(1, "neutral")
    fs = F(dur) + 6                                          # el punto más alto queda en la escena siguiente
    _duelo(y, le, ball, 1, fs, F(0.6), fc=F(dur * 0.55))
    # se elevan a cámara lenta durante toda la escena
    for p in (y, le):
        p.expresion(F(dur * 0.5), "grito")
    vida(y, dur, 730, skip=((0, dur),))
    vida(le, dur, 731, skip=((0, dur),))
    vida(gk, dur, 732)
    camera(sc, "c1", 0, dur, (-2.5, GY + 3.7, 0.7), (-2.2, GY + 4.0, 0.8), (0, GY + 5.0, 1.8), (0, GY + 5.0, 2.1),
           lens=22)


def s_cierre(sc, dur):
    y, le, gk = yo(), lewa(), portero()
    ball = balon((9.0, GY + 8.0, 0.4))
    gk.place((0.6, GY + 0.45, 0), math.pi, 1)
    gk.pose(1, knees=(0.35, 0.35), shoulders=((0, 0.9), (0, -0.9)), elbows=(-0.3, -0.3), lean=0.25, pelvis_z=-0.08)
    gk.expresion(1, "neutral")
    fs = F(0.35)
    A, tgt = _duelo(y, le, ball, fs - 9, fs, fs - (F(3.36) + 6 - F(0.6)), fc=fs - 4)
    # remate perfecto… hacia su propia portería (en -y)
    gol = Vector((-1.2, GY - 0.5, 1.7))
    n = int(0.55 * FPS)
    for i in range(1, n + 1):
        u = i / n
        q = tgt.lerp(gol, u)
        q.z += 0.4 * 4 * u * (1 - u)
        bola(ball, fs + i, tuple(q), (u * 30, 0, 0))
    bola(ball, fs + n + 6, (-1.3, GY - 1.4, 0.4))
    bola(ball, fs + n + 14, (-1.3, GY - 1.6, 0.11))
    # el portero se tira tarde, al lado contrario
    gk.root.rotation_mode = "XYZ"
    gk.place((0.6, GY + 0.45, 0), math.pi, fs + 2)
    key(gk.root, fs + 12, location=Vector((1.9, GY + 0.45, 0.8)), rotation_euler=(0, -math.radians(75), math.pi))
    key(gk.root, fs + 22, location=Vector((2.3, GY + 0.5, 0.32)), rotation_euler=(0, -math.radians(90), math.pi))
    gk.pose(fs + 12, shoulders=((0, 2.8), (0, -2.8)), elbows=(0, 0))
    gk.expresion(fs + 4, "sorpresa")
    # caen
    for p, x, yy in ((y, A.x - 0.3, A.y + 0.2), (le, A.x + 0.1, A.y - 0.15)):
        p.place((x, yy, 0), math.radians(90), fs + 9)
        p.reposo(fs + 14)
    fl = fs + n + 6
    y.cabeza(fl, -1.3, 0, 0)                                 # se gira: mira su portería
    y.expresion(fl, "sorpresa")
    le.expresion(fl + 4, "picaro")
    le.cabeza(fl + 4, 0.6, 0, 0)
    tc = dur * 0.55
    y.place((A.x - 0.3, A.y + 0.2, 0), math.radians(90), F(tc) - 1)
    y.place((A.x - 0.3, A.y + 0.2, 0), math.radians(200), F(tc) + 2)    # mira a cámara: «marqué yo»
    y.cabeza(F(tc) + 2, 0, -0.1, 0)
    y.expresion(F(tc) + 3, "triste")
    vida(y, dur, 740, skip=((0, 0.9),))
    vida(le, dur, 741, skip=((0, 0.9),))
    vida(gk, dur, 742)
    camera(sc, "c1", 0, tc, (-5.6, GY + 6.8, 1.6), (-5.8, GY + 6.0, 1.6), (-0.3, GY + 3.6, 1.5), (-0.6, GY + 1.5, 1.3),
           lens=18)
    camera(sc, "c2", tc, dur, (-1.3, GY + 7.3, 1.6), (-1.1, GY + 6.9, 1.6), (A.x - 0.3, A.y + 0.2, 1.5), lens=30)


ESCENAS = {"mister": s_mister, "pegado": s_pegado, "cero": s_cero, "salto": s_salto, "cierre": s_cierre}
ESTADIO_NORMAL = {"salto", "cierre"}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    if name in ESTADIO_NORMAL:
        estadio(tmpdir=out)
    finalizar(sc, FPS, F(dur), rw, rh, 12)
    d = f"{out}/x_3d_{name}"
    if only:
        for fr in only:
            sc.frame_set(fr)
            sc.render.filepath = f"{d}/s_{fr:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = d + "/f_"
        sc.render.use_overwrite = False         # reanudable: salta los fotogramas ya hechos
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
