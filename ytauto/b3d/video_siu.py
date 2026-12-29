"""«Cristiano solo salta si gritas ¡siuuu!»: un videojuego que se maneja con la voz.

Escenas: gancho (el muro), flojo (la cara contra el muro), bus (por encima del autobús), messi (el muro tenía puerta), luna (salto
hasta la luna) y cierre (la mano en la oreja, delante del muro: enlaza con el gancho).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_siu SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_siu --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/186_grita_siuuu.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(cristiano=0.15, salta=1.05, gritas=1.75, siu=2.13),
    "flojo": dict(gritas=0.41, flojo=0.67, pasa=1.07, esto=1.27),
    "bus": dict(fuerte=0.31, salta=0.99, autobus=1.45),
    "messi": dict(messi=0.15, grita=0.93, abre=1.49, puerta=1.81),
    "luna": dict(grita=0.15, todo=0.59, llega=0.97, luna=1.45),
    "cierre": dict(mandaselo=0.63, grita=1.39, porque=1.79),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, mat, pivot, sphere, srgb
    from .famosos import CR7, MESSI
    from .hotel import _mundo
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import nube
    from .video_barca import visible
    from .video_dieces import autobus_rojo
    from .video_iberia import _mat, de_pie
    from .video_maldicion import temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"messi": []}
CIELO = (132, 208, 255)
Y = -6.0                                 # carril por el que juega Cristiano
XM = -0.45                               # cara del muro que mira a Cristiano
HM = 1.75                                # alto del muro del primer nivel
DER, FRENTE = -0.5 * math.pi, -math.pi   # mirando a la derecha de la pantalla y a cámara


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ el mundo del juego
def mundo(ancho=5.0, nubes=((1.6, -15, 5.6, 1.3), (-2.4, -17, 7.4, 1.5), (0.6, -19, 9.6, 1.6))):
    """Isla de césped flotando en un cielo azul, con colinas redondas detrás y monedas."""
    _mundo("cielo_j", CIELO, 1.1)
    bpy.ops.object.light_add(type="SUN", location=(3, 2, 10), rotation=(math.radians(-42), math.radians(24), 0))
    s = bpy.context.active_object
    s.data.energy, s.data.angle, s.data.color = 3.0, math.radians(4), (1.0, 0.96, 0.88)
    cube("isla_c", (0, Y - 0.4, -0.12), (ancho, 2.0, 0.12), _mat("cesped_j", (104, 200, 84), 0.7, 0.1), bevel=0.05)
    cube("isla_t", (0, Y - 0.4, -1.5), (ancho - 0.06, 1.94, 1.3), _mat("tierra_j", (158, 104, 66), 0.85, 0.0), bevel=0.05)
    rng = random.Random(3)
    for i in range(26):
        x = -ancho + 0.2 + i * (2 * ancho - 0.4) / 25
        sphere(f"fleco{i}", (x, Y + 1.58, -0.2 - 0.05 * (i % 2)), (0.21, 0.05, 0.17), _mat("cesped_j", (104, 200, 84), 0.7, 0.1), None, seg=16, rings=10)
    for i in range(22):
        sphere(f"piedra{i}", (rng.uniform(-ancho, ancho), Y + 1.55, rng.uniform(-2.4, -0.6)), (0.12, 0.03, 0.08), _mat("piedra_j", (128, 82, 52), 0.9, 0.0), None, seg=12, rings=8)
    for i, (x, r) in enumerate(((3.6, 2.6), (0.2, 2.0), (-3.4, 3.0), (6.4, 3.0), (-6.8, 2.6))):
        sphere(f"colina{i}", (x, -14.0 - 0.6 * (i % 3), -1.2), (r, 1.2, r * 1.25), _mat(f"colina{i % 2}", ((120, 206, 120), (90, 184, 120))[i % 2], 0.9, 0.0), None, seg=40, rings=24)
    for i, (x, y, z, k) in enumerate(nubes):
        nube(f"nube{i}", (x, y, z), k)


def muro(x0, x1, y0, y1, h, puerta=None, col=(214, 98, 66)):
    """Muro de ladrillo de x0 a x1 (x1: la cara que mira a la izquierda de la pantalla). puerta=(ya, yb, alto): hueco en esa cara."""
    la, ju, ta = _mat("ladrillo", col, 0.75, 0.05), _mat("junta_j", (246, 214, 190), 0.9, 0.0), _mat("tapa_j", (250, 206, 84), 0.45, 0.4)
    def caja(n, a, b, c, d, e, f):
        cube(n, ((a + b) / 2, (c + d) / 2, (e + f) / 2), (abs(b - a) / 2, abs(d - c) / 2, abs(f - e) / 2), la)
    if puerta:
        ya, yb, hp = puerta
        caja("muro_a", x0, x1, y0, ya, 0, h)
        caja("muro_b", x0, x1, yb, y1, 0, h)
        caja("muro_c", x0, x1, ya, yb, hp, h)
        cube("muro_luz", (x1 - 1.3, (ya + yb) / 2, hp / 2), (0.02, (yb - ya) / 2, hp / 2), mat("luz_puerta", srgb(255, 236, 170), 0.6, emit=1.6))
    else:
        caja("muro_a", x0, x1, y0, y1, 0, h)
    cube("muro_tapa", ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.05), ((x1 - x0) / 2 + 0.06, (y1 - y0) / 2 + 0.06, 0.05), ta, bevel=0.02)
    n = round(h / 0.27)
    e = h / n
    for i in range(n):
        z = i * e
        tramos = [(y0, y1)] if not (puerta and z < puerta[2]) else [(y0, puerta[0]), (puerta[1], y1)]
        if i:
            cube(f"jx{i}", ((x0 + x1) / 2, y1, z), ((x1 - x0) / 2, 0.006, 0.013), ju)
            for k, (a, b) in enumerate(tramos):
                cube(f"jy{i}{k}", (x1, (a + b) / 2, z), (0.006, (b - a) / 2, 0.013), ju)
        x = x1 - (0.27 if i % 2 else 0.54)
        while x > x0 + 0.05:
            cube(f"jv{i}{x:.2f}", (x, y1, z + e / 2), (0.013, 0.006, e / 2), ju)
            x -= 0.54
        for k, (a, b) in enumerate(tramos):
            y = y1 - (0.27 if i % 2 else 0.54)
            while y > y0 + 0.05:
                if a + 0.05 < y < b - 0.05:
                    cube(f"jw{i}{y:.2f}", (x1, y, z + e / 2), (0.006, 0.013, e / 2), ju)
                y -= 0.54


def medidor(x, y, z, claves, s=1.0):
    """Medidor de voz: ocho rayas de verde a rojo y un micrófono. claves: [(fotograma, rayas encendidas)]."""
    g = pivot("medidor", (0, 0, 0))
    cube("med_c", (0, 0, 0.9), (0.24, 0.05, 0.94), _mat("med_c", (34, 40, 66), 0.4, 0.5), g, bevel=0.05)
    cols = ((70, 220, 110), (110, 226, 96), (160, 230, 80), (220, 226, 64), (255, 204, 50), (255, 160, 44), (255, 104, 44), (255, 50, 50))
    for i, c in enumerate(cols):
        q = (0, 0.055, 0.14 + 0.217 * i)
        cube(f"med_a{i}", q, (0.17, 0.012, 0.08), _mat("med_a", (66, 74, 104), 0.6, 0.1), g, bevel=0.015)
        o = cube(f"med_l{i}", (q[0], q[1] + 0.012, q[2]), (0.175, 0.014, 0.084), mat(f"med_l{i}", srgb(*c), 0.4, emit=1.3), g, bevel=0.015)
        ant = None
        for f, v in [(1, claves[0][1])] + list(claves):
            h = i >= v
            if h != ant:
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f)
                ant = h
    pl, ne = _mat("mic_p", (196, 202, 216), 0.25, 0.7), _mat("mic_n", (30, 32, 40), 0.5, 0.3)
    sphere("mic_b", (0, 0.02, -0.17), (0.135, 0.135, 0.15), pl, g, seg=28, rings=18)
    cube("mic_an", (0, 0.02, -0.29), (0.14, 0.14, 0.018), _mat("tapa_j", (250, 206, 84), 0.45, 0.4), g, bevel=0.008)
    _cilindro("mic_m", (0, 0.02, -0.3), (0, 0.02, -0.62), 0.075, ne, g, verts=24)
    g.location, g.scale = (x, y, z), (s,) * 3
    return g


def moneda(n, loc, f0=None):
    """Moneda que gira; en f0 la coge y desaparece."""
    g = pivot(n, (0, 0, 0))
    _cilindro(n + "_c", (0, -0.035, 0), (0, 0.035, 0), 0.17, _mat("moneda", (255, 200, 40), 0.25, 0.8), g, verts=32)
    _cilindro(n + "_d", (0, -0.045, 0), (0, 0.045, 0), 0.11, _mat("moneda2", (255, 226, 110), 0.3, 0.7), g, verts=32)
    for f in range(1, 130, 12):
        key(g, f, location=loc, rotation_euler=(0, 0, 0.8 * (f - 1) / 12))
    if f0:
        for o in g.children:
            visible(o, 1, f0)
    return g


# ------------------------------------------------------------------ personajes
def cristiano():
    return _alto(CR7("cr7"), 1.87)


def messi():
    return _alto(MESSI("messi"), 1.7)


def piernas(p, f, a):
    """Abre las piernas hacia los lados (después de `pose`)."""
    for nm, sg in (("L", 1), ("R", -1)):
        r = p.hip[nm].rotation_euler
        key(p.hip[nm], f, rotation_euler=(r[0], sg * a, 0))


def listo(p, f, q, yaw=DER):
    p.place(q, yaw, f)
    p.pose(f, hips=(-0.15, 0.15), knees=(0.25, 0.25), shoulders=((-0.3, 0.2), (0.2, -0.2)), elbows=(-1.2, -1.2), lean=0.12)
    piernas(p, f, 0.0)


def siu(p, f0, f1, q0, q1, alto, vueltas=1, yaw0=DER, comba=0.0):
    """Se agacha, salta de q0 a q1 dando vueltas y cae clavado, de cara, con los brazos abiertos. comba: se acerca a cámara a mitad del vuelo. Devuelve el giro final."""
    q0, q1 = Vector(q0), Vector(q1)
    p.place(q0, yaw0, f0 - 6)
    p.place(q0, yaw0, f0)
    p.pose(f0 - 2, hips=(-1.15, -1.15), knees=(1.75, 1.75), shoulders=((0.9, 0.2), (0.9, -0.2)), elbows=(-0.3, -0.3), lean=0.55, pelvis_z=-0.3)
    p.pose(f0 + 3, hips=(0.25, -0.5), knees=(0.2, 0.9), shoulders=((-2.9, 0.1), (0.4, -0.4)), elbows=(-0.1, -0.4), lean=-0.05)
    yaw1 = FRENTE - 2 * math.pi * vueltas
    for f in range(f0, f1 + 1):
        u = (f - f0) / (f1 - f0)
        q = q0.lerp(q1, u)
        q.z += 4 * alto * u * (1 - u)
        q.y += comba * math.sin(math.pi * u)
        p.place(q, yaw0 + (yaw1 - yaw0) * min(1.0, 1.08 * u), f)
    m = (f0 + f1) // 2
    p.pose(m, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((-1.2, -0.5), (-1.2, 0.5)), elbows=(-1.7, -1.7))
    piernas(p, m, 0.0)
    p.pose(f1 - 3, hips=(-0.1, -0.1), knees=(0.15, 0.15), shoulders=((-1.6, 0.9), (-1.6, -0.9)), elbows=(-0.4, -0.4))
    piernas(p, f1 - 3, 0.2)
    clavado(p, f1 + 1, 1.0)
    clavado(p, f1 + 5, 0.0)
    p.expresion(f0 - 2, "enfadado")
    p.expresion(f0 + 3, "grito")
    p.cabeza(f1 - 2, 0.0, 0.0)
    p.cabeza(f1 + 3, 0.0, -0.12)
    return yaw1


def clavado(p, f, golpe=0.0):
    """La postura del final: pecho fuera, piernas abiertas y brazos abajo y atrás."""
    p.pose(f, hips=(-0.12 - 0.35 * golpe,) * 2, knees=(0.12 + 0.6 * golpe,) * 2, shoulders=((0.4, 0.62), (0.4, -0.62)), elbows=(-0.08, -0.08),
           lean=-0.12 + 0.3 * golpe, pelvis_z=-0.04 - 0.1 * golpe)
    piernas(p, f, 0.34)


def polvo(q, f0, n=10, r=0.9, semilla=1):
    from . import fx, vida
    if vida.activa() and fx.activos():                               # humo que se deshace, no bolas (f0 va a 24 por segundo: luego se estira)
        fx.polvo(Vector(q), f0, n=n + 2, r=r * 0.85, talla=0.20, fps=FPS, semilla=semilla, a_mano=True)
        return
    m = _mat("polvo", (255, 250, 236), 0.95, 0.0)
    rng = random.Random(semilla)
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        o = sphere(f"polvo{f0}{i}", (0, 0, 0), (0.1,) * 3, m, None, seg=14, rings=10)
        d = r * rng.uniform(0.7, 1.1)
        for f, u, s in ((1, 0, 0.001), (f0 - 1, 0, 0.001), (f0 + 1, 0.35, 0.13), (f0 + 6, 0.85, 0.1), (f0 + 12, 1.0, 0.001)):
            key(o, f, location=Vector(q) + Vector((d * u * math.cos(a), 0.5 * d * u * math.sin(a), 0.08 + 0.18 * u)), scale=(s,) * 3)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Empuja el muro sin éxito, mira a cámara y, con el grito, sube de un salto."""
    t = T["gancho"]
    n = F(dur)
    c = cristiano()
    k = c.root.scale.x
    x0, fs = XM + 0.94, F(t["siu"])                                # las manos tocan el muro sin meterse
    for i, f in enumerate(range(1, F(t["salta"]) + 4, 4)):          # empuja el muro
        c.place((x0 - 0.03 * (i % 2), Y, 0), DER, f)
        c.pose(f, hips=(-0.55 + 0.3 * (i % 2), 0.55 - 0.3 * (i % 2)), knees=(0.6, 0.35), shoulders=((-1.45, -0.05), (-1.45, 0.05)), elbows=(-0.25 - 0.2 * (i % 2),) * 2, lean=0.3)
    c.expresion(1, "enfadado")
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(F(t["salta"]) + 2, 0.0, 0.0)
    fm = F(t["gritas"])
    listo(c, fm - 3, (x0 + 0.22, Y, 0))
    c.cabeza(fm - 2, -1.15, 0.0)                                    # se vuelve a cámara: te toca
    c.expresion(fm - 2, "sorpresa")
    c.cabeza(fs - 1, -1.15, 0.0)
    f1 = fs + 13
    siu(c, fs + 1, f1, (x0 + 0.22, Y, 0), (XM - 0.68, Y + 0.1, HM + 0.135), 0.85)
    polvo((XM - 0.68, Y + 0.1, HM + 0.1), f1)
    muro(-3.2, XM, Y - 1.0, Y + 0.9, HM)
    medidor(1.1, Y - 0.6, 1.75, [(1, 0), (fm - 4, 1), (fm, 0), (fm + 4, 2), (fm + 7, 1), (fs - 2, 3), (fs, 5), (fs + 2, 8), (fs + 9, 7), (fs + 11, 8), (n - 2, 6)], 0.95)
    for i in range(3):
        moneda(f"mon{i}", (0.05 - 0.42 * i, Y, 3.35 + 0.22 * math.sin(i * 1.57)), fs + 6 + 2 * i)
    mundo()
    _planos(sc, [(28, [(1, (0.3, -1.5, 1.5), (0.08, Y, 1.4)), (fs, (0.2, -1.2, 1.6), (0.02, Y, 1.6)), (f1, (-0.15, -0.9, 2.45), (-0.3, Y, 2.65)), (n, (-0.3, -1.3, 2.5), (-0.42, Y, 2.75))])])
    temblor(sc.camera, f1, 8, 0.05)


