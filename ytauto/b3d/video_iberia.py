"""«¿Y si España y Portugal fueran un solo país?»: juntamos las dos selecciones y sumamos sus títulos.

Escenas: el mapa de la península en el césped (salen las dos losas, se quita la frontera y se vuelven doradas),
las Eurocopas (4 + 1 = 5 copas sobre un bloque), Alemania se queda en 3, la Nations League (3 de 4), los Mundiales
de España (2010 y 2026), Cristiano (41 años) y Lamine (19) y el cierre con el brazalete de capitán.

Formato: caricaturas (parodia) de Cristiano y Lamine, jugadores genéricos, trofeos estilizados (no son réplicas),
rótulos grandes abajo y subtítulo arriba. Estilo «vinilo» del canal.

Uso: B3D_ESTILO=vinilo python -m ytauto.b3d.video_iberia SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_iberia --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/099_espana_portugal.yaml (tiempos de las palabras medidos con Whisper)."""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Vector

from . import video_bernabeu as vb
from . import video_maldicion as vm
from . import video_temblor as vt
from .core import key, mat, smooth, srgb
from .escenario import balon
from .famosos import CR7, LAMINE
from .personaje import Personaje
from .pulido import finalizar
from .video_maldicion import _fuente, _mat_img, _metal, _plano, _torno, aparecer, confeti_desde, copa_euro, copa_mundo, \
    oculto, temblor
from .video_penalti import FPS, F, vida
from .video_piscina import brazos_arriba
from .video_temblor import _alto, _caja, _vacio, camara, corte, jarras, manos_cabeza, mirar_a, publico

OUT = "/tmp"

# ------------------------------------------------------------------ datos (comprobados el 3-dic-2026)
# Eurocopas: España 1964, 2008, 2012 y 2024; Portugal 2016 (juntas, 5). Alemania 1972, 1980 y 1996 (3).
# Nations League: 2019 Portugal, 2021 Francia, 2023 España, 2025 Portugal (3 de 4).
# Mundiales de España: 2010 y 2026 (1-0 a Argentina en la prórroga). Cristiano nació el 5-2-1985 (41 años) y
# Lamine Yamal el 13-7-2007 (19).
ROJO_E, AMARILLO_E = (198, 22, 36), (252, 196, 0)
VERDE_P, ROJO_P = (0, 110, 58), (214, 22, 44)
ORO = (242, 188, 58)
BLANCO = (248, 248, 250)
IBERIA = [ROJO_E, AMARILLO_E, VERDE_P, ROJO_P, BLANCO, ROJO_E, AMARILLO_E, VERDE_P]
ASIENTOS = ((150, 24, 40), (236, 236, 240), (28, 104, 58))
vb.KITS.setdefault("por", dict(kit=(200, 16, 46), pantalon=(0, 105, 62), medias=(200, 16, 46), ribete=(0, 105, 62)))

# ------------------------------------------------------------------ mapa (lon, lat) → césped
K = 0.55                                   # metros por grado de latitud
CL = math.cos(math.radians(40.0))          # y por grado de longitud, a 40° N
MAPA_Y = -6.0
Z_MAR, Z_TIERRA = 0.06, 0.14               # grosor del mar y de las losas


def xy(lon, lat):
    """La cámara mira a −y: el oeste (Portugal) sale a la izquierda (+x) y el norte, al fondo (−y)."""
    return (-(lon + 3.7) * K * CL, MAPA_Y - (lat - 40.0) * K)


FRONTERA = [(-7.42, 37.19), (-7.52, 37.56), (-7.30, 37.88), (-6.95, 38.20), (-7.30, 38.42), (-7.24, 38.74),
            (-7.10, 38.88), (-7.07, 39.05), (-7.38, 39.39), (-7.53, 39.66), (-7.01, 39.67), (-6.88, 39.92),
            (-6.86, 40.27), (-6.84, 40.61), (-6.80, 40.87), (-6.93, 41.03), (-6.55, 41.25), (-6.19, 41.58),
            (-6.55, 41.97), (-6.95, 41.95), (-7.43, 41.85), (-7.90, 41.86), (-8.15, 41.82), (-8.20, 42.12),
            (-8.55, 42.05), (-8.88, 41.87)]
COSTA_PT = [(-8.88, 41.87), (-8.78, 41.45), (-8.67, 41.15), (-8.65, 40.64), (-8.86, 40.15), (-9.05, 39.70),
            (-9.35, 39.37), (-9.42, 38.95), (-9.50, 38.78), (-9.20, 38.68), (-9.21, 38.42), (-8.80, 38.48),
            (-8.87, 37.95), (-8.79, 37.45), (-8.99, 37.02), (-8.60, 37.10), (-7.93, 37.01)]
COSTA_ES = [(-6.95, 37.20), (-6.40, 36.80), (-6.29, 36.53), (-5.60, 36.01), (-5.20, 36.30), (-4.40, 36.70),
            (-3.50, 36.72), (-2.19, 36.72), (-1.30, 37.55), (-0.69, 37.63), (-0.48, 38.35), (0.23, 38.73),
            (-0.33, 39.45), (0.20, 40.10), (0.87, 40.70), (1.25, 41.10), (2.20, 41.40), (3.20, 41.90),
            (3.32, 42.32), (3.17, 42.43), (2.00, 42.42), (1.45, 42.60), (0.70, 42.85), (-0.50, 42.80),
            (-1.40, 43.05), (-1.78, 43.37), (-3.00, 43.40), (-3.80, 43.47), (-4.50, 43.40), (-5.85, 43.66),
            (-7.05, 43.55), (-7.69, 43.75), (-8.40, 43.37), (-9.20, 43.18), (-9.27, 42.88), (-9.00, 42.55),
            (-8.75, 42.25), (-8.87, 42.12)]
