"""«Todos se ríen de Haaland... menos Mbappé»: cuento de amistad con una piel de plátano.

Escenas: gancho (Haaland se cae y se ríen), menos (Mbappé le da la mano), carretilla (la mochila y el paseo), vuelta (ahora se cae
Mbappé), heroe (Haaland cae del cielo) y cierre (se lo lleva en brazos; el plátano sigue en el césped: enlaza con el gancho).

Historia inventada: no hay lesiones ni datos reales. Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_caida SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_caida --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/181_haaland_se_cae.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(haaland=0.15, cae=0.67, todos=1.23, rien=2.05),
    "menos": dict(todos=0.15, menos=0.71, mbappe=1.05),
    "carretilla": dict(mochila=0.61, hasta=1.47, pasea=1.83, carretilla=2.23),
    "vuelta": dict(mes=0.45, despues=0.61, cae=1.59, mbappe=2.29),
    "heroe": dict(quien=0.25, aparece=0.37),
    "cierre": dict(mandaselo=0.15, amigo=0.95, nunca=1.43, rie=1.97),
}

if bpy is not None:
    from . import fx
    from . import video_goles as vg
    from .core import cube, key, limb, pivot, sphere, srgb
    from .famosos import BELLINGHAM, LAMINE, MBAPPE, VINI
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_cr7portero import campo
    from .video_iberia import _mat, de_pie
    from .video_maldicion import temblor
    from .video_neymar import con_muletas, escayola, muleta
    from .video_penalti import FPS, F, brazos_cruzados, jarras
    from .video_piso import haaland as _haaland
    from .video_siu import polvo
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"vuelta": [(0.0, 0.90, "corto", "vini"), (0.90, 2.02, "base"), (2.02, 9.0, "picado", "mbappe")]}    # el mismo picado que cuando se cae Haaland
Y = -5.4                                 # línea por la que corren
XP = 0.35                                # dónde está el plátano
DER = -0.6 * math.pi                     # de perfil hacia la derecha de la pantalla, algo vuelto a cámara


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes y atrezo
def haaland():
    """Con la piel algo más tostada: al sol del estadio, la suya sale quemada."""
    p = _haaland()
    for m in (p.m_skin, bpy.data.materials["haaland_parpado_m"]):
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(236, 180, 146)[:3], 1)
    return p


def mbappe():
    return _alto(MBAPPE("mbappe"), 1.72)


def banda():
    """Los tres que se ríen, con su sitio: (personaje, x, orientación)."""
    v, l, b = _alto(VINI("vini"), 1.76), _alto(LAMINE("lamine"), 1.76), _alto(BELLINGHAM("belli"), 1.80)
    return [(v, 1.0, math.pi + 0.2), (l, 0.0, math.pi), (b, -1.0, math.pi - 0.2)]


def rie(p, f0, f1, x, y, yaw, i=0):
    """Carcajada: señala con un brazo, la otra mano en la barriga, y se dobla adelante y atrás."""
    for k, f in enumerate(range(f0 + i, f1, 4)):
        up = (k + i) % 2
        izq = i == 2                                     # el de la derecha señala con el brazo de dentro
        se, ba = (-1.25 - 0.12 * up, 0.1), (-0.5, -0.45)
        p.pose(f, shoulders=(se, (ba[0], -ba[1])) if izq else ((ba[0], ba[1]), (se[0], -se[1])), elbows=(-0.15, -1.5) if izq else (-1.5, -0.15), lean=-0.22 if up else 0.2,
               knees=(0.1 + 0.25 * (1 - up),) * 2, hips=(-0.12 * (1 - up),) * 2, pelvis_z=-0.03 * (1 - up))
        p.place((x, y, 0.05 * up), yaw, f)
        p.expresion(f, "grito" if up else "feliz")
        p.cabeza(f, 0.0, -0.25 if up else 0.2)


def callado(p, f, x, y, yaw, expr="sorpresa"):
    p.place((x, y, 0), yaw, f)
    p.pose(f, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.15, -0.15))
    p.expresion(f, expr)
    p.cabeza(f, 0.0, 0.0)


def platano(nombre="platano"):
    """Piel de plátano abierta en el suelo: cuatro tiras y el rabito."""
    g = pivot(nombre, (0, 0, 0))
    am, cl, ma = _mat("platano_m", (252, 208, 40), 0.45, 0.4), _mat("platano_c", (255, 244, 190), 0.6, 0.1), _mat("platano_r", (110, 74, 30), 0.7, 0.0)
    for k in range(4):
        a = 0.5 + k * math.pi / 2
        for j, (r, z, e) in enumerate(((0.05, 0.1, 0.05), (0.11, 0.075, 0.055), (0.17, 0.04, 0.05), (0.225, 0.02, 0.036))):
            for m, dz in ((am, 0.0), (cl, -0.012)):
                o = sphere(f"{nombre}_{k}{j}{m.name[-1]}", (r * math.cos(a), r * math.sin(a), z + dz), (0.055, e, 0.016), m, g, seg=16, rings=10)
                o.rotation_euler = (0, 0.55 + 0.12 * j, a)
    limb(f"{nombre}_t", (0, 0, 0.12), (0.02, 0, 0.24), 0.026, am, g, r2=0.018)
    sphere(f"{nombre}_p", (0.02, 0, 0.245), (0.022,) * 3, ma, g, seg=12, rings=8)
    g.scale = (1.0,) * 3
    return g


def resbala(p, fc, xp, alto=1.15, r=0.32):
    """Desde fc, los pies se le van hacia delante, vuela y cae de espaldas con un rebote. Mira hacia la derecha (DER)."""
    d = Vector((math.sin(DER), -math.cos(DER), 0))
    b = Vector((xp, Y, 0))
    for df, av, z, a in ((0, 0.0, 0.0, 0.0), (3, 0.45, 0.4, 0.7), (6, 0.95, alto * 0.85, 1.3), (9, 1.35, alto, 1.75), (12, 1.6, alto * 0.62, 1.65), (15, 1.75, r, 1.57), (18, 1.82, r + 0.2, 1.5), (21, 1.88, r, 1.57)):
        key(p.root, fc + df, location=b + d * av + Vector((0, 0, z)), rotation_euler=(-a, 0, DER))
    p.pose(fc + 3, hips=(-1.2, -0.6), knees=(0.3, 0.6), shoulders=((-0.5, 2.2), (-0.5, -2.2)), elbows=(-0.3, -0.3), lean=-0.1)
    p.pose(fc + 9, hips=(-0.6, -1.3), knees=(0.7, 0.4), shoulders=((-1.6, 1.4), (-1.6, -1.4)), elbows=(-0.3, -0.3))
    p.pose(fc + 15, hips=(-0.5, -0.8), knees=(0.7, 0.9), shoulders=((-0.2, 1.4), (-0.2, -1.4)), elbows=(-0.2, -0.2))
    p.pose(fc + 21, hips=(-0.15, -0.5), knees=(0.2, 0.9), shoulders=((-0.1, 1.2), (-0.1, -1.2)), elbows=(-0.2, -0.2))
    p.expresion(fc - 1, "feliz")
    p.expresion(fc + 2, "grito")
    p.expresion(fc + 16, "dolor")
    p.cabeza(fc, -0.35, 0.0)
    p.cabeza(fc + 16, -1.05, 0.0)


def caida(p, fc, x0, dur):
    """Entra corriendo por la izquierda, pisa el plátano en fc y resbala; el plátano sale volando."""
    p.correr(1, fc, (x0, Y, 0), (XP, Y, 0), DER, pasos_s=1.9, amp=0.95)
    p.expresion(1, "feliz")
    p.cabeza(1, -0.4, 0.0)
    resbala(p, fc, XP)
    g = platano()
    q = Vector((XP - 0.12, Y + 0.02, 0))
    for f, d, a in ((1, (0, 0, 0), 0), (fc, (0, 0, 0), 0), (fc + 4, (0.25, 0.2, 1.1), 2.5), (fc + 8, (0.4, 0.35, 1.7), 5.0), (fc + 12, (0.5, 0.45, 1.5), 7.5), (fc + 17, (0.55, 0.55, 0.0), 4 * math.pi)):
        key(g, f, location=q + Vector(d), rotation_euler=(0, a, 0.3))


def mochila(nombre, col, s=1.0):
    """Mochila de deporte; la raíz queda en la espalda de quien la lleva."""
    g = pivot(nombre, (0, 0, 0))
    m, o = _mat(nombre + "_m", col, 0.7, 0.1), _mat(nombre + "_o", (40, 44, 60), 0.7, 0.1)
    sphere(nombre + "_c", (0, 0.3, 0.0), (0.36, 0.28, 0.5), m, g, seg=36, rings=24)
    sphere(nombre + "_b", (0, 0.52, -0.14), (0.25, 0.13, 0.22), o, g, seg=28, rings=16)
    _cilindro(nombre + "_r", (-0.36, 0.3, 0.52), (0.36, 0.3, 0.52), 0.1, o, g, verts=24)
    for k in (-1, 1):
        _cilindro(f"{nombre}_t{k}", (0.2 * k, 0.3, 0.52), (0.235 * k, 0.3, 0.52), 0.108, _mat("correa", (240, 200, 60), 0.5, 0.2), g, verts=24)
    g.scale = (s,) * 3
    return g


def carretilla():
    """Carretilla de obra: cubeta, rueda delante y dos varas. La raíz está en el suelo, bajo la cubeta; avanza hacia +y local negativo."""
    g = pivot("carretilla", (0, 0, 0))
    ve, me, go = _mat("cubeta", (60, 150, 90), 0.4, 0.4), _mat("vara", (214, 170, 110), 0.6, 0.1), _mat("goma_c", (36, 38, 44), 0.7, 0.1)
    cube("cu_f", (0, 0.02, 0.42), (0.36, 0.44, 0.03), ve, g, bevel=0.02)
    for s in (-1, 1):
        o = cube(f"cu_l{s}", (0.4 * s, 0.02, 0.56), (0.025, 0.5, 0.15), ve, g, bevel=0.02)
        o.rotation_euler = (0, 0.3 * s, 0)
        limb(f"cu_v{s}", (0.2 * s, -0.75, 0.3), (0.36 * s, 1.25, 0.62), 0.03, me, g)
        limb(f"cu_m{s}", (0.345 * s, 1.08, 0.594), (0.362 * s, 1.27, 0.624), 0.04, go, g)
        limb(f"cu_p{s}", (0.32 * s, 0.42, 0.4), (0.34 * s, 0.5, 0.02), 0.025, me, g)
    o = cube("cu_d", (0, -0.48, 0.56), (0.4, 0.025, 0.16), ve, g, bevel=0.02)
    o.rotation_euler = (0.35, 0, 0)
    o = cube("cu_t", (0, 0.5, 0.54), (0.4, 0.025, 0.13), ve, g, bevel=0.02)
    o.rotation_euler = (-0.3, 0, 0)
    r = pivot("cu_rueda", (0, -0.78, 0.21))
    _cilindro("cu_r", (-0.05, 0, 0), (0.05, 0, 0), 0.21, go, r, verts=32)
    _cilindro("cu_ll", (-0.056, 0, 0), (0.056, 0, 0), 0.12, _mat("llanta", (244, 200, 60), 0.4, 0.3), r, verts=24)
    for k in range(3):
        o = cube(f"cu_ra{k}", (0, -0.78, 0.21), (0.06, 0.11, 0.014), go, r)
        o.rotation_euler = (k * math.pi / 3, 0, 0)
    r.parent = g
    return g, r


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Haaland corre, pisa el plátano, vuela y cae de espaldas; los tres de atrás se parten de risa."""
    t = T["gancho"]
    fc = F(t["cae"]) - 1
    h = haaland()
    caida(h, fc, 1.75, dur)
    fr = fc + 14
    for i, (p, x, a) in enumerate(banda()):
        callado(p, 1, x, Y - 1.75, a, "neutral")
        p.cabeza(1, -0.4, 0.0)
        p.cabeza(fc, 0.0, 0.0)
        callado(p, fc + 6, x, Y - 1.75, a)
        rie(p, fr, F(dur) + 6, x, Y - 1.75, a, i)
    campo()                                               # al final: con el público puesto, crear piezas es muy lento
    cm = _planos(sc, [(28, [(1, (0.25, -1.45, 1.35), (0.15, Y - 0.6, 1.25)), (fc, (0.1, -1.45, 1.35), (0.0, Y - 0.6, 1.25)), (F(dur), (0.0, -1.4, 1.45), (0.0, Y - 0.6, 1.15))])])
    temblor(cm, fc + 15, 7, 0.06, 111)


