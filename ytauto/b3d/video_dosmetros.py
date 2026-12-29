"""«¿Y si Messi midiera dos metros?»: a Messi se le estiran las piernas.

Escenas: gancho (crece entre Haaland y Courtois), cabeza (remata sin saltar), cano (un niño le pasa entre las piernas), cama (los pies
fuera), real (1,70 m y ocho Balones de Oro) y cierre (los altos se ríen hasta que saca un balón de oro; enlaza
con el gancho).

Fuente: El Debate (ene-2026).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_dosmetros SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_dosmetros --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/194_messi_dos_metros.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.43, midiera=0.73, dos=1.19, metros=1.51),
    "cabeza": dict(cabeza=0.33, quien=1.35, parara=1.63),
    "cano": dict(nino=1.25, haria=1.71, cano=2.03),
    "cama": dict(dormiria=0.21, pies=0.85, fuera=0.97),
    "real": dict(realidad=0.29, setenta=1.13, tiene=1.97, ocho=2.25, oro=3.27),
    "cierre": dict(mandaselo=0.15, amigo=0.67, bajito=0.95),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, pivot, sphere
    from .escenario import balon
    from .famosos import COURTOIS, HAALAND, _pon_mat
    from .hotel import _area, _mundo
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_dieces import campo, messi, rival
    from .video_iberia import _mat, de_pie, numero
    from .video_maldicion import confeti_desde, temblor
    from .video_penalti import FPS, F, brazos_cruzados
    from .video_piso import dormido
    from .video_robo import balon_oro, sala
    from .video_siu import piernas, polvo
    from .video_temblor import _alto, _cilindro
    from .video_vecinos import _nino

OUT = "/tmp"
TOMAS = {"gancho": [(1.13, 9.0, "bajo", "messi")],                          # el segundo estirón, desde abajo
         "cabeza": [(1.0, 9.0, "bajo", "messi")],
         "cama": [],                                                         # la cámara de la escena acaba en los pies: que se vean
         "real": [(1.85, 2.6, "corto", "messi")],
         "cierre": [(0.90, 9.0, "bajo", "messi")]}
Y = -6.0
S = 2.2                                  # cuánto se estiran las piernas
PATA = 0.615                             # de la cadera a la suela, sin estirar


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ piernas de goma
def estira(p, f, s):
    """Piernas s veces más largas; las botas conservan su forma."""
    if not hasattr(p, "_botas"):
        p._botas = [(o, o.scale.copy()) for o in (bpy.data.objects.get(f"{p.n}_{q}{l}") for q in ("bota", "suela") for l in "LR") if o]
    for nm in "LR":
        key(p.hip[nm], f, scale=(1, 1, s))
    for o, e in p._botas:
        key(o, f, scale=(e.x, e.y, e.z / s))


def pose(p, f, s, pelvis_z=0.0, **kw):
    """`pose` con las piernas estiradas: sube la cadera lo que han crecido."""
    p.pose(f, pelvis_z=pelvis_z + PATA * (s - 1), **kw)
    estira(p, f, s)


def boing(p, f0, a, b, **kw):
    """De a a b con dos rebotes."""
    for df, u in ((0, 0.0), (4, 1.18), (7, 0.92), (10, 1.05), (13, 1.0)):
        pose(p, f0 + df, a + (b - a) * u, **kw)


def coronilla(p, s=1.0):
    """Altura del centro de la cabeza con las piernas a escala s."""
    return (HEAD_C.z + PATA * (s - 1)) * p.root.scale.x


def haaland():
    return _alto(HAALAND("haaland"), 1.95)


def courtois():
    return _alto(COURTOIS("courtois"), 2.0)


JARRAS = dict(shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
BRAZOS = dict(shoulders=((0.05, 0.15), (0.05, -0.15)), elbows=(-0.2, -0.2))


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Los dos altos lo miran desde arriba; crece en dos tirones y ahora mira él."""
    t = T["gancho"]
    n, f1, f2 = F(dur), F(t["midiera"]), F(t["dos"])
    m, h, c = messi(), haaland(), courtois()
    de_pie(m, (0, Y + 0.25, 0), math.pi)
    pose(m, 1, 1.0, **BRAZOS)
    pose(m, f1 - 1, 1.0, **BRAZOS)
    boing(m, f1, 1.0, 1.45, shoulders=((0.0, 0.9), (0.0, -0.9)), elbows=(-0.4, -0.4))
    boing(m, max(f2, f1 + 14), 1.45, S, shoulders=((0.0, 1.1), (0.0, -1.1)), elbows=(-0.4, -0.4))
    pose(m, n + 6, S, **JARRAS)
    m.expresion(1, "feliz")
    m.expresion(f1, "sorpresa")
    m.expresion(f2 + 12, "picaro")
    m.cabeza(1, 0.0, 0.0)
    m.cabeza(f2 + 8, 0.0, 0.1)
    m.cabeza(f2 + 14, 0.45, 0.3)
    for p, s in ((h, 1), (c, -1)):                                  # s: +1 a la izquierda de la pantalla
        de_pie(p, (0.98 * s, Y - 0.25, 0), math.pi + 0.15 * s)
        p.pose(1, **JARRAS)
        p.expresion(1, "picaro")
        for f, pi_ in ((1, 0.3), (f1, 0.3), (f1 + 6, 0.05), (f2, 0.05), (f2 + 7, -0.4), (n + 2, -0.4)):
            p.cabeza(f, 0.55 * s, pi_)
        p.expresion(f2 + 4, "sorpresa")
        p.pose(f2, **JARRAS)
        p.pose(f2 + 7, **BRAZOS)
    polvo((0, Y + 0.35, 0), f1, 8, 0.6, 1)
    polvo((0, Y + 0.35, 0), max(f2, f1 + 14), 10, 0.8, 2)
    campo()
    cm = _planos(sc, [(28, [(1, (0.0, -1.9, 1.6), (0.0, Y, 1.55)), (f1, (0.0, -1.8, 1.55), (0.0, Y, 1.6)), (f2 + 5, (0.0, -1.0, 1.5), (0.0, Y, 1.95)), (n, (0.0, -1.25, 1.45), (0.0, Y, 1.95))])])
    temblor(cm, f2, 8, 0.04)


