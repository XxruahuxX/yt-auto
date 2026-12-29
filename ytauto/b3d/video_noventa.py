"""«¿Y si Cristiano jugara en 1990?»: comedia con las reglas y la ropa de entonces.

Escenas: gancho (la camiseta gigante), patada (por detrás, y que sigan), var (amarilla por inventar), portero (la cesión con la mano),
gol (nadie contesta al grito) y cierre (con bigote y melena, bailando).

Reglas: la cesión al portero se prohibió en 1992; la entrada por detrás fue roja desde el Mundial de 1998; el VAR, en el de 2018.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_noventa SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_noventa --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/187_cristiano_1990.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import random
import sys

try:
    import bpy
    from mathutils import Euler, Vector
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(cristiano=0.33, jugara=0.79, mil=1.29, noventa=2.03),
    "patada": dict(patada=0.15, detras=0.61, roja=1.29, faltan=1.93, ocho=2.41),
    "var": dict(pide=0.15, var=0.41, faltan=0.93, veintiocho=1.29),
    "portero": dict(portero=0.25, coge=0.69, mano=1.47, legal=2.17),
    "gol": dict(golazo=0.47, grita=1.09, siu=1.35, nadie=2.09, contesta=2.41),
    "cierre": dict(mandaselo=0.15, dice=0.69, antes=1.05, mejor=1.71),
}

ROJO, VERDE, AZUL, BLANCO = (200, 16, 46), (0, 105, 62), (44, 74, 170), (244, 242, 236)

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import attach, cube, key, mat, pivot, smooth, sphere, srgb
    from .escenario import balon, cesped, cielo
    from .famosos import CR7, manga_larga, melena
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_iberia import _mat, de_pie
    from .video_madrid import porteria
    from .video_maldicion import _torno, temblor
    from .video_mano import arbitro
    from .video_penalti import FPS, F
    from .video_siu import clavado, piernas, polvo, siu
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"gancho": [(1.22, 1.95, "corto", "cr7"), (1.95, 9.0, "contra", "cr7")],    # le cae encima el uniforme de 1990: se ve de cerca
         "var": [(1.3, 9.0, "contra", "arb")]}                                      # la pantalla entera y, después, la amarilla
Y = -6.0
R_BAL = 0.17
DER, IZQ = -0.5 * math.pi, 0.5 * math.pi


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ decorado
def campo(brazos=0.25, botes=()):
    cielo(sol_elev=32)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    cesped()
    vt.publico([(150, 96, 60), (196, 160, 110), BLANCO, (120, 60, 50), (90, 110, 90), (206, 170, 80), (150, 96, 60), (110, 120, 150)],
               ((120, 112, 104), (140, 130, 120), (104, 98, 92)), brazos=brazos, botes=list(botes))


def pelota(claves, nombre="pelota"):
    b = balon((0, 0, 0), R_BAL)
    b.name = nombre
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.35, 0, f * 0.12))
    return b


# ------------------------------------------------------------------ personajes
def camisola(p, col, talla=1.0, bajo=0.72, franja=BLANCO):
    """Camiseta de 1990: tres tallas de más, con cuello de camisa, franja en el pecho y mangas anchas. Devuelve las piezas."""
    m, b = _mat(p.n + "_cami", col, 0.85, 0.0), _mat(p.n + "_cuello", BLANCO, 0.8, 0.0)
    k = talla
    piezas = []
    for n, perfil, mm in (("tela", [(0.15, 1.52), (0.27, 1.46), (0.34 * k, 1.34), (0.375 * k, 1.12), (0.39 * k, 0.94), (0.385 * k, bajo + 0.06), (0.37 * k, bajo), (0.35 * k, bajo), (0.37 * k, 0.94)], m),
                          ("franja", [(0.362 * k, 1.2), (0.383 * k, 1.19), (0.392 * k, 1.03), (0.375 * k, 1.02)], _mat(p.n + "_franja", franja, 0.8, 0.0)),
                          ("cuello", [(0.14, 1.56), (0.185, 1.55), (0.225, 1.47), (0.2, 1.47)], b)):
        o = _torno(f"{p.n}_{n}", perfil, mm, 48)
        attach(o, p.torso)
        piezas.append(o)
    for nm in ("L", "R"):
        for n, r0, r1, a, h, mm in (("manga", 0.13, 0.185 * k, -0.09, 0.22, m), ("puno", 0.183 * k, 0.193 * k, -0.19, 0.04, b)):    # el codo, fuera: doblado, el antebrazo se metía en la tela
            bpy.ops.mesh.primitive_cone_add(vertices=36, radius1=r1, radius2=r0, depth=h, location=(0, 0, 0))
            o = bpy.context.active_object
            o.name = f"{p.n}_{n}{nm}"
            o.data.materials.append(mm)
            smooth(o)
            o.parent, o.location = p.sh[nm], (0, 0, a)
            piezas.append(o)
        sphere(f"{p.n}_hombro{nm}", tuple(p.sh[nm].matrix_world.translation), (0.14, 0.14, 0.13), m, p.sh[nm], seg=24, rings=16)
        piezas.append(bpy.data.objects[f"{p.n}_hombro{nm}"])
    return piezas


def bigote(p, col):
    m = _mat(p.n + "_big", col, 0.7, 0.0)
    for s in (-1, 1):
        o = sphere(f"{p.n}_big{s}", (s * 0.085, -HEAD_R + 0.0, HEAD_C.z - 0.105), (0.105, 0.035, 0.034), m, p.neck, seg=28, rings=16)
        o.rotation_euler = (0, math.radians(18 * s), 0)
        sphere(f"{p.n}_bigp{s}", (s * 0.175, -HEAD_R + 0.035, HEAD_C.z - 0.155), (0.032, 0.03, 0.055), m, p.neck, seg=18, rings=12)


def cristiano(retro=True, noventero=False):
    p = CR7("cr7")
    if retro:
        camisola(p, ROJO, 1.05, 0.64, VERDE)
    if noventero:
        bigote(p, (38, 26, 18))
        melena(p, (38, 26, 18), 0.24, flequillo=False)
    return _alto(p, 1.87)


def defensa(i, alto=1.88):
    pel = ((70, 44, 26), (30, 24, 22), (166, 120, 60))[i % 3]
    p = Personaje(f"def{i}", kit=AZUL, num="", pelo=("pinchos", "raya", "pinchos")[i % 3], pelo_col=pel, piel=((236, 190, 160), (206, 156, 120), (240, 200, 172))[i % 3],
                  ojos=(60, 60, 50), pantalon=BLANCO, medias=AZUL, ribete=BLANCO).build()
    bigote(p, pel)
    melena(p, pel, 0.26, flequillo=False)
    camisola(p, AZUL, 0.92)
    return _alto(p, alto + 0.04 * (i % 2))


def portero():
    p = Personaje("port", kit=(150, 156, 164), num="", pelo="raya", pelo_col=(60, 40, 28), piel=(232, 186, 152), ojos=(60, 60, 50), pantalon=(36, 38, 44),
                  medias=(150, 156, 164), ribete=BLANCO).build()
    manga_larga(p)
    bigote(p, (60, 40, 28))
    camisola(p, (150, 156, 164), 0.95, franja=(170, 40, 44))
    g = _mat("gorra_p", (170, 40, 44), 0.8, 0.0)
    sphere("gorra_pc", (0, 0.03, HEAD_C.z + HEAD_R - 0.05), (0.35, 0.34, 0.15), g, p.neck, seg=32, rings=16)
    sphere("gorra_pv", (0, -0.37, HEAD_C.z + HEAD_R - 0.13), (0.25, 0.17, 0.022), g, p.neck, seg=28, rings=12)
    return _alto(p, 1.9)


def colegiado():
    p = arbitro("arb")
    bigote(p, (40, 30, 24))
    return p


def brazos_cruzados(p, f, lean=0.0):
    p.pose(f, shoulders=((-0.75, -0.25), (-0.75, 0.25)), elbows=(-1.9, -1.9), lean=lean)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Tres bigotes detrás; a Cristiano le cae encima una camiseta tres tallas mayor y saca la cabeza."""
    t = T["gancho"]
    n = F(dur)
    c = CR7("cr7")
    pz = camisola(c, ROJO, 1.12, 0.6, VERDE)
    _alto(c, 1.87)
    de_pie(c, (0.0, Y + 0.6, 0), math.pi)
    fc = F(t["mil"])                                                # le cae encima
    c.expresion(1, "feliz")
    c.pose(1, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    c.pose(fc - 6, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    c.pose(fc, shoulders=((-0.1, 2.6), (-0.1, -2.6)), elbows=(-0.2, -0.2), hips=(-0.25, -0.25), knees=(0.5, 0.5), pelvis_z=-0.06)
    c.pose(fc + 7, shoulders=((0.05, 0.75), (0.05, -0.75)), elbows=(-0.2, -0.2))
    c.pose(n + 2, shoulders=((0.05, 0.85), (0.05, -0.85)), elbows=(-0.25, -0.25))
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(fc - 8, 0.0, 0.0)
    c.cabeza(fc - 3, 0.0, -0.45)
    c.expresion(fc - 4, "sorpresa")
    c.cabeza(fc + 6, 0.0, 0.0)
    c.cabeza(fc + 12, 0.0, 0.5)                                     # se mira la camiseta
    c.cabeza(n - 6, 0.0, 0.45)
    c.cabeza(n, 0.0, 0.0)
    c.expresion(fc + 13, "triste")
    for o in pz:                                                    # la camiseta: grande y arriba, hasta que se la pone
        b, s = o.location.copy(), o.scale.copy()
        for f, dz, e in ((1, 3.4, 1.0), (fc - 7, 3.4, 1.0), (fc, 0.0, 1.06), (fc + 3, 0.02, 0.97), (fc + 6, 0.0, 1.0)):
            key(o, f, location=b + Vector((0, 0, dz)), scale=s * e)
    for i, (x, y) in enumerate(((1.0, Y - 1.3), (0.0, Y - 1.9), (-1.0, Y - 1.3))):
        d = defensa(i, 2.0)
        de_pie(d, (x, y, 0), math.pi - 0.12 * x)
        brazos_cruzados(d, 1)
        d.expresion(1, "enfadado")
        d.cabeza(1, 0.25 * x, 0.1)
        d.cabeza(fc + 6, 0.25 * x, 0.1)
        d.expresion(fc + 6 + 2 * i, "picaro")
        for k, f in enumerate(range(fc + 6, n + 6, 5)):             # se ríen por lo bajo
            brazos_cruzados(d, f, 0.06 * (k % 2))
    campo()
    _planos(sc, [(28, [(1, (0.0, -1.3, 1.6), (0.0, Y, 1.55)), (fc, (0.0, -1.0, 1.6), (0.0, Y, 1.55)), (n, (0.0, -1.35, 1.55), (0.0, Y, 1.45))])])
    temblor(sc.camera, fc, 6, 0.03)


def s_patada(sc, dur):
    """Corre con el balón; le barren por detrás, da la vuelta en el aire y cae de cara. El árbitro: que sigan."""
    t = T["patada"]
    n = F(dur)
    c, d, a = cristiano(), defensa(0), colegiado()
    fk = F(t["patada"]) + 9
    x0, xk = 2.0, 0.45
    c.correr(1, fk, (x0, Y, 0), (xk, Y, 0), DER, pasos_s=2.4, amp=0.9)
    c.expresion(1, "feliz")
    c.expresion(fk, "grito")
    c.cabeza(1, -0.4, 0.0)
    k = c.root.scale.x
    v = Vector((-1, 0, 0))
    b0 = Vector((xk, Y, 0))
    hc = 0.95 * k                                                   # la voltereta gira sobre la cintura: ni la cabeza bajo el césped ni a través del defensa
    for df in range(1, 17):
        u = df / 16
        g = 0.1 + 7.754 * (0.75 * u + 0.25 * u * u * (3 - 2 * u))
        cz = hc + (0.3 - hc) * u + 4 * 1.25 * u * (1 - u)
        centro = Vector((xk - hc * u, Y, cz))
        key(c.root, fk + df, location=centro - Euler((g, 0, DER)).to_matrix() @ Vector((0, 0, hc)), rotation_euler=(g, 0, DER))
    for df, av, z, g in ((19, 0.06, 0.4, 7.8), (22, 0.1, 0.3, 7.854)):
        key(c.root, fk + df, location=b0 + v * av * 0.9 + Vector((0, 0, z)), rotation_euler=(g, 0, DER))
    for f, h, r, s in ((fk + 4, (0.9, 0.4), (1.3, 0.8), 1.9), (fk + 9, (0.3, 0.9), (0.8, 1.4), 2.4), (fk + 16, (0.1, 0.1), (0.3, 0.5), 2.0), (fk + 20, (0.0, 0.0), (0.9, 0.6), 1.7), (n + 2, (0.0, 0.0), (0.5, 0.9), 1.7)):
        c.pose(f, hips=h, knees=r, shoulders=((-0.3, s), (-0.3, -s)), elbows=(-0.3, -0.3))
    c.expresion(fk + 16, "dolor")
    c.cabeza(fk + 14, 0.0, 0.0)
    fa = F(t["roja"])
    c.cabeza(max(fk + 22, fa), -0.75, -0.75)                        # levanta la cara hacia cámara
    # el defensa, con los pies por delante
    for f, x, z, g in ((1, 4.2, 0.0, -0.3), (fk - 7, 2.6, 0.12, -0.95), (fk, xk + 0.75, 0.12, -1.2), (fk + 8, xk + 0.3, 0.12, -1.2), (n + 2, xk + 0.25, 0.12, -1.18)):
        key(d.root, f, location=(x, Y + 0.12, z), rotation_euler=(g, 0, DER))
    d.pose(1, hips=(-0.5, 0.2), knees=(0.2, 0.7), shoulders=((0.3, 0.9), (0.3, -0.9)), elbows=(-0.3, -0.3))
    d.pose(fk - 6, hips=(-0.55, -0.1), knees=(0.05, 0.6), shoulders=((0.7, 1.0), (0.7, -1.0)), elbows=(-0.3, -0.3))
    d.pose(fk + 10, hips=(-0.5, -0.1), knees=(0.05, 0.6), shoulders=((0.7, 0.8), (0.7, -0.8)), elbows=(-0.3, -0.3), lean=0.3)
    d.expresion(1, "enfadado")
    d.expresion(fk + 12, "picaro")
    d.cabeza(1, 0.0, 0.5)
    d.cabeza(fk + 12, -0.6, 0.3)
    pelota([(1, (x0 - 0.65, Y + 0.05, R_BAL)), (fk, (xk - 0.65, Y + 0.05, R_BAL)), (fk + 16, (-2.6, Y + 0.6, R_BAL)), (n, (-4.0, Y + 0.8, R_BAL))])
    # árbitro: mira y dice que sigan
    de_pie(a, (0.05, Y - 1.5, 0), math.pi)
    a.cabeza(1, -0.5, 0.2)
    a.cabeza(fa - 2, 0.35, 0.3)
    a.expresion(1, "neutral")
    a.pose(1, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.4, -0.4))
    a.pose(fa - 4, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.4, -0.4))
    ff = F(t["faltan"])
    a.cabeza(ff, 0.0, 0.0)
    a.expresion(ff, "feliz")
    for i, f in enumerate(range(fa + 2, n + 8, 6)):                 # brazos hacia delante: sigan, sigan
        s = i % 2
        a.pose(f, shoulders=((-1.5 + 0.9 * s, 0.35 + 0.3 * s), (-1.5 + 0.9 * s, -0.35 - 0.3 * s)), elbows=(-0.3, -0.3))
    polvo((xk - 0.9, Y + 0.1, 0), fk + 16, 9, 0.7, 3)
    campo()
    _planos(sc, [(28, [(1, (0.45, -0.6, 1.4), (0.4, Y, 1.1)), (fk, (0.3, -0.1, 1.45), (0.25, Y, 1.2)), (fk + 16, (-0.1, 0.1, 1.5), (-0.15, Y, 1.05)), (n, (-0.25, -0.4, 1.4), (-0.3, Y, 0.95))])])
    temblor(sc.camera, fk + 16, 8, 0.05)


