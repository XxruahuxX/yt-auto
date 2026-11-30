"""«MODRIC vs PEDRI en un rondo imposible». Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.video_rondo SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]
Escenario: estadio girado (portería y grada detrás); los personajes miran hacia cámara (-Y)."""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import apoyar_pies, cube, key, mat, sphere, srgb
from .escenario import balon
from .famosos import FAMOSOS
from .pulido import finalizar
from .video_penalti import FPS, F, bola, camera, celebrar, chute, jarras, vida

M = Vector((-2.2, 1.8, 0))           # Modric
P = Vector((2.2, 1.8, 0))            # Pedri
B = Vector((-0.6, 2.2, 0))           # Bellingham
R = Vector((0.6, 1.5, 0))            # Ramos


def crack(k):
    return FAMOSOS[k]()


def yaw_hacia(a, b):
    d = Vector(b) - Vector(a)
    return math.atan2(d.x, -d.y)


def reparto(f=1):
    ps = {k: crack(k) for k in ("modric", "pedri", "bellingham", "ramos")}
    pos = {"modric": M, "pedri": P, "bellingham": B, "ramos": R}
    mira = {"modric": P + Vector((0, -2.5, 0)), "pedri": M + Vector((0, -2.5, 0)), "bellingham": M, "ramos": P}
    for k, p in ps.items():
        p.place(tuple(pos[k]), yaw_hacia(pos[k], mira[k]), f)
        p.reposo(f)
        p.expresion(f, "feliz" if k in ("modric", "pedri") else "enfadado")
    return ps


def pase(ball, f0, a, b, t, arco=0.0, curva=0.0, spin=30):
    """Pase raso de a a b (curva > 0: comba hacia -y, el exterior)."""
    a, b = Vector(a), Vector(b)
    n = max(2, int(t * FPS))
    for i in range(n + 1):
        u = i / n
        q = a.lerp(b, u)
        q.y -= curva * 4 * u * (1 - u)
        q.z = 0.11 + arco * 4 * u * (1 - u)
        bola(ball, f0 + i, tuple(q), (0, 0, u * spin))
    return f0 + n


def pie(p0, hacia, d=0.35):
    v = (Vector(hacia) - Vector(p0))
    v.z = 0
    return Vector(p0) + v.normalized() * d + Vector((0, 0, 0.11))


def trofeo(nombre, loc, tipo="balon"):
    oro = mat("oro", srgb(255, 196, 40), 0.15, coat=0.8)
    if tipo == "balon":
        o = sphere(nombre, loc, (0.13,) * 3, oro)
    else:
        o = cube(nombre, loc, (0.06, 0.06, 0.13), oro, bevel=0.03)
    cube(nombre + "_base", (loc[0], loc[1], loc[2] - 0.16), (0.06, 0.06, 0.04), mat("trofeo_base", srgb(30, 30, 34), 0.4))
    return o


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    estadio_lleno()
    ps = reparto()
    ball = balon(tuple(pie(M, P)))
    rotulo("txt_mo", "MODRIC", (M.x + 0.5, M.y - 0.3, 2.3), F(0.2), size=0.22, col=(255, 255, 255))
    rotulo("txt_pe", "PEDRI", (P.x - 0.5, P.y - 0.3, 2.3), F(0.7), size=0.22, col=(255, 255, 255))
    rotulo("txt_vs", "VS", (0, 1.4, 2.6), F(1.2), size=0.45, col=(255, 210, 0))
    # los del medio se preparan: saltitos de defensa
    for k in ("ramos", "bellingham"):
        p = ps[k]
        base = R if k == "ramos" else B
        for i, f in enumerate(range(F(dur * 0.5), F(dur), 5)):
            p.place((base.x, base.y, 0.06 if i % 2 else 0.0), yaw_hacia(base, M if k == "bellingham" else P), f)
            p.pose(f, knees=(0.35, 0.35), shoulders=((0, 0.6), (0, -0.6)), elbows=(-0.4, -0.4), lean=0.2)
    ps["ramos"].expresion(F(dur * 0.55), "grito")
    for i, p in enumerate(ps.values()):
        vida(p, dur, 900 + i)
    camera(sc, "c1", 0, dur, (0.0, -2.9, 1.8), (0.0, -2.5, 1.7), (0, 1.8, 1.25), lens=18)


