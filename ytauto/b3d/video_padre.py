"""«¿Y si Messi fuera tu padre? ¿O Cristiano?»: comedia en una casa, un museo y una calle.

Escenas: gancho (el niño entre los dos), salon (ocho balones dorados / museo con estatua), cole (autobús descapotable /
corriendo), merienda (mate gigante / agua), notas (un 3, «¿qué mirás, bobo?» / abdominales) y cierre (la paga).

Caricaturas (parodia); el niño es un personaje inventado. Sin escudos ni logos.

Uso: python -m ytauto.b3d.video_padre SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_padre --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/166_messi_padre.yaml. Los tiempos de cada palabra están en T."""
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

Y = -6.0
MUSEO_X = 30.0
BALDAS = (2.4, 3.1)               # altura de las estanterías: por encima de las cabezas
# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(messi=0.43, padre=1.21, cristiano=1.83),
    "salon": dict(ocho=0.75, salon=1.87, cristiano=2.45, museo=3.39),
    "cole": dict(cole=1.09, autobus=1.47, campeon=1.91, cristiano=2.67, corriendo=3.15),
    "merienda": dict(messi=0.83, mate=1.47, cristiano=2.11, agua=2.71),
    "notas": dict(suspendes=0.31, que=0.97, bobo=1.53, cien=2.07, abdominales=2.61),
    "cierre": dict(cual=0.25, paga=0.89),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, mat, sphere, srgb
    from .escenario import cielo
    from .famosos import CR7, MESSI
    from .hotel import _area, _mundo
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_fusion import balon_dorado
    from .video_iberia import _mat, de_pie, placa
    from .video_maldicion import _metal, aparecer, confeti_desde, copa_mundo, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, _cilindro, jarras, manos_cabeza

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes
def messi():
    return _alto(MESSI("messi"), 1.70)


def cr7():
    return _alto(CR7("cr7"), 1.87)


def hijo():
    p = Personaje("hijo", kit=(255, 196, 40), num="", pelo="pinchos", pelo_col=(92, 56, 30), piel=(246, 206, 176),
                  ojos=(70, 110, 60), pantalon=(60, 90, 170), medias=(245, 245, 250), ribete=(255, 255, 255)).build()
    return _alto(p, 1.22)


def estatua(loc, yaw=math.pi):
    """Cristiano entero de oro, con los brazos abiertos hacia abajo."""
    p = _alto(CR7("estatua"), 2.3)
    p.place(tuple(loc), yaw, 1)
    p.pose(1, hips=(0, 0), knees=(0, 0), shoulders=((0.35, 0.75), (0.35, -0.75)), elbows=(-0.05, -0.05), lean=-0.05)
    p.expresion(1, "picaro")
    oro = _metal("oro_estatua", (255, 190, 60), 0.28)
    for o in bpy.data.objects:
        if o.name.startswith("estatua") and o.type in ("MESH", "CURVE", "FONT"):
            for s in o.material_slots:
                s.material = oro
    return p


