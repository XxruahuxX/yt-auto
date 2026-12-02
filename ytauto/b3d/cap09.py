"""«La Concentración», capítulo 9: La final (1ª parte). Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.cap09 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
import bmesh  # noqa: E402  (bmesh solo existe tras importar bpy)
from mathutils import Vector

from . import cap01 as C1
from .cap01 import LEJOS, sentado_banco
from .cap04 import bailar
from .cap06 import rotulo, vestuario as estadio_lleno
from .cap07 import brazos_elasticos, destello, fila
from .cap08 import droide_bot, flotar, haz_nave, nave
from .core import apoyar_pies, attach, cube, key, mat, sphere, srgb, world
from .escenario import balon
from .famosos import FAMOSOS, gorra, ropa_calle
from .personaje import Personaje
from .pulido import finalizar
from .vestuario import vestuario
from .video_anime import hablar
from .video_penalti import FPS, F, camera, chute, vida

NAVE9 = Vector((0.0, 4.2, 3.4))
CIAN, ROSA, AMARILLO, ROJO = (0, 230, 255), (255, 60, 220), (255, 220, 0), (255, 40, 30)


# ------------------------------------------------------------------ atrezo
def crack(k):
    return FAMOSOS[k]()


def droides_grada():
    """El público pasa a ser de droides: cuerpo metálico y dos ojos rojos encendidos (se leen de noche)."""
    metal = mat("afic_metal", srgb(84, 88, 100), 0.35, coat=0.5)
    oscuro = mat("afic_oscuro", srgb(36, 38, 46), 0.4)
    ojo = mat("afic_ojo", srgb(255, 30, 20), 0.3, emit=45.0)
    for nm in ("aficionado_abajo", "aficionado_arriba"):
        me = bpy.data.meshes.get(nm)
        if me is None:
            continue
        me.materials[0] = oscuro
        me.materials[1] = metal
        me.materials.append(ojo)
        bm = bmesh.new()
        bm.from_mesh(me)
        for sx in (-1, 1):                                       # el frente del aficionado es +Y
            ret = bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1.0)
            for v in ret["verts"]:
                v.co = Vector((v.co.x * 0.05 + sx * 0.06, v.co.y * 0.025 + 0.125, v.co.z * 0.04 + 1.03))
            for f in {f for v in ret["verts"] for f in v.link_faces}:
                f.material_index = 2
        bm.to_mesh(me)
        bm.free()


def noche():
    """Estadio de noche: cielo azul oscuro, luna tenue, grada en penumbra y cuatro proyectores sobre el césped."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("noche")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*srgb(10, 16, 42), 1)
    bg.inputs[1].default_value = 1.0
    sol = bpy.data.objects.get("sol")
    if sol:
        sol.data.energy = 0.35
        sol.data.color = (0.65, 0.75, 1.0)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "AREA":
            o.data.energy *= 0.2
    for x, y in ((-13, -6), (13, -6), (-13, 18), (13, 18)):
        bpy.ops.object.light_add(type="SPOT", location=(x, y, 17))
        L = bpy.context.active_object
        L.name = f"proyector_{x}_{y}"
        L.data.energy = 45000
        L.data.spot_size = math.radians(38)
        L.data.spot_blend = 0.4
        L.data.color = (1.0, 0.97, 0.9)
        L.rotation_euler = (Vector((0, 4, 0)) - Vector((x, y, 17))).to_track_quat("-Z", "Y").to_euler()
    droides_grada()


def estadio_noche():
    estadio_lleno()
    noche()


def cartel(nombre, texto, loc, f_in, size=0.3, col=AMARILLO):
    """Rótulo con placa oscura detrás: se lee sobre la grada roja o sobre paredes claras."""
    t = rotulo(nombre, texto, loc, f_in, size=size, col=col)
    lineas = texto.split("\n")
    w = max(len(x) for x in lineas) * size * 0.64 + size * 0.7
    h = len(lineas) * size * 1.22 + size * 0.5
    placa = cube(nombre + "_placa", tuple(Vector(loc) + Vector((0, 0.03, 0))), (w / 2, 0.012, h / 2),
                 mat("placa_cartel", srgb(14, 16, 24), 0.5))
    attach(placa, t)
    return t