def sentado_suelo(p, f, x, y, yaw, k, lean=-0.12):
    p.place((x, y, -0.45 * k), yaw, f)
    p.pose(f, hips=(-1.5, -1.35), knees=(0.15, 0.6), shoulders=((0.35, 0.35), (0.35, -0.35)), elbows=(-0.15, -0.15), lean=lean)


def s_menos(sc, dur):
    """Risas; entra Mbappé, los mira con los brazos en jarras (se callan) y le tiende la mano."""
    t = T["menos"]
    fm = F(t["menos"])
    h, m = haaland(), mbappe()
    sentado_suelo(h, 1, 0.62, Y, math.pi - 0.25, 1.14)
    h.expresion(1, "triste")
    h.cabeza(1, 0.15, 0.3)
    g = platano()
    g.location = (1.05, Y + 0.6, 0)
    for i, (p, x, a) in enumerate(banda()):
        rie(p, 1, fm + 4, x * 1.15, Y - 1.9, a, i)
        callado(p, fm + 9 + i, x * 1.15, Y - 1.9, a, "sorpresa")
        p.cabeza(fm + 9 + i, (0.5, 0.35, 0.0)[i], 0.0)
        p.expresion(fm + 18 + i, "triste")
        p.cabeza(fm + 19 + i, 0.0, 0.35)
    x1 = -0.72
    m.correr(1, fm, (-2.6, Y - 0.35, 0), (x1, Y - 0.35, 0), 0.62 * math.pi, pasos_s=1.7, amp=0.8)
    m.expresion(1, "enfadado")
    m.place((x1, Y - 0.35, 0), 0.25 * math.pi, fm + 4)       # se vuelve hacia los tres
    jarras(m, fm + 4)
    m.cabeza(fm + 4, 0.0, 0.0)
    m.place((x1, Y - 0.35, 0), 0.25 * math.pi, fm + 12)
    jarras(m, fm + 12)
    m.place((x1, Y - 0.35, 0), 0.72 * math.pi, fm + 18)
    m.pose(fm + 18, shoulders=((0.1, 0.15), (-1.0, -0.1)), elbows=(-0.2, -0.2), lean=0.15)
    m.pose(F(dur) + 2, shoulders=((0.1, 0.15), (-1.05, -0.1)), elbows=(-0.2, -0.15), lean=0.2)
    m.expresion(fm + 17, "feliz")
    m.cabeza(fm + 18, -0.1, 0.25)
    h.cabeza(fm + 4, -0.5, 0.0)
    h.expresion(fm + 5, "sorpresa")
    h.cabeza(fm + 18, -0.55, -0.1)
    h.expresion(fm + 21, "feliz")
    h.pose(fm + 17, hips=(-1.5, -1.35), knees=(0.15, 0.6), shoulders=((0.35, 0.35), (0.35, -0.35)), elbows=(-0.15, -0.15), lean=-0.12)
    h.pose(fm + 23, hips=(-1.5, -1.35), knees=(0.15, 0.6), shoulders=((0.35, 0.35), (-1.2, -0.75)), elbows=(-0.15, -0.15), lean=-0.02)
    campo()                                               # al final: con el público puesto, crear piezas es muy lento
    _planos(sc, [(28, [(1, (0.1, -1.3, 2.15), (0.0, Y - 0.6, 1.1)), (F(dur), (0.0, -1.55, 2.1), (0.0, Y - 0.6, 1.05))])])