# ------------------------------------------------------------------ decorados
def casa(balda=True, dorados=False):
    """Salón: pared cálida con ventana, sofá, lámpara y dos baldas. La cámara mira hacia −y."""
    _mundo("casa", (255, 240, 224), 0.3)
    pared, zoc = _mat("pared_casa", (246, 206, 150), 0.8, 0.0), _mat("zocalo", (250, 246, 238), 0.5, 0.2)
    cube("casa_suelo", (0, -5, -0.05), (5, 6, 0.05), _mat("tarima", (176, 118, 72), 0.45, 0.4))
    for i in range(9):
        cube(f"casa_junta{i}", (-4 + i, -5, 0.001), (0.012, 6, 0.002), _mat("junta", (130, 82, 48), 0.7, 0.0))
    cube("casa_fondo", (0, -8.8, 4.6), (5, 0.08, 4.7), pared)
    for sx in (-1, 1):
        cube(f"casa_lado{sx}", (sx * 3.6, -5, 4.6), (0.08, 4, 4.7), pared)
    cube("casa_zocalo", (0, -8.7, 0.12), (5, 0.04, 0.12), zoc)
    # ventana
    cube("ventana_cielo", (-2.15, -8.7, 2.45), (0.72, 0.02, 0.8), mat("ventana_c", srgb(120, 190, 250), 0.4, emit=0.8))
    for dx, dz, w, h in ((0, 0.84, 0.82, 0.06), (0, -0.84, 0.82, 0.06), (0.78, 0, 0.06, 0.88), (-0.78, 0, 0.06, 0.88),
                         (0, 0, 0.035, 0.8)):
        cube(f"ventana_m{dx}{dz}", (-2.15 + dx, -8.66, 2.45 + dz), (w, 0.05, h), zoc, bevel=0.01)
    # sofá
    tela = _mat("sofa", (64, 142, 160), 0.8, 0.0)
    cube("sofa_base", (0.0, -8.0, 0.32), (1.35, 0.42, 0.2), tela, bevel=0.08)
    cube("sofa_resp", (0.0, -8.4, 0.75), (1.35, 0.16, 0.45), tela, bevel=0.08)
    for sx in (-1, 1):
        cube(f"sofa_brazo{sx}", (sx * 1.42, -8.0, 0.5), (0.15, 0.45, 0.32), tela, bevel=0.07)
    # lámpara y alfombra
    _cilindro("lamp_pie", (2.35, -8.2, 0), (2.35, -8.2, 1.75), 0.03, _mat("lamp_m", (70, 60, 60), 0.4, 0.3))
    _cilindro("lamp_pant", (2.35, -8.2, 1.7), (2.35, -8.2, 2.15), 0.3, mat("lamp_p", srgb(255, 226, 160), 0.6, emit=1.8))
    _cilindro("alfombra", (0, -6.1, 0.0), (0, -6.1, 0.025), 1.75, _mat("alfombra_r", (214, 84, 78), 0.9, 0.0), verts=48)
    _cilindro("alfombra2", (0, -6.1, 0.0), (0, -6.1, 0.03), 1.45, _mat("alfombra_b", (250, 236, 214), 0.9, 0.0), verts=48)
    if balda:
        for z in BALDAS:
            cube(f"balda{z}", (0.0, -8.5, z), (1.25, 0.26, 0.035), _mat("balda", (120, 76, 44), 0.5, 0.3), bevel=0.01)
        if not dorados:
            rng = random.Random(3)
            cols = ((206, 70, 64), (70, 130, 190), (240, 190, 70), (90, 160, 110), (240, 236, 226))
            for k, z in enumerate(BALDAS):
                x = 1.1
                for i in range(9):
                    w, a = rng.uniform(0.035, 0.06), rng.uniform(0.17, 0.25)
                    cube(f"libro{k}_{i}", (x - w - (0.5 if (i > 4) != bool(k) else 0), -8.5, z + 0.035 + a), (w, 0.14, a),
                         _mat(f"libro_c{(i + k) % 5}", cols[(i + k) % 5], 0.7, 0.1), bevel=0.008)
                    x -= 2 * w + 0.01
    _area((1.6, -1.2, 4.6), 235, 3.0, rot=(math.radians(-52), 0, math.radians(-14)))
    _area((-2.2, -2.2, 3.6), 70, 2.4, (0.86, 0.93, 1.0), rot=(math.radians(-55), 0, math.radians(30)))


def museo():
    """Sala blanca con la estatua de oro, pedestales con cinco balones dorados y cordón rojo."""
    x0 = MUSEO_X
    blanco = _mat("museo_pared", (232, 236, 244), 0.8, 0.0)
    cube("museo_suelo", (x0, -6, -0.05), (6, 7, 0.05), _mat("museo_suelo", (196, 200, 212), 0.18, 0.6))
    cube("museo_fondo", (x0, -10.5, 5.2), (6, 0.08, 5.4), _mat("museo_rojo", (150, 18, 36), 0.7, 0.0))
    for sx in (-1, 1):
        cube(f"museo_lado{sx}", (x0 + sx * 4.2, -6, 5.2), (0.08, 5, 5.4), blanco)
    marmol, oro = _mat("marmol", (248, 248, 250), 0.25, 0.6), _metal("oro_m", (255, 196, 70), 0.25)
    cube("museo_peana", (x0, -8.7, 0.3), (0.8, 0.7, 0.3), marmol, bevel=0.03)
    estatua((x0, -8.7, 0.6))
    for i, (dx, y) in enumerate(((2.3, -8.3), (1.55, -9.4), (-1.55, -9.4), (-2.3, -8.3), (2.6, -6.9))):
        cube(f"pedestal{i}", (x0 + dx, y, 0.55), (0.24, 0.24, 0.55), marmol, bevel=0.02)
        balon_dorado(f"museo_oro{i}", (x0 + dx, y, 1.32), 0.21)
    for i in range(4):
        x = x0 - 1.8 + 1.2 * i
        _cilindro(f"poste{i}", (x, -7.55, 0), (x, -7.55, 0.72), 0.03, oro)
        sphere(f"poste_b{i}", (x, -7.55, 0.76), (0.055,) * 3, oro)
        if i < 3:
            for k in range(8):
                a, b = k / 8, (k + 1) / 8
                za, zb = (0.66 - 0.72 * u * (1 - u) for u in (a, b))
                _cilindro(f"cordon{i}_{k}", (x + 1.2 * a, -7.55, za), (x + 1.2 * b, -7.55, zb), 0.03,
                          _mat("cordon", (190, 20, 40), 0.7, 0.0), verts=10)
    _area((x0 + 1.4, -2.4, 5.2), 380, 2.6, rot=(math.radians(-50), 0, math.radians(-10)))
    _area((x0 - 2.0, -5.0, 5.6), 200, 1.4, (1.0, 0.9, 0.7), rot=(math.radians(-32), 0, math.radians(22)))