def s_dato(sc, dur):
    estadio_lleno()
    ps = reparto()
    mo, pe = ps["modric"], ps["pedri"]
    mo.place((-0.55, 1.2, 0), 0, 1)
    pe.place((0.55, 1.2, 0), 0, 1)
    for k in ("ramos", "bellingham"):
        ps[k].place(C1.LEJOS, 0, 1)
    for p in (mo, pe):
        p.pose(F(0.3), shoulders=((-1.35, -0.25), (-1.35, 0.25)), elbows=(-0.6, -0.6))
    trofeo("balon_oro", (-0.55, 0.78, 1.38), "balon")
    trofeo("golden_boy", (0.55, 0.8, 1.32), "copa")
    rotulo("txt_bo", "BALÓN DE ORO\n2018", (-0.45, 1.0, 2.15), F(0.5), size=0.1, col=(255, 210, 0))
    rotulo("txt_gb", "GOLDEN BOY\n2021", (0.45, 1.0, 2.15), F(dur * 0.55), size=0.1, col=(255, 210, 0))
    mo.expresion(F(0.4), "feliz")
    pe.expresion(F(dur * 0.55), "feliz")
    mo.cabeza(F(dur * 0.6), -0.5, 0, 0)                       # se miran de reojo
    pe.cabeza(F(dur * 0.75), 0.5, 0, 0)
    mo.expresion(F(dur * 0.7), "picaro")
    pe.expresion(F(dur * 0.85), "picaro")
    vida(mo, dur, 910)
    vida(pe, dur, 911)
    camera(sc, "c1", 0, dur, (0.0, -1.6, 1.6), (0.0, -1.3, 1.6), (0.0, 1.2, 1.55), lens=26)


def s_modric(sc, dur):
    estadio_lleno()
    ps = reparto()
    mo, pe, be = ps["modric"], ps["pedri"], ps["bellingham"]
    a = pie(M, P)
    ball = balon(tuple(a))
    fk = F(0.7)
    mo.cabeza(F(0.3), 0.9, 0.05, 0)                           # mira a la grada, no a Pedri
    mo.mirar(F(0.3), 0.4, 0)
    mo.expresion(F(0.3), "picaro")
    # exterior: golpeo con la pierna derecha cruzada hacia fuera
    mo.pose(fk - 3, hips=(-0.2, 0.7), knees=(0.2, 1.1), shoulders=((0.1, 0.6), (0.1, -0.6)), elbows=(-0.3, -0.3))
    mo.pose(fk + 2, hips=(-0.1, -0.5), knees=(0.15, 0.2), shoulders=((0.1, 0.8), (0.1, -0.8)), elbows=(-0.3, -0.3),
            twist=-0.35)
    mo.reposo(fk + 12)
    llega = pase(ball, fk, a, pie(P, M), 0.9, curva=1.8)
    # Bellingham se tira y no llega
    be.pose(fk + 4, knees=(0.6, 0.2), hips=(-0.6, 0.4), shoulders=((0.2, 1.2), (0.2, -1.2)), lean=0.3)
    be.place((B.x, B.y - 0.35, 0), yaw_hacia(B, M) - 0.6, fk + 8)
    be.expresion(fk + 10, "sorpresa")
    pe.expresion(llega - 2, "feliz")
    pe.pose(llega, hips=(0.0, -0.4), knees=(0.05, 0.3), shoulders=((0.05, 0.4), (0.05, -0.4)), elbows=(-0.3, -0.3))
    pe.reposo(llega + 6)
    for i, p in enumerate(ps.values()):
        vida(p, dur, 920 + i)
    camera(sc, "c1", 0, dur, (-1.6, -2.4, 1.5), (-0.9, -2.6, 1.6), (-1.6, 1.8, 1.2), (0.6, 1.8, 1.1), lens=22)


def s_pedri(sc, dur):
    estadio_lleno()
    ps = reparto()
    pe, be = ps["pedri"], ps["bellingham"]
    a = pie(P, M)
    ball = balon(tuple(a))
    # Bellingham llega a presionar
    be.expresion(1, "enfadado")
    bf = P + Vector((-0.95, -0.2, 0))
    be.correr(1, F(0.7), tuple(B), tuple(bf), yaw=yaw_hacia(B, P), pasos_s=3.0)
    # Pedri se gira sobre sí mismo con el balón pegado (croqueta)
    f0, f1 = F(0.6), F(1.3)
    y0 = yaw_hacia(P, M)
    for f in range(f0, f1 + 1):
        u = (f - f0) / (f1 - f0)
        u = u * u * (3 - 2 * u)
        yw = y0 + 2 * math.pi * u
        pe.place((P.x + 0.15 * math.sin(math.pi * u), P.y, 0), yw, f)
        q = Vector(P) + Vector((math.sin(yw), -math.cos(yw), 0)) * 0.3 + Vector((0, 0, 0.11))
        bola(ball, f, tuple(q), (0, 0, yw))
    pe.pose(f0, knees=(0.3, 0.3), shoulders=((0.1, 0.9), (0.1, -0.9)), elbows=(-0.4, -0.4), lean=0.15)
    pe.reposo(f1 + 4)
    pe.expresion(f0, "picaro")
    # Bellingham se va al suelo
    be.root.rotation_mode = "XYZ"
    fb = F(1.0)
    be.place(tuple(bf), yaw_hacia(bf, P), fb)
    key(be.root, fb + 6, location=bf + Vector((0.3, -0.1, 0.45)), rotation_euler=(0, math.radians(-55), yaw_hacia(bf, P)))
    key(be.root, fb + 12, location=bf + Vector((0.55, -0.2, 0.28)), rotation_euler=(0, math.radians(-90), yaw_hacia(bf, P)))
    be.pose(fb + 6, hips=(-0.5, 0.4), knees=(0.4, 0.6), shoulders=((0.1, 1.6), (0.1, -1.6)), elbows=(-0.2, -0.2))
    be.expresion(fb + 4, "sorpresa")
    be.expresion(fb + 14, "triste")
    pe.expresion(f1 + 2, "feliz")
    for i, (k, p) in enumerate(ps.items()):
        vida(p, dur, 930 + i, skip=((0, dur),) if k == "bellingham" else ())
    camera(sc, "c1", 0, dur, (3.4, -2.2, 1.5), (3.1, -1.9, 1.5), (P.x - 0.4, P.y, 0.9), lens=24)


