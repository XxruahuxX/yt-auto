"""«Con doce años, Cristiano pedía las hamburguesas que sobraban»: la historia de la hamburguesería de Lisboa.

Escenas: gancho (la calle de noche), madre (solo en el bordillo), regalo (la última hamburguesa), hoy (mil millones), cena (la mesa
puesta para ellas) y cierre (el adulto con el niño, en la misma calle: enlaza con el gancho).

Fuentes: Observador (18-sep-2019), Diário de Notícias (19-sep-2019) y Bloomberg (oct-2025). No se afirma que la cena llegara a hacerse.

Caricaturas (parodia); sin escudos ni logos, y la hamburguesería es inventada.

Uso: python -m ytauto.b3d.video_hamburguesa SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_hamburguesa --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/185_cristiano_hamburguesas.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(doce=0.29, cristiano=1.09, pedia=1.57, hamburguesas=2.01, sobraban=2.63),
    "madre": dict(lisboa=0.45, mil=1.19, kilometros=1.53, madre=2.25),
    "regalo": dict(empleadas=0.55, daban=1.27, gratis=1.51),
    "hoy": dict(hoy=0.15, mil=0.95, millones=1.27),
    "cena": dict(veinte=0.55, despues=0.97, busco=1.83, invitarlas=2.31, cenar=2.89),
    "cierre": dict(mandaselo=0.15, ayudo=1.01, nada=2.03),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, limb, mat, pivot, sphere, srgb
    from .famosos import CR7, traje
    from .hotel import _area, _mundo
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_hermanos import mama
    from .video_iberia import _mat, de_pie, placa
    from .video_padre import BALDAS, casa
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro
    from .video_vecinos import _nino

OUT = "/tmp"
TOMAS = {"madre": [(0.70, 1.62, "corto", "nino")],                         # al nombrar a la madre se tiene que ver la nube
         "regalo": [(1.35, 9.0, "punch", "nino")],                         # primero se ve quién se la da
         "hoy": [(0.0, 0.85, "corto", "cr7")]}                             # y luego, de lejos, los lingotes que caen
YF = -8.4                                # fachada
XV = -0.55                               # centro de la ventanilla
ZM = 1.08                                # mostrador


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes
def nino():
    """Cristiano a los doce: camiseta verde lisa, pelo rizado y mochila."""
    p = Personaje("nino", kit=(22, 140, 84), num="", pelo="rizos", pelo_col=(30, 20, 14), piel=(222, 172, 134), ojos=(56, 38, 24), pantalon=(30, 32, 40),
                  medias=(245, 245, 250), ribete=(250, 250, 252)).build()
    m = _mat("moch", (70, 90, 150), 0.8, 0.0)
    sphere("moch_c", (0, 0.31, 1.12), (0.25, 0.16, 0.31), m, p.torso, seg=28, rings=18)
    for s in (-1, 1):
        limb(f"moch_t{s}", (0.17 * s, -0.235, 1.3), (0.19 * s, -0.235, 0.98), 0.03, m, p.torso)
        limb(f"moch_u{s}", (0.17 * s, -0.235, 1.3), (0.16 * s, 0.1, 1.52), 0.03, m, p.torso)
    return _nino(p, 1.32)


def cristiano():
    p = CR7("cr7")
    p.m_shirt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(34, 42, 76)[:3], 1)
    p.m_shorts.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(34, 42, 76)[:3], 1)
    traje(p, corbata=(150, 24, 44))
    return _alto(p, 1.87)


def empleada():
    p = Personaje("empleada", kit=(240, 150, 60), num="", pelo="coleta", pelo_col=(96, 58, 34), piel=(240, 198, 168), ojos=(80, 100, 60), pantalon=(60, 50, 60),
                  medias=(60, 50, 60), ribete=(250, 244, 230)).build()
    b = _mat("gorro_e", (240, 150, 60), 0.8, 0.0)
    sphere("gorro_c", (0, 0.03, HEAD_C.z + HEAD_R - 0.05), (0.34, 0.33, 0.14), b, p.neck, seg=32, rings=16)
    sphere("gorro_v", (0, -0.36, HEAD_C.z + HEAD_R - 0.13), (0.25, 0.17, 0.022), b, p.neck, seg=28, rings=12)
    cube("placa_e", (0.13, -0.275, 1.2), (0.06, 0.012, 0.025), _mat("placa_e", (250, 250, 252), 0.4, 0.3), p.torso, bevel=0.008)
    return _alto(p, 1.68)


# ------------------------------------------------------------------ atrezo y decorados
def hamburguesa(n, loc=(0, 0, 0), s=1.0):
    g = pivot(n, (0, 0, 0))
    pan, car, que, lec, ses = (_mat("pan_h", (222, 150, 74), 0.45, 0.3), _mat("carne_h", (104, 56, 36), 0.7, 0.1), _mat("queso_h", (255, 200, 50), 0.4, 0.3), _mat("lechuga_h", (110, 190, 70), 0.6, 0.1),
                               _mat("sesamo", (252, 238, 206), 0.5, 0.1))
    _cilindro(n + "_b", (0, 0, 0.0), (0, 0, 0.05), 0.15, pan, g, verts=36)
    for i in range(12):
        a = i * math.pi / 6
        sphere(f"{n}_l{i}", (0.145 * math.cos(a), 0.145 * math.sin(a), 0.062 + 0.008 * (i % 2)), (0.045, 0.045, 0.014), lec, g, seg=12, rings=8)
    _cilindro(n + "_c", (0, 0, 0.065), (0, 0, 0.11), 0.158, car, g, verts=36)
    cube(n + "_q", (0, 0, 0.115), (0.125, 0.125, 0.006), que, g, bevel=0.004).rotation_euler = (0, 0, 0.6)
    sphere(n + "_t", (0, 0, 0.125), (0.155, 0.155, 0.105), pan, g, seg=36, rings=20)
    rng = random.Random(4)
    for i in range(16):
        a, e = rng.uniform(0, 6.28), rng.uniform(0.5, 1.4)
        o = sphere(f"{n}_s{i}", (0.155 * math.cos(e) * math.cos(a), 0.155 * math.cos(e) * math.sin(a), 0.125 + 0.106 * math.sin(e)), (0.011, 0.007, 0.006), ses, g, seg=8, rings=6)
        o.rotation_euler = (0, 0, a)
    g.location, g.scale = loc, (s,) * 3
    return g


def _palmas(sc, p, f):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    return [bpy.data.objects[f"{p.n}_mano{k}"].matrix_world.translation.copy() for k in "LR"]


def sujeta(sc, p, f, s, x=-1.0, codo=-1.0, **kw):
    """Brazos al frente con las palmas pegadas a los lados de una hamburguesa de escala s."""
    p.pose(f, shoulders=((x, 0), (x, 0)), elbows=(codo, codo), **kw)
    hueco = 2 * (0.158 * s + 0.045 * p.root.scale.x)
    a, b = 0.0, 0.7
    for _ in range(7):
        g = (a + b) / 2
        key(p.sh["L"], f, rotation_euler=(x, 0, g))
        key(p.sh["R"], f, rotation_euler=(x, 0, -g))
        i, d = _palmas(sc, p, f)
        a, b = (g, b) if (i - d).length > hueco else (a, g)


def lleva(sc, h, p, f0, f1, s):
    """La hamburguesa va entre las dos palmas, fotograma a fotograma (tras poner todas las poses)."""
    for f in range(f0, f1 + 1, 2):
        i, d = _palmas(sc, p, f)
        key(h, f, location=(i + d) / 2 + Vector((0, 0, -0.10 * s)))


def en_manos(g, p, lado="R"):
    g.parent = p.el[lado]
    g.location = (0.0, -0.12, -0.42)
    g.rotation_euler = (math.pi / 2, 0, 0)


def calle():
    """Calle de noche con la hamburguesería encendida: toldo, ventanilla y una hamburguesa gigante en el tejado."""
    _mundo("noche_c", (58, 78, 150), 0.3)
    cube("c_suelo", (0, -5, -0.05), (8, 7, 0.05), _mat("acera_n", (120, 124, 140), 0.55, 0.25))
    for i in range(14):
        cube(f"c_j{i}", (-5.2 + 0.8 * i, -5, 0.001), (0.012, 7, 0.002), _mat("junta_n", (84, 88, 104), 0.8, 0.0))
        cube(f"c_k{i}", (0, -9 + 0.8 * i, 0.001), (8, 0.012, 0.002), _mat("junta_n", (84, 88, 104), 0.8, 0.0))
    par, mar_ = _mat("pared_h", (236, 206, 160), 0.8, 0.0), _mat("marco_h", (120, 62, 40), 0.6, 0.2)
    a, b, z1 = XV - 0.95, XV + 0.95, 2.55                 # hueco de la ventanilla
    cube("f_izq", ((b + 3.2) / 2, YF, 1.7), ((3.2 - b) / 2, 0.12, 1.7), par)
    cube("f_der", ((a - 3.2) / 2, YF, 1.7), ((3.2 + a) / 2, 0.12, 1.7), par)
    cube("f_baja", (XV, YF, ZM / 2), (0.95, 0.12, ZM / 2), par)
    cube("f_alta", (XV, YF, (z1 + 3.4) / 2), (0.95, 0.12, (3.4 - z1) / 2), par)
    cube("f_mostr", (XV, YF + 0.16, ZM), (1.05, 0.3, 0.04), mar_, bevel=0.02)
    for x in (a, b):
        cube(f"f_m{x}", (x, YF + 0.06, (ZM + z1) / 2), (0.05, 0.12, (z1 - ZM) / 2), mar_, bevel=0.01)
    cube("f_techo", (0, YF - 0.6, 3.45), (3.3, 0.95, 0.07), mar_, bevel=0.02)
    cube("f_dentro", (XV, YF - 1.7, 1.9), (1.6, 0.03, 1.5), mat("dentro", srgb(255, 224, 160), 0.6, emit=0.9))
    for i in range(3):
        cube(f"f_menu{i}", (XV - 0.62 + 0.62 * i, YF - 1.62, 2.45), (0.26, 0.02, 0.2), _mat("menu", (70, 44, 34), 0.6, 0.1), bevel=0.01)
    for i in range(10):                                   # toldo a rayas
        o = cube(f"toldo{i}", (XV - 1.08 + 0.24 * i, YF + 0.42, 2.68), (0.12, 0.42, 0.02), _mat(f"toldo_{i % 2}", ((40, 140, 110), (252, 246, 232))[i % 2], 0.8, 0.0))
        o.rotation_euler = (-0.42, 0, 0)
        sphere(f"toldo_f{i}", (XV - 1.08 + 0.24 * i, YF + 0.8, 2.5), (0.12, 0.02, 0.09), _mat(f"toldo_{i % 2}", ((40, 140, 110), (252, 246, 232))[i % 2], 0.8, 0.0), None, seg=16, rings=10)
    hamburguesa("letrero", (XV, YF - 0.25, 3.5), 4.2)
    # farola y ventanas lejanas
    fo = _mat("farola_m", (40, 44, 56), 0.5, 0.3)
    limb("farola", (1.75, -7.4, 0), (1.75, -7.4, 3.6), 0.05, fo, None)
    limb("farola_b", (1.75, -7.4, 3.6), (1.25, -7.1, 3.85), 0.04, fo, None)
    sphere("farola_l", (1.2, -7.05, 3.76), (0.17, 0.17, 0.1), mat("farola_luz", srgb(255, 226, 150), 0.3, emit=12.0), None)
    rng = random.Random(9)
    for i in range(26):
        sphere(f"estrella{i}", (rng.uniform(-9, 9), -20, rng.uniform(5.2, 12)), (0.035,) * 3, mat("estrella", (1, 1, 1), 0.3, emit=4.0), None, seg=8, rings=6)
    for q, e, r in (((1.15, -6.7, 3.5), 150, 0.25), ((XV, YF - 0.7, 2.7), 60, 0.3), ((XV, YF + 0.9, 2.3), 26, 0.25)):
        bpy.ops.object.light_add(type="POINT", location=q)
        L = bpy.context.active_object
        L.data.energy, L.data.color, L.data.shadow_soft_size = e, (1.0, 0.8, 0.5), r
    _area((-1.6, -1.6, 3.4), 85, 2.4, (0.66, 0.76, 1.0), rot=(math.radians(62), 0, math.pi + 0.3))


def salon_oro():
    """El salón de la casa, con sus cinco balones dorados en la balda de arriba."""
    casa(dorados=True)
    o, ne = _mat("balon_o", (250, 190, 50), 0.2, 0.8), _mat("peana", (40, 34, 34), 0.4, 0.4)
    for k, z in ((1, BALDAS[1]),):
        for i in range(5):
            x = 0.92 - 0.46 * i
            cube(f"peana{k}{i}", (x, -8.5, z + 0.065), (0.07, 0.07, 0.03), ne, bevel=0.01)
            sphere(f"balon_o{k}{i}", (x, -8.5, z + 0.21), (0.125,) * 3, o, None, seg=24, rings=16)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """El niño, delante, mira de reojo la ventanilla y se sujeta la barriga; la empleada deja las que han sobrado."""
    t = T["gancho"]
    n = F(dur)
    k, e = nino(), empleada()
    fs = F(t["pedia"])
    k.place((0.62, -6.35, 0), math.pi - 0.1, 1)
    k.expresion(1, "triste")
    k.expresion(n + 2, "triste")
    k.cabeza(1, 0.0, 0.05)
    k.cabeza(F(t["cristiano"]), 0.0, 0.0)
    k.cabeza(fs + 4, 0.75, -0.12)                         # mira hacia la ventanilla
    k.cabeza(n - 10, 0.75, -0.12)
    k.cabeza(n - 3, 0.1, 0.0)
    for i, f in enumerate(range(1, n + 6, 5)):            # le suenan las tripas
        g = 0.05 * (-1) ** i
        k.pose(f, shoulders=((-0.42, -0.42 + g), (-0.42, 0.42 + g)), elbows=(-1.35, -1.35), lean=0.08 + 0.03 * (i % 2))
    de_pie(e, (XV, YF - 0.62, 0), math.pi)
    e.expresion(1, "feliz")
    e.cabeza(1, 0.15, 0.2)
    ff = F(t["hamburguesas"])
    for i in range(3):
        h = hamburguesa(f"h{i}", (XV + 0.5 - 0.4 * i, YF + 0.2, ZM + 0.04), 1.1)
        fa = ff + 4 * i
        q = h.location.copy()
        for f, z, s in ((1, 0.5, 0.001), (fa - 1, 0.5, 0.001), (fa + 2, 0.12, 1.15), (fa + 4, 0.0, 1.1)):
            key(h, f, location=q + Vector((0, 0, z)), scale=(s,) * 3)
    for i, f in enumerate(range(1, n + 6, 6)):
        e.pose(f, shoulders=((-0.75 - 0.15 * (i % 2), 0.1), (-0.75 - 0.15 * ((i + 1) % 2), -0.1)), elbows=(-0.8, -0.8), lean=0.1)
    calle()
    _planos(sc, [(28, [(1, (0.25, -2.6, 1.5), (0.12, -6.8, 1.45)), (n, (0.1, -3.2, 1.45), (0.12, -6.8, 1.4))])])


def s_madre(sc, dur):
    """Sentado en el bordillo con el balón entre los pies; en la nube de lo que piensa, su madre le saluda."""
    t = T["madre"]
    n = F(dur)
    k, m = nino(), mama()
    s = k.root.scale.x
    cube("bordillo", (0.4, -6.75, 0.13), (1.6, 0.24, 0.13), _mat("bordillo", (150, 154, 168), 0.7, 0.1), bevel=0.02)
    k.place((0.5, -6.7, 0.26 + 0.09 - 0.62 * s), math.pi - 0.1, 1)
    for i, f in enumerate((1, n // 2, n + 2)):
        k.pose(f, hips=(-1.75, -1.75), knees=(1.55, 1.55), shoulders=((-0.85, -0.25), (-0.85, 0.25)), elbows=(-1.3, -1.3), lean=0.12 + 0.03 * i)
    k.expresion(1, "triste")
    k.cabeza(1, 0.0, 0.3)
    k.cabeza(F(t["lisboa"]), 0.0, 0.25)
    fm = F(t["madre"]) - 8
    k.cabeza(fm + 3, 0.5, -0.3)
    k.expresion(fm + 2, "triste")
    k.expresion(fm + 8, "feliz")
    from .escenario import balon
    b = balon((0, 0, 0), 0.15)
    b.location = (0.05, -6.1, 0.15)
    # nube con su madre
    c = Vector((-0.62, -7.3, 2.72))
    bl = mat("nube", srgb(236, 242, 255), 0.9, emit=0.35)
    g = pivot("nube", (0, 0, 0))
    for i in range(10):
        a = i * math.pi / 5
        sphere(f"nube{i}", (0.66 * math.cos(a), -0.12, 0.5 * math.sin(a)), (0.3, 0.1, 0.27), bl, g, seg=24, rings=16)
    sphere("nube_c", (0, -0.12, 0), (0.8, 0.09, 0.62), bl, g, seg=32, rings=20)
    for f, e in ((1, 0.001), (fm - 1, 0.001), (fm + 4, 1.1), (fm + 7, 1.0)):
        key(g, f, location=c, scale=(e,) * 3)
    for i, (x, z, r) in enumerate(((0.14, 1.95, 0.05), (-0.02, 2.08, 0.08))):
        o = sphere(f"nube_p{i}", (0, 0, 0), (r,) * 3, bl, None, seg=16, rings=10)
        for f, e in ((1, 0.001), (fm - 5 + 2 * i, 0.001), (fm - 2 + 2 * i, r)):
            key(o, f, location=Vector((x, -7.0, z)), scale=(e,) * 3)
    e0 = m.root.scale.copy() * 0.52
    for f, e in ((1, 0.001), (fm + 1, 0.001), (fm + 6, 1.0)):
        key(m.root, f, scale=e0 * e, location=c + Vector((0.0, 0.05, -0.95 * 1.0)), rotation_euler=(0, 0, math.pi))
    m.expresion(1, "feliz")
    for i, f in enumerate(range(fm, n + 8, 5)):
        m.pose(f, shoulders=((0.1, 0.2), (-0.3, -2.25 - 0.35 * (i % 2))), elbows=(-0.3, -0.5))
    for nm in ("L", "R"):                                 # solo se ve el busto: las piernas quedarían colgando de la nube
        for o in [m.hip[nm]] + list(m.hip[nm].children_recursive):
            o.hide_render = True
    calle()
    _planos(sc, [(28, [(1, (0.35, -3.1, 1.25), (0.3, -6.8, 1.1)), (fm, (0.25, -3.0, 1.35), (0.15, -6.8, 1.3)), (n, (0.0, -2.5, 1.5), (-0.03, -6.9, 1.6))])])


def s_regalo(sc, dur):
    """La empleada se asoma y le pone la hamburguesa en las manos; él se la acerca y sonríe."""
    t = T["regalo"]
    n = F(dur)
    fd = F(t["daban"]) + 2                                # la coge
    k, e = nino(), empleada()
    xk = XV + 1.05
    k.place((xk, YF + 0.95, 0), -0.36 * math.pi, 1)
    k.expresion(1, "sorpresa")
    k.expresion(fd, "sorpresa")
    k.cabeza(1, -0.35, -0.2)
    k.pose(1, shoulders=((-0.9, 0.1), (-0.9, -0.1)), elbows=(-0.7, -0.7))
    k.pose(fd - 6, shoulders=((-1.35, -0.05), (-1.35, 0.05)), elbows=(-0.35, -0.35), lean=0.1)
    k.pose(fd, shoulders=((-1.4, -0.12), (-1.4, 0.12)), elbows=(-0.3, -0.3), lean=0.12)
    k.place((xk, YF + 0.95, 0), -0.36 * math.pi, fd + 2)
    k.place((xk - 0.05, YF + 1.25, 0), -math.pi + 0.25, fd + 11)      # se vuelve a cámara con ella
    sujeta(sc, k, fd + 10, 1.25, -1.0, -1.0)
    sujeta(sc, k, n + 2, 1.25, -1.05, -1.1)
    k.expresion(fd + 6, "feliz")
    k.cabeza(fd + 4, 0.0, 0.0)
    k.cabeza(fd + 12, 0.0, 0.12)
    de_pie(e, (XV - 0.12, YF - 0.5, 0), math.pi)
    e.expresion(1, "feliz")
    e.cabeza(1, 0.3, 0.3)
    sujeta(sc, e, 1, 1.25, -1.25, -1.0, lean=0.05)                    # la da con las dos manos, por encima del mostrador
    sujeta(sc, e, fd - 6, 1.25, -1.55, -0.6, lean=0.2)
    sujeta(sc, e, fd, 1.25, -1.75, -0.35, lean=0.3)
    e.pose(fd + 9, shoulders=((-0.5, 0.2), (-0.5, -0.2)), elbows=(-1.6, -1.6), lean=0.12)
    h = hamburguesa("dada", s=1.25)
    lleva(sc, h, e, 1, fd, 1.25)
    a = h.location.copy()
    c = sum(_palmas(sc, k, fd + 5), Vector()) / 2 + Vector((0, 0, -0.125))
    for f, u in ((fd, 0.0), (fd + 1, 0.12), (fd + 3, 0.62), (fd + 5, 1.0)):
        key(h, f, location=a.lerp(c, u))
    lleva(sc, h, k, fd + 5, n + 2, 1.25)
    calle()
    _planos(sc, [(28, [(1, (-0.35, -4.1, 1.75), (XV + 0.5, YF, 1.5)), (fd, (-0.2, -4.1, 1.7), (XV + 0.52, YF, 1.5)), (n, (0.2, -3.6, 1.6), (XV + 0.62, YF + 0.6, 1.42))])])


def s_hoy(sc, dur):
    """El mismo gesto, ya adulto: de traje, rodeado de oro, mirando una hamburguesa."""
    t = T["hoy"]
    n = F(dur)
    c = cristiano()
    de_pie(c, (0.1, -6.6, 0), math.pi)
    sujeta(sc, c, 1, 1.25, -1.0, -1.0)
    sujeta(sc, c, n + 2, 1.25, -1.05, -1.1)
    c.expresion(1, "feliz")
    c.cabeza(1, 0.0, 0.3)
    c.cabeza(F(t["millones"]), 0.0, 0.25)
    c.cabeza(F(t["millones"]) + 7, 0.0, 0.0)
    h = hamburguesa("dada", s=1.25)
    lleva(sc, h, c, 1, n + 2, 1.25)
    oro = _mat("lingote", (250, 190, 50), 0.22, 0.8)
    rng = random.Random(6)
    fm = F(t["mil"]) - 2
    for lado in (-1, 1):                                  # montones de lingotes que caen a los lados
        i = 0
        for fila, m in enumerate((4, 3, 2, 1)):
            for j in range(m):
                x = lado * 0.98 + (j - (m - 1) / 2) * 0.27
                z = 0.07 + 0.145 * fila
                o = cube(f"ling{lado}{i}", (0, 0, 0), (0.12, 0.2, 0.065), oro, bevel=0.02)
                f0 = fm + i * 1 + rng.randrange(2)
                for f, dz in ((1, 5.0), (f0, 5.0), (f0 + 6, 0.0), (f0 + 8, 0.06), (f0 + 10, 0.0)):
                    key(o, f, location=Vector((x, -6.35, z + dz)), rotation_euler=(0, 0, 0.08 * (-1) ** j))
                i += 1
    salon_oro()
    _planos(sc, [(28, [(1, (0.1, -3.5, 1.75), (0.05, -6.8, 1.6)), (n, (0.0, -2.75, 1.65), (0.03, -6.8, 1.42))])])


def s_cena(sc, dur):
    """Mesa puesta, velas y tres sitios reservados con una hamburguesa cada uno. Cristiano espera y mira la hora."""
    t = T["cena"]
    n = F(dur)
    c = cristiano()
    yt, top = -6.35, 0.86
    te, ri = _mat("mantel_b", (222, 210, 194), 0.9, 0.0), _mat("mantel_o", (206, 160, 70), 0.5, 0.4)
    cube("mesa_t", (0, yt, top - 0.03), (1.35, 0.46, 0.03), te, bevel=0.02)
    cube("mesa_f", (0, yt + 0.45, top / 2), (1.35, 0.012, top / 2 - 0.02), te)
    cube("mesa_r", (0, yt + 0.465, top - 0.12), (1.35, 0.006, 0.02), ri)
    c.place((0.0, yt - 0.72, -0.28), math.pi, 1)
    c.expresion(1, "feliz")
    sen = dict(hips=(-1.4, -1.4), knees=(1.4, 1.4))
    c.pose(1, shoulders=((-0.62, 0.05), (-0.62, -0.05)), elbows=(-1.0, -1.0), lean=0.05, **sen)
    fb, fi = F(t["busco"]), F(t["invitarlas"])
    c.pose(fb - 3, shoulders=((-0.62, 0.05), (-0.62, -0.05)), elbows=(-1.0, -1.0), lean=0.05, **sen)
    c.pose(fb + 3, shoulders=((-0.95, -0.35), (-0.62, -0.05)), elbows=(-1.5, -1.0), lean=0.05, **sen)      # mira el reloj
    c.cabeza(1, 0.0, 0.05)
    c.cabeza(fb - 3, 0.0, 0.05)
    c.cabeza(fb + 3, 0.2, 0.35)
    c.cabeza(fi + 2, -0.6, 0.0)                           # y la puerta
    c.pose(fi + 4, shoulders=((-0.62, 0.05), (-0.62, -0.05)), elbows=(-1.0, -1.0), lean=0.0, **sen)
    c.cabeza(F(t["cenar"]), 0.0, 0.0)
    c.expresion(fb + 2, "neutral")
    c.expresion(fi + 4, "feliz")
    pl = _mat("plato", (250, 250, 252), 0.2, 0.7)
    for i, x in enumerate((0.8, 0.0, -0.8)):
        _cilindro(f"pl{i}", (x, yt + 0.12, top), (x, yt + 0.12, top + 0.02), 0.25, pl, verts=36)
        _cilindro(f"pl_o{i}", (x, yt + 0.12, top + 0.018), (x, yt + 0.12, top + 0.024), 0.19, _mat("mantel_o", (206, 160, 70), 0.5, 0.4), verts=36)
        h = hamburguesa(f"hc{i}", (x, yt + 0.12, top + 0.025), 1.15)
        fa = F(t["veinte"]) + 5 * i
        for f, z, s in ((1, 0.6, 0.001), (fa - 1, 0.6, 0.001), (fa + 3, 0.1, 1.25), (fa + 5, 0.0, 1.15)):
            key(h, f, location=Vector((x, yt + 0.12, top + 0.025 + z)), scale=(s,) * 3)
        placa(f"res{i}", "RESERVADO", 0.5, 0.12, (x, yt + 0.475, top - 0.3), fondo=(120, 26, 44), tinta=(255, 226, 150))
    for i, x in enumerate((0.45, -0.45)):                 # velas
        _cilindro(f"vela{i}", (x, yt - 0.05, top), (x, yt - 0.05, top + 0.36), 0.032, _mat("cera", (250, 240, 220), 0.6, 0.1), verts=20)
        o = sphere(f"llama{i}", (x, yt - 0.05, top + 0.43), (0.026, 0.026, 0.055), mat("llama", srgb(255, 190, 70), 0.3, emit=14.0), None, seg=16, rings=10)
        for j, f in enumerate(range(1, n + 6, 3)):
            key(o, f, scale=(0.026, 0.026, 0.05 + 0.012 * ((j + i) % 2)))
        bpy.ops.object.light_add(type="POINT", location=(x, yt + 0.1, top + 0.5))
        L = bpy.context.active_object
        L.data.energy, L.data.color, L.data.shadow_soft_size = 14, (1.0, 0.7, 0.36), 0.1
    salon_oro()
    for o in bpy.data.objects:                            # luz de cena
        if o.type == "LIGHT" and o.data.type == "AREA":
            o.data.energy *= 0.6
            o.data.color = (1.0, 0.84, 0.66)
    b = bpy.data.materials["ventana_c"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value = (*srgb(20, 34, 90)[:3], 1)
    _planos(sc, [(28, [(1, (0.0, -2.95, 1.8), (0.0, yt - 0.3, 1.3)), (n, (0.0, -2.6, 1.75), (0.0, yt - 0.3, 1.32))])])


def s_cierre(sc, dur):
    """La misma calle: el adulto le da la hamburguesa al niño que fue y comen juntos, mirando a cámara."""
    t = T["cierre"]
    n = F(dur)
    k, c, e = nino(), cristiano(), empleada()
    xk, xc, y = 0.52, -0.42, -6.3
    k.place((xk, y, 0), math.pi - 0.1, 1)
    de_pie(c, (xc, y - 0.15, 0), math.pi + 0.12)
    de_pie(e, (XV, YF - 0.62, 0), math.pi)
    e.expresion(1, "feliz")
    e.pose(1, shoulders=((-0.6, -0.1), (-0.6, 0.1)), elbows=(-1.4, -1.4))
    hk, hc = hamburguesa("hk", s=1.15), hamburguesa("hc", s=1.15)
    k.expresion(1, "feliz")
    c.expresion(1, "feliz")
    k.cabeza(1, 0.6, -0.3)
    c.cabeza(1, -0.6, 0.35)
    fa = F(t["ayudo"])
    k.cabeza(fa - 4, 0.6, -0.3)
    c.cabeza(fa - 4, -0.6, 0.35)
    k.cabeza(fa + 4, 0.0, 0.0)
    c.cabeza(fa + 5, 0.0, 0.05)
    for i, f in enumerate(range(1, n + 8, 8)):            # bocados por turnos
        u, w = (0.22 if i % 2 else 0.0), (0.0 if i % 2 else 0.22)
        sujeta(sc, k, f, 1.15, -1.0 - u, -1.1 - 0.4 * u)
        sujeta(sc, c, f, 1.15, -1.0 - w, -1.1 - 0.4 * w)
    lleva(sc, hk, k, 1, n + 2, 1.15)
    lleva(sc, hc, c, 1, n + 2, 1.15)
    # al final, el niño vuelve a la postura del gancho
    k.expresion(n - 6, "feliz")
    calle()
    _planos(sc, [(28, [(1, (0.0, -2.9, 1.6), (0.02, -6.7, 1.5)), (n, (0.2, -2.55, 1.5), (0.1, -6.8, 1.48))])])


ESCENAS = {"gancho": s_gancho, "madre": s_madre, "regalo": s_regalo, "hoy": s_hoy, "cena": s_cena, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("12 AÑOS", "amarillo", T["gancho"]["doce"], T["gancho"]["pedia"] - 0.1)],
    "madre": [("CASI 1.000 KM", "blanco", T["madre"]["mil"], T["madre"]["madre"] - 0.1)],
    "regalo": [("¡GRATIS!", "amarillo", T["regalo"]["gratis"], None)],
    "hoy": [("+1.000 MILLONES", "amarillo", T["hoy"]["mil"], None)],
    "cena": [("LAS BUSCÓ", "blanco", T["cena"]["busco"], None)],
    "cierre": [("MÁNDASELO", "amarillo", T["cierre"]["mandaselo"], None)],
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
