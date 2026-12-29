"""«El suelo es lava, y Cristiano solo puede salvar una cosa»: Messi o la copa.

Escenas: gancho (tres rocas), messi (toma mate), copa (la que nunca ganó), cuenta (3, 2, 1), salva (tira de Messi, y Messi le presta la
suya) y cierre (los dos con la copa y la lava subiendo; enlaza con el gancho).

Datos: Cristiano dejó los Mundiales en 2026 sin ganar ninguno (El Universal, 6-jul-2026); Messi ganó el de 2022.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_lava SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_lava --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/191_suelo_lava.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(suelo=0.31, lava=0.85, cristiano=1.47, salvar=2.55, una=2.87),
    "messi": dict(lado=0.57, messi=1.0),
    "copa": dict(otro=0.41, copa=1.19, nunca=1.77, gano=2.07),
    "cuenta": dict(tres=0.15, dos=0.73, uno=1.57),
    "salva": dict(salva=0.15, messi=0.61, presta=1.89, suya=2.27),
    "cierre": dict(tu=0.15, salvarias=0.53, escribelo=1.33, porque=2.13),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, limb, mat, pivot, sphere, srgb
    from .famosos import CR7, MESSI
    from .hotel import _area, _mundo
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_iberia import _mat, de_pie
    from .video_maldicion import confeti_desde, copa_mundo, temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"gancho": [(1.42, 2.47, "corto", "cr7"), (2.47, 9.0, "bajo", "cr7")],
         "salva": [(1.85, 9.0, "bajo", "messi")],
         "cierre": [(1.28, 2.10, "bajo", "cr7")]}
Y = -6.0
XL = 1.3                                 # roca de Messi en +XL (izquierda de la pantalla); la de la copa, en −XL
H = 1.0                                  # altura de las rocas sobre la lava


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ decorado
def _lava_mat(n):
    """Lava: costra oscura con vetas encendidas que se mueven despacio."""
    m = bpy.data.materials.new("lava")
    m.use_nodes = True
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    tc, mp, no, vo, mz, rp = (t.nodes.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise", "ShaderNodeTexVoronoi", "ShaderNodeMath", "ShaderNodeValToRGB"))
    no.inputs["Scale"].default_value = 1.1
    no.inputs["Detail"].default_value = 4.0
    vo.inputs["Scale"].default_value = 0.9
    vo.feature = "DISTANCE_TO_EDGE"
    mz.operation = "MULTIPLY_ADD"
    mz.inputs[1].default_value = -1.5
    t.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    t.links.new(mp.outputs["Vector"], no.inputs["Vector"])
    t.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    t.links.new(vo.outputs["Distance"], mz.inputs[0])
    t.links.new(no.outputs["Fac"] if "Fac" in no.outputs else no.outputs[0], mz.inputs[2])
    t.links.new(mz.outputs[0], rp.inputs["Fac"])
    cr = rp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.12, (*srgb(120, 20, 8)[:3], 1)
    cr.elements[1].position, cr.elements[1].color = 0.62, (*srgb(255, 214, 70)[:3], 1)
    e = cr.elements.new(0.34)
    e.color = (*srgb(240, 74, 14)[:3], 1)
    t.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    t.links.new(rp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.5
    b.inputs["Roughness"].default_value = 0.6
    for f, q in ((1, (0, 0, 0)), (n + 20, (0.35, 0.8, 0.25))):
        mp.inputs["Location"].default_value = q
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    return m


def volcan(n, sube=()):
    """Cueva de lava: mar de lava, paredes de basalto, burbujas y pavesas. sube: [(fotograma, z)] de la lava."""
    _mundo("volcan", (96, 40, 52), 0.5)
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, -8, 0))
    o = bpy.context.active_object
    o.name = "lava_mar"
    o.data.materials.append(_lava_mat(n))
    for f, z in sube:
        key(o, f, location=(0, -8, z))
    rng = random.Random(4)
    ba = [_mat(f"basalto{i}", c, 0.9, 0.0) for i, c in enumerate(((74, 50, 62), (92, 62, 72), (60, 42, 56)))]
    for i in range(46):                                             # columnas del fondo
        a = -1.25 + 2.5 * i / 45
        r = 8.2 + 0.9 * (i % 2) + rng.uniform(0, 0.4)
        h = rng.uniform(3.4, 8.5)
        c = cube(f"bas{i}", (r * math.sin(a), -5 - r * math.cos(a), h / 2 - 0.3), (0.34, 0.34, h / 2), ba[i % 3], bevel=0.06)
        c.rotation_euler = (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), a + 0.4)
    q = mat("pavesa", srgb(255, 170, 60), 0.4, emit=6.0)
    for i in range(46):                                             # pavesas que suben
        x, y = rng.uniform(-2.8, 2.8), rng.uniform(-8.5, -3.2)
        f0, v = rng.randrange(-60, n), rng.uniform(45, 80)
        s = rng.uniform(0.012, 0.028)
        p = sphere(f"pav{i}", (0, 0, 0), (s,) * 3, q, None, seg=8, rings=6)
        for k in range(3):
            f1 = f0 + k * v
            for u, z in ((0, 0.0), (0.33, 1.6), (0.66, 3.2), (1, 5.4)):
                key(p, f1 + u * (v - 1), location=(x + 0.25 * math.sin(6 * u + i), y, z), scale=(s * (1 - 0.7 * u),) * 3)
    bu = mat("burbuja", srgb(255, 150, 40), 0.35, emit=1.4)
    for i in range(14):                                             # burbujas que revientan
        x, y = rng.uniform(-2.4, 2.4), rng.uniform(-7.6, -3.6)
        p = sphere(f"bur{i}", (x, y, 0), (1, 1, 1), bu, None, seg=20, rings=12)
        f0, r = rng.randrange(1, max(2, n - 6)), rng.uniform(0.1, 0.22)
        for df, e in ((-1, 0.001), (0, 0.02), (9, r), (11, r * 1.25), (12, 0.001)):
            key(p, f0 + df, scale=(e, e, e * 0.8))
        for f, z in sube:
            key(p, f, location=(x, y, z))
    _area((0, -4.6, 0.04), 90, 4.0, (1.0, 0.42, 0.14), rot=(math.pi, 0, 0))        # resplandor desde abajo
    _area((1.8, -1.4, 4.6), 170, 2.4, (1.0, 0.86, 0.74), rot=(math.radians(50), 0, math.pi - 0.35))
    _area((-2.4, -2.2, 3.4), 60, 2.0, (1.0, 0.6, 0.42), rot=(math.radians(58), 0, math.pi + 0.7))


def roca(n, x, r, y=Y, h=H, semilla=1):
    """Columna de roca con la cara de arriba plana. La raíz está en el centro de la cara de arriba."""
    g = pivot(n, (0, 0, 0))
    rng = random.Random(semilla)
    N, filas = 22, 7
    vs, fs = [], []
    fr = [rng.uniform(0.92, 1.08) for _ in range(N)]
    for k in range(filas):
        u = k / (filas - 1)
        for i in range(N):
            a = 2 * math.pi * i / N
            q = r * fr[i] * (1 + 0.28 * u * u + (rng.uniform(-0.05, 0.05) if k else 0))
            vs.append((q * math.cos(a), q * math.sin(a), -u * (h + 0.6)))
    for k in range(filas - 1):
        for i in range(N):
            j = (i + 1) % N
            fs.append((k * N + i, (k + 1) * N + i, (k + 1) * N + j, k * N + j))
    fs.append(tuple(range(N)))
    me = bpy.data.meshes.new(n)
    me.from_pydata(vs, [], fs)
    me.update()
    o = bpy.data.objects.new(n + "_c", me)
    bpy.context.collection.objects.link(o)
    me.materials.append(_mat("roca_l", (112, 84, 88), 0.92, 0.0))
    o.parent = g
    _cilindro(n + "_t", (0, 0, -0.03), (0, 0, 0.012), r * 0.93, _mat("roca_t", (150, 118, 112), 0.9, 0.0), g, verts=30)
    g.location = (x, y, h)
    return g


def brillo(n, q, f0, f1, r=0.75, cuantos=9):
    """Destellos dorados alrededor de la copa."""
    m = mat("destello", srgb(255, 236, 150), 0.3, emit=7.0)
    rng = random.Random(11)
    for i in range(cuantos):
        a, z = rng.uniform(0, 6.28), rng.uniform(-0.15, 1.0)
        g = pivot(f"{n}{i}", (0, 0, 0))
        for e in ((0.05, 0.008, 0.008), (0.008, 0.008, 0.075)):
            sphere(f"{n}{i}_{e[0]}", (0, 0, 0), e, m, g, seg=10, rings=8)
        g.location = Vector(q) + Vector((r * 0.62 * math.cos(a), 0.25, z))
        f = f0 + rng.randrange(0, 10)
        key(g, 1, scale=(0.001,) * 3)
        while f < f1:
            for df, s in ((0, 0.001), (3, 1.4), (7, 0.001)):
                key(g, f + df, scale=(s,) * 3)
            f += 13


# ------------------------------------------------------------------ personajes
def cristiano():
    return _alto(CR7("cr7"), 1.87)


def messi():
    return _alto(MESSI("messi"), 1.7)


def mate(p):
    """Mate con bombilla en la mano derecha."""
    g = pivot("mate", (0, 0, 0))
    o = sphere("mate_c", (0, 0, 0), (0.075, 0.08, 0.075), _mat("mate_c", (120, 66, 38), 0.45, 0.4), g, seg=28, rings=18)
    _cilindro("mate_a", (0, -0.07, 0), (0, -0.085, 0), 0.05, _mat("mate_a", (214, 218, 226), 0.2, 0.8), g, verts=24)
    _cilindro("mate_y", (0, -0.082, 0), (0, -0.09, 0), 0.042, _mat("mate_y", (96, 140, 62), 0.9, 0.0), g, verts=24)
    limb("mate_b", (0.01, -0.06, 0), (0.05, -0.25, 0.03), 0.011, _mat("mate_a", (214, 218, 226), 0.2, 0.8), g)
    g.parent, g.location, g.scale = p.el["R"], (0.03, -0.07, -0.37), (1.25,) * 3
    return g


def equilibrio(p, f0, f1, x, y, z, yaw=math.pi, amp=1.0, paso=5):
    """Mueve los brazos para no caerse. z puede ser una función del fotograma."""
    for i, f in enumerate(range(f0, f1, paso)):
        s = (-1) ** i
        p.place((x, y, z(f) if callable(z) else z), yaw, f)
        p.pose(f, shoulders=((0.0, 1.35 + 0.4 * s * amp), (0.0, -1.35 + 0.4 * s * amp)), elbows=(-0.3, -0.3), hips=(-0.12 * (s > 0), -0.12 * (s < 0)),
               knees=(0.15 + 0.3 * (s > 0), 0.15 + 0.3 * (s < 0)), lean=0.05 * s, pelvis_z=-0.02)


def hunde(g, x, claves, y=Y):
    """Roca que se hunde a tirones."""
    for f, z in claves:
        key(g, f, location=(x, y, z))


def altura(claves, f):
    if f <= claves[0][0]:
        return claves[0][1]
    for (a, za), (b, zb) in zip(claves, claves[1:]):
        if f <= b:
            return za + (zb - za) * (f - a) / max(1, b - a)
    return claves[-1][1]


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Las tres rocas: Cristiano, en medio, hace equilibrios; Messi saluda y la copa brilla."""
    t = T["gancho"]
    n = F(dur)
    c, m = cristiano(), messi()
    roca("rc", 0.0, 0.52, semilla=2)
    ks = [(1, H), (F(t["cristiano"]), H), (F(t["cristiano"]) + 4, H - 0.12), (F(t["salvar"]), H - 0.12), (F(t["salvar"]) + 4, H - 0.24), (n + 2, H - 0.24)]
    gm, gk = roca("rm", XL, 0.33, Y - 0.2, semilla=3), roca("rk", -XL, 0.33, Y - 0.2, semilla=5)
    hunde(gm, XL, ks, Y - 0.2)
    hunde(gk, -XL, ks, Y - 0.2)
    equilibrio(c, 1, n + 6, 0.0, Y, H)
    c.expresion(1, "grito")
    c.cabeza(1, 0.0, 0.25)
    fc = F(t["cristiano"])
    c.cabeza(F(t["lava"]) + 6, 0.0, 0.25)
    c.cabeza(fc, 0.0, 0.0)
    fs = F(t["salvar"])
    c.cabeza(fs - 4, -0.7, 0.1)
    c.cabeza(fs + 6, -0.7, 0.1)
    c.cabeza(fs + 12, 0.7, 0.1)
    c.expresion(fs, "sorpresa")
    for i, f in enumerate(range(1, n + 6, 5)):
        m.place((XL, Y - 0.2, altura(ks, f)), math.pi - 0.2, f)
        m.pose(f, shoulders=((0.1, 0.2), (-0.2, -2.4 + 0.3 * (-1) ** i)), elbows=(-0.3, -0.4))
    m.expresion(1, "feliz")
    m.cabeza(1, 0.15, 0.0)
    k = copa_mundo("copa", (0, 0, 0), 1.45)
    for f, z in ks:
        key(k, f, location=(-XL, Y - 0.2, z + 0.01))
    brillo("de", (-XL, Y - 0.2, H + 0.1), 2, n, 0.7)
    volcan(n)
    _planos(sc, [(28, [(1, (0.12, -0.65, 2.0), (0.02, Y, 1.5)), (n, (0.0, -0.3, 2.1), (0.0, Y, 1.55))])])


