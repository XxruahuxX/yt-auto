"""«La Concentración», capítulo 6: El espía. Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.cap06 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap01 import ORDEN, POS, linea, mate, ojos_cerrados, reparto
from .cap05 import campo, espia, flotar
from .core import all_fcurves, apoyar_pies, cube, key, mat, setup_render, srgb
from .droides import hablar_droide
from .cap04 import bailar
from .escenario import estadio
from .video_anime import hablar
from .video_penalti import FPS, F, camera, vida

DROIDE_V = (0.0, 0.9, 0.35)          # donde flota el espía en el vestuario (mirando a los jugadores)


# ------------------------------------------------------------------ atrezo
def vestuario():
    """Ahora en mitad del estadio: el estadio girado 180° para que la portería y la grada llena queden
    detrás de los jugadores (que miran a -Y, hacia cámara)."""
    antes = set(bpy.data.objects)
    estadio(publico=True, tmpdir=C1.OUT)
    bpy.ops.object.empty_add(location=(0, 0, 0))
    giro = bpy.context.active_object
    giro.name = "giro_estadio"
    for o in list(bpy.data.objects):
        if o in antes or o is giro or o.parent is not None or o.type in ("CAMERA",) or o.name == "sol":
            continue
        o.parent = giro
    giro.rotation_euler = (0, 0, math.pi)
    giro.location = (0, -2.0, 0)

def rotulo(nombre, texto, loc, f_in, size=0.13, col=(255, 40, 30)):
    """Texto holográfico rojo que aparece en f_in (escala 0 -> 1), mirando a cámara (-Y)."""
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.active_object
    t.name = nombre
    t.data.body = texto
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.size = size
    t.data.extrude = 0.004
    t.rotation_euler = (math.radians(90), 0, 0)
    t.data.materials.append(mat(nombre + "_m", srgb(*col), 0.3, emit=8.0))
    key(t, 1, scale=(0, 0, 0))
    key(t, max(1, f_in - 1), scale=(0, 0, 0))
    key(t, f_in + 4, scale=(1.15, 1.15, 1.15))
    key(t, f_in + 7, scale=(1, 1, 1))
    return t


def haz(origen, destino, f0, f1, nombre="haz"):
    """Rayo de escaneo: cilindro rojo fino del droide al objetivo, visible entre f0 y f1."""
    a, b = Vector(origen), Vector(destino)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=d.length, location=tuple((a + b) / 2))
    c = bpy.context.active_object
    c.name = nombre
    c.rotation_mode = "QUATERNION"
    c.rotation_quaternion = d.to_track_quat("Z", "Y")
    c.data.materials.append(mat("haz_m", srgb(255, 30, 20), 0.3, emit=15.0))
    c.visible_shadow = False
    key(c, 1, scale=(0, 0, 0))
    key(c, max(1, f0 - 1), scale=(0, 0, 0))
    key(c, f0, scale=(1, 1, 1))
    key(c, f1, scale=(1, 1, 1))
    key(c, f1 + 1, scale=(0, 0, 0))
    return c


def droide_vestuario(rot=math.pi):
    r, ojos, rec = espia(DROIDE_V)
    r.rotation_euler = (0, 0, rot)
    key(r, 1, rotation_euler=(0, 0, rot))
    return r, ojos


def cabeza_de(k):
    x, y = POS[k]
    return (x, y, 1.75)


# ------------------------------------------------------------------ escenas
def s_persigue(sc, dur):
    ps = reparto(["mbappe", "cr7", "haaland", "neymar"])
    vestuario()
    r, ojos, rec = espia((-6.0, 4.0, 0.3))
    n = F(dur)
    fc = F(dur * 0.62)                                        # Mbappé lo alcanza aquí
    for f in range(1, n + 1, 2):
        u = min(1.0, f / fc)
        x = -6.0 + 8.75 * u
        z = 0.3 + 0.08 * math.sin(f * 0.6) if f < fc else 0.25
        key(r, f, location=Vector((x, 4.0, z)), rotation_euler=(0, 0, math.radians(90) * (1 if f < fc else 0.4)))
    mb = ps["mbappe"]
    mb.place((-9.5, 4.3, 0), math.radians(90), 1)
    mb.correr(1, fc, (-9.5, 4.3, 0), (1.9, 4.3, 0), yaw=math.radians(90), pasos_s=3.6)
    mb.place((1.9, 4.3, 0), math.radians(90), fc + 2)
    mb.reposo(fc + 2)
    mb.pose(fc + 2, shoulders=((-1.5, 0.15), (-1.5, -0.15)), elbows=(-0.3, -0.3))   # lo sujeta
    mb.expresion(fc, "feliz")
    for j, (k, x0) in enumerate((("cr7", -10.5), ("haaland", -11.5), ("neymar", -12.2))):
        p = ps[k]
        p0, p1 = (x0, 4.8 + 0.6 * j, 0), (x0 + 7.5, 4.8 + 0.6 * j, 0)
        p.place(p0, math.radians(90), 1)
        p.correr(1, n, p0, p1, yaw=math.radians(90), pasos_s=2.6)
        p.expresion(1, "enfadado")
    for j, p in enumerate(ps.values()):
        vida(p, dur, 300 + j, skip=((0, dur),))
    bpy.ops.object.empty_add(location=(0, 0, 1.0))
    mira = bpy.context.active_object
    mira.parent = mb.root
    mira.location = (0, 0, 1.0)
    camera(sc, "c1", 0, dur * 0.6, (-7.0, 0.6, 1.4), (0.0, 0.6, 1.4), None, lens=32, follow=mira)
    camera(sc, "c2", dur * 0.6, dur, (2.9, 1.9, 1.5), (2.8, 2.1, 1.5), (2.1, 4.2, 1.1), lens=30)


def s_vestuario(sc, dur):
    ps = reparto()
    vestuario()
    linea(ps)
    r, ojos = droide_vestuario()
    flotar(r, 1, F(dur), DROIDE_V)
    for j, k in enumerate(ORDEN):
        p = ps[k]
        p.reposo(1)
        p.expresion(1, "neutral")
        p.mirar(1, 0, -0.3)
        p.expresion(F(1.8 + 0.06 * j), "sorpresa")
        vida(p, dur, 310 + j)
    # el rayo barre la fila de izquierda a derecha
    ojo = (0.0, 1.05, 1.85)
    for i, k in enumerate(("cr7", "haaland", "kane", "mbappe")):
        f0 = F(1.6 + 0.5 * i)
        haz(ojo, cabeza_de(k), f0, f0 + 10, f"haz{i}")
    camera(sc, "c1", 0, dur, (2.4, -1.6, 1.7), (2.1, -1.3, 1.7), (0.0, 1.8, 1.4), lens=24)


def s_cr7(sc, dur):
    ps = reparto(["cr7", "haaland", "lamine"])
    vestuario()
    linea(ps)
    cr = ps["cr7"]
    r, ojos = droide_vestuario()
    flotar(r, 1, F(dur), DROIDE_V)
    for p in ps.values():
        p.reposo(1)
        p.expresion(1, "neutral")
    haz((0.0, 1.05, 1.85), cabeza_de("cr7"), F(0.2), F(dur))
    x, y = POS["cr7"]
    rotulo("txt_cr7", "99 % HUMANO\n1 % GIMNASIO", (x, y - 0.5, 2.45), F(0.9))
    cr.pose(F(1.6), shoulders=((-0.1, 1.35), (-0.1, -1.35)), elbows=(-1.9, -1.9))     # saca bíceps
    cr.expresion(F(1.6), "picaro")
    ps["haaland"].expresion(F(2.4), "picaro")
    for j, p in enumerate(ps.values()):
        vida(p, dur, 320 + j)
    camera(sc, "c1", 0, dur, (-1.1, -0.9, 1.9), (-1.2, -0.6, 1.95), (-1.45, 3.0, 1.85), lens=26)


def s_messi(sc, dur):
    ps = reparto(["messi", "lamine", "neymar"])
    vestuario()
    linea(ps)
    me = ps["messi"]
    r, ojos = droide_vestuario()
    flotar(r, 1, F(dur), DROIDE_V)
    for p in ps.values():
        p.reposo(1)
        p.expresion(1, "neutral")
    haz((0.0, 1.05, 1.85), cabeza_de("messi"), F(0.2), F(dur))
    x, y = POS["messi"]
    rotulo("txt_messi", "ERROR\nDEMASIADO\nTRANQUILO", (x, y - 0.5, 2.2), F(0.7), size=0.075)
    ojos_cerrados(me, F(0.5))                                   # ni se inmuta
    me.expresion(F(0.5), "feliz")
    # chispas en el droide: los ojos parpadean del fallo
    s = ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for i, f in enumerate(range(F(0.8), F(dur), 3)):
        s.default_value = 14.0 if i % 2 else 1.0
        s.keyframe_insert("default_value", frame=f)
    for j, p in enumerate(ps.values()):
        vida(p, dur, 330 + j, skip=((0, dur),) if p is me else ())
    camera(sc, "c1", 0, dur, (-0.6, -0.1, 1.75), (-0.7, 0.1, 1.75), (-0.95, 2.0, 1.75), lens=28)


def s_haaland(sc, dur):
    ps = reparto(["haaland", "cr7", "kane"])
    vestuario()
    linea(ps)
    ha = ps["haaland"]
    hx, hy = POS["haaland"]
    r, ojos = droide_vestuario()
    flotar(r, 1, F(0.5), DROIDE_V)
    # Haaland coge el droide y lo acerca a la boca (sin llegar a tocarla)
    delante = Vector((hx, hy - 0.55, 0.15))
    key(r, F(0.9), location=delante)
    for i, f in enumerate(range(F(0.9), F(dur), 3)):           # el droide tiembla
        j = 0.025 * math.sin(i * 2.1)
        key(r, f, location=delante + Vector((j, 0, 0)), rotation_euler=(0, j * 3, math.pi))
    ha.pose(F(0.9), shoulders=((-1.3, 0.25), (-1.3, -0.25)), elbows=(-0.5, -0.5), lean=0.12)
    ha.expresion(1, "feliz")
    hablar(ha, F(1.0), F(dur - 0.3), "feliz", "grito", cada=4)
    s = ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for i, f in enumerate(range(F(1.0), F(dur), 4)):
        s.default_value = 14.0 if i % 2 else 2.0
        s.keyframe_insert("default_value", frame=f)
    ps["cr7"].expresion(F(1.2), "sorpresa")
    ps["kane"].expresion(F(1.4), "neutral")
    for j, p in enumerate(ps.values()):
        vida(p, dur, 340 + j, skip=((0, dur),) if p is ha else ())
    camera(sc, "c1", 0, dur, (0.6, 0.3, 1.6), (0.5, 0.5, 1.6), (hx, hy - 0.3, 1.5), lens=26)


def s_senal(sc, dur):
    ps = reparto()
    vestuario()
    linea(ps)
    r, ojos = droide_vestuario()
    flotar(r, 1, F(dur), DROIDE_V)
    # columna de luz desde la antena hasta el techo
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.06, depth=2.0, location=(0.0, 0.9, 3.2))
    col = bpy.context.active_object
    col.name = "senal"
    col.data.materials.append(mat("senal_m", srgb(255, 60, 40), 0.3, emit=25.0))
    col.visible_shadow = False
    key(col, 1, scale=(0, 0, 0))
    key(col, F(0.4), scale=(0, 0, 0))
    key(col, F(0.6), scale=(1, 1, 1))
    for j, k in enumerate(ORDEN):
        p = ps[k]
        p.reposo(1)
        p.expresion(1, "neutral")
        p.mirar(F(0.6 + 0.05 * j), 0, 0.5)
        p.cabeza(F(0.6 + 0.05 * j), 0, 0.3, 0)
        p.expresion(F(0.8), "sorpresa")
        p.expresion(F(dur * 0.55 + 0.05 * j), "grito")
        vida(p, dur, 350 + j)
    rotulo("txt_senal", "PARTIDO:\nMAÑANA", (-1.0, 0.5, 2.45), F(dur * 0.5), size=0.15)
    camera(sc, "c1", 0, dur, (0.0, -2.8, 1.2), (0.0, -2.4, 1.25), (0, 1.5, 2.0), lens=22)


def s_adios(sc, dur):
    ps = reparto(["cr7", "messi", "mbappe", "lamine", "neymar"])
    vestuario()
    linea(ps)
    r, ojos = droide_vestuario(rot=0.0)                     # se gira a cámara para despedirse
    flotar(r, 1, F(dur), DROIDE_V)
    boca = bpy.data.materials["espia_boca"]
    hablar_droide(boca, F(0.2), F(dur * 0.6))
    s = ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    s.default_value = 12.0
    s.keyframe_insert("default_value", frame=F(dur * 0.62))
    s.default_value = 0.0
    s.keyframe_insert("default_value", frame=F(dur * 0.7))         # se apaga
    tc = dur * 0.58
    for j, p in enumerate(ps.values()):
        p.reposo(1)
        p.expresion(1, "neutral")
        p.expresion(F(tc + 0.1 + 0.05 * j), "enfadado")
        vida(p, dur, 360 + j)
    camera(sc, "c1", 0, tc, (0.1, -0.7, 1.75), (0.05, -0.5, 1.75), (0.0, 0.9, 1.6), lens=30)
    camera(sc, "c2", tc, dur, (0.0, -2.6, 1.6), (0.0, -2.3, 1.6), (0, 2.3, 1.35), lens=24)


def s_vini(sc, dur):
    ps = reparto(["lamine", "vini", "neymar"])
    vestuario()
    pos = {"lamine": (-0.95, 2.0), "vini": (0.95, 2.0), "neymar": (2.1, 2.2)}
    for k, (x, y) in pos.items():
        ps[k].place((x, y, 0), 0, 1)
        ps[k].reposo(1)
        ps[k].expresion(1, "neutral")
    vi, ne = ps["vini"], ps["neymar"]
    r, ojos = droide_vestuario()
    flotar(r, 1, F(dur), DROIDE_V)
    haz((0.0, 1.05, 1.85), (0.95, 2.0, 1.72), F(0.2), F(dur))
    rotulo("txt_vini", "ERROR\nNO SE ESTÁ\nQUIETO", (0.95, 1.5, 2.3), F(0.9), size=0.075)
    vi.expresion(F(0.3), "feliz")
    bailar(vi, F(0.3), F(dur), cada=7, amp=0.9)
    ne.expresion(F(dur * 0.6), "feliz")
    bailar(ne, F(dur * 0.6), F(dur), cada=7, amp=0.9, fase=2)          # Neymar se apunta
    s = ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for i, f in enumerate(range(F(0.8), F(dur), 3)):
        s.default_value = 14.0 if i % 2 else 1.0
        s.keyframe_insert("default_value", frame=f)
    ps["lamine"].expresion(F(1.0), "picaro")
    vida(ps["lamine"], dur, 335)
    camera(sc, "c1", 0, dur, (0.7, -0.6, 1.6), (0.75, -0.35, 1.6), (1.2, 2.0, 1.5), lens=22)


ESCENAS = {"persigue": s_persigue, "vestuario": s_vestuario, "cr7": s_cr7, "messi": s_messi, "vini": s_vini,
           "haaland": s_haaland,
           "senal": s_senal, "adios": s_adios}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur), solo_medir=bool(os.environ.get("SOLO_MEDIR"))), 3),
          flush=True)
    if os.environ.get("SOLO_MEDIR"):
        return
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
    sc.cycles.light_sampling_threshold = 0.05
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
