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

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(cristiano=0.67, neymar=1.27, son=2.07),
    "messi": dict(balon=0.87, sobran=1.79, tiene=2.41),
    "cristiano": dict(champions=1.15, antes=2.05, cien=2.39),
    "neymar": dict(neymar=0.21, caido=1.17),
}

OUT = "/tmp"
ARENA, ARENA_O, CAMELLO, CAMELLO_O = (222, 186, 128), (196, 156, 98), (184, 136, 84), (150, 106, 62)
CAPAS = {"messi": (120, 30, 140), "cr7": (170, 20, 36), "ney": (20, 90, 170)}
NOCHE = (10, 16, 48)

if bpy is not None:
    from . import decorado as dc
    from . import video_mano as vmn
    from .core import key
    from .escenario import balon
    from .famosos import MESSI, CR7, NEYMAR
    from .pulido import finalizar
    from .video_iberia import numero, oro_m, _mat, corona
    from .video_bernabeu import copa_europa
    from .video_maldicion import aparecer, confeti_desde, oculto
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


def camello(n, loc, yaw=0.0, manta=(170, 20, 36)):
    """Camello de dibujos: cuello en S, hocico, ojos saltones, manta con flecos, riendas, cascabeles y patas con rodilla que
    giran desde la cadera. Mira a -y como los personajes. Devuelve (raíz, cabeza, patas, altura de la silla)."""
    bpy.ops.object.empty_add(location=(0, 0, 0))
    root = bpy.context.active_object
    root.name = n
    m, mo, cl = _mat(n + "_m", (206, 152, 92), 0.75, 0.1), _mat(n + "_mo", (156, 104, 58), 0.8, 0.1), _mat(n + "_cl", (238, 200, 150), 0.7, 0.1)
    neg, bla, oro = _mat(n + "_ojo", (18, 14, 14), 0.15, 0.9), _mat(n + "_blanco", (252, 252, 252), 0.2, 0.6), oro_m()
    tela = _mat(n + "_manta", manta, 0.85, 0.0)

    def bola(nm, c, esc, mat=m, padre=None, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=c, rotation=rot, segments=28, ring_count=16)
        o = bpy.context.active_object
        o.name = f"{n}_{nm}"
        o.scale = esc
        o.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        _cuelga(o, padre or root)
        return o

    def palo(nm, a, b, r, mat=m, padre=None, r2=None):
        a, b = Vector(a), Vector(b)
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length, location=(a + b) / 2, vertices=20)
        o = bpy.context.active_object
        o.name = f"{n}_{nm}"
        o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        o.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        _cuelga(o, padre or root)
        return o

    def aro(nm, c, r, g, mat, rot, padre=None):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=g, location=c, rotation=rot, major_segments=32, minor_segments=10)
        o = bpy.context.active_object
        o.name = f"{n}_{nm}"
        o.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        _cuelga(o, padre or root)
        return o

    bola("cuerpo", (0, 0, 1.32), (0.45, 0.86, 0.43))
    bola("pecho", (0, -0.55, 1.30), (0.33, 0.34, 0.38))
    bola("joroba", (0, 0.12, 1.70), (0.31, 0.40, 0.30), mo)
    # manta con vivo dorado y flecos
    bola("manta", (0, 0.10, 1.335), (0.475, 0.50, 0.455), tela)
    bola("manta_b", (0, 0.10, 1.33), (0.466, 0.56, 0.447), oro)
    for sx in (1, -1):
        for i, y in enumerate((-0.26, -0.02, 0.22, 0.46)):
            bola(f"fleco{sx}{i}", (0.462 * sx, y, 1.10 - 0.02 * (i % 2)), (0.035, 0.035, 0.065), oro)
    # cuello en S y cabeza (la cabeza gira entera desde su centro)
    for i, (y, z, r) in enumerate(((-0.78, 1.36, 0.235), (-0.93, 1.44, 0.205), (-1.05, 1.57, 0.185), (-1.12, 1.73, 0.17), (-1.15, 1.89, 0.162), (-1.16, 2.04, 0.16))):
        bola(f"cuello{i}", (0, y, z), (r, r, r * 1.12))
    aro("collar", (0, -1.13, 1.80), 0.185, 0.026, tela, (0.18, 0, 0))
    for i in range(5):
        q = -math.pi / 2 + (i - 2) * 0.55
        bola(f"cascabel{i}", (0.2 * math.cos(q), -1.13 + 0.2 * math.sin(q), 1.755), (0.036,) * 3, oro)
    cab = bola("cabeza", (0, -1.27, 2.20), (0.195, 0.255, 0.19))
    bola("hocico", (0, -1.50, 2.115), (0.155, 0.17, 0.128), cl, cab)
    bola("labio", (0, -1.53, 2.03), (0.115, 0.125, 0.055), cl, cab)
    bola("boca", (0, -1.60, 2.058), (0.10, 0.065, 0.012), neg, cab)
    for sx in (1, -1):
        bola(f"nariz{sx}", (0.052 * sx, -1.655, 2.15), (0.018, 0.014, 0.026), neg, cab)
        bola(f"oreja{sx}", (0.175 * sx, -1.16, 2.375), (0.042, 0.032, 0.105), mo, cab, (0, 0.5 * sx, 0))
        bola(f"ojo_b{sx}", (0.112 * sx, -1.405, 2.335), (0.098, 0.088, 0.108), bla, cab)
        bola(f"ojo{sx}", (0.118 * sx, -1.478, 2.33), (0.05, 0.028, 0.058), neg, cab)
        bola(f"brillo{sx}", (0.132 * sx, -1.502, 2.352), (0.015, 0.01, 0.017), bla, cab)
        bola(f"parpado{sx}", (0.112 * sx, -1.395, 2.392), (0.106, 0.098, 0.062), mo, cab, (0.30, 0, 0))
    bola("flequillo", (0, -1.22, 2.385), (0.10, 0.13, 0.075), mo, cab)
    aro("cabezal", (0, -1.42, 2.13), 0.165, 0.016, tela, (math.pi / 2, 0, 0), cab)
    # cola con mechón
    palo("cola", (0, 0.80, 1.42), (0, 1.02, 0.92), 0.035, m, None, 0.022)
    bola("mechon", (0, 1.04, 0.86), (0.05, 0.05, 0.11), mo)
    patas = []
    for sx, sy in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
        x, y = 0.25 * sx, 0.52 * sy
        bpy.ops.object.empty_add(location=(x, y, 1.14))
        e = bpy.context.active_object
        e.name = f"{n}_cadera{sx}{sy}"
        _cuelga(e, root)
        bola(f"muslo{sx}{sy}", (x, y, 1.04), (0.135, 0.155, 0.23), m, e)
        palo(f"pata_a{sx}{sy}", (x, y, 0.60), (x, y, 1.02), 0.075, m, e, 0.10)
        bola(f"rodilla{sx}{sy}", (x, y - 0.01, 0.59), (0.092, 0.095, 0.10), mo, e)
        palo(f"pata_b{sx}{sy}", (x, y, 0.07), (x, y, 0.57), 0.058, m, e, 0.066)
        bola(f"pezuna{sx}{sy}", (x, y - 0.035, 0.055), (0.10, 0.125, 0.058), mo, e)
        patas.append(e)
    root.location = Vector(loc)
    root.rotation_euler = (0, 0, yaw)
    return root, cab, patas, 1.62