def s_messi(sc, dur):
    """Messi toma mate; la roca baja un escalón y ni se inmuta."""
    t = T["messi"]
    n = F(dur)
    m, c = messi(), cristiano()
    mate(m)
    ks = [(1, H), (7, H), (10, H - 0.18), (F(t["messi"]) + 5, H - 0.18), (F(t["messi"]) + 8, H - 0.36), (n + 2, H - 0.36)]
    hunde(roca("rm", XL, 0.36, semilla=3), XL, ks)
    roca("rc", -0.35, 0.52, Y - 1.0, semilla=2)
    for f, z in ks:
        m.place((XL, Y, z), math.pi - 0.05, f)
    for f, a, e in ((1, -0.95, -1.5), (F(t["messi"]) - 5, -0.95, -1.5), (F(t["messi"]) + 2, -1.25, -1.7), (n + 2, -1.25, -1.7)):      # sorbe
        m.pose(f, shoulders=((0.1, 0.2), (a, 0.2)), elbows=(-0.3, e))
    m.expresion(1, "feliz")
    m.cabeza(1, 0.0, 0.0)
    m.cabeza(F(t["messi"]) + 2, 0.0, 0.1)
    m.expresion(F(t["messi"]), "picaro")
    equilibrio(c, 1, n + 6, -0.35, Y - 1.0, H, math.pi - 0.5)
    c.cabeza(1, -0.5, 0.0)
    c.expresion(1, "grito")
    volcan(n)
    _planos(sc, [(28, [(1, (XL - 0.4, -1.75, 2.1), (XL - 0.5, Y, 2.0)), (n, (XL - 0.4, -2.15, 2.0), (XL - 0.5, Y, 1.9))])])


