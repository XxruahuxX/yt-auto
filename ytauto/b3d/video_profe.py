"""«¿Y si Cristiano fuera tu profe de gimnasia?»: una clase con él en el gimnasio del colegio.

Escenas: gancho (pita y los niños se quedan tiesos), abdominales (él vuela, ellos no), excusa (parte la nota en dos), examen (el balón
colgado), nota (el diez tachado y el siete) y cierre (la clase entera salta como él; enlaza con el gancho).

Fuente: Goal (salto de 2,56 m contra la Juventus, abril de 2018).

Caricatura (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_profe SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_profe --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/193_profe_gimnasia.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(cristiano=0.37, profe=1.49, gimnasia=1.93),
    "abdominales": dict(cien=0.15, abdominales=0.41, eso=1.21, calentar=1.81),
    "excusa": dict(traes=0.15, excusa=0.47, corres=1.19, doble=1.65),
    "examen": dict(examen=0.25, saltar=0.71, mas=1.31, el=1.61),
    "nota": dict(nota=0.37, alta=0.73, diez=1.33, siete=2.03),
    "cierre": dict(mandaselo=0.15, profe=0.87, gimnasia=1.17),
}

ROJO, VERDE, BLANCO, ORO = (206, 28, 40), (0, 105, 62), (250, 250, 252), (255, 200, 60)

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cube, key, limb, pivot, sphere
    from .escenario import balon
    from .famosos import CR7, manga_larga, melena, pantalon_largo
    from .hotel import _area, _mundo
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_iberia import _mat, de_pie, numero, placa
    from .video_maldicion import confeti_desde, temblor
    from .video_penalti import FPS, F, brazos_cruzados
    from .video_siu import polvo, siu
    from .video_temblor import _alto, _cilindro
    from .video_vecinos import _nino

OUT = "/tmp"
TOMAS = {"gancho": [(1.42, 9.0, "corto", "cr7")],                         # el pitido, en la cara
         "excusa": [(0.0, 0.58, "corto", "nino3")]}                      # la nota, de cerca; cómo la parte, de lejos
Y = -6.0
FONDO = -9.0                             # pared de las espalderas


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ gimnasio y clase
def gimnasio():
    """Parqué con líneas de colores, espalderas, ventanas altas, banco y colchonetas apiladas."""
    _mundo("gimnasio", (214, 232, 255), 0.5)
    cube("g_suelo", (0, -5, -0.05), (7, 6, 0.05), _mat("g_suelo", (222, 160, 96), 0.28, 0.5))
    for i in range(24):                                              # juntas del parqué
        cube(f"g_junta{i}", (-6.9 + 0.6 * i, -5, 0.0012), (0.008, 6, 0.001), _mat("g_junta", (188, 126, 70), 0.5, 0.2))
    for i, (x, c) in enumerate(((2.15, (40, 110, 200)), (-2.25, (236, 236, 240)))):
        cube(f"g_lin{i}", (x, -5, 0.003), (0.045, 6, 0.001), _mat(f"g_lin{i}", c, 0.4, 0.4))
    cube("g_lin_h", (0, -7.6, 0.0032), (7, 0.045, 0.001), _mat("g_lin_h", (214, 60, 50), 0.4, 0.4))
    cube("g_pared", (0, FONDO - 0.1, 5.1), (7, 0.1, 5.2), _mat("g_pared", (150, 206, 226), 0.9, 0.0))
    cube("g_zoc", (0, FONDO + 0.01, 0.6), (7, 0.02, 0.6), _mat("g_zoc", (40, 116, 170), 0.6, 0.2))
    mad = _mat("g_madera", (236, 178, 104), 0.45, 0.4)
    for j, x0 in enumerate((-2.15, 0.0, 2.15)):                      # espalderas
        for sx in (-1, 0, 1):
            cube(f"esp_v{j}{sx}", (x0 + 0.86 * sx, FONDO + 0.16, 1.45), (0.045, 0.1, 1.45), mad, bevel=0.015)
        for i in range(12):
            _cilindro(f"esp_h{j}{i}", (x0 - 0.86, FONDO + 0.22, 0.25 + 0.225 * i), (x0 + 0.86, FONDO + 0.22, 0.25 + 0.225 * i), 0.028, mad, verts=14)
    for j, x0 in enumerate((-2.15, 0.0, 2.15)):                      # ventanas altas
        cube(f"ven_m{j}", (x0, FONDO + 0.02, 4.35), (0.9, 0.04, 0.72), _mat("ven_m", BLANCO, 0.5, 0.3), bevel=0.02)
        cube(f"ven_c{j}", (x0, FONDO + 0.05, 4.35), (0.82, 0.03, 0.64), _mat("ven_c", (190, 230, 255), 0.2, 0.6), bevel=0.01)
        for k in (-1, 1):
            cube(f"ven_t{j}{k}", (x0 + 0.27 * k, FONDO + 0.08, 4.35), (0.025, 0.02, 0.64), _mat("ven_m", BLANCO, 0.5, 0.3))
    for i, c in enumerate(((40, 120, 210), (230, 70, 60), (250, 190, 50), (40, 120, 210))):  # colchonetas
        cube(f"colch{i}", (-2.55 + 0.03 * (i % 2), -8.15, 0.1 + 0.19 * i), (0.62, 0.42, 0.09), _mat(f"colch{i % 3}", c, 0.6, 0.2), bevel=0.05)
    _area((2.4, -1.4, 5.0), 300, 3.0, (1.0, 0.95, 0.88), rot=(math.radians(46), 0, math.pi - 0.4))
    _area((-2.8, -2.4, 3.6), 110, 2.4, (0.84, 0.92, 1.0), rot=(math.radians(58), 0, math.pi + 0.7))


NINOS = [
    dict(kit=(250, 196, 40), pelo="pinchos", pelo_col=(110, 62, 30), piel=(246, 204, 176), ojos=(70, 110, 60), alto=1.18),
    dict(kit=(70, 160, 230), pelo="rizos", pelo_col=(26, 18, 14), piel=(150, 98, 66), ojos=(60, 40, 26), alto=1.12),
    dict(kit=(110, 200, 120), pelo="coleta", pelo_col=(196, 120, 50), piel=(250, 212, 186), ojos=(60, 110, 160), alto=1.2),
    dict(kit=(240, 130, 60), pelo="raya", pelo_col=(44, 30, 22), piel=(226, 176, 136), ojos=(70, 46, 28), alto=1.08),
]


def nino(i):
    a = dict(NINOS[i])
    alto = a.pop("alto")
    p = Personaje(f"nino{i}", num="", pantalon=(44, 56, 110), medias=(245, 245, 250), ribete=BLANCO, **a).build()
    if a["pelo"] == "raya":
        melena(p, a["pelo_col"], largo=0.08, flequillo=True)
    return _nino(p, alto)


def profe(silbato=False):
    """Cristiano con chándal rojo, franjas verdes y silbato (en la boca o colgado del cuello)."""
    p = CR7("cr7")
    manga_larga(p)
    pantalon_largo(p)
    cor, oro = _mat("cordon", (30, 34, 50), 0.6, 0.1), _mat("silbato", (255, 214, 60), 0.25, 0.8)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.013, major_segments=40, minor_segments=8, location=(0, -0.05, 1.5), rotation=(0.45, 0, 0))
    o = bpy.context.active_object
    o.name = "cordon"
    o.data.materials.append(cor)
    attach(o, p.torso)
    c = HEAD_C + Vector((0, -HEAD_R - 0.09, -0.17)) if silbato else Vector((0.0, -0.33, 1.28))
    padre = p.neck if silbato else p.torso
    attach(_cilindro("silb_c", c + Vector((-0.045, 0, 0)), c + Vector((0.045, 0, 0)), 0.06, oro, verts=28), padre)
    cube("silb_b", tuple(c + Vector((0, 0.05, 0.038))), (0.04, 0.06, 0.02), oro, padre, bevel=0.006)
    return _alto(p, 1.87)


def pitido(q, f0, n=4):
    """Ondas del silbato: aros blancos de cara a la cámara que se abren desde la boca."""
    m = _mat("onda", (255, 255, 255), 0.6, 0.0)
    for i in range(n):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=8, rotation=(math.pi / 2, 0, 0))
        o = bpy.context.active_object
        o.name = f"onda{i}{f0}"
        o.data.materials.append(m)
        o.location = q
        f = f0 + 4 * i
        for ff, e in ((1, 0.001), (f - 1, 0.001), (f, 0.16), (f + 10, 1.15), (f + 11, 0.001)):
            key(o, ff, scale=(e,) * 3)


def firmes(p, f):
    p.pose(f, shoulders=((0.0, 0.06), (0.0, -0.06)), elbows=(-0.02, -0.02))


def tumbado(p, f, q, u, yaw):
    """Boca arriba con las rodillas dobladas; u = 0 tumbado del todo, 1 sentado."""
    key(p.root, f, location=Vector(q), rotation_euler=(-math.pi / 2, 0, yaw))
    p.pose(f, hips=(-0.95, -0.95), knees=(1.75, 1.75), shoulders=((-2.6 + 1.0 * u, 0.55), (-2.6 + 1.0 * u, -0.55)), elbows=(-2.2, -2.2), lean=1.25 * u)


FILA = ((1.04, 0.35), (0.6, 0.95), (-0.6, 0.95), (-1.04, 0.35))   # sitio de cada niño: (x, delante de Y)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Brazos cruzados, los mira; en «gimnasia» pita y los cuatro se cuadran del susto."""
    t = T["gancho"]
    n, fg = F(dur), F(t["gimnasia"]) - 2
    c = profe(silbato=True)
    de_pie(c, (0, Y - 0.35, 0), math.pi)
    brazos_cruzados(c, 1)
    c.expresion(1, "enfadado")
    for f, y_ in ((1, 0.35), (F(t["cristiano"]), 0.35), (F(t["cristiano"]) + 6, -0.35), (fg - 5, -0.35), (fg - 1, 0.0)):
        c.cabeza(f, y_, -0.05)
    c.cabeza(fg - 3, 0.0, 0.12)
    c.cabeza(fg, 0.0, -0.18)
    brazos_cruzados(c, fg - 5)
    c.pose(fg, shoulders=((0.35, 0.75), (0.35, -0.75)), elbows=(-1.5, -1.5), lean=0.14)
    rng = random.Random(3)
    for i, (x, dy) in enumerate(FILA):
        p = nino(i)
        q = Vector((x, Y + dy, 0))
        de_pie(p, q, math.pi)
        p.expresion(1, ("feliz", "picaro", "feliz", "feliz")[i])
        for k, f in enumerate(range(1, fg - 2, 7)):                  # charlan, distraídos
            p.cabeza(f, (-0.55 if i % 2 else 0.55) * (1 if k % 2 else 0.5), 0.05 * (k % 2))
            p.pose(f, shoulders=((-0.3 - 0.4 * (k % 2), 0.25), (-0.1, -0.25)), elbows=(-1.1, -0.5))
        f0 = fg + 2 + i % 2
        p.pose(f0 - 1, shoulders=((-0.3, 0.25), (-0.1, -0.25)), elbows=(-0.8, -0.5))
        firmes(p, f0 + 2)
        p.expresion(f0, "sorpresa")
        p.cabeza(f0 + 2, 0.0, 0.1)
        key(p.root, f0 - 1, location=q)
        key(p.root, f0 + 2, location=q + Vector((0, 0, 0.16)))
        key(p.root, f0 + 5, location=q)
        for f in range(f0 + 6, n + 3, 2):                            # tiemblan
            key(p.root, f, location=q + Vector((rng.uniform(-0.015, 0.015), 0, 0)))
    k = c.root.scale.x
    pitido((0, Y - 0.35 + (HEAD_R + 0.12) * k, (HEAD_C.z - 0.17) * k), fg)
    gimnasio()
    cm = _planos(sc, [(28, [(1, (0.1, -1.3, 1.45), (0.0, Y, 1.35)), (fg - 1, (0.05, -1.55, 1.45), (0.0, Y, 1.35)), (fg + 3, (0.0, -1.1, 1.5), (0.0, Y, 1.42)), (n, (0.0, -1.25, 1.5), (0.0, Y, 1.4))])])
    temblor(cm, fg, 9, 0.03)