def s_carretilla(sc, dur):
    """Plano 1: Haaland con muletas y Mbappé con una mochila más grande que él. Plano 2: paseo en carretilla."""
    t = T["carretilla"]
    fx = F(t["hasta"]) - 2
    n = F(dur)
    h, m = haaland(), mbappe()
    es = h.root.scale.copy()
    h.root.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    escayola(h, "L")
    h.root.scale = es
    # plano 1: vienen hacia la cámara
    xh, xm = 0.55, -0.55
    mu = [muleta(f"mu{s}", 0, 0) for s in (-1, 1)]
    mo = mochila("mochila", (240, 120, 40), 1.75)
    for i, f in enumerate(list(range(1, fx - 1, 6)) + [fx - 1]):
        y = Y - 1.4 + 1.1 * f / fx
        up = i % 2
        h.place((xh, y, 0.05 * up), math.pi - 0.05, f)
        con_muletas(h, f)
        for s, o in zip((-1, 1), mu):
            key(o, f, location=Vector((xh + 0.52 * s, y + 0.12 + 0.2 * (1 - up), 1.27)), rotation_euler=(-0.12 * (1 - up), 0, math.pi / 2))
        m.place((xm, y - 0.1, 0.0), math.pi + 0.1, f)
        m.pose(f, hips=(-0.45 if up else 0.2, 0.2 if up else -0.45), knees=(0.3, 0.3), shoulders=((-0.55, 0.3), (-0.55, -0.3)), elbows=(-1.6, -1.6), lean=0.28)
        key(mo, f, location=Vector((xm, y - 0.2, 1.22 + 0.03 * up)), rotation_euler=(-0.25, 0.05 if up else -0.05, math.pi))
    h.expresion(1, "feliz")
    h.cabeza(1, -0.45, 0.05)
    h.cabeza(fx - 1, -0.2, 0.0)
    m.expresion(1, "dolor")
    m.expresion(fx - 10, "feliz")
    m.cabeza(1, 0.0, -0.1)
    # plano 2: de izquierda a derecha, tres cuartos
    g, ru = carretilla()
    a = DER
    d = Vector((math.sin(a), -math.cos(a), 0))
    for o in mu + [mo]:
        for c in o.children:
            visible(c, 1, fx)
    for o in list(g.children) + list(ru.children):
        if o.type == "MESH":
            visible(o, fx)
    for f in range(fx, n + 5, 3):
        u = (f - fx) / (n - fx)
        q = Vector((1.35, Y - 0.35, 0)) + d * (1.75 * u)
        bz = 0.035 * abs(math.sin(f * 0.9))
        key(g, f, location=q + Vector((0, 0, bz)), rotation_euler=(0.05, 0, a))
        key(ru, f, rotation_euler=(6 * u, 0, 0))
        h.place(tuple(q - d * 0.12 + Vector((0, 0, bz + 0.47 - 0.47 * 1.14 + 0.02))), a, f)
        h.pose(f, hips=(-1.75, -1.6), knees=(0.25, 0.7), shoulders=((-0.3, 1.35), (-0.3 - 0.3 * math.sin(f), -2.3)), elbows=(-0.3, -0.3), lean=-0.1)
        s = math.sin((f - fx) * 0.75)
        m.place(tuple(q - d * 1.66), a, f)
        m.pose(f, hips=(0.55 * s, -0.55 * s), knees=(0.45 + 0.3 * s, 0.45 - 0.3 * s), shoulders=((-0.75, 0.1), (-0.75, -0.1)), elbows=(-0.25, -0.25), lean=0.14)
    h.expresion(fx, "grito")
    h.expresion(n, "feliz")
    h.cabeza(fx, -0.55, 0.0)
    m.expresion(fx, "feliz")
    m.cabeza(fx, -0.5, 0.0)
    campo()                                               # al final: con el público puesto, crear piezas es muy lento
    cm = _planos(sc, [(28, [(1, (0.0, -1.6, 1.35), (0.0, Y - 0.6, 1.25)), (fx - 1, (0.0, -1.1, 1.35), (0.0, Y, 1.25))]),
                      (28, [(fx, (0.35, -0.95, 1.2), (0.45, Y, 1.1)), (n, (-0.1, -0.95, 1.2), (0.0, Y, 1.1))])])
    temblor(cm, fx, n - fx, 0.012, 112)


