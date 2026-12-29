"""«La Concentración», temporada 2, capítulo 2: El error. Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.t2cap02 SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]
La escena «pantalla» (no sale en el vídeo) renderiza la imagen del monitor de la nave: va antes de «boton»."""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from . import t2cap01 as T1
from .cap07 import destello
from .cap08 import droide_bot, flotar, sala
from .cap09 import AMARILLO, CIAN, ROJO, ROSA, balon_n, cartel, crack, estadio_noche, ondas_hacia
from .cap10 import corazon, corazones, luz_cara, m_droide, pie, yaw_hacia
from .core import apoyar_pies, attach, cube, key, mat, sphere, srgb, world
from .pulido import finalizar
from .t2cap01 import color_ojos, copia, foco, madrugada, naves_cielo, ojos_copia, penumbra, quieto
from .video_penalti import FPS, F, camera, chute, vida

NOCHE = (10, 16, 42)
SOL_ALBA = (255, 196, 120)


# ------------------------------------------------------------------ amanecer
def cielo_alba(f0=None, f1=None):
    """Cielo de amanecer: degradado naranja en el horizonte, rosa, lila y azul arriba.
    Con f0 y f1 pasa de la noche (como en la madrugada) al alba entre esos fotogramas."""
    w = bpy.context.scene.world
    nt, ln = w.node_tree.nodes, w.node_tree.links
    bg = nt["Background"]
    tc = nt.new("ShaderNodeTexCoord")
    sep = nt.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Generated"], sep.inputs[0])
    rp = nt.new("ShaderNodeValToRGB")
    ln.new(sep.outputs[2], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (*srgb(255, 170, 90), 1)
    e[1].position, e[1].color = 1.0, (*srgb(50, 60, 135), 1)
    for pos, col in ((0.28, (255, 135, 105)), (0.5, (215, 110, 160)), (0.75, (110, 80, 165))):
        el = e.new(pos)
        el.color = (*srgb(*col), 1)
    if f0 is None:
        ln.new(rp.outputs[0], bg.inputs[0])
        return
    mx = nt.new("ShaderNodeMixRGB")
    mx.inputs["Color1"].default_value = (*[0.35 * c for c in srgb(*NOCHE)], 1)     # la noche de la madrugada
    ln.new(rp.outputs[0], mx.inputs["Color2"])
    ln.new(mx.outputs[0], bg.inputs[0])
    fac = mx.inputs["Fac"]
    for f, v in ((1, 0.0), (f0, 0.0), (f1, 1.0)):
        fac.default_value = v
        fac.keyframe_insert("default_value", frame=f)


def luces_alba(f0=None, f1=None):
    """Proyectores que se apagan y sol bajo y cálido desde el fondo, un poco a la derecha."""
    sol = bpy.data.objects.get("sol")
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name.startswith("proyector_"):
            e0 = o.data.energy
            if f0 is None:
                o.data.energy = 0.08 * e0
            else:
                for f, v in ((1, 0.12 * e0), (f0, 0.12 * e0), (f1, 0.08 * e0)):
                    o.data.energy = v
                    o.data.keyframe_insert("energy", frame=f)
    fm = bpy.data.materials.get("foco")
    if fm is not None:
        es = fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        e0 = es.default_value
        if f0 is None:
            es.default_value = 0.12 * e0
        else:
            for f, v in ((1, e0), (f0, e0), (f1, 0.12 * e0)):
                es.default_value = v
                es.keyframe_insert("default_value", frame=f)
    if sol is None:
        return
    sol.rotation_euler = (math.radians(90 - 14), 0, math.radians(155))
    fin = (2.4, (1.0, 0.74, 0.52))
    if f0 is None:
        sol.data.energy, sol.data.color = fin
        return
    for f, (en, col) in ((1, (0.09, (0.65, 0.75, 1.0))), (f0, (0.09, (0.65, 0.75, 1.0))), (f1, fin)):
        sol.data.energy, sol.data.color = en, col
        sol.data.keyframe_insert("energy", frame=f)
        sol.data.keyframe_insert("color", frame=f)


def sol_disco(elev=(24.0, 24.0), frames=(1, 2), d=80.0, az=40.0, r=4.2):
    """El sol saliendo por detrás de la grada del fondo (disco emisivo y halo)."""
    m = mat("sol_disco_m", srgb(*SOL_ALBA), 0.5, emit=5.0)
    h = mat("sol_halo_m", srgb(255, 150, 90), 0.5, emit=1.6)
    h.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.3
    a = math.radians(az)
    s = sphere("sol_disco", (0, 0, 0), (r,) * 3, m, None, 32, 16)
    ha = sphere("sol_halo", (0, 0, 0), (1.7 * r,) * 3, h, None, 32, 16)
    for o in (s, ha):
        o.visible_shadow = False
        for f, el in zip(frames, elev):
            key(o, f, location=Vector((d * math.sin(a), d * math.cos(a), 1.2 + d * math.tan(math.radians(el)))))
    return s


def alba(n, naves=False):
    """Amanecer ya hecho (escenas después del time-lapse)."""
    cielo_alba()
    luces_alba()
    sol_disco()
    if naves:
        naves_cielo(n)


# ------------------------------------------------------------------ ayudas
def mano(p, s):
    return world(bpy.data.objects[f"{p.n}_mano{s}"]).translation.copy()


def pegar_a_manos(sc, b, p, f0, f1, off=(0.0, 0.0, 0.0)):
    """Tras finalizar(): el balón va entre las dos manos fotograma a fotograma, con la animación ya definitiva
    (el retraso de codos y hombros de finalizar movería las manos respecto a lo calculado antes)."""
    def fn():
        o = Vector(off)
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            q = world(p.root).to_3x3().normalized().to_quaternion()
            key(b, f, location=(mano(p, "L") + mano(p, "R")) / 2 + q @ o)
    T1.POST.append(fn)


def toques(sc, p, b, f0, f1, cada=12, alto=0.55, yaw=0.0):
    """Toques con las rodillas, alternas (como al final del capítulo 1). Devuelve los contactos."""
    d = Vector((math.sin(yaw), -math.cos(yaw), 0.0))
    golpes = list(range(f0, f1, cada))
    for i, f in enumerate(golpes):
        lado = i % 2
        hips = (-1.35, -0.05) if lado == 0 else (-0.05, -1.35)
        knees = (1.45, 0.1) if lado == 0 else (0.1, 1.45)
        p.pose(f, hips=hips, knees=knees, shoulders=((0.1, 0.45), (0.1, -0.45)), elbows=(-0.4, -0.4), lean=0.1)
        p.pose(f + cada // 2, hips=(-0.05, -0.05), knees=(0.1, 0.1), shoulders=((0.05, 0.3), (0.05, -0.3)),
               elbows=(-0.3, -0.3), lean=0.05)
        sc.frame_set(f)
        rod = world(p.knee["L" if lado == 0 else "R"]).translation
        toque = Vector((rod.x, rod.y, rod.z + 0.16)) + 0.05 * d
        key(b, f, location=toque)
        key(b, f + cada // 2, location=toque + Vector((0, 0, alto)))
    return golpes


def coger(p, f, lean=0.0, twist=0.0):
    """Balón cogido con las dos manos delante de la tripa (medido con sonda: manos a ±0,17 m)."""
    p.pose(f, shoulders=((-0.7, -0.7), (-0.7, 0.7)), elbows=(-0.6, -0.6), lean=lean, twist=twist)


def espalda(p, f, hips=(0.0, 0.0), knees=(0.05, 0.05), lean=-0.04):
    """Manos a la espalda (escondiendo el balón): manos a ±0,19 m y 0,40 m por detrás."""
    p.pose(f, hips=hips, knees=knees, shoulders=((1.0, -0.5), (1.0, 0.5)), elbows=(-0.3, -0.3), lean=lean)


def pase(p, f, izq=False):
    """Pase corto: pierna atrás (f-3), contacto (f), acompaña (f+4) y vuelve (f+9)."""
    def h(v):
        return (v, 0.0) if izq else (0.0, v)
    br = dict(shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.4, -0.4))
    p.pose(f - 3, hips=h(0.45), knees=h(0.55), lean=0.05, **br)
    p.pose(f, hips=h(-0.3), knees=h(0.15), lean=0.0, **br)
    p.pose(f + 4, hips=h(-0.55), knees=h(0.2), lean=-0.05, **br)
    p.pose(f + 9, hips=(0.0, 0.0), knees=(0.05, 0.05), shoulders=((0.05, 0.15), (0.05, -0.15)), elbows=(-0.3, -0.3))


def paredes(sc, a, b, bal, f0, f1, paso=9):
    """Se la pasan de primeras entre a y b."""
    fs = list(range(f0, f1, paso))
    for i, f in enumerate(fs):
        src, dst = (a, b) if i % 2 == 0 else (b, a)
        pase(src, f, izq=bool(i // 2 % 2))
        key(bal, f, location=pie(sc, src, f))
        key(bal, f + paso, location=pie(sc, dst, f + paso))
    return fs


def mirar_a(p, f, objetivo):
    """Gira el cuerpo entero hacia un punto (se queda en su sitio)."""
    q = p.root.location.copy()
    p.place(tuple(q), yaw_hacia(q, objetivo), f)


# ------------------------------------------------------------------ escenas
def s_pilla(sc, dur):
    n = F(dur)
    me, cp = crack("messi"), copia("messi", ojos=CIAN)
    estadio_noche()
    penumbra()
    T1.POST.append(madrugada)
    C = Vector((0.45, 3.4, 0.0))
    cp.place(tuple(C), 0.0, 1)
    cp.expresion(1, "feliz")
    ojos_copia(cp, 1, 10.0)
    b = balon_n("balon_toques", (0.45, 3.0, 1.0))
    toques(sc, cp, b, 2, n + 12)
    cp.cabeza(1, 0.0, -0.35, 0.0)                                         # mira el balón
    M0, M1 = Vector((-2.7, 5.5, 0.0)), Vector((-1.05, 4.95, 0.0))         # Messi entra por la izquierda
    fw = F(1.05)
    yw = yaw_hacia(M0, M1)
    me.place(tuple(M0), yw, 1)
    me.correr(1, fw, M0, M1, yaw=yw, pasos_s=1.9, amp=0.45, frenada=0.3)
    me.place(tuple(M1), yw, fw + 1)
    me.place(tuple(M1), yaw_hacia(M1, C), fw + 7)                         # se gira hacia la copia...
    me.pose(fw + 7, shoulders=((-0.45, 0.55), (-0.45, -0.55)), elbows=(-1.2, -1.2))   # ...y abre las manos: ¿qué?
    me.expresion(1, "neutral")
    me.expresion(fw + 6, "sorpresa")
    me.cabeza(fw + 6, 0.0, 0.08, 0.0)
    vida(me, dur, 1201, skip=((0, 1.3),))
    foco(tuple(C), energia=2600, ang=24)
    luz_cara((-0.8, 2.6, 2.0), 45)
    camera(sc, "c1", 0, dur, (-0.05, -0.05, 1.5), (-0.08, 0.15, 1.48), (-0.2, 4.2, 0.45), (-0.15, 4.2, 0.5), lens=22)


def s_esconde(sc, dur):
    n = F(dur)
    cp = copia("messi", ojos=CIAN)
    estadio_noche()
    penumbra()
    T1.POST.append(madrugada)
    C = Vector((0.45, 3.4, 0.0))
    cp.place(tuple(C), 0.0, 1)
    cp.expresion(1, "feliz")
    ojos_copia(cp, 1, 10.0)
    b = balon_n("pelota_esconde", (0.45, 3.0, 1.0))                     # no es «balon*»: va en las manos (sin choques)
    toques(sc, cp, b, 3, 4)                                               # un último toque
    cp.cabeza(1, 0.0, -0.35, 0.0)
    fv = 8                                                                # ¡le ha visto!
    cp.cabeza(fv, 0.0, -0.3, 0.0)
    cp.cabeza(fv + 3, 0.6, 0.05, 0.0)
    cp.expresion(fv + 2, "sorpresa")
    ojos_copia(cp, fv, 10.0)
    ojos_copia(cp, fv + 2, 26.0)
    ojos_copia(cp, fv + 9, 12.0)
    cartel("txt_exc", "!", (C.x + 0.62, C.y - 0.2, 2.02), fv, size=0.3, col=AMARILLO)
    fc = 15                                                               # lo coge con las dos manos
    cp.pose(fc - 4, hips=(-0.05, -0.05), knees=(0.1, 0.1), shoulders=((-0.9, -0.5), (-0.9, 0.5)), elbows=(-0.3, -0.3))
    coger(cp, fc)
    coger(cp, fc + 3)
    fh = 25                                                               # y lo esconde detrás de la espalda
    espalda(cp, fh)
    espalda(cp, n)
    pegar_a_manos(sc, b, cp, fc, n, off=(0.0, -0.02, 0.0))
    fs = 31                                                               # cara de no haber roto un plato
    cp.cabeza(fs - 3, 0.6, 0.05, 0.0)
    cp.cabeza(fs + 3, -0.1, 0.12, 0.2)
    cp.mirar(fs + 3, 0.25, 0.3)
    cp.expresion(fs, "feliz")
    for f in (fs + 12, fs + 13, fs + 15):                                 # parpadeo de droide
        ojos_copia(cp, f, 12.0 if f != fs + 13 else 1.0)
    foco(tuple(C), energia=2600, ang=24)
    luz_cara((0.2, 1.9, 1.9), 45)
    camera(sc, "c1", 0, dur, (0.3, 0.7, 1.45), (0.32, 0.85, 1.43), (0.42, 3.4, 1.12), lens=24)


def s_tacon(sc, dur):
    n = F(dur)
    me, cp = crack("messi"), copia("messi", ojos=CIAN)
    estadio_noche()
    penumbra()
    T1.POST.append(madrugada)
    M = Vector((-1.1, 5.6, 0.0))
    C = Vector((0.6, 4.0, 0.0))
    me.place(tuple(M), yaw_hacia(M, C), 1)
    me.reposo(1)
    me.expresion(1, "picaro")
    yb = yaw_hacia(C, C + (C - M))                                        # de espaldas a Messi
    cp.place(tuple(C), yaw_hacia(C, M), 1)
    cp.expresion(1, "neutral")
    ojos_copia(cp, 1, 10.0)
    b1 = balon_n("pelota_espalda", (0.0, 0.0, 0.0))                     # el primero sigue escondido
    espalda(cp, 1)
    pegar_a_manos(sc, b1, cp, 1, n, off=(0.0, -0.02, 0.0))
    fp = F(0.45)                                                          # Messi le pasa otro
    b = balon_n("balon_otro", tuple(pie(sc, me, 1)))
    key(b, 1, location=pie(sc, me, 1))
    chute(me, fp, tuple(M), yaw_hacia(M, C))
    me.reposo(fp + 14)
    ft = F(0.75)                                                          # la copia se da la vuelta
    cp.place(tuple(C), yaw_hacia(C, M), ft)
    cp.place(tuple(C), yb, ft + 7)
    cp.expresion(ft + 4, "picaro")
    fb = F(1.45)                                                          # tacón con la izquierda
    espalda(cp, fb - 9, hips=(-0.45, 0.0), knees=(0.35, 0.05))
    espalda(cp, fb - 3, hips=(-0.2, 0.0), knees=(0.6, 0.05))
    espalda(cp, fb, hips=(0.4, 0.0), knees=(0.8, 0.05))
    espalda(cp, fb + 4, hips=(0.75, 0.0), knees=(1.3, 0.05))
    espalda(cp, fb + 12)
    sc.frame_set(1)
    q = Vector((math.cos(yb), math.sin(yb)))                              # ejes locales de la copia girada
    lx, ly = Vector((q.x, q.y, 0.0)), Vector((-q.y, q.x, 0.0))
    talon = C + (-0.12) * lx + 0.53 * ly + Vector((0, 0, 0.11))
    key(b, fp + 3, location=pie(sc, me, fp + 3))
    key(b, fb, location=talon)
    fr = fb + 14
    key(b, fr, location=pie(sc, me, fr))
    key(b, n, location=pie(sc, me, fr) + Vector((0.05, -0.04, 0.0)))
    destello(talon + Vector((0, 0, 0.05)), fb + 1, col=CIAN, tam=0.28, n="dtacon")
    me.pose(fr, hips=(0.0, -0.25), knees=(0.05, 0.45), shoulders=((0.05, 0.2), (0.05, -0.2)), elbows=(-0.3, -0.3))
    me.expresion(fb + 3, "sorpresa")
    me.expresion(fr + 2, "feliz")
    me.pose(fr + 8, shoulders=((-2.5, 0.35), (-2.5, -0.35)), elbows=(-0.2, -0.2))    # ¡olé!
    cp.cabeza(fb + 8, 0.0, 0.0, 0.0)
    cp.cabeza(fb + 14, -0.35, 0.05, 0.15)                                 # mira a cámara, chulita
    vida(me, dur, 1203)
    foco(((C.x + M.x) / 2, (C.y + M.y) / 2), energia=2600, ang=34)
    luz_cara((-0.1, 2.2, 2.0), 55)
    camera(sc, "c1", 0, dur, (-0.1, -0.45, 1.7), (-0.08, -0.25, 1.68), (-0.15, 4.6, 0.3), lens=22)


def s_amanecer(sc, dur):
    n = F(dur)
    me, cp = crack("messi"), copia("messi", ojos=CIAN)
    estadio_noche()
    fa, fz = 4, n - 12                                                    # el time-lapse: de noche a amanecer
    cielo_alba(fa, fz)
    luces_alba(fa, fz)
    sol = bpy.data.objects.get("sol")                                     # aquí el sol sale por el fondo abierto (-y)
    if sol is not None:
        sol.rotation_euler = (math.radians(90 - 8), 0, 0)
    sol_disco(elev=(-8.0, 5.0), frames=(fa, fz), az=180.0, r=5.0)       # de noche, bajo el horizonte
    A, B = Vector((-1.15, 3.7, 0.0)), Vector((1.15, 3.4, 0.0))          # de perfil, el sol sale entre los dos
    me.place(tuple(A), yaw_hacia(A, B), 1)
    cp.place(tuple(B), yaw_hacia(B, A), 1)
    for p in (me, cp):
        p.reposo(1)
        p.expresion(1, "feliz")
    ojos_copia(cp, 1, 10.0)
    b = balon_n("balon_alba", tuple(pie(sc, me, 1)))
    paredes(sc, me, cp, b, 4, n, paso=9)
    me.expresion(F(2.2), "grito")                                        # se ríen
    vida(me, dur, 1204)
    luz_cara((0.0, 6.0, 2.2), 90)
    camera(sc, "c1", 0, dur, (0.0, 9.3, 0.6), (0.0, 9.05, 0.62), (0.0, 0.0, 0.6), (0.0, 0.0, 0.62), lens=20)


def s_confiesa(sc, dur):
    n = F(dur)
    me, cp = crack("messi"), copia("messi", ojos=CIAN)
    estadio_noche()
    alba(n)
    C, M = Vector((0.18, 3.5, 0.0)), Vector((-0.88, 3.95, 0.0))
    cp.place(tuple(C), yaw_hacia(C, (-0.45, 0.0)), 1)
    me.place(tuple(M), yaw_hacia(M, C + Vector((0.0, -0.9, 0.0))), 1)    # mira a la copia y un poco a cámara
    me.reposo(1)
    me.expresion(1, "feliz")
    me.cabeza(1, -0.25, 0.0, 0.0)
    ojos_copia(cp, 1, 11.0)
    for i, f in enumerate(range(1, n + 1, 14)):                           # lo acuna como a un bebé
        coger(cp, f, lean=0.06, twist=0.14 if i % 2 else -0.14)
        cp.cabeza(f, 0.0, -0.18, -0.12 if i % 2 else 0.12)
    cp.expresion(1, "feliz")
    b = balon_n("pelota_abrazo", tuple(C + Vector((0.0, -0.45, 1.02))))
    pegar_a_manos(sc, b, cp, 1, n, off=(0.0, -0.02, 0.0))
    fe = F(0.3)
    Q = Vector((C.x + 0.58, C.y - 0.25, 2.12))                           # al lado de la cabeza
    er = cartel("txt_error", "ERROR", tuple(Q), fe, size=0.11, col=ROJO)
    fc = F(2.0)                                                           # el «error» era esto
    for f in range(fe + 10, fc - 4, 12):
        for df, v in ((0, 1.0), (8, 1.0), (9, 0.001), (11, 0.001)):
            key(er, f + df, scale=(v,) * 3)
    key(er, fc - 1, scale=(1.0,) * 3)
    key(er, fc + 2, scale=(0.001,) * 3)
    hm = mat("corazon_error_m", srgb(255, 70, 140), 0.3, emit=9.0)
    h = corazon("corazon_error", tuple(Q), 0.2, hm)
    for f, s in ((1, 0.001), (fc, 0.001), (fc + 4, 1.3), (fc + 7, 1.0)):
        key(h, f, scale=(s,) * 3)
    destello(Q + Vector((0, -0.05, 0)), fc, col=ROSA, tam=0.5, n="derror")
    sc.frame_set(1)
    corazones((C.x, C.y - 0.55, 1.15), fc + 6, n, k=6)
    vida(me, dur, 1205)
    luz_cara((0.0, 1.9, 2.0), 75)
    camera(sc, "c1", 0, dur, (-0.05, 0.6, 1.5), (-0.02, 0.75, 1.48), (-0.05, 3.7, 1.15), lens=24)


def s_m(sc, dur):
    n = F(dur)
    m, piezas, mano_m, piv = m_droide()
    me, cp = crack("messi"), copia("messi", ojos=CIAN)
    estadio_noche()
    alba(n)
    P = Vector((0.5, 2.8, 0.0))
    ym = yaw_hacia(P, (-0.6, 0.0))
    m.place(tuple(P), ym, 1)
    m.expresion(1, "feliz")
    b = balon_n("balon_m", tuple(P + Vector((0, -0.3, 1.0))))
    toques(sc, m, b, 3, n + 12, cada=12, yaw=ym)                         # a él le pasó lo mismo
    m.cabeza(1, 0.0, -0.3, 0.0)
    fl = F(1.2)
    m.cabeza(fl, 0.0, -0.3, 0.0)
    m.cabeza(fl + 5, 0.15, 0.05, 0.12)                                    # levanta la vista y sonríe a cámara
    hm = mat("corazon_m_m", srgb(255, 70, 140), 0.3, emit=9.0)
    sc.frame_set(1)
    cab = world(m.head).translation
    h = corazon("corazon_m", tuple(cab + Vector((-0.5, -0.15, 0.22))), 0.13, hm)
    for f, s in ((1, 0.001), (fl + 2, 0.001), (fl + 6, 1.3), (fl + 9, 1.0)):
        key(h, f, scale=(s,) * 3)
    vida(m, dur, 1206)
    A, B = Vector((-1.7, 7.4, 0.0)), Vector((0.1, 8.0, 0.0))             # al fondo siguen jugando
    me.place(tuple(A), yaw_hacia(A, B), 1)
    cp.place(tuple(B), yaw_hacia(B, A), 1)
    for p in (me, cp):
        p.reposo(1)
        p.expresion(1, "feliz")
    bb = balon_n("balon_fondo", tuple(pie(sc, me, 1)))
    paredes(sc, me, cp, bb, 6, n, paso=11)
    luz_cara((0.1, 1.2, 2.0), 60)
    camera(sc, "c1", 0, dur, (-0.35, 0.3, 1.5), (-0.3, 0.45, 1.48), (0.25, 3.4, 1.24), lens=26)


def s_aliado(sc, dur):
    n = F(dur)
    me, cp = crack("messi"), copia("messi", ojos=CIAN)
    estadio_noche()
    alba(n)
    A, B = Vector((-0.62, 3.6, 0.0)), Vector((0.62, 3.6, 0.0))
    ya, yb = yaw_hacia(A, (0.35, 0.0)), yaw_hacia(B, (-0.35, 0.0))      # de cara a cámara, un poco hacia dentro
    me.place(tuple(A), ya, 1)
    cp.place(tuple(B), yb, 1)
    me.reposo(1)
    quieto(cp, 1)
    me.expresion(1, "feliz")
    cp.expresion(1, "feliz")
    ojos_copia(cp, 1, 10.0)
    fb = F(0.75)                                                          # chocan los puños, por delante
    me.pose(fb - 7, shoulders=((0.05, 0.12), (0.25, -0.35)), elbows=(-0.2, -1.6))
    cp.pose(fb - 7, shoulders=((0.25, 0.35), (0.05, -0.12)), elbows=(-1.6, -0.2))
    for f in (fb, fb + 6):
        me.pose(f, shoulders=((0.05, 0.12), (-1.25, -0.55)), elbows=(-0.2, -0.25))
        cp.pose(f, shoulders=((-1.25, 0.55), (0.05, -0.12)), elbows=(-0.25, -0.2))
    sc.frame_set(fb)
    d = mano(me, "R") - mano(cp, "L")
    d.z = 0.0
    if d.length > 1e-6:                                                   # coloca la copia: puños a 0,12 m
        B = B + d * (1.0 - 0.12 / d.length)
        cp.place(tuple(B), yb, 1)
    for p, s_ in ((me, -1), (cp, 1)):                                     # se miran al chocar y vuelven a cámara
        p.cabeza(fb - 6, 0.0, 0.0, 0.0)
        p.cabeza(fb - 2, 0.35 * s_, -0.1, 0.0)
        p.cabeza(fb + 8, 0.35 * s_, -0.1, 0.0)
        p.cabeza(fb + 14, 0.0, 0.05, 0.1 * s_)
    me.reposo(fb + 14)
    quieto(cp, fb + 14)
    cp.expresion(fb + 12, "picaro")
    sc.frame_set(fb)
    toque = (mano(me, "R") + mano(cp, "L")) / 2
    destello(toque + Vector((0, -0.05, 0)), fb, col=CIAN, tam=0.2, n="dpuno")
    ojos_copia(cp, fb, 10.0)
    ojos_copia(cp, fb + 2, 24.0)
    ojos_copia(cp, fb + 10, 12.0)
    vida(me, dur, 1207)
    luz_cara((0.0, 2.1, 2.2), 75)
    camera(sc, "c1", 0, dur, (0.0, 0.7, 1.55), (0.0, 0.9, 1.52), (0.0, 3.9, 1.3), lens=24)


def s_pantalla(sc, dur):
    """Lo que ve el capitán en su monitor: el choque de puños, desde arriba (cámara espía de la nave)."""
    s_aliado(sc, dur)
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o, do_unlink=True)
    sc.timeline_markers.clear()
    camera(sc, "c_espia", 0, dur, (2.2, -2.8, 6.2), (2.2, -2.8, 6.2), (0.0, 3.7, 1.0), lens=26)


def monitor(c, ancho=3.2, alto=1.8):
    """Monitor de la nave con la imagen de la cámara espía (si ya está renderizada) y «EN DIRECTO»."""
    c = Vector(c)
    marco = mat("monitor_marco", srgb(30, 32, 40), 0.4, coat=0.6)
    cube("monitor_marco", tuple(c + Vector((0, 0.03, 0))), (ancho / 2 + 0.08, 0.03, alto / 2 + 0.08), marco)
    img = os.path.join(C1.OUT, "pantalla.png")
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=tuple(c))
    pl = bpy.context.active_object
    pl.name = "monitor_imagen"
    pl.rotation_euler = (math.pi / 2, 0, 0)
    pl.scale = (ancho, alto, 1)
    m = bpy.data.materials.new("monitor_m")
    m.use_nodes = True
    nt, ln = m.node_tree.nodes, m.node_tree.links
    for x in list(nt):
        if x.type != "OUTPUT_MATERIAL":
            nt.remove(x)
    em = nt.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6
    ln.new(em.outputs[0], nt["Material Output"].inputs["Surface"])
    if os.path.exists(img):
        tx = nt.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(img)
        ln.new(tx.outputs["Color"], em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = (*srgb(40, 120, 70), 1)
    pl.data.materials.append(m)
    esq = Vector((c.x - ancho / 2 + 0.62, c.y - 0.06, c.z + alto / 2 - 0.17))    # placa por delante de la imagen
    cartel("txt_directo", "EN DIRECTO", tuple(esq), 1, size=0.11, col=ROJO)
    punto = sphere("directo_punto", tuple(esq + Vector((-0.5, -0.02, 0.0))), (0.045,) * 3,
                   mat("directo_punto_m", srgb(*ROJO), 0.3, emit=12.0))
    for f in range(1, 400, 24):                                            # parpadea, como en las cámaras de verdad
        for df, v in ((0, 1.0), (14, 1.0), (15, 0.001), (23, 0.001)):
            key(punto, f + df, scale=(0.045 * v,) * 3)
    return pl


def brazo_extensible(base, punta, f0, f1, n="brazo_cap"):
    """Brazo telescópico dorado que sale del capitán y llega a la punta entre f0 y f1."""
    a, b = Vector(base), Vector(punta)
    m = bpy.data.materials["droide_metal"]
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.05, depth=1.0, location=(0, 0, 0))
    c = bpy.context.active_object
    c.name = n
    c.data.materials.append(m)
    c.data.transform(__import__("mathutils").Matrix.Translation((0, 0, 0.5)))      # pivote en la base
    c.location = a
    c.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    L = (b - a).length
    key(c, 1, scale=(1, 1, 0.001))
    key(c, f0, scale=(1, 1, 0.001))
    key(c, f1, scale=(1, 1, L))
    sphere(n + "_dedo", tuple(b), (0.08,) * 3, m, c)                     # se crea con el brazo estirado
    return c, L


def s_boton(sc, dur):
    n = F(dur)
    sala()
    C0 = Vector((0.0, 1.2, 0.2))
    cap, ojos, boca = droide_bot("capitan_a", tuple(C0), 0.0, 1.45, ROJO)
    oro = bpy.data.materials["droide_metal"].node_tree.nodes["Principled BSDF"]
    oro.inputs["Base Color"].default_value = (*srgb(230, 176, 60), 1)
    oro.inputs["Metallic"].default_value = 0.7
    oro.inputs["Roughness"].default_value = 0.3
    a = cartel("txt_capitan_a", "A", (C0.x, C0.y - 0.4, 1.08 * 1.45 + 0.02 + C0.z), 1, size=0.34, col=ROJO)
    attach(a, cap)
    cap.rotation_euler = (0, 0, math.pi)                                  # mira al monitor (+y)
    flotar(cap, 1, n, tuple(C0), amp=0.04)
    monitor((0.0, 4.2, 2.3))
    con = mat("consola_m", srgb(40, 42, 52), 0.35, coat=0.6)
    cube("consola", (0.0, 2.15, 0.85), (0.75, 0.32, 0.06), con, bevel=0.02)
    cube("consola_pie", (0.0, 2.15, 0.42), (0.12, 0.12, 0.4), con)
    rojo = mat("boton_rojo_m", srgb(*ROJO), 0.3, emit=3.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.15, depth=0.08, location=(0.0, 2.1, 0.95))
    bt = bpy.context.active_object
    bt.name = "boton_rojo"
    bt.data.materials.append(rojo)
    if dur < 4.0:   # guion corto (4-dic): «todo» de 1,73 a 2,05 s y «botón» desde 2,77 s
        tc, te, tx, tp = 1.75, 2.05, 2.6, 2.85
    else:           # guion de 4,86 s
        tc, te, tx, tp = 2.35, 2.45, 3.15, 3.45
    fe, fx, fpz = F(te), F(tx), F(tp)                                    # sale el brazo, llega y aprieta
    base = Vector((0.55, 1.45, 1.75))
    sobre = Vector((0.0, 2.1, 1.12))
    br, L = brazo_extensible(base, sobre, fe, fx)
    Lp = (Vector((0.0, 2.1, 1.04)) - base).length
    key(br, fpz - 3, scale=(1, 1, L))
    key(br, fpz, scale=(1, 1, Lp))
    key(br, fpz + 6, scale=(1, 1, Lp))
    for f, z in ((1, 0.95), (fpz - 1, 0.95), (fpz + 1, 0.915)):
        key(bt, f, location=Vector((0.0, 2.1, z)))
    s = rojo.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((1, 3.0), (fpz, 3.0), (fpz + 2, 30.0), (fpz + 8, 8.0)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:          # al apretar, la sala se queda a oscuras...
        e0 = o.data.energy
        for f, v in ((1, e0), (fpz, e0), (fpz + 3, 0.1 * e0)):
            o.data.energy = v
            o.data.keyframe_insert("energy", frame=f)
    for j in range(3):
        nm = bpy.data.materials.get(f"neon{j}")
        if nm is None:
            continue
        es = nm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        e0 = es.default_value
        for f, v in ((1, e0), (fpz, e0), (fpz + 3, 0.2 * e0)):
            es.default_value = v
            es.keyframe_insert("default_value", frame=f)
    bpy.ops.object.light_add(type="POINT", location=(0.0, 2.6, 3.6))     # ...y salta la alarma roja
    al = bpy.context.active_object
    al.name = "alarma"
    al.data.color = (1.0, 0.08, 0.05)
    for f in range(1, n + 1, 6):
        on = f >= fpz + 1 and ((f - fpz) // 6) % 2 == 0
        al.data.energy = 6000 if on else (0 if f < fpz else 900)
        al.data.keyframe_insert("energy", frame=f)
    ob = ojos.node_tree.nodes["Principled BSDF"]
    ob.inputs["Roughness"].default_value = 0.85                           # sin brillo de la luz de cara: rojos, no blancos
    oj = ob.inputs["Emission Strength"]
    for f, v in ((1, 2.5), (F(tc), 2.5), (F(tc + 0.2), 8.0), (F(tc + 0.55), 3.0)):  # «lo vio todo»: se le encienden
        oj.default_value = v
        oj.keyframe_insert("default_value", frame=f)
    luz_cara((0.0, 3.0, 2.6), 45)
    camera(sc, "c1", 0, tc, (0.0, 1.75, 2.35), (0.0, 1.95, 2.33), (0.0, 4.2, 2.0), lens=16)
    camera(sc, "c2", tc, dur, (0.6, 3.9, 2.05), (0.55, 3.75, 2.05), (0.0, 1.3, 1.95), (0.05, 1.5, 1.85), lens=22)


def s_pregunta(sc, dur):
    n = F(dur)
    me, cp = crack("messi"), copia("messi", ojos=CIAN)
    estadio_noche()
    alba(n)
    NV = Vector((2.6, 5.0, 4.8))                                          # origen de las ondas: fuera de plano, arriba
    C, M = Vector((0.45, 3.45, 0.0)), Vector((-0.75, 3.95, 0.0))
    cp.place(tuple(C), yaw_hacia(C, (-0.2, 0.0)), 1)
    me.place(tuple(M), yaw_hacia(M, C + Vector((0.0, -0.8, 0.0))), 1)
    me.reposo(1)
    me.expresion(1, "feliz")
    cp.expresion(1, "feliz")
    ojos_copia(cp, 1, 10.0)
    b = balon_n("balon_toques", tuple(C + Vector((0, -0.3, 1.0))))
    corta = dur < 2.5                                                     # guion corto (4-dic): pregunta en 1,3 s y corte seco
    cada = 8 if corta else 12
    golpes = toques(sc, cp, b, 3, F(0.5) if corta else F(1.0), cada=cada, alto=0.35 if corta else 0.55,
                    yaw=cp.root.rotation_euler.z)
    ff = golpes[-1] + cada // 2                                           # se congela en lo alto del toque
    quieto(cp, ff + 3)
    cp.cabeza(ff, 0.0, -0.3, 0.0)
    cp.cabeza(ff + 4, 0.0, 0.0, 0.0)
    cp.expresion(ff + 2, "neutral")
    sc.frame_set(ff)
    arriba = b.location.copy()
    suelo = Vector((arriba.x + 0.15, arriba.y - 0.35, 0.11))
    key(b, ff, location=arriba)
    key(b, ff + 7, location=suelo)                                        # el balón cae solo
    key(b, ff + 13, location=suelo + Vector((0.12, -0.2, 0.25)))
    key(b, ff + 19, location=suelo + Vector((0.22, -0.4, 0.0)))
    key(b, n, location=suelo + Vector((0.3, -0.5, 0.0)))
    sc.frame_set(1)
    cara = world(cp.head).translation
    ondas_hacia(tuple(NV), tuple(cara), F(0.2) if corta else F(0.35), ff + 2, col=ROJO, n="onda_roja")
    for i, f in enumerate(range(ff, n + 1, 3)):                          # los ojos parpadean: cian, rojo, cian...
        col = ROJO if i % 2 == 0 else CIAN
        color_ojos(cp, f, col)
        color_ojos(cp, f + 2, col)
        ojos_copia(cp, f, 20.0 if i % 2 == 0 else 9.0)
    me.expresion(ff + 6, "sorpresa")
    me.cabeza(ff + 6, -0.2, 0.0, 0.0)
    me.pose(ff + 8, shoulders=((-0.45, 0.55), (-0.45, -0.55)), elbows=(-1.2, -1.2))
    vida(me, dur, 1209)
    cartel("txt_preg", "¿QUÉ HACE EL\nBOTÓN ROJO?", (0.0, 2.6, 2.08), F(0.3), size=0.09, col=ROJO)
    luz_cara((0.0, 2.0, 1.9), 65)
    camera(sc, "c1", 0, dur, (0.0, 0.5, 1.5), (0.0, 0.65, 1.5), (0.0, 3.6, 1.05), lens=22)


ESCENAS = {"pilla": s_pilla, "esconde": s_esconde, "tacon": s_tacon, "amanecer": s_amanecer, "confiesa": s_confiesa,
           "m": s_m, "aliado": s_aliado, "pantalla": s_pantalla, "boton": s_boton, "pregunta": s_pregunta}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    if name == "pantalla":                                               # imagen apaisada para el monitor
        rw, rh, only = 640, 360, [F(0.75) + 4]
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False)
    for fn in T1.POST:
        fn()
    d = f"{out}/x_3d_{name}"
    if name == "pantalla":
        sc.frame_set(only[0])
        sc.render.filepath = f"{out}/pantalla.png"
        bpy.ops.render.render(write_still=True)
        return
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
