"""«¿Y si Messi y Cristiano jugaran con ochenta años?»: los dos, con canas.

Escenas: gancho (salen con bastón), pesas (Cristiano entrena y Messi duerme), andador (el regate), siu (la espalda), banco (la
discusión de siempre) y cierre (el abrazo; enlaza con el gancho).

Fechas: Messi nació el 24-jun-1987 y Cristiano el 5-feb-1985; en 2067 cumplen 80 y 82.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_ochenta SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_ochenta --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/196_con_ochenta.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.39, cristiano=0.83, jugaran=1.31, ochenta=1.97),
    "pesas": dict(ano=0.29, cristiano=1.45, levantaria=2.15, pesas=2.71),
    "andador": dict(messi=0.25, regatearia=0.53, andador=1.53),
    "siu": dict(cada=0.15, siu=0.45, crujido=1.62, espalda=2.23),
    "banco": dict(discutiendo=0.61, quien=1.01, mejor=1.35),
    "cierre": dict(mandaselo=0.15, amigo=0.75, vida=1.39),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cube, key, limb, pivot, sphere
    from .escenario import balon
    from .famosos import barba, gafas, rayas, tupe_cr
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_dieces import _dorsal, campo
    from .video_iberia import _mat, de_pie, numero
    from .video_maldicion import temblor
    from .video_penalti import FPS, F
    from .video_piso import dormido
    from .video_siu import FRENTE, clavado, polvo, siu
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"gancho": [(0.36, 0.83, "corto", "messi"), (0.83, 1.47, "corto", "cr7")],
         "pesas": [(1.42, 2.13, "corto", "cr7"), (2.13, 9.0, "contra", "cr7")],
         "cierre": [(1.27, 9.0, "bajo", "messi")]}
Y = -6.0
CANAS, BLANCAS = (196, 198, 206), (238, 238, 242)
MANO = -0.46                             # del codo a la palma


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ abuelos y atrezo
def abuelo_messi():
    p = Personaje("messi", kit=(245, 245, 250), num="10", pelo="raya", pelo_col=CANAS, piel=(240, 200, 172), ojos=(80, 55, 30), pantalon=(22, 22, 30),
                  medias=(245, 245, 250), ribete=(120, 185, 235)).build()
    rayas(p, (245, 245, 250), (120, 185, 235), n=15)
    barba(p, BLANCAS, densa=True)
    gafas(p, (40, 44, 60), 0.014)
    return _alto(_dorsal(p), 1.62)


def abuelo_cr7():
    p = Personaje("cr7", kit=(200, 16, 46), num="7", pelo="rapado", pelo_col=CANAS, piel=(222, 168, 128), ojos=(70, 45, 25), pantalon=(0, 105, 62),
                  medias=(200, 16, 46), ribete=(0, 105, 62)).build()
    tupe_cr(p, CANAS)
    return _alto(p, 1.78)


def abuelo_rival(i):
    p = Personaje(f"rival{i}", kit=(70, 90, 190), num=str(4 + i), pelo="rapado" if i else "rizos", pelo_col=BLANCAS, piel=(238, 198, 168), ojos=(70, 100, 130),
                  pantalon=(250, 250, 252), medias=(70, 90, 190), ribete=(250, 250, 252)).build()
    barba(p, BLANCAS, densa=bool(i))
    return _alto(p, 1.7)


def baston(nombre, alto=0.92):
    """Bastón de madera con el puño curvo; la raíz está en la contera."""
    g = pivot(nombre, (0, 0, 0))
    m, o = _mat("baston", (120, 72, 40), 0.35, 0.6), _mat("contera", (40, 40, 46), 0.6, 0.2)
    limb(nombre + "_p", (0, 0, 0.03), (0, 0, alto), 0.026, m, g)
    sphere(nombre + "_c", (0, 0, 0.03), (0.036,) * 3, o, g, seg=16, rings=10)
    q = None
    for i in range(9):                                               # puño
        a = math.pi * i / 8
        r = Vector((0, 0.08 - 0.08 * math.cos(a) - 0.0, alto + 0.08 * math.sin(a)))
        if q is not None:
            limb(f"{nombre}_g{i}", tuple(q), tuple(r), 0.026, m, g)
        q = r
    return g


APOYO = dict(shoulders=((0.15, 0.2), (-0.62, -0.18)), elbows=(-0.3, -0.75))          # la derecha, en el bastón


def encorvado(p, f, lean=0.24, **kw):
    p.pose(f, lean=lean, **{**APOYO, "hips": (-0.12, -0.12), "knees": (0.28, 0.28), "pelvis_z": -0.03, **kw})


def pone_baston(g, p, f, x, y, dz=0.0):
    """Delante de su mano derecha (−x si mira a la cámara)."""
    k = p.root.scale.x
    key(g, f, location=(x - 0.36 * k, y + 0.52 * k, dz), rotation_euler=(0, 0, 0))


def pasitos(p, g, n, x, y0, y1, desfase=0):
    """Pasos cortos hacia la cámara; el bastón se adelanta cada dos."""
    paso = 7
    for i, f in enumerate(range(1, n + 10, paso)):
        u = min(1.0, (f - 1) / n)
        y = y0 + (y1 - y0) * u
        s = 1 if (i + desfase) % 2 else -1
        key(p.root, f, location=(x + 0.03 * s, y, 0), rotation_euler=(0, 0, math.pi + 0.05 * s))
        encorvado(p, f, hips=(-0.12 + 0.2 * s, -0.12 - 0.2 * s), knees=(0.3, 0.3))
        pone_baston(g, p, f, x, y + 0.05 * s, 0.0)
        pone_baston(g, p, f + 3, x, y, 0.06)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Salen pasito a pasito, se miran de reojo y sonríen a la cámara."""
    t = T["gancho"]
    n, fo = F(dur), F(t["ochenta"])
    a, b = abuelo_messi(), abuelo_cr7()
    for i, (p, x) in enumerate(((a, 0.68), (b, -0.62))):
        g = baston(f"baston{i}", 0.86 if i == 0 else 0.94)
        pasitos(p, g, n, x, Y - 0.5, Y + 0.35, i)
        s = 1 if x > 0 else -1
        p.expresion(1, "enfadado" if i else "feliz")
        for f, y_ in ((1, 0.0), (F(t["messi"]) + 2, 0.0), (F(t["messi"]) + 8, 0.6 * s), (fo - 4, 0.6 * s), (fo + 2, 0.0)):
            p.cabeza(f, y_, -0.2)
        p.expresion(fo, "picaro" if i else "sorpresa")
    b0 = balon((0, 0, 0), 0.17)
    b0.location = (0.02, Y + 1.25, 0.17)
    campo()
    _planos(sc, [(28, [(1, (0.0, -1.7, 1.45), (0.0, Y, 1.3)), (n, (0.0, -1.2, 1.4), (0.0, Y, 1.35))])])


