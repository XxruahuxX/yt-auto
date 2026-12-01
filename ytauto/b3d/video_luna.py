"""«¿Y si los cracks jugaran en la LUNA?» Parodia animada con caricaturas.
Dato real: la gravedad de la Luna es 1,62 m/s², unas seis veces menor que la de la Tierra (9,81 m/s²).
Uso: python -m ytauto.b3d.video_luna SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap04 import bailar
from .cap06 import rotulo
from .core import apoyar_pies, key, mat, srgb
from .escenario import GY, balon, lineas, porteria
from .famosos import FAMOSOS
from .pulido import finalizar
from .video_penalti import FPS, F, bola, camera, chute, vida

G = 1.62                     # gravedad lunar (m/s²)


# ------------------------------------------------------------------ escenario
def espacio():
    """Cielo negro con estrellas y una luz de sol dura."""
    w = bpy.data.worlds.new("espacio")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 260.0
    lt = nt.nodes.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = 0.035
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.004, 0.005, 0.012, 1)
    mix.inputs["B"].default_value = (6.0, 6.0, 6.5, 1)
    nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], lt.inputs[0])
    nt.links.new(lt.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 20))
    sol = bpy.context.active_object
    sol.name = "sol"
    sol.data.energy = 3.2
    sol.data.angle = math.radians(1.0)
    sol.rotation_euler = (math.radians(50), math.radians(-25), math.radians(35))
    # relleno suave para que las caras no queden negras en sombra
    bpy.ops.object.light_add(type="AREA", location=(0, -12, 6))
    fill = bpy.context.active_object
    fill.data.energy = 2500
    fill.data.size = 12
    fill.rotation_euler = (math.radians(60), 0, 0)


def suelo_lunar():
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    pl = bpy.context.active_object
    pl.name = "suelo_luna"
    m = bpy.data.materials.new("regolito")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.13, 0.13, 0.13, 1)
    ramp.color_ramp.elements[1].color = (0.3, 0.29, 0.28, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 14.0
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(nz2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    pl.data.materials.append(m)
    # cráteres: anillo elevado + fondo más oscuro (lejos de donde se mueve nadie)
    rng = random.Random(3)
    borde = mat("crater_borde", srgb(95, 94, 90), 0.95)
    fondo = mat("crater_fondo", srgb(45, 44, 42), 0.95)
    for i in range(16):
        while True:
            x, y = rng.uniform(-40, 40), rng.uniform(-40, 70)
            if abs(x) > 9 or not (-18 < y < 10):
                break
        r = rng.uniform(1.5, 5.0)
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.16, location=(x, y, 0))
        t = bpy.context.active_object
        t.scale = (1, 1, 0.35)
        t.data.materials.append(borde)
        bpy.ops.mesh.primitive_circle_add(radius=r * 0.9, fill_type="NGON", location=(x, y, 0.01))
        c = bpy.context.active_object
        c.data.materials.append(fondo)


def tierra(loc=(14.0, 70.0, 22.0), r=7.0):
    """La Tierra en el cielo: azul con manchas verdes y nubes."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    t = bpy.context.active_object
    t.name = "tierra"
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new("tierra_m")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.04, 0.2, 0.75, 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.15, 0.6, 0.2, 1)
    e = ramp.color_ramp.elements.new(0.74)
    e.color = (0.95, 0.95, 0.95, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.6
    t.data.materials.append(m)
    t.visible_shadow = False
    return t


def luna():
    espacio()
    suelo_lunar()
    lineas()
    porteria()
    tierra()
    tierra((-10.0, GY - 60.0, 16.0), 6.0)                     # también se ve detrás de la portería


def crack(k):
    return FAMOSOS[k]()


def salto(p, f0, x, y, v, yaw=0.0, f_fin=None):
    """Salto lunar: z = v·t − g·t²/2. Devuelve el fotograma de aterrizaje."""
    T = 2 * v / G
    f1 = f0 + int(T * FPS)
    for f in range(f0, (f_fin or f1) + 1):
        t = (f - f0) / FPS
        z = max(0.0, v * t - 0.5 * G * t * t)
        p.place((x, y, z), yaw, f)
    return f1


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "vini", "messi", "haaland")}
    luna()
    for j, (k, x) in enumerate((("cr7", -1.65), ("vini", -0.55), ("messi", 0.55), ("haaland", 1.65))):
        p = ps[k]
        p.place((x, 0.6 * (j % 2), 0), math.pi, 1)          # miran a la Tierra (de espaldas al principio)
        p.reposo(1)
        p.expresion(1, "sorpresa")
        # se giran a cámara dando un saltito lento
        f0 = F(0.6 + 0.15 * j)
        for f in range(f0, f0 + 30):
            u = (f - f0) / 29
            t = (f - f0) / FPS
            z = max(0.0, 1.3 * t - 0.5 * G * t * t)
            p.place((x, 0.6 * (j % 2), z), math.pi * (1 - u), f)
        p.pose(f0 + 4, shoulders=((-0.2, 0.6), (-0.2, -0.6)), elbows=(-0.6, -0.6))
        p.expresion(f0 + 8, "feliz")
        vida(p, dur, 600 + j)
    camera(sc, "c1", 0, dur, (0.4, -3.0, 0.8), (0.0, -4.4, 1.2), (0.0, 0.3, 1.6), (0.0, 0.3, 1.4), lens=20)