def _cuelga(o, padre):
    """Hijo sin moverse del sitio: todo se construye con la raíz en el origen."""
    bpy.context.view_layer.update()
    o.parent = padre
    o.matrix_parent_inverse = padre.matrix_world.inverted()


def andar_camello(root, patas, f0, f1, loc0, loc1, yaw, paso=22, fase=0, cab=None):
    """Paso tranquilo y sin patinar: zancada acorde con la distancia, el cuerpo sube y baja y la cabeza acompaña."""
    a, b = Vector(loc0), Vector(loc1)
    n = max(1, f1 - f0)
    amp = min(0.42, max(0.12, (b - a).length / n * paso / 2 / (2 * 1.12)))
    for f in range(f0, f1 + 1, 2):
        u, w = (f - f0) / n, 2 * math.pi * (f + fase) / paso
        key(root, f, location=a.lerp(b, u) + Vector((0, 0, 0.035 * abs(math.sin(w)))), rotation_euler=(0.025 * math.sin(w), 0.03 * math.cos(w), yaw))
        for i, p in enumerate(patas):
            key(p, f, rotation_euler=(amp * math.sin(w + (0 if i in (0, 3) else math.pi)), 0, 0))
        if cab is not None:
            key(cab, f, rotation_euler=(0.07 * math.sin(w + 0.6), 0.05 * math.sin(w / 2), 0))


def saco(loc, col=(176, 34, 44)):
    """Saco de los Reyes: barriga blanda, cuello atado con cuerda, remiendo y boca abierta."""
    x, y, z = loc
    te, cu, re = _mat("saco_m", col, 0.9, 0.0), _mat("saco_cuerda", (246, 210, 120), 0.7, 0.0), _mat("saco_remiendo", (250, 186, 60), 0.9, 0.0)
    for nm, c, e in (("saco_a", (x, y, z + 0.40), (0.48, 0.44, 0.41)), ("saco_b", (x + 0.05, y, z + 0.62), (0.36, 0.34, 0.30)), ("saco_c", (x - 0.2, y + 0.1, z + 0.28), (0.34, 0.36, 0.27))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=c, segments=32, ring_count=18)
        o = bpy.context.active_object
        o.name, o.scale = nm, e
        o.data.materials.append(te)
        bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=0.29, depth=0.26, location=(x + 0.05, y, z + 1.02), vertices=28)
    o = bpy.context.active_object
    o.name = "saco_boca"
    o.data.materials.append(te)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.034, location=(x + 0.05, y, z + 0.905))
    o = bpy.context.active_object
    o.name = "saco_cuerda"
    o.data.materials.append(cu)
    dc.caja("saco_remiendo", (x + 0.12, y + 0.425, z + 0.42), (0.10, 0.012, 0.10), re, (-0.12, 0.2, -0.05), 0.02)