def s_cabeza(sc, dur):
    """Centro desde la derecha: los defensas saltan y le llegan al pecho; él cabecea sin despegar los pies."""
    t = T["cabeza"]
    n, fm = F(dur), F(t["quien"])
    m = messi()
    qm = Vector((0, Y, 0))
    de_pie(m, qm, math.pi)
    for f, lean in ((1, 0.0), (fm - 9, 0.0), (fm - 4, -0.28), (fm, 0.22), (fm + 7, 0.0), (n + 2, 0.0)):
        pose(m, f, S, lean=lean, **(JARRAS if f in (1, fm - 9) else dict(shoulders=((0.3, 0.8), (0.3, -0.8)), elbows=(-0.5, -0.5))))
    for f in (1, n):
        piernas(m, f, 0.1)
    m.expresion(1, "picaro")
    m.expresion(fm - 3, "enfadado")
    m.expresion(fm + 4, "feliz")
    for f, y_, pi_ in ((1, -0.5, -0.1), (fm - 7, -0.35, -0.3), (fm - 3, 0.0, -0.3), (fm, 0.0, 0.2), (fm + 7, 0.0, 0.1)):
        m.cabeza(f, y_, pi_)
    for i, s in enumerate((1, -1)):
        r = rival(f"rival{i}", str(4 + i), 1.72)
        q = Vector((0.78 * s, Y + 0.3 - 0.2 * i, 0))
        r.place(tuple(q), math.pi + 0.35 * s, 1)
        f0 = 3 + 3 * i
        while f0 < n:                                                # saltan una y otra vez
            for df, z, hi, br in ((0, 0.0, -0.8, 0.5), (4, 0.24, 0.15, -2.8), (8, 0.24, 0.15, -2.8), (12, 0.0, -0.6, -0.6), (14, 0.0, -0.8, 0.5)):
                key(r.root, f0 + df, location=q + Vector((0, 0, z)))
                r.pose(f0 + df, hips=(hi, hi), knees=(max(0.15, -1.7 * hi),) * 2, pelvis_z=0.17 * min(hi, 0), shoulders=((br, 0.25), (br, -0.25)), elbows=(-0.15, -0.15))
            f0 += 16
        r.expresion(1, "enfadado")
        r.expresion(fm, "dolor")
        r.cabeza(1, 0.3 * s, -0.45)
    k = m.root.scale.x
    zf = coronilla(m, S) + 0.16 * k
    b = balon((0, 0, 0), 0.17)
    b.name = "pelota"
    qf = Vector((0.0, Y + (HEAD_R + 0.06) * k + 0.17 + 0.2, zf))
    q0 = Vector((-3.6, Y + 1.0, 2.2))
    for f in range(1, fm + 1):
        u = (f - 1) / (fm - 1)
        q = q0.lerp(qf, u) + Vector((0, 0, 4 * 0.75 * u * (1 - u)))
        key(b, f, location=q, rotation_euler=(-0.3 * f, 0.2 * f, 0))
    q1 = Vector((0.22, -0.95, 1.75))
    for df in range(1, 13):
        u = df / 9
        key(b, fm + df, location=qf.lerp(q1, u), rotation_euler=(0.55 * df, 0.2 * df, 0))
    campo(brazos=1.4)
    cm = _planos(sc, [(28, [(1, (-0.1, -1.1, 1.7), (-0.05, Y, 1.9)), (fm, (0.0, -1.35, 1.6), (0.0, Y, 1.95)), (n, (0.0, -1.0, 1.6), (0.0, Y, 2.0))])])
    temblor(cm, fm + 8, 8, 0.08)