def s_abdominales(sc, dur):
    """Delante, él a dos por segundo; detrás, un niño lento y otro que ya no se levanta."""
    t = T["abdominales"]
    n, fc = F(dur), F(t["calentar"])
    c = profe()
    yaw = -math.pi / 2
    for i, f in enumerate(range(1, n + 6, 5)):
        tumbado(c, f, (-1.08, Y + 0.95, 0.2), i % 2, yaw)
        c.cabeza(f, -0.6, 0.15 * (i % 2))
    c.expresion(1, "enfadado")
    c.expresion(F(t["eso"]), "feliz")
    a, b = nino(0), nino(1)
    for i, f in enumerate(range(1, n + 16, 15)):
        tumbado(a, f, (-0.95, Y - 0.55, 0.13), 0.75 * (i % 2), yaw)
        a.cabeza(f, -0.8, 0.1 * (i % 2))
    a.expresion(1, "dolor")
    for f, u in ((1, 0.8), (F(t["abdominales"]) + 8, 0.55), (F(t["eso"]) + 3, 0.0), (n + 2, 0.0)):   # cae y ya no sube
        tumbado(b, f, (-0.2, Y - 1.75, 0.13), u, yaw)
        b.cabeza(f, -0.9, 0.0)
    b.expresion(1, "dolor")
    b.expresion(F(t["eso"]) + 3, "triste")
    m = [_mat(f"est{i}", c_, 0.6, 0.2) for i, c_ in enumerate(((230, 70, 60), (40, 120, 210), (250, 190, 50)))]
    for i, (x, y, w) in enumerate(((0.0, Y + 0.95, 1.35), (-0.15, Y - 0.55, 1.0), (0.6, Y - 1.75, 1.0))):
        cube(f"estera{i}", (x, y, 0.03), (w, 0.42, 0.03), m[i], bevel=0.02)
    gimnasio()
    _planos(sc, [(28, [(1, (0.2, -0.75, 2.9), (0.1, Y, 0.55)), (fc, (0.1, -0.6, 2.95), (0.05, Y, 0.55)), (n, (0.05, -0.5, 3.0), (0.05, Y, 0.55))])])