def s_dato(sc, dur):
    ha = crack("haaland")
    luna()
    ha.place((0, 0.5, 0), 0.0, 1)
    ha.reposo(1)
    ha.expresion(1, "neutral")
    f0 = F(0.5)
    ha.pose(f0 - 6, knees=(0.9, 0.9), hips=(-0.7, -0.7), shoulders=((0.5, 0.3), (0.5, -0.3)), elbows=(-0.3, -0.3),
            lean=0.2)
    salto(ha, f0, 0.0, 0.5, 3.1, 0.0, f_fin=F(dur))
    ha.pose(f0 + 3, knees=(0.05, 0.05), shoulders=((-0.3, 2.5), (-0.3, -2.5)), elbows=(-0.1, -0.1))
    ha.pose(f0 + 20, knees=(0.6, 0.2), hips=(-0.5, 0.1), shoulders=((0.1, 1.2), (0.1, -1.2)), elbows=(-0.3, -0.3))
    ha.expresion(f0 + 4, "sorpresa")
    ha.expresion(f0 + 30, "feliz")
    rotulo("txt_dato", "DATO REAL\nPESAS 6 VECES\nMENOS", (-1.0, 0.2, 3.0), F(0.9), size=0.15, col=(255, 210, 0))
    vida(ha, dur, 610)
    camera(sc, "c1", 0, dur, (0.6, -4.2, 1.2), (0.6, -4.6, 2.6), (0.3, 0.5, 1.4), (0.3, 0.5, 3.6), lens=20)


def s_cr7(sc, dur):
    cr = crack("cr7")
    luna()
    ball = balon((0, GY + 10.6, 0.11))
    st = (0.5, GY + 13.0, 0)
    cr.place(st, math.radians(-10), 1)
    cr.reposo(1)
    cr.expresion(1, "enfadado")
    fk = F(0.9)
    cr.correr(F(0.1), fk - 4, st, (0.12, GY + 11.2, 0), yaw=math.radians(-10), pasos_s=2.2)
    chute(cr, fk - 3, (0.12, GY + 11.2, 0), math.radians(-10))
    # el balón sube, pasa por encima del larguero y no vuelve a bajar
    a = Vector((0, GY + 10.6, 0.11))
    vel = Vector((-0.6, -4.5, 6.0))
    n = F(dur)
    for f in range(fk, n + 1, 2):
        t = (f - fk) / FPS
        q = a + vel * t + Vector((0, 0, -0.5 * G * t * t * 0.15))    # casi sin caída: se aleja hacia el espacio
        bola(ball, f, tuple(q), (-t * 6, 0, 0))
    cr.expresion(fk + 10, "sorpresa")
    cr.mirar(fk + 10, 0, 0.5)
    cr.cabeza(fk + 14, 0, 0.4, 0)
    vida(cr, dur, 620)
    camera(sc, "c1", 0, dur, (2.4, GY + 16.5, 1.4), (2.2, GY + 15.5, 1.8), (0.3, GY + 11.5, 1.0), (-0.5, GY + 3, 4.0),
           lens=22)