def marcador(texto, loc, f_in, size=0.45, col=AMARILLO):
    """Marcador de la final, con placa oscura."""
    return cartel("marcador_" + texto.replace(" ", ""), texto, loc, f_in, size=size, col=col)


def ondas_hacia(origen, destino, f0, f1, col=AMARILLO, n="onda"):
    """Aros que viajan del droide a la cabeza del jugador (lee la mente)."""
    m = mat(n + "_m", srgb(*col), 0.3, emit=10.0)
    a, b = Vector(origen), Vector(destino)
    rot = (b - a).to_track_quat("Z", "Y").to_euler()
    for i, f in enumerate(range(f0, f1, 7)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.012, location=origen)
        t = bpy.context.active_object
        t.name = f"{n}{i}"
        t.rotation_euler = rot
        t.data.materials.append(m)
        t.visible_shadow = False
        key(t, 1, scale=(0.001,) * 3, location=a)
        key(t, f, scale=(0.001,) * 3, location=a)
        key(t, f + 1, scale=(1, 1, 1), location=a)
        key(t, f + 12, scale=(2.2, 2.2, 2.2), location=a.lerp(b, 0.92))
        key(t, f + 13, scale=(0.001,) * 3, location=a.lerp(b, 0.92))


def burbuja_fiesta(centro, f_in, f_out, esc=1.0):
    """Pensamiento de Neymar: bocadillo de discoteca (fondo morado, bola de espejos, notas y confeti)."""
    c = Vector(centro)
    bpy.ops.object.empty_add(location=c)
    r = bpy.context.active_object
    r.name = "burbuja"
    blanco = mat("burbuja_borde_m", srgb(250, 250, 252), 0.4, emit=2.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.5, depth=0.03, location=c)
    d = bpy.context.active_object
    d.name = "burbuja_disco"
    d.rotation_euler = (math.pi / 2, 0, 0)
    d.data.materials.append(mat("burbuja_m", srgb(80, 24, 150), 0.5, emit=1.4))
    attach(d, r)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.035, location=c)
    t = bpy.context.active_object
    t.name = "burbuja_borde"
    t.rotation_euler = (math.pi / 2, 0, 0)
    t.data.materials.append(blanco)
    attach(t, r)
    for i, (dx, dz, rr) in enumerate(((-0.08, -0.68, 0.07), (-0.15, -0.84, 0.045))):   # puntitos desde la cabeza
        sphere(f"burbuja_punto{i}", tuple(c + Vector((dx, 0, dz))), (rr, rr * 0.5, rr), blanco, r)
    bola = sphere("burbuja_bola", tuple(c + Vector((0, -0.08, 0.06))), (0.19,) * 3,
                  mat("burbuja_espejo", srgb(225, 230, 240), 0.15, emit=0.8), r, 12, 8)
    for pl in bola.data.polygons:                                       # facetas de bola de espejos
        pl.use_smooth = False
    cube("burbuja_cuerda", tuple(c + Vector((0, -0.08, 0.34))), (0.006, 0.006, 0.1), blanco, r)
    for i, (dx, dz, col) in enumerate(((-0.3, 0.2, ROSA), (0.3, 0.22, CIAN), (0.28, -0.24, AMARILLO),
                                       (-0.3, -0.22, (60, 255, 120)))):
        mn = mat(f"burbuja_nota_m{i}", srgb(*col), 0.3, emit=8.0)
        sphere(f"burbuja_nota{i}", tuple(c + Vector((dx, -0.06, dz))), (0.07, 0.03, 0.055), mn, r)
        cube(f"burbuja_plica{i}", tuple(c + Vector((dx + 0.06, -0.06, dz + 0.11))), (0.012, 0.01, 0.11), mn, r)
        cube(f"burbuja_bandera{i}", tuple(c + Vector((dx + 0.1, -0.06, dz + 0.19))), (0.045, 0.01, 0.025), mn, r)
    cols = (ROSA, CIAN, AMARILLO, (60, 255, 120), (255, 140, 0))
    for i in range(14):                                                 # confeti
        a = i * 2.4
        rr = 0.24 + 0.18 * ((i * 37) % 10) / 10
        o = cube(f"burbuja_confeti{i}", tuple(c + Vector((rr * math.cos(a), -0.05, rr * math.sin(a)))),
                 (0.022, 0.006, 0.012), mat(f"burbuja_conf_m{i % 5}", srgb(*cols[i % 5]), 0.3, emit=6.0), r)
        o.rotation_euler = (0, a, 0)
    key(r, 1, scale=(0.001,) * 3)
    key(r, f_in, scale=(0.001,) * 3)
    key(r, f_in + 4, scale=(1.1 * esc,) * 3)
    key(r, f_in + 7, scale=(esc,) * 3)
    key(r, f_out, scale=(esc,) * 3)
    key(r, f_out + 3, scale=(0.001,) * 3)
    for f in range(f_in, f_out, 6):                                     # la bola gira
        key(bola, f, rotation_euler=(0, 0, 0.5 * (f - f_in) / 6))
    return r