def s_cano(sc, dur):
    """El niño viene de atrás, le mete el balón entre las piernas y sale por debajo con los brazos en alto."""
    t = T["cano"]
    n, fc = F(dur), F(t["cano"]) - 2
    m = messi()
    p = Personaje("peque", kit=(250, 200, 40), num="8", pelo="pinchos", pelo_col=(60, 38, 24), piel=(236, 188, 150), ojos=(70, 46, 28), pantalon=(40, 90, 170),
                  medias=(250, 250, 250), ribete=(40, 90, 170)).build()
    _nino(p, 0.8, 1.12)
    qm = Vector((0, Y, 0))
    de_pie(m, qm, math.pi)
    fa = fc - 15                                                     # el niño arranca
    for f, lean, a in ((1, 0.0, 0.16), (fc - 9, 0.0, 0.2), (fc - 3, 0.15, 0.36), (fc + 5, 0.95, 0.36), (n + 2, 1.0, 0.36)):
        pose(m, f, S, lean=lean, **(JARRAS if lean == 0.0 else dict(shoulders=((-0.6, 0.6), (-0.6, -0.6)), elbows=(-0.5, -0.5))))
        piernas(m, f, a)
    m.expresion(1, "picaro")
    m.expresion(fc - 1, "sorpresa")
    for f, y_, pi_ in ((1, 0.3, 0.0), (fc - 9, 0.0, 0.0), (fc - 2, 0.0, 0.4), (fc + 5, 0.0, 0.45)):
        m.cabeza(f, y_, pi_)
    # el niño: de detrás de él hasta delante, por en medio
    y0, y1 = Y - 2.6, Y + 1.75
    ff = fc + 14
    p.correr(1, ff, (0.0, y0, 0), (0.0, y1, 0), math.pi, pasos_s=3.6, amp=0.8)
    p.expresion(1, "picaro")
    p.expresion(fc + 4, "grito")
    for i, f in enumerate(range(ff + 2, n + 8, 5)):
        p.pose(f, shoulders=((-0.3, 2.5), (-0.3, -2.5)), elbows=(-0.2, -0.2))
        key(p.root, f, location=(0.0, y1, 0.14 * (i % 2)))
    b = balon((0, 0, 0), 0.13)
    b.name = "pelota"
    for f in range(1, n + 3):
        u = min(1.0, (f - 1) / (ff - 1))
        key(b, f, location=(0.03 * math.sin(f), y0 + (y1 - y0) * u + 0.42, 0.13), rotation_euler=(0.35 * min(f, ff), 0, 0))
    campo()
    _planos(sc, [(28, [(1, (0.35, -0.9, 1.25), (0.05, Y, 1.75)), (fc, (0.15, -0.8, 1.05), (0.0, Y, 1.6)), (n, (0.0, -0.75, 1.0), (0.0, Y, 1.45))])])


