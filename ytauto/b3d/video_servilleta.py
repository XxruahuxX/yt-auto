"""«La servilleta que vale casi 1 millón» (vídeo 159).

Datos (del guion, comprobados por el otro hilo con Soccerway, NPR y messixronaldo.com): el 14-dic-2000 Carles Rexach
escribió en una servilleta el compromiso del Barcelona de fichar a Messi (13 años); en mayo de 2024 se vendió en
Bonhams por 889.000 euros (969.000 dólares); Messi marcó 672 goles con el Barcelona.

Escenas: gancho (la servilleta gigante, firmada, brilla y gira; «casi 1 millón»), club («2000»: Messi niño, con ropa
de calle, espera; un directivo duda), firma (en una mesa, el directivo coge la servilleta y firma), goles (Messi
adulto de azulgrana; contador «672» y balones), subasta (atril con mazo: golpe y «889.000 €») y cierre (la servilleta
en la mesa y una papelera al lado; «?»).

Caricaturas (parodia); Messi niño con ropa de calle y gesto alegre. Sin escudos ni logos.
Tiempos ajustados a la voz Orus con Whisper (24-dic).
Uso: igual que video_mano.py. Guion y voz: guiones/159_servilleta_messi.yaml."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

OUT = "/tmp"
PAPEL, TINTA, MADERA, TRAJE = (250, 248, 238), (30, 40, 120), (140, 92, 54), (36, 38, 48)

if bpy is not None:
    from . import video_mano as vmn
    from .core import key
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_barca_no import caja, pivote, messi, agente, estadio
    from .video_iberia import numero, oro_m, _mat
    from .video_maldicion import aparecer, confeti_desde, oculto
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, mirar_a


def _set_out(o):
    global OUT
    OUT = o
    vmn._set_out(o)


def planos(sc, tomas, temblores=()):
    return vmn.planos(sc, tomas, temblores)


def servilleta(n, loc, s=1.0, rot=(0, 0, 0)):
    """Servilleta de papel con unas líneas de «escritura» y una firma (garabato azul). De pie, de cara a la cámara."""
    root = pivote(n, loc)
    x, y, z = loc
    caja(n + "_papel", (x, y, z), (0.6, 0.008, 0.6), PAPEL, root)
    for i in range(4):
        caja(f"{n}_linea{i}", (x - 0.04, y + 0.006, z + 0.18 - 0.09 * i), (0.44 - 0.06 * (i % 2), 0.002, 0.012), TINTA, root)
    for k in range(6):                                  # firma: zigzag
        caja(f"{n}_firma{k}", (x - 0.12 + 0.05 * k, y + 0.006, z - 0.2 + 0.025 * (k % 2)), (0.06, 0.002, 0.012), TINTA,
             root, rot=(0, 0.6 * (1 if k % 2 else -1), 0))
    root.rotation_euler = rot                           # al final: los hijos ya cuelgan de la raíz
    root.scale = (s, s, s)
    return root


def mesa(loc):
    x, y, _ = loc
    caja("mesa_tablero", (x, y, 0.75), (1.6, 0.9, 0.05), MADERA)
    for sx in (-1, 1):
        for sy in (-1, 1):
            caja(f"mesa_pata{sx}{sy}", (x + 0.72 * sx, y + 0.38 * sy, 0.37), (0.06, 0.06, 0.74), MADERA)


def nino(n="messi_nino"):
    p = Personaje(n, kit=(70, 130, 90), num="", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158),
                  ojos=(80, 55, 30), pantalon=(40, 60, 110), medias=(245, 245, 250), ribete=(245, 245, 250)).build()
    return _alto(p, 1.2)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Fotograma 0: la servilleta en primer plano, girando y brillando; «millón» (1,5): «~1 MILLÓN»."""
    sv = servilleta("serv", (0.0, -6.0, 1.75), 2.3)
    for f in range(1, F(dur) + 2, 4):
        key(sv, f, rotation_euler=(0.05 * math.sin(f / 9), 0, 0.35 * math.sin(f / 14)))
    n = numero("millon", "1.000.000 $", (0.0, -6.4, 2.85), 0.42, oro_m())
    aparecer(n, F(1.5))
    confeti_desde((0.0, -6.0, 3.6), 2.0, 3.0, 90, F(1.5), F(dur) + 24, 1591)
    estadio()
    planos(sc, [(32, [(1, (0.0, -2.6, 1.7), (0.0, -6.0, 1.7)), (F(1.5), (0.0, -2.9, 1.8), (0.0, -6.0, 1.8))]),
                (28, [(F(1.5) + 1, (0.5, -2.8, 2.2), (0.0, -6.0, 2.2)), (F(dur), (0.4, -3.1, 2.25), (0.0, -6.0, 2.2))])])


