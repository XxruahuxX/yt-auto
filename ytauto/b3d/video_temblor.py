"""«El gol que hizo temblar el Camp Nou»: la remontada Barça 6-1 PSG (8-3-2017) contada con un sismógrafo.

Formato: un aparato que dibuja la vibración del suelo (papel que corre, plumilla, aguja y luz de alarma), el
marcador del estadio, el público que bota y una maqueta de Barcelona con el estadio y el instituto del CSIC.
Personajes y estilo propios del canal («vinilo»), sin escudos ni marcas reales: parodia caricaturizada.

Uso: B3D_ESTILO=vinilo python -m ytauto.b3d.video_temblor SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_temblor --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/097_temblor_camp_nou.yaml (tiempos de las palabras medidos con Whisper)."""
from __future__ import annotations

import math
import os
import random
import sys

import bpy  # noqa: I001  (bpy antes que bmesh: bmesh sólo existe tras cargar bpy)
import bmesh
from mathutils import Matrix, Quaternion, Vector

from .core import key, mat, smooth, srgb
from .escenario import GY, balon, cesped, cielo, gradas, lineas, porteria, vallas
from .famosos import barba, manga_larga, rayas
from .personaje import Personaje
from .pulido import finalizar
from .video_maldicion import _fuente, _mat_img, _metal, _plano, aparecer, confeti_desde, oculto, temblor
from .video_penalti import FPS, F, celebrar, chute, vida
from .video_piscina import brazos_arriba

OUT = "/tmp"

# ------------------------------------------------------------------ datos (comprobados el 3-dic-2026)
# Ida 14-2-2017 PSG 4-0 Barça (París). Vuelta 8-3-2017 Barça 6-1 PSG: Suárez 3', Kurzawa p.p. 40', Messi pen. 50',
# Cavani 62', Neymar falta 88', Neymar pen. 90+1', Sergi Roberto 90+5' (pase de Neymar). 96.290 espectadores.
# El sismómetro del ICTJA-CSIC, a unos 500 m, registró las celebraciones; la del 6-1 fue la mayor de ese tipo.
GRANATE, AZUL_B = (165, 0, 68), (0, 77, 152)
MARINO, ROJO_P = (24, 34, 84), (212, 30, 48)
CULES = [GRANATE, AZUL_B, GRANATE, AZUL_B, (250, 200, 30), (250, 250, 250), GRANATE, AZUL_B]
PARIS = [MARINO, ROJO_P, (250, 250, 250), MARINO, ROJO_P, (30, 60, 150), MARINO, (250, 250, 250)]

# papel del sismógrafo: una sola tira para todo el partido; cada escena enseña un tramo
PX_M = 700                      # píxeles por metro de papel
WP, HP, UP = 1.4, 0.44, 0.72    # ancho y alto del papel a la vista; plumilla a UP del ancho (0 izq., 1 der.)
INCL = 0.5                      # el papel se inclina hacia atrás (rad), como un atril
LARGO = 4.2                     # metros de papel dibujados
EVENTOS = [("1-0", 0.35, 0.05, 0.16), ("2-0", 0.75, 0.06, 0.17), ("3-0", 1.15, 0.07, 0.18),
           ("4-1", 1.60, 0.09, 0.20), ("5-1", 2.00, 0.11, 0.22), ("6-1", 2.50, 0.44, 1.6)]
S61 = 2.50                      # dónde empieza el 6-1 en el papel


# ------------------------------------------------------------------ texturas (PIL)
def _traza():
    """y(s) en metros (arriba +), un valor por píxel de papel."""
    import numpy as np
    n = int(LARGO * PX_M)
    s = np.arange(n) / PX_M
    rng = np.random.default_rng(5)
    ruido = np.convolve(rng.standard_normal(n), np.ones(7) / 7, mode="same")
    y = 0.003 * np.sin(s * 21.0 + 1.0) + 0.002 * np.sin(s * 53.0) + 0.006 * ruido
    for _, s0, A, D in EVENTOS:
        u = (s - s0) / D
        env = np.where(u < 0, 0.0, np.where(u < 0.06, u / 0.06, np.exp(-(u - 0.06) * 2.6)))
        mod = 0.72 + 0.28 * np.sin((s - s0) * 47.0 + s0) * np.sin((s - s0) * 13.0 + 2 * s0)
        f = 26.0 if A > 0.2 else 31.0
        y += A * env * mod * np.sin(2 * np.pi * f * (s - s0) + 0.6 * np.sin((s - s0) * 9.0))
    return y


def _png_papel():
    """Dos tiras: rejilla sola (lo que aún no ha pasado por la plumilla) y rejilla con la traza y los goles."""
    from PIL import Image, ImageDraw
    y = _traza()
    n, h = len(y), int(HP * PX_M)

    def lienzo():
        im = Image.new("RGB", (n, h), (250, 248, 240))
        d = ImageDraw.Draw(im)
        for x in range(0, n, 35):
            d.line((x, 0, x, h), fill=(208, 224, 238), width=2)
        for yy in range(h // 2 % 35, h, 35):
            d.line((0, yy, n, yy), fill=(208, 224, 238), width=2)
        d.line((0, h // 2, n, h // 2), fill=(176, 198, 226), width=3)
        return im, d

    rej, _ = lienzo()
    p_rej = os.path.join(OUT, "papel_rejilla.png")
    rej.save(p_rej)
    im, d = lienzo()
    d.line([(x, h / 2 - y[x] * PX_M) for x in range(n)], fill=(26, 30, 76), width=5, joint="curve")
    for txt, s0, A, _ in EVENTOS:
        f = _fuente(96 if A > 0.2 else 62)
        x0 = int((s0 - 0.03) * PX_M)
        bb = d.textbbox((x0, 14), txt, font=f, anchor="lt")
        d.rounded_rectangle((bb[0] - 10, bb[1] - 8, bb[2] + 10, bb[3] + 8), 12, fill=(255, 252, 244),
                            outline=(200, 20, 40), width=4)
        d.text((x0, 14), txt, font=f, fill=(200, 20, 40), anchor="lt")
    p_tr = os.path.join(OUT, "papel_traza.png")
    im.save(p_tr)
    return p_tr, p_rej, y


def _png_marcador(i, arriba, abajo):
    from PIL import Image, ImageDraw
    w, h = 1020, 570
    im = Image.new("RGB", (w, h), (12, 16, 36))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 8, h - 8), outline=(70, 90, 150), width=10)
    size = 160
    f = _fuente(size)
    while d.textlength(arriba, font=f) > w - 70:
        size -= 6
        f = _fuente(size)
    d.text((w / 2, 150), arriba, font=f, fill=(255, 208, 40), anchor="mm")
    size = 170
    f = _fuente(size)
    while d.textlength(abajo, font=f) > w - 70:
        size -= 6
        f = _fuente(size)
    d.text((w / 2, 395), abajo, font=f, fill=(255, 255, 255), anchor="mm")
    p = os.path.join(OUT, f"marcador_{i}.png")
    im.save(p)
    return p


def _png_dial():
    from PIL import Image, ImageDraw
    w, h = 480, 300
    im = Image.new("RGB", (w, h), (246, 244, 236))
    d = ImageDraw.Draw(im)
    cx, cy, R = w / 2, h - 30, 220
    for a0, a1, c in ((200, 252, (40, 170, 80)), (252, 296, (250, 196, 30)), (296, 340, (220, 30, 40))):
        d.arc((cx - R, cy - R, cx + R, cy + R), a0, a1, fill=c, width=44)
    for k in range(15):
        a = math.radians(200 + k * 10)
        r0, r1 = R - 60, R - 82
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
               fill=(40, 40, 50), width=5)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(30, 30, 36))
    p = os.path.join(OUT, "dial.png")
    im.save(p)
    return p


def _png_fachada():
    from PIL import Image, ImageDraw
    w, h = 800, 470
    im = Image.new("RGB", (w, h), (242, 241, 236))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 130), fill=(22, 74, 156))
    d.text((w / 2, 66), "CSIC", font=_fuente(104), fill=(255, 255, 255), anchor="mm")
    for r in range(2):
        for c in range(6):
            x0, y0 = 38 + c * 125, 170 + r * 145
            d.rectangle((x0, y0, x0 + 92, y0 + 105), fill=(124, 172, 222), outline=(70, 90, 120), width=5)
    p = os.path.join(OUT, "fachada_csic.png")
    im.save(p)
    return p