def nota_mama(nombre, texto):
    g = pivot(nombre, (0, 0, 0))
    cube(nombre + "_h", (0, 0, 0), (0.27, 0.006, 0.19), _mat("papel_n", (255, 253, 244), 0.8, 0.0), g, bevel=0.004)
    placa(nombre + "_t", texto, 0.52, 0.2, (0, 0.012, 0.06), fondo=(255, 253, 244), tinta=(40, 60, 150), parent=g)
    for i, w in enumerate((0.2, 0.16)):                              # renglones
        cube(f"{nombre}_r{i}", (0.2 - w, 0.012, -0.075 - 0.06 * i), (w, 0.003, 0.009), _mat("renglon", (150, 160, 190), 0.8, 0.0), g)
    return g


def s_excusa(sc, dur):
    """El niño enseña la nota; pasa a manos del profe, que la parte en dos; el niño sale disparado."""
    t = T["excusa"]
    n, fx, fr = F(dur), F(t["excusa"]), F(t["corres"]) - 2
    c, p = profe(), nino(3)
    qc, qp = Vector((0.55, Y - 0.25, 0)), Vector((-0.62, Y + 0.45, 0))
    kc, kp = c.root.scale.x, p.root.scale.x
    de_pie(c, qc, math.pi + 0.3)
    fc = fx + 6                                                      # ya la tiene él
    for f, y_, pi_ in ((1, 0.35, 0.2), (fx, 0.35, 0.2), (fc, 0.0, 0.3), (fr - 3, 0.0, 0.3), (fr + 1, 0.0, 0.0), (fr + 8, 0.35, 0.1), (n + 2, 0.35, 0.1)):
        c.cabeza(f, y_, pi_)
    c.expresion(1, "picaro")
    c.expresion(fr, "enfadado")
    brazos_cruzados(c, 1)
    brazos_cruzados(c, fx - 1)
    for f, a in ((fc, 0.05), (fr - 2, 0.05), (fr + 2, 0.75), (fr + 8, 0.75)):                      # la coge y la parte
        c.pose(f, shoulders=((-1.0, a), (-1.0, -a)), elbows=(-0.75, -0.75), lean=0.04)
    c.pose(fr + 13, shoulders=((0.25, 0.75), (-1.45, -0.75)), elbows=(-1.5, -0.05), lean=0.08)       # ¡a correr!
    # el niño
    de_pie(p, qp, math.pi - 0.3)
    p.cabeza(1, -0.15, -0.2)
    p.expresion(1, "triste")
    p.pose(1, shoulders=((-1.1, 0.0), (-1.1, 0.0)), elbows=(-0.6, -0.6))
    p.pose(fx, shoulders=((-1.1, 0.0), (-1.1, 0.0)), elbows=(-0.6, -0.6))
    p.pose(fc, shoulders=((-0.2, 0.15), (-0.2, -0.15)), elbows=(-0.5, -0.5))
    p.cabeza(fc, -0.45, -0.25)
    p.cabeza(fr + 6, -0.45, -0.25)
    p.expresion(fr, "sorpresa")
    p.pose(fr + 1, shoulders=((-1.6, 0.4), (-1.6, -0.4)), elbows=(-0.6, -0.6))
    f2 = fr + 11
    p.place(tuple(qp), math.pi - 0.3, f2 - 3)
    p.correr(f2, n + 6, tuple(qp), (-3.2, Y + 0.7, 0), 1.45 * math.pi, pasos_s=4.2, amp=1.0)
    p.expresion(f2, "grito")
    polvo((qp.x + 0.1, qp.y, 0), f2 + 2, 9, 0.6, 5)
    # la nota y sus dos mitades
    g = nota_mama("nota", "EXCUSA")
    q0, q1 = qp + Vector((0.06, 0.62 * kp, 1.2 * kp)), qc + Vector((-0.12, 0.62 * kc, 1.18 * kc))
    for f, q, e in ((1, q0, 0.95), (fx - 1, q0, 0.95), (fx + 2, (q0 + q1) / 2 + Vector((0, 0.2, 0.25)), 1.0), (fc, q1, 1.05), (fr - 1, q1, 1.05), (fr, q1, 0.001)):
        key(g, f, location=q, scale=(e,) * 3)
    key(g, 1, scale=(0.95,) * 3)
    for s in (-1, 1):
        o = cube(f"mitad{s}", (0, 0, 0), (0.135, 0.006, 0.19), _mat("papel_n", (255, 253, 244), 0.8, 0.0), None, bevel=0.004)
        b = Vector(o.scale)
        for f, dx, dz, e in ((1, 0.14, 0, 0.001), (fr - 1, 0.14, 0, 0.001), (fr, 0.16, 0.0, 1.05), (fr + 3, 0.5, 0.06, 1.05), (fr + 8, 0.52, 0.04, 1.05), (fr + 14, 0.7, -0.35, 1.05), (fr + 20, 0.55, -0.8, 1.05), (fr + 26, 0.65, 0.03 - q1.z, 1.05)):
            u = max(0, f - fr - 8)
            key(o, f, location=q1 + Vector((s * dx, 0.02 * u, dz)), rotation_euler=(0.087 * u, s * (0.18 if f >= fr else 0) + s * 0.04 * u, 0), scale=b * e)
    gimnasio()
    _planos(sc, [(28, [(1, (-0.1, -1.6, 1.5), (0.0, Y, 1.3)), (fr - 3, (0.0, -1.85, 1.5), (0.05, Y, 1.3)), (fr + 12, (-0.05, -1.3, 1.45), (-0.05, Y, 1.25)), (n, (-0.1, -1.35, 1.45), (-0.12, Y, 1.25))])])