def s_club(sc, dur):
    """«Año 2000» (0,15): «2000»; Messi niño espera con un balón; «no se decide» (2,2): el directivo se rasca la cabeza."""
    m = nino()
    lm = Vector((-0.5, -6.0, 0))
    m.place(tuple(lm), mirar_a(lm, (0, 0)), 1)
    m.reposo(1)
    m.expresion(1, "feliz")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(-0.2, -5.9, 0.11), segments=20, ring_count=10)
    bpy.context.active_object.data.materials.append(_mat("balon_b", (250, 250, 250), 0.4, 0.3))
    d = agente("directivo")
    ld = Vector((1.0, -6.1, 0))
    d.place(tuple(ld), mirar_a(ld, (-0.5, -6.0)), 1)
    d.reposo(1)
    d.expresion(1, "picaro")
    f_duda = F(2.6)
    d.place(tuple(ld), mirar_a(ld, (-0.5, -6.0)), f_duda - 6)
    d.place(tuple(ld), mirar_a(ld, (0.6, 0.0)), f_duda)      # se gira hacia cámara para dudar
    d.pose(f_duda, shoulders=((-0.1, 0.1), (-2.6, -0.3)), elbows=(-0.2, -1.6))
    d.expresion(f_duda, "sorpresa")
    n = numero("anio", "2000", (0.3, -6.6, 2.55), 0.45, oro_m())
    aparecer(n, F(0.5))
    key(n, F(1.1) - 1, scale=(1, 1, 1))
    key(n, F(1.1), scale=(0.001, 0.001, 0.001))      # fuera antes del plano corto del niño
    vida(m, dur, 1592)
    vida(d, dur, 1593)
    estadio()
    planos(sc, [(28, [(1, (0.5, -1.7, 1.6), (0.45, -6.0, 1.4)), (F(1.1), (0.5, -2.0, 1.6), (0.45, -6.0, 1.4))]),
                (40, [(F(1.1) + 1, (-0.6, -3.2, 1.05), (-0.5, -6.0, 0.95)), (f_duda - 1, (-0.6, -3.4, 1.05), (-0.5, -6.0, 0.95))]),
                (36, [(f_duda, (1.1, -3.3, 1.75), (1.0, -6.1, 1.7)), (F(dur), (1.1, -3.5, 1.75), (1.0, -6.1, 1.7))])])


