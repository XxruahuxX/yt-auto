"""«2026: el año que se fueron los tres»: Messi, Cristiano y Neymar se despiden de su selección.

Escenas: gancho (tres primeros planos y los tres de espaldas hacia el túnel), neymar, cristiano y messi (cada uno deja
su camiseta en el césped), juntos (las tres camisetas y se apaga el estadio) y cierre (se giran y saludan).

Caricaturas (parodia); sin escudos ni logos. Se despiden de su selección, no del fútbol.

Uso: python -m ytauto.b3d.video_leyendas SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_leyendas --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/157_adios_leyendas.yaml (tiempos medidos con Whisper; +0,15 s)."""
from __future__ import annotations

import math
import os
import sys
from types import SimpleNamespace

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

BLANCO = (244, 244, 248)
AMARILLO = (252, 214, 30)
ROJO = (200, 16, 46)
CELESTE = (120, 185, 235)
HINCHAS = (AMARILLO, ROJO, CELESTE, (245, 245, 250), (0, 120, 70))
ASIENTOS = ((40, 60, 120), (60, 84, 150), (30, 46, 96))
# x en pantalla: +x sale a la izquierda. De izquierda a derecha, en el orden de la voz.
SITIO = {"messi": 1.25, "cr7": 0.0, "ney": -1.25}
Y = -6.0

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import key, mat, sphere, srgb
    from .escenario import cesped, cielo, lineas
    from .famosos import CR7, MESSI, NEYMAR, rayas
    from .personaje import HEAD_C, HEAD_R, NECK_Z
    from .pulido import finalizar
    from .unpais_arreglos import _planos, _tramos
    from .video_iberia import _losa, _mat, brazalete, de_pie, numero, oro_m
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, _caja, _vacio

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes y utilería
def crack(k):
    if k == "messi":
        p = _alto(MESSI("messi"), 1.70)
        for lado in ("d", "p"):                     # dorsal azul marino: el celeste se pierde sobre las rayas
            bpy.data.objects[f"messi_num{lado}"].data.materials[0] = _mat("messi_dorsal", (20, 30, 70), 0.5, 0.2)
        return p
    return _alto(CR7("cr7"), 1.87) if k == "cr7" else _alto(NEYMAR("ney"), 1.75)


def _claves_color(entradas, m, f, col):
    """Cambia de golpe (en el corte) el color de esas entradas del material."""
    for e in entradas:
        e.keyframe_insert("default_value", frame=max(1, f - 1))
        e.default_value = (*srgb(*col), 1)
        e.keyframe_insert("default_value", frame=f)
    vt._constante(m.node_tree)


def sin_camiseta(p, f):
    """Desde el fotograma f (un corte) va con camiseta blanca lisa: la de su selección está en el césped."""
    bsdf = p.m_shirt.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    mezcla = [n for n in p.m_shirt.node_tree.nodes if n.type == "MIX"]
    _claves_color([n.inputs[s] for n in mezcla for s in ("A", "B")] if mezcla else [bsdf], p.m_shirt, f, BLANCO)
    _claves_color([p.m_trim.node_tree.nodes["Principled BSDF"].inputs["Base Color"]], p.m_trim, f, (210, 212, 220))
    for lado in ("d", "p"):
        o = bpy.data.objects[f"{p.n}_num{lado}"]
        if f > 1:
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f - 1)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=f)


SILUETA = [(-0.24, -0.34), (0.24, -0.34), (0.25, 0.08), (0.36, -0.01), (0.47, 0.13), (0.27, 0.35), (0.11, 0.37),
           (0.05, 0.31), (-0.05, 0.31), (-0.11, 0.37), (-0.27, 0.35), (-0.47, 0.13), (-0.36, -0.01), (-0.25, 0.08)]


