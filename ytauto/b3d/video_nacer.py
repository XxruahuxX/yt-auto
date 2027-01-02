"""«¿Naces siendo Messi o Cristiano?»: elegir una de las dos vidas.

Escenas: gancho (las dos cunas), crecer (la regla de la pared), maleta (se va de casa), copa (ocho balones y un Mundial), goles (la
montaña de balones) y cierre (las cunas otra vez; enlaza con el gancho).

Fuentes: El Debate (ene-2026), Observador (2019) y pnews.cl (dic-2026).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_nacer SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_nacer --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/189_naces_messi_o_cristiano.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(elige=0.15, naces=0.83, messi=1.49, cristiano=2.21),
    "crecer": dict(messi=0.15, once=0.81, casi=1.45, creces=1.91),
    "maleta": dict(cristiano=0.15, doce=1.11, vas=1.61, casa=1.91),
    "copa": dict(messi=0.15, ocho=0.61, oro=1.33, mundial=1.83),
    "goles": dict(cristiano=0.15, mas=0.81, goles=1.11, nadie=1.95),
    "cierre": dict(escribe=0.15, uno=0.43, dos=1.05, vale=1.59),
}

CELESTE, ROJO = (120, 185, 235), (206, 28, 40)

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, limb, mat, pivot, sphere, srgb
    from .escenario import balon
    from .famosos import CR7, MESSI
    from .hotel import _area, _mundo
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import panuelo
    from .video_dieces import campo
    from .video_hermanos import mama
    from .video_iberia import _mat, de_pie, placa
    from .video_maldicion import confeti_desde, copa_mundo, temblor
    from .video_padre import calle
    from .video_penalti import FPS, F
    from .video_piso import maleta
    from .video_robo import sala
    from .video_siu import polvo, siu
    from .video_temblor import _alto, _cilindro
    from .video_vecinos import _nino, mini_cr7, mini_messi

OUT = "/tmp"
TOMAS = {"gancho": [(1.38, 2.10, "corto", "messi"), (2.10, 9.0, "corto", "cr7")],
         "maleta": [(1.05, 1.55, "corto", "mama"), (1.55, 9.0, "base")],
         "copa": [(1.15, 1.72, "corto", "messi"), (1.72, 9.0, "contra", "messi")],
         "cierre": [(1.0, 9.0, "bajo", "messi")]}
Y = -6.0
XC = 0.78                                # cunas: Messi en +XC (izquierda de la pantalla) y Cristiano en −XC


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ bebés, cunas y mano
def bebe(quien):
    """El de siempre, pero de un metro escaso, cabezón y con chupete colgando."""
    p = (MESSI if quien == "messi" else CR7)("messi" if quien == "messi" else "cr7")
    g = _mat("chupete_" + quien, CELESTE if quien == "messi" else ROJO, 0.35, 0.4)
    _c = _mat("chupete_b", (252, 252, 250), 0.35, 0.4)
    sphere(f"chu_{quien}", (0.0, -0.3, 1.2), (0.07, 0.022, 0.05), g, p.torso, seg=20, rings=12)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.04, minor_radius=0.01, major_segments=24, minor_segments=8, location=(0, -0.33, 1.17), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object
    o.name = f"chu_a_{quien}"
    o.data.materials.append(_c)
    from .core import attach
    attach(o, p.torso)
    return _nino(p, 1.05, 1.22)


def cuna(x, y, col, texto):
    """Cuna de madera pintada con barrotes, colchón y cartel. El colchón queda a 0,42 m."""
    n = f"cuna{x:.1f}"
    m, b = _mat(n, col, 0.45, 0.4), _mat("cuna_b", (252, 250, 244), 0.5, 0.3)
    w, d = 0.6, 0.36
    cube(n + "_f", (x, y, 0.36), (w, d, 0.05), b, bevel=0.02)
    cube(n + "_c", (x, y, 0.43), (w - 0.04, d - 0.04, 0.05), _mat("colchon", (236, 242, 252), 0.9, 0.0), bevel=0.03)
    for sy in (-1, 1):
        cube(f"{n}_t{sy}", (x, y + sy * d, 0.86), (w + 0.03, 0.03, 0.035), m, bevel=0.015)
        cube(f"{n}_u{sy}", (x, y + sy * d, 0.36), (w + 0.03, 0.03, 0.05), m, bevel=0.015)
        for i in range(8):
            _cilindro(f"{n}_b{sy}{i}", (x - w + 0.075 + (2 * w - 0.15) * i / 7, y + sy * d, 0.38), (x - w + 0.075 + (2 * w - 0.15) * i / 7, y + sy * d, 0.86), 0.018, b, verts=14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _cilindro(f"{n}_p{sx}{sy}", (x + sx * w, y + sy * d, 0.07), (x + sx * w, y + sy * d, 0.93), 0.035, m, verts=18)
            sphere(f"{n}_q{sx}{sy}", (x + sx * w, y + sy * d, 0.95), (0.055,) * 3, m, None, seg=18, rings=12)
            sphere(f"{n}_r{sx}{sy}", (x + sx * w, y + sy * d, 0.05), (0.05,) * 3, _mat("rueda_cu", (60, 62, 74), 0.5, 0.3), None, seg=16, rings=10)
        cube(f"{n}_l{sx}", (x + sx * w, y, 0.6), (0.02, d, 0.26), m, bevel=0.01)
    placa(n + "_pl", texto, 0.86, 0.2, (x, y + d + 0.045, 0.56), fondo=(252, 250, 244), tinta=col)


def maternidad():
    """Habitación clara: papel de lunares, zócalo, lámpara y suelo de madera."""
    _mundo("maternidad", (255, 240, 224), 0.55)
    cube("m_suelo", (0, -5, -0.05), (6, 6, 0.05), _mat("m_suelo", (226, 190, 150), 0.55, 0.2))
    cube("m_pared", (0, -8.6, 4.6), (6, 0.1, 4.8), _mat("m_pared", (250, 214, 150), 0.9, 0.0))
    cube("m_zoc", (0, -8.48, 0.55), (6, 0.03, 0.55), _mat("m_zoc", (250, 246, 238), 0.7, 0.1))
    cube("m_zocf", (0, -8.45, 1.12), (6, 0.04, 0.03), _mat("m_zoc", (250, 246, 238), 0.7, 0.1))
    for i in range(9):
        for k in range(9):
            sphere(f"lunar{i}{k}", (-3.2 + 0.8 * i + 0.4 * (k % 2), -8.5, 1.55 + 0.62 * k), (0.085, 0.012, 0.085), _mat(f"lunar{(i + k) % 3}", ((255, 246, 226), (250, 168, 130), (150, 200, 214))[(i + k) % 3], 0.9, 0.0), None, seg=20, rings=8)
    for j, (x, z) in enumerate(((0.0, 3.55),)):                      # móvil de balones colgando
        _cilindro(f"mov{j}", (x, -7.2, z), (x, -7.2, z + 2.5), 0.012, _mat("m_zoc", (250, 246, 238), 0.7, 0.1), verts=10)
        for i in range(4):
            a = i * math.pi / 2 + 0.5
            q = Vector((x + 0.42 * math.cos(a), -7.2 + 0.42 * math.sin(a), z))
            limb(f"mov_b{i}", (x, -7.2, z), tuple(q), 0.012, _mat("cuna_b", (252, 250, 244), 0.5, 0.3), None)
            _cilindro(f"mov_h{i}", tuple(q), tuple(q - Vector((0, 0, 0.3 + 0.06 * (i % 2)))), 0.005, _mat("m_zoc", (250, 246, 238), 0.7, 0.1), verts=8)
            b = balon((0, 0, 0), 0.11)
            b.location = q - Vector((0, 0, 0.4 + 0.06 * (i % 2)))
    _area((1.9, -1.6, 4.4), 190, 2.6, (1.0, 0.94, 0.86), rot=(math.radians(50), 0, math.pi - 0.35))
    _area((-2.6, -2.2, 3.2), 80, 2.2, (0.84, 0.9, 1.0), rot=(math.radians(58), 0, math.pi + 0.7))


def mano():
    """Mano-cursor blanca con el índice estirado (se usa boca abajo). La punta del dedo está en el origen."""
    g = pivot("mano", (0, 0, 0))
    m = _mat("guante", (252, 252, 255), 0.45, 0.3)
    limb("mano_i", (0, 0, -0.06), (0, 0, -0.4), 0.062, m, g)
    sphere("mano_p", (-0.1, 0, -0.52), (0.2, 0.1, 0.2), m, g, seg=32, rings=20)
    for i in range(3):
        limb(f"mano_d{i}", (-0.12 - 0.095 * i, 0.05, -0.36 - 0.025 * i), (-0.12 - 0.095 * i, 0.07, -0.5), 0.056, m, g)
    limb("mano_g", (0.07, 0.02, -0.56), (0.19, 0.03, -0.42), 0.055, m, g)
    _cilindro("mano_u", (-0.1, 0, -0.82), (-0.1, 0, -0.68), 0.15, _mat("puno_m", (60, 70, 110), 0.5, 0.3), g, verts=32)
    return g


def _cunas(dur, claves_mano, gritos=False):
    """Las dos cunas con sus bebés; la mano va por `claves_mano` [(fotograma, x, z)]."""
    n = F(dur)
    a, b = bebe("messi"), bebe("cr7")
    k = a.root.scale.x
    for i, (p, x) in enumerate(((a, XC), (b, -XC))):
        for j, f in enumerate(range(1, n + 10, 6)):                  # botes en el colchón
            z = 0.47 + (0.1 if (j + i) % 2 else 0.0)
            p.place((x, Y, z), math.pi, f)
        p.expresion(1, "feliz")
    m = mano()
    for f, x, z in claves_mano:
        key(m, f, location=(x, Y + 0.25, z), rotation_euler=(0.3, math.pi + 0.2, 0))
    cuna(XC, Y, (70, 140, 214), "MESSI")
    cuna(-XC, Y, (206, 40, 50), "CRISTIANO")
    return n, a, b, k


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Cada bebé hace lo suyo cuando lo nombran: uno pide el balón con calma, el otro saca músculo y grita."""
    t = T["gancho"]
    fm, fc = F(t["messi"]), F(t["cristiano"])
    n, a, b, k = _cunas(dur, ((1, 0.0, 1.98), (F(t["naces"]), 0.0, 2.05), (fm - 4, 0.0, 2.05), (fm + 3, XC, 1.98), (fc - 3, XC, 2.05), (fc + 4, -XC, 1.98), (F(dur) + 2, -XC, 2.05)))
    for p, s in ((a, -1), (b, 1)):
        p.cabeza(1, 0.35 * -s, 0.0)
        p.pose(1, shoulders=((-0.9, 0.2), (-0.9, -0.2)), elbows=(-0.8, -0.8))
    a.pose(fm - 5, shoulders=((-0.9, 0.2), (-0.9, -0.2)), elbows=(-0.8, -0.8))
    a.pose(fm + 1, shoulders=((-0.3, 2.5), (-0.9, -0.2)), elbows=(-0.2, -0.8))
    for i, f in enumerate(range(fm + 4, n + 6, 4)):                 # saluda
        a.pose(f, shoulders=((-0.3, 2.5 + 0.3 * (-1) ** i), (-0.9, -0.2)), elbows=(-0.2, -0.8))
    a.cabeza(fm, 0.0, 0.0)
    b.pose(fc - 5, shoulders=((-0.9, 0.2), (-0.9, -0.2)), elbows=(-0.8, -0.8))
    b.pose(fc + 2, shoulders=((0.0, 1.55), (0.0, -1.55)), elbows=(-2.2, -2.2))
    b.pose(n + 2, shoulders=((0.0, 1.62), (0.0, -1.62)), elbows=(-2.35, -2.35))
    b.cabeza(fc, 0.0, 0.0)
    b.expresion(fc, "grito")
    maternidad()
    _planos(sc, [(28, [(1, (0.0, -1.55, 1.7), (0.0, Y, 1.45)), (n, (0.0, -1.95, 1.65), (0.0, Y, 1.4))])])