def s_copa(sc, dur):
    """La copa brilla sobre su roca; por detrás, Cristiano estira el brazo hacia ella."""
    t = T["copa"]
    n = F(dur)
    c = cristiano()
    fn = F(t["nunca"])
    ks = [(1, H), (fn - 2, H), (fn + 2, H - 0.2), (n + 2, H - 0.2)]
    hunde(roca("rk", -XL, 0.36, semilla=5), -XL, ks)
    k = copa_mundo("copa", (0, 0, 0), 1.75)
    for i, f in enumerate(range(1, n + 6, 4)):                      # se tambalea
        key(k, f, location=(-XL, Y, altura(ks, f) + 0.01), rotation_euler=(0, 0.05 * (-1) ** i * (1.8 if f > fn else 0.6), 0.12 * i))
    brillo("de", (-XL, Y, H + 0.1), 2, n, 0.85, 12)
    roca("rc", 0.1, 0.52, Y - 0.7, semilla=2)
    c.place((0.02, Y - 0.7, H), -0.72 * math.pi, 1)
    c.expresion(1, "sorpresa")
    c.expresion(F(t["gano"]), "triste")
    fc = F(t["copa"])
    c.pose(1, shoulders=((-0.4, 0.3), (-0.4, -0.3)), elbows=(-0.8, -0.8))
    c.pose(fc - 4, shoulders=((-0.4, 0.3), (-0.4, -0.3)), elbows=(-0.8, -0.8))
    c.pose(fc + 4, shoulders=((-1.55, 0.0), (-1.55, 0.0)), elbows=(-0.1, -0.1), lean=0.3, hips=(0.3, -0.2), knees=(0.1, 0.4))
    for i, f in enumerate(range(fc + 8, n + 6, 5)):
        c.pose(f, shoulders=((-1.55 + 0.1 * (-1) ** i, 0.0), (-1.55 - 0.1 * (-1) ** i, 0.0)), elbows=(-0.1, -0.1), lean=0.34, hips=(0.3, -0.2), knees=(0.1, 0.4))
    c.cabeza(1, -0.35, 0.0)
    c.cabeza(fc, -0.3, 0.05)
    volcan(n)
    _planos(sc, [(28, [(1, (-0.55, -1.9, 2.05), (-0.62, Y, 2.05)), (n, (-0.65, -2.2, 1.95), (-0.62, Y, 1.95))])])


