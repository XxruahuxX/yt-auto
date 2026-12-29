"""«¿Y si Messi nunca se hubiera ido del Barça?»: comedia en un estadio azulgrana.

Escenas: gancho (llora en el atril y rebobina), cancelado (París y Miami, tachados), goles (672, 704, 811), diez (Lamine va a
tocar el 10), banda (dos zurdos por el mismo carril) y cierre (un solo asiento; Messi vuelve a llorar y enlaza con el gancho).

Dato: 672 goles con el Barcelona + 32 con el PSG + 107 con el Inter Miami = 811 (diciembre de 2026).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_barca SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_barca --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/171_nunca_se_fue.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.35, nunca=0.57, ido=1.27, barca=1.59),
    "cancelado": dict(paris=0.15, no1=0.65, miami=1.45, no2=2.11),
    "goles": dict(fuera=0.95, llevaria=1.43, ochocientos=1.77, goles=2.81),
    "diez": dict(diez=0.33, lamine=0.61, seguiria=0.97, messi=1.99),
    "banda": dict(zurdos=0.41, misma=1.01, banda=1.29),
    "cierre": dict(uno=0.61, quien=1.09, sientas=1.31),
}

GRANATE, AZUL = (165, 20, 60), (20, 60, 150)
MARINO, ROSA = (18, 28, 74), (246, 160, 190)
BLANCO = (246, 246, 250)

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import cube, key, limb, mat, pivot, sphere, srgb
    from .escenario import _strip, balon, cesped, cielo
    from .famosos import barba, rayas
    from .personaje import HEAD_C, HEAD_R, NECK_Z, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_cabeza import equis
    from .video_iberia import _losa, _mat, de_pie, numero, oro_m
    from .video_leyendas import SILUETA
    from .video_maldicion import aparecer, temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, jarras

OUT = "/tmp"
Y = -6.0
R_BAL = 0.17


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ decorado
def campo(brazos=0.35, botes=()):
    cielo(sol_elev=32)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)           # el sol, detrás de la cámara: el cielo no se quema
    cesped()
    vt.publico(vt.CULES, ((150, 16, 62), (26, 70, 170), (24, 66, 160)), brazos=brazos, botes=list(botes))


def camisa(nombre, loc, col, ribete, num, tinta, s=1.0):
    """Camiseta colgada de pie, con el dorsal hacia la cámara."""
    r = pivot(nombre, (0, 0, 0))
    _losa(nombre + "_tela", SILUETA, 0.0, 0.06, _mat(nombre + "_m", col, 0.55, 0.2), parent=r, bisel=0.022)
    _losa(nombre + "_bajo", [(-0.243, -0.345), (0.243, -0.345), (0.243, -0.31), (-0.243, -0.31)], 0.004, 0.064,
          _mat(nombre + "_r", ribete, 0.55, 0.2), parent=r, bisel=0.01)
    t = numero(nombre + "_num", num, (0, -0.02, 0.066), 0.36, _mat(nombre + "_t", tinta, 0.5, 0.2), parent=r)
    t.rotation_euler = (0, 0, 0)
    t.data.extrude, t.data.bevel_depth = 0.008, 0.003
    r.location, r.rotation_euler, r.scale = loc, (math.pi / 2, 0, math.pi), (s, s, s)
    return r


def atril():
    """Atril con dos micrófonos; el origen está en la base, para poder tumbarlo."""
    r = pivot("atril", (0, 0, 0))
    md, az = _mat("atril_m", (24, 34, 84), 0.45, 0.4), _mat("atril_b", GRANATE, 0.45, 0.4)
    cube("atril_pie", (0, 0, 0.05), (0.34, 0.22, 0.05), md, r, bevel=0.02)
    cube("atril_caja", (0, 0, 0.48), (0.3, 0.16, 0.42), md, r, bevel=0.03)
    cube("atril_franja", (0, 0.165, 0.48), (0.2, 0.01, 0.3), az, r, bevel=0.005)
    cube("atril_tapa", (0, 0.0, 0.93), (0.38, 0.24, 0.035), md, r, bevel=0.02)
    ne = _mat("micro_n", (18, 18, 22), 0.35, 0.5)
    for s in (-1, 1):
        limb(f"micro_t{s}", (0.13 * s, 0.05, 0.95), (0.09 * s, -0.08, 1.16), 0.012, ne, r)
        sphere(f"micro_b{s}", (0.085 * s, -0.09, 1.19), (0.042, 0.042, 0.055), ne, r)
    return r


def asiento(loc):
    """Butaca de banquillo."""
    r = pivot("asiento", (0, 0, 0))
    m, n = _mat("asiento_m", GRANATE, 0.4, 0.5), _mat("asiento_n", (28, 32, 48), 0.4, 0.5)
    cube("asiento_base", (0, 0, 0.42), (0.33, 0.3, 0.07), m, r, bevel=0.05)
    cube("asiento_resp", (0, -0.3, 0.92), (0.33, 0.07, 0.48), m, r, bevel=0.06)
    cube("asiento_cab", (0, -0.27, 1.36), (0.2, 0.07, 0.13), _mat("asiento_a", AZUL, 0.4, 0.5), r, bevel=0.05)
    for s in (-1, 1):
        cube(f"asiento_br{s}", (0.37 * s, -0.05, 0.62), (0.045, 0.26, 0.05), n, r, bevel=0.02)
        cube(f"asiento_pa{s}", (0.37 * s, -0.05, 0.3), (0.035, 0.2, 0.3), n, r, bevel=0.02)
    r.location = loc
    return r


# ------------------------------------------------------------------ personajes
def messi():
    p = Personaje("messi", kit=GRANATE, num="10", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158), ojos=(80, 55, 30),
                  pantalon=AZUL, medias=AZUL, ribete=(250, 204, 40)).build()
    rayas(p, GRANATE, AZUL, n=9)
    barba(p, (102, 66, 38), densa=True)
    return _alto(p, 1.70)


def lamine():
    p = Personaje("lamine", kit=GRANATE, num="19", pelo="rizos", pelo_col=(16, 12, 10), piel=(132, 84, 54), ojos=(45, 28, 18),
                  pantalon=AZUL, medias=AZUL, ribete=(250, 204, 40)).build()
    rayas(p, GRANATE, AZUL, n=9)
    return _alto(p, 1.80)


def panuelo(p, lado="R"):
    """Pañuelo blanco arrugado en la mano."""
    nu, nv = 13, 13
    v = []
    for j in range(nv):
        for i in range(nu):
            a, b = i / (nu - 1) - 0.5, j / (nv - 1)
            an = 0.09 + 0.24 * b                          # se abre desde el puño
            v.append((a * an * 2, 0.035 * math.sin(9 * a + 5 * b) + 0.02 * math.sin(17 * a), -0.32 * b + 0.05 * math.cos(6 * a) * b))
    me = bpy.data.meshes.new("panuelo")
    me.from_pydata(v, [], [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)])
    me.materials.append(_mat("panuelo_m", (252, 252, 255), 0.85, 0.0))
    for q in me.polygons:
        q.use_smooth = True
    o = bpy.data.objects.new("panuelo", me)
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new("g", "SOLIDIFY").thickness = 0.012
    o.parent = p.el[lado]
    o.location = (0.03 if lado == "R" else -0.03, -0.03, -0.36)
    return o


def visible(o, f0, f1=None):
    """Solo se ve entre f0 y f1."""
    for f, h in ([(1, True)] if f0 > 1 else []) + [(f0, False)] + ([(f1, True)] if f1 else []):
        o.hide_render = h
        o.keyframe_insert("hide_render", frame=f)


def llanto(p, f0, f1, fin=None, por_lado=3):
    """Lágrimas gordas que bajan por las mejillas de f0 a f1; si hay `fin`, de f1 a fin suben de vuelta al ojo."""
    m = mat(p.n + "_lagrima", srgb(110, 195, 255), 0.05, coat=1.0, emit=0.35)
    c, R = HEAD_C, HEAD_R
    for lado in (-1, 1):
        for k in range(por_lado):
            o = sphere(f"{p.n}_lagrima{lado}{k}", (0, 0, 0), (1, 1, 1), m, None, seg=16, rings=10)
            o.parent = p.neck
            fase = k / por_lado + (0.16 if lado > 0 else 0)

            def en(f, u, s):
                z = -0.08 - 0.2 * u
                x = lado * (0.19 - 0.015 * u)
                y = -math.sqrt(max((R + 0.035) ** 2 - x * x - z * z, 1e-4))
                key(o, f, location=Vector((c.x + x, c.y + y, c.z + z - NECK_Z)), scale=(0.04 * s + 1e-4, 0.032 * s + 1e-4, 0.056 * s + 1e-4))
            if f0 > 1:
                en(1, 0, 0)
                en(f0 - 1, 0, 0)
            u = 0.0
            for f in range(f0, f1 + 1):
                u = (fase + (f - f0) / 20) % 1.0
                en(f, u, min(1.0, 7 * u, 7 * (1 - u)))
            if fin:
                for f in range(f1 + 1, fin + 1):
                    v = u * (1 - (f - f1) / (fin - f1))
                    en(f, v, min(1.0, 7 * v))


def secarse(p, f, lean=0.0):
    """Pañuelo al ojo (mano que sale a la derecha en pantalla)."""
    p.pose(f, shoulders=((0.05, 0.12), (-1.4, 0.0)), elbows=(-0.2, -1.4), lean=lean)
    key(p.sh["R"], f, rotation_euler=(-1.4, 0.0, -0.5))


def pelota(claves):
    b = balon((0, 0, 0), R_BAL)
    b.name = "pelota"
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.4, 0, f * 0.15))
    return b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Llora en el atril; las lágrimas vuelven al ojo, tira el pañuelo, tumba el atril y se queda."""
    t = T["gancho"]
    fn, fi, fb = F(t["nunca"]), F(t["ido"]), F(t["barca"])
    p = messi()
    pan = panuelo(p)
    de_pie(p, (0, Y, 0), math.pi)
    p.expresion(1, "triste")
    for i, f in enumerate(range(1, fn, 5)):               # sollozos
        secarse(p, f, 0.12 if i % 2 else 0.05)
        p.cabeza(f, 0.12, 0.2 if i % 2 else 0.1)
    llanto(p, 1, fn, fn + 9)
    secarse(p, fn + 2)
    p.cabeza(fn + 3, 0.0, 0.0)
    p.expresion(fn + 3, "sorpresa")
    p.expresion(fn + 12, "picaro")
    p.pose(fi - 4, shoulders=((0.05, 0.12), (-1.0, 0.5)), elbows=(-0.2, -1.7))
    p.pose(fi + 2, shoulders=((0.05, 0.12), (-1.3, -1.0)), elbows=(-0.2, -0.2))
    visible(pan, 1, fi + 1)
    vuela = pan.copy()                                    # el que sale volando
    bpy.context.scene.collection.objects.link(vuela)
    vuela.animation_data_clear()
    vuela.parent = None
    visible(vuela, fi + 1)
    for k in range(0, 13, 3):
        s = k / FPS
        key(vuela, fi + 1 + k, location=Vector((-0.5 - 1.7 * s, Y + 0.45 + 1.0 * s, 1.75 + 2.2 * s - 4.0 * s * s)), rotation_euler=(3 * s, 5 * s, 2 * s))
    a = atril()
    a.location = (0, Y + 0.6, 0)
    key(a, 1, rotation_euler=(0, 0, 0))
    key(a, fb - 3, rotation_euler=(0, 0, 0))
    key(a, fb + 4, rotation_euler=(0, 1.5, 0), location=Vector((0.35, Y + 0.6, 0.12)))
    key(a, 1, location=Vector((0, Y + 0.6, 0)))
    key(a, fb - 3, location=Vector((0, Y + 0.6, 0)))
    p.expresion(fb - 2, "grito")
    p.pose(fb - 4, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((0.4, 0.4), (0.4, -0.4)), elbows=(-0.6, -0.6), lean=0.2, pelvis_z=-0.1)
    for i, f in enumerate(range(fb + 1, F(dur) + 8, 6)):
        p.pose(f, shoulders=((-0.2, 2.45 if i % 2 else 2.15), (-0.2, -2.45 if i % 2 else -2.15)), elbows=(-0.15, -0.15))
        p.place((0, Y, 0.0 if i % 2 else 0.3), math.pi, f)
    p.place((0, Y, 0), math.pi, fb - 3)
    campo(botes=[(t["barca"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.25, -3.1, 1.5), (0.0, Y, 1.7)), (fn, (0.15, -3.2, 1.45), (0.0, Y, 1.68)), (F(dur), (-0.15, -2.35, 1.2), (0.0, Y, 1.6))])])
    temblor(cm, fb + 3, 7, 0.035, 11)