def regalo(n, loc, lado, col, cinta, giro=0.0):
    """Caja de regalo con cinta en cruz y lazo."""
    x, y, z = loc
    m, c = _mat(f"regalo_{n}", col, 0.45, 0.3), _mat(f"cinta_{n}", cinta, 0.35, 0.4)
    r = (0, 0, giro)
    dc.caja(f"regalo{n}", (x, y, z + lado), (lado, lado, lado), m, r, 0.03)
    dc.caja(f"tapa{n}", (x, y, z + 2 * lado), (lado * 1.07, lado * 1.07, lado * 0.16), m, r, 0.03)
    dc.caja(f"cinta_a{n}", (x, y, z + 1.08 * lado), (lado * 0.17, lado * 1.085, lado * 1.09), c, r, 0.01)
    dc.caja(f"cinta_b{n}", (x, y, z + 1.08 * lado), (lado * 1.085, lado * 0.17, lado * 1.09), c, r, 0.01)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=lado * 0.3, minor_radius=lado * 0.09, rotation=(math.pi / 2, 0.5 * sx, giro),
                                         location=(x + 0.3 * lado * sx, y, z + 2.38 * lado))
        o = bpy.context.active_object
        o.name = f"lazo{n}{sx}"
        o.data.materials.append(c)
        bpy.ops.object.shade_smooth()


REGALOS = (((-1.45, -6.9, 0), 0.30, (60, 150, 240), (255, 214, 70), 0.3), ((-1.05, -7.5, 0), 0.24, (250, 250, 252), (220, 40, 60), -0.2),
           ((1.55, -7.3, 0), 0.34, (46, 176, 96), (250, 250, 252), -0.35), ((1.15, -7.9, 0), 0.26, (250, 150, 40), (120, 40, 160), 0.2),
           ((-1.42, -6.9, 0.63), 0.19, (236, 70, 130), (255, 240, 200), -0.4))


def regalos(cuales=range(5)):
    for i in cuales:
        regalo(i, *REGALOS[i])


def balon_oro(n, r=0.17):
    """Balón de oro con sus gajos: metal, sin luz propia (con ella salía plano)."""
    b = balon((0, 0, 0), r)
    b.name = n
    b.data.materials[0] = _mat("oro_b", (255, 196, 54), 0.2, 0.8)
    b.data.materials[1] = _mat("oro_n", (214, 140, 26), 0.25, 0.7)
    return b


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
    bpy.ops.mesh.primitive_torus_add(major_radius=0.235, minor_radius=0.075, major_segments=40, minor_segments=14)
    ar = bpy.context.active_object
    ar.name = f"{p.root.name}_armino"
    ar.data.materials.append(_mat("armino", (252, 250, 246), 0.95, 0.0))
    bpy.ops.object.shade_smooth()
    ar.parent = p.neck
    ar.location, ar.scale = (0, 0.0, -0.045), (1.0, 0.86, 1.0)
    pin = _mat("armino_n", (24, 20, 26), 0.8, 0.0)
    for k in range(9):
        q = -math.pi / 2 + (k - 4) * 0.42
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=10, ring_count=6)
        o = bpy.context.active_object
        o.name = f"{p.root.name}_armino{k}"
        o.scale = (0.014, 0.014, 0.026)
        o.data.materials.append(pin)
        o.parent = ar
        rr = 0.306 if k % 2 else 0.292
        o.location = (rr * math.cos(q), rr * math.sin(q), 0.012 if k % 2 else -0.03)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.042, segments=16, ring_count=10)
    o = bpy.context.active_object
    o.name = f"{p.root.name}_broche"
    o.data.materials.append(oro_m())
    o.parent = ar
    o.location = (0, -0.325, -0.045)
    alto = {"messi": 1.70, "cr7": 1.87, "ney": 1.75}[quien]
    return _alto(p, alto)


def montar(p, cam_root, silla, f=1):
    """Sienta al rey en la silla del camello (hijo del camello: anda con él)."""
    p.root.parent = cam_root
    p.root.location = (0, 0.1, silla - 0.42)
    p.root.rotation_euler = (0, 0, 0)
    jinete(p, f)


def jinete(p, f, shoulders=((-0.75, 0.2), (-0.75, -0.2)), elbows=(-0.8, -0.8), lean=0.0):
    """Postura a horcajadas: una pierna a cada lado de la manta."""
    p.pose(f, hips=(-0.7, -0.7), knees=(0.75, 0.75), shoulders=shoulders, elbows=elbows, lean=lean)
    for nm, sg in (("L", 1), ("R", -1)):
        key(p.hip[nm], f, rotation_euler=(-0.7, 0.85 * sg, 0))


def planos(sc, tomas, temblores=()):
    return vmn.planos(sc, tomas, temblores)


# ------------------------------------------------------------------ escenas
REYES = (("messi", 0.0), ("cr7", 1.5), ("ney", -1.5))