def s_vuelta(sc, dur):
    """El mismo plátano: ahora vuela Mbappé y los tres se vuelven a reír."""
    t = T["vuelta"]
    fc = F(t["cae"]) - 2
    m = mbappe()
    caida(m, fc, 4.6, dur)
    for i, (p, x, a) in enumerate(banda()):
        callado(p, 1, x, Y - 1.75, a, "picaro")
        p.cabeza(1, -0.5, 0.0)
        p.cabeza(fc - 3, -0.1, 0.1)
        callado(p, fc + 6, x, Y - 1.75, a)
        rie(p, fc + 14, F(dur) + 6, x, Y - 1.75, a, i)
    campo()                                               # al final: con el público puesto, crear piezas es muy lento
    cm = _planos(sc, [(28, [(1, (0.35, -1.45, 1.35), (0.35, Y - 0.6, 1.25)), (fc, (0.1, -1.45, 1.35), (0.0, Y - 0.6, 1.25)), (F(dur), (0.0, -1.4, 1.45), (0.0, Y - 0.6, 1.15))])])
    temblor(cm, fc + 15, 6, 0.045, 113)


def s_heroe(sc, dur):
    """Tiembla el suelo, cae una sombra: Haaland aterriza detrás de Mbappé y los tres salen por los aires."""
    t = T["heroe"]
    fa = F(t["aparece"]) + 3
    n = F(dur)
    h, m = haaland(), mbappe()
    sentado_suelo(m, 1, 0.72, Y + 0.3, math.pi - 0.2, 0.955)
    m.expresion(1, "triste")
    m.cabeza(1, 0.0, 0.3)
    m.cabeza(fa - 4, 0.0, 0.1)
    m.expresion(fa + 1, "sorpresa")
    m.cabeza(fa + 5, 0.75, -0.2)
    m.expresion(fa + 14, "feliz")
    m.cabeza(fa + 14, 0.65, -0.1)
    for f, z in ((fa, 0.0), (fa + 2, 0.25), (fa + 5, 0.0)):      # bota con el golpe
        m.place((0.72, Y + 0.3, -0.45 * 0.955 + z), math.pi - 0.2, f)
    for i, (p, x, a) in enumerate(banda()):
        x *= 1.05
        yb = Y - 1.5
        rie(p, 1, fa - 8, x, yb, a, i)
        callado(p, fa - 6, x, yb, a)
        p.cabeza(fa - 5, 0.0, -0.55)                      # miran al cielo
        p.place((x, yb, 0), a, fa)
        p.expresion(fa, "grito")
        s = (1, 0.25, -1)[i]
        for df, dx, z, g in ((3, 0.35, 0.9, 0.8), (6, 0.8, 1.9, 1.8), (9, 1.3, 3.0, 2.9), (13, 2.0, 4.6, 4.2)):
            key(p.root, fa + df, location=Vector((x + s * dx, yb - 0.5 * df / 13, z)), rotation_euler=(0.3 * g, -s * g, a))
        p.pose(fa + 4, hips=(-0.8, 0.2), knees=(0.7, 0.9), shoulders=((-0.6, 2.4), (-0.6, -2.4)), elbows=(-0.3, -0.3))
        p.pose(fa + 10, hips=(0.2, -0.9), knees=(0.9, 0.6), shoulders=((-1.0, 1.6), (-1.0, -1.6)), elbows=(-0.3, -0.3))
    yh = Y - 0.75
    for f, z in ((1, 7.0), (fa - 7, 7.0), (fa, 0.0), (n + 2, 0.0)):
        h.place((-0.4, yh, z), math.pi, f)
    h.pose(fa - 6, hips=(-0.3, -0.3), knees=(0.6, 0.6), shoulders=((-0.4, 2.3), (-0.4, -2.3)), elbows=(-0.2, -0.2))
    h.pose(fa, hips=(-0.9, -0.9), knees=(1.5, 1.5), shoulders=((0.3, 1.0), (0.3, -1.0)), elbows=(-0.3, -0.3), lean=0.35, pelvis_z=-0.24)
    h.pose(fa + 5, hips=(-0.8, -0.8), knees=(1.35, 1.35), shoulders=((0.3, 1.0), (0.3, -1.0)), elbows=(-0.3, -0.3), lean=0.3, pelvis_z=-0.2)
    jarras(h, fa + 12)
    jarras(h, n + 2)
    h.expresion(1, "enfadado")
    h.expresion(fa + 14, "picaro")
    h.cabeza(1, 0.0, 0.0)
    h.cabeza(fa + 10, 0.0, 0.0)
    h.cabeza(fa + 16, -0.45, 0.2)
    if fx.activos():                                      # polvo del aterrizaje
        polvo((-0.4, yh + 0.15, 0), fa, 16, 1.7, 9)
    for i in range(0 if fx.activos() else 12):
        a = i * math.pi / 6
        o = sphere(f"polvo{i}", (0, 0, -9), (0.17,) * 3, _mat("polvo_m", (222, 208, 170), 0.95, 0.0), seg=16, rings=10)
        for df, r, e in ((0, 0.35, 0.3), (4, 1.0, 1.0), (9, 1.45, 0.75), (14, 1.7, 0.01)):
            key(o, fa + df, location=Vector((-0.4 + r * math.cos(a), yh + 0.7 * r * math.sin(a), 0.1 + 0.02 * df)), scale=(0.2 * e,) * 3)
        visible(o, fa, fa + 15)
    campo()                                               # al final: con el público puesto, crear piezas es muy lento
    cm = _planos(sc, [(28, [(1, (0.15, -1.5, 1.3), (0.0, Y - 0.6, 1.25)), (fa - 1, (0.1, -1.4, 1.3), (0.0, Y - 0.6, 1.3)), (n, (0.0, -1.6, 1.2), (0.0, Y - 0.6, 1.3))])])
    temblor(cm, fa - 9, 8, 0.02, 114)
    temblor(cm, fa, 10, 0.08, 115)