def s_crecer(sc, dur):
    """Tres niños junto a la regla: los de los lados pegan el estirón; Messi, en medio, los mira desde abajo."""
    t = T["crecer"]
    n = F(dur)
    m = mini_messi()
    fc = F(t["casi"]) - 3
    ys = Y - 0.3
    otros = []
    for i, (x, kit, pelo, col, piel) in enumerate(((0.85, (250, 190, 60), "pinchos", (44, 30, 22), (206, 156, 120)), (-0.85, (90, 180, 120), "rapado", (150, 96, 50), (244, 204, 178)))):
        p = Personaje(f"amigo{i}", kit=kit, num="", pelo=pelo, pelo_col=col, piel=piel, ojos=(60, 60, 50), pantalon=(50, 60, 100), medias=(245, 245, 250), ribete=(250, 250, 252)).build()
        _nino(p, 1.06)
        otros.append((p, x))
    for i, (p, x) in enumerate(otros):
        e = p.root.scale.copy()
        de_pie(p, (x, ys, 0), math.pi)
        p.expresion(1, "feliz")
        p.cabeza(1, 0.0, 0.0)
        for f, s in ((1, 1.0), (fc + 3 * i, 1.0), (fc + 4 + 3 * i, 1.32), (fc + 7 + 3 * i, 1.24), (fc + 12 + 3 * i, 1.72), (fc + 15 + 3 * i, 1.64)):
            key(p.root, f, scale=e * s)
        p.cabeza(fc + 14, 0.45 * (1 if x > 0 else -1), 0.45)
        p.pose(1, shoulders=((0.1, 0.15), (0.1, -0.15)), elbows=(-0.2, -0.2))
    de_pie(m, (0.0, ys + 0.25, 0), math.pi)
    m.expresion(1, "feliz")
    m.pose(1, shoulders=((0.1, 0.15), (0.1, -0.15)), elbows=(-0.2, -0.2))
    m.cabeza(1, 0.0, 0.0)
    m.cabeza(fc + 5, 0.0, 0.0)
    m.expresion(fc + 8, "sorpresa")
    m.cabeza(fc + 10, 0.6, -0.55)
    m.cabeza(fc + 16, -0.6, -0.55)
    m.expresion(F(t["creces"]) + 8, "triste")
    m.cabeza(F(t["creces"]) + 12, 0.0, 0.1)
    # regla de la pared
    for x in (0.0,):
        cube("regla", (x, -8.44, 1.45), (0.2, 0.02, 1.45), _mat("regla", (255, 252, 240), 0.6, 0.2), bevel=0.01)
        for i in range(29):
            z = 0.1 * (i + 1)
            w = 0.12 if (i + 1) % 5 == 0 else 0.06
            cube(f"regla_m{i}", (x + 0.2 - w, -8.415, z), (w, 0.006, 0.009), _mat("regla_t", (40, 60, 120), 0.6, 0.1))
        for i, tx in enumerate(("1 m", "1,50", "2 m", "2,50")):
            placa(f"regla_n{i}", tx, 0.34, 0.14, (x - 0.42, -8.42, 1.0 + 0.5 * i), fondo=(250, 214, 150), tinta=(40, 60, 120))
    maternidad()
    _planos(sc, [(28, [(1, (0.0, -2.3, 1.2), (0.0, Y, 0.95)), (fc, (0.0, -2.2, 1.2), (0.0, Y, 0.95)), (n, (0.0, -1.9, 1.1), (0.0, Y, 1.15))])])


