"""«Si Messi, Cristiano y Neymar fueran los Reyes Magos» (vídeo 158, para el 5 de enero).

Humor (no es un dato): los tres como Reyes Magos en camello por el desierto, de noche, siguiendo una estrella con forma
de balón. Datos que sí se dicen (comprobados el 22-dic-2026): Messi tiene 8 Balones de Oro (el de 2026 fue para Kane);
Cristiano ganó 5 Champions.

Escenas: gancho (los tres con corona y capa sobre camellos; la estrella-balón brilla), messi (saca un balón dorado del
saco y se le caen más: «8»), cristiano (aparta una copa genérica y señala el suelo: «100» abdominales), neymar (se cae
del camello y rueda por la arena; el camello lo mira) y cierre (los tres alargan la mano hacia una carta).

Caricaturas (parodia), camisetas genéricas sin escudos ni logos.
Tiempos de la voz Orus (Whisper + 0,15 s), 23-dic-2026.
Uso: igual que video_mano.py. Guion y voz: guiones/158_reyes_magos.yaml."""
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

OUT = "/tmp"
ARENA, ARENA_O, CAMELLO, CAMELLO_O = (222, 186, 128), (196, 156, 98), (184, 136, 84), (150, 106, 62)
CAPAS = {"messi": (120, 30, 140), "cr7": (170, 20, 36), "ney": (20, 90, 170)}
NOCHE = (10, 16, 48)

if bpy is not None:
    from . import video_mano as vmn
    from .core import key
    from .famosos import MESSI, CR7, NEYMAR
    from .pulido import finalizar
    from .video_iberia import numero, oro_m, _mat, corona
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, oculto
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, mirar_a


def _set_out(o):
    global OUT
    OUT = o
    vmn._set_out(o)


# ------------------------------------------------------------------ decorado
def desierto():
    """Arena, dunas y cielo de noche con estrellas pequeñas."""
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    s = bpy.context.active_object
    s.name = "arena"
    s.data.materials.append(_mat("arena_m", ARENA, 0.9, 0.0))
    rng = random.Random(158)
    for k in range(9):
        x, y = rng.uniform(-30, 30), rng.uniform(-60, -18)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(x, y, -0.2), segments=32, ring_count=16)
        d = bpy.context.active_object
        d.name = f"duna{k}"
        d.scale = (rng.uniform(6, 12), rng.uniform(4, 8), rng.uniform(1.2, 2.6))
        d.data.materials.append(_mat("duna_m", ARENA_O, 0.9, 0.0))
        bpy.ops.object.shade_smooth()
    w = bpy.data.worlds.new("noche")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*[(c / 255) ** 2.2 for c in NOCHE], 1)
    bg.inputs["Strength"].default_value = 0.6
    bpy.context.scene.world = w
    est = _mat("estrellita", (255, 255, 240), 0.5, 0.0)
    b = est.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1, 1, 0.95, 1)
    b.inputs["Emission Strength"].default_value = 6.0
    for k in range(60):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, segments=8, ring_count=4,
                                             location=(rng.uniform(-40, 40), rng.uniform(-70, -40), rng.uniform(6, 30)))
        e = bpy.context.active_object
        e.name = f"estrellita{k}"
        e.data.materials.append(est)
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))
    lu = bpy.context.active_object
    lu.name = "luna"
    lu.data.energy = 2.2
    lu.data.color = (0.75, 0.82, 1.0)
    lu.rotation_euler = (0.7, 0.2, 0.4)


def estrella_balon(loc, s=1.0):
    """La estrella de Oriente: un balón dorado que brilla, con cuatro destellos."""
    bpy.ops.object.empty_add(location=loc)
    root = bpy.context.active_object
    root.name = "estrella_balon"
    m = _mat("estrella_oro", (255, 214, 90), 0.3, 0.2)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.8, 0.3, 1)
    b.inputs["Emission Strength"].default_value = 4.0
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.6 * s, subdivisions=2, location=loc)
    o = bpy.context.active_object
    o.name = "estrella_bola"
    o.data.materials.append(m)
    o.parent = root
    o.matrix_parent_inverse = root.matrix_world.inverted()
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        bpy.ops.mesh.primitive_cone_add(radius1=0.18 * s, radius2=0, depth=1.6 * s,
                                        location=(loc[0] + 1.0 * s * math.cos(a), loc[1], loc[2] + 1.0 * s * math.sin(a)),
                                        rotation=(0, math.pi / 2 - a, 0))
        r = bpy.context.active_object
        r.name = f"destello{k}"
        r.data.materials.append(m)
        r.parent = root
        r.matrix_parent_inverse = root.matrix_world.inverted()
    return root


