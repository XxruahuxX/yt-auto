"""«La Concentración», capítulo 8: El rescate. Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.cap08 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap04 import bailar
from .cap06 import rotulo, vestuario as estadio_lleno
from .cap07 import destello, fila, mister
from .core import apoyar_pies, key, mat, sphere, srgb
from .droides import droide, hablar_droide
from .famosos import FAMOSOS
from .pulido import finalizar
from .video_anime import hablar
from .video_penalti import FPS, F, camera, vida

NAVE = Vector((0.0, 19.0, 9.0))
NEON = [(0, 230, 255), (255, 60, 220), (255, 220, 0), (60, 255, 120)]


# ------------------------------------------------------------------ atrezo
def crack(k):
    return FAMOSOS[k]() if k != "mister" else mister()


def nave(loc=NAVE, escala=1.0):
    """Platillo: cuerpo achatado metálico, cúpula de cristal y anillo de luces de colores."""
    bpy.ops.object.empty_add(location=loc)
    r = bpy.context.active_object
    r.name = "nave"
    metal = mat("nave_metal", srgb(170, 176, 190), 0.25, coat=0.8)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=24, radius=6.0, location=(0, 0, 0))
    c = bpy.context.active_object
    c.scale = (1, 1, 0.22)
    c.data.materials.append(metal)
    bpy.ops.object.shade_smooth()
    c.parent = r
    cup = sphere("nave_cupula", (0, 0, 0.9), (2.2, 2.2, 1.6), mat("cupula", srgb(120, 220, 255), 0.1, emit=1.5))
    cup.parent = r
    for i in range(16):
        a = 2 * math.pi * i / 16
        col = NEON[i % 4]
        s = sphere(f"nave_luz{i}", (5.2 * math.cos(a), 5.2 * math.sin(a), -0.35), (0.28, 0.28, 0.18),
                   mat(f"nave_luz_m{i % 4}", srgb(*col), 0.3, emit=20.0))
        s.parent = r
    r.scale = (escala,) * 3
    return r


def nave_desde_abajo(loc, escala=1.0):
    """Nave para verla de lejos y desde abajo (C8-1 y C8-7): metal claro que no refleja el césped y anillo de luces
    más grande para que asome por debajo del platillo."""
    nv = nave(loc, escala)
    bm = bpy.data.materials["nave_metal"].node_tree.nodes["Principled BSDF"]
    bm.inputs["Metallic"].default_value = 0.0
    bm.inputs["Roughness"].default_value = 0.45
    bm.inputs["Base Color"].default_value = (*srgb(200, 205, 218), 1)
    for o in bpy.data.objects:
        if o.name.startswith("nave_luz"):
            o.scale = tuple(2.0 * v for v in o.scale)
    return nv


def haz_nave(loc, f0=1, f1=None, alto=None):
    alto = alto or loc[2]
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=2.6, radius2=1.2, depth=alto, location=(loc[0], loc[1], alto / 2))
    h = bpy.context.active_object
    h.name = "haz_nave"
    m = mat("haz_nave_m", srgb(160, 240, 255), 0.3, emit=6.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.25
    h.data.materials.append(m)
    h.visible_shadow = False
    return h


def haz_inclinado(arriba, suelo, r_suelo=0.9, r_arriba=0.7, bajo=0.6):
    """Rayo de la nave en diagonal: nace dentro del platillo y acaba bajo el césped (las tapas del cono no se ven).
    Una mancha de luz en la hierba marca dónde toca el suelo."""
    a, g = Vector(arriba), Vector(suelo)
    d = (a - g).normalized()
    b = g - d * bajo
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r_suelo, radius2=r_arriba, depth=(a - b).length,
                                    location=(a + b) / 2)
    h = bpy.context.active_object
    h.name = "haz_nave"
    h.rotation_mode = "QUATERNION"
    h.rotation_quaternion = (a - b).to_track_quat("Z", "Y")
    m = mat("haz_nave_m", srgb(160, 240, 255), 0.3, emit=6.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.25
    h.data.materials.append(m)
    h.visible_shadow = False
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type="NGON", location=(g.x, g.y, 0.03))
    c = bpy.context.active_object
    c.name = "haz_mancha"
    c.scale = (r_suelo, r_suelo / max(0.3, d.z), 1)
    mm = mat("haz_mancha_m", srgb(160, 240, 255), 0.3, emit=4.0)
    mm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
    c.data.materials.append(mm)
    c.visible_shadow = False
    return h

def sala():
    """Interior de la nave: suelo metálico, pared circular con tiras de neón y luces de colores."""
    w = bpy.data.worlds.new("negro")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.02, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=7.0, depth=0.1, location=(0, 0, -0.05))
    s = bpy.context.active_object
    s.data.materials.append(mat("sala_suelo", srgb(60, 64, 78), 0.25, coat=0.6))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=7.0, depth=4.6, location=(0, 0, 2.3), end_fill_type="NOTHING")
    pared = bpy.context.active_object
    pared.data.materials.append(mat("sala_pared", srgb(90, 96, 115), 0.35))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=7.0, depth=0.1, location=(0, 0, 4.6))
    tc = bpy.context.active_object
    tc.data.materials.append(mat("sala_techo", srgb(40, 44, 56), 0.4))
    for j, z in enumerate((0.25, 2.2, 4.2)):
        bpy.ops.mesh.primitive_torus_add(major_radius=6.9, minor_radius=0.05, location=(0, 0, z))
        t = bpy.context.active_object
        t.data.materials.append(mat(f"neon{j}", srgb(*NEON[j]), 0.3, emit=18.0))
    # ventanas redondas con estrellas (círculos emisivos en la pared de fondo)
    for i, x in enumerate((-3.0, 0.0, 3.0)):
        y = math.sqrt(49 - x * x) - 0.05
        bpy.ops.mesh.primitive_circle_add(radius=0.7, fill_type="NGON", location=(x, y, 3.0))
        c = bpy.context.active_object
        c.rotation_euler = (math.pi / 2, 0, math.atan2(x, y))
        c.data.materials.append(mat(f"ventana{i}", srgb(30, 40, 110), 0.2, emit=2.5))
    for j, (x, y, col) in enumerate(((-3, -2, NEON[0]), (3, -2, NEON[1]), (0, 3, NEON[2]))):
        bpy.ops.object.light_add(type="POINT", location=(x, y, 3.8))
        L = bpy.context.active_object
        L.data.energy = 900
        L.data.color = tuple(c / 255 for c in col)
    bpy.ops.object.light_add(type="AREA", location=(0, -5, 3.5))
    fill = bpy.context.active_object
    fill.data.energy = 600
    fill.data.size = 6
    fill.rotation_euler = (math.radians(65), 0, 0)


def droide_bot(n, loc, rot=0.0, esc=1.0, color_ojos=None):
    r, ojos, boca = droide(n, (0, 0, 0), esc)
    r.location = loc
    r.rotation_euler = (0, 0, rot)
    if color_ojos:
        b = ojos.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*[c / 255 for c in color_ojos], 1)
    return r, ojos, boca


def flotar(r, f0, f1, base, amp=0.06, fase=0.0):
    for i, f in enumerate(range(f0, f1 + 1, 12)):
        key(r, f, location=Vector((base[0], base[1], base[2] + amp * math.sin(i * 1.3 + fase))))


# ------------------------------------------------------------------ escenas
def s_rayo(sc, dur):
    ps = {k: crack(k) for k in ("messi", "cr7", "mbappe", "vini", "neymar")}
    estadio_lleno()
    # Donde despega en la C8-7, por encima del techo de la grada (z 8,2) sin atravesarla; a 0,75 para que al final
    # del acercamiento de cámara no se meta bajo el rótulo de arriba.
    P = Vector((0.0, 12.0, 10.3))
    nv = nave_desde_abajo(P, 0.75)
    # El rayo baja en diagonal hasta el césped, delante de la portería y detrás de donde acaban los jugadores: así no
    # atraviesa la red, el larguero, las vallas ni la grada (un rayo vertical bajo la nave las cruzaba).
    haz_inclinado((0.0, 12.0, 10.2), (0.0, 6.0, 0.0))
    n = F(dur)
    for f in (1, n):
        key(nv, f, rotation_euler=(0, 0, 0.25 * f / FPS))
    for j, (k, p) in enumerate(ps.items()):
        x = -1.6 + 0.8 * j
        a, b = (x, -3.0 - 0.4 * (j % 2), 0), (x, 4.0 - 0.4 * (j % 2), 0)
        p.correr(1, n, a, b, yaw=math.pi, pasos_s=2.8)
        p.expresion(1, "enfadado")
        vida(p, dur, 700 + j, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.4, -6.2, 0.5), (0.3, -2.0, 0.9), (0.0, 12.0, 6.5), (0.0, 16.0, 8.0), lens=18)


def s_clase(sc, dur):
    la = crack("lamine")
    sala()
    la.place((-1.3, 0.8, 0), math.radians(50), 1)
    la.reposo(1)
    la.expresion(1, "picaro")
    hablar(la, F(0.3), F(dur) - 3, "feliz", "grito", cada=4)
    la.pose(F(0.6), shoulders=((-1.0, 0.6), (0.05, -0.12)), elbows=(-0.6, -0.2))       # señala la pizarra
    rotulo("txt_mates", "10 ÷ 2 = ?", (0.2, 1.6, 2.7), F(0.4), size=0.32, col=(255, 220, 0))
    for j, x in enumerate((0.4, 1.4, 2.4)):
        r, ojos, boca = droide_bot(f"alumno{j}", (x, -0.4 + 0.3 * j, 0.0), math.radians(-110), 0.75)
        flotar(r, 1, F(dur), (x, -0.4 + 0.3 * j, 0.0), 0.04, j)
    vida(la, dur, 710)
    camera(sc, "c1", 0, dur, (-0.2, -3.8, 1.6), (0.1, -3.2, 1.7), (0.4, 0.8, 1.6), lens=20)


def s_dividir(sc, dur):
    la = crack("lamine")
    sala()
    la.place((-1.3, 0.8, 0), math.radians(50), 1)
    la.reposo(1)
    la.expresion(1, "neutral")
    la.pose(F(dur * 0.5), shoulders=((0.1, 0.9), (0.1, -0.9)), elbows=(-0.4, -0.4))        # se encoge de hombros
    la.expresion(F(dur * 0.5), "picaro")
    rotulo("txt_err", "ERROR\nDIVIDIR", (1.4, -0.2, 2.15), F(0.5), size=0.22, col=(255, 40, 30))
    for j, x in enumerate((0.4, 1.4, 2.4)):
        r, ojos, boca = droide_bot(f"alumno{j}", (x, -0.4 + 0.3 * j, 0.0), math.radians(-110), 0.75)
        flotar(r, 1, F(dur), (x, -0.4 + 0.3 * j, 0.0), 0.04, j)
        s = ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for i, f in enumerate(range(F(0.4) + j, F(dur), 3)):
            s.default_value = 14.0 if i % 2 else 0.5
            s.keyframe_insert("default_value", frame=f)
        for i, f in enumerate(range(F(0.4), F(dur), 4)):                   # tiemblan del error
            key(r, f, rotation_euler=(0, 0, math.radians(-110) + 0.08 * (1 if i % 2 else -1)))
    vida(la, dur, 720)
    camera(sc, "c1", 0, dur, (1.6, -3.4, 1.3), (1.3, -2.9, 1.4), (1.2, 0.2, 1.2), lens=22)


def s_guardias(sc, dur):
    ps = {k: crack(k) for k in ("messi", "cr7", "lamine", "neymar")}
    sala()
    fila(ps, (-1.65, -0.55, 0.55, 1.65), y=-1.0, yaw=math.pi)
    for j, p in enumerate(ps.values()):
        p.expresion(1, "sorpresa")
        vida(p, dur, 730 + j)
    for j, x in enumerate((-1.1, 1.1)):
        r, ojos, boca = droide_bot(f"guardia{j}", (x, 2.6, 0.0), math.radians(180) * 0 + 0.0, 1.35, (255, 30, 20))
        flotar(r, 1, F(dur), (x, 2.6, 0.0), 0.03, j)
    camera(sc, "c1", 0, dur, (0.3, -4.6, 2.5), (0.2, -4.0, 2.6), (0.0, 2.6, 1.7), lens=20)


def s_fiesta(sc, dur):
    ps = {k: crack(k) for k in ("neymar", "messi", "cr7", "lamine")}
    sala()
    ne = ps["neymar"]
    ne.place((0.0, 0.6, 0), 0.0, 1)
    ne.expresion(1, "feliz")
    bailar(ne, 1, F(dur), cada=6, amp=1.0)
    for j, (k, x) in enumerate((("messi", -2.0), ("cr7", -2.9), ("lamine", 2.9))):
        p = ps[k]
        p.place((x, -0.2, 0), 0.3 * (1 if x < 0 else -1), 1)
        p.reposo(1)
        p.expresion(1, "picaro")
        vida(p, dur, 740 + j)
    # bola de discoteca y focos de colores que giran
    bola_d = sphere("discoteca", (0, 0.6, 3.9), (0.45,) * 3, mat("espejo", srgb(230, 230, 240), 0.05, coat=1.0))
    key(bola_d, 1, rotation_euler=(0, 0, 0))
    key(bola_d, F(dur), rotation_euler=(0, 0, 4.0))
    for i, col in enumerate(NEON):
        bpy.ops.object.light_add(type="SPOT", location=(0, 0.6, 3.6))
        L = bpy.context.active_object
        L.data.energy = 1800
        L.data.spot_size = math.radians(28)
        L.data.color = tuple(c / 255 for c in col)
        for f in range(1, F(dur) + 1, 4):
            a = 2 * math.pi * i / 4 + f * 0.15
            L.rotation_euler = (math.radians(35), 0, a)
            L.keyframe_insert("rotation_euler", frame=f)
    # los guardias se ponen a bailar (botan y giran)
    for j, x in enumerate((-1.1, 1.1)):
        r, ojos, boca = droide_bot(f"guardia{j}", (x, 2.8, 0.0), 0.0, 1.35, (255, 30, 20))
        for i, f in enumerate(range(1, F(dur) + 1, 6)):
            z = 0.12 if (i + j) % 2 else 0.0
            key(r, f, location=Vector((x, 2.8, z)), rotation_euler=(0, 0.12 * (1 if i % 2 else -1), 0))
    vida(ne, dur, 749)
    camera(sc, "c1", 0, dur, (0.0, -4.4, 1.3), (0.0, -3.6, 1.5), (0.0, 1.4, 1.7), lens=18)


def s_piloto(sc, dur):
    sala()
    r, ojos, boca = droide_bot("piloto", (0.0, 1.5, 0.0), 0.0, 1.2, (255, 30, 20))
    flotar(r, 1, F(dur), (0.0, 1.5, 0.0), 0.03)
    hablar_droide(boca, F(0.2), F(dur) - 2)
    # mandos: panel con botones de colores
    bpy.ops.mesh.primitive_cube_add(location=(0.0, 0.4, 0.9))
    pan = bpy.context.active_object
    pan.scale = (1.3, 0.35, 0.08)
    pan.rotation_euler = (math.radians(-25), 0, 0)
    pan.data.materials.append(mat("panel", srgb(40, 44, 56), 0.3))
    for i in range(6):
        sphere(f"boton{i}", (-0.9 + 0.36 * i, 0.32, 1.02), (0.07, 0.07, 0.04),
               mat(f"boton_m{i % 4}", srgb(*NEON[i % 4]), 0.3, emit=12.0))
    camera(sc, "c1", 0, dur, (0.0, -2.2, 1.9), (0.0, -1.6, 1.9), (0.0, 1.5, 2.0), lens=24)


def s_despega(sc, dur):
    """La nave despega desde encima del campo, por encima del techo de la grada (z 8,2: no lo atraviesa), vista de
    lejos y desde abajo para que se lea el platillo con su anillo de luces; la cámara la sigue al subir."""
    estadio_lleno()
    P0 = Vector((0.0, 12.0, 10.5))
    nv = nave_desde_abajo(P0)
    n = F(dur)
    for f in range(1, n + 1, 2):
        u = (f - 1) / max(1, n - 1)
        key(nv, f, location=Vector((P0.x + 0.15 * math.sin(f * 0.9) * (1 - u), P0.y + 2.0 * u, P0.z + 20 * u ** 2.0)),
            rotation_euler=(0, 0, 0.25 * f / FPS))
    destello(P0 + Vector((0, 0, -1.6)), F(dur * 0.15), col=(160, 240, 255), tam=4.0, n="dd")
    camera(sc, "c1", 0, dur, (0.0, -9.0, 1.6), (0.0, -8.4, 1.5), (0.0, 12.0, 9.8), (0.0, 14.0, 26.0), lens=20)


def s_pregunta(sc, dur):
    mi = mister()
    estadio_lleno()
    mi.place((0.0, 1.0, 0), 0.0, 1)
    mi.reposo(1)
    mi.expresion(1, "sorpresa")
    mi.mirar(1, 0, 0.5)
    mi.cabeza(F(0.3), 0, 0.35, 0)
    rotulo("txt_preg", "¿ADÓNDE\nSE LOS LLEVAN?", (0.0, 0.4, 2.75), F(0.3), size=0.18, col=(0, 230, 255))
    vida(mi, dur, 760)
    camera(sc, "c1", 0, dur, (0.0, -2.4, 1.3), (0.0, -2.0, 1.4), (0.0, 1.0, 1.9), lens=22)


ESCENAS = {"rayo": s_rayo, "clase": s_clase, "dividir": s_dividir, "guardias": s_guardias, "fiesta": s_fiesta,
           "piloto": s_piloto, "despega": s_despega, "pregunta": s_pregunta}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    os.makedirs(out, exist_ok=True)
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
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
