"""«¿Y si Cristiano fuera argentino?»: comedia con Messi en la misma selección.

Escenas: gancho (gira y sale de albiceleste), asado (llega con ensalada), penalti (lo tiran a la vez), goles (126 + 146 = 272),
copa (Messi le pasa la Copa del Mundo) y cierre (la camiseta cambia de una a otra; acaba roja, como el gancho).

Datos: 126 goles de Messi con Argentina y 146 de Cristiano con Portugal al retirarse de sus selecciones (2026).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_argentino SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_argentino --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/177_cristiano_argentino.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(cristiano=0.33, fuera=0.69, argentino=0.87),
    "asado": dict(asado=0.71, cristiano=1.21, ensalada=2.29),
    "penalti": dict(penalti=0.23, tiran=0.59, vez=1.43),
    "goles": dict(dos=0.43, doscientos=0.77, goles=1.65),
    "copa": dict(fin=0.87, campeon=1.29, mundo=1.77),
    "cierre": dict(argentino=0.15, portugues=0.63, elige=1.25),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, limb, mat, pivot, sphere, srgb
    from .escenario import balon, cesped, cielo
    from .famosos import CR7, rayas, tupe_cr
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import llanto, visible
    from .video_dieces import _dorsal, campo, messi
    from .video_iberia import _mat, de_pie, numero, oro_m
    from .video_madrid import porteria
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, temblor
    from . import fx as efectos
    from .video_penalti import FPS, F, chute, chute_d
    from .video_temblor import _alto, _cilindro, jarras

OUT = "/tmp"
Y = -6.0
R_BAL = 0.17
CELESTE, BLANCO = (120, 185, 235), (245, 245, 250)


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes
def cr7_arg(n="cr7"):
    p = Personaje(n, kit=BLANCO, num="7", pelo="rapado", pelo_col=(38, 26, 18), piel=(222, 168, 128), ojos=(70, 45, 25), pantalon=(22, 22, 30),
                  medias=BLANCO, ribete=CELESTE).build()
    rayas(p, BLANCO, CELESTE, n=15)
    tupe_cr(p, (38, 26, 18))
    return _alto(_dorsal(p), 1.87)


def nuevos(crear):
    """Ejecuta `crear` y devuelve (resultado, objetos creados)."""
    antes = {o.name for o in bpy.data.objects}
    r = crear()
    return r, [o for o in bpy.data.objects if o.name not in antes]


class Doble:
    """Cristiano con las dos camisetas en el mismo sitio: los movimientos van a los dos y solo se ve uno."""

    def __init__(self):
        self.rojo, self.o_rojo = nuevos(lambda: _alto(CR7("cr7p"), 1.87))
        self.celeste, self.o_celeste = nuevos(lambda: cr7_arg("cr7a"))
        self.n = "cr7"

    def __getattr__(self, nombre):
        a, b = getattr(self.rojo, nombre), getattr(self.celeste, nombre)
        if not callable(a):
            return a

        def los_dos(*x, **k):
            a(*x, **k)
            return b(*x, **k)
        return los_dos

    def camisetas(self, cambios):
        """[(fotograma, "rojo" | "celeste")], desde el fotograma 1."""
        for f, cual in cambios:
            for objs, nom in ((self.o_rojo, "rojo"), (self.o_celeste, "celeste")):
                for o in objs:
                    if o.type == "EMPTY":
                        continue
                    o.hide_render = nom != cual
                    o.keyframe_insert("hide_render", frame=f)


def pelota(claves, nombre="pelota"):
    b = balon((0, 0, 0), R_BAL)
    b.name = nombre
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.4, 0, f * 0.15))
    return b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """De rojo; gira como una peonza y sale de albiceleste. Messi entra saltando."""
    t = T["gancho"]
    fg, fa = F(t["fuera"]) - 2, F(t["argentino"])
    c = Doble()
    c.camisetas([(1, "rojo"), (fg + 5, "celeste")])
    y2 = math.pi * 5                                      # dos vueltas
    c.place((0, Y, 0), math.pi, 1)
    c.reposo(1)
    jarras(c.rojo, 1)
    jarras(c.celeste, 1)
    jarras(c.rojo, fg - 6)
    jarras(c.celeste, fg - 6)
    c.expresion(1, "picaro")
    c.cabeza(1, 0.0, 0.0)
    c.place((0, Y, 0), math.pi, fg - 2)
    c.pose(fg - 1, hips=(-0.4, -0.4), knees=(0.8, 0.8), shoulders=((0.1, 0.1), (0.1, -0.1)), elbows=(-0.5, -0.5), lean=0.15, pelvis_z=-0.07)
    c.place((0, Y, 0.35), (math.pi + y2) / 2, fg + 5)
    c.pose(fg + 5, shoulders=((0.0, 1.4), (0.0, -1.4)), elbows=(-0.1, -0.1))
    c.place((0.0, Y, 0), y2, fg + 11)
    c.pose(fg + 12, hips=(-0.1, -0.1), knees=(0.15, 0.15), shoulders=((0.3, 0.75), (0.3, -0.75)), elbows=(-0.05, -0.05), lean=-0.08)
    c.expresion(fg + 9, "grito")
    c.place((-0.42, Y, 0), y2, fa + 14)
    c.pose(F(dur) + 2, shoulders=((-0.2, 1.9), (0.3, -0.75)), elbows=(-0.1, -0.05))
    c.expresion(fa + 14, "feliz")
    c.cabeza(fg + 11, 0.0, 0.0)
    c.cabeza(fa + 12, -0.35, 0.15)
    m = messi()
    m.expresion(1, "feliz")
    m.correr(1, fa + 6, (3.6, Y - 0.1, 0), (1.18, Y - 0.05, 0), math.pi / 2 + 0.35, pasos_s=3.2)
    for i, f in enumerate(range(fa + 8, F(dur) + 8, 5)):
        m.place((0.64, Y, 0.38 if i % 2 == 0 else 0.0), math.pi, f + 2)
        m.pose(f + 2, hips=(-0.2, -0.2), knees=(0.5, 0.5), shoulders=((-0.2, 2.4), (-0.2, -2.4)), elbows=(-0.2, -0.2))
    m.expresion(fa + 6, "grito")
    m.cabeza(fa + 10, 0.2, 0.0)
    campo(botes=[(t["argentino"], 99, 0.35)])
    confeti_desde((0, Y, 0), 2.0, 4.2, 50, fa, F(dur) + 24, 781)
    cm = _planos(sc, [(28, [(1, (0.25, -2.7, 1.35), (0.0, Y, 1.5)), (F(dur), (-0.1, -2.4, 1.35), (0.0, Y, 1.5))])])
    temblor(cm, fg + 11, 5, 0.035, 11)


def patio():
    """Jardín con valla y árboles."""
    cielo(sol_elev=32)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    cesped()
    ma = _mat("valla", (222, 176, 120), 0.7, 0.0)
    for i in range(26):
        cube(f"tabla{i}", (-6.5 + 0.52 * i, Y - 3.4, 0.85), (0.22, 0.03, 0.85 + 0.03 * (i % 2)), ma, bevel=0.02)
    for z in (0.5, 1.25):
        cube(f"liston{z}", (0, Y - 3.35, z), (7, 0.03, 0.06), ma)
    rng = random.Random(2)
    for i, x in enumerate((-4.6, -1.9, 1.2, 3.9)):
        _cilindro(f"tronco{i}", (x, Y - 5.5, 0), (x, Y - 5.5, 2.4), 0.2, _mat("tronco", (120, 82, 50), 0.8, 0.0))
        for k in range(5):
            sphere(f"copa{i}{k}", (x + rng.uniform(-0.7, 0.7), Y - 5.5 + rng.uniform(-0.4, 0.4), 3.0 + rng.uniform(-0.3, 0.8)), (rng.uniform(0.7, 1.0),) * 3,
                   _mat(f"hojas{k % 2}", ((70, 160, 84), (92, 180, 96))[k % 2], 0.8, 0.0))


def humo(x, y, z, f0, f1, n=9):
    """Bocanadas blancas translúcidas que suben."""
    m = _mat("humo_m", (245, 245, 248), 1.0, 0.0)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Alpha"].default_value = 0.22
    rng = random.Random(9)
    for i in range(n):
        o = sphere(f"humo{i}", (0, 0, -9), (0.1,) * 3, m, seg=16, rings=10)
        per, fase = 34, i * 34 / n
        dx = rng.uniform(-0.25, 0.25)
        for f in range(f0, f1 + 1, 2):
            u = ((f + fase) % per) / per
            s = 0.05 + 0.13 * u if u < 0.8 else 0.154 * (1 - u) / 0.2 + 1e-3
            key(o, f, location=Vector((x + dx * 0.3 + 0.35 * u + 0.05 * math.sin(6 * u + i), y, z + 1.5 * u)), scale=(s,) * 3)


def s_asado(sc, dur):
    """Messi da la vuelta a la carne; Cristiano llega con una ensalada enorme. Messi mira a cámara."""
    t = T["asado"]
    fc, fe = F(t["cristiano"]), F(t["ensalada"])
    m, c = messi(), cr7_arg()
    xg = 0.72                                             # parrilla delante de Messi
    lad = _mat("ladrillo", (190, 92, 66), 0.85, 0.0)
    for s in (-1, 1):
        cube(f"muro{s}", (xg + 0.5 * s, Y + 0.72, 0.36), (0.07, 0.3, 0.36), lad, bevel=0.01)
    cube("muro_f", (xg, Y + 0.46, 0.36), (0.55, 0.05, 0.36), lad, bevel=0.01)
    cube("brasero", (xg, Y + 0.72, 0.36), (0.44, 0.26, 0.03), _mat("chapa_n", (40, 40, 46), 0.6, 0.2))
    bra = mat("brasa", srgb(255, 90, 30), 0.8, emit=2.2)
    rng = random.Random(3)
    for i in range(16):
        sphere(f"brasa{i}", (xg + rng.uniform(-0.38, 0.38), Y + 0.72 + rng.uniform(-0.2, 0.2), 0.42), (0.06, 0.06, 0.045), bra if i % 3 else _mat("carbon", (30, 28, 30), 0.9, 0.0),
               seg=12, rings=8)
    ac = _mat("acero_p", (190, 196, 206), 0.3, 0.5)
    for i in range(11):
        limb(f"barra{i}", (xg - 0.48 + 0.096 * i, Y + 0.44, 0.75), (xg - 0.48 + 0.096 * i, Y + 1.02, 0.75), 0.012, ac, None, verts=10)
    car, gra = _mat("carne", (134, 62, 44), 0.5, 0.3), _mat("grasa", (246, 224, 196), 0.5, 0.2)
    for i, (dx, dy) in enumerate(((-0.27, 0.62), (0.02, 0.86))):
        sphere(f"chuleta{i}", (xg + dx, Y + dy, 0.8), (0.17, 0.12, 0.04), car, seg=20, rings=12)
        sphere(f"grasa{i}", (xg + dx + 0.02, Y + dy - 0.02, 0.795), (0.185, 0.13, 0.03), gra, seg=20, rings=12)
    for i in range(3):
        limb(f"chorizo{i}", (xg + 0.18 + 0.1 * i, Y + 0.56, 0.8), (xg + 0.2 + 0.1 * i, Y + 0.78, 0.8), 0.042, _mat("chorizo", (190, 60, 40), 0.4, 0.4), None)
    filete = sphere("filete", (0, 0, 0), (0.17, 0.12, 0.04), car, seg=20, rings=12)      # el que da la vuelta en el aire
    f1 = F(t["asado"])
    q0 = Vector((xg - 0.02, Y + 0.6, 0.81))
    for f, h, a in ((1, 0, 0), (f1 - 5, 0, 0), (f1 + 1, 0.6, math.pi * 0.9), (f1 + 7, 0, math.pi * 2), (F(dur) + 3, 0, math.pi * 2)):
        key(filete, f, location=q0 + Vector((0, 0, h)), rotation_euler=(a, 0, 0))
    from . import decorado, fondos
    if fondos.activo():                                   # llamas de verdad entre las brasas y humo que se deshace
        from .video_elementos import llamas
        llamas("fuego_p", None, [((xg - 0.36 + 0.103 * i, Y + 0.80 + 0.07 * (-1) ** i, 0.42), 0.20 + 0.05 * ((i * 5) % 4)) for i in range(8)], F(dur), semilla=5)
        decorado.vapor("humo_p", (xg + 0.66, Y + 0.45, 0.95), 9, (236, 238, 244), 2.3, 0.14, 0.27, 0.32, 2.6, 4)
    else:
        humo(xg + 0.42, Y + 0.5, 0.85, 1, F(dur) + 4)
    pal = pivot("paleta", (0, 0, 0))
    limb("paleta_m", (0, 0, 0.05), (0, 0, -0.3), 0.016, ac, pal, verts=10)
    cube("paleta_h", (0, 0, -0.38), (0.07, 0.008, 0.08), ac, pal, bevel=0.005)
    pal.parent = m.el["L"]
    pal.location, pal.rotation_euler = (-0.03, -0.05, -0.32), (-0.55, 0, 0)
    de_pie(m, (xg, Y, 0), math.pi)
    m.expresion(1, "feliz")
    m.pose(1, shoulders=((-0.65, 0.05), (-0.35, -0.5)), elbows=(-0.6, -1.5))
    m.cabeza(1, 0.0, 0.3)
    m.pose(f1 - 5, shoulders=((-0.6, 0.05), (-0.35, -0.5)), elbows=(-0.4, -1.5))
    m.pose(f1 - 1, shoulders=((-1.1, 0.05), (-0.35, -0.5)), elbows=(-1.0, -1.5))
    m.pose(f1 + 8, shoulders=((-0.65, 0.05), (-0.35, -0.5)), elbows=(-0.6, -1.5))
    m.cabeza(f1 + 1, 0.0, -0.05)
    m.cabeza(f1 + 7, 0.0, 0.3)
    m.cabeza(fc + 2, 0.0, 0.2)
    m.cabeza(fc + 10, 0.75, 0.0)
    m.cabeza(fe + 4, 0.75, 0.25)
    m.expresion(fe + 1, "sorpresa")
    m.pose(fe + 2, shoulders=((-0.5, 0.05), (-0.35, -0.5)), elbows=(-0.5, -1.5))
    m.cabeza(fe + 13, 0.75, 0.25)
    m.cabeza(fe + 18, 0.0, 0.0)                           # mira a cámara
    m.expresion(fe + 16, "enfadado")
    # Cristiano y su ensalada
    fl = fe - 8
    c.correr(1, fl, (-3.6, Y + 0.2, 0), (-0.62, Y + 0.1, 0), math.pi / 2 * 1.35, pasos_s=2.2, amp=0.6)
    c.place((-0.62, Y + 0.1, 0), math.pi, F(dur) + 3)
    c.expresion(1, "feliz")
    for f in range(1, F(dur) + 4, 3):
        for i, nm in enumerate(("L", "R")):
            key(c.sh[nm], f, rotation_euler=(-0.95 - (0.35 if f > fe else 0), -0.02 if i == 0 else 0.02, 0))
            key(c.el[nm], f, rotation_euler=(-0.6, 0, 0))
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(fl, 0.0, 0.0)
    c.cabeza(fe + 2, -0.3, 0.05)
    c.expresion(fe, "grito")
    c.expresion(fe + 12, "picaro")
    ens = pivot("ensalada", (0, 0, 0))
    bol = sphere("bol", (0, 0, 0), (0.36, 0.36, 0.26), _mat("bol_m", (250, 250, 252), 0.3, 0.5), ens, seg=32, rings=20)
    bm = bol.data
    for v in bm.vertices:                                 # media esfera
        v.co.z = min(v.co.z, 0.12)
    for i in range(26):
        a, r = rng.uniform(0, 2 * math.pi), 0.29 * math.sqrt(rng.random())
        o = sphere(f"hoja{i}", (r * math.cos(a), r * math.sin(a), 0.08 + 0.2 * (1 - (r / 0.3) ** 2) + rng.uniform(-0.02, 0.03)), (0.11, 0.09, 0.025),
                   _mat(f"lechuga{i % 3}", ((96, 190, 70), (130, 214, 90), (60, 150, 56))[i % 3], 0.5, 0.2), ens, seg=14, rings=8)
        o.rotation_euler = (rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), a)
    for i in range(6):
        a = 1.05 * i
        sphere(f"tomate{i}", (0.2 * math.cos(a), 0.2 * math.sin(a), 0.24), (0.06,) * 3, _mat("tomate", (226, 44, 36), 0.25, 0.7), ens, seg=16, rings=10)
    ens.parent = c.torso
    for f, z in ((1, 0.98), (fe, 0.98), (fe + 3, 1.16), (fe + 6, 1.12)):
        key(ens, f, location=Vector((0, -0.52, z - 0.62)))
    patio()
    cm = _planos(sc, [(28, [(1, (0.5, -2.3, 2.35), (0.45, Y, 1.3)), (fc - 4, (0.4, -2.3, 2.35), (0.4, Y, 1.3)), (fe - 4, (0.05, -1.9, 2.2), (0.0, Y, 1.3)),
                            (F(dur), (0.0, -2.1, 2.2), (0.02, Y, 1.3))])])
    temblor(cm, fe, 4, 0.02, 21)


def s_penalti(sc, dur):
    """De frente: corren y chutan a la vez. Corte: el balón se lleva al portero y a la red."""
    t = T["penalti"]
    fv = F(t["vez"])
    fc = fv + 5                                           # corte a la portería
    (m, c), o1 = nuevos(lambda: (messi(), cr7_arg()))
    for p, s in ((m, 1), (c, -1)):
        x = 0.41 * s                                      # cada uno con la pierna de dentro: las dos botas llegan al balón
        p.expresion(1, "enfadado")
        p.correr(1, fv - 5, (0.95 * s, Y - 2.6, 0), (x, Y - 0.15, 0), math.pi, pasos_s=3.4)
        (chute if s > 0 else chute_d)(p, fv - 3, (x, Y, 0), math.pi + 0.12 * s)
        p.pose(fv + 4, hips=(0.0, -1.25) if s > 0 else (-1.25, 0.0), knees=(0.1, 0.25) if s > 0 else (0.25, 0.1), lean=-0.16)   # la pierna acaba antes del corte
        p.cabeza(1, 0.3 * s, 0.0)
        p.cabeza(max(2, fv - 12), 0.45 * s, 0.05)
        p.cabeza(fv - 4, 0.15 * s, 0.35)
        p.expresion(fv - 1, "grito")
    b0 = Vector((0, Y + 0.52, R_BAL))
    _, ob = nuevos(lambda: pelota([(1, b0), (fv, b0), (fv + 4, (0.05, -1.6, 1.5))], "bola_a"))      # justo antes del corte: si no, no se mueve
    ob[0]["a_mano"] = True
    for o in o1 + ob:
        if o.type != "EMPTY":
            visible(o, 1, fc)
    # segundo plano
    yg = Y - 2.2
    _, og = nuevos(lambda: porteria(yg))
    g, ogk = nuevos(lambda: _alto(Personaje("gk", kit=(255, 130, 20), num="1", pelo="raya", pelo_col=(50, 34, 22), piel=(232, 188, 152), ojos=(60, 42, 26),
                                            pantalon=(30, 30, 36), medias=(255, 130, 20), guantes=True).build(), 1.88))
    fg = fc + 5                                           # le da en la barriga
    _, ob2 = nuevos(lambda: pelota([(fc - 1, (0.3, -2.0, 0.9)), (fg, (0.0, yg + 0.85, 1.05)), (fg + 8, (0.0, yg - 1.0, 1.25)), (F(dur) + 6, (0.0, yg - 3.4, 1.9))], "bola_b"))
    fue = mat("estela", srgb(255, 150, 40), 0.6)
    if not fue.get("detalle"):
        efectos.llama(fue, 1)
    for i in range(7):                                    # estela de fuego
        o = sphere(f"estela{i}", (0, 0, 0), (0.001,) * 3, fue, seg=14, rings=8)
        ob2.append(o)
        for f in range(fc - 1, fg + 5):
            u = max(0.0, (f - (fc - 1) - 0.55 * i) / (fg - fc + 1))
            q = Vector((0.3, -2.0, 0.9)).lerp(Vector((0.0, yg + 0.85, 1.05)), min(1, u))
            s = (0.16 - 0.018 * i) * (1 if f < fg + 1 else max(0.01, 1 - (f - fg) / 4))
            key(o, f, location=q + Vector((0, 0.12 + 0.1 * i, 0.02 * i)), scale=(s,) * 3)
    for o in og + ogk + ob2:
        if o.type != "EMPTY":
            visible(o, fc)
    g.expresion(1, "sorpresa")
    g.place((0, yg + 0.4, 0), math.pi, 1)
    g.pose(1, hips=(-0.3, -0.3), knees=(0.55, 0.55), shoulders=((-0.35, 1.25), (-0.35, -1.25)), elbows=(-0.55, -0.55), lean=0.18, pelvis_z=-0.09)
    g.place((0, yg + 0.4, 0), math.pi, fg - 1)
    g.pose(fg - 1, hips=(-0.3, -0.3), knees=(0.55, 0.55), shoulders=((-0.35, 1.25), (-0.35, -1.25)), elbows=(-0.55, -0.55), lean=0.18, pelvis_z=-0.09)
    g.expresion(fg, "grito")
    g.place((0, yg - 1.25, 0.3), math.pi, fg + 8)         # doblado sobre el balón, hacia atrás
    g.pose(fg + 4, hips=(-1.3, -1.3), knees=(0.25, 0.25), shoulders=((-1.3, 0.2), (-1.3, -0.2)), elbows=(-0.1, -0.1), lean=0.45)
    g.place((0, yg - 3.7, 0.95), math.pi, F(dur) + 6)
    # la red se va con él
    red = bpy.data.objects["red_fondo"]
    q = red.location.copy()
    for f, d in ((1, 0), (fg + 3, 0), (fg + 8, -0.45), (F(dur) + 6, -2.9)):
        key(red, f, location=q + Vector((0, d, 0)))
    campo(botes=[(t["vez"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.2, -2.6, 1.3), (0.0, Y, 1.4)), (fc - 1, (0.0, -2.2, 1.2), (0.0, Y, 1.35))]),
                      (28, [(fc, (0.3, -3.6, 1.4), (0.0, yg, 1.4)), (F(dur), (0.1, -4.0, 1.5), (0.0, yg, 1.45))])])
    temblor(cm, fv, 5, 0.05, 31)
    temblor(cm, fg, 8, 0.05, 32)


def s_goles(sc, dur):
    """126 sobre Messi y 146 sobre Cristiano; chocan los dorsales y los números: 272."""
    t = T["goles"]
    fd = F(t["doscientos"])
    m, c = messi(), cr7_arg()
    az, bl = _mat("num_c", (150, 206, 250), 0.35, 0.5), _mat("num_c2", (252, 252, 255), 0.35, 0.5)
    for p, s, v, mt, h in ((m, 1, "126", az, 2.78), (c, -1, "146", bl, 2.95)):
        x = 0.72 * s
        de_pie(p, (x, Y, 0), math.pi)
        p.expresion(1, "picaro")
        jarras(p, 1)
        jarras(p, fd - 9)
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(fd - 8, 0.6 * s, -0.1)
        p.pose(fd - 5, hips=(-0.6, -0.6), knees=(1.1, 1.1), shoulders=((0.6, 0.35), (0.6, -0.35)), elbows=(-0.5, -0.5), lean=0.25, pelvis_z=-0.14)
        p.place((x, Y, 0), math.pi, fd - 5)
        p.place((0.55 * s, Y, 0.5), math.pi, fd)          # chocan en el aire, hombro con hombro
        p.pose(fd, hips=(-0.2, -0.2), knees=(0.8, 0.8), shoulders=((-0.2, 2.2), (-0.2, -2.2)), elbows=(-0.2, -0.2))
        p.expresion(fd, "grito")
        p.place((0.66 * s, Y, 0), math.pi, fd + 7)
        p.reposo(fd + 8)
        p.cabeza(fd + 6, 0.0, 0.0)
        for i, f in enumerate(range(fd + 14, F(dur) + 8, 5)):
            p.place((0.6 * s, Y, 0.22 if i % 2 == 0 else 0.0), math.pi, f)
            p.pose(f, shoulders=((-0.2, 2.3), (-0.2, -2.3)), elbows=(-0.2, -0.2))
        p.expresion(fd + 10, "feliz")
        n = numero(f"n{v}", v, (x, Y - 0.1, h), 0.5, mt)
        aparecer(n, 4 if s > 0 else 9)
        for f, q in ((1, (x, h)), (fd - 5, (x, h)), (fd, (0.12 * s, 3.2))):
            key(n, f, location=Vector((q[0], Y - 0.1, q[1])))
        visible(n, 1, fd + 1)
    n = numero("n272", "272", (0, Y - 0.1, 3.2), 0.95, oro_m())
    aparecer(n, fd + 1)
    campo(botes=[(t["doscientos"], 99, 0.35)])
    confeti_desde((0, Y, 0), 2.0, 4.4, 60, fd, F(dur) + 24, 791)
    cm = _planos(sc, [(28, [(1, (0.25, -2.2, 1.5), (0.0, Y, 1.85)), (F(dur), (-0.1, -1.8, 1.5), (0.0, Y, 1.9))])])
    temblor(cm, fd, 8, 0.05, 41)


def s_copa(sc, dur):
    """Messi se la pasa; Cristiano la besa, llora y la levanta."""
    t = T["copa"]
    ff, fk = F(t["fin"]), F(t["campeon"])
    m, c = messi(), cr7_arg()
    xm, xc = 0.74, -0.34
    de_pie(m, (xm, Y, 0), math.pi + 0.35)
    de_pie(c, (xc, Y, 0), math.pi - 0.3)
    m.expresion(1, "feliz")
    m.cabeza(1, 0.2, 0.05)
    da = dict(shoulders=((-0.95, -0.1), (-0.95, 0.3)), elbows=(-0.6, -0.4))
    m.pose(1, **da)
    m.pose(ff - 6, **da)
    m.pose(ff + 1, shoulders=((-1.15, -0.3), (-1.2, 0.45)), elbows=(-0.3, -0.15))
    m.pose(ff + 8, shoulders=((0.05, 0.12), (-0.3, -0.2)), elbows=(-0.2, -0.6))
    for i, f in enumerate(range(fk + 4, F(dur) + 6, 4)):  # aplaude
        g = 0.12 if i % 2 else -0.22
        m.pose(f, shoulders=((-0.75, -0.05 + g), (-0.75, 0.05 - g)), elbows=(-0.9, -0.9))
    c.expresion(1, "sorpresa")
    c.cabeza(1, -0.35, 0.15)
    c.pose(1, shoulders=((-0.3, 0.3), (-0.3, -0.3)), elbows=(-1.3, -1.3))
    toma = dict(shoulders=((-1.1, -0.05), (-1.1, 0.05)), elbows=(-0.65, -0.65))
    c.pose(ff - 5, shoulders=((-1.0, 0.2), (-1.0, -0.2)), elbows=(-0.4, -0.4))
    c.pose(ff + 1, **toma)
    c.pose(ff + 6, **toma)
    c.expresion(ff + 6, "triste")
    beso = dict(shoulders=((-1.35, -0.05), (-1.35, 0.05)), elbows=(-0.95, -0.95))
    c.pose(fk - 4, **beso)
    c.cabeza(ff + 6, 0.0, 0.1)
    c.cabeza(fk - 4, 0.0, 0.22)
    c.cabeza(fk + 4, 0.0, 0.22)
    fa = F(t["mundo"])
    c.pose(fk + 5, **beso)
    c.pose(fa, shoulders=((-0.2, 0.9), (-0.1, -2.5)), elbows=(-0.4, -0.05))
    c.pose(F(dur) + 3, shoulders=((-0.2, 1.1), (-0.1, -2.6)), elbows=(-0.4, -0.05))
    c.cabeza(fa, 0.0, -0.12)
    c.expresion(fa - 1, "grito")
    llanto(c, ff + 8, F(dur) + 4)
    copa = copa_mundo("copa", (0, 0, 0), 1.0)
    dm = Vector((xm - 0.16, Y + 0.62, 0.88))
    dc = Vector((xc + 0.17, Y + 0.6, 0.98))
    for f, q in ((1, dm), (ff - 6, dm), (ff + 1, dc + Vector((0.1, 0, 0))), (ff + 6, dc), (fk - 4, dc + Vector((0, -0.02, 0.22))), (fk + 5, dc + Vector((0, -0.02, 0.22))),
                 (fa, Vector((xc - 0.68, Y + 0.08, 1.86))), (F(dur) + 3, Vector((xc - 0.64, Y + 0.08, 1.92)))):
        key(copa, f, location=q)
    campo(botes=[(t["campeon"], 99, 0.35)])
    confeti_desde((0, Y, 0), 2.2, 4.4, 80, fk - 4, F(dur) + 24, 801)
    _planos(sc, [(28, [(1, (0.25, -2.7, 1.45), (0.12, Y, 1.4)), (fk, (0.0, -2.7, 1.45), (0.05, Y, 1.5)), (F(dur), (-0.2, -2.1, 1.5), (-0.24, Y, 1.65))])])


def s_cierre(sc, dur):
    """La camiseta cambia con cada palabra; acaba rojo y en jarras, como empieza el gancho."""
    t = T["cierre"]
    fp, fe = F(t["portugues"]), F(t["elige"])
    c = Doble()
    fin = F(dur) - 4
    cambios = [(1, "celeste"), (fp, "rojo"), (fe + 4, "celeste"), (max(fe + 12, fin - 2) if fe + 26 > fin else fe + 12, "rojo")]
    if fe + 26 <= fin:
        cambios += [(fe + 19, "celeste"), (fin - 2, "rojo")]
    c.camisetas(cambios)
    c.place((0, Y, 0), math.pi, 1)
    c.expresion(1, "feliz")
    c.cabeza(1, 0.0, 0.0)
    c.pose(1, shoulders=((0.05, 0.12), (-0.55, 0.45)), elbows=(-0.2, -1.75))          # se agarra la camiseta
    c.pose(fp - 5, shoulders=((0.05, 0.12), (-0.55, 0.45)), elbows=(-0.2, -1.75))
    c.pose(fp + 1, shoulders=((-0.55, -0.45), (0.05, -0.12)), elbows=(-1.75, -0.2))
    c.pose(fe - 5, shoulders=((-0.55, -0.45), (0.05, -0.12)), elbows=(-1.75, -0.2))
    for f, _ in cambios[1:]:     # botecito en cada cambio
        c.place((0, Y, 0), math.pi, f - 3)
        c.place((0, Y, 0.14), math.pi, f)
        c.place((0, Y, 0), math.pi, f + 3)
    c.pose(fe + 1, shoulders=((-0.35, 0.55), (-0.35, -0.55)), elbows=(-1.35, -1.35))      # «¿cuál?»
    c.pose(fin - 10, shoulders=((-0.35, 0.55), (-0.35, -0.55)), elbows=(-1.35, -1.35))
    c.cabeza(fe - 6, 0.0, 0.25)
    c.cabeza(fe + 1, 0.0, 0.0, roll=0.16)
    c.cabeza(fin - 10, 0.0, 0.0, roll=-0.16)
    c.cabeza(fin, 0.0, 0.0)
    c.expresion(fe, "sorpresa")
    c.expresion(fin - 4, "picaro")
    jarras(c.rojo, fin)
    jarras(c.celeste, fin)
    jarras(c.rojo, F(dur) + 3)
    jarras(c.celeste, F(dur) + 3)
    campo(brazos=0.4)
    _planos(sc, [(28, [(1, (-0.15, -2.4, 1.5), (0.0, Y, 1.78)), (F(dur), (0.25, -2.5, 1.5), (0.0, Y, 1.76))])])


ESCENAS = {"gancho": s_gancho, "asado": s_asado, "penalti": s_penalti, "goles": s_goles, "copa": s_copa, "cierre": s_cierre}
TOMAS = {"penalti": [(0.0, 0.62, "base"), (0.62, 1.13, "lateral", "cr7"), (1.13, 1.633, "pie", None, {"giro": 1.3, "dist": 1.9}), (1.633, 9.0, "base")],
         "copa": [(1.0, 1.72, "corto", "cr7")]}                          # luego, abierto: la levanta por encima de la cabeza
ROTULOS = {
    "gancho": [("¿ARGENTINO?", "amarillo", T["gancho"]["argentino"], None)],
    "asado": [("¡ASADO!", "amarillo", T["asado"]["asado"], T["asado"]["cristiano"] - 0.05), ("¿ENSALADA?", "rojo", T["asado"]["ensalada"], None)],
    "penalti": [("¡A LA VEZ!", "amarillo", T["penalti"]["vez"], None)],
    "goles": [("272 GOLES", "amarillo", T["goles"]["doscientos"] + 0.05, None)],
    "copa": [("CAMPEÓN", "amarillo", T["copa"]["campeon"], None)],
    "cierre": [("ARGENTINO", "blanco", T["cierre"]["argentino"], T["cierre"]["portugues"] - 0.05), ("PORTUGUÉS", "rojo", T["cierre"]["portugues"], T["cierre"]["elige"] - 0.05),
               ("¿CUÁL?", "amarillo", T["cierre"]["elige"], None)],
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
