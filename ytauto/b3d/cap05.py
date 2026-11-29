"""«La Concentración», capítulo 5: El mensaje de M. Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.cap05 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap01 import ORDEN, reparto
from .core import all_fcurves, apoyar_pies, cube, key, mat, pivot, setup_render, sphere, srgb
from .droides import droide, encender_ojos
from .escenario import estadio
from .video_anime import hablar
from .video_penalti import FPS, F, camera, vida

XS = {k: -2.4 + 0.8 * i for i, k in enumerate(ORDEN)}       # la fila de los siete, mirando a -Y
ALTAVOZ = (3.3, 1.2)


# ------------------------------------------------------------------ decorado
def niebla(lado=1):
    """Planos de niebla semitransparentes al fondo (lado=1: hacia +Y) y cielo gris."""
    w = bpy.context.scene.world
    if w and "Background" in w.node_tree.nodes:
        w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    m = bpy.data.materials.new("niebla")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.78, 0.8, 0.83, 1)
    em.inputs[1].default_value = 1.0
    mix.inputs[0].default_value = 0.42
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    for i, d in enumerate((5.0, 6.2, 10.5, 14.0, 20.0)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, lado * d, 4))
        o = bpy.context.active_object
        o.name = f"niebla{i}"
        o.scale = (60, 12, 1)
        o.rotation_euler = (math.radians(90), 0, 0)
        o.data.materials.append(m)
        o.visible_shadow = False


def altavoz():
    """Poste con un altavoz de bocina; el aro se ilumina cuando habla M."""
    gris = mat("poste", srgb(150, 152, 158), 0.4)
    x, y = ALTAVOZ
    cube("poste", (x, y, 1.6), (0.04, 0.04, 1.6), gris)
    cube("caja_altavoz", (x, y - 0.05, 3.05), (0.2, 0.14, 0.16), mat("caja_alt", srgb(60, 62, 70), 0.4), bevel=0.03)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.26, radius2=0.08, depth=0.32, location=(x, y - 0.32, 3.05))
    c = bpy.context.active_object
    c.name = "bocina"
    c.rotation_euler = (math.radians(-90), 0, 0)
    c.data.materials.append(mat("bocina_m", srgb(230, 230, 235), 0.35))
    aro = mat("aro_altavoz", srgb(80, 200, 255), 0.3, emit=0.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.02, location=(x, y - 0.49, 3.05))
    t = bpy.context.active_object
    t.name = "aro"
    t.rotation_euler = (math.radians(90), 0, 0)
    t.data.materials.append(aro)
    return aro


def habla_altavoz(aro, f0, f1, seed=2):
    s = aro.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    rng = random.Random(seed)
    s.default_value = 0.0
    s.keyframe_insert("default_value", frame=f0)
    for f in range(f0 + 2, f1, 3):
        s.default_value = rng.choice((3.0, 8.0, 14.0))
        s.keyframe_insert("default_value", frame=f)
    s.default_value = 0.0
    s.keyframe_insert("default_value", frame=f1)


def espia(loc):
    """Droide espía flotante con cámara en la cabeza y piloto de grabación."""
    r, ojos, boca = droide("espia", (0, 0, 0), 0.8)
    rec = ojos
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.16, radius2=0.04, depth=0.3, location=(0, 0, 0.8))
    cono = bpy.context.active_object
    cono.name = "espia_propulsor"
    cono.rotation_euler = (math.pi, 0, 0)
    cono.data.materials.append(mat("propulsor", srgb(60, 160, 255), 0.3, emit=6.0))
    cono.parent = r
    r.location = loc
    return r, ojos, rec


def parpadeo_rec(rec, f0, f1):
    s = rec.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for i, f in enumerate(range(f0, f1, 8)):
        s.default_value = 14.0 if i % 2 == 0 else 4.0
        s.keyframe_insert("default_value", frame=f)


def flotar(r, f0, f1, base):
    for i, f in enumerate(range(f0, f1 + 1, 12)):
        key(r, f, location=Vector((base[0], base[1], base[2] + 0.06 * math.sin(i * 1.3))))


def campo(dur_f, lado=1):
    estadio(publico=False, tmpdir=C1.OUT)
    niebla(lado)


def fila(ps, f=1, yaw=0.0, y=0.0):
    for k, p in ps.items():
        p.place((XS[k], y, 0), yaw, f)
        p.reposo(f)


# ------------------------------------------------------------------ escenas
def s_niebla(sc, dur):
    ps = reparto()
    campo(F(dur))
    rng = random.Random(4)
    for j, k in enumerate(ORDEN):
        p = ps[k]
        a, b = (XS[k], 3.2 + 0.25 * (j % 2), 0), (XS[k], 0.0, 0)
        t0 = 0.1 + 0.08 * j
        p.place(a, 0, 1)
        p.reposo(1)
        p.correr(F(t0), F(t0 + 2.8), a, b, yaw=0.0, pasos_s=1.6, amp=0.45)
        p.place(b, 0, F(t0 + 2.9))
        p.reposo(F(t0 + 2.9))
        p.expresion(1, "neutral")
        s = rng.choice((-1, 1))
        p.cabeza(F(3.6 + 0.05 * j), 0.4 * s, 0.05, 0)
        p.mirar(F(3.6 + 0.05 * j), 0.4 * s, 0)
        p.cabeza(F(4.8 + 0.05 * j), -0.35 * s, 0.05, 0)
        p.expresion(F(3.6), rng.choice(("sorpresa", "neutral", "enfadado")))
        vida(p, dur, 30 + j)
    camera(sc, "c1", 0, dur, (0.0, -6.2, 1.9), (0.0, -4.6, 1.7), (0, 1.5, 1.2), (0, 0.5, 1.3), lens=26)


def s_altavoz(sc, dur):
    ps = reparto()
    campo(F(dur))
    aro = altavoz()
    fila(ps)
    habla_altavoz(aro, F(0.3), F(dur - 0.1))
    for j, k in enumerate(ORDEN):
        p = ps[k]
        p.expresion(1, "neutral")
        p.cabeza(F(0.4 + 0.04 * j), -0.5, 0.2, 0)          # miran hacia el altavoz
        p.mirar(F(0.4 + 0.04 * j), -0.5, 0.2)
        p.expresion(F(0.6), "sorpresa")
        vida(p, dur, 40 + j)
    camera(sc, "c1", 0, dur, (3.9, -2.3, 1.3), (3.8, -2.0, 1.35), (3.0, 1.0, 2.5), lens=24)


def s_planetas(sc, dur):
    ps = reparto()
    campo(F(dur))
    aro = altavoz()
    fila(ps)
    habla_altavoz(aro, F(0.1), F(dur - 0.2), seed=5)
    for j, k in enumerate(ORDEN):
        p = ps[k]
        p.expresion(1, "neutral")
        p.expresion(F(1.2 + 0.1 * j), "sorpresa")
        p.cabeza(1, -0.3, 0.1, 0)
        p.cabeza(F(1.4), 0.0, 0.0, 0)
        vida(p, dur, 50 + j)
    # travelling lateral por las caras
    camera(sc, "c1", 0, dur, (-2.1, -1.6, 1.55), (0.1, -1.6, 1.55), (-2.1, 0, 1.5), (0.1, 0, 1.5), lens=30)


def s_reglas(sc, dur):
    ps = reparto()
    campo(F(dur))
    aro = altavoz()
    fila(ps)
    habla_altavoz(aro, F(0.1), F(dur - 0.2), seed=7)
    for j, k in enumerate(ORDEN):
        p = ps[k]
        p.expresion(1, "sorpresa")
        p.expresion(F(1.0 + 0.08 * j), "enfadado")      # se ponen serios
        p.pose(F(1.6), shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.2, -0.2))
        vida(p, dur, 60 + j)
    camera(sc, "c1", 0, dur, (0.0, -5.0, 1.0), (0.0, -3.6, 1.05), (0, 0, 1.3), lens=24)


def s_manias(sc, dur):
    ps = reparto(["cr7", "haaland", "messi"])
    cr, ha, me = ps["cr7"], ps["haaland"], ps["messi"]
    campo(F(dur))
    aro = altavoz()
    cr.place((-0.9, 0.0, 0), 0.2, 1)
    me.place((0.0, 0.4, 0), 0, 1)
    ha.place((0.9, 0.0, 0), -0.2, 1)
    for p in (cr, me, ha):
        p.reposo(1)
    cr.expresion(1, "enfadado")
    t1 = dur * 0.45
    for i, f in enumerate(range(1, F(dur) + 1, 7)):           # sentadillas
        abajo = i % 2 == 1
        cr.pose(f, hips=(-1.1, -1.1) if abajo else (0, 0), knees=(1.6, 1.6) if abajo else (0.05, 0.05),
                shoulders=((-1.4, 0.15), (-1.4, -0.15)), elbows=(-0.1, -0.1), lean=0.35 if abajo else 0.0,
                pelvis_z=-0.3 if abajo else 0.0)
    ha.expresion(1, "neutral")
    ha.pose(F(t1), shoulders=((0.05, 0.12), (-0.3, -2.5)), elbows=(-0.2, -0.3))   # levanta la mano por fuera
    hablar(ha, F(t1 + 0.1), F(dur - 0.2), "feliz", "grito", cada=5)
    me.expresion(1, "neutral")
    me.cabeza(F(t1 + 0.3), -0.4, 0, 0)
    me.mirar(F(t1 + 0.3), -0.4, 0)
    me.expresion(F(t1 + 0.6), "picaro")
    vida(cr, dur, 70)
    vida(ha, dur, 71)
    vida(me, dur, 72)
    camera(sc, "c1", 0, t1, (-0.9, -2.2, 1.2), (-0.8, -2.0, 1.2), (-0.9, 0, 0.95), lens=28)
    camera(sc, "c2", t1, dur, (0.7, -2.4, 1.5), (0.75, -2.2, 1.5), (0.6, 0.2, 1.4), lens=28)


def s_lamine(sc, dur):
    ps = reparto(["lamine", "neymar", "mbappe"])
    la, ne, mb = ps["lamine"], ps["neymar"], ps["mbappe"]
    campo(F(dur))
    aro = altavoz()
    la.place((1.4, 0.0, 0), -0.35, 1)
    ne.place((0.5, 0.25, 0), -0.2, 1)
    mb.place((-0.4, 0.25, 0), -0.1, 1)
    for p in (la, ne, mb):
        p.reposo(1)
        p.expresion(1, "neutral")
    la.pose(F(0.3), shoulders=((0.05, 0.12), (-0.3, -2.5)), elbows=(-0.2, -0.3))
    hablar(la, F(0.4), F(1.9), "picaro", "grito", cada=5)
    la.reposo(F(2.1))
    ta = 2.0
    habla_altavoz(aro, F(ta), F(dur - 0.2), seed=9)
    la.cabeza(F(ta), -0.5, 0.25, 0)
    la.mirar(F(ta), -0.5, 0.25)
    la.expresion(F(ta + 0.4), "enfadado")
    ne.expresion(F(ta + 0.4), "feliz")
    mb.expresion(F(ta + 0.5), "picaro")
    for j, p in enumerate((la, ne, mb)):
        vida(p, dur, 80 + j)
    camera(sc, "c1", 0, ta, (0.9, -2.1, 1.5), (1.0, -1.9, 1.5), (1.4, 0, 1.45), lens=30)
    camera(sc, "c2", ta, dur, (0.6, -3.2, 1.3), (0.8, -3.0, 1.35), (1.8, 0.4, 2.0), lens=24)


def s_ojos(sc, dur):
    ps = reparto()
    campo(F(dur))
    fila(ps, 1, yaw=math.pi, y=0.0)                           # de espaldas a cámara, mirando a la niebla
    r, ojos, rec = espia((0.4, 8.0, 0.9))
    ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    encender_ojos(ojos, F(dur * 0.55), F(dur * 0.55) + 4)
    flotar(r, 1, F(dur), (0.4, 8.0, 0.9))
    for j, k in enumerate(ORDEN):
        p = ps[k]
        p.cabeza(F(dur * 0.65 + 0.05 * j), 0.1, 0.1, 0)
        vida(p, dur, 90 + j)
    camera(sc, "c1", 0, dur, (0.4, -2.6, 2.9), (0.4, -2.2, 2.85), (0.4, 8.0, 2.0), lens=45)


def s_espia(sc, dur):
    ps = reparto()
    campo(F(dur))
    fila(ps, 1, yaw=math.pi, y=0.0)
    r, ojos, rec = espia((0.4, 8.0, 0.3))
    flotar(r, 1, F(dur), (0.4, 8.0, 0.3))
    parpadeo_rec(rec, 1, F(dur))
    tc = dur * 0.5
    for j, k in enumerate(ORDEN):
        p = ps[k]
        p.expresion(1, "neutral")
        p.expresion(F(tc + 0.1 + 0.05 * j), "sorpresa")
        vida(p, dur, 100 + j)
    camera(sc, "c1", 0, tc, (0.7, 6.5, 1.85), (0.6, 6.9, 1.8), (0.4, 8.0, 1.6), lens=30)
    camera(sc, "c2", tc, dur, (0.0, 4.4, 1.6), (0.0, 4.0, 1.55), (0, 0, 1.4), lens=22)


ESCENAS = {"niebla": s_niebla, "altavoz": s_altavoz, "planetas": s_planetas, "reglas": s_reglas,
           "manias": s_manias, "lamine": s_lamine, "ojos": s_ojos, "espia": s_espia}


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