def s_flojo(sc, dur):
    """Dos rayas: un saltito, la cara contra el muro y sentado en el suelo."""
    t = T["flojo"]
    n = F(dur)
    c = cristiano()
    k = c.root.scale.x
    x0 = XM + 1.15
    f0 = F(t["flojo"])
    fg = f0 + 7                                                     # el golpe
    listo(c, 1, (x0, Y, 0))
    listo(c, f0 - 5, (x0, Y, 0))
    c.expresion(1, "feliz")
    c.pose(f0 - 1, hips=(-0.9, -0.9), knees=(1.4, 1.4), shoulders=((0.7, 0.2), (0.7, -0.2)), elbows=(-0.3, -0.3), lean=0.45, pelvis_z=-0.2)
    c.place((x0, Y, 0), DER, f0)
    c.place((x0 - 0.35, Y, 0.2), DER, f0 + 4)
    c.place((XM + 0.42, Y, 0.12), DER, fg)                          # la nariz y las palmas, justo en la cara del muro
    c.pose(fg, hips=(0.1, 0.25), knees=(0.2, 0.3), shoulders=((-0.75, 1.2), (-0.75, -1.2)), elbows=(-1.75, -1.75), lean=0.0)
    c.expresion(fg - 1, "sorpresa")
    c.expresion(fg + 1, "dolor")
    c.cabeza(1, -0.5, 0.0)
    c.cabeza(fg - 1, 0.0, 0.0)
    c.cabeza(fg + 1, 0.0, -0.25)
    c.place((XM + 0.44, Y, 0.0), DER, fg + 5)                       # resbala por el muro
    c.pose(fg + 5, hips=(0.15, 0.2), knees=(0.6, 0.7), shoulders=((-0.9, 1.2), (-0.9, -1.2)), elbows=(-1.75, -1.75), lean=0.0, pelvis_z=-0.1)
    piernas(c, fg + 5, 0.0)
    c.place((XM + 0.95, Y, -0.12), -0.56 * math.pi, fg + 8)         # rebota hacia atrás antes de levantar los pies
    fc = fg + 11
    for f, x, z, y in ((fc, XM + 1.0, -0.45 * k, -0.62 * math.pi), (n + 2, XM + 1.0, -0.45 * k, -0.62 * math.pi)):
        c.place((x, Y, z), y, f)
        c.pose(f, hips=(-1.5, -1.4), knees=(0.15, 0.35), shoulders=((0.35, 0.35), (0.35, -0.35)), elbows=(-0.1, -0.1), lean=-0.12)
        piernas(c, f, 0.2)
    c.cabeza(fc, -0.5, 0.1, 0.1)
    for i, f in enumerate(range(fc + 4, n + 6, 6)):                 # mareado
        c.cabeza(f, -0.55, 0.05, 0.16 * (-1) ** i)
    es = _mat("estrella_j", (255, 220, 60), 0.4, 0.4)
    g = pivot("estrellas", (0, 0, 0))
    for i in range(5):
        a = i * 2 * math.pi / 5
        sphere(f"est{i}", (0.5 * math.cos(a), 0.5 * math.sin(a), 0), (0.065,) * 3, es, g, seg=14, rings=10)
    for f, s in ((1, 0.001), (fc - 1, 0.001), (fc + 2, 1.0), (n + 2, 1.0)):
        key(g, f, location=(XM + 1.12, Y, 2.0), scale=(s,) * 3, rotation_euler=(0.15, 0, 0.16 * f))
    polvo((XM + 1.0, Y, 0), fc, 8, 0.7, 2)
    muro(-3.2, XM, Y - 1.0, Y + 0.9, HM)
    medidor(1.42, Y - 0.9, 1.85, [(1, 0), (f0 - 6, 1), (f0 - 3, 2), (f0 + 4, 1), (fg, 0)], 0.95)
    mundo()
    _planos(sc, [(28, [(1, (0.5, -1.75, 1.5), (0.3, Y, 1.3)), (fg, (0.4, -1.7, 1.5), (0.3, Y, 1.25)), (n, (0.55, -2.1, 1.35), (0.42, Y, 1.0))])])
    temblor(sc.camera, fg, 8, 0.05)