def s_cama(sc, dur):
    """Duerme tan tranquilo; la cámara sigue las piernas y la cama se acaba mucho antes que él."""
    t = T["cama"]
    n, fp = F(dur), F(t["pies"])
    m = messi()
    k = m.root.scale.x
    _pon_mat(m, ("bota", "suela"), _mat("calcetin", (250, 250, 252), 0.8, 0.0))
    z = 0.86                                                         # colchón
    xp = -1.5                                                        # planta del pie
    m.root.rotation_mode = "XYZ"
    for i, f in enumerate(range(1, n + 14, 12)):
        pose(m, f, S, shoulders=((-0.9, 0.35), (-0.9, -0.35)), elbows=(-1.5, -1.5))
        key(m.root, f, location=(xp, Y, z + 0.17), rotation_euler=(-math.pi / 2, 0, -math.pi / 2))
        key(m.torso, f, scale=(1, 1.0 + 0.05 * (i % 2), 1))
    m.expresion(1, "feliz")
    dormido(m)
    m.cabeza(1, -1.0, 0.0)                                           # hacia la cámara
    for i, f in enumerate(range(1, n + 8, 5)):                       # los pies se mueven al aire
        for j, nm in enumerate("LR"):
            key(m.knee[nm], f, rotation_euler=(0.05 + (0.22 if (i + j) % 2 else 0.0), 0, 0))
    # cama, corta
    mad, x0, x1 = _mat("cama_m", (176, 112, 66), 0.45, 0.4), 0.02, 1.62
    xc, a = (x0 + x1) / 2, (x1 - x0) / 2
    cube("cama_s", (xc, Y, 0.45), (a, 0.62, 0.09), mad, bevel=0.03)
    cube("cama_c", (xc, Y, 0.68), (a - 0.03, 0.58, 0.16), _mat("cama_c", (250, 250, 252), 0.85, 0.0), bevel=0.08)
    cube("cama_h", (x1 + 0.05, Y, 0.95), (0.05, 0.66, 0.62), mad, bevel=0.04)
    for x in (x0 + 0.08, x1 - 0.02):
        for sy in (-1, 1):
            cube(f"cama_p{x:.1f}{sy}", (x, Y + 0.52 * sy, 0.2), (0.06, 0.06, 0.2), mad, bevel=0.015)
    al = sphere("almohada", (1.28, Y, z + 0.05), (0.26, 0.42, 0.12), _mat("almohada", (190, 220, 250), 0.85, 0.0))
    md = al.modifiers.new("c", "CAST")
    md.cast_type, md.factor = "CUBOID", 0.35
    ma = sphere("manta", (0.48, Y, z + 0.1), (0.5, 0.64, 0.33), _mat("manta", (120, 185, 235), 0.9, 0.0), seg=48, rings=24)
    md = ma.modifiers.new("c", "CAST")
    md.cast_type, md.factor = "CUBOID", 0.4
    for i, f in enumerate(range(1, n + 14, 12)):
        key(ma, f, scale=(0.5, 0.64, 0.33 + 0.02 * (i % 2)))
    # zetas
    mz = _mat("zeta", (255, 255, 255), 0.5, 0.0)
    for i in range(3):
        o = numero(f"z{i}", "Z", (0, 0, 0), 0.2 + 0.05 * i, mz)
        for r in range(4):
            f = 2 + 8 * i + 24 * r
            for df, u, e in ((-1, 0, 0.001), (3, 0.15, 1.0), (18, 0.9, 1.2), (22, 1.0, 0.001)):
                if f + df > 0:
                    key(o, f + df, location=(1.15 - 0.45 * u, Y + 0.5, z + 0.75 + 0.95 * u), scale=(e,) * 3)
    # cuarto
    _mundo("cuarto_n", (150, 170, 240), 0.35)
    cube("cu_s", (0, -5, -0.05), (6, 6, 0.05), _mat("cu_s", (150, 104, 74), 0.5, 0.3))
    cube("cu_p", (0, -7.6, 4), (6, 0.1, 4.2), _mat("cu_p", (70, 84, 156), 0.9, 0.0))
    cube("cu_z", (0, -7.48, 0.14), (6, 0.03, 0.14), _mat("cu_z", (236, 232, 240), 0.6, 0.2))
    cube("cu_a", (-0.6, Y + 0.5, 0.012), (1.5, 0.9, 0.012), _mat("cu_a", (232, 104, 96), 0.95, 0.0), bevel=0.01)
    cube("ven_m", (-0.55, -7.45, 2.75), (0.62, 0.05, 0.62), _mat("cu_z", (236, 232, 240), 0.6, 0.2), bevel=0.02)
    cube("ven_c", (-0.55, -7.41, 2.75), (0.54, 0.03, 0.54), _mat("ven_n", (24, 30, 74), 0.3, 0.5), bevel=0.01)
    sphere("luna", (-0.4, -7.37, 2.92), (0.17, 0.02, 0.17), _mat("luna_c", (255, 244, 200), 0.8, 0.0), seg=32, rings=16)
    for sx in (0,):
        cube(f"ven_t{sx}", (-0.55, -7.38, 2.75), (0.025, 0.02, 0.54), _mat("cu_z", (236, 232, 240), 0.6, 0.2))
    _area((1.8, -1.6, 4.6), 170, 2.6, (1.0, 0.9, 0.78), rot=(math.radians(50), 0, math.pi - 0.35))
    _area((-2.6, -2.2, 3.4), 110, 2.2, (0.7, 0.8, 1.0), rot=(math.radians(58), 0, math.pi + 0.7))
    _planos(sc, [(28, [(1, (1.0, -3.2, 1.9), (0.95, Y, 1.25)), (fp - 8, (0.8, -3.0, 1.9), (0.72, Y, 1.2)), (fp + 8, (0.0, -1.0, 1.95), (-0.04, Y, 1.05)), (n, (-0.05, -0.9, 1.95), (-0.06, Y, 1.05))])])