def s_messi(sc, dur):
    me = crack("messi")
    luna()
    ball = balon((0, 0, 0.11))
    pts = [(0.0, GY + 22, 0), (0.9, GY + 19, 0), (-0.8, GY + 16, 0), (0.6, GY + 13, 0)]
    yaws = [math.radians(-16), math.radians(30), math.radians(-25)]
    n = F(dur)
    tramo = n // 3
    for i in range(3):
        f0, f1 = 1 + i * tramo, (i + 1) * tramo
        p0, p1 = Vector(pts[i]), Vector(pts[i + 1])
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(1, f1 - f0)
            q = p0.lerp(p1, u)
            z = 0.45 * math.sin(math.pi * u)                  # cada cambio de ritmo es un saltito lento
            me.place((q.x, q.y, z), yaws[i], f)
            bola(ball, f, (q.x - 0.05, q.y - 0.45, 0.11 + 0.6 * math.sin(math.pi * u)), (-(f * 0.3), 0, 0))
        me.pose(f0, knees=(0.4, 0.9), hips=(-0.2, 0.5), shoulders=((0.3, 0.7), (0.3, -0.7)), elbows=(-0.4, -0.4))
        me.pose((f0 + f1) // 2, knees=(0.8, 0.3), hips=(0.4, -0.3), shoulders=((-0.2, 0.9), (-0.2, -0.9)),
                elbows=(-0.4, -0.4))
    me.expresion(1, "neutral")
    me.expresion(F(dur * 0.5), "feliz")
    vida(me, dur, 630)
    camera(sc, "c1", 0, dur, (2.3, GY + 25.0, 1.4), (2.0, GY + 16.0, 1.4), (0, GY + 22, 0.9), (0.6, GY + 13, 0.9),
           lens=26)


def s_vini(sc, dur):
    vi = crack("vini")
    luna()
    vi.place((0, 0.5, 0), 0.0, 1)
    vi.expresion(1, "feliz")
    n = F(dur)
    bailar(vi, 1, n, cada=7, amp=0.9)
    for f in range(1, n + 1):                                  # sube flotando mientras baila
        u = (f - 1) / max(1, n - 1)
        vi.place((0.0, 0.5, 1.4 * u * u), 0.0, f)
    vida(vi, dur, 640)
    camera(sc, "c1", 0, dur, (0.0, -3.2, 1.2), (0.0, -3.4, 1.9), (0.0, 0.5, 1.4), (0.0, 0.5, 2.6), lens=22)


def s_cierre(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "vini", "messi", "haaland")}
    luna()
    n = F(dur)
    for j, (k, x, h) in enumerate((("cr7", -1.65, 1.1), ("vini", -0.55, 0.5), ("messi", 0.55, 0.8),
                                   ("haaland", 1.65, 1.4))):
        p = ps[k]
        p.reposo(1)
        p.expresion(1, "feliz" if j % 2 else "picaro")
        for f in range(1, n + 1):
            t = f / FPS
            z = h + 0.15 * math.sin(t * 1.6 + j)
            p.place((x, 0.4, z), 0.15 * math.sin(t * 1.1 + j), f)
        p.pose(1, knees=(0.4, 0.2), hips=(-0.3, 0.1), shoulders=((0.1, 0.6), (0.1, -0.6)), elbows=(-0.5, -0.5))
        vida(p, dur, 650 + j)
    camera(sc, "c1", 0, dur, (0.0, -4.4, 1.6), (0.0, -3.8, 1.8), (0.0, 0.4, 1.9), lens=20)


ESCENAS = {"gancho": s_gancho, "dato": s_dato, "cr7": s_cr7, "messi": s_messi, "vini": s_vini, "cierre": s_cierre}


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
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=(name != "dato"))      # el rótulo del dato no se recorta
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
