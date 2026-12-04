"""«¿Y si Texas y California fueran de México?»: le devolvemos a México dos estados y miramos su fútbol.

Escenas: el mapa de México y Estados Unidos en el césped (Texas y California se levantan y se vuelven verdes),
1848 (México pierde más de la mitad de su territorio), las 3 sedes mexicanas del Mundial 2026, Texas (Houston y
Dallas), California (Los Ángeles y San Francisco: 7 sedes), los partidos (13 → 43; EE. UU. 78 → 48), los jugadores
(Donovan, Dempsey, Pepi y McKennie) y el cierre (octavos: ¿con ellos, más lejos?).

Formato: jugadores genéricos con los colores de las dos selecciones (no son réplicas), trofeo estilizado, mapa
simplificado (contornos aproximados), rótulos grandes abajo y subtítulo arriba. Estilo «vinilo» del canal.

Uso: B3D_ESTILO=vinilo python -m ytauto.b3d.video_mexico SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_mexico --rotulos SALIDA_DIR ESCENA
     python -m ytauto.b3d.video_mexico --comprobar          (polígonos simples y bordes compartidos)
Guion y voz: guiones/100_mexico_texas_california.yaml (tiempos de las palabras medidos con Whisper)."""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import video_bernabeu as vb
from . import video_iberia as vi
from . import video_maldicion as vm
from . import video_temblor as vt
from .core import key, srgb
from .pulido import finalizar
from .video_iberia import _losa, _mat, cambiar, de_pie, fiesta, numero, oro_m, placa, temblar
from .video_maldicion import _metal, _torno, aparecer, confeti_desde, copa_mundo, oculto, temblor
from .video_penalti import FPS, F, vida
from .video_piscina import brazos_arriba
from .video_temblor import _caja, _vacio, camara, jarras, manos_cabeza, mirar_a

OUT = "/tmp"

# ------------------------------------------------------------------ datos (comprobados el 4-dic-2026)
# 1848: Tratado de Guadalupe Hidalgo; con Texas, México perdió algo más de la mitad de su territorio.
# Mundial 2026 (104 partidos): México 13 (Ciudad de México 5, Guadalajara 4, Monterrey 4); EE. UU. 78, de ellos
# Dallas 9 (la sede con más, con una semifinal), Houston 7, Los Ángeles 8 y San Francisco (Santa Clara) 6.
# 13 + 30 = 43 y 78 − 30 = 48. Donovan (Ontario, California) y Dempsey (Nacogdoches, Texas): 57 goles cada uno,
# récord de EE. UU.; Pepi (El Paso) y McKennie (Little Elm) son texanos. México cayó en octavos.
VERDE = (0, 122, 72)
ROJO_MX = (206, 17, 38)
BLANCO = (248, 248, 250)
NAVY = (24, 36, 90)
ROJO_US = (200, 24, 44)
AZUL_US = (40, 66, 146)                    # tierra de EE. UU. (más oscura que el mar)
AZUL_CLARO = (122, 162, 242)               # la pieza que se levanta, resaltada
GRIS = (206, 200, 188)
MAR = (92, 170, 228)
MEXUS = [VERDE, BLANCO, ROJO_MX, NAVY, VERDE, ROJO_US, BLANCO, VERDE]
ASIENTOS = ((0, 104, 62), (236, 236, 240), (180, 20, 36))
vb.KITS.setdefault("mex", dict(kit=VERDE, pantalon=BLANCO, medias=ROJO_MX, ribete=BLANCO))
vb.KITS.setdefault("usa", dict(kit=BLANCO, pantalon=NAVY, medias=BLANCO, ribete=ROJO_US))

# ------------------------------------------------------------------ mapa (lon, lat) → césped
K = 0.15                                   # metros por grado de latitud
LON0, LAT0 = -104.0, 30.0
CL = math.cos(math.radians(LAT0))
MAPA_Y = -6.0
Z_MAR, Z_TIERRA = 0.06, 0.14
ZT = Z_MAR + Z_TIERRA


def xy(lon, lat):
    """La cámara mira a −y: el oeste (el Pacífico) sale a la izquierda (+x) y el norte, al fondo (−y)."""
    return (-(lon - LON0) * K * CL, MAPA_Y - (lat - LAT0) * K)


# Río Bravo, de El Paso a la desembocadura
RIO = [(-106.53, 31.78), (-106.0, 31.35), (-105.0, 30.65), (-104.4, 29.55), (-103.7, 29.2), (-103.1, 28.97),
       (-102.7, 29.6), (-102.3, 29.88), (-101.5, 29.8), (-100.9, 29.36), (-100.5, 28.7), (-99.5, 27.5),
       (-99.1, 26.55), (-98.25, 26.1), (-97.5, 25.9), (-97.15, 25.96)]
TX_NORTE = [(-100.0, 36.5), (-100.0, 34.56), (-99.2, 34.37), (-98.1, 34.1), (-96.9, 33.85), (-95.8, 33.87),
            (-95.0, 33.86), (-94.48, 33.64), (-94.04, 33.55), (-94.04, 31.99), (-93.82, 31.2), (-93.6, 30.6),
            (-93.84, 29.69)]
TX_COSTA = [(-94.7, 29.35), (-95.1, 29.1), (-96.3, 28.4), (-97.2, 27.7), (-97.4, 27.0), (-97.35, 26.4)]
TEXAS = [(-103.04, 36.5)] + TX_NORTE + TX_COSTA + RIO[::-1] + [(-106.62, 32.0), (-103.06, 32.0)]

FRONTERA_O = [(-117.12, 32.53), (-114.72, 32.72), (-114.82, 32.49), (-111.07, 31.33), (-108.21, 31.33),
              (-108.21, 31.78)]
MX_GOLFO = [(-97.45, 25.0), (-97.75, 23.8), (-97.85, 22.25), (-97.4, 20.95), (-96.75, 20.2), (-96.13, 19.2),
            (-95.75, 18.77), (-95.0, 18.6), (-94.4, 18.15), (-92.65, 18.55), (-91.8, 18.65), (-90.72, 19.35),
            (-90.53, 19.85), (-90.4, 20.86), (-89.66, 21.28), (-88.15, 21.6), (-87.05, 21.6), (-86.8, 21.16),
            (-87.46, 20.21), (-87.5, 19.3), (-87.83, 18.27), (-88.3, 18.5)]