def camello(n, loc, yaw=0.0):
    """Camello de juguete con primitivas (cuerpo, joroba, cuello, cabeza y cuatro patas). Mira a -y como los
    personajes. Devuelve (raíz, cabeza) y la altura de la silla."""
    bpy.ops.object.empty_add(location=(0, 0, 0))
    root = bpy.context.active_object
    root.name = n
    m, mo = _mat(n + "_m", CAMELLO, 0.7, 0.1), _mat(n + "_mo", CAMELLO_O, 0.7, 0.1)

    def bola(nm, c, esc, mat=m):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=c, segments=24, ring_count=12)
        o = bpy.context.active_object
        o.name = f"{n}_{nm}"
        o.scale = esc
        o.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        o.parent = root
        return o

    def palo(nm, a, b, r, mat=m):
        a, b = Vector(a), Vector(b)
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, vertices=12)
        o = bpy.context.active_object
        o.name = f"{n}_{nm}"
        o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(mat)
        o.parent = root
        return o

    bola("cuerpo", (0, 0, 1.3), (0.45, 0.85, 0.42))
    bola("joroba", (0, 0.1, 1.72), (0.32, 0.38, 0.3), mo)
    palo("cuello", (0, -0.7, 1.35), (0, -1.05, 2.0), 0.13)
    cab = bola("cabeza", (0, -1.2, 2.05), (0.17, 0.3, 0.16))
    bola("oreja_l", (0.12, -1.08, 2.18), (0.04, 0.03, 0.07), mo).parent = cab
    bola("oreja_r", (-0.12, -1.08, 2.18), (0.04, 0.03, 0.07), mo).parent = cab
    ojo = _mat(n + "_ojo", (20, 16, 14), 0.3, 0.6)
    for sx in (1, -1):
        o = bola(f"ojo{sx}", (0.13 * sx, -1.28, 2.12), (0.035, 0.035, 0.035), ojo)
        o.parent = cab
    patas = []
    for sx, sy in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
        patas.append(palo(f"pata{sx}{sy}", (0.25 * sx, 0.5 * sy, 1.1), (0.25 * sx, 0.5 * sy, 0.0), 0.07))
    root.location = Vector(loc)
    root.rotation_euler = (0, 0, yaw)
    return root, cab, patas, 1.62