def s_maleta(sc, dur):
    """El niño se va con una maleta más grande que él; su madre, en la puerta, agita el pañuelo."""
    t = T["maleta"]
    n = F(dur)
    c, m = mini_cr7(), mama()
    ya, z0 = -9.7, 0.1
    fv = F(t["vas"])
    # madre, a la izquierda
    de_pie(m, (1.05, ya - 0.35, z0), math.pi - 0.4)
    panuelo(m, "L")
    for i, f in enumerate(range(1, n + 8, 6)):
        m.pose(f, shoulders=((-0.35, 2.45 + 0.35 * (-1) ** i), (-0.9, 0.2)), elbows=(-0.3, -1.7))
    m.expresion(1, "triste")
    m.cabeza(1, 0.35, 0.05)
    # él, andando hacia la derecha; se para y mira atrás
    x0, x1, x2 = 0.35, -0.25, -0.85
    c.correr(1, fv - 6, (x0, ya, z0), (x1, ya, z0), -0.58 * math.pi, pasos_s=1.7, amp=0.45)
    c.correr(fv + 10, n + 2, (x1, ya, z0), (x2, ya, z0), -0.58 * math.pi, pasos_s=1.7, amp=0.45)
    c.expresion(1, "triste")
    for f, y_, pi_ in ((1, -0.75, 0.1), (fv - 6, -0.75, 0.1), (fv, -1.5, -0.1), (fv + 6, -1.5, -0.1), (fv + 13, -0.85, 0.15), (n + 2, -0.85, 0.15)):
        c.cabeza(f, y_, pi_)
    g = maleta("maleta", (60, 130, 170), 0.9)
    for f in range(1, n + 3, 1):                                     # la arrastra detrás
        q = c.root.matrix_world.translation
        sc.frame_set(f)
        q = c.root.matrix_world.translation
        key(g, f, location=(q.x + 0.62, ya + 0.24, z0), rotation_euler=(0, -0.36, 0))
    sc.frame_set(1)
    for f in range(1, n + 3, 2):                                     # la mano de atrás, en el asa
        key(c.sh["R"], f, rotation_euler=(0.8, -0.12, 0))
        key(c.el["R"], f, rotation_euler=(-0.05, 0, 0))
    calle()
    for q in sc.world.node_tree.nodes:                               # menos sol: el vestido y la acera se quemaban
        if q.type == "BACKGROUND":
            q.inputs[1].default_value *= 0.55
    _planos(sc, [(28, [(1, (0.35, -5.6, 1.45), (0.3, ya, 1.05)), (fv, (0.2, -5.5, 1.4), (0.15, ya, 1.0)), (n, (-0.05, -5.7, 1.4), (-0.02, ya, 1.0))])])