def s_firma(sc, dur):
    """«En una comida» (0,15): mesa con platos; «coge lo que tiene a mano» (1,6): levanta la servilleta; «firma» (3,4):
    garabato y primer plano de la servilleta."""
    mesa((0.0, -6.0, 0))
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.18, depth=0.02, location=(0.45 * sx, -5.85, 0.79), vertices=32)
        bpy.context.active_object.data.materials.append(_mat("plato", (245, 245, 245), 0.3, 0.6))
    d = agente("directivo_f")
    ld = Vector((0.0, -6.75, 0))
    d.place(tuple(ld), mirar_a(ld, (0, 0)), 1)
    d.reposo(1)
    d.expresion(1, "picaro")
    sv = servilleta("serv_f", (0.0, -5.75, 0.79), 0.5, rot=(-math.pi / 2, 0, 0))
    f_coge, f_firma = F(1.5), F(2.75)
    key(sv, f_coge, location=Vector((0.0, -5.75, 0.79)), rotation_euler=(-math.pi / 2, 0, 0))
    key(sv, f_coge + 8, location=Vector((0.0, -5.75, 1.25)), rotation_euler=(-0.2, 0, 0))
    d.pose(f_coge, shoulders=((-0.6, 0.1), (-0.6, -0.1)), elbows=(-0.8, -0.8), lean=0.2)
    d.pose(f_firma, shoulders=((-1.0, 0.2), (-0.9, -0.2)), elbows=(-0.9, -1.3), lean=0.25)
    d.pose(f_firma + 8, shoulders=((-1.0, 0.2), (-1.1, -0.1)), elbows=(-0.9, -1.1), lean=0.25)
    d.expresion(f_firma, "feliz")
    vida(d, dur, 1594)
    estadio()
    planos(sc, [(28, [(1, (0.0, -3.0, 1.9), (0.0, -6.2, 1.2)), (f_coge - 1, (0.0, -3.3, 1.9), (0.0, -6.2, 1.2))]),
                (32, [(f_coge, (0.6, -3.6, 1.5), (0.0, -6.2, 1.3)), (f_firma - 1, (0.5, -3.8, 1.5), (0.0, -6.2, 1.3))]),
                (32, [(f_firma, (0.0, -3.7, 1.55), (0.0, -6.0, 1.45)), (F(dur), (0.0, -3.9, 1.55), (0.0, -6.0, 1.45))])])


def s_goles(sc, dur):
    """«Aquel chico» (0,15): Messi adulto de azulgrana; «672 goles» (1,4): contador que sube y balones que caen."""
    m = messi("messi_g")
    lm = Vector((0.0, -6.0, 0))
    m.place(tuple(lm), mirar_a(lm, (0, 0)), 1)
    m.reposo(1)
    m.expresion(1, "picaro")
    f_g = F(0.85)
    m.pose(f_g + 4, shoulders=((-0.2, 1.4), (-0.2, -1.4)), elbows=(-0.2, -0.2))
    m.expresion(f_g, "grito")
    pasos = ["100", "300", "500", "672"]
    for i, tx in enumerate(pasos):
        n = numero(f"cont{i}", tx, (0.0, -6.4, 2.9), 0.5, oro_m())
        f0 = f_g + 10 * i                               # aparecer() fija la escala hasta f0+8
        aparecer(n, f0)
        if i < len(pasos) - 1:
            key(n, f0 + 9, scale=(0.001, 0.001, 0.001))
    for k in range(14):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0, 0, 0), segments=16, ring_count=8)
        b = bpy.context.active_object
        b.name = f"bal{k}"
        b.data.materials.append(_mat("balon_b", (250, 250, 250), 0.4, 0.3))
        x = -1.2 + 0.18 * k
        f0 = f_g + 2 * k
        oculto(b, f0)
        key(b, f0, location=Vector((x, -6.5 + 0.1 * (k % 3), 3.6)))
        key(b, f0 + 14, location=Vector((x, -6.5 + 0.1 * (k % 3), 0.11)))
    vida(m, dur, 1595)
    estadio()
    planos(sc, [(28, [(1, (0.0, -2.4, 1.7), (0.0, -6.0, 1.5)), (f_g - 1, (0.0, -2.6, 1.7), (0.0, -6.0, 1.5))]),
                (24, [(f_g, (0.3, -2.4, 2.0), (0.0, -6.0, 2.0)), (F(dur), (0.2, -2.7, 2.0), (0.0, -6.0, 2.0))])])


