"""«¿Y si Messi y Cristiano hubieran sido vecinos de niños?»: comedia en un barrio de dos casas pegadas.

Escenas: gancho (cae un balón entre los dos), edad (espalda con espalda), perro (regate), ventana (falta), vecina (40 balones),
noche (99-99) y cierre (chutan a la vez y el balón sale hacia la cámara; enlaza con el gancho).

Dato: Cristiano nació el 5-feb-1985 y Messi el 24-jun-1987.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_vecinos SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_vecinos --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/170_vecinos.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.41, cristiano=0.77, vecinos=1.55, ninos=2.09),
    "edad": dict(dos=0.95, cabeza=2.03),
    "perro": dict(regatea=0.43, perro=1.15),
    "ventana": dict(falta=0.81, adios=1.67, ventana=1.99),
    "vecina": dict(vecina=0.27, cuarenta=0.95),
    "noche": dict(noche=0.57, noventa=1.43, segundo=2.25),
    "cierre": dict(gana=0.61, quien=1.05, ultimo=1.59),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cube, key, limb, mat, pivot, sphere, srgb
    from .escenario import balon, cesped, cielo
    from .famosos import gafas, melena, rayas
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_iberia import _mat, de_pie, numero, oro_m
    from .video_maldicion import _torno, aparecer, temblor
    from .video_penalti import FPS, F, chute, chute_d
    from .video_temblor import _alto, jarras

OUT = "/tmp"
Y = -5.0
YC = -10.6                             # fachadas
R_BAL = 0.17


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ el barrio
def _tejado(nombre, x, y, z, a, f, h, m):
    """Tejado a dos aguas con el hastial hacia la cámara."""
    v = [(x - a, y + f, z), (x + a, y + f, z), (x, y + f, z + h), (x - a, y - f, z), (x + a, y - f, z), (x, y - f, z + h)]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(v, [], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)])
    me.materials.append(m)
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    sol = o.modifiers.new("grosor", "SOLIDIFY")
    sol.thickness = 0.12
    return o


def _ventana(nombre, x, z, luz, w=0.52, h=0.6, y=YC):
    blanco = _mat("marco", (250, 250, 250), 0.45, 0.3)
    vid = mat("vidrio_noche", srgb(255, 206, 110), 0.3, emit=2.2) if luz else _mat("vidrio_dia", (120, 176, 220), 0.12, 0.9)
    cube(nombre + "_marco", (x, y + 0.03, z), (w + 0.09, 0.05, h + 0.09), blanco, bevel=0.02)
    cube(nombre + "_hueco", (x, y + 0.075, z), (w, 0.02, h), _mat("hueco_v", (40, 34, 44), 0.9, 0.0))
    v = cube(nombre + "_vidrio", (x, y + 0.095, z), (w, 0.012, h), vid)
    cube(nombre + "_alf", (x, y + 0.14, z - h - 0.12), (w + 0.16, 0.12, 0.05), blanco, bevel=0.015)
    cr = [cube(nombre + "_c1", (x, y + 0.115, z), (0.025, 0.02, h), blanco), cube(nombre + "_c2", (x, y + 0.115, z), (w, 0.02, 0.025), blanco)]
    return v, cr


def barrio(noche=False, valla=True):
    """Dos casas pegadas (celeste a la izquierda, roja a la derecha), césped, valla blanca en medio y árboles."""
    cielo(sol_elev=38)
    w = bpy.context.scene.world.node_tree
    sol = bpy.data.objects["sol"]
    for n in w.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
            if noche:
                for l in list(w.links):
                    if l.from_node == n:
                        w.links.remove(l)
    if noche:
        bg = w.nodes["Background"]
        bg.inputs[0].default_value = (0.012, 0.022, 0.075, 1)
        bg.inputs[1].default_value = 1.0
        sol.name = "luz_luna"                         # así `luces` no le añade contraluz de día
        sol.data.energy, sol.data.color = 0.55, (0.6, 0.72, 1.0)
        _farola((1.75, Y - 1.6, 0))
        rng = random.Random(5)
        est = mat("estrella_m", srgb(255, 250, 230), 0.3, emit=7.0)
        for i in range(70):
            sphere(f"estrella{i}", (rng.uniform(-26, 26), -48, rng.uniform(9, 38)), (rng.uniform(0.05, 0.13),) * 3, est, seg=8, rings=6)
        sphere("luna_b", (-7.5, -46, 21), (2.0, 2.0, 2.0), mat("luna_b", srgb(255, 246, 214), 0.6, emit=1.6))
    cesped()
    casas = ((2.75, (134, 196, 236), (52, 92, 160)), (-2.75, (226, 92, 78), (120, 34, 36)))
    vent = {}
    for i, (x, col, tej) in enumerate(casas):
        cube(f"casa{i}", (x, YC - 2.0, 1.7), (2.35, 2.0, 1.7), _mat(f"casa_m{i}", col, 0.75, 0.0))
        _tejado(f"tejado{i}", x, YC - 2.0, 3.4, 2.75, 2.35, 1.9, _mat(f"tejado_m{i}", tej, 0.7, 0.1))
        cube(f"chimenea{i}", (x + (1.2 if i == 0 else -1.2), YC - 2.2, 4.8), (0.25, 0.25, 0.7), _mat("ladrillo", (170, 92, 70), 0.85, 0.0))
        d = 1 if i == 0 else -1
        cube(f"puerta{i}", (x + d * 1.35, YC + 0.04, 0.95), (0.48, 0.05, 0.95), _mat(f"puerta_m{i}", tej, 0.5, 0.3), bevel=0.02)
        sphere(f"pomo{i}", (x + d * 1.02, YC + 0.12, 0.95), (0.05,) * 3, oro_m(), seg=12, rings=8)
        vent[i] = _ventana(f"ven{i}", x - d * 0.55, 1.75, noche)
        _ventana(f"ven_alta{i}", x, 4.1, noche, 0.34, 0.38, YC + 0.33)
    if valla:                                         # una valla baja delante de cada casa
        b = _mat("valla_m", (250, 250, 250), 0.6, 0.1)
        for lado in (-1, 1):
            for k in range(15):
                x = lado * (0.45 + 0.3 * k)
                cube(f"tabla{lado}{k}", (x, YC + 1.5, 0.3), (0.085, 0.022, 0.3), b, bevel=0.01)
                o = cube(f"tabla_p{lado}{k}", (x, YC + 1.5, 0.6), (0.06, 0.021, 0.06), b)
                o.rotation_euler = (0, math.pi / 4, 0)
            for z in (0.2, 0.46):
                cube(f"trav{lado}{z}", (lado * 2.55, YC + 1.47, z), (2.2, 0.025, 0.03), b)
    verde, tronco = _mat("copa_m", (70, 150, 70), 0.85, 0.0), _mat("tronco_m", (120, 80, 50), 0.8, 0.0)
    rng = random.Random(3)
    for i, (x, y) in enumerate(((6.6, -11.5), (-6.8, -12.0), (0.0, -16.5), (9.5, -15), (-10, -15.5), (4.6, -18.5), (-4.4, -18.8))):
        limb(f"tronco{i}", (x, y, 0), (x, y, 2.4), 0.2, tronco, None)
        for k in range(6):
            a = 2 * math.pi * k / 6
            sphere(f"copa{i}_{k}", (x + 0.75 * math.cos(a), y + 0.75 * math.sin(a), 3.3 + rng.uniform(-0.3, 0.5)), (1.0, 1.0, 0.95), verde, seg=20, rings=12)
        sphere(f"copa{i}", (x, y, 4.0), (1.2, 1.2, 1.1), verde, seg=20, rings=12)
    return vent


def _farola(loc):
    x, y, _ = loc
    m = _mat("farola_m", (40, 44, 54), 0.4, 0.5)
    limb("farola_palo", (x, y, 0), (x, y, 3.3), 0.05, m, None)
    limb("farola_brazo", (x, y, 3.3), (x - 0.75, y + 0.5, 3.45), 0.04, m, None)
    p = Vector((x - 0.75, y + 0.5, 3.38))
    sphere("farola_luz", p, (0.2, 0.2, 0.12), mat("farola_l", srgb(255, 226, 150), 0.3, emit=18.0))
    for nom, q, e in (("farola_p", p + Vector((-0.1, 0.6, -0.3)), 330), ("farola_frente", Vector((0.6, Y + 3.6, 3.0)), 210)):
        bpy.ops.object.light_add(type="POINT", location=q)
        l = bpy.context.active_object
        l.name = nom
        l.data.energy, l.data.color, l.data.shadow_soft_size = e, (1.0, 0.82, 0.52), 0.35


# ------------------------------------------------------------------ personajes
def _nino(p, alto, cabeza=1.16):
    p.neck.scale = (cabeza,) * 3                      # proporción de niño
    return _alto(p, alto)


def mini_messi():
    p = Personaje("messi", kit=(245, 245, 250), num="10", pelo="raya", pelo_col=(104, 66, 38), piel=(244, 200, 168),
                  ojos=(80, 55, 30), pantalon=(22, 22, 30), medias=(245, 245, 250), ribete=(120, 185, 235)).build()
    rayas(p, (245, 245, 250), (120, 185, 235), n=13)
    melena(p, (104, 66, 38), largo=0.1, flequillo=True)
    return _nino(p, 1.02)


def mini_cr7():
    p = Personaje("cr7", kit=(214, 30, 44), num="7", pelo="rizos", pelo_col=(30, 20, 14), piel=(222, 172, 134),
                  ojos=(56, 38, 24), pantalon=(20, 110, 60), medias=(214, 30, 44), ribete=(20, 110, 60)).build()
    return _nino(p, 1.32)


def vecina():
    p = Personaje("vecina", kit=(150, 96, 170), num="", pelo="coleta", pelo_col=(206, 206, 212), piel=(240, 200, 176),
                  ojos=(70, 100, 130), pantalon=(150, 96, 170), medias=(240, 200, 176), ribete=(250, 240, 220)).build()
    o = _torno("vecina_falda", [(0.31, 0.8), (0.37, 0.6), (0.44, 0.34), (0.42, 0.34), (0.34, 0.6)], _mat("vestido", (150, 96, 170), 0.8, 0.0), 32)
    attach(o, p.pelvis)
    d = _torno("vecina_delantal", [(0.325, 0.8), (0.385, 0.6), (0.452, 0.38)], _mat("delantal", (252, 246, 232), 0.8, 0.0), 32)
    # solo la parte de delante
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(d.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.16], context="VERTS")
    bm.to_mesh(d.data)
    bm.free()
    attach(d, p.pelvis)
    gafas(p, (150, 40, 60))
    return _alto(p, 1.62)


class Perro:
    """Perro blanco con manchas. Mira a −y con yaw 0."""

    def __init__(self, n="perro", s=0.75):
        bl, ma, ne = _mat("perro_b", (248, 240, 226), 0.8, 0.0), _mat("perro_m", (168, 104, 58), 0.8, 0.0), _mat("perro_n", (18, 14, 16), 0.2, 0.7)
        r = self.root = pivot(n, (0, 0, 0))
        cu = self.cuerpo = pivot(n + "_cuerpo", (0, 0.1, 0.55), r)
        sphere(n + "_torso", (0, 0.1, 0.58), (0.24, 0.5, 0.25), bl, cu)
        sphere(n + "_mancha", (0.08, 0.25, 0.68), (0.2, 0.24, 0.17), ma, cu)
        ca = self.cabeza_ = pivot(n + "_cab", (0, -0.38, 0.78), cu)
        c = Vector((0, -0.52, 0.98))
        sphere(n + "_craneo", c, (0.29, 0.28, 0.27), bl, ca)
        sphere(n + "_antifaz", c + Vector((0.12, -0.04, 0.06)), (0.18, 0.25, 0.19), ma, ca)
        sphere(n + "_morro", c + Vector((0, -0.27, -0.08)), (0.15, 0.17, 0.11), bl, ca)
        sphere(n + "_nariz", c + Vector((0, -0.44, -0.03)), (0.06, 0.045, 0.045), ne, ca)
        self.lengua = sphere(n + "_lengua", c + Vector((0, -0.34, -0.2)), (0.06, 0.05, 0.12), _mat("lengua_p", (240, 110, 130), 0.5, 0.3), ca)
        self.pup = {}
        for sx in (-1, 1):
            sphere(f"{n}_ojo{sx}", c + Vector((sx * 0.115, -0.225, 0.09)), (0.085, 0.06, 0.1), _mat("perro_ojo", (252, 252, 252), 0.2, 0.6), ca)
            self.pup[sx] = sphere(f"{n}_pup{sx}", c + Vector((sx * 0.105, -0.275, 0.09)), (0.042, 0.03, 0.05), ne, ca)
            o = sphere(f"{n}_oreja{sx}", c + Vector((sx * 0.29, 0.03, -0.02)), (0.07, 0.12, 0.23), ma, ca)
            o.rotation_euler = (0, sx * -0.35, 0)
        self.p0 = {k: v.location.copy() for k, v in self.pup.items()}
        self.pata = {}
        for nom, x, y in (("dI", -0.14, -0.2), ("dD", 0.14, -0.2), ("tI", -0.14, 0.42), ("tD", 0.14, 0.42)):
            h = pivot(f"{n}_pata{nom}", (x, y, 0.45), cu)
            limb(f"{n}_pierna{nom}", (x, y, 0.45), (x, y, 0.1), 0.075, bl, h, r2=0.062)
            sphere(f"{n}_pie{nom}", (x, y - 0.04, 0.06), (0.085, 0.11, 0.06), bl, h)
            self.pata[nom] = h
        self.cola = pivot(n + "_cola", (0, 0.55, 0.7), cu)
        limb(n + "_cola1", (0, 0.55, 0.7), (0, 0.8, 1.0), 0.045, ma, self.cola, r2=0.03)
        r.scale = (s, s, s)

    def en(self, f, loc, yaw=0.0, pitch=0.0):
        key(self.root, f, location=Vector(loc), rotation_euler=(0, 0, yaw))
        key(self.cuerpo, f, rotation_euler=(pitch, 0, 0))

    def patas(self, f, d=0.0, t=0.0):
        for k, v in (("dI", d), ("dD", d), ("tI", t), ("tD", t)):
            key(self.pata[k], f, rotation_euler=(v, 0, 0))

    def corre(self, f0, f1, a, b, yaw):
        a, b = Vector(a), Vector(b)
        for f in range(f0, f1 + 1):
            u, ph = (f - f0) / max(1, f1 - f0), 2 * math.pi * (f - f0) / 7
            self.en(f, a.lerp(b, u) + Vector((0, 0, 0.1 * abs(math.sin(ph / 2)))), yaw)
            self.patas(f, 0.8 * math.sin(ph), -0.8 * math.sin(ph))

    def meneo(self, f0, f1):
        for i, f in enumerate(range(f0, f1 + 1, 3)):
            key(self.cola, f, rotation_euler=(0, 0.5 if i % 2 else -0.5, 0))


def pareja(f1):
    a, b = mini_messi(), mini_cr7()
    for p, x in ((a, 0.62), (b, -0.62)):
        de_pie(p, (x, Y, 0), math.pi)
        p.place((x, Y, 0), math.pi, f1)
    return a, b


def bola(claves, r=R_BAL, nombre="pelota"):
    b = balon((0, 0, 0), r)
    b.name = nombre
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.35, 0, f * 0.12))
    return b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Cae un balón entre los dos; lo miran, se miran y ponen cara de duelo."""
    t = T["gancho"]
    a, b = pareja(F(dur) + 3)
    fb = 12
    fd = F(t["vecinos"])
    bola([(1, (0.0, Y + 0.25, 2.3)), (fb, (0, Y + 0.25, R_BAL)), (fb + 7, (0, Y + 0.25, 0.85)), (fb + 14, (0, Y + 0.25, R_BAL)),
          (fb + 19, (0, Y + 0.25, 0.45)), (fb + 24, (0, Y + 0.25, R_BAL)), (F(dur) + 3, (0, Y + 0.25, R_BAL))])
    for p, s in ((a, 1), (b, -1)):
        p.expresion(1, "sorpresa")
        p.cabeza(1, 0.5 * s, -0.25)
        p.cabeza(fb, 0.5 * s, 0.3)
        p.cabeza(fb + 7, 0.5 * s, 0.05)
        p.cabeza(fb + 14, 0.5 * s, 0.35)
        p.cabeza(fd - 4, 0.5 * s, 0.35)
        p.cabeza(fd + 2, 0.95 * s, -0.12 if s > 0 else 0.14)      # se miran
        p.expresion(fd, "enfadado" if s < 0 else "picaro")
        p.cabeza(F(t["ninos"]), 0.95 * s, -0.12 if s > 0 else 0.14)
        p.cabeza(F(t["ninos"]) + 6, 0.0, 0.0)
        p.pose(1, shoulders=((-0.3, 0.6), (-0.3, -0.6)), elbows=(-0.9, -0.9))
        p.pose(fd, shoulders=((0.05, 0.2), (0.05, -0.2)), elbows=(-0.2, -0.2))
        jarras(p, fd + 7)
    barrio()
    cm = _planos(sc, [(28, [(1, (0.35, -1.5, 0.95), (0.0, Y, 1.3)), (F(dur), (-0.1, -2.0, 0.95), (0.0, Y, 1.18))])])
    temblor(cm, fb, 4, 0.015, 11)


