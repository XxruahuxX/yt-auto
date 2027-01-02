"""«¿Y si Neymar nunca se hubiera lesionado?»: comedia con un dato.

Escenas: gancho (revienta la escayola), partidos (240 en el banquillo), goles (de 457 a 600 sobre una montaña de balones),
medico (en la playa), rodar (Messi y Cristiano lo saltan) y cierre (Balón de Oro en el pie: vuelve la escayola).

Datos: 240 partidos perdidos por lesión (Transfermarkt, vía Soccerway); 457 goles en 764 partidos (FutDados, 25-jun-2026).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_neymar SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_neymar --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/176_neymar_sin_lesiones.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(neymar=0.53, nunca=0.95, lesionado=1.75),
    "partidos": dict(perdido=0.29, doscientos=0.67, partidos=1.77),
    "goles": dict(ellos=0.23, seiscientos=1.05, goles=1.71),
    "medico": dict(medico=0.35, playa=1.25),
    "rodar": dict(rodar=0.73, igual=1.75),
    "cierre": dict(balon=0.53, si=1.29, no=1.53),
}

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import attach, cube, key, limb, pivot, sphere
    from .escenario import balon, cesped, cielo
    from .famosos import NEYMAR, gafas
    from .personaje import HEAD_C, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import cr7
    from .video_barca import visible
    from .video_dieces import messi
    from .video_fusion import balon_dorado
    from .video_iberia import _mat, de_pie
    from .video_leyendas import contador
    from .video_madrid import porteria
    from .video_maldicion import confeti_desde, temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
Y = -6.0
R_BAL = 0.17


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ decorado y personajes
def cielo_azul():
    cielo(sol_elev=32)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)


def campo(brazos=0.45, botes=()):
    cielo_azul()
    cesped()
    vt.publico([(252, 214, 30), (0, 140, 70), (252, 214, 30), (30, 80, 190), (252, 214, 30), (250, 250, 252), (0, 140, 70), (252, 214, 30)],
               ((20, 60, 150), (30, 84, 180), (16, 44, 110)), brazos=brazos, botes=list(botes))


def ney():
    return _alto(NEYMAR("ney"), 1.75)


def escayola(p, lado="R"):
    """Escayola en la pierna y venda en la cabeza. Se crea antes de colocar al personaje; devuelve las piezas."""
    m = _mat("yeso", (248, 246, 240), 0.95, 0.0)
    k = p.knee[lado].matrix_world.translation.copy()
    ps = [limb("yeso_pierna", k + Vector((0, 0, 0.12)), k + Vector((0, 0, -0.24)), 0.128, m, p.knee[lado], r2=0.115, caps=False),
          sphere("yeso_tapa", tuple(k + Vector((0, 0, 0.12))), (0.128, 0.128, 0.04), m, p.knee[lado]),
          sphere("yeso_pie", tuple(k + Vector((0, -0.05, -0.27))), (0.13, 0.19, 0.11), m, p.knee[lado])]
    for i, (dz, col) in enumerate(((0.04, (226, 60, 60)), (-0.07, (60, 130, 220)), (-0.17, (60, 170, 90)))):       # garabatos de los compañeros
        for j in range(3):
            ps.append(sphere(f"firma{i}{j}", tuple(k + Vector((-0.05 + 0.05 * j, -0.122 + 0.012 * abs(j - 1), dz + 0.018 * (j % 2)))), (0.022, 0.012, 0.012),
                             _mat(f"rotu{i}", col, 0.6, 0.0), p.knee[lado], seg=10, rings=6))
    bpy.ops.mesh.primitive_torus_add(location=tuple(HEAD_C + Vector((0, 0.0, 0.2))), major_radius=0.325, minor_radius=0.05, rotation=(0.12, 0, 0))
    v = bpy.context.active_object
    v.name, v.scale = "venda", (1.0, 1.0, 1.5)
    v.data.materials.append(m)
    attach(v, p.neck)
    ps.append(v)
    return ps


def muleta(nombre, x, y):
    """Muleta de pie en (x, y); la raíz está en el apoyo de la axila."""
    al = _mat("aluminio", (200, 206, 216), 0.25, 0.6)
    go = _mat("goma_m", (40, 42, 50), 0.7, 0.1)
    r = pivot(nombre, (0, 0, 0))
    for s in (-1, 1):
        limb(f"{nombre}_a{s}", (0, 0.07 * s, 0), (0, 0.07 * s, -0.75), 0.018, al, r, verts=12)
        limb(f"{nombre}_b{s}", (0, 0.07 * s, -0.75), (0, 0, -1.02), 0.018, al, r, verts=12)
    limb(f"{nombre}_c", (0, 0, -1.0), (0, 0, -1.2), 0.02, al, r, verts=12)
    limb(f"{nombre}_axila", (0, -0.1, 0.01), (0, 0.1, 0.01), 0.042, go, r, verts=14)
    limb(f"{nombre}_mano", (0, -0.07, -0.42), (0, 0.07, -0.42), 0.026, go, r, verts=12)
    limb(f"{nombre}_taco", (0, 0, -1.19), (0, 0, -1.25), 0.034, go, r, verts=12)
    r.location = (x, y, 1.27)
    return r


def con_muletas(p, f):
    p.pose(f, hips=(0.0, -0.18), knees=(0.05, 0.12), shoulders=((0.05, 0.2), (0.05, -0.2)), elbows=(-0.5, -0.5), lean=0.08)


def trozos(centro, n, f0, semilla=3, r=0.09):
    """Cachos de escayola que saltan en f0."""
    m = _mat("yeso", (248, 246, 240), 0.95, 0.0)
    rng = random.Random(semilla)
    c = Vector(centro)
    for i in range(n):
        o = cube(f"cacho{i}", (0, 0, -9), (r * rng.uniform(0.5, 1.1), 0.02, r * rng.uniform(0.5, 1.2)), m, bevel=0.01)
        v = Vector((rng.uniform(-2.2, 2.2), rng.uniform(0.2, 1.8), rng.uniform(1.8, 4.6)))
        w = [rng.uniform(-9, 9) for _ in range(3)]
        visible(o, f0)
        for f in range(f0, f0 + 40, 2):
            t = (f - f0) / FPS
            q = c + v * t + Vector((0, 0, -4.9 * t * t))
            q.z = max(q.z, 0.03)
            key(o, f, location=q, rotation_euler=[a * t for a in w])


def pelota(claves, nombre="pelota"):
    b = balon((0, 0, 0), R_BAL)
    b.name = nombre
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.4, 0, f * 0.15))
    return b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Muletas, escayola y venda. En «nunca» revienta todo y se pone a dar toques."""
    t = T["gancho"]
    fn = F(t["nunca"])
    p = ney()
    ye = escayola(p)
    p.place((0, Y, 0), math.pi, 1)
    p.expresion(1, "triste")
    con_muletas(p, 1)
    con_muletas(p, fn - 5)
    p.cabeza(1, 0.0, 0.25)
    p.cabeza(fn - 8, 0.0, 0.0)
    p.expresion(fn - 5, "sorpresa")
    p.pose(fn - 1, hips=(-0.6, -0.6), knees=(1.1, 1.1), shoulders=((-0.5, 0.2), (-0.5, -0.2)), elbows=(-1.4, -1.4), lean=0.3, pelvis_z=-0.14)
    for o in ye:
        visible(o, 1, fn)
    for s in (-1, 1):
        b = muleta(f"muleta{s}", 0.47 * s, Y - 0.02)
        q = b.location.copy()
        key(b, 1, location=q, rotation_euler=(0, 0.06 * s, 0))
        key(b, fn - 1, location=q, rotation_euler=(0, 0.06 * s, 0))
        for df, d, r in ((6, (0.9, -0.3, 0.9), 2.2), (12, (1.8, -0.6, 1.0), 4.4), (18, (2.7, -0.9, 0.3), 6.6)):
            key(b, fn + df, location=q + Vector((d[0] * s, d[1], d[2])), rotation_euler=(0.3 * r, r * s, 0))
    trozos((-0.15, Y + 0.12, 0.35), 16, fn)
    trozos((0, Y + 0.25, 2.1), 5, fn, 8, 0.06)
    p.expresion(fn, "grito")
    p.place((0, Y, 0), math.pi, fn - 1)
    p.place((0, Y, 0.42), math.pi, fn + 5)
    p.pose(fn + 5, hips=(0.3, -0.3), knees=(0.7, 0.7), shoulders=((-0.3, 2.3), (-0.3, -2.3)), elbows=(-0.3, -0.3))
    p.place((0, Y, 0), math.pi, fn + 11)
    p.reposo(fn + 12)
    p.expresion(fn + 12, "feliz")
    toques = [fn + 16 + 9 * i for i in range(8)]          # toques alternando pie
    cl = [(1, (-0.15, Y + 0.5, 6.0)), (fn + 4, (-0.15, Y + 0.5, 3.4))]
    for i, f in enumerate(toques):
        s = -1 if i % 2 == 0 else 1
        cl += [(f, (0.16 * s, Y + 0.46, 0.62)), (f + 4, (0.02 * s, Y + 0.48, 1.12))]
        a, r = (-0.95, 0.55), (0.0, 0.08)
        h, k = zip(*((r, a) if s < 0 else (a, r)))
        p.pose(f, hips=h, knees=k, shoulders=((0.1, 0.75), (0.1, -0.75)), elbows=(-0.4, -0.4), lean=0.05)
        p.pose(f + 5, shoulders=((0.1, 0.6), (0.1, -0.6)), elbows=(-0.4, -0.4))
        p.cabeza(f, 0.0, 0.28)
        p.cabeza(f + 4, 0.0, 0.12)
    pelota(cl)
    campo(botes=[(t["nunca"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.25, -2.7, 1.3), (0.0, Y, 1.42)), (F(dur), (-0.1, -2.5, 1.3), (0.0, Y, 1.45))])])
    temblor(cm, fn, 7, 0.045, 11)