def tunel():
    """Túnel de vestuarios: hormigón, tiras de luz en el techo y la salida al campo muy iluminada al fondo."""
    w = bpy.data.worlds.new("tunel")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.015, 1)
    suelo = mat("tunel_suelo", srgb(70, 72, 78), 0.45, coat=0.3)
    pared = mat("tunel_pared", srgb(150, 152, 160), 0.8)
    franja = mat("tunel_franja", srgb(30, 90, 200), 0.5)
    cube("tunel_suelo", (0, 7, -0.05), (1.5, 9.5, 0.05), suelo)
    cube("tunel_techo", (0, 7, 2.85), (1.5, 9.5, 0.05), mat("tunel_techo_m", srgb(110, 112, 120), 0.8))
    for sx in (-1, 1):
        cube(f"tunel_pared{sx}", (sx * 1.55, 7, 1.4), (0.05, 9.5, 1.45), pared)
        cube(f"tunel_franja{sx}", (sx * 1.495, 7, 1.0), (0.01, 9.5, 0.12), franja)
    luz = mat("tunel_luz", srgb(255, 248, 235), 0.2, emit=14.0)
    for i, y in enumerate(range(0, 16, 3)):
        cube(f"tunel_tubo{i}", (0, y, 2.79), (0.5, 0.06, 0.02), luz)
        bpy.ops.object.light_add(type="POINT", location=(0, y, 2.55))
        L = bpy.context.active_object
        L.data.energy = 110
        L.data.shadow_soft_size = 0.4
    cube("tunel_salida", (0, 16.4, 1.4), (1.5, 0.05, 1.45), mat("tunel_salida_m", srgb(210, 230, 255), 0.3, emit=7.0))
    bpy.ops.object.light_add(type="AREA", location=(0, 15.6, 1.6))
    a = bpy.context.active_object
    a.data.energy = 2500
    a.data.size = 2.6
    a.rotation_euler = (math.radians(90), 0, 0)                          # mira a -Y: contraluz de M


def hacer_m(con_gorra=True, gorra_mano=False):
    """M: el conductor del autobús (cap. 2). Uniforme azul marino y la gorra que se dejó en el asiento."""
    p = Personaje("m", kit=(25, 40, 90), num="", pelo="raya", pelo_col=(58, 50, 46), piel=(232, 192, 160),
                  ojos=(60, 72, 92), pantalon=(26, 30, 46), medias=(26, 30, 46), ribete=(25, 40, 90)).build()
    ropa_calle(p)
    piezas = []
    if con_gorra:
        gorra(p, col=(25, 40, 90), visera=(20, 24, 40))
        piezas = [bpy.data.objects[n] for n in ("m_gorra", "m_visera", "m_boton_gorra")]
    mano = None
    if gorra_mano or con_gorra:
        h = world(bpy.data.objects["m_manoR"]).translation
        gm = mat("m_gorra_mano", srgb(25, 40, 90), 0.6, sheen=0.3)
        mano = sphere("m_gorra_en_mano", tuple(h + Vector((0.02, -0.1, -0.02))), (0.15, 0.13, 0.07), gm, p.el["R"])
        mano.rotation_euler = (math.radians(80), 0, 0)
        v = sphere("m_visera_en_mano", tuple(h + Vector((0.02, -0.12, -0.17))), (0.1, 0.018, 0.08),
                   mat("m_visera_mano_m", srgb(20, 24, 40), 0.5), p.el["R"])
        mano = [mano, v]
        for o in mano:
            o["escala"] = tuple(o.scale)
            if not gorra_mano:
                key(o, 1, scale=(0, 0, 0))
    return p, piezas, mano


