"""«6 DATOS de LaLiga que parecen FALSOS». Short de solo datos, con el pipeline 3D pro.
Uso: python -m ytauto.b3d.video_datos SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]

Cada dato tiene su escena: números holográficos que aparecen con rebote, balones con física real
(fisica.Balon) y personajes caricaturizados. Los porteros y el campeón son personajes genéricos."""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import attach, key, mat, srgb
from .escenario import balon
from .famosos import FAMOSOS
from .fisica import Balon, apoyar_cuerpo
from .personaje import Personaje
from .pulido import finalizar
from .video_penalti import FPS, F, camera, celebrar, chute, encoger, vida

PORTERIA_Y = 9.0            # estadio girado: portería y grada llena detrás de los jugadores (+Y)
PERSONAJES: list = []
AMARILLO, NARANJA, BLANCO, CIAN = (255, 210, 0), (255, 130, 20), (255, 255, 255), (60, 210, 255)


# ------------------------------------------------------------------ utilidades
def crack(k):
    p = FAMOSOS[k]()
    PERSONAJES.append(p)
    return p


def generico(n, kit, num, pelo, pc, piel, guantes=False, pantalon=(25, 25, 30), ribete=(250, 250, 250)):
    p = Personaje(n, kit=kit, num=num, pelo=pelo, pelo_col=pc, piel=piel, guantes=guantes, pantalon=pantalon,
                  medias=kit, ribete=ribete).build()
    PERSONAJES.append(p)
    return p


def texto(nombre, txt, loc, f_in, size=0.4, col=AMARILLO, f_out=None):
    """Rótulo holográfico con rebote al entrar (y salida opcional)."""
    t = rotulo(nombre, txt, loc, f_in, size=size, col=col)
    t.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2
    t.data.extrude = 0.02
    if f_out:
        key(t, f_out, scale=(1, 1, 1))
        key(t, f_out + 4, scale=(0, 0, 0))
    return t


def copa(nombre, loc, s=1.0):
    """Trofeo dorado genérico: peana, pie, copa y dos asas."""
    oro = mat("oro", srgb(255, 196, 40), 0.18, coat=0.6)
    try:
        oro.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    except KeyError:
        pass
    base = mat("peana", srgb(30, 30, 34), 0.4)
    x, y, z = loc
    bpy.ops.object.empty_add(location=loc)
    root = bpy.context.active_object
    root.name = nombre
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.09 * s, depth=0.08 * s, location=(x, y, z + 0.04 * s))
    parts.append((bpy.context.active_object, base))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025 * s, depth=0.14 * s, location=(x, y, z + 0.15 * s))
    parts.append((bpy.context.active_object, oro))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11 * s, location=(x, y, z + 0.3 * s))
    o = bpy.context.active_object
    o.scale = (1, 1, 1.15)
    parts.append((o, oro))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.1 * s, depth=0.06 * s, location=(x, y, z + 0.41 * s))
    parts.append((bpy.context.active_object, oro))
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06 * s, minor_radius=0.012 * s,
                                         location=(x + sx * 0.12 * s, y, z + 0.32 * s), rotation=(math.radians(90), 0, 0))
        parts.append((bpy.context.active_object, oro))
    for o, m in parts:
        o.data.materials.append(m)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth()
        attach(o, root)
    return root


def en_mano(obj, p, lado="R"):
    """Pega un objeto a la mano del personaje (construido en el origen, antes de colocarlo)."""
    mano = bpy.data.objects.get(f"{p.n}_mano{lado}")
    w = mano.matrix_world.translation if mano else Vector((0.4, 0, 0.8))
    obj.location = (w.x, w.y - 0.05, w.z - 0.02)
    bpy.context.view_layer.update()
    attach(obj, p.el[lado])
    return obj