def _png_campo():
    from PIL import Image, ImageDraw
    w, h = 1000, 680
    im = Image.new("RGB", (w, h), (52, 150, 64))
    d = ImageDraw.Draw(im)
    for k in range(10):
        if k % 2:
            d.rectangle((k * w // 10, 0, (k + 1) * w // 10, h), fill=(60, 164, 72))
    c, lw = (245, 245, 240), 6
    x0, y0, x1, y1 = 180, 130, w - 180, h - 130
    d.rectangle((x0, y0, x1, y1), outline=c, width=lw)
    d.line((w / 2, y0, w / 2, y1), fill=c, width=lw)
    d.ellipse((w / 2 - 50, h / 2 - 50, w / 2 + 50, h / 2 + 50), outline=c, width=lw)
    for a, b in ((x0, x0 + 95), (x1 - 95, x1)):
        d.rectangle((a, h / 2 - 120, b, h / 2 + 120), outline=c, width=lw)
    p = os.path.join(OUT, "campo_mini.png")
    im.save(p)
    return p


# ------------------------------------------------------------------ utilidades
def _vacio(nombre, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


def _caja(nombre, loc, dims, m, parent=None, rot=(0, 0, 0), bisel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = nombre
    o.scale = (dims[0] / 2, dims[1] / 2, dims[2] / 2)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if bisel:
        bv = o.modifiers.new("bisel", "BEVEL")
        bv.width, bv.segments = bisel, 2
    o.location, o.rotation_euler = loc, rot
    if parent is not None:
        o.parent = parent
    return o


def _cilindro(nombre, a, b, r, m, parent=None, verts=16):
    """Cilindro de a a b (coordenadas del padre)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(0, 0, 0), vertices=verts)
    o = bpy.context.active_object
    o.name = nombre
    o.data.materials.append(m)
    smooth(o)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.location = (a + b) / 2
    if parent is not None:
        o.parent = parent
    return o


def corte(sc, t):
    """Corte de plano en t: pulido.interpolar() deja constante la clave anterior (sin estela de movimiento)."""
    sc.timeline_markers.new(f"corte{F(t)}", frame=F(t))
    return F(t)


def emision_parpadeo(m, f0, f1, alto=14.0, bajo=0.4, cada=3):
    b = m.node_tree.nodes["Principled BSDF"]
    s = b.inputs["Emission Strength"]
    s.default_value = bajo
    s.keyframe_insert("default_value", frame=1)
    s.keyframe_insert("default_value", frame=max(1, f0 - 1))
    k = 0
    for f in range(f0, f1 + 1, cada):
        s.default_value = alto if k % 2 == 0 else bajo
        s.keyframe_insert("default_value", frame=f)
        k += 1
    _constante(m.node_tree)


def _constante(idb):
    ad = idb.animation_data
    if ad is None or ad.action is None:
        return
    from .estilo import _fcurves
    for fc in _fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"


def _lineal(idb):
    ad = idb.animation_data
    if ad is None or ad.action is None:
        return
    from .estilo import _fcurves
    for fc in _fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def camara(sc, nm, claves, lens=30):
    """Cámara con claves [(fotograma, posición, objetivo)]. Para un corte: dos claves en fotogramas seguidos y un
    marcador (corte()) en el segundo."""
    bpy.ops.object.camera_add()
    cm = bpy.context.active_object
    cm.name = nm
    cm.data.lens = lens
    tr = _vacio(nm + "_mira", claves[0][2])
    c = cm.constraints.new("TRACK_TO")
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    c.target = tr
    for f, pos, tgt in claves:
        key(cm, f, location=Vector(pos))
        key(tr, f, location=Vector(tgt))
    sc.camera = cm
    return cm


def temblor_largo(cm, f0, f1, amp=0.05, seed=3, cada=2):
    """Cámara que tiembla de f0 a f1 (suelo que vibra), con entrada y salida suaves."""
    rng = random.Random(seed)
    key(cm, f0 - 1, delta_location=(0, 0, 0))
    for f in range(f0, f1, cada):
        u = min(1.0, (f - f0) / 6, (f1 - f) / 8)
        a = amp * max(0.0, u)
        key(cm, f, delta_location=(rng.uniform(-a, a), rng.uniform(-a, a) * 0.4, rng.uniform(-a, a)))
    key(cm, f1, delta_location=(0, 0, 0))


# ------------------------------------------------------------------ personajes
def _alto(p, m):
    k = m / 1.80
    p.root.scale = (k, k, k)
    return p


def barca(n, num, pelo="raya", pelo_col=(40, 28, 20), piel=(236, 192, 160), ojos=(70, 45, 25)):
    p = Personaje(n, kit=GRANATE, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=ojos,
                  pantalon=(16, 32, 92), medias=(16, 32, 92), ribete=(250, 204, 40)).build()
    rayas(p, GRANATE, AZUL_B, n=9)
    return p


def sergi():
    """Sergi Roberto, caricatura: dorsal 20, pelo castaño corto con raya."""
    return _alto(barca("sergi", "20", pelo="raya", pelo_col=(52, 34, 22), piel=(238, 194, 160), ojos=(86, 58, 32)),
                 1.78)


def neymar():
    """Neymar con la camiseta azulgrana (11), caricatura con perilla."""
    p = barca("ney", "11", pelo="rizos", pelo_col=(48, 32, 20), piel=(196, 140, 100), ojos=(60, 40, 24))
    barba(p, (40, 28, 18), grosor=0.01, densa=False, perilla=True)
    return _alto(p, 1.75)


def franja(p, base=MARINO, centro=ROJO_P, filo=(245, 245, 245), ancho=0.17, borde=0.08):
    """Camiseta azul marino con una franja vertical roja ribeteada en blanco (sólo en el cuerpo)."""
    body = bpy.data.objects.get(p.n + "_cuerpo")
    m = p.m_shirt.copy()
    m.name = p.n + "_franja_cam"
    body.data.materials[0] = m
    nt, ln = m.node_tree.nodes, m.node_tree.links
    bsdf = nt["Principled BSDF"]
    tc = nt.new("ShaderNodeTexCoord")
    sep = nt.new("ShaderNodeSeparateXYZ")
    ab = nt.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    l1 = nt.new("ShaderNodeMath")
    l1.operation = "LESS_THAN"
    l1.inputs[1].default_value = ancho
    l2 = nt.new("ShaderNodeMath")
    l2.operation = "LESS_THAN"
    l2.inputs[1].default_value = ancho + borde
    m1 = nt.new("ShaderNodeMix")
    m1.data_type = "RGBA"
    m1.inputs["A"].default_value = (*srgb(*base), 1)
    m1.inputs["B"].default_value = (*srgb(*filo), 1)
    m2 = nt.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    m2.inputs["B"].default_value = (*srgb(*centro), 1)
    ln.new(tc.outputs["Object"], sep.inputs[0])
    ln.new(sep.outputs["X"], ab.inputs[0])
    ln.new(ab.outputs[0], l1.inputs[0])
    ln.new(ab.outputs[0], l2.inputs[0])
    ln.new(l2.outputs[0], m1.inputs["Factor"])
    ln.new(m1.outputs["Result"], m2.inputs["A"])
    ln.new(l1.outputs[0], m2.inputs["Factor"])
    ln.new(m2.outputs["Result"], bsdf.inputs["Base Color"])


def psg(n, num, pelo="rapado", pelo_col=(30, 22, 16), piel=(206, 156, 116), ojos=(50, 34, 20)):
    """Jugador genérico del PSG (no es nadie en concreto)."""
    p = Personaje(n, kit=MARINO, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=ojos,
                  pantalon=MARINO, medias=MARINO, ribete=(240, 240, 245)).build()
    franja(p)
    return p


def portero_psg():
    p = Personaje("port", kit=(64, 68, 78), num="1", pelo="raya", pelo_col=(196, 160, 96), piel=(244, 206, 178),
                  ojos=(70, 110, 160), pantalon=(64, 68, 78), medias=(64, 68, 78), guantes=True,
                  ribete=(240, 240, 240)).build()
    manga_larga(p)
    return _alto(p, 1.88)


def guardia(p, f):
    p.pose(f, hips=(-0.25, -0.25), knees=(0.5, 0.5), shoulders=((-0.6, 0.6), (-0.6, -0.6)), elbows=(-0.5, -0.5),
           lean=0.25, pelvis_z=-0.08)


def estirada(p, f, base, lado, yaw=math.pi):
    """El portero se lanza en f hacia lado (+1: +x, izquierda en cámara) y queda tumbado."""
    base = Vector(base)
    key(p.root, f - 3, location=base, rotation_euler=(0, 0, yaw))
    guardia(p, f - 3)
    key(p.root, f + 3, location=base + Vector((0.25 * lado, 0, 0.3)), rotation_euler=(0, -0.85 * lado, yaw))
    p.pose(f + 3, hips=(-0.1, -0.1), knees=(0.15, 0.15), shoulders=((-2.7, 0.6), (-2.7, -0.6)), elbows=(-0.1, -0.1),
           lean=0.0)
    key(p.root, f + 9, location=base + Vector((0.4 * lado, 0, 0.22)), rotation_euler=(0, -1.35 * lado, yaw))
    key(p.root, f + 15, location=base + Vector((0.45 * lado, 0, 0.12)), rotation_euler=(0, -1.5 * lado, yaw))
    p.pose(f + 15, hips=(-0.2, -0.1), knees=(0.3, 0.2), shoulders=((-2.5, 0.8), (-2.5, -0.8)), elbows=(-0.3, -0.3),
           lean=0.0)


def volea(p, f, loc, yaw):
    """Se estira en el aire y empuja el balón con la derecha (contacto en f)."""
    p.place(tuple(loc), yaw, f - 4)
    p.pose(f - 4, hips=(0.3, -0.6), knees=(0.6, 0.9), shoulders=((-0.3, 1.0), (-0.3, -1.0)), elbows=(-0.4, -0.4),
           lean=0.1, pelvis_z=-0.05)
    key(p.root, f, location=Vector(loc) + Vector((0, 0, 0.12)), rotation_euler=(0, 0, yaw))
    p.pose(f, hips=(0.35, -1.55), knees=(0.5, 0.05), shoulders=((-0.4, 1.35), (-0.4, -1.35)), elbows=(-0.2, -0.2),
           lean=-0.35, pelvis_z=-0.1)
    p.pose(f + 6, hips=(0.2, -1.1), knees=(0.4, 0.2), shoulders=((-0.2, 1.1), (-0.2, -1.1)), elbows=(-0.3, -0.3),
           lean=-0.2, pelvis_z=-0.08)
    key(p.root, f + 6, location=Vector(loc), rotation_euler=(0, 0, yaw))


def manos_cabeza(p, f):
    p.pose(f, shoulders=((-2.3, 0.85), (-2.3, -0.85)), elbows=(-2.3, -2.3), lean=-0.05)


def jarras(p, f):
    p.pose(f, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))


def mirar_a(desde, hacia):
    """yaw de un personaje en `desde` que mira hacia `hacia` (sólo x, y)."""
    return math.atan2(hacia[0] - desde[0], -(hacia[1] - desde[1]))


def vuelo(b, claves):
    """Balón por puntos [(t, pos)] con giro."""
    for k, (t, pos) in enumerate(claves):
        key(b, F(t), location=Vector(pos), rotation_euler=(k * 2.7, k * 1.3, 0))


# ------------------------------------------------------------------ atrezo del estadio
def red_sacude(f, fuerza=0.28):
    r = bpy.data.objects.get("red_fondo")
    if r is None:
        return
    key(r, f - 1, location=(0, 0, 0))
    key(r, f + 2, location=(0, -fuerza, 0.02))
    key(r, f + 6, location=(0, fuerza * 0.2, 0))
    key(r, f + 11, location=(0, 0, 0))


def marcador(loc, yaw, estados, w=3.4, h=1.9, alto=3.0):
    """Pantalla sobre dos postes. estados: [(t, arriba, abajo)]: cambia de imagen en cada t."""
    root = _vacio("marcador", loc)
    root.rotation_euler = (0, 0, yaw)
    gris = _metal("marc_poste", (120, 124, 132), 0.35)
    for sx in (-1, 1):
        _cilindro(f"marc_poste{sx}", (sx * w * 0.32, -0.05, 0), (sx * w * 0.32, -0.05, alto + 0.2), 0.09, gris, root)
    _caja("marc_marco", (0, 0, alto + h / 2), (w + 0.24, 0.24, h + 0.24), mat("marc_negro", srgb(20, 22, 28), 0.4),
          root, bisel=0.04)
    ts = [t for t, _, _ in estados] + [1e9]
    for i, (t, a, b) in enumerate(estados):
        m = _mat_img(f"marc_img{i}", _png_marcador(i, a, b), emit=1.8, rough=0.5, alpha=False)
        pl = _plano(f"marc_pant{i}", w, h, m, (0, 0.125, alto + h / 2), parent=root)
        f0, f1 = F(t), F(ts[i + 1])
        pl.hide_render = i != 0
        pl.keyframe_insert("hide_render", frame=1)
        if i:
            pl.hide_render = True
            pl.keyframe_insert("hide_render", frame=f0 - 1)
            pl.hide_render = False
            pl.keyframe_insert("hide_render", frame=f0)
        if ts[i + 1] < 1e8:
            pl.hide_render = False
            pl.keyframe_insert("hide_render", frame=f1 - 1)
            pl.hide_render = True
            pl.keyframe_insert("hide_render", frame=f1)
    return root


def publico(cols, asientos, brazos=0.22, botes=(), grupos=6, semilla=7, cols2=None):
    """Gradas con la afición de un equipo. botes: [(t0, t1, altura)]: la grada entera salta (por grupos).
    cols2: colores del otro equipo; ocupa la media grada de la derecha de la pantalla (solo en el estadio nuevo)."""
    from . import fondos
    if os.environ.get("B3D_SIN_PUBLICO"):                             # comprobaciones sin render: la grada es lo que más tarda en montarse
        return bpy.data.collections.new("sin_publico")
    if fondos.activo():
        return fondos.gradas(cols, asientos, brazos, botes, cols2, semilla)
    crowd = gradas(semilla=semilla)
    m = bpy.data.materials["afic_camiseta"]
    ramp = next(n for n in m.node_tree.nodes if n.type == "VALTORGB")
    for e, c in zip(ramp.color_ramp.elements, cols):
        e.color = (*srgb(*c), 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5
    m["vinilo"] = True
    for nm, c in zip(("grada", "grada_hormigon", "pared"), asientos):
        g = bpy.data.materials.get(nm)
        if g is not None:
            g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(*c), 1)
            g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
            g["vinilo"] = True
    arriba = bpy.data.meshes.get("aficionado_arriba")
    rng = random.Random(semilla + 1)
    emps = [_vacio(f"bote{g}") for g in range(grupos)]
    extra = max(0.0, (brazos - 0.22) / 0.78)
    for o in crowd.objects:
        if extra and o.data.name.startswith("aficionado_abajo") and rng.random() < extra:
            o.data = arriba
        o.parent = emps[rng.randrange(grupos)]
    per = 0.44
    for t0, t1, alto in botes:
        for g, e in enumerate(emps):
            ph = g / grupos * math.pi
            for f in range(max(1, F(t0)), F(min(t1, 8.0)) + 1):
                t = (f - 1) / FPS
                env = min(1.0, (t - t0) / 0.25, max(0.0, (t1 - t) / 0.3) if t1 < 90 else 1.0)
                key(e, f, location=(0, 0, alto * max(0.0, env) * abs(math.sin(math.pi * (t - t0) / per + ph))))
    return crowd


def estadio(cols=CULES, asientos=((150, 16, 62), (26, 70, 170), (24, 66, 160)), **kw):
    cielo()
    cesped()
    lineas()
    porteria()
    vallas(OUT)
    publico(cols, asientos, **kw)


PARIS_ASIENTOS = ((28, 42, 104), (200, 34, 50), (22, 32, 80))


# ------------------------------------------------------------------ el sismógrafo
def sismografo(nombre, loc, yaw, s_de_t, dur, escala=1.0, mesa=True, alarma=None):
    """Mesa con el aparato: papel que corre (la traza del partido), plumilla, aguja y luz de alarma.
    s_de_t(t): metros de papel bajo la plumilla en el segundo t. alarma: (t0, t1) en que parpadea."""
    p_tr, p_rej, y = _png_papel()
    root = _vacio(nombre, loc)
    root.rotation_euler = (0, 0, yaw)
    root.scale = (escala, escala, escala)
    madera = mat("mesa_madera", srgb(150, 98, 58), 0.5)
    cuerpo = mat("sis_cuerpo", srgb(36, 108, 128), 0.32, coat=0.5)
    oscuro = mat("sis_oscuro", srgb(28, 30, 38), 0.4)
    papel_blanco = mat("sis_rollo", srgb(250, 248, 240), 0.6)
    z0 = 0.8 if mesa else 0.0
    if mesa:
        _caja(nombre + "_tablero", (0, 0, 0.775), (2.05, 0.95, 0.05), madera, root, bisel=0.015)
        for sx in (-1, 1):
            for sy in (-1, 1):
                _caja(f"{nombre}_pata{sx}{sy}", (sx * 0.92, sy * 0.38, 0.375), (0.07, 0.07, 0.75), madera, root)
    _caja(nombre + "_cuerpo", (0, 0, z0 + 0.13), (1.8, 0.62, 0.26), cuerpo, root, bisel=0.03)
    a = INCL
    udir, vdir, ndir = Vector((-1, 0, 0)), Vector((0, -math.sin(a), math.cos(a))), Vector((0, math.cos(a), math.sin(a)))
    C = Vector((0.05, 0.12 - HP / 2 * math.sin(a), z0 + 0.28 + HP / 2 * math.cos(a)))
    # atril, papel y rodillos
    _caja(nombre + "_atril", C - ndir * 0.025, (WP + 0.16, 0.03, HP + 0.1), oscuro, root, rot=(a, 0, 0), bisel=0.01)
    m = bpy.data.materials.new(nombre + "_papel")
    m.use_nodes = True
    nt, ln = m.node_tree.nodes, m.node_tree.links
    b = nt["Principled BSDF"]
    uv = nt.new("ShaderNodeTexCoord")
    mp = nt.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (WP / LARGO, 1, 1)
    ln.new(uv.outputs["UV"], mp.inputs["Vector"])
    t1, t2 = nt.new("ShaderNodeTexImage"), nt.new("ShaderNodeTexImage")
    t1.image, t2.image = bpy.data.images.load(p_tr), bpy.data.images.load(p_rej)
    for t in (t1, t2):
        t.extension = "EXTEND"
        ln.new(mp.outputs["Vector"], t.inputs["Vector"])
    sep = nt.new("ShaderNodeSeparateXYZ")
    ln.new(uv.outputs["UV"], sep.inputs[0])
    lt = nt.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = UP
    ln.new(sep.outputs["X"], lt.inputs[0])
    mix = nt.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    ln.new(lt.outputs[0], mix.inputs["Factor"])
    ln.new(t2.outputs["Color"], mix.inputs["A"])
    ln.new(t1.outputs["Color"], mix.inputs["B"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    ln.new(mix.outputs["Result"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.35
    b.inputs["Roughness"].default_value = 0.75
    m["vinilo"] = True
    _plano(nombre + "_papel", WP, HP, m, C, rot=(math.pi / 2 - a, 0, math.pi), parent=root)
    for k, (lado, r) in enumerate(((-1, 0.05), (1, 0.065))):
        c = C + udir * lado * (WP / 2 + 0.035) + ndir * 0.02
        _cilindro(f"{nombre}_rodillo{k}", c - vdir * (HP / 2 + 0.04), c + vdir * (HP / 2 + 0.04), r, papel_blanco,
                  root, 24)
    loc_in = mp.inputs["Location"]
    nf = F(dur)
    for f in range(1, nf + 2):
        s = s_de_t((f - 1) / FPS)
        loc_in.default_value = ((s - UP * WP) / LARGO, 0, 0)
        loc_in.keyframe_insert("default_value", frame=f)
    _lineal(m.node_tree)
    # plumilla: brazo que gira alrededor de la normal del papel, desde un eje a la derecha
    T0 = C + udir * ((UP - 0.5) * WP) + ndir * 0.014
    Q = T0 + udir * 0.55 + ndir * 0.06
    _cilindro(nombre + "_poste", Vector((Q.x, Q.y, z0 + 0.26)), Q - ndir * 0.02, 0.025, oscuro, root)
    eje = _vacio(nombre + "_eje", Q, root)
    eje.rotation_mode = "QUATERNION"
    _cilindro(nombre + "_cubo", -ndir * 0.03, ndir * 0.03, 0.045, _metal("sis_metal", (200, 200, 206), 0.3), eje, 20)
    _cilindro(nombre + "_brazo", (0, 0, 0), T0 - Q, 0.011, _metal("sis_metal2", (210, 210, 216), 0.25), eje, 12)
    bpy.ops.mesh.primitive_cone_add(radius1=0.026, radius2=0.0, depth=0.07, location=(0, 0, 0), vertices=16)
    cono = bpy.context.active_object
    cono.name = nombre + "_plumilla"
    cono.data.materials.append(mat("sis_tinta", srgb(200, 24, 40), 0.35, coat=0.6))
    cono.rotation_mode = "QUATERNION"
    cono.rotation_quaternion = (-ndir).to_track_quat("Z", "Y")
    cono.location = T0 - Q + ndir * 0.03
    cono.parent = eje
    L = 0.55
    for f in range(1, nf + 2):
        s = s_de_t((f - 1) / FPS)
        i = min(len(y) - 1, max(0, int(s * PX_M)))
        d = max(-(HP / 2 + 0.11), min(HP / 2 + 0.11, float(y[i])))
        eje.rotation_quaternion = Quaternion(ndir, -math.asin(d / L))
        eje.keyframe_insert("rotation_quaternion", frame=f)
    # aguja del dial: nivel = máximo reciente de la traza
    dw, dh = 0.34, 0.2125
    dc = Vector((0.6, 0.312, z0 + 0.13))
    _plano(nombre + "_dial", dw, dh, _mat_img(nombre + "_dial_m", _png_dial(), emit=0.5, alpha=False), dc,
           parent=root)
    piv = _vacio(nombre + "_aguja_eje", dc + Vector((0, 0.008, -0.4 * dh)), root)
    _caja(nombre + "_aguja", (0, 0, 0.06), (0.012, 0.006, 0.12), mat("sis_aguja", srgb(20, 20, 26), 0.3), piv)
    ven = int(0.12 * PX_M)
    for f in range(1, nf + 2, 2):
        s = s_de_t((f - 1) / FPS)
        i = min(len(y) - 1, max(0, int(s * PX_M)))
        nivel = min(1.0, max(abs(float(v)) for v in y[max(0, i - ven):i + 1]) / 0.22)
        key(piv, f, rotation_euler=(0, 1.22 - 2.44 * nivel, 0))
    # luz de alarma
    esq = C + vdir * (HP / 2 + 0.05) + Vector((WP / 2 + 0.02, 0, 0))     # esquina de arriba a la izquierda del atril
    _cilindro(nombre + "_poste_luz", esq, esq + Vector((0, 0, 0.07)), 0.02, oscuro, root)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0, 0, 0), segments=24, ring_count=12)
    luz = bpy.context.active_object
    luz.name = nombre + "_alarma"
    ml = mat(nombre + "_alarma_m", srgb(240, 30, 30), 0.25, coat=0.6)
    b = ml.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*srgb(255, 40, 30), 1)
    b.inputs["Emission Strength"].default_value = 0.4
    ml["vinilo"] = True
    luz.data.materials.append(ml)
    smooth(luz)
    luz.location = esq + Vector((0, 0, 0.12))
    luz.parent = root
    if alarma:
        emision_parpadeo(ml, F(alarma[0]), F(min(alarma[1], dur)))
    return root


# ------------------------------------------------------------------ la maqueta de Barcelona
ESTADIO_MINI = Vector((0.0, 0.0, 0.0))
CSIC = Vector((-1.4, -8.2, 0.0))
SISMO_MINI = Vector((-0.2, -7.3, 0.0))


def _cerca_segmento(p, a, b, r):
    ab = b - a
    u = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return (a + ab * u - p).length < r


def maqueta(t_bote=None, semilla=11):
    """Ciudad de juguete: manzanas, el estadio (gradas azulgrana con aficionados diminutos) y el edificio del CSIC."""
    cielo()
    suelo = _caja("suelo_ciudad", (0, -4, -0.05), (90, 90, 0.1), mat("asfalto", srgb(176, 180, 176), 0.8))
    suelo.name = "suelo_ciudad"
    rng = random.Random(semilla)
    cols = [(238, 228, 208), (246, 214, 196), (214, 228, 238), (242, 242, 238), (228, 212, 190), (250, 232, 172)]
    bms = [bmesh.new() for _ in cols]
    a2, b2 = Vector((ESTADIO_MINI.x, ESTADIO_MINI.y, 0)), Vector((CSIC.x, CSIC.y, 0))
    for i in range(-11, 12):
        for j in range(-17, 10):
            x, y = i * 1.06 + rng.uniform(-0.05, 0.05), j * 1.06 + rng.uniform(-0.05, 0.05)
            pt = Vector((x, y, 0))
            if (x / 2.75) ** 2 + (y / 2.3) ** 2 < 1.0 or (pt - b2).length < 1.4 or (pt - Vector(SISMO_MINI)).length < 1.0:
                continue
            if _cerca_segmento(pt, a2, b2, 0.45):
                continue
            h = rng.uniform(0.14, 0.55) * (1.0 if abs(i) + abs(j) > 4 else 0.7)
            k = rng.randrange(len(cols))
            mtx = Matrix.Translation((x, y, h / 2)) @ Matrix.Diagonal((0.84, 0.84, h, 1.0))
            bmesh.ops.create_cube(bms[k], size=1.0, matrix=mtx)
    for k, (bm_, c) in enumerate(zip(bms, cols)):
        me = bpy.data.meshes.new(f"manzanas{k}")
        bm_.to_mesh(me)
        bm_.free()
        me.materials.append(mat(f"casa{k}", srgb(*c), 0.6))
        o = bpy.data.objects.new(f"manzanas{k}", me)
        bpy.context.scene.collection.objects.link(o)
        bv = o.modifiers.new("bisel", "BEVEL")
        bv.width, bv.segments = 0.03, 2
    estadio_mini(t_bote)
    edificio_csic()


def estadio_mini(t_bote, a=1.5, b=1.2):
    """Óvalo con gradas que suben hacia fuera (granate abajo, azul arriba), campo dentro y aficionados diminutos."""
    N, K = 96, 7
    verts, faces, mats = [], [], []
    for k in range(K + 1):
        s, z = 1.0 + 0.065 * k, 0.05 + 0.075 * k
        for i in range(N):
            ang = 2 * math.pi * i / N
            verts.append((a * s * math.cos(ang), b * s * math.sin(ang), z))
    for k in range(K):
        for i in range(N):
            i2 = (i + 1) % N
            faces.append((k * N + i, k * N + i2, (k + 1) * N + i2, (k + 1) * N + i))
            mats.append(0 if k < 4 else 1)
    base = len(verts)
    for i in range(N):                                   # muro exterior
        ang = 2 * math.pi * i / N
        s = 1.0 + 0.065 * K
        verts.append((a * s * math.cos(ang), b * s * math.sin(ang), 0.0))
    for i in range(N):
        i2 = (i + 1) % N
        faces.append((base + i, base + i2, K * N + i2, K * N + i))
        mats.append(2)
    me = bpy.data.meshes.new("estadio_mini")
    me.from_pydata(verts, [], faces)
    for m_ in (mat("mini_granate", srgb(150, 16, 62), 0.5), mat("mini_azul", srgb(26, 70, 170), 0.5),
               mat("mini_muro", srgb(232, 232, 228), 0.6)):
        me.materials.append(m_)
    for pg, mi in zip(me.polygons, mats):
        pg.material_index = mi
    o = bpy.data.objects.new("estadio_mini", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = ESTADIO_MINI
    # campo
    cm = _mat_img("campo_mini_m", _png_campo(), emit=0.15, rough=0.8, alpha=False)
    me2 = bpy.data.meshes.new("cesped_mini")
    nv = 64
    vs = [(0, 0, 0.045)] + [(a * math.cos(2 * math.pi * i / nv), b * math.sin(2 * math.pi * i / nv), 0.045)
                            for i in range(nv)]
    me2.from_pydata(vs, [], [(0, i + 1, (i + 1) % nv + 1) for i in range(nv)])
    uvl = me2.uv_layers.new()
    for pg in me2.polygons:
        for li in pg.loop_indices:
            v = vs[me2.loops[li].vertex_index]
            uvl.data[li].uv = (0.5 - v[0] / (2 * a), 0.5 + v[1] / (2 * b))
    me2.materials.append(cm)
    c = bpy.data.objects.new("cesped_mini", me2)
    bpy.context.scene.collection.objects.link(c)
    c.location = ESTADIO_MINI
    # aficionados diminutos, en 4 grupos que botan
    rng = random.Random(4)
    pal = [(150, 16, 62), (26, 70, 170), (250, 200, 30), (245, 245, 245)]
    meshes = []
    for k, col in enumerate(pal):
        bm_ = bmesh.new()
        bmesh.ops.create_uvsphere(bm_, u_segments=8, v_segments=6, radius=0.034)
        mm = bpy.data.meshes.new(f"afi_mini{k}")
        bm_.to_mesh(mm)
        bm_.free()
        mm.materials.append(mat(f"afi_mini_m{k}", srgb(*col), 0.5))
        for pg in mm.polygons:
            pg.use_smooth = True
        meshes.append(mm)
    emps = [_vacio(f"bote_mini{g}", ESTADIO_MINI) for g in range(4)]
    for k in range(K):
        s, z = 1.0 + 0.065 * (k + 0.5), 0.05 + 0.075 * (k + 0.5)
        for i in range(70 + 12 * k):
            ang = rng.uniform(0, 2 * math.pi)
            f_ = bpy.data.objects.new(f"afi_mini_{k}_{i}", meshes[0 if rng.random() < 0.45 else
                                                                 (1 if rng.random() < 0.7 else rng.choice((2, 3)))])
            bpy.context.scene.collection.objects.link(f_)
            f_.location = (a * s * math.cos(ang), b * s * math.sin(ang), z + 0.035)
            f_.parent = emps[rng.randrange(4)]
    if t_bote is not None:
        t0, t1 = t_bote
        for g, e in enumerate(emps):
            for f in range(max(1, F(t0)), F(min(t1, 8.0)) + 1):
                t = (f - 1) / FPS
                env = min(1.0, max(0.0, (t - t0) / 0.25))
                key(e, f, location=ESTADIO_MINI + Vector((0, 0, 0.07 * env * abs(math.sin(math.pi * (t - t0) / 0.42
                                                                                            + g * 0.8)))))
    return o


def edificio_csic():
    root = _vacio("csic", CSIC)
    blanco = mat("csic_blanco", srgb(242, 241, 236), 0.6)
    _caja("csic_bloque", (0, 0, 0.36), (1.3, 0.8, 0.72), blanco, root, bisel=0.02)
    _caja("csic_tejado", (0, 0, 0.745), (1.36, 0.86, 0.05), mat("csic_tejado", srgb(70, 74, 84), 0.5), root)
    _plano("csic_fachada", 1.22, 0.7175, _mat_img("csic_fachada_m", _png_fachada(), emit=0.25, alpha=False),
           (0, 0.402, 0.37), parent=root)
    # chincheta de mapa que flota encima
    pin = _vacio("chincheta", CSIC + Vector((0, 0, 1.55)))
    rojo = mat("pin_rojo", srgb(226, 36, 44), 0.3, coat=0.7)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(0, 0, 0), segments=32, ring_count=16)
    bo = bpy.context.active_object
    bo.name = "pin_bola"
    bo.data.materials.append(rojo)
    smooth(bo)
    bo.parent = pin
    bpy.ops.mesh.primitive_cone_add(radius1=0.15, radius2=0.0, depth=0.42, location=(0, 0, -0.24),
                                    rotation=(math.pi, 0, 0), vertices=24)
    co = bpy.context.active_object
    co.name = "pin_punta"
    co.data.materials.append(rojo)
    smooth(co)
    co.parent = pin
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0, 0.13, 0.05), segments=16, ring_count=8)
    br = bpy.context.active_object
    br.name = "pin_brillo"
    br.data.materials.append(mat("pin_blanco", srgb(255, 255, 255), 0.3))
    br.parent = pin
    return root, pin


def chincheta_anim(f_in, dur):
    pin = bpy.data.objects["chincheta"]
    base = pin.location.copy()
    key(pin, f_in - 1, scale=(0.001, 0.001, 0.001), location=base + Vector((0, 0, 0.6)))
    key(pin, f_in + 5, scale=(1.15, 1.15, 1.15), location=base)
    key(pin, f_in + 9, scale=(1, 1, 1))
    f = f_in + 12
    k = 0
    while f < F(dur):
        key(pin, f, location=base + Vector((0, 0, 0.08 if k % 2 else 0.0)))
        f += 12
        k += 1


def linea_discontinua(t0, t1, n=11):
    """Rayas blancas del estadio al CSIC que aparecen una detrás de otra."""
    a = ESTADIO_MINI + (CSIC - ESTADIO_MINI).normalized() * 2.0
    b = CSIC + (ESTADIO_MINI - CSIC).normalized() * 0.75
    d = b - a
    yaw = math.atan2(d.y, d.x)
    m = mat("raya_blanca", srgb(255, 255, 255), 0.4)
    nt = m.node_tree.nodes["Principled BSDF"]
    nt.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    nt.inputs["Emission Strength"].default_value = 0.8
    for k in range(n):
        c = a + d * ((k + 0.5) / n)
        o = _caja(f"raya{k}", (c.x, c.y, 0.03), (d.length / n * 0.55, 0.11, 0.04), m, rot=(0, 0, yaw))
        aparecer(o, F(t0 + (t1 - t0) * k / max(1, n - 1)))


def ondas(tiempos, rmax=10.5, dur_onda=1.6):
    """Anillos que salen del estadio y se expanden (la vibración viaja por el suelo)."""
    for k, t0 in enumerate(tiempos):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=128, minor_segments=8,
                                         location=(ESTADIO_MINI.x, ESTADIO_MINI.y, 0.2))
        o = bpy.context.active_object
        o.name = f"onda{k}"
        o["lineal"] = True
        m = mat(f"onda_m{k}", srgb(255, 214, 70), 0.4)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*srgb(255, 214, 70), 1)
        b.inputs["Emission Strength"].default_value = 5.0
        m["vinilo"] = True
        o.data.materials.append(m)
        f0, f1 = F(t0), F(t0 + dur_onda)
        key(o, f0 - 1, scale=(0.001, 0.001, 0.001))
        key(o, f0, scale=(1.6, 1.6, 1.0))
        key(o, f1, scale=(rmax, rmax, 1.0))
        a = b.inputs["Alpha"]
        for ff, v in ((f0, 0.95), (f1 - 6, 0.6), (f1, 0.0)):
            a.default_value = v
            a.keyframe_insert("default_value", frame=ff)
        _lineal(m.node_tree)


def llegada_onda(t0, rmax=10.5, dur_onda=1.6):
    """Segundo en que el anillo que sale en t0 llega al sismógrafo de la maqueta."""
    dist = (SISMO_MINI - ESTADIO_MINI).length
    return t0 + dur_onda * (dist - 1.6) / (rmax - 1.6)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    p = sergi()
    p.expresion(1, "enfadado")
    p.correr(1, F(0.42) - 5, (1.6, -6.4, 0), (1.05, -8.55, 0), yaw=mirar_a((1.6, -6.4), (1.05, -8.55)))
    volea(p, F(0.42), (1.0, -8.7, 0), mirar_a((1.0, -8.7), (-0.4, -11.2)))
    p.reposo(F(0.9))
    p.expresion(F(0.7), "grito")
    yaw_c = mirar_a((0.9, -8.6), (-4.6, -6.0))
    celebrar(p, F(1.0), F(2.35), (0.9, -8.6), (-4.6, -6.0), yaw_c)
    celebrar(p, F(2.35) + 2, F(dur), (-4.6, -6.0), (-7.0, -4.2), mirar_a((-4.6, -6.0), (-7.0, -4.2)))
    vida(p, dur, 71, skip=((0.3, 1.2),))
    g = portero_psg()
    g.place((0.2, -10.55, 0), math.pi, 1)
    guardia(g, 1)
    g.expresion(1, "sorpresa")
    estirada(g, F(0.5), (0.2, -10.55, 0), -1)
    g.expresion(F(1.2), "triste")
    vida(g, dur, 72)
    b = balon((0, 0, -5))
    vuelo(b, [(0.0, (5.0, -6.8, 2.4)), (0.42, (1.05, -8.85, 0.42)), (0.6, (-0.7, -11.4, 0.95)),
              (0.7, (-1.0, -12.6, 0.8)), (1.0, (-1.05, -12.45, 0.11)), (dur, (-1.0, -12.4, 0.11))])
    red_sacude(F(0.7))
    s0 = S61 - 0.75 * 0.2
    sismografo("sis", (6.5, -6.0, 0), -0.27, lambda t: s0 + 0.2 * t, dur, alarma=(0.85, dur))
    estadio(brazos=0.6, botes=[(0.72, 99, 0.34)])
    fA, fB0, fB1 = F(2.28), F(2.62), F(dur)
    cm = camara(sc, "c1", [(1, (3.6, -1.4, 1.7), (0.2, -10.8, 1.25)),
                           (F(0.9), (3.4, -2.0, 1.75), (0.0, -10.8, 1.3)),
                           (fA, (2.6, -2.6, 1.9), (-1.2, -9.5, 1.3)),
                           (fB0, (7.35, -3.05, 1.78), (6.45, -5.95, 1.18)),
                           (fB1, (7.2, -3.5, 1.68), (6.42, -6.0, 1.15))], lens=28)
    temblor(cm, F(0.7), 8, 0.06, 1)
    temblor_largo(cm, F(1.15), F(2.25), 0.07, 2)
    temblor_largo(cm, F(2.7), F(dur), 0.035, 3)


def s_ida(sc, dur):
    p = sergi()
    sent = dict(hips=(-1.5, -1.45), knees=(0.2, 0.3), lean=-0.12)
    loc = Vector((0.45, -8.4, -0.48))
    p.place(tuple(loc), math.pi - 0.12, 1)
    p.pose(1, shoulders=((0.15, 0.3), (0.15, -0.3)), elbows=(-0.6, -0.6), **sent)
    p.expresion(1, "triste")
    p.cabeza(1, 0.0, -0.25, 0.0)
    p.mirar(1, 0.0, -0.3)
    tiempos = [1.3, 1.9, 2.5, 3.1]
    for k, t in enumerate(tiempos):                       # cada gol: se encoge y mira atrás
        f = F(t)
        p.expresion(f - 2, "sorpresa")
        p.pose(f - 1, shoulders=((-2.0, 0.6), (-2.0, -0.6)), elbows=(-2.0, -2.0), **sent)
        p.cabeza(f + 2, 0.5 if k % 2 else -0.5, 0.1, 0.0)
        p.pose(f + 8, shoulders=((0.15, 0.3), (0.15, -0.3)), elbows=(-0.6, -0.6), **sent)
        p.cabeza(f + 10, 0.0, -0.25, 0.0)
        p.expresion(f + 8, "triste")
    vida(p, dur, 81)
    q = psg("psg1", "11", pelo="pinchos", pelo_col=(30, 22, 16), piel=(224, 178, 140))
    ql = Vector((-1.6, -9.7, 0))
    q.place(tuple(ql), mirar_a(ql, (1.6, -3.2)), 1)
    q.reposo(1)
    q.expresion(1, "picaro")
    q.expresion(F(3.3), "grito")
    for k in range(6):
        fk = F(3.35) + 6 * k
        brazos_arriba(q, fk, 2.9 if k % 2 else 2.4, 0.2 if k % 2 else -0.2)
        key(q.root, fk, location=ql + Vector((0, 0, 0.18 if k % 2 else 0.0)))
    vida(q, dur, 82)
    for k, t in enumerate(tiempos):
        b = balon((0, 0, -5))
        b.name = f"balon_ida{k}"
        x0 = 2.4 if k % 2 else -2.2
        dest = Vector(((-2.2, 1.6, -0.6, 2.6)[k], -12.35, (1.4, 0.7, 1.9, 0.5)[k]))
        oculto(b, F(t) - 7)
        key(b, F(t) - 6, location=Vector((x0, -3.0, 1.3)), rotation_euler=(0, 0, 0))
        key(b, F(t), location=dest, rotation_euler=(5, 2, 0))
        key(b, F(t) + 8, location=Vector((dest.x, -12.45, 0.11)), rotation_euler=(7, 3, 0))
        red_sacude(F(t), 0.22)
    estadio(cols=PARIS, asientos=PARIS_ASIENTOS, brazos=0.45, botes=[(1.3, 99, 0.18)])
    camara(sc, "c1", [(1, (1.7, -3.1, 2.15), (-0.35, -9.7, 0.75)),
                      (F(dur), (1.45, -3.9, 2.0), (-0.4, -9.7, 0.75))], lens=30)


def s_vuelta(sc, dur):
    tabla = (-5.6, -13.4)
    estados = [(0, "87:00", "BARÇA 3-1 PSG"), (0.3, "87:01", "BARÇA 3-1 PSG"), (1.3, "87:02", "BARÇA 3-1 PSG"),
               (2.3, "87:03", "BARÇA 3-1 PSG"), (3.3, "87:04", "BARÇA 3-1 PSG"), (4.3, "87:05", "BARÇA 3-1 PSG")]
    p = sergi()
    sl = (-0.6, -6.0, 0)
    yaw_t = mirar_a(sl, tabla)
    p.place(sl, yaw_t, 1)
    jarras(p, 1)
    p.expresion(1, "neutral")
    p.mirar(1, 0.0, 0.25)
    p.cabeza(1, 0.0, 0.2, 0.0)
    p.expresion(F(1.9), "triste")
    manos_cabeza(p, F(3.0))
    p.expresion(F(3.0), "sorpresa")
    key(p.root, F(3.9), rotation_euler=(0, 0, yaw_t))
    key(p.root, F(4.35), rotation_euler=(0, 0, mirar_a(sl, (1.4, -1.2))))
    p.pose(F(4.4), shoulders=((0.1, 0.3), (0.1, -0.3)), elbows=(-0.5, -0.5))
    p.mirar(F(4.4), 0.0, 0.0)
    p.cabeza(F(4.4), 0.0, 0.0, 0.0)
    p.expresion(F(4.4), "triste")
    vida(p, dur, 91)
    n = neymar()
    nl = (0.2, -8.3, 0)
    n.place(nl, mirar_a(nl, tabla), 1)
    jarras(n, 1)
    n.expresion(1, "enfadado")
    n.mirar(1, 0.0, 0.2)
    n.cabeza(1, 0.0, 0.18, 0.0)
    vida(n, dur, 92)
    b = balon((-0.05, -7.85, 0.11))
    b.name = "balon_vuelta"
    marcador((tabla[0], tabla[1], 0), mirar_a(tabla, (1.4, -1.2)) - math.pi, estados, w=4.8, h=2.7, alto=2.3)
    estadio(brazos=0.12)
    camara(sc, "c1", [(1, (1.5, -1.0, 1.5), (-3.0, -10.6, 2.6)),
                      (F(dur), (1.25, -1.9, 1.48), (-3.1, -10.8, 2.7))], lens=28)


def s_neymar(sc, dur):
    fc = corte(sc, 2.15)
    n = neymar()
    bl = Vector((-2.0, 13.5, 0))
    yaw1 = mirar_a(bl, (2.9, -11.0))
    n.expresion(1, "enfadado")
    n.correr(F(0.05), F(0.42), (-1.25, 15.3, 0), (-1.9, 13.9, 0), yaw=mirar_a((-1.25, 15.3), (-1.9, 13.9)), amp=0.7)
    chute(n, F(0.45), (-2.08, 13.75, 0), yaw1)
    n.expresion(F(1.3), "grito")
    n.reposo(F(1.25))
    for k in range(4):
        brazos_arriba(n, F(1.4) + 5 * k, 2.9 if k % 2 else 2.4, 0.2 if k % 2 else -0.2)
    key(n.root, fc - 1, location=Vector((-2.08, 13.75, 0)), rotation_euler=(0, 0, yaw1))
    # penalti
    key(n.root, fc, location=Vector((0.55, 2.3, 0)), rotation_euler=(0, 0, mirar_a((0.55, 2.3), (0, 0))))
    n.expresion(fc, "enfadado")
    n.reposo(fc)
    n.correr(fc + 1, F(2.48), (0.55, 2.3, 0), (0.18, 0.6, 0), yaw=mirar_a((0.55, 2.3), (0.18, 0.6)), amp=0.6)
    chute(n, F(2.5), (0.18, 0.55, 0), mirar_a((0.18, 0.55), (-2.4, -11.2)))
    n.expresion(F(2.95), "grito")
    celebrar(n, F(3.1), F(dur), (0.2, 0.7), (1.1, 4.4), math.pi + 0.15)
    vida(n, dur, 101, skip=((0.0, 0.7), (2.2, 2.9)))
    # barrera (sólo en la falta) y portero
    for k, x in enumerate((-0.35, 0.35, 1.05)):
        q = psg(f"barrera{k}", ("4", "5", "6")[k], pelo=("rapado", "raya", "pinchos")[k],
                piel=((206, 156, 116), (236, 196, 164), (120, 80, 56))[k])
        ql = Vector((x, 4.35, 0))
        q.place(tuple(ql), mirar_a(ql, bl), 1)
        q.pose(1, shoulders=((0.35, 0.25), (0.35, -0.25)), elbows=(-0.9, -0.9))
        q.expresion(1, "enfadado")
        key(q.root, F(0.62), location=ql)
        key(q.root, F(0.8), location=ql + Vector((0, 0, 0.5)))
        key(q.root, F(1.0), location=ql)
        key(q.root, fc - 1, location=ql)
        key(q.root, fc, location=Vector((0, 0, -30)))
        vida(q, dur, 110 + k)
    g = portero_psg()
    gl = (-0.5, -10.55, 0)
    g.place(gl, math.pi, 1)
    guardia(g, 1)
    estirada(g, F(1.12), gl, 1)
    g.expresion(F(1.5), "triste")
    key(g.root, fc - 1, location=Vector(gl) + Vector((0.45, 0, 0.12)), rotation_euler=(0, -1.5, math.pi))
    key(g.root, fc, location=Vector((0.0, -10.55, 0)), rotation_euler=(0, 0, math.pi))
    guardia(g, fc)
    g.expresion(fc, "enfadado")
    estirada(g, F(2.6), (0.0, -10.55, 0), 1)
    vida(g, dur, 113)
    b1 = balon((0, 0, -5))
    b1.name = "balon_falta"
    vuelo(b1, [(0.0, (-2.0, 13.5, 0.11)), (0.58, (-2.0, 13.5, 0.11)), (0.95, (-0.2, 4.0, 2.75)),
               (1.3, (2.85, -11.1, 2.15)), (1.65, (2.9, -12.45, 0.11)), (2.1, (2.9, -12.4, 0.11))])
    key(b1, fc, location=Vector((0, 0, -30)))
    red_sacude(F(1.3))
    b2 = balon((0, 0, -5))
    b2.name = "balon_penalti"
    oculto(b2, fc - 1)
    vuelo(b2, [(2.15, (0, 0, 0.11)), (2.625, (0, 0, 0.11)), (2.85, (-2.4, -11.2, 0.8)), (3.2, (-2.5, -12.45, 0.11)),
               (dur, (-2.45, -12.4, 0.11))])
    red_sacude(F(2.85))
    estadio(brazos=0.5, botes=[(1.3, 2.1, 0.22), (2.85, 99, 0.3)])
    cm = camara(sc, "c1", [(1, (-0.8, 21.0, 3.4), (0.8, -6.0, 0.7)),
                           (F(0.6), (-0.8, 20.8, 3.4), (0.9, -6.4, 0.8)),
                           (F(1.3), (-0.4, 19.6, 3.3), (2.3, -10.4, 1.6)),
                           (fc - 1, (-0.3, 19.2, 3.3), (2.4, -10.6, 1.5)),
                           (fc, (2.2, 7.5, 2.6), (-0.6, -8.5, 0.9)),
                           (F(3.05), (2.25, 7.6, 2.6), (-0.5, -8.5, 0.9)),
                           (F(dur), (2.0, 9.2, 2.3), (0.6, 2.4, 1.2))], lens=30)
    lente = cm.data                                 # zoom hacia la escuadra mientras vuela el balón
    for f, v in ((F(0.6), 30.0), (F(1.3), 52.0), (fc - 1, 52.0), (fc, 30.0)):
        lente.lens = v
        lente.keyframe_insert("lens", frame=f)
    from .estilo import _fcurves
    for fcv in _fcurves(lente.animation_data.action):
        for kp in fcv.keyframe_points:
            if kp.co.x >= fc - 1:
                kp.interpolation = "CONSTANT"


def s_sergi(sc, dur):
    n = neymar()
    nl = Vector((5.75, -4.75, 0))
    yaw_n = mirar_a(nl, (-1.7, -9.25))
    n.place(tuple(nl), yaw_n, 1)
    n.reposo(1)
    n.expresion(1, "enfadado")
    n.mirar(F(1.5), 0.0, 0.1)
    chute(n, F(2.55), tuple(nl), yaw_n)
    n.reposo(F(3.2))
    n.expresion(F(4.15), "grito")
    celebrar(n, F(4.3), F(dur), (5.75, -4.75), (2.0, -6.6), mirar_a((5.75, -4.75), (2.0, -6.6)))
    vida(n, dur, 121)
    p = sergi()
    p.expresion(1, "neutral")
    p.correr(1, F(2.4), (0.6, -0.6, 0), (0.25, -2.4, 0), yaw=mirar_a((0.6, -0.6), (0.25, -2.4)), amp=0.45)
    p.correr(F(2.4), F(3.85) - 5, (0.25, -2.4, 0), (-1.35, -8.45, 0), yaw=mirar_a((0.25, -2.4), (-1.35, -8.45)),
             amp=1.0)
    p.expresion(F(3.0), "enfadado")
    volea(p, F(3.85), (-1.4, -8.6, 0), mirar_a((-1.4, -8.6), (-2.6, -11.3)))
    p.reposo(F(4.25))
    p.expresion(F(4.15), "grito")
    celebrar(p, F(4.35), F(dur), (-1.4, -8.4), (1.6, -5.4), mirar_a((-1.4, -8.4), (1.6, -5.4)))
    vida(p, dur, 122, skip=((3.4, 4.3),))
    defs = [((1.6, -7.7), "3", "rapado", (120, 80, 56)), ((-3.6, -7.6), "2", "raya", (236, 196, 164)),
            ((3.3, -5.8), "8", "pinchos", (206, 156, 116))]
    for k, ((x, y), num, pelo, piel) in enumerate(defs):
        q = psg(f"def{k}", num, pelo=pelo, piel=piel)
        ql = Vector((x, y, 0))
        q.place(tuple(ql), mirar_a(ql, nl), 1)
        guardia(q, 1)
        q.expresion(1, "enfadado")
        key(q.root, F(2.7), rotation_euler=(0, 0, mirar_a(ql, nl)))
        key(q.root, F(3.5), rotation_euler=(0, 0, mirar_a(ql, (-1.4, -8.8))))
        q.expresion(F(4.2), "sorpresa")
        q.pose(F(4.4), shoulders=((-2.2, 0.8), (-2.2, -0.8)), elbows=(-2.2, -2.2))
        vida(q, dur, 130 + k)
    g = portero_psg()
    gl = (0.3, -10.55, 0)
    g.place(gl, math.pi, 1)
    guardia(g, 1)
    key(g.root, F(3.3), location=Vector(gl), rotation_euler=(0, 0, math.pi))
    estirada(g, F(3.98), (-0.3, -10.55, 0), -1)
    g.expresion(F(4.3), "triste")
    vida(g, dur, 133)
    b = balon((0, 0, -5))
    vuelo(b, [(0.0, (5.45, -5.15, 0.11)), (2.675, (5.45, -5.15, 0.11)), (3.25, (2.0, -7.2, 3.6)),
              (3.85, (-1.7, -9.25, 0.5)), (4.05, (-2.6, -11.3, 1.05)), (4.15, (-2.75, -12.55, 0.9)),
              (4.5, (-2.8, -12.45, 0.11)), (dur, (-2.8, -12.4, 0.11))])
    red_sacude(F(4.12), 0.32)
    confeti_desde((0, -7.5, 0), 6.0, 5.0, 260, F(4.15), F(dur) + 24, 9)
    estadio(brazos=0.45, botes=[(4.12, 99, 0.42)])
    cm = camara(sc, "c1", [(1, (4.6, 7.0, 4.4), (2.2, -6.4, 0.9)),
                           (F(2.4), (4.4, 6.4, 4.2), (2.3, -6.6, 1.0)),
                           (F(3.2), (2.0, 2.4, 3.0), (0.3, -8.0, 1.5)),
                           (F(3.75), (0.4, -1.6, 1.9), (-1.8, -10.0, 1.1)),
                           (F(4.15), (0.45, -1.4, 1.95), (-1.7, -9.8, 1.15)),
                           (F(dur), (0.7, -0.9, 2.1), (-0.9, -8.6, 1.2))], lens=28)
    temblor(cm, F(4.12), 12, 0.08, 6)
    temblor_largo(cm, F(4.6), F(dur), 0.03, 7)


def s_sismo(sc, dur):
    llega = llegada_onda(3.2)
    sismografo("sis", SISMO_MINI, 0.0, lambda t: S61 - 0.08 * (llega - t), dur, escala=0.5,
               alarma=(llega, dur))
    maqueta(t_bote=(3.2, 99))
    linea_discontinua(0.42, 0.95)
    chincheta_anim(F(1.5), dur)
    ondas([3.2, 3.55, 3.9])
    camara(sc, "c1", [(1, (0.9, 5.4, 9.6), (-0.6, -3.8, 0.0)),
                      (F(0.95), (0.6, 3.0, 7.8), (-0.8, -4.6, 0.0)),
                      (F(1.6), (-0.25, -3.75, 1.95), (-0.72, -7.55, 0.42)),
                      (F(2.85), (-0.3, -4.05, 1.85), (-0.72, -7.6, 0.42)),
                      (F(3.75), (0.5, 3.2, 7.4), (-0.7, -4.2, 0.0)),
                      (F(dur), (0.7, 4.4, 8.4), (-0.6, -3.8, 0.0))], lens=30)


def s_record(sc, dur):
    sismografo("sis", SISMO_MINI, 0.0, lambda t: S61 - 0.7 * 0.22 + 0.22 * t, dur, escala=0.5,
               alarma=(0.72, dur))
    maqueta(t_bote=(0.0, 99))
    chincheta_anim(1, dur)
    pc = SISMO_MINI + Vector((0.02, 0.0, 0.64))
    cm = camara(sc, "c1", [(1, pc + Vector((0.0, 1.25, 0.32)), pc + Vector((0.0, 0.0, 0.0))),
                           (F(dur), pc + Vector((0.06, 1.55, 0.42)), pc + Vector((0.0, 0.0, 0.02)))], lens=34)
    temblor(cm, F(0.72), 10, 0.025, 8)
    temblor_largo(cm, F(1.1), F(dur), 0.008, 9)


def s_cierre(sc, dur):
    p = sergi()
    pl = (-0.6, -7.6, 0)
    p.place(pl, mirar_a(pl, (0.4, -3.6)), 1)
    p.reposo(1)
    p.expresion(1, "feliz")
    p.pose(F(0.45), shoulders=((0.1, 0.25), (-1.45, -0.12)), elbows=(-0.3, -0.08))
    p.cabeza(F(0.45), 0.0, 0.05, 0.12)
    p.expresion(F(1.05), "picaro")
    p.pose(F(2.2), shoulders=((0.1, 0.25), (-1.45, -0.12)), elbows=(-0.3, -0.08))
    vida(p, dur, 141)
    n = neymar()
    nl = Vector((1.05, -8.4, 0))
    n.place(tuple(nl), mirar_a(nl, (0.4, -3.6)), 1)
    n.reposo(1)
    n.expresion(1, "grito")
    for k in range(7):
        fk = 1 + 6 * k
        brazos_arriba(n, fk, 2.9 if k % 2 else 2.4, 0.2 if k % 2 else -0.2)
        key(n.root, fk, location=nl + Vector((0, 0, 0.16 if k % 2 else 0.0)))
    vida(n, dur, 142)
    confeti_desde((0, -8.0, 0), 5.0, 5.0, 220, 1, F(dur) + 24, 10)
    estadio(brazos=0.6, botes=[(0.0, 99, 0.3)])
    camara(sc, "c1", [(1, (0.45, -3.4, 1.6), (0.2, -8.8, 1.3)),
                      (F(dur), (0.4, -3.9, 1.58), (0.2, -8.8, 1.32))], lens=32)


ESCENAS = {"gancho": s_gancho, "ida": s_ida, "vuelta": s_vuelta, "neymar": s_neymar, "sergi": s_sergi,
           "sismo": s_sismo, "record": s_record, "cierre": s_cierre}

# rótulos grandes de cada escena: [(texto, color, entra, sale)]
ROTULOS = {
    "gancho": [("¡TEMBLÓ EL SUELO!", "rojo", 1.15, 2.3), ("SISMÓMETRO", "amarillo", 3.7, None)],
    "ida": [("CHAMPIONS 2017", "blanco", 0.15, 2.2), ("IDA · PARÍS", "blanco", 2.3, 3.35),
            ("PSG 4-0 BARÇA", "rojo", 3.45, None)],
    "vuelta": [("MINUTO 87 · 3-1", "blanco", 0.9, 2.85), ("FALTAN 3 GOLES", "rojo", 2.95, None)],
    "neymar": [("88' · DE FALTA", "amarillo", 0.85, 2.1), ("91' · PENALTI", "amarillo", 2.3, 3.7),
               ("5-1", "amarillo", 3.8, None)],
    "sergi": [("MINUTO 95", "blanco", 0.6, 2.4), ("¡6-1!", "amarillo", 4.15, None)],
    "sismo": [("A 500 METROS", "blanco", 0.45, 1.5), ("SISMÓMETRO DEL CSIC", "amarillo", 1.55, 3.2),
              ("96.290 PERSONAS", "amarillo", 3.85, None)],
    "record": [("¡RÉCORD!", "rojo", 0.75, None)],
    "cierre": [("¿SÍ O NO?", "verde", 1.35, None)],
}


def main():
    global OUT
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], FPS)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    OUT = os.path.join(out, "tex_" + name)                 # texturas por escena: dos colas no se pisan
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