def destello_ojos(p, f0, col=CIAN):
    """Un brillo de un instante en los ojos de M (pista para el capítulo 10)."""
    b = p.m_iris.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*srgb(*col), 1)
    s = b.inputs["Emission Strength"]
    for f, v in ((f0 - 1, 0.0), (f0 + 2, 4.0), (f0 + 6, 4.0), (f0 + 9, 0.0)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)


def balon_n(n, loc):
    b = balon(loc)
    b.name = n
    return b


# ------------------------------------------------------------------ escenas
def s_aterriza(sc, dur):
    ks = ["haaland", "mbappe", "messi", "cr7", "neymar", "lamine", "kane"]
    ps = {k: crack(k) for k in ks}
    estadio_noche()
    nv = nave(NAVE9, 0.38)
    bm = bpy.data.materials["nave_metal"].node_tree.nodes["Principled BSDF"]   # de noche reflejaba el césped
    bm.inputs["Metallic"].default_value = 0.0
    bm.inputs["Roughness"].default_value = 0.45
    bm.inputs["Base Color"].default_value = (*srgb(200, 205, 218), 1)
    for o in bpy.data.objects:
        if o.name.startswith("nave_luz"):
            o.scale = tuple(2.0 * v for v in o.scale)
    bpy.ops.object.light_add(type="POINT", location=tuple(NAVE9 + Vector((0, 0, -0.6))))
    bajo = bpy.context.active_object
    bajo.data.energy = 600
    bajo.data.color = (0.6, 0.95, 1.0)
    attach(bajo, nv)
    n, fl = F(dur), F(1.3)
    for f in range(1, n + 1, 2):                                        # baja y se queda flotando
        u = min(1.0, (f - 1) / max(1, fl - 1))
        z = NAVE9.z + 4.2 * (1 - u) ** 2 + 0.05 * math.sin(f * 0.35)
        key(nv, f, location=Vector((NAVE9.x, NAVE9.y, z)), rotation_euler=(0, 0, 0.18 * f / FPS))
    hz = haz_nave(NAVE9, alto=NAVE9.z - 0.25)
    hb = bpy.data.materials["haz_nave_m"].node_tree.nodes["Principled BSDF"]
    hb.inputs["Emission Strength"].default_value = 1.6
    hb.inputs["Alpha"].default_value = 0.1
    fa = F(1.55)
    key(hz, 1, scale=(0.001, 0.001, 1))
    key(hz, fl - 2, scale=(0.001, 0.001, 1))
    key(hz, fl + 3, scale=(1, 1, 1))
    key(hz, fa + 24, scale=(1, 1, 1))
    key(hz, fa + 31, scale=(0.001, 0.001, 1))                           # el haz se recoge al dejarlos
    for j, (k, p) in enumerate(ps.items()):                              # bajan dentro del haz
        x = -2.4 + 0.8 * j
        p.place(LEJOS, 0, 1)
        p.place(LEJOS, 0, fa + j - 1)
        p.place((x, NAVE9.y, 1.1), 0.0, fa + j)
        p.place((x, NAVE9.y, 0.0), 0.0, fa + j + 16)
        p.pose(fa + j, hips=(-0.15, 0.1), knees=(0.3, 0.2), shoulders=((0.1, 0.7), (0.1, -0.7)), elbows=(-0.3, -0.3))
        p.reposo(fa + j + 16)
        p.expresion(1, "sorpresa")
        p.expresion(fa + j + 18, "enfadado")
        vida(p, dur, 900 + j, skip=((0, dur),))
    destello(Vector((0, NAVE9.y, 0.4)), fa - 1, col=CIAN, tam=2.2, n="dd")
    camera(sc, "c1", 0, dur, (0.0, -3.4, 0.8), (0.0, -2.3, 1.45), (0.0, NAVE9.y, NAVE9.z + 2.8),
           (0.0, NAVE9.y, 1.05), lens=18)