def saltitos(p, f0, f1, loc, yaw=0.0, alto=0.22, cada=0.45):
    """Saltos de alegría en el sitio (parábola por salto, brazos arriba)."""
    n = max(1, int(cada * FPS))
    f = f0
    while f + n <= f1:
        for j in range(n + 1):
            u = j / n
            p.place((loc[0], loc[1], alto * 4 * u * (1 - u)), yaw, f + j)
        p.pose(f, knees=(0.6, 0.6), hips=(-0.4, -0.4), shoulders=((-0.3, 1.0), (-0.3, -1.0)), elbows=(-0.3, -0.3))
        p.pose(f + n // 2, knees=(0.1, 0.1), shoulders=((-0.2, 2.7), (-0.2, -2.7)), elbows=(-0.1, -0.1))
        f += n


def lluvia(n, centro, ancho, f0, f1, seed=1, altura=(6, 11)):
    """n balones que caen del cielo con física (botes, rodadura) dentro de la zona dada."""
    rng = random.Random(seed)
    for i in range(n):
        x = centro[0] + rng.uniform(-ancho[0], ancho[0])
        y = centro[1] + rng.uniform(-ancho[1], ancho[1])
        z = rng.uniform(*altura)
        b = balon((x, y, z))
        b.name = f"bl_{i}"
        fb = f0 + int((f1 - f0) * i / max(1, n))
        bal = Balon(b, fps=FPS)
        bal.sujetar(1, fb - 1, lambda f, x=x, y=y, z=z: (x, y, z + 40))    # escondido arriba hasta su turno
        bal.sujetar(fb, fb, lambda f, x=x, y=y, z=z: (x, y, z))
        bal.patada(fb + 1, (rng.uniform(-1, 1), rng.uniform(-1, 1), -2.0), spin=(rng.uniform(-6, 6), 0, 0))
        bal.simular(1, f1 + 40)


def montones(n, centro, radio, alto, seed=2):
    """Montaña de balones (copias enlazadas de una sola malla: barato de renderizar)."""
    rng = random.Random(seed)
    b0 = balon((0, 0, -5))
    b0.name = "monton_0"
    for i in range(n):
        u = rng.random() ** 0.6
        r = radio * (1 - u) + 0.05
        a = rng.uniform(0, 2 * math.pi)
        z = alto * u + 0.11
        o = bpy.data.objects.new(f"monton_{i + 1}", b0.data)
        bpy.context.collection.objects.link(o)
        o.location = (centro[0] + r * math.cos(a), centro[1] + r * math.sin(a), z)
        o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
    return alto


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    ks = (("cr7", -1.65, 0.4), ("messi", -0.55, 0.0), ("vini", 0.55, 0.0), ("lamine", 1.65, 0.4))
    ps = {k: crack(k) for k, _, _ in ks}
    estadio_lleno()
    texto("t6", "6 DATOS", (0, 0.4, 3.05), F(0.15), size=0.62)
    texto("tl", "LALIGA", (0, 0.4, 2.5), F(0.5), size=0.34, col=BLANCO)
    for j, (k, x, y) in enumerate(ks):
        p = ps[k]
        p.place((x, y, 0), 0, 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        p.cabeza(F(0.2), 0, 0.3, 0)                               # miran el rótulo
        p.expresion(F(0.3) + j, "sorpresa")
        p.cabeza(F(1.4), 0, 0.0, 0)
        p.expresion(F(1.6) + j, "feliz")
        saltitos(p, F(1.5) + 2 * j, F(dur) - 2, (x, y), alto=0.18 + 0.04 * j)
        vida(p, dur, 500 + j, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.0, -6.0, 1.2), (0.0, -4.3, 1.3), (0, 0.4, 1.7), (0, 0.4, 1.8), lens=20)


def s_cr7(sc, dur):
    cr = crack("cr7")
    estadio_lleno()
    st = (0.5, -1.6, 0)
    cr.place(st, math.pi, 1)
    cr.reposo(1)
    cr.expresion(1, "enfadado")
    # cuatro chutes seguidos a la portería (en +Y), cada balón con su física
    tiros = (F(0.5), F(1.6), F(2.7), F(3.8))
    rng = random.Random(7)
    for i, fk in enumerate(tiros):
        b = balon((0.45, -1.15, 0.11))
        b.name = f"tiro_{i}"
        bal = Balon(b, fps=FPS)
        bal.sujetar(1, fk - 1, lambda f: (0.45, -1.15, 0.11 if f >= 1 else 0.11))
        tx = rng.uniform(-2.6, 2.6)
        bal.patada(fk + 1, (tx * 0.9, 21.0, rng.uniform(2.0, 4.5)), spin=(-20, 0, rng.uniform(-6, 6)))
        bal.simular(1, F(dur))
        # los balones que esperan su turno no se ven: escala 0 hasta que «aparece» a sus pies
        key(b, 1, scale=(0, 0, 0) if i else (1, 1, 1))
        if i:
            key(b, tiros[i - 1] + 3, scale=(0, 0, 0))
            key(b, tiros[i - 1] + 7, scale=(1, 1, 1))
        chute(cr, fk - 2, st, math.pi)
        cr.reposo(fk + 10)
    cr.expresion(tiros[-1] + 8, "feliz")
    # «Siu»: salto con giro y brazos abajo
    fs = tiros[-1] + 14
    for j in range(13):
        u = j / 12
        cr.place((st[0], st[1], 0.55 * 4 * u * (1 - u)), math.pi + math.pi * u, fs + j)
    cr.pose(fs, knees=(0.8, 0.8), hips=(-0.6, -0.6), shoulders=((-0.3, 1.4), (-0.3, -1.4)), elbows=(-0.2, -0.2))
    cr.pose(fs + 6, knees=(0.1, 0.1), shoulders=((-0.1, 2.4), (-0.1, -2.4)), elbows=(0, 0))
    cr.pose(fs + 13, knees=(0.5, 0.5), hips=(-0.3, -0.3), shoulders=((0.2, 0.35), (0.2, -0.35)), elbows=(0, 0),
            lean=-0.1)
    texto("tg", "311 GOLES", (-0.6, -2.4, 2.35), F(1.7), size=0.36)
    texto("tp", "292 PARTIDOS", (-0.6, -2.4, 1.9), F(3.3), size=0.26, col=BLANCO)
    vida(cr, dur, 510, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (2.4, -5.0, 1.3), (2.0, -5.6, 1.5), (0.2, -1.6, 1.5), (0.0, -1.8, 1.7), lens=22)


def s_messi(sc, dur):
    me = crack("messi")
    estadio_lleno()
    alto = montones(520, (0, 0.4), 1.25, 1.5)
    top = (0.0, 0.4, alto - 0.02)
    me.place(top, 0, 1)
    me.reposo(1)
    me.expresion(1, "picaro")
    # saluda desde lo alto de la montaña de balones
    for k, f in enumerate(range(F(0.6), F(dur), 8)):
        w = 1 if k % 2 else -1
        me.pose(f, shoulders=((-0.1, 0.4), (-0.2, -(2.5 + 0.25 * w))), elbows=(-0.2, -0.5 - 0.5 * w))
    me.expresion(F(3.0), "feliz")
    texto("tm", "474 GOLES", (0, -0.6, alto + 2.4), F(0.9), size=0.46)
    texto("ta", "1 POR SEMANA = 9 AÑOS", (0, -0.6, alto + 1.95), F(4.2), size=0.2, col=CIAN)
    vida(me, dur, 520)
    camera(sc, "c1", 0, dur, (-2.0, -5.6, 0.6), (1.8, -5.4, 1.6), (0, 0.4, alto + 0.6), (0, 0.4, alto + 1.2),
           lens=20)


def s_madrid(sc, dur):
    estadio_lleno()
    vi = generico("blanco7", (246, 246, 250), "7", "rapado", (38, 26, 18), (222, 168, 128),
                  ribete=(200, 170, 40))
    vi.place((-1.3, PORTERIA_Y - 5.5, 0), 0, 1)
    vi.reposo(1)
    vi.expresion(1, "sorpresa")
    vi.cabeza(F(0.5), 0.5, 0.25, 0)
    vi.expresion(F(2.0), "feliz")
    saltitos(vi, F(2.0), F(dur) - 2, (-1.3, PORTERIA_Y - 5.5), alto=0.2)
    # lluvia de balones dentro de la portería
    lluvia(40, (0, PORTERIA_Y - 0.6), (3.2, 0.5), F(0.2), F(dur * 0.85), seed=3)
    texto("t121", "121 GOLES", (0.6, PORTERIA_Y - 6.5, 2.7), F(0.8), size=0.5)
    texto("t3", "+3 POR PARTIDO", (0.6, PORTERIA_Y - 6.5, 2.2), F(3.2), size=0.26, col=CIAN)
    vida(vi, dur, 530, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.8, PORTERIA_Y - 11.5, 1.1), (0.4, PORTERIA_Y - 10.0, 1.6), (0, PORTERIA_Y - 2, 1.6),
           (0, PORTERIA_Y - 2, 1.9), lens=20)


