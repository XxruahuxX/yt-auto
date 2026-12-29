"""«Nunca le gastes una broma a Neymar»: la historia de los cordones y las ruedas (Al Hilal, mayo de 2024).

Escenas: gancho (Neymar con un alfiler gigante), cordones (Lodi se los ata y se cae), venganza (a saltitos por el garaje), ruedas
(las pincha), foto (la publica, con sombrero de explorador) y cierre (ahora el alfiler lo tiene Lodi: enlaza con el gancho).

Fuentes: Motor16, NTN24, Bleacher Report y TMZ (mayo y junio de 2024). El alfiler gigante es nuestro.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_broma SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_broma --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/183_neymar_broma.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(nunca=0.15, broma=1.33, neymar=1.73),
    "cordones": dict(lodi=0.71, ato=1.15, cordones=1.59),
    "venganza": dict(nada=1.13, fue=1.79, coche=2.33),
    "ruedas": dict(pincho=0.37, ruedas=0.99),
    "foto": dict(publico=0.35, dia=1.11, caza=1.61, otro=2.25, cazador=2.73),
    "cierre": dict(contesto=0.37, espero=1.03, tu=1.97, rolls=2.27),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cube, dome, key, limb, mat, pivot, smooth, sphere, srgb
    from .famosos import NEYMAR, barba
    from .hotel import _area, _mundo
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_iberia import _mat, de_pie
    from .video_maldicion import temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"cordones": [(0.0, 0.62, "base"), (0.62, 1.13, "corto", "lodi")]}    # después, el plano general: se levanta y cae
YN = -6.9                                # fondo útil: por aquí andan los personajes


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes y atrezo
def neymar(lazo=False, cascos=False, salacot=False):
    p = NEYMAR("ney")
    if lazo:
        b = _mat("cordon", (250, 250, 252), 0.7, 0.0)
        r = p.knee["R"]
        for s in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(location=(0.075 * s, -0.27, 0.13), major_radius=0.07, minor_radius=0.02, rotation=(math.pi / 2, 0.5 * s, 0))
            o = bpy.context.active_object
            o.name, o.scale = f"lazo{s}", (1.15, 0.75, 1)
            o.data.materials.append(b)
            smooth(o)
            attach(o, r)
            limb(f"lazo_c{s}", (0, -0.27, 0.11), (0.09 * s, -0.29, 0.02), 0.016, b, r)
        limb("lazo_u", (-0.17, -0.22, 0.12), (0.17, -0.22, 0.12), 0.02, b, r)
        sphere("lazo_n", (0, -0.275, 0.12), (0.035,) * 3, b, r, seg=16, rings=10)
    if cascos:
        n, a = _mat("cascos_n", (30, 32, 40), 0.4, 0.5), _mat("cascos_a", (250, 90, 60), 0.4, 0.5)
        for s in (-1, 1):
            z = HEAD_C.z - 1.55                           # _cilindro trabaja en coordenadas del cuello
            _cilindro(f"casco{s}", (s * (HEAD_R - 0.01), 0.02, z), (s * (HEAD_R + 0.12), 0.02, z), 0.14, n, p.neck, verts=28)
            _cilindro(f"casco_a{s}", (s * (HEAD_R + 0.115), 0.02, z), (s * (HEAD_R + 0.14), 0.02, z), 0.09, a, p.neck, verts=28)
        k = [Vector(((HEAD_R + 0.08) * math.cos(t), 0.02, HEAD_C.z + (HEAD_R + 0.17) * math.sin(t))) for t in [math.pi * i / 14 for i in range(15)]]
        for i in range(14):
            limb(f"casco_d{i}", k[i], k[i + 1], 0.03, n, p.neck)
    if salacot:
        c = _mat("salacot", (226, 200, 140), 0.85, 0.0)
        dome("salacot_c", (0, 0.01, HEAD_C.z + 0.19), (HEAD_R + 0.05, HEAD_R + 0.07, 0.36), c, p.neck, "top")
        sphere("salacot_a", (0, 0.0, HEAD_C.z + 0.2), (HEAD_R + 0.17, HEAD_R + 0.2, 0.035), c, p.neck, seg=40, rings=12)
        _cilindro("salacot_b", (0, 0.01, HEAD_C.z - 1.335), (0, 0.01, HEAD_C.z - 1.275), HEAD_R + 0.062, _mat("cinta_s", (120, 76, 40), 0.7, 0.0), p.neck, verts=40)
    return _alto(p, 1.76)


def lodi():
    p = Personaje("lodi", kit=(40, 96, 214), num="6", pelo="raya", pelo_col=(28, 20, 16), piel=(206, 156, 118), ojos=(50, 34, 22), pantalon=(40, 96, 214),
                  medias=(250, 250, 252), ribete=(250, 250, 252)).build()
    barba(p, (36, 26, 20), densa=False)
    return _alto(p, 1.76)


def alfiler(nombre="alfiler", s=1.0):
    """Alfiler de costura gigante; la raíz está donde se agarra y la punta va hacia −y."""
    g = pivot(nombre, (0, 0, 0))
    a = _mat("acero", (214, 220, 232), 0.12, 0.9)
    limb(nombre + "_v", (0, 0.2, 0), (0, -0.62, 0), 0.02, a, g)
    limb(nombre + "_p", (0, -0.6, 0), (0, -0.84, 0), 0.02, a, g, r2=0.002)
    sphere(nombre + "_b", (0, 0.27, 0), (0.1,) * 3, _mat("bola_alf", (240, 40, 60), 0.2, 0.8), g, seg=24, rings=16)
    g.scale = (s,) * 3
    return g


def en_mano(g, p, lado="R"):
    g.parent = p.el[lado]
    g.location = (0.03 if lado == "R" else -0.03, -0.05, -0.36)


# ------------------------------------------------------------------ decorados
def vestuario():
    """Taquillas azules, banco de madera y suelo de baldosas. La cámara mira hacia −y."""
    _mundo("vest", (230, 238, 250), 0.35)
    cube("v_suelo", (0, -5, -0.05), (5, 6, 0.05), _mat("baldosa", (196, 206, 216), 0.35, 0.5))
    for i in range(12):
        cube(f"v_j{i}", (-4.4 + 0.8 * i, -5, 0.001), (0.012, 6, 0.002), _mat("junta_v", (150, 160, 174), 0.7, 0.0))
        cube(f"v_k{i}", (0, -9 + 0.8 * i, 0.001), (5, 0.012, 0.002), _mat("junta_v", (150, 160, 174), 0.7, 0.0))
    cube("v_fondo", (0, -8.9, 4), (5, 0.08, 4.1), _mat("pared_v", (236, 232, 220), 0.8, 0.0))
    cols = ((46, 104, 204), (58, 122, 224))
    for i in range(8):
        x = -2.94 + 0.84 * i
        cube(f"taq{i}", (x, -8.5, 1.35), (0.4, 0.3, 1.35), _mat(f"taq_{i % 2}", cols[i % 2], 0.4, 0.4), bevel=0.02)
        for k in range(4):
            cube(f"taq_r{i}{k}", (x, -8.19, 2.3 - 0.09 * k), (0.2, 0.01, 0.018), _mat("rejilla", (24, 54, 120), 0.6, 0.1))
        cube(f"taq_m{i}", (x + 0.27, -8.18, 1.35), (0.02, 0.02, 0.12), _mat("maneta", (230, 234, 240), 0.2, 0.7), bevel=0.01)
        cube(f"taq_n{i}", (x, -8.19, 2.5), (0.16, 0.01, 0.06), _mat("rotulo_v", (250, 250, 252), 0.6, 0.1))
    cube("v_banco", (0, -7.6, 0.44), (1.9, 0.24, 0.04), _mat("banco_v", (206, 150, 92), 0.45, 0.4), bevel=0.02)
    for s in (-1, 1):
        cube(f"v_banco{s}", (1.6 * s, -7.6, 0.2), (0.05, 0.2, 0.2), _mat("rejilla", (24, 54, 120), 0.6, 0.1))
    _area((0, -3.2, 5.2), 420, 4.0, rot=(math.radians(35), 0, math.pi))
    _area((2.5, -4.0, 3.0), 90, 2.0, (0.85, 0.92, 1.0), rot=(math.radians(70), 0, math.pi - 0.5))


def garaje(fuerza=1.0):
    """Aparcamiento: hormigón, columnas a rayas y plazas pintadas."""
    _mundo("garaje", (190, 206, 232), 0.28 * fuerza)
    cube("g_suelo", (0, -5, -0.05), (6, 6, 0.05), _mat("asfalto", (86, 92, 104), 0.55, 0.25))
    cube("g_fondo", (0, -9.6, 4), (6, 0.08, 4.1), _mat("hormigon", (178, 188, 200), 0.85, 0.0))
    cube("g_franja", (0, -9.5, 1.0), (6, 0.02, 0.28), _mat("franja_g", (250, 190, 40), 0.6, 0.1))
    bl = _mat("linea_g", (246, 246, 248), 0.7, 0.0)
    for x in (-2.35, 2.35):
        cube(f"g_l{x}", (x, -7.6, 0.003), (0.06, 1.9, 0.003), bl)
        c = _mat("columna", (206, 212, 222), 0.8, 0.0)
        cube(f"g_c{x}", (x * 1.02, -9.1, 4), (0.3, 0.3, 4.0), c, bevel=0.02)
        for k in range(5):
            o = cube(f"g_r{x}{k}", (x * 1.02, -8.79, 0.25 + 0.3 * k), (0.3, 0.012, 0.075), _mat("raya_g" + str(k % 2), ((30, 32, 38), (250, 190, 40))[k % 2], 0.6, 0.1))
            o.rotation_euler = (0, 0.0, 0)
    cube("g_p", (0.9, -9.48, 3.55), (0.42, 0.02, 0.42), _mat("p_azul", (36, 96, 214), 0.4, 0.3), bevel=0.04)
    limb("g_p1", (1.02, -9.44, 3.27), (1.02, -9.44, 3.82), 0.045, bl, None)
    bpy.ops.mesh.primitive_torus_add(location=(0.9, -9.44, 3.68), major_radius=0.13, minor_radius=0.045, rotation=(math.pi / 2, 0, 0))
    bpy.context.active_object.data.materials.append(bl)
    _area((0, -3.4, 5.4), 420 * fuerza, 4.0, rot=(math.radians(35), 0, math.pi))
    _area((-2.6, -4.2, 3.2), 110 * fuerza, 2.0, (0.8, 0.9, 1.0), rot=(math.radians(70), 0, math.pi + 0.5))


class Coche:
    """Todoterreno de juguete visto de costado (morro hacia la derecha de la pantalla). `caja` se mueve sin las ruedas."""

    def __init__(self, n, col, loc, lujo=False):
        self.n = n
        r = self.r = pivot(n, (0, 0, 0))
        c = self.caja = pivot(n + "_caja", (0, 0, 0))
        c.parent = r
        m, v = _mat(n + "_m", col, 0.22, 0.9), _mat("luna", (52, 74, 104), 0.08, 1.0)
        cr = _mat("cromado", (226, 230, 238), 0.12, 0.9)
        cube(n + "_b", (0, 0, 0.66), (1.5, 0.62, 0.29), m, c, bevel=0.13)
        cube(n + "_t", (0.28, 0, 1.14), (0.88, 0.55, 0.3), m, c, bevel=0.15)
        for i, (x, w) in enumerate(((0.72, 0.3), (0.02, 0.32))):
            cube(f"{n}_v{i}", (x, 0.545, 1.16), (w, 0.02, 0.18), v, c, bevel=0.05)
        o = cube(n + "_pa", (-0.58, 0, 1.15), (0.02, 0.45, 0.2), v, c, bevel=0.02)
        o.rotation_euler = (0, 0.35, 0)
        cube(n + "_pu", (0, 0, 0.42), (1.56, 0.65, 0.07), _mat("plastico", (40, 42, 50), 0.6, 0.1), c, bevel=0.03)
        for s in (-1, 1):
            sphere(f"{n}_f{s}", (-1.47, 0.4 * s, 0.72), (0.06, 0.13, 0.09), mat("faro", srgb(255, 250, 220), 0.1, emit=0.8), c, seg=20, rings=12)
            sphere(f"{n}_z{s}", (1.48, 0.45 * s, 0.76), (0.04, 0.1, 0.09), mat("piloto", srgb(240, 30, 30), 0.2, emit=0.4), c, seg=16, rings=10)
        for x in (0.38, -0.33):
            cube(f"{n}_ma{x}", (x, 0.635, 0.82), (0.08, 0.015, 0.018), cr, c, bevel=0.008)
            cube(f"{n}_li{x}", (x - 0.13 if x > 0 else x - 0.12, 0.624, 0.68), (0.006, 0.006, 0.22), _mat("plastico", (40, 42, 50), 0.6, 0.1), c)
        if lujo:
            cube(n + "_pa2", (-1.53, 0, 0.74), (0.05, 0.27, 0.24), cr, c, bevel=0.02)
            for i in range(5):
                cube(f"{n}_rj{i}", (-1.585, -0.2 + 0.1 * i, 0.74), (0.01, 0.018, 0.21), _mat("plastico", (40, 42, 50), 0.6, 0.1), c)
            sphere(n + "_ad", (-1.46, 0, 1.02), (0.05, 0.03, 0.07), cr, c, seg=14, rings=10)
        self.ruedas = []
        go, ll = _mat("rueda", (28, 28, 32), 0.7, 0.1), _mat("llanta_c" + str(int(lujo)), (250, 214, 110) if lujo else (214, 218, 226), 0.2, 0.8)
        for i, (x, y) in enumerate(((-0.92, 0.56), (0.92, 0.56), (-0.92, -0.56), (0.92, -0.56))):
            w = pivot(f"{n}_w{i}", (0, 0, 0))
            _cilindro(f"{n}_g{i}", (0, -0.12, 0), (0, 0.12, 0), 0.34, go, w, verts=36)
            for s in (-1, 1):
                _cilindro(f"{n}_l{i}{s}", (0, 0.12 * s, 0), (0, 0.135 * s, 0), 0.2, ll, w, verts=28)
                for k in range(3):
                    o = cube(f"{n}_ra{i}{s}{k}", (0, 0.137 * s, 0), (0.17, 0.006, 0.02), _mat("plastico", (40, 42, 50), 0.6, 0.1), w)
                    o.rotation_euler = (0, k * math.pi / 3, 0)
            w.parent = r
            w.location = (x, y, 0.34)
            self.ruedas.append(w)
        r.location = loc

    def pinchada(self, i, f, dur=5):
        """La rueda i se queda chata desde f."""
        w = self.ruedas[i]
        q = w.location.copy()
        for g, k in ((1, 1.0), (f, 1.0), (f + 2, 1.12), (f + dur, 0.5), (f + dur + 3, 0.58), (f + dur + 5, 0.55)):
            key(w, g, location=Vector((q.x, q.y, 0.34 * k)), scale=(1 + (1 - k) * 0.45, 1 + (1 - k) * 0.3, k))


def aire(nombre, q, f0, sentido=(0, 1, 0.3), n=7):
    """Bocanadas que salen de la rueda pinchada."""
    m = _mat("aire_m", (244, 246, 250), 0.95, 0.0)
    d = Vector(sentido)
    for i in range(n):
        o = sphere(f"{nombre}{i}", (0, 0, -9), (0.1,) * 3, m, None, seg=16, rings=10)
        fa = f0 + i
        s = -1 if i % 2 else 1
        for df, r, e in ((0, 0.05, 0.3), (4, 0.45, 1.0), (9, 0.85, 1.2), (13, 1.05, 0.02)):
            key(o, fa + df, location=Vector(q) + d * r + Vector((0.18 * s * r, 0, 0.12 * r * (i % 3))), scale=(0.13 * e,) * 3)
        visible(o, fa, fa + 14)


# ------------------------------------------------------------------ escenas
YC = -7.75                               # línea del coche


def s_gancho(sc, dur):
    """Neymar, con sonrisa de malo, se da golpecitos en la mano con un alfiler gigante; Lodi asoma tras el coche."""
    t = T["gancho"]
    n = F(dur)
    ne, lo = neymar(), lodi()
    Coche("coche", (238, 240, 246), (-0.35, YC, 0))
    garaje(0.8)
    de_pie(ne, (0.3, -5.9, 0), math.pi)
    a = alfiler()
    en_mano(a, ne)
    for i, f in enumerate(range(1, n + 6, 6)):
        k = 0.22 if i % 2 else 0.0
        ne.pose(f, shoulders=((-0.62, -0.15), (-0.62 - k, 0.1)), elbows=(-1.15, -1.1 - k), lean=0.03)
    ne.expresion(1, "picaro")
    ne.cabeza(1, -0.35, 0.0)
    ne.cabeza(F(t["broma"]), -0.2, 0.1)
    ne.cabeza(F(t["neymar"]), 0.0, 0.05)
    lo.place((-0.95, YC - 0.95, -0.62), math.pi - 0.2, 1)
    lo.expresion(1, "sorpresa")
    fa = F(t["broma"])
    for f, z in ((fa, -0.62), (fa + 4, -0.05)):           # asoma por encima del capó
        lo.place((-0.95, YC - 0.95, z), math.pi - 0.2, f)
    lo.pose(1, shoulders=((-1.5, 0.3), (-1.5, -0.3)), elbows=(-0.8, -0.8))
    for i, f in enumerate(range(fa + 5, n + 6, 2)):       # tiembla
        lo.place((-0.95 + 0.018 * (-1) ** i, YC - 0.95, -0.05), math.pi - 0.2, f)
    lo.cabeza(1, -0.5, 0.1)
    lo.expresion(F(t["neymar"]), "grito")
    _planos(sc, [(28, [(1, (0.1, -2.85, 1.55), (-0.02, -6.3, 1.45)), (n, (0.0, -3.4, 1.55), (0.0, -6.3, 1.55))])])


def s_cordones(sc, dur):
    """Neymar escucha música en el banco; Lodi le ata los cordones; se levanta, da un paso y cae de boca."""
    t = T["cordones"]
    n = F(dur)
    fs = F(t["cordones"]) - 6                             # se pone de pie
    ff = fs + 7                                           # tropieza
    ne, lo = neymar(lazo=True, cascos=True), lodi()
    vestuario()
    x = 0.5
    k = ne.root.scale.x
    zs = 0.48 + 0.09 - 0.62 * k
    sen = dict(hips=(-1.45, -1.45), knees=(1.4, 1.4))
    for o in bpy.data.objects:                            # el lazo aparece cuando Lodi termina
        if o.name.startswith("lazo"):
            visible(o, F(t["ato"]))
    ne.place((x, -7.55, zs), math.pi, 1)
    for i, f in enumerate(range(1, fs, 6)):               # al ritmo de la música
        ne.pose(f, shoulders=((-0.4, 0.25), (-0.4, -0.25)), elbows=(-0.5, -0.5), lean=-0.04, **sen)
        ne.cabeza(f, 0.0, -0.3 if i % 2 else -0.12, 0.1 if i % 2 else -0.1)
    ne.expresion(1, "feliz")
    ne.place((x, -7.55, zs), math.pi, fs - 1)
    ne.pose(fs - 1, shoulders=((-0.4, 0.25), (-0.4, -0.25)), elbows=(-0.5, -0.5), lean=0.1, **sen)
    ne.place((x, -7.1, 0), math.pi, fs + 5)
    ne.pose(fs + 5, hips=(-0.05, -0.05), knees=(0.1, 0.1), shoulders=((0.1, 0.3), (0.1, -0.3)), elbows=(-0.3, -0.3))
    ne.cabeza(fs + 5, 0.0, 0.0)
    ne.expresion(ff, "sorpresa")
    ne.expresion(ff + 3, "grito")
    for df, y, z, a in ((0, -7.05, 0.0, 0.0), (3, -6.95, 0.02, 0.35), (6, -6.8, 0.05, 0.95), (9, -6.7, 0.2, 1.55), (11, -6.7, 0.36, 1.45), (13, -6.7, 0.24, 1.57)):
        key(ne.root, ff + df, location=Vector((x, y, z)), rotation_euler=(a, 0, math.pi + (0.6 if df else 0.0)))
    ne.pose(ff + 3, hips=(-0.1, -0.1), knees=(0.2, 0.2), shoulders=((-1.2, 1.4), (-1.2, -1.4)), elbows=(-0.2, -0.2))
    ne.pose(ff + 9, hips=(0, 0), knees=(0.1, 0.1), shoulders=((-2.6, 0.7), (-2.6, -0.7)), elbows=(-0.2, -0.2))
    ne.pose(ff + 13, hips=(0, 0), knees=(0.7, 0.7), shoulders=((-2.6, 0.7), (-2.6, -0.7)), elbows=(-0.2, -0.2))
    ne.cabeza(ff + 5, 0.0, -0.4)
    ne.cabeza(ff + 13, 0.0, -0.75)
    ne.expresion(ff + 13, "dolor")
    # Lodi, agachado al lado, con las manos en los cordones; luego se aparta muerto de risa
    xl = -0.66
    fe = F(t["ato"]) + 5
    ag = dict(hips=(-1.75, -1.75), knees=(2.3, 2.3))
    for i, f in enumerate(range(1, fe, 4)):
        s = 0.12 if i % 2 else -0.12
        lo.place((xl, -7.1, -0.33), math.pi - 1.05, f)
        lo.pose(f, shoulders=((-1.0 + s, -0.15), (-1.0 - s, 0.15)), elbows=(-0.25, -0.25), lean=0.42, **ag)
    lo.expresion(1, "picaro")
    lo.cabeza(1, -0.25, 0.35)
    lo.cabeza(F(t["lodi"]), 0.35, 0.0)                    # mira a cámara, cómplice
    lo.cabeza(F(t["ato"]) - 3, -0.25, 0.35)
    lo.place((-0.98, -7.35, 0), math.pi - 0.35, fe + 5)
    lo.cabeza(fe + 5, -0.2, 0.1)
    for i, f in enumerate(range(fe + 5, n + 6, 4)):       # risa
        up = i % 2
        lo.place((-0.98, -7.35, 0.05 * up), math.pi - 0.35, f)
        lo.pose(f, shoulders=((-0.5, -0.4), (-0.5, 0.4)), elbows=(-1.5, -1.5), lean=-0.18 if up else 0.2)
        lo.expresion(f, "grito" if up else "feliz")
    cm = _planos(sc, [(28, [(1, (0.1, -3.3, 1.35), (-0.08, -7.1, 1.05)), (fs, (0.05, -3.4, 1.3), (-0.12, -7.1, 1.15)), (ff + 8, (0.0, -1.7, 2.3), (-0.05, -6.5, 0.85)), (n, (0.0, -1.6, 2.35), (-0.05, -6.5, 0.8))])])
    temblor(cm, ff + 9, 6, 0.05, 131)


def s_venganza(sc, dur):
    """Neymar cruza el garaje a saltitos, con los pies atados y el alfiler al hombro, sin dejar de sonreír."""
    t = T["venganza"]
    n = F(dur)
    ne = neymar(lazo=True)
    Coche("coche", (238, 240, 246), (-0.55, YC - 0.2, 0))
    garaje()
    a = alfiler()
    en_mano(a, ne)
    x0, x1 = 1.35, 0.45
    f1 = n - 10
    ns = 5
    for j in range(ns):                                   # cinco saltos
        fa = 1 + round((f1 - 1) * j / ns)
        fb = 1 + round((f1 - 1) * (j + 1) / ns)
        xa, xb = x0 + (x1 - x0) * j / ns, x0 + (x1 - x0) * (j + 1) / ns
        for f, x, z, h in ((fa, xa, 0.0, 0.45), ((fa + fb) // 2, (xa + xb) / 2, 0.3, 0.05), (fb - 1, xb, 0.0, 0.4)):
            ne.place((x, -6.1, z), math.pi + 0.85, f)
            ne.pose(f, hips=(-h, -h), knees=(2 * h, 2 * h), shoulders=((0.1, 0.35 + z), (-0.75, -0.1)), elbows=(-0.4, -1.15), lean=h * 0.3, pelvis_z=-0.12 * h)
    ne.place((x1, -6.1, 0), math.pi + 0.85, f1)
    ne.place((x1, -6.1, 0), math.pi + 0.15, f1 + 5)
    ne.pose(f1 + 5, shoulders=((0.1, 0.35), (-1.0, -0.1)), elbows=(-0.4, -1.0))
    ne.expresion(1, "enfadado")
    ne.expresion(F(t["nada"]) + 6, "picaro")
    ne.cabeza(1, -0.45, 0.0)
    ne.cabeza(f1, 0.0, 0.0)
    ne.cabeza(f1 + 5, 0.0, 0.05)
    _planos(sc, [(28, [(1, (0.5, -2.0, 1.45), (0.4, -6.3, 1.25)), (n, (0.1, -2.4, 1.4), (0.0, -6.3, 1.25))])])


def s_ruedas(sc, dur):
    """Pinchazo a la de delante, el coche se hunde; pinchazo a la de atrás. Lodi llega corriendo y grita."""
    t = T["ruedas"]
    n = F(dur)
    f1, f2 = F(t["pincho"]) + 1, F(t["ruedas"]) + 3
    ne, lo = neymar(), lodi()
    c = Coche("coche", (238, 240, 246), (0.0, YC, 0))
    garaje()
    c.pinchada(1, f1)
    c.pinchada(0, f2)
    for f, z, a in ((1, 0.0, 0.0), (f1, 0.0, 0.0), (f1 + 6, -0.08, 0.075), (f1 + 9, -0.07, 0.06), (f2, -0.07, 0.065), (f2 + 6, -0.17, -0.01), (f2 + 9, -0.15, 0.0)):
        key(c.caja, f, location=(0, 0, z), rotation_euler=(0, a, 0))
    y = YC + 1.25
    xa, xb = 1.35, -0.42                                  # al lado de cada rueda (la de la izquierda de la pantalla es +x)
    al = alfiler(s=1.15)
    pts = [(1, xa, 0), (f1 - 3, xa, 0), (f1, xa, 1), (f1 + 4, xa, 0), (f2 - 4, xb, 0), (f2, xb, 1), (f2 + 4, xb, 0), (n + 2, xb, 0)]
    for f, x, k in pts:
        ne.place((x, y, -0.12), 0.42 * math.pi * -1 + math.pi * 0 - 0.35, f)
        ne.pose(f, hips=(-0.7, -0.7), knees=(1.2, 1.2), shoulders=((-0.2, 0.4), (-0.35 - 0.5 * k, -0.1)), elbows=(-0.5, -1.0 + 0.6 * k), lean=0.35 + 0.15 * k)
        q = Vector((x - 0.3 - 0.16 * k, y + 0.12 - 0.3 * k, 0.78 - 0.2 * k))
        key(al, f, location=q, rotation_euler=(0.3, 0, -1.0))
    ne.expresion(1, "picaro")
    ne.expresion(f1, "grito")
    ne.expresion(f1 + 5, "picaro")
    ne.expresion(f2, "grito")
    ne.expresion(f2 + 6, "feliz")
    ne.cabeza(1, -0.6, 0.2)
    ne.cabeza(f2 + 4, -0.6, 0.2)
    ne.cabeza(f2 + 9, -1.0, -0.05)
    aire("aire_a", c.r.location + Vector((0.92, 0.75, 0.3)), f1 + 1)
    aire("aire_b", c.r.location + Vector((-0.92, 0.75, 0.3)), f2 + 1)
    fl = f1 + 5
    lo.place((0.3, YC - 1.0, -1.2), math.pi, 1)
    for f, z in ((fl, -1.2), (fl + 5, 0.12), (fl + 8, 0.0)):
        lo.place((0.3, YC - 1.0, z), math.pi, f)
    lo.expresion(1, "sorpresa")
    lo.expresion(f2 + 2, "grito")
    lo.pose(1, shoulders=((-2.2, 0.85), (-2.2, -0.85)), elbows=(-2.2, -2.2))      # manos a la cabeza
    lo.pose(n + 2, shoulders=((-2.3, 0.85), (-2.3, -0.85)), elbows=(-2.3, -2.3))
    lo.cabeza(1, -0.1, 0.3)
    lo.cabeza(f2 + 3, 0.0, 0.0)
    cm = _planos(sc, [(28, [(1, (0.35, -1.9, 1.5), (0.2, YC + 0.4, 1.05)), (n, (0.0, -1.75, 1.5), (0.0, YC + 0.4, 1.05))])])
    temblor(cm, f1, 5, 0.04, 132)
    temblor(cm, f2, 5, 0.05, 133)


def s_foto(sc, dur):
    """Neymar se hace una foto sentado en el techo con sombrero de explorador; Lodi infla la rueda, llorando."""
    t = T["foto"]
    n = F(dur)
    ne, lo = neymar(salacot=True), lodi()
    c = Coche("coche", (238, 240, 246), (0.0, YC, 0))
    garaje()
    for i in (0, 1):
        c.pinchada(i, -20)
    c.caja.location = (0, 0, -0.15)
    k = ne.root.scale.x
    zt = 1.44 - 0.15
    x = 0.45
    ne.place((x, YC + 0.12, zt + 0.09 - 0.62 * k), math.pi, 1)
    m = cube("movil", (0, 0, 0), (0.085, 0.012, 0.15), _mat("movil_m", (26, 28, 36), 0.2, 0.8), bevel=0.02)
    m.parent = ne.el["R"]
    m.location = (0.03, -0.08, -0.45)
    ff = F(t["publico"]) + 4
    for f, s, e in ((1, (-0.8, -0.35), -0.6), (ff, (-1.35, -0.55), -0.35), (n + 2, (-1.4, -0.55), -0.3)):
        ne.pose(f, hips=(-1.45, -1.45), knees=(1.35, 1.35), shoulders=((-0.3, 0.6), s), elbows=(-1.9 if f > 1 else -0.6, e), lean=-0.06)
    ne.expresion(1, "picaro")
    ne.expresion(ff, "feliz")
    ne.cabeza(1, 0.35, 0.1)
    ne.cabeza(ff, 0.3, 0.0)
    ne.cabeza(F(t["cazador"]), 0.0, 0.0)
    ne.expresion(F(t["cazador"]) + 2, "picaro")
    bpy.ops.object.light_add(type="AREA", location=(-0.4, -4.6, 2.6), rotation=(math.radians(75), 0, math.pi))
    L = bpy.context.active_object                         # flashes de la foto
    L.data.size = 0.6
    for i, fo in enumerate((ff + 3, ff + 9)):
        for f, e in ((1, 0), (fo - 1, 0), (fo, 45), (fo + 3, 0)):
            if f > 1 or i == 0:
                L.data.energy = e
                L.data.keyframe_insert("energy", frame=f)
    # Lodi infla la rueda de delante con un inflador de pie
    xl = -0.88
    b = _mat("bomba", (240, 70, 60), 0.35, 0.5)
    yl = YC + 1.25
    _cilindro("bomba_c", (xl + 0.42, yl + 0.1, 0.02), (xl + 0.42, yl + 0.1, 0.5), 0.06, b, verts=24)
    cube("bomba_b", (xl + 0.42, yl + 0.1, 0.02), (0.16, 0.06, 0.02), _mat("plastico", (40, 42, 50), 0.6, 0.1), bevel=0.01)
    em = pivot("bomba_e", (0, 0, 0))
    limb("bomba_v", (0, 0, -0.4), (0, 0, 0.0), 0.018, _mat("cromado", (226, 230, 238), 0.12, 0.9), em)
    limb("bomba_m", (-0.15, 0, 0), (0.15, 0, 0), 0.03, _mat("plastico", (40, 42, 50), 0.6, 0.1), em)
    for i, f in enumerate(range(1, n + 8, 7)):
        up = i % 2
        z = 0.95 if up else 0.62
        key(em, f, location=Vector((xl + 0.42, yl + 0.1, z)))
        lo.place((xl, yl - 0.15, 0.0), math.pi + 0.55, f)
        lo.pose(f, hips=(-0.2 - 0.4 * (1 - up),) * 2, knees=(0.3 + 0.6 * (1 - up),) * 2, shoulders=((-0.75 - 0.1 * up, -0.1), (-0.75 - 0.1 * up, 0.1)), elbows=(-0.55 - 0.3 * up, -0.55 - 0.3 * up),
                lean=0.15 + 0.3 * (1 - up), pelvis_z=-0.08 * (1 - up))
    lo.expresion(1, "triste")
    lo.cabeza(1, -0.2, 0.2)
    lo.cabeza(F(t["otro"]), -0.45, -0.1)
    m2 = mat("lagrima", srgb(150, 210, 255), 0.05, coat=1.0)
    for i in range(6):
        for s in (-1, 1):
            o = sphere(f"lag{i}{s}", (0, 0, 0), (0.03, 0.03, 0.042), m2, None, seg=12, rings=8)
            o.parent = lo.neck
            fa = 2 + i * 12
            for df, z in ((0, -0.09), (6, -0.24), (11, -0.55)):
                key(o, fa + df, location=HEAD_C - Vector((0, 0, 1.55)) + Vector((s * (0.15 + 0.012 * df), -0.36 - 0.01 * df, z)))
            visible(o, fa, fa + 11)
    cm = _planos(sc, [(28, [(1, (0.1, -1.9, 1.75), (-0.05, YC + 0.4, 1.5)), (n, (0.0, -2.35, 1.8), (-0.05, YC + 0.4, 1.55))])])
    temblor(cm, ff + 3, 3, 0.015, 134)


def s_cierre(sc, dur):
    """Ahora el alfiler lo tiene Lodi. Neymar se abraza al morro de su coche dorado."""
    t = T["cierre"]
    n = F(dur)
    fr = F(t["tu"]) - 2
    ne, lo = neymar(), lodi()
    Coche("lujo", (206, 150, 40), (0.7, YC, 0), lujo=True)
    garaje()
    a = alfiler()
    en_mano(a, lo)
    de_pie(lo, (-0.6, -5.95, 0), math.pi + 0.1)
    for i, f in enumerate(range(1, n + 6, 6)):
        k = 0.22 if i % 2 else 0.0
        lo.pose(f, shoulders=((-0.62, -0.15), (-0.62 - k, 0.1)), elbows=(-1.15, -1.1 - k), lean=0.03)
    lo.expresion(1, "picaro")
    lo.cabeza(1, 0.0, 0.05)
    lo.cabeza(F(t["espero"]), 0.0, 0.1)
    lo.cabeza(fr + 3, 0.65, 0.05)                         # mira el coche
    lo.cabeza(n - 8, 0.0, 0.05)
    lo.expresion(fr + 5, "feliz")
    lo.expresion(n - 8, "picaro")
    x, y = 0.72, YC + 1.05
    ne.expresion(1, "sorpresa")
    ne.place((x, y, 0), math.pi - 0.45, 1)
    ne.cabeza(1, -0.1, 0.0)
    ne.pose(1, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3))
    ne.place((x, y, 0), math.pi - 0.45, fr - 2)
    ne.pose(fr - 2, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3))
    ne.expresion(fr + 1, "grito")
    ne.pose(fr + 4, hips=(-0.2, 0.2), knees=(0.3, 0.3), shoulders=((0.25, 1.5), (0.25, -1.5)), elbows=(-0.1, -0.1), lean=-0.08)      # brazos en cruz: ¡no!
    ne.cabeza(fr + 4, 0.0, 0.0)
    for i, f in enumerate(range(fr + 5, n + 6, 2)):
        ne.place((x + 0.02 * (-1) ** i, y - 0.1, 0), math.pi, f)
    ne.pose(n + 2, hips=(-0.2, 0.2), knees=(0.3, 0.3), shoulders=((0.25, 1.55), (0.25, -1.55)), elbows=(-0.1, -0.1), lean=-0.08)
    for i, f in enumerate(range(fr + 8, n + 4, 5)):
        ne.cabeza(f, 0.35 if i % 2 else -0.35, 0.0)
    _planos(sc, [(28, [(1, (-0.1, -2.3, 1.55), (-0.1, -6.4, 1.4)), (fr, (0.05, -2.0, 1.55), (0.08, -6.4, 1.4)), (n, (0.05, -1.95, 1.55), (0.08, -6.4, 1.42))])])


ESCENAS = {"gancho": s_gancho, "cordones": s_cordones, "venganza": s_venganza, "ruedas": s_ruedas, "foto": s_foto, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡NI SE TE OCURRA!", "rojo", T["gancho"]["broma"], None)],
    "cordones": [("LODI", "blanco", T["cordones"]["lodi"], T["cordones"]["ato"] - 0.05), ("¡PUM!", "rojo", T["cordones"]["cordones"] + 0.4, None)],
    "venganza": [("...", "blanco", T["venganza"]["nada"], T["venganza"]["fue"] - 0.1), ("LA VENGANZA", "rojo", T["venganza"]["fue"], None)],
    "ruedas": [("¡PSSSS!", "amarillo", T["ruedas"]["pincho"] + 0.1, None)],
    "foto": [("HISTORIA REAL", "blanco", T["foto"]["publico"], T["foto"]["cazador"] - 0.1), ("CAZADOR", "amarillo", T["foto"]["cazador"], None)],
    "cierre": [("TU ROLLS ROYCE", "amarillo", T["cierre"]["tu"], None)],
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