def s_gradas(sc, dur):
    estadio_noche()
    marcador("TIERRA 0-0 DROIDES", (0.0, 14.3, 3.9), 6, size=0.2)
    camera(sc, "c1", 0, dur, (0.0, 11.3, 1.4), (0.0, 12.0, 1.6), (0.0, 20.0, 4.3), (0.0, 20.0, 4.6), lens=20)


def s_teleporte(sc, dur):
    ka = crack("kane")
    estadio_noche()
    n = F(dur)
    ka.place((0.9, 8.4, 0), 0.0, 1)
    ka.pose(1, hips=(-0.35, -0.35), knees=(0.35, 0.35), shoulders=((-0.3, 0.6), (-0.3, -0.6)), elbows=(-0.5, -0.5),
            lean=0.25, pelvis_z=-0.02)                                   # Kane de portero, agachado
    ka.expresion(1, "neutral")
    ka.mirar(1, -0.6, 0)
    r, ojos, boca = droide_bot("delantero", (-1.2, 5.6, 0.25), math.pi - 0.3, 0.95, CIAN)
    b = balon_n("balon_t", (-1.2, 6.0, 0.11))
    f1 = F(0.75)
    f2 = f1 + 5
    fk = f2 + 8
    destello(Vector((-1.2, 5.6, 1.2)), f1, col=CIAN, tam=0.6, n="d1")
    destello(Vector((-0.4, 7.0, 1.2)), f2, col=CIAN, tam=0.6, n="d2")
    key(r, 1, location=Vector((-1.2, 5.6, 0.25)), scale=(0.95,) * 3)
    key(r, f1, location=Vector((-1.2, 5.6, 0.25)), scale=(0.95,) * 3)
    key(r, f1 + 1, location=Vector((-1.2, 5.6, 0.25)), scale=(0.001,) * 3)
    key(r, f2 - 1, location=Vector((-0.4, 7.0, 0.25)), scale=(0.001,) * 3)
    key(r, f2, location=Vector((-0.4, 7.0, 0.25)), scale=(0.95,) * 3)
    key(b, 1, location=Vector((-1.2, 6.0, 0.11)), scale=(1, 1, 1))
    key(b, f1, location=Vector((-1.2, 6.0, 0.11)), scale=(1, 1, 1))
    key(b, f1 + 1, location=Vector((-1.2, 6.0, 0.11)), scale=(0.001,) * 3)
    key(b, f2 - 1, location=Vector((-0.35, 7.45, 0.11)), scale=(0.001,) * 3)
    key(b, f2, location=Vector((-0.35, 7.45, 0.11)), scale=(1, 1, 1))
    key(b, fk, location=Vector((-0.35, 7.45, 0.11)))
    key(b, fk + 6, location=Vector((-1.4, 9.9, 0.7)))
    key(b, fk + 12, location=Vector((-1.5, 10.3, 0.11)))
    key(b, n, location=Vector((-1.55, 10.35, 0.11)))
    ka.mirar(fk + 3, 0.7, 0)                                            # se da cuenta tarde
    ka.expresion(fk + 3, "sorpresa")
    ka.pose(fk + 6, hips=(-0.2, -0.2), knees=(0.2, 0.2), shoulders=((-1.2, 1.2), (-1.2, -1.2)), elbows=(-0.3, -0.3))
    marcador("0-1", (-0.3, 9.4, 3.25), fk + 12, size=0.5)
    vida(ka, dur, 910, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (-0.25, 2.4, 1.5), (-0.25, 2.8, 1.5), (-0.5, 8.2, 1.0), (-0.5, 8.4, 1.05), lens=22)


