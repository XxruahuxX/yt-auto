"""«¿Haaland aguantaría la dieta de Cristiano?»: comedia de mesa y nevera.

Escenas: gancho (la tapa y la hoja de lechuga), seis (seis platos con un guisante), azucar (fuera el dónut y el refresco), evra (va a
comer y acaba haciendo abdominales), noche (Haaland, pillado en la nevera) y cierre (la tapa vuelve a bajar: enlaza con el gancho).

Datos: seis comidas pequeñas, sin azúcar ni refrescos (Falstaff, 16-ago-2024); la comida de Evra (ESPN y Falstaff).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_dieta SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_dieta --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/180_haaland_dieta_cr7.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(haaland=0.15, aguantaria=0.53, dieta=1.55, cristiano=1.89),
    "seis": dict(seis=0.47, comidas=0.77, dia=1.31, pequenas=2.01),
    "azucar": dict(azucar=0.28, refrescos=1.08),
    "evra": dict(evra=0.15, comer=0.61, casa=0.97, acabo=1.59, entrenando=2.03),
    "noche": dict(haaland=0.23, aguanto=0.99, seis=1.59, minutos=2.13),
    "cierre": dict(tu=0.25, cuanto=0.59, aguantarias=0.87),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, limb, pivot, sphere, srgb
    from .famosos import CR7
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_iberia import _mat, de_pie
    from .video_leyendas import contador
    from .video_maldicion import temblor
    from .video_padre import _botella, casa
    from .video_penalti import FPS, F, brazos_cruzados
    from .video_piso import comida, haaland, nevera
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"cierre": []}                   # la tapa que baja y los cubiertos arriba tienen que enlazar con el gancho
YT = -6.55                               # centro de la mesa
TOP = 0.88                               # altura del tablero


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes y atrezo
def cr7():
    return _alto(CR7("cr7"), 1.87)


def evra():
    p = Personaje("evra", kit=(214, 36, 48), num="3", pelo="rapado", pelo_col=(24, 18, 14), piel=(104, 68, 46), ojos=(50, 34, 22), pantalon=(245, 245, 250),
                  medias=(24, 24, 30), ribete=(245, 245, 250)).build()
    return _alto(p, 1.76)


def mesa(ancho=1.25):
    """Mesa con mantel hasta el suelo por delante: tapa las piernas de quien está sentado. Devuelve sus piezas."""
    tela, ribete = _mat("mantel", (74, 158, 132), 0.85, 0.0), _mat("mantel_r", (244, 240, 226), 0.85, 0.0)
    p = [cube("mesa_t", (0, YT, TOP - 0.03), (ancho, 0.42, 0.03), tela, bevel=0.02), cube("mesa_f", (0, YT + 0.41, TOP / 2), (ancho, 0.012, TOP / 2 - 0.02), tela)]
    p.append(cube("mesa_r", (0, YT + 0.425, 0.1), (ancho, 0.006, 0.03), ribete))
    p += [cube(f"mesa_l{s}", (s * ancho, YT, TOP / 2), (0.012, 0.42, TOP / 2 - 0.02), tela) for s in (-1, 1)]
    return p


def tapa(nombre, r=0.4):
    """Campana de camarero: raíz en el centro de la base."""
    g = pivot(nombre, (0, 0, 0))
    o = sphere(nombre + "_c", (0, 0, 0), (r, r, r * 1.02), _mat("tapa_m", (214, 220, 230), 0.12, 0.9), g, seg=40, rings=24)
    for v in o.data.vertices:
        v.co.z = max(v.co.z, 0.0)
    sphere(nombre + "_p", (0, 0, r * 1.12), (r * 0.1,) * 3, _mat("tapa_o", (250, 200, 70), 0.25, 0.7), g, seg=16, rings=10)
    return g


def plato(nombre, loc, r=0.4):
    x, y, z = loc
    b = _mat("plato", (250, 250, 252), 0.2, 0.7)
    return [_cilindro(nombre, (x, y, z), (x, y, z + 0.02), r, b, verts=40), _cilindro(nombre + "_h", (x, y, z + 0.02), (x, y, z + 0.024), r * 0.72, _mat("plato_h", (226, 232, 240), 0.25, 0.6), verts=40)]


def lechuga(nombre, loc, s=1.0):
    """Una hoja rizada y un trocito de pollo, solos en mitad del plato."""
    g = pivot(nombre, (0, 0, 0))
    v = _mat("lechuga", (112, 196, 70), 0.55, 0.2)
    for i in range(7):
        a = i * 2 * math.pi / 7
        o = sphere(f"{nombre}_{i}", (0.055 * math.cos(a), 0.05 * math.sin(a), 0.03 + 0.008 * (i % 2)), (0.05, 0.042, 0.016), v, g, seg=16, rings=10)
        o.rotation_euler = (0.5 * math.sin(a), -0.5 * math.cos(a), a)
    sphere(f"{nombre}_p", (0.0, 0.01, 0.06), (0.042, 0.03, 0.022), _mat("pollo_p", (240, 206, 150), 0.5, 0.2), g, seg=16, rings=10)
    g.scale = (s, s, s)
    g.location = loc
    return g


def cubierto(p, lado, tipo):
    """Tenedor o cuchillo en el puño, hacia arriba cuando el antebrazo va hacia delante."""
    g = pivot(f"{tipo}_{p.n}", (0, 0, 0))
    m = _mat("cubierto", (206, 212, 222), 0.18, 0.9)
    limb(f"{tipo}_{p.n}_m", (0, 0.1, 0), (0, -0.12, 0), 0.013, m, g)
    if tipo == "tenedor":
        cube(f"{tipo}_{p.n}_b", (0, -0.14, 0), (0.036, 0.02, 0.008), m, g, bevel=0.006)
        for k in (-1, 0, 1):
            limb(f"{tipo}_{p.n}_{k}", (0.028 * k, -0.15, 0), (0.028 * k, -0.25, 0), 0.0075, m, g)
    else:
        cube(f"{tipo}_{p.n}_b", (0.006, -0.2, 0), (0.024, 0.09, 0.005), m, g, bevel=0.004)
    g.parent = p.el[lado]
    g.location = (0.03 if lado == "R" else -0.03, -0.05, -0.36)
    return g


def babero(p):
    """Servilleta blanca atada al cuello."""
    b = _mat("babero", (252, 252, 254), 0.85, 0.0)
    for i in range(5):
        z = 1.33 - 0.075 * i
        w = 0.15 - 0.022 * abs(i - 1)
        y = -0.29 - 0.012 * math.sin(i)
        cube(f"babero_{p.n}{i}", (0, y + 0.03 * (i == 0), z), (w, 0.012, 0.042), b, p.torso, bevel=0.01)


def chuleton(nombre):
    """Chuletón con hueso largo; se agarra por el hueso y la carne queda hacia arriba (−y del antebrazo)."""
    g = pivot(nombre, (0, 0, 0))
    hu = _mat("hueso_ch", (250, 242, 222), 0.5, 0.2)
    limb(nombre + "_h", (0, 0.13, 0), (0, -0.24, 0), 0.026, hu, g)
    for s in (-1, 1):
        sphere(f"{nombre}_h{s}", (0.022 * s, 0.14, 0), (0.032,) * 3, hu, g, seg=14, rings=10)
    sphere(nombre + "_g", (0.02, -0.36, 0), (0.185, 0.16, 0.045), _mat("grasa_ch", (252, 226, 200), 0.45, 0.3), g, seg=32, rings=16)
    sphere(nombre + "_c", (0.02, -0.355, 0), (0.158, 0.133, 0.054), _mat("carne_ch", (150, 52, 40), 0.35, 0.5), g, seg=32, rings=16)
    for s in (-1, 1):
        for i in range(3):                                # marcas de la plancha
            o = cube(f"{nombre}_m{s}{i}", (0.02 + 0.07 * (i - 1), -0.355, 0.0475 * s), (0.008, 0.085 - 0.02 * abs(i - 1), 0.006), _mat("marca_ch", (70, 26, 20), 0.6, 0.1), g)
            o.rotation_euler = (0, 0, 0.35)
    return g


def a_la_mesa(p, f, x, golpe=0.0, lean=0.05, z=-0.36):
    """Sentado a la mesa con los puños delante; `golpe` baja los puños (0-1)."""
    a = -0.62 + 0.22 * golpe
    p.pose(f, hips=(-1.4, -1.4), knees=(1.4, 1.4), shoulders=((a, 0.2), (a, -0.2)), elbows=(-1.0, -1.0), lean=lean)
    key(p.root, f, location=Vector((x, YT - 0.68, z)), rotation_euler=(0, 0, math.pi))


def vuela(o, f0, puntos, cada=3, giro=(3.0, 2.0, 0.0)):
    """El objeto está quieto hasta f0 y luego pasa por `puntos` girando."""
    q = o.location.copy()
    key(o, 1, location=q, rotation_euler=(0, 0, 0))
    key(o, f0, location=q, rotation_euler=(0, 0, 0))
    for i, d in enumerate(puntos, 1):
        key(o, f0 + cada * i, location=q + Vector(d), rotation_euler=tuple(g * i for g in giro))


# ------------------------------------------------------------------ escenas
XH, XC = 0.3, -0.72


LEJOS = (-0.8, 0.0, 0.3)                 # la tapa, ya apartada, delante del pecho de Cristiano


def _comedor():
    casa()
    mesa()
    h, c = haaland(), cr7()
    cubierto(h, "R", "cuchillo")
    cubierto(h, "L", "tenedor")
    de_pie(c, (XC, YT - 0.6, 0), math.pi - 0.2)
    plato("plato", (XH, YT + 0.12, TOP), 0.36)
    return h, c


def s_gancho(sc, dur):
    """Haaland da golpes en la mesa, hambriento; Cristiano levanta la tapa: una hoja y un trocito de pollo."""
    t = T["gancho"]
    fd = F(t["dieta"])
    h, c = _comedor()
    lechuga("hoja", (XH, YT + 0.14, TOP + 0.03), 1.5)
    ta = tapa("tapa", 0.33)
    q = Vector((XH, YT + 0.12, TOP + 0.025))
    for f, d, a in ((1, (0, 0, 0), 0), (fd - 2, (0, 0, 0), 0), (fd + 3, (-0.4, 0.0, 0.5), -0.45), (fd + 8, LEJOS, -0.6), (F(dur) + 2, LEJOS, -0.62)):
        key(ta, f, location=q + Vector(d), rotation_euler=(0, a, 0))
    for i, f in enumerate(range(1, fd, 4)):               # ¡comida, comida!
        a_la_mesa(h, f, XH, golpe=i % 2)
        h.expresion(f, "feliz" if i % 2 else "grito")
        h.cabeza(f, -0.12 if i % 4 < 2 else 0.12, 0.05)
    a_la_mesa(h, fd + 3, XH, lean=0.12)
    h.expresion(fd + 3, "sorpresa")
    h.cabeza(fd + 5, 0.0, 0.42)                           # mira el plato
    a_la_mesa(h, fd + 12, XH, golpe=1.4, lean=0.16)
    h.expresion(fd + 12, "triste")
    h.cabeza(fd + 14, 0.0, 0.42)
    h.cabeza(F(dur), 0.0, 0.1)                            # y luego a cámara
    c.expresion(1, "picaro")
    c.cabeza(1, -0.25, 0.1)
    L = (-0.75, 0.55)
    c.pose(1, shoulders=(L, (0.2, -0.7)), elbows=(-0.35, -1.5))
    c.pose(fd - 2, shoulders=(L, (0.2, -0.7)), elbows=(-0.35, -1.5))
    c.pose(fd + 3, shoulders=((-1.35, 0.6), (0.2, -0.7)), elbows=(-0.5, -1.5))
    c.pose(fd + 8, shoulders=((-0.75, 0.15), (0.2, -0.7)), elbows=(-0.95, -1.5))
    c.expresion(fd + 4, "feliz")
    c.cabeza(fd + 9, 0.1, 0.0)
    cm = _planos(sc, [(28, [(1, (0.0, -3.5, 1.75), (-0.17, YT - 0.4, 1.42)), (fd, (0.0, -3.5, 1.75), (-0.17, YT - 0.4, 1.42)), (fd + 10, (0.0, -3.7, 1.95), (-0.15, YT - 0.3, 1.4)),
                            (F(dur), (0.0, -3.75, 1.95), (-0.15, YT - 0.3, 1.4))])])
    for i, f in enumerate(range(5, fd, 8)):
        temblor(cm, f, 3, 0.012, 90 + i)


def s_seis(sc, dur):
    """Seis tapas: Haaland lo celebra. Se abren: un guisante por plato; los aspira en medio segundo."""
    t = T["seis"]
    fs, fp = F(t["seis"]), F(t["pequenas"])
    casa()
    mesa(1.3)
    h = haaland()
    xs = [1.02 - 0.41 * i for i in range(6)]
    k = 2.05 / 1.80
    boca = Vector((0.0, YT - 0.2, 1.52))
    for i, x in enumerate(xs):
        fa = fs + round(i * (F(t["dia"]) - fs) / 6)
        q = Vector((x, YT + 0.16, TOP))
        g = pivot(f"serv{i}", (0, 0, 0))
        for o in plato(f"pl{i}", (0, 0, 0), 0.185):
            o.parent = g
        g.location = q
        ta = tapa(f"tp{i}", 0.165)
        for o in (g, ta):
            for f, e in ((1, 0.001), (fa - 1, 0.001), (fa + 2, 1.15), (fa + 4, 1.0)):
                key(o, f, scale=(e,) * 3)
        w = q + Vector((0, 0, 0.022))
        s = -1 if i % 2 else 1
        for f, d, a in ((1, (0, 0, 0), 0), (fp - 2, (0, 0, 0), 0), (fp + 2, (0.05 * s, 0.1, 0.7), 0.6 * s), (fp + 6, (0.15 * s, 0.2, 1.7), 1.8 * s), (fp + 10, (0.2 * s, 0.3, 3.2), 3.0 * s)):
            key(ta, f, location=w + Vector(d), rotation_euler=(0, a, 0))
        gu = sphere(f"guis{i}", (0, 0, 0), (0.042,) * 3, _mat("guisante", (120, 200, 60), 0.3, 0.5), None, seg=20, rings=14)
        gu.location = q + Vector((0, 0, 0.066))
        fz = fp + 15 + i
        visible(gu, fp - 2)
        key(gu, 1, location=gu.location.copy(), scale=gu.scale.copy())
        key(gu, fz, location=gu.location.copy(), scale=gu.scale.copy())
        key(gu, fz + 2, location=(q + Vector((0, 0, 0.066))).lerp(boca, 0.5) + Vector((0, 0.1, 0.12)))
        key(gu, fz + 4, location=boca, scale=gu.scale.copy())
        key(gu, fz + 5, location=boca - Vector((0, 0.2, 0)), scale=(0.001,) * 3)
    contador("n6", ["1", "2", "3", "4", "5", "6"], fs, F(t["dia"]) + 1, (0, YT - 0.4, 2.62), 0.55)
    h.expresion(1, "feliz")
    a_la_mesa(h, 1, 0.0)
    for i, f in enumerate(range(fs, fp - 1, 5)):          # palmas arriba
        up = i % 2
        h.pose(f, hips=(-1.4, -1.4), knees=(1.4, 1.4), shoulders=((-1.5 - 0.35 * up, 0.45), (-1.5 - 0.35 * up, -0.45)), elbows=(-0.9, -0.9), lean=-0.04)
        h.expresion(f, "grito" if up else "feliz")
        h.cabeza(f, 0.3 - 0.6 * up, 0.2)
        key(h.root, f, location=Vector((0, YT - 0.68, -0.36 + 0.07 * up)), rotation_euler=(0, 0, math.pi))
    a_la_mesa(h, fp + 3, 0.0, lean=0.12)
    h.expresion(fp + 3, "sorpresa")
    h.cabeza(fp + 3, 0.0, 0.35)
    h.cabeza(fp + 9, -0.4, 0.35)
    h.cabeza(fp + 13, 0.3, 0.3)
    h.cabeza(fp + 15, 0.0, 0.1)
    h.expresion(fp + 15, "grito")
    h.expresion(fp + 25, "triste")
    h.cabeza(fp + 26, 0.0, 0.0)
    cm = _planos(sc, [(28, [(1, (0.15, -3.0, 1.9), (0.0, YT - 0.3, 1.55)), (F(dur), (-0.05, -3.05, 1.95), (0.0, YT - 0.3, 1.52))])])
    temblor(cm, fp, 5, 0.03, 95)


def _donut(nombre, loc, s=1.0):
    g = pivot(nombre, (0, 0, 0))
    for nm, z, R, r, col in (("masa", 0.05, 0.1, 0.052, (226, 164, 92)), ("glasa", 0.066, 0.1, 0.049, (248, 120, 180))):
        bpy.ops.mesh.primitive_torus_add(location=(0, 0, z), major_radius=R, minor_radius=r, major_segments=40, minor_segments=18)
        o = bpy.context.active_object
        o.name = f"{nombre}_{nm}"
        o.data.materials.append(_mat(f"donut_{nm}", col, 0.35, 0.5))
        for q in o.data.polygons:
            q.use_smooth = True
        o.parent = g
    for i in range(14):
        a = i * 2.4
        o = cube(f"{nombre}_v{i}", (0.1 * math.cos(a), 0.1 * math.sin(a), 0.116), (0.014, 0.004, 0.004), _mat(f"viruta{i % 3}", ((80, 170, 250), (255, 226, 70), (255, 255, 255))[i % 3], 0.4, 0.3), g)
        o.rotation_euler = (0, 0, i * 1.3)
    g.scale = (s,) * 3
    g.location = loc
    return g


def s_azucar(sc, dur):
    """Haaland va a por el dónut: manotazo. Va a por el refresco: Cristiano lo aparta y planta el agua."""
    t = T["azucar"]
    fa, fr = F(t["azucar"]) + 3, F(t["refrescos"]) + 2
    casa()
    mesa()
    h, c = haaland(), cr7()
    xh, xc = 0.42, -0.62
    de_pie(c, (xc, YT - 0.62, 0), math.pi - 0.15)
    d = _donut("donut", (0.2, YT + 0.12, TOP + 0.02), 1.5)
    vuela(d, fa, ((0.25, 0.5, 0.35), (0.35, 1.2, 0.75), (0.3, 2.2, 1.0), (0.2, 3.6, 1.0)), 3, (1.3, 0.9, 0.4))
    b = _botella("refresco", (0.0, YT + 0.08, TOP), (110, 40, 20), (230, 40, 40), 0.8)
    fb = fa + 9
    e = b.scale.copy()
    for f, k in ((1, 0.001), (fb - 1, 0.001), (fb + 2, 1.15), (fb + 4, 1.0)):
        key(b, f, scale=e * k)
    qb = b.location.copy()
    for f, dx, a in ((1, 0, 0), (fr, 0, 0), (fr + 3, 0.45, 0.25), (fr + 6, 0.95, 0.1), (fr + 9, 1.45, 0.9), (fr + 13, 1.9, 2.2)):
        key(b, f, location=qb + Vector((dx, 0, 0 if dx < 1.4 else -0.5 * (dx - 1.4) * 4)), rotation_euler=(0, a, 0))
    w = _botella("agua", (0.0, YT + 0.08, TOP), (120, 200, 250), (250, 250, 252), 0.8)
    qw = w.location.copy()
    for o in w.children:
        visible(o, fr)
    for f, z in ((1, 2.2), (fr + 5, 2.2), (fr + 9, 0.0), (fr + 11, 0.05), (fr + 13, 0.0)):
        key(w, f, location=qw + Vector((0, 0, z)))
    # Haaland: boca abierta hacia el dónut; se queda mirando; luego hacia el refresco
    a_la_mesa(h, 1, xh)
    h.expresion(1, "grito")
    h.cabeza(1, 0.3, 0.3)
    a_la_mesa(h, fa - 1, xh, lean=0.3)
    h.cabeza(fa - 1, 0.3, 0.35)
    a_la_mesa(h, fa + 4, xh, lean=0.0)
    h.expresion(fa + 2, "sorpresa")
    h.cabeza(fa + 5, 0.1, -0.15)
    a_la_mesa(h, fb + 5, xh, lean=0.2)
    h.expresion(fb + 5, "feliz")
    h.cabeza(fb + 5, 0.45, 0.2)
    a_la_mesa(h, fr - 1, xh, lean=0.26)
    h.expresion(fr + 2, "sorpresa")
    h.cabeza(fr + 5, -0.7, 0.2)
    a_la_mesa(h, fr + 10, xh, lean=0.05)
    h.expresion(fr + 11, "triste")
    h.cabeza(fr + 12, 0.35, 0.25)
    # Cristiano: dos manotazos con el brazo de la izquierda (pantalla)
    q = (0.2, -0.7)
    c.expresion(1, "picaro")
    c.cabeza(1, -0.35, 0.15)
    for f, L, el in ((1, (-0.3, 0.9), -0.9), (fa - 3, (-0.75, 0.1), -1.3), (fa, (-0.95, 0.55), -0.25), (fa + 3, (-0.95, 1.1), -0.15), (fa + 9, (-0.4, 0.4), -0.9), (fr - 3, (-0.7, -0.1), -1.2),
                     (fr, (-0.85, 0.35), -0.3), (fr + 3, (-0.95, 0.95), -0.15), (fr + 6, (-1.5, 0.3), -0.7), (fr + 9, (-0.85, 0.3), -0.35), (fr + 18, (-0.85, 0.3), -0.35)):
        c.pose(f, shoulders=(L, q), elbows=(el, -1.5), lean=0.1 if fa - 3 < f else 0.03)
    c.expresion(fa - 1, "enfadado")
    c.expresion(fb + 6, "picaro")
    c.expresion(fr - 1, "enfadado")
    c.expresion(fr + 9, "feliz")
    c.cabeza(fr + 9, 0.0, 0.0)
    cm = _planos(sc, [(28, [(1, (0.0, -3.4, 1.8), (-0.08, YT - 0.4, 1.42)), (F(dur), (0.05, -3.5, 1.85), (-0.08, YT - 0.4, 1.42))])])
    temblor(cm, fa, 5, 0.035, 96)
    temblor(cm, fr + 9, 4, 0.03, 97)


def s_evra(sc, dur):
    """Evra llega a la mesa con la servilleta puesta. Corte: abdominales, con la servilleta puesta."""
    t = T["evra"]
    fx = F(t["acabo"]) - 1
    casa()
    ms = mesa()
    v, c = evra(), cr7()
    babero(v)
    cu = [cubierto(v, "R", "cuchillo"), cubierto(v, "L", "tenedor")]
    ms += plato("plato", (0.35, YT + 0.12, TOP), 0.34)
    hj = lechuga("hoja", (0.35, YT + 0.14, TOP + 0.03), 1.4)
    for o in ms + list(hj.children):
        visible(o, 1, fx)
    # plano 1: a la mesa
    for i, f in enumerate(range(1, fx - 14, 5)):
        a_la_mesa(v, f, 0.35, golpe=i % 2, z=-0.2)
        v.cabeza(f, 0.1 - 0.2 * (i % 2), 0.0)
    v.expresion(1, "feliz")
    fm = fx - 14
    a_la_mesa(v, fm, 0.35, lean=0.15, z=-0.2)
    v.cabeza(fm + 1, 0.0, 0.45)
    v.expresion(fm + 2, "sorpresa")
    v.cabeza(fx - 4, -0.6, 0.0)
    a_la_mesa(v, fx - 1, 0.35, lean=0.05, z=-0.2)
    de_pie(c, (-0.62, YT - 0.5, 0), math.pi - 0.15)
    key(c.root, fx - 1, location=Vector((-0.62, YT - 0.5, 0)), rotation_euler=(0, 0, math.pi - 0.15))
    c.expresion(1, "feliz")
    c.cabeza(1, -0.35, 0.05)
    c.pose(1, shoulders=((-0.75, 0.5), (0.2, -0.7)), elbows=(-0.7, -1.5))
    c.pose(fm - 4, shoulders=((-0.75, 0.5), (0.2, -0.7)), elbows=(-0.7, -1.5))
    c.pose(fm + 2, shoulders=((0.2, 0.7), (0.2, -0.7)), elbows=(-1.5, -1.5))
    c.pose(fx - 1, shoulders=((0.2, 0.7), (0.2, -0.7)), elbows=(-1.5, -1.5))
    # plano 2: abdominales de perfil; Cristiano hace sentadillas al lado, encantado
    yp = -6.3
    for i, f in enumerate(range(fx, F(dur) + 6, 5)):
        up = i % 2
        v.pose(f, hips=(-2.2, -2.2), knees=(2.05, 2.05), shoulders=((-2.0, 0.55), (-2.0, -0.55)), elbows=(-2.0, -2.0), lean=0.45 if up else -0.95)
        key(v.root, f, location=Vector((0.2, yp, -0.4)), rotation_euler=(0, 0, math.pi / 2 + 0.35))
        v.expresion(f, "dolor" if up else "grito")
        c.pose(f, hips=(-0.9 * up, -0.9 * up), knees=(1.5 * up + 0.05, 1.5 * up + 0.05), shoulders=((-1.3, 0.1), (-1.3, -0.1)), elbows=(-0.2, -0.2), lean=0.12 * up, pelvis_z=-0.2 * up)
        key(c.root, f, location=Vector((-0.95, yp - 1.1, 0)), rotation_euler=(0, 0, math.pi + 0.15))
    v.cabeza(fx, 0.35, 0.0)
    v.cabeza(F(dur) + 2, 0.35, 0.0)
    c.expresion(fx, "feliz")
    c.cabeza(fx, 0.0, 0.0)
    est = cube("esterilla", (0.3, yp, 0.012), (1.15, 0.42, 0.012), _mat("esterilla_m", (90, 200, 170), 0.8, 0.0), bevel=0.01)
    visible(est, fx)
    for o in cu:
        for q in o.children:
            visible(q, 1, fx)
    contador("abd", ["997", "998", "999", "1.000"], F(t["entrenando"]) - 3, F(dur) - 7, (0.55, yp - 1.2, 2.45), 0.6)
    cm = _planos(sc, [(28, [(1, (0.0, -3.5, 1.8), (-0.1, YT - 0.4, 1.42)), (fx - 1, (0.0, -3.7, 1.9), (-0.1, YT - 0.4, 1.4))]),
                      (28, [(fx, (0.2, -2.7, 1.45), (-0.05, yp - 0.4, 1.25)), (F(dur), (0.0, -2.6, 1.45), (-0.05, yp - 0.4, 1.25))])])
    temblor(cm, fx, 5, 0.04, 98)


def s_noche(sc, dur):
    """A oscuras, a la luz de la nevera, un chuletón en cada mano. Se enciende la luz: Cristiano estaba detrás."""
    t = T["noche"]
    fl = F(t["seis"]) - 1
    casa(balda=False)
    for n in ("sofa_base", "sofa_resp", "sofa_brazo-1", "sofa_brazo1"):
        bpy.data.objects[n].hide_render = True
    xn, yn = 0.72, -7.6
    for i, q in enumerate(nevera(xn, yn, 2)):
        if i % 3:
            comida(i, q)
    h, c = haaland(), cr7()
    de_pie(h, (0.1, yn + 0.95, 0), math.pi - 0.1)
    for lado in "RL":
        g = chuleton("chuleton" + lado)
        g.parent = h.el[lado]
        g.location = (0.03 if lado == "R" else -0.03, -0.05, -0.36)
    for i, f in enumerate(range(1, fl - 1, 4)):           # mordisco a uno y a otro
        a, b = (-1.35, -0.8) if i % 2 else (-0.8, -1.35)
        h.pose(f, shoulders=((a, -0.05), (b, 0.05)), elbows=(-1.1 if i % 2 else -1.0, -1.0 if i % 2 else -1.1))
        h.cabeza(f, -0.25 if i % 2 else 0.25, 0.1)
        h.expresion(f, "grito" if i % 4 < 2 else "feliz")
    h.pose(fl, shoulders=((-0.8, 0.0), (-0.8, 0.0)), elbows=(-1.3, -1.3))
    h.expresion(fl + 1, "sorpresa")
    h.cabeza(fl, 0.0, 0.0)
    h.pose(fl + 5, shoulders=((-0.8, 0.05), (-0.8, -0.05)), elbows=(-1.3, -1.3), lean=-0.05)
    h.cabeza(fl + 7, 0.75, -0.05)                         # mira de reojo
    h.pose(fl + 12, shoulders=((0.55, 0.35), (0.55, -0.35)), elbows=(-0.5, -0.5), lean=-0.05)      # esconde la carne a la espalda
    h.cabeza(fl + 14, 0.0, 0.0)
    h.expresion(fl + 13, "feliz")
    h.pose(F(dur) + 3, shoulders=((0.55, 0.35), (0.55, -0.35)), elbows=(-0.5, -0.5), lean=-0.05)
    de_pie(c, (-0.92, yn + 0.55, 0), math.pi - 0.3)
    q = c.root.location.copy()
    for f, z in ((1, -9), (fl - 1, -9), (fl, 0), (F(dur) + 2, 0)):      # no se le ve hasta que se enciende la luz
        key(c.root, f, location=Vector((q.x, q.y, z)))
    brazos_cruzados(c, 1)
    c.expresion(1, "enfadado")
    c.cabeza(1, -0.45, 0.0)
    c.cabeza(fl + 14, -0.45, 0.0)
    c.cabeza(fl + 18, 0.2, 0.0)
    bg = sc.world.node_tree.nodes["Background"]
    for f, col, fu in ((1, (70, 100, 210), 0.1), (fl - 1, (70, 100, 210), 0.1), (fl, (255, 240, 224), 0.3)):
        bg.inputs[0].default_value, bg.inputs[1].default_value = (*srgb(*col)[:3], 1), fu
        bg.inputs[0].keyframe_insert("default_value", frame=f)
        bg.inputs[1].keyframe_insert("default_value", frame=f)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]:
        e, co = o.data.energy, tuple(o.data.color)
        for f, k, cc in ((1, 0.1, (0.4, 0.55, 1.0)), (fl - 1, 0.1, (0.4, 0.55, 1.0)), (fl, 1.0, co)):
            o.data.energy, o.data.color = e * k, cc
            o.data.keyframe_insert("energy", frame=f)
            o.data.keyframe_insert("color", frame=f)
    bpy.ops.object.light_add(type="AREA", location=(xn, yn + 0.45, 1.5), rotation=(math.radians(90), 0, math.pi + 0.9))
    L = bpy.context.active_object                         # la luz de la nevera
    L.data.energy, L.data.size, L.data.color = 70, 0.9, (1.0, 0.95, 0.8)
    for n in ("ventana_c",):
        b = bpy.data.materials[n].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value = (*srgb(20, 34, 90)[:3], 1)
    cm = _planos(sc, [(28, [(1, (0.35, -3.6, 1.7), (0.15, yn + 0.5, 1.45)), (fl - 1, (0.2, -3.5, 1.7), (0.1, yn + 0.5, 1.45)), (fl + 5, (0.0, -3.05, 1.65), (-0.05, yn + 0.5, 1.4)),
                            (F(dur), (0.0, -2.95, 1.65), (-0.05, yn + 0.5, 1.4))])])
    temblor(cm, fl, 6, 0.045, 99)


def s_cierre(sc, dur):
    """Cristiano señala a cámara con el plato delante; baja la tapa y Haaland vuelve a coger los cubiertos."""
    t = T["cierre"]
    n = F(dur)
    h, c = _comedor()
    g = lechuga("hoja", (XH, YT + 0.14, TOP + 0.03), 1.5)
    del g
    ta = tapa("tapa", 0.33)
    q = Vector((XH, YT + 0.12, TOP + 0.025))
    up = Vector(LEJOS)
    for f, d, a in ((1, up, -0.62), (n - 13, up, -0.62), (n - 8, (-0.4, 0.0, 0.42), -0.3), (n - 5, (0, 0, 0), 0), (n + 2, (0, 0, 0), 0)):
        key(ta, f, location=q + Vector(d), rotation_euler=(0, a, 0))
    a_la_mesa(h, 1, XH, golpe=1.2, lean=0.1)
    h.expresion(1, "triste")
    h.cabeza(1, 0.0, 0.4)
    h.cabeza(F(t["cuanto"]) + 4, 0.0, 0.3)
    h.cabeza(F(t["aguantarias"]) + 4, 0.0, 0.0)
    a_la_mesa(h, n - 10, XH, golpe=1.2, lean=0.08)
    a_la_mesa(h, n, XH, golpe=0)                          # como en el primer fotograma del gancho
    h.expresion(n - 9, "triste")
    h.expresion(n - 3, "grito")
    h.cabeza(n, -0.12, 0.05)
    c.expresion(1, "feliz")
    c.cabeza(1, 0.0, 0.0)
    ar = (-0.75, 0.15)
    f1 = F(t["tu"])
    c.pose(1, shoulders=(ar, (0.2, -0.7)), elbows=(-0.95, -1.5))
    for f in (f1 + 2, n - 13):                            # señala a cámara
        c.pose(f, shoulders=(ar, (-1.4, 0.3)), elbows=(-0.95, -0.1))
    c.pose(n - 5, shoulders=((-0.75, 0.55), (0.2, -0.7)), elbows=(-0.35, -1.5))
    c.pose(n + 2, shoulders=((-0.75, 0.55), (0.2, -0.7)), elbows=(-0.35, -1.5))
    c.expresion(f1 + 2, "picaro")
    c.cabeza(n - 9, 0.0, 0.05)
    c.cabeza(n - 4, -0.25, 0.1)
    cm = _planos(sc, [(28, [(1, (0.0, -3.6, 2.05), (-0.15, YT - 0.3, 1.8)), (n - 9, (0.0, -3.5, 2.0), (-0.16, YT - 0.35, 1.8)), (n, (0.0, -3.5, 1.75), (-0.17, YT - 0.4, 1.42))])])
    temblor(cm, n - 5, 3, 0.015, 100)


ESCENAS = {"gancho": s_gancho, "seis": s_seis, "azucar": s_azucar, "evra": s_evra, "noche": s_noche, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¿AGUANTARÍA?", "amarillo", T["gancho"]["aguantaria"], T["gancho"]["dieta"] - 0.05)],
    "seis": [("PERO PEQUEÑAS", "blanco", T["seis"]["pequenas"], None)],
    "azucar": [("SIN AZÚCAR", "rojo", T["azucar"]["azucar"], T["azucar"]["refrescos"] - 0.15), ("SIN REFRESCOS", "rojo", T["azucar"]["refrescos"], None)],
    "evra": [("INVITADO A COMER", "blanco", T["evra"]["comer"], T["evra"]["acabo"] - 0.1)],
    "noche": [("¡6 MINUTOS!", "amarillo", T["noche"]["seis"], None)],
    "cierre": [("¿CUÁNTO AGUANTARÍAS?", "amarillo", T["cierre"]["cuanto"], None)],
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