def s_gancho(sc, dur):
    """Fotograma 0: los tres en camello hacia la cámara y la estrella-balón encima; un corte a cada uno y vuelta a los tres, que saludan."""
    desierto()
    est = estrella_balon((0.0, -30.0, 9.0), 1.3)
    t = T["gancho"]
    f_c, f_n, f_t, fin = F(t["cristiano"]), F(t["neymar"]), F(t["son"]), F(dur) + 4
    for f in range(1, fin, 6):
        key(est, f, rotation_euler=(0, 0.25 * math.sin(f / 9), f / 40))
    for i, (q, x) in enumerate(REYES):
        y0, y1 = -11.0 - abs(x) * 0.4, -7.7 - abs(x) * 0.4
        cr, cab, patas, silla = camello(f"camello_{q}", (x, y0, 0), math.pi, CAPAS[q])
        andar_camello(cr, patas, 1, fin, (x, y0, 0), (x, y1, 0), math.pi, 22, 7 * i, cab)
        p = rey(q)
        montar(p, cr, silla)
        p.expresion(1, "picaro")
        p.expresion(F(t["cristiano"] + 0.13) + 4 * i, "feliz")
        jinete(p, f_t - 6)
        lado = -1 if x < 0 else 1                                          # saludan con el brazo de fuera
        for k, f in enumerate(range(f_t, fin, 5)):
            arr, aba = (-0.2, (2.55 if k % 2 else 2.1) * lado), (-0.75, -0.2 * lado)
            jinete(p, f, (arr, aba) if lado > 0 else (aba, arr), (-0.35, -0.8) if lado > 0 else (-0.8, -0.35))
    planos(sc, [(28, [(1, (0.0, -2.6, 3.0), (0.0, -9.6, 2.45)), (f_c, (0.0, -3.1, 3.0), (0.0, -9.4, 2.45))]),
                (40, [(f_c + 1, (0.95, -5.7, 2.75), (1.5, -10.6, 2.65)), (f_n, (0.9, -5.4, 2.75), (1.5, -10.1, 2.65))]),
                (40, [(f_n + 1, (-0.95, -5.2, 2.75), (-1.5, -9.9, 2.65)), (f_t - 1, (-0.9, -4.6, 2.75), (-1.5, -9.2, 2.65))]),
                (26, [(f_t, (0.0, -2.2, 2.3), (0.0, -8.6, 2.6)), (F(dur), (0.0, -1.9, 2.6), (0.0, -8.0, 2.5))])])


