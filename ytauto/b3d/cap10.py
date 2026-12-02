"""«La Concentración», capítulo 10: La remontada (la final, 2ª parte). Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.cap10 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap01 import sentado_banco
from .cap04 import bailar
from .cap07 import brazos_elasticos, destello
from .cap08 import droide_bot, flotar, haz_nave, nave
from .cap09 import (AMARILLO, CIAN, NAVE9, ROJO, ROSA, balon_n, cartel, crack, estadio_noche, hacer_m, marcador,
                    ondas_hacia, tunel)
from .core import apoyar_pies, attach, cube, key, limb, mat, pivot, sphere, srgb
from .droides import hablar_droide
from .personaje import HEAD_C, HEAD_R
from .pulido import finalizar
from .vestuario import vestuario
from .video_anime import hablar
from .video_penalti import FPS, F, camera, chute, vida

PORTERIA = Vector((0.2, 9.9, 0.8))         # donde entran los goles (red al fondo, y ≈ 10,3)
VERDE = (60, 255, 120)


# ------------------------------------------------------------------ atrezo
def m_droide(con_gorra=False, gorra_mano=False, pop=False, f_on=1):
    """M revelado: ojos cian de droide y antena en la cabeza. Con pop, salen en f_on."""
    m, piezas, mano = hacer_m(con_gorra=con_gorra, gorra_mano=gorra_mano)
    top = HEAD_C.z + HEAD_R                                               # recién construido: en el origen y en reposo
    oscuro = mat("m_antena_m", srgb(30, 32, 38), 0.3, coat=0.8)
    luz = mat("m_antena_luz_m", srgb(*CIAN), 0.3, emit=25.0)
    piv = pivot("m_antena", (0.1, 0.0, top - 0.08), m.neck)
    limb("m_antena_vara", Vector((0.1, 0.0, top - 0.08)), Vector((0.17, 0.0, top + 0.28)), 0.016, oscuro, piv)
    sphere("m_antena_luz", (0.17, 0.0, top + 0.3), (0.05,) * 3, luz, piv)
    b = m.m_iris.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*srgb(*CIAN), 1)
    s = b.inputs["Emission Strength"]
    if pop:
        key(piv, 1, scale=(0.001,) * 3)
        key(piv, f_on, scale=(0.001,) * 3)
        key(piv, f_on + 3, scale=(1.25,) * 3)
        key(piv, f_on + 6, scale=(1.0,) * 3)
        s.default_value = 0.0
        s.keyframe_insert("default_value", frame=f_on - 1)
        s.default_value = 5.0
        s.keyframe_insert("default_value", frame=f_on + 2)
    else:
        s.default_value = 5.0
    return m, piezas, mano, piv


def luz_cara(loc, energia=85):
    bpy.ops.object.light_add(type="POINT", location=loc)
    L = bpy.context.active_object
    L.data.energy = energia
    L.data.color = (1.0, 0.93, 0.85)
    return L


def corazon(n, loc, tam, m):
    """Corazón de frente a -Y: dos esferas arriba y un cubo girado 45° abajo."""
    x, y, z = loc
    r = pivot(n, loc)
    for sx in (-1, 1):
        sphere(f"{n}_l{sx}", (x + sx * 0.5 * tam, y, z + 0.25 * tam), (0.55 * tam, 0.25 * tam, 0.55 * tam), m, r, 16, 8)
    c = cube(f"{n}_p", (x, y, z - 0.2 * tam), (0.55 * tam, 0.22 * tam, 0.55 * tam), m, r)
    c.rotation_euler = (0, math.radians(45), 0)
    return r


def corazones(origen, f0, f1, k=7):
    """Corazones rosas que salen del balón y suben."""
    m = mat("corazon_m", srgb(255, 70, 140), 0.3, emit=7.0)
    o = Vector(origen)
    paso = max(4, (f1 - f0 - 20) // k)
    for i in range(k):
        fi = f0 + i * paso
        dx = (-0.55, 0.5, -0.65, 0.6, -0.5, 0.55, -0.6)[i % 7]
        h = corazon(f"corazon{i}", tuple(o), 0.1, m)
        key(h, 1, scale=(0.001,) * 3, location=o)
        key(h, fi, scale=(0.001,) * 3, location=o)
        key(h, fi + 4, scale=(1.2,) * 3, location=o + Vector((dx * 0.8, -0.05, 0.1)))
        key(h, fi + 18, scale=(0.9,) * 3, location=o + Vector((dx, -0.08, 0.7)))
        key(h, fi + 22, scale=(0.001,) * 3, location=o + Vector((dx * 1.1, -0.08, 0.82)))


def pizarra(c, fx):
    """Pizarra táctica con tres caras de droide (ojos cian, rosa y amarillo) que M va tachando en fx."""
    c = Vector(c)
    marco = mat("piz_marco", srgb(30, 32, 40), 0.5)
    verde = mat("piz_verde", srgb(30, 110, 60), 0.7)
    blanco = mat("piz_blanco", srgb(240, 240, 240), 0.5, emit=0.6)
    cube("piz_marco", tuple(c), (0.58, 0.02, 0.4), marco)
    cube("piz_tablero", tuple(c + Vector((0, -0.025, 0))), (0.54, 0.01, 0.36), verde)
    cube("piz_linea", tuple(c + Vector((0, -0.037, 0))), (0.006, 0.004, 0.33), blanco)
    for sx in (-1, 1):
        limb(f"piz_pata{sx}", Vector((c.x + sx * 0.42, c.y + 0.06, 0.0)), Vector((c.x + sx * 0.42, c.y + 0.02, c.z - 0.38)),
             0.02, marco, None)
    gris = mat("piz_droide", srgb(160, 166, 180), 0.4)
    negro = mat("piz_visera", srgb(25, 26, 30), 0.4)
    cruz = mat("piz_cruz", srgb(*ROJO), 0.3, emit=6.0)
    for i, (dx, col) in enumerate(((-0.33, CIAN), (0.0, ROSA), (0.33, AMARILLO))):
        p = c + Vector((dx, -0.045, 0.03))
        cube(f"piz_cara{i}", tuple(p), (0.11, 0.008, 0.1), gris, bevel=0.02)
        cube(f"piz_vis{i}", tuple(p + Vector((0, -0.01, 0.02))), (0.085, 0.006, 0.032), negro)
        ojo = mat(f"piz_ojo{i}", srgb(*col), 0.3, emit=8.0)
        for sx in (-1, 1):
            sphere(f"piz_ojo{i}{sx}", tuple(p + Vector((sx * 0.037, -0.018, 0.02))), (0.017, 0.006, 0.013), ojo)
        x = pivot(f"piz_x{i}", tuple(p + Vector((0, -0.03, 0))))
        for a in (45, -45):
            b = cube(f"piz_x{i}_{a}", tuple(p + Vector((0, -0.03, 0))), (0.15, 0.008, 0.02), cruz, x)
            b.rotation_euler = (0, math.radians(a), 0)
        f = fx[i]
        key(x, 1, scale=(0.001,) * 3)
        key(x, f, scale=(0.001,) * 3)
        key(x, f + 3, scale=(1.3,) * 3)
        key(x, f + 5, scale=(1.0,) * 3)


def estrellas_mareo(centro, f0, f1, n="mareo"):
    """Tres estrellitas que giran alrededor de la cabeza del droide (se ha liado)."""
    c = Vector(centro)
    m = mat(n + "_m", srgb(*AMARILLO), 0.3, emit=12.0)
    for i in range(3):
        s = sphere(f"{n}{i}", tuple(c), (0.06, 0.06, 0.06), m, None, 12, 6)
        base = tuple(s.scale)
        for f in range(1, f1 + 1, 2):
            a = 2 * math.pi * (i / 3 + (f - f0) / 18)
            sc = 1.0 if f >= f0 else 0.001
            key(s, f, location=c + Vector((0.42 * math.cos(a), 0.42 * math.sin(a), 0.08 * math.sin(2 * a))),
                scale=tuple(v * sc for v in base))


def nave_noche(loc, esc):
    """La nave de los droides, con el ajuste de noche del cap. 9 (sin reflejos y con luces más grandes)."""
    nv = nave(loc, esc)
    bm = bpy.data.materials["nave_metal"].node_tree.nodes["Principled BSDF"]
    bm.inputs["Metallic"].default_value = 0.0
    bm.inputs["Roughness"].default_value = 0.45
    bm.inputs["Base Color"].default_value = (*srgb(200, 205, 218), 1)
    for o in nv.children_recursive:
        if o.name.startswith("nave_luz") and not o.get("doble"):
            o.scale = tuple(2.0 * v for v in o.scale)
            o["doble"] = True
    return nv


def pie(sc, p, f, ade=0.42):
    """Posición del balón delante del pie del jugador en el fotograma f (sigue su orientación)."""
    sc.frame_set(f)
    mw = p.root.matrix_world
    q = mw.translation.copy()
    yaw = p.root.rotation_euler.z
    d = Vector((math.sin(yaw), -math.cos(yaw), 0))
    return Vector((q.x, q.y, 0.11)) + d * ade


def yaw_hacia(a, b):
    """Yaw para que un personaje en a mire hacia b (mirar = (sin θ, −cos θ))."""
    return math.atan2(b[0] - a[0], -(b[1] - a[1]))


def gol(b, f0, desde, destino=PORTERIA, n_fin=None):
    """El balón sale de 'desde' en f0 y entra en la red."""
    key(b, f0, location=Vector(desde))
    key(b, f0 + 10, location=Vector(destino))
    key(b, f0 + 16, location=Vector((destino[0] + 0.05, destino[1] + 0.35, 0.11)))
    if n_fin:
        key(b, n_fin, location=Vector((destino[0] + 0.08, destino[1] + 0.4, 0.11)))


# ------------------------------------------------------------------ escenas
def s_revela(sc, dur):
    n = F(dur)
    fo = F(0.5)
    m, piezas, mano, piv = m_droide(gorra_mano=True, pop=True, f_on=fo)
    ps = {k: crack(k) for k in ("messi", "cr7")}
    tunel()
    m.place((0.0, 4.3, 0), 0.0, 1)
    m.reposo(1)
    m.pose(1, shoulders=((0.05, 0.15), (-1.0, -0.25)), elbows=(-0.2, -1.6))       # como acabó el cap. 9
    m.expresion(1, "picaro")
    m.expresion(fo + 3, "feliz")
    destello(Vector((0.17, 4.22, HEAD_C.z + HEAD_R + 0.3)), fo + 2, col=CIAN, tam=0.3, n="d_antena")
    for j, (k, x) in enumerate((("messi", -0.82), ("cr7", 0.82))):
        p = ps[k]
        y = 4.75
        yaw = yaw_hacia((x, y), (0.0, 4.3))
        p.place((x, y, 0), yaw, 1)
        p.place((x, y, 0), yaw, fo + 2)
        p.place((x, y + 0.18, 0), yaw, fo + 9)                           # dan un paso atrás
        p.reposo(1)
        p.expresion(1, "neutral")
        p.expresion(fo + 3, "sorpresa")
        p.pose(fo + 5, shoulders=((-1.3, 0.45), (-1.3, -0.45)), elbows=(-1.2, -1.2), lean=-0.12)
        vida(p, dur, 1010 + j, skip=((0, dur),))
    vida(m, dur, 1019, skip=((0, dur),))
    luz_cara((0.0, 3.2, 2.1), 85)
    camera(sc, "c1", 0, dur, (0.0, 0.9, 1.6), (0.0, 1.6, 1.8), (0.0, 4.3, 1.95), (0.0, 4.3, 2.0), lens=22)


def s_historia(sc, dur):
    n = F(dur)
    m, piezas, mano, piv = m_droide()
    tunel()
    m.place((0.0, 4.3, 0), 0.0, 1)
    m.pose(1, shoulders=((-1.05, -1.5), (-1.05, 1.5)), elbows=(-0.5, -0.5))       # abraza el balón con las dos manos
    m.expresion(1, "feliz")
    for i, f in enumerate(range(1, n + 1, 14)):                           # se balancea, enamorado
        m.cabeza(f, 0.0, -0.08, 0.1 * (1 if i % 2 == 0 else -1))
    balon_n("balon_m", (0.0, 3.76, 1.28))
    corazones((0.0, 3.7, 1.36), F(0.35), n)
    vida(m, dur, 1020)
    luz_cara((0.0, 3.0, 2.0), 90)
    camera(sc, "c1", 0, dur, (0.0, 1.5, 1.55), (0.0, 1.75, 1.55), (0.0, 4.3, 1.34), lens=19)


def s_pizarra(sc, dur):
    n = F(dur)
    m, piezas, mano, piv = m_droide()
    vestuario()
    fx = (F(0.75), F(1.35), F(1.95))
    m.place((-0.45, 2.15, 0), 0.0, 1)
    m.reposo(1)
    m.expresion(1, "picaro")
    m.pose(fx[0] - 5, shoulders=((0.05, 0.12), (-0.15, -1.35)), elbows=(-0.2, -0.15))   # señala con la derecha (+x)
    for f in fx[1:]:
        m.pose(f - 5, shoulders=((0.05, 0.12), (-0.25, -1.15)), elbows=(-0.2, -0.3))
        m.pose(f - 1, shoulders=((0.05, 0.12), (-0.15, -1.35)), elbows=(-0.2, -0.15))
    m.mirar(1, -0.45, -0.05)
    m.mirar(fx[2] + 8, 0.0, 0.0)                                          # y mira a cámara al acabar
    pizarra((0.72, 2.45, 1.6), fx)
    vida(m, dur, 1039)
    camera(sc, "c1", 0, dur, (0.15, -0.6, 1.6), (0.15, -0.3, 1.6), (0.15, 2.3, 1.5), lens=22)


def s_paredes(sc, dur):
    n = F(dur)
    me, cr = crack("messi"), crack("cr7")
    estadio_noche()
    fT = F(3.2)                                                           # fin de las paredes: chuta Cristiano
    a_me, b_me = Vector((-0.9, 1.2, 0)), Vector((-0.8, 3.8, 0))
    a_cr, b_cr = Vector((0.95, 1.7, 0)), Vector((0.9, 4.2, 0))
    for p, a, b_, k in ((me, a_me, b_me, 0), (cr, a_cr, b_cr, 1)):
        p.place(tuple(a), math.pi, 1)
        p.reposo(1)
        p.expresion(1, "picaro")
        p.correr(1, fT - 2, tuple(a), tuple(b_), yaw=math.pi, pasos_s=2.6)
        vida(p, dur, 1040 + k, skip=((0, dur),))
    me.reposo(fT)
    chute(cr, fT, tuple(b_cr), yaw_hacia(b_cr, PORTERIA))
    D = Vector((-2.0, 4.5, 0.2))                                          # el que lee mentes, a un lado: no tapa a nadie
    y0 = yaw_hacia(D, (0.0, 3.0))
    r, ojos, boca = droide_bot("lector", tuple(D), y0, 1.0, AMARILLO)
    flotar(r, 1, F(2.1), tuple(D), 0.03)
    ondas_hacia((-1.85, 4.35, 1.9), (-0.8, 2.6, 1.95), F(0.3), F(1.15), n="ondaA")
    ondas_hacia((-1.8, 4.45, 1.9), (0.9, 3.0, 1.95), F(1.15), F(2.0), n="ondaB")
    fm = F(2.1)                                                           # se lía: gira sobre sí mismo
    for i, f in enumerate(range(fm, n + 1, 3)):
        key(r, f, rotation_euler=(0, 0, y0 + 1.1 * i), location=D + Vector((0, 0, 0.05 * math.sin(i))))
    key(r, fm - 1, rotation_euler=(0, 0, y0))
    estrellas_mareo((D.x, D.y, D.z + 2.0), fm, n)
    b = balon_n("balon_p", tuple(pie(sc, me, 1)))
    pases = list(range(1, fT - 8, 10))
    for i, f in enumerate(pases):                                          # paredes: se la dan de primeras
        src, dst = (me, cr) if i % 2 == 0 else (cr, me)
        key(b, f, location=pie(sc, src, f))
        key(b, f + 8, location=pie(sc, dst, f + 8))
    key(b, fT + 2, location=pie(sc, cr, fT + 2, 0.5))
    gol(b, fT + 3, pie(sc, cr, fT + 3, 0.5), n_fin=n)
    gk, _, _ = droide_bot("portero", (-0.75, 8.6, 0.2), 0.0, 1.2, ROSA)
    flotar(gk, 1, n, (-0.75, 8.6, 0.2), 0.04)
    cr.expresion(fT + 12, "feliz")
    C2 = (0.25, -0.4)
    cr.place(tuple(b_cr), yaw_hacia(b_cr, PORTERIA), fT + 12)
    cr.place(tuple(b_cr), yaw_hacia(b_cr, C2), fT + 19)                  # se gira a cámara y lo celebra
    cr.pose(fT + 19, shoulders=((0.1, 0.9), (0.1, -0.9)), elbows=(-0.1, -0.1))
    marcador("1-2", (-0.3, 9.4, 3.25), fT + 13, size=0.5)
    camera(sc, "c1", 0, 3.15, (0.1, 8.6, 1.7), (0.1, 8.2, 1.65), (-0.6, 3.4, 0.5), (-0.6, 4.2, 0.5), lens=20)
    camera(sc, "c2", 3.15, dur, (0.25, -0.6, 2.5), (0.25, -0.2, 2.45), (-0.7, 8.0, 0.9), lens=22)


def s_carrera(sc, dur):
    n = F(dur)
    mb = crack("mbappe")
    estadio_noche()
    fT = F(1.7)
    a, bp = Vector((0.4, 0.6, 0)), Vector((0.35, 6.4, 0))
    mb.place(tuple(a), math.pi, 1)
    mb.expresion(1, "picaro")
    mb.correr(1, fT - 1, tuple(a), tuple(bp), yaw=math.pi, pasos_s=3.4)
    chute(mb, fT, tuple(bp), yaw_hacia(bp, PORTERIA))
    mb.expresion(fT + 12, "feliz")
    vida(mb, dur, 1050, skip=((0, dur),))
    b = balon_n("balon_mb", tuple(pie(sc, mb, 1)))
    for f in range(1, fT + 2):
        key(b, f, location=pie(sc, mb, f), rotation_euler=(-0.55 * f, 0, 0))
    gol(b, fT + 3, pie(sc, mb, fT + 3, 0.5), n_fin=n)
    r, ojos, boca = droide_bot("telepor", (0.4, 1.5, 0.25), 0.0, 0.95, CIAN)
    citas = ((F(0.5), F(0.85), (0.4, 1.5, 0.25)), (F(1.15), n, (0.45, 3.7, 0.25)))   # aparece donde Mbappé ya pasó
    key(r, 1, scale=(0.001,) * 3, location=Vector(citas[0][2]))
    for f0, f1, loc in citas:
        destello(Vector((loc[0], loc[1], 1.2)), f0, col=CIAN, tam=0.6, n=f"dt{f0}")
        key(r, f0 - 1, scale=(0.001,) * 3, location=Vector(loc), rotation_euler=(0, 0, 0))
        key(r, f0, scale=(0.95,) * 3, location=Vector(loc), rotation_euler=(0, 0, 0))
        key(r, f0 + 6, scale=(0.95,) * 3, location=Vector(loc), rotation_euler=(0, 0, math.pi))   # se gira: ya no está
        if f1 < n:
            key(r, f1, scale=(0.95,) * 3, location=Vector(loc), rotation_euler=(0, 0, math.pi))
            key(r, f1 + 1, scale=(0.001,) * 3, location=Vector(loc), rotation_euler=(0, 0, math.pi))
    marcador("2-2", (-0.3, 9.4, 3.25), fT + 13, size=0.5)
    cm = camera(sc, "c1", 0, dur, (-3.6, -0.6, 1.35), (-3.6, 5.2, 1.35), (0.4, 1.4, 1.0), lens=20)
    tr = bpy.data.objects["c1_mira"]
    for f in range(1, n + 1):                                             # cámara lateral que le sigue
        sc.frame_set(min(f, fT))
        y = mb.root.matrix_world.translation.y
        u = max(0.0, min(1.0, (f - fT) / 14))
        cm.location = (-3.6 - 1.6 * u, y - 1.3 + 1.6 * u, 1.35 + 0.55 * u)
        cm.keyframe_insert("location", frame=f)
        tr.location = Vector((0.4, y + 0.2, 1.0)).lerp(Vector((0.3, 8.0, 1.5)), u)
        tr.keyframe_insert("location", frame=f)


def s_remontada(sc, dur):
    n = F(dur)
    ne, ha = crack("neymar"), crack("haaland")
    estadio_noche()
    fP = F(1.0)                                                           # pase de Neymar
    a, bp = Vector((-0.9, 2.9, 0)), Vector((0.05, 5.5, 0))
    ne.place(tuple(a), yaw_hacia(a, bp), 1)
    ne.expresion(1, "picaro")
    ne.correr(1, fP - 1, tuple(a), tuple(bp), yaw=yaw_hacia(a, bp), pasos_s=2.8)
    ne.pose(fP, hips=(-0.2, 0.6), knees=(0.2, 0.9), shoulders=((-0.2, 0.8), (0.2, -0.8)), elbows=(-0.4, -0.4))
    ne.expresion(fP + 2, "feliz")
    vida(ne, dur, 1060, skip=((0, dur),))
    D0, D1 = Vector((-0.3, 4.6, 0.2)), Vector((-1.25, 4.45, 0.2))         # el droide se tira al lado equivocado
    r, ojos, boca = droide_bot("defensa2", tuple(D0), 0.0, 0.95, AMARILLO)
    key(r, 1, location=D0)
    key(r, F(0.25), location=D0)
    key(r, F(0.45), location=D1, rotation_euler=(0, -0.4, 0))
    key(r, n, location=D1 + Vector((-0.1, 0, 0)), rotation_euler=(0, -0.45, 0))
    H = Vector((2.2, 6.6, 0))
    yh = yaw_hacia(H, PORTERIA)
    ha.place(tuple(H), yaw_hacia(H, bp), 1)
    ha.reposo(1)
    ha.expresion(1, "enfadado")
    fS = fP + 9                                                           # chuta de primeras
    ha.place(tuple(H), yaw_hacia(H, bp), fS - 6)
    chute(ha, fS - 3, tuple(H), yh)
    b = balon_n("balon_r", tuple(pie(sc, ne, 1)))
    for f in range(1, fP + 1):
        key(b, f, location=pie(sc, ne, f), rotation_euler=(-0.5 * f, 0, 0))
    key(b, fS, location=pie(sc, ha, fS, 0.5))
    gol(b, fS, pie(sc, ha, fS, 0.5), n_fin=n)
    G = Vector((-0.15, 8.6, 0.2))
    gk, _, _ = droide_bot("portero", tuple(G), 0.0, 1.2, ROSA)
    flotar(gk, 1, fS + 4, tuple(G), 0.04)
    key(gk, fS + 4, location=G, rotation_euler=(0, 0, 0))                # se tira tarde y al lado contrario
    key(gk, fS + 12, location=G + Vector((-0.35, 0, -0.05)), rotation_euler=(0, -0.5, 0))
    key(gk, n, location=G + Vector((-0.4, 0, -0.05)), rotation_euler=(0, -0.55, 0))
    fc = fS + 14
    marcador("3-2", (-0.3, 9.4, 3.25), fc - 1, size=0.5)
    ha.expresion(fc, "grito")
    ha.pose(fc, shoulders=((-0.2, 2.5), (-0.2, -2.5)), elbows=(-0.3, -0.3))
    C2 = (3.0, 3.6)
    for k, f in enumerate(range(fc, n + 1, 6)):                           # salta celebrándolo, ya de cara a cámara
        ha.place((H.x, H.y, 0.18 if k % 2 == 0 else 0.0), yh if k == 0 else yaw_hacia(H, C2), f)
    vida(ha, dur, 1061, skip=((0, dur),))
    camera(sc, "c1", 0, 1.05, (-1.4, 8.1, 1.6), (-1.2, 7.8, 1.55), (-1.0, 4.2, 1.1), (-0.7, 5.0, 1.1), lens=18)
    camera(sc, "c2", 1.05, dur, (3.0, 3.6, 2.0), (2.9, 3.75, 2.0), (0.4, 9.4, 0.7), lens=22)


def s_adios(sc, dur):
    n = F(dur)
    ks = ("messi", "cr7", "mbappe", "neymar")
    ps = {k: crack(k) for k in ks}
    estadio_noche()
    nv = nave_noche(NAVE9, 0.38)
    for f in range(1, n + 1, 2):
        key(nv, f, location=NAVE9 + Vector((0, 0, 0.05 * math.sin(f * 0.35))), rotation_euler=(0, 0, 0.18 * f / FPS))
    hz = haz_nave(NAVE9, alto=NAVE9.z - 0.25)
    hb = bpy.data.materials["haz_nave_m"].node_tree.nodes["Principled BSDF"]
    hb.inputs["Emission Strength"].default_value = 1.6
    hb.inputs["Alpha"].default_value = 0.1
    fc1 = F(2.25)                                                         # en el primer plano el haz casi no vela la imagen
    for f, a, e in ((1, 0.035, 0.7), (fc1 - 1, 0.035, 0.7), (fc1, 0.1, 1.6)):
        hb.inputs["Alpha"].default_value = a
        hb.inputs["Alpha"].keyframe_insert("default_value", frame=f)
        hb.inputs["Emission Strength"].default_value = e
        hb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    fD = F(2.75)                                                          # la nave se va
    key(hz, 1, scale=(1, 1, 1))
    key(hz, F(2.3), scale=(1, 1, 1))
    key(hz, F(2.5), scale=(0.001, 0.001, 1))
    C0 = Vector((0.0, NAVE9.y, 0.15))
    cap, ojos, boca = droide_bot("capitan", tuple(C0), 0.0, 1.1, ROJO)
    band = mat("capitan_brazalete", srgb(*AMARILLO), 0.4, emit=2.0)
    attach(cube("capitan_braz", (0.53, NAVE9.y, 0.15 + 1.08 * 1.1), (0.03, 0.28, 0.14), band), cap)   # brazalete
    key(cap, 1, location=C0, scale=(1.1,) * 3)
    for i, f in enumerate(range(F(0.2), F(2.3), 4)):                      # flota bajo la nave y patalea, enfadado
        key(cap, f, location=C0 + Vector((0, 0, 0.12 + 0.08 * (i % 2))), rotation_euler=(0, 0.12 * (1 if i % 2 else -1), 0),
            scale=(1.1,) * 3)
    key(cap, F(2.3), location=C0 + Vector((0, 0, 0.2)), rotation_euler=(0, 0, 0), scale=(1.1,) * 3)
    key(cap, F(2.45), location=C0 + Vector((0, 0, 0.7)), scale=(0.001,) * 3)          # el haz se lo lleva
    hablar_droide(boca, F(0.2), F(2.3))
    for f in range(fD, n + 1):                                            # despega
        u = (f - fD) / FPS
        key(nv, f, location=NAVE9 + Vector((0, 3.0 * u, 14.0 * u * u)), rotation_euler=(0, 0, 0.18 * f / FPS + 2.5 * u))
    destello(NAVE9 + Vector((0, 0, -0.6)), fD + 1, col=(160, 240, 255), tam=2.4, n="dd")
    for j, (k, p) in enumerate(ps.items()):                              # celebran de cara a cámara
        x, y = ((-2.0, 1.9), (-0.75, 1.2), (0.75, 1.2), (2.0, 1.9))[j]
        p.place((x, y, 0), 0.0, 1)
        p.reposo(1)
        p.expresion(1, "feliz")
        p.mirar(1, 0.0, 0.0)
        p.pose(F(0.4) + 2 * j, shoulders=((-0.2, 2.6), (-0.2, -2.6)), elbows=(-0.3, -0.3))
        for kk, f in enumerate(range(F(0.4) + 2 * j, n + 1, 7)):
            p.place((x, y, 0.15 if kk % 2 == 0 else 0.0), 0.0, f)
        p.expresion(F(1.2) + j, "grito")
        vida(p, dur, 1070 + j, skip=((0, dur),))
    camera(sc, "c1", 0, 2.25, (0.0, 2.3, 1.95), (0.0, 2.5, 1.95), (0.0, 4.2, 1.7), lens=22)        # el capitán, de cerca
    camera(sc, "c2", 2.25, dur, (0.0, -3.2, 1.15), (0.0, -2.9, 1.25), (0.0, 3.6, 2.4), (0.0, 3.6, 3.0), lens=18)


def tres_naves(f0, sep=7, n=200, aparecen=True, dz=0.0):
    """El equipo A: tres naves más en el cielo. Con aparecen, se encienden de una en una desde f0."""
    out = []
    for i, (x, y, z) in enumerate(((-6.5, 20.0, 17.0 + dz), (0.0, 23.0, 19.5 + dz), (6.5, 20.0, 17.0 + dz))):
        nv = nave_noche(Vector((x, y, z)), 0.55)
        fi = f0 + i * sep if aparecen else 1
        if aparecen:
            key(nv, 1, scale=(0.001,) * 3)
            key(nv, max(1, fi - 1), scale=(0.001,) * 3)
            key(nv, fi + 3, scale=(0.6,) * 3)
            key(nv, fi + 6, scale=(0.55,) * 3)
            destello(Vector((x, y, z)), fi, col=(255, 60, 60), tam=3.0, n=f"dn{i}")
        for f in range(fi + 6 if aparecen else 1, n + 1, 8):
            key(nv, f, location=Vector((x, y, z + 0.25 * math.sin(f * 0.15 + i))))
        out.append(nv)
    return out


def s_naves(sc, dur):
    n = F(dur)
    ks = ("messi", "cr7", "haaland", "kane")
    ps = {k: crack(k) for k in ks}
    m, piezas, mano, piv = m_droide()
    estadio_noche()
    tres_naves(F(0.25), n=n)
    for j, (k, p) in enumerate(ps.items()):                              # de espaldas, miran al cielo
        x = (-1.85, -0.95, 0.95, 1.85)[j]
        p.place((x, 3.9, 0), math.pi, 1)
        p.reposo(1)
        p.expresion(1, "sorpresa")
        p.cabeza(F(0.5) + j, 0.0, 0.3, 0.0)
        vida(p, dur, 1080 + j, skip=((0, dur),))
    fg = F(1.75)
    m.place((0.0, 2.5, 0), math.pi, 1)
    m.place((0.0, 2.5, 0), math.pi, fg)
    m.place((0.0, 2.5, 0), 2 * math.pi, fg + 6)                           # se gira a cámara para avisar
    m.reposo(1)
    m.expresion(1, "neutral")
    m.cabeza(F(0.5), 0.0, 0.3, 0.0)
    m.cabeza(fg, 0.0, 0.0, 0.0)
    m.expresion(fg + 4, "enfadado")
    hablar(m, F(1.95), n - 4, "enfadado", "grito", cada=4)
    luz_cara((0.0, 1.2, 2.2), 80)
    camera(sc, "c1", 0, dur, (0.0, -0.6, 0.9), (0.0, -0.3, 1.0), (0.0, 20.0, 6.5), (0.0, 20.0, 7.0), lens=18)


def s_pregunta(sc, dur):
    n = F(dur)
    ks = ("messi", "cr7", "mbappe", "neymar", "haaland", "kane")
    ps = {k: crack(k) for k in ks}
    m, piezas, mano, piv = m_droide()
    estadio_noche()
    tres_naves(1, n=n, aparecen=False, dz=-3.5)
    for j, (k, p) in enumerate(ps.items()):
        x = (-2.2, -1.48, -0.78, 0.78, 1.48, 2.2)[j]
        p.place((x, 3.7, 0), 0.0, 1)
        p.reposo(1)
        p.expresion(1, "enfadado")
        p.pose(F(2.8) + j, shoulders=((-1.3, 0.25), (-1.3, -0.25)), elbows=(-0.6, -0.6))   # puños: a por ellos
        vida(p, dur, 1090 + j)
    m.place((0.0, 2.7, 0), 0.0, 1)
    m.reposo(1)
    m.expresion(1, "picaro")
    vida(m, dur, 1099)
    q = cartel("txt_preg", "¿QUIÉN JUEGA EN\nEL EQUIPO A?", (0.0, 1.2, 2.55), F(0.2), size=0.13, col=CIAN)
    t2 = cartel("txt_t2", "TEMPORADA 2", (0.0, 1.2, 2.55), F(2.7), size=0.16, col=AMARILLO)
    key(q, F(2.6), scale=tuple(q.scale))
    key(q, F(2.7), scale=(0.001,) * 3)
    luz_cara((0.0, 1.6, 2.2), 70)
    camera(sc, "c1", 0, dur, (0.0, -1.8, 1.6), (0.0, -1.65, 1.62), (0.0, 4.0, 2.0), lens=19)


ESCENAS = {"revela": s_revela, "historia": s_historia, "pizarra": s_pizarra, "paredes": s_paredes,
           "carrera": s_carrera, "remontada": s_remontada, "adios": s_adios, "naves": s_naves, "pregunta": s_pregunta}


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