MX_SUR = [(-89.15, 17.82), (-90.45, 17.82), (-90.45, 16.07), (-91.73, 16.07), (-92.1, 15.2), (-92.23, 14.53)]
MX_PACIFICO = [(-93.8, 15.93), (-95.2, 16.17), (-96.13, 15.73), (-97.07, 15.86), (-98.2, 16.25), (-99.9, 16.85),
               (-101.55, 17.64), (-102.2, 17.95), (-103.35, 18.27), (-104.3, 19.05), (-105.1, 19.55),
               (-105.7, 20.4), (-105.4, 20.7), (-105.3, 21.54), (-105.75, 22.53), (-106.42, 23.2),
               (-107.92, 24.63), (-109.05, 25.6), (-109.5, 26.7), (-110.9, 27.92), (-111.95, 28.82),
               (-112.68, 29.9), (-113.1, 30.7), (-113.54, 31.31), (-114.5, 31.69), (-114.8, 31.85)]
BAJA_GOLFO = [(-114.84, 31.02), (-114.64, 30.35), (-114.4, 29.8), (-113.56, 28.95), (-112.27, 27.34),
              (-111.98, 26.89), (-111.35, 26.01), (-110.31, 24.14), (-109.42, 23.4), (-109.92, 22.88)]
BAJA_PACIFICO = [(-110.22, 23.45), (-111.1, 24.3), (-112.1, 24.79), (-112.12, 25.19), (-112.48, 26.25),
                 (-113.57, 26.72), (-114.29, 27.14), (-115.08, 27.85), (-114.05, 27.97), (-114.3, 28.67),
                 (-114.85, 29.42), (-115.73, 30.06), (-115.95, 30.48), (-116.6, 31.85), (-117.05, 32.33)]
MEXICO = FRONTERA_O + RIO + MX_GOLFO + MX_SUR + MX_PACIFICO + BAJA_GOLFO + BAJA_PACIFICO

CA_ESTE = [(-120.0, 42.0), (-120.0, 39.0), (-114.63, 35.0), (-114.15, 34.3), (-114.6, 33.5), (-114.72, 32.72)]
CALIFORNIA = [(-124.21, 42.0)] + CA_ESTE + [
    (-117.12, 32.53), (-117.25, 32.85), (-117.4, 33.2), (-118.0, 33.65), (-118.42, 33.75), (-118.5, 34.03),
    (-119.2, 34.15), (-120.47, 34.45), (-120.65, 34.9), (-120.87, 35.37), (-121.9, 36.3), (-121.9, 36.6),
    (-122.0, 36.96), (-122.5, 37.5), (-122.51, 37.78), (-123.0, 38.0), (-123.7, 38.95), (-123.8, 39.8),
    (-124.4, 40.44), (-124.15, 40.8), (-124.2, 41.75)]
# lo demás que cedió México en 1848 (Nevada, Utah, Arizona, Nuevo México y trozos de Colorado y Wyoming), aproximado
CESION = [(-120.0, 42.0), (-106.5, 42.0), (-106.0, 38.5), (-103.0, 37.0), (-103.04, 36.5), (-103.06, 32.0),
          (-106.62, 32.0), (-106.53, 31.78), (-108.21, 31.78), (-108.21, 31.33), (-111.07, 31.33),
          (-114.82, 32.49)] + CA_ESTE[::-1][:-1]
US_RESTO = [
    (-124.7, 49.0), (-95.15, 49.0), (-95.15, 49.38), (-94.6, 48.7), (-93.0, 48.6), (-91.5, 48.1), (-90.0, 48.1),
    (-89.68, 47.96), (-90.33, 47.75), (-91.67, 47.02), (-92.1, 46.78),                       # orilla del Superior
    (-90.8, 46.95), (-90.4, 46.6), (-89.3, 46.87), (-88.3, 47.0), (-87.4, 46.55), (-86.65, 46.42), (-85.98, 46.67),
    (-84.95, 46.77), (-84.6, 46.5), (-84.5, 46.48), (-84.5, 45.95),
    (-85.6, 46.05), (-86.6, 45.85), (-87.55, 45.35), (-87.75, 44.3), (-87.75, 43.3), (-87.85, 42.6),  # Michigan
    (-87.6, 41.88), (-87.25, 41.62), (-86.6, 41.9), (-86.25, 42.5), (-86.25, 43.3), (-86.45, 43.9), (-86.0, 44.8),
    (-85.1, 45.6), (-84.75, 45.78), (-84.5, 45.72),
    (-84.5, 30.05), (-85.0, 29.65), (-85.66, 30.12), (-86.5, 30.4), (-87.2, 30.35), (-88.5, 30.35),
    (-89.4, 30.2), (-89.1, 29.3), (-89.3, 29.0), (-90.1, 29.15), (-91.3, 29.3), (-92.3, 29.55)] + \
    TX_NORTE[::-1] + [(-103.04, 36.5), (-103.0, 37.0), (-106.0, 38.5), (-106.5, 42.0), (-120.0, 42.0),
                      (-124.21, 42.0), (-124.5, 42.8), (-124.0, 44.0), (-124.0, 46.2), (-124.1, 47.0),
                      (-124.7, 48.4)]
CANADA = [(-124.7, 49.0), (-125.4, 49.7), (-126.5, 50.2), (-126.5, 50.5), (-84.5, 50.5), (-84.5, 46.55),
          (-84.6, 46.55), (-84.65, 46.95), (-84.9, 47.95), (-86.4, 48.72), (-88.25, 48.85), (-89.25, 48.38),
          (-89.68, 47.96), (-90.0, 48.1), (-91.5, 48.1), (-93.0, 48.6), (-94.6, 48.7), (-95.15, 49.38),
          (-95.15, 49.0)]
CENTRO_AM = [(-88.3, 18.5), (-88.2, 17.5), (-88.3, 16.4), (-88.6, 15.85), (-87.9, 15.85), (-86.8, 15.8),
             (-85.9, 15.98), (-84.5, 15.8), (-84.5, 13.5), (-89.3, 13.5), (-89.83, 13.57), (-91.4, 13.95)] + \
    MX_SUR[::-1]
BORDE = (-126.5, 13.5, -84.5, 50.5)        # lon0, lat0, lon1, lat1 del tablero

PIEZAS = {"mx": MEXICO, "us": US_RESTO, "tx": TEXAS, "ca": CALIFORNIA, "ces": CESION}

# sedes del Mundial 2026 (estadio aproximado)
SEDES = {"cdmx": (-99.15, 19.3), "gdl": (-103.46, 20.68), "mty": (-100.24, 25.67), "hou": (-95.41, 29.68),
         "dal": (-97.09, 32.75), "la": (-118.34, 33.95), "sf": (-121.97, 37.4)}


def tierra(pts):
    return [xy(*p) for p in pts]