def s_brazos(sc, dur):
    cr = crack("cr7")
    estadio_noche()
    fk = F(0.85)
    yaw = math.pi                                                       # de espaldas, hacia la portería
    cr.place((0.4, 3.6, 0), yaw, 1)
    cr.reposo(1)
    cr.expresion(1, "enfadado")
    cr.correr(1, fk - 2, (0.4, 3.6, 0), (0.45, 4.6, 0), yaw=yaw, pasos_s=2.8)
    chute(cr, fk, (0.45, 4.6, 0), yaw)
    b = balon_n("balon_c", (0.35, 4.95, 0.11))
    C = Vector((-1.5, 8.6, 1.75))
    key(b, 1, location=Vector((0.35, 4.95, 0.11)))
    key(b, fk + 3, location=Vector((0.35, 4.95, 0.11)))
    key(b, fk + 13, location=C)
    key(b, F(dur), location=C + Vector((0.05, 0.05, 0.02)))
    r, ojos, boca = droide_bot("portero", (0.0, 8.5, 0.2), 0.0, 1.3, ROSA)
    flotar(r, 1, F(dur), (0.0, 8.5, 0.2), 0.04)
    izq, der = brazos_elasticos(r, fk + 2, fk + 11, largo=0.82, n="brazo")
    izq.rotation_euler = (0, math.radians(-73), 0)
    der.rotation_euler = (0, math.radians(40), 0)
    cr.expresion(fk + 14, "sorpresa")
    cr.pose(fk + 30, shoulders=((-2.6, 0.5), (-2.6, -0.5)), elbows=(-1.6, -1.6))   # manos a la cabeza
    cr.expresion(fk + 30, "enfadado")
    vida(cr, dur, 920, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (-0.3, 1.2, 1.45), (-0.3, 1.6, 1.45), (-0.5, 8.4, 1.4), lens=24)


def s_mente(sc, dur):
    ne = crack("neymar")
    estadio_noche()
    ne.place((0.5, 2.2, 0), 0.0, 1)
    ne.reposo(1)
    ne.expresion(1, "picaro")
    b = balon_n("balon_n", (0.5, 1.9, 0.11))
    D = Vector((-0.9, 3.0, 0.2))
    r, ojos, boca = droide_bot("defensa", tuple(D), math.radians(60), 1.0, AMARILLO)
    flotar(r, 1, F(3.45), tuple(D), 0.03)
    ondas_hacia((-0.75, 2.92, 1.88), (0.45, 2.25, 1.6), F(0.3), F(1.9))
    fb, fs = F(1.95), F(3.45)                                           # la fiesta dura lo que «encuentra fiesta»
    burbuja_fiesta((1.05, 2.1, 2.78), fb, fs, esc=0.85)
    bailar(ne, fb + 2, fs - 2, cada=6, amp=0.7)
    ne.expresion(fb + 2, "feliz")
    T = Vector((-0.55, 2.75, 0.11))                                     # el balón vuela hacia el droide
    key(b, 1, location=Vector((0.5, 1.9, 0.11)))
    key(b, fs, location=Vector((0.5, 1.9, 0.11)))
    key(b, fs + 5, location=T + Vector((0, 0, 0.35)))
    key(b, fs + 8, location=T)
    key(r, fs + 8, location=D)                                          # y se lo lleva por detrás de Neymar
    key(r, F(dur), location=Vector((1.5, 3.6, 0.2)))
    key(b, F(dur), location=Vector((1.85, 3.35, 0.11)))
    ne.reposo(fs)
    ne.expresion(fs + 3, "sorpresa")
    ne.mirar(fs + 3, -0.5, 0)
    ne.mirar(fs + 14, 0.5, 0)
    marcador("0-2", (-0.85, 3.6, 2.75), F(3.6), size=0.4)
    vida(ne, dur, 930, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.5, -1.5, 1.45), (0.45, -1.15, 1.5), (0.2, 2.6, 1.6), lens=22)