def s_edad(sc, dur):
    """Espalda con espalda; Cristiano mide con la mano y Messi se pone de puntillas y salta."""
    t = T["edad"]
    a, b = mini_messi(), mini_cr7()
    fc = F(t["cabeza"])
    for p, s, x in ((a, 1, 0.38), (b, -1, -0.32)):
        yaw = math.pi - s * 1.0                      # hacia fuera, algo de cara
        de_pie(p, (x, Y, 0), yaw)
        p.expresion(1, "feliz" if s < 0 else "enfadado")
        p.cabeza(1, 0.35 * s, 0.0)
        if s > 0:                                    # puntillas y saltitos
            for f, z in ((1, 0.0), (10, 0.08), (F(t["dos"]), 0.08), (F(t["dos"]) + 4, 0.0), (F(t["dos"]) + 8, 0.34), (F(t["dos"]) + 13, 0.0),
                         (fc, 0.0), (fc + 5, 0.36), (fc + 10, 0.0), (F(dur) + 3, 0.0)):
                p.place((x, Y, z), yaw, f)
            p.expresion(fc + 10, "triste")
            p.cabeza(fc + 10, 0.35, 0.25)
        else:
            p.place((x, Y, 0), yaw, F(dur) + 3)
            p.pose(1, shoulders=((-0.3, 0.2), (0.05, -0.12)), elbows=(-0.2, -0.2))
            p.pose(8, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
            p.expresion(fc, "grito")
    n = numero("mas2", "+2", (-0.42, Y - 0.1, 2.36), 0.55, oro_m())
    aparecer(n, F(t["dos"]))
    barrio()
    cm = _planos(sc, [(30, [(1, (0.3, -1.7, 1.0), (0.0, Y, 1.25)), (F(dur), (-0.15, -2.1, 1.0), (0.0, Y, 1.25))])])
    temblor(cm, F(t["dos"]) + 13, 4, 0.02, 21)
    temblor(cm, fc + 10, 4, 0.02, 22)


def s_perro(sc, dur):
    """El perro sale disparado a por el balón; Messi se la pasa entre las patas y el perro acaba sentado."""
    t = T["perro"]
    f1 = F(t["regatea"] + 0.35)
    m = mini_messi()
    m.expresion(1, "picaro")
    m.expresion(f1 + 8, "grito")
    m.cabeza(1, 0.35, 0.15)
    m.cabeza(f1 + 10, 0.0, 0.0)
    d = Perro()
    d.corre(1, f1, (-2.3, Y + 0.1, 0), (-0.15, Y + 0.15, 0), math.pi / 2)
    d.en(f1 + 6, (0.45, Y + 0.3, 0), math.pi / 2 + 0.6)
    d.en(f1 + 12, (0.62, Y + 0.45, 0), math.pi, 0.0)
    d.en(f1 + 18, (0.62, Y + 0.45, -0.08), math.pi, -0.42)          # se sienta
    d.patas(f1 + 8, 0.0, 0.0)
    d.patas(f1 + 18, 0.42, -0.95)
    d.en(F(dur) + 3, (0.62, Y + 0.45, -0.08), math.pi, -0.42)
    for i, f in enumerate(range(f1 + 16, F(dur) + 8, 6)):
        key(d.cabeza_, f, rotation_euler=(0.35, 0.3 if i % 2 else -0.3, 0))
    key(d.cabeza_, 1, rotation_euler=(0, 0, 0))
    key(d.cabeza_, f1 + 10, rotation_euler=(0, 0, 0))
    d.meneo(1, F(dur) + 3)
    y0 = Y - 0.1
    m.place((0.75, y0, 0), math.pi - 0.75, 1)
    m.reposo(1)
    m.place((0.7, y0, 0), math.pi - 0.75, f1 - 5)
    m.pose(f1 - 3, hips=(-0.3, 0.8), knees=(0.4, 1.2), shoulders=((-0.3, 1.1), (-0.3, -1.1)), elbows=(-0.4, -0.4))
    key(m.root, f1 + 1, location=Vector((0.45, y0 - 0.45, 0.12)), rotation_euler=(0, -0.25, math.pi - 0.4))
    m.pose(f1 + 1, hips=(-0.6, 0.3), knees=(0.8, 0.5), shoulders=((-0.4, 1.2), (-0.4, -1.2)), elbows=(-0.4, -0.4))
    m.place((-0.45, y0 - 0.2, 0), math.pi, f1 + 9)
    m.reposo(f1 + 9)
    for i, f in enumerate(range(f1 + 13, F(dur) + 9, 6)):
        m.pose(f, shoulders=((-0.2, 2.3 if i % 2 else 2.0), (-0.2, -2.3 if i % 2 else -2.0)), elbows=(-0.1, -0.1))
        m.place((-0.45, y0 - 0.2, 0.14 if i % 2 else 0.0), math.pi, f)
    bola([(1, (0.5, Y + 0.2, R_BAL)), (f1 - 3, (0.45, Y + 0.2, R_BAL)), (f1 + 4, (-0.35, Y + 0.12, R_BAL)), (f1 + 11, (-0.75, Y + 0.25, R_BAL)),
          (F(dur) + 3, (-0.8, Y + 0.3, R_BAL))])
    barrio(valla=False)
    _planos(sc, [(28, [(1, (0.3, -1.5, 0.8), (0.05, Y, 1.0)), (F(dur), (-0.05, -1.8, 0.85), (0.02, Y, 1.05))])])


def cristales(c, f, w=0.5, h=0.58, n=26):
    """Trozos de vidrio que salen hacia la cámara y caen."""
    m = _mat("vidrio_dia", (120, 176, 220), 0.12, 0.9)
    rng = random.Random(9)
    for i in range(n):
        q = Vector(c) + Vector((rng.uniform(-w, w), 0.12, rng.uniform(-h, h)))
        k = rng.uniform(0.06, 0.15)
        me = bpy.data.meshes.new(f"trozo{i}")
        me.from_pydata([(-k, 0, -k * 0.6), (k * 0.9, 0, -k * rng.uniform(0.2, 0.9)), (k * rng.uniform(-0.5, 0.5), 0, k)], [], [(0, 1, 2)])
        me.materials.append(m)
        o = bpy.data.objects.new(f"trozo{i}", me)
        bpy.context.scene.collection.objects.link(o)
        o.modifiers.new("g", "SOLIDIFY").thickness = 0.012
        for ff, hid in ((1, True), (f, False)):
            o.hide_render = hid
            o.keyframe_insert("hide_render", frame=ff)
        v = Vector(((q.x - c[0]) * 2.4, rng.uniform(1.0, 3.2), rng.uniform(0.4, 2.4)))
        g = Vector((rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(-9, 9)))
        for df in range(0, 40, 3):
            s = df / FPS
            z = max(0.03, q.z + v.z * s - 4.9 * s * s)
            key(o, f + df, location=Vector((q.x + v.x * s, q.y + v.y * s, z)), rotation_euler=tuple(g * min(s, 0.9)))


def s_ventana(sc, dur):
    """Pose de falta, zapatazo hacia las casas y la ventana de la vecina que estalla."""
    t = T["ventana"]
    fk, fc = F(t["falta"] + 0.15), F(t["adios"] - 0.1)
    fg = F(t["ventana"] - 0.05)
    c = mini_cr7()
    c.expresion(1, "enfadado")
    c.place((0.0, Y, 0), math.pi, 1)
    c.pose(1, hips=(0, 0), knees=(0, 0), shoulders=((0.2, 0.5), (0.2, -0.5)), elbows=(-0.05, -0.05), lean=-0.06)
    c.cabeza(1, 0.0, -0.05)
    c.cabeza(8, 0.0, 0.12)
    c.cabeza(14, 0.0, -0.05)
    c.place((0.0, Y, 0), math.pi, fk - 6)
    chute(c, fk - 3, (0.18, Y + 0.25, 0), math.pi)
    c.place((0.18, Y + 0.25, 0), math.pi, fc - 1)
    q = Vector((-2.2, YC, 1.75))                      # ventana de la casa roja
    bola([(1, (0.0, Y + 0.8, R_BAL)), (fk, (0.0, Y + 0.8, R_BAL)), (fk + 5, (0.35, -2.2, 1.35)), (fc - 1, (0.6, 0.4, 2.0)),
              (fc, (-0.7, -4.6, 1.3)), (fg, tuple(q + Vector((0, 0.1, 0)))), (fg + 4, tuple(q + Vector((0, -0.9, -0.2)))), (F(dur) + 3, tuple(q + Vector((0, -1.0, -1.2))))])
    v = vecina()
    for o in bpy.data.objects:
        if o.name.startswith("vecina") and any(k in o.name for k in ("falda", "delantal", "pernera", "muslo", "rodilla", "media", "banda", "bota", "suela")):
            o.hide_render = True
    de_pie(v, (-2.2, YC - 1.1, -12), math.pi)
    for f, z in ((1, -12), (fg + 5, -12), (fg + 6, 0.05), (fg + 11, 0.34), (F(dur) + 3, 0.3)):
        v.place((-2.2, YC, z), math.pi, f)
    cube("jardinera", (-2.2, YC + 0.24, 0.9), (0.72, 0.16, 0.17), _mat("barro", (178, 96, 62), 0.8, 0.0), bevel=0.02)
    rng = random.Random(2)
    for i in range(16):
        x = -2.85 + 0.087 * i
        sphere(f"hoja{i}", (x, YC + 0.28, 1.08), (0.075, 0.08, 0.06), _mat("copa_m", (70, 150, 70), 0.85, 0.0), seg=12, rings=8)
        if i % 2 == 0:
            sphere(f"flor{i}", (x, YC + 0.36, 1.13 + rng.uniform(0, 0.04)), (0.055,) * 3, _mat(f"flor{i % 4}", ((250, 210, 60), 0, (250, 130, 170))[i % 4], 0.6, 0.1), seg=12, rings=8)
    v.expresion(1, "enfadado")
    v.expresion(fg + 6, "grito")
    v.pose(1, shoulders=((-0.2, 0.3), (-0.2, -0.3)), elbows=(-0.4, -0.4))
    vent = barrio()
    vid, cruz = vent[1]
    for o in (vid, *cruz):
        for f, h in ((1, False), (fg, True)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
    cristales(q, fg)
    cm = _planos(sc, [(28, [(1, (0.3, -1.7, 0.7), (0.0, Y, 1.05)), (fc - 1, (0.1, -1.3, 0.7), (0.0, Y, 1.1))]),
                      (30, [(fc, (-1.5, -6.3, 1.5), (-2.15, YC, 1.8)), (F(dur), (-1.8, -6.9, 1.6), (-2.2, YC, 1.85))])])
    temblor(cm, fk + 1, 5, 0.03, 41)
    temblor(cm, fg, 8, 0.05, 42)


def s_vecina(sc, dur):
    """La vecina en jarras delante de 40 balones; los dos, con las manos juntas, se los piden."""
    t = T["vecina"]
    fc = F(t["cuarenta"])
    r, k = 0.19, 0
    pila = Vector((-1.0, Y - 0.75, 0))
    for capa, cuantos in enumerate((14, 11, 8, 5, 2)):
        dx, dy = (0.0, 0.0) if capa % 2 == 0 else (r, r * 0.58)
        pts = sorted(((2 * r * (i + 0.5 * (j % 2)) + dx, 2 * r * 0.866 * j + dy) for i in range(-6, 7) for j in range(-6, 7)),
                     key=lambda q: q[0] ** 2 + q[1] ** 2 * 1.02)
        for x, y in pts[:cuantos]:
            o = balon((pila.x + x, pila.y + y, r + capa * r * 1.633), r)
            o.name = f"monton{k}"
            o.rotation_euler = (k * 1.3, k * 0.7, k * 2.1)
            k += 1
    assert k == 40
    v = vecina()
    de_pie(v, (-0.12, Y - 0.35, 0), math.pi)
    jarras(v, 1)
    v.expresion(1, "enfadado")
    v.cabeza(1, 0.0, 0.1)
    for i, f in enumerate(range(fc, F(dur) + 6, 7)):
        v.cabeza(f, 0.35 if i % 2 else -0.35, 0.12)          # que no
    n = numero("cuarenta", "40", (pila.x, pila.y, 2.35), 0.66, oro_m())
    aparecer(n, fc)
    a, b = mini_messi(), mini_cr7()
    for p, x, y in ((a, 1.12, Y + 0.45), (b, 0.72, Y - 0.05)):
        de_pie(p, (x, y, 0), math.pi + 0.75)
        p.expresion(1, "triste")
        p.cabeza(1, 0.0, -0.15)
        for i, f in enumerate(range(1, F(dur) + 8, 8)):
            p.pose(f, shoulders=((-1.0, -0.28), (-1.0, 0.28)), elbows=(-1.25 if i % 2 else -1.05,) * 2)
    barrio(valla=False)
    cm = _planos(sc, [(28, [(1, (0.3, -0.9, 1.1), (0.08, Y, 1.5)), (F(dur), (0.0, -0.5, 1.2), (0.06, Y, 1.6))])])
    temblor(cm, fc + 2, 5, 0.02, 51)


def s_noche(sc, dur):
    """De noche bajo la farola: reventados, con un 99 de oro cada uno."""
    t = T["noche"]
    a, b = pareja(F(dur) + 3)
    for p, s, w in ((a, 1, "noventa"), (b, -1, "segundo")):
        fn = F(t[w])
        for i, f in enumerate(range(1, fn - 2, 8)):          # jadean con las manos en las rodillas
            p.pose(f, hips=(-0.35, -0.35), knees=(0.35, 0.35), shoulders=((-0.75, 0.12), (-0.75, -0.12)), elbows=(-0.15, -0.15),
                   lean=0.5 if i % 2 else 0.42, pelvis_z=-0.03)
            p.cabeza(f, 0.0, -0.4 if i % 2 else -0.32)
        p.expresion(1, "dolor")
        p.reposo(fn + 4)
        p.cabeza(fn + 4, 0.0, 0.0)
        p.expresion(fn + 2, "picaro" if s > 0 else "enfadado")
        jarras(p, fn + 9)
        o = numero(f"n{s}", "99", (s * 0.62, Y, 1.92 if s > 0 else 2.36), 0.58, mat("n99", srgb(255, 200, 50), 0.35, emit=0.7))      # el oro se ve negro de noche
        aparecer(o, fn)
        for k in range(3):                                   # gotas de sudor
            g = sphere(f"gota{s}{k}", (s * 0.62, Y, 1.0), (0.001,) * 3, _mat("sudor", (150, 210, 250), 0.1, 0.9), seg=10, rings=6)
            for j, f in enumerate(range(1 + 4 * k, fn, 12)):
                z = 1.05 if s > 0 else 1.35
                key(g, f, location=Vector((s * 0.62 + 0.18 * (k - 1), Y + 0.45, z)), scale=(0.028, 0.028, 0.04))
                key(g, f + 9, location=Vector((s * 0.62 + 0.26 * (k - 1), Y + 0.6, 0.1)), scale=(0.022, 0.022, 0.03))
            key(g, fn + 1, scale=(0.001,) * 3)
    bola([(1, (0.0, Y + 0.3, R_BAL)), (F(dur) + 3, (0.0, Y + 0.3, R_BAL))])
    barrio(noche=True)
    cm = _planos(sc, [(28, [(1, (0.4, -1.7, 0.95), (0.0, Y, 1.35)), (F(dur), (-0.1, -1.3, 1.05), (0.0, Y, 1.5))])])
    temblor(cm, F(t["noventa"]) + 2, 4, 0.02, 61)
    temblor(cm, F(t["segundo"]) + 2, 4, 0.02, 62)


def s_cierre(sc, dur):
    """Se retan, arrancan a la vez y chutan al mismo tiempo: el balón se come la cámara."""
    t = T["cierre"]
    fk = F(dur) - 8
    fa = fk - 14
    a, b = mini_messi(), mini_cr7()
    for p, s in ((a, 1), (b, -1)):
        x0 = s * 0.78
        de_pie(p, (x0, Y - 0.25, 0), math.pi + s * 0.35)
        p.expresion(1, "enfadado")
        p.cabeza(1, s * 0.6, 0.1)
        p.cabeza(F(t["quien"]) - 2, s * 0.6, 0.1)
        p.cabeza(F(t["quien"]) + 5, s * 0.35, 0.0)          # a la cámara
        p.expresion(F(t["quien"]) + 3, "picaro")
        for i, f in enumerate(range(6, fa, 7)):
            p.pose(f, hips=(-0.35, 0.2), knees=(0.45, 0.35), shoulders=((-0.5, 0.35), (0.3, -0.35)), elbows=(-0.9, -0.9),
                   lean=0.22 if i % 2 else 0.12, pelvis_z=-0.05)
        p.place((x0, Y - 0.25, 0), math.pi + s * 0.35, fa)
        p.expresion(fa + 3, "grito")
        (chute if s > 0 else chute_d)(p, fk - 3, (s * 0.35, Y - 0.1, 0), math.pi + s * 0.2)      # cada uno con la pierna de dentro
        p.cabeza(fa + 4, 0.0, 0.2)
    b0 = bola([(1, (0.0, Y + 0.45, R_BAL)), (fk, (0.0, Y + 0.45, R_BAL)), (fk + 4, (0.02, -3.2, 0.75)), (fk + 8, (0.0, -2.05, 1.0)), (fk + 11, (0.0, -1.0, 1.05))])
    b0["a_mano"] = True                                      # le dan los dos: si se recoloca a uno, se mete dentro del otro
    barrio(noche=True)
    cm = _planos(sc, [(28, [(1, (0.3, -1.5, 0.85), (0.0, Y, 1.25)), (F(t["quien"]), (0.1, -1.8, 0.9), (0.0, Y, 1.3)), (F(dur), (0.0, -1.6, 0.95), (0.0, Y, 1.22))])])
    temblor(cm, fk + 1, 7, 0.04, 71)


ESCENAS = {"gancho": s_gancho, "edad": s_edad, "perro": s_perro, "ventana": s_ventana, "vecina": s_vecina, "noche": s_noche, "cierre": s_cierre}
TOMAS = {"ventana": [(0.0, 0.63, "corto", "cr7"), (0.63, 1.06, "pie", "cr7", {"giro": 0.3}), (1.06, 9.0, "base")],
         "perro": [], "cierre": [(1.0, 1.95, "corto", "cr7")]}                                                     # el quiebro se ve con el perro entero
ROTULOS = {
    "gancho": [("VECINOS", "amarillo", T["gancho"]["vecinos"], None)],
    "edad": [("2 AÑOS MÁS", "blanco", T["edad"]["dos"], T["edad"]["cabeza"] - 0.12), ("Y UNA CABEZA", "amarillo", T["edad"]["cabeza"], None)],
    "perro": [("¡CAÑO AL PERRO!", "amarillo", T["perro"]["perro"] - 0.1, None)],
    "ventana": [("¡CRASH!", "rojo", T["ventana"]["ventana"], None)],
    "vecina": [("40 BALONES", "amarillo", T["vecina"]["cuarenta"], None)],
    "noche": [("99 - 99", "amarillo", T["noche"]["segundo"], None)],
    "cierre": [("QUIEN MARQUE, GANA", "blanco", 0.15, T["cierre"]["quien"] - 0.1), ("¿QUIÉN?", "amarillo", T["cierre"]["quien"], None)],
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
