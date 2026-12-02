"""«¿Y si el balón fuera de HIERRO?» Parodia animada con caricaturas.
Dato real: un balón oficial pesa 410-450 g (Reglas de Juego, regla 2). Una bola de hierro macizo del mismo tamaño
(radio 11 cm, densidad 7,87 g/cm³) pesaría unos 44 kg.
Uso: python -m ytauto.b3d.video_hierro SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import apoyar_pies, cube, key, limb, mat, sphere, srgb
from .famosos import FAMOSOS
from .pulido import finalizar
from .video_balon import _centros_gajos
from .escenario import balon
from .video_penalti import FPS, F, camera, chute, vida

RB = 0.17            # más grande que el real (0,11): al lado de los cracks caricaturizados se lee como un balón normal
PORTERIA_Y = 9.0
PL = RB + 0.06       # media plataforma de la báscula


def balon_hierro(loc):
    """Balón de fútbol de hierro macizo: los paneles clásicos (pentágonos oscuros, hexágonos de acero) con las
    costuras soldadas y el metal martilleado. Es sólido: nadie lo atraviesa (pulido.colisiones)."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=RB, location=loc)
    b = bpy.context.active_object
    b.name = "balon_hierro"
    bpy.ops.object.shade_smooth()
    pent, hexa = _centros_gajos()
    centros = [(c, True) for c in pent] + [(c, False) for c in hexa]
    col = b.data.color_attributes.new("panel", "FLOAT_COLOR", "POINT")
    cos_ = b.data.attributes.new("costura", "FLOAT", "POINT")
    oscuro, acero = (0.035, 0.035, 0.04, 1), (0.13, 0.13, 0.14, 1)
    for v in b.data.vertices:
        d = v.co.normalized()
        ds = sorted(((d - c).length, es_p) for c, es_p in centros)
        (d1, p1), (d2, _) = ds[0], ds[1]
        col.data[v.index].color = oscuro if p1 else acero
        cos_.data[v.index].value = min(1.0, (d2 - d1) / 0.05)
    m = bpy.data.materials.new("hierro")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Metallic"].default_value = 1.0
    bs.inputs["Roughness"].default_value = 0.5
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "panel"
    ac = nt.nodes.new("ShaderNodeAttribute")
    ac.attribute_name = "costura"
    mezcla = nt.nodes.new("ShaderNodeMix")                                   # soldadura más oscura
    mezcla.data_type = "RGBA"
    mezcla.inputs["B"].default_value = (0.03, 0.03, 0.03, 1)
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(ac.outputs["Fac"], inv.inputs[1])
    nt.links.new(inv.outputs[0], mezcla.inputs["Factor"])
    nt.links.new(at.outputs["Color"], mezcla.inputs["A"])
    # óxido: manchas anaranjadas mates (el óxido no es metálico)
    nr = nt.nodes.new("ShaderNodeTexNoise")
    nr.inputs["Scale"].default_value = 7.0
    nr.inputs["Detail"].default_value = 8.0
    rr = nt.nodes.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].position = 0.52
    rr.color_ramp.elements[1].position = 0.64
    nt.links.new(nr.outputs["Fac"], rr.inputs["Fac"])
    oxido = nt.nodes.new("ShaderNodeMix")
    oxido.data_type = "RGBA"
    oxido.inputs["B"].default_value = (0.22, 0.07, 0.02, 1)
    nt.links.new(rr.outputs["Color"], oxido.inputs["Factor"])
    nt.links.new(mezcla.outputs["Result"], oxido.inputs["A"])
    nt.links.new(oxido.outputs["Result"], bs.inputs["Base Color"])
    met = nt.nodes.new("ShaderNodeMath")
    met.operation = "SUBTRACT"
    met.inputs[0].default_value = 1.0
    nt.links.new(rr.outputs["Color"], met.inputs[1])
    nt.links.new(met.outputs[0], bs.inputs["Metallic"])
    nz = nt.nodes.new("ShaderNodeTexNoise")                                  # metal martilleado
    nz.inputs["Scale"].default_value = 90.0
    suma = nt.nodes.new("ShaderNodeMath")
    suma.operation = "MULTIPLY_ADD"
    suma.inputs[1].default_value = 0.08
    nt.links.new(nz.outputs["Fac"], suma.inputs[0])
    nt.links.new(ac.outputs["Fac"], suma.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.7
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(suma.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    b.data.materials.append(m)
    tor = mat("tornillo", srgb(70, 70, 76), 0.35)
    for i, c in enumerate(pent):                                        # un tornillo en cada pentágono
        t = sphere(f"tornillo{i}", tuple(Vector(loc) + c * RB), (0.025, 0.025, 0.012), tor)
        t.rotation_mode = "QUATERNION"
        t.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(c)
        t.parent = b
        t.matrix_parent_inverse = b.matrix_world.inverted()
    b.rotation_mode = "XYZ"
    b["solido"] = True
    b["encuadre"] = True
    return b


def polvo(loc, f, n=10, nombre="polvo", seed=1):
    """Terrones de tierra y briznas de césped que saltan con el golpe, y la marca oscura que queda."""
    rng = random.Random(seed)
    tierra = mat(nombre + "_m", srgb(70, 52, 34), 0.9)
    verde = mat(nombre + "_v", srgb(60, 120, 40), 0.8)
    for i in range(2 * n):
        if i % 2:
            s = sphere(f"{nombre}{i}", loc, (0.012,) * 3, tierra)
            tam = (rng.uniform(0.012, 0.022),) * 3
        else:
            s = cube(f"{nombre}{i}", loc, (0.012, 0.012, 0.002), verde)
            tam = (rng.uniform(0.01, 0.016), rng.uniform(0.01, 0.016), 0.002)
        a = rng.uniform(0, 2 * math.pi)
        v = Vector((math.cos(a) * rng.uniform(0.8, 1.6), math.sin(a) * rng.uniform(0.8, 1.6), rng.uniform(1.4, 2.6)))
        key(s, 1, scale=(0.0001,) * 3, location=Vector(loc))
        key(s, f, scale=(0.0001,) * 3, location=Vector(loc))
        for k in range(1, 14):
            t = k / FPS
            q = Vector(loc) + Vector((v.x * t, v.y * t, max(0.0, v.z * t - 4.9 * t * t)))
            key(s, f + k, scale=tam, location=q, rotation_euler=(k * 0.5, k * 0.3, 0))
        key(s, f + 16, scale=(0.0001,) * 3)
    # marca en el césped
    bpy.ops.mesh.primitive_circle_add(radius=2 * RB, fill_type="NGON", location=(loc[0], loc[1], 0.006))
    c = bpy.context.active_object
    c.data.materials.append(mat(nombre + "_marca", srgb(50, 38, 26), 0.95))
    key(c, 1, scale=(0.001,) * 3)
    key(c, f, scale=(0.001,) * 3)
    key(c, f + 2, scale=(1, 1, 1))


def sacudida(cm, f, amp=0.05, dur=8):
    """Golpe de cámara en el impacto: oscilación amortiguada sobre la trayectoria que ya tenía."""
    sc = bpy.context.scene
    pts = {}
    for g in range(f - 1, f + dur + 1):
        sc.frame_set(g)
        pts[g] = cm.location.copy()
    key(cm, f - 1, location=pts[f - 1])
    for k, g in enumerate(range(f, f + dur)):
        a = amp * (1 - k / dur) * (1 if k % 2 == 0 else -1)
        key(cm, g, location=pts[g] + Vector((0.3 * a, 0, a)))
    key(cm, f + dur, location=pts[f + dur])
    sc.frame_set(1)


def crack(k):
    return FAMOSOS[k]()


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "vini", "messi", "haaland")}
    estadio_lleno()
    b = balon_hierro((0.0, 1.2, 6.0))
    fc = F(0.75)
    for f in range(1, fc + 1):                                  # cae a plomo (sin rebote)
        t = f / fc
        key(b, f, location=Vector((0.0, 1.2, RB + (6.0 - RB) * (1 - t * t))), rotation_euler=(f * 0.05, 0, 0))
    key(b, fc + 3, location=Vector((0.0, 1.2, RB - 0.04)), rotation_euler=((fc + 1) * 0.05, 0, 0))
    polvo((0.0, 1.2, 0.02), fc, 16, "polvo_g", 2)
    pos = (("cr7", -0.8, 1.55), ("vini", -0.33, 2.0), ("messi", 0.33, 2.0), ("haaland", 0.8, 1.55))
    for j, (k, x, y) in enumerate(pos):
        p = ps[k]
        d = Vector((x, y - 1.2, 0)).normalized() * 0.3            # se apartan del impacto
        p.place((x, y, 0), 0.0, 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        p.mirar(1, 0, 0.45)                                        # miran arriba: algo cae
        p.mirar(fc - 2, -0.3 * x, -0.35)
        p.expresion(fc + 1 + j, "sorpresa")
        p.place((x, y, 0), 0.0, fc)
        p.place((x + d.x * 0.6, y + d.y * 0.6, 0.12), 0.0, fc + 4)
        p.place((x + d.x, y + d.y, 0), 0.0, fc + 8)
        p.pose(fc, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
        p.pose(fc + 4, shoulders=((-0.5, 0.9), (-0.5, -0.9)), elbows=(-1.1, -1.1), lean=-0.15)
        p.pose(fc + 12, shoulders=((-0.2, 0.5), (-0.2, -0.5)), elbows=(-0.9, -0.9), lean=-0.05)
        vida(p, dur, 800 + j)
    cm = camera(sc, "c1", 0, dur, (0.1, -1.5, 0.5), (0.05, -1.3, 0.55), (0.0, 1.2, 2.4), (0.0, 1.4, 0.75), lens=20)
    key(bpy.data.objects["c1_mira"], fc, location=Vector((0.0, 1.3, 0.75)))
    sacudida(cm, fc, 0.05, 9)


def bascula(n, x, y):
    """Báscula de plataforma con pantalla en un poste. Devuelve la plataforma (se aplasta con el hierro)."""
    blanco = mat(n + "_m", srgb(232, 234, 240), 0.3, coat=0.5)
    gris = mat(n + "_g", srgb(80, 84, 92), 0.4)
    pl = cube(n + "_plataforma", (x, y, 0.035), (PL, PL, 0.035), blanco)
    yp = y + RB + 0.1                                                   # el poste no toca el balón
    limb(n + "_poste", (x, yp, 0.06), (x, yp, 0.82), 0.022, gris, None, verts=16)
    cube(n + "_pantalla", (x, yp, 0.88), (0.15, 0.035, 0.08), gris)
    cube(n + "_lcd", (x, yp - 0.037, 0.88), (0.12, 0.003, 0.055), mat(n + "_lcd_m", srgb(120, 255, 160), 0.3, emit=3.0))
    return pl


def s_dato(sc, dur):
    """Dos básculas: el balón normal marca 450 g; el de hierro cae a plomo, aplasta la báscula y marca 44 kg."""
    ha = crack("haaland")
    estadio_lleno()
    yb = 0.9
    izq, der = bascula("bas_izq", -0.55, yb), bascula("bas_der", 0.55, yb)
    top = 0.07
    # balón normal: cae y bota
    bn = balon((-0.55, yb, 2.6), r=RB)                         # los dos del mismo tamaño
    bn.name = "balon_normal"
    f1 = F(1.2)
    for f in range(1, f1 + 1):
        u = f / f1
        key(bn, f, location=Vector((-0.55, yb, top + RB + (2.6 - top - RB) * (1 - u * u))))
    for (h, d) in ((0.28, 9), (0.08, 5)):                       # dos botes que se apagan
        fa = f1
        for j in range(1, d + 1):
            u = j / d
            key(bn, fa + j, location=Vector((-0.55, yb, top + RB + h * 4 * u * (1 - u))))
        f1 += d
    # balón de hierro: cae a plomo y la plataforma se hunde
    bh = balon_hierro((0.55, yb, 2.6))
    f2 = F(3.2)
    for f in range(1, f2 + 1):
        u = f / f2
        key(bh, f, location=Vector((0.55, yb, top + RB + (2.6 - top - RB) * (1 - u * u))))
    key(bh, f2 + 2, location=Vector((0.55, yb, 0.7 * top + RB)))
    key(der, f2, scale=(PL, PL, 0.035), location=Vector((0.55, yb, 0.035)))
    key(der, f2 + 2, scale=(PL, PL, 0.035 * 0.7), location=Vector((0.55, yb, 0.035 * 0.7)))
    rotulo("txt_dato", "DATO REAL", (0.0, 1.0, 2.45), F(0.2), size=0.17, col=(255, 210, 0))
    tg = rotulo("txt_g", "450 g", (-0.55, yb - 0.2, 0.62), F(1.7), size=0.22, col=(255, 255, 255))   # delante del poste
    tk = rotulo("txt_kg", "44 kg", (0.55, yb - 0.2, 0.62), f2 + 3, size=0.26, col=(255, 60, 40))
    tg.data.materials[0] = mat("txt_g_b", srgb(255, 255, 255), 0.3, emit=2.5)        # sin quemar: se lee nítido
    tk.data.materials[0] = mat("txt_kg_r", srgb(255, 35, 25), 0.3, emit=2.5)
    ha.place((0.0, 1.6, 0), 0.0, 1)
    ha.reposo(1)
    ha.expresion(1, "neutral")
    ha.mirar(1, 0.35, -0.35)                                     # mira el balón normal
    ha.mirar(F(2.4), -0.35, -0.3)                                # y luego la báscula del hierro
    ha.expresion(f2 + 2, "sorpresa")
    ha.pose(f2 + 2, shoulders=((-0.3, 0.6), (-0.3, -0.6)), elbows=(-1.0, -1.0), lean=-0.12)
    ha.pose(f2 + 10, shoulders=((0.05, 0.2), (-1.3, -0.35)), elbows=(-0.2, -0.1), lean=-0.05)   # la señala
    vida(ha, dur, 810)
    cm = camera(sc, "c1", 0, dur, (0.0, -1.85, 1.1), (0.0, -1.6, 1.05), (0.0, 1.0, 0.95), (0.0, 1.0, 0.9), lens=22)
    sacudida(cm, f2, 0.03, 6)


def s_levanta(sc, dur):
    """«Ni Haaland lo levanta»: agachado, con las palmas a los lados del balón (pose buscada para que toquen sin
    atravesar nada), tira con todo y el balón no se mueve. Plano de 3/4 desde arriba."""
    ha = crack("haaland")
    estadio_lleno()
    y0 = 0.95
    balon_hierro((0.0, y0 - 0.576, RB))
    ha.place((0.0, y0, 0), 0.0, 1)
    ha.expresion(1, "grito")
    ha.mirar(1, -0.45, 0.35)                                     # mira a cámara con cara de esfuerzo
    for i, f in enumerate(range(1, F(dur) + 1, 2)):              # tiembla del esfuerzo, sin despegarlo
        e = 0.012 if i % 2 else 0.0
        ha.pose(f, hips=(-1.6, -1.6), knees=(1.6, 1.6), shoulders=((-0.75, -0.5), (-0.75, 0.5)), elbows=(-0.3, -0.3),
                lean=1.0 - e, pelvis_z=-0.35 + e)
    ha.expresion(F(dur * 0.55), "dolor")
    vida(ha, dur, 815, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (1.75, -1.25, 0.6), (1.62, -1.12, 0.58), (-0.12, 0.3, 0.45), (-0.12, 0.3, 0.43), lens=24)


def s_cabeza(sc, dur):
    """Centro al área: Cristiano se coloca para rematar, mira la bola de hierro... y se aparta como todos."""
    ps = {k: crack(k) for k in ("messi", "cr7", "vini")}
    estadio_lleno()
    fi = F(dur * 0.55)
    a0 = Vector((-6.0, 2.4, 4.0))
    b = balon_hierro(tuple(a0))
    destino = Vector((-0.3, 2.0, RB))
    for f in range(1, fi + 1):                                  # centro que pierde fuerza y cae como una piedra
        u = f / fi
        q = a0.lerp(destino, 1 - (1 - u) ** 2.5)
        q.z = RB + (a0.z - RB) * (1 - u * u)
        key(b, f, location=q, rotation_euler=(0, -f * 0.2, 0))
    key(b, fi + 3, location=destino - Vector((0, 0, 0.04)), rotation_euler=(0, -(fi + 1) * 0.2, 0))
    polvo(tuple(destino), fi, 18, "polvo_c", 3)
    pos = (("messi", -1.15, 2.3, -1.65, 2.6, 0), ("cr7", -0.3, 2.1, 0.15, 2.8, 1), ("vini", 0.5, 2.35, 1.0, 2.6, 2))
    for k, x, y, x1, y1, j in pos:
        p = ps[k]
        p.place((x, y, 0), 0.0, 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        p.mirar(1, 0.5, 0.45)                                   # miran el centro que viene por la izquierda
        p.cabeza(F(0.3), 0.25, 0.3, 0)
        fa = fi - 21 + j                                         # se apartan con tiempo: la bola no roza a nadie
        if k == "cr7":                                          # se prepara para el salto... y se lo piensa
            p.pose(fa - 8, hips=(-0.4, -0.4), knees=(0.7, 0.7), shoulders=((0.2, 0.3), (0.2, -0.3)),
                   elbows=(-0.6, -0.6), lean=0.15, pelvis_z=-0.1)
            p.expresion(fa - 6, "enfadado")
        p.expresion(fa - 2, "sorpresa")
        p.place((x, y, 0), 0.0, fa)
        p.place(((x + x1) / 2, (y + y1) / 2, 0.14), 0.0, fa + 3)     # saltito hacia atrás
        p.place((x1, y1, 0), 0.0, fa + 6)
        p.pose(fa + 3, shoulders=((-0.5, 0.9), (-0.5, -0.9)), elbows=(-1.1, -1.1), lean=-0.2)
        p.pose(fa + 8, shoulders=((-0.3, 0.6), (-0.3, -0.6)), elbows=(-0.9, -0.9), lean=-0.05)
        p.cabeza(fa + 6, 0.0, -0.25, 0)
        p.mirar(fi - 2, 0.2 if x1 < 0 else -0.3, -0.4)            # miran el agujero
        p.expresion(fi + 4, "grito")
        vida(p, dur, 820 + j)
    cm = camera(sc, "c1", 0, dur, (0.3, -1.3, 0.65), (0.25, -1.1, 0.65), (-0.8, 2.0, 2.1), (-0.2, 2.0, 0.7), lens=18)
    key(bpy.data.objects["c1_mira"], fi, location=Vector((-0.3, 2.0, 0.75)))
    sacudida(cm, fi, 0.05, 8)


def s_cr7(sc, dur):
    """Cristiano llega desde el fondo y chuta hacia cámara: el balón avanza un palmo y él acaba a la pata coja."""
    cr = crack("cr7")
    estadio_lleno()
    by = 0.8
    b = balon_hierro((0.0, by, RB))
    st = (0.2, 2.7, 0)
    pk = (0.12, by + 0.45 + (RB - 0.11), 0)
    cr.place(st, 0.0, 1)
    cr.reposo(1)
    cr.expresion(1, "enfadado")
    fk = F(dur * 0.3)
    cr.correr(F(0.05), fk - 4, st, pk, yaw=0.0, pasos_s=2.4)
    chute(cr, fk - 3, pk, 0.0)
    # avanza un palmo y se para
    key(b, 1, location=Vector((0.0, by, RB)), rotation_euler=(0, 0, 0))
    key(b, fk, location=Vector((0.0, by, RB)), rotation_euler=(0, 0, 0))
    for k, f in enumerate(range(fk + 2, fk + 14, 2)):
        u = 1 - (1 - (k + 1) / 6) ** 2
        key(b, f, location=Vector((0.0, by - 0.22 * u, RB)), rotation_euler=(-u * 0.22 / RB, 0, 0))
    # pata coja de dolor, de cara a cámara
    cr.expresion(fk + 3, "dolor")
    for i, f in enumerate(range(fk + 10, F(dur), 3)):
        z = 0.12 if i % 2 else 0.0
        cr.place((pk[0] + 0.03 * i, pk[1] + 0.02 * i, z), 0.3 * math.sin(i * 0.9), f)
        cr.pose(f, hips=(0.0, -0.9), knees=(0.1, 1.6), shoulders=((-0.3, 1.2), (-0.3, -1.2)), elbows=(-0.3, -0.3))
    vida(cr, dur, 830, skip=((0, dur),))
    cm = camera(sc, "c1", 0, dur, (0.85, -1.7, 0.95), (0.75, -1.5, 0.9), (0.05, 1.3, 0.8), (0.1, 1.1, 0.75), lens=22)
    sacudida(cm, fk, 0.025, 6)


def s_messi(sc, dur):
    me = crack("messi")
    estadio_lleno()
    b = balon_hierro((0.0, -0.48, RB))
    n = F(dur)
    a, c = Vector((0.0, 0.0, 0)), Vector((0.0, -1.2, 0))           # avanza hacia cámara, muy despacio
    for f in range(1, n + 1, 2):
        u = (f - 1) / max(1, n - 1)
        q = a.lerp(c, u)
        me.place(tuple(q), 0.0, f)
        me.zancada(f, 2 * math.pi * 0.9 * f / FPS, 0.5)
        key(b, f, location=Vector((q.x, q.y - 0.48, RB)), rotation_euler=(u * 1.2 / RB, 0, 0))
    me.pose(1, lean=0.35, shoulders=((0.3, 0.6), (0.3, -0.6)), elbows=(-0.4, -0.4))
    me.expresion(1, "enfadado")
    me.expresion(F(dur * 0.7), "picaro")
    vida(me, dur, 840)
    camera(sc, "c1", 0, dur, (0.6, -4.4, 0.8), (0.5, -4.1, 0.8), (0.0, -0.4, 0.8), (0.0, -1.6, 0.7), lens=22)


def s_cierre(sc, dur):
    ps = {k: crack(k) for k in ("cr7", "vini", "messi", "haaland")}
    estadio_lleno()
    balon_hierro((0.0, 0.7, RB))
    for j, (k, x) in enumerate((("cr7", -1.35), ("vini", -0.5), ("messi", 0.5), ("haaland", 1.35))):
        p = ps[k]
        p.place((x, 1.6, 0), 0.0, 1)
        p.reposo(1)
        p.pose(1, shoulders=((0.15, 0.55), (0.15, -0.55)), elbows=(-1.6, -1.6))      # brazos en jarras
        p.expresion(1, "enfadado" if j % 2 else "picaro")
        p.mirar(1, 0, -0.35)
        p.mirar(F(dur * 0.45) + 2 * j, 0, 0)                      # «di un nombre»: miran a cámara
        p.expresion(F(dur * 0.45) + 2 * j, "picaro")
        vida(p, dur, 850 + j)
    camera(sc, "c1", 0, dur, (0.0, -3.1, 1.25), (0.0, -2.15, 1.15), (0.0, 1.2, 1.0), (0.0, 1.4, 1.05), lens=20)


ESCENAS = {"gancho": s_gancho, "dato": s_dato, "levanta": s_levanta, "cabeza": s_cabeza, "cr7": s_cr7, "messi": s_messi, "cierre": s_cierre}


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
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=(name == "messi"))   # el resto, plano a mano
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