def camiseta(k, loc, giro=0.0, s=1.0):
    """Camiseta de espaldas extendida en el césped, con el dorsal hacia la cámara."""
    col, num, tinta = {"messi": (BLANCO, "10", (22, 22, 30)), "cr7": (ROJO, "7", BLANCO),
                       "ney": (AMARILLO, "10", (0, 120, 60))}[k]
    root = _vacio(f"camiseta_{k}", loc)
    root.rotation_euler = (0, 0, math.pi + giro)
    root.scale = (s, s, s)
    m = _mat(f"tela_{k}", col, 0.55, 0.2)
    if k == "messi":
        rayas(SimpleNamespace(m_shirt=m), BLANCO, CELESTE, n=52)
    _losa(f"camiseta_{k}_tela", SILUETA, 0.0, 0.05, m, parent=root, bisel=0.022)
    borde = _mat(f"tela_{k}_borde", {"messi": CELESTE, "cr7": (0, 105, 62), "ney": (0, 120, 60)}[k], 0.55, 0.2)
    _losa(f"camiseta_{k}_bajo", [(-0.243, -0.345), (0.243, -0.345), (0.243, -0.31), (-0.243, -0.31)], 0.004, 0.052,
          borde, parent=root, bisel=0.01)
    t = numero(f"camiseta_{k}_num", num, (0, -0.02, 0.055), 0.36, _mat(f"tinta_{k}", tinta, 0.5, 0.2), parent=root)
    t.rotation_euler = (0, 0, 0)
    t.data.extrude, t.data.bevel_depth = 0.008, 0.003
    return root


def caer(o, f, loc, alto=1.1, giro=0.5):
    """La camiseta cae al césped en el fotograma f, con un botecito."""
    loc = Vector(loc)
    r = o.rotation_euler.copy()
    if f > 8:                                       # hasta el corte, bajo tierra
        key(o, 1, location=loc - Vector((0, 0, 9)), rotation_euler=(r.x + 0.5 * giro, r.y, r.z + giro))
        key(o, f - 8, location=loc - Vector((0, 0, 9)), rotation_euler=(r.x + 0.5 * giro, r.y, r.z + giro))
    for df, dz, dg in ((-7, alto, 1.0), (0, 0.0, 0.0), (3, 0.07, -0.08), (6, 0.0, 0.0)):
        key(o, f + df, location=loc + Vector((0, 0, dz)), rotation_euler=(r.x + 0.5 * giro * dg, r.y, r.z + giro * dg))


def lagrima(p, f0, f1, lado=1):
    """Una lágrima baja por la mejilla entre f0 y f1."""
    m = mat(p.n + "_lagrima", srgb(110, 195, 255), 0.05, coat=1.0, emit=0.35)
    c, R = HEAD_C, HEAD_R
    o = sphere(p.n + "_lagrima", (0, 0, 0), (0.032, 0.026, 0.046), m, None)
    o.parent = p.neck
    for i in range(7):
        u = i / 6
        z = -0.09 - 0.17 * u
        x = lado * (0.2 - 0.02 * u)
        y = -math.sqrt(max((R + 0.03) ** 2 - x * x - z * z, 1e-4))
        key(o, round(f0 + (f1 - f0) * u), location=Vector((c.x + x, c.y + y, c.z + z - NECK_Z)))
    return o


def contador(nombre, valores, f0, f1, loc, alto):
    """Número de oro que sube de golpe por `valores` entre f0 y f1 y se queda en el último.

    `loc` es un punto o una lista con un punto por valor."""
    locs = loc if isinstance(loc, list) else [loc] * len(valores)
    m = oro_m()
    paso = (f1 - f0) / max(1, len(valores) - 1)
    for i, v in enumerate(valores):
        o = numero(f"{nombre}{i}", str(v), locs[i], alto, m)
        fa = round(f0 + i * paso)
        if i == len(valores) - 1:
            aparecer(o, fa)
            continue
        fb = round(f0 + (i + 1) * paso)
        for f, h in ((1, True), (fa, False), (fb, True)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)


def despedida(p, f0, f1, lado="R", cada=5):
    """Saluda con la mano en alto."""
    sg = -1 if lado == "R" else 1
    k = 0
    for f in range(f0, f1 + cada, cada):
        key(p.sh[lado], f, rotation_euler=(-0.25, sg * (2.25 if k % 2 else 1.95), 0))
        key(p.el[lado], f, rotation_euler=(-0.35, sg * (0.3 if k % 2 else -0.1), 0))
        k += 1