def s_bus(sc, dur):
    """Un autobús a toda velocidad: salta en el sitio, gira por encima y cae clavado."""
    t = T["bus"]
    n = F(dur)
    c = cristiano()
    fs = F(t["salta"])
    f1 = min(n - 7, fs + 25)
    fm = (fs + f1) // 2
    q = (0.1, Y, 0)
    listo(c, 1, q)
    c.expresion(1, "sorpresa")
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(F(t["fuerte"]), 0.0, 0.0)
    for i, f in enumerate(range(3, fs - 6, 4)):                     # tiembla al verlo venir
        listo(c, f, (0.1 + 0.02 * (-1) ** i, Y, 0))
    siu(c, fs, f1, q, (0.0, Y, 0), 3.7, vueltas=2)
    polvo((0.0, Y, 0), f1, 12, 1.1)
    v = 0.55                                                        # metros por fotograma
    autobus_rojo(0.0, Y, [(1, -3.2 - v * (fm - 12)), (fm - 12, -v * 12), (fm + 14, v * 14), (n + 2, v * (n + 2 - fm))])
    for o in bpy.data.objects:                                      # velocidad constante
        if o.name == "bus":
            o["lineal"] = True
    medidor(1.62, Y - 1.1, 3.3, [(1, 0), (F(t["fuerte"]), 3), (F(t["fuerte"]) + 5, 5), (fs - 3, 6), (fs, 7), (fs + 3, 8), (fs + 10, 7), (fs + 13, 8), (f1, 5)], 1.25)
    for i in range(3):
        moneda(f"mon{i}", (0.0, Y, 3.3 + 0.75 * i), fs + 5 + 3 * i)
    mundo(9.0)
    _planos(sc, [(28, [(1, (0.35, 0.4, 1.9), (0.1, Y, 2.15)), (fs, (0.3, 0.5, 2.1), (0.05, Y, 2.35)), (fm, (0.1, 0.7, 2.9), (0.0, Y, 3.0)), (f1, (0.0, -0.4, 2.2), (0.0, Y, 2.0)), (n, (0.0, -1.0, 1.9), (0.0, Y, 1.6))])])
    temblor(sc.camera, f1, 8, 0.07)