def s_cancelado(sc, dur):
    """La 30 azul marino y la 10 rosa cuelgan de una barra; cae un aspa roja sobre cada una."""
    t = T["cancelado"]
    f1, f2 = F(t["no1"]), F(t["no2"])
    gris = _mat("perchero", (200, 204, 214), 0.25, 0.8)
    for s in (-1, 1):
        limb(f"perch_p{s}", (1.5 * s, Y - 0.55, 0), (1.5 * s, Y - 0.55, 3.47), 0.035, gris, None)
    limb("perch_b", (-1.5, Y - 0.55, 3.47), (1.5, Y - 0.55, 3.47), 0.035, gris, None)
    for nom, x, col, rib, num, tin, f in (("paris", 0.76, MARINO, (200, 24, 44), "30", BLANCO, f1), ("miami", -0.76, ROSA, (24, 24, 28), "10", (24, 24, 28), f2)):
        r = camisa(nom, (x, Y - 0.55, 2.95), col, rib, num, tin, s=1.32)
        limb(f"gancho_{nom}", (x, Y - 0.55, 3.35), (x, Y - 0.55, 3.49), 0.014, gris, None)
        for k, a in enumerate((0.0, 0.0, 0.2, -0.13, 0.07, 0.0)):       # se balancea con el golpe
            key(r, 1 if k == 0 else f + 1 + 4 * (k - 1), rotation_euler=(math.pi / 2 + a * 0.6, 0, math.pi))
        equis("aspa_" + nom, (x, Y - 0.36, 2.97), 0.72, f)
    p = messi()
    de_pie(p, (0, Y + 0.35, 0), math.pi)
    p.expresion(1, "picaro")
    p.cabeza(1, -0.45, -0.3)
    p.cabeza(f1 + 6, -0.45, -0.3)
    p.cabeza(f1 + 11, 0.45, -0.3)
    p.cabeza(f2 + 5, 0.45, -0.3)
    p.cabeza(f2 + 11, 0.0, 0.0)
    fuera_l, fuera_r = ((-0.25, 0.75), (0.05, -0.12)), ((0.05, 0.12), (-0.25, -0.75))
    p.pose(f1 - 5, shoulders=((-0.3, 2.35), (0.05, -0.12)), elbows=(-0.1, -0.2))
    p.pose(f1, shoulders=fuera_l, elbows=(-0.1, -0.2))
    p.pose(f1 + 5, shoulders=fuera_l, elbows=(-0.1, -0.2))
    p.pose(f2 - 5, shoulders=((0.05, 0.12), (-0.3, -2.35)), elbows=(-0.2, -0.1))
    p.pose(f2, shoulders=fuera_r, elbows=(-0.2, -0.1))
    p.pose(f2 + 5, shoulders=fuera_r, elbows=(-0.2, -0.1))
    jarras(p, f2 + 12)
    p.expresion(f2 + 8, "feliz")
    campo()
    cm = _planos(sc, [(28, [(1, (0.15, -2.05, 1.6), (0.0, Y, 1.95)), (F(dur), (-0.1, -2.2, 1.6), (0.0, Y, 1.95))])])
    temblor(cm, f1 + 3, 6, 0.035, 21)
    temblor(cm, f2 + 3, 6, 0.035, 22)