def s_pesas(sc, dur):
    """Cristiano levanta una mancuerna con cada mano, a la vez que mira a cámara. Messi duerme de pie."""
    t = T["pesas"]
    n, fl = F(dur), F(t["levantaria"])
    a, b = abuelo_messi(), abuelo_cr7()
    xb = -0.42
    de_pie(b, (xb, Y + 0.1, 0), math.pi)
    ac, ne, rj = _mat("acero", (196, 200, 210), 0.25, 0.8), _mat("disco", (34, 36, 46), 0.5, 0.3), _mat("disco_r", (214, 40, 50), 0.5, 0.3)
    for sx, nm in ((-1, "L"), (1, "R")):                             # una mancuerna en cada mano: la barra le cruzaba la cabeza
        g = pivot(f"manc{nm}", (0, 0, 0))
        g.parent, g.location = b.el[nm], (sx * 0.034, -0.02, -0.325)
        _cilindro(f"manc_c{nm}", (-0.17, 0, 0), (0.17, 0, 0), 0.022, ac, g)
        for s in (-1, 1):
            _cilindro(f"manc_a{nm}{s}", (s * 0.075, 0, 0), (s * 0.125, 0, 0), 0.125, ne, g, verts=40)
            _cilindro(f"manc_b{nm}{s}", (s * 0.125, 0, 0), (s * 0.16, 0, 0), 0.095, rj, g, verts=40)
    for i, f in enumerate(range(1, n + 14, 8)):                      # arriba y abajo, una mano cada vez
        us = (i % 2, 1 - i % 2)
        ry = [1.15 + 1.25 * u for u in us]                           # brazo en cruz o estirado hacia arriba y afuera
        b.pose(f, shoulders=((0, ry[0]), (0, -ry[1])), elbows=(-0.05, -0.05), hips=(-0.08, -0.08), knees=(0.2, 0.2), pelvis_z=-0.02, lean=0.0)
        for nm, sg, u in (("L", 1, us[0]), ("R", -1, us[1])):
            key(b.el[nm], f, rotation_euler=(-0.05, sg * (1.7 - 1.45 * u), 0))
    b.expresion(1, "enfadado")
    b.expresion(fl, "feliz")
    b.cabeza(1, 0.0, -0.05)
    b.cabeza(fl, 0.0, 0.0)
    # Messi, dormido sobre el bastón
    xa = 0.82
    de_pie(a, (xa, Y + 0.45, 0), math.pi - 0.1)
    g = baston("baston", 0.86)
    pone_baston(g, a, 1, xa, Y + 0.45)
    dormido(a)
    a.expresion(1, "feliz")
    for i, f in enumerate(range(1, n + 14, 13)):
        encorvado(a, f, 0.26 + 0.05 * (i % 2))
        a.cabeza(f, 0.15, 0.02 + 0.14 * (i % 2), 0.1)
    mz = _mat("zeta", (255, 255, 255), 0.5, 0.0)
    for i in range(3):
        o = numero(f"z{i}", "Z", (0, 0, 0), 0.16 + 0.05 * i, mz)
        for r in range(5):
            f = 2 + 8 * i + 24 * r
            for df, u, e in ((-1, 0, 0.001), (3, 0.15, 1.0), (18, 0.9, 1.2), (22, 1.0, 0.001)):
                if f + df > 0:
                    key(o, f + df, location=(xa + 0.1 + 0.25 * u, Y + 0.5, 2.0 + 0.65 * u), scale=(e,) * 3)
    campo()
    _planos(sc, [(28, [(1, (-0.1, -1.35, 1.6), (0.05, Y, 1.5)), (n, (0.0, -1.1, 1.6), (0.05, Y, 1.5))])])