def s_var(sc, dur):
    """Dibuja una pantalla en el aire. El árbitro la mira, no entiende nada y le saca amarilla."""
    t = T["var"]
    n = F(dur)
    c, a = cristiano(), colegiado()
    xc, xa = 0.55, -0.62
    de_pie(c, (xc, Y, 0), math.pi - 0.15)
    de_pie(a, (xa, Y - 0.1, 0), math.pi + 0.15)
    fv = F(t["var"]) - 2
    c.expresion(1, "enfadado")
    c.cabeza(1, 0.5, 0.0)
    z0, z1, w = 2.3, 2.95, 0.5                                    # la pantalla que dibuja, encima de los dos
    x1, y1 = 0.1, Y + 0.45
    esq = [(x1 + w, z1), (x1 - w, z1), (x1 - w, z0), (x1 + w, z0), (x1 + w, z1)]
    m = mat("linea_var", srgb(255, 255, 255), 0.3, emit=3.0)
    for i in range(4):
        (xa_, za_), (xb_, zb_) = esq[i], esq[i + 1]
        hor = za_ == zb_
        o = cube(f"var{i}", (0, 0, 0), (w + 0.02, 0.012, 0.018) if hor else (0.018, 0.012, (z1 - z0) / 2 + 0.02), m, bevel=0.006)
        f0 = fv + 3 * i
        e = o.scale.copy()
        for f, u in ((1, 0.001), (f0, 0.001), (f0 + 3, 1.0)):
            q = Vector((xa_, y1, za_)).lerp(Vector((xb_, y1, zb_)), 0.5 * u)
            key(o, f, location=q, scale=(e.x * (u if hor else 1), e.y, e.z * (1 if hor else u)))
    # brazos: arriba a la vez que las líneas
    for i, (sL, sR) in enumerate((((-2.7, 0.35), (-2.9, -0.1)), ((-2.7, 0.35), (-2.9, 0.45)), ((-2.1, 0.35), (-2.3, 0.45)), ((-2.2, 0.35), (-2.3, -0.1)), ((-2.7, 0.35), (-2.9, -0.1)))):
        c.pose(fv + 3 * i, shoulders=(sL, sR), elbows=(-0.5, -0.4))
    ft = F(t["veintiocho"])
    c.pose(ft - 3, shoulders=((-1.0, 0.6), (-1.0, -0.6)), elbows=(-1.2, -1.2))
    c.pose(ft + 6, shoulders=((-0.6, 0.9), (-0.6, -0.9)), elbows=(-1.5, -1.5))
    c.expresion(ft + 2, "sorpresa")
    c.cabeza(ft, 0.6, 0.0)
    a.expresion(1, "neutral")
    a.cabeza(1, -0.5, 0.0)
    a.cabeza(fv + 6, -0.45, -0.4)
    a.expresion(fv + 6, "sorpresa")
    ff = F(t["faltan"])
    a.cabeza(ff - 2, -0.45, -0.4)
    a.cabeza(ff + 5, -0.6, 0.0)
    a.pose(1, shoulders=((0.1, 0.25), (0.1, -0.25)), elbows=(-0.4, -0.4))
    a.pose(ff - 2, shoulders=((0.1, 0.25), (0.1, -0.25)), elbows=(-0.4, -0.4))
    a.pose(ff + 4, shoulders=((0.1, 0.25), (-0.5, 0.3)), elbows=(-0.4, -2.0))      # busca en el bolsillo
    a.pose(ft + 2, shoulders=((0.1, 0.25), (-2.6, 0.5)), elbows=(-0.4, -0.1))
    a.pose(n + 2, shoulders=((0.1, 0.25), (-2.65, 0.45)), elbows=(-0.4, -0.1))
    a.expresion(ft, "enfadado")
    tj = cube("amarilla", (0, 0, 0), (0.1, 0.012, 0.14), mat("tarj_a", srgb(255, 214, 20), 0.4, emit=0.5), bevel=0.01)
    tj.parent = a.el["R"]
    e = tj.scale.copy()
    for f, s in ((1, 0.001), (ff + 4, 0.001), (ff + 7, 1.0)):
        key(tj, f, location=(0.0, -0.03, -0.56), scale=e * s * 1.25)
    for o in range(4):                                              # la pantalla se apaga
        ob = bpy.data.objects[f"var{o}"]
        e = ob.scale.copy()
        key(ob, ft - 1, scale=e)
        key(ob, ft + 3, scale=(0.001,) * 3)
    campo()
    _planos(sc, [(28, [(1, (0.15, -1.7, 1.6), (0.0, Y, 1.6)), (n, (0.0, -1.5, 1.65), (-0.03, Y, 1.68))])])