def s_goles(sc, dur):
    """Señala al cielo mientras el número sube 672, 704 (París) y 811 (Miami)."""
    t = T["goles"]
    fo = F(t["ochocientos"])
    p = messi()
    p.expresion(1, "feliz")
    p.place((0, Y, 0), math.pi, 1)
    p.pose(1, shoulders=((-0.5, 0.6), (-0.5, -0.6)), elbows=(-1.0, -1.0))
    for i, f in enumerate(range(9, fo - 5, 8)):
        p.pose(f, shoulders=((-0.25, 2.75 if i % 2 else 2.5), (-0.25, -2.75 if i % 2 else -2.5)), elbows=(-0.1, -0.1))
        p.cabeza(f, 0.12 if i % 2 else -0.12, -0.3)
    p.pose(fo - 4, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((0.4, 0.4), (0.4, -0.4)), elbows=(-0.6, -0.6), lean=0.2, pelvis_z=-0.1)
    p.cabeza(fo - 4, 0.0, 0.1)
    p.place((0, Y, 0), math.pi, fo - 3)
    p.expresion(fo, "grito")
    p.cabeza(fo + 3, 0.0, 0.0)
    for i, f in enumerate(range(fo + 2, F(dur) + 8, 6)):
        p.pose(f, shoulders=((-0.2, 2.35 if i % 2 else 2.05), (-0.2, -2.35 if i % 2 else -2.05)), elbows=(-0.15, -0.15))
        p.place((0, Y, 0.0 if i % 2 else 0.14), math.pi, f)
    m = oro_m()
    for v, f0, f1 in (("672", 3, F(t["fuera"])), ("704", F(t["fuera"]), fo), ("811", fo, None)):
        o = numero("g" + v, v, (0, Y + 0.1, 3.0), 1.0, m)
        aparecer(o, f0)
        visible(o, 1, f1)
    campo(brazos=0.6, botes=[(t["ochocientos"], 99, 0.4)])
    cm = _planos(sc, [(28, [(1, (0.3, -2.35, 1.45), (0.0, Y, 1.88)), (F(dur), (-0.1, -2.05, 1.45), (0.0, Y, 1.88))])])
    temblor(cm, fo + 2, 7, 0.035, 31)