def andador():
    """Andador de aluminio con empuñaduras y ruedas delante. La raíz queda en el suelo, en el centro."""
    g = pivot("andador", (0, 0, 0))
    ac, go = _mat("acero", (206, 210, 220), 0.25, 0.8), _mat("goma", (44, 46, 56), 0.6, 0.2)
    w, d, h = 0.36, 0.2, 0.86
    for s in (-1, 1):
        limb(f"and_a{s}", (s * w, -d, 0.06), (s * w, -d * 0.4, h), 0.026, ac, g)
        limb(f"and_b{s}", (s * w, d, 0.04), (s * w, d * 0.4, h), 0.026, ac, g)
        limb(f"and_c{s}", (s * w, -d * 0.4, h), (s * w, d * 0.4, h), 0.026, ac, g)
        limb(f"and_e{s}", (s * w, -0.03, h + 0.01), (s * w, 0.13, h + 0.01), 0.04, go, g)
        sphere(f"and_p{s}", (s * w, d, 0.06), (0.065,) * 3, _mat("tenis", (206, 236, 60), 0.8, 0.0), g, seg=20, rings=14)
        _cilindro(f"and_r{s}", (s * w - 0.025, -d, 0.09), (s * w + 0.025, -d, 0.09), 0.09, go, g, verts=28)
    for z in (0.4, 0.68):
        limb(f"and_h{z}", (-w, -d * 0.75, z), (w, -d * 0.75, z), 0.024, ac, g)
    return g