def s_portero(sc, dur):
    """Su defensa se la pasa al portero; la coge con la mano, la abraza y se ríe. Cristiano protesta."""
    t = T["portero"]
    n = F(dur)
    c, p, d = cristiano(), portero(), defensa(1)
    yp = Y - 0.2
    xp = -0.35
    fm = F(t["coge"]) + 9                                           # la toca con las manos
    de_pie(p, (xp, yp, 0), math.pi)
    p.expresion(1, "neutral")
    p.cabeza(1, 0.5, 0.3)
    p.pose(1, hips=(-0.35, -0.35), knees=(0.7, 0.7), shoulders=((-0.6, 0.3), (-0.6, -0.3)), elbows=(-0.7, -0.7), lean=0.2, pelvis_z=-0.08)
    p.pose(fm - 7, hips=(-0.35, -0.35), knees=(0.7, 0.7), shoulders=((-0.6, 0.3), (-0.6, -0.3)), elbows=(-0.7, -0.7), lean=0.2, pelvis_z=-0.08)
    p.pose(fm, hips=(-1.0, -1.0), knees=(1.15, 1.15), shoulders=((-1.1, -0.05), (-1.1, 0.05)), elbows=(-0.15, -0.15), lean=0.9, pelvis_z=-0.28)
    p.pose(fm + 9, shoulders=((-0.9, -0.3), (-0.9, 0.3)), elbows=(-1.35, -1.35), lean=0.0)
    p.cabeza(fm, 0.0, 0.0)
    p.cabeza(fm + 9, 0.0, 0.0)
    p.expresion(fm + 6, "feliz")
    fl = F(t["legal"])
    p.cabeza(fl - 2, 0.6, 0.1)
    for i, f in enumerate(range(fm + 14, n + 6, 5)):                # se ríe
        p.pose(f, shoulders=((-0.9, -0.3), (-0.9, 0.3)), elbows=(-1.35, -1.35), lean=-0.08 * (i % 2))
    k = p.root.scale.x
    pecho = Vector((xp, yp + 0.44 * k, 1.12 * k))
    pelota([(1, (1.5, Y - 1.05, R_BAL)), (fm - 1, (xp + 0.02, yp + 0.62, R_BAL)), (fm + 1, (xp, yp + 0.6, 0.24)), (fm + 5, (xp, yp + 0.62, 0.75)), (fm + 9, pecho), (n + 2, pecho)])
    # el defensa que se la pasa, detrás
    de_pie(d, (1.75, Y - 1.5, 0), math.pi + 0.9)
    d.pose(1, hips=(0.0, -0.9), knees=(0.1, 0.2), shoulders=((-0.2, 0.7), (0.2, -0.7)), elbows=(-0.4, -0.4))
    d.pose(12, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.4, -0.4))
    d.pose(fm + 6, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.4, -0.4))
    d.pose(fm + 12, shoulders=((-1.5, 0.1), (0.1, -0.2)), elbows=(-0.7, -0.4))     # pulgar arriba, más o menos
    d.expresion(1, "neutral")
    d.expresion(fm + 6, "feliz")
    d.cabeza(1, 0.0, 0.1)
    # Cristiano llega corriendo y protesta
    fr = fm + 3
    c.correr(1, fr, (3.2, Y + 0.5, 0), (0.85, Y + 0.35, 0), DER, pasos_s=2.5, amp=0.9)
    c.place((0.8, Y + 0.35, 0), -0.72 * math.pi, fr + 5)
    c.expresion(1, "neutral")
    c.expresion(fr, "sorpresa")
    c.expresion(fr + 8, "grito")
    c.pose(fr + 5, shoulders=((-1.3, 0.2), (-1.3, -0.2)), elbows=(-0.3, -0.3), lean=0.1)
    for i, f in enumerate(range(fr + 10, n + 6, 5)):
        c.pose(f, shoulders=((-1.0 - 0.35 * (i % 2), 0.45), (-1.0 - 0.35 * (i % 2), -0.45)), elbows=(-0.9, -0.9), lean=0.08)
    c.cabeza(fr, 0.0, 0.0)
    c.cabeza(fr + 6, 0.0, 0.0)
    c.cabeza(fl + 6, -0.55, 0.0)
    porteria(Y - 2.9)
    campo()
    _planos(sc, [(28, [(1, (0.1, -1.7, 1.4), (0.0, Y, 1.15)), (fm, (0.05, -1.55, 1.35), (0.0, Y, 1.1)), (n, (0.2, -1.6, 1.5), (0.12, Y, 1.3))])])