ZB, R_B = 3.05, 0.17                     # altura y radio del balón colgado


def s_examen(sc, dur):
    """El niño salta un palmo y mira hacia arriba; Cristiano sube, se queda en el aire y cabecea."""
    t = T["examen"]
    n, fs, fm = F(dur), F(t["saltar"]), F(t["mas"])
    p, c = nino(1), profe()
    k = c.root.scale.x
    qn, x0 = Vector((0.85, Y + 0.35, 0)), 0.0
    de_pie(p, qn, math.pi + 0.25)
    p.expresion(1, "feliz")
    f0 = 4
    while f0 + 10 < fs + 14:                                         # el niño lo intenta
        for df, z, h in ((0, 0.0, -0.8), (4, 0.2, 0.1), (8, 0.0, -0.5), (10, 0.0, 0.0)):
            key(p.root, f0 + df, location=qn + Vector((0, 0, z)))
            p.pose(f0 + df, hips=(h, h), knees=(-1.6 * h if h < 0 else 0.1,) * 2, pelvis_z=0.16 * min(h, 0), shoulders=((-2.8 if z else 0.4, 0.2), (-2.8 if z else 0.4, -0.2)), elbows=(-0.1, -0.1))
        f0 += 12
    p.cabeza(1, 0.35, -0.35)
    p.cabeza(fm, 0.4, -0.45)
    p.expresion(fm + 2, "sorpresa")
    # él: carrerilla corta, salto y cabezazo
    fj = max(fs + 2, fm - 8)
    fh = fj + 9
    q0, q1 = Vector((-0.75, Y - 0.5, 0)), Vector((-0.42, Y, 0))
    c.place(tuple(q0), math.pi, 1)
    brazos_cruzados(c, 1)
    brazos_cruzados(c, fj - 8)
    c.expresion(1, "picaro")
    c.cabeza(1, -0.35, 0.0)
    c.cabeza(fj - 8, 0.0, -0.3)
    c.place(tuple(q0), math.pi, fj - 5)
    c.pose(fj - 2, hips=(-1.1, -1.1), knees=(1.7, 1.7), shoulders=((0.9, 0.2), (0.9, -0.2)), elbows=(-0.3, -0.3), lean=0.5, pelvis_z=-0.3)
    zc = ZB - R_B - (HEAD_C.z + HEAD_R) * k + 0.03
    for f, q, z in ((fj - 2, q0, 0.0), (fj, q0, 0.0), (fj + 4, q0.lerp(q1, 0.6), 0.75 * zc), (fh, q1, zc), (fh + 5, q1, 0.96 * zc), (fh + 13, q1, 0.45 * zc), (fh + 17, q1, 0.0)):
        c.place((q.x, q.y, z), math.pi, f)
    c.pose(fj + 3, hips=(0.3, 0.3), knees=(0.5, 0.5), shoulders=((-2.0, 0.6), (-2.0, -0.6)), elbows=(-0.4, -0.4), lean=-0.2)
    c.pose(fh, hips=(0.35, 0.5), knees=(1.1, 1.3), shoulders=((-0.6, 1.0), (-0.6, -1.0)), elbows=(-0.7, -0.7), lean=0.05)
    c.pose(fh + 8, hips=(0.2, 0.3), knees=(0.7, 0.8), shoulders=((-0.6, 1.1), (-0.6, -1.1)), elbows=(-0.5, -0.5), lean=0.0)
    c.expresion(fj, "enfadado")
    c.expresion(fh, "grito")
    c.cabeza(fh - 3, 0.0, -0.3)
    c.cabeza(fh + 1, 0.0, 0.1)
    # balón colgado: péndulo al golpe
    g = pivot("cuerda", (q1.x, Y, ZB + 2.6))
    g.rotation_mode = "XYZ"
    _cilindro("cuerda_c", (q1.x, Y, ZB + 2.6), (q1.x, Y, ZB + R_B), 0.014, _mat("cuerda", (240, 226, 190), 0.8, 0.0), g, verts=10)
    b = balon((0, 0, 0), R_B)
    b.location = (q1.x, Y, ZB)
    attach(b, g)
    for f, a in ((1, 0.0), (fh - 1, 0.0), (fh + 4, 0.42), (fh + 13, -0.3), (fh + 22, 0.2), (fh + 31, -0.1)):
        key(g, f, rotation_euler=(-0.3 * a, a, 0))
    gimnasio()
    cm = _planos(sc, [(28, [(1, (0.15, -1.5, 1.6), (0.1, Y, 1.75)), (fj, (0.1, -1.3, 1.6), (0.1, Y, 1.85)), (fh, (0.0, -0.7, 2.0), (0.05, Y, 2.35)), (n, (0.0, -0.9, 2.0), (0.05, Y, 2.3))])])
    temblor(cm, fh, 7, 0.04)