def s_messi(sc, dur):
    """El muro gigante. Cristiano bota en vano; Messi llega andando, la cámara gira y se ve la puerta."""
    t = T["messi"]
    n = F(dur)
    c, m = cristiano(), messi()
    ya, yb, hp = Y - 0.1, Y + 1.0, 2.32
    fa = F(t["abre"])
    # Messi, por el carril de delante, con las manos en los bolsillos
    ym = (ya + yb) / 2
    fl = fa - 2
    xa, xb = 1.9, XM + 0.62
    for f in range(1, fl + 1):
        u = (f - 1) / (fl - 1)
        fase = 2 * math.pi * 1.7 * (f - 1) / FPS
        m.place((xa + (xb - xa) * u, ym, 0), DER, f)
        s = math.sin(fase)
        m.pose(f, hips=(0.35 * s, -0.35 * s), knees=(0.15 + 0.4 * max(0, math.sin(fase + 0.7)), 0.15 + 0.4 * max(0, -math.sin(fase + 0.7))),
               shoulders=((0.2, 0.3), (0.2, -0.3)), elbows=(-0.75, -0.75), pelvis_z=0.02 * math.cos(fase) ** 2 - 0.02)
    m.expresion(1, "neutral")
    m.cabeza(1, -0.9, 0.0)
    m.cabeza(F(t["grita"]) + 6, -0.9, 0.0)
    m.cabeza(fl, 0.0, 0.0)
    m.pose(fa + 3, shoulders=((-0.2, 0.15), (-1.15, -0.1)), elbows=(-0.4, -0.35))
    fp = fa + 6
    m.expresion(fp, "picaro")
    m.pose(fp + 4, hips=(-0.4, 0.3), knees=(0.4, 0.2), shoulders=((-0.2, 0.15), (-1.0, -0.4)), elbows=(-0.4, -0.35))
    m.pose(n + 2, hips=(0.3, -0.4), knees=(0.2, 0.4), shoulders=((-0.2, 0.15), (-0.3, -0.2)), elbows=(-0.4, -0.35))
    m.cabeza(fp + 3, -0.7, 0.0)
    m.cabeza(n + 2, -0.7, 0.0)
    m.place((xb, ym, 0), DER, fp + 3)
    m.place((XM - 0.5, ym, 0), DER, n + 2)
    # Cristiano, detrás, salta y se queda corto
    xc = XM + 0.98
    for i, f in enumerate(range(1, fa, 12)):
        listo(c, f, (xc, Y - 1.05, 0))
        c.pose(f + 6, hips=(0.1, 0.1), knees=(0.4, 0.4), shoulders=((-2.9, 0.1), (-2.9, -0.1)), elbows=(-0.1, -0.1))
        c.place((xc, Y - 1.05, 0.55), DER, f + 6)
    listo(c, fa + 2, (xc, Y - 1.05, 0))
    c.expresion(1, "enfadado")
    c.expresion(fp + 2, "sorpresa")
    c.cabeza(1, 0.0, -0.4)
    c.cabeza(fa, 0.0, -0.4)
    c.cabeza(fp + 2, -0.7, 0.2)
    # puerta (del color del muro, hasta que se abre)
    b = pivot("bisagra", (0, 0, 0))
    cube("puerta", (0.0, (yb - ya) / 2, hp / 2), (0.03, (yb - ya) / 2 - 0.015, hp / 2 - 0.01), _mat("puerta_j", (70, 130, 214), 0.45, 0.4), b, bevel=0.01)
    for z in (0.55, 1.4):
        cube(f"puerta_p{z}", (0.03, (yb - ya) / 2, z), (0.015, (yb - ya) / 2 - 0.16, 0.3), _mat("puerta_k", (100, 160, 236), 0.45, 0.4), b, bevel=0.01)
    sphere("pomo", (0.08, yb - ya - 0.13, 0.98), (0.045,) * 3, _mat("tapa_j", (250, 206, 84), 0.3, 0.6), b, seg=18, rings=12)
    for f, a in ((1, 0.0), (fa + 3, 0.0), (fp + 6, 1.75), (n + 2, 1.85)):          # hacia dentro
        key(b, f, location=(XM - 0.02, ya, 0), rotation_euler=(0, 0, a))
    muro(-3.4, XM, Y - 1.6, Y + 1.35, 3.5, (ya, yb, hp))
    medidor(1.05, Y - 1.5, 1.9, [(1, 0)], 0.9)
    mundo()
    _planos(sc, [(28, [(1, (-0.62, -0.5, 1.6), (0.12, Y, 1.8)), (F(t["grita"]) + 2, (-0.55, -0.6, 1.6), (0.12, Y, 1.7)), (fa + 2, (3.1, -1.7, 1.75), (-0.12, Y + 0.15, 1.5)), (n, (3.2, -2.2, 1.6), (-0.2, Y + 0.25, 1.3))])])