def s_goleada(sc, dur):
    estadio_lleno()
    gk = generico("gk31", (40, 40, 48), "1", "raya", (60, 40, 25), (240, 200, 170), guantes=True)
    gy = PORTERIA_Y - 0.9
    # doce balones ya dentro de la red
    rng = random.Random(12)
    for i in range(12):
        balon((rng.uniform(-3.3, 3.3), PORTERIA_Y + rng.uniform(-0.3, 0.6), 0.11))
    gk.place((0.0, gy, 0), 0, 1)
    gk.reposo(1)
    gk.expresion(1, "sorpresa")
    # busca el balón: mira a un lado, al otro, detrás, se rasca la cabeza
    pasos = [(0.0, 0.0), (1.4, -0.6), (-1.2, 0.5), (0.4, 1.8)]
    f = F(1.0)
    for k, (dx, giro) in enumerate(pasos):
        if k:
            gk.correr(f, f + 12, (pasos[k - 1][0], gy, 0), (dx, gy, 0), yaw=-math.copysign(math.pi / 2, dx - pasos[k - 1][0]),
                      pasos_s=2.2, amp=0.45)
            f += 12
        gk.place((dx, gy, 0), giro, f)
        gk.cabeza(f + 2, -giro * 0.6, -0.2, 0)
        gk.pose(f + 2, shoulders=((-0.5, 0.2), (-2.9, -0.4)), elbows=(-0.2, -1.8))      # mano a la frente
        gk.place((dx, gy, 0), giro, f + 18)
        f += 22
    gk.expresion(F(3.5), "enfadado")
    encoger(gk, F(dur) - 10)
    gk.expresion(F(dur) - 10, "sorpresa")
    texto("tres", "12 - 1", (0, PORTERIA_Y - 2.6, 2.75), F(0.7), size=0.7)
    texto("tequ", "ATHLETIC · BARÇA", (0, PORTERIA_Y - 2.6, 2.2), F(1.4), size=0.24, col=BLANCO)
    texto("tano", "1931", (0, PORTERIA_Y - 2.6, 1.9), F(2.6), size=0.24, col=CIAN)
    vida(gk, dur, 540, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.0, PORTERIA_Y - 6.6, 1.2), (0.0, PORTERIA_Y - 5.6, 1.4), (0, PORTERIA_Y - 1, 1.6),
           (0, PORTERIA_Y - 1, 1.6), lens=22)