def andar_camello(root, patas, f0, f1, loc0, loc1, yaw, paso=8):
    key(root, f0, location=Vector(loc0), rotation_euler=(0, 0, yaw))
    key(root, f1, location=Vector(loc1), rotation_euler=(0, 0, yaw))
    for i, p in enumerate(patas):
        fase = 0 if i in (0, 3) else paso // 2
        for f in range(f0, f1 + 1, paso):
            key(p, f + fase, rotation_euler=(0.25, 0, 0))
            key(p, f + fase + paso // 2, rotation_euler=(-0.25, 0, 0))


def rey(quien, n=None):
    """Crack con corona sobre la cabeza y capa a la espalda (las dos colgadas del cuello: siguen la animación)."""
    f = {"messi": MESSI, "cr7": CR7, "ney": NEYMAR}[quien]
    p = f(n or quien)
    co = corona(f"{p.root.name}_corona", (0, 0, 0), 1.45)
    co.parent = p.neck
    co.location = (0, 0, 0.62)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    ca = bpy.context.active_object
    ca.name = f"{p.root.name}_capa"
    ca.scale = (0.62, 0.03, 0.95)
    ca.data.materials.append(_mat(f"capa_{quien}", CAPAS[quien], 0.6, 0.2))
    ca.parent = p.neck
    ca.location = (0, 0.3, -0.5)
    ca.rotation_euler = (-0.12, 0, 0)
    alto = {"messi": 1.70, "cr7": 1.87, "ney": 1.75}[quien]
    return _alto(p, alto)


def montar(p, cam_root, silla, f=1):
    """Sienta al rey en la silla del camello (hijo del camello: anda con él)."""
    p.root.parent = cam_root
    p.root.location = (0, 0.1, silla - 0.55)
    p.root.rotation_euler = (0, 0, 0)
    p.pose(f, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=((-0.6, 0.25), (-0.6, -0.25)), elbows=(-0.9, -0.9))


def planos(sc, tomas, temblores=()):
    return vmn.planos(sc, tomas, temblores)


# ------------------------------------------------------------------ escenas
REYES = (("messi", 0.0), ("cr7", 1.9), ("ney", -1.9))


def s_gancho(sc, dur):
    """Fotograma 0: los tres en camello avanzando hacia cámara, la estrella-balón brilla arriba; cortes a cada uno."""
    desierto()
    est = estrella_balon((0.0, -30.0, 9.0), 1.3)
    for f in range(1, F(dur) + 2, 6):
        key(est, f, rotation_euler=(0, 0.25 * math.sin(f / 9), f / 40))
    gente = {}
    for i, (q, x) in enumerate(REYES):
        cr, cab, patas, silla = camello(f"camello_{q}", (x, -9.0 - abs(x) * 0.5, 0), math.pi)
        andar_camello(cr, patas, 1, F(dur) + 2, (x, -10.0 - abs(x) * 0.5, 0), (x, -6.5 - abs(x) * 0.5, 0), math.pi)
        p = rey(q)
        montar(p, cr, silla)
        p.expresion(1, "picaro")
        p.expresion(F(0.8) + 4 * i, "feliz")
        gente[q] = (p, cr)
    planos(sc, [(30, [(1, (0.0, -2.6, 3.0), (0.0, -8.6, 2.5)), (F(0.67), (0.0, -3.0, 3.0), (0.0, -8.6, 2.5))]),
                (40, [(F(0.67) + 1, (1.3, -3.2, 2.8), (1.9, -7.6, 2.6)), (F(1.27), (1.2, -3.4, 2.8), (1.9, -7.4, 2.6))]),
                (40, [(F(1.27) + 1, (-1.3, -3.2, 2.8), (-1.9, -7.4, 2.6)), (F(dur), (-1.2, -3.4, 2.8), (-1.9, -7.2, 2.6))])])


def s_messi(sc, dur):
    """«Messi te trae un Balón de Oro» (0,6): saca uno del saco; «le sobran» (1,8): caen más; «ocho» (2,7): «8»."""
    desierto()
    p = rey("messi", "messi_r")
    lc = Vector((0.0, -6.0, 0))
    p.place(tuple(lc), mirar_a(lc, (0.0, 0.0)), 1)
    p.reposo(1)
    p.expresion(1, "picaro")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(0.75, -6.0, 0.42), segments=24, ring_count=12)
    saco = bpy.context.active_object
    saco.name = "saco"
    saco.scale = (1, 1, 1.15)
    saco.data.materials.append(_mat("saco_m", (150, 30, 40), 0.8, 0.0))
    oro = _mat("balon_oro", (255, 200, 60), 0.25, 0.6)
    bo = oro.node_tree.nodes["Principled BSDF"]
    bo.inputs["Emission Color"].default_value = (1.0, 0.75, 0.25, 1)
    bo.inputs["Emission Strength"].default_value = 0.6
    f_saca, f_caen, f_ocho = F(0.87), F(1.79), F(2.41)
    p.pose(f_saca, shoulders=((-0.9, 0.7), (-0.4, -0.2)), elbows=(-0.6, -0.3))
    p.pose(f_saca + 8, shoulders=((-2.2, 0.4), (-0.4, -0.2)), elbows=(-0.3, -0.3))
    p.expresion(f_saca + 8, "feliz")
    rng = random.Random(8)
    for k in range(8):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(0, 0, 0), segments=20, ring_count=10)
        b = bpy.context.active_object
        b.name = f"balon_oro{k}"
        b.data.materials.append(oro)
        bpy.ops.object.shade_smooth()
        f0 = f_saca if k == 0 else f_caen + 3 * k
        start = Vector((0.75, -6.0, 0.9))
        top = Vector((0.75 - 0.2 * k * (k % 2 * 2 - 1) * 0.3, -5.9, 1.9 + 0.1 * k)) if k == 0 else \
            Vector((rng.uniform(0.2, 1.4), rng.uniform(-6.3, -5.6), rng.uniform(1.4, 2.0)))
        end = Vector((rng.uniform(-0.2, 1.6), rng.uniform(-6.4, -5.4), 0.16))
        oculto(b, f0)
        key(b, f0, location=start)
        key(b, f0 + 8, location=top)
        if k:
            key(b, f0 + 18, location=end)
    n = numero("ocho", "8", (-0.8, -6.3, 2.0), 0.8, oro_m())
    aparecer(n, f_ocho)
    p.expresion(f_ocho, "grito")
    vida(p, dur, 1581)
    planos(sc, [(30, [(1, (0.0, -2.4, 1.7), (0.2, -6.0, 1.5)), (f_caen - 1, (0.1, -2.6, 1.7), (0.3, -6.0, 1.5))]),
                (30, [(f_caen, (1.2, -3.0, 1.3), (0.35, -6.0, 1.15)), (f_ocho - 1, (1.1, -3.2, 1.3), (0.35, -6.0, 1.15))]),
                (28, [(f_ocho, (-0.3, -2.4, 1.9), (-0.2, -6.0, 1.7)), (F(dur), (-0.3, -2.6, 1.9), (-0.2, -6.0, 1.7))])])