def s_subasta(sc, dur):
    """«En 2024» (0,4): «2024»; atril con la servilleta en una vitrina; «se vendió» (1,6): ¡mazazo! y «889.000 €»."""
    caja("atril", (0.75, -6.0, 0.55), (0.6, 0.45, 1.1), (90, 40, 30))
    caja("vitrina_base", (-0.55, -6.0, 0.5), (0.7, 0.5, 1.0), (40, 40, 48))
    servilleta("serv_s", (-0.55, -6.0, 1.45), 0.7)
    sub = agente("subastador")
    ls = Vector((0.75, -6.6, 0))
    sub.place(tuple(ls), mirar_a(ls, (0, 0)), 1)
    sub.reposo(1)
    sub.expresion(1, "picaro")
    f_v = F(2.05)
    sub.pose(f_v - 6, shoulders=((-0.1, 0.1), (-2.8, -0.2)), elbows=(-0.2, -0.3))
    sub.pose(f_v, shoulders=((-0.1, 0.1), (-1.3, -0.2)), elbows=(-0.2, -0.6))
    sub.expresion(f_v, "grito")
    n1 = numero("anio", "2024", (0.0, -6.8, 2.75), 0.4, oro_m())
    aparecer(n1, F(0.5))
    key(n1, F(1.0) - 1, scale=(1, 1, 1))
    key(n1, F(1.0), scale=(0.001, 0.001, 0.001))     # fuera al cortar al subastador (lo dice el rótulo)
    n2 = numero("precio", "889.000 €", (-0.55, -6.3, 2.3), 0.3, oro_m())
    aparecer(n2, f_v)
    confeti_desde((0.0, -6.0, 3.4), 2.0, 3.0, 90, f_v, F(dur) + 24, 1596)
    vida(sub, dur, 1597)
    estadio()
    planos(sc, [(28, [(1, (0.1, -2.6, 1.8), (0.1, -6.2, 1.6)), (F(1.0), (0.1, -2.9, 1.8), (0.1, -6.2, 1.6))]),
                (34, [(F(1.0) + 1, (1.0, -3.4, 1.9), (0.75, -6.6, 1.55)), (f_v - 1, (0.95, -3.6, 1.9), (0.75, -6.6, 1.55))]),
                (34, [(f_v, (-0.6, -3.4, 1.85), (-0.55, -6.0, 1.8)), (F(dur), (-0.6, -3.6, 1.85), (-0.55, -6.0, 1.8))])],
           temblores=[(f_v, 6, 0.05)])


def s_cierre(sc, dur):
    """La servilleta en la mesa y, al lado, una papelera; «?» dorada."""
    mesa((0.0, -6.0, 0))
    servilleta("serv_c", (-0.15, -5.95, 0.79), 0.55, rot=(-math.pi / 2, 0, 0.2))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.5, location=(1.15, -5.6, 0.25), vertices=32)
    bpy.context.active_object.data.materials.append(_mat("papelera", (70, 90, 110), 0.5, 0.2))
    q = numero("preg", "?", (0.0, -6.3, 1.6), 0.5, oro_m())
    aparecer(q, F(0.6))
    estadio()
    planos(sc, [(30, [(1, (0.2, -3.2, 2.0), (0.2, -6.0, 0.95)), (F(dur), (0.2, -3.5, 2.0), (0.2, -6.0, 0.95))])])


ESCENAS = {"gancho": s_gancho, "club": s_club, "firma": s_firma, "goles": s_goles, "subasta": s_subasta,
           "cierre": s_cierre}

ROTULOS = {
    "gancho": [("ESTA SERVILLETA...", "blanco", 0.15, 1.45), ("¡CASI 1 MILLÓN!", "amarillo", 1.5, None)],
    "club": [("AÑO 2000", "blanco", 0.15, 1.05), ("MESSI: 13 AÑOS", "amarillo", 1.1, 2.55),
             ("EL BARÇA DUDA", "blanco", 2.6, None)],
    "firma": [("EN UNA COMIDA...", "blanco", 0.15, 2.7), ("¡FIRMA EN LA SERVILLETA!", "amarillo", 2.75, None)],
    "goles": [("AQUEL CHICO...", "blanco", 0.15, 0.8), ("672 GOLES CON EL BARÇA", "amarillo", 0.85, None)],
    "subasta": [("2024: SUBASTA", "blanco", 0.5, 2.0), ("889.000 €", "amarillo", 2.05, None)],
    "cierre": [("MIRA BIEN...", "amarillo", 0.15, None)],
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