def s_ramos(sc, dur):
    estadio_lleno()
    ps = reparto()
    ra, mo, pe = ps["ramos"], ps["modric"], ps["pedri"]
    ps["bellingham"].place(C1.LEJOS, 0, 1)
    a = pie(P, M)
    ball = balon(tuple(a))
    ra.expresion(1, "grito")
    # Ramos corre con los brazos abiertos de un lado a otro, como si pudiera cubrir a los dos
    pts = [R, Vector((-0.9, 1.6, 0)), Vector((0.9, 1.6, 0)), Vector((-0.4, 1.6, 0))]
    fs = [1, F(dur * 0.33), F(dur * 0.66), F(dur)]
    for (a0, a1), f0, f1 in zip(zip(pts, pts[1:]), fs, fs[1:]):
        ra.correr(f0, f1, tuple(a0), tuple(a1), yaw=yaw_hacia(a0, a1), pasos_s=3.4)
    for f in range(1, F(dur), 4):
        key(ra.sh["L"], f, rotation_euler=(0.0, 1.5, 0))
        key(ra.sh["R"], f, rotation_euler=(0.0, -1.5, 0))
    # mientras, se la pasan con un toque
    llega = pase(ball, F(0.3), a, pie(M, P), 0.7)
    llega = pase(ball, llega + 3, pie(M, P), pie(P, M), 0.7)
    mo.expresion(F(0.5), "picaro")
    pe.expresion(F(1.2), "picaro")
    for i, p in enumerate(ps.values()):
        vida(p, dur, 940 + i)
    camera(sc, "c1", 0, dur, (0.0, -3.4, 1.7), (0.0, -3.0, 1.65), (0, 1.7, 1.1), lens=19)


def s_cierre(sc, dur):
    estadio_lleno()
    ps = reparto()
    ra, be, mo, pe = ps["ramos"], ps["bellingham"], ps["modric"], ps["pedri"]
    r0, b0 = Vector((-0.6, 1.8, 0)), Vector((0.7, 1.8, 0))
    for p, q in ((ra, r0), (be, b0)):
        p.place(tuple(q), 0, 1)                                # de frente a cámara, piernas abiertas
        p.pose(1, hips=(0.0, 0.0), knees=(0.3, 0.3), shoulders=((0, 0.6), (0, -0.6)), elbows=(-0.4, -0.4), lean=0.2)
        p.expresion(1, "enfadado")
    for k in ("ramos", "bellingham"):                           # abre las piernas: brazos al aire
        pass
    a = pie(M, P)
    ball = balon(tuple(a))
    # caño a Ramos y caño a Bellingham
    via1 = Vector((r0.x, r0.y, 0.11))
    via2 = Vector((b0.x, b0.y, 0.11))
    f1 = pase(ball, F(0.25), a, via1, 0.35)
    f2 = pase(ball, f1, via1, via2, 0.35)
    f3 = pase(ball, f2, via2, pie(P, M), 0.35)
    for p, f in ((ra, f1), (be, f2)):
        p.cabeza(f - 2, 0, -0.7, 0)                             # miran abajo, entre sus piernas
        p.expresion(f, "sorpresa")
        p.cabeza(f + 10, 0, -0.75, 0.1)
    # Modric y Pedri miran a cámara: «¿para ti quién gana?»
    mo.place(tuple(M), 0, f3 + 4)
    pe.place(tuple(P), 0, f3 + 4)
    for p in (mo, pe):
        p.expresion(f3 + 4, "feliz")
    mo.pose(f3 + 6, shoulders=((0.05, 0.12), (-1.4, -0.4)), elbows=(-0.2, -0.1))
    pe.pose(f3 + 6, shoulders=((-1.4, 0.4), (0.05, -0.12)), elbows=(-0.1, -0.2))
    for i, p in enumerate(ps.values()):
        vida(p, dur, 950 + i)
    camera(sc, "c1", 0, dur, (0.0, -1.5, 0.55), (0.0, -2.6, 1.2), (0.0, 1.8, 0.45), (0.0, 1.8, 1.2), lens=18)


ESCENAS = {"gancho": s_gancho, "dato": s_dato, "modric": s_modric, "pedri": s_pedri, "ramos": s_ramos,
           "cierre": s_cierre}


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