def s_zamora(sc, dur):
    gk = generico("gkz", (30, 170, 90), "1", "rapado", (30, 24, 20), (236, 196, 160), guantes=True)
    c = copa("zamora", (0, 0, 0), s=1.2)
    en_mano(c, gk, "R")
    estadio_lleno()
    gk.place((0, 0.3, 0), 0, 1)
    gk.reposo(1)
    gk.expresion(1, "feliz")
    gk.pose(F(0.5), shoulders=((0.1, 0.3), (-2.9, -0.15)), elbows=(-0.2, -0.1))          # levanta la copa
    gk.pose(F(2.6), shoulders=((0.1, 0.3), (-2.9, -0.15)), elbows=(-0.2, -0.1))
    gk.expresion(F(2.8), "neutral")
    gk.pose(F(3.4), shoulders=((-0.5, 0.5), (-0.9, -0.4)), elbows=(-1.4, -1.6))          # la mira: solo una
    gk.cabeza(F(3.4), 0.25, -0.2, 0)
    gk.expresion(F(3.6), "sorpresa")
    texto("tz", "1 ZAMORA", (0, -0.6, 2.75), F(0.9), size=0.48)
    texto("tu", "UNO.", (0, -0.6, 2.25), F(3.6), size=0.3, col=CIAN)
    vida(gk, dur, 550)
    camera(sc, "c1", 0, dur, (-0.6, -4.2, 1.0), (0.3, -3.6, 1.3), (0, 0.3, 1.7), (0, 0.3, 1.8), lens=22)


