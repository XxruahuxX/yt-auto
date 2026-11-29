"""«¿Y si los cracks jugaran en un campo de HIELO?» Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.video_hielo SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from .core import all_fcurves, apoyar_pies, key, setup_render
from .escenario import GY, balon, estadio
from .famosos import FAMOSOS
from .video_penalti import FPS, F, bola, camera, celebrar, chute, vida


def hielo():
    """El césped pasa a ser una pista de hielo: azul muy claro y casi espejo."""
    m = bpy.data.materials.get("cesped")
    if not m:
        return
    b = m.node_tree.nodes["Principled BSDF"]
    for lk in list(b.inputs["Base Color"].links):
        m.node_tree.links.remove(lk)
    b.inputs["Base Color"].default_value = (0.62, 0.8, 0.92, 1)
    b.inputs["Roughness"].default_value = 0.06
    for nm in ("Coat Weight", "Clearcoat"):
        if nm in b.inputs:
            b.inputs[nm].default_value = 0.8


def campo(out):
    estadio(tmpdir=out)
    hielo()


def crack(k):
    return FAMOSOS[k]()


def aspas(p, f0, f1, cada=4):
    """Brazos como aspas de molino: no hay manera de mantener el equilibrio."""
    for i, f in enumerate(range(f0, f1 + 1, cada)):
        a = 2.4 if i % 2 else 0.6
        p.pose(f, knees=(0.3, 0.3), shoulders=((-0.4, a), (-0.4, -(3.0 - a))), elbows=(-0.2, -0.2), lean=0.1)


def deslizar(p, f0, f1, p0, p1, yaw=0.0, balanceo=0.12):
    """Se desliza recto de p0 a p1 tambaleándose (inclinación lateral)."""
    p0, p1 = Vector(p0), Vector(p1)
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / max(1, f1 - f0)
        u = 1 - (1 - u) ** 2                                  # frena poco a poco
        q = p0.lerp(p1, u)
        tb = balanceo * math.sin((f - f0) * 0.45)
        key(p.root, f, location=q, rotation_euler=(0, tb, yaw))


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "messi", "mbappe", "haaland")}
    campo(OUT)
    for j, (k, x) in enumerate((("cr7", -1.35), ("messi", -0.45), ("mbappe", 0.45), ("haaland", 1.35))):
        p = ps[k]
        y0 = 1.0 * (j % 2)
        p.place((x, y0, 0), 0, 1)
        p.reposo(1)
        p.expresion(1, "sorpresa")
        if k != "messi":
            aspas(p, F(0.6 + 0.15 * j), F(dur), cada=5 + j)
            deslizar(p, F(0.6), F(dur), (x, y0, 0), (x + 0.12 * math.copysign(1, x), y0 + 0.1, 0), 0, 0.15)
        else:
            p.expresion(F(0.8), "neutral")
        vida(p, dur, 200 + j)
    camera(sc, "c1", 0, dur, (0.0, -5.4, 1.4), (0.0, -4.7, 1.4), (0, 0.5, 1.0), lens=22)


def s_cr7(sc, dur):
    p = crack("cr7")
    campo(OUT)
    ball = balon((0, GY + 11, 0.11))
    st = (0.6, GY + 13.5, 0)
    p.place(st, math.radians(-10), 1)
    p.reposo(1)
    p.expresion(1, "enfadado")
    fk = F(1.0)
    p.correr(F(0.2), fk - 4, st, (0.15, GY + 11.6, 0), yaw=math.radians(-10), pasos_s=2.4)
    chute(p, fk - 3, (0.15, GY + 11.6, 0), math.radians(-10))
    # el balón va a la escuadra
    a, b = Vector((0, GY + 11, 0.11)), Vector((-1.8, GY - 0.6, 1.7))
    bola(ball, fk, tuple(a), (0, 0, 0))
    for i in range(1, 13, 2):
        u = i / 12
        bola(ball, fk + i, tuple(a.lerp(b, u)), (-u * 25, 0, 0))
    bola(ball, fk + 22, (-1.6, GY - 0.9, 0.11))
    # ...y él resbala detrás, hasta dentro de la portería
    p.expresion(fk + 8, "sorpresa")
    aspas(p, fk + 8, F(dur) - 12)
    deslizar(p, fk + 8, F(dur) - 10, (0.15, GY + 11.6, 0), (-0.2, GY - 0.8, 0), math.radians(-10), 0.2)
    p.pose(F(dur) - 8, knees=(0.4, 0.4), shoulders=((0.2, 0.8), (0.2, -0.8)), elbows=(-1.4, -1.4))   # en jarras
    p.expresion(F(dur) - 8, "enfadado")
    vida(p, dur, 210)
    camera(sc, "c1", 0, dur, (2.6, GY + 15.0, 1.7), (2.2, GY + 6.0, 1.6), (0.3, GY + 11.5, 1.1), (0, GY, 1.1), lens=26)


def s_mbappe(sc, dur):
    p = crack("mbappe")
    campo(OUT)
    a, b, c = (0.3, 14.0, 0), (0.1, 1.0, 0), (-0.1, -3.2, 0)
    p.place(a, 0, 1)
    p.expresion(1, "feliz")
    tb = dur * 0.45
    p.correr(1, F(tb), a, b, yaw=0.0, pasos_s=3.4)
    p.expresion(F(tb), "sorpresa")
    aspas(p, F(tb), F(dur), cada=3)
    deslizar(p, F(tb), F(dur) - 4, b, c, 0.0, 0.25)
    p.expresion(F(dur) - 6, "grito")
    vida(p, dur, 220, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (-0.6, -5.0, 1.4), (-0.3, -4.6, 1.45), (0.2, 6.0, 1.1), (-0.1, -3.2, 1.6), lens=28)


def s_haaland(sc, dur):
    p = crack("haaland")
    campo(OUT)
    a, b = (0.0, 3.0, 0), (0.0, 0.6, 0)
    p.place(a, 0, 1)
    p.expresion(1, "neutral")
    n = F(dur)
    for f in range(1, n + 1, 2):                               # pasitos de pingüino: balanceo lateral
        u = (f - 1) / max(1, n - 1)
        q = Vector(a).lerp(Vector(b), u)
        tb = 0.14 * math.sin(f * 0.5)
        key(p.root, f, location=q, rotation_euler=(0, tb, 0))
        sL = 0.12 * math.sin(f * 0.5)
        p.pose(f, hips=(-sL, sL), knees=(0.15, 0.15), shoulders=((0.1, 0.45), (0.1, -0.45)), elbows=(0.0, 0.0))
    p.expresion(F(dur * 0.5), "feliz")
    vida(p, dur, 230)
    camera(sc, "c1", 0, dur, (0.0, -2.2, 1.0), (0.0, -1.8, 1.0), (0, 1.5, 1.0), lens=26)


def s_messi(sc, dur):
    p = crack("messi")
    campo(OUT)
    ball = balon((0, 0, 0.11))
    pts = [(0.0, GY + 22, 0), (0.9, GY + 18.5, 0), (-0.8, GY + 15.5, 0), (0.7, GY + 12.5, 0)]
    yaws = [math.radians(-14), math.radians(28), math.radians(-25)]
    p.place(pts[0], yaws[0], 1)
    p.expresion(1, "neutral")
    tramos = len(pts) - 1
    t_reg = dur * 0.62
    for i in range(tramos):
        f0, f1 = F(t_reg * i / tramos) + (1 if i == 0 else 0), F(t_reg * (i + 1) / tramos)
        p.correr(f0, f1, pts[i], pts[i + 1], yaw=yaws[i], pasos_s=2.6)
        for f in range(f0, f1 + 1, 2):                         # el balón pegado al pie, por delante
            u = (f - f0) / max(1, f1 - f0)
            q = Vector(pts[i]).lerp(Vector(pts[i + 1]), u)
            bola(ball, f, (q.x - 0.05, q.y - 0.4, 0.11), (-(f * 0.5), 0, 0))
    fk = F(t_reg) + 2
    chute(p, fk - 3, pts[-1], math.radians(10))
    a, b = Vector((pts[-1][0] - 0.05, pts[-1][1] - 0.4, 0.11)), Vector((1.2, GY - 0.6, 0.6))
    for i in range(1, 11, 2):
        u = i / 10
        bola(ball, fk + i, tuple(a.lerp(b, u)), (-u * 25, 0, 0))
    bola(ball, fk + 20, (1.0, GY - 0.9, 0.11))
    p.expresion(fk + 6, "feliz")
    celebrar(p, fk + 8, F(dur), pts[-1], (2.0, GY + 13.5, 0), yaw=math.radians(160))
    vida(p, dur, 240, skip=((0, dur),))
    camera(sc, "c1", 0, dur * 0.65, (2.2, GY + 25.2, 1.4), (2.0, GY + 17.5, 1.4), (0, GY + 22, 0.9), (0.7, GY + 12.5, 0.9),
           lens=26)
    camera(sc, "c2", dur * 0.65, dur, (2.2, GY + 15.5, 1.6), (2.0, GY + 15.0, 1.6), (0.8, GY, 1.0), (1.2, GY + 6, 1.0), lens=24)


def s_cierre(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "messi", "mbappe", "haaland")}
    campo(OUT)
    ball = balon((0.4, 0.6, 0.11))
    for j, (k, x) in enumerate((("cr7", -1.35), ("mbappe", -0.45), ("messi", 0.45), ("haaland", 1.35))):
        p = ps[k]
        y0 = 1.0 * (j % 2)
        p.place((x, y0, 0), 0, 1)
        p.reposo(1)
        if k == "messi":
            p.expresion(1, "picaro")
            bola(ball, 1, (x - 0.05, y0 - 0.4, 0.11))
        else:
            p.expresion(1, "sorpresa")
            aspas(p, 1, F(dur), cada=6 + j)
            deslizar(p, 1, F(dur), (x, y0, 0), (x + 0.1 * math.copysign(1, x), y0 + 0.1, 0), 0, 0.12)
        vida(p, dur, 250 + j)
    camera(sc, "c1", 0, dur, (0.0, -5.0, 1.4), (0.0, -4.6, 1.4), (0, 0.5, 1.05), lens=22)


ESCENAS = {"gancho": s_gancho, "cr7": s_cr7, "mbappe": s_mbappe, "haaland": s_haaland, "messi": s_messi, "cierre": s_cierre}
OUT = "/tmp"


def main():
    global OUT
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    cuts = sorted(m.frame for m in sc.timeline_markers if m.frame > 1)
    for o in bpy.data.objects:
        for fc in all_fcurves(o):
            if fc.modifiers:
                continue
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            for i, kp in enumerate(kps):
                kp.interpolation = "BEZIER"
                if i + 1 < len(kps):
                    nf = kps[i + 1].co.x
                    if any(kp.co.x < c and c <= nf <= c + 1 for c in cuts):
                        kp.interpolation = "CONSTANT"
    setup_render(sc, rw, rh, FPS, F(dur), 12)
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
