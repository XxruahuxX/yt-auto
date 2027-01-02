"""«¿Y si Messi y Cristiano fueran hermanos?»: comedia en una casa.

Escenas: gancho (litera), bano (dos horas), oro (la balda con 8 + 5 Balones de Oro se vence del lado de Messi), platos (penalti
al jarrón y torre de platos), mama (las croquetas) y cierre (guerra de almohadas; se enciende la luz y enlaza con el gancho).

Dato: Messi, 8 Balones de Oro; Cristiano, 5 (hasta 2026).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_hermanos SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_hermanos --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/172_hermanos.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.45, cristiano=1.03, hermanos=1.93),
    "bano": dict(dos=0.71, bano=1.85),
    "oro": dict(trece=0.83, oro=1.81),
    "platos": dict(falla=0.37, penalti=0.63, friega=1.29, platos=1.75),
    "mama": dict(jura=0.37, igual=1.11),
    "cierre": dict(favorito=0.43, mandaselo=1.47, hermano=1.87),
}

CELESTE, ROJO, BLANCO = (120, 185, 235), (200, 16, 46), (246, 246, 250)

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cube, key, limb, mat, pivot, sphere, srgb
    from .escenario import balon
    from .famosos import CR7, gafas, manga_larga, pantalon_largo
    from .hotel import _area, _mundo
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_fusion import balon_dorado
    from .video_iberia import _mat, de_pie, numero, oro_m
    from .video_maldicion import _torno, aparecer, temblor
    from .video_padre import casa, cr7, messi
    from .video_penalti import FPS, F, chute
    from .video_temblor import _alto, _cilindro, jarras, manos_cabeza

OUT = "/tmp"
Y = -6.0


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes
def pijama(p):
    """Manga y pantalón largos con la tela de su camiseta, y zapatillas blancas."""
    manga_larga(p)
    pantalon_largo(p, p.m_shirt)
    p.m_boot.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(245, 240, 230), 1)
    for lado in ("L", "R"):
        for nm in ("pernera", "banda"):
            o = bpy.data.objects.get(f"{p.n}_{nm}{lado}")
            if o and o.type == "MESH" and o.data.materials:
                o.data.materials[0] = p.m_shirt
    return p


def mama():
    p = Personaje("mama", kit=(236, 170, 60), num="", pelo="coleta", pelo_col=(84, 52, 34), piel=(236, 192, 160),
                  ojos=(70, 90, 60), pantalon=(236, 170, 60), medias=(236, 192, 160), ribete=(250, 240, 220)).build()
    f = _torno("mama_falda", [(0.31, 0.8), (0.37, 0.6), (0.44, 0.34), (0.42, 0.34), (0.34, 0.6)], _mat("mama_vestido", (236, 170, 60), 0.8, 0.0), 32)
    attach(f, p.pelvis)
    gafas(p, (40, 90, 120))
    return _alto(p, 1.55)


def guantes_goma(p):
    m = _mat("goma", (255, 214, 40), 0.35, 0.4)
    for lado in ("L", "R"):
        for o in bpy.data.objects:
            if o.type == "MESH" and any(o.name.startswith(f"{p.n}_{k}{lado}") for k in ("mano", "dedo", "pulgar", "antebrazo")):
                o.data.materials.clear()
                o.data.materials.append(m)


# ------------------------------------------------------------------ decorados
Z1, Z2 = 0.5, 2.48                       # altura de los dos colchones
XM, XC = 0.42, -0.42                     # cada uno en un lado, para que las piernas de arriba no tapen a Messi


def cuarto(f_luz=None):
    """Cuarto partido en dos colores con la litera en medio. Con `f_luz`, a oscuras hasta ese fotograma."""
    _mundo("cuarto", (255, 240, 224), 0.3)
    zoc = _mat("zocalo", (250, 246, 238), 0.5, 0.2)
    cube("cuarto_suelo", (0, -5, -0.05), (5, 6, 0.05), _mat("tarima", (186, 130, 84), 0.45, 0.4))
    for i in range(9):
        cube(f"cuarto_junta{i}", (-4 + i, -5, 0.001), (0.012, 6, 0.002), _mat("junta", (130, 82, 48), 0.7, 0.0))
    for s, col in ((1, (150, 206, 240)), (-1, (232, 104, 96))):
        m = _mat(f"pared{s}", col, 0.8, 0.0)
        cube(f"cuarto_fondo{s}", (2.5 * s, -7.6, 4.0), (2.5, 0.08, 4.1), m)
        cube(f"cuarto_lado{s}", (3.4 * s, -5, 4.0), (0.08, 4, 4.1), m)
        cube(f"cuarto_zoc{s}", (2.5 * s, -7.5, 0.12), (2.5, 0.04, 0.12), zoc)
    _cilindro("alfombra", (0, -4.9, 0.0), (0, -4.9, 0.025), 1.5, _mat("alfombra_v", (92, 176, 112), 0.9, 0.0), verts=48)
    madera = _mat("litera_m", (240, 236, 226), 0.5, 0.3)
    for sx in (-1, 1):
        for y in (Y - 0.95, Y + 0.05):
            cube(f"poste{sx}{y}", (1.28 * sx, y, 1.75), (0.06, 0.06, 1.75), madera, bevel=0.02)
            sphere(f"pomo{sx}{y}", (1.28 * sx, y, 3.56), (0.085,) * 3, oro_m(), seg=16, rings=10)
        for z in (Z1, Z2):
            cube(f"cabecero{sx}{z}", (1.28 * sx, Y - 0.45, z + 0.22), (0.035, 0.48, 0.16), madera, bevel=0.02)
    for k, (z, col) in enumerate(((Z1, CELESTE), (Z2, ROJO))):
        cube(f"somier{k}", (0, Y - 0.45, z - 0.24), (1.28, 0.52, 0.07), madera, bevel=0.02)
        cube(f"colchon{k}", (0, Y - 0.45, z - 0.09), (1.2, 0.48, 0.1), _mat("colchon_m", (250, 250, 252), 0.8, 0.0), bevel=0.06)
        cube(f"manta{k}", (0.55 if k else -0.55, Y - 0.44, z - 0.075), (0.62, 0.51, 0.1), _mat(f"manta_m{k}", col, 0.85, 0.0), bevel=0.05)
    for i in range(5):
        cube(f"peldano{i}", (1.02, Y + 0.13, 0.36 + 0.47 * i), (0.2, 0.03, 0.03), madera, bevel=0.01)
    for s in (-1, 1):
        cube(f"escalera{s}", (1.02 + 0.2 * s, Y + 0.13, 1.25), (0.03, 0.03, 1.25), madera, bevel=0.01)
    luces = [_area((1.4, -0.8, 5.0), 260, 3.0, rot=(math.radians(-48), 0, math.radians(-12))),
             _area((-2.0, -1.4, 3.2), 95, 2.4, (0.9, 0.95, 1.0), rot=(math.radians(-62), 0, math.radians(26)))]
    if f_luz:
        bg = bpy.context.scene.world.node_tree.nodes["Background"]
        for f, col, fu in ((f_luz - 1, (90, 120, 220), 0.16), (f_luz, (255, 240, 224), 0.3)):
            bg.inputs[0].default_value = (*srgb(*col), 1)
            bg.inputs[1].default_value = fu
            bg.inputs[0].keyframe_insert("default_value", frame=f)
            bg.inputs[1].keyframe_insert("default_value", frame=f)
        for l in luces:
            e, c = l.data.energy, tuple(l.data.color)
            for f, en, co in ((f_luz - 1, e * 0.2, (0.42, 0.55, 1.0)), (f_luz, e, c)):
                l.data.energy, l.data.color = en, co
                l.data.keyframe_insert("energy", frame=f)
                l.data.keyframe_insert("color", frame=f)


def almohada(nombre, loc, col, num, rot=(0, 0, 0)):
    r = pivot(nombre, (0, 0, 0))
    o = sphere(nombre + "_t", (0, 0, 0), (0.34, 0.13, 0.24), _mat(nombre + "_m", col, 0.85, 0.0), r)
    md = o.modifiers.new("cuadra", "CAST")
    md.cast_type, md.factor = "CUBOID", 0.35
    numero(nombre + "_n", num, (0, 0.15, 0), 0.26, _mat(nombre + "_tn", BLANCO if col == ROJO else (22, 22, 30), 0.6, 0.0), parent=r)
    r.location, r.rotation_euler = loc, rot
    return r


def sentado(p, f, lean=0.03, piernas=0.0):
    """Sentado en el borde del colchón, con las piernas colgando."""
    p.pose(f, hips=(-1.45, -1.45), knees=(1.35 + piernas, 1.35 - piernas), shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.35, -0.35), lean=lean)


def _litera():
    """Cristiano arriba (el mayor) y Messi abajo. Devuelve también la altura de la raíz de cada uno."""
    m, c = pijama(messi()), pijama(cr7())
    zm, zc = Z1 - 0.44, Z2 - 0.48
    m.place((XM, Y - 0.12, zm), math.pi, 1)
    c.place((XC, Y - 0.12, zc), math.pi, 1)
    return m, c, zm, zc


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """La litera: se miran de arriba abajo y se retan; el balón va y viene."""
    t = T["gancho"]
    m, c, zm, zc = _litera()
    fh = F(t["hermanos"])
    for p, s in ((m, 1), (c, -1)):
        for i, f in enumerate(range(1, F(dur) + 10, 9)):
            sentado(p, f, piernas=0.35 if (i + (s > 0)) % 2 else -0.35)
        p.expresion(1, "feliz")
        p.cabeza(1, 0.0, 0.0)
    m.cabeza(F(t["messi"]) + 2, 0.0, 0.0)
    m.cabeza(F(t["messi"]) + 7, 0.0, -0.4)                # arriba
    c.cabeza(F(t["cristiano"]), 0.0, 0.0)
    c.cabeza(F(t["cristiano"]) + 6, 0.0, 0.42)            # abajo
    for p in (m, c):
        p.expresion(fh, "enfadado")
        p.cabeza(fh - 2, 0.0, -0.4 if p is m else 0.42)
        p.cabeza(fh + 5, 0.0, 0.0)
        p.expresion(fh + 6, "picaro")
    b = balon((0, 0, 0), 0.17)
    b.name = "pelota"
    for f, z in ((1, 0.17), (8, 1.1), (15, 0.17), (22, 0.85), (29, 0.17), (35, 0.6), (41, 0.17), (F(dur) + 3, 0.17)):
        key(b, f, location=Vector((-0.75, Y + 1.0, z)), rotation_euler=(-f * 0.1, 0, 0))
    almohada("alm_c", (0.62, Y - 0.3, Z2 + 0.24), ROJO, "7", (-0.25, 0, 0))
    almohada("alm_m", (-0.72, Y - 0.3, Z1 + 0.24), BLANCO, "10", (-0.25, 0, 0))
    cuarto()
    cm = _planos(sc, [(28, [(1, (0.2, -0.45, 2.45), (0.0, Y, 3.0)), (F(dur), (-0.12, -0.65, 2.4), (0.0, Y, 2.98))])])
    temblor(cm, fh, 5, 0.02, 11)


def s_bano(sc, dur):
    """Messi baila de ganas delante de la puerta; se abre entre vapor y sale Cristiano, presumiendo."""
    t = T["bano"]
    fb = F(t["bano"])
    m = pijama(messi())
    m.expresion(1, "dolor")
    for i, f in enumerate(range(1, fb + 2, 5)):           # rodillas juntas y saltitos
        q = 1 if i % 2 else -1
        m.pose(f, hips=(-0.35 + 0.25 * q, -0.35 - 0.25 * q), knees=(0.6 - 0.25 * q, 0.6 + 0.25 * q), shoulders=((-0.55, -0.35), (-0.55, 0.35)),
               elbows=(-0.6, -0.6), lean=0.25, pelvis_z=-0.06)
        m.place((0.92, Y + 0.45, 0.05 if q > 0 else 0.0), math.pi + 0.12 * q, f)
        m.cabeza(f, 0.35 if i % 4 < 2 else 0.0, 0.1 * q)
    m.expresion(fb + 2, "sorpresa")
    m.reposo(fb + 6)
    m.place((0.98, Y + 0.4, 0), math.pi - 0.3, fb + 6)
    m.cabeza(fb + 6, 0.75, -0.05)
    c = pijama(cr7())
    de_pie(c, (-0.12, Y - 1.6, 0), math.pi)
    c.expresion(1, "picaro")
    c.place((-0.12, Y - 1.6, 0), math.pi, fb - 1)
    c.place((-0.16, Y - 0.1, 0), math.pi, fb + 9)
    c.pose(fb + 2, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    c.pose(fb + 10, shoulders=((0.35, 0.8), (-0.3, -2.2)), elbows=(-1.6, -2.2))      # se atusa el pelo
    c.pose(F(dur) + 3, shoulders=((0.35, 0.8), (-0.3, -2.3)), elbows=(-1.6, -2.0))
    c.cabeza(fb + 10, 0.2, -0.1)
    c.expresion(fb + 8, "feliz")
    # pasillo y puerta
    _mundo("pasillo", (255, 240, 224), 0.32)
    pared, zoc = _mat("pared_p", (246, 206, 150), 0.8, 0.0), _mat("zocalo", (250, 246, 238), 0.5, 0.2)
    cube("pas_suelo", (0, -5, -0.05), (5, 6, 0.05), _mat("tarima", (176, 118, 72), 0.45, 0.4))
    yp = Y - 0.7
    for s in (-1, 1):
        cube(f"pas_fondo{s}", (s * 2.72 - 0.12, yp, 3.0), (2.1, 0.08, 3.0), pared)
        cube(f"pas_zoc{s}", (s * 2.72 - 0.12, yp + 0.1, 0.12), (2.1, 0.04, 0.12), zoc)
        cube(f"marco{s}", (s * 0.66 - 0.12, yp + 0.05, 1.36), (0.06, 0.12, 1.36), zoc, bevel=0.02)
    cube("pas_dintel", (-0.12, yp, 4.4), (0.62, 0.08, 1.7), pared)
    cube("marco_s", (-0.12, yp + 0.05, 2.72), (0.72, 0.12, 0.06), zoc, bevel=0.02)
    hoja = pivot("puerta", (-0.72, yp, 0))
    cube("puerta_h", (-0.12, yp, 1.33), (0.59, 0.045, 1.33), _mat("puerta_m", (76, 132, 190), 0.5, 0.3), hoja, bevel=0.015)
    for z, h in ((0.75, 0.42), (1.95, 0.5)):
        cube(f"puerta_p{z}", (-0.12, yp + 0.05, z), (0.42, 0.012, h), _mat("puerta_pm", (98, 156, 212), 0.5, 0.3), hoja, bevel=0.01)
    sphere("puerta_pomo", (0.34, yp + 0.11, 1.25), (0.055,) * 3, oro_m(), hoja, seg=16, rings=10)
    for f, a in ((1, 0.0), (fb - 3, 0.0), (fb + 4, 2.35), (fb + 7, 2.2), (F(dur) + 3, 2.25)):      # de golpe, hacia fuera
        key(hoja, f, rotation_euler=(0, 0, a))
    azul = _mat("azulejo", (196, 232, 240), 0.25, 0.7)
    cube("bano_fondo", (-0.12, yp - 2.4, 1.6), (1.9, 0.05, 1.8), azul)
    for s in (-1, 1):
        cube(f"bano_l{s}", (-0.12 + 1.9 * s, yp - 1.2, 1.6), (0.05, 1.2, 1.8), azul)
    cube("espejo", (0.1, yp - 2.33, 1.75), (0.4, 0.02, 0.55), mat("espejo_m", srgb(230, 245, 250), 0.1, emit=1.2))
    rng = random.Random(8)
    vapor = mat("vapor", srgb(250, 252, 255), 0.95, emit=0.25)
    vapor.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.3
    from . import fondos, fx
    blando = fondos.activo() and fx.activos()
    if blando:
        vapor = fx._mat("fx_vapor_b", (250, 252, 255), 0.45, blando=True)
    for i in range(34):                                   # vapor: sale por debajo y, al abrir, a bocanadas
        o = sphere(f"vapor{i}", (0, 0, 0), (0.001,) * 3, vapor, None, seg=24, rings=14)
        f0 = 1 + 3 * i if i < 12 else fb - 2 + (i - 12) // 2
        x0 = -0.12 + rng.uniform(-0.5, 0.5)
        alto, sal = (0.45, 0.5) if i < 12 else (rng.uniform(1.0, 2.7), rng.uniform(0.4, 1.0))
        r = rng.uniform(0.12, 0.2) if i < 12 else rng.uniform(0.25, 0.45)
        key(o, max(1, f0 - 1), location=Vector((x0, yp - 0.1, 0.06)), scale=(0.001,) * 3)
        key(o, f0 + 7, location=Vector((x0 * 1.5, yp + sal * 0.6, alto * 0.55)), scale=(r, r, r * 0.85))
        if blando:                                        # vapor de verdad: crece y se deshace
            r *= 1.5
            key(o, f0 + 7, scale=(r, r, r * 0.85))
            key(o, f0 + 22, location=Vector((x0 * 2.4, yp + sal, alto + 0.35)), scale=(r * 1.7,) * 3)
            for ff, a in ((f0 - 1, 0.0), (f0 + 4, 0.5), (f0 + 22, 0.0)):
                o.color = (1, 1, 1, a)
                o.keyframe_insert("color", frame=max(1, ff))
            continue
        key(o, f0 + 22, location=Vector((x0 * 2.4, yp + sal, alto + 0.35)), scale=(0.001,) * 3)
    _area((1.6, -1.4, 4.6), 230, 3.0, rot=(math.radians(-52), 0, math.radians(-14)))
    _area((-2.2, -2.2, 3.6), 70, 2.4, (0.86, 0.93, 1.0), rot=(math.radians(-55), 0, math.radians(30)))
    _area((-0.12, yp - 1.2, 3.3), 60, 1.4, (0.92, 0.98, 1.0))
    cm = _planos(sc, [(28, [(1, (0.35, -1.75, 1.45), (0.3, Y, 1.6)), (F(dur), (0.1, -1.9, 1.45), (0.27, Y, 1.6))])])
    temblor(cm, fb, 5, 0.025, 21)


def s_oro(sc, dur):
    """Balda con 8 + 5: pesa más el lado de Messi, se vence y le caen los ocho encima."""
    t = T["oro"]
    fo = F(t["oro"])
    m, c = messi(), cr7()
    for p, s in ((m, 1), (c, -1)):
        x = 0.82 * s
        de_pie(p, (x, Y - 0.55, 0), math.pi)
        p.expresion(1, "feliz")
        p.cabeza(1, 0.0, -0.3)
        jarras(p, 1)
        jarras(p, fo - 2)
    zb, yb, L = 2.95, Y - 0.75, 1.42
    balda = pivot("balda_p", (0, yb, zb))
    cube("balda_t", (0, yb, zb), (L, 0.24, 0.045), _mat("balda", (120, 76, 44), 0.5, 0.3), balda, bevel=0.01)
    for k, a in ((1, 0.0), (fo, 0.0), (fo + 6, 0.24), (fo + 9, 0.2), (F(dur) + 3, 0.24)):
        key(balda, k, rotation_euler=(0, a, 0))
    a0, g, r = 0.24, 9.8, 0.165
    xs = [1.27 - 0.335 * i for i in range(4)] + [1.1 - 0.335 * i for i in range(4)]           # los 8 de Messi, en dos pisos
    zs = [0.0] * 4 + [0.285] * 4
    xs += [-0.32 - 0.335 * i for i in range(3)] + [-0.49 - 0.335 * i for i in range(2)]        # los 5 de Cristiano
    zs += [0.0] * 3 + [0.285] * 2
    rng = random.Random(4)
    for i, (x0, dz) in enumerate(zip(xs, zs)):
        q = Vector((x0, yb, zb + 0.045 + r + dz))
        b = balon_dorado(f"oro{i}", tuple(q), r)
        fa = F(t["trece"]) - 14 + i * 2                   # van cayendo uno a uno
        fa = max(3, fa)
        for ff, h in ((1, 2.6), (fa, 2.6), (fa + 5, 0), (fa + 7, 0.05), (fa + 9, 0)):
            key(b, ff, location=q + Vector((0, 0, h)))
        key(b, fo, location=q)
        if i >= 8:                                        # los de Cristiano se quedan en su sitio
            for k, a in ((fo + 6, 0.24), (fo + 9, 0.2), (F(dur) + 3, 0.24)):
                key(b, k, location=Vector((q.x * math.cos(a) + (q.z - zb) * math.sin(a), yb, zb - q.x * math.sin(a) + (q.z - zb) * math.cos(a))))
            continue
        vx, vy = rng.uniform(-0.5, 0.5), rng.uniform(0.5, 1.6)
        for f in range(fo + 1, F(dur) + 6, 2):
            s = (f - fo) / FPS
            a = min(1.0, (f - fo) / 6) * a0
            s0 = max(0.0, s - 0.1 - 0.035 * i)
            u = 0.5 * g * 0.75 * math.sin(a0) * 4 * s0 * s0
            sl = L - 0.1 - x0                             # lo que le queda de balda
            if u <= sl:
                x1 = x0 + u
                key(b, f, location=Vector((x1 * math.cos(a) + (q.z - zb) * math.sin(a), yb, zb - x1 * math.sin(a) + (q.z - zb) * math.cos(a))),
                    rotation_euler=(0, u / r, 0))
            else:
                ts = 0.1 + 0.035 * i + math.sqrt(sl / (0.5 * g * 0.75 * math.sin(a0) * 4))
                d = s - ts
                z = zb - L * math.sin(a0) + r - 0.6 * d - 0.5 * g * d * d
                suelo = r
                if z < suelo:
                    z = suelo + 0.12 * abs(math.sin(9 * d))
                key(b, f, location=Vector((L - 0.12 + (0.2 + vx) * d - 0.35 * min(d, 0.6), yb + 0.2 + vy * d, z)), rotation_euler=(d * 6, u / r, 0))
    fc = fo + 13                                          # le caen encima
    m.expresion(fo + 2, "sorpresa")
    m.cabeza(fo + 3, 0.0, -0.4)
    m.pose(fo + 6, shoulders=((-0.3, 2.3), (-0.3, -2.3)), elbows=(-0.9, -0.9))
    m.pose(fc + 2, hips=(-0.7, -0.7), knees=(1.2, 1.2), shoulders=((-0.4, 2.4), (-0.4, -2.4)), elbows=(-1.6, -1.6), lean=0.25, pelvis_z=-0.2)
    m.expresion(fc, "dolor")
    m.cabeza(fc + 2, 0.0, 0.25)
    c.cabeza(fo + 4, 0.0, -0.3)
    c.cabeza(fo + 10, -0.8, 0.0)
    c.expresion(fo + 8, "grito")
    c.pose(fo + 12, shoulders=((-0.6, -0.1), (-0.6, 0.1)), elbows=(-1.2, -1.2), lean=0.15)    # se troncha
    c.pose(fo + 17, shoulders=((-0.6, -0.1), (-0.6, 0.1)), elbows=(-1.2, -1.2), lean=0.3)
    c.pose(fo + 22, shoulders=((-0.6, -0.1), (-0.6, 0.1)), elbows=(-1.2, -1.2), lean=0.15)
    casa(balda=False)
    cm = _planos(sc, [(28, [(1, (0.2, -1.4, 1.75), (0.0, Y - 0.6, 1.95)), (F(dur), (-0.1, -1.6, 1.75), (0.0, Y - 0.6, 1.9))])])
    temblor(cm, fo + 3, 5, 0.03, 31)
    temblor(cm, fc + 1, 9, 0.04, 32)


def _jarron(loc, f):
    """Jarrón con flores sobre una mesita; en f revienta."""
    x, y, _ = loc
    cube("mesita_t", (x, y, 0.95), (0.4, 0.28, 0.04), _mat("balda", (120, 76, 44), 0.5, 0.3), bevel=0.015)
    for sx in (-1, 1):
        for sy in (-1, 1):
            limb(f"mesita_p{sx}{sy}", (x + 0.32 * sx, y + 0.2 * sy, 0), (x + 0.32 * sx, y + 0.2 * sy, 0.95), 0.028, _mat("balda", (120, 76, 44), 0.5, 0.3), None)
    m = _mat("jarron_m", (50, 96, 190), 0.2, 0.9)
    r = pivot("jarron", (x, y, 0.99))
    j = _torno("jarron_t", [(0.09, 0.0), (0.17, 0.16), (0.18, 0.28), (0.09, 0.44), (0.12, 0.52)], m, 32)
    j.parent = r
    rng = random.Random(6)
    for i in range(7):
        a = 2 * math.pi * i / 7
        p1 = (x + 0.2 * math.cos(a), y + 0.14 * math.sin(a), 1.78 + rng.uniform(-0.05, 0.12))
        limb(f"tallo{i}", (x, y, 1.42), p1, 0.012, _mat("tallo_m", (70, 150, 70), 0.8, 0.0), r)
        sphere(f"flor{i}", p1, (0.085, 0.085, 0.075), _mat(f"flor_m{i % 3}", ((250, 210, 60), (250, 130, 170), (250, 250, 250))[i % 3], 0.7, 0.0), r, seg=16, rings=10)
    key(r, 1, scale=(1, 1, 1))
    key(r, f - 1, scale=(1, 1, 1))
    key(r, f, scale=(0.001,) * 3)
    for i in range(22):
        k = rng.uniform(0.04, 0.09)
        o = cube(f"casco{i}", (0, 0, -5), (k, 0.012, k * rng.uniform(0.5, 1.0)), m)
        q, v = Vector((x, y, 1.3 + rng.uniform(-0.2, 0.3))), Vector((rng.uniform(-2, 2), rng.uniform(0.4, 3.0), rng.uniform(0.6, 3.2)))
        g = Vector((rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(-9, 9)))
        key(o, f - 1, location=Vector((0, 0, -5)))
        for df in range(0, 30, 3):
            s = df / FPS
            key(o, f + df, location=Vector((q.x + v.x * s, q.y + v.y * s, max(0.03, q.z + v.z * s - 4.9 * s * s))), rotation_euler=tuple(g * min(s, 0.8)))


def s_platos(sc, dur):
    """Cristiano chuta en el pasillo y revienta el jarrón; corte: guantes de fregar y una torre de platos."""
    t = T["platos"]
    fk, fc = F(t["falla"]), F(t["friega"] - 0.08)
    fi = fk + 8
    X = 30.0                                              # la cocina está lejos del salón
    c, m = cr7(), messi()
    k = _alto(CR7("fregon"), 1.87)                        # el mismo, ya con los guantes de fregar
    guantes_goma(k)
    # 1) el penalti, visto desde detrás de Cristiano
    chute(c, max(1, fk - 3), (0.05, Y + 0.6, 0), 0.0)
    c.place((0.05, Y + 0.6, 0), 0.0, fi - 2)
    c.expresion(1, "enfadado")
    c.expresion(fi, "sorpresa")
    c.place((-0.05, Y + 0.6, 0), 2.7, fi + 9)             # se gira hacia la cámara, con las manos en la cabeza
    manos_cabeza(c, fi + 9)
    c.place((-0.05, Y + 0.6, 0), 2.7, fc - 1)
    b = balon((0, 0, 0), 0.17)
    b.name = "pelota"
    jx = -1.12
    for f, q in ((1, (0.28, Y + 0.05, 0.17)), (fk, (0.28, Y + 0.05, 0.17)), (fi, (jx, Y - 1.05, 1.35)), (fi + 5, (jx + 0.3, Y - 0.9, 0.9)), (fi + 11, (jx + 0.6, Y - 0.5, 0.17)),
                 (F(dur) + 3, (jx + 0.7, Y - 0.4, 0.17))):
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.5, 0, 0))
    _jarron((jx, Y - 1.25, 0), fi)
    de_pie(m, (0.95, Y - 1.3, 0), math.pi)
    m.expresion(1, "enfadado")
    m.pose(1, hips=(-0.4, -0.4), knees=(0.7, 0.7), shoulders=((-0.4, 1.3), (-0.4, -1.3)), elbows=(-0.4, -0.4), lean=0.15, pelvis_z=-0.1)
    m.pose(fi, hips=(-0.4, -0.4), knees=(0.7, 0.7), shoulders=((-0.4, 1.3), (-0.4, -1.3)), elbows=(-0.4, -0.4), lean=0.15, pelvis_z=-0.1)
    m.expresion(fi + 3, "grito")
    m.pose(fi + 7, shoulders=((-0.2, 2.4), (-0.2, -2.4)), elbows=(-0.1, -0.1))
    # portería de cinta en la pared del fondo del salón
    cinta = _mat("cinta", (250, 250, 250), 0.6, 0.1)
    casa(balda=False)
    for nm in list(bpy.data.objects):                     # sin sofá en medio de la portería
        if nm.name.startswith(("sofa", "alfombra")):
            nm.hide_render = True
    for nom, q, d in (("cinta_i", (1.62, -8.68, 1.2), (0.05, 0.02, 1.2)), ("cinta_d", (-0.55, -8.68, 1.2), (0.05, 0.02, 1.2)), ("cinta_s", (0.535, -8.68, 2.4), (1.13, 0.02, 0.05))):
        cube(nom, q, d, cinta)
    # 2) la cocina
    k.place((X - 0.1, Y - 0.05, 0.12), math.pi, 1)
    k.expresion(1, "triste")
    k.cabeza(1, 0.3, 0.12)
    plato = _mat("plato_m", (250, 250, 252), 0.2, 0.9)
    filo = _mat("plato_f", (60, 120, 200), 0.3, 0.6)
    cube("encimera", (X, Y + 0.62, 0.42), (1.9, 0.34, 0.42), _mat("mueble_c", (92, 168, 150), 0.5, 0.3), bevel=0.02)
    cube("encimera_t", (X, Y + 0.62, 0.87), (1.95, 0.38, 0.035), _mat("marmol", (240, 238, 232), 0.25, 0.6), bevel=0.015)
    torre = pivot("torre", (X + 0.86, Y + 0.62, 0.905))
    rng = random.Random(12)
    for i in range(26):
        o = _torno(f"plato{i}", [(0.0, 0.0), (0.16, 0.0), (0.3, 0.05), (0.3, 0.065), (0.15, 0.02), (0.0, 0.02)], plato, 32)
        o.parent = torre
        o.location = (0.05 * math.sin(i * 0.9) + rng.uniform(-0.015, 0.015), 0.02 * math.cos(i * 1.3), 0.062 * i)
        if i % 3 == 0:
            q = _torno(f"plato_f{i}", [(0.302, 0.048), (0.306, 0.058), (0.302, 0.067)], filo, 32)
            q.parent = o
    for i, f in enumerate(range(fc, F(dur) + 8, 7)):
        key(torre, f, rotation_euler=(0, 0.035 if i % 2 else -0.035, 0))
    en_mano = _torno("plato_mano", [(0.0, 0.0), (0.16, 0.0), (0.3, 0.05), (0.3, 0.065), (0.15, 0.02), (0.0, 0.02)], plato, 32)
    en_mano.location, en_mano.rotation_euler = (X + 0.02, Y + 0.46, 1.1), (-1.0, 0.35, 0)
    aro = _torno("plato_aro", [(0.215, 0.043), (0.265, 0.058), (0.265, 0.066), (0.215, 0.051)], filo, 40)
    aro.parent = en_mano
    en_mano.scale = (0.85,) * 3
    for i, f in enumerate(range(fc, F(dur) + 6, 4)):      # frota
        k.pose(f, shoulders=((-0.75, -0.1), (-0.75 - (0.16 if i % 2 else 0), 0.12)), elbows=(-1.1, -1.05 + (0.2 if i % 2 else 0)), lean=0.08)
    esp = _mat("espuma", (252, 252, 255), 0.6, 0.2)
    for i in range(20):
        sphere(f"espuma{i}", (X - 0.35 + rng.uniform(-0.6, 0.45), Y + 0.62 + rng.uniform(-0.2, 0.25), 0.94 + rng.uniform(0, 0.1)), (rng.uniform(0.03, 0.08),) * 3, esp, seg=14, rings=10)
    m.place((X - 1.12, Y - 0.6, 0), math.pi + 0.15, fc)
    m.expresion(fc, "feliz")
    m.reposo(fc)
    m.cabeza(fc, -0.3, 0.0)
    m.pose(fc + 8, shoulders=((0.05, 0.12), (-0.75, 0.05)), elbows=(-0.2, -1.5))
    cube("coc_suelo", (X, -5, -0.05), (5, 6, 0.05), _mat("baldosa", (226, 220, 206), 0.35, 0.5))
    cube("coc_fondo", (X, -8.0, 3.5), (5, 0.08, 3.6), _mat("pared_coc", (250, 224, 150), 0.8, 0.0))
    for i in range(7):
        for j in range(2):
            cube(f"azul{i}{j}", (X - 1.95 + 0.65 * i, -7.9, 1.25 + 0.5 * j), (0.31, 0.02, 0.235), _mat(f"azul_m{(i + j) % 2}", ((250, 250, 250), (150, 206, 226))[(i + j) % 2], 0.25, 0.6), bevel=0.01)
    _area((X + 1.6, -1.2, 4.6), 235, 3.0, rot=(math.radians(-52), 0, math.radians(-14)))
    _area((X - 2.2, -2.2, 3.6), 70, 2.4, (0.86, 0.93, 1.0), rot=(math.radians(-55), 0, math.radians(30)))
    cm = _planos(sc, [(28, [(1, (0.2, -1.6, 1.75), (0.0, Y - 0.8, 1.4)), (fc - 1, (0.1, -1.8, 1.75), (0.0, Y - 0.8, 1.4))]),
                      (28, [(fc, (X + 0.15, -1.75, 1.75), (X, Y, 1.55)), (F(dur), (X - 0.1, -1.95, 1.7), (X, Y, 1.55))])])
    temblor(cm, fi, 7, 0.04, 41)


def s_mama(sc, dur):
    """La madre pone la mesa: seis croquetas para Messi y dos para Cristiano; ella mira al techo."""
    t = T["mama"]
    fi = F(t["igual"])
    ma, m, c = mama(), messi(), cr7()
    de_pie(ma, (0, Y - 0.35, 0), math.pi)
    ma.expresion(1, "feliz")
    for i, f in enumerate(range(1, F(dur) + 8, 8)):       # abraza a los dos
        ma.pose(f, shoulders=((-0.35, 1.25 + (0.08 if i % 2 else 0)), (-0.35, -1.25 - (0.08 if i % 2 else 0))), elbows=(-0.5, -0.5))
    ma.cabeza(1, 0.0, 0.0)
    ma.cabeza(F(t["jura"]) + 6, 0.0, 0.0)
    ma.cabeza(fi, 0.0, 0.0)
    ma.cabeza(fi + 7, 0.25, -0.35)                        # disimula
    ma.expresion(fi + 5, "picaro")
    for p, s in ((m, 1), (c, -1)):
        de_pie(p, (0.95 * s, Y - 0.1, 0), math.pi - 0.1 * s)
        p.expresion(1, "feliz")
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(F(t["jura"]), 0.0, 0.0)
        p.cabeza(F(t["jura"]) + 7, 0.0, 0.42)             # cada uno a su plato
        p.cabeza(fi - 3, 0.0, 0.42)
    c.cabeza(fi + 3, -0.75, 0.3)                          # y Cristiano, al de Messi
    c.expresion(fi + 3, "enfadado")
    m.cabeza(fi + 5, 0.0, 0.0)
    m.expresion(fi + 3, "picaro")
    m.pose(fi + 8, shoulders=((0.05, 0.12), (-0.5, -0.35)), elbows=(-0.2, -1.9))
    casa(balda=False)
    mantel = _mat("mantel", (246, 246, 250), 0.8, 0.0)
    cube("mesa_t", (0, Y + 0.85, 0.72), (1.42, 0.4, 0.04), mantel, bevel=0.015)
    cube("mesa_f", (0, Y + 1.24, 0.56), (1.42, 0.012, 0.18), _mat("mantel_r", (220, 60, 66), 0.8, 0.0), bevel=0.005)
    for sx in (-1, 1):
        limb(f"mesa_p{sx}", (1.3 * sx, Y + 1.15, 0), (1.3 * sx, Y + 1.15, 0.7), 0.045, _mat("balda", (120, 76, 44), 0.5, 0.3), None)
    plato, cro = _mat("plato_m", (250, 250, 252), 0.2, 0.9), _mat("croqueta", (206, 132, 52), 0.85, 0.0)
    for s, n in ((1, 9), (-1, 2)):
        q = Vector((0.78 * s, Y + 0.88, 0.765))
        o = _torno(f"fuente{s}", [(0.0, 0.0), (0.2, 0.0), (0.37, 0.06), (0.37, 0.075), (0.19, 0.022), (0.0, 0.022)], plato, 40)
        o.location = q
        pisos = [(-0.17, 0.0, 0), (0.0, -0.09, 0), (0.17, 0.0, 0), (-0.09, 0.13, 0), (0.09, 0.13, 0), (-0.09, 0.03, 1), (0.09, 0.03, 1), (0.0, 0.1, 1), (0.0, 0.06, 2)]
        if n == 2:
            pisos = [(-0.09, 0.02, 0), (0.1, 0.06, 0)]
        for i, (dx, dy, k) in enumerate(pisos):
            fa = F(t["jura"]) - 4 + 2 * i
            pt = q + Vector((dx, dy, 0.085 + 0.115 * k))
            b = sphere(f"croq{s}{i}", tuple(pt), (0.115, 0.066, 0.066), cro, None, seg=20, rings=12)
            b.rotation_euler = (0, 0, 0.5 * math.sin(i * 2.1))
            for ff, h in ((1, 2.6), (fa, 2.6), (fa + 6, 0), (fa + 8, 0.03), (fa + 10, 0)):
                key(b, ff, location=pt + Vector((0, 0, h)))
    cm = _planos(sc, [(28, [(1, (0.15, -1.55, 1.75), (0.0, Y, 1.4)), (F(dur), (-0.1, -1.8, 1.7), (0.0, Y, 1.42))])])
    temblor(cm, fi + 2, 4, 0.02, 51)


def s_cierre(sc, dur):
    """A oscuras, guerra de almohadas de litera a litera; se enciende la luz y los dos se quedan como en el gancho."""
    t = T["cierre"]
    fl = F(dur) - 9
    m, c, zm, zc = _litera()
    y0 = Y - 0.12
    am = almohada("alm_m", (0, 0, -9), BLANCO, "10")
    ac = almohada("alm_c", (0, 0, -9), ROJO, "7")
    golpes = [F(0.35), F(t["favorito"] + 0.3), F(t["mandaselo"]), F(t["mandaselo"] + 0.55), F(t["hermano"])]
    golpes = [f for f in golpes if f < fl - 8]
    for p, s in ((m, 1), (c, -1)):
        p.expresion(1, "grito")
        sentado(p, 1)
        p.cabeza(1, 0.0, -0.3 if s > 0 else 0.35)
    mano = {1: Vector((XM - 0.55, Y + 0.35, Z1 + 0.85)), -1: Vector((XC + 0.6, Y + 0.35, Z2 + 0.7))}
    cara = {1: Vector((XM, Y + 0.38, Z1 + 1.3)), -1: Vector((XC, Y + 0.42, Z2 + 1.45))}
    for a, s in ((am, 1), (ac, -1)):
        key(a, 1, location=mano[s], rotation_euler=(0, 0, 0))
    for i, f in enumerate(golpes):
        s = 1 if i % 2 else -1                            # empieza Cristiano
        p, q, a = (m, c, am) if s > 0 else (c, m, ac)
        p.pose(f - 4, hips=(-1.45, -1.45), knees=(1.35, 1.35), shoulders=((-0.3, 1.9), (-0.3, -1.9)), elbows=(-0.8, -0.8), lean=-0.15)
        p.pose(f + 1, hips=(-1.45, -1.45), knees=(1.1, 1.1), shoulders=((-1.5, 0.3), (-1.5, -0.3)), elbows=(-0.1, -0.1), lean=0.3)
        sentado(p, f + 8)
        key(a, max(1, f - 4), location=mano[s] + Vector((0, 0, 0.35)), rotation_euler=(0, 0.4 * s, 0))
        key(a, f + 4, location=cara[-s], rotation_euler=(0.3, 1.6 * s, 0))
        key(a, f + 9, location=(cara[-s] + mano[s]) / 2 + Vector((-0.75 * s, 0.35, 0)), rotation_euler=(0, 3.0 * s, 0))
        key(a, f + 14, location=mano[s], rotation_euler=(0, 0.0, 0))
        q.expresion(f + 4, "dolor")
        q.cabeza(f + 3, 0.0, -0.3 if q is m else 0.35)
        q.cabeza(f + 6, 0.25 * s, -0.45)
        q.cabeza(f + 12, 0.0, -0.3 if q is m else 0.35)
        q.expresion(f + 11, "grito")
    rng = random.Random(5)
    pluma = _mat("pluma", (255, 255, 255), 0.9, 0.0)
    for i in range(34):                                   # plumas
        o = sphere(f"pluma{i}", (0, 0, 0), (0.035, 0.012, 0.06), pluma, None, seg=10, rings=6)
        fg = golpes[i % len(golpes)] + 4
        q = cara[1 if (i % len(golpes)) % 2 == 0 else -1] + Vector((rng.uniform(-0.2, 0.2), 0.1, rng.uniform(-0.1, 0.2)))
        v = Vector((rng.uniform(-1, 1), rng.uniform(0.0, 0.8), rng.uniform(0.1, 0.6)))
        key(o, 1, location=Vector((0, 0, -6)), rotation_euler=(0, 0, 0))
        key(o, max(2, fg - 1), location=Vector((0, 0, -6)))
        for df in range(0, 60, 6):
            s = df / FPS
            key(o, fg + df, location=Vector((q.x + v.x * s ** 0.5 + 0.08 * math.sin(5 * s + i), q.y + v.y * s ** 0.5, max(0.03, q.z + v.z * s ** 0.5 - 0.75 * s))),
                rotation_euler=(3 * s + i, 2 * s, 4 * s))
    for p in (m, c):                                      # luz: aquí no ha pasado nada
        sentado(p, fl + 1, piernas=0.35 if p is m else -0.35)
        sentado(p, F(dur) + 3, piernas=0.35 if p is m else -0.35)
        p.cabeza(fl + 2, 0.0, 0.0)
        p.expresion(fl + 1, "feliz")
    for a, x, z in ((ac, 0.62, Z2), (am, -0.72, Z1)):
        key(a, fl - 3, location=Vector((x * 0.8, Y + 0.15, z + 0.6)), rotation_euler=(0, 0.6, 0))
        key(a, fl + 1, location=Vector((x, Y - 0.3, z + 0.24)), rotation_euler=(-0.25, 0, 0))
    b = balon((0, 0, 0), 0.17)
    b.name = "pelota"
    b.location = (-0.75, Y + 1.0, 0.17)
    cuarto(f_luz=fl)
    cm = _planos(sc, [(28, [(1, (-0.15, -0.65, 2.4), (0.0, Y, 2.98)), (F(dur), (0.2, -0.45, 2.45), (0.0, Y, 3.0))])])
    for k, f in enumerate(golpes):
        temblor(cm, f + 4, 3, 0.02, 60 + k)


ESCENAS = {"gancho": s_gancho, "bano": s_bano, "oro": s_oro, "platos": s_platos, "mama": s_mama, "cierre": s_cierre}
ALTO_ROTULO = {"gancho": 0.5, "cierre": 0.5}        # en la litera, entre los dos: no tapa ninguna cara
TOMAS = {"gancho": [(1.0, 1.78, "corto", "cr7"), (1.78, 9.0, "base")],
         "mama": [],                                                      # las croquetas cayendo en cada plato
         "oro": [(0.0, 1.95, "base"), (1.95, 9.0, "punch", "messi")]}    # la balda y los ocho balones, a la vista
ROTULOS = {
    "gancho": [("HERMANOS", "amarillo", T["gancho"]["hermanos"], None)],
    "bano": [("2 HORAS", "blanco", T["bano"]["dos"], T["bano"]["bano"] - 0.12), ("¡OCUPADO!", "rojo", T["bano"]["bano"], None)],
    "oro": [("8 + 5 = 13", "amarillo", T["oro"]["trece"], None)],
    "platos": [("¡FUERA!", "rojo", T["platos"]["penalti"], T["platos"]["friega"] - 0.12), ("Y FRIEGA", "amarillo", T["platos"]["friega"], None)],
    "mama": [("CROQUETAS: 9-2", "blanco", T["mama"]["igual"] + 0.1, None)],
    "cierre": [("¿EL FAVORITO?", "amarillo", T["cierre"]["favorito"], T["cierre"]["mandaselo"] - 0.12), ("MÁNDASELO", "blanco", T["cierre"]["mandaselo"], None)],
}


def main():
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], 24, alto_grande=ALTO_ROTULO.get(sys.argv[3], 0.7))
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    _set_out(os.path.join(out, "tex_" + name))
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