def s_messi(sc, dur):
    """«Messi te trae un Balón de Oro» (0,6): lo saca del saco; «le sobran» (1,8): salen más; «ocho» (2,4): los ocho, en arco."""
    desierto()
    regalos()
    cr, cab, _, _ = camello("camello_m", (-2.05, -9.6, 0), math.pi + 0.55, CAPAS["messi"])
    for f in range(1, F(dur) + 6, 5):                                      # rumia
        key(cab, f, rotation_euler=(0.05 * math.sin(f / 3.0), 0.09 * math.sin(f / 4.0), 0.25))
    p = rey("messi", "messi_r")
    lc = Vector((-0.12, -6.0, 0))
    p.place(tuple(lc), math.pi, 1)
    p.reposo(1)
    p.expresion(1, "picaro")
    sx, sy = 0.86, -6.0
    saco((sx, sy, 0))
    t = T["messi"]
    f_saca, f_caen, f_ocho = F(t["balon"]), F(t["sobran"]), F(t["tiene"])
    p.cabeza(1, 0.0, 0.0)
    p.pose(f_saca - 9, shoulders=((-0.35, 0.95), (0.05, -0.12)), elbows=(-0.2, -0.2), lean=0.05)      # mete la mano
    p.cabeza(f_saca - 9, -0.6, -0.25)
    p.pose(f_saca, shoulders=((-0.5, 0.9), (0.05, -0.12)), elbows=(-0.5, -0.2), lean=0.08)
    for k, f in enumerate(range(f_saca + 7, f_caen - 2, 6)):                # y lo lanza hacia arriba
        p.pose(f, shoulders=((-2.0 + 0.25 * (k % 2), 0.45), (0.25, -0.5)), elbows=(-0.45, -0.4))
    p.cabeza(f_saca + 8, 0.0, 0.05)
    p.expresion(f_saca + 6, "feliz")
    p.pose(f_caen + 4, shoulders=((-0.4, 1.5), (-0.4, -1.5)), elbows=(-0.5, -0.5))
    p.cabeza(f_caen + 4, -0.55, -0.2)
    p.expresion(f_caen + 3, "sorpresa")
    p.pose(f_ocho + 4, shoulders=((-0.2, 2.3), (-0.2, -2.3)), elbows=(-0.25, -0.25))
    p.cabeza(f_ocho + 4, 0.0, 0.0)
    p.expresion(f_ocho, "grito")
    rng = random.Random(8)
    boca = Vector((sx + 0.05, sy, 1.12))
    for k in range(8):
        b = balon_oro(f"balon_oro{k}")
        f0 = f_saca - 2 if k == 0 else f_caen + 2 * k - 2
        key(b, 1, location=Vector((boca.x, boca.y, 0.55)), scale=(0.001,) * 3)
        key(b, f0 - 1, location=Vector((boca.x, boca.y, 0.55)), scale=(0.001,) * 3)
        key(b, f0, location=Vector((boca.x, boca.y, 0.8)), scale=(1, 1, 1))
        if k == 0:                                                          # malabares con la mano
            for df, z in ((7, 1.72), (12, 2.25), (18, 1.74), (23, 2.2)):
                if f0 + df < f_caen:
                    key(b, f0 + df, location=Vector((0.36, -5.72, z)), rotation_euler=(0.5 * df, 0.2 * df, 0))
            suelo = Vector((0.36, -5.6, 1.8))
        else:                                                               # surtidor
            ang = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(0.35, 0.75)
            suelo = Vector((min(1.35, max(0.42, boca.x + d * math.cos(ang))), boca.y + 0.75 + 0.22 * math.sin(ang), 0.17))
            alto = boca.lerp(suelo, 0.5)
            key(b, f0 + 5, location=Vector((alto.x, alto.y, rng.uniform(1.75, 2.25))), rotation_euler=(3, 1, 0))
            key(b, f0 + 11, location=suelo, rotation_euler=(6, 2, 0))
        fa = f_ocho + round(0.9 * k)
        q = math.radians(204 - 228 * k / 7)
        en = Vector((-0.08 + 1.10 * math.cos(q), -6.15, 1.62 + 1.16 * math.sin(q)))
        if f0 + 11 < fa or k == 0:
            key(b, fa, location=suelo)
        key(b, fa + 6, location=en + 0.14 * (en - Vector((-0.08, -6.15, 1.62))), rotation_euler=(9, 3, 0), scale=(1.25,) * 3)
        key(b, fa + 9, location=en, rotation_euler=(10, 3, 0), scale=(1.1,) * 3)
        key(b, F(dur) + 4, location=en + Vector((0, 0, 0.05)), rotation_euler=(12, 4, 0), scale=(1.1,) * 3)
    vida(p, dur, 1581)
    planos(sc, [(28, [(1, (0.35, -2.5, 1.55), (0.28, -6.0, 1.32)), (f_caen - 1, (0.2, -2.8, 1.6), (0.25, -6.0, 1.36))]),
                (26, [(f_caen, (1.5, -3.2, 0.75), (0.42, -6.0, 1.08)), (f_ocho - 1, (1.35, -3.4, 0.8), (0.42, -6.0, 1.10))]),
                (26, [(f_ocho, (-0.05, -2.0, 1.75), (-0.08, -6.0, 1.62)), (F(dur), (-0.05, -2.3, 1.75), (-0.08, -6.0, 1.62))])],
           temblores=[(f_ocho, 6, 0.03)])


