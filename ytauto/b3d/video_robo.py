"""«¡A Messi le han robado un Balón de Oro!»: caso de detectives con doble final.

Escenas: gancho (la vitrina con un hueco), huella (la pista), sospechosos (a quién le cabe), queso (Haaland lo muerde), otro (Cristiano
se lleva el siguiente) y cierre (los tres silban; enlaza con el gancho).

Dato: Messi tiene ocho Balones de Oro. El robo es ficción.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_robo SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_robo --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/188_balon_de_oro_robado.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import random
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(messi=0.27, robado=0.81, balon=1.35, oro=1.75),
    "huella": dict(primera=0.15, pista=0.69, huella=1.55, gigante=2.03),
    "sospechosos": dict(neymar=0.15, no=0.81, cristiano=1.31, tampoco=1.65, haaland=2.31, si=2.83),
    "queso": dict(creia=0.15, queso=0.69),
    "otro": dict(caso=0.15, resuelto=0.49, espera=1.21, falta=1.75, otro=1.95),
    "cierre": dict(escribe=0.15, quien=0.49, porque=1.13),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cube, key, mat, pivot, sphere, srgb
    from .escenario import balon
    from .famosos import CR7, HAALAND, MESSI, NEYMAR
    from .hotel import _area, _mundo
    from .personaje import HEAD_C, HEAD_R
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_dieta import TOP, YT, a_la_mesa, cubierto, mesa, plato
    from .video_iberia import _mat, de_pie
    from .video_maldicion import temblor
    from .video_padre import casa
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"sospechosos": [(1.60, 2.20, "corto", "cr7"), (2.78, 9.0, "corto", "haaland")],     # más abierto se vería a los que esperan fuera
         "otro": [(1.70, 9.0, "corto", "messi")]}                      # antes hay que ver a Cristiano irse con el balón en la barriga
Y = -5.7
YV = -8.2                                # vitrina
SITIOS = [(x, z) for z in (2.95, 2.1) for x in (1.29, 0.43, -0.43, -1.29)]
HUECO, HUECO2 = 5, 6                     # el que falta al principio y el que falta al final (fila de abajo)


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ atrezo y decorado
def balon_oro(nombre, r=0.2):
    b = balon((0, 0, 0), r)
    b.name = nombre
    b.data.materials[0] = _mat("oro_b", (255, 196, 54), 0.2, 0.8)
    b.data.materials[1] = _mat("oro_n", (214, 140, 26), 0.25, 0.7)
    return b


def sala(alarma=(), faltan=(HUECO,)):
    """Sala de trofeos: pared azul noche, dos baldas y ocho sitios. alarma: fotogramas en que se enciende la luz roja. Devuelve los balones."""
    _mundo("sala", (120, 130, 180), 0.35)
    cube("s_suelo", (0, -5, -0.05), (6, 6, 0.05), _mat("s_suelo", (206, 190, 168), 0.35, 0.4))
    for i in range(9):
        cube(f"s_l{i}", (-4 + i, -5, 0.001), (0.01, 6, 0.002), _mat("s_l", (170, 150, 128), 0.6, 0.1))
    cube("s_pared", (0, YV - 0.6, 3), (6, 0.1, 3.2), _mat("s_pared", (52, 62, 128), 0.85, 0.0))
    cube("s_zoc", (0, YV - 0.47, 0.12), (6, 0.04, 0.12), _mat("s_zoc", (240, 232, 214), 0.5, 0.2))
    mad = _mat("s_mad", (112, 66, 42), 0.45, 0.4)
    for s in (-1, 1):
        cube(f"s_v{s}", (1.86 * s, YV - 0.15, 1.95), (0.07, 0.34, 1.95), mad, bevel=0.02)
    for z in (0.95, 1.8, 2.65, 3.6):
        cube(f"s_b{z}", (0, YV - 0.15, z), (1.86, 0.34, 0.05), mad, bevel=0.015)
    cube("s_f", (0, YV - 0.46, 2.0), (1.84, 0.02, 1.6), _mat("s_f", (92, 30, 48), 0.9, 0.0))
    cube("s_c", (0, YV - 0.13, 0.46), (1.8, 0.3, 0.46), _mat("s_c", (136, 84, 54), 0.45, 0.4), bevel=0.02)
    bs = {}
    for i, (x, z) in enumerate(SITIOS):
        _cilindro(f"pea{i}", (x, YV, z - 0.25), (x, YV, z - 0.13), 0.13, _mat("peana_n", (28, 26, 32), 0.3, 0.6), verts=32)
        if i not in faltan:
            b = balon_oro(f"bo{i}")
            b.location = (x, YV, z + 0.05)
            b.rotation_euler = (0.3 * i, 0.5 * i, 0.2 * i)
            bs[i] = b
    for x in (-1.0, 1.0):                                           # luz de la vitrina
        _area((x, YV + 1.0, 4.4), 60, 0.8, (1.0, 0.86, 0.6), rot=(math.radians(-24), 0, 0))
    _area((1.8, -1.2, 4.4), 190, 2.6, (1.0, 0.94, 0.86), rot=(math.radians(50), 0, math.pi - 0.35))
    _area((-2.6, -2.2, 3.2), 70, 2.2, (0.76, 0.84, 1.0), rot=(math.radians(58), 0, math.pi + 0.7))
    if alarma:
        si = mat("sirena", srgb(255, 40, 40), 0.3, emit=4.0)
        sphere("sirena", (0, YV + 0.0, 3.78), (0.17, 0.17, 0.15), si, None, seg=24, rings=16)
        bpy.ops.object.light_add(type="POINT", location=(0, YV + 1.6, 4.0))
        L = bpy.context.active_object.data
        L.color, L.shadow_soft_size = (1.0, 0.08, 0.06), 0.3
        em = si.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for i, f in enumerate(alarma):
            L.energy = 420 if i % 2 == 0 else 10
            L.keyframe_insert("energy", frame=f)
            em.default_value = 6.0 if i % 2 == 0 else 0.4
            em.keyframe_insert("default_value", frame=f)
    return bs


def lupa(nombre="lupa", s=1.0):
    """Lupa: el mango en el origen y el cristal hacia −y."""
    g = pivot(nombre, (0, 0, 0))
    _cilindro(nombre + "_m", (0, 0.12, 0), (0, -0.14, 0), 0.03, _mat("lupa_m", (92, 50, 34), 0.4, 0.5), g, verts=20)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.024, major_segments=40, minor_segments=12, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = nombre + "_a"
    o.data.materials.append(_mat("lupa_a", (232, 180, 70), 0.2, 0.8))
    o.parent, o.location = g, (0, -0.32, 0)
    v = mat("lupa_v", srgb(190, 226, 255), 0.05, coat=1.0)
    b = v.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.35
    _cilindro(nombre + "_v", (0, -0.32, -0.006), (0, -0.32, 0.006), 0.165, v, g, verts=40)
    g.scale = (s,) * 3
    return g


def en_mano(g, p, lado="R", giro=(0, 0, 0)):
    g.parent = p.el[lado]
    g.location = (0.03 if lado == "R" else -0.03, -0.05, -0.36)
    g.rotation_euler = giro


def detective(p):
    """Gorra de detective: dos viseras, lazo arriba y cuadros."""
    m, o = _mat("gorra_d", (150, 104, 62), 0.85, 0.0), _mat("gorra_d2", (104, 68, 42), 0.85, 0.0)
    z = HEAD_C.z + HEAD_R
    sphere("gd_c", (0, 0.02, z - 0.08), (0.365, 0.37, 0.21), m, p.neck, seg=40, rings=24)
    sphere("gd_v", (0, -0.4, z - 0.15), (0.24, 0.17, 0.024), o, p.neck, seg=28, rings=12)
    sphere("gd_n", (0, 0.42, z - 0.17), (0.24, 0.17, 0.024), o, p.neck, seg=28, rings=12)
    for a in (-0.5, 0.0, 0.5):
        q = cube(f"gd_r{a}", (0.36 * math.sin(a) * 0.8, 0.02, z - 0.07), (0.012, 0.372 * math.cos(a), 0.212 * math.cos(a * 0.9)), o, p.neck, bevel=0.01)
        q.hide_render = True
    for s in (-1, 1):
        w = sphere(f"gd_o{s}", (0.1 * s, 0.02, z + 0.14), (0.11, 0.04, 0.05), o, p.neck, seg=20, rings=12)
        w.rotation_euler = (0, -0.35 * s, 0)
    sphere("gd_b", (0, 0.02, z + 0.13), (0.04,) * 3, o, p.neck, seg=16, rings=10)
    for q in ("_flequillo", "_flequillo2", "_ceja-1", "_ceja1"):    # flequillo y cejas, debajo de la gorra y no a través
        if p.n + q in bpy.data.objects:
            bpy.data.objects[p.n + q].hide_render = True
    return p


def huella(q, s=1.0, giro=0.0, n="huella"):
    """Huella de bota con tacos; la puntera, hacia −y local (con giro=π, a cámara)."""
    g = pivot(n, (0, 0, 0))
    m, t = _mat("barro_h", (110, 70, 42), 0.75, 0.2), _mat("barro_t", (74, 44, 26), 0.8, 0.1)
    for i, (y, a, b) in enumerate(((-0.2, 0.17, 0.24), (0.02, 0.12, 0.2), (0.24, 0.135, 0.15))):
        sphere(f"{n}_{i}", (0, y, 0), (a, b, 0.012), m, g, seg=36, rings=12)
    for i, (x, y) in enumerate(((0.08, -0.3), (-0.08, -0.3), (0.1, -0.13), (-0.1, -0.13), (0.0, -0.21), (0.07, 0.2), (-0.07, 0.2), (0.0, 0.3))):
        sphere(f"{n}_t{i}", (x, y, 0.008), (0.03, 0.03, 0.01), t, g, seg=16, rings=8)
    g.location, g.scale, g.rotation_euler = q, (s, s, 1), (0, 0, giro)
    return g


def queso(nombre, loc, giro=0.0, s=1.0):
    """Cuña de queso con agujeros."""
    vs = [(0, 0, 0), (0.42, 0.15, 0), (0.42, -0.15, 0), (0, 0, 0.2), (0.42, 0.15, 0.2), (0.42, -0.15, 0.2)]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(vs, [], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (0, 2, 5, 3), (1, 4, 5, 2)])
    o = bpy.data.objects.new(nombre, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(_mat("queso_a", (255, 206, 70), 0.45, 0.3))
    b = o.modifiers.new("bisel", "BEVEL")
    b.width, b.segments = 0.014, 3
    ag = _mat("queso_b", (226, 160, 40), 0.6, 0.1)
    for i, (x, z, r) in enumerate(((0.16, 0.12, 0.028), (0.27, 0.06, 0.036), (0.34, 0.14, 0.026), (0.22, 0.155, 0.016))):
        for sg in (-1, 1):
            h = sphere(f"{nombre}_a{i}{sg}", (0, 0, 0), (r, 0.008, r), ag, None, seg=18, rings=10)
            h.parent = o
            h.location = (x, sg * (0.357 * x + 0.001), z)
            h.rotation_euler = (0, 0, sg * 0.343)
    o.location, o.rotation_euler, o.scale = loc, (0, 0, giro), (s,) * 3
    return o


# ------------------------------------------------------------------ personajes
def messi(gorra=True):
    p = MESSI("messi")
    if gorra:
        detective(p)
    return _alto(p, 1.7)


def cristiano(barriga=False):
    p = CR7("cr7")
    if barriga:
        panza(p)
    return _alto(p, 1.87)


def panza(p):
    """El balón debajo de la camiseta: bulto y una luna dorada que asoma por abajo."""
    o = sphere("panza", (0, -0.27, 0.97), (0.225,) * 3, p.m_shirt, p.torso, seg=36, rings=24)
    b = balon_oro("panza_oro", 0.215)
    b.location = (0, -0.285, 0.93)
    attach(b, p.torso)
    return [o, b]


def neymar():
    return _alto(NEYMAR("ney"), 1.75)


def haaland(botas=True):
    p = HAALAND("haaland")
    for q in (p.m_skin, bpy.data.materials.get("haaland_parpado_m")):       # al natural, la piel se quema
        if q:
            q.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(236, 180, 146)[:3], 1)
    if botas:
        for nm in ("L", "R"):
            o = bpy.data.objects[f"haaland_bota{nm}"]
            o.scale = (o.scale.x * 1.45, o.scale.y * 2.0, o.scale.z * 1.25)
            o.location.y -= 0.12
    return _alto(p, 2.0)


def agachado(p, f, brazo=(-1.2, 0.1), codo=-0.5, lean=0.35):
    """En cuclillas, con la lupa en la derecha."""
    p.pose(f, hips=(-1.95, -1.75), knees=(2.2, 2.0), shoulders=((-0.7, 0.2), brazo), elbows=(-0.9, codo), lean=lean, pelvis_z=-0.5)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """La alarma, el hueco y Messi con las manos en la cabeza; señala el sitio vacío."""
    t = T["gancho"]
    n = F(dur)
    m = messi(False)
    de_pie(m, (-0.38, Y, 0), math.pi)
    m.expresion(1, "grito")
    fr = F(t["robado"])
    fb = F(t["balon"])
    for i, f in enumerate(range(1, fr + 2, 4)):                     # manos a la cabeza
        m.pose(f, shoulders=((-2.5, 0.75), (-2.5, -0.75)), elbows=(-1.75, -1.75), lean=0.04 * (-1) ** i)
        m.cabeza(f, 0.18 * (-1) ** i, 0.0)
    m.place((-0.38, Y, 0), math.pi, fr)
    m.place((-0.62, Y, 0), math.pi + 0.35, fb)                      # se aparta y señala el hueco
    m.pose(fb, shoulders=((-0.5, 1.9), (0.1, -0.35)), elbows=(-0.1, -0.5))
    m.pose(n + 2, shoulders=((-0.5, 2.05), (0.1, -0.35)), elbows=(-0.1, -0.5))
    m.cabeza(fb, -0.3, 0.0)
    m.expresion(fb + 2, "triste")
    m.cabeza(n + 2, -0.3, 0.0)
    sala(alarma=list(range(1, n + 8, 6)))
    x, z = SITIOS[HUECO]
    _planos(sc, [(28, [(1, (0.0, -1.2, 1.75), (0.0, Y, 1.72)), (fr, (0.0, -1.5, 1.8), (0.0, Y, 1.78)), (n, (0.05, -2.2, 1.9), (0.02, YV, 2.0))])])
    temblor(sc.camera, 2, 10, 0.03)


def s_huella(sc, dur):
    """Messi, de detective, sigue el suelo con la lupa hasta la huella; aparece y da un respingo."""
    t = T["huella"]
    n = F(dur)
    m = messi()
    fh = F(t["huella"])
    en_mano(lupa(s=1.15), m)
    xh, yh = -0.42, Y + 0.75
    huella((xh, yh, 0.006), 1.6, math.pi)
    huella((xh + 1.15, yh - 1.25, 0.006), 1.35, math.pi, "huella2")
    for i, (f, x) in enumerate(((1, 1.0), (8, 0.86), (16, 0.7), (fh - 4, 0.56), (n + 2, 0.56))):
        m.place((x, Y - 0.25, 0.03 * (i % 2)), math.pi + 0.35, f)
        agachado(m, f, brazo=(-1.05 - 0.12 * (i % 2), 0.15))
    agachado(m, fh + 4, brazo=(-1.25, 0.2), lean=0.45)
    agachado(m, n + 2, brazo=(-1.3, 0.2), lean=0.5)
    m.expresion(1, "neutral")
    m.cabeza(1, 0.3, 0.0)
    m.cabeza(fh - 2, 0.35, 0.05)
    m.expresion(fh, "sorpresa")
    fg = F(t["gigante"])
    m.cabeza(fg + 3, -0.3, -0.3)
    m.expresion(fg + 6, "picaro")
    sala(alarma=())
    _planos(sc, [(28, [(1, (0.5, -1.9, 1.25), (0.35, Y, 0.95)), (fh, (0.1, -1.7, 1.55), (0.08, Y, 0.72)), (n, (0.05, -1.9, 1.6), (0.05, Y, 0.72))])])


def s_sospechosos(sc, dur):
    """Uno a uno pisan la huella. A dos les sobra huella; Haaland la llena."""
    t = T["sospechosos"]
    n = F(dur)
    ne, c, h, m = neymar(), cristiano(), haaland(), messi()
    xh = -0.3
    huella((xh, Y + 0.24, 0.006), 1.35, math.pi)
    en_mano(lupa(s=1.1), m)
    fc, fh = F(t["cristiano"]) - 2, F(t["haaland"]) - 2
    fuera_i, fuera_d = 3.4, -3.6
    for p, f0, f1 in ((ne, 1, fc), (c, fc, fh), (h, fh, None)):
        k = p.root.scale.x
        x0 = xh + 0.105 * k
        cl = [(f0, x0, 0.0)] if f0 == 1 else [(1, fuera_i, 0.0), (f0 - 3, fuera_i, 0.0), (f0 + 1, (fuera_i + x0) / 2, 0.35), (f0 + 5, x0, 0.0)]
        if f1:
            cl += [(f1 - 3, x0, 0.0), (f1 + 1, (fuera_d + x0) / 2, 0.35), (f1 + 5, fuera_d, 0.0)]
        for f, x, z in cl:
            p.place((x, Y + 0.02 * k, z), math.pi, f)
            p.pose(f, shoulders=((0.1, 0.25 + 1.2 * (z > 0)), (0.1, -0.25 - 1.2 * (z > 0))), elbows=(-0.4, -0.4))
        p.cabeza(f0, 0.0, 0.35)
        p.cabeza(f0 + 6, 0.0, 0.35)
    ne.expresion(1, "neutral")
    c.expresion(1, "neutral")
    h.expresion(1, "neutral")
    fn = F(t["no"])
    ne.cabeza(fn, 0.0, 0.0)
    ne.expresion(fn, "feliz")
    ne.pose(fn + 2, shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4))
    ft = F(t["tampoco"])
    c.cabeza(ft, 0.0, -0.05)
    c.expresion(ft, "picaro")
    c.pose(ft + 2, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    fs = F(t["si"])
    h.cabeza(fs - 2, 0.0, 0.3)
    h.cabeza(fs + 3, 0.0, 0.0)
    h.expresion(fs, "sorpresa")
    h.pose(fs + 3, shoulders=((-2.6, 0.5), (-2.6, -0.5)), elbows=(-0.5, -0.5))
    # Messi, al lado, comprueba con la lupa
    m.place((1.12, Y + 0.3, 0), math.pi + 0.5, 1)
    m.expresion(1, "neutral")
    for f in (1, fn - 3, fc + 4, ft - 3, fh + 4, fs - 3):
        agachado(m, f, brazo=(-1.25, 0.3))
        m.cabeza(f, 0.35, 0.0)
    for a in (fn, ft):                                              # que no con la cabeza
        for i in range(3):
            m.cabeza(a + 3 * i, 0.2 + 0.35 * (-1) ** i, -0.1)
    m.expresion(fs, "grito")
    agachado(m, fs + 3, brazo=(-1.7, -0.1), codo=-0.1, lean=0.1)
    m.cabeza(fs + 3, 0.3, -0.2)
    sala()
    _planos(sc, [(28, [(1, (0.3, -1.6, 1.75), (0.27, Y, 0.95)), (fh, (0.27, -1.5, 1.8), (0.25, Y, 1.0)), (n, (0.25, -1.6, 1.75), (0.22, Y, 1.05))])])


def s_queso(sc, dur):
    """Entre quesos, Haaland le da un bocado al balón: clonc. Messi asoma por el lado con la lupa."""
    t = T["queso"]
    n = F(dur)
    h, m = haaland(False), messi()
    cubierto(h, "R", "cuchillo")
    cubierto(h, "L", "tenedor")
    fq = F(t["queso"])
    fm = max(8, fq - 9)                                             # el mordisco
    h.expresion(1, "feliz")
    a_la_mesa(h, 1, -0.25, 0.0, 0.05)
    a_la_mesa(h, fm - 5, -0.25, 0.3, 0.0)
    a_la_mesa(h, fm, -0.25, 0.8, 0.62)
    h.expresion(fm - 4, "grito")
    h.cabeza(1, 0.0, 0.25)
    h.cabeza(fm - 5, 0.0, 0.1)
    h.cabeza(fm, 0.0, 0.0)
    for i in range(5):                                              # le tiembla todo
        a_la_mesa(h, fm + 2 + 2 * i, -0.25 + 0.03 * (-1) ** i, 0.8, 0.6)
    a_la_mesa(h, fm + 17, -0.25, 0.2, -0.05)
    a_la_mesa(h, n + 2, -0.25, 0.2, 0.0)
    h.expresion(fm + 1, "dolor")
    h.cabeza(fm + 16, 0.0, 0.0)
    b = balon_oro("bocado", 0.24)
    z = TOP + 0.024 + 0.24
    for f, x, s in [(1, 0.0, 1.0), (fm - 1, 0.0, 1.0)] + [(fm + 2 * i, 0.03 * (-1) ** i, 1.0) for i in range(6)] + [(fm + 14, 0.0, 1.0)]:
        key(b, f, location=(-0.25 + x, YT + 0.12, z))
    de = _mat("diente", (252, 252, 246), 0.3, 0.5)                  # un diente que sale volando
    o = sphere("diente", (0, 0, 0), (0.035, 0.022, 0.045), de, None, seg=16, rings=10)
    for f, q in ((1, (-0.2, YT + 0.3, z)), (fm, (-0.2, YT + 0.34, z)), (fm + 5, (-0.45, YT + 0.7, z + 0.55)), (fm + 10, (-0.62, YT + 0.95, z + 0.35)), (fm + 16, (-0.75, YT + 1.1, 0.4))):
        key(o, f, location=q, rotation_euler=(f * 0.5, f * 0.3, 0))
    visible(o, fm)
    # Messi asoma desde detrás de la mesa, por la izquierda
    en_mano(lupa(s=1.2), m)
    fa = fm + 6
    for f, zz in ((1, -1.9), (fa, -1.9), (fa + 6, -0.12), (fa + 9, -0.18), (n + 2, -0.18)):
        m.place((0.82, YT - 0.62, zz), math.pi - 0.5, f)
    m.pose(1, shoulders=((0.1, 0.2), (-1.35, 0.25)), elbows=(-0.4, -1.2))
    m.pose(n + 2, shoulders=((0.1, 0.2), (-1.35, 0.25)), elbows=(-0.4, -1.1))
    m.expresion(1, "picaro")
    m.cabeza(1, 0.35, 0.1)
    mesa(1.35)
    plato("pl", (-0.25, YT + 0.12, TOP), 0.36)
    queso("q1", (-0.95, YT + 0.1, TOP), 0.5, 1.0)
    queso("q2", (-1.2, YT - 0.05, TOP), 2.4, 0.9)
    queso("q3", (0.35, YT + 0.22, TOP), 0.35, 1.0)
    casa()
    _planos(sc, [(28, [(1, (-0.1, YT + 3.4, 1.7), (-0.1, YT, 1.2)), (fm, (-0.12, YT + 3.0, 1.65), (-0.12, YT, 1.15)), (n, (0.05, YT + 3.5, 1.7), (0.1, YT, 1.2))])])
    temblor(sc.camera, fm, 8, 0.04)


def s_otro(sc, dur):
    """Messi celebra delante de la vitrina llena; detrás, Cristiano coge otro, se lo mete bajo la camiseta y se va de puntillas."""
    t = T["otro"]
    n = F(dur)
    m, c = messi(), cristiano(True)
    de_pie(m, (0.62, Y + 0.35, 0), math.pi - 0.1)
    fr, fe = F(t["resuelto"]), F(t["espera"])
    m.expresion(1, "feliz")
    m.cabeza(1, 0.0, 0.0)
    for i, f in enumerate(range(1, fr + 1, 3)):                     # se sacude las manos
        m.pose(f, shoulders=((-0.95, -0.25 - 0.1 * (-1) ** i), (-0.95, 0.25 - 0.1 * (-1) ** i)), elbows=(-1.0 - 0.2 * (-1) ** i, -1.0 + 0.2 * (-1) ** i))
    m.pose(fr + 4, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5), lean=-0.05)
    m.pose(fe, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5), lean=-0.05)
    m.expresion(fe + 1, "sorpresa")
    m.cabeza(fe - 1, 0.0, 0.0)
    m.cabeza(fe + 5, 1.0, -0.1)                                     # mira atrás
    ff = F(t["falta"])
    m.cabeza(ff + 2, 1.0, -0.1)
    m.cabeza(ff + 7, 0.0, 0.0)
    m.expresion(ff + 5, "grito")
    m.pose(ff + 7, shoulders=((-2.5, 0.75), (-2.5, -0.75)), elbows=(-1.75, -1.75))
    m.pose(n + 2, shoulders=((-2.5, 0.75), (-2.5, -0.75)), elbows=(-1.75, -1.75), lean=0.05)
    # Cristiano
    bs = sala(faltan=())
    x, z = SITIOS[HUECO2]
    yc = YV + 0.72
    fg = max(8, fr - 1)                                             # lo coge
    k = c.root.scale.x
    c.expresion(1, "picaro")
    c.place((x, yc, 0), 0.0, 1)                                     # de espaldas, estirado
    c.place((x, yc, 0.12), 0.0, fg - 2)
    c.pose(1, shoulders=((-0.8, 0.1), (-0.8, -0.1)), elbows=(-0.6, -0.6))
    c.pose(fg - 2, shoulders=((-2.5, -0.05), (-2.5, 0.05)), elbows=(-0.1, -0.1))
    c.pose(fg + 2, shoulders=((-2.5, -0.05), (-2.5, 0.05)), elbows=(-0.1, -0.1))
    c.place((x, yc, 0.12), 0.0, fg + 2)
    c.place((x - 0.1, yc + 0.1, 0), -0.75 * math.pi, fg + 9)        # se vuelve hacia la derecha con él
    c.pose(fg + 9, shoulders=((-0.95, -0.3), (-0.95, 0.3)), elbows=(-1.1, -1.1))
    b = bs[HUECO2]
    q0 = b.location.copy()
    q1 = Vector((x - 0.1 - 0.4 * k * math.sin(0.75 * math.pi), yc + 0.1 + 0.4 * k * 0.72, 1.02 * k))
    for f, q in ((1, q0), (fg, q0), (fg + 3, q0 + Vector((0, 0.15, 0.1))), (fg + 9, q1)):
        key(b, f, location=q)
    visible(b, 1, fg + 12)
    for o in ("panza", "panza_oro"):
        visible(bpy.data.objects[o], fg + 12)
    fs = fg + 15                                                    # y se va de puntillas
    for i, f in enumerate(range(fs, n + 8, 5)):
        s = (-1) ** i
        c.place((x - 0.1 - 0.3 * i, yc + 0.1, 0.09), -0.62 * math.pi, f)
        c.pose(f, hips=(-0.7 if s > 0 else 0.15, -0.7 if s < 0 else 0.15), knees=(1.0 if s > 0 else 0.2, 1.0 if s < 0 else 0.2), shoulders=((-0.75, -0.2), (-0.75, 0.2)), elbows=(-1.0, -1.0), lean=0.12)
    c.cabeza(1, 0.0, -0.3)
    c.cabeza(fg + 9, 0.0, 0.3)
    c.cabeza(fs, -0.5, 0.0)
    _planos(sc, [(28, [(1, (0.2, -1.7, 1.9), (0.0, YV + 1, 1.85)), (n, (-0.05, -1.4, 1.85), (-0.12, YV + 1, 1.8))])])


def s_cierre(sc, dur):
    """Los tres sospechosos silban mirando al techo; uno tiene barriga. La lupa la llevas tú: pasa por los tres."""
    t = T["cierre"]
    n = F(dur)
    ne, c, h = neymar(), cristiano(True), haaland()
    for i, (p, x, y) in enumerate(((ne, 1.0, Y - 0.7), (h, 0.05, Y - 0.95), (c, -0.92, Y - 0.7))):
        de_pie(p, (x, y, 0), math.pi)
        p.expresion(1, "sorpresa")                                  # boca de silbar
        for k, f in enumerate(range(1, n + 8, 9)):
            s = (-1) ** (k + i)
            p.cabeza(f, 0.35 * s, -0.3, 0.06 * s)
            if p is c:                                              # se tapa la barriga con las manos
                p.pose(f, shoulders=((-0.62, -0.2), (-0.62, 0.2)), elbows=(-0.95, -0.95), lean=0.03 * s)
            else:
                p.pose(f, shoulders=((0.4, 0.1), (0.4, -0.1)), elbows=(-0.5, -0.5), lean=0.03 * s)
    c.cabeza(F(t["porque"]) + 2, 0.0, 0.0)
    c.expresion(F(t["porque"]) + 2, "picaro")
    g = lupa(s=1.5)                                                 # en tu mano, en primer plano
    fq, fp = F(t["quien"]), F(t["porque"])
    for f, x, z in ((1, 0.62, 1.05), (fq, 0.6, 1.2), (fq + 7, 0.05, 1.32), (fp - 3, 0.02, 1.3), (fp + 5, -0.4, 0.72), (n + 2, -0.42, 0.74)):
        key(g, f, location=(x - 0.12, Y + 1.7, z - 0.42), rotation_euler=(-math.pi / 2, 0.25, 0))
    sala(faltan=(HUECO2,), alarma=list(range(F(t["porque"]), n + 8, 6)))
    _planos(sc, [(28, [(1, (0.0, -1.5, 1.6), (0.03, Y, 1.5)), (n, (-0.02, -1.7, 1.6), (0.0, Y, 1.5))])])


ESCENAS = {"gancho": s_gancho, "huella": s_huella, "sospechosos": s_sospechosos, "queso": s_queso, "otro": s_otro, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡ROBO!", "rojo", T["gancho"]["robado"], None)],
    "huella": [("PISTA 1", "blanco", T["huella"]["primera"], T["huella"]["huella"] - 0.05), ("¡GIGANTE!", "amarillo", T["huella"]["gigante"], None)],
    "sospechosos": [("NO", "blanco", T["sospechosos"]["no"], T["sospechosos"]["cristiano"] - 0.05), ("TAMPOCO", "blanco", T["sospechosos"]["tampoco"], T["sospechosos"]["haaland"] - 0.05),
                    ("¡SÍ!", "amarillo", T["sospechosos"]["si"], None)],
    "queso": [("¡CLONC!", "amarillo", T["queso"]["queso"] - 0.3, None)],
    "otro": [("CASO RESUELTO", "blanco", T["otro"]["caso"], T["otro"]["espera"] - 0.05), ("¡OTRO!", "rojo", T["otro"]["falta"], None)],
    "cierre": [("¿QUIÉN?", "amarillo", T["cierre"]["quien"], None)],
}


def main():
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], 24)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    _set_out(os.path.join(out, "tex_" + name))
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (540, 960)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False)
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