def s_cristiano(sc, dur):
    """«Te trae una Champions» (0,5): copa genérica en la mano; «pero antes» (1,8): la aparta y señala el suelo;
    «cien abdominales» (2,6): «100»."""
    desierto()
    p = rey("cr7", "cr7_r")
    lc = Vector((0.0, -6.0, 0))
    y = mirar_a(lc, (0.0, 0.0))
    p.place(tuple(lc), y, 1)
    p.reposo(1)
    p.expresion(1, "picaro")
    copa = copa_mundo("copa", (0.5, -5.7, 1.0), 1.0)
    f_copa, f_aparta, f_cien = F(1.15), F(2.05), F(2.39)
    aparecer(copa, f_copa, 1.0)
    p.pose(f_copa, shoulders=((-0.9, 0.0), (-0.3, -0.2)), elbows=(-1.2, -0.3))
    key(copa, f_aparta, location=Vector((0.5, -5.7, 1.0)), rotation_euler=(0, 0, 0))
    key(copa, f_aparta + 10, location=Vector((1.6, -5.9, 0.3)), rotation_euler=(0, -0.5, 0))
    p.pose(f_aparta + 2, shoulders=((-0.3, 0.2), (-1.2, -0.3)), elbows=(-0.2, -0.2), lean=0.15)
    p.expresion(f_aparta, "picaro")
    n = numero("cien", "100", (0.0, -6.4, 2.55), 0.6, oro_m())
    aparecer(n, f_cien)
    p.expresion(f_cien, "grito")
    vida(p, dur, 1582)
    planos(sc, [(28, [(1, (0.4, -2.6, 1.7), (0.3, -6.0, 1.55)), (f_aparta - 1, (0.4, -2.8, 1.7), (0.3, -6.0, 1.55))]),
                (24, [(f_aparta, (-0.6, -2.4, 1.0), (0.1, -6.0, 1.45)), (f_cien - 1, (-0.6, -2.6, 1.0), (0.1, -6.0, 1.45))]),
                (26, [(f_cien, (0.0, -2.0, 1.9), (0.0, -6.0, 1.9)), (F(dur), (0.0, -2.2, 1.95), (0.0, -6.0, 1.9))])])