def s_cristiano(sc, dur):
    """«Te trae una Champions» (0,5): sale de una caja de regalo; «pero antes» (1,8): la vuelve a guardar; «cien abdominales»: cae un «100»."""
    desierto()
    regalos((0, 1, 4))
    cr, cab, _, _ = camello("camello_c", (-2.1, -9.4, 0), math.pi + 0.55, CAPAS["cr7"])
    for f in range(1, F(dur) + 6, 5):
        key(cab, f, rotation_euler=(0.05 * math.sin(f / 3.0), 0.09 * math.sin(f / 4.0), 0.25))
    p = rey("cr7", "cr7_r")
    lc = Vector((-0.2, -6.0, 0))
    p.place(tuple(lc), math.pi, 1)
    p.reposo(1)
    p.expresion(1, "picaro")
    t = T["cristiano"]
    f_copa, f_aparta, f_cien = F(t["champions"]), F(t["antes"]), F(t["cien"])
    gx, gy, la = 0.80, -5.85, 0.36
    regalo("g", (gx, gy, 0), la, (38, 104, 226), (255, 206, 60))
    tapa = [bpy.data.objects[n] for n in ("de_tapag", "lazog-1", "lazog1")]
    copa = copa_europa("copa", (gx, gy, 0.2), 1.0)                          # la de plata con orejas: la dorada es la del Mundial
    pl = bpy.data.materials["plata_europa"].node_tree.nodes["Principled BSDF"]                             # de noche la plata solo refleja cielo oscuro
    pl.inputs["Emission Color"].default_value, pl.inputs["Emission Strength"].default_value = (0.72, 0.80, 1.0, 1), 0.28
    for f, z, k, g in ((1, 0.2, 0.001, 0.0), (f_copa - 3, 0.2, 0.001, 0.0), (f_copa - 2, 0.35, 1.0, -0.9), (f_copa + 5, 1.36, 1.3, 0.35), (f_copa + 9, 1.18, 1.15, 0.0),
                       (f_copa + 15, 1.23, 1.15, -0.45), (f_aparta, 1.2, 1.15, 0.3), (f_aparta + 5, 0.25, 1.0, 0.0), (f_aparta + 6, 0.2, 0.001, 0.0)):
        key(copa, f, location=Vector((gx, gy, z)), scale=(k,) * 3, rotation_euler=(0, 0, g))
    confeti_desde((gx, gy, 0.7), 0.7, 2.1, 26, f_copa, F(dur) + 24, 1583)
    for o in tapa:                                                          # la tapa salta y vuelve a cerrar
        o0, r0 = Vector(o.location), tuple(o.rotation_euler)
        for f, d, g in ((1, (0, 0, 0), 0), (f_copa - 4, (0, 0, 0), 0), (f_copa + 2, (0.42, -0.25, 0.85), 1.0), (f_copa + 9, (0.72, -0.5, -0.02 * la), 1.35),
                        (f_aparta + 2, (0.72, -0.5, -0.02 * la), 1.35), (f_aparta + 6, (0.2, -0.1, 0.55), 0.4), (f_aparta + 9, (0, 0, 0), 0)):
            key(o, f, location=o0 + Vector(d), rotation_euler=(r0[0], r0[1] + g, r0[2]))
    p.cabeza(1, 0.0, 0.0)
    p.cabeza(f_copa - 8, 0.0, 0.0)
    p.cabeza(f_copa, -0.55, -0.1)
    p.pose(f_copa - 4, shoulders=((0.0, 0.3), (0.05, -0.12)), elbows=(-0.3, -0.2))
    p.pose(f_copa + 3, shoulders=((-0.9, 1.15), (0.35, -0.55)), elbows=(-0.15, -1.1))
    p.expresion(f_copa, "feliz")
    p.pose(f_aparta - 2, shoulders=((-0.9, 1.15), (0.35, -0.55)), elbows=(-0.15, -1.1))
    p.pose(f_aparta + 3, shoulders=((-1.5, 0.55), (0.35, -0.55)), elbows=(-0.4, -1.1), lean=0.12)
    p.pose(f_aparta + 7, shoulders=((-0.6, 0.75), (0.35, -0.55)), elbows=(-0.1, -1.1), lean=0.18)      # tapa la caja
    p.expresion(f_aparta, "picaro")
    p.cabeza(f_aparta + 2, -0.5, -0.2)
    p.cabeza(f_cien - 1, 0.0, 0.0)
    for k, f in enumerate(range(f_cien + 2, F(dur) + 6, 5)):                # «tú»: señala a cámara con el dedo
        p.pose(f, shoulders=((0.35, 0.55), (-1.55 + (0.25 if k % 2 else 0.0), -0.12)), elbows=(-1.1, -0.05 - (0.25 if k % 2 else 0.0)), lean=0.08)
    p.expresion(f_cien, "grito")
    nx, ny = -1.27, -6.2                                                   # al lado de la cabeza: encima lo tapa la corona
    mc = _mat("cien_m", (255, 204, 58), 0.3, 0.6)
    bc = mc.node_tree.nodes["Principled BSDF"]
    bc.inputs["Emission Color"].default_value, bc.inputs["Emission Strength"].default_value = (1.0, 0.62, 0.05, 1), 0.55
    n = numero("cien", "100", (nx, ny, 1.95), 0.92, mc)
    key(n, 1, location=Vector((nx, ny, 7.5)))
    key(n, f_cien - 3, location=Vector((nx, ny, 7.5)))
    for df, z in ((3, 1.78), (6, 2.14), (9, 1.95)):
        key(n, f_cien + df, location=Vector((nx, ny, z)))
    vida(p, dur, 1582)
    planos(sc, [(28, [(1, (0.45, -2.5, 1.6), (0.22, -6.0, 1.42)), (f_aparta - 1, (0.35, -2.9, 1.65), (0.22, -6.0, 1.45))]),
                (26, [(f_aparta, (1.25, -3.0, 1.05), (0.25, -6.0, 1.15)), (f_cien - 1, (1.2, -3.1, 1.05), (0.25, -6.0, 1.15))]),
                (24, [(f_cien, (-0.25, -2.1, 1.5), (-0.4, -6.0, 1.7)), (F(dur), (-0.25, -2.4, 1.5), (-0.4, -6.0, 1.7))])],
           temblores=[(f_cien + 3, 7, 0.05)])