def s_descanso(sc, dur):
    ks = ("cr7", "messi", "mbappe", "haaland")
    ps = {k: crack(k) for k in ks}
    estadio_noche()
    n = F(dur)
    salidas = {"cr7": ((-0.45, 2.7), (-1, 0.1), 1.45), "messi": ((0.45, 2.7), (1, 0.1), 1.45),
               "mbappe": ((-0.45, 3.5), (-1, 0.75), 1.8), "haaland": ((0.45, 3.5), (1, 0.75), 1.8)}
    for j, (k, p) in enumerate(ps.items()):                            # cada uno con su balón, cada uno a lo suyo
        (x, y), d, dist = salidas[k]
        dv = Vector((d[0], d[1], 0)).normalized()
        yaw = math.atan2(dv.x, -dv.y)
        a, bb = Vector((x, y, 0)), Vector((x, y, 0)) + dv * dist
        p.place(tuple(a), yaw, 1)
        p.reposo(1)
        p.expresion(1, "enfadado")
        p.correr(2, n, tuple(a), tuple(bb), yaw=yaw, pasos_s=2.4)
        vida(p, dur, 940 + j, skip=((0, dur),))
        bal = balon_n(f"balon_{k}", tuple(a + dv * 0.4 + Vector((0, 0, 0.11))))
        for f in range(1, n + 1, 2):
            sc.frame_set(f)
            q = p.root.matrix_world.translation.copy()
            key(bal, f, location=Vector((q.x, q.y, 0.11)) + dv * 0.4, rotation_euler=(-f * 0.5 * dv.y, f * 0.5 * dv.x, 0))
    marcador("0-2", (0.0, 7.0, 3.0), 1, size=0.9)
    cartel("txt_descanso", "DESCANSO", (0.0, 7.0, 4.33), 3, size=0.55, col=(240, 240, 245))
    camera(sc, "c1", 0, dur, (0.0, -3.0, 3.4), (0.0, -2.6, 3.2), (0.0, 3.6, 1.0), lens=20)


def s_kane(sc, dur):
    ks = ("messi", "cr7", "neymar", "mbappe", "haaland")
    ps = {k: crack(k) for k in ks}
    ka = crack("kane")
    vestuario()
    for j, (k, p) in enumerate(ps.items()):                             # en el banco, mirando a Kane
        x = (-2.4, -1.5, -0.6, 1.4, 2.3)[j]
        p.place((x, 3.8, 0), 0.0, 1)
        sentado_banco(p, 1)
        p.expresion(1, "sorpresa")
        g = 0.3 * (1 if x < 0.3 else -1)
        p.mirar(1, g, -0.1)
        p.expresion(F(2.3) + j, "feliz")
        p.cabeza(F(2.5) + j, g, -0.25, 0)                               # asienten
        p.cabeza(F(2.8) + j, g, 0.1, 0)
        p.cabeza(F(3.1) + j, g, -0.2, 0)
        vida(p, dur, 950 + j)
    ka.place((0.3, 2.3, 0), 0.0, 1)
    ka.reposo(1)
    ka.expresion(1, "neutral")
    hablar(ka, F(0.3), F(dur) - 4, "neutral", "grito", cada=4)
    ka.pose(F(1.2), shoulders=((-0.9, 0.3), (0.05, -0.12)), elbows=(-0.5, -0.2))
    ka.pose(F(3.4), shoulders=((-1.3, 0.25), (-1.3, -0.25)), elbows=(-0.6, -0.6))       # «jugad juntos»: puños
    ka.expresion(F(3.4), "feliz")
    cartel("txt_juntos", "JUGAD JUNTOS", (0.05, 1.0, 2.5), F(3.5), size=0.26, col=AMARILLO)
    vida(ka, dur, 959)
    camera(sc, "c1", 0, dur, (0.05, -2.0, 1.55), (0.05, -1.7, 1.55), (0.0, 3.0, 1.3), lens=19)