def s_partidos(sc, dur):
    """Banquillo, pierna en alto; pasan días y noches, balones de lado a lado y el contador llega a 240."""
    t = T["partidos"]
    fd, fu = 6, F(t["doscientos"])
    p = ney()
    escayola(p)
    z = 0.62                                              # asiento
    ba = _mat("banco_m", (40, 70, 170), 0.35, 0.5)
    cube("banco", (0, Y - 0.12, z - 0.05), (0.95, 0.26, 0.05), ba, bevel=0.03)
    cube("banco_r", (0, Y - 0.42, z + 0.42), (0.95, 0.04, 0.24), ba, bevel=0.03)
    for s in (-1, 1):
        cube(f"banco_p{s}", (0.78 * s, Y - 0.2, 0.28), (0.04, 0.2, 0.28), _mat("banco_h", (220, 224, 232), 0.3, 0.5), bevel=0.01)
        cube(f"banco_t{s}", (0.78 * s, Y - 0.43, 0.6), (0.03, 0.03, 0.42), _mat("banco_h", (220, 224, 232), 0.3, 0.5), bevel=0.01)
    cube("taburete", (-0.15, Y + 0.42, 0.25), (0.2, 0.17, 0.25), _mat("taburete_m", (250, 206, 60), 0.5, 0.3), bevel=0.03)
    p.place((0, Y - 0.12, z + 0.09 - 0.62 * 1.75 / 1.8), math.pi, 1)
    p.pose(1, hips=(-1.45, -1.5), knees=(1.45, 0.05), shoulders=((-0.45, 0.1), (-0.45, -0.1)), elbows=(-1.5, -1.5), lean=0.25)
    p.pose(fu, hips=(-1.45, -1.5), knees=(1.45, 0.05), shoulders=((-0.45, 0.1), (-0.45, -0.1)), elbows=(-1.5, -1.5), lean=0.3)
    p.expresion(1, "triste")
    paso = 11
    for i, f0 in enumerate(range(-4, F(dur) + 4, paso)):  # balones que pasan por detrás; los sigue con la cabeza
        s = 1 if i % 2 else -1
        pelota([(f0, (-3.0 * s, Y - 1.6, 1.5)), (f0 + paso // 2, (0, Y - 1.6, 2.55)), (f0 + paso, (3.0 * s, Y - 1.6, 1.5))], f"pasa{i}")
        p.cabeza(max(1, f0 + 1), -0.5 * s, 0.05)
    m = muleta("muleta_b", 0.92, Y + 0.05)
    m.rotation_euler = (0.24, 0.0, 0)
    contador("n240", [1, 12, 27, 45, 68, 90, 113, 139, 162, 187, 208, 225, 240], fd, fu + 10, (0, Y - 0.3, 3.08), 0.85)
    campo(brazos=0.3)
    sol = bpy.data.objects["sol"]
    e = sol.data.energy
    for i, f in enumerate(range(1, fu + 12, 5)):          # día, noche, día...
        no = i % 2 == 1
        sol.data.energy = e * (0.12 if no else 1.0)
        sol.data.color = (0.55, 0.65, 1.0) if no else (1.0, 0.97, 0.9)
        sol.data.keyframe_insert("energy", frame=f)
        sol.data.keyframe_insert("color", frame=f)
        bg = sc.world.node_tree.nodes["Background"]
        bg.inputs[1].default_value = 0.03 if no else 0.2
        bg.inputs[1].keyframe_insert("default_value", frame=f)
    fin = fu + 14
    sol.data.energy, sol.data.color = e, (1.0, 0.97, 0.9)
    sol.data.keyframe_insert("energy", frame=fin)
    sol.data.keyframe_insert("color", frame=fin)
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[1].default_value = 0.2
    bg.inputs[1].keyframe_insert("default_value", frame=fin)
    cm = _planos(sc, [(28, [(1, (0.3, -2.3, 1.45), (0.0, Y, 1.75)), (F(dur), (-0.1, -1.9, 1.45), (0.0, Y, 1.8))])])
    temblor(cm, fu + 10, 6, 0.035, 21)


def s_goles(sc, dur):
    """Una montaña de balones le crece bajo los pies; el contador va de 457 a 600."""
    t = T["goles"]
    fs = F(t["seiscientos"])
    p = ney()
    raiz = pivot("monton", (0, 0, 0))
    r = 0.2
    base = balon((0, 0, 0), r)
    base.name = "gol0"
    capas, dz = 6, r * 1.42
    rng = random.Random(5)
    k = 0
    for c in range(capas):
        n = capas - c + 1
        for i in range(n):
            for j in range(n):
                if 0 < i < n - 1 and 0 < j < n - 1 and c < capas - 1:
                    continue                              # los de dentro no se ven
                o = base if k == 0 else base.copy()
                if k:
                    bpy.context.scene.collection.objects.link(o)
                o.name = f"gol{k}"
                o.parent = raiz
                o.location = ((i - (n - 1) / 2) * 2 * r, (j - (n - 1) / 2) * 2 * r, r + c * dz)
                o.rotation_euler = [rng.uniform(0, 6.28) for _ in range(3)]
                k += 1
    alto = r + (capas - 1) * dz + r * 0.92                # cima
    sube = [(1, 0.12), (6, 0.12), (fs, 0.86), (fs + 5, 1.04), (fs + 8, 1.0), (F(dur) + 3, 1.0)]
    for f, u in sube:
        key(raiz, f, location=Vector((0, Y - 0.3, -alto * (1 - u))))
        p.place((0, Y - 0.3, alto * u), math.pi, f)
    p.pose(1, hips=(-0.1, -0.1), knees=(0.2, 0.2), shoulders=((0.1, 0.9), (0.1, -0.9)), elbows=(-0.3, -0.3))
    p.expresion(1, "sorpresa")
    p.cabeza(1, 0.0, 0.35)
    for i, f in enumerate(range(6, fs, 6)):               # equilibrio
        g = 0.35 if i % 2 else -0.35
        p.pose(f, hips=(-0.15, -0.05), knees=(0.3, 0.2), shoulders=((0.1, 1.3 + g), (0.1, -1.3 + g)), elbows=(-0.2, -0.2), lean=0.08)
    p.cabeza(fs - 6, 0.0, 0.3)
    p.cabeza(fs, 0.0, 0.0)
    p.expresion(fs, "grito")
    p.pose(fs + 4, shoulders=((-0.2, 2.45), (-0.2, -2.45)), elbows=(-0.1, -0.1))
    p.pose(F(dur) + 3, shoulders=((-0.2, 2.3), (-0.2, -2.3)), elbows=(-0.2, -0.2))
    p.expresion(fs + 14, "feliz")
    zn = alto + 2.9
    vals = [457, 468, 483, 499, 512, 530, 546, 561, 578, 590, 600]
    f0, f1 = 5, fs + 2
    locs = []
    for i in range(len(vals)):                            # el número sube con él
        f = f0 + (f1 - f0) * i / (len(vals) - 1)
        u = 0.12 if f <= 6 else 0.12 + (0.86 - 0.12) * min(1, (f - 6) / (fs - 6))
        locs.append((0, Y - 0.35, zn - alto * (1 - u) if i < len(vals) - 1 else zn + 0.05))
    contador("n600", vals, f0, f1, locs, 0.8)
    campo(botes=[(t["seiscientos"], 99, 0.35)])
    porteria(Y - 3.0)
    confeti_desde((0, Y, 0), 2.2, alto + 3.4, 70, fs, F(dur) + 24, 761)
    z0, z1 = 0.12 * alto + 1.55, alto + 1.0
    cm = _planos(sc, [(28, [(1, (0.25, -2.2, 1.5), (0.0, Y, z0)), (fs, (0.1, -1.0, 2.3), (0.0, Y, z1)), (F(dur), (-0.1, -0.8, 2.3), (0.0, Y, z1))])])
    temblor(cm, fs + 2, 6, 0.04, 31)


def medico():
    p = Personaje("medico", kit=(250, 250, 252), num="", pelo="raya", pelo_col=(200, 200, 206), piel=(240, 196, 164), ojos=(70, 100, 130),
                  pantalon=(40, 170, 190), medias=(240, 196, 164), ribete=(40, 170, 190)).build()
    ro = _mat("cruz_roja", (226, 40, 48), 0.5, 0.2)
    for dims in ((0.075, 0.012, 0.024), (0.024, 0.012, 0.075)):
        cube("cruz", (0.0, -0.285, 1.12), dims, ro, p.torso, bevel=0.004)
    gafas(p, (20, 20, 26), 0.016)
    os_ = _mat("cristal_sol", (18, 18, 24), 0.08, 0.9)
    for sx in (-1, 1):
        sphere(f"cristal{sx}", (sx * 0.13, HEAD_C.y - 0.335, HEAD_C.z + 0.05), (0.108, 0.028, 0.108), os_, p.neck)
    fo = _mat("fonendo", (40, 44, 60), 0.4, 0.4)
    bpy.ops.mesh.primitive_torus_add(location=(0, -0.02, 1.47), major_radius=0.2, minor_radius=0.022, rotation=(0.45, 0, 0))
    o = bpy.context.active_object
    o.name = "fonendo_c"
    o.data.materials.append(fo)
    attach(o, p.torso)
    return _alto(p, 1.78)


def playa():
    """Arena, mar, palmera y sombrilla. No hay estadio."""
    cielo_azul()
    are = _mat("arena", (240, 208, 146), 0.95, 0.0)
    for nom, loc, esc, m in (("arena", (0, -4, 0), (60, 14, 1), are), ("mar", (0, -60, -0.02), (220, 100, 1), _mat("mar_m", (10, 104, 150), 0.6, 0.0)),
                             ("espuma", (0, -11.2, 0.012), (60, 0.5, 1), _mat("espuma_m", (250, 252, 255), 0.6, 0.0))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
        o = bpy.context.active_object
        o.name, o.scale = nom, esc
        o.data.materials.append(m)
    from . import decorado, fondos
    if fondos.activo():                              # arena con ondas, palmeras nuevas y cosas de playa
        bpy.data.objects["arena"].data.materials[0] = decorado.mat_arena("arena_playa", (232, 190, 122), (252, 224, 164))
        for i, (x, y, h, l) in enumerate(((-1.55, Y - 1.7, 4.3, 1.0), (3.3, -9.2, 4.8, -0.8), (-4.2, -9.8, 5.2, 0.5), (5.6, -10.2, 4.4, 0.6))):
            decorado.palmera(f"palma{i}", (x, y, 0), h, l, i + 2)
        roja, blanca = _mat("nevera_r", (226, 60, 52), 0.4, 0.4), _mat("nevera_b", (250, 250, 250), 0.45, 0.3)
        cube("nevera", (-0.95, Y + 0.05, 0.20), (0.30, 0.20, 0.20), roja, bevel=0.03)
        cube("nevera_t", (-0.95, Y + 0.05, 0.43), (0.32, 0.22, 0.05), blanca, bevel=0.03)
        toalla = cube("toalla", (2.0, Y - 1.3, 0.02), (0.42, 0.85, 0.012), _mat("toalla_m", (60, 170, 210), 0.95, 0.0), bevel=0.01)
        toalla.rotation_euler = (0, 0, 0.35)
        est = _mat("estrella_mar", (250, 130, 90), 0.8, 0.0)
        for k, (ex, ey) in enumerate(((0.55, Y + 1.15), (-1.35, Y + 0.95), (1.75, Y + 0.35))):
            for q in range(5):
                a = 2 * math.pi * q / 5 + k
                o = sphere(f"estrella_mar{k}{q}", (ex + 0.075 * math.cos(a), ey + 0.075 * math.sin(a), 0.03), (0.085, 0.034, 0.024), est, seg=14, rings=8)
                o.rotation_euler = (0, 0, a)
        return
    tr, ho = _mat("tronco", (150, 104, 62), 0.8, 0.0), _mat("hoja", (50, 160, 74), 0.5, 0.2)
    pts = [Vector((-1.55 + 0.05 * i * i * 0.35, Y - 1.7, 0.5 * i)) for i in range(9)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        limb(f"tronco{i}", a, b, 0.15 - 0.008 * i, tr, None, r2=0.12 - 0.008 * i)
    c = pts[-1]
    for i in range(9):
        an = 2 * math.pi * i / 9
        prev = c
        for j in range(1, 5):
            q = c + Vector((math.cos(an) * 0.42 * j, math.sin(an) * 0.42 * j, 0.28 * j - 0.13 * j * j))
            d = q - prev
            o = sphere(f"hoja{i}{j}", tuple((q + prev) / 2), (d.length * 0.62, 0.17 - 0.028 * j, 0.022), ho, seg=16, rings=8)
            o.rotation_euler = d.to_track_quat("X", "Z").to_euler()
            prev = q
    for i in range(3):
        sphere(f"coco{i}", tuple(c + Vector((0.14 * math.cos(2.1 * i), 0.14 * math.sin(2.1 * i), -0.12))), (0.1,) * 3, _mat("coco_m", (96, 60, 34), 0.7, 0.0), seg=16, rings=10)


def s_medico(sc, dur):
    """Tumbona, gafas de sol, coco con pajita. Brinda en «playa»."""
    t = T["medico"]
    fp = F(t["playa"])
    p = medico()
    yaw = math.pi - 0.62
    # coco en la mano
    e = p.el["R"]
    co = sphere("vaso", (0, 0, 0), (0.12, 0.12, 0.12), _mat("coco_v", (110, 186, 80), 0.5, 0.2), seg=24, rings=14)
    co.parent = e
    co.location = (0.03, -0.12, -0.33)
    pa = limb("pajita", (0, 0, 0), (0, 0, 0.2), 0.012, _mat("pajita_m", (240, 70, 90), 0.4, 0.2), None, verts=10)
    pa.parent = e
    pa.location, pa.rotation_euler = (0.03, -0.27, -0.27), (1.35, 0.0, 0)
    z = 0.4
    g = pivot("tumbona", (0, 0, 0))
    te, ma = _mat("tela_t", (244, 90, 80), 0.7, 0.0), _mat("madera_t", (196, 146, 92), 0.5, 0.3)
    cube("tum_asiento", (0, -0.62, z), (0.36, 0.78, 0.035), te, g, bevel=0.02)
    for i in range(4):
        cube(f"tum_raya{i}", (0, -1.2 + 0.36 * i, z + 0.004), (0.362, 0.07, 0.036), _mat("tela_b", (252, 250, 244), 0.7, 0.0), g, bevel=0.02)
    o = cube("tum_respaldo", (0, 0.44, z + 0.36), (0.36, 0.035, 0.5), te, g, bevel=0.02)
    o.rotation_euler = (-0.62, 0, 0)
    for sx in (-1, 1):
        cube(f"tum_lar{sx}", (0.38 * sx, -0.55, z - 0.02), (0.03, 0.9, 0.035), ma, g, bevel=0.01)
        for y in (-1.3, 0.1):
            cube(f"tum_pata{sx}{y}", (0.38 * sx, y, z / 2), (0.03, 0.03, z / 2), ma, g, bevel=0.01)
    g.location, g.rotation_euler = (0, Y, 0), (0, 0, yaw)
    p.place((0, Y, z + 0.11 - 0.62 * 1.78 / 1.8), yaw, 1)
    atras = (0.5, 2.55)                                   # mano izquierda detrás de la cabeza
    p.pose(1, hips=(-1.5, -1.62), knees=(0.05, 0.35), shoulders=(atras, (-0.5, -0.35)), elbows=(-1.9, -1.0), lean=-0.5)
    p.pose(fp - 5, hips=(-1.5, -1.62), knees=(0.05, 0.35), shoulders=(atras, (-0.5, -0.35)), elbows=(-1.9, -1.0), lean=-0.5)
    p.pose(fp + 3, hips=(-1.5, -1.62), knees=(0.05, 0.35), shoulders=(atras, (-1.0, -1.0)), elbows=(-1.9, -0.7), lean=-0.45)
    p.pose(F(dur) + 4, hips=(-1.5, -1.62), knees=(0.05, 0.35), shoulders=(atras, (-0.95, -0.95)), elbows=(-1.9, -0.8), lean=-0.45)
    p.expresion(1, "picaro")
    p.expresion(fp + 1, "feliz")
    p.cabeza(1, 0.1, 0.25)
    p.cabeza(fp, 0.35, 0.3)
    playa()
    px, py = 0.95, Y - 0.75                               # sombrilla
    _cilindro("palo_s", (px, py, 0), (px, py, 2.75), 0.03, _mat("palo_m", (250, 250, 250), 0.4, 0.3))
    for i in range(8):
        a0, a1 = math.pi / 4 * i, math.pi / 4 * (i + 1)
        me = bpy.data.meshes.new(f"gajo{i}")
        v = [(px, py, 2.85)] + [(px + 1.15 * math.cos(a), py + 1.15 * math.sin(a), 2.4) for a in (a0, (a0 + a1) / 2, a1)]
        me.from_pydata(v, [], [(0, 1, 2), (0, 2, 3)])
        me.materials.append(te if i % 2 else _mat("tela_b", (252, 250, 244), 0.7, 0.0))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"gajo{i}", me))
    _planos(sc, [(28, [(1, (0.35, -2.1, 1.3), (0.0, Y + 0.25, 1.15)), (F(dur), (0.0, -2.5, 1.35), (0.0, Y + 0.2, 1.25))])])


def s_rodar(sc, dur):
    """Rueda como una croqueta hacia la cámara; Messi y Cristiano lo oyen, se giran y lo saltan."""
    t = T["rodar"]
    fr = F(t["rodar"])
    y0, y1 = -13.5, -2.4
    f0, f1 = max(2, fr - 14), F(dur) + 6
    n = ney()
    k = 1.75 / 1.8
    eje = pivot("eje", (0, 0, 0))
    n.root.parent = eje
    n.root.location = (-1.12 * k, 0, 0)
    n.root.rotation_euler = (0, math.pi / 2, 0)
    n.pose(1, hips=(-0.1, 0.1), knees=(0.4, 0.2), shoulders=((-0.5, 0.05), (-0.5, -0.05)), elbows=(-1.5, -1.5))
    n.expresion(1, "dolor")
    zc = 0.4

    def y_ney(f):
        return y0 + (y1 - y0) * min(1, max(0, (f - f0) / (f1 - f0)))
    for f in range(1, f1 + 1):
        y = y_ney(f)
        key(eje, f, location=Vector((0, y, zc)), rotation_euler=(-(y - y0) / 0.4, 0, 0))
    yp = -6.4
    fs = next(f for f in range(1, f1 + 1) if y_ney(f) >= yp)      # pasa por debajo de ellos
    a, b = messi(), cr7()
    for p, s in ((a, 1), (b, -1)):
        x = 0.6 * s
        de_pie(p, (x, yp, 0), math.pi)
        p.expresion(1, "picaro")
        p.cabeza(1, 0.35 * s, 0.0)
        p.cabeza(fs - 13, 0.35 * s, 0.0)
        p.place((x, yp, 0), math.pi, fs - 13)
        p.place((x, yp, 0), math.pi + 0.75 * s, fs - 8)   # se giran hacia dentro, que es por donde viene rodando
        p.cabeza(fs - 8, 1.15 * s, 0.12)
        p.expresion(fs - 8, "sorpresa")
        p.place((x, yp, 0), math.pi, fs - 5)
        p.pose(fs - 4, hips=(-0.6, -0.6), knees=(1.1, 1.1), shoulders=((0.6, 0.35), (0.6, -0.35)), elbows=(-0.5, -0.5), lean=0.25, pelvis_z=-0.14)
        p.place((x, yp, 1.0), math.pi, fs)
        p.pose(fs, hips=(-0.9, -0.9), knees=(1.5, 1.5), shoulders=((-0.3, 1.9), (-0.3, -1.9)), elbows=(-0.3, -0.3))
        p.cabeza(fs, 0.0, 0.45)
        p.expresion(fs, "grito")
        p.place((x, yp, 0), math.pi, fs + 7)
        p.pose(fs + 8, hips=(-0.4, -0.4), knees=(0.8, 0.8), shoulders=((0.3, 0.5), (0.3, -0.5)), elbows=(-0.3, -0.3), lean=0.15, pelvis_z=-0.07)
        p.reposo(fs + 13)
        p.cabeza(fs + 10, 0.0, 0.3)
        p.expresion(fs + 10, "sorpresa")
    campo(botes=[(t["igual"], 99, 0.3)])
    cm = _planos(sc, [(28, [(1, (0.25, -2.6, 1.5), (0.0, yp, 1.35)), (F(dur), (-0.1, -2.3, 1.55), (0.0, yp, 1.3))])])
    temblor(cm, fs, 8, 0.02, 41)


def s_cierre(sc, dur):
    """Levanta el Balón de Oro, se le cae en el pie y vuelve a estar como en el gancho."""
    t = T["cierre"]
    fs, fn = F(t["si"]), F(t["no"])
    p = ney()
    ye = escayola(p)
    p.place((0, Y, 0), math.pi, 1)
    arriba = dict(shoulders=((-0.95, -0.12), (-0.95, 0.12)), elbows=(-0.6, -0.6))
    p.pose(1, **arriba)
    p.pose(fs - 3, **arriba)
    p.expresion(1, "feliz")
    p.cabeza(1, 0.0, 0.12)
    r = 0.24
    o = balon_dorado("balon_oro", (0, 0, 0), r)
    cima = Vector((0, Y + 0.6, 1.28))
    choque = Vector((-0.16, Y + 0.28, 0.2 + r))
    for f, q in ((1, cima), (fs - 2, cima), (fs + 2, cima + Vector((-0.04, 0.03, 0.06))), (fs + 9, choque), (fs + 14, Vector((-0.55, Y + 0.6, 0.62))),
                 (fs + 19, Vector((-0.85, Y + 0.75, r))), (F(dur) + 3, Vector((-1.0, Y + 0.8, r)))):
        key(o, f, location=q, rotation_euler=(0.1 * f, 0, 0))
    p.pose(fs + 3, shoulders=((-1.1, 0.35), (-1.1, -0.35)), elbows=(-0.7, -0.7))
    p.expresion(fs + 2, "sorpresa")
    p.cabeza(fs + 2, 0.0, -0.1)
    p.cabeza(fs + 8, 0.0, 0.4)
    fc = fs + 9
    p.place((0, Y, 0), math.pi, fc)
    p.reposo(fc)
    p.expresion(fc + 1, "dolor")
    fe = max(fc + 6, F(dur) - 14)                         # vuelve la escayola, siempre antes del corte
    coge = dict(hips=(0.05, -1.25), knees=(0.1, 1.5), shoulders=((-0.75, -0.25), (-0.85, 0.1)), elbows=(-0.75, -0.6), lean=0.3)
    for i, f in enumerate(range(fc + 4, fe - 3, 4)):      # a la pata coja
        p.place((0.05 * (i % 2), Y, 0.22 if i % 2 == 0 else 0.0), math.pi, f)
        p.pose(f, **coge)
        p.cabeza(f, 0.15 if i % 2 else -0.15, -0.1)
    p.place((0, Y, 0), math.pi, fe)
    con_muletas(p, fe + 1)
    con_muletas(p, F(dur) + 3)
    p.cabeza(fe + 2, 0.0, 0.25)
    p.expresion(fe + 2, "triste")
    for q in ye:
        visible(q, fe)
    trozos((-0.15, Y + 0.12, 0.35), 8, fe, 5, 0.05)
    for s in (-1, 1):
        b = muleta(f"muleta{s}", 0.47 * s, Y - 0.02)
        q = b.location.copy()
        for f, h in ((1, 5.0), (fe - 6, 5.0), (fe, 0.0), (F(dur) + 3, 0.0)):
            key(b, f, location=q + Vector((0, 0, h)), rotation_euler=(0, 0.06 * s, 0))
    campo(botes=[(t["balon"], t["si"], 0.35)])
    confeti_desde((0, Y, 0), 2.0, 4.2, 50, 1, F(dur) + 24, 771)
    cm = _planos(sc, [(28, [(1, (-0.15, -2.4, 1.5), (0.0, Y, 1.8)), (fs, (0.05, -2.3, 1.5), (0.0, Y, 1.8)), (F(dur), (0.25, -2.4, 1.5), (0.0, Y, 1.78))])])
    temblor(cm, fc, 7, 0.045, 51)
    temblor(cm, fe, 4, 0.03, 52)


ESCENAS = {"gancho": s_gancho, "partidos": s_partidos, "goles": s_goles, "medico": s_medico, "rodar": s_rodar, "cierre": s_cierre}
TOMAS = {"partidos": [(0.0, 0.62, "corto", "ney"), (0.62, 9.0, "base")],     # el contador no se tapa
         "rodar": [(0.0, 0.42, "base"), (0.42, 1.0, "picado", "ney"), (1.0, 1.36, "bajo", "ney"), (1.36, 9.0, "base")],   # se le ve venir
         "goles": [],                                                      # la montaña y el contador, siempre a la vista
         "cierre": []}                                                     # el Balón de Oro le cae en el pie: se tiene que ver
ROTULOS = {
    "gancho": [("¿SIN LESIONES?", "amarillo", T["gancho"]["nunca"], None)],
    "partidos": [("240 PARTIDOS FUERA", "rojo", T["partidos"]["doscientos"] + 0.4, None)],
    "goles": [("600 GOLES", "amarillo", T["goles"]["seiscientos"], None)],
    "medico": [("SU MÉDICO", "blanco", T["medico"]["medico"], None)],
    "rodar": [("¡CUIDADO!", "rojo", T["rodar"]["rodar"], None)],
    "cierre": [("¿BALÓN DE ORO?", "amarillo", T["cierre"]["balon"], T["cierre"]["si"] - 0.05), ("¿SÍ O NO?", "blanco", T["cierre"]["si"] + 0.02, None)],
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