XP = -0.12                               # centro de la pizarra


def s_nota(sc, dur):
    """Pizarra con un 10: se tacha solo de rojo, cae y aparece un 7 de oro; el niño levanta los brazos."""
    t = T["nota"]
    n, fd, f7 = F(dur), F(t["diez"]), F(t["siete"])
    c, p = profe(), nino(0)
    de_pie(c, (1.06, Y + 0.25, 0), math.pi + 0.3)
    c.expresion(1, "picaro")
    for f, y_ in ((1, 0.0), (F(t["nota"]), 0.0), (F(t["nota"]) + 6, 0.5), (f7 - 4, 0.5), (f7 + 2, 0.0)):
        c.cabeza(f, y_, 0.0)
    c.pose(1, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    c.pose(fd - 6, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    for i, f in enumerate((fd - 1, fd + 3, fd + 7, fd + 11)):        # lo tacha en el aire
        c.pose(f, shoulders=((0.25, 0.75), (-1.75 + 0.5 * (i % 2), -0.75 - 0.2 * (i % 2))), elbows=(-1.5, -0.1))
    c.pose(f7 - 3, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    c.pose(f7 + 2, shoulders=((0.25, 0.75), (-0.5, -2.3)), elbows=(-1.5, -0.2))
    c.expresion(f7, "feliz")
    q = Vector((-0.95, Y + 0.75, 0))
    de_pie(p, q, math.pi - 0.25)
    p.expresion(1, "feliz")
    p.cabeza(1, -0.6, -0.25)
    p.cabeza(fd + 6, -0.6, -0.25)
    p.expresion(fd + 4, "sorpresa")
    p.cabeza(f7 - 2, -0.6, -0.25)
    p.cabeza(f7 + 3, -0.1, 0.0)
    p.expresion(f7 + 1, "grito")
    for i, f in enumerate(range(f7 + 1, n + 8, 5)):                  # bota de alegría
        p.pose(f, shoulders=((-0.3, 2.4), (-0.3, -2.4)), elbows=(-0.2, -0.2))
        key(p.root, f, location=q + Vector((0, 0, 0.17 * (i % 2))))
    key(p.root, f7 - 2, location=q)
    p.pose(f7 - 3, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    # pizarra con ruedas
    yp, zp = Y - 0.95, 2.02
    ma = _mat("piz_m", (226, 168, 96), 0.45, 0.4)
    cube("piz", (XP, yp, zp), (1.12, 0.03, 0.78), _mat("piz", (30, 92, 72), 0.85, 0.0))
    for s in (-1, 1):
        cube(f"piz_h{s}", (XP, yp + 0.02, zp + 0.8 * s), (1.18, 0.05, 0.045), ma, bevel=0.015)
        cube(f"piz_v{s}", (XP + 1.14 * s, yp + 0.02, zp - 0.6), (0.045, 0.05, 1.42), ma, bevel=0.015)
        cube(f"piz_p{s}", (XP + 1.14 * s, yp, 0.1), (0.05, 0.38, 0.04), ma, bevel=0.015)
    tiza = _mat("tiza", (250, 250, 244), 0.9, 0.0)
    d = numero("diez", "10", (XP, yp + 0.06, zp), 1.45, tiza)
    for f, dz, e, r in ((1, 0, 1.0, 0.0), (F(t["alta"]), 0, 1.0, 0.0), (F(t["alta"]) + 3, 0, 1.12, 0.0), (F(t["alta"]) + 7, 0, 1.0, 0.0), (f7 - 8, 0, 1.0, 0.0), (f7 - 1, -2.6, 1.0, 0.8)):
        key(d, f, location=(XP, yp + 0.06 + (0.12 if dz else 0), zp + dz), scale=(e,) * 3, rotation_euler=(math.pi / 2, r, math.pi))
    key(d, f7, scale=(0.001,) * 3)
    rj = _mat("tiza_r", (240, 50, 50), 0.6, 0.1)
    for i, s in enumerate((-1, 1)):                                  # el aspa roja
        o = cube(f"aspa{i}", (0, yp + 0.34, zp), (0.9, 0.02, 0.07), rj, None, bevel=0.015)
        b = Vector(o.scale)
        f0 = fd + 1 + 6 * i
        for f, e, dz, r in ((1, 0.001, 0, 0), (f0 - 1, 0.001, 0, 0), (f0 + 4, 1.0, 0, 0), (f7 - 8, 1.0, 0, 0), (f7 - 1, 1.0, -2.6, 0.6)):
            key(o, f, location=(XP, yp + 0.34, zp + dz), rotation_euler=(0, s * 0.72 + r, 0), scale=(b.x * e, b.y, b.z * (1 if e > 0.01 else 0.001)))
        key(o, f7, scale=(0.0001,) * 3)
    s7 = numero("siete", "7", (XP, yp + 0.12, zp), 1.75, _mat("siete", ORO, 0.22, 0.9))
    for f, e, r in ((1, 0.001, 0), (f7 - 3, 0.001, -2.5), (f7 + 2, 1.25, 0.12), (f7 + 6, 0.95, 0.0), (f7 + 9, 1.0, 0.0), (n + 2, 1.06, 0.0)):
        key(s7, f, scale=(e,) * 3, rotation_euler=(math.pi / 2, 0, math.pi + r))
    confeti_desde((0, Y + 0.2, 3.6), 1.6, 1.4, 90, f7, n + 20, 3)
    gimnasio()
    cm = _planos(sc, [(28, [(1, (-0.1, -1.0, 1.65), (0.0, Y, 1.55)), (fd, (-0.05, -1.2, 1.65), (0.0, Y, 1.55)), (f7, (0.0, -1.05, 1.7), (0.0, Y, 1.6)), (n, (0.0, -1.3, 1.7), (0.0, Y, 1.6))])])
    temblor(cm, f7, 7, 0.03)


def s_cierre(sc, dur):
    """Cristiano y los cuatro saltan, giran y caen clavados a la vez; luego se cruza de brazos como al principio."""
    t = T["cierre"]
    n = F(dur)
    f1 = F(t["profe"]) + 2
    f0 = f1 - 13
    c = profe()
    q = Vector((0, Y - 0.35, 0))
    de_pie(c, q, math.pi)
    c.expresion(1, "enfadado")
    c.pose(1, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    siu(c, f0, f1, q, q, 0.75, vueltas=1, yaw0=math.pi)
    for i, (x, dy) in enumerate(FILA):
        p = nino(i)
        qn = Vector((x, Y + dy, 0))
        de_pie(p, qn, math.pi)
        p.expresion(1, "feliz")
        siu(p, f0 + i % 2, f1 + i % 2, qn, qn, 0.5, vueltas=1, yaw0=math.pi)
        polvo(qn, f1 + i % 2, 6, 0.4, 7 + i)
    polvo(q, f1, 9, 0.7, 3)
    gimnasio()
    cm = _planos(sc, [(28, [(1, (0.0, -1.2, 1.6), (0.0, Y, 1.6)), (f1, (0.0, -0.95, 1.6), (0.0, Y, 1.62)), (n, (0.0, -1.3, 1.6), (0.0, Y, 1.6))])])
    temblor(cm, f1, 8, 0.05)


ESCENAS = {"gancho": s_gancho, "abdominales": s_abdominales, "excusa": s_excusa, "examen": s_examen, "nota": s_nota, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("PROFE CRISTIANO", "rojo", T["gancho"]["profe"], None)],
    "abdominales": [("100 ABDOMINALES", "amarillo", T["abdominales"]["cien"], T["abdominales"]["eso"] - 0.1), ("SOLO EL CALENTAMIENTO", "blanco", T["abdominales"]["eso"], None)],
    "excusa": [("CORRES EL DOBLE", "rojo", T["excusa"]["corres"], None)],
    "examen": [("SU SALTO: 2,56 M", "amarillo", T["examen"]["mas"], None)],
    "nota": [("NOTA MÁXIMA: 7", "amarillo", T["nota"]["siete"], None)],
    "cierre": [("¿APROBARÍAS?", "amarillo", T["cierre"]["profe"], None)],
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