def s_neymar(sc, dur):
    """«Y Neymar...» (0,15): en el camello; «se ha caído» (1,3): resbala y rueda por la arena; el camello lo mira."""
    desierto()
    cr, cab, patas, silla = camello("camello_ney", (0.0, -6.5, 0), math.pi * 0.5)
    p = rey("ney", "ney_r")
    f_cae = F(1.17)
    montar(p, cr, silla)
    p.expresion(1, "feliz")
    # se suelta del camello en f_cae: deja de ser hijo y rueda por la arena
    p2 = rey("ney", "ney_suelo")
    bpy.data.objects["ney_suelo_capa"].hide_render = True       # rodando, la capa taparía el plano
    oculto(p2.root, f_cae)
    key(p.root, f_cae - 1, scale=tuple(p.root.scale))
    key(p.root, f_cae, scale=(0.001, 0.001, 0.001))
    s = p2.root.scale[0]
    a = Vector((0.0, -6.5, silla - 0.3))
    b = Vector((1.6, -6.2, 0.35))
    p2.root.location = a
    key(p2.root, f_cae, location=a, rotation_euler=(0, 0, 0), scale=(s, s, s))
    key(p2.root, f_cae + 10, location=b, rotation_euler=(0, 1.6, 0.3))
    key(p2.root, f_cae + 22, location=b + Vector((0.9, 0.1, -0.1)), rotation_euler=(0, 1.57 + 2 * math.pi, 0.3))
    p2.pose(f_cae, hips=(-0.8, 0.4), knees=(0.8, 0.6), shoulders=((-2.4, 0.8), (-2.4, -0.8)), elbows=(-0.2, -0.2))
    p2.expresion(f_cae, "sorpresa")
    p2.expresion(f_cae + 22, "triste")
    key(cab, 1, rotation_euler=(0, 0, 0))
    key(cab, f_cae + 14, rotation_euler=(0.3, 0, -0.5))
    vida(p2, dur, 1583)
    planos(sc, [(30, [(1, (2.4, -2.0, 2.4), (0.0, -6.5, 2.0)), (f_cae - 1, (2.2, -2.3, 2.4), (0.0, -6.5, 2.0))]),
                (26, [(f_cae, (5.0, -1.6, 1.6), (1.4, -6.3, 0.9)), (F(dur), (5.2, -1.9, 1.6), (1.8, -6.3, 0.8))])])


def s_cierre(sc, dur):
    """Los tres alargan la mano hacia una carta en primer plano; «¿a cuál le escribes la carta?»."""
    desierto()
    for i, (q, x) in enumerate(REYES):
        p = rey(q, q + "_c")
        l = Vector((x * 0.42, -6.0 - 0.2 * abs(x), 0))
        p.place(tuple(l), mirar_a(l, (0.0, 0.0)), 1)
        p.reposo(1)
        p.expresion(1, "picaro")
        p.pose(F(0.4) + 3 * i, shoulders=((-1.6, 0.1), (-0.2, -0.1)), elbows=(-0.1, -0.2), lean=0.2)
        p.expresion(F(0.4) + 3 * i, "feliz")
        vida(p, dur, 1590 + i)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, -4.4, 1.05))
    c = bpy.context.active_object
    c.name = "carta"
    c.scale = (0.5, 0.01, 0.34)
    c.rotation_euler = (0.15, 0, 0.05)
    c.data.materials.append(_mat("carta_m", (250, 246, 232), 0.6, 0.0))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, -4.42, 1.05))
    sello = bpy.context.active_object
    sello.name = "sello"
    sello.scale = (0.09, 0.01, 0.09)
    sello.rotation_euler = (0.15, 0, 0.05)
    sello.data.materials.append(_mat("sello_m", (190, 20, 40), 0.4, 0.2))
    for f in range(1, F(dur) + 2, 6):
        key(c, f, location=(0.0, -4.4, 1.05 + 0.03 * math.sin(f / 7)))
        key(sello, f, location=(0.0, -4.42, 1.05 + 0.03 * math.sin(f / 7)))
    planos(sc, [(30, [(1, (0.0, -1.0, 1.75), (0.0, -6.0, 1.45)), (F(dur), (0.0, -1.3, 1.75), (0.0, -6.0, 1.45))])])


ESCENAS = {"gancho": s_gancho, "messi": s_messi, "cristiano": s_cristiano, "neymar": s_neymar, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("MESSI, CRISTIANO Y NEYMAR", "blanco", 0.15, 2.0), ("LOS REYES MAGOS", "amarillo", 2.07, None)],
    "messi": [("UN BALÓN DE ORO", "amarillo", 0.87, 2.35), ("TIENE 8", "amarillo", 2.41, None)],
    "cristiano": [("UNA CHAMPIONS", "blanco", 1.15, 2.33), ("ANTES: 100 ABDOMINALES", "amarillo", 2.39, None)],
    "neymar": [("NEYMAR...", "blanco", 0.21, 1.12), ("¡SE CAYÓ DEL CAMELLO!", "amarillo", 1.17, None)],
    "cierre": [("¿A QUIÉN LE ESCRIBES?", "amarillo", 0.15, None)],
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
    os.environ["B3D_SIN_HIERBA"] = "1"                  # desierto: sin césped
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
