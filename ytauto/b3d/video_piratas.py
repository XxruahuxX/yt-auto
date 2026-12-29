"""«¿Y si los futbolistas fueran piratas?»: un papel para cada uno en el barco.

Escenas: gancho (el barco entero), capitan (Cristiano no suelta el timón), canon (Haaland chuta una bala), agua (Neymar cae él solo),
tesoro (Messi, andando) y cierre (dos barcos, a elegir; vuelve a verse el barco en el mar: enlaza con el gancho).

Dato: Cristiano, 41 años (5 de febrero de 1985). Lo demás es ficción. Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_piratas SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_piratas --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/184_piratas.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(futbolistas=0.59, piratas=1.59),
    "capitan": dict(cristiano=0.15, capitan=0.81, cuarenta=1.79, suelta=2.75, timon=3.13),
    "canon": dict(haaland=0.15, seria=0.55, canon=1.03),
    "agua": dict(neymar=0.15, caeria=0.65, agua=1.15, solito=1.73),
    "tesoro": dict(tesoro=0.47, encuentra=1.17, messi=1.45, andando=2.15),
    "cierre": dict(barco=0.69, subes=1.07, tu=1.31),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, dome, key, limb, mat, pivot, sphere, srgb
    from .escenario import cielo
    from .famosos import CR7, HAALAND, MBAPPE, MESSI, NEYMAR
    from .personaje import HEAD_C, HEAD_R
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_iberia import _mat, de_pie
    from .video_maldicion import copa_mundo, temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"gancho": [(0.60, 1.08, "corto", "ney"), (1.08, 1.56, "corto", "cr7"), (1.56, 9.0, "lateral", "mbappe")],
         "canon": [(0.0, 0.50, "corto", "haaland"), (0.50, 9.0, "base")],
         "cierre": [(0.64, 1.22, "corto", "cr7"), (1.22, 9.0, "corto", "messi")]}
YB = -7.6                                # eje del barco
CUB = 1.2                                # altura de la cubierta
CAS = 0.55                               # el castillo de popa, sobre la cubierta


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ mar y barco
def mar(y0=6.0):
    """Mar con olas que avanzan y sol de frente."""
    cielo(sol_elev=36)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=130, y_subdivisions=110, size=1, location=(0, y0 - 22, 0))
    o = bpy.context.active_object
    o.name, o.scale = "mar", (52, 44, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = _mat("mar_m", (8, 96, 150), 0.38, 0.15)
    o.data.materials.append(m)
    for q in o.data.polygons:
        q.use_smooth = True
    for i, (ex, ey, h, w, v) in enumerate(((True, False, 0.13, 1.5, 0.05), (False, True, 0.09, 1.1, 0.035), (True, True, 0.06, 0.7, 0.03))):
        md = o.modifiers.new(f"ola{i}", "WAVE")
        md.use_x, md.use_y, md.height, md.width, md.speed, md.narrowness = ex, ey, h, w, v, 1.6
        md.start_position_x, md.start_position_y = 22.0 + 3 * i, -16.0 - 2 * i
        md.time_offset, md.lifetime = -900, 0
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y0 - 140, -0.15))
    f = bpy.context.active_object
    f.name, f.scale = "mar_lejos", (600, 200, 1)
    f.data.materials.append(m)
    return o


def _malla(nombre, vs, fs, m, padre):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(v) for v in vs], [], fs)
    me.update()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    for q in me.polygons:
        q.use_smooth = True
    o.parent = padre
    return o


def barco(n, vela=(250, 244, 226), loc=(0, YB, 0), s=1.0, emblema="balon"):
    """Barco pirata de costado, proa a la derecha de la pantalla. La raíz está en la línea de flotación."""
    r = pivot(n, (0, 0, 0))
    ma, cl, os_ = _mat("casco", (128, 78, 44), 0.6, 0.15), _mat("tabla", (196, 142, 88), 0.65, 0.1), _mat("oscuro", (74, 44, 26), 0.7, 0.05)
    oro = _mat("oro_b", (246, 190, 50), 0.3, 0.6)
    N, L = 26, 2.9
    est = [-1 + 2 * i / N for i in range(N + 1)]

    def anc(t):
        return 0.95 * (1 - max(0.0, -t) ** 3.2) * (1 - 0.35 * max(0.0, t) ** 4) + 0.02

    def sube(t):                                          # arrufo: proa y popa más altas
        return 0.55 * max(0.0, -t) ** 2.2 + 0.25 * max(0.0, t) ** 3
    vs, fs = [], []
    for t in est:
        b, z = anc(t), sube(t)
        for y, h in ((1.0, CUB + z), (1.03, 0.75 + 0.6 * z), (0.86, 0.3), (0.5, -0.25), (-0.5, -0.25), (-0.86, 0.3), (-1.03, 0.75 + 0.6 * z), (-1.0, CUB + z)):
            vs.append((t * L * (1 - 0.1 * (h < 0.4)), y * b, h))
    for i in range(N):
        for k in range(7):
            a = i * 8 + k
            fs.append((a, a + 1, a + 9, a + 8))
    fs += [tuple(range(8)), tuple(range(N * 8, N * 8 + 8))[::-1]]
    _malla(n + "_casco", vs, fs, ma, r)
    cube(n + "_cub", (0, 0, CUB - 0.03), (L * 0.93, 0.86, 0.03), cl, r)
    for i in range(N):                                    # regala dorada y tablas
        for y in (-1, 1):
            a, b = est[i], est[i + 1]
            limb(f"{n}_reg{i}{y}", (a * L, y * anc(a), CUB + sube(a) + 0.02), (b * L, y * anc(b), CUB + sube(b) + 0.02), 0.05, oro, r, verts=10)
        a, b = est[i], est[i + 1]
        for h in (0.5, 0.85):
            limb(f"{n}_tab{i}{h}", (a * L, 1.0 * anc(a) + 0.005, h + 0.5 * sube(a)), (b * L, 1.0 * anc(b) + 0.005, h + 0.5 * sube(b)), 0.014, os_, r, verts=8)
    for i, x in enumerate((-1.3, -0.35, 0.6)):            # portillas con cañones
        cube(f"{n}_po{i}", (x, 0.95, 0.68), (0.17, 0.05, 0.15), os_, r, bevel=0.02)
        _cilindro(f"{n}_ca{i}", (x, 0.9, 0.68), (x, 1.2, 0.7), 0.08, _mat("hierro", (44, 46, 54), 0.35, 0.5), r, verts=20)
    # castillo de popa
    cube(n + "_cas", (2.12, 0, CUB + CAS / 2), (0.68, 0.82, CAS / 2), ma, r, bevel=0.03)
    cube(n + "_cas2", (2.12, 0, CUB + CAS), (0.72, 0.86, 0.035), cl, r, bevel=0.02)
    for x in (1.75, 2.12, 2.5):
        cube(f"{n}_ven{x}", (x, 0.825, CUB + CAS / 2), (0.11, 0.015, 0.13), mat("ventana_b", srgb(255, 214, 110), 0.3, emit=0.6), r, bevel=0.02)
    # palo, verga y vela
    limb(n + "_palo", (0, -0.2, CUB), (0, -0.2, 6.4), 0.1, os_, r, r2=0.06)
    limb(n + "_baup", (-2.6, 0, CUB + 0.45), (-3.6, 0, CUB + 1.15), 0.07, os_, r, r2=0.04)
    for z, w in ((5.75, 1.45), (3.75, 1.7)):
        limb(f"{n}_ver{z}", (-w, -0.1, z), (w, -0.1, z), 0.06, os_, r)
    nx, nz = 24, 18
    vs = [((-1.35 - 0.25 * (1 - j / nz) + (2.7 + 0.5 * (1 - j / nz)) * i / nx), 0.0 + 0.55 * math.sin(math.pi * i / nx) ** 0.8 * math.sin(math.pi * (0.12 + 0.8 * (1 - j / nz))), 3.8 + 1.9 * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
    v = _malla(n + "_vela", vs, fs, _mat("vela_" + n, vela, 0.85, 0.0), r)
    v.modifiers.new("g", "SOLIDIFY").thickness = 0.03
    ne = _mat("tinta_b", (34, 34, 42), 0.7, 0.0)
    if emblema == "balon":                                # balón y dos tibias
        bl = _mat("hueso_b", (34, 34, 42), 0.7, 0.0)
        for s_ in (-1, 1):
            limb(f"{n}_ti{s_}", (-0.5 * s_, 0.6, 4.42), (0.5 * s_, 0.6, 5.12), 0.05, bl, r)
            for e in (-1, 1):
                for d in (-0.05, 0.05):
                    sphere(f"{n}_th{s_}{e}{d}", (0.53 * s_ * e + d * 0.7, 0.6, 4.77 + 0.37 * e - d * e), (0.065,) * 3, bl, r, seg=14, rings=10)
        sphere(n + "_bal", (0, 0.58, 4.8), (0.34, 0.16, 0.34), _mat("blanco_b", (250, 250, 252), 0.5, 0.1), r, seg=32, rings=20)
        for i in range(6):
            a = 2 * math.pi * i / 5 + math.pi / 2
            q = (0, 0) if i == 5 else (0.24 * math.cos(a), 0.24 * math.sin(a))
            sphere(f"{n}_pe{i}", (q[0], 0.735 if i == 5 else 0.69, 4.8 + q[1]), (0.085 if i == 5 else 0.06, 0.02, 0.085 if i == 5 else 0.06), ne, r, seg=5, rings=6)
    # bandera
    vs = [(-0.02 + -0.95 * i / 10, -0.2 + 0.07 * math.sin(i * 0.9), 6.05 + 0.5 * j) for j in range(2) for i in range(11)]
    fs = [(i, i + 1, 12 + i, 11 + i) for i in range(10)]
    b = _malla(n + "_ban", vs, fs, ne, r)
    b.modifiers.new("g", "SOLIDIFY").thickness = 0.02
    r.location, r.scale = loc, (s,) * 3
    return r


def timon(q):
    """Rueda de timón de cara a la cámara. Devuelve el pivote que gira."""
    x, y, z = q
    ma, oro = _mat("oscuro", (74, 44, 26), 0.7, 0.05), _mat("oro_b", (246, 190, 50), 0.3, 0.6)
    limb("tim_pie", (x, y - 0.06, z), (x, y - 0.06, z + 0.85), 0.07, ma, None)
    r = pivot("timon", (0, 0, 0))
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0), major_radius=0.36, minor_radius=0.04, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object
    o.data.materials.append(ma)
    o.parent = r
    for i in range(8):
        a = i * math.pi / 4
        limb(f"tim_r{i}", (0, 0, 0), (0.52 * math.cos(a), 0, 0.52 * math.sin(a)), 0.024, ma, r)
        sphere(f"tim_b{i}", (0.54 * math.cos(a), 0, 0.54 * math.sin(a)), (0.045,) * 3, oro, r, seg=14, rings=10)
    sphere("tim_c", (0, 0.03, 0), (0.09, 0.05, 0.09), oro, r, seg=20, rings=12)
    r.location = (x, y, z + 0.9)
    return r


# ------------------------------------------------------------------ disfraces
def capitan(p, col=(30, 32, 42)):
    """Bicornio con ribete de oro y un balón."""
    m, oro = _mat("bicornio_" + p.n, col, 0.75, 0.0), _mat("oro_b", (246, 190, 50), 0.3, 0.6)
    z = HEAD_C.z + 0.27
    dome(p.n + "_som", (0, 0.02, z - 0.06), (HEAD_R + 0.0, HEAD_R + 0.02, 0.3), m, p.neck, "top")
    for i in range(13):                                   # ala levantada en arco
        a, b = -1 + 2 * i / 13, -1 + 2 * (i + 1) / 13
        h = [0.36 * (1 - abs(t) ** 2.0) + 0.0 for t in (a, b)]
        q = (a + b) / 2
        o = cube(f"{p.n}_ala{i}", (0.6 * q, -HEAD_R - 0.03 + 0.16 * q * q, z - 0.02 + (h[0] + h[1]) / 4), (0.05, 0.022, 0.06 + (h[0] + h[1]) / 4), m, p.neck, bevel=0.01)
        o.rotation_euler = (0, 0, 0.5 * q)
        limb(f"{p.n}_rib{i}", (0.6 * a, -HEAD_R - 0.035 + 0.16 * a * a, z + 0.04 + h[0]), (0.6 * b, -HEAD_R - 0.035 + 0.16 * b * b, z + 0.04 + h[1]), 0.022, oro, p.neck, verts=10)
    sphere(p.n + "_emb", (0, -HEAD_R - 0.06, z + 0.17), (0.09, 0.03, 0.09), _mat("blanco_b", (250, 250, 252), 0.5, 0.1), p.neck, seg=20, rings=12)
    sphere(p.n + "_emb2", (0, -HEAD_R - 0.085, z + 0.17), (0.035, 0.015, 0.035), _mat("tinta_b", (34, 34, 42), 0.7, 0.0), p.neck, seg=5, rings=6)


def panuelo(p, col):
    """Pañuelo anudado a un lado, con lunares."""
    m = _mat("panuelo_" + p.n, col, 0.85, 0.0)
    dome(p.n + "_pan", (0, 0.01, HEAD_C.z + 0.13), (HEAD_R + 0.05, HEAD_R + 0.06, HEAD_R + 0.02), m, p.neck, "top")
    bpy.context.view_layer.update()                       # el pelo de arriba se queda debajo del pañuelo
    inv = bpy.data.objects[p.n + "_pan"].matrix_world.inverted()
    for o in p.neck.children_recursive:
        if o.type == "MESH" and any(k in o.name for k in ("_flequillo", "_rizo", "_pelo", "_tupe")):
            ida = inv @ o.matrix_world
            vuelta = ida.inverted()
            for v in o.data.vertices:
                q = ida @ v.co
                if q.z > -0.12 and q.length > 0.94:
                    v.co = vuelta @ (q * (0.94 / q.length))
    sphere(p.n + "_nudo", (HEAD_R + 0.04, 0.05, HEAD_C.z + 0.16), (0.07,) * 3, m, p.neck, seg=16, rings=10)
    for k in (-1, 1):
        o = sphere(f"{p.n}_cola{k}", (HEAD_R + 0.12, 0.08 + 0.06 * k, HEAD_C.z + 0.04), (0.045, 0.03, 0.14), m, p.neck, seg=16, rings=10)
        o.rotation_euler = (0.2 * k, -0.45, 0)
    b = _mat("lunar", (250, 250, 252), 0.8, 0.0)
    for i in range(7):
        a, e = -1.2 + 0.4 * i, 0.55 + 0.35 * (i % 2)
        R = HEAD_R + 0.05
        sphere(f"{p.n}_lun{i}", (R * math.sin(a) * math.cos(e), -R * 1.01 * math.cos(a) * math.cos(e), HEAD_C.z + 0.13 + (HEAD_R + 0.02) * math.sin(e)), (0.032,) * 3, b, p.neck, seg=12, rings=8)


def parche(p, lado=1):
    n = _mat("parche_m", (24, 24, 30), 0.6, 0.1)
    sphere(f"{p.n}_par", (0.15 * lado, -HEAD_R - 0.05, HEAD_C.z + 0.06), (0.15, 0.035, 0.15), n, p.neck, seg=28, rings=16)


def reparto():
    d = solo(("cr7", "messi", "haaland", "ney", "mbappe"))
    return [d[k] for k in ("cr7", "messi", "haaland", "ney", "mbappe")]


def solo(quien):
    """Construye solo a los que salen en la escena: {nombre: personaje}."""
    d = {}
    if "cr7" in quien:
        d["cr7"] = CR7("cr7")
        capitan(d["cr7"])
    if "messi" in quien:
        d["messi"] = MESSI("messi")
        panuelo(d["messi"], (90, 170, 235))
    if "haaland" in quien:
        d["haaland"] = HAALAND("haaland")
        for m in (d["haaland"].m_skin, bpy.data.materials["haaland_parpado_m"]):      # al sol, su piel sale quemada
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(236, 180, 146)[:3], 1)
        panuelo(d["haaland"], (206, 40, 48))
    if "ney" in quien:
        d["ney"] = NEYMAR("ney")
        panuelo(d["ney"], (40, 150, 90))
        parche(d["ney"], -1)
    if "mbappe" in quien:
        d["mbappe"] = MBAPPE("mbappe")
        panuelo(d["mbappe"], (240, 240, 246))
    for n, a in (("cr7", 1.87), ("messi", 1.70), ("haaland", 1.95), ("ney", 1.76), ("mbappe", 1.78)):
        if n in d:
            _alto(d[n], a)
    return d


def vaiven(claves, amp=0.07, per=34):
    """El barco no se mueve: cabecea la cámara, que es más barato y se ve igual."""
    out = []
    (f0, a0, b0), (f1, a1, b1) = claves[0], claves[-1]
    for f in list(range(f0, f1, 6)) + [f1]:
        u = (f - f0) / max(1, f1 - f0)
        d = Vector((0, 0, amp * math.sin(2 * math.pi * f / per)))
        out.append((f, tuple(Vector(a0).lerp(Vector(a1), u) + d), tuple(Vector(b0).lerp(Vector(b1), u) + d * 1.5)))
    return out


def salpicon(nombre, q, f0, n=16, r=1.0, semilla=1):
    m = _mat("espuma_g", (236, 246, 252), 0.5, 0.2)
    from . import fx
    if fx.activos():                                      # espuma blanda, gotas y aro en el agua
        fx.algodon("espuma_g", (252, 254, 255), (168, 204, 236), 0.28, 0.45, 6.0)
        fx.onda((q[0], q[1], 0.06), f0, r * 1.5, 16, (236, 248, 255), 0.85)
        fx.gotas((q[0], q[1], q[2] + 0.1), f0, 26, 1.7 * r, (196, 230, 252), 24, semilla, 0.045)
    rng = random.Random(semilla)
    for i in range(n):
        o = sphere(f"{nombre}{i}", (0, 0, -9), (0.08,) * 3, m, None, seg=12, rings=8)
        a, v, k = rng.uniform(0, 6.28), rng.uniform(0.5, 1.3) * r, rng.uniform(0.5, 1.3)
        vz = rng.uniform(2.4, 4.6) * math.sqrt(r)
        for df in range(0, 22, 3):
            t = df / FPS
            z = vz * t - 4.9 * t * t
            key(o, f0 + df, location=Vector(q) + Vector((v * t * 1.6 * math.cos(a), v * t * 1.2 * math.sin(a), max(-0.3, z))), scale=(0.1 * k * r * (1 - df / 26),) * 3)
        visible(o, f0, f0 + 21)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """El barco entero con los cinco a bordo. En «piratas», grito de guerra."""
    t = T["gancho"]
    n = F(dur)
    fp = F(t["piratas"])
    c, m, h, ne, k = reparto()
    barco("barco")
    timon((1.75, YB + 0.25, CUB + CAS))
    s = (0.8,)
    for p, x, z in ((c, 2.15, CUB + CAS), (m, 0.95, CUB), (h, 0.05, CUB), (ne, -0.95, CUB), (k, -1.85, CUB)):
        p.root.scale = tuple(e * s[0] for e in p.root.scale)
        de_pie(p, (x, YB + 0.35, z), math.pi)
        p.expresion(1, "feliz")
        p.cabeza(1, 0.3 if p is not c else -0.3, 0.0)
        p.cabeza(fp - 2, 0.0, 0.0)
        p.pose(1, shoulders=((0.1, 0.35), (0.1, -0.35)), elbows=(-0.4, -0.4))
        p.pose(fp - 3, shoulders=((0.1, 0.35), (0.1, -0.35)), elbows=(-0.4, -0.4))
        p.expresion(fp, "grito")
        for i, f in enumerate(range(fp + 2, n + 6, 5)):
            u = i % 2
            p.pose(f, shoulders=((-0.3, 2.5 - 0.3 * u), (-0.3, -2.5 + 0.3 * u)), elbows=(-0.2, -0.2), knees=(0.2 * u, 0.2 * u))
            p.place((x, YB + 0.35, z + 0.1 * (1 - u)), math.pi, f)
        p.place((x, YB + 0.35, z), math.pi, fp - 1)
    mar()
    _planos(sc, [(28, vaiven([(1, (-0.5, 0.9, 2.7), (-0.05, YB, 2.95)), (n, (0.2, 0.2, 2.6), (0.05, YB, 2.85))]))])


def s_capitan(sc, dur):
    """Cristiano gira el timón. Mbappé alarga la mano: codazo y fuera."""
    t = T["capitan"]
    n = F(dur)
    fs = F(t["suelta"])
    d = solo(("cr7", "mbappe"))
    c, k = d["cr7"], d["mbappe"]
    barco("barco")
    z = CUB + CAS
    xt = 2.05
    ti = timon((xt, YB + 0.62, z))
    de_pie(c, (xt, YB + 0.02, z), math.pi)
    for i, f in enumerate(range(1, n + 8, 8)):
        u = i % 2
        key(ti, f, rotation_euler=(0, 0.5 if u else -0.5, 0))
        c.pose(f, shoulders=((-1.15 + 0.2 * u, 0.12), (-0.95 - 0.2 * u, -0.12)), elbows=(-0.35, -0.35), lean=0.08)
        c.cabeza(f, 0.12 if u else -0.12, 0.0)
    c.expresion(1, "picaro")
    c.expresion(F(t["cuarenta"]), "feliz")
    x0, x1 = xt - 1.95, xt - 1.04
    zk = CUB
    k.expresion(1, "picaro")
    ya = 0.62 * math.pi                                   # mira hacia Cristiano (izquierda de la pantalla)
    k.correr(1, F(t["cuarenta"]) - 6, (x0, YB + 0.3, zk), (x1, YB + 0.3, zk), ya, pasos_s=1.6, amp=0.45)
    fa = F(t["cuarenta"])
    k.pose(fa + 4, shoulders=((-1.75, 0.1), (0.1, -0.15)), elbows=(-0.1, -0.3), lean=0.25)
    k.cabeza(fa, 0.0, -0.3)
    k.pose(fs - 2, shoulders=((-1.85, 0.05), (0.1, -0.15)), elbows=(-0.05, -0.3), lean=0.32)
    k.place((x1, YB + 0.3, zk), ya, fs)
    # codazo
    c.pose(fs - 3, shoulders=((-1.1, 0.1), (-0.7, -0.4)), elbows=(-0.35, -1.6), lean=0.05)
    c.pose(fs, shoulders=((-1.1, 0.1), (-0.45, -1.35)), elbows=(-0.35, -1.9), lean=0.0)
    c.pose(fs + 4, shoulders=((-1.1, 0.1), (-0.6, -0.8)), elbows=(-0.35, -1.6), lean=0.03)
    c.expresion(fs - 2, "enfadado")
    c.cabeza(fs - 2, -0.7, 0.0)
    c.cabeza(fs + 10, 0.0, 0.0)
    c.expresion(fs + 9, "picaro")
    k.expresion(fs + 1, "grito")
    for df, x, zz, a in ((1, x1, 0.0, 0.0), (5, x1 - 0.6, 0.55, -0.7), (9, x1 - 1.3, 0.75, -1.7), (13, x1 - 2.0, 0.4, -2.9), (17, x1 - 2.7, 0.0, -4.0)):
        key(k.root, fs + df, location=Vector((x, YB + 0.3, zk + zz)), rotation_euler=(a, 0, ya))
    k.pose(fs + 6, hips=(-0.9, 0.2), knees=(0.7, 0.9), shoulders=((-0.6, 2.2), (-0.6, -2.2)), elbows=(-0.3, -0.3))
    mar()
    cm = _planos(sc, [(28, vaiven([(1, (1.75, -3.2, 3.4), (1.72, YB, 3.0)), (n, (1.65, -2.95, 3.35), (1.65, YB, 2.98))], 0.05))])
    temblor(cm, fs, 5, 0.04, 141)


def bala(nombre="bala", r=0.19):
    o = sphere(nombre, (0, 0, 0), (r,) * 3, _mat("hierro", (44, 46, 54), 0.35, 0.5), None, seg=28, rings=18)
    return o


def s_canon(sc, dur):
    """Haaland aparta el cañón, chuta la bala y hunde un barco lejano."""
    t = T["canon"]
    n = F(dur)
    fk = F(t["canon"]) - 1                                # golpeo
    h = solo(("haaland",))["haaland"]
    barco("barco")
    e = barco("enemigo", vela=(60, 62, 74), loc=(-5.5, -16.0, 0), s=0.8)
    x, y, z = -0.75, YB + 0.55, CUB
    yaw = -0.4 * math.pi                                  # hacia el fondo a la derecha
    dd = Vector((math.sin(yaw), -math.cos(yaw), 0))
    b = bala()
    q0 = Vector((x, y, z + 0.19)) + dd * 0.5
    q1 = Vector((-5.4, -15.2, 1.6))
    for f in range(1, n + 4, 1):
        if f <= fk:
            q = q0
        else:
            u = min(1.0, (f - fk) / 11)
            q = q0.lerp(q1, u) + Vector((0, 0, 2.2 * 4 * u * (1 - u)))
        key(b, f, location=q, rotation_euler=(-f * 0.5 if f > fk else 0, 0, 0))
    visible(b, 1, fk + 11)
    # carrerilla y chut
    h.expresion(1, "picaro")
    ini = Vector((x, y, z)) - dd * 0.75
    h.correr(1, fk - 5, tuple(ini), tuple(Vector((x, y, z)) - dd * 0.05), yaw, pasos_s=2.0, amp=0.8)
    p1 = Vector((x, y, z)) - dd * 0.02
    h.place(tuple(p1), yaw, fk - 4)
    h.pose(fk - 4, hips=(-0.2, 1.0), knees=(0.3, 1.5), shoulders=((-1.0, 0.8), (0.7, -0.6)), elbows=(-0.4, -0.4), lean=0.12)
    h.pose(fk, hips=(0.05, -0.75), knees=(0.2, 0.15), shoulders=((0.7, 0.8), (-1.0, -0.6)), elbows=(-0.4, -0.4), lean=-0.1)
    h.pose(fk + 4, hips=(0.1, -1.5), knees=(0.15, 0.2), shoulders=((0.8, 0.9), (-1.2, -0.7)), elbows=(-0.4, -0.4), lean=-0.22)
    h.pose(fk + 13, shoulders=((0.2, 0.6), (0.2, -0.6)), elbows=(-1.3, -1.3))
    h.expresion(fk - 3, "grito")
    h.place(tuple(p1), yaw, fk + 7)
    h.place(tuple(p1), math.pi - 0.1, fk + 14)            # se vuelve a cámara
    h.expresion(fk + 14, "picaro")
    h.cabeza(1, -0.5, 0.0)
    h.cabeza(fk + 6, -0.2, 0.0)
    h.cabeza(fk + 14, 0.0, 0.0)
    fi = fk + 11
    for i, (f, dz, a) in enumerate(((1, 0, 0), (fi, 0, 0), (fi + 5, 0.1, 0.3), (fi + 14, -1.6, 0.75), (fi + 26, -4.2, 1.0))):
        key(e, f, location=Vector((-5.5, -16.0, dz)), rotation_euler=(0, a, 0))
    salpicon("sal", (-5.4, -14.8, 0.2), fi, 22, 2.2, 4)
    m = _mat("humo_b", (240, 236, 226), 0.95, 0.0)
    from . import fx, vida
    nube = vida.activa() and fx.activos()
    if nube:                                              # humareda que se deshace en vez de bolas sueltas
        fx.polvo(q0 + Vector((0.1, 0.25, -0.1)), fk, n=13, r=0.62, talla=0.24, fps=FPS, semilla=5, a_mano=True)
    for i in range(0 if nube else 9):                     # fogonazo de humo en el golpeo
        o = sphere(f"humo{i}", (0, 0, -9), (0.1,) * 3, m, None, seg=16, rings=10)
        a = i * 0.7
        for df, r, k in ((0, 0.05, 0.6), (3, 0.35, 1.4), (8, 0.6, 1.1), (13, 0.75, 0.05)):
            key(o, fk + df, location=q0 + Vector((r * math.cos(a), 0.15 + 0.2 * r, r * math.sin(a) * 0.8 + 0.1)), scale=(0.16 * k,) * 3)
        visible(o, fk, fk + 13)
    mar()
    cm = _planos(sc, [(28, vaiven([(1, (0.5, -2.7, 2.75), (-0.75, YB, 2.35)), (n, (0.35, -2.5, 2.7), (-0.8, YB, 2.35))], 0.05))])
    temblor(cm, fk, 7, 0.06, 142)
    temblor(cm, fi, 6, 0.03, 143)


def loro(n="loro"):
    """Loro redondito: cuerpo, alas, pico y cola."""
    g = pivot(n, (0, 0, 0))
    ro, am, az = _mat("loro_r", (230, 40, 48), 0.6, 0.1), _mat("loro_a", (252, 200, 50), 0.5, 0.2), _mat("loro_z", (40, 110, 220), 0.6, 0.1)
    sphere(n + "_c", (0, 0, 0), (0.13, 0.13, 0.17), ro, g, seg=24, rings=16)
    sphere(n + "_h", (0, -0.05, 0.19), (0.11,) * 3, ro, g, seg=24, rings=16)
    sphere(n + "_p", (0, -0.17, 0.17), (0.045, 0.06, 0.05), am, g, seg=16, rings=10)
    for s in (-1, 1):
        sphere(f"{n}_o{s}", (0.05 * s, -0.135, 0.22), (0.032,) * 3, _mat("blanco_b", (250, 250, 252), 0.5, 0.1), g, seg=14, rings=10)
        sphere(f"{n}_q{s}", (0.053 * s, -0.16, 0.22), (0.015,) * 3, _mat("tinta_b", (34, 34, 42), 0.7, 0.0), g, seg=10, rings=8)
    o = sphere(n + "_t", (0, 0.14, -0.2), (0.05, 0.05, 0.17), az, g, seg=16, rings=10)
    o.rotation_euler = (0.5, 0, 0)
    al = []
    for s in (-1, 1):
        w = pivot(f"{n}_w{s}", (0.1 * s, 0.0, 0.06))
        bpy.context.view_layer.update()
        q = sphere(f"{n}_a{s}", (0.27 * s, 0.02, 0.05), (0.19, 0.09, 0.03), az, w, seg=18, rings=10)
        del q
        w.parent = g
        al.append((s, w))
    return g, al


def s_agua(sc, dur):
    """El loro le roza con una pluma: Neymar se lleva la mano a la cara, rueda por la cubierta y cae al mar."""
    t = T["agua"]
    n = F(dur)
    fr = F(t["caeria"]) - 4                               # le roza
    fs = F(t["agua"]) + 5                                 # toca el agua
    ne = solo(("ney",))["ney"]
    barco("barco")
    g, al = loro()
    x, y, z = 0.55, YB + 0.45, CUB
    for f, q in ((1, (-1.7, y + 0.2, z + 2.5)), (fr, (x - 0.52, y + 0.15, z + 1.75)), (fr + 6, (x - 0.75, y - 0.1, z + 2.4)), (fr + 14, (x - 0.1, y - 0.5, z + 2.75)), (n + 2, (x - 0.1, y - 0.5, z + 2.7))):
        key(g, f, location=q, rotation_euler=(0, 0, math.pi + (0.9 if f < fr + 2 else 0.0)))
    for i, f in enumerate(range(1, n + 6, 2)):
        for s, w in al:
            key(w, f, rotation_euler=(0, (0.7 if i % 2 else -0.5) * s, 0))
    de_pie(ne, (x, y, z), math.pi)
    ne.expresion(1, "picaro")
    ne.cabeza(1, -0.3, 0.0)
    ne.pose(1, shoulders=((0.2, 0.65), (0.2, -0.65)), elbows=(-1.4, -1.4))
    ne.pose(fr - 1, shoulders=((0.2, 0.65), (0.2, -0.65)), elbows=(-1.4, -1.4))
    ne.expresion(fr + 1, "grito")
    ne.pose(fr + 4, shoulders=((-1.9, 0.3), (-1.9, -0.3)), elbows=(-2.0, -2.0), lean=-0.15)      # manos a la cara
    ne.cabeza(fr + 3, 0.4, -0.2)
    # rueda hacia la cámara por encima de la borda: dos vueltas y al agua
    N = fs - fr - 4
    for i in range(N + 1):
        u = i / N
        f = fr + 4 + i
        a = u * 2.25 * math.pi
        cx, cy = x - 0.25 * u, y + 1.75 * u
        cz = z + 0.95 + 0.75 * math.sin(math.pi * min(1, u * 1.15)) - (CUB + 1.35) * max(0, u - 0.45) / 0.55
        R = 0.95
        key(ne.root, f, location=Vector((cx, cy - R * math.sin(a) * -1 * -1, cz - R * math.cos(a))), rotation_euler=(a, 0, math.pi))
    ne.pose(fr + 9, hips=(-1.2, -1.2), knees=(1.5, 1.5), shoulders=((-1.2, 0.4), (-1.2, -0.4)), elbows=(-1.2, -1.2), lean=0.3)
    ne.pose(fs - 1, hips=(-0.4, -0.9), knees=(0.6, 0.6), shoulders=((-0.6, 2.3), (-0.6, -2.3)), elbows=(-0.3, -0.3))
    # flota con un pato de goma, tan contento
    ff = fs + 7
    xf, yf = x - 0.3, y + 2.1
    for f, zz in ((fs, -3.2), (ff - 1, -3.2), (ff + 4, -0.95), (ff + 9, -1.15), (ff + 16, -1.02), (n + 6, -1.1)):
        key(ne.root, f, location=Vector((xf, yf, zz)), rotation_euler=(0, 0, math.pi))
    ne.pose(ff, shoulders=((-0.3, 1.5), (-0.3, -1.5)), elbows=(-0.4, -0.4))
    ne.pose(ff + 8, shoulders=((-0.3, 1.35), (-0.5, -2.4)), elbows=(-0.4, -0.2))
    ne.expresion(ff, "sorpresa")
    ne.expresion(ff + 8, "feliz")
    ne.cabeza(ff, 0.0, 0.0)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0), major_radius=0.42, minor_radius=0.15)
    fl = bpy.context.active_object
    fl.data.materials.append(_mat("flotador", (255, 210, 50), 0.35, 0.5))
    for q in fl.data.polygons:
        q.use_smooth = True
    pt = pivot("pato", (0, 0, 0))
    fl.parent = pt
    sphere("pato_h", (0, 0.5, 0.33), (0.17,) * 3, _mat("flotador", (255, 210, 50), 0.35, 0.5), pt, seg=24, rings=16)
    sphere("pato_p", (0, 0.68, 0.3), (0.08, 0.09, 0.035), _mat("pico", (250, 120, 30), 0.4, 0.3), pt, seg=16, rings=10)
    for s in (-1, 1):
        sphere(f"pato_o{s}", (0.07 * s, 0.63, 0.4), (0.028,) * 3, _mat("tinta_b", (34, 34, 42), 0.7, 0.0), pt, seg=12, rings=8)
    for f, zz in ((1, -3.0), (ff - 1, -3.0), (ff + 4, 0.2), (ff + 9, 0.02), (ff + 16, 0.12), (n + 6, 0.05)):
        key(pt, f, location=Vector((xf, yf, zz)))
    salpicon("sal", (x - 0.3, y + 1.95, 0.1), fs - 1, 26, 1.5, 7)
    mar()
    cm = _planos(sc, [(28, vaiven([(1, (0.2, -2.3, 2.5), (0.2, YB, 2.2)), (fs - 3, (0.2, -2.0, 2.4), (0.2, YB, 1.95)), (n, (0.2, -1.5, 2.2), (0.2, YB + 1.0, 1.35))], 0.05))])
    temblor(cm, fs - 1, 6, 0.04, 144)


def isla():
    """Arena, palmera y una X pintada."""
    are = _mat("arena_i", (236, 204, 142), 0.95, 0.0)
    sphere("isla", (0, -7.0, -0.71), (5.2, 3.7, 0.95), are, None, seg=64, rings=32)
    ho, tr = _mat("hoja", (50, 160, 74), 0.5, 0.2), _mat("tronco", (150, 104, 62), 0.8, 0.0)
    pts = [Vector((1.35 - 0.018 * i * i, -8.0, 0.0 + 0.5 * i)) for i in range(9)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        limb(f"tronco{i}", a, b, 0.15 - 0.008 * i, tr, None, r2=0.12 - 0.008 * i)
    c = pts[-1]
    for i in range(9):
        an = 2 * math.pi * i / 9
        prev = c
        for j in range(1, 5):
            q = c + Vector((math.cos(an) * 0.4 * j, math.sin(an) * 0.4 * j, 0.28 * j - 0.13 * j * j))
            d = q - prev
            o = sphere(f"hoja{i}{j}", tuple((q + prev) / 2), (d.length * 0.62, 0.17 - 0.028 * j, 0.022), ho, None, seg=16, rings=8)
            o.rotation_euler = d.to_track_quat("X", "Z").to_euler()
            prev = q


def cofre(q):
    """Cofre con herrajes; devuelve el pivote de la tapa."""
    x, y, z = q
    ma, oro = _mat("casco", (128, 78, 44), 0.6, 0.15), _mat("oro_b", (246, 190, 50), 0.3, 0.6)
    cube("cof_b", (x, y, z + 0.22), (0.46, 0.3, 0.22), ma, None, bevel=0.03)
    for dx in (-0.36, 0.36):
        cube(f"cof_h{dx}", (x + dx, y, z + 0.22), (0.05, 0.31, 0.225), oro, None, bevel=0.01)
    r = pivot("cof_t", (0, 0, 0))
    _cilindro("cof_c", (-0.46, 0.3, 0.0), (0.46, 0.3, 0.0), 0.3, ma, r, verts=32)
    for dx in (-0.36, 0.36):
        _cilindro(f"cof_a{dx}", (dx - 0.05, 0.3, 0.0), (dx + 0.05, 0.3, 0.0), 0.31, oro, r, verts=32)
    cube("cof_ce", (0, 0.61, -0.02), (0.07, 0.03, 0.09), oro, r, bevel=0.01)
    r.location = (x, y - 0.3, z + 0.44)
    return r


def s_tesoro(sc, dur):
    """Messi cruza la isla andando, con las manos en la espalda; el cofre se abre a su paso: la copa."""
    t = T["tesoro"]
    n = F(dur)
    fm = F(t["messi"]) + 4                                # llega
    fo = fm + 3                                           # se abre
    m = solo(("messi",))["messi"]
    isla()
    z = 0.2
    xc, yc = -0.35, -5.75
    r = cofre((xc, yc, z))
    for f, a in ((1, 0.0), (fo, 0.0), (fo + 5, -1.75), (fo + 8, -1.6)):
        key(r, f, rotation_euler=(a, 0, 0))
    antes = set(bpy.data.objects)
    copa_mundo("copa", (0, 0, 0), 1.8)
    g = pivot("copa_r", (0, 0, 0))
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in antes and o is not g and o.parent is None]:
        o.parent = g
    for f, zz, k in ((1, 0.1, 0.001), (fo + 1, 0.1, 0.001), (fo + 7, 1.0, 1.0), (fo + 11, 0.85, 1.0), (n + 6, 0.9, 1.0)):
        key(g, f, location=Vector((xc, yc, z + zz)), scale=(k,) * 3)
    for f, a in ((fo, 0), (n + 6, 2.2)):
        key(g, f, rotation_euler=(0, 0, a))
    L = _luz((xc, yc + 0.1, z + 0.6))
    for f, e in ((1, 0), (fo, 0), (fo + 5, 60), (n + 6, 50)):
        L.data.energy = e
        L.data.keyframe_insert("energy", frame=f)
    x0, x1 = 2.1, 0.62
    ya = -0.66 * math.pi
    m.correr(1, fm, (x0, -6.0, z), (x1, -5.95, z), ya, pasos_s=1.15, amp=0.42)
    m.expresion(1, "neutral")
    m.cabeza(1, -0.35, 0.1)
    m.cabeza(fm - 8, -0.1, 0.05)
    m.place((x1, -5.95, z), -math.pi + 0.4, fm + 7)
    m.pose(fm + 3, shoulders=((0.15, 0.2), (0.15, -0.2)), elbows=(-0.3, -0.3))
    m.pose(fm + 9, shoulders=((0.2, 0.65), (0.2, -0.65)), elbows=(-1.4, -1.4))
    m.expresion(fo + 4, "feliz")
    m.cabeza(fo + 6, -0.55, 0.15)
    m.cabeza(F(t["andando"]) + 6, 0.0, 0.0)
    m.expresion(F(t["andando"]) + 8, "picaro")
    mar()
    _planos(sc, [(28, [(1, (0.45, -1.7, 1.75), (0.3, -6.3, 1.5)), (n, (0.0, -2.2, 1.65), (0.05, -6.2, 1.4))])])


def _luz(q):
    bpy.ops.object.light_add(type="POINT", location=q)
    L = bpy.context.active_object
    L.data.color, L.data.shadow_soft_size = (1.0, 0.82, 0.35), 0.3
    return L


def s_cierre(sc, dur):
    """Dos barcos, uno sobre otro en la pantalla: el celeste de Messi y el rojo de Cristiano; los dos llaman."""
    t = T["cierre"]
    n = F(dur)
    d = solo(("cr7", "messi"))
    c, m = d["cr7"], d["messi"]
    barco("barco_c", vela=(216, 40, 52), loc=(1.35, -9.6, 0), s=0.8)
    b = barco("barco_m", vela=(120, 190, 240), loc=(-1.35, -9.9, 0), s=0.8)
    b.scale = (-0.8, 0.8, 0.8)                            # proa hacia el otro
    for p, x in ((c, 1.25), (m, -1.2)):
        s = 1 if x > 0 else -1
        z = CUB * 0.8
        p.root.scale = tuple(e * 0.95 for e in p.root.scale)
        de_pie(p, (x, -9.1, z), math.pi)
        p.expresion(1, "picaro")
        p.cabeza(1, -0.6 * s, 0.0)
        p.cabeza(F(t["barco"]), 0.0, 0.0)
        a, bb = ("L", "R") if s > 0 else ("R", "L")
        del a, bb
        for i, f in enumerate(range(1, n + 6, 6)):        # saludan: «súbete»
            u = i % 2
            fuera = (-0.3, 2.3 + 0.35 * u)
            quieto = (0.2, 0.6)
            izq, der = (fuera, quieto) if s > 0 else (quieto, fuera)
            p.pose(f, shoulders=((izq[0], izq[1]), (der[0], -der[1])), elbows=(-0.3 if s > 0 else -1.4, -1.4 if s > 0 else -0.3))
            p.place((x, -9.1, z + 0.05 * u), math.pi, f)
        p.expresion(F(t["subes"]), "feliz")
    mar()
    _planos(sc, [(28, vaiven([(1, (0.0, -3.4, 2.2), (0.0, -9.6, 2.45)), (n, (0.0, -2.7, 2.4), (0.0, -9.6, 2.6))]))])


ESCENAS = {"gancho": s_gancho, "capitan": s_capitan, "canon": s_canon, "agua": s_agua, "tesoro": s_tesoro, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡PIRATAS!", "amarillo", T["gancho"]["piratas"], None)],
    "capitan": [("EL CAPITÁN", "amarillo", T["capitan"]["capitan"], T["capitan"]["cuarenta"] - 0.1), ("41 AÑOS", "blanco", T["capitan"]["cuarenta"], T["capitan"]["suelta"] - 0.05)],
    "canon": [("¡BUUUM!", "rojo", T["canon"]["canon"], None)],
    "agua": [("¡CHOF!", "blanco", T["agua"]["agua"] + 0.2, None)],
    "tesoro": [("ANDANDO", "amarillo", T["tesoro"]["andando"], None)],
    "cierre": [("¿MESSI O CRISTIANO?", "amarillo", T["cierre"]["barco"], None)],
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
