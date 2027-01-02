"""«Messi y Cristiano, gladiadores en la antigua Roma»: comedia en el Coliseo con dos datos reales.

Datos: en el Coliseo cabían unas 50.000 personas (World History Encyclopedia); el harpastum era un juego de pelota romano por
equipos, con choques y agarres (Galeno, Sidonio Apolinar; Wikipedia).

Escenas: gancho, coliseo (50.000), harpastum (dos romanos chocan por la pelota), messi (caño al león), cristiano (el león acaba
haciendo abdominales) y cesar (el pulgar duda; mismo encuadre que el gancho).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_roma SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_roma --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/169_antigua_roma.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.15, cristiano=0.67, gladiadores=1.29, roma=2.57),
    "coliseo": dict(coliseo=0.59, cincuenta=1.55),
    "harpastum": dict(pelota=0.95, harpastum=1.63, empujones=2.73),
    "messi": dict(leon=0.77, messi=1.45, cano=2.25),
    "cristiano": dict(mira=0.89, leon=1.67, abdominales=2.61),
    "cesar": dict(cesar=0.29, decide=0.65, quien=1.31, messi=2.17, cristiano=2.79),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cone_to, cube, dome, key, limb, mat, pivot, sphere, srgb
    from .escenario import _fan_meshes, balon, cielo
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_iberia import _mat, de_pie, oro_m
    from .video_leyendas import contador
    from .video_maldicion import _torno, temblor
    from .video_penalti import FPS, F
    from .video_robots import cr7, messi
    from .video_temblor import _alto, _vacio, jarras, manos_cabeza

OUT = "/tmp"
CENTRO, R0 = Vector((0, -2.0, 0)), 10.5            # la arena
MURO, FILAS, HUELLA, CONTRA = 2.3, 10, 0.85, 0.5
Y = -5.0
CAM0 = ((0.25, -0.6, 1.25), (0.0, Y, 1.95))
PALCO = Vector((0.0, CENTRO.y - R0 - 1.2, MURO + 0.2))


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ el Coliseo
def coliseo(brazos=0.35, botes=(), reja=(), palco=True):
    """Arena, muro, gradas de piedra con público en túnica, galería de arcos y palco. reja: [(fotograma, apertura 0-1)]."""
    cielo(sol_elev=36)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    arena = _mat("arena", (226, 190, 128), 0.95, 0.0)
    bpy.ops.mesh.primitive_plane_add(size=70, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(arena)
    bpy.context.active_object.name = "arena"
    piedra, claro = _mat("travertino", (214, 190, 152), 0.9, 0.0), _mat("travertino2", (236, 216, 180), 0.85, 0.0)
    osc = _mat("hueco", (64, 42, 32), 0.95, 0.0)
    from . import decorado, fondos
    if fondos.activo():                              # arena con ondas y muros de sillares
        arena = decorado.mat_arena("arena_roma", (206, 154, 88), (240, 202, 134))
        bpy.data.objects["arena"].data.materials[0] = arena
        piedra = decorado.mat_bloques("travertino_v", (232, 208, 168), (212, 184, 142), (150, 118, 82), 1.25, 0.5, (CENTRO.x, CENTRO.y), R0, 0.022)
        claro = decorado.mat_bloques("travertino_c", (250, 236, 206), (238, 218, 182), (186, 156, 116), 0.9, 0.42, (CENTRO.x, CENTRO.y), R0 + 9.0, 0.02)
    perfil = [(R0, 0), (R0, MURO), (R0 + 0.35, MURO), (R0 + 0.35, MURO - 0.35)]
    for k in range(FILAS):
        r, z = R0 + 0.35 + HUELLA * k, MURO - 0.35 + CONTRA * k
        perfil += [(r, z), (r + HUELLA, z)]
    r1, z1 = R0 + 0.35 + HUELLA * FILAS, MURO - 0.35 + CONTRA * (FILAS - 1)
    perfil += [(r1, z1 + 0.5)]
    o = _torno("gradas", perfil, piedra, segs=96, loc=CENTRO)
    for p in o.data.polygons:
        p.use_smooth = False
    _torno("banda_muro", [(R0 - 0.02, 1.95), (R0 - 0.06, 1.95), (R0 - 0.06, 2.12), (R0 - 0.02, 2.12)], _mat("rojo_pompeya", (164, 44, 34), 0.7, 0.1),
           segs=96, loc=CENTRO)
    # galería de arcos
    alto = 2.7
    _torno("fondo_arcos", [(r1 + 1.0, z1), (r1 + 1.0, z1 + alto + 0.4)], osc, segs=96, loc=CENTRO)
    _torno("cornisa", [(r1 - 0.1, z1 + alto), (r1 - 0.1, z1 + alto + 0.7), (r1 - 0.25, z1 + alto + 0.7), (r1 - 0.25, z1 + alto + 0.95),
                       (r1 + 1.1, z1 + alto + 0.95)], claro, segs=96, loc=CENTRO)
    m = 56
    for i in range(m):
        a = 2 * math.pi * i / m
        if math.sin(a) > 0.35:                      # detrás de la cámara no hacen falta
            continue
        d = Vector((math.cos(a), math.sin(a), 0))
        q = cube(f"pilar{i}", CENTRO + d * (r1 + 0.05) + Vector((0, 0, z1 + alto / 2)), (0.2, 0.36, alto / 2), claro)
        q.rotation_euler = (0, 0, a)
        a2 = a + math.pi / m
        d2 = Vector((math.cos(a2), math.sin(a2), 0))
        ancho = 2 * math.pi * r1 / m - 0.6
        for s in (-1, 1):                           # enjutas: dan forma de arco
            t = Vector((-d2.y, d2.x, 0)) * s * (ancho / 2 - 0.02)
            q = cube(f"enjuta{i}{s}", CENTRO + d2 * (r1 + 0.05) + t + Vector((0, 0, z1 + alto - 0.12)), (0.18, 0.28, 0.28), claro)
            q.rotation_euler = (s * math.pi / 4, 0, a2)
        if i % 4 == 0:                              # mástil con estandarte
            b = CENTRO + d * (r1 + 0.1) + Vector((0, 0, z1 + alto + 0.9))
            limb(f"mastil{i}", b, b + Vector((0, 0, 1.9)), 0.05, _mat("madera", (120, 78, 44), 0.7, 0.1), None)
            e = cube(f"estandarte{i}", b - d * 0.1 + Vector((0, 0, 1.25)), (0.03, 0.36, 0.55), _mat("rojo_pompeya", (164, 44, 34), 0.7, 0.1))
            e.rotation_euler = (0, 0, a)
    _publico(brazos, botes, palco)
    _puerta(reja, osc)
    if palco:
        _palco(claro)


def _publico(brazos, botes, palco):
    from . import fondos
    togas = [(244, 236, 216), (250, 248, 240), (190, 52, 40), (228, 206, 160), (206, 150, 70), (244, 236, 216), (120, 52, 92), (236, 226, 200)]
    if fondos.activo():                              # los aficionados nuevos, en túnica y sin gorras
        rng, pts = random.Random(12), []
        for k in range(FILAS):
            r, z = R0 + 0.35 + HUELLA * (k + 0.55), MURO - 0.35 + CONTRA * k
            n = int(2 * math.pi * r / 0.60)
            for i in range(n):
                a = 2 * math.pi * i / n + rng.uniform(-0.01, 0.01)
                if math.sin(a) > 0.1 or rng.random() > 0.93 or (palco and k < 5 and abs(math.cos(a) * r) < 2.0 and math.sin(a) < 0):
                    continue
                pts.append((CENTRO.x + math.cos(a) * r, CENTRO.y + math.sin(a) * r, z - 0.12, a + math.pi / 2 + rng.uniform(-0.25, 0.25)))
        fondos.publico_en(pts, togas, brazos, botes, 12, (0, 1, 0, 1))
        return
    fans = _fan_meshes()
    ramp = next(n for n in bpy.data.materials["afic_camiseta"].node_tree.nodes if n.type == "VALTORGB")
    for e, c in zip(ramp.color_ramp.elements, togas):
        e.color = (*srgb(*c), 1)
    rng = random.Random(12)
    grupos = [_vacio(f"bote{g}") for g in range(6)]
    for k in range(FILAS):
        r, z = R0 + 0.35 + HUELLA * (k + 0.55), MURO - 0.35 + CONTRA * k
        n = int(2 * math.pi * r / 0.62)
        for i in range(n):
            a = 2 * math.pi * i / n + rng.uniform(-0.01, 0.01)
            if math.sin(a) > 0.1 or rng.random() > 0.9:
                continue
            if palco and k < 5 and abs(math.cos(a) * r) < 2.0 and math.sin(a) < 0:
                continue
            q = CENTRO + Vector((math.cos(a) * r, math.sin(a) * r, z - 0.2))
            o = bpy.data.objects.new(f"romano{k}_{i}", fans[1 if rng.random() < brazos else 0])
            bpy.context.scene.collection.objects.link(o)
            o.parent = grupos[rng.randrange(6)]
            s = rng.uniform(0.85, 1.02)
            o.location, o.scale = q, (s, s, s)
            o.rotation_euler = (0, 0, a + math.pi / 2 + rng.uniform(-0.25, 0.25))
    for t0, t1, alto in botes:
        for g, e in enumerate(grupos):
            for f in range(max(1, F(t0)), F(min(t1, 8.0)) + 1):
                t = (f - 1) / FPS
                key(e, f, location=(0, 0, alto * min(1.0, max(0.0, (t - t0) / 0.25)) * abs(math.sin(math.pi * ((t - t0) / 0.44 + g / 6)))))


def _puerta(reja, osc):
    """Puerta de los leones, bajo el palco."""
    y = CENTRO.y - R0
    cube("puerta_hueco", (0, y + 0.02, 0.85), (1.05, 0.12, 0.85), osc)
    m = _mat("hierro", (70, 70, 78), 0.4, 0.4)
    r = _vacio("reja", (0, y + 0.2, 1.7))
    for i in range(7):
        limb(f"barrote{i}", (-0.9 + 0.3 * i, y + 0.2, 0.02), (-0.9 + 0.3 * i, y + 0.2, 1.66), 0.035, m, r)
    for z in (0.5, 1.1):
        limb(f"travesano{z}", (-0.98, y + 0.2, z), (0.98, y + 0.2, z), 0.035, m, r)
    for f, u in reja or ((1, 0.0),):
        key(r, f, scale=(1, 1, max(0.03, 1 - u)))     # se recoge hacia arriba


def _palco(claro):
    p = PALCO
    rojo, oro = _mat("cortina", (176, 30, 40), 0.6, 0.2), oro_m()
    cube("palco_suelo", p + Vector((0, 0, -0.15)), (1.75, 1.25, 0.15), claro)
    cube("palco_fondo", p + Vector((0, -1.1, 1.4)), (1.7, 0.08, 1.5), rojo)
    cube("palco_techo", p + Vector((0, -0.1, 3.05)), (1.85, 1.2, 0.12), claro)
    for sx in (-1, 1):
        limb(f"palco_col{sx}", p + Vector((sx * 1.6, 0.95, 0)), p + Vector((sx * 1.6, 0.95, 2.95)), 0.13, claro, None)
    cube("palco_oro", p + Vector((0, 1.1, 3.05)), (1.85, 0.03, 0.1), oro)
    cube("palco_baranda", p + Vector((0, 1.15, 0.32)), (1.75, 0.07, 0.32), rojo)
    cube("palco_baranda_oro", p + Vector((0, 1.17, 0.66)), (1.8, 0.09, 0.05), oro)


# ------------------------------------------------------------------ personajes
def gladiador(p, col=(178, 30, 36)):
    """Casco de oro abierto con cresta, faldón de cuero, muñequeras y capa. Llamar con el cuerpo en el origen y sin mover."""
    c, R, n = HEAD_C, HEAD_R, p.n
    oro, cresta = oro_m(), _mat(n + "_cresta", col, 0.6, 0.1)
    d = dome(n + "_yelmo", (0, 0.03, c.z + 0.1), (R + 0.07, R + 0.08, R + 0.06), oro, p.neck, "top")
    d.rotation_euler = (math.radians(-14), 0, 0)
    v = sphere(n + "_visera", (0, -R - 0.02, c.z + 0.27), (0.27, 0.12, 0.022), oro, p.neck)
    v.rotation_euler = (math.radians(-12), 0, 0)
    for sx in (-1, 1):
        sphere(n + f"_carrillera{sx}", (sx * (R + 0.035), -0.05, c.z - 0.06), (0.03, 0.11, 0.17), oro, p.neck)
    for i in range(15):                              # cepillo de la cresta, de la frente a la nuca
        a = math.radians(28 + 10.5 * i)
        u = Vector((0, -math.cos(a), math.sin(a)))
        b = Vector((0, 0.03, c.z + 0.1)) + u * (R + 0.05)
        cone_to(f"{n}_cresta{i}", b + u * 0.17, b, 0.06, cresta, p.neck)
        sphere(f"{n}_cresta_p{i}", b + u * 0.17, (0.052, 0.052, 0.05), cresta, p.neck, 12, 8)
    cuero = _mat("cuero", (122, 72, 36), 0.7, 0.2)
    for i in range(14):
        a = 2 * math.pi * i / 14
        d = Vector((math.cos(a), math.sin(a), 0))
        q = cube(f"{n}_tira{i}", Vector((d.x * 0.35, d.y * 0.31, 0.6)), (0.018, 0.062, 0.14), cuero, p.pelvis, bevel=0.01)
        q.rotation_euler = (0, -0.18, a)
        sphere(f"{n}_tacha{i}", Vector((d.x * 0.385, d.y * 0.345, 0.52)), (0.02,) * 3, oro, p.pelvis, 10, 6)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0.75), major_radius=1.0, minor_radius=0.12)
    cin = bpy.context.active_object
    cin.name, cin.scale = n + "_cinto", (0.325, 0.285, 0.36)
    cin.data.materials.append(oro)
    attach(cin, p.torso)
    capa = _mat(n + "_capa", col, 0.7, 0.1)
    for sx in (-1, 0, 1):
        s = sphere(f"{n}_capa{sx}", (sx * 0.17, 0.32, 0.98), (0.17, 0.05, 0.56), capa, p.torso, 20, 12)
        s.rotation_euler = (math.radians(6), 0, -sx * 0.35)
    return p


def g_messi():
    p = messi()
    p.root.scale = (1, 1, 1)
    return _alto(gladiador(p, (52, 116, 196)), 1.70)


def g_cr7():
    p = cr7()
    p.root.scale = (1, 1, 1)
    return _alto(gladiador(p), 1.87)


def romano(n, tunica, pelo="raya", pc=(50, 34, 24), piel=(232, 188, 152), alto=1.76):
    """Túnica hasta la rodilla, cinturón y sandalias."""
    p = Personaje(n, kit=tunica, num="", pelo=pelo, pelo_col=pc, piel=piel, pantalon=tunica, medias=piel, ribete=(150, 40, 34)).build()
    tela = _mat(n + "_tunica", tunica, 0.8, 0.0)
    o = _torno(n + "_falda", [(0.3, 0.78), (0.35, 0.6), (0.4, 0.42), (0.385, 0.42), (0.33, 0.6)], tela, 32)
    attach(o, p.pelvis)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0.78), major_radius=0.325, minor_radius=0.03)
    c = bpy.context.active_object
    c.name, c.scale = n + "_cinto", (1, 0.88, 1)
    c.data.materials.append(_mat("cuero", (122, 72, 36), 0.7, 0.2))
    attach(c, p.torso)
    p.m_boot.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(122, 72, 36), 1)
    return _alto(p, alto)


def cesar():
    """Toga blanca con banda púrpura y corona de laurel."""
    p = romano("cesar", (248, 246, 238), "rapado", (90, 80, 74), (234, 194, 164), 1.8)
    c, R = HEAD_C, HEAD_R
    pur = _mat("purpura", (120, 26, 74), 0.6, 0.1)
    for i in range(9):
        u = i / 8
        a = math.radians(205 + 130 * u)
        sphere(f"banda{i}", (0.3 * math.cos(math.radians(200 + 140 * u)), 0.27 * math.sin(a) - 0.05, 1.42 - 0.62 * u), (0.075, 0.05, 0.075), pur, p.torso, 14, 8)
    oro = oro_m()
    for i in range(22):
        a = math.radians(285 + 330 * i / 21)         # abierta por delante
        d = Vector((math.cos(a), math.sin(a), 0))
        s = sphere(f"laurel{i}", c + d * (R + 0.03) + Vector((0, 0, 0.17 + 0.03 * (i % 2))), (0.028, 0.075, 0.04), oro, p.neck, 10, 6)
        s.rotation_euler = (0.5 if i % 2 else -0.4, 0, a)
    return p


class Leon:
    """León de dibujos: pivota el tronco (para los abdominales), la cabeza, las patas y la cola. Mira a −y con yaw 0."""

    def __init__(self, n="leon", s=1.0):
        piel, mel = _mat("leon_piel", (238, 178, 82), 0.75, 0.1), _mat("leon_melena", (164, 82, 30), 0.8, 0.05)
        claro, negro = _mat("leon_claro", (252, 224, 168), 0.7, 0.1), _mat("leon_negro", (20, 14, 14), 0.2, 0.7)
        blanco = _mat("leon_blanco", (252, 252, 252), 0.2, 0.6)
        r = self.root = pivot(n, (0, 0, 0))
        cu = self.cuerpo = pivot(n + "_cuerpo", (0, 0.45, 0.72), r)
        sphere(n + "_grupa", (0, 0.5, 0.74), (0.3, 0.42, 0.31), piel, cu)
        tr = self.tronco = pivot(n + "_tronco", (0, 0.42, 0.72), cu)
        sphere(n + "_pecho", (0, -0.12, 0.78), (0.33, 0.52, 0.34), piel, tr)
        sphere(n + "_barriga", (0, 0.05, 0.66), (0.25, 0.5, 0.26), claro, tr)
        ca = self.cabeza_ = pivot(n + "_cabeza", (0, -0.5, 1.02), tr)
        c = Vector((0, -0.72, 1.22))
        sphere(n + "_craneo", c, (0.37, 0.35, 0.35), piel, ca, 40, 24)
        for anillo, (k, rad, tam, dy) in enumerate(((15, 0.4, 0.17, 0.1), (17, 0.47, 0.19, 0.26), (12, 0.34, 0.24, 0.42))):
            for i in range(k):
                a = 2 * math.pi * (i + 0.5 * (anillo % 2)) / k
                sphere(f"{n}_mel{anillo}_{i}", c + Vector((math.cos(a) * rad, dy, math.sin(a) * rad)), (tam, tam * 0.85, tam), mel, ca, 14, 8)
        for sx in (-1, 1):
            sphere(f"{n}_oreja{sx}", c + Vector((sx * 0.3, -0.02, 0.33)), (0.1, 0.06, 0.1), piel, ca)
            sphere(f"{n}_ojo{sx}", c + Vector((sx * 0.135, -0.29, 0.1)), (0.1, 0.075, 0.12), blanco, ca)
            sphere(f"{n}_morro{sx}", c + Vector((sx * 0.085, -0.35, -0.12)), (0.12, 0.09, 0.09), claro, ca)
        self.pup = {sx: sphere(f"{n}_pup{sx}", c + Vector((sx * 0.12, -0.355, 0.1)), (0.045, 0.03, 0.055), negro, ca) for sx in (-1, 1)}
        self.pup0 = {sx: o.location.copy() for sx, o in self.pup.items()}
        self.ceja = {sx: cube(f"{n}_ceja{sx}", c + Vector((sx * 0.14, -0.33, 0.26)), (0.1, 0.03, 0.028), mel, ca, bevel=0.01) for sx in (-1, 1)}
        self.ceja0 = {sx: o.location.copy() for sx, o in self.ceja.items()}
        sphere(n + "_nariz", c + Vector((0, -0.43, -0.05)), (0.07, 0.045, 0.05), negro, ca)
        self.boca = sphere(n + "_boca", c + Vector((0, -0.335, -0.23)), (0.11, 0.05, 0.03), _mat("leon_boca", (110, 20, 26), 0.6, 0.1), ca)
        self.pata = {}
        for nom, x, y, pa in (("dI", -0.19, -0.35, tr), ("dD", 0.19, -0.35, tr), ("tI", -0.18, 0.62, cu), ("tD", 0.18, 0.62, cu)):
            h = pivot(f"{n}_pata{nom}", (x, y, 0.62), pa)
            limb(f"{n}_pierna{nom}", (x, y, 0.62), (x, y, 0.12), 0.1, piel, h, r2=0.085)
            sphere(f"{n}_zarpa{nom}", (x, y - 0.05, 0.08), (0.115, 0.15, 0.08), piel, h)
            self.pata[nom] = h
        co = self.cola = pivot(n + "_cola", (0, 0.88, 0.85), cu)
        limb(n + "_cola1", (0, 0.88, 0.85), (0, 1.25, 1.1), 0.04, piel, co)
        limb(n + "_cola2", (0, 1.25, 1.1), (0, 1.4, 1.45), 0.036, piel, co)
        sphere(n + "_borla", (0, 1.42, 1.55), (0.1, 0.1, 0.15), mel, co)
        r.scale = (s, s, s)

    def en(self, f, loc, yaw=0.0, pitch=0.0):
        """pitch π: panza arriba."""
        key(self.root, f, location=Vector(loc), rotation_euler=(0, 0, yaw))
        key(self.cuerpo, f, rotation_euler=(pitch, 0, 0))

    def cara(self, f, tipo="enfadado", mira=(0, 0)):
        tilt, dz, h, w = {"enfadado": (0.5, -0.02, 0.09, 0.13), "sorpresa": (-0.3, 0.06, 0.1, 0.07), "feliz": (-0.1, 0.03, 0.05, 0.12)}[tipo]
        for sx in (-1, 1):
            key(self.ceja[sx], f, location=self.ceja0[sx] + Vector((0, 0, dz)), rotation_euler=(0, sx * tilt, 0))
            key(self.pup[sx], f, location=self.pup0[sx] + Vector((mira[0] * 0.04, 0, mira[1] * 0.05)))
        key(self.boca, f, scale=(w, 0.05, h))

    def cabeza(self, f, yaw=0.0, pitch=0.0, roll=0.0):
        key(self.cabeza_, f, rotation_euler=(pitch, roll, yaw))

    def patas(self, f, dI=0.0, dD=0.0, tI=0.0, tD=0.0):
        for k, v in (("dI", dI), ("dD", dD), ("tI", tI), ("tD", tD)):
            key(self.pata[k], f, rotation_euler=(v, 0, 0))

    def corre(self, f0, f1, a, b, yaw, ciclo=9, amp=0.7):
        a, b = Vector(a), Vector(b)
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(1, f1 - f0)
            ph = 2 * math.pi * (f - f0) / ciclo
            self.en(f, a.lerp(b, u) + Vector((0, 0, 0.09 * abs(math.sin(ph / 2)))), yaw)
            if (f - f0) % 2 == 0 or f == f1:
                self.patas(f, amp * math.sin(ph), amp * math.sin(ph + 0.5), -amp * math.sin(ph), -amp * math.sin(ph + 0.5))
        self.patas(f1 + 3)


def duo(f1):
    a, b = g_messi(), g_cr7()
    for p, x in ((a, 0.66), (b, -0.66)):
        de_pie(p, (x, Y, 0), math.pi)
        p.place((x, Y, 0), math.pi, f1)
    return a, b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Los dos de gladiadores en la arena, con el César detrás; el público bota."""
    t = T["gancho"]
    a, b = duo(F(dur) + 3)
    fg = F(t["gladiadores"])
    jarras(b, 1)
    b.expresion(1, "picaro")
    a.expresion(1, "sorpresa")
    a.cabeza(1, 0.55, -0.1)
    a.cabeza(F(0.45), 0.55, -0.1)
    a.cabeza(F(0.45) + 7, -0.55, -0.15)
    a.cabeza(fg + 2, -0.5, -0.15)
    a.cabeza(fg + 8, 0.0, 0.0)
    a.pose(1, shoulders=((-0.35, 0.7), (-0.35, -0.7)), elbows=(-1.0, -1.0))
    a.pose(fg + 8, shoulders=((-0.35, 0.8), (-0.35, -0.8)), elbows=(-1.2, -1.2))
    a.expresion(fg + 6, "feliz")
    b.cabeza(1, 0.0, 0.0)
    b.pose(fg, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    b.pose(fg + 7, shoulders=((0.25, 0.75), (-0.2, -2.35)), elbows=(-1.5, -0.15), lean=-0.06)       # puño en alto
    b.expresion(fg + 4, "grito")
    c = cesar()
    de_pie(c, PALCO + Vector((0, 0.35, 0)), math.pi)
    c.expresion(1, "enfadado")
    coliseo(brazos=0.5, botes=[(0.0, 99, 0.14)])
    cm = _planos(sc, [(26, [(1, *CAM0), (F(dur), (-0.1, -1.0, 1.35), (0.0, Y, 2.1))])])
    temblor(cm, fg + 6, 6, 0.02, 11)


def s_coliseo(sc, dur):
    """La cámara gira por la grada y sube; el contador llega a 50.000."""
    t = T["coliseo"]
    f0, f1 = F(t["cincuenta"] - 0.55), F(t["cincuenta"] + 0.25)
    contador("aforo", ("5.000", "15.000", "30.000", "50.000"), f0, f1, (0, -9.0, 6.75), 1.25)
    a, b = duo(F(dur) + 3)
    for p, s in ((a, 1), (b, -1)):
        p.place((s * 0.72, -4.2, 0), s * -0.25, 1)
        p.place((s * 0.72, -4.2, 0), s * -0.25, F(dur) + 3)
        p.cabeza(1, 0.35 * s, -0.4)
        p.cabeza(F(dur) // 2, -0.35 * s, -0.45)
        p.cabeza(F(dur), 0.0, -0.45)
    c = cesar()
    de_pie(c, PALCO + Vector((0, 0.35, 0)), math.pi)
    coliseo(brazos=0.6, botes=[(0.0, t["cincuenta"], 0.1), (t["cincuenta"], 99, 0.26)])
    cm = _planos(sc, [(30, [(1, (2.6, 2.0, 1.0), (-2.2, -12.0, 4.6)), (f0, (0.7, 1.9, 1.0), (-0.3, -12.0, 4.9)), (F(dur), (0.2, 1.6, 1.0), (0.0, -12.0, 5.1))])])
    temblor(cm, f1 + 1, 7, 0.05, 21)


def s_harpastum(sc, dur):
    """Uno lanza la pelota de cuero, el otro la coge y un tercero se lo lleva por delante."""
    t = T["harpastum"]
    fe = F(t["empujones"] + 0.1)
    a, b, c = (romano("rom_a", (236, 224, 196), "raya"), romano("rom_b", (186, 60, 44), "rizos", (40, 28, 20), (206, 154, 116)),
               romano("rom_c", (236, 224, 196), "calvo", (60, 40, 30), (236, 196, 166), 1.86))
    pa, pb = Vector((0.85, Y - 0.2, 0)), Vector((-0.55, Y, 0))
    for p, q, yaw in ((a, pa, math.pi + 0.75), (b, pb, math.pi - 0.6)):
        de_pie(p, q, yaw)
        p.place(q, yaw, fe - 2)
        p.expresion(1, "feliz")
    pel = balon((0, 0, 0), 0.17)
    pel.name = "harpastum"
    cu = _mat("cuero_pelota", (150, 88, 44), 0.65, 0.2)
    for i in range(len(pel.data.materials)):
        pel.data.materials[i] = cu
    ma, mb = pa + Vector((-0.35, 0.42, 1.25)), pb + Vector((0.3, 0.45, 1.25))
    f = 1
    while f < fe - 14:                               # se la pasan
        for q, z in ((ma, 0), ((ma + mb) / 2, 0.75), (mb, 0), ((ma + mb) / 2, 0.75)):
            key(pel, f, location=q + Vector((0, 0, z)), rotation_euler=(f * 0.3, 0, f * 0.2))
            f += 7
    key(pel, f, location=mb)
    key(pel, max(f + 1, fe), location=mb)
    for p, d in ((a, 0), (b, 7)):
        for f in range(1, fe - 6, 14):
            p.pose(f + d, shoulders=((-1.25, 0.05), (-1.25, -0.05)), elbows=(-0.6, -0.6))
            p.pose(f + d + 5, shoulders=((-1.75, 0.1), (-1.75, -0.1)), elbows=(-0.2, -0.2))
    b.pose(fe - 2, shoulders=((-1.2, 0.05), (-1.2, -0.05)), elbows=(-0.9, -0.9))
    c.expresion(1, "enfadado")
    c.correr(max(1, fe - 16), fe, (-4.6, Y - 0.3, 0), tuple(pb + Vector((-0.98, -0.08, 0))), math.pi / 2, pasos_s=3.6, amp=1.1)
    c.place((-4.6, Y - 0.3, 0), math.pi / 2, 1)
    c.place(pb + Vector((-0.80, -0.14, 0)), math.pi / 2 + 0.1, fe + 4)        # choca y el otro sale despedido: no lo atraviesa
    c.place(pb + Vector((-0.10, -0.15, 0)), math.pi / 2 + 0.4, fe + 10)
    c.place(pb + Vector((0.05, -0.15, 0)), math.pi, fe + 17)
    c.reposo(fe + 9)
    jarras(c, fe + 17)
    c.expresion(fe + 12, "feliz")
    b.expresion(fe, "dolor")
    for df, dx, dy, z, r in ((0, 0.0, 0.0, 0.0, 0.0), (2, 0.02, 0.60, 0.30, -0.35), (4, 0.0, 0.98, 0.5, -0.9), (9, -0.2, 1.0, 0.45, -1.45), (13, -0.42, 1.0, 0.28, -1.57), (30, -0.4, 1.0, 0.28, -1.57)):
        key(b.root, fe + df, location=pb + Vector((dx, dy, z)), rotation_euler=(0, r, math.pi))
    b.pose(fe + 5, shoulders=((-2.2, 1.0), (-2.2, -1.0)), elbows=(-0.3, -0.3), hips=(-0.7, 0.3), knees=(0.8, 0.6))
    a.expresion(fe + 2, "sorpresa")
    a.cabeza(fe + 4, 0.0, 0.25)
    manos_cabeza(a, fe + 7)
    a.place(pa + Vector((0.22, -0.3, 0)), math.pi + 0.3, fe + 4)
    for df, q in ((4, (-0.1, -4.0, 2.4)), (10, (0.35, -3.2, 1.2)), (15, (0.5, -2.9, 0.17)), (20, (0.7, -2.6, 0.45)), (26, (0.9, -2.4, 0.17))):
        key(pel, fe + df, location=Vector(q), rotation_euler=(df * 0.4, 0, 0))
    coliseo(brazos=0.4, botes=[(t["empujones"], 99, 0.2)], palco=False)
    fh = F(t["harpastum"] - 0.05)
    cm = _planos(sc, [(28, [(1, (0.5, -1.0, 1.4), (0.12, Y, 1.75)), (fh - 1, (0.2, -1.2, 1.45), (0.12, Y, 1.8))]),
                      (26, [(fh, (-0.6, -1.2, 1.3), (0.1, Y, 1.7)), (fe, (-0.3, -0.9, 1.3), (0.1, Y, 1.7)), (F(dur), (0.1, -0.5, 1.4), (0.22, Y, 1.95))])])
    temblor(cm, fe + 1, 7, 0.06, 31)
    temblor(cm, fe + 13, 5, 0.03, 32)


def s_messi(sc, dur):
    """Se levanta la reja y sale el león; de perfil, la pelota le pasa entre las patas y Messi la recoge detrás."""
    t = T["messi"]
    fc, fk = F(t["messi"] - 0.05), F(t["cano"] - 0.3)
    l = Leon(s=1.25)
    l.cara(1, "enfadado")
    l.cabeza(1, 0.0, 0.1)
    fr = F(t["leon"] - 0.35)
    l.en(1, (0, -14.2, 0), math.pi)
    l.corre(fr, fc - 1, (0, -13.6, 0), (0.1, -5.6, 0), math.pi, ciclo=9)
    # de perfil: el león entra por la izquierda (+x) hacia Messi, a la derecha
    yaw = -math.pi / 2
    l.corre(fc, fk - 1, (3.2, Y - 0.2, 0), (1.05, Y - 0.2, 0), yaw, ciclo=9, amp=0.6)
    l.en(fk + 1, (0.95, Y - 0.2, 0), yaw)
    l.patas(fk + 1, -0.35, -0.35, 0.35, 0.35)
    l.en(F(dur) + 3, (0.9, Y - 0.2, 0), yaw)
    l.patas(F(dur) + 3, -0.35, -0.35, 0.35, 0.35)
    l.cabeza(fc, -0.5, 0.0)
    l.cabeza(fk, -0.5, 0.1)
    l.cabeza(fk + 6, -0.95, 0.3)                      # mira por debajo
    l.cara(fk, "enfadado")
    l.cara(fk + 4, "sorpresa", (0.2, -0.6))
    de_pie(cesar(), PALCO + Vector((0, 0.35, 0)), math.pi)
    p = g_messi()
    p.expresion(1, "picaro")
    m0 = Vector((-0.95, Y + 0.1, 0))
    p.place(m0 - Vector((0, 0, 12)), math.pi / 2, 1)
    p.place(m0 - Vector((0, 0, 12)), math.pi / 2, fc - 1)
    p.place(m0, math.pi / 2 + 0.45, fc)
    p.reposo(fc)
    p.pose(fk - 3, hips=(-0.2, 0.9), knees=(0.2, 1.3), shoulders=((-0.2, 1.0), (0.3, -1.1)), elbows=(-0.4, -0.4))
    p.pose(fk, hips=(-0.1, -0.7), knees=(0.15, 0.2), shoulders=((-0.3, 1.1), (0.2, -1.1)), elbows=(-0.4, -0.4), lean=-0.1)
    p.place(m0, math.pi / 2 + 0.45, fk)
    p.reposo(fk + 7)
    p.place(m0, math.pi, fk + 8)
    p.pose(fk + 12, shoulders=((0.05, 0.4), (-1.35, -0.5)), elbows=(-0.2, -0.2))          # lo señala
    p.cabeza(fk + 8, 0.0, 0.0)
    p.expresion(fk + 6, "feliz")
    p.place(m0, math.pi, F(dur) + 3)
    b = balon((0, 0, 0), 0.17)
    yb = Y - 0.2
    for f, x in ((1, -0.55), (fc - 1, -0.55)):
        key(b, f, location=Vector((x, yb, -12)))
    key(b, fc, location=Vector((-0.5, yb + 0.12, 0.17)))
    key(b, fk, location=Vector((-0.5, yb + 0.12, 0.17)), rotation_euler=(0, 0, 0))
    key(b, fk + 11, location=Vector((2.0, yb, 0.17)), rotation_euler=(0, 14, 0))
    key(b, F(dur) + 3, location=Vector((2.15, yb, 0.17)), rotation_euler=(0, 15, 0))
    coliseo(brazos=0.5, botes=[(t["cano"], 99, 0.24)], reja=[(1, 0.0), (max(2, fr - 4), 0.35), (fr + 4, 1.0)])
    cm = _planos(sc, [(30, [(1, (0.4, -5.0, 1.1), (0.0, -12.4, 1.6)), (fr + 4, (0.4, -4.0, 1.0), (0.0, -12.0, 1.5)), (fc - 1, (0.3, -1.4, 1.0), (0.05, -7.0, 1.25))]),
                      (24, [(fc, (0.05, -0.1, 0.9), (0.15, Y, 1.45)), (fk, (0.1, -0.2, 0.75), (0.2, Y, 1.35)), (F(dur), (0.2, -0.3, 0.8), (0.2, Y, 1.35))])])
    temblor(cm, fk + 1, 5, 0.03, 41)


def s_cristiano(sc, dur):
    """Cara a cara; el león se achanta y acaba haciendo abdominales mientras Cristiano los cuenta."""
    t = T["cristiano"]
    fl, fa = F(t["leon"]), F(t["abdominales"] - 0.35)
    de_pie(cesar(), PALCO + Vector((0, 0.35, 0)), math.pi)
    p = g_cr7()
    q = Vector((-0.75, Y - 0.2, 0))
    p.place(q, math.pi / 2 + 0.3, 1)
    jarras(p, 1)
    p.expresion(1, "enfadado")
    p.cabeza(1, 0.0, 0.15)
    p.place(q, math.pi / 2 + 0.3, fa - 1)
    l = Leon(s=1.2)
    l.en(1, (1.25, Y - 0.2, 0), -math.pi / 2)
    l.cara(1, "enfadado")
    l.cabeza(1, -0.45, 0.0)
    l.patas(1)
    l.cabeza(F(t["mira"]), -0.45, 0.0)
    l.cabeza(F(t["mira"]) + 7, -1.1, 0.05)             # mira a la cámara, asustado
    l.cara(F(t["mira"]), "enfadado")
    l.cara(F(t["mira"]) + 5, "sorpresa")
    l.en(fl, (1.3, Y - 0.2, 0), -math.pi / 2)
    # panza arriba, de perfil: el tronco sube y baja
    l.en(fa - 1, (1.35, Y - 0.2, 0), -math.pi / 2)
    base = Vector((-0.6, Y + 0.45, 0.0))
    key(l.root, fa - 1, scale=(1.2,) * 3)
    key(l.root, fa, scale=(0.95,) * 3)               # tumbado cabe entero en el plano
    l.en(fa, base + Vector((0, 0, -0.25)), -math.pi / 2, math.pi)
    l.en(F(dur) + 3, base + Vector((0, 0, -0.25)), -math.pi / 2, math.pi)
    l.patas(fa, 0.5, 0.5, 0.35, 0.35)
    l.cabeza(fa, -0.85, 0.0)
    l.cara(fa, "sorpresa")
    for i, f in enumerate(range(fa, F(dur) + 14, 7)):
        key(l.tronco, f, rotation_euler=(0.75 if i % 2 else 0.12, 0, 0))
    key(l.tronco, 1, rotation_euler=(0, 0, 0))
    key(l.tronco, fa - 1, rotation_euler=(0, 0, 0))
    p.place(Vector((-0.62, Y - 0.5, 0)), math.pi - 0.2, fa)
    p.cabeza(fa, -0.35, 0.2)
    p.expresion(fa, "feliz")
    for i, f in enumerate(range(fa, F(dur) + 10, 7)):
        p.pose(f, shoulders=((0.25, 0.75), (-1.2 if i % 2 else -1.6, -0.35)), elbows=(-1.5, -0.35))
    contador("abd", ("97", "98", "99", "100"), fa + 5, max(fa + 20, F(dur) - 14), (0.55, Y - 0.6, 2.7), 0.72)
    coliseo(brazos=0.4, botes=[(t["abdominales"], 99, 0.18)])
    cm = _planos(sc, [(26, [(1, (0.4, -0.5, 1.15), (0.15, Y, 1.55)), (F(t["mira"]) + 4, (0.25, -0.9, 1.25), (0.15, Y, 1.6)), (fa - 1, (0.2, -0.8, 1.25), (0.2, Y, 1.6))]),
                      (24, [(fa, (-0.1, -0.2, 1.1), (0.05, Y, 1.55)), (F(dur), (0.1, -0.6, 1.15), (0.05, Y, 1.6))])])
    temblor(cm, fa + 1, 5, 0.03, 51)


def s_cesar(sc, dur):
    """El César mueve el pulgar arriba y abajo; corte a los dos mirando a la cámara, como en el gancho."""
    t = T["cesar"]
    fq = F(t["quien"] - 0.05)
    c = cesar()
    q = PALCO + Vector((0, 0.35, 0))
    de_pie(c, q, math.pi)
    c.expresion(1, "picaro")
    c.expresion(F(t["decide"]), "enfadado")
    c.pose(1, shoulders=((0.05, 0.15), (-1.45, -0.3)), elbows=(-0.2, -0.1))
    c.pose(F(dur) + 3, shoulders=((0.05, 0.15), (-1.45, -0.3)), elbows=(-0.2, -0.1))
    c.cabeza(1, 0.0, 0.1)
    # puño grande con pulgar, delante de la mano
    piel = c.m_skin
    r = _vacio("pulgar_r")
    sphere("puno", (0, 0, 0), (0.2, 0.19, 0.17), piel, r)
    for i in range(4):
        sphere(f"nudillo{i}", (-0.12 + 0.08 * i, 0.15, 0.02), (0.055, 0.07, 0.1), piel, r)
    limb("pulgar", (0, 0.02, 0.1), (0, 0.02, 0.36), 0.07, piel, r, r2=0.062)
    mano = q + Vector((-0.42, 0.85, 1.42))
    for i, f in enumerate(range(1, F(dur) + 9, 8)):
        g = (1.57, 0.55, 1.57, 2.55)[i % 4]
        key(r, f, location=mano, rotation_euler=(0, -g, 0))
    a, b = duo(F(dur) + 3)
    for p in (a, b):
        x = p.root.location.x
        for f, dz in ((1, -12), (fq - 1, -12), (fq, 0)):
            p.place((x, Y, dz), math.pi, f)
        p.cabeza(fq, 0.0, 0.0)
    a.expresion(fq, "sorpresa")
    b.expresion(fq, "enfadado")
    a.pose(fq, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    jarras(b, fq)
    fm, fc = F(t["messi"]), F(t["cristiano"])
    a.pose(fm - 3, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    a.pose(fm + 3, shoulders=((0.05, 0.3), (-0.5, -0.25)), elbows=(-0.2, -1.9))             # se señala
    a.expresion(fm + 2, "feliz")
    b.cabeza(fc - 3, 0.0, 0.0)
    b.cabeza(fc + 3, 0.0, -0.12)
    b.expresion(fc + 2, "picaro")
    a.pose(F(dur) - 8, shoulders=((0.05, 0.3), (-0.5, -0.25)), elbows=(-0.2, -1.9))
    a.pose(F(dur), shoulders=((-0.35, 0.7), (-0.35, -0.7)), elbows=(-1.0, -1.0))
    a.cabeza(F(dur) - 8, 0.0, 0.0)
    a.cabeza(F(dur), 0.55, -0.1)
    a.expresion(F(dur) - 3, "sorpresa")
    coliseo(brazos=0.6, botes=[(0.0, 99, 0.14)])
    _planos(sc, [(38, [(1, (-0.5, -7.8, 3.3), tuple(q + Vector((-0.1, 0, 1.5)))), (fq - 1, (-0.4, -8.4, 3.4), tuple(q + Vector((-0.12, 0, 1.55))))]),
                 (26, [(fq, (-0.15, -1.0, 1.35), (0.0, Y, 2.1)), (F(dur), *CAM0)])])


ESCENAS = {"gancho": s_gancho, "coliseo": s_coliseo, "harpastum": s_harpastum, "messi": s_messi, "cristiano": s_cristiano, "cesar": s_cesar}
TOMAS = {"cristiano": [(0.95, 2.233, "punch", "cr7")]}                    # de frente lo tapa el león
ROTULOS = {
    "gancho": [("GLADIADORES", "amarillo", T["gancho"]["gladiadores"], None)],
    "coliseo": [("EL COLISEO", "blanco", T["coliseo"]["coliseo"], T["coliseo"]["cincuenta"] - 0.12), ("50.000", "amarillo", T["coliseo"]["cincuenta"], None)],
    "harpastum": [("HARPASTUM", "amarillo", T["harpastum"]["harpastum"], T["harpastum"]["empujones"] - 0.1), ("¡ROJA!", "rojo", T["harpastum"]["empujones"] + 0.35, None)],
    "messi": [("¡UN LEÓN!", "rojo", T["messi"]["leon"], T["messi"]["messi"] - 0.17), ("¡CAÑO!", "amarillo", T["messi"]["cano"], None)],
    "cristiano": [("¿QUÉ MIRAS?", "blanco", T["cristiano"]["mira"], T["cristiano"]["leon"] - 0.1), ("ABDOMINALES", "amarillo", T["cristiano"]["abdominales"], None)],
    "cesar": [("¿MESSI O CR7?", "amarillo", T["cesar"]["messi"], None)],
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