def rodadora():
    """Planta rodadora: aros de ramitas."""
    g = pivot("rodadora", (0, 0, 0))
    m = _mat("rama_r", (176, 128, 70), 0.9, 0.0)
    rng = random.Random(8)
    for i in range(26):
        bpy.ops.mesh.primitive_torus_add(major_radius=rng.uniform(0.2, 0.31), minor_radius=0.011, major_segments=28, minor_segments=6, location=(rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05)),
                                         rotation=(rng.uniform(0, 3.1), rng.uniform(0, 3.1), rng.uniform(0, 3.1)))
        o = bpy.context.active_object
        o.name = f"rama{i}"
        o.data.materials.append(m)
        o.parent = g
    return g


def s_gol(sc, dur):
    """Remata por encima de los bigotes, cae, grita... y pasa una planta rodadora."""
    t = T["gol"]
    n = F(dur)
    c, d0, d1 = cristiano(), defensa(0), defensa(2)
    fh = F(t["golazo"]) - 1                                         # el cabezazo
    x, y = 0.0, Y
    c.place((x, y - 0.2, 1.05), math.pi, 1)
    c.place((x, y - 0.1, 1.35), math.pi, fh)
    ft = fh + 8
    c.place((x, y, 0), math.pi, ft)
    c.pose(1, hips=(0.7, 0.7), knees=(1.3, 1.3), shoulders=((-0.4, 1.4), (-0.4, -1.4)), elbows=(-0.8, -0.8), lean=-0.35)
    c.pose(fh, hips=(-0.4, -0.3), knees=(0.7, 0.6), shoulders=((0.5, 1.2), (0.5, -1.2)), elbows=(-0.6, -0.6), lean=0.4)
    c.pose(ft, hips=(-0.7, -0.7), knees=(1.1, 1.1), shoulders=((0.2, 0.5), (0.2, -0.5)), elbows=(-0.5, -0.5), lean=0.2, pelvis_z=-0.15)
    c.cabeza(1, 0.0, -0.4)
    c.cabeza(fh - 1, 0.0, 0.15)
    c.cabeza(fh + 4, 0.0, 0.0)
    c.expresion(1, "enfadado")
    pelota([(1, (2.0, y - 0.1, 3.4)), (fh, (x, y + 0.42, 2.98)), (fh + 9, (-1.0, -0.4, 1.5)), (fh + 14, (-3.0, 5.0, 0.6))])
    fs = max(F(t["siu"]) + 1, ft + 7)
    f1 = fs + 11
    siu(c, fs, f1, (x, y, 0), (x, y + 0.1, 0), 0.75, vueltas=1, yaw0=math.pi - 2 * math.pi + math.pi * 2)
    for i, (d, xd) in enumerate(((d0, 1.05), (d1, -1.05))):
        s = 1 if xd > 0 else -1
        de_pie(d, (xd, y - 0.7, 0), math.pi)
        d.pose(1, hips=(0.1, 0.1), knees=(0.2, 0.2), shoulders=((-2.4, 0.3), (-2.4, -0.3)), elbows=(-0.3, -0.3))
        d.pose(fh + 4, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3))
        d.place((xd, y - 0.7, 0.25), math.pi, 1)
        d.place((xd, y - 0.7, 0), math.pi, fh + 2)
        d.expresion(1, "grito")
        d.expresion(fh + 6, "sorpresa")
        d.cabeza(1, 0.5 * s, -0.4)
        d.cabeza(fh + 4, 0.3 * s, 0.0)
        d.cabeza(fs + 4, 0.4 * s, -0.1)
        d.cabeza(f1 + 3, 0.4 * s, 0.0)
        d.cabeza(f1 + 9 + 2 * i, 0.85 * s, 0.0)                     # se miran entre ellos
        d.expresion(f1 + 8, "neutral")
        d.pose(f1 + 9, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3))
        d.pose(f1 + 15 + 2 * i, shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4))
    fn = F(t["contesta"])
    c.cabeza(fn, 0.0, -0.12)
    c.expresion(fn + 2, "sorpresa")
    c.cabeza(fn + 6, 0.5, 0.0)
    c.cabeza(fn + 13, -0.5, 0.0)
    g = rodadora()
    f0 = F(t["nadie"]) - 2
    for f in range(f0, n + 4, 2):
        u = (f - f0) / 24
        key(g, f, location=(2.3 - 2.9 * u, y + 1.25, 0.32 + 0.22 * abs(math.sin(u * 5.5))), rotation_euler=(0, -2.9 * u / 0.32, 0.2))
    key(g, 1, location=(6.0, y + 1.25, 0.32))
    polvo((x, y + 0.1, 0), f1, 10, 0.9, 5)
    campo(brazos=0.0)
    _planos(sc, [(28, [(1, (0.2, -1.1, 2.0), (0.0, Y, 2.05)), (fh, (0.15, -1.2, 2.0), (0.0, Y, 2.0)), (fs, (0.0, -1.3, 1.5), (0.0, Y, 1.45)), (f1, (0.0, -1.2, 1.4), (0.0, Y, 1.35)), (n, (0.0, -0.9, 1.4), (0.0, Y, 1.25))])])
    temblor(sc.camera, f1, 7, 0.04)


