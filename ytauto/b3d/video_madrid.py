"""«¿Y si Messi hubiera fichado por el Real Madrid?»: comedia con Messi y Cristiano de blanco.

Escenas: gancho (presentación), oferta (250 millones), falta (piedra, papel o tijera), goles (73 + 60 = 133, el portero enterrado) y
cierre (los dos tiran del balón del penalti; se les escapa y enlaza con los toques del gancho).

Datos: Der Spiegel (2018) contó que el Real Madrid quiso pagar los 250 M€ de la cláusula en 2013. Goles de 2011-12: 73 y 60.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_madrid SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_madrid --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/173_messi_madrid.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.39, fichado=0.93, madrid=1.71),
    "oferta": dict(doscientos=0.15, millones=1.19, ano=2.41, spiegel=3.05),
    "falta": dict(falta=0.61, piedra=1.31, papel=1.79, tijera=2.13),
    "goles": dict(once=0.37, dos=1.17, ciento=1.55, goles=2.85),
    "cierre": dict(quien=0.23, penalti=0.73, noventa=1.17),
}

BLANCO, MORADO, DORADO = (246, 246, 250), (92, 62, 160), (244, 196, 70)

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import cube, key, limb, mat, pivot, sphere, srgb
    from .escenario import _net, balon, cesped, cielo, lineas
    from .famosos import barba
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import cr7
    from .video_barca import messi as messi_azulgrana
    from .video_barca import visible
    from .video_iberia import _mat, de_pie, numero, oro_m
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro, jarras

OUT = "/tmp"
Y = -6.0
R_BAL = 0.17


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ decorado
def campo(brazos=0.4, botes=(), rayado=False):
    cielo(sol_elev=32)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    cesped()
    if rayado:
        lineas()
    vt.publico([BLANCO, MORADO, BLANCO, (250, 210, 80), BLANCO, (40, 60, 140), BLANCO, MORADO], ((58, 44, 120), (86, 66, 170), (48, 38, 104)),
               brazos=brazos, botes=list(botes))


def porteria(yg, a=1.72, h=2.65):
    post, r = mat("poste", srgb(250, 250, 250), 0.25, coat=0.5), 0.085
    for sx in (-1, 1):
        _cilindro(f"poste{sx}", (sx * a, yg, 0), (sx * a, yg, h), r, post, verts=24)
    _cilindro("larguero", (-a - r, yg, h), (a + r, yg, h), r, post, verts=24)
    red = mat("red", srgb(245, 245, 245), 0.6)
    y1, y2 = yg - 0.9, yg - 1.7
    for o in (_net("red_fondo", [(-a, y2, 0), (a, y2, 0), (a, y1, h), (-a, y1, h)], 22, 17, red),
              _net("red_techo", [(-a, y1, h), (a, y1, h), (a, yg, h), (-a, yg, h)], 22, 5, red),
              _net("red_lado-1", [(-a, yg, 0), (-a, y2, 0), (-a, y1, h), (-a, yg, h)], 9, 17, red),
              _net("red_lado1", [(a, yg, 0), (a, y2, 0), (a, y1, h), (a, yg, h)], 9, 17, red)):
        o.modifiers["hilos"].thickness = 0.02


def messi():
    """Messi de blanco, con el 10."""
    p = Personaje("messi", kit=BLANCO, num="10", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158), ojos=(80, 55, 30),
                  pantalon=BLANCO, medias=BLANCO, ribete=(40, 60, 140)).build()
    barba(p, (102, 66, 38), densa=True)
    return _alto(p, 1.70)


def pelota(claves, nombre="pelota"):
    b = balon((0, 0, 0), R_BAL)
    b.name = nombre
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.35, 0, f * 0.12))
    return b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Presentación: Messi da toques de blanco; Cristiano llega y se le cae la mandíbula."""
    t = T["gancho"]
    fm = F(t["madrid"])
    zt = 0.42                                             # altura del escenario
    m, c = messi(), cr7("madrid")
    x = 0.3
    m.place((x, Y, zt), math.pi, 1)
    m.expresion(1, "feliz")
    cl, per = [], 14                                      # toques: el balón cae al pie cada 14 fotogramas
    pie = Vector((x + 0.17, Y + 0.42, zt + 0.42))
    f = 8
    cl.append((1, tuple(pie + Vector((0, 0, 0.95)))))
    while f < fm - 2:
        cl += [(f, tuple(pie)), (f + per // 2, tuple(pie + Vector((0, 0, 0.8))))]
        m.pose(f, hips=(-0.75, 0.0), knees=(0.45, 0.08), shoulders=((-0.2, 0.75), (-0.2, -0.75)), elbows=(-0.4, -0.4), lean=0.03)
        m.pose(f + per // 2, hips=(0.0, 0.0), knees=(0.1, 0.05), shoulders=((-0.1, 0.5), (-0.1, -0.5)), elbows=(-0.4, -0.4))
        m.cabeza(f, 0.1, 0.32)
        m.cabeza(f + per // 2, 0.1, 0.12)
        f += per
    m.pose(1, hips=(-0.1, 0.0), knees=(0.2, 0.05), shoulders=((-0.1, 0.5), (-0.1, -0.5)), elbows=(-0.4, -0.4))
    m.cabeza(1, 0.1, 0.1)
    cl += [(f, tuple(pie)), (f + 9, (x + 0.42, Y + 0.05, zt + 1.05)), (F(dur) + 3, (x + 0.42, Y + 0.05, zt + 1.05))]      # bajo el brazo
    pelota(cl)
    m.pose(f + 9, shoulders=((0.1, 0.45), (-0.2, -2.35)), elbows=(-1.3, -0.15))
    m.pose(f + 14, shoulders=((0.1, 0.45), (-0.2, -2.05)), elbows=(-1.3, -0.15))
    m.pose(f + 19, shoulders=((0.1, 0.45), (-0.2, -2.35)), elbows=(-1.3, -0.15))
    m.cabeza(f + 6, 0.0, 0.0)
    m.expresion(f + 4, "grito")
    fc = F(t["fichado"])
    xc = -0.82
    c.expresion(1, "picaro")
    c.correr(1, fc, (-2.6, Y + 0.45, 0), (xc, Y + 0.45, 0), math.pi / 2 + 0.25, pasos_s=1.8, amp=0.6)
    c.place((xc, Y + 0.45, 0), math.pi - 0.5, fc + 6)
    c.reposo(fc + 6)
    c.cabeza(fc + 6, -0.75, -0.18)
    c.cabeza(fm - 2, -0.75, -0.18)
    c.expresion(fc + 7, "sorpresa")
    c.cabeza(fm + 5, 0.35, 0.0)                           # a la cámara
    vt.manos_cabeza(c, fm + 6)
    esc = _mat("escenario", (40, 48, 110), 0.4, 0.5)
    cube("escena", (0.45, Y - 0.35, zt / 2), (0.95, 0.95, zt / 2), esc, bevel=0.03)
    cube("escena_b", (0.45, Y + 0.605, zt - 0.05), (0.95, 0.02, 0.05), oro_m(), bevel=0.01)
    campo(brazos=0.6, botes=[(t["madrid"], 99, 0.35)])
    confeti_desde((0, Y - 1.5, 0), 2.4, 4.6, 110, fm, F(dur) + 24, 731)
    cm = _planos(sc, [(28, [(1, (0.35, -2.1, 1.5), (0.1, Y, 1.62)), (F(dur), (-0.1, -1.95, 1.4), (-0.05, Y, 1.62))])])
    temblor(cm, fm, 6, 0.03, 11)


def s_oferta(sc, dur):
    """El 250, desde el principio: a Messi, de azulgrana, le cae al lado una montaña de billetes; en «2013» dice que no con el dedo."""
    t = T["oferta"]
    fd = F(t["ano"])                                      # la montaña está entera y Messi dice que no
    m = messi_azulgrana()
    de_pie(m, (0.72, Y, 0), math.pi + 0.15)
    m.expresion(1, "sorpresa")
    m.cabeza(1, 0.3, -0.35)
    m.cabeza(fd - 8, 0.3, -0.35)
    m.cabeza(fd, 0.7, -0.05)
    for i, f in enumerate(range(fd + 10, F(dur) + 6, 5)):
        m.pose(f, shoulders=((0.05, 0.12), (-0.9, 0.0)), elbows=(-0.2, -1.75))
        key(m.sh["R"], f, rotation_euler=(-0.9, 0.0, 0.05 if i % 2 else 0.5))
        m.cabeza(f, 0.22 if i % 2 else -0.22, 0.0)
    m.expresion(fd + 8, "picaro")
    rng = random.Random(73)
    verde, claro, faja = _mat("billete", (90, 170, 96), 0.6, 0.1), _mat("billete2", (206, 236, 198), 0.6, 0.1), _mat("faja", (250, 244, 226), 0.6, 0.0)
    cx, cy = -0.62, Y - 0.15
    k = 0
    for capa in range(9):                                 # fajos apilados en pirámide
        n = max(1, 4 - capa // 2)
        for i in range(n):
            for j in range(2 if capa < 6 else 1):
                r = pivot(f"fajo{k}", (0, 0, 0))
                cube(f"fajo_b{k}", (0, 0, 0), (0.2, 0.115, 0.075), verde, r, bevel=0.012)
                cube(f"fajo_f{k}", (0, 0, 0), (0.05, 0.118, 0.078), faja, r)
                q = Vector((cx + (i - (n - 1) / 2) * 0.42 + rng.uniform(-0.03, 0.03), cy + (j - 0.5) * 0.26, 0.078 + capa * 0.155))
                fa = 6 + int(k * (fd - 8) / 44)
                a = rng.uniform(-0.12, 0.12)
                for f, dz in ((1, 5.0), (fa, 5.0), (fa + 9, 0.0), (fa + 11, 0.03), (fa + 13, 0.0)):
                    key(r, f, location=q + Vector((0, 0, dz)), rotation_euler=(0, 0, a + dz * 0.3))
                k += 1
    for i in range(40):                                   # y billetes sueltos
        x, y = cx + rng.uniform(-0.8, 0.8), Y + rng.uniform(-0.7, 0.8)
        o = cube(f"billete{i}", (x, y, 5), (0.13, 0.065, 0.004), verde if i % 3 else claro)
        f0 = rng.randint(1, F(dur) - 14)
        a = [rng.uniform(0, 6.28) for _ in range(3)]
        key(o, 1, location=Vector((x, y, 5.5)))
        for f in range(f0, F(dur) + 8, 4):
            u = (f - f0) / FPS
            z = max(0.03 + 0.004 * (i % 7), 4.6 - 1.9 * u)
            key(o, f, location=Vector((x + 0.12 * math.sin(3 * u + a[0]), y + 0.08 * math.cos(2.4 * u + a[1]), z)),
                rotation_euler=(0.0, 0.0, a[2]) if z < 0.08 else (a[0] + 4.2 * u, a[1] + 3.1 * u, a[2]))
    n2 = numero("m250", "250 M€", (0, Y - 0.6, 3.05), 0.8, oro_m())
    aparecer(n2, F(t["doscientos"]))
    visible(n2, 1)
    campo()
    cm = _planos(sc, [(28, [(1, (0.3, -2.1, 1.5), (0.0, Y, 1.78)), (F(dur), (-0.1, -1.8, 1.5), (0.0, Y, 1.8))])])
    temblor(cm, fd + 3, 6, 0.03, 21)


def _papel(nombre, loc):
    r = pivot(nombre, (0, 0, 0))
    cube(nombre + "_h", (0, 0, 0), (0.24, 0.018, 0.3), _mat("papel_m", (252, 252, 250), 0.7, 0.0), r, bevel=0.008)
    for i in range(5):
        cube(f"{nombre}_l{i}", (0.0 if i else 0.05, 0.021, 0.18 - 0.09 * i), (0.17 if i else 0.12, 0.004, 0.012), _mat("papel_l", (90, 140, 210), 0.7, 0.0), r)
    r.location = loc
    return r


def _piedra(nombre, loc):
    r = pivot(nombre, (0, 0, 0))
    o = sphere(nombre + "_p", (0, 0, 0), (0.29, 0.24, 0.24), _mat("piedra_m", (128, 130, 138), 0.95, 0.0), r, seg=40, rings=24)
    rng = random.Random(3)
    for v in o.data.vertices:
        c = v.co.normalized()
        v.co *= 1 + 0.09 * math.sin(4.1 * c.x + 1) * math.cos(3.3 * c.z) + 0.07 * math.sin(6.2 * c.y + 2.2 * c.z) + rng.uniform(-0.006, 0.006)
    r.location = loc
    return r


def s_falta(sc, dur):
    """Uno enfrente del otro sobre el balón: tres sacudidas de puño; Messi saca papel, Cristiano piedra."""
    t = T["falta"]
    m, c = messi(), cr7("madrid")
    golpes = [F(t[w]) + 3 for w in ("piedra", "papel", "tijera")]
    fr = golpes[-1]
    for p, s in ((m, 1), (c, -1)):
        yaw = math.pi + 0.75 * s
        de_pie(p, (0.84 * s, Y, 0), yaw)
        p.expresion(1, "enfadado")
        p.cabeza(1, 0.15 * s, 0.05)
        i = 1 if s > 0 else 0                             # el brazo de dentro: R en Messi, L en Cristiano

        def puno(f, sube):
            sh, el = [(0.25, 0.75), (0.25, -0.75)], [-1.5, -1.5]
            sh[i], el[i] = (-0.55 - 0.45 * sube, 0.0), -1.25
            p.pose(f, shoulders=tuple(sh), elbows=tuple(el), lean=0.06)
        puno(1, 0.4)
        for g in golpes:
            puno(g - 6, 1.0)
            puno(g, 0.0)
        p.cabeza(fr + 3, 0.15 * s, 0.05)
    a = _papel("papel", (0.84, Y + 0.1, 2.62))
    b = _piedra("piedra", (-0.84, Y + 0.1, 2.9))
    aparecer(a, fr)
    aparecer(b, fr)
    m.expresion(fr + 5, "feliz")
    c.expresion(fr + 5, "dolor")
    m.pose(fr + 12, shoulders=((-0.2, 2.35), (-0.2, -2.35)), elbows=(-0.15, -0.15))
    m.cabeza(fr + 10, -0.35, -0.05)
    c.pose(fr + 12, shoulders=((0.1, 0.15), (0.1, -0.15)), elbows=(-0.1, -0.1), lean=0.18)
    c.cabeza(fr + 10, 0.2, 0.35)
    pelota([(1, (0.0, Y + 0.1, R_BAL)), (F(dur) + 3, (0.0, Y + 0.1, R_BAL))])
    campo()
    cm = _planos(sc, [(28, [(1, (0.3, -2.3, 1.35), (0.0, Y, 1.6)), (F(dur), (-0.1, -2.05, 1.4), (0.0, Y, 1.65))])])
    for k, g in enumerate(golpes):
        temblor(cm, g, 3, 0.018, 31 + k)


def s_goles(sc, dur):
    """Llueven 133 balones en la portería: al portero solo se le ven la cabeza y los guantes; el número sube 73, 133."""
    t = T["goles"]
    fc = F(t["ciento"])
    yg = Y - 1.3
    porteria(yg)
    g = _alto(Personaje("gk", kit=(64, 190, 120), num="1", pelo="raya", pelo_col=(50, 34, 22), piel=(232, 188, 152), ojos=(60, 42, 26),
                        pantalon=(30, 30, 36), medias=(64, 190, 120), guantes=True).build(), 1.82)
    de_pie(g, (0, yg - 0.55, 0), math.pi)
    g.expresion(1, "sorpresa")
    for i, f in enumerate(range(1, F(dur) + 8, 7)):       # manotea; acaba pidiendo socorro
        g.pose(f, shoulders=((-0.5, 2.2 if i % 2 else 1.5), (-0.5, -1.5 if i % 2 else -2.2)), elbows=(-0.5, -0.5))
        g.cabeza(f, 0.35 if i % 2 else -0.35, 0.05)
    g.expresion(fc + 6, "dolor")
    # montón: rejilla hexagonal delante y alrededor del portero
    r, pts = 0.17, []
    for capa in range(9):
        z = r + capa * r * 1.633
        an = 1.5 - 0.1 * capa
        for j in range(5):
            for i in range(-5, 6):
                x = 2 * r * (i + 0.5 * ((j + capa) % 2))
                y = yg + 0.12 - 2 * r * 0.866 * j + (r * 0.58 if capa % 2 else 0) - 0.05 * capa
                if abs(x) > an or math.hypot(x, (y - (yg - 0.55))) < 0.3:
                    continue
                pts.append((capa, j, x, y, z))
    pts.sort(key=lambda q: (q[0], q[1], abs(q[2])))
    pts = pts[:133]
    assert len(pts) == 133, len(pts)
    base = balon((0, 0, -9), r)
    rng = random.Random(133)
    f1 = fc + 4
    for k, (_, _, x, y, z) in enumerate(pts):
        o = base.copy()
        o.name = f"gol{k}"
        bpy.context.scene.collection.objects.link(o)
        fa = 2 + round(k * (f1 - 12) / 133)
        o.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0, 6))
        q, desde = Vector((x, y, z)), Vector((x * 0.7 + rng.uniform(-0.3, 0.3), yg + 1.6, 5.2 + rng.uniform(0, 0.8)))
        key(o, 1, location=desde)
        key(o, max(1, fa), location=desde)
        key(o, fa + 7, location=q + Vector((0, 0, 0.28)))
        key(o, fa + 10, location=q)
        visible(o, fa + 1)
    for v, f0, ff in (("73", F(t["once"]), fc), ("133", fc, None)):
        o = numero("n" + v, v, (0, yg + 0.2, 3.3), 0.95, oro_m())
        aparecer(o, f0)
        visible(o, 1, ff)
    m, c = messi(), cr7("madrid")
    for p, s in ((m, 1), (c, -1)):
        x = 1.12 * s
        p.place((x, Y + 0.25, 0), math.pi - 0.1 * s, 1)
        p.expresion(1, "feliz")
        p.cabeza(1, 0.35 * s, 0.0)
        for i, f in enumerate(range(1, fc - 2, 8)):       # «otro, otro»
            p.pose(f, shoulders=((-0.3, 1.0 if i % 2 else 0.7), (-0.3, -1.0 if i % 2 else -0.7)), elbows=(-1.0, -1.0))
            p.place((x, Y + 0.25, 0.0 if i % 2 else 0.05), math.pi - 0.1 * s, f)
        p.expresion(fc, "grito")
        p.cabeza(fc, 0.0, 0.0)
        for i, f in enumerate(range(fc + 2, F(dur) + 8, 6)):
            p.pose(f, shoulders=((-0.2, 2.45 if i % 2 else 2.15), (-0.2, -2.45 if i % 2 else -2.15)), elbows=(-0.15, -0.15))
            p.place((x, Y + 0.25, 0.0 if i % 2 else 0.18), math.pi - 0.1 * s, f)
    campo(brazos=0.6, botes=[(t["ciento"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.2, -1.45, 1.8), (0.0, Y - 0.6, 1.75)), (F(dur), (-0.1, -1.25, 1.8), (0.0, Y - 0.6, 1.78))])])
    temblor(cm, fc, 6, 0.03, 41)


def s_cierre(sc, dur):
    """Los dos agarran el balón del penalti y tiran; se les escapa hacia arriba y se quedan mirándolo."""
    t = T["cierre"]
    fs = F(dur) - 12                                      # se escapa
    m, c = messi(), cr7("madrid")
    porteria(Y - 4.5, a=2.4, h=2.75)
    for p, s in ((m, 1), (c, -1)):
        yaw = math.pi + 1.15 * s
        p.expresion(1, "enfadado")
        for i, f in enumerate(range(1, fs, 6)):           # tira y afloja
            d = 0.13 if i % 2 else -0.13
            p.pose(f, hips=(-0.35, 0.3), knees=(0.45, 0.35), shoulders=((-1.35, -0.12), (-1.35, 0.12)), elbows=(-0.25, -0.25),
                   lean=(-0.22 if (d > 0) == (s > 0) else 0.1), pelvis_z=-0.05)
            p.place((0.76 * s + d, Y, 0), yaw, f)
            p.cabeza(f, 0.1 * s, 0.05)
        p.expresion(F(t["penalti"]), "grito")
        p.expresion(F(t["noventa"]) + 2, "enfadado")
        p.pose(fs + 4, hips=(0.1, -0.5), knees=(0.3, 0.3), shoulders=((-0.9, 0.9), (-0.9, -0.9)), elbows=(-0.4, -0.4), lean=-0.2)
        p.place((0.9 * s, Y, 0), yaw - 0.4 * s, fs + 4)
        p.cabeza(fs + 6, 0.1 * s, -0.5)
        p.expresion(fs + 2, "sorpresa")
    cl = []
    for i, f in enumerate(range(1, fs, 6)):
        cl.append((f, (0.13 if i % 2 else -0.13, Y + 0.12, 1.28)))
    cl += [(fs, (0.0, Y + 0.12, 1.3)), (fs + 4, (0.05, Y + 0.2, 2.35)), (fs + 8, (0.12, Y + 0.3, 2.85)), (fs + 12, (0.2, Y + 0.35, 3.0)), (fs + 16, (0.25, Y + 0.4, 2.9))]
    pelota(cl)
    n = numero("m90", "90'", (0, Y - 0.8, 2.72), 0.6, oro_m())
    aparecer(n, F(t["noventa"]))
    campo(brazos=0.5)
    cm = _planos(sc, [(28, [(1, (0.25, -2.25, 1.35), (0.0, Y, 1.62)), (F(dur), (-0.1, -2.0, 1.35), (0.0, Y, 1.7))])])
    temblor(cm, fs, 6, 0.03, 51)


ESCENAS = {"gancho": s_gancho, "oferta": s_oferta, "falta": s_falta, "goles": s_goles, "cierre": s_cierre}
TOMAS = {"oferta": [(2.35, 3.25, "corto", "messi")], "falta": [(0.35, 1.15, "corto", "cr7")],
         "goles": [(2.25, 2.95, "punch", "gk")], "cierre": [(0.5, 1.12, "corto", "messi")]}
ROTULOS = {
    "gancho": [("¿DE BLANCO?", "amarillo", T["gancho"]["madrid"], None)],
    "oferta": [("AÑO 2013", "blanco", T["oferta"]["ano"], T["oferta"]["spiegel"] - 0.12), ("DIJO QUE NO", "rojo", T["oferta"]["spiegel"], None)],
    "falta": [("¿QUIÉN LA TIRA?", "blanco", T["falta"]["falta"], T["falta"]["tijera"] - 0.12), ("¡GANA MESSI!", "amarillo", T["falta"]["tijera"] + 0.2, None)],
    "goles": [("73 + 60", "blanco", T["goles"]["dos"], T["goles"]["ciento"] - 0.12), ("133 GOLES", "amarillo", T["goles"]["ciento"], None)],
    "cierre": [("¿MESSI O CR7?", "amarillo", T["cierre"]["quien"], None)],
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
