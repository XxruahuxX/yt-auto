"""«¿Y si el balón fuera GIGANTE?» Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.video_balon SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import all_fcurves, apoyar_pies, key, setup_render
from .famosos import FAMOSOS
from .video_hielo import aspas
from .video_penalti import FPS, F, camera, celebrar, chute, vida

R = 1.4                      # radio del balón gigante (2,8 m: más alto que el larguero, 2,44 m)
PORTERIA_Y = 9.0             # en el estadio girado, la portería queda en +Y, detrás de los jugadores
COLORES = [(0.95, 0.12, 0.1), (1.0, 0.78, 0.05), (0.1, 0.55, 0.95), (0.1, 0.75, 0.3), (0.95, 0.35, 0.75),
           (1.0, 0.5, 0.05)]


def balon_gigante(loc):
    """Balón de playa gigante: gajos de colores (ángulo alrededor del eje Z del objeto)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=R, location=loc)
    b = bpy.context.active_object
    b.name = "gigante"
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("gigante_m")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.25
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    at = nt.nodes.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], at.inputs[0])
    nt.links.new(sep.outputs["X"], at.inputs[1])
    nrm = nt.nodes.new("ShaderNodeMapRange")                  # -pi..pi -> 0..1
    nrm.inputs["From Min"].default_value = -math.pi
    nrm.inputs["From Max"].default_value = math.pi
    nt.links.new(at.outputs[0], nrm.inputs["Value"])
    nt.links.new(nrm.outputs[0], ramp.inputs["Fac"])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*COLORES[0], 1)
    els[1].position, els[1].color = 1 / 6, (*COLORES[1], 1)
    for i in range(2, 6):
        e = els.new(i / 6)
        e.color = (*COLORES[i], 1)
    # casquete blanco arriba y abajo (|z| alto)
    sep_z = nt.nodes.new("ShaderNodeMath")
    sep_z.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["Z"], sep_z.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = R * 0.93
    nt.links.new(sep_z.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (0.97, 0.97, 0.97, 1)
    nt.links.new(gt.outputs[0], mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    b.data.materials.append(m)
    b.rotation_mode = "XYZ"
    return b


def rodar(b, f0, f1, p0, p1, rot0=(0.0, 0.0, 0.0), paso=2, frena=True):
    """Rueda sin deslizar de p0 a p1 (z = R). Devuelve la rotación final."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rx0, ry0, rz0 = rot0
    for f in range(f0, f1 + 1, paso):
        u = (f - f0) / max(1, f1 - f0)
        if frena:
            u = 1 - (1 - u) ** 2
        q = p0 + d * u
        key(b, f, location=q, rotation_euler=(rx0 - d.y * u / R, ry0 + d.x * u / R, rz0))
    return (rx0 - d.y / R, ry0 + d.x / R, rz0)


def crack(k):
    return FAMOSOS[k]()


def campo():
    estadio_lleno()


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "vini", "messi", "haaland")}
    campo()
    b = balon_gigante((0, 2.6, 14.0))
    fc = F(0.9)
    # cae desde el cielo y bota dos veces
    for f, z in ((1, 14.0), (F(0.45), 7.5), (fc, R)):
        key(b, f, location=(0, 2.6, z), rotation_euler=(0.3 * f / fc, 0, 0))
    key(b, fc + 6, location=(0, 2.6, R + 1.2), rotation_euler=(0.5, 0, 0))
    key(b, fc + 12, location=(0, 2.6, R), rotation_euler=(0.6, 0, 0))
    key(b, fc + 16, location=(0, 2.6, R + 0.3), rotation_euler=(0.65, 0, 0))
    key(b, fc + 20, location=(0, 2.6, R), rotation_euler=(0.7, 0, 0))
    b.scale = (1, 1, 1)
    key(b, fc, scale=(1.08, 1.08, 0.86))                     # se aplasta al tocar el suelo
    key(b, fc - 2, scale=(1, 1, 1))
    key(b, fc + 3, scale=(1, 1, 1))
    for j, (k, x, y) in enumerate((("cr7", -1.9, 0.6), ("vini", -0.75, -0.1), ("messi", 0.75, -0.1),
                                   ("haaland", 1.95, 0.6))):
        p = ps[k]
        p.place((x, y, 0), 0, 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        p.mirar(1, 0, 0.4)
        p.cabeza(1, 0, 0.35, 0)                               # miran al cielo
        p.cabeza(fc, 0, 0.0, 0)
        p.mirar(fc, 0, 0.0)
        p.expresion(fc + 1 + j, "sorpresa")
        # saltito de susto al botar
        p.place((x, y, 0), 0, fc)
        p.place((x, y + 0.25, 0.18), 0, fc + 4)
        p.place((x, y + 0.35, 0), 0, fc + 8)
        p.pose(fc + 4, shoulders=((-0.2, 1.6), (-0.2, -1.6)), elbows=(-0.3, -0.3))
        p.pose(fc + 10, shoulders=((-0.6, 0.5), (-0.6, -0.5)), elbows=(-1.0, -1.0))
        vida(p, dur, 400 + j)
    camera(sc, "c1", 0, dur, (0.0, -4.2, 0.6), (0.0, -3.6, 0.7), (0, 2.6, 4.5), (0, 2.6, 1.5), lens=20)


def s_dato(sc, dur):
    me = crack("messi")
    campo()
    balon_gigante((0.0, 2.2, R))
    me.place((-1.55, 1.6, 0), math.radians(-60), 1)          # mirando un poco hacia el balón
    me.reposo(1)
    me.expresion(1, "neutral")
    # toca el balón con la punta del pie: no se mueve nada
    me.pose(F(0.8), hips=(0.0, -0.5), knees=(0.1, 0.1), shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.2, -0.2))
    me.pose(F(1.2), hips=(0.0, 0.0), knees=(0.05, 0.05), shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    me.expresion(F(1.3), "picaro")
    me.pose(F(1.6), shoulders=((0.1, 0.9), (0.1, -0.9)), elbows=(-0.4, -0.4))          # se encoge de hombros
    rotulo("txt_dato", "DATO REAL\n410-450 g", (0.0, 0.6, 3.25), F(0.4), size=0.32, col=(255, 210, 0))
    vida(me, dur, 410)
    camera(sc, "c1", 0, dur, (-0.2, -3.6, 1.4), (-0.3, -3.2, 1.5), (-0.4, 2.0, 1.9), lens=18)


def s_haaland(sc, dur):
    ha = crack("haaland")
    campo()
    b = balon_gigante((0.6, 3.6, R))
    a, c = (0.6, -2.2, 0), (0.6, 2.05, 0)
    ha.place(a, math.pi, 1)
    ha.expresion(1, "enfadado")
    fk = F(dur * 0.42)
    ha.correr(1, fk - 4, a, c, yaw=math.pi, pasos_s=2.8)
    chute(ha, fk - 3, c, math.pi)
    # el balón apenas se mueve: un temblor y ya
    key(b, fk, location=(0.6, 3.6, R), rotation_euler=(0, 0, 0))
    key(b, fk + 3, location=(0.6, 3.75, R), rotation_euler=(-0.1, 0, 0))
    key(b, fk + 9, location=(0.6, 3.68, R), rotation_euler=(-0.06, 0, 0))
    # y Haaland sale rebotado hacia atrás
    ha.expresion(fk + 3, "sorpresa")
    for i, f in enumerate(range(fk + 9, F(dur) - 6, 2)):
        u = min(1.0, i / 9)
        u = 1 - (1 - u) ** 2
        ha.place((0.6, 2.05 - 1.6 * u, 0.25 * math.sin(math.pi * min(1, i / 6))), math.pi, f)
    aspas(ha, fk + 9, F(dur), cada=4)
    vida(ha, dur, 420, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (3.6, -1.2, 1.5), (3.4, -0.6, 1.5), (0.6, 1.0, 1.4), (0.6, 2.4, 1.6), lens=22)


def s_vini(sc, dur):
    vi = crack("vini")
    campo()
    c0 = Vector((0.0, 2.6, 0))
    b = balon_gigante((c0.x, c0.y, R))
    rr = R + 0.75                                             # radio de la vuelta, sin rozar el balón
    n = F(dur)
    ang0 = -math.pi / 2                                       # empieza delante (lado de cámara)
    vi.expresion(1, "feliz")
    for f in range(1, n + 1, 2):
        u = (f - 1) / max(1, n - 1)
        a = ang0 + 2 * math.pi * u * 1.05
        q = c0 + Vector((rr * math.cos(a), rr * math.sin(a), 0))
        yaw = a + math.pi                                     # tangente (va en sentido antihorario)
        vi.place((q.x, q.y, 0), yaw, f)
        vi.zancada(f, 2 * math.pi * 2.8 * f / FPS, 0.9)
        key(b, f, rotation_euler=(0, 0, 0.6 * u))             # el balón gira un poco de reojo
    vi.expresion(F(dur * 0.8), "picaro")
    vida(vi, dur, 430)
    camera(sc, "c1", 0, dur, (0.0, -1.2, 7.4), (0.0, -0.9, 7.6), (0, 2.4, 0.3), lens=16)


def s_cr7(sc, dur):
    cr = crack("cr7")
    campo()
    balon_gigante((0.0, 2.6, R))
    a = Vector((0.0, 0.3, 0))
    top = Vector((0.0, 2.6, 2 * R))
    cr.place(tuple(a), math.pi, 1)
    cr.reposo(1)
    cr.expresion(1, "picaro")
    f0, f1 = F(0.4), F(1.3)
    cr.pose(f0, knees=(0.8, 0.8), hips=(-0.6, -0.6), shoulders=((0.6, 0.4), (0.6, -0.4)), elbows=(-0.3, -0.3), lean=0.2)
    for f in range(f0 + 1, f1 + 1):                           # salto en parábola hasta la cima
        u = (f - f0) / (f1 - f0)
        q = a.lerp(top, u)
        z = q.z + 1.2 * math.sin(math.pi * u)
        cr.place((q.x, q.y, z), math.pi + math.pi * min(1.0, u * 1.2), f)    # gira en el aire: aterriza mirando a cámara
    cr.pose(F(0.9), knees=(1.2, 1.2), hips=(-1.0, -1.0), shoulders=((-0.3, 2.6), (-0.3, -2.6)), elbows=(-0.2, -0.2))
    cr.place(tuple(top), 2 * math.pi, f1 + 1)
    cr.pose(f1 + 1, knees=(0.4, 0.4), hips=(-0.2, -0.2), shoulders=((0.1, 1.2), (0.1, -1.2)), elbows=(0, 0))
    cr.pose(f1 + 6, knees=(0.05, 0.05), shoulders=((0.15, 1.35), (0.15, -1.35)), elbows=(0, 0))   # brazos abiertos
    cr.expresion(f1 + 4, "feliz")
    vida(cr, dur, 440)
    camera(sc, "c1", 0, dur, (0.0, -3.2, 1.0), (0.0, -2.8, 1.4), (0, 1.5, 1.6), (0, 2.6, 3.4), lens=20)


def s_cierre(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "vini", "messi", "haaland")}
    campo()
    y0 = 0.5
    b = balon_gigante((0.0, y0, R))
    fin = PORTERIA_Y - R + 0.35                                # choca con el larguero y se queda ahí
    fe = F(dur * 0.7)
    rodar(b, F(0.3), fe, (0, y0, R), (0, fin, R), frena=False)
    key(b, fe + 5, location=(0, fin - 0.6, R), rotation_euler=(-(fin - y0) / R + 0.4, 0, 0))   # rebota
    key(b, fe + 12, location=(0, fin - 0.8, R), rotation_euler=(-(fin - y0) / R + 0.55, 0, 0))
    # empujan los cuatro por detrás (lado de cámara), con los brazos al frente
    xs = (-1.1, -0.38, 0.38, 1.1)
    for j, (k, x) in enumerate(zip(("cr7", "vini", "messi", "haaland"), xs)):
        p = ps[k]
        # distancia al centro del balón para que las manos lo toquen sin atravesar
        dy = math.sqrt(max(0.0, (R + 0.55) ** 2 - x * x - (R - 1.25) ** 2))
        a, c = (x, y0 - dy, 0), (x, fin - dy, 0)
        p.correr(F(0.3), fe, a, c, yaw=math.pi, pasos_s=2.2, amp=0.7)
        p.pose(F(0.3), shoulders=((-1.5, 0.15), (-1.5, -0.15)), elbows=(-0.2, -0.2), lean=0.25)
        p.place(c, math.pi, fe + 1)
        p.reposo(fe + 6)
        p.expresion(1, "enfadado")
        p.expresion(fe + 4, "sorpresa")
        vida(p, dur, 450 + j)
    camera(sc, "c1", 0, dur * 0.55, (3.2, -2.6, 1.8), (3.4, 1.5, 1.9), (0, 0.5, 1.4), (0, 4.5, 1.6), lens=22)
    camera(sc, "c2", dur * 0.55, dur, (3.6, 3.0, 1.7), (3.7, 3.4, 1.8), (0, PORTERIA_Y - 1.0, 1.8), lens=20)


ESCENAS = {"gancho": s_gancho, "dato": s_dato, "haaland": s_haaland, "vini": s_vini, "cr7": s_cr7, "cierre": s_cierre}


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