def s_andador(sc, dur):
    """Zigzag con el andador entre dos defensas canosos, que giran la cabeza tarde."""
    t = T["andador"]
    n = F(dur)
    a = abuelo_messi()
    k = a.root.scale.x
    g = andador()
    camino = ((1, 0.05, Y - 2.6), (int(0.3 * n), -0.3, Y - 1.35), (int(0.62 * n), 0.5, Y - 0.1), (n, -0.05, Y + 1.25), (n + 8, -0.2, Y + 1.5))
    b = balon((0, 0, 0), 0.16)
    b.name = "pelota"

    def pos(f):
        for (f0, x0, y0), (f1, x1, y1) in zip(camino, camino[1:]):
            if f <= f1:
                u = (f - f0) / (f1 - f0)
                return x0 + (x1 - x0) * u * u * (3 - 2 * u), y0 + (y1 - y0) * u
        return camino[-1][1:]
    fase = 0.0
    for f in range(1, n + 6):
        x, y = pos(f)
        x2, y2 = pos(f + 2)
        yaw = math.pi - 0.75 * math.atan2(x2 - x, max(0.02, y2 - y))
        fase += 0.62
        s = math.sin(fase)
        a.place((x, y, 0.0), yaw, f)
        a.pose(f, hips=(0.45 * s - 0.1, -0.45 * s - 0.1), knees=(0.35 + 0.35 * max(0, -s), 0.35 + 0.35 * max(0, s)), shoulders=((-0.95, 0.05), (-0.95, -0.05)), elbows=(-0.35, -0.35), lean=0.3, pelvis_z=-0.04)
        a.cabeza(f, 0.0, -0.25)
        d = Vector((math.sin(yaw), -math.cos(yaw), 0))               # hacia donde mira
        key(g, f, location=Vector((x, y, 0.02 * abs(s))) + d * 0.52 * k, rotation_euler=(0.05 * s, 0, yaw))
        q = Vector((x, y, 0.16)) + d * (1.05 + 0.1 * s) * k
        key(b, f, location=q, rotation_euler=(0.4 * f, 0, 0.1 * f))
    a.expresion(1, "picaro")
    a.expresion(F(t["andador"]), "grito")
    for i, (x, y) in enumerate(((0.98, Y - 1.2), (-0.95, Y + 0.05))):
        r = abuelo_rival(i)
        s = 1 if x > 0 else -1
        de_pie(r, (x, y, 0), math.pi + 0.25 * s)
        c = baston(f"baston_r{i}", 0.88)
        pone_baston(c, r, 1, x, y)
        encorvado(r, 1)
        encorvado(r, n)
        fp = camino[1 + i][0]
        r.expresion(1, "enfadado")
        r.expresion(fp + 8, "sorpresa")
        for f, y_ in ((1, 0.35 * s), (fp + 3, 0.5 * s), (fp + 14, 0.9 * s if i else -0.2), (n + 2, 0.6 * s)):
            r.cabeza(f, y_, -0.2)
    campo(brazos=1.4)
    _planos(sc, [(28, [(1, (0.1, -0.9, 1.75), (0.0, Y - 0.6, 1.15)), (n, (0.0, -0.4, 1.7), (0.0, Y, 1.15))])])