def radiocasete():
    g = pivot("radio", (0, 0, 0))
    ca, pl, ne = _mat("radio_c", (46, 48, 58), 0.4, 0.5), _mat("radio_p", (200, 206, 216), 0.3, 0.6), _mat("radio_n", (22, 22, 26), 0.6, 0.2)
    cube("radio_caja", (0, 0, 0.21), (0.44, 0.11, 0.21), ca, g, bevel=0.03)
    for s in (-1, 1):
        _cilindro(f"radio_a{s}", (0.28 * s, 0.1, 0.19), (0.28 * s, 0.125, 0.19), 0.14, pl, g, verts=36)
        _cilindro(f"radio_b{s}", (0.28 * s, 0.1, 0.19), (0.28 * s, 0.135, 0.19), 0.115, ne, g, verts=36)
        _cilindro(f"radio_d{s}", (0.28 * s, 0.1, 0.19), (0.28 * s, 0.15, 0.19), 0.04, pl, g, verts=24)
        cube(f"radio_as{s}", (0.34 * s, 0, 0.49), (0.018, 0.02, 0.08), pl, g, bevel=0.006)
    cube("radio_asa", (0, 0, 0.57), (0.36, 0.022, 0.02), pl, g, bevel=0.008)
    cube("radio_cinta", (0, 0.112, 0.17), (0.1, 0.008, 0.07), _mat("cinta", (250, 214, 90), 0.4, 0.3), g, bevel=0.008)
    for i in range(4):
        cube(f"radio_bt{i}", (-0.09 + 0.06 * i, 0.112, 0.33), (0.02, 0.012, 0.016), _mat(f"boton{i}", ((230, 60, 60), (90, 200, 120), (90, 150, 240), (250, 210, 80))[i], 0.4, 0.3), g, bevel=0.004)
    return g