# ------------------------------------------------------------------ comprobación de polígonos
def _cruza(a, b, c, d):
    def o(p, q, r):
        v = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return (v > 1e-12) - (v < -1e-12)
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def comprobar():
    ok = True
    todos = dict(PIEZAS, canada=CANADA, centroam=CENTRO_AM)
    for nm, pts in todos.items():
        n = len(pts)
        rep = {p for p in pts if pts.count(p) > 1}
        if rep:
            print(nm, "puntos repetidos", rep)
            ok = False
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                c, d = pts[j], pts[(j + 1) % n]
                if _cruza(a, b, c, d):
                    print(nm, "se cruza:", a, b, "con", c, d)
                    ok = False
    # bordes compartidos: cada arista interior debe estar en dos piezas
    aristas = {}
    for nm, pts in todos.items():
        for i in range(len(pts)):
            e = frozenset((pts[i], pts[(i + 1) % len(pts)]))
            aristas.setdefault(e, []).append(nm)
    lon0, lat0, lon1, lat1 = BORDE
    for nm, pts in todos.items():
        for p in pts:
            if not (lon0 - 1e-9 <= p[0] <= lon1 + 1e-9 and lat0 - 1e-9 <= p[1] <= lat1 + 1e-9):
                print(nm, "fuera del tablero", p)
                ok = False
    dobles = sum(1 for v in aristas.values() if len(v) == 2)
    print("aristas compartidas:", dobles, "| OK" if ok else "| HAY ERRORES")
    for nm, pts in todos.items():
        a = 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                      for i in range(len(pts)))
        print(f"  {nm}: {len(pts)} vértices, área {abs(a):.1f} grados²")
    return ok