def s_diez(sc, dur):
    """Messi de espaldas; Lamine acerca la mano al 10, Messi se gira y él disimula."""
    t = T["diez"]
    fl, fs, fm = F(t["lamine"]), F(t["seguiria"]), F(t["messi"])
    p = messi()
    de_pie(p, (0.35, Y, 0), 0.0)
    jarras(p, 1)
    p.expresion(1, "enfadado")
    p.place((0.35, Y, 0), 0.0, fs - 2)
    p.cabeza(1, 0.0, 0.0)
    p.cabeza(fs - 6, 0.0, 0.0)
    p.cabeza(fs - 1, 1.0, 0.0)                            # mira por encima del hombro
    p.place((0.4, Y, 0), math.pi + 0.45, fs + 6)
    p.cabeza(fs + 6, 0.0, 0.0)
    for i, f in enumerate(range(fs + 9, F(dur) + 6, 5)):  # «no, no»
        p.pose(f, shoulders=((0.25, 0.75), (-0.9, 0.0)), elbows=(-1.5, -1.75))
        key(p.sh["R"], f, rotation_euler=(-0.9, 0.0, 0.45 if i % 2 else 0.9))
        p.cabeza(f, 0.16 if i % 2 else -0.16, 0.0)
    p.expresion(fm, "picaro")
    l = lamine()
    y0 = math.pi - 1.2
    de_pie(l, (-0.95, Y + 0.15, 0), y0)
    l.expresion(1, "sorpresa")
    l.cabeza(1, 0.0, 0.1)
    l.place((-0.95, Y + 0.15, 0), y0, fl - 6)
    l.place((-0.74, Y + 0.5, 0), y0, fl + 4)
    l.pose(fl - 6, shoulders=((-0.4, 0.15), (0.05, -0.12)), elbows=(-0.8, -0.2))
    l.pose(fl + 5, shoulders=((-1.3, 0.0), (0.05, -0.12)), elbows=(-0.25, -0.2), lean=0.15)
    l.pose(fs - 1, shoulders=((-1.35, 0.0), (0.05, -0.12)), elbows=(-0.15, -0.2), lean=0.18)
    l.expresion(fl, "feliz")
    l.expresion(fs + 1, "sorpresa")
    l.place((-0.74, Y + 0.5, 0), y0, fs)
    l.place((-0.85, Y + 0.2, 0.18), math.pi + 0.1, fs + 4)
    l.place((-0.88, Y + 0.15, 0), math.pi + 0.12, fs + 8)
    l.pose(fs + 7, shoulders=((0.55, -0.12), (0.55, 0.12)), elbows=(-0.5, -0.5))      # manos a la espalda
    l.cabeza(fs + 1, 0.0, 0.0)
    l.cabeza(fs + 9, 0.4, -0.35)                          # mira al cielo, silbando
    l.pose(F(dur) + 3, shoulders=((0.55, -0.12), (0.55, 0.12)), elbows=(-0.5, -0.5))
    campo()
    cm = _planos(sc, [(30, [(1, (0.4, -2.3, 1.3), (0.05, Y, 1.42)), (fs, (0.1, -2.4, 1.35), (-0.1, Y, 1.45)), (F(dur), (-0.15, -2.25, 1.35), (-0.24, Y, 1.45))])])
    temblor(cm, fs + 4, 4, 0.02, 41)