FRANCIA = [(-1.78, 43.37), (-1.40, 43.05), (-0.50, 42.80), (0.70, 42.85), (1.45, 42.60), (2.00, 42.42),
           (3.17, 42.43), (3.05, 42.90), (3.50, 43.27), (4.05, 43.50), (4.20, 44.15), (-1.20, 44.15), (-1.45, 43.60)]
ISLAS = [((2.98, 39.62), 0.42, 0.24), ((4.10, 39.96), 0.22, 0.09), ((1.43, 38.98), 0.16, 0.12)]
PORTUGAL = FRONTERA + COSTA_PT[1:]
ESPANA = FRONTERA[::-1] + COSTA_ES
MADRID = xy(-3.70, 40.42)
CENTRO_PT = xy(-8.25, 39.55)


def _losa(nombre, pts, z0, alto, m, parent=None, bisel=0.012):
    """Prisma de planta `pts` (polígono simple, cóncavo o no) de z0 a z0 + alto."""
    bm = bmesh.new()
    abajo = [bm.verts.new((x, y, z0)) for x, y in pts]
    arriba = [bm.verts.new((x, y, z0 + alto)) for x, y in pts]
    bm.faces.new(arriba)
    bm.faces.new(abajo[::-1])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((abajo[i], abajo[j], arriba[j], arriba[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    if bisel:
        bv = o.modifiers.new("bisel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bisel, 2, "ANGLE"
    if parent is not None:
        o.parent = parent
    return o


def _mat(nombre, col, rough=0.4, coat=0.4):
    m = mat(nombre, srgb(*col), rough, coat=coat)
    m["vinilo"] = True
    return m


def tablero(muro=True):
    """El mapa: mar, Francia (gris), Portugal (verde), España (roja), Baleares y la frontera (un murete blanco)."""
    root = _vacio("tablero")
    mar = _mat("mar", (70, 150, 220), 0.3, 0.5)
    x0, x1 = xy(4.45, 40)[0], xy(-9.95, 40)[0]
    y0, y1 = xy(0, 35.55)[1], xy(0, 44.35)[1]
    _caja("mar", ((x0 + x1) / 2, (y0 + y1) / 2, Z_MAR / 2), (abs(x1 - x0), abs(y1 - y0), Z_MAR), mar, root,
          bisel=0.04)
    tierra = lambda pts: [xy(*p) for p in pts]                               # noqa: E731
    _losa("francia", tierra(FRANCIA), Z_MAR, Z_TIERRA * 0.55, _mat("francia", (206, 200, 188), 0.6, 0.2), root)
    m_pt = _mat("tierra_pt", VERDE_P, 0.4, 0.5)
    m_es = _mat("tierra_es", ROJO_E, 0.4, 0.5)
    pt = _losa("portugal", tierra(PORTUGAL), Z_MAR, Z_TIERRA, m_pt, root)
    es = _losa("espana", tierra(ESPANA), Z_MAR, Z_TIERRA, m_es, root)
    for k, ((lo, la), a, b) in enumerate(ISLAS):
        pts = [(lo + a * math.cos(2 * math.pi * i / 20), la + b * math.sin(2 * math.pi * i / 20)) for i in range(20)]
        _losa(f"isla{k}", tierra(pts), Z_MAR, Z_TIERRA, m_es, es)
    mu = None
    if muro:
        mu = _vacio("muro", parent=root)
        blanco = _mat("muro", (250, 250, 250), 0.35, 0.5)
        ps = [Vector((*xy(*p), 0)) for p in FRONTERA]
        for i in range(len(ps) - 1):
            a, b = ps[i], ps[i + 1]
            d = b - a
            _caja(f"muro{i}", (a + b) / 2 + Vector((0, 0, Z_MAR + Z_TIERRA + 0.05)), (d.length + 0.045, 0.045, 0.2),
                  blanco, mu, rot=(0, 0, math.atan2(d.y, d.x)))
    return root, pt, es, mu, (m_pt, m_es)


def a_oro(ms, f0, f1):
    """Las losas pasan de su color al dorado entre f0 y f1."""
    for m in ms:
        b = m.node_tree.nodes["Principled BSDF"]
        for f, col, met, ro in ((f0, None, 0.0, None), (f1, ORO, 0.75, 0.28)):
            if col is not None:
                b.inputs["Base Color"].default_value = (*srgb(*col), 1)
                b.inputs["Roughness"].default_value = ro
            b.inputs["Metallic"].default_value = met
            b.inputs["Base Color"].keyframe_insert("default_value", frame=f)
            b.inputs["Metallic"].keyframe_insert("default_value", frame=f)
            b.inputs["Roughness"].keyframe_insert("default_value", frame=f)


def hundir(o, f, dz=0.5, dur=8):
    key(o, f - 1, location=Vector(o.location))
    key(o, f + dur, location=Vector(o.location) - Vector((0, 0, dz)))


# ------------------------------------------------------------------ atrezo
def _png_iberia():
    from PIL import Image, ImageDraw
    w, h = 600, 400
    im = Image.new("RGB", (w, h), ROJO_E)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, int(w * 0.2), h), fill=VERDE_P)                     # junto al mástil: Portugal
    d.rectangle((int(w * 0.2), 0, w // 2, h), fill=ROJO_P)
    d.rectangle((w // 2, 0, w, h), fill=ROJO_E)                            # al vuelo: España
    d.rectangle((w // 2, h // 4, w, 3 * h // 4), fill=AMARILLO_E)
    d.line((w // 2, 0, w // 2, h), fill=(255, 255, 255), width=10)
    p = os.path.join(OUT, "bandera_iberia.png")
    im.save(p)
    return p


def bandera_iberia(loc, f_in, s=1.5):
    padre = _vacio("bandera_iberia_esc", loc)
    padre.scale = (s, s, s)
    orig = vm._png_bandera
    vm._png_bandera = lambda clave: _png_iberia()
    try:
        b = vm.bandera("bandera_iberia", "iberia", (0, 0, 0), f_in)
    finally:
        vm._png_bandera = orig
    b.parent = padre
    return padre


def _png_texto(nombre, texto, fondo, tinta, w=800, h=220, borde=(250, 210, 80), franjas=None):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (w, h), fondo)
    d = ImageDraw.Draw(im)
    if franjas:
        for k, c in enumerate(franjas):
            d.rectangle((0, k * h // len(franjas), w, (k + 1) * h // len(franjas)), fill=c)
    d.rectangle((6, 6, w - 6, h - 6), outline=borde, width=10)
    size = int(h * 0.62)
    f = _fuente(size)
    while d.textlength(texto, font=f) > w - 70:
        size -= 4
        f = _fuente(size)
    if franjas:
        d.text((w / 2, h / 2 + 4), texto, font=f, fill=tinta, anchor="mm", stroke_width=6, stroke_fill=(20, 20, 24))
    else:
        d.text((w / 2, h / 2 + 4), texto, font=f, fill=tinta, anchor="mm")
    p = os.path.join(OUT, f"placa_{nombre}.png")
    im.save(p)
    return p


def placa(nombre, texto, w, h, loc, fondo=(24, 30, 60), tinta=(255, 214, 80), parent=None, franjas=None):
    png = _png_texto(nombre, texto, fondo, tinta, 800, int(800 * h / w), franjas=franjas)
    return _plano(nombre, w, h, _mat_img(nombre + "_m", png, emit=0.6, alpha=False), loc, parent=parent)


def bloque(nombre, loc, ancho, alto, col, texto, fondo=(24, 30, 60), tinta=(255, 214, 80), franjas=None):
    """Bloque con una placa delante. Devuelve (raíz, material del bloque, placa)."""
    root = _vacio(nombre, loc)
    m = _mat(nombre + "_m", col, 0.35, 0.5)
    _caja(nombre + "_caja", (0, 0, alto / 2), (ancho, 0.7, alto), m, root, bisel=0.03)
    _caja(nombre + "_tapa", (0, 0, alto + 0.02), (ancho + 0.06, 0.76, 0.04), _metal("bloque_oro", (240, 190, 70), 0.25),
          root, bisel=0.01)
    pl = placa(nombre + "_placa", texto, min(ancho * 0.86, 1.5), 0.24, (0, 0.353, alto * 0.55), fondo, tinta, root,
               franjas)
    return root, m, pl


def cambiar(a, b, f):
    """a se ve hasta f−1 y b desde f (hide_render)."""
    for o, antes in ((a, False), (b, True)):
        o.hide_render = antes
        o.keyframe_insert("hide_render", frame=1)
        o.keyframe_insert("hide_render", frame=f - 1)
        o.hide_render = not antes
        o.keyframe_insert("hide_render", frame=f)


def copa_nations(nombre, loc, s=1.0):
    """Trofeo de plata alto y estrecho con anillos (estilizado)."""
    root = _vacio(nombre, loc)
    root.scale = (s, s, s)
    plata = _metal("plata_nl", (230, 232, 238), 0.14)
    perfil = [(0.0, 0.0), (0.12, 0.0), (0.12, 0.05), (0.07, 0.07), (0.055, 0.12), (0.055, 0.44), (0.085, 0.5),
              (0.1, 0.58), (0.085, 0.64), (0.0, 0.66)]
    _torno(nombre + "_cuerpo", perfil, plata, parent=root)
    for k, z in enumerate((0.2, 0.3, 0.4)):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.012, location=(0, 0, z))
        t = bpy.context.active_object
        t.name = f"{nombre}_anillo{k}"
        t.data.materials.append(_metal("nl_oro", (240, 196, 80), 0.2))
        smooth(t)
        t.parent = root
    return root


def corona(nombre, loc, s=1.0):
    root = _vacio(nombre, loc)
    root.scale = (s, s, s)
    oro = _metal("corona_oro", (255, 200, 60), 0.2)
    b = oro.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*srgb(255, 190, 40), 1)
    b.inputs["Emission Strength"].default_value = 0.5
    gema = _mat("corona_gema", (210, 20, 44), 0.15, 0.9)
    _torno(nombre + "_aro", [(0.2, 0.0), (0.23, 0.0), (0.23, 0.13), (0.2, 0.13), (0.2, 0.0)], oro, parent=root)
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 2
        c = Vector((0.215 * math.cos(a), 0.215 * math.sin(a), 0.0))
        bpy.ops.mesh.primitive_cone_add(radius1=0.06, radius2=0.0, depth=0.17, location=c + Vector((0, 0, 0.2)))
        pc = bpy.context.active_object
        pc.name = f"{nombre}_pico{k}"
        pc.data.materials.append(oro)
        pc.parent = root
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=c + Vector((0, 0, 0.3)), segments=16, ring_count=8)
        bo = bpy.context.active_object
        bo.name = f"{nombre}_bola{k}"
        bo.data.materials.append(oro)
        smooth(bo)
        bo.parent = root
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=c * 1.08 + Vector((0, 0, 0.065)), segments=16,
                                             ring_count=8)
        ge = bpy.context.active_object
        ge.name = f"{nombre}_gema{k}"
        ge.data.materials.append(gema)
        smooth(ge)
        ge.parent = root
    return root


def _inter():
    for f in ("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/opentype/inter/Inter-Black.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/ariblk.ttf"):
        if os.path.exists(f):
            return bpy.data.fonts.load(f, check_existing=True)
    return None


def numero(nombre, texto, loc, alto, m, yaw=0.0, parent=None):
    """Texto 3D de pie, de cara a la cámara (+y). El bisel engorda la letra: con más de 0,01 se cierran los huecos del 0, el 8 o la A
    y un 2016 parece 2018."""
    cu = bpy.data.curves.new(nombre, "FONT")
    cu.body = texto
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.size = alto
    cu.extrude = alto * 0.12
    cu.bevel_depth = alto * 0.01
    cu.space_character = 1.04
    cu.bevel_resolution = 2
    fu = _inter()
    if fu:
        cu.font = fu
    cu.materials.append(m)
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, math.pi + yaw)
    if parent is not None:
        o.parent = parent
    return o


def brazalete(nombre, loc, s=1.0):
    """Brazalete de capitán amarillo con una «C»."""
    root = _vacio(nombre, loc)
    root.scale = (s, s, s)
    am = _mat("brazalete", (255, 204, 0), 0.4, 0.5)
    _torno(nombre + "_tela", [(0.17, -0.07), (0.2, -0.07), (0.2, 0.07), (0.17, 0.07), (0.17, -0.07)], am, segs=48,
           parent=root)
    numero(nombre + "_c", "C", (0, 0.205, -0.005), 0.15, _mat("brazalete_c", (20, 22, 30), 0.4, 0.3), parent=root)
    return root


def oro_m():
    return _metal("numero_oro", (255, 200, 60), 0.22)


# ------------------------------------------------------------------ personajes y movimientos
def cristiano():
    return _alto(CR7("cr7"), 1.87)


def lamine():
    return _alto(LAMINE("lamine"), 1.80)


def fiesta(p, f0, f1, loc, yaw, alto=0.16, cada=6):
    """Bota con los brazos arriba (abiertos: con la cabeza grande no se ven si van rectos)."""
    loc = Vector(loc)
    k, f = 0, f0
    while f <= f1:
        brazos_arriba(p, f, 2.3 if k % 2 else 2.0, 0.15 if k % 2 else -0.15)
        key(p.root, f, location=loc + Vector((0, 0, alto if k % 2 else 0.0)), rotation_euler=(0, 0, yaw))
        f += cada
        k += 1


def de_pie(p, loc, yaw, f=1):
    p.place(tuple(loc), yaw, f)
    p.reposo(f)


def yo(p, f, lado="R"):
    """Se señala a sí mismo («¡yo!»): mano al pecho."""
    if lado == "R":
        p.pose(f, shoulders=((0.05, 0.12), (-0.75, 0.35)), elbows=(-0.2, -2.0))
    else:
        p.pose(f, shoulders=((-0.75, -0.35), (0.05, -0.12)), elbows=(-2.0, -0.2))


def temblar(p, f0, f1, base, yaw, amp=0.025, seed=5):
    rng = random.Random(seed)
    base = Vector(base)
    for f in range(f0, f1 + 1, 2):
        key(p.root, f, location=base + Vector((rng.uniform(-amp, amp), rng.uniform(-amp, amp) * 0.5, 0)),
            rotation_euler=(0, 0, yaw))


def estadio(cols=IBERIA, brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(cols, ASIENTOS, brazos=brazos, botes=list(botes))


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Plano 1: salen España (con Lamine) y Portugal (con Cristiano). Plano 2: los dos, de espaldas, frente a un
    portero rival que tiembla («daría miedo»)."""
    fc = corte(sc, 2.75)
    root, pt, es, mu, _ = tablero()
    for o, t in ((es, 0.35), (pt, 0.87)):
        key(o, F(t) - 1, scale=(1, 1, 0.001))
        key(o, F(t) + 4, scale=(1, 1, 1.25))
        key(o, F(t) + 8, scale=(1, 1, 1))
    key(mu, 1, scale=(1, 1, 0.001))
    key(mu, F(0.87) + 2, scale=(1, 1, 0.001))
    key(mu, F(0.87) + 8, scale=(1, 1, 1))
    key(root, fc - 1, location=(0, 0, 0))
    key(root, fc, location=(0, 0, -30))
    zt = Z_MAR + Z_TIERRA
    la, cr = lamine(), cristiano()
    ml = Vector((*MADRID, zt))
    mc = Vector((*CENTRO_PT, zt))
    yl, yc = mirar_a(ml, (0.4, 4.0)), mirar_a(mc, (-0.4, 4.0))
    de_pie(la, ml, yl)
    de_pie(cr, mc, yc)
    aparecer(la.root, F(0.35), la.root.scale[0])
    aparecer(cr.root, F(0.87), cr.root.scale[0])
    for p, l0, y0, otro in ((la, ml, yl, mc), (cr, mc, yc, ml)):
        p.expresion(1, "feliz")
        key(p.root, F(1.8), location=l0, rotation_euler=(0, 0, y0))
        y1 = mirar_a(l0, otro)
        key(p.root, F(2.15), location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
        p.expresion(F(1.9), "picaro")
        key(p.root, fc - 1, location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
    q = numero("interroga", "?", (0.97, -6.1, 1.75), 1.5, oro_m())
    aparecer(q, F(1.81))
    key(q, F(1.81) + 8, location=(0.97, -6.1, 1.75))
    key(q, fc - 1, location=(0.97, -6.1, 1.95))
    key(q, fc, location=(0.97, -6.1, -30))
    # plano 2: frente al portero (de espaldas a cámara)
    gk = Personaje("portero", kit=(44, 46, 56), num="1", pelo="raya", pelo_col=(60, 40, 24), piel=(236, 196, 164),
                   ojos=(60, 90, 140), pantalon=(30, 30, 36), medias=(44, 46, 56), guantes=True,
                   ribete=(190, 240, 60)).build()
    base = Vector((0.0, -10.55, 0))
    oculto(gk.root, fc)
    gk.place(tuple(base), math.pi, fc)
    vt.guardia(gk, fc)
    gk.expresion(fc, "sorpresa", 0.6)
    temblar(gk, fc + 2, F(dur) + 2, base, math.pi, 0.02, 7)
    manos_cabeza(gk, F(3.61))
    gk.expresion(F(3.55), "sorpresa")
    gk.cabeza(F(3.61), 0.0, 0.08, 0.0)
    vida(gk, dur, 991, skip=[(0, 3.0)])
    filas = [(la, Vector((-0.95, -8.2, 0))), (cr, Vector((0.95, -8.15, 0)))]
    extras = [vb.jugador("ib1", "esp", "8", pelo="rizos", pelo_col=(30, 22, 16), piel=(214, 170, 130)),
              vb.jugador("ib2", "por", "10", pelo="pinchos", pelo_col=(40, 28, 18), piel=(222, 178, 140))]
    filas += [(extras[0], Vector((-1.75, -8.85, 0))), (extras[1], Vector((1.75, -8.9, 0)))]
    for k, (p, l) in enumerate(filas):
        if p in extras:
            oculto(p.root, fc)
        y = mirar_a(l, (0, -10.6))
        p.place(tuple(l), y, fc)
        jarras(p, fc)
        p.expresion(fc, "picaro")
        key(p.root, F(3.3), location=l, rotation_euler=(0, 0, y))
        key(p.root, F(3.6), location=l + Vector((0, -0.18, 0)), rotation_euler=(0, 0, y))
        if p in extras:
            vida(p, dur, 990 + k)
    vida(la, dur, 993)
    vida(cr, dur, 994)
    estadio(brazos=0.4, botes=[(0.35, 2.6, 0.12)])
    cm = camara(sc, "c1", [(1, (-0.25, 1.3, 6.9), (-0.25, -5.9, 0.4)),
                           (F(1.8), (-0.25, 0.9, 6.6), (-0.25, -5.95, 0.5)),
                           (fc - 1, (-0.2, 0.6, 6.3), (-0.1, -6.0, 0.6)),
                           (fc, (0.0, -4.3, 2.2), (0.0, -10.6, 1.15)),
                           (F(3.55), (0.0, -4.6, 2.15), (0.0, -10.6, 1.2)),
                           (F(dur), (0.0, -5.2, 2.05), (0.0, -10.6, 1.4))], lens=30)
    lente = cm.data
    for f, v in ((fc - 1, 30.0), (fc, 30.0), (F(3.55), 30.0), (F(3.8), 44.0)):
        lente.lens = v
        lente.keyframe_insert("lens", frame=f)
    temblor(cm, F(3.61), 8, 0.05, 3)


def s_mapa(sc, dur):
    """Se hunde la frontera, las dos losas se vuelven doradas y sale la bandera de las dos."""
    root, pt, es, mu, ms = tablero()
    hundir(mu, F(0.55), 0.32, 9)
    a_oro(ms, F(1.3), F(1.55))
    bandera_iberia((*xy(-1.6, 41.3), Z_MAR + Z_TIERRA), F(2.27), 1.35)
    zt = Z_MAR + Z_TIERRA
    la, cr = lamine(), cristiano()
    ml = Vector((*MADRID, zt))
    mc = Vector((*CENTRO_PT, zt))
    yl, yc = mirar_a(ml, (0.4, 4.0)), mirar_a(mc, (-0.4, 4.0))
    for p, l, y, s in ((la, ml, yl, 501), (cr, mc, yc, 502)):
        de_pie(p, l, y)
        p.expresion(1, "picaro")
        p.cabeza(F(0.5), 0.0, -0.12, 0.0)
        p.cabeza(F(1.2), 0.0, 0.0, 0.0)
        p.expresion(F(1.35), "feliz")
        fiesta(p, F(2.3), F(dur) + 4, l, y)
        p.expresion(F(2.3), "grito")
        vida(p, dur, s)
    estadio(brazos=0.5, botes=[(2.3, 99, 0.2)])
    camara(sc, "c1", [(1, (0.5, 1.1, 6.7), (-0.12, -6.0, 0.6)),
                      (F(dur), (-0.75, 0.8, 6.4), (-0.18, -6.0, 0.65))], lens=30)


# Eurocopas: bloque de España (4 copas y un hueco) y de Portugal (1); los jugadores, detrás
X_PT, X_ES, ANCHO_ES = 1.2, -0.2, 1.6
SLOTS = [X_ES + 0.6 - 0.3 * i for i in range(5)]           # el primero (izquierda en cámara) queda libre
ALTO_B = 0.55
S_COPA = 0.7


def s_euros(sc, dur):
    _, m_es, pl_es = bloque("b_es", (X_ES, -6.0, 0), ANCHO_ES, ALTO_B, ROJO_E, "ESPAÑA", (120, 10, 24),
                            (255, 214, 60))
    _, _, pl_ib = bloque("b_ib", (X_ES, -6.0, -40), ANCHO_ES, ALTO_B, ORO, "ESPAÑA + PORTUGAL")
    pl_ib.parent = None
    pl_ib.location = (X_ES, -6.0 + 0.354, ALTO_B * 0.55)
    cambiar(pl_es, pl_ib, F(3.0))
    a_oro([m_es], F(2.95), F(3.2))
    b_pt, _, _ = bloque("b_pt", (X_PT, -6.0, 0), 0.55, ALTO_B, VERDE_P, "PORTUGAL", (0, 70, 36), (255, 255, 255))
    hundir(b_pt, F(3.15), ALTO_B + 0.1, 10)
    copas = []
    for i, t in enumerate((0.95, 1.12, 1.29, 1.46)):
        c = copa_euro(f"euro_es{i}", (SLOTS[i + 1], -6.0, ALTO_B + 0.04), S_COPA)
        aparecer(c, F(t), S_COPA)
        copas.append(c)
    cp = copa_euro("euro_pt", (X_PT, -6.0, ALTO_B + 0.04), S_COPA)
    aparecer(cp, F(2.25), S_COPA)
    p0, p1 = Vector((X_PT, -6.0, ALTO_B + 0.04)), Vector((SLOTS[0], -6.0, ALTO_B + 0.04))
    f0, f1 = F(2.83), F(3.15)
    for f in range(f0, f1 + 1):
        u = (f - f0) / (f1 - f0)
        key(cp, f, location=p0.lerp(p1, u) + Vector((0, 0, 0.7 * math.sin(math.pi * u))),
            rotation_euler=(0, 0, 2 * math.pi * u))
    cp["lineal"] = True
    copas.insert(0, cp)
    cinco = numero("cinco", "5", (0.38, -6.25, 2.1), 0.95, oro_m())
    aparecer(cinco, F(3.21))
    for i, c in enumerate(copas):
        f = F(3.25) + 2 * i
        key(c, f, scale=(S_COPA,) * 3)
        key(c, f + 3, scale=(S_COPA * 1.18,) * 3)
        key(c, f + 7, scale=(S_COPA,) * 3)
    confeti_desde((X_ES, -6.2, 0), 3.0, 4.0, 160, F(3.2), F(dur) + 24, 21)
    la, cr = lamine(), cristiano()
    ll, lc = Vector((-0.45, -6.8, 0)), Vector((1.2, -6.75, 0))
    for p, l, s in ((la, ll, 511), (cr, lc, 512)):
        y = mirar_a(l, (0.3, 0.0))
        de_pie(p, l, y)
        p.expresion(1, "feliz")
        fiesta(p, F(3.25), F(dur) + 4, l, y, 0.14)
        p.expresion(F(3.2), "grito")
        vida(p, dur, s)
    jarras(la, F(0.9))
    la.pose(F(1.6), shoulders=((0.05, 0.12), (-1.3, -0.5)), elbows=(-0.2, -0.1))      # señala sus copas
    la.pose(F(2.4), shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    jarras(cr, F(2.2))
    cr.cabeza(F(2.9), 0.3, 0.0, 0.0)
    cr.cabeza(F(3.2), 0.0, 0.0, 0.0)
    estadio(brazos=0.5, botes=[(3.2, 99, 0.18)])
    camara(sc, "c1", [(1, (0.3, -1.7, 1.9), (0.3, -6.1, 1.25)),
                      (F(dur), (0.3, -2.0, 1.88), (0.3, -6.1, 1.28))], lens=28)


def s_alemania(sc, dur):
    xi = 0.75
    bloque("b_ib", (xi, -6.0, 0), ANCHO_ES, ALTO_B, ORO, "ESPAÑA + PORTUGAL")
    for i in range(5):
        copa_euro(f"euro_ib{i}", (xi + 0.6 - 0.3 * i, -6.0, ALTO_B + 0.04), S_COPA)
    co = corona("corona", (0.8, -6.55, 2.12), 1.25)
    aparecer(co, F(0.65), 1.25)
    for f in range(1, F(dur) + 2, 6):
        key(co, f, rotation_euler=(0, 0, 0.3 * math.sin(f / 9)))
    xa, ancho_a, alto_a = -0.8, 1.0, 0.4
    b_al, _, _ = bloque("b_al", (xa, -6.0, 0), ancho_a, alto_a, (236, 236, 240), "ALEMANIA", tinta=(255, 255, 255),
                        franjas=((24, 24, 26), (214, 20, 32), (250, 200, 0)))
    key(b_al, F(1.23) - 1, location=(xa, -6.0, -alto_a - 0.6))
    key(b_al, F(1.23) + 6, location=(xa, -6.0, 0.03))
    key(b_al, F(1.23) + 9, location=(xa, -6.0, 0))
    for i, t in enumerate((1.45, 1.6, 1.75)):
        c = copa_euro(f"euro_al{i}", (xa + 0.3 - 0.3 * i, -6.0, alto_a + 0.04), S_COPA)
        aparecer(c, F(t), S_COPA)
    al = vb.jugador("aleman", "rfa", "13", pelo="pinchos", pelo_col=(200, 160, 90), piel=(240, 200, 170),
                    ojos=(80, 120, 160))
    pa = Vector((xa, -6.8, 0))
    ya = mirar_a(pa, (0.0, 0.0))
    de_pie(al, pa, ya)
    oculto(al.root, F(1.23))
    al.place(tuple(pa - Vector((0, 0, 1.2))), ya, F(1.23))
    al.place(tuple(pa), ya, F(1.23) + 7)
    al.expresion(1, "picaro")
    jarras(al, F(1.3))
    al.expresion(F(2.65), "triste")
    al.reposo(F(2.75))
    al.cabeza(F(2.8), 0.0, -0.35, 0.0)
    vida(al, dur, 521)
    la, cr = lamine(), cristiano()
    for p, l, s in ((la, Vector((0.05, -6.85, 0)), 522), (cr, Vector((1.55, -6.85, 0)), 523)):
        y = mirar_a(l, (0.4, 0.0))
        de_pie(p, l, y)
        p.expresion(1, "feliz")
        jarras(p, F(0.6))
        p.expresion(F(2.7), "picaro")
        vida(p, dur, s)
    estadio(brazos=0.4)
    camara(sc, "c1", [(1, (0.35, -1.0, 1.95), (0.35, -6.2, 1.35)),
                      (F(dur), (0.3, -1.4, 1.92), (0.3, -6.2, 1.35))], lens=28)


def _png_dos(nombre, arriba, abajo, fondo, tinta, tinta2):
    from PIL import Image, ImageDraw
    w, h = 720, 330
    im = Image.new("RGB", (w, h), fondo)
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 6, h - 6), outline=(220, 180, 70), width=10)
    for txt, y, size0, col in ((arriba, 120, 190, tinta), (abajo, 262, 84, tinta2)):
        size = size0
        f = _fuente(size)
        while d.textlength(txt, font=f) > w - 70:
            size -= 4
            f = _fuente(size)
        d.text((w / 2, y), txt, font=f, fill=col, anchor="mm")
    p = os.path.join(OUT, f"placa_{nombre}.png")
    im.save(p)
    return p


def _pedestal(nombre, loc, alto, arriba, abajo, fondo, tinta, tinta2, t_in, ancho=0.72):
    root = _vacio(nombre, loc)
    blanco = _mat("ped_blanco", (246, 246, 248), 0.3, 0.5)
    _caja(nombre + "_col", (0, 0, alto / 2), (ancho, ancho, alto), blanco, root, bisel=0.03)
    _caja(nombre + "_tapa", (0, 0, alto + 0.02), (ancho + 0.08, ancho + 0.08, 0.04),
          _metal("ped_oro", (240, 190, 70), 0.25), root, bisel=0.01)
    png = _png_dos(nombre, arriba, abajo, fondo, tinta, tinta2)
    _plano(nombre + "_placa", ancho - 0.06, (ancho - 0.06) * 330 / 720, _mat_img(nombre + "_pm", png, emit=0.6,
                                                                                  alpha=False),
           (0, ancho / 2 + 0.003, alto * 0.6), parent=root)
    if t_in is not None:
        aparecer(root, F(t_in))
    return root


def s_nations(sc, dur):
    alto = 0.72
    datos = [(1.35, "2019", "PORTUGAL", 1.0, 1.95), (0.45, "2021", "FRANCIA", 1.1, None),
             (-0.45, "2023", "ESPAÑA", 1.2, 2.2), (-1.35, "2025", "PORTUGAL", 1.3, 2.45)]
    trofeos = []
    for k, (x, ano, pais, tp, tt) in enumerate(datos):
        gris = tt is None
        _pedestal(f"nl{k}", (x, -6.2, 0), alto, ano, pais, (70, 74, 84) if gris else (24, 30, 60),
                  (190, 194, 200) if gris else (255, 214, 80), (190, 194, 200) if gris else (255, 255, 255), tp)
        if tt is not None:
            c = copa_nations(f"nl_copa{k}", (x, -6.2, alto + 0.04), 0.9)
            aparecer(c, F(tt), 0.9)
            trofeos.append(c)
    for i, c in enumerate(trofeos):
        f = F(2.89) + 2 * i
        key(c, f, scale=(0.9,) * 3)
        key(c, f + 3, scale=(1.08,) * 3)
        key(c, f + 7, scale=(0.9,) * 3)
    confeti_desde((0, -6.4, 0), 3.5, 4.5, 180, F(2.9), F(dur) + 24, 31)
    la, cr = lamine(), cristiano()
    for p, l, s in ((cr, Vector((0.9, -7.1, 0)), 531), (la, Vector((-0.9, -7.1, 0)), 532)):
        y = mirar_a(l, (0.0, 0.0))
        de_pie(p, l, y)
        p.expresion(1, "feliz")
        fiesta(p, F(2.92), F(dur) + 4, l, y, 0.14)
        p.expresion(F(2.9), "grito")
        vida(p, dur, s)
    estadio(brazos=0.45, botes=[(2.9, 99, 0.18)])
    camara(sc, "c1", [(1, (0.0, -1.0, 2.0), (0.0, -6.3, 1.2)),
                      (F(dur), (0.0, -1.45, 1.98), (0.0, -6.3, 1.22))], lens=28)


def s_mundiales(sc, dur):
    alto = 0.8
    for k, (x, txt, t) in enumerate(((0.85, "2010", 1.35), (-0.85, "2026", 2.19))):
        _pedestal(f"mu{k}", (x, -6.0, 0), alto, txt, "MUNDIAL", (24, 30, 60), (255, 214, 80), (255, 255, 255), None)
        c = copa_mundo(f"mundo{k}", (x, -6.0, alto + 0.04), 1.0)
        aparecer(c, F(t))
    confeti_desde((0, -6.2, 0), 3.5, 4.5, 160, F(2.2), F(dur) + 24, 41)
    la = lamine()
    l = Vector((0.0, -6.55, 0))
    y = mirar_a(l, (0.05, 0.0))
    de_pie(la, l, y)
    la.expresion(1, "feliz")
    la.cabeza(F(1.35), 0.3, 0.05, 0.0)
    la.cabeza(F(1.9), 0.0, 0.0, 0.0)
    fiesta(la, F(2.22), F(dur) + 4, l, y, 0.15)
    la.expresion(F(2.2), "grito")
    vida(la, dur, 541)
    estadio(brazos=0.5, botes=[(2.2, 99, 0.2)])
    camara(sc, "c1", [(1, (0.1, -1.7, 1.95), (0.0, -6.2, 1.3)),
                      (F(dur), (0.05, -2.5, 1.9), (0.0, -6.2, 1.32))], lens=30)


def s_equipo(sc, dur):
    cr, la = cristiano(), lamine()
    lc, ll = Vector((0.85, -6.0, 0)), Vector((-0.85, -6.0, 0))
    de_pie(cr, lc, mirar_a(lc, (0.3, 0.0)))
    de_pie(la, ll, mirar_a(ll, (-0.3, 0.0)))
    cr.expresion(1, "picaro")
    jarras(cr, F(0.75))
    key(cr.root, F(1.45), location=lc)
    key(cr.root, F(1.6), location=lc + Vector((0, 0, 0.22)))
    key(cr.root, F(1.78), location=lc)
    cr.expresion(F(1.5), "feliz")
    vida(cr, dur, 551)
    la.expresion(1, "feliz")
    b = balon((-0.62, -5.72, 0.11))
    la.pose(F(2.3), hips=(0.0, -0.35), knees=(0.05, 0.25), shoulders=((0.1, 0.35), (0.1, -0.35)), elbows=(-0.3, -0.3))
    la.pose(F(2.6), hips=(0.0, 0.0), knees=(0.05, 0.05), shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    key(b, F(2.3), location=(-0.62, -5.72, 0.11), rotation_euler=(0, 0, 0))
    key(b, F(2.6), location=(-0.66, -5.6, 0.11), rotation_euler=(-1.2, 0, 0))
    la.pose(F(2.95), shoulders=((0.05, 0.12), (-1.9, -0.9)), elbows=(-0.2, -0.3))       # saluda con la mano
    la.expresion(F(2.95), "picaro")
    vida(la, dur, 552)
    m = oro_m()
    n41 = numero("n41", "41", (0.85, -6.0, 3.0), 0.62, m)
    aparecer(n41, F(1.49))
    n19 = numero("n19", "19", (-0.85, -6.0, 2.95), 0.62, m)
    aparecer(n19, F(2.99))
    estadio(brazos=0.4)
    camara(sc, "c1", [(1, (1.05, -2.4, 1.95), (0.85, -6.0, 2.0)),
                      (F(1.9), (0.95, -2.6, 2.0), (0.8, -6.0, 2.05)),
                      (F(2.45), (-0.85, -2.6, 2.0), (-0.85, -6.0, 2.0)),
                      (F(3.2), (-0.8, -2.5, 2.0), (-0.8, -6.0, 2.0)),
                      (F(dur), (0.0, -1.2, 2.2), (0.0, -6.0, 1.8))], lens=30)


def s_cierre(sc, dur):
    cr, la = cristiano(), lamine()
    lc, ll = Vector((0.78, -6.0, 0)), Vector((-0.78, -6.0, 0))
    yc, yl = mirar_a(lc, (0.25, 0.0)), mirar_a(ll, (-0.25, 0.0))
    de_pie(cr, lc, yc)
    de_pie(la, ll, yl)
    br = brazalete("brazalete", (0.0, -5.35, 2.3), 1.5)
    aparecer(br, F(0.81), 1.5)
    for f in range(1, F(dur) + 2, 4):
        key(br, f, location=(0.0, -5.35, 2.3 + 0.05 * math.sin(f / 6)), rotation_euler=(0, 0, 0.35 * math.sin(f / 7)))
    for p, sg, s in ((cr, 1, 561), (la, -1, 562)):
        p.expresion(1, "feliz")
        p.mirar(F(0.9), -0.35 * sg, 0.25)
        p.cabeza(F(0.9), -0.3 * sg, 0.12, 0.0)
        p.expresion(F(1.0), "sorpresa", 0.6)
        vida(p, dur, s)
    yo(cr, F(1.4), "R")
    yo(la, F(1.55), "L")
    cr.mirar(F(1.4), 0.0, 0.0)
    cr.cabeza(F(1.4), 0.0, 0.0, 0.0)
    cr.expresion(F(1.45), "picaro")
    la.mirar(F(1.55), 0.0, 0.0)
    la.cabeza(F(1.55), 0.0, 0.0, 0.0)
    la.expresion(F(1.6), "picaro")
    estadio(brazos=0.4, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (0.0, -1.55, 1.95), (0.0, -6.0, 1.7)),
                      (F(dur), (0.0, -1.9, 1.95), (0.0, -6.0, 1.72))], lens=30)


ESCENAS = {"gancho": s_gancho, "mapa": s_mapa, "euros": s_euros, "alemania": s_alemania, "nations": s_nations,
           "mundiales": s_mundiales, "equipo": s_equipo, "cierre": s_cierre}

# rótulos grandes de cada escena: [(texto, color, entra, sale)]
ROTULOS = {
    "gancho": [("¿ESPAÑA + PORTUGAL?", "amarillo", 0.3, 2.7), ("DARÍA MIEDO", "rojo", 3.55, None)],
    "mapa": [("SIN FRONTERA", "blanco", 0.5, 1.28), ("UNA PENÍNSULA", "amarillo", 1.3, 2.2),
             ("UNA SELECCIÓN", "amarillo", 2.25, None)],
    "euros": [("ESPAÑA: 4", "rojo", 0.9, 1.92), ("PORTUGAL: 1", "verde", 1.95, 2.8),
              ("¡5 EUROCOPAS!", "amarillo", 3.15, None)],
    "alemania": [("MÁS QUE NADIE", "amarillo", 0.6, 1.2), ("ALEMANIA: 3", "blanco", 1.25, None)],
    "nations": [("NATIONS LEAGUE", "blanco", 0.1, 1.9), ("¡3 DE 4!", "amarillo", 2.85, None)],
    "mundiales": [("MUNDIAL 2010", "amarillo", 1.3, 2.15), ("MUNDIAL 2026", "amarillo", 2.15, None)],
    "equipo": [("CRISTIANO", "rojo", 0.75, 2.3), ("LAMINE", "amarillo", 2.35, None)],
    "cierre": [("¿CAPITÁN?", "amarillo", 0.75, 1.35), ("¿CR7 O LAMINE?", "verde", 1.4, None)],
}


def main():
    global OUT
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], FPS)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    OUT = vt.OUT = vb.OUT = vm.OUT = os.path.join(out, "tex_" + name)   # texturas por escena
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