def nota(nombre, col):
    g = pivot(nombre, (0, 0, 0))
    m = _mat(nombre + "_m", col, 0.35, 0.4)
    for s in (0, 1):
        o = sphere(f"{nombre}_c{s}", (-0.13 * s, 0, 0), (0.055, 0.03, 0.042), m, g, seg=18, rings=12)
        o.rotation_euler = (0, 0.4, 0)
        cube(f"{nombre}_p{s}", (-0.13 * s - 0.045, 0, 0.13), (0.009, 0.012, 0.13), m, g)
    cube(nombre + "_b", (-0.11, 0, 0.255), (0.075, 0.014, 0.022), m, g)
    return g


def s_cierre(sc, dur):
    """Se ha adaptado: bigote, melena y camiseta gigante. Bailan los tres junto al radiocasete."""
    t = T["cierre"]
    n = F(dur)
    c = cristiano(noventero=True)
    ds = [(c, 0.0, Y + 0.35), (defensa(0), 0.98, Y - 0.35), (defensa(2), -0.98, Y - 0.35)]
    fm = F(t["antes"])
    for j, (p, x, y) in enumerate(ds):
        p.expresion(1, "feliz")
        for i, f in enumerate(range(1, n + 10, 7)):                 # pasito a los lados
            s = (-1) ** i
            p.place((x + 0.1 * s, y, 0), math.pi + 0.12 * s, f)
            p.pose(f, hips=(-0.15 - 0.1 * s, -0.15 + 0.1 * s), knees=(0.35 + 0.15 * s, 0.35 - 0.15 * s), shoulders=((-0.9 - 0.45 * s, 0.35), (-0.9 + 0.45 * s, -0.35)), elbows=(-1.3, -1.3), pelvis_z=-0.05)
            p.pose(f + 3, hips=(-0.05, -0.05), knees=(0.1, 0.1), shoulders=((-0.9, 0.35), (-0.9, -0.35)), elbows=(-1.3, -1.3), pelvis_z=0.0)
            p.cabeza(f, 0.2 * s, 0.0, 0.12 * s)
    c.cabeza(fm, 0.0, 0.0)
    c.expresion(fm + 4, "picaro")
    g = radiocasete()
    g.location = (0.62, Y + 1.25, 0)
    g.rotation_euler = (0, 0, 0.15)
    for i, f in enumerate(range(1, n + 10, 7)):
        key(g, f, scale=(1.25, 1.25, 1.25))
        key(g, f + 2, scale=(1.3, 1.3, 1.17))
    for k in range(5):
        q = nota(f"nota{k}", ((255, 214, 70), (120, 220, 255), (255, 130, 170))[k % 3])
        f0 = 2 + 13 * k
        a = Vector((0.62, Y + 1.2, 0.8))
        key(q, 1, scale=(0.001,) * 3)
        for u, s in ((0.0, 0.001), (0.2, 1.1), (0.8, 1.1), (1.0, 0.001)):
            key(q, f0 + round(30 * u), location=a + Vector((0.35 * u + 0.12 * math.sin(6 * u + k), 0, 1.7 * u)), scale=(s,) * 3, rotation_euler=(0, 0.3 * math.sin(5 * u + k), 0))
    campo(brazos=0.4, botes=((0.0, 99, 0.12),))
    _planos(sc, [(28, [(1, (0.0, -0.9, 1.55), (0.0, Y, 1.4)), (n, (0.0, -1.3, 1.55), (0.0, Y, 1.5))])])


ESCENAS = {"gancho": s_gancho, "patada": s_patada, "var": s_var, "portero": s_portero, "gol": s_gol, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("1990", "amarillo", T["gancho"]["mil"], None)],
    "patada": [("¿ROJA?", "rojo", T["patada"]["roja"], T["patada"]["faltan"] - 0.05), ("DESDE 1998", "blanco", T["patada"]["ocho"], None)],
    "var": [("¡VAR!", "blanco", T["var"]["var"], T["var"]["faltan"] - 0.05), ("DESDE 2018", "blanco", T["var"]["veintiocho"], None)],
    "portero": [("LEGAL HASTA 1992", "blanco", T["portero"]["legal"], None)],
    "gol": [("¡SIUUU!", "rojo", T["gol"]["siu"], T["gol"]["nadie"] - 0.05), ("…", "blanco", T["gol"]["nadie"], None)],
    "cierre": [("MÁNDASELO", "amarillo", T["cierre"]["mandaselo"], None)],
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