def s_siu(sc, dur):
    """Tira el bastón, salta un palmo, cae clavado… y se queda doblado con las manos en los riñones."""
    t = T["siu"]
    n, fc = F(dur), F(t["crujido"])
    f1 = fc - 4
    f0 = max(8, f1 - 9)
    b = abuelo_cr7()
    q = (0, Y + 0.2, 0)
    b.place(q, FRENTE, 1)
    encorvado(b, 1, 0.18)
    siu(b, f0, f1, q, q, 0.22, vueltas=0, yaw0=FRENTE)
    b.expresion(1, "picaro")
    b.expresion(f0 + 2, "grito")
    clavado(b, fc - 1, 0.0)
    b.pose(fc + 3, shoulders=((0.75, 0.35), (0.75, -0.35)), elbows=(-1.55, -1.55), hips=(-0.3, -0.3), knees=(0.55, 0.55), lean=0.62, pelvis_z=-0.07)
    b.pose(n + 2, shoulders=((0.75, 0.35), (0.75, -0.35)), elbows=(-1.55, -1.55), hips=(-0.3, -0.3), knees=(0.55, 0.55), lean=0.55, pelvis_z=-0.07)
    b.expresion(fc + 1, "dolor")
    b.place(q, FRENTE, fc)
    b.place(q, FRENTE + 0.95, fc + 4)                               # de lado, para que se vea la espalda
    b.cabeza(fc - 1, 0.0, -0.1)
    b.cabeza(fc + 3, -0.75, -0.4)
    for i, f in enumerate(range(fc + 6, n + 6, 3)):                  # tiembla
        b.cabeza(f, -0.75 + 0.08 * (-1) ** i, -0.4)
    g = baston("baston", 0.94)
    k = b.root.scale.x
    for f, x, y, z, r in ((1, -0.36 * k, 0.52 * k, 0, 0), (f0 - 6, -0.36 * k, 0.52 * k, 0, 0), (f0 - 1, -0.75, 0.6, 0.35, -0.9), (f0 + 5, -1.05, 0.7, 0.03, -1.52)):
        key(g, f, location=(x, q[1] + y, z), rotation_euler=(0, r, 0))
    # rayos del crujido
    am = _mat("rayo", (255, 220, 40), 0.4, 0.2)
    for i in range(8):
        a = math.radians(-20 + 220 * i / 7)
        o = cube(f"rayo{i}", (0, 0, 0), (0.17, 0.012, 0.028), am, None, bevel=0.008)
        e0 = o.scale.copy()
        for f, r, e in ((1, 0.5, 0.001), (fc - 1, 0.5, 0.001), (fc + 2, 0.85, 1.2), (fc + 8, 1.15, 1.0), (fc + 12, 1.3, 0.001)):
            key(o, f, location=(r * math.cos(a), Y - 0.35, 1.25 + r * math.sin(a)), rotation_euler=(0, -a, 0), scale=e0 * e)
    polvo((0, Y + 0.3, 0), f1, 6, 0.4, 3)
    campo(brazos=1.4)
    cm = _planos(sc, [(28, [(1, (0.0, -1.7, 1.5), (0.0, Y, 1.35)), (fc, (0.0, -1.5, 1.5), (0.0, Y, 1.3)), (fc + 4, (0.0, -2.1, 1.4), (0.0, Y, 1.2)), (n, (0.0, -2.2, 1.4), (0.0, Y, 1.2))])])
    temblor(cm, fc, 8, 0.05)


def banco(y):
    """Banco de parque de listones; el asiento queda a 0,36 m."""
    ma, hi = _mat("liston", (184, 116, 64), 0.45, 0.4), _mat("hierro", (40, 60, 52), 0.4, 0.5)
    for i in range(4):
        cube(f"ban_a{i}", (0, y - 0.14 + 0.13 * i, 0.33), (1.35, 0.055, 0.028), ma, bevel=0.01)
    for i in range(3):
        cube(f"ban_r{i}", (0, y - 0.3 - 0.03 * i, 0.55 + 0.17 * i), (1.35, 0.022, 0.065), ma, bevel=0.01)
    for s in (-1, 1):
        cube(f"ban_p{s}", (1.15 * s, y + 0.05, 0.15), (0.035, 0.26, 0.16), hi, bevel=0.01)
        cube(f"ban_q{s}", (1.15 * s, y - 0.3, 0.55), (0.035, 0.03, 0.45), hi, bevel=0.01)