def s_cuenta(sc, dur):
    """Primer plano de Cristiano: mira a un lado, al otro y a cámara; le caen gotas de sudor."""
    t = T["cuenta"]
    n = F(dur)
    c = cristiano()
    roca("rc", 0.0, 0.52, semilla=2)
    k = c.root.scale.x
    f3, f2, f1 = F(t["tres"]), F(t["dos"]), F(t["uno"])
    for i, f in enumerate(range(1, n + 6, 3)):
        c.place((0.012 * (-1) ** i, Y, H), math.pi, f)
    c.pose(1, shoulders=((-1.5, 0.75), (-1.5, -0.75)), elbows=(-2.0, -2.0))
    c.pose(n + 2, shoulders=((-1.6, 0.75), (-1.6, -0.75)), elbows=(-2.1, -2.1))
    c.expresion(1, "sorpresa")
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(f3 + 4, -0.75, 0.0)
    c.cabeza(f2 - 3, -0.75, 0.0)
    c.cabeza(f2 + 3, 0.75, 0.0)
    c.cabeza(f1 - 3, 0.75, 0.0)
    c.cabeza(f1 + 3, 0.0, 0.0)
    c.expresion(f1 + 2, "enfadado")
    ga = _mat("gota_l", (130, 206, 255), 0.05, 0.9)
    for i in range(7):
        s = (-1) ** i
        f0 = 3 + 6 * i
        o = sphere(f"gota{i}", (0, 0, 0), (0.03, 0.026, 0.045), ga, None, seg=14, rings=10)
        for df, dz, dx in ((0, 0.0, 0.0), (5, 0.1, 0.1), (13, -0.55, 0.24)):
            key(o, f0 + df, location=(s * (0.36 + dx), Y + 0.16, H + 1.62 * k + dz))
        visible(o, f0, f0 + 13)
    volcan(n)
    z = H + 1.42 * k
    _planos(sc, [(28, [(1, (0.0, -2.9, z + 0.1), (0.0, Y, z + 0.08)), (n, (0.0, -3.4, z + 0.05), (0.0, Y, z + 0.2))])])