def s_luna(sc, dur):
    """Medidor al rojo: despega, atraviesa las nubes y se clava en la luna."""
    t = T["luna"]
    n = F(dur)
    c = cristiano()
    fs = F(t["todo"])
    f1 = max(fs + 18, F(t["luna"]) + 3)
    zl, r = 13.0, 1.5
    q0, q1 = (0.0, Y, 0), (0.0, Y, zl + r - 0.03)
    listo(c, 1, q0, -0.8 * math.pi)
    c.expresion(1, "enfadado")
    c.cabeza(1, 0.0, -0.3)
    siu(c, fs, f1, q0, q1, 7.0, vueltas=3, yaw0=-0.8 * math.pi, comba=2.5)     # por delante de la luna, y cae desde arriba
    polvo(q0, fs + 1, 14, 1.3, 3)
    polvo(q1, f1, 12, 1.0, 4)
    lu, cr = _mat("luna", (236, 232, 214), 0.9, 0.0), _mat("crater", (204, 198, 180), 0.95, 0.0)
    sphere("luna", (0, Y, zl), (r,) * 3, lu, None, seg=64, rings=40)
    for i, (a, e, s) in enumerate(((0.5, 0.35, 0.3), (-0.55, 0.5, 0.22), (-0.15, -0.1, 0.36), (0.75, -0.3, 0.24), (-0.8, -0.15, 0.2), (0.2, 0.8, 0.17))):
        d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
        o = sphere(f"crater{i}", Vector((0, Y, zl)) + d * (r - 0.005), (s, s, 0.02), cr, None, seg=28, rings=12)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    rng = random.Random(5)
    for i in range(70):
        sphere(f"astro{i}", (rng.uniform(-9, 9), -19, rng.uniform(9.5, 26)), (rng.choice((0.035, 0.05, 0.07)),) * 3, mat("astro", (1, 1, 1), 0.3, emit=5.0), None, seg=8, rings=6)
        visible(bpy.data.objects[f"astro{i}"], (fs + f1) // 2 + i % 5)
    medidor(1.15, Y - 0.6, 1.5, [(1, 2), (4, 4), (8, 6), (fs - 3, 7), (fs, 8)], 0.95)
    mundo(nubes=((1.2, Y - 1.2, 5.2, 0.9), (-1.2, Y - 1.4, 6.8, 1.0), (1.3, Y + 0.6, 8.0, 0.7), (-1.3, Y - 1.0, 9.2, 0.8), (-2.4, -17, 5.4, 1.5)))
    bg = bpy.context.scene.world.node_tree.nodes["Background"]     # del día a la noche
    for f, col, e in ((1, CIELO, 1.1), (fs + 3, CIELO, 1.1), (f1 - 2, (26, 30, 84), 0.55)):
        bg.inputs[0].default_value = (*srgb(*col)[:3], 1)
        bg.inputs[1].default_value = e
        bg.inputs[0].keyframe_insert("default_value", frame=f)
        bg.inputs[1].keyframe_insert("default_value", frame=f)
    fk = (fs + f1) // 2
    _planos(sc, [(28, [(1, (0.1, -1.5, 1.2), (0.05, Y, 1.35)), (fs + 1, (0.1, -1.2, 1.1), (0.05, Y, 1.55)), (fk - 2, (0.0, 1.9, 12.4), (0.0, Y, 13.6)), (f1 - 6, (0.0, 0.9, zl + 2.3), (0.0, Y, zl + 2.6)), (f1, (0.0, -0.4, zl + 1.5), (0.0, Y, zl + 2.15)), (n, (0.0, -0.7, zl + 1.6), (0.0, Y, zl + 2.15))])])
    temblor(sc.camera, f1, 8, 0.08)


def s_cierre(sc, dur):
    """Delante del muro otra vez, con la mano en la oreja; Messi, asomado detrás del muro, también espera. El medidor está a cero."""
    t = T["cierre"]
    n = F(dur)
    c, m = cristiano(), messi()
    x0 = XM + 0.82
    fo = F(t["grita"]) - 3
    q = (x0, Y, 0)
    c.expresion(1, "picaro")
    c.place(q, -0.85 * math.pi, 1)
    for f, br in ((1, ((-1.3, 0.1), (0.1, -0.2))), (fo - 6, ((-1.3, 0.1), (0.1, -0.2)))):      # te señala
        c.pose(f, shoulders=br, elbows=(-0.15, -0.3), lean=0.05)
    for f in (fo, n - 5):                                           # y pone la oreja
        c.pose(f, shoulders=((-1.75, 0.95), (0.2, -0.45)), elbows=(-2.25, -1.1), lean=0.22)
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(fo - 6, 0.0, 0.0)
    c.cabeza(fo, -0.55, 0.0, 0.12)
    c.cabeza(n - 5, -0.55, 0.0, 0.16)
    for f, z in ((1, 0.2), (8, 1.12), (11, 1.05), (n + 2, 1.05)):      # se asoma por detrás del muro
        m.place((XM - 0.6, Y - 1.4, z), -math.pi, f)
    m.pose(1, shoulders=((-1.5, 0.15), (-1.5, -0.15)), elbows=(-0.5, -0.5))
    m.expresion(1, "feliz")
    m.cabeza(1, 0.5, 0.25)
    m.cabeza(fo, 0.5, 0.25)
    m.cabeza(fo + 6, 0.0, 0.1)
    muro(-3.2, XM, Y - 1.0, Y + 0.9, HM)
    medidor(1.22, Y - 0.6, 1.6, [(1, 0), (fo, 1), (fo + 4, 0), (fo + 9, 1), (fo + 13, 0)], 0.95)
    mundo()
    _planos(sc, [(28, [(1, (0.12, -1.35, 1.95), (-0.02, Y, 1.32)), (n, (0.15, -1.5, 1.9), (0.0, Y, 1.3))])])


ESCENAS = {"gancho": s_gancho, "flojo": s_flojo, "bus": s_bus, "messi": s_messi, "luna": s_luna, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡GRITA!", "amarillo", T["gancho"]["gritas"], T["gancho"]["siu"] - 0.05), ("¡SIUUU!", "rojo", T["gancho"]["siu"], None)],
    "flojo": [("siu…", "blanco", T["flojo"]["flojo"] - 0.1, T["flojo"]["esto"] - 0.1)],
    "bus": [("NIVEL 2", "blanco", 0.1, T["bus"]["salta"] - 0.05), ("¡SIUUU!", "rojo", T["bus"]["salta"], None)],
    "messi": [("NO GRITA", "blanco", T["messi"]["grita"], T["messi"]["abre"] - 0.05)],
    "luna": [("NIVEL 3", "blanco", 0.05, T["luna"]["todo"] - 0.05), ("¡SIUUUUU!", "rojo", T["luna"]["todo"], None)],
    "cierre": [("TE TOCA", "amarillo", T["cierre"]["grita"], None)],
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
