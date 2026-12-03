"""«La Concentración», temporada 2, capítulo 1: Las copias. Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.t2cap01 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap04 import bailar
from .cap07 import destello
from .cap08 import droide_bot, flotar, haz_nave
from .cap09 import AMARILLO, CIAN, NAVE9, ROJO, ROSA, balon_n, cartel, crack, estadio_noche
from .cap10 import luz_cara, m_droide, nave_noche, yaw_hacia
from .core import apoyar_pies, attach, cube, key, mat, pivot, sphere, srgb, world
from .droides import hablar_droide
from .famosos import _FAMOSOS, escala
from .pulido import finalizar
from .video_anime import hablar
from .video_penalti import FPS, F, camera, vida

PINTURA = ("_cam", "_pant", "_medias", "_ribete")          # la equipación se queda con sus colores, metalizada
OSCURAS = ("_bota", "_suela", "_tinta")
BOCA = ("_boca", "_dientes", "_lengua")
LILA = (170, 90, 255)
POST = []                                  # ajustes tras finalizar() (que añade la contraluz «rim» y sube el cielo)


# ------------------------------------------------------------------ copias droide
def copia(k, ojos=ROJO):
    """Copia droide de un crack: piel y pelo de cromo, equipación metalizada y ojos encendidos (rojos)."""
    p = escala(_FAMOSOS[k](n=k + "_copia"), k)
    cromo = mat("copia_cromo", srgb(222, 230, 246), 0.33, coat=0.8)                  # plata fría: no refleja el verde
    cromo.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.35
    oscuro = mat("copia_oscuro", srgb(28, 30, 36), 0.25, coat=0.8)
    negro = mat("copia_negro", srgb(5, 5, 7), 0.12, coat=1.0)
    boca = mat("copia_boca", srgb(22, 24, 30), 0.75)                          # mate: no refleja el césped
    hechos = set()
    for o in [p.root] + list(p.root.children_recursive):
        if o.type not in ("MESH", "CURVE", "SURFACE", "META"):          # las cejas son curvas
            continue
        for s in o.material_slots:
            m = s.material
            if m is None or m is p.m_iris:
                continue
            if m.name.startswith(p.n) and m.name.endswith(PINTURA):
                if m.name not in hechos:
                    b = m.node_tree.nodes["Principled BSDF"]
                    b.inputs["Metallic"].default_value = 0.6
                    b.inputs["Roughness"].default_value = 0.3
                    hechos.add(m.name)
            elif m is p.m_white:
                s.material = negro
            elif m.name.endswith(BOCA):
                s.material = boca
            elif m.name.endswith(OSCURAS):
                s.material = oscuro
            else:
                s.material = cromo
    b = p.m_iris.node_tree.nodes["Principled BSDF"]
    for nm in ("Base Color", "Emission Color"):
        b.inputs[nm].default_value = (*srgb(*ojos), 1)
    b.inputs["Emission Strength"].default_value = 9.0
    return p


def ojos_copia(p, f, fuerza):
    s = p.m_iris.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    s.default_value = fuerza
    s.keyframe_insert("default_value", frame=f)


def color_ojos(p, f, col):
    b = p.m_iris.node_tree.nodes["Principled BSDF"]
    for nm in ("Base Color", "Emission Color"):
        b.inputs[nm].default_value = (*srgb(*col), 1)
        b.inputs[nm].keyframe_insert("default_value", frame=f)


def quieto(p, f):
    """Postura de robot: firmes, brazos pegados y un poco separados del cuerpo."""
    p.pose(f, shoulders=((0.0, 0.2), (0.0, -0.2)), elbows=(-0.05, -0.05))


def jarras(p, f):
    """Manos en la cintura."""
    p.pose(f, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.75, -1.75))


def brazos_cruzados(p, f):
    p.pose(f, shoulders=((-0.75, -0.25), (-0.75, 0.25)), elbows=(-1.9, -1.9))


def banco(c, ancho=1.25):
    """Banquillo de madera con patas metálicas (asiento a 0,475 m, como el del vestuario)."""
    c = Vector(c)
    madera = mat("banco_madera", srgb(150, 100, 60), 0.6)
    metal = mat("banco_metal", srgb(60, 62, 70), 0.4)
    cube("banco_t2", (c.x, c.y, 0.44), (ancho, 0.22, 0.035), madera, bevel=0.01)
    for x in (c.x - ancho + 0.12, c.x + ancho - 0.12):
        cube(f"banco_t2_pata{x:.2f}", (x, c.y, 0.21), (0.04, 0.18, 0.21), metal)


def mate_suelto(n, loc):
    """Mate con bombilla apoyado (no en la mano)."""
    m = sphere(n, loc, (0.055, 0.055, 0.065), mat("mate_m", srgb(120, 72, 40), 0.5, coat=0.4))
    cube(n + "_bombilla", (loc[0], loc[1], loc[2] + 0.09), (0.006, 0.006, 0.07),
         mat("bombilla_m", srgb(200, 200, 205), 0.15, coat=1.0))
    return m


def mate_mano(p, f=1):
    """Mate en la mano derecha. Se crea con el personaje ya colocado y en su postura del fotograma f,
    delante de la palma (si no, la mano lo tapa)."""
    bpy.context.scene.frame_set(f)
    pos = world(bpy.data.objects[f"{p.n}_manoR"]).translation.copy()
    sphere(p.n + "_mate", tuple(pos + Vector((0, -0.08, 0.03))), (0.055, 0.055, 0.065),
           mat("mate_m", srgb(120, 72, 40), 0.5, coat=0.4), p.el["R"])
    cube(p.n + "_bombilla", tuple(pos + Vector((0.0, -0.08, 0.12))), (0.006, 0.006, 0.07),
         mat("bombilla_m", srgb(200, 200, 205), 0.15, coat=1.0), p.el["R"])


def sentado(p, f, sorbo=False, mate=True):
    """Sentado en el banco con el mate delante del pecho; con sorbo, se lo lleva a la boca (medido con sonda).
    Sin mate: manos sobre las rodillas."""
    if not mate:
        p.pose(f, hips=(-1.5, -1.5), knees=(1.5, 1.5), shoulders=((-0.3, 0.15), (-0.3, -0.15)), elbows=(-0.9, -0.9),
               lean=0.05, pelvis_z=-0.15)
        return
    p.pose(f, hips=(-1.5, -1.5), knees=(1.5, 1.5),
           shoulders=((0.05, 0.15), (-2.0, -0.7) if sorbo else (-0.8, -1.2)),
           elbows=(-0.6, -1.0 if sorbo else -1.7), lean=0.05, pelvis_z=-0.15)


def naves_cielo(n, dz=-3.5):
    """Las otras dos naves del equipo A, al fondo del cielo."""
    for i, x in enumerate((-6.5, 6.5)):
        c = Vector((x, 20.0, 17.0 + dz))
        nv = nave_noche(c, 0.55)
        for f in range(1, n + 1, 8):
            key(nv, f, location=c + Vector((0, 0, 0.25 * math.sin(f * 0.15 + i))))


def planeta(c, f_in, r=4.0):
    """Planeta lila con anillo rosa que aparece en el cielo."""
    c = Vector(c)
    piv = pivot("planeta", tuple(c))
    s = sphere("planeta_esfera", tuple(c), (r,) * 3, mat("planeta_m", srgb(*LILA), 0.6, emit=1.4), piv, 48, 24)
    s.visible_shadow = False
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.6, minor_radius=r * 0.08, location=tuple(c))
    t = bpy.context.active_object
    t.name = "planeta_anillo"
    t.data.materials.append(mat("planeta_anillo_m", srgb(*ROSA), 0.4, emit=3.0))
    t.rotation_euler = (math.radians(72), math.radians(-18), 0)
    t.visible_shadow = False
    attach(t, piv)
    key(piv, 1, scale=(0.001,) * 3)
    key(piv, f_in - 1, scale=(0.001,) * 3)
    key(piv, f_in + 5, scale=(1.12,) * 3)
    key(piv, f_in + 9, scale=(1.0,) * 3)
    return piv


def contador(textos, loc, f0, paso, size=0.16, col=AMARILLO, n="cuenta"):
    """Números que se van sustituyendo (el último se queda)."""
    for i, tx in enumerate(textos):
        fi = f0 + i * paso
        t = cartel(f"{n}{i}", tx, loc, fi, size=size * (1.25 if i == len(textos) - 1 else 1.0), col=col)
        if i < len(textos) - 1:
            key(t, fi + paso - 1, scale=(1, 1, 1))
            key(t, fi + paso, scale=(0.001,) * 3)


def plano_escaneo(n, centro, ancho, f0, f1, z0=2.1, z1=0.05):
    """Lámina roja de escáner que baja de la cabeza a los pies."""
    m = mat("escaner_m", srgb(*ROJO), 0.3, emit=9.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45
    c = Vector(centro)
    s = cube(n, (c.x, c.y, z0), (ancho, ancho, 0.006), m)
    s.visible_shadow = False
    base = tuple(s.scale)                                                 # cube() guarda las medidas en la escala
    oculto = tuple(0.001 * v for v in base)
    key(s, 1, scale=oculto, location=Vector((c.x, c.y, z0)))
    key(s, f0 - 1, scale=oculto, location=Vector((c.x, c.y, z0)))
    key(s, f0, scale=base, location=Vector((c.x, c.y, z0)))
    key(s, f1, scale=base, location=Vector((c.x, c.y, z1)))
    key(s, f1 + 1, scale=oculto, location=Vector((c.x, c.y, z1)))
    return s


def luces_disco(c, n):
    """Dos focos de colores que barren a los bailarines."""
    c = Vector(c)
    for i, col in enumerate(((1.0, 0.25, 0.85), (0.1, 0.9, 1.0))):
        bpy.ops.object.light_add(type="SPOT", location=(c.x + (-2.5 if i == 0 else 2.5), c.y - 1.0, 4.5))
        L = bpy.context.active_object
        L.name = f"disco{i}"
        L.data.energy = 900
        L.data.color = col
        L.data.spot_size = math.radians(35)
        L.data.spot_blend = 0.5
        for f in range(1, n + 1, 6):
            dx = 1.1 * math.sin(f * 0.25 + i * 2.0)
            L.rotation_euler = (Vector((c.x + dx, c.y, 0.8)) - Vector(L.location)).to_track_quat("-Z", "Y").to_euler()
            L.keyframe_insert("rotation_euler", frame=f)


def penumbra(factor=0.12):
    """De madrugada: proyectores casi apagados, luna más tenue y grada a oscuras (solo brillan los ojos)."""
    for o in bpy.data.objects:
        if o.type != "LIGHT":
            continue
        if o.name.startswith("proyector_"):
            o.data.energy *= factor
        elif o.name == "sol":
            o.data.energy *= 0.25
        elif o.data.type == "AREA":
            o.data.energy *= 0.3


def madrugada():
    """Tras finalizar(): contraluz y cielo casi apagados (si no, la noche se ve de día)."""
    rim = bpy.data.objects.get("rim")
    if rim is not None:
        rim.data.energy *= 0.12
    w = bpy.context.scene.world
    bg = w.node_tree.nodes.get("Background") if w and w.use_nodes else None
    if bg is not None:
        bg.inputs[1].default_value *= 0.35


def foco(c, energia=2600, ang=26):
    c = Vector(c)
    bpy.ops.object.light_add(type="SPOT", location=(c.x, c.y - 1.2, 6.5))
    L = bpy.context.active_object
    L.name = "foco_solo"
    L.data.energy = energia
    L.data.spot_size = math.radians(ang)
    L.data.spot_blend = 0.35
    L.data.color = (1.0, 0.96, 0.88)
    L.rotation_euler = (Vector((c.x, c.y, 0.6)) - Vector(L.location)).to_track_quat("-Z", "Y").to_euler()
    return L


# ------------------------------------------------------------------ escenas
def s_bajan(sc, dur):
    n = F(dur)
    ks = ("haaland", "cr7", "messi", "neymar")
    cs = {k: copia(k) for k in ks}
    estadio_noche()
    nv = nave_noche(NAVE9, 0.38)
    for f in range(1, n + 1, 2):
        key(nv, f, location=NAVE9 + Vector((0, 0, 0.05 * math.sin(f * 0.35))), rotation_euler=(0, 0, 0.18 * f / FPS))
    bpy.ops.object.light_add(type="POINT", location=tuple(NAVE9 + Vector((0, 0, -0.6))))
    bajo = bpy.context.active_object
    bajo.data.energy = 600
    bajo.data.color = (0.6, 0.95, 1.0)
    hz = haz_nave(NAVE9, alto=NAVE9.z - 0.25)
    hb = bpy.data.materials["haz_nave_m"].node_tree.nodes["Principled BSDF"]
    hb.inputs["Emission Strength"].default_value = 0.9
    hb.inputs["Alpha"].default_value = 0.04
    naves_cielo(n)
    fh = F(2.4)                                                           # el haz se recoge
    key(hz, 1, scale=(1, 1, 1))
    key(hz, fh, scale=(1, 1, 1))
    key(hz, fh + 6, scale=(0.001, 0.001, 1))
    for j, (k, p) in enumerate(cs.items()):                              # bajan dentro del haz, de una en una
        x = (-1.2, -0.4, 0.4, 1.2)[j]
        fa = 3 + 6 * j
        p.place((x, NAVE9.y, 0.95), 0.0, 1)
        p.place((x, NAVE9.y, 0.95), 0.0, fa)
        p.place((x, NAVE9.y, 0.0), 0.0, fa + 12)
        p.pose(1, hips=(-0.1, 0.1), knees=(0.2, 0.2), shoulders=((0.0, 0.5), (0.0, -0.5)), elbows=(-0.1, -0.1))
        p.pose(fa, hips=(-0.1, 0.1), knees=(0.2, 0.2), shoulders=((0.0, 0.5), (0.0, -0.5)), elbows=(-0.1, -0.1))
        quieto(p, fa + 12)
        p.expresion(1, "neutral")
        ojos_copia(p, 1, 0.0)
        ojos_copia(p, fa + 11, 0.0)
        ojos_copia(p, fa + 13, 22.0)                                      # se encienden al tocar el césped
        ojos_copia(p, fa + 18, 9.0)
        p.cabeza(1, 0.0, -0.1, 0.0)
        p.cabeza(F(2.5), 0.0, -0.1, 0.0)
        p.cabeza(F(2.65), 0.0, 0.0, 0.22)                                  # las cuatro a la vez: inclinan la cabeza
        p.expresion(F(2.65), "picaro")
    camera(sc, "c1", 0, dur, (0.0, 0.2, 1.3), (0.0, 0.8, 1.3), (0.0, NAVE9.y, 2.0), (0.0, NAVE9.y, 1.25), lens=18)


def s_escaneo(sc, dur):
    n = F(dur)
    cr, cp = crack("cr7"), copia("cr7")
    estadio_noche()
    A, B = Vector((-0.62, 3.5, 0.0)), Vector((0.62, 3.5, 0.0))
    cr.place(tuple(A), yaw_hacia(A, (1.0, 1.9)), 1)                    # tres cuartos: se miran y se ven las caras
    cp.place(tuple(B), yaw_hacia(B, (-1.0, 1.9)), 1)
    for p in (cr, cp):
        p.reposo(1)
    cr.expresion(1, "sorpresa")
    cp.expresion(1, "neutral")
    fm = F(1.25)                                                          # la copia le imita a la vez
    for p in (cr, cp):
        brazos_cruzados(p, fm)
        p.cabeza(fm, 0.0, 0.0, 0.0)
        p.cabeza(F(2.3), 0.0, 0.0, 0.2 if p is cr else -0.2)
    cr.expresion(fm + 2, "enfadado")
    cr.expresion(F(2.35), "sorpresa")
    cp.expresion(F(2.35), "picaro")
    vida(cr, dur, 1101)
    es, ojos, boca = droide_bot("espia", (0.0, 3.25, 1.6), 0.0, 0.42, ROJO)  # el droide espía del cap. 6
    flotar(es, 1, n, (0.0, 3.25, 1.6), amp=0.05)
    plano_escaneo("escaneo1", B, 0.42, F(0.25), F(1.2))
    plano_escaneo("escaneo2", B, 0.42, F(1.35), F(2.3))
    cartel("txt_copia", "COPIA 100%", (0.62, 3.2, 2.6), F(2.4), size=0.11, col=ROJO)
    luz_cara((0.0, 1.7, 2.1), 70)
    camera(sc, "c1", 0, dur, (0.0, -0.75, 1.5), (0.0, -0.5, 1.5), (0.0, 3.5, 1.5), lens=24)


def s_abdominales(sc, dur):
    n = F(dur)
    cr, cp = crack("cr7"), copia("cr7")
    estadio_noche()
    k = 1.87 / 1.80
    nuca = ((0.3, 2.6), (0.3, -2.6))
    for p, x in ((cr, -0.5), (cp, 0.5)):
        p.place((x, 3.6, -0.475 * k), 0.0, 1)
    for i, f in enumerate(range(1, n + 1, 2)):                           # la copia: sin parar, a toda velocidad
        arriba = i % 2 == 1
        cp.pose(f, hips=(-1.5, -1.5), knees=(0.05, 0.05), shoulders=nuca, elbows=(-2.2, -2.2),
                lean=0.25 if arriba else -1.3, pelvis_z=-0.15)
    cp.expresion(1, "neutral")
    fp = F(1.7)                                                           # Cristiano se para a mirarla
    for i, f in enumerate(range(1, fp, 9)):
        arriba = i % 2 == 1
        cr.pose(f, hips=(-1.5, -1.5), knees=(0.05, 0.05), shoulders=nuca, elbows=(-2.2, -2.2),
                lean=0.25 if arriba else -1.3, pelvis_z=-0.15)
        cr.expresion(f, "grito" if arriba else "enfadado")
    cr.pose(fp + 3, hips=(-1.5, -1.5), knees=(0.05, 0.05), shoulders=((0.1, 0.3), (0.1, -0.3)), elbows=(-0.3, -0.3),
            lean=0.15, pelvis_z=-0.15)
    cr.cabeza(fp, 0.0, 0.0, 0.0)
    cr.cabeza(fp + 4, -0.55, 0.05, 0.0)
    cr.mirar(fp + 4, -0.4, 0.0)
    cr.expresion(fp + 3, "sorpresa")
    vida(cr, dur, 1102, skip=((0, 1.7),))
    contador(("200", "400", "600", "800", "1000"), (0.6, 4.3, 1.95), F(0.55), 7)
    luz_cara((0.0, 2.0, 1.8), 70)
    camera(sc, "c1", 0, dur, (0.1, 0.0, 2.25), (0.08, 0.2, 2.2), (0.0, 3.9, 0.6), lens=27)


def s_baile(sc, dur):
    n = F(dur)
    ne, cp = crack("neymar"), copia("neymar")
    estadio_noche()
    ne.place((-0.6, 3.6, 0), 0.25, 1)
    cp.place((0.6, 3.6, 0), -0.25, 1)
    bailar(cp, 1, n, cada=4, amp=1.25)                                    # la copia: más rápido y más grande
    cp.expresion(1, "picaro")
    fq = F(1.55)                                                          # «y Neymar se pica»
    bailar(ne, 1, fq - 1, cada=8)
    ne.expresion(1, "feliz")
    jarras(ne, fq + 3)
    ne.expresion(fq + 2, "enfadado")
    ne.cabeza(fq + 2, -0.35, 0.0, 0.0)
    ne.mirar(fq + 2, -0.35, 0.0)
    f2 = F(2.15)
    ne.cabeza(f2, 0.0, 0.0, 0.0)
    ne.mirar(f2, 0.0, 0.0)
    bailar(ne, f2, n, cada=4, amp=1.25, fase=1)
    ne.expresion(f2, "grito")
    vida(ne, dur, 1103)
    luces_disco((0.0, 3.6), n)
    luz_cara((0.0, 1.8, 2.0), 60)
    camera(sc, "c1", 0, dur, (0.0, 0.15, 1.35), (0.0, 0.35, 1.35), (0.0, 3.6, 1.15), lens=24)


def s_mate(sc, dur):
    n = F(dur)
    me, cp = crack("messi"), copia("messi")
    estadio_noche()
    banco((0.0, 4.0))
    for p, x in ((me, -0.45), (cp, 0.45)):
        p.place((x, 3.8, 0), 0.0, 1)
        sentado(p, 1)
        mate_mano(p, 1)
    for t in (0.55, 1.75, 2.75):                                         # sorben a la vez
        for p in (me, cp):
            sentado(p, F(t), sorbo=False)
            sentado(p, F(t) + 5, sorbo=True)
            sentado(p, F(t) + 14, sorbo=True)
            sentado(p, F(t) + 19, sorbo=False)
    cp.expresion(1, "feliz")
    me.expresion(1, "neutral")
    me.cabeza(F(1.3), 0.0, 0.0, 0.0)
    me.cabeza(F(1.5), -0.45, 0.0, 0.0)                                    # mira a la copia... y sonríe
    me.mirar(F(1.5), -0.35, 0.0)
    me.expresion(F(1.6), "feliz")
    me.cabeza(F(2.5), 0.0, 0.0, 0.0)
    me.mirar(F(2.5), 0.0, 0.0)
    vida(me, dur, 1104)
    er = cartel("txt_error", "ERROR", (0.6, 3.5, 2.3), F(0.95), size=0.11, col=ROJO)
    for f in range(F(1.4), n, 12):                                       # parpadea: se apaga 3 de cada 12 fotogramas
        for df, v, o in ((0, 1.0, 9.0), (8, 1.0, 9.0), (9, 0.001, 1.5), (11, 0.001, 1.5)):
            key(er, f + df, scale=(v,) * 3)
            ojos_copia(cp, f + df, o)
    luz_cara((0.0, 2.2, 1.6), 60)
    camera(sc, "c1", 0, dur, (0.0, 0.55, 1.25), (0.0, 0.75, 1.25), (0.0, 3.8, 1.05), lens=26)


def s_aviso(sc, dur):
    n = F(dur)
    ks = ("cr7", "messi", "neymar", "haaland")
    ps = {k: crack(k) for k in ks}
    cs = {k: copia(k) for k in ("cr7", "neymar", "haaland")}            # la de Messi no corre: está con el mate
    m, piezas, mano, piv = m_droide()
    estadio_noche()
    M0 = Vector((-0.9, 3.1, 0.0))
    m.place(tuple(M0), yaw_hacia(M0, (0.5, 1.2)), 1)
    m.reposo(1)
    m.expresion(1, "triste")
    hablar(m, F(0.2), n - 6, "triste", "grito", cada=4)
    m.pose(F(1.6), shoulders=((0.05, 0.12), (-0.9, -0.4)), elbows=(-0.2, -1.2))   # explica, con la mano abierta
    m.reposo(F(2.6))
    vida(m, dur, 1105)
    for j, (k, p) in enumerate(ps.items()):                              # escuchan a M
        P = Vector(((0.15, 0.75, 1.35, 1.9)[j], (3.6, 3.95, 3.6, 3.95)[j], 0.0))
        p.place(tuple(P), yaw_hacia(P, M0), 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        p.expresion(F(2.4) + j, "sorpresa")
        vida(p, dur, 1110 + j)
    for j, (k, p) in enumerate(cs.items()):                              # «y nunca se cansan»: pasan esprintando por delante
        a, b = Vector((-4.0, 2.2 - 0.25 * j, 0)), Vector((5.0, 2.2 - 0.25 * j, 0))
        f0 = F(2.0) + 9 * j
        p.place(tuple(a), yaw_hacia(a, b), 1)
        p.correr(f0, f0 + 30, a, b, yaw=yaw_hacia(a, b), pasos_s=3.4)
        p.expresion(1, "neutral")
    luz_cara((-0.3, 1.6, 2.0), 70)
    camera(sc, "c1", 0, dur, (0.45, -0.9, 1.45), (0.4, -0.7, 1.45), (0.45, 4.0, 1.45), lens=22)


def s_revancha(sc, dur):
    n = F(dur)
    estadio_noche()
    NV = Vector((2.8, 10.5, 5.4))                                         # detrás, a la derecha: el planeta sale arriba a la izquierda
    nv = nave_noche(NV, 0.38)
    for f in range(1, n + 1, 2):
        key(nv, f, location=NV + Vector((0, 0, 0.05 * math.sin(f * 0.35))), rotation_euler=(0, 0, 0.18 * f / FPS))
    naves_cielo(n)
    C0 = Vector((0.55, 3.8, 0.0))
    cap, ojos, boca = droide_bot("capitan_a", tuple(C0), 0.0, 1.45, ROJO)
    oro = bpy.data.materials["droide_metal"].node_tree.nodes["Principled BSDF"]
    oro.inputs["Base Color"].default_value = (*srgb(230, 176, 60), 1)
    oro.inputs["Metallic"].default_value = 0.7
    oro.inputs["Roughness"].default_value = 0.3
    a = cartel("txt_capitan_a", "A", (C0.x, C0.y - 0.4, 1.08 * 1.45 + 0.02), 1, size=0.34, col=ROJO)   # insignia del equipo A
    attach(a, cap)
    flotar(cap, 1, n, tuple(C0), amp=0.06)
    hablar_droide(boca, F(0.1), F(2.6), seed=7)
    planeta((-5.0, 26.0, 22.5), F(1.75), r=3.2)
    luz_cara((0.5, 1.6, 2.4), 90)
    camera(sc, "c1", 0, dur, (0.0, 0.6, 0.85), (0.0, 0.8, 0.9), (0.3, 4.5, 2.2), (0.2, 4.5, 2.35), lens=20)


def s_noche(sc, dur):
    n = F(dur)
    cp = copia("messi")
    estadio_noche()
    penumbra()
    POST.append(madrugada)
    banco((0.0, 6.3))
    mate_suelto("mate_banco", (-0.55, 6.3, 0.54))
    P0 = Vector((0.0, 6.1, 0.0))
    cp.place(tuple(P0), 0.0, 1)
    sentado(cp, 1, mate=False)
    cp.expresion(1, "neutral")
    ojos_copia(cp, 1, 4.0)
    fl = F(0.85)
    ojos_copia(cp, fl, 4.0)
    ojos_copia(cp, fl + 4, 14.0)                                         # se activa
    sentado(cp, fl, mate=False)
    cp.cabeza(fl, 0.0, 0.0, 0.0)
    cp.cabeza(fl + 5, 0.0, 0.12, 0.0)
    fs = F(1.2)
    cp.pose(fs, hips=(-0.7, -0.7), knees=(0.9, 0.9), shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.2, -0.2),
            lean=0.35, pelvis_z=-0.08)
    quieto(cp, fs + 8)
    cp.cabeza(fs + 8, 0.0, 0.0, 0.0)
    P1 = Vector((0.15, 3.9, 0.0))                                         # anda solo hacia el balón
    cp.correr(fs + 10, n, P0, P1, yaw=yaw_hacia(P0, P1), pasos_s=1.9, amp=0.45, arranque=0.4)
    balon_n("balon_noche", (0.15, 3.45, 0.11))
    foco((0.1, 4.0), energia=1400, ang=30)
    camera(sc, "c1", 0, dur, (0.6, -0.4, 1.6), (0.5, -0.1, 1.55), (0.1, 4.2, 0.4), lens=22)


def s_pregunta(sc, dur):
    n = F(dur)
    cp = copia("messi")
    estadio_noche()
    penumbra()
    POST.append(madrugada)
    C = Vector((0.0, 3.4, 0.0))
    cp.place(tuple(C), 0.0, 1)
    cp.expresion(1, "neutral")
    b = balon_n("balon_toques", (0.0, 3.0, 1.0))
    golpes = list(range(4, n - 6, 12))                                    # toques con las rodillas, alternas
    for i, f in enumerate(golpes):
        lado = i % 2
        hips = (-1.35, -0.05) if lado == 0 else (-0.05, -1.35)
        knees = (1.45, 0.1) if lado == 0 else (0.1, 1.45)
        cp.pose(f, hips=hips, knees=knees, shoulders=((0.1, 0.45), (0.1, -0.45)), elbows=(-0.4, -0.4), lean=0.1)
        cp.pose(f + 6, hips=(-0.05, -0.05), knees=(0.1, 0.1), shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.3, -0.3),
                lean=0.05)
        sc.frame_set(f)
        rod = world(cp.knee["L" if lado == 0 else "R"]).translation
        toque = Vector((rod.x, rod.y - 0.05, rod.z + 0.16))
        key(b, f, location=toque)
        key(b, f + 6, location=toque + Vector((0, 0, 0.55)))
    cp.cabeza(1, 0.0, -0.35, 0.0)                                         # mira el balón
    fc = F(1.55)                                                          # los ojos pasan de rojo a cian, como M
    color_ojos(cp, fc - 1, ROJO)
    color_ojos(cp, fc + 1, CIAN)
    ojos_copia(cp, fc - 1, 9.0)
    ojos_copia(cp, fc + 2, 25.0)
    ojos_copia(cp, fc + 8, 10.0)
    sc.frame_set(1)
    cara = world(cp.head).translation
    destello(cara + Vector((0, -0.25, 0)), fc, col=CIAN, tam=0.55, n="dc")
    cartel("txt_preg", "¿QUÉ BUSCA LA\nCOPIA DE MESSI?", (0.0, 2.6, 2.08), F(0.3), size=0.09, col=CIAN)
    foco(tuple(C), energia=2600, ang=24)
    luz_cara((0.0, 2.0, 1.9), 55)
    camera(sc, "c1", 0, dur, (0.0, 0.5, 1.5), (0.0, 0.65, 1.5), (0.0, 3.6, 1.05), lens=22)


ESCENAS = {"bajan": s_bajan, "escaneo": s_escaneo, "abdominales": s_abdominales, "baile": s_baile, "mate": s_mate,
           "aviso": s_aviso, "revancha": s_revancha, "noche": s_noche, "pregunta": s_pregunta}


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
    for fn in POST:
        fn()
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