# ------------------------------------------------------------------ tablero
def _losa_c(nombre, pts, z0, alto, m, parent=None, bisel=0.012):
    """Losa con el origen en el centro de su caja: se puede levantar o escalar en su sitio."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    o = _losa(nombre, [(x - cx, y - cy) for x, y in pts], z0, alto, m, None, bisel)
    o.location = (cx, cy, 0.0)
    if parent is not None:
        o.parent = parent
    return o


def tablero(antes=False):
    """El mapa. antes=True: Texas, California y la cesión todavía son de México (verdes). Devuelve
    (raíz, {clave: losa}, {clave: material})."""
    root = _vacio("tablero")
    lon0, lat0, lon1, lat1 = BORDE
    (x0, y0), (x1, y1) = xy(lon0, lat0), xy(lon1, lat1)
    _caja("mar", ((x0 + x1) / 2, (y0 + y1) / 2, Z_MAR / 2), (abs(x1 - x0), abs(y1 - y0), Z_MAR),
          _mat("mar", MAR, 0.3, 0.5), root, bisel=0.04)
    gris = _mat("tierra_gris", GRIS, 0.6, 0.2)
    _losa("canada", tierra(CANADA), Z_MAR, Z_TIERRA, gris, root)
    _losa("centroam", tierra(CENTRO_AM), Z_MAR, Z_TIERRA, gris, root)
    piezas, ms = {}, {}
    for clave, pts in PIEZAS.items():
        verde = clave == "mx" or (antes and clave in ("tx", "ca", "ces"))
        m = _mat("tierra_" + clave, VERDE if verde else AZUL_US, 0.4, 0.5)
        piezas[clave] = _losa_c("pieza_" + clave, tierra(pts), Z_MAR, Z_TIERRA, m, root)
        ms[clave] = m
    return root, piezas, ms


def color_a(m, f0, f1, c0, c1):
    """El color base del material pasa de c0 (hasta f0) a c1 (desde f1)."""
    b = m.node_tree.nodes["Principled BSDF"]
    for f, c in ((f0, c0), (f1, c1)):
        b.inputs["Base Color"].default_value = (*srgb(*c), 1)
        b.inputs["Base Color"].keyframe_insert("default_value", frame=f)


def levantar(o, f0, f1, alto=0.3):
    """La losa sube en f0 (con un pequeño balanceo arriba) y cae de golpe en f1."""
    l0 = Vector(o.location)
    key(o, f0 - 1, location=l0)
    key(o, f0 + 5, location=l0 + Vector((0, 0, alto * 1.1)))
    if f1 - f0 > 12:
        key(o, f0 + 9, location=l0 + Vector((0, 0, alto)))
        key(o, f1 - 2, location=l0 + Vector((0, 0, alto * 1.05)))
    key(o, f1 + 3, location=l0 - Vector((0, 0, 0.02)))
    key(o, f1 + 6, location=l0)


# ------------------------------------------------------------------ atrezo
def _oro_pin():
    m = bpy.data.materials.get("pin_oro")
    if m is None:
        m = _metal("pin_oro", (255, 200, 60), 0.22)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*srgb(255, 190, 40), 1)
        b.inputs["Emission Strength"].default_value = 0.35
    return m


def sede(nombre, lonlat, dur, t_in=None, s=1.0, z=ZT):
    """Estadio en miniatura (gradas rojas, césped y muro blanco) con una chincheta dorada encima."""
    x, y = xy(*lonlat)
    root = _vacio(nombre, (x, y, z))
    grada = _mat("sede_grada", (214, 40, 52), 0.4, 0.4)
    blanco = _mat("sede_blanco", (246, 246, 248), 0.35, 0.5)
    verde = _mat("sede_cesped", (70, 176, 76), 0.6, 0.1)
    for nm, perfil, m in (("_grada", [(0.075, 0.012), (0.118, 0.066), (0.128, 0.066), (0.128, 0.0), (0.075, 0.0),
                                       (0.075, 0.012)], grada),
                          ("_muro", [(0.128, 0.0), (0.136, 0.0), (0.136, 0.074), (0.128, 0.074), (0.128, 0.0)],
                           blanco),
                          ("_campo", [(0.0, 0.0), (0.077, 0.0), (0.077, 0.013), (0.0, 0.013)], verde)):
        o = _torno(nombre + nm, perfil, m, 40, parent=root)
        o.scale = (1.3, 1.0, 1.0)
    pin = _vacio(nombre + "_pin", (0, 0, 0.17), root)
    oro = _oro_pin()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, 0, 0.095), segments=24, ring_count=12)
    bo = bpy.context.active_object
    bo.name = nombre + "_bola"
    bo.data.materials.append(oro)
    bo.parent = pin
    bpy.ops.mesh.primitive_cone_add(radius1=0.042, radius2=0.0, depth=0.1, location=(0, 0, 0.04),
                                    rotation=(math.pi, 0, 0))
    co = bpy.context.active_object
    co.name = nombre + "_punta"
    co.data.materials.append(oro)
    co.parent = pin
    for o in (bo, co):
        for p in o.data.polygons:
            p.use_smooth = True
    if t_in is None:
        root.scale = (s, s, s)
    else:
        aparecer(root, F(t_in), s)
    fase = (x * 7 + y * 3) % 6.28
    for f in range(1, F(dur) + 2, 6):
        key(pin, f, location=(0, 0, 0.17 + 0.018 * math.sin(f / 5 + fase)))
    return root


def latido(o, f, s=1.0, k=1.35):
    """Pulso de escala (para señalar algo que ya está)."""
    key(o, f - 1, scale=(s,) * 3)
    key(o, f + 3, scale=(s * k,) * 3)
    key(o, f + 8, scale=(s,) * 3)


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(MEXUS, ASIENTOS, brazos=brazos, botes=list(botes))


# ------------------------------------------------------------------ personajes
def mexicano(n, num="10", pelo="pinchos", pelo_col=(30, 22, 16), piel=(196, 140, 100), ojos=(70, 46, 26)):
    return vb.jugador(n, "mex", num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=ojos)


def estadounidense(n, num="10", pelo="raya", pelo_col=(120, 80, 40), piel=(240, 200, 170), ojos=(80, 110, 140)):
    return vb.jugador(n, "usa", num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=ojos)


# los cuatro (aspecto genérico: no son réplicas)
CUATRO = {
    "donovan": dict(num="10", pelo="raya", pelo_col=(150, 110, 70), piel=(236, 196, 164), ojos=(80, 110, 140)),
    "dempsey": dict(num="8", pelo="rapado", pelo_col=(60, 40, 25), piel=(232, 190, 156), ojos=(90, 70, 50)),
    "pepi": dict(num="9", pelo="pinchos", pelo_col=(30, 22, 16), piel=(204, 154, 112), ojos=(60, 40, 24)),
    "mckennie": dict(num="15", pelo="rizos", pelo_col=(236, 212, 140), piel=(150, 100, 70), ojos=(60, 40, 24)),
}


def uno_de_los_cuatro(n, equipo="usa"):
    d = CUATRO[n]
    return vb.jugador(n, equipo, d["num"], pelo=d["pelo"], pelo_col=d["pelo_col"], piel=d["piel"], ojos=d["ojos"])


def a_mexico(p, f, dur=4):
    """La equipación pasa de la de EE. UU. a la de México entre f y f + dur."""
    for suf, c0, c1 in (("_cam", BLANCO, VERDE), ("_pant", NAVY, BLANCO), ("_medias", BLANCO, ROJO_MX),
                        ("_ribete", ROJO_US, BLANCO)):
        m = bpy.data.materials.get(p.n + suf)
        if m is not None:
            color_a(m, f, f + dur, c0, c1)


def triste(p, f):
    p.expresion(f, "triste")
    p.pose(f, shoulders=((0.15, 0.08), (0.15, -0.08)), elbows=(-0.1, -0.1), lean=0.12)
    p.cabeza(f, 0.0, -0.3, 0.0)


def senalar(p, f, lado="R"):
    if lado == "R":
        p.pose(f, shoulders=((0.05, 0.12), (-1.3, -0.5)), elbows=(-0.2, -0.1))
    else:
        p.pose(f, shoulders=((-1.3, 0.5), (0.05, -0.12)), elbows=(-0.1, -0.2))


def saltito(p, f, loc, yaw, alto=0.14):
    loc = Vector(loc)
    key(p.root, f - 1, location=loc, rotation_euler=(0, 0, yaw))
    key(p.root, f + 3, location=loc + Vector((0, 0, alto)), rotation_euler=(0, 0, yaw))
    key(p.root, f + 7, location=loc, rotation_euler=(0, 0, yaw))


# ------------------------------------------------------------------ escenas
MX_SUR_P = Vector((*xy(-116.5, 18.0), ZT))      # en el Pacífico, al suroeste: no tapa nada importante
US_NORTE_P = Vector((*xy(-100.0, 44.3), ZT))    # Dakota del Sur


def _cam_mapa(sc, dur, extra=()):
    return camara(sc, "c1", [(1, (0.2, 0.3, 7.3), (0.18, -4.85, 0.3)),
                             (F(dur), (0.15, -0.3, 6.95), (0.12, -4.95, 0.35))] + list(extra), lens=30)


def s_gancho(sc, dur):
    """Texas (0,35) y California (0,83) se levantan; en «México» (1,79) se vuelven verdes y caen; el mexicano lo
    celebra y el estadounidense se lleva las manos a la cabeza. En «fútbol» salen las 7 sedes."""
    root, pz, ms = tablero()
    f_mx = F(1.79)
    for clave, t in (("tx", 0.35), ("ca", 0.83)):
        levantar(pz[clave], F(t), f_mx + 2, 0.5)
        color_a(ms[clave], F(t), F(t) + 4, AZUL_US, AZUL_CLARO)    # se ilumina al subir
        color_a(ms[clave], f_mx, f_mx + 3, AZUL_CLARO, VERDE)
    for k, (nm, ll) in enumerate(SEDES.items()):
        sede("sede_" + nm, ll, dur, 2.59 + 0.05 * k, 1.25)
    mx = mexicano("mx")
    us = estadounidense("us")
    cam = (0.2, 0.3)
    ym, yu = mirar_a(MX_SUR_P, cam), mirar_a(US_NORTE_P, cam)
    de_pie(mx, MX_SUR_P, ym)
    de_pie(us, US_NORTE_P, yu)
    mx.expresion(1, "picaro")
    jarras(mx, F(0.3))
    mx.cabeza(F(0.5), 0.35, 0.1, 0.0)
    mx.cabeza(F(1.6), 0.0, 0.0, 0.0)
    mx.expresion(f_mx + 2, "grito")
    fiesta(mx, f_mx + 3, F(dur) + 4, MX_SUR_P, ym, 0.14)
    vida(mx, dur, 601)
    us.expresion(1, "neutral")
    us.cabeza(F(0.5), -0.3, 0.05, 0.0)
    us.cabeza(F(1.5), 0.0, 0.0, 0.0)
    manos_cabeza(us, f_mx + 2)
    us.expresion(f_mx + 2, "sorpresa")
    temblar(us, f_mx + 4, F(dur) + 2, US_NORTE_P, yu, 0.02, 3)
    vida(us, dur, 602, skip=[(1.7, 2.2)])
    estadio(brazos=0.45, botes=[(1.85, 99, 0.15)])
    cm = _cam_mapa(sc, dur)
    temblor(cm, f_mx + 5, 8, 0.05, 2)


def s_historia(sc, dur):
    """Antes de 1848 todo era verde; en «perdió» (3,73) Texas, California y la cesión se levantan, se vuelven
    azules y caen. El mexicano se queda triste."""
    root, pz, ms = tablero(antes=True)
    ano = numero("ano", "1848", (0.2, -2.55, 0.95), 0.8, oro_m())
    ano.rotation_euler.x = math.pi / 2 - 0.9                 # inclinado hacia la cámara, que mira desde arriba
    aparecer(ano, F(0.45))
    key(ano, F(1.95), scale=(1, 1, 1))
    key(ano, F(2.12), scale=(0.001, 0.001, 0.001))
    f_p = F(3.73)
    for k, clave in enumerate(("tx", "ces", "ca")):
        levantar(pz[clave], f_p - 4 + 2 * k, F(4.25) + 2 * k, 0.26)
        color_a(ms[clave], f_p + 2 * k, f_p + 4 + 2 * k, VERDE, AZUL_US)
    mx = mexicano("mx")
    us = estadounidense("us")
    cam = (0.2, 0.3)
    ym, yu = mirar_a(MX_SUR_P, cam), mirar_a(US_NORTE_P, cam)
    de_pie(mx, MX_SUR_P, ym)
    de_pie(us, US_NORTE_P, yu)
    mx.expresion(1, "feliz")
    us.expresion(1, "picaro")
    # «la guerra»: se miran, enfadados
    f_g = F(2.19)
    for p, a, b, y0 in ((mx, MX_SUR_P, US_NORTE_P, ym), (us, US_NORTE_P, MX_SUR_P, yu)):
        y1 = y0 + 0.5 * math.atan2(math.sin(mirar_a(a, b) - y0), math.cos(mirar_a(a, b) - y0))
        key(p.root, f_g - 2, location=a, rotation_euler=(0, 0, y0))
        key(p.root, f_g + 5, location=a, rotation_euler=(0, 0, y1))
        p.expresion(f_g, "enfadado")
        key(p.root, f_p - 1, location=a, rotation_euler=(0, 0, y1))
        key(p.root, f_p + 6, location=a, rotation_euler=(0, 0, y0))
        jarras(p, f_g + 2)
    us.expresion(f_p + 4, "feliz")
    saltito(us, F(4.3), US_NORTE_P, yu, 0.12)
    triste(mx, f_p + 6)
    mx.reposo(f_p + 6)
    triste(mx, f_p + 8)
    vida(mx, dur, 611)
    vida(us, dur, 612)
    estadio(brazos=0.35)
    _cam_mapa(sc, dur)


def s_sedes(sc, dur):
    """La copa del Mundial sale sobre el golfo y, una a una, las 3 sedes mexicanas."""
    root, pz, ms = tablero()
    c = copa_mundo("copa", (*xy(-91.8, 24.6), ZT), 1.15)
    aparecer(c, F(0.33), 1.15)
    for f in range(1, F(dur) + 2, 3):
        key(c, f, rotation_euler=(0, 0, f / 14))
    for nm, t in (("cdmx", 2.89), ("gdl", 3.79), ("mty", 4.47)):
        sede("sede_" + nm, SEDES[nm], dur, t, 1.6)
    mx = mexicano("mx")
    mx.root.scale = (0.8,) * 3
    lp = Vector((*xy(-112.8, 25.0), ZT))                 # en el Pacífico, junto a Baja California
    yp = mirar_a(lp, (-0.3, -0.9))
    de_pie(mx, lp, yp)
    mx.expresion(1, "feliz")
    jarras(mx, F(0.2))
    senalar(mx, F(1.95), "L")
    mx.expresion(F(2.0), "picaro")
    for t in (2.89, 3.79, 4.47):
        saltito(mx, F(t), lp, yp, 0.12)
    mx.reposo(F(2.85))
    brazos_arriba(mx, F(4.5), 2.2)
    mx.expresion(F(4.5), "grito")
    vida(mx, dur, 621)
    estadio(brazos=0.4, botes=[(2.9, 99, 0.12)])
    camara(sc, "c1", [(1, (-0.15, -0.6, 4.7), (-0.25, -5.15, 0.25)),
                      (F(dur), (-0.2, -1.0, 4.45), (-0.25, -5.15, 0.25))], lens=30)


def s_texas(sc, dur):
    """Texas se vuelve verde (0,43); salen Houston (1,21) y Dallas (1,75); «9» sobre Dallas (2,73) y, en
    «semifinal» (3,83), la copa y confeti."""
    root, pz, ms = tablero()
    for nm in ("cdmx", "gdl", "mty"):
        sede("sede_" + nm, SEDES[nm], dur, None, 1.45)
    levantar(pz["tx"], F(0.43), F(0.75), 0.3)
    color_a(ms["tx"], F(0.6), F(0.75), AZUL_US, VERDE)
    sede("sede_hou", SEDES["hou"], dur, 1.21, 1.45)
    dal = sede("sede_dal", SEDES["dal"], dur, 1.75, 1.45)
    xd, yd = xy(*SEDES["dal"])
    nueve = numero("nueve", "9", (xd, yd - 0.05, 0.95), 0.5, oro_m())
    aparecer(nueve, F(2.73))
    latido(dal, F(2.73), 1.45, 1.3)
    c = copa_mundo("copa", (xd + 0.42, yd + 0.05, ZT), 0.85)
    aparecer(c, F(3.83), 0.85)
    for f in range(1, F(dur) + 2, 3):
        key(c, f, rotation_euler=(0, 0, f / 12))
    confeti_desde((xd, yd, 0), 1.6, 3.2, 140, F(3.85), F(dur) + 24, 41)
    mx = mexicano("mx")
    mx.root.scale = (0.75,) * 3
    lp = Vector((*xy(-91.5, 27.2), ZT))                  # en el golfo, junto a Texas
    yp = mirar_a(lp, (-0.7, -1.5))
    de_pie(mx, lp, yp)
    mx.expresion(1, "picaro")
    mx.expresion(F(0.75), "grito")
    saltito(mx, F(0.78), lp, yp, 0.16)
    mx.expresion(F(1.2), "feliz")
    senalar(mx, F(1.3), "L")
    mx.cabeza(F(1.3), 0.25, 0.05, 0.0)
    mx.cabeza(F(2.3), 0.0, 0.0, 0.0)
    mx.reposo(F(3.6))
    mx.expresion(F(3.85), "grito")
    fiesta(mx, F(3.88), F(dur) + 4, lp, yp, 0.14)
    vida(mx, dur, 631)
    estadio(brazos=0.4, botes=[(0.75, 1.3, 0.1), (3.85, 99, 0.18)])
    cm = camara(sc, "c1", [(1, (-0.6, -2.35, 3.95), (-0.6, -6.2, 0.3)),
                           (F(dur), (-0.65, -2.6, 3.75), (-0.65, -6.25, 0.35))], lens=30)
    temblor(cm, F(0.75) + 2, 6, 0.04, 4)


def s_california(sc, dur):
    """California se vuelve verde (0,33); Los Ángeles (1,09) y San Francisco (1,71); en «siete» (2,57) laten las 7
    sedes, sale un «7» y la cámara se aleja."""
    root, pz, ms = tablero()
    color_a(ms["tx"], 1, 2, VERDE, VERDE)
    sedes = {}
    for nm in ("cdmx", "gdl", "mty", "hou", "dal"):
        sedes[nm] = sede("sede_" + nm, SEDES[nm], dur, None, 1.45)
    levantar(pz["ca"], F(0.33), F(0.65), 0.3)
    color_a(ms["ca"], F(0.5), F(0.65), AZUL_US, VERDE)
    sedes["la"] = sede("sede_la", SEDES["la"], dur, 1.09, 1.45)
    sedes["sf"] = sede("sede_sf", SEDES["sf"], dur, 1.71, 1.45)
    for k, nm in enumerate(("sf", "la", "gdl", "cdmx", "mty", "dal", "hou")):
        latido(sedes[nm], F(2.57) + 2 * k, 1.45, 1.35)
    siete = numero("siete", "7", (0.55, -6.45, 1.55), 0.85, oro_m())
    aparecer(siete, F(2.6))
    mx = mexicano("mx")
    mx.root.scale = (0.75,) * 3
    lp = Vector((*xy(-126.0, 41.0), ZT))                 # en el Pacífico, al norte de California
    yp = mirar_a(lp, (1.6, -2.6))
    de_pie(mx, lp, yp)
    mx.expresion(1, "picaro")
    mx.expresion(F(0.65), "grito")
    saltito(mx, F(0.68), lp, yp, 0.16)
    mx.expresion(F(1.1), "feliz")
    senalar(mx, F(1.15), "R")
    mx.reposo(F(2.3))
    mx.expresion(F(2.57), "grito")
    fiesta(mx, F(2.6), F(dur) + 4, lp, yp, 0.14)
    vida(mx, dur, 641)
    estadio(brazos=0.45, botes=[(0.65, 1.2, 0.1), (2.6, 99, 0.18)])
    cm = camara(sc, "c1", [(1, (1.98, -5.3, 3.6), (1.98, -7.05, 0.25)),
                           (F(2.45), (1.95, -5.4, 3.65), (1.95, -7.05, 0.25)),
                           (F(3.3), (0.45, -0.4, 6.4), (0.4, -5.0, 0.35)),
                           (F(dur), (0.45, -0.25, 6.5), (0.4, -5.0, 0.35))], lens=30)
    temblor(cm, F(0.65) + 2, 6, 0.04, 5)


ESCALA_P = 0.03                                          # metros por partido


def _columna(nombre, x, n, col, fondo, texto, tinta=(255, 255, 255)):
    root = _vacio(nombre, (x, -6.0, 0))
    m = _mat(nombre + "_m", col, 0.35, 0.5)
    cu = _vacio(nombre + "_cuerpo", (0, 0, 0), root)
    _caja(nombre + "_caja", (0, 0, 0.5), (0.8, 0.72, 1.0), m, cu, bisel=0.03)
    cu.scale = (1, 1, n * ESCALA_P)
    placa(nombre + "_placa", texto, 0.66, 0.2, (0, 0.364, 0.13), fondo, tinta, root)
    return root, cu


def _crecer(cu, num_a, num_b, n0, n1, f0, f1, dz=0.33):
    """La columna pasa de n0 a n1 partidos entre f0 y f1 y los números de encima la acompañan."""
    key(cu, f0, scale=(1, 1, n0 * ESCALA_P))
    key(cu, f1, scale=(1, 1, n1 * ESCALA_P * (1.04 if n1 > n0 else 0.97)))
    key(cu, f1 + 4, scale=(1, 1, n1 * ESCALA_P))
    for o in (num_a, num_b):
        x, y = o.location.x, o.location.y
        key(o, f0, location=(x, y, n0 * ESCALA_P + dz))
        key(o, f1, location=(x, y, n1 * ESCALA_P * (1.04 if n1 > n0 else 0.97) + dz))
        key(o, f1 + 4, location=(x, y, n1 * ESCALA_P + dz))


def s_partidos(sc, dur):
    """Columnas de partidos: México 13 → 43 (en «cuarenta y tres», 1,35–1,89) y EE. UU. 78 → 48 («quedarían
    cuarenta y ocho», 3,63–4,37)."""
    xm, xu = 0.55, -0.55
    _, cm_ = _columna("col_mx", xm, 13, VERDE, (0, 80, 46), "MÉXICO")
    _, cu_ = _columna("col_us", xu, 78, AZUL_US, NAVY, "EE. UU.")
    m = oro_m()
    n13 = numero("n13", "13", (xm, -6.0, 13 * ESCALA_P + 0.33), 0.42, m)
    n43 = numero("n43", "43", (xm, -6.0, 13 * ESCALA_P + 0.33), 0.42, m)
    n78 = numero("n78", "78", (xu, -6.0, 78 * ESCALA_P + 0.33), 0.42, m)
    n48 = numero("n48", "48", (xu, -6.0, 78 * ESCALA_P + 0.33), 0.42, m)
    aparecer(n13, F(0.81))
    cambiar(n13, n43, F(1.89))
    aparecer(n43, F(1.89))
    _crecer(cm_, n13, n43, 13, 43, F(1.35), F(1.95))
    aparecer(n78, F(0.2))
    cambiar(n78, n48, F(4.37))
    aparecer(n48, F(4.37))
    _crecer(cu_, n78, n48, 78, 48, F(3.63), F(4.4))
    mx = mexicano("mx")
    us = estadounidense("us")
    lm, lu = Vector((1.45, -6.1, 0)), Vector((-1.45, -6.1, 0))
    ym, yu = mirar_a(lm, (0.6, 0.0)), mirar_a(lu, (-0.6, 0.0))
    de_pie(mx, lm, ym)
    de_pie(us, lu, yu)
    mx.expresion(1, "neutral")
    jarras(mx, F(0.3))
    mx.cabeza(F(1.2), 0.5, 0.2, 0.0)
    mx.expresion(F(1.9), "grito")
    fiesta(mx, F(1.95), F(dur) + 4, lm, ym, 0.14)
    us.expresion(1, "picaro")
    jarras(us, F(0.4))
    us.cabeza(F(1.2), -0.5, 0.15, 0.0)
    us.expresion(F(1.5), "sorpresa")
    us.cabeza(F(2.4), 0.0, 0.0, 0.0)
    triste(us, F(3.97))
    vida(mx, dur, 651)
    vida(us, dur, 652)
    estadio(brazos=0.4, botes=[(1.95, 99, 0.15)])
    camara(sc, "c1", [(1, (0.0, -0.7, 2.7), (0.0, -6.0, 1.05)),
                      (F(dur), (0.0, -1.0, 2.68), (0.0, -6.0, 1.05))], lens=26)


def _bloque_estado(nombre, pts, s, loc, alto, col, lon_c, lat_c):
    """Pedestal con la forma de un estado (s metros por grado)."""
    pl = [(-(lo - lon_c) * s * math.cos(math.radians(lat_c)), -(la - lat_c) * s) for lo, la in pts]
    m = _mat(nombre + "_m", col, 0.4, 0.5)
    o = _losa_c(nombre, pl, 0.0, alto, m, None, 0.02)
    o.location = Vector(loc) + Vector((o.location.x, o.location.y, 0))
    return o, m


def s_jugadores(sc, dur):
    """Donovan (en un bloque con forma de California) y Dempsey (de Texas) con la de EE. UU.; «57» encima. En
    «México» (4,11) bloques y equipaciones se vuelven de México; salen Pepi (5,03) y McKennie (5,45)."""
    alto = 0.3
    ca, mca = _bloque_estado("bloque_ca", CALIFORNIA, 0.105, (1.2, -6.0, 0), alto, AZUL_US, -119.4, 37.2)
    tx, mtx = _bloque_estado("bloque_tx", TEXAS, 0.16, (-0.6, -6.0, 0), alto, AZUL_US, -99.3, 31.3)
    f_m = F(4.11)
    for m in (mca, mtx):
        color_a(m, f_m - 2, f_m + 3, AZUL_US, VERDE)
    for o in (ca, tx):
        l0 = Vector(o.location)
        key(o, f_m - 3, location=l0)
        key(o, f_m + 1, location=l0 + Vector((0, 0, 0.08)))
        key(o, f_m + 5, location=l0)
    do = uno_de_los_cuatro("donovan")
    de = uno_de_los_cuatro("dempsey")
    pe = uno_de_los_cuatro("pepi", "mex")
    mk = uno_de_los_cuatro("mckennie", "mex")
    cam = (0.15, -1.5)
    sitios = {do: (Vector((1.2, -6.05, alto)), 0.57), de: (Vector((-0.6, -6.05, alto)), 0.99),
              pe: (Vector((0.08, -6.2, alto)), 5.03), mk: (Vector((-1.3, -6.2, alto)), 5.45)}
    for p, (l, t) in sitios.items():
        y = mirar_a(l, cam)
        de_pie(p, l, y)
        aparecer(p.root, F(t), p.root.scale[0])
        p.expresion(1, "feliz")
        if p in (pe, mk):
            p.expresion(F(t), "grito")
            brazos_arriba(p, F(t) + 4, 2.2)
        vida(p, dur, 660 + len(p.n))
    m = oro_m()
    for p, dx in ((do, 0.7), (de, -0.7)):
        l = sitios[p][0]
        n = numero("n57_" + p.n, "57", (l.x + dx, l.y, 2.2), 0.45, m)
        aparecer(n, F(1.63))
        key(n, F(3.3), scale=(1, 1, 1))
        key(n, F(3.5), scale=(0.001, 0.001, 0.001))
    for p in (do, de):
        jarras(p, F(1.7))
        p.expresion(F(1.7), "picaro")
        p.expresion(F(3.5), "sorpresa")
        p.reposo(F(3.5))
        a_mexico(p, f_m - 1, 4)
        l = sitios[p][0]
        y = mirar_a(l, cam)
        saltito(p, f_m + 1, l, y, 0.16)
        p.expresion(f_m + 4, "feliz")
    brazos_arriba(do, f_m + 4, 2.1)
    brazos_arriba(de, f_m + 6, 2.1)
    estadio(brazos=0.4, botes=[(4.1, 99, 0.14)])
    camara(sc, "c1", [(1, (0.25, -0.6, 3.1), (0.25, -6.0, 1.15)),
                      (F(4.6), (0.1, -0.7, 3.1), (0.1, -6.0, 1.15)),
                      (F(dur), (0.0, -0.8, 3.1), (0.0, -6.0, 1.15))], lens=26)


def s_cierre(sc, dur):
    """El mexicano, triste en «octavos» (0,71); en «con ellos» (1,35) salen los cuatro con la de México; en «más
    lejos» (2,37) aparece la copa con una interrogación y todos lo celebran."""
    mx = mexicano("mx", num="11")
    lc = Vector((0.0, -5.9, 0))
    yc = mirar_a(lc, (0.0, -1.0))
    de_pie(mx, lc, yc)
    mx.expresion(1, "neutral")
    triste(mx, F(0.71))
    grupo = [("donovan", 1.6, 1.35), ("dempsey", 0.8, 1.45), ("pepi", -0.8, 1.55), ("mckennie", -1.6, 1.65)]
    ps = []
    for nm, x, t in grupo:
        p = uno_de_los_cuatro(nm, "mex")
        l = Vector((x, -6.25, 0))
        y = mirar_a(l, (x * 0.3, -1.0))
        de_pie(p, l, y)
        aparecer(p.root, F(t), p.root.scale[0])
        p.expresion(1, "picaro")
        jarras(p, F(t) + 3)
        ps.append((p, l, y))
    mx.cabeza(F(1.6), 0.0, 0.1, 0.0)
    mx.expresion(F(1.7), "sorpresa")
    mx.reposo(F(1.7))
    copa = copa_mundo("copa", (0.0, -6.6, 2.75), 1.1)
    aparecer(copa, F(2.37), 1.1)
    for f in range(1, F(dur) + 2, 3):
        key(copa, f, rotation_euler=(0, 0, f / 12))
    q = numero("interroga", "?", (-0.7, -6.6, 3.2), 0.75, oro_m())
    aparecer(q, F(2.45))
    latido(q, F(3.03), 1.0, 1.3)
    mx.expresion(F(2.4), "grito")
    fiesta(mx, F(2.42), F(dur) + 4, lc, yc, 0.15)
    for k, (p, l, y) in enumerate(ps):
        p.expresion(F(2.4), "feliz")
        fiesta(p, F(2.45) + k, F(dur) + 4, l, y, 0.13)
    for k, (p, l, y) in enumerate([(mx, lc, yc)] + ps):
        vida(p, dur, 670 + k)
    confeti_desde((0, -6.4, 0), 3.0, 4.2, 150, F(2.4), F(dur) + 24, 47)
    estadio(brazos=0.45, botes=[(2.4, 99, 0.18)])
    camara(sc, "c1", [(1, (0.0, -0.9, 2.55), (0.0, -6.0, 1.9)),
                      (F(dur), (0.0, -1.3, 2.55), (0.0, -6.0, 1.92))], lens=26)


def s_cierre2(sc, dur):
    """Cierre en bucle (versión corta). «México cayó en octavos» (0,53): el mexicano se pone triste en el mapa de
    siempre; en «Manda esto» (1,83) mira a cámara y la señala; en «y pregúntale» la cámara vuelve al plano del
    primer fotograma del gancho (mismo tablero, mismas poses y miradas), así el final enlaza con «¿Y si Texas y
    California fueran de México?»."""
    tablero()
    mx = mexicano("mx")
    us = estadounidense("us")
    cam = (0.2, 0.3)
    ym, yu = mirar_a(MX_SUR_P, cam), mirar_a(US_NORTE_P, cam)
    de_pie(mx, MX_SUR_P, ym)
    de_pie(us, US_NORTE_P, yu)
    # el mexicano: neutral -> triste -> señala a cámara -> como en el primer fotograma del gancho
    mx.expresion(1, "neutral")
    mx.cabeza(1, 0.0, 0.0, 0.0)
    triste(mx, F(0.53))
    triste(mx, F(1.6))
    mx.cabeza(F(1.9), 0.0, 0.05, 0.0)
    mx.expresion(F(1.85), "picaro")
    for f in (F(1.95), F(2.95)):                     # brazo derecho recto hacia la cámara: «¡tú!»
        mx.pose(f, shoulders=((0.05, 0.12), (-1.85, -0.1)), elbows=(-0.2, -0.05))
    mx.reposo(F(3.45))
    mx.cabeza(F(3.0), 0.0, 0.05, 0.0)
    mx.cabeza(F(3.5), 0.35, 0.1, 0.0)            # = gancho en el fotograma 1
    vida(mx, dur - 0.6, 711)
    # el estadounidense, al fondo: se ríe con «octavos» y vuelve a como empieza el gancho
    us.expresion(1, "neutral")
    us.cabeza(1, -0.3, 0.05, 0.0)
    us.expresion(F(1.15), "feliz")
    us.expresion(F(2.9), "feliz")
    us.expresion(F(3.4), "neutral")
    vida(us, dur - 0.6, 712)
    estadio(brazos=0.45, botes=[])
    ini = ((0.5, -0.6, 2.95), (1.62, -4.2, 1.9))      # de frente al mexicano; cabeza bajo los subtítulos
    fin = ((0.2, 0.3, 7.3), (0.18, -4.85, 0.3))       # = _cam_mapa en el fotograma 1
    camara(sc, "c1", [(1, *ini), (F(2.95), (0.62, -1.0, 2.8), (1.62, -4.2, 1.9)),
                      (F(4.0), *fin), (F(dur) + 2, *fin)], lens=30)


ESCENAS = {"gancho": s_gancho, "historia": s_historia, "sedes": s_sedes, "texas": s_texas,
           "california": s_california, "partidos": s_partidos, "jugadores": s_jugadores, "cierre": s_cierre,
           "cierre2": s_cierre2}

# rótulos grandes de cada escena: [(texto, color, entra, sale)]
ROTULOS = {
    "gancho": [("TEXAS", "blanco", 0.33, 0.79), ("CALIFORNIA", "blanco", 0.81, 1.74),
               ("¿DE MÉXICO?", "verde", 1.79, None)],
    "historia": [("GUERRA CON EE. UU.", "blanco", 2.15, 3.68),
                 ("MÁS DE LA MITAD", "rojo", 4.12, None)],
    "sedes": [("MUNDIAL 2026", "amarillo", 0.3, 1.9), ("3 ESTADIOS", "verde", 1.93, 2.85),
              ("CIUDAD DE MÉXICO", "blanco", 2.89, 3.75), ("GUADALAJARA", "blanco", 3.79, 4.43),
              ("MONTERREY", "blanco", 4.47, None)],
    "texas": [("TEXAS", "verde", 0.43, 1.17), ("HOUSTON", "blanco", 1.21, 1.71), ("DALLAS", "blanco", 1.75, 2.69),
              ("9 PARTIDOS", "amarillo", 2.73, 3.79), ("¡SEMIFINAL!", "amarillo", 3.83, None)],
    "california": [("CALIFORNIA", "verde", 0.33, 1.05), ("LOS ÁNGELES", "blanco", 1.09, 1.67),
                   ("SAN FRANCISCO", "blanco", 1.71, 2.53), ("¡7 ESTADIOS!", "amarillo", 2.57, None)],
    "partidos": [("13 PARTIDOS", "blanco", 0.81, 1.85), ("¡43!", "verde", 1.89, 2.83),
                 ("EE. UU.: 48", "rojo", 3.97, None)],
    "jugadores": [("DONOVAN", "blanco", 0.57, 0.95), ("DEMPSEY", "blanco", 0.99, 1.59),
                  ("57 GOLES CADA UNO", "amarillo", 1.63, 3.41), ("¡SERÍAN MEXICANOS!", "verde", 3.45, 4.99),
                  ("PEPI", "verde", 5.03, 5.41), ("MCKENNIE", "verde", 5.45, None)],
    "cierre": [("OCTAVOS", "rojo", 0.71, 1.31), ("¿CON ELLOS?", "verde", 1.35, 2.33),
               ("¿MÁS LEJOS?", "amarillo", 2.37, None)],
    # versión corta en bucle: sin rótulo al final, como el primer fotograma del gancho
    "cierre2": [("OCTAVOS", "rojo", 1.11, 1.79), ("A TU AMIGO MEXICANO", "verde", 2.33, 3.17)],
}
ALTO_ROTULO = 0.74                                       # más abajo que el 0,7 de serie: el mapa ocupa el centro


def main():
    global OUT
    if sys.argv[1] == "--comprobar":
        sys.exit(0 if comprobar() else 1)
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], FPS,
                    alto_grande=ALTO_ROTULO)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = os.path.join(out, "tex_" + name)   # texturas por escena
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