def mano_pecho(p, f):
    p.pose(f, shoulders=((0.05, 0.12), (-0.75, 0.35)), elbows=(-0.2, -2.0))


def estadio(brazos=0.35, botes=(), tunel=False):
    cielo(sol_elev=14, sol_rot=128)                 # sol bajo: despedida al atardecer
    cesped()
    lineas()
    vt.publico(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))
    if tunel:
        luz = mat("tunel_luz", srgb(255, 246, 220), 0.4, emit=2.2)
        marco = _mat("tunel_marco", (26, 30, 48), 0.5, 0.3)
        _caja("tunel_fondo", (0, -16.4, 1.75), (4.6, 0.1, 3.5), luz)
        for sx in (-1, 1):
            _caja(f"tunel_lado{sx}", (sx * 2.6, -15.6, 2.0), (0.7, 2.2, 4.0), marco, bisel=0.08)
        _caja("tunel_dintel", (0, -15.6, 3.95), (5.9, 2.2, 0.9), marco, bisel=0.08)
        bpy.ops.object.light_add(type="AREA", location=(0, -14.3, 2.0))
        a = bpy.context.active_object
        a.name = "tunel_foco"
        a.data.shape, a.data.size, a.data.size_y = "RECTANGLE", 4.2, 3.2
        a.data.energy, a.data.color = 350, (1.0, 0.93, 0.78)
        a.rotation_euler = Vector((0, 1, -0.12)).to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Un primer plano por nombre; en «se despidieron», los tres de espaldas hacia la luz del túnel."""
    fc, f2 = F(2.0), F(3.25)
    cortes = {"messi": 1, "cr7": F(0.72), "ney": F(1.33)}
    for i, (k, x) in enumerate(SITIO.items()):
        p = crack(k)
        l = (x, Y, 0)
        de_pie(p, l, math.pi)
        p.expresion(1, "triste")
        p.cabeza(cortes[k], 0.0, 0.12)
        p.cabeza(cortes[k] + 10, 0.0, -0.02)
        p.mirar(1, 0.0, 0.0)
        p.reposo(fc - 1)
        key(p.root, fc - 1, location=Vector(l), rotation_euler=(0, 0, math.pi))
        z = 0.72 * i
        p.correr(fc, F(dur) + 2, (x, -8.2 - 0.1 * i, 0), (x * 0.8, -10.9 - 0.1 * i, 0), 0.0, pasos_s=1.7, amp=0.5)
        vida(p, 2.0, 7001 + i, skip=((z, z + 0.7),))
        if k != "cr7":
            lagrima(p, cortes[k] + 2, cortes[k] + 26, 1 if k == "messi" else -1)
    n = numero("anio", "2026", (0.0, -12.2, 4.3), 1.35, mat("anio_oro", srgb(255, 190, 20), 0.35, emit=0.12))
    aparecer(n, F(3.27))
    estadio(brazos=0.3, tunel=True)
    alto = {"messi": 1.80, "cr7": 1.98, "ney": 1.85}
    tomas, ks = [], list(SITIO)
    for i, k in enumerate(ks):
        fin = cortes[ks[i + 1]] if i < 2 else fc
        x, z, sx = SITIO[k], alto[k], (-1, 1, -1)[i]
        tomas.append((38, [(cortes[k], (x + 0.35 * sx, Y + 1.95, z - 0.08), (x, Y, z)),
                           (fin - 1, (x + 0.12 * sx, Y + 1.6, z - 0.03), (x, Y, z + 0.02))]))
    tomas.append((26, [(fc, (0.35, -3.7, 1.1), (0.0, -9.0, 1.5)), (f2 - 1, (0.1, -4.5, 1.15), (0.0, -10.0, 1.6))]))
    tomas.append((24, [(f2, (0.0, -5.3, 0.6), (0.0, -11.0, 2.3)), (F(dur), (0.0, -6.0, 0.65), (0.0, -11.0, 2.45))]))
    cm = _planos(sc, tomas)
    for i, f in enumerate((2, cortes["cr7"] + 1, cortes["ney"] + 1, F(3.27))):
        temblor(cm, f, 5, 0.02, 11 + i)


def _solo(sc, k, t_corte, semilla):
    """El crack con su camiseta; desde t_corte, de blanco detrás de la camiseta que ha dejado en el césped."""
    fc = F(t_corte)
    p = crack(k)
    de_pie(p, (0, Y, 0), math.pi)
    p.expresion(1, "triste")
    mano_pecho(p, F(0.35))
    sin_camiseta(p, fc)
    key(p.root, fc - 1, location=Vector((0, Y, 0)), rotation_euler=(0, 0, math.pi))
    key(p.root, fc, location=Vector((0, Y - 0.35, 0)), rotation_euler=(0, 0, math.pi))
    mano_pecho(p, fc - 1)
    p.reposo(fc)
    p.expresion(fc + 4, "triste")
    p.cabeza(1, 0.0, 0.0)
    p.cabeza(fc - 1, 0.0, 0.05)
    p.cabeza(fc, 0.0, 0.3)
    c = camiseta(k, (0.0, -4.75, 0.06), 0.12, 1.15)
    caer(c, fc + 7, (0.0, -4.75, 0.06))
    return p, c, fc


def s_neymar(sc, dur):
    p, c, fc = _solo(sc, "ney", 1.2, 7101)
    p.expresion(F(1.55), "triste")
    p.cabeza(F(1.55), 0.0, 0.25)
    p.cabeza(F(1.75), 0.0, 0.0)
    p.expresion(F(1.7), "feliz")
    despedida(p, F(1.95), F(dur))
    n = numero("uno", "Nº1", (0.0, Y - 0.2, 2.95), 0.75, oro_m())
    aparecer(n, F(1.61))
    vida(p, dur, 7102)
    estadio(brazos=0.4, botes=[(1.6, 99, 0.12)])
    cm = _planos(sc, [(34, [(1, (0.5, -3.3, 1.35), (0.0, Y, 1.45)), (fc - 1, (0.2, -3.6, 1.4), (0.0, Y, 1.5))]),
                      (24, [(fc, (-0.35, -2.5, 1.35), (0.0, -5.6, 1.3)), (F(dur), (0.1, -2.1, 1.3), (0.0, -5.6, 1.5))])])
    temblor(cm, fc + 5, 5, 0.025, 21)
    temblor(cm, F(1.61), 5, 0.02, 22)


def s_cristiano(sc, dur):
    p, c, fc = _solo(sc, "cr7", 2.95, 7201)
    contador("goles", (15, 46, 82, 110, 135, 146), F(1.75), F(2.75), (0.0, Y - 0.2, 3.1), 0.8)
    b = brazalete("brazalete", (0.0, -4.2, 0.2), 0.8)
    key(b, 1, location=Vector((0.0, -4.2, -5.0)))
    key(b, fc + 7, location=Vector((0.0, -4.2, -5.0)))
    key(b, fc + 8, location=Vector((0.42, -4.3, 1.4)), rotation_euler=(0.9, 0.3, 0))
    key(b, fc + 16, location=Vector((0.42, -4.3, 0.12)), rotation_euler=(0.0, 0.0, 0.25))
    key(b, fc + 19, location=Vector((0.42, -4.3, 0.2)), rotation_euler=(0.1, 0.0, 0.3))
    key(b, fc + 22, location=Vector((0.42, -4.3, 0.12)), rotation_euler=(0.0, 0.0, 0.3))
    p.expresion(F(3.85) - 1, "triste")
    p.cabeza(F(3.85), 0.0, -0.05)
    p.expresion(F(3.85), "feliz")
    despedida(p, F(3.95), F(dur))
    vida(p, dur, 7202)
    estadio(brazos=0.45, botes=[(3.85, 99, 0.14)])
    f1, f3 = F(1.6), F(3.85)
    cm = _planos(sc, [(34, [(1, (-0.5, -3.1, 1.45), (0.0, Y, 1.6)), (f1 - 1, (-0.2, -3.4, 1.5), (0.0, Y, 1.65))]),
                      (26, [(f1, (0.5, -2.2, 1.1), (0.0, Y, 1.85)), (fc - 1, (0.2, -1.95, 1.15), (0.0, Y, 1.9))]),
                      (28, [(fc, (0.35, -3.0, 1.35), (0.08, -4.75, 0.12)), (f3 - 1, (0.25, -3.15, 1.15), (0.1, -4.75, 0.12))]),
                      (24, [(f3, (-0.4, -2.0, 1.15), (0.0, -5.7, 1.5)), (F(dur), (-0.1, -1.8, 1.15), (0.0, -5.7, 1.6))])])
    temblor(cm, F(2.75), 5, 0.025, 31)
    temblor(cm, f3 + 1, 5, 0.025, 32)


def s_messi(sc, dur):
    p, c, fc = _solo(sc, "messi", 2.62, 7301)
    lagrima(p, F(0.3), F(1.25), 1)
    contador("goles", (12, 40, 71, 98, 115, 126), F(1.33), F(2.3), (0.0, Y - 0.2, 2.9), 0.8)
    co = copa_mundo("copa", (0.62, -4.8, 0.02), 1.25)
    aparecer(co, F(2.95), 1.25)
    p.expresion(F(2.92), "triste")
    p.cabeza(F(2.92), 0.0, 0.2)
    p.cabeza(F(3.1), -0.4, 0.12)
    p.expresion(F(3.05), "feliz")
    vida(p, dur, 7302)
    confeti_desde((0, -5.6, 0), 2.2, 4.0, 110, F(2.99), F(dur) + 24, 341)
    estadio(brazos=0.45, botes=[(2.95, 99, 0.16)])
    f1 = F(1.28)
    cm = _planos(sc, [(38, [(1, (0.35, -3.6, 1.62), (0.0, Y, 1.7)), (f1 - 1, (0.12, -4.0, 1.68), (0.0, Y, 1.75))]),
                      (26, [(f1, (-0.5, -2.4, 1.1), (0.0, Y, 1.7)), (fc - 1, (-0.2, -2.1, 1.15), (0.0, Y, 1.75))]),
                      (24, [(fc, (0.3, -2.3, 1.25), (0.15, -5.5, 1.3)), (F(dur), (0.1, -2.0, 1.2), (0.15, -5.5, 1.35))])])
    temblor(cm, F(2.3), 5, 0.025, 41)
    temblor(cm, F(2.99), 5, 0.025, 42)


def s_juntos(sc, dur):
    """Las tres camisetas desde arriba; en «ya no», se apagan los focos y solo queda la luz del túnel y un foco."""
    fc = F(1.1)
    for i, (k, x) in enumerate(SITIO.items()):
        camiseta(k, (x * 0.74, -5.2 - (0.14 if k == "cr7" else 0.0), 0.06), (-0.14, 0.05, 0.16)[i], 0.92)
        p = crack(k)
        sin_camiseta(p, 1)
        p.correr(1, F(dur) + 2, (x, -8.0, 0), (x * 0.85, -11.0, 0), 0.0, pasos_s=1.6, amp=0.45)
    estadio(brazos=0.25, tunel=True)
    bpy.ops.object.light_add(type="SPOT", location=(0, -4.6, 6.0))
    s = bpy.context.active_object
    s.name = "foco_camisetas"
    s.data.spot_size, s.data.spot_blend, s.data.shadow_soft_size = math.radians(42), 0.35, 0.25
    s.data.color = (1.0, 0.94, 0.82)
    s.rotation_euler = Vector((0, -0.6, -6.0)).to_track_quat("-Z", "Y").to_euler()
    s["foco"] = True
    s.data.energy = 0
    cm = _planos(sc, [(26, [(1, (0.0, -4.4, 3.6), (0.0, -5.2, 0.0)), (fc - 1, (0.0, -4.2, 4.2), (0.0, -5.2, 0.0))]),
                      (24, [(fc, (0.35, -1.9, 1.5), (0.0, -7.0, 0.85)), (F(dur), (0.0, -1.7, 1.75), (0.0, -7.0, 1.0))])])
    temblor(cm, F(1.45), 5, 0.02, 51)


def apagar(sc, f):
    """Después de finalizar() (que fija las luces): en el fotograma f se apagan sol, cielo, relleno y focos."""
    for o in list(bpy.data.objects):
        if o.type != "LIGHT" or o.name == "tunel_foco":
            continue
        e = o.data.energy
        o.data.keyframe_insert("energy", frame=f - 1)
        o.data.energy = 900 if o.get("foco") else e * (0.16 if o.name == "vinilo_clave" else 0.03)
        o.data.keyframe_insert("energy", frame=f + 2)
    entradas = [sc.world.node_tree.nodes["Background"].inputs[1]]
    foco = bpy.data.materials.get("foco")
    if foco is not None:
        entradas.append(foco.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"])
    for e in entradas:
        e.keyframe_insert("default_value", frame=f - 1)
        e.default_value *= 0.06
        e.keyframe_insert("default_value", frame=f + 2)


def s_cierre(sc, dur):
    """Los tres, de espaldas con su camiseta, se giran a la vez y saludan."""
    fg = F(0.3)
    for i, (k, x) in enumerate(SITIO.items()):
        p = crack(k)
        l = Vector((x, Y, 0))
        de_pie(p, l, 0.0)
        key(p.root, fg, location=l, rotation_euler=(0, 0, 0.0))
        key(p.root, fg + 5, location=l + Vector((0, 0, 0.1)), rotation_euler=(0, 0, math.pi * 0.55))
        key(p.root, fg + 10, location=l, rotation_euler=(0, 0, math.pi))
        p.expresion(1, "triste")
        p.expresion(fg + 7, "feliz")
        p.reposo(fg + 4)
        despedida(p, fg + 11, F(dur) + 4, "L" if k == "messi" else "R", 5 + i % 2)
        vida(p, dur, 7501 + i)
    confeti_desde((0, -6.4, 0), 2.8, 4.2, 140, F(0.7), F(dur) + 24, 351)
    estadio(brazos=0.55, botes=[(0.6, 99, 0.16)])
    cm = _planos(sc, [(24, [(1, (0.0, -1.3, 1.2), (0.0, Y, 1.35)), (fg + 8, (0.0, -0.8, 1.3), (0.0, Y, 1.4)),
                            (F(dur), (0.0, -1.55, 1.35), (0.0, Y, 1.5))])])
    temblor(cm, fg + 10, 5, 0.025, 61)


ESCENAS = {"gancho": s_gancho, "neymar": s_neymar, "cristiano": s_cristiano, "messi": s_messi, "juntos": s_juntos,
           "cierre": s_cierre}
TOMAS = {"neymar": [(0.35, 1.20, "corto", "ney")], "juntos": []}                                                    # de espaldas: un primer plano sería una nuca
ROTULOS = {
    "gancho": [("MESSI", "blanco", 0.1, 0.6), ("CRISTIANO", "blanco", 0.75, 1.17), ("NEYMAR", "blanco", 1.31, 1.84),
               ("¡EL MISMO AÑO!", "amarillo", 3.2, None)],
    "neymar": [("ADIÓS, BRASIL", "blanco", 0.2, 1.15), ("MÁXIMO GOLEADOR", "amarillo", 1.6, None)],
    "cristiano": [("ADIÓS, PORTUGAL", "blanco", 0.2, 1.55), ("146 GOLES", "amarillo", 2.2, 3.8),
                  ("RÉCORD MUNDIAL", "amarillo", 3.88, None)],
    "messi": [("ADIÓS, ARGENTINA", "blanco", 0.2, 1.25), ("126 GOLES", "amarillo", 1.7, 2.6),
              ("Y UN MUNDIAL", "amarillo", 2.8, None)],
    "juntos": [("NUNCA MÁS", "blanco", 1.45, None)],
    "cierre": [("¿A CUÁL?", "amarillo", 0.15, None)],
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
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (540, 960)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False)
    if name == "juntos":
        apagar(sc, F(1.45))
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