def s_banda(sc, dur):
    """Corren pegados por el mismo carril, le dan los dos al balón y rebotan cada uno para su lado."""
    t = T["banda"]
    fb = F(t["banda"])
    a, b = messi(), lamine()
    y0, y1 = Y - 3.4, Y + 0.3
    for p, s in ((a, 1), (b, -1)):
        x = 0.47 * s                                      # hombro con hombro: se empujan, no se atraviesan
        p.correr(1, fb, (x, y0, 0), (x, y1, 0), math.pi)
        p.expresion(1, "enfadado")
        for f in range(1, fb - 2):                        # se empujan con el hombro (clave en cada fotograma: correr() ya mueve el cuello)
            p.cabeza(f, 0.7 * s, 0.0, roll=(-0.01 - 0.11 * math.cos(math.pi * (f - 1) / 6)) * s)
        p.expresion(fb, "dolor")
        zs = -0.48 if s > 0 else -0.51                     # acaban sentados en el césped
        for df, dx, z, giro in ((1, 0.0, 0.0, 0.0), (5, 0.17, 0.3, -0.3), (9, 0.26, 0.15, -0.2), (13, 0.32, zs, 0.0), (16, 0.32, zs + 0.08, 0.0), (19, 0.32, zs, 0.0)):
            key(p.root, fb + df, location=Vector((x + 0.6 * dx * s, y1 + 0.01 * df, z)), rotation_euler=(0, s * giro, math.pi))
        p.pose(fb + 1, hips=(0.2, -0.9), knees=(0.3, 0.4), shoulders=((-0.4, 0.6), (-0.4, -0.6)), elbows=(-0.6, -0.6))
        p.pose(fb + 6, hips=(-0.9, -0.7), knees=(0.7, 0.9), shoulders=((-0.6, 1.7), (-0.6, -1.7)), elbows=(-0.2, -0.2))
        p.pose(fb + 13, hips=(-1.45, -1.5), knees=(0.1, 0.1), shoulders=((0.5, 0.45), (0.5, -0.45)), elbows=(-0.1, -0.1), lean=-0.12)
        p.cabeza(fb + 5, 0.0, 0.0)
        p.cabeza(fb + 13, 0.35 * s, -0.4)                 # miran el balón
        p.expresion(fb + 12, "sorpresa")
    pelota([(1, (0, y0 + 0.75, R_BAL)), (fb, (0, y1 + 0.55, R_BAL)), (fb + 3, (0, y1 + 0.5, 0.9)), (fb + 8, (0, y1 + 0.5, 2.0)), (fb + 14, (0, y1 + 0.5, 2.45)),
            (fb + 24, (0, y1 + 0.5, 1.9))])
    campo()
    bl = mat("cal", srgb(250, 250, 250), 0.8)
    for s in (-1, 1):
        _strip(f"carril{s}", [(0.72 * s, -22), (0.72 * s, 2)], 0.09, bl)
    cm = _planos(sc, [(28, [(1, (0.35, -2.4, 1.2), (0.0, Y - 1.0, 1.2)), (fb, (0.1, -2.1, 1.15), (0.0, Y, 1.3)), (F(dur), (0.0, -2.0, 1.2), (0.0, Y, 1.25))])])
    temblor(cm, fb + 1, 8, 0.05, 51)