def s_real(sc, dur):
    """Encoge a su tamaño de un tirón; los ocho balones saltan en la vitrina uno a uno."""
    t = T["real"]
    n, fs, fo = F(dur), F(t["setenta"]) - 4, F(t["ocho"])
    m = messi()
    y = -5.6
    de_pie(m, (0, y, 0), math.pi)
    pose(m, 1, S, **JARRAS)
    pose(m, fs - 5, S, **JARRAS)
    pose(m, fs - 1, S * 1.06, shoulders=((0.0, 1.3), (0.0, -1.3)), elbows=(-0.4, -0.4))
    for df, s in ((4, 0.82), (7, 1.12), (10, 0.96), (13, 1.0)):
        pose(m, fs + df, s, shoulders=((0.0, 1.0), (0.0, -1.0)), elbows=(-0.4, -0.4))
    pose(m, fo - 2, 1.0, **JARRAS)
    pose(m, n + 2, 1.0, **JARRAS)
    m.expresion(1, "picaro")
    m.expresion(fs, "sorpresa")
    m.expresion(fs + 14, "feliz")
    for f, y_, pi_ in ((1, 0.0, 0.1), (fo, 0.0, 0.0), (fo + 7, 0.7, -0.2), (fo + 18, -0.7, -0.2), (F(t["oro"]) + 3, 0.0, 0.0)):
        m.cabeza(f, y_, pi_)
    polvo((0, y + 0.1, 0), fs + 3, 10, 0.8, 4)
    bs = sala(faltan=())
    for i in range(8):
        b = bs[i]
        q, f0 = b.location.copy(), fo + 2 * i
        for f, z in ((1, 0), (f0, 0), (f0 + 3, 0.13), (f0 + 6, 0)):
            key(b, f, location=q + Vector((0, 0, z)))
    confeti_desde((0, -5.4, 3.4), 1.6, 1.6, 90, F(t["oro"]), n + 20, 3)
    cm = _planos(sc, [(28, [(1, (0.0, -0.9, 1.7), (0.0, y, 1.95)), (fs, (0.0, -0.9, 1.7), (0.0, y, 1.95)), (fs + 9, (0.0, -1.2, 1.75), (0.0, y, 1.7)), (n, (0.0, -1.35, 1.75), (0.0, y, 1.72))])])
    temblor(cm, fs + 3, 8, 0.04)