def s_banco(sc, dur):
    """Sentados, los dos hablan a la vez señalándose; al final cada uno se señala a sí mismo."""
    t = T["banco"]
    n, fm = F(dur), F(t["mejor"])
    a, b = abuelo_messi(), abuelo_cr7()
    yb = Y + 0.1
    for i, (p, x) in enumerate(((a, 0.62), (b, -0.62))):
        s = 1 if x > 0 else -1
        k = p.root.scale.x
        p.place((x, yb, 0.36 - 0.5 * k), math.pi + 0.3 * s, 1)
        def pon(f, sh, el, lean=0.05):
            p.pose(f, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=sh, elbows=el, lean=lean)
        fuera, dentro = (0.1, 0.25 * s), (-1.35, -0.35 * s)          # brazo de fuera y brazo que señala al otro
        for j, f in enumerate(range(1 + 3 * i, fm - 4, 6)):
            w = (dentro[0] - 0.25 * (j % 2), dentro[1])
            sh = (fuera, w) if s > 0 else (w, fuera)
            pon(f, sh, (-0.4, -0.25 - 0.35 * (j % 2)) if s > 0 else (-0.25 - 0.35 * (j % 2), -0.4), 0.05 + 0.06 * (j % 2))
            p.cabeza(f, 0.55 * s, 0.05 - 0.12 * (j % 2))
            p.expresion(f, "grito" if (j + i) % 2 else "enfadado")
        yo_ = (-0.75, -0.35 * s)
        for j, f in enumerate(range(fm, n + 8, 5)):
            w = (yo_[0] + 0.18 * (j % 2), yo_[1])
            pon(f, (fuera, w) if s > 0 else (w, fuera), (-0.4, -2.0) if s > 0 else (-2.0, -0.4))
        p.cabeza(fm + 2, 0.0, 0.0)
        p.expresion(fm, "feliz")
    banco(yb)
    for i, x in enumerate((1.12, -1.12)):                            # bastones apoyados
        g = baston(f"baston{i}", 0.9)
        g.location, g.rotation_euler = (x, yb + 0.42, 0), (0.32, 0, 0)
    campo()
    _planos(sc, [(28, [(1, (0.0, -1.85, 1.35), (0.0, Y, 1.1)), (n, (0.0, -1.55, 1.35), (0.0, Y, 1.12))])])


def s_cierre(sc, dur):
    """Abrazados, muertos de risa, con el balón a los pies."""
    n = F(dur)
    a, b = abuelo_messi(), abuelo_cr7()
    for i, (p, x) in enumerate(((a, 0.49), (b, -0.45))):
        s = 1 if x > 0 else -1
        y = Y + 0.35 - 0.12 * i
        p.expresion(1, "feliz")
        for j, f in enumerate(range(1, n + 8, 6)):
            u = (j + i) % 2
            p.place((x, y, 0.05 * u), math.pi + 0.12 * s, f)
            hombro, libre = (0.15, -1.5 * s), (-0.3, (0.9 + 0.5 * u) * s)
            p.pose(f, shoulders=(libre, hombro) if s > 0 else (hombro, libre), elbows=(-0.9, -0.25) if s > 0 else (-0.25, -0.9), lean=0.04 - 0.12 * u)
            p.cabeza(f, 0.25 * s, -0.12 * u, 0.12 * s)
    b0 = balon((0, 0, 0), 0.17)
    b0.location = (0.02, Y + 1.25, 0.17)
    campo(brazos=1.4)
    _planos(sc, [(28, [(1, (0.0, -1.35, 1.55), (0.0, Y, 1.5)), (n, (0.0, -1.7, 1.5), (0.0, Y, 1.42))])])


ESCENAS = {"gancho": s_gancho, "pesas": s_pesas, "andador": s_andador, "siu": s_siu, "banco": s_banco, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("CON 80 AÑOS", "amarillo", T["gancho"]["ochenta"], None)],
    "pesas": [("AÑO 2067", "blanco", T["pesas"]["ano"], None)],
    "andador": [("REGATE CON ANDADOR", "amarillo", T["andador"]["regatearia"], None)],
    "siu": [("¡CRAC!", "rojo", T["siu"]["crujido"], None)],
    "banco": [("«YO» · «NO, YO»", "amarillo", T["banco"]["quien"], None)],
    "cierre": [("AMIGOS HASTA 2067", "blanco", T["cierre"]["amigo"], None)],
}
ALTO_ROTULO = {"andador": 0.28}           # abajo taparía el andador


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