def s_cierre(sc, dur):
    """Un asiento entre los dos: se señalan; al final Messi saca el pañuelo y vuelve a llorar (enlaza con el gancho)."""
    t = T["cierre"]
    fu, fq = F(t["uno"]), F(t["quien"])
    fl = F(dur) - 13
    asiento((0, Y - 0.1, 0))
    a, b = messi(), lamine()
    pan = panuelo(a, "R")
    visible(pan, fl)
    for p, s in ((a, 1), (b, -1)):
        x = 0.82 * s
        de_pie(p, (x, Y, 0), math.pi - 0.15 * s)
        p.expresion(1, "enfadado")
        p.cabeza(1, 0.6 * s, 0.3)                         # miran el asiento
        p.cabeza(fu - 2, 0.6 * s, 0.3)
        p.cabeza(fu + 4, 0.85 * s, 0.0)                   # se miran
        p.cabeza(fq - 2, 0.85 * s, 0.0)
        p.cabeza(fq + 5, 0.0, 0.0)                        # a la cámara
        jarras(p, 1)
        jarras(p, fq - 5)
        sen = ((0.05, 0.12), (-0.35, -1.45)) if s > 0 else ((-0.35, 1.45), (0.05, -0.12))      # señala al otro
        for i, f in enumerate(range(fq + 2, fl if s > 0 else F(dur) + 6, 6)):
            q = 0.12 if i % 2 else 0.0
            p.pose(f, shoulders=(sen[0], (sen[1][0], sen[1][1] - q)) if s > 0 else ((sen[0][0], sen[0][1] + q), sen[1]), elbows=(-0.15, -0.15))
        p.expresion(fq + 3, "picaro")
    a.expresion(fl - 1, "picaro")
    a.expresion(fl + 4, "triste")
    secarse(a, fl + 5, 0.08)
    a.cabeza(fl + 6, 0.12, 0.15)
    llanto(a, fl + 4, F(dur) + 3)
    b.cabeza(fl, 0.0, 0.0)
    b.cabeza(fl + 6, -0.85, 0.0)
    b.expresion(fl + 5, "sorpresa")
    campo()
    _planos(sc, [(28, [(1, (0.2, -2.15, 1.25), (0.0, Y, 1.5)), (F(dur), (-0.05, -2.35, 1.3), (0.0, Y, 1.5))])])