def s_neymar(sc, dur):
    """«Y Neymar...» (0,15): saluda desde el camello; «se ha caído» (1,2): el camello frena, él sale volando y rueda hasta la cámara."""
    desierto()
    regalos((2, 3))
    f_cae, fin = F(T["neymar"]["caido"]), F(dur) + 4
    cr, cab, patas, silla = camello("camello_ney", (0.0, -9.9, 0), math.pi, CAPAS["ney"])
    yc = -8.5
    andar_camello(cr, patas, 1, f_cae - 1, (0.0, -9.9, 0), (0.0, yc, 0), math.pi, 18, 0, cab)
    for f, g, z in ((f_cae + 2, -0.16, 0.0), (f_cae + 6, 0.10, 0.02), (f_cae + 10, 0.0, 0.0)):       # frenazo
        key(cr, f, location=Vector((0, yc + 0.12, z)), rotation_euler=(g, 0, math.pi))
    for f in (f_cae + 2, fin):
        for i, pa in enumerate(patas):
            key(pa, f, rotation_euler=((0.28 if i in (0, 1) else -0.22) if f < fin else 0.0, 0, 0))
    key(cab, f_cae + 2, rotation_euler=(0.55, 0, 0))
    key(cab, f_cae + 12, rotation_euler=(0.22, 0, 0))
    for k, f in enumerate(range(f_cae + 18, fin, 6)):                       # «yo no he sido»
        key(cab, f, rotation_euler=(0.12, 0.10, 0.45 if k % 2 == 0 else -0.35))
    p = rey("ney", "ney_r")
    montar(p, cr, silla)
    p.expresion(1, "feliz")
    for k, f in enumerate(range(3, f_cae - 3, 5)):
        jinete(p, f, ((-0.2, 2.5 if k % 2 else 2.0), (-0.75, -0.2)), (-0.3, -0.8), 0.06 * (-1) ** k)
    p.expresion(f_cae - 6, "sorpresa")
    jinete(p, f_cae - 1, ((-0.6, 1.9), (-0.6, -1.9)), (-0.2, -0.2), 0.25)
    for o in [p.root, *p.root.children_recursive]:
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=f_cae)
    # el que cae: tumbado de lado sobre un eje, como una croqueta
    p2 = rey("ney", "ney_suelo")
    k = 1.75 / 1.8
    bpy.ops.object.empty_add(location=(0, 0, 0))
    eje = bpy.context.active_object
    eje.name = "eje_ney"
    p2.root.parent = eje
    p2.root.location = (-1.12 * k, 0, 0)
    p2.root.rotation_euler = (0, math.pi / 2, 0)
    p2.expresion(1, "sorpresa")
    p2.expresion(f_cae + 9, "dolor")
    p2.pose(f_cae, hips=(-0.7, 0.3), knees=(0.8, 0.6), shoulders=((-0.4, 2.2), (-0.4, -2.2)), elbows=(-0.2, -0.2))
    p2.pose(f_cae + 8, hips=(-0.1, 0.1), knees=(0.4, 0.2), shoulders=((-0.5, 0.05), (-0.5, -0.05)), elbows=(-1.5, -1.5))
    f_q = min(F(dur) - 8, f_cae + 27)
    p2.pose(f_q, hips=(-0.1, 0.1), knees=(0.4, 0.2), shoulders=((-0.5, 0.05), (-0.5, -0.05)), elbows=(-1.5, -1.5))
    for i, f in enumerate(range(f_q + 5, fin, 4)):                          # se agarra la rodilla y patalea
        p2.pose(f, hips=(-1.25, -0.2 - 0.35 * (i % 2)), knees=(1.5, 0.3 + 0.4 * (i % 2)), shoulders=((-0.95, -0.15), (-0.95, 0.15)), elbows=(-0.7, -0.7))
    y0, y1, y2, giro = yc + 0.15, -6.7, -4.65, -(2 * math.pi + math.pi - 0.42)
    n1, n2 = 8, max(9, f_q - f_cae - 8)
    for f in range(f_cae, f_cae + n1 + 1):                                  # vuelo
        u = (f - f_cae) / n1
        key(eje, f, location=Vector((0, y0 + (y1 - y0) * u, 2.1 + 1.1 * u - 2.8 * u * u)), rotation_euler=(giro * 0.30 * u, 0, 0.12 * u))
    for f in range(f_cae + n1 + 1, f_cae + n1 + n2 + 1):                    # y rueda frenando
        u = (f - f_cae - n1) / n2
        w = 1 - (1 - u) ** 1.8
        z = 0.40 + 0.20 * abs(math.sin(math.pi * min(1.0, u * 2.2))) * (1 - u)
        key(eje, f, location=Vector((0, y1 + (y2 - y1) * w, z)), rotation_euler=(giro * (0.30 + 0.70 * w), 0, 0.12))
    for o in [*p2.root.children_recursive]:
        fuera = o.name.startswith(("ney_suelo_capa", "ney_suelo_corona")) or (o.parent and o.parent.name.startswith("ney_suelo_corona"))
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=1)
        o.hide_render = bool(fuera)
        o.keyframe_insert("hide_render", frame=f_cae)
    c = corona("corona_suelta", (0, 0, -30), 1.45)                          # la corona se va rodando por su cuenta
    key(c, 1, location=Vector((0, 0, -30)))
    key(c, f_cae - 1, location=Vector((0, 0, -30)))
    for df, x, y, z, a, g in ((0, -0.2, yc + 0.3, 2.9, 0.0, 0.0), (7, -0.75, -6.9, 2.7, 1.5, 1.2), (13, -0.95, -5.9, 0.30, 1.57, 3.0), (17, -1.0, -5.5, 0.62, 1.57, 4.4),
                              (21, -0.98, -5.15, 0.30, 1.57, 5.9), (28, -0.85, -4.75, 0.28, 1.57, 8.0), (33, -0.80, -4.65, 0.05, 0.12, 8.6)):
        key(c, f_cae + df, location=Vector((x, y, z)), rotation_euler=(a, 0, g))
    vida(p2, dur, 1583)
    planos(sc, [(30, [(1, (1.3, -3.9, 1.9), (0.0, -9.6, 2.05)), (f_cae - 1, (1.0, -3.9, 1.9), (0.0, -8.6, 2.05))]),
                (24, [(f_cae, (0.45, -1.35, 1.35), (0.0, -7.0, 1.25)), (f_cae + n1 + n2, (0.25, -1.30, 1.25), (0.06, -5.6, 0.95)),
                      (F(dur), (0.2, -1.40, 1.2), (0.08, -5.4, 0.9))])],
           temblores=[(f_cae + n1, 7, 0.06)])