def s_salva(sc, dur):
    """Agarra a Messi y lo trae de un tirón; la copa se hunde. Messi saca la suya y se la planta en los brazos."""
    t = T["salva"]
    n = F(dur)
    c, m = cristiano(), messi()
    roca("rc", 0.0, 0.86, semilla=2)
    fa = F(t["messi"])
    fl = fa + 10                                                    # Messi aterriza
    xm, xc = 0.53, -0.47
    # Messi vuela
    km = [(1, H - 0.35), (fa, H - 0.4), (fl, -1.2)]
    hunde(roca("rm", XL, 0.34, semilla=3), XL, km)
    m.place((XL, Y, H - 0.35), math.pi - 0.2, 1)
    m.place((XL, Y, H - 0.4), math.pi - 0.2, fa - 1)
    for i in range(1, 11):
        u = i / 10
        m.place((XL + (xm - XL) * u, Y + 0.12 * u, H - 0.4 + 0.4 * u + 4 * 0.75 * u * (1 - u)), math.pi - 0.2 - 2 * math.pi * u, fa - 1 + i + 1)
    y1 = math.pi - 0.2 - 2 * math.pi
    m.pose(1, shoulders=((0.1, 0.2), (-0.6, -1.5)), elbows=(-0.3, -0.1))
    m.pose(fa - 1, shoulders=((0.1, 0.2), (-0.6, -1.6)), elbows=(-0.3, -0.1))
    m.pose(fa + 4, hips=(-0.9, -0.5), knees=(1.1, 0.8), shoulders=((-0.3, 2.2), (-0.3, -2.2)), elbows=(-0.3, -0.3))
    m.pose(fl + 1, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((-0.2, 0.8), (-0.2, -0.8)), elbows=(-0.4, -0.4), pelvis_z=-0.12)
    m.pose(fl + 6, shoulders=((0.1, 0.25), (0.1, -0.25)), elbows=(-0.4, -0.4))
    m.expresion(1, "sorpresa")
    m.expresion(fl + 2, "feliz")
    m.cabeza(1, 0.4, 0.0)
    m.cabeza(fl, 0.0, 0.0)
    # Cristiano tira
    c.place((0.35, Y, H), math.pi - 0.75, 1)
    c.pose(1, shoulders=((-1.1, 1.2), (0.1, -0.4)), elbows=(-0.1, -0.5), lean=0.3, hips=(0.3, -0.35), knees=(0.1, 0.6))
    c.pose(fa - 2, shoulders=((-1.1, 1.3), (0.1, -0.4)), elbows=(-0.1, -0.5), lean=0.35, hips=(0.3, -0.35), knees=(0.1, 0.6))
    c.place((0.35, Y, H), math.pi - 0.75, fa - 1)
    c.pose(fa + 5, shoulders=((-1.6, 0.6), (0.2, -0.7)), elbows=(-1.2, -0.5), lean=-0.25, hips=(-0.3, 0.1), knees=(0.4, 0.2))
    c.place((xc, Y, H), math.pi - 0.1, fl)
    c.pose(fl + 4, shoulders=((0.1, 0.3), (0.1, -0.3)), elbows=(-0.4, -0.4))
    c.expresion(1, "grito")
    c.expresion(fl + 1, "triste")
    c.cabeza(1, -0.2, 0.0)
    c.cabeza(fl, 0.0, 0.0)
    c.cabeza(fl + 5, 0.75, 0.15)                                    # mira la copa que se va
    # la copa se hunde
    fh = fa + 4
    kk = [(1, H - 0.3), (fh, H - 0.3), (fh + 16, -1.6)]
    hunde(roca("rk", -XL - 0.12, 0.34, Y - 0.3, semilla=5), -XL - 0.12, kk, Y - 0.3)
    k0 = copa_mundo("copa", (0, 0, 0), 1.45)
    for f, z in kk:
        key(k0, f, location=(-XL - 0.12, Y - 0.3, z + 0.01), rotation_euler=(0, 0.0 if f <= fh else 0.35, 0))
    # la de Messi
    fp = F(t["presta"])
    k1 = copa_mundo("copa2", (0, 0, 0), 1.2)
    sm, sk = m.root.scale.x, c.root.scale.x
    q0, q1 = Vector((xm - 0.05, Y + 0.62, H + 0.72 * sm)), Vector((xc + 0.05, Y + 0.5, H + 0.72 * sk))
    for f, q, e in ((1, q0, 0.001), (fp - 9, q0, 0.001), (fp - 5, q0, 1.4), (fp - 3, q0, 1.2), (fp + 2, q0, 1.2), (fp + 8, q1, 1.2), (n + 2, q1 + Vector((0, 0, 0.04)), 1.2)):
        key(k1, f, location=q, scale=(e,) * 3)
    m.pose(fp - 10, shoulders=((0.1, 0.25), (0.1, -0.25)), elbows=(-0.4, -0.4))
    m.pose(fp - 5, shoulders=((-0.95, -0.25), (-0.95, 0.25)), elbows=(-0.7, -0.7))
    m.place((xm, Y + 0.12, H), y1, fp)
    m.place((xm, Y + 0.12, H), y1 - 0.45, fp + 7)
    m.pose(fp + 7, shoulders=((-1.3, 0.0), (-1.3, 0.0)), elbows=(-0.3, -0.3), lean=0.1)
    m.pose(n + 2, shoulders=((-0.6, 0.2), (-0.6, -0.2)), elbows=(-0.8, -0.8))
    m.cabeza(fp, 0.35, 0.0)
    c.cabeza(fp - 4, 0.75, 0.15)
    c.cabeza(fp + 1, -0.6, 0.2)
    c.expresion(fp - 1, "sorpresa")
    c.pose(fp - 2, shoulders=((0.1, 0.3), (0.1, -0.3)), elbows=(-0.4, -0.4))
    c.pose(fp + 7, shoulders=((-0.95, -0.25), (-0.95, 0.25)), elbows=(-0.9, -0.9))
    c.pose(n + 2, shoulders=((-1.0, -0.3), (-1.0, 0.3)), elbows=(-1.0, -1.0))
    fs = F(t["suya"])
    c.cabeza(fs + 3, 0.0, 0.1)
    c.expresion(fs + 1, "feliz")
    volcan(n)
    _planos(sc, [(28, [(1, (0.35, -1.4, 2.1), (0.3, Y, 1.8)), (fl, (0.05, -1.2, 2.1), (0.0, Y, 2.0)), (n, (0.05, -1.8, 2.05), (0.03, Y, 2.2))])])
    temblor(sc.camera, fl, 7, 0.04)