ESCENAS = {"gancho": s_gancho, "cancelado": s_cancelado, "goles": s_goles, "diez": s_diez, "banda": s_banda, "cierre": s_cierre}
TOMAS = {"diez": [(0.0, 1.62, "base"), (1.62, 9.0, "corto", "messi")],   # la mano hacia el 10, a la vista
         "goles": [(1.45, 2.3, "lateral", "messi")],                      # el número, siempre entero
         "cancelado": [(1.35, 2.25, "corto", "messi")]}                  # después del aspa de la primera camiseta
ROTULOS = {
    "gancho": [("¡ME QUEDO!", "amarillo", T["gancho"]["barca"], None)],
    "cancelado": [("PARÍS: NO", "rojo", T["cancelado"]["no1"], T["cancelado"]["miami"] - 0.12), ("MIAMI: NO", "rojo", T["cancelado"]["no2"], None)],
    "goles": [("672 + 32 + 107", "blanco", 0.3, T["goles"]["ochocientos"] - 0.12), ("811 GOLES", "amarillo", T["goles"]["ochocientos"], None)],
    "diez": [("EL 10 NO SE TOCA", "amarillo", T["diez"]["seguiria"] + 0.2, None)],
    "banda": [("MISMA BANDA", "blanco", T["banda"]["misma"], None)],
    "cierre": [("SOLO JUEGA UNO", "blanco", 0.15, T["cierre"]["quien"] - 0.1), ("¿A QUIÉN SIENTAS?", "amarillo", T["cierre"]["quien"], None)],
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