def s_cierre(sc, dur):
    """Una carta baja flotando y los tres saltan a por ella: «¿a cuál le escribes la carta?»."""
    desierto()
    regalos()
    estrella_balon((0.0, -30.0, 10.5), 1.2)
    fin = F(dur) + 6
    for i, (q, x) in enumerate(REYES):
        p = rey(q, q + "_c")
        l = Vector((x * 0.72, -6.15 - 0.22 * abs(x), 0))
        p.expresion(1, "feliz")
        p.cabeza(1, 0.0, 0.35)
        f = 2 + 4 * i
        p.place(tuple(l), math.pi, 1)
        p.pose(1, shoulders=((-0.3, 2.3), (-0.3, -2.3)), elbows=(-0.2, -0.2))
        while f < fin:                                                      # cada uno a su ritmo
            p.pose(f, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((-0.2, 1.6), (-0.2, -1.6)), elbows=(-0.4, -0.4), pelvis_z=-0.10)
            p.place(tuple(l), math.pi, f)
            p.place((l.x, l.y, 0.42), math.pi, f + 5)
            p.pose(f + 5, hips=(-0.1, -0.2), knees=(0.5, 0.7), shoulders=((-0.25, 2.75), (-0.25, -2.75)), elbows=(-0.05, -0.05))
            p.place(tuple(l), math.pi, f + 10)
            p.expresion(f + 5, "grito")
            f += 13
        vida(p, dur, 1590 + i)
    bpy.ops.object.empty_add(location=(0, 0, 0))
    c = bpy.context.active_object
    c.name = "carta"
    papel, borde, lacre = _mat("carta_m", (252, 246, 228), 0.75, 0.0), _mat("carta_b", (214, 196, 160), 0.8, 0.0), _mat("sello_m", (204, 24, 44), 0.35, 0.6)
    piezas = [dc.caja("carta_a", (0, 0, 0), (0.50, 0.018, 0.33), papel, bisel=0.012)]
    for sx in (-1, 1):
        piezas.append(dc.tubo(f"carta_s{sx}", (0.49 * sx, 0.022, 0.32), (0, 0.022, -0.02), 0.009, borde))
        piezas.append(dc.tubo(f"carta_i{sx}", (0.49 * sx, 0.020, -0.32), (0.10 * sx, 0.020, 0.03), 0.006, borde))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.10, depth=0.03, location=(0, 0.035, -0.02), rotation=(math.pi / 2, 0, 0), vertices=32)
    se = bpy.context.active_object
    se.name = "sello"
    se.data.materials.append(lacre)
    piezas.append(se)
    for o in piezas:
        o.parent = c
    for f in range(1, fin, 3):
        u = (f - 1) / fin
        key(c, f, location=Vector((0.46 * math.sin(f / 7.0), -5.9, 3.42 - 0.22 * u + 0.05 * math.sin(f / 3.5))),
            rotation_euler=(0.12, 0.28 * math.cos(f / 7.0), 0.10 * math.sin(f / 5.0)))
    planos(sc, [(26, [(1, (0.0, -1.05, 1.55), (0.0, -6.2, 1.85)), (F(dur), (0.0, -1.35, 1.45), (0.0, -6.2, 1.85))])])


ESCENAS = {"gancho": s_gancho, "messi": s_messi, "cristiano": s_cristiano, "neymar": s_neymar, "cierre": s_cierre}

TOMAS = {"gancho": [], "messi": [], "cristiano": [], "neymar": [], "cierre": []}      # los cortes van en cada escena
ROTULOS = {
    "gancho": [("MESSI, CRISTIANO Y NEYMAR", "blanco", 0.15, T["gancho"]["son"] - 0.07), ("LOS REYES MAGOS", "amarillo", T["gancho"]["son"], None)],
    "messi": [("UN BALÓN DE ORO", "amarillo", T["messi"]["balon"], T["messi"]["tiene"] - 0.06), ("TIENE 8", "amarillo", T["messi"]["tiene"], None)],
    "cristiano": [("UNA CHAMPIONS", "blanco", T["cristiano"]["champions"], T["cristiano"]["cien"] - 0.06),
                  ("ANTES: 100 ABDOMINALES", "amarillo", T["cristiano"]["cien"], None)],
    "neymar": [("NEYMAR...", "blanco", T["neymar"]["neymar"], T["neymar"]["caido"] - 0.05), ("¡SE CAYÓ DEL CAMELLO!", "amarillo", T["neymar"]["caido"], None)],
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