def calle(n=13):
    """Calle con dos filas de casas de colores a lo largo de x."""
    cielo(sol_elev=42, sol_rot=20)
    cube("calle_asfalto", (0, -6, -0.05), (60, 3.0, 0.05), _mat("asfalto_c", (84, 88, 100), 0.85, 0.0))
    cube("calle_acera", (0, -10.6, 0.02), (60, 1.6, 0.08), _mat("acera", (206, 204, 200), 0.8, 0.0))
    cube("calle_cesped", (0, 6.0, -0.06), (60, 9, 0.05), _mat("parque", (96, 170, 84), 0.9, 0.0))
    for i in range(30):
        cube(f"raya{i}", (-30 + 2.1 * i, -6.4, 0.002), (0.55, 0.07, 0.003), _mat("raya_c", (250, 250, 250), 0.6, 0.0))
    cols = ((236, 120, 92), (250, 200, 96), (120, 180, 200), (240, 236, 224), (170, 200, 130), (226, 150, 170))
    vent, marco = _mat("vent_c", (90, 130, 170), 0.15, 0.8), _mat("vent_marco", (250, 250, 250), 0.5, 0.2)
    rng = random.Random(7)
    for i in range(n):
        x, h = (i - n // 2) * 3.4, rng.uniform(2.6, 4.0)
        cube(f"casa_c{i}", (x, -14.0, h), (1.68, 1.8, h), _mat(f"casa_col{i % 6}", cols[i % 6], 0.75, 0.0), bevel=0.03)
        for pz in range(int(h * 2 // 1.7)):
            for px in (-0.8, 0.8):
                cube(f"vm{i}{pz}{px}", (x + px, -12.18, 1.3 + 1.7 * pz), (0.42, 0.03, 0.55), marco)
                cube(f"vv{i}{pz}{px}", (x + px, -12.14, 1.3 + 1.7 * pz), (0.35, 0.03, 0.48), vent)


def descapotable(claves):
    """Autobús celeste de dos pisos sin techo, de costado. `claves`: [(fotograma, x)]. Devuelve la raíz (suelo de arriba: 1,75)."""
    bpy.ops.object.empty_add(location=(0, 0, 0))
    r = bpy.context.active_object
    r.name = "bus"
    cel, bla = _mat("bus_cel", (96, 176, 236), 0.3, 0.6), _mat("bus_bla", (250, 250, 252), 0.3, 0.6)
    cube("bus_caja", (0, 0, 1.0), (3.0, 0.85, 0.72), cel, r, bevel=0.08)
    cube("bus_franja", (0, 0, 0.62), (3.03, 0.88, 0.12), bla, r, bevel=0.02)
    cube("bus_piso", (0, 0, 1.74), (2.95, 0.82, 0.03), bla, r)
    for sy in (-1, 1):
        cube(f"bus_borda{sy}", (0, sy * 0.84, 1.95), (3.0, 0.04, 0.24), cel, r, bevel=0.02)
        cube(f"bus_filo{sy}", (0, sy * 0.84, 2.21), (3.0, 0.055, 0.035), bla, r, bevel=0.01)
    for sx in (-1, 1):
        cube(f"bus_testero{sx}", (sx * 2.98, 0, 1.95), (0.04, 0.85, 0.24), cel, r, bevel=0.02)
    v = _mat("bus_vent", (40, 60, 90), 0.1, 1.0)
    for i in range(5):
        cube(f"bus_v{i}", (-2.3 + 1.15 * i, 0.86, 1.28), (0.48, 0.02, 0.27), v, r, bevel=0.01)
    goma, llanta = _mat("rueda", (28, 28, 32), 0.7, 0.1), _mat("llanta", (210, 214, 222), 0.3, 0.6)
    for i, x in enumerate((-1.9, 1.9)):
        _cilindro(f"rueda{i}", (x, 0.6, 0.36), (x, 0.93, 0.36), 0.36, goma, r, verts=28)
        _cilindro(f"llanta{i}", (x, 0.9, 0.36), (x, 0.95, 0.36), 0.18, llanta, r, verts=20)
    placa("bus_cartel", "CAMPEÓN", 1.5, 0.32, (0, 0.9, 1.93), fondo=(250, 250, 252), tinta=(40, 90, 170), parent=r)
    for f, x in claves:
        key(r, f, location=Vector((x, Y - 0.6, 0)))
    return r


def esconder(p, f0, f1, loc, yaw=math.pi):
    """El personaje solo está en `loc` entre f0 y f1; fuera de ahí, bajo el suelo."""
    loc = Vector(loc)
    if f0 > 1:
        for f in (1, f0 - 1):
            key(p.root, f, location=loc - Vector((0, 0, 9)), rotation_euler=(0, 0, yaw))
    key(p.root, f0, location=loc, rotation_euler=(0, 0, yaw))
    key(p.root, f1, location=loc, rotation_euler=(0, 0, yaw))
    key(p.root, f1 + 1, location=loc - Vector((0, 0, 9)), rotation_euler=(0, 0, yaw))


def brazo_arriba(p, f, lado="R", agita=0.0):
    a = [(0.05, 0.12), (0.05, -0.12)]
    a[0 if lado == "L" else 1] = (-0.2, (2.3 + agita) * (1 if lado == "L" else -1))
    p.pose(f, shoulders=tuple(a), elbows=(-0.2, -0.2))


def ofrece(p, f, lado="R"):
    """Antebrazo por delante con la palma hacia arriba."""
    a, e = [(0.05, 0.14), (0.05, -0.14)], [-0.2, -0.2]
    i = 0 if lado == "L" else 1
    a[i], e[i] = (-0.75, 0.25 * (1 if i == 0 else -1)), -0.85
    p.pose(f, shoulders=tuple(a), elbows=tuple(e))


# ------------------------------------------------------------------ escenas
def _trio():
    """Niño en medio, Messi a la izquierda de la pantalla (+x) y Cristiano a la derecha."""
    h, m, c = hijo(), messi(), cr7()
    de_pie(h, (0, Y + 0.35, 0), math.pi)
    de_pie(m, (0.86, Y - 0.1, 0), math.pi + 0.18)
    de_pie(c, (-0.88, Y - 0.15, 0), math.pi - 0.18)
    return h, m, c


def s_gancho(sc, dur):
    t = T["gancho"]
    h, m, c = _trio()
    fc = F(t["cristiano"] - 0.1)
    h.expresion(1, "sorpresa")
    h.cabeza(1, 0.0, 0.0)
    h.cabeza(F(t["messi"]) + 4, -0.55, 0.22)
    h.expresion(F(t["padre"]), "feliz")
    h.cabeza(fc, -0.55, 0.22)
    h.cabeza(fc + 5, 0.55, 0.25)
    h.expresion(fc + 5, "sorpresa")
    jarras(m, 1)
    m.expresion(1, "feliz")
    m.cabeza(1, 0.35, -0.12)
    jarras(c, 1)
    c.expresion(1, "picaro")
    c.cabeza(1, -0.35, -0.12)
    c.expresion(fc + 4, "feliz")
    casa()
    vida(h, 1.0, 6401)
    cm = _planos(sc, [(24, [(1, (0.05, -2.45, 1.3), (0.0, Y, 1.35)), (F(t["padre"]) - 1, (0.1, -2.2, 1.3), (0.0, Y, 1.35))]),
                      (34, [(F(t["padre"]), (0.0, -3.2, 1.0), (0.5, Y, 1.35)), (fc - 1, (-0.1, -3.4, 1.0), (0.5, Y, 1.35))]),
                      (34, [(fc, (0.0, -3.2, 1.0), (-0.5, Y, 1.4)), (F(dur), (0.1, -3.45, 1.0), (-0.5, Y, 1.45))])])
    temblor(cm, fc + 1, 5, 0.03, 11)


def s_salon(sc, dur):
    """Ocho balones dorados caen en las baldas; en «Cristiano», corte al museo con su estatua."""
    t = T["salon"]
    fc = F(t["cristiano"] - 0.08)
    h, m, c = hijo(), messi(), cr7()
    esconder(h, 1, fc - 1, (-0.5, Y - 0.6, 0), math.pi)
    esconder(m, 1, fc - 1, (0.92, Y - 0.8, 0), math.pi + 0.2)
    jarras(m, 1)
    m.expresion(1, "feliz")
    h.expresion(1, "feliz")
    h.reposo(1)
    f0 = F(t["ocho"])
    for i in range(8):
        q = Vector((0.55 - 0.55 * (i % 4), -8.45, BALDAS[1 if i < 4 else 0] + 0.035 + 0.21))
        b = balon_dorado(f"oro{i}", tuple(q), 0.21)
        f = f0 + i * 2
        for ff, dz in ((1, 4), (f, 4), (f + 6, 0), (f + 8, 0.08), (f + 10, 0)):
            key(b, ff, location=q + Vector((0, 0, dz)))
    for f in (f0 + 4, fc - 1):                      # el niño se gira a mirar la estantería
        h.cabeza(f, 0.0, -0.3)
    h.expresion(f0 + 2, "sorpresa")
    manos_cabeza(h, F(t["salon"]))
    x = MUSEO_X
    h2 = Vector((x + 0.55, -5.7, 0))                # en el museo, de espaldas, mirando la estatua
    key(h.root, fc, location=h2, rotation_euler=(0, 0, 0.25))
    h.cabeza(fc, 0.0, 0.35)
    manos_cabeza(h, fc)
    esconder(c, fc, F(dur) + 4, (x - 0.8, -5.9, 0), math.pi - 0.2)
    c.expresion(1, "picaro")
    c.reposo(fc)
    c.pose(fc + 7, shoulders=((-0.2, 1.9), (0.25, -0.75)), elbows=(-0.15, -1.5))
    c.expresion(F(t["museo"]), "feliz")
    casa(dorados=True)
    museo()
    confeti_desde((x, -8.2, 0), 2.6, 5.0, 90, F(t["museo"]), F(dur) + 24, 641)
    cm = _planos(sc, [(28, [(1, (0.1, -2.5, 1.3), (0.05, -7.0, 1.4)), (f0 + 2, (0.05, -2.7, 1.4), (0.05, -7.4, 1.7))]),
                      (28, [(f0 + 3, (0.0, -2.9, 1.5), (0.0, -8.4, 2.35)), (fc - 1, (0.0, -2.3, 1.45), (0.0, -8.4, 2.2))]),
                      (26, [(fc, (x + 0.25, -1.9, 1.0), (x, -8.0, 1.9)), (F(dur), (x - 0.1, -1.0, 1.35), (x, -8.0, 1.95))])])
    temblor(cm, f0 + 6, 8, 0.03, 21)
    temblor(cm, fc + 1, 6, 0.04, 22)


def s_cole(sc, dur):
    """Autobús de campeones; en «Cristiano», él corre fresco y el niño llega con la lengua fuera."""
    t = T["cole"]
    fc = F(t["cristiano"] - 0.08)
    v = 1.6                                          # m/s hacia la derecha de la pantalla (−x)
    x1 = 1.2
    xs = lambda f: x1 - v * (f - 1) / FPS
    bus = descapotable([(1, xs(1)), (fc - 1, xs(fc - 1)), (fc, 40.0), (F(dur) + 4, 40.0)])
    h, m, c = hijo(), messi(), cr7()
    for p, dx, k in ((m, 0.5, 0), (h, -0.55, 3)):
        for f in range(1, fc, 2):
            alto = 0.05 * abs(math.sin((f + k) * 0.45))
            z = 1.77 + (0.22 if p is h else 0.0)     # el niño, subido a un asiento: si no, la borda lo tapa
            key(p.root, f, location=Vector((xs(f) + dx, Y - 0.6, z + alto)), rotation_euler=(0, 0, math.pi))
        for i, f in enumerate(range(1, fc, 6)):
            brazo_arriba(p, f, "L" if p is m else "R", 0.35 if i % 2 else 0.0)
        p.expresion(1, "feliz")
    m.expresion(F(t["campeon"]), "grito")
    for f in (fc, F(dur) + 4):
        key(m.root, f, location=Vector((40, Y, 0)))
    copa = copa_mundo("copa", (0, 0, 0), 1.0)
    for f in range(1, fc, 2):
        key(copa, f, location=Vector((xs(f) - 0.02, Y - 0.1, 2.24 + 0.05 * abs(math.sin(f * 0.45)))))
    key(copa, fc, location=Vector((40, Y, 0)))
    confeti_desde((-1.0, Y, 0), 3.2, 5.0, 150, 1, F(dur) + 24, 642)
    # «Cristiano, corriendo»
    c.place((0, 0, -9), math.pi, 1)
    c.place((0, 0, -9), math.pi, fc - 1)
    c.correr(fc, F(dur) + 3, (-0.55, -9.0, 0), (-0.45, -5.2, 0), math.pi, pasos_s=2.9, amp=1.0)
    c.expresion(1, "feliz")
    h.correr(fc, F(dur) + 3, (0.75, -10.2, 0), (0.7, -6.3, 0), math.pi, pasos_s=3.4, amp=0.9)
    h.expresion(fc, "grito")
    calle()
    cm = _planos(sc, [(28, [(1, (xs(1) + 0.6, -0.9, 1.5), (xs(1) - 0.1, Y - 0.6, 2.05)),
                            (F(t["autobus"]) - 1, (xs(F(t["autobus"])) + 0.4, -1.3, 1.6), (xs(F(t["autobus"])), Y - 0.6, 2.2))]),
                      (30, [(F(t["autobus"]), (xs(F(t["autobus"])) - 0.6, -2.6, 2.1), (xs(F(t["autobus"])), Y - 0.6, 2.75)),
                            (fc - 1, (xs(fc) - 0.2, -2.9, 2.3), (xs(fc), Y - 0.6, 2.85))]),
                      (28, [(fc, (0.35, -4.2, 0.8), (0.05, -9.3, 1.25)), (F(dur), (0.3, -1.4, 0.85), (0.05, -5.7, 1.2))])])
    temblor(cm, fc + 1, 6, 0.03, 31)


def _mate_gigante(nombre, loc):
    """Mate del tamaño de un barreño con su bombilla."""
    x, y, z = loc
    m = sphere(nombre, (x, y, z + 0.27), (0.29, 0.29, 0.3), _mat("mate_g", (126, 74, 40), 0.35, 0.7))
    a = _cilindro(nombre + "_aro", (x, y, z + 0.46), (x, y, z + 0.56), 0.235, _metal("alpaca", (214, 216, 224), 0.25))
    hb = sphere(nombre + "_yerba", (x, y, z + 0.55), (0.21, 0.21, 0.07), _mat("yerba", (96, 132, 52), 0.95, 0.0))
    b = _cilindro(nombre + "_bomb", (x, y, z + 0.5), (x - 0.2, y + 0.12, z + 1.02), 0.022, _metal("alpaca2", (224, 226, 232), 0.2))
    return m, a, hb, b


def _botella(nombre, loc, liq, tapon, s=1.0):
    x, y, z = loc
    bpy.ops.object.empty_add(location=loc)
    r = bpy.context.active_object
    r.name = nombre
    m = _mat(nombre + "_m", liq, 0.12, 1.0)
    _cilindro(nombre + "_c", (0, 0, 0), (0, 0, 0.42), 0.13, m, r, verts=28)
    sphere(nombre + "_h", (x, y, z + 0.42), (0.13, 0.13, 0.13), m, r)
    _cilindro(nombre + "_g", (0, 0, 0.48), (0, 0, 0.62), 0.05, m, r)
    _cilindro(nombre + "_t", (0, 0, 0.61), (0, 0, 0.68), 0.06, _mat(nombre + "_tap", tapon, 0.4, 0.4), r)
    _cilindro(nombre + "_e", (0, 0, 0.16), (0, 0, 0.32), 0.134, _mat(nombre + "_eti", (250, 250, 252), 0.4, 0.3), r, verts=28)
    r.scale = (s, s, s)
    return r


def s_merienda(sc, dur):
    """Mesa con el niño detrás: aparece un mate enorme; Cristiano quita el refresco y planta el agua."""
    t = T["merienda"]
    fc = F(t["cristiano"] - 0.08)
    h, m, c = hijo(), messi(), cr7()
    de_pie(h, (-0.42, Y - 0.35, 0.42), math.pi)      # subido a una silla; cambia de lado con el plano
    key(h.root, fc - 1, location=Vector((-0.42, Y - 0.35, 0.42)))
    key(h.root, fc, location=Vector((0.55, Y - 0.35, 0.42)))
    h.expresion(1, "feliz")
    silla = cube("taburete", (-0.42, Y - 0.35, 0.21), (0.27, 0.25, 0.21), _mat("taburete_m", (206, 90, 70), 0.6, 0.2), bevel=0.04)
    for f, x in ((1, -0.42), (fc - 1, -0.42), (fc, 0.55)):
        key(silla, f, location=Vector((x, Y - 0.35, 0.21)))
    top = 0.86
    mad = _mat("mesa_c", (250, 246, 238), 0.35, 0.5)
    cube("mesa_t", (0, Y + 0.45, top - 0.04), (1.1, 0.45, 0.04), mad, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube(f"mesa_p{sx}{sy}", (sx * 1.0, Y + 0.45 + sy * 0.36, top / 2 - 0.04), (0.04, 0.04, top / 2 - 0.04), mad)
    esconder(m, 1, fc - 1, (0.92, Y - 0.4, 0), math.pi + 0.3)
    m.expresion(1, "feliz")
    ofrece(m, 1, "R")
    m.cabeza(1, 0.3, -0.1)
    fm = F(t["mate"])
    for o in _mate_gigante("mate", (0.2, Y + 0.45, top)):
        s = tuple(o.scale)
        for f, k in ((1, 0.001), (fm - 1, 0.001), (fm + 3, 1.2), (fm + 6, 1.0), (fc - 1, 1.0), (fc, 0.001)):
            key(o, f, scale=tuple(k * e for e in s))
    h.expresion(fm + 1, "sorpresa")
    h.cabeza(fm + 3, 0.0, 0.25)
    # Cristiano aparta el refresco (marca inventada, sin etiqueta) y deja el agua
    esconder(c, fc, F(dur) + 4, (-0.85, Y - 0.35, 0), math.pi - 0.3)
    c.expresion(1, "enfadado")
    fa = F(t["agua"])
    c.pose(fc, shoulders=((-0.95, 0.1), (0.05, -0.12)), elbows=(-0.5, -0.2))
    c.pose(fa - 7, shoulders=((-0.95, -0.35), (0.05, -0.12)), elbows=(-0.3, -0.2))
    c.pose(fa, shoulders=((-0.95, 0.35), (0.05, -0.12)), elbows=(-0.45, -0.2))
    c.expresion(fa, "feliz")
    q = Vector((-0.12, Y + 0.45, top))
    ref = _botella("refresco", tuple(q), (92, 30, 20), (210, 40, 40), 1.15)
    for f, l, g in ((1, q - Vector((0, 0, 9)), 0), (fc - 1, q - Vector((0, 0, 9)), 0), (fc, q, 0), (fa - 9, q, 0),
                    (fa - 5, q + Vector((0.8, 0.1, 0.35)), 1.2), (fa + 3, q + Vector((2.6, 0.4, -0.6)), 4.0)):
        key(ref, f, location=l, rotation_euler=(0, g, 0))
    ag = _botella("agua", tuple(q), (120, 200, 250), (40, 110, 210), 1.45)
    for f, dz in ((1, 5), (fa - 4, 5), (fa + 1, 0), (fa + 3, 0.06), (fa + 5, 0)):
        key(ag, f, location=q + Vector((-0.08, 0, dz)))
    h.expresion(fc, "feliz")
    h.cabeza(fc, 0.0, 0.1)
    h.expresion(fa + 2, "triste")
    h.cabeza(fa + 3, 0.0, 0.25)
    casa()
    cm = _planos(sc, [(28, [(1, (0.0, -2.2, 1.55), (0.15, Y, 1.35)), (fm - 2, (0.0, -2.4, 1.5), (0.15, Y, 1.35))]),
                      (30, [(fm - 1, (0.05, -2.6, 1.65), (0.15, Y, 1.4)), (fc - 1, (0.1, -2.2, 1.6), (0.15, Y, 1.4))]),
                      (28, [(fc, (0.1, -2.2, 1.6), (-0.15, Y, 1.4)), (F(dur), (0.0, -2.5, 1.5), (-0.12, Y, 1.4))])])
    temblor(cm, fm + 2, 6, 0.04, 41)
    temblor(cm, fa + 1, 7, 0.05, 42)


def s_notas(sc, dur):
    """El examen con un 3; Messi con mala cara; Cristiano cuenta abdominales."""
    t = T["notas"]
    f1, f2 = F(t["que"] - 0.08), F(t["cien"] - 0.12)
    h, m, c = hijo(), messi(), cr7()
    de_pie(h, (0, Y, 0), math.pi)
    h.expresion(1, "sorpresa")
    h.pose(1, shoulders=((-0.7, 0.3), (-0.7, -0.3)), elbows=(-0.8, -0.8))
    hoja = placa("examen", "3", 0.5, 0.62, (0, Y + 0.5, 0.6), fondo=(252, 252, 250), tinta=(220, 24, 40))
    key(hoja, 1, location=Vector((0, Y + 0.5, 0.6)))
    key(hoja, f1 - 1, location=Vector((0, Y + 0.5, 0.6)))
    key(hoja, f1, location=Vector((0, Y, -9)))
    # Messi, con el niño encogido al lado
    esconder(m, f1, f2 - 1, (0.45, Y - 0.1, 0), math.pi + 0.35)
    m.expresion(1, "enfadado")
    m.cabeza(f1, 0.0, 0.0)
    m.cabeza(f1 + 5, -0.45, 0.15)
    m.expresion(F(t["bobo"]), "grito")
    m.expresion(F(t["bobo"]) + 7, "enfadado")
    m.pose(f1, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    m.pose(F(t["bobo"]) - 3, shoulders=((0.05, 0.12), (-1.15, -0.45)), elbows=(-0.2, -0.35))
    key(h.root, f1 - 1, location=Vector((0, Y, 0)), rotation_euler=(0, 0, math.pi))
    key(h.root, f1, location=Vector((-0.62, Y + 0.15, 0)), rotation_euler=(0, 0, math.pi - 0.5))
    h.expresion(f1, "triste")
    h.cabeza(f1, -0.4, 0.3)
    h.pose(f1, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2), lean=0.1)
    # abdominales: tumbado de perfil, con la cabeza a la izquierda de la pantalla
    k = 1.22 / 1.80
    suelo = Vector((-0.35, Y + 0.35, 0.02))
    key(h.root, f2 - 1, location=Vector((-0.62, Y + 0.15, 0)), rotation_euler=(0, 0, math.pi - 0.5))
    key(h.root, f2, location=suelo, rotation_euler=(-math.pi / 2, 0, -math.pi / 2))
    h.expresion(f2, "grito")
    h.cabeza(f2, 0.0, 0.0)
    f, n = f2, 0
    while f <= F(dur) + 6:
        h.pose(f, hips=(-0.95, -0.95), knees=(1.5, 1.5), shoulders=((-2.3, 0.85), (-2.3, -0.85)), elbows=(-2.3, -2.3),
               lean=1.0 if n % 2 else 0.05)
        f += 7
        n += 1
    esconder(c, f2, F(dur) + 4, (-0.1, Y - 0.75, 0), math.pi)
    c.expresion(1, "grito")
    c.pose(f2, shoulders=((0.25, 0.75), (-0.9, -0.2)), elbows=(-1.5, -0.3))
    c.pose(f2 + 7, shoulders=((0.25, 0.75), (-0.6, -0.2)), elbows=(-1.5, -0.3))
    c.pose(f2 + 14, shoulders=((0.25, 0.75), (-0.9, -0.2)), elbows=(-1.5, -0.3))
    c.cabeza(f2, 0.0, 0.3)
    casa()
    cm = _planos(sc, [(32, [(1, (0.1, -3.9, 1.25), (0.0, Y, 1.05)), (f1 - 1, (0.05, -3.5, 1.2), (0.0, Y, 1.02))]),
                      (32, [(f1, (-0.4, -2.9, 1.15), (0.0, Y, 1.4)), (f2 - 1, (-0.3, -3.2, 1.25), (0.05, Y, 1.45))]),
                      (30, [(f2, (0.35, -2.5, 1.0), (0.0, Y, 1.05)), (F(dur), (0.1, -2.3, 1.05), (0.0, Y, 1.05))])])
    temblor(cm, F(t["bobo"]), 6, 0.04, 51)
    temblor(cm, f2, 5, 0.03, 52)


def s_cierre(sc, dur):
    """Mismo encuadre que el gancho: Messi ofrece un balón dorado y sobre Cristiano llueven billetes."""
    t = T["cierre"]
    h, m, c = _trio()
    fp = F(t["paga"])
    h.expresion(1, "picaro")
    ofrece(h, 1, "R")
    for i, f in enumerate(range(1, F(dur) + 6, 11)):
        h.cabeza(f, -0.5 if i % 2 == 0 else 0.5, 0.2)
    m.expresion(1, "feliz")
    m.cabeza(1, 0.3, -0.05)
    ofrece(m, 1, "R")
    b = balon_dorado("oro_paga", (0.62, Y + 0.42, 1.12), 0.17)
    aparecer(b, F(t["cual"]), 0.17)
    c.expresion(1, "picaro")
    c.cabeza(1, -0.3, -0.05)
    ofrece(c, 1, "L")
    c.expresion(fp, "feliz")
    verde, claro = _mat("billete", (90, 170, 96), 0.6, 0.1), _mat("billete2", (214, 240, 206), 0.6, 0.1)
    rng = random.Random(64)
    for i in range(46):
        x, y = -1.0 + rng.uniform(-0.75, 0.75), Y + rng.uniform(-0.6, 0.75)
        o = cube(f"billete{i}", (x, y, 5), (0.13, 0.065, 0.004), verde if i % 3 else claro)
        f0 = rng.randint(0, 20)
        a = [rng.uniform(0, 6.28) for _ in range(3)]
        for f in range(1, F(dur) + 8, 4):
            u = max(0, f - f0) / FPS
            z = 3.6 + 0.09 * i % 1.2 - 1.55 * u
            z = max(0.03 + 0.004 * (i % 7), z)
            posado = z < 0.08
            key(o, f, location=Vector((x + 0.12 * math.sin(3 * u + a[0]), y + 0.08 * math.cos(2.4 * u + a[1]), z)),
                rotation_euler=(0.0, 0.0, a[2]) if posado else (a[0] + 4.2 * u, a[1] + 3.1 * u, a[2]))
    casa()
    vida(h, 1.0, 6406)
    cm = _planos(sc, [(24, [(1, (0.3, -2.6, 0.75), (0.0, Y, 1.35)), (fp - 1, (0.2, -2.35, 0.8), (0.0, Y, 1.35))]),
                      (24, [(fp, (0.0, -2.1, 1.3), (0.0, Y, 1.35)), (F(dur), (0.05, -2.45, 1.3), (0.0, Y, 1.35))])])
    temblor(cm, fp, 5, 0.03, 61)


ESCENAS = {"gancho": s_gancho, "salon": s_salon, "cole": s_cole, "merienda": s_merienda, "notas": s_notas, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¿MESSI?", "blanco", T["gancho"]["messi"], T["gancho"]["cristiano"] - 0.12),
               ("¿O CRISTIANO?", "amarillo", T["gancho"]["cristiano"] - 0.08, None)],
    "salon": [("8 BALONES DE ORO", "amarillo", T["salon"]["ocho"], T["salon"]["cristiano"] - 0.12),
              ("¡UN MUSEO!", "blanco", T["salon"]["museo"], None)],
    "cole": [("AL COLE EN BUS", "blanco", T["cole"]["cole"], T["cole"]["cristiano"] - 0.12),
             ("CORRIENDO", "amarillo", T["cole"]["corriendo"], None)],
    "merienda": [("MATE", "blanco", T["merienda"]["mate"], T["merienda"]["cristiano"] - 0.12),
                 ("AGUA", "amarillo", T["merienda"]["agua"], None)],
    "notas": [("¡UN 3!", "rojo", T["notas"]["suspendes"], T["notas"]["que"] - 0.12),
              ("¿QUÉ MIRÁS, BOBO?", "blanco", T["notas"]["que"], T["notas"]["cien"] - 0.16),
              ("100 ABDOMINALES", "amarillo", T["notas"]["cien"], None)],
    "cierre": [("¿MESSI O CR7?", "amarillo", 0.15, None)],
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
