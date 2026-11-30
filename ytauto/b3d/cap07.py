"""«La Concentración», capítulo 7: Las habilidades. Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.cap07 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import all_fcurves, apoyar_pies, key, mat, setup_render, sphere, srgb
from .pulido import finalizar
from .droides import droide
from .famosos import FAMOSOS, barba
from .personaje import Personaje
from .video_anime import hablar
from .video_penalti import FPS, F, bola, camera, celebrar, chute, vida
from .escenario import balon

PORTERIA_Y = 9.0
HOLO = {"tele": ((-2.1, 5.6, 0.9), (0, 230, 255), "TELETRANSPORTE"),
        "brazos": ((0.0, 5.9, 0.9), (255, 60, 220), "BRAZOS\nELÁSTICOS"),
        "mente": ((2.1, 5.6, 0.9), (255, 220, 0), "LEE\nMENTES")}


# ------------------------------------------------------------------ personajes y atrezo
def mister(n="mister"):
    """El Míster: entrenador inventado. Chándal oscuro, pelo y barba canosos, silbato al cuello."""
    p = Personaje(n, kit=(34, 40, 58), num="", pelo="raya", pelo_col=(170, 170, 172), piel=(236, 196, 166),
                  ojos=(70, 80, 95), pantalon=(34, 40, 58), medias=(34, 40, 58), ribete=(255, 200, 0)).build()
    barba(p, (176, 176, 178), grosor=0.012, densa=False, perilla=True)
    plata = mat(n + "_silbato_m", srgb(220, 222, 228), 0.15, coat=0.6)
    sphere(n + "_silbato", (0.0, -0.36, 1.22), (0.05, 0.035, 0.035), plata, p.neck)
    return p


def crack(k):
    return FAMOSOS[k]() if k != "mister" else mister()


def holo(clave, f_in=1, texto=True, flota=True):
    """Droide-holograma flotando con aro de color y su rótulo."""
    loc, col, txt = HOLO[clave]
    r, ojos, boca = droide("holo_" + clave, loc, 1.15)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.045, location=(0, 0, 0.72))
    aro = bpy.context.active_object
    aro.name = "aro_" + clave
    aro.data.materials.append(mat("aro_m_" + clave, srgb(*col), 0.3, emit=14.0))
    aro.parent = r
    if texto:
        rotulo("txt_" + clave, txt, (loc[0], loc[1] - 0.6, loc[2] + 2.85), f_in, size=0.3, col=col)
    for i, f in enumerate(range(1, 400 if flota else 0, 12)):  # flotan
        key(r, f, location=Vector((loc[0], loc[1], loc[2] + 0.08 * math.sin(i * 1.3 + loc[0]))))
    return r, ojos


def destello(loc, f, col=(0, 230, 255), tam=0.9, n="destello"):
    """Bola de luz que se expande y desaparece en 6 fotogramas."""
    s = sphere(n, loc, (0.01,) * 3, mat(n + "_m", srgb(*col), 0.3, emit=30.0))
    s.visible_shadow = False
    key(s, max(1, f - 1), scale=(0.001,) * 3)
    key(s, f + 2, scale=(tam,) * 3)
    key(s, f + 6, scale=(0.001,) * 3)
    return s


def brazos_elasticos(r, f0, f1, largo=2.2, n="brazo"):
    """Dos brazos-cilindro salen de los hombros del droide y se estiran hacia arriba."""
    m = mat(n + "_m", srgb(255, 60, 220), 0.3, emit=4.0)
    out = []
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.07, depth=1.0, location=(0, 0, 0))
        c = bpy.context.active_object
        c.name = f"{n}{sx}"
        c.data.materials.append(m)
        c.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0.5)))    # pivote en la base
        c.parent = r
        c.location = (sx * 0.5, 0, 1.15)
        c.rotation_euler = (0, sx * math.radians(18), 0)
        key(c, 1, scale=(1, 1, 0.001))
        key(c, f0, scale=(1, 1, 0.001))
        key(c, f1, scale=(1, 1, largo))
        mano = sphere(f"{n}_mano{sx}", (0, 0, 1.0), (0.13, 0.13, 0.13), m)
        mano.parent = c
        out.append(c)
    return out


def ondas(origen, f0, f1, col=(255, 220, 0), n="onda", dir_y=-1):
    """Aros que salen del droide hacia delante (lee mentes)."""
    m = mat(n + "_m", srgb(*col), 0.3, emit=10.0)
    for i, f in enumerate(range(f0, f1, 8)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.02, location=origen)
        t = bpy.context.active_object
        t.name = f"{n}{i}"
        t.rotation_euler = (math.pi / 2, 0, 0)
        t.data.materials.append(m)
        t.visible_shadow = False
        o = Vector(origen)
        key(t, 1, scale=(0.001,) * 3, location=o)
        key(t, f, scale=(0.001,) * 3, location=o)
        key(t, f + 1, scale=(1, 1, 1), location=o)
        key(t, f + 14, scale=(3, 3, 3), location=o + Vector((0, 1.6 * dir_y, 0)))
        key(t, f + 15, scale=(0.001,) * 3, location=o + Vector((0, 1.6 * dir_y, 0)))


def seguir_x(sc, cm, p, n, dx=0.0):
    """Cámara y objetivo siguen la x real del personaje (la carrera no es lineal)."""
    tr = bpy.data.objects[cm.name + "_mira"]
    xs = []
    for f in range(1, n + 1):
        sc.frame_set(f)
        xs.append(p.root.matrix_world.translation.x)
    for f, x in enumerate(xs, start=1):
        cm.location.x = x + dx
        cm.keyframe_insert("location", index=0, frame=f)
        tr.location.x = x + dx * 0.3
        tr.keyframe_insert("location", index=0, frame=f)


def fila(ps, xs, y=1.6, yaw=0.0):
    for (k, p), x in zip(ps.items(), xs):
        p.place((x, y, 0), yaw, 1)
        p.reposo(1)
        p.expresion(1, "neutral")


# ------------------------------------------------------------------ escenas
def s_pantalla(sc, dur):
    """Gancho: plano pegado al droide-holograma y la cámara se aleja hasta ver a los jugadores de espaldas."""
    ps = {k: crack(k) for k in ("messi", "cr7", "mbappe", "lamine", "vini")}
    estadio_lleno()
    for k in HOLO:
        holo(k, F(0.5 + 0.3 * list(HOLO).index(k)))
    xs = (-1.9, -0.95, 0.0, 0.95, 1.9)
    fila(ps, xs, y=1.4, yaw=math.pi)
    for j, p in enumerate(ps.values()):
        p.mirar(1, 0, 0.3)
        p.cabeza(1, 0, 0.2, 0)
        vida(p, dur, 500 + j)
    camera(sc, "c1", 0, dur, (0.0, 3.4, 3.2), (0.0, -1.2, 2.2), (0.0, 5.9, 2.9), (0.0, 4.6, 2.6), lens=20)


def s_poderes(sc, dur):
    estadio_lleno()
    rt, _ = holo("tele", texto=False, flota=False)
    key(rt, 1, location=Vector(HOLO["tele"][0]))
    rb, _ = holo("brazos", texto=False)
    rm, ojos_m = holo("mente", texto=False)
    t1, t2, t3 = F(dur * 0.12), F(dur * 0.42), F(dur * 0.7)
    # 1) teletransporte: desaparece con destello y aparece más cerca
    lt = Vector(HOLO["tele"][0])
    nueva = Vector((-1.2, 3.2, 1.1))
    destello(lt + Vector((0, 0, 1.6)), t1, n="d1")
    key(rt, t1, scale=(1.15,) * 3, location=lt)
    key(rt, t1 + 1, location=lt)
    key(rt, t1 + 1, scale=(0.001,) * 3)
    key(rt, t1 + 5, scale=(0.001,) * 3, location=nueva)
    destello(nueva + Vector((0, 0, 1.6)), t1 + 6, n="d2")
    key(rt, t1 + 7, scale=(1.15,) * 3)
    for f in range(t1 + 8, F(dur) + 1, 12):
        key(rt, f, location=nueva)
    # 2) brazos elásticos
    brazos_elasticos(rb, t2, t2 + 10, largo=2.4)
    # 3) lee mentes: ondas hacia cámara
    ondas(tuple(Vector(HOLO["mente"][0]) + Vector((0, -0.4, 1.9))), t3, F(dur), n="om")
    camera(sc, "c1", 0, dur, (0.0, -0.4, 2.0), (0.0, 0.0, 2.1), (0.0, 4.8, 2.3), lens=20)


def s_mister(sc, dur):
    ps = {k: crack(k) for k in ("messi", "cr7", "mbappe", "lamine", "vini")}
    mi = mister()
    estadio_lleno()
    xs = (-1.9, -0.95, 0.0, 0.95, 1.9)
    fila(ps, xs, y=2.2)
    a, b = (-3.2, 0.2, 0), (-0.2, 0.2, 0)
    mi.place(a, math.radians(-90), 1)
    mi.expresion(1, "enfadado")
    fl = F(dur * 0.4)
    mi.correr(1, fl, a, b, yaw=math.radians(-90), pasos_s=1.6, amp=0.5)
    mi.place(b, math.pi, fl + 4)                              # se planta mirando a los jugadores
    mi.reposo(fl + 4)
    mi.pose(fl + 8, shoulders=((-1.5, 0.12), (0.05, -0.12)), elbows=(-0.1, -0.2))       # señala
    hablar(mi, fl + 6, F(dur) - 4, "enfadado", "grito", cada=4)
    for j, p in enumerate(ps.values()):
        p.mirar(F(0.6), -0.4, 0)
        p.mirar(fl, 0, 0)
        p.expresion(fl + 8 + 2 * j, "sorpresa")
        vida(p, dur, 510 + j)
    vida(mi, dur, 519)
    camera(sc, "c1", 0, dur, (3.0, -0.4, 1.8), (2.7, -0.1, 1.8), (-0.6, 1.2, 1.6), (-0.2, 1.2, 1.6), lens=22)


def s_messi(sc, dur):
    me = crack("messi")
    estadio_lleno()
    rm, _ = holo("mente", texto=False, flota=False)
    key(rm, 1, location=Vector((1.6, 3.6, 0.3)))
    for f in range(13, F(dur) + 1, 12):
        key(rm, f, location=Vector((1.6, 3.6, 0.3)))
    rotulo("txt_q", "???", (1.6, 3.0, 2.85), F(dur * 0.45), size=0.5, col=(255, 220, 0))
    ball = balon((0, 0, 0.11))
    pts = [(-0.6, -4.5, 0), (0.6, -1.5, 0), (-0.5, 1.2, 0), (0.4, 3.4, 0)]
    yaws = [math.radians(180 - 22), math.radians(180 + 22), math.radians(180 - 22)]
    me.place(pts[0], yaws[0], 1)
    me.expresion(1, "neutral")
    ojos_t = F(dur * 0.1)
    t_reg = dur * 0.62
    for i in range(3):
        f0, f1 = F(t_reg * i / 3) + (1 if i == 0 else 0), F(t_reg * (i + 1) / 3)
        me.correr(f0, f1, pts[i], pts[i + 1], yaw=yaws[i], pasos_s=2.6)
        for f in range(f0, f1 + 1, 2):
            u = (f - f0) / max(1, f1 - f0)
            q = Vector(pts[i]).lerp(Vector(pts[i + 1]), u)
            bola(ball, f, (q.x + 0.05, q.y + 0.4, 0.11), ((f * 0.5), 0, 0))
    fk = F(t_reg) + 2
    chute(me, fk - 3, pts[-1], math.radians(170))
    a, b = Vector((pts[-1][0] + 0.05, pts[-1][1] + 0.4, 0.11)), Vector((-1.3, PORTERIA_Y + 0.6, 0.7))
    for i in range(1, 11, 2):
        u = i / 10
        bola(ball, fk + i, tuple(a.lerp(b, u)), (u * 25, 0, 0))
    bola(ball, fk + 20, (-1.1, PORTERIA_Y + 0.9, 0.11))
    me.expresion(ojos_t, "feliz")
    vida(me, dur, 520)
    camera(sc, "c1", 0, dur, (0.8, -7.0, 1.5), (0.6, -0.5, 1.6), (0.0, -3.0, 1.0), (0.0, 4.5, 1.2), lens=26)


def s_cr7(sc, dur):
    cr = crack("cr7")
    estadio_lleno()
    rb, _ = holo("brazos", texto=False, flota=False)
    db = Vector((1.5, 3.5, 0.2))
    for f in range(1, F(dur) + 1, 12):
        key(rb, f, location=db)
    brazos_elasticos(rb, F(0.2), F(0.7), largo=1.6)
    st = Vector((-0.55, 3.0, 0))
    cr.place(tuple(st), 0.0, 1)
    cr.reposo(1)
    cr.expresion(1, "enfadado")
    fs, fa, fl = F(dur * 0.3), F(dur * 0.45), F(dur * 0.62)
    cr.pose(fs, knees=(1.0, 1.0), hips=(-0.8, -0.8), shoulders=((0.5, 0.4), (0.5, -0.4)), elbows=(-0.3, -0.3), lean=0.2)
    for f in range(fs + 1, fl + 1):
        u = (f - fs) / (fl - fs)
        cr.place((st.x, st.y, 1.35 * math.sin(math.pi * u)), 0.0, f)
    cr.pose(fa, knees=(0.6, 0.2), hips=(-0.4, 0.3), shoulders=((0.1, 1.0), (0.1, -1.0)), elbows=(-0.6, -0.6), lean=-0.1)
    cr.pose(fl + 2, knees=(0.7, 0.7), hips=(-0.5, -0.5), shoulders=((0.1, 0.5), (0.1, -0.5)), elbows=(-0.3, -0.3))
    cr.reposo(fl + 8)
    cr.expresion(fa, "grito")
    cr.expresion(fl + 6, "feliz")
    # centro desde la izquierda que remata de cabeza hacia la portería
    ball = balon((-7.0, 3.0, 1.0))
    cabeza = Vector((st.x, st.y - 0.05, 1.35 + 2.0))
    for i, f in enumerate(range(1, fa + 1, 2)):
        u = (f - 1) / max(1, fa - 1)
        q = Vector((-7.0, 3.0, 1.0)).lerp(cabeza, u)
        bola(ball, f, (q.x, q.y, q.z + 1.6 * math.sin(math.pi * u)), (0, f * 0.4, 0))
    bola(ball, fa + 10, (st.x + 1.0, PORTERIA_Y + 0.5, 1.6))
    bola(ball, fa + 20, (st.x + 1.2, PORTERIA_Y + 0.9, 0.11))
    vida(cr, dur, 530, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (-0.2, -1.6, 1.6), (-0.3, -1.2, 2.1), (0.2, 3.2, 2.0), (0.1, 3.2, 2.7), lens=22)


def s_mbappe(sc, dur):
    mb = crack("mbappe")
    estadio_lleno()
    rt, _ = holo("tele", texto=False, flota=False)
    y = 3.4
    a, b = (-11.0, y, 0), (5.0, y, 0)
    n = F(dur)
    mb.place(a, math.radians(-90), 1)
    mb.correr(1, n, a, b, yaw=math.radians(-90), pasos_s=3.8)
    mb.expresion(1, "picaro")
    # el droide aparece por delante… y Mbappé ya ha pasado
    saltos = [(F(dur * 0.05), -5.5), (F(dur * 0.4), -0.5), (F(dur * 0.72), 3.5)]
    for j, (f, x) in enumerate(saltos):
        loc = Vector((x, y + 0.9, 0.3))
        destello(loc + Vector((0, 0, 1.6)), f, n=f"dm{j}")
        key(rt, f - 1, scale=(0.001,) * 3)
        key(rt, f, scale=(1.15,) * 3, location=loc)
        for g in range(f + 6, min(n, f + 40), 6):
            key(rt, g, location=loc)
        if j < len(saltos) - 1:
            key(rt, saltos[j + 1][0] - 2, scale=(1.15,) * 3, location=loc)
    vida(mb, dur, 540, skip=((0, dur),))
    bpy.ops.object.empty_add(location=(0, 0, 1.0))
    mira = bpy.context.active_object
    mira.parent = mb.root
    mira.location = (0, 0, 1.1)
    cm = camera(sc, "c1", 0, dur, (-10.0, -0.4, 1.4), (4.0, -0.4, 1.4), (-11.0, 3.4, 1.1), (5.0, 3.4, 1.1), lens=26)
    seguir_x(sc, cm, mb, n, dx=1.0)


def s_rayo(sc, dur):
    ps = {k: crack(k) for k in ("messi", "cr7", "lamine", "mbappe", "vini")}
    mi = mister()
    estadio_lleno()
    xs = (-1.9, -0.95, 0.0, 0.95, 1.9)
    fila(ps, xs, y=1.8)
    mi.place((-2.9, 1.3, 0), math.radians(-20), 1)
    mi.reposo(1)
    mi.expresion(1, "neutral")
    la = ps["lamine"]
    fr, fs, fv = F(dur * 0.25), F(dur * 0.45), F(dur * 0.8)
    # columna de luz
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.55, depth=30, location=(0.0, 1.8, 15.0))
    col = bpy.context.active_object
    col.name = "rayo"
    m = mat("rayo_m", srgb(190, 245, 255), 0.3, emit=18.0)
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Alpha"].default_value = 0.45
    col.data.materials.append(m)
    col.visible_shadow = False
    key(col, 1, scale=(0.001, 0.001, 1))
    key(col, fr - 1, scale=(0.001, 0.001, 1))
    key(col, fr + 3, scale=(1, 1, 1))
    key(col, fv, scale=(1, 1, 1))
    key(col, fv + 4, scale=(0.001, 0.001, 1))
    # Lamine sube flotando con los brazos abiertos y desaparece
    la.expresion(fr + 2, "sorpresa")
    la.pose(fr + 4, shoulders=((-0.2, 1.4), (-0.2, -1.4)), elbows=(-0.2, -0.2), knees=(0.3, 0.5))
    for f in range(fs, fv + 1, 2):
        u = (f - fs) / (fv - fs)
        la.place((0.0, 1.8, 2.6 * u * u), 0.25 * math.sin(f * 0.3), f)
    key(la.root, fv, scale=la.root.scale.copy())
    key(la.root, fv + 3, scale=(0.001,) * 3)
    destello((0.0, 1.8, 2.6 + 1.2), fv + 1, col=(190, 245, 255), tam=1.4, n="dl")
    for j, (k, p) in enumerate(ps.items()):
        if p is la:
            continue
        p.expresion(fr + 3 + j, "sorpresa")
        p.mirar(fr + 3, 0.5 * (1 if xs[j] > 0 else -1) * -1, 0.2)
        p.cabeza(fs + 4, 0, 0.35, 0)
        p.expresion(fv + 2, "grito")
        vida(p, dur, 550 + j)
    mi.expresion(fr + 4, "sorpresa")
    mi.cabeza(fs + 4, 0, 0.3, 0)
    vida(mi, dur, 559)
    vida(la, dur, 558, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.0, -3.4, 1.4), (0.0, -3.9, 1.3), (0.0, 1.8, 1.8), (0.0, 1.8, 2.8), lens=20)


def s_pregunta(sc, dur):
    ps = {k: crack(k) for k in ("messi", "cr7", "mbappe", "vini")}
    mi = mister()
    estadio_lleno()
    xs = (-1.9, -0.95, 0.95, 1.9)
    fila(ps, xs, y=1.8)
    mi.place((-2.9, 1.3, 0), math.radians(-20), 1)
    mi.reposo(1)
    mi.expresion(1, "sorpresa")
    for j, p in enumerate(ps.values()):
        p.expresion(1, "sorpresa")
        p.mirar(1, 0.0, 0.0)
        p.cabeza(F(0.5), 0.35 * (1 if xs[j] < 0 else -1), 0, 0)       # miran el hueco de Lamine
        vida(p, dur, 560 + j)
    vida(mi, dur, 569)
    rotulo("txt_preg", "¿DÓNDE ESTÁ\nLAMINE?", (0.0, 1.2, 2.35), F(0.3), size=0.2, col=(0, 230, 255))
    camera(sc, "c1", 0, dur, (0.0, -3.0, 1.5), (0.0, -2.4, 1.6), (0.0, 1.8, 1.7), lens=20)


ESCENAS = {"pantalla": s_pantalla, "poderes": s_poderes, "mister": s_mister, "messi": s_messi, "cr7": s_cr7,
           "mbappe": s_mbappe, "rayo": s_rayo, "pregunta": s_pregunta}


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
    finalizar(sc, FPS, F(dur), rw, rh, 12)       # interpolación, pulido «pro» y ajustes de render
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