def s_cierre(sc, dur):
    """Los dos celebran con la copa... y la lava empieza a subir."""
    t = T["cierre"]
    n = F(dur)
    c, m = cristiano(), messi()
    roca("rc", 0.0, 0.86, semilla=2)
    xm, xc = 0.53, -0.47
    fe = F(t["escribelo"])
    k = copa_mundo("copa", (0, 0, 0), 1.2)
    for i, f in enumerate(range(1, fe + 1, 6)):                     # saltitos con la copa en medio
        s = 0.12 * (i % 2)
        m.place((xm, Y, H + s), math.pi + 0.2, f)
        c.place((xc, Y, H + s), math.pi - 0.2, f)
        key(k, f, location=(0.04, Y + 0.52, H + 0.72 + s), rotation_euler=(0, 0.06 * (-1) ** i, 0))
        m.pose(f, shoulders=((-2.4, -0.5), (-1.0, 0.25)), elbows=(-0.3, -0.7))
        c.pose(f, shoulders=((-1.0, -0.25), (-2.4, 0.5)), elbows=(-0.7, -0.3))
    m.expresion(1, "feliz")
    c.expresion(1, "feliz")
    for p, s in ((m, 1), (c, -1)):
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(fe - 2, 0.0, 0.0)
        p.cabeza(fe + 5, 0.0, 0.5)                                  # miran abajo
        p.cabeza(n - 8, 0.0, 0.5)
        p.cabeza(n - 2, 0.35 * s, 0.0)
        p.expresion(fe + 4, "grito")
    for i, f in enumerate(range(fe + 6, n + 6, 5)):
        s = (-1) ** i
        m.place((xm, Y, H + 0.04 * (i % 2)), math.pi + 0.2, f)
        c.place((xc, Y, H + 0.04 * (i % 2)), math.pi - 0.2, f)
        m.pose(f, shoulders=((0.0, 1.35 + 0.4 * s), (-1.0, 0.25)), elbows=(-0.3, -0.7), knees=(0.3 + 0.2 * s, 0.3 - 0.2 * s))
        c.pose(f, shoulders=((-1.0, -0.25), (0.0, -1.35 + 0.4 * s)), elbows=(-0.7, -0.3), knees=(0.3 + 0.2 * s, 0.3 - 0.2 * s))
        key(k, f, location=(0.04, Y + 0.52, H + 0.74), rotation_euler=(0, 0.08 * s, 0))
    volcan(n, sube=((1, 0.0), (fe - 2, 0.0), (n + 2, 0.72)))
    confeti_desde((0, Y + 0.4, 4.2), 1.5, 1.4, 60, 1, fe + 14, 5)
    _planos(sc, [(28, [(1, (0.1, -1.5, 2.1), (0.03, Y, 2.6)), (n, (0.0, -1.0, 2.3), (0.0, Y, 2.5))])])


ESCENAS = {"gancho": s_gancho, "messi": s_messi, "copa": s_copa, "cuenta": s_cuenta, "salva": s_salva, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("SOLO UNA", "amarillo", T["gancho"]["una"] - 0.3, None)],
    "messi": [("¿MESSI?", "blanco", T["messi"]["messi"], None)],
    "copa": [("¿O LA COPA?", "amarillo", T["copa"]["copa"], None)],
    "cuenta": [("3", "rojo", T["cuenta"]["tres"], T["cuenta"]["dos"] - 0.05), ("2", "rojo", T["cuenta"]["dos"], T["cuenta"]["uno"] - 0.05), ("1", "rojo", T["cuenta"]["uno"], None)],
    "salva": [("¡SALVADO!", "amarillo", T["salva"]["messi"] + 0.2, T["salva"]["presta"] - 0.15)],
    "cierre": [("¿MESSI O LA COPA?", "amarillo", T["cierre"]["salvarias"], None)],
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