def s_tunel(sc, dur):
    m, piezas, mano = hacer_m()
    ka, cr = crack("kane"), crack("cr7")
    tunel()
    n = F(dur)
    fw, fu, fsw, fd = F(1.9), F(2.4), F(2.65), F(3.0)
    m.place((0.0, 11.5, 0), 0.0, 1)
    m.reposo(1)
    m.correr(1, fw, (0.0, 11.5, 0), (0.0, 5.2, 0), yaw=0.0, pasos_s=1.6, amp=0.5)
    m.reposo(fw + 2)
    m.expresion(1, "neutral")
    m.pose(fu, shoulders=((0.05, 0.15), (-2.5, -0.3)), elbows=(-0.2, -1.6))           # mano a la gorra
    m.pose(fsw, shoulders=((0.05, 0.15), (-2.4, -0.45)), elbows=(-0.2, -1.4))
    for o in piezas:                                                    # la gorra pasa de la cabeza a la mano
        key(o, fsw - 1, scale=tuple(o.scale))
        key(o, fsw, scale=(0, 0, 0))
    for o in mano:
        key(o, fsw - 1, scale=(0, 0, 0))
        key(o, fsw, scale=tuple(o["escala"]))
    m.pose(fd, shoulders=((0.05, 0.15), (-1.0, -0.25)), elbows=(-0.2, -1.6))
    m.expresion(fd, "picaro")
    m.mirar(fd, 0, 0.05)
    destello_ojos(m, n - 12)
    cartel("txt_soym", "SOY M", (0.0, 4.6, 2.5), F(3.85), size=0.2, col=ROJO)
    for p, x, y in ((ka, -0.75, 1.4), (cr, 0.75, 1.5)):
        p.place((x, y, 0), math.pi, 1)
        p.reposo(1)
        p.expresion(1, "sorpresa")
    vida(m, dur, 960, skip=((0, dur),))
    bpy.ops.object.light_add(type="POINT", location=(0.6, 3.7, 2.0))
    cara = bpy.context.active_object
    cara.data.energy = 90
    cara.data.color = (1.0, 0.93, 0.85)
    camera(sc, "c1", 0, 2.2, (0.1, -0.6, 1.5), (0.1, -0.2, 1.5), (0.0, 8.0, 1.4), lens=22)
    camera(sc, "c2", 2.2, dur, (0.1, 1.6, 1.55), (0.08, 2.0, 1.57), (0.0, 5.2, 1.75), lens=26)


def s_pregunta(sc, dur):
    m, piezas, mano = hacer_m(con_gorra=False, gorra_mano=True)
    ks = ("messi", "cr7")
    ps = {k: crack(k) for k in ks}
    tunel()
    m.place((0.0, 4.3, 0), 0.0, 1)
    m.reposo(1)
    m.pose(1, shoulders=((0.05, 0.15), (-1.0, -0.25)), elbows=(-0.2, -1.6))
    m.expresion(1, "picaro")
    for j, (k, x, y) in enumerate((("messi", -1.0, 4.6), ("cr7", 1.0, 4.6))):
        p = ps[k]
        yaw = math.atan2(-x, -(4.3 - y))                                # de cara a M: (sin θ, −cos θ)
        p.place((x, y, 0), yaw, 1)
        p.reposo(1)
        p.expresion(1, "sorpresa")
        vida(p, dur, 970 + j)
    cartel("txt_preg", "¿POR QUÉ SE\nESCONDÍA M?", (0.0, 2.6, 2.4), F(0.3), size=0.11, col=CIAN)
    vida(m, dur, 979)
    bpy.ops.object.light_add(type="POINT", location=(0.0, 3.2, 2.1))
    cara = bpy.context.active_object
    cara.data.energy = 80
    camera(sc, "c1", 0, dur, (0.0, 0.8, 1.5), (0.0, 0.9, 1.51), (0.0, 4.3, 1.85), lens=22)


ESCENAS = {"aterriza": s_aterriza, "gradas": s_gradas, "teleporte": s_teleporte, "brazos": s_brazos,
           "mente": s_mente, "descanso": s_descanso, "kane": s_kane, "tunel": s_tunel, "pregunta": s_pregunta}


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