def s_valencia(sc, dur):
    va = generico("val", (250, 250, 250), "10", "rizos", (30, 20, 14), (225, 180, 140), ribete=(255, 130, 20),
                  pantalon=(20, 20, 24))
    c = copa("liga", (0, 0, 0), s=1.5)
    en_mano(c, va, "R")
    estadio_lleno()
    va.place((0, 0.2, 0), 0, 1)
    va.reposo(1)
    va.expresion(1, "feliz")
    va.pose(F(0.4), shoulders=((-0.2, 1.0), (-2.9, -0.15)), elbows=(-0.2, -0.1))
    saltitos(va, F(0.8), F(dur) - 2, (0, 0.2), alto=0.25, cada=0.5)
    for f in range(F(0.8), F(dur) - 2, 6):                   # en cada salto mantiene la copa arriba
        va.pose(f + 3, knees=(0.1, 0.1), shoulders=((-0.2, 2.6), (-2.95, -0.1)), elbows=(-0.1, -0.1))
    texto("tv", "VALENCIA", (0, -0.7, 3.25), F(0.6), size=0.42, col=NARANJA)
    texto("t04", "2004", (0, -0.7, 2.7), F(2.6), size=0.5)
    vida(va, dur, 560, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.0, -4.8, 0.7), (0.0, -4.1, 1.1), (0, 0.2, 1.7), (0, 0.2, 1.9), lens=22)


def s_cierre(sc, dur):
    ks = (("cr7", -1.65, 0.4), ("messi", -0.55, 0.0), ("vini", 0.55, 0.0), ("lamine", 1.65, 0.4))
    ps = {k: crack(k) for k, _, _ in ks}
    estadio_lleno()
    texto("tq", "¿CUÁNTOS SABÍAS?", (0, 0.4, 2.6), F(0.1), size=0.36)
    for j, (k, x, y) in enumerate(ks):
        p = ps[k]
        p.place((x, y, 0), 0, 1)
        p.expresion(1, ("picaro", "feliz", "picaro", "feliz")[j])
        p.pose(1, shoulders=((0.05, 0.12), (-1.5, -0.1)), elbows=(-0.2, -0.1))         # señalan a cámara
        p.pose(F(dur * 0.5), shoulders=((0.05, 0.12), (-1.45, -0.15)), elbows=(-0.25, -0.1))
        vida(p, dur, 570 + j)
    camera(sc, "c1", 0, dur, (0.0, -4.6, 1.3), (0.0, -4.0, 1.35), (0, 0.4, 1.6), lens=20)


ESCENAS = {"gancho": s_gancho, "cr7": s_cr7, "messi": s_messi, "madrid": s_madrid, "goleada": s_goleada,
           "zamora": s_zamora, "valencia": s_valencia, "cierre": s_cierre}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    n = F(dur)
    sc.frame_end = n
    finalizar(sc, FPS, n, rw, rh, 12, contacto=lambda: print(
        "HUNDIMIENTO", name, round(apoyar_cuerpo(sc, PERSONAJES, 1, n), 3), flush=True))
    if os.environ.get("B3D_MUESTRAS"):
        sc.cycles.samples = int(os.environ["B3D_MUESTRAS"])
    if os.environ.get("B3D_REANUDAR"):
        sc.render.use_overwrite = False
        sc.render.use_placeholder = True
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