def s_copa(sc, dur):
    """Delante de los ocho balones, Messi levanta la copa; confeti."""
    t = T["copa"]
    n = F(dur)
    m = _alto(MESSI("messi"), 1.7)
    k = m.root.scale.x
    fm = F(t["mundial"])
    de_pie(m, (0, -5.6, 0), math.pi)
    m.expresion(1, "feliz")
    m.pose(1, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    fo = F(t["ocho"])
    m.cabeza(1, 0.0, 0.0)
    m.cabeza(fo, 0.7, -0.2)
    m.cabeza(fo + 12, -0.7, -0.2)
    m.cabeza(fm - 2, 0.0, 0.0)
    m.pose(fm - 8, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    m.pose(fm - 2, shoulders=((-0.9, -0.2), (-0.9, 0.2)), elbows=(-1.3, -1.3), knees=(0.4, 0.4), hips=(-0.2, -0.2), pelvis_z=-0.05)
    m.pose(fm + 4, shoulders=((0.25, 0.75), (-2.75, 0.6)), elbows=(-1.5, -0.05))
    m.pose(n + 2, shoulders=((0.25, 0.75), (-2.75, 0.5)), elbows=(-1.5, -0.05))
    m.expresion(fm, "grito")
    c = copa_mundo("copa", (0, 0, 0), 1.0)
    c.parent, c.rotation_euler = m.el["R"], (math.pi, 0, 0)          # en el puño, hacia arriba con el brazo en alto
    for f, e in ((1, 0.001), (fm - 5, 0.001), (fm + 1, 1.5), (fm + 4, 1.35)):
        key(c, f, location=(0, -0.02, -0.4), scale=(e,) * 3)
    bs = sala(faltan=())
    for i in range(8):                                               # saltan uno a uno
        b = bs[i]
        q, f0 = b.location.copy(), fo + 2 * i
        for f, z in ((1, 0), (f0, 0), (f0 + 3, 0.13), (f0 + 6, 0)):
            key(b, f, location=q + Vector((0, 0, z)))
    confeti_desde((0, -5.4, 3.4), 1.6, 1.6, 110, fm, n + 20, 3)
    _planos(sc, [(28, [(1, (0.0, -1.2, 1.8), (0.0, -5.6, 1.75)), (fm - 6, (0.0, -1.5, 1.75), (0.0, -5.6, 1.7)), (n, (0.0, -1.1, 1.75), (0.0, -5.6, 1.82))])])


def montana(cima, base=1.55, n=420):
    """Montón de balones con la misma malla; la punta queda a la altura `cima`."""
    b0 = balon((0, 0, 0), 0.17)
    b0.name = "bal0"
    b0.location = (0, Y, cima - 0.17)
    rng = random.Random(12)
    k = 1
    z = 0.17
    while z < cima - 0.3:
        r = base * (1 - (z - 0.17) / (cima - 0.1)) + 0.1
        m = max(1, int(2 * math.pi * r / 0.33))
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / m
            o = bpy.data.objects.new(f"bal{k}_{i}", b0.data)
            bpy.context.collection.objects.link(o)
            o.location = (r * math.cos(a) + rng.uniform(-0.03, 0.03), Y + r * math.sin(a), z + rng.uniform(-0.03, 0.03))
            o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        k += 1
        z += 0.235
    return b0


def s_goles(sc, dur):
    """Llueven balones, la montaña crece y Cristiano cae clavado en lo alto."""
    t = T["goles"]
    n = F(dur)
    c = _alto(CR7("cr7"), 1.87)
    cima = 1.9
    fg = F(t["goles"])
    f1 = max(fg + 13, F(t["nadie"]) - 3)
    f0 = f1 - 14
    q0, q1 = (1.15, Y + 1.9, 0), (0.0, Y, cima)
    c.place(q0, -0.75 * math.pi, 1)
    c.pose(1, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    c.pose(f0 - 8, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    c.expresion(1, "picaro")
    c.cabeza(1, 0.0, 0.0)
    siu(c, f0, f1, q0, q1, 0.95, vueltas=1, yaw0=-0.75 * math.pi)
    b0 = montana(cima)
    g = [o for o in bpy.data.objects if o.name.startswith("bal")]
    rng = random.Random(4)
    for o in g:                                                      # la montaña se levanta de abajo arriba
        q = o.location.copy()
        fz = 2 + int((f0 - 6) * min(1.0, q.z / cima)) + rng.randrange(3)
        for f, dz in ((1, 7.0), (max(2, fz - 7), 7.0), (fz, 0.0), (fz + 2, 0.08), (fz + 4, 0.0)):
            key(o, f, location=q + Vector((0, 0, dz)))
    for i in range(26):                                              # los que siguen cayendo
        o = bpy.data.objects.new(f"llu{i}", b0.data)
        bpy.context.collection.objects.link(o)
        x, y = rng.uniform(-2.4, 2.4), Y + rng.uniform(-2.6, 0.4)
        f = 1 + rng.randrange(n)
        for df, z in ((0, 7.5), (13, 0.17), (18, 0.9), (23, 0.17)):
            key(o, f + df, location=(x, y, z), rotation_euler=(0.4 * df, 0.2 * df, 0))
        key(o, 1, location=(x, y, 7.5))
    polvo((0, Y + 0.1, cima - 0.05), f1, 10, 0.8, 6)
    campo(brazos=1.9)
    _planos(sc, [(28, [(1, (0.35, 0.1, 1.7), (0.2, Y, 1.5)), (f0, (0.3, 0.0, 1.9), (0.1, Y, 1.7)), (f1, (0.0, -0.5, 2.6), (0.0, Y, 2.35)), (n, (0.0, -0.8, 2.6), (0.0, Y, 2.35))])])
    temblor(sc.camera, f1, 8, 0.05)


def s_cierre(sc, dur):
    """Los dos piden que los elijas; la mano va de uno a otro y no se decide."""
    t = T["cierre"]
    fu, fd, fv = F(t["uno"]), F(t["dos"]), F(t["vale"])
    n, a, b, k = _cunas(dur, ((1, XC, 1.98), (fu, -XC, 1.98), (fd, XC, 1.98), (fv, -XC, 1.98), (fv + 8, 0.0, 1.98), (F(dur) + 2, 0.0, 1.98)))
    for p, d in ((a, 0), (b, 3)):
        for i, f in enumerate(range(1 + d, n + 8, 6)):               # brazos arriba: ¡a mí!
            u = 0.3 * (-1) ** i
            p.pose(f, shoulders=((-0.4, 2.45 + u), (-0.4, -2.45 - u)), elbows=(-0.3, -0.3))
        p.expresion(1, "grito")
    a.cabeza(1, 0.0, 0.0)
    b.cabeza(1, 0.0, 0.0)
    a.cabeza(fv, 0.0, 0.0)
    b.cabeza(fv, 0.0, 0.0)
    a.cabeza(fv + 7, 0.7, 0.0)                                       # se miran, enfadados
    b.cabeza(fv + 7, -0.7, 0.0)
    a.expresion(fv + 5, "enfadado")
    b.expresion(fv + 5, "enfadado")
    maternidad()
    _planos(sc, [(28, [(1, (0.0, -1.7, 1.95), (0.0, Y, 1.8)), (n, (0.0, -1.55, 1.95), (0.0, Y, 1.82))])])


ESCENAS = {"gancho": s_gancho, "crecer": s_crecer, "maleta": s_maleta, "copa": s_copa, "goles": s_goles, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("ELIGE", "amarillo", T["gancho"]["elige"], None)],
    "crecer": [("MESSI, 11 AÑOS", "blanco", T["crecer"]["once"] - 0.4, None)],
    "maleta": [("CRISTIANO, 12 AÑOS", "blanco", T["maleta"]["doce"] - 0.4, None)],
    "copa": [("8 BALONES DE ORO", "amarillo", T["copa"]["ocho"], T["copa"]["mundial"] - 0.2), ("+ 1 MUNDIAL", "amarillo", T["copa"]["mundial"], None)],
    "goles": [("Nº 1 EN GOLES", "amarillo", T["goles"]["goles"], None)],
    "cierre": [("¿MESSI O CRISTIANO?", "amarillo", T["cierre"]["uno"], None)],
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