def s_cierre(sc, dur):
    """Los dos altos se ríen de él; Messi saca un balón de oro y se les abre la boca."""
    t = T["cierre"]
    n, fb = F(dur), F(t["bajito"]) - 2
    m, h, c = messi(), haaland(), courtois()
    de_pie(m, (0, Y + 0.25, 0), math.pi)
    m.pose(1, **BRAZOS)
    brazos_cruzados(m, 5)
    brazos_cruzados(m, fb - 5)
    m.expresion(1, "enfadado")
    m.expresion(fb, "picaro")
    for f, y_ in ((1, 0.0), (7, 0.4), (fb - 8, 0.4), (fb - 2, 0.0)):
        m.cabeza(f, y_, -0.05)
    m.pose(fb + 2, shoulders=((0.25, 0.75), (-2.75, 0.45)), elbows=(-1.5, -0.05))
    m.pose(n + 2, shoulders=((0.25, 0.75), (-2.75, 0.35)), elbows=(-1.5, -0.05))
    o = balon_oro("oro")
    e0 = o.scale.x
    o.parent = m.el["R"]
    for f, e in ((1, 0.001), (fb - 3, 0.001), (fb + 2, 1.25), (fb + 5, 1.0)):
        key(o, f, location=(0.02, -0.05, -0.47), scale=(e0 * e,) * 3)
    for p, s in ((h, 1), (c, -1)):
        de_pie(p, (0.98 * s, Y - 0.25, 0), math.pi + 0.15 * s)
        p.expresion(fb + 2, "sorpresa")
        for f, y_ in ((1, 0.55), (fb + 2, 0.55), (n, 0.55)):
            p.cabeza(f, y_ * s, 0.3)
        for i, f in enumerate(range(1, fb - 1, 4)):                  # se ríen
            p.pose(f, lean=0.1 if i % 2 else -0.04, **JARRAS)
        p.expresion(1, "feliz")
        p.pose(fb, **JARRAS)
        p.pose(fb + 6, **BRAZOS)
    campo()
    _planos(sc, [(28, [(1, (0.0, -1.55, 1.7), (0.0, Y, 1.5)), (fb, (0.0, -1.4, 1.7), (0.0, Y, 1.52)), (n, (0.0, -1.75, 1.65), (0.0, Y, 1.52))])])


ESCENAS = {"gancho": s_gancho, "cabeza": s_cabeza, "cano": s_cano, "cama": s_cama, "real": s_real, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("1,70 M", "blanco", 0.1, T["gancho"]["dos"] - 0.05), ("¡2 METROS!", "amarillo", T["gancho"]["dos"], None)],
    "cabeza": [("SIN SALTAR", "amarillo", T["cabeza"]["quien"], None)],
    "cano": [("¡CAÑO!", "rojo", T["cano"]["cano"], None)],
    "cama": [("PIES FUERA", "amarillo", T["cama"]["pies"], None)],
    "real": [("MIDE 1,70 M", "blanco", T["real"]["setenta"] - 0.1, T["real"]["ocho"] - 0.1), ("8 BALONES DE ORO", "amarillo", T["real"]["ocho"], None)],
    "cierre": [("¿QUIÉN ES EL BAJITO?", "amarillo", T["cierre"]["amigo"], None)],
}
ALTO_ROTULO = {"cano": 0.27}              # abajo taparía al niño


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