def s_cierre(sc, dur):
    """Haaland lleva a Mbappé en brazos hacia la cámara y salen corriendo por la derecha; queda el plátano."""
    t = T["cierre"]
    n = F(dur)
    fs = n - 15                                           # echan a correr
    h, m = haaland(), mbappe()
    g = platano()
    g.location = (XP - 0.12, Y + 0.02, 0)
    g.rotation_euler = (0, 0, 0.3)
    y0, y1 = Y - 1.5, Y - 0.75

    def lleva(f, q, yaw, paso, amp):
        s = math.sin(paso)
        z = 0.05 * abs(s)
        h.place((q[0], q[1], z), yaw, f)
        h.pose(f, hips=(amp * s, -amp * s), knees=(0.35 + 0.5 * amp * max(0, s), 0.35 + 0.5 * amp * max(0, -s)), shoulders=((-0.85, 0.12), (-0.85, -0.12)), elbows=(-0.75, -0.75), lean=0.02)
        d = Vector((math.sin(yaw), -math.cos(yaw), 0))    # hacia delante
        lado = Vector((math.cos(yaw), math.sin(yaw), 0)) * -1      # hacia su izquierda (izquierda de la pantalla si mira a cámara)
        base = Vector((q[0], q[1], 0)) + d * 0.63 + lado * 0.62 + Vector((0, 0, 1.02 + z))
        key(m.root, f, location=base, rotation_euler=(-1.3, 0, yaw - math.pi / 2))
    ff = list(range(1, fs + 1, 4))
    if ff[-1] != fs:
        ff.append(fs)
    for f in ff:
        u = (f - 1) / (fs - 1)
        lleva(f, (0.1, y0 + (y1 - y0) * u), math.pi, 2 * math.pi * f / 16, 0.4)
    for f in range(fs + 3, n + 5, 3):
        u = (f - fs) / (n - fs)
        lleva(f, (0.1 - 3.6 * u ** 1.3, y1 + 0.1 * u), math.pi - min(1.0, u * 2.2) * 0.35 * -1 * math.pi * -1, 2 * math.pi * f / 9, 0.8)
    m.pose(1, hips=(-1.1, -0.8), knees=(1.1, 0.8), shoulders=((-0.3, 0.3), (-0.6, -0.5)), elbows=(-0.6, -0.6), lean=0.55)
    for i, f in enumerate(range(5, n + 4, 5)):            # patalea contento y saluda
        k = 0.25 if i % 2 else -0.1
        m.pose(f, hips=(-1.1 - k, -0.9 + k), knees=(0.9 + k, 0.9 - k), shoulders=((-1.6 - k, 0.9), (-0.6, -0.5)), elbows=(-0.4 - k, -0.6), lean=0.55)
    h.expresion(1, "feliz")
    h.cabeza(1, 0.0, 0.0)
    h.expresion(F(t["amigo"]), "picaro")
    h.expresion(fs, "grito")
    m.expresion(1, "feliz")
    m.cabeza(1, 0.95, -0.2)
    m.cabeza(n + 2, 0.95, -0.2)
    m.expresion(fs, "grito")
    campo()                                               # al final: con el público puesto, crear piezas es muy lento
    _planos(sc, [(28, [(1, (0.0, -1.3, 1.45), (0.0, Y - 0.6, 1.35)), (fs, (0.05, -1.25, 1.4), (0.05, Y - 0.6, 1.3)), (n, (0.25, -1.45, 1.35), (0.15, Y - 0.6, 1.25))])])


ESCENAS = {"gancho": s_gancho, "menos": s_menos, "carretilla": s_carretilla, "vuelta": s_vuelta, "heroe": s_heroe, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡ZAS!", "rojo", T["gancho"]["cae"], T["gancho"]["todos"] - 0.1), ("JA JA JA", "amarillo", T["gancho"]["todos"] + 0.1, None)],
    "menos": [("MENOS ÉL", "amarillo", T["menos"]["menos"], None)],
    "carretilla": [("AMIGO DE VERDAD", "blanco", T["carretilla"]["pasea"], None)],
    "vuelta": [("1 MES DESPUÉS", "blanco", 0.1, T["vuelta"]["cae"] - 0.1), ("¡ZAS!", "rojo", T["vuelta"]["cae"], T["vuelta"]["mbappe"])],
    "heroe": [("¿QUIÉN?", "amarillo", T["heroe"]["quien"], T["heroe"]["aparece"] + 0.1)],
    "cierre": [("MÁNDASELO", "amarillo", T["cierre"]["mandaselo"], None)],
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
