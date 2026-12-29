"""Decorados con más detalle para lo que no es estadio: vestuario, casa, garaje, sala de trofeos, gimnasio, habitación, calle,
volcán, mar y mundo de juego. Cada sitio se reconoce por el nombre de su mundo (_mundo("casa", ...)) y recibe:

- objetos pegados a la pared del fondo o al techo, nunca donde se mueven los personajes (y solo si hay hueco libre);
- luz con volumen: haces que entran por la ventana, focos con su cono, neones con resplandor y motas en el aire;
- paredes y suelos con textura y degradado, y luz de borde a juego en los personajes.

Lo llama pulido.finalizar(): montar() al empezar (para que la cámara y las sombras cuenten con ello) y luz() al final.
B3D_FONDOS=0 lo apaga junto con el estadio nuevo."""
from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

from . import fondos
from .core import all_fcurves
from .fondos import Nodos, _col

COL = "decorado_v"


# ------------------------------------------------------------------ piezas
def _coleccion():
    c = bpy.data.collections.get(COL)
    if c is None:
        c = bpy.data.collections.new(COL)
        bpy.context.scene.collection.children.link(c)
    return c


def _m(nombre, col, rug=0.6, emite=0.0, barniz=0.0):
    nombre = "de_" + nombre
    m = bpy.data.materials.get(nombre)
    if m is not None:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*_col(col), 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Coat Weight"].default_value = barniz
    if emite:
        b.inputs["Emission Color"].default_value = (*_col(col), 1)
        b.inputs["Emission Strength"].default_value = emite
    m["vinilo"] = m["pulido"] = m["detalle"] = True
    return m


def _obj(nombre, me, m, loc=(0, 0, 0), rot=(0, 0, 0), padre=None):
    if m is not None:
        me.materials.append(m)
    o = bpy.data.objects.new("de_" + nombre, me)
    _coleccion().objects.link(o)
    o.location, o.rotation_euler = loc, rot
    o.parent = padre
    return o


def _bm(nombre, bm, suave=False):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    if suave:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def caja(nombre, c, medio, m, rot=(0, 0, 0), bisel=0.0, padre=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.scale(bm, vec=medio, verts=bm.verts)
    if bisel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bisel, 0.9 * min(medio)), segments=3, affect="EDGES")
    return _obj(nombre, _bm(nombre, bm, bool(bisel)), m, c, rot, padre)


def bola(nombre, c, r, m, padre=None, seg=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2 + 2), radius=1.0)
    bmesh.ops.scale(bm, vec=(r,) * 3 if isinstance(r, (int, float)) else r, verts=bm.verts)
    return _obj(nombre, _bm(nombre, bm, True), m, c, padre=padre)


def tubo(nombre, a, b, r, m, r2=None, padre=None, lados=16):
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, segments=lados, radius1=r, radius2=r if r2 is None else r2, depth=d.length, cap_ends=True)
    o = _obj(nombre, _bm(nombre, bm, True), m, (a + b) / 2, d.to_track_quat("Z", "Y").to_euler(), padre)
    md = o.modifiers.new("cantos", "EDGE_SPLIT")
    md.split_angle = math.radians(40)
    return o


def cable(nombre, puntos, r, m):
    cu = bpy.data.curves.new("de_" + nombre, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 2
    s = cu.splines.new("NURBS")
    s.points.add(len(puntos) - 1)
    for p, q in zip(s.points, puntos):
        p.co = (*q, 1)
    s.use_endpoint_u, s.order_u = True, min(4, len(puntos))
    cu.materials.append(m)
    o = bpy.data.objects.new("de_" + nombre, cu)
    _coleccion().objects.link(o)
    return o


def letra(nombre, texto, loc, alto, m, grosor=0.02, tubo_r=0.0):
    """Texto de pie, de cara a la cámara (+y). tubo_r: solo el contorno, como un neón."""
    cu = bpy.data.curves.new("de_" + nombre, "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size = texto, "CENTER", "CENTER", alto
    if tubo_r:
        cu.fill_mode, cu.bevel_depth, cu.bevel_resolution = "NONE", tubo_r, 2
    else:
        cu.extrude = grosor
    from .video_iberia import _inter
    if (f := _inter()):
        cu.font = f
    cu.materials.append(m)
    o = bpy.data.objects.new("de_" + nombre, cu)
    _coleccion().objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, math.pi)
    return o


def cabe(c, medio, margen=0.03):
    """¿Está libre esa caja? No cuenta paredes ni suelos (piezas enormes) ni lo que pone este módulo."""
    bpy.context.view_layer.update()
    c, h = Vector(c), Vector(medio)
    for o in bpy.data.objects:
        if o.type not in ("MESH", "FONT") or o.name.startswith("de_") or o.hide_render:
            continue
        ps = [o.matrix_world @ Vector(q) for q in o.bound_box]
        lo = Vector((min(p[i] for p in ps) for i in range(3)))
        hi = Vector((max(p[i] for p in ps) for i in range(3)))
        if max(hi - lo) > 5.0 or max(hi - lo) < 0.02:
            continue
        if all(lo[i] - margen < c[i] + h[i] and hi[i] + margen > c[i] - h[i] for i in range(3)):
            return False
    return True


# ------------------------------------------------------------------ luz con cuerpo
def _mat_haz(nombre, col, fuerza, cono=False):
    """Luz visible en el aire: solo suma brillo, no tapa nada y solo la ve la cámara."""
    nombre = f"de_haz_{nombre}"
    m = bpy.data.materials.get(nombre)
    if m is not None:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    k = Nodos(m.node_tree)
    uv = k.sep(k.n("ShaderNodeUVMap").outputs[0])
    largo = k.m("POWER", k.m("SUBTRACT", 1.0, uv[1]), 1.35)           # v: 0 en el foco, 1 al final
    if cono:
        fa = k.n("ShaderNodeLayerWeight")
        fa.inputs["Blend"].default_value = 0.5
        borde = k.m("POWER", k.m("SUBTRACT", 1.0, fa.outputs["Facing"]), 1.6)
    else:
        borde = k.m("MULTIPLY", k.suave(uv[0], 0.0, 0.22), k.m("SUBTRACT", 1.0, k.suave(uv[0], 0.78, 1.0)))
    no = k.n("ShaderNodeTexNoise", k.v("MULTIPLY", k.n("ShaderNodeNewGeometry").outputs["Position"], (1.0, 1.0, 1.0)))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.1, 2.0
    f = k.m("MULTIPLY", k.m("MULTIPLY", largo, borde), k.m("ADD", 0.55, k.m("MULTIPLY", no.outputs[0], 0.9)))
    f = k.m("MULTIPLY", f, k.n("ShaderNodeLightPath").outputs["Is Camera Ray"])
    e = k.n("ShaderNodeEmission", (*_col(col), 1), k.m("MULTIPLY", f, fuerza)).outputs[0]
    k.n("ShaderNodeOutputMaterial", k.n("ShaderNodeAddShader", k.n("ShaderNodeBsdfTransparent").outputs[0], e).outputs[0])
    m["vinilo"] = m["pulido"] = m["detalle"] = True
    return m


def _sin_sombra(o):
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    return o


def haz(nombre, c, ancho, alto, hacia, largo, col=(255, 236, 200), fuerza=0.10, laminas=7):
    """Rayos que entran por una ventana de ancho x alto centrada en c (pared del fondo) y caen en la dirección `hacia`."""
    c, d = Vector(c), Vector(hacia).normalized()
    m = _mat_haz("%02x%02x%02x%d" % (*col, round(fuerza * 1000)), col, fuerza)
    vs, cs, uv = [], [], []
    for i in range(laminas):
        x = c.x + ancho * ((i + 0.5) / laminas - 0.5)
        a0, a1 = Vector((x, c.y, c.z - alto / 2)), Vector((x, c.y, c.z + alto / 2))
        q = len(vs)
        vs += [a0, a1, a1 + d * largo, a0 + d * largo]
        cs.append((q, q + 1, q + 2, q + 3))
        uv += [(0, 0), (1, 0), (1, 1), (0, 1)]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(v) for v in vs], [], cs)
    lay = me.uv_layers.new(name="UVMap")
    for i, q in enumerate(uv):
        lay.data[i].uv = q
    return _sin_sombra(_obj(nombre, me, m))


def cono(nombre, a, b, r0, r1, col=(255, 240, 210), fuerza=0.16):
    """Cono de luz de un foco, de a (foco) a b."""
    a, b = Vector(a), Vector(b)
    m = _mat_haz("c%02x%02x%02x%d" % (*col, round(fuerza * 1000)), col, fuerza, cono=True)
    N, vs, cs, uv = 40, [], [], []
    q = (b - a).to_track_quat("Z", "Y").to_matrix()
    L = (b - a).length
    for i in range(N):
        g = 2 * math.pi * i / N
        e = Vector((math.cos(g), math.sin(g), 0))
        vs += [a + q @ (e * r0), a + q @ (e * r1 + Vector((0, 0, L)))]
    for i in range(N):
        j = (i + 1) % N
        cs.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        uv += [(0, 0), (0, 0), (0, 1), (0, 1)]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(v) for v in vs], [], cs)
    lay = me.uv_layers.new(name="UVMap")
    for i, w in enumerate(uv):
        lay.data[i].uv = w
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return _sin_sombra(_obj(nombre, me, m))


def halo(nombre, c, r, col, fuerza=0.8, normal=(0, 1, 0.12)):
    """Resplandor alrededor de una luz, plano y de cara a la cámara."""
    nm = "de_halo_%02x%02x%02x%d" % (*col, round(fuerza * 100))
    m = bpy.data.materials.get(nm)
    if m is None:
        m = fondos._halo(col, fuerza)
        m.name = nm
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name="UVMap")
    for i, w in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[i].uv = w
    return _sin_sombra(_obj(nombre, me, m, c, Vector(normal).to_track_quat("Z", "Y").to_euler()))


def neon(nombre, puntos, col, r=0.022, brillo=7.0, resplandor=0.5):
    o = cable(nombre, puntos, r, _m("neon_%02x%02x%02x" % tuple(col), col, 0.4, brillo))
    if resplandor:
        for i, (a, b) in enumerate(zip(puntos, puntos[1:])):
            a, b = Vector(a), Vector(b)
            c, h = (a + b) / 2 + Vector((0, -0.01, 0)), halo(f"{nombre}_h{i}", (0, 0, 0), 1.0, col, resplandor)
            d = b - a
            h.location, h.rotation_euler = c + Vector((0, 0.03, 0)), (math.pi / 2, math.atan2(-d.z, d.x) if abs(d.x) > 1e-6 else math.pi / 2, 0)
            h.scale = (d.length / 2 + 0.35, 0.42, 1)
    return o


def foco_area(nombre, loc, hacia, energia, ancho, alto, col=(255, 236, 206), abertura=40):
    L = bpy.data.lights.new("de_" + nombre, "AREA")
    L.shape, L.size, L.size_y, L.energy, L.color, L.spread = "RECTANGLE", ancho, alto, energia, _col(col), math.radians(abertura)
    o = bpy.data.objects.new("de_" + nombre, L)
    _coleccion().objects.link(o)
    o.location, o.rotation_euler = loc, Vector(hacia).to_track_quat("-Z", "Y").to_euler()
    return o


# ------------------------------------------------------------------ paredes y suelos
def pared(nombre, dibujo=None, arriba=0.62, z0=0.3, z1=4.6, grano=0.10, rincon=0.32):
    """Degradado (más oscura arriba y en los rincones), manchas suaves y, si se pide, un dibujo: dibujo(k, x, z, color) -> color."""
    m = bpy.data.materials.get(nombre)
    if m is None or not m.use_nodes:
        return
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or b.inputs["Base Color"].is_linked:
        return
    k = Nodos(m.node_tree)
    c = tuple(b.inputs["Base Color"].default_value)[:3]
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    x, y, z = k.sep(p)[:3]
    col = dibujo(k, x, z, c) if dibujo else (*c, 1)
    no = k.n("ShaderNodeTexNoise", p)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.9, 4.0
    lej = k.suave(k.m("ABSOLUTE", x), 1.4, 4.2)
    f = k.m("MULTIPLY", k.m("SUBTRACT", 1.0, k.m("MULTIPLY", k.suave(z, z0 + 1.6, z1), 1.0 - arriba)), k.m("SUBTRACT", 1.0, k.m("MULTIPLY", lej, rincon)))
    f = k.m("MULTIPLY", f, k.m("ADD", 1.0 - grano, k.m("MULTIPLY", no.outputs[0], 2 * grano)))
    col = k.mezcla(1.0, col, k.xyz(f, f, f), "MULTIPLY")
    k.pon(b, "Base Color", col)
    n2 = k.n("ShaderNodeTexNoise", p)
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 26.0, 3.0
    bu = k.n("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.10, 0.02
    k.pon(bu, "Height", n2.outputs[0])
    if not b.inputs["Normal"].is_linked:
        k.pon(b, "Normal", bu.outputs[0])
    m["vinilo"] = m["pulido"] = True


def suelo(nombre, rug0=0.12, rug1=0.42, oscuro=0.90, tablas=0.0):
    """Brillo irregular: el suelo refleja a ratos, como si lo acabaran de fregar. tablas: ancho de los listones de madera."""
    m = bpy.data.materials.get(nombre)
    if m is None or not m.use_nodes:
        return
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or b.inputs["Roughness"].is_linked:
        return
    k = Nodos(m.node_tree)
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    no = k.n("ShaderNodeTexNoise", p)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.75, 3.0
    k.pon(b, "Roughness", k.m("ADD", rug0, k.m("MULTIPLY", k.suave(no.outputs[0], 0.38, 0.62), rug1 - rug0)))
    if not b.inputs["Base Color"].is_linked:
        c = tuple(b.inputs["Base Color"].default_value)[:3]
        col = k.mezcla(k.suave(no.outputs[0], 0.35, 0.7), tuple(v * oscuro for v in c), c)
        if tablas:                                                    # listones hacia el fondo, cada uno con su tono y su junta
            x, y = k.sep(p)[:2]
            i = k.m("FLOOR", k.m("DIVIDE", x, tablas))
            yy = k.m("ADD", y, k.m("MULTIPLY", k.n("ShaderNodeTexWhiteNoise", k.xyz(i, 7.0, 0.0)).outputs["Value"], 1.7))
            w = k.n("ShaderNodeTexWhiteNoise", k.xyz(i, k.m("FLOOR", k.m("DIVIDE", yy, 1.7)), 1.0)).outputs["Value"]
            v = k.m("ADD", 0.80, k.m("MULTIPLY", w, 0.32))
            veta = k.n("ShaderNodeTexNoise", k.v("MULTIPLY", p, (26.0, 1.6, 1.0)))
            veta.inputs["Scale"].default_value, veta.inputs["Detail"].default_value = 1.0, 3.0
            v = k.m("MULTIPLY", v, k.m("ADD", 0.90, k.m("MULTIPLY", veta.outputs[0], 0.2)))
            j = k.m("MAXIMUM", k.m("LESS_THAN", k.m("FLOORED_MODULO", x, tablas), 0.010), k.m("LESS_THAN", k.m("FLOORED_MODULO", yy, 1.7), 0.010))
            v = k.m("MULTIPLY", v, k.m("SUBTRACT", 1.0, k.m("MULTIPLY", j, 0.5)))
            col = k.mezcla(1.0, col, k.xyz(v, v, v), "MULTIPLY")
        k.pon(b, "Base Color", col)
    b.inputs["Coat Weight"].default_value = 0.0
    m["vinilo"] = m["pulido"] = True


def _rayas_papel(ancho, claro=1.10):
    def d(k, x, z, c):
        f = k.m("LESS_THAN", k.m("FLOORED_MODULO", x, 2 * ancho), ancho)
        return k.mezcla(f, c, tuple(min(1.0, v * claro) for v in c))
    return d


def _bloques(w, h, junta=0.018, tono=0.80):
    """Ladrillo o bloque: hiladas a matajunta."""
    def d(k, x, z, c):
        fila = k.m("FLOOR", k.m("DIVIDE", z, h))
        xx = k.m("ADD", x, k.m("MULTIPLY", k.m("FLOORED_MODULO", fila, 2.0), w / 2))
        jx = k.m("LESS_THAN", k.m("FLOORED_MODULO", xx, w), junta)
        jz = k.m("LESS_THAN", k.m("FLOORED_MODULO", z, h), junta)
        wn = k.n("ShaderNodeTexWhiteNoise", k.xyz(k.m("FLOOR", k.m("DIVIDE", xx, w)), fila, 0.0))
        c2 = k.mezcla(k.m("MULTIPLY", wn.outputs["Value"], 0.35), c, tuple(v * 0.72 for v in c))
        return k.mezcla(k.m("MAXIMUM", jx, jz), c2, tuple(v * tono * 0.8 for v in c))
    return d


# ------------------------------------------------------------------ objetos
def camiseta(nombre, c, col, vivo, num=None, s=1.0, rot=0.0):
    """Camiseta plana colgada o enmarcada, sin escudo."""
    g = bpy.data.objects.new("de_" + nombre, None)
    _coleccion().objects.link(g)
    g.location, g.scale, g.rotation_euler = c, (s,) * 3, (0, 0, rot)
    m, v = _m("cam_%02x%02x%02x" % tuple(col), col, 0.75), _m("cam_%02x%02x%02x" % tuple(vivo), vivo, 0.75)
    caja(nombre + "_c", (0, 0, 0), (0.21, 0.035, 0.28), m, bisel=0.03, padre=g)
    for sx in (-1, 1):
        caja(f"{nombre}_m{sx}", (0.265 * sx, 0, 0.17), (0.09, 0.033, 0.075), m, (0, 0.55 * sx, 0), 0.025, g)
        caja(f"{nombre}_p{sx}", (0.335 * sx, 0, 0.125), (0.014, 0.036, 0.078), v, (0, 0.55 * sx, 0), 0.008, g)
    caja(nombre + "_v", (0, 0, 0.275), (0.075, 0.037, 0.018), v, bisel=0.01, padre=g)
    if num:
        o = letra(nombre + "_n", num, (0, 0.04, 0.02), 0.26, v, 0.006)
        o.parent = g
    return g


def balon_deco(nombre, c, r, padre=None):
    from .escenario import balon
    b = balon((0, 0, 0), r)
    b.name = "de_" + nombre
    for q in list(b.users_collection):
        q.objects.unlink(b)
    _coleccion().objects.link(b)
    b.location, b.rotation_euler, b.parent = c, (random.Random(nombre).uniform(0, 6), 0.7, 0.3), padre
    return b


def guirnalda(nombre, a, b, caida, n, cols, tipo="bombillas", brillo=9.0):
    """Cuerda entre a y b con bombillas (con halo) o banderines."""
    a, b = Vector(a), Vector(b)
    p = [a.lerp(b, i / 24) - Vector((0, 0, caida * 4 * (i / 24) * (1 - i / 24))) for i in range(25)]
    cable(nombre, p, 0.008, _m("cuerda", (60, 52, 58), 0.8))
    for i in range(n):
        u = (i + 0.5) / n
        q = a.lerp(b, u) - Vector((0, 0, caida * 4 * u * (1 - u)))
        c = cols[i % len(cols)]
        if tipo == "bombillas":
            bola(f"{nombre}{i}", q - Vector((0, 0, 0.06)), (0.042, 0.042, 0.055), _m("bombi_%02x%02x%02x" % tuple(c), c, 0.3, brillo), seg=12)
            halo(f"{nombre}h{i}", q + Vector((0, 0.05, -0.06)), 0.27, c, 0.42)
        else:
            me = bpy.data.meshes.new(nombre)
            me.from_pydata([(-0.13, 0, 0), (0.13, 0, 0), (0, 0.01, -0.30)], [], [(0, 1, 2)])
            o = _obj(f"{nombre}{i}", me, _m("band_%02x%02x%02x" % tuple(c), c, 0.8), q)
            _mece(o, 1, 0.16, 1.4 + 0.3 * (i % 3), i * 0.9)


def _mece(o, eje, amp, per, fase, n=140):
    """Balanceo continuo (claves a 24 por segundo; vida.a_fps las estira)."""
    base = o.rotation_euler[eje if eje else 0]
    o.rotation_mode = "XYZ"
    e = 0 if eje == 1 else eje
    for f in range(1, n, 6):
        r = list(o.rotation_euler)
        r[e] = base + amp * math.sin(2 * math.pi * (f / 24) / per + fase)
        o.rotation_euler = r
        o.keyframe_insert("rotation_euler", index=e, frame=f)


def cuadro(nombre, c, w, h, col, marco=(120, 76, 44), pinta=None):
    caja(nombre + "_m", c, (w / 2 + 0.05, 0.03, h / 2 + 0.05), _m("marco_%02x%02x%02x" % tuple(marco), marco, 0.45, barniz=0.3), bisel=0.02)
    f = (c[0], c[1] + 0.032, c[2])
    caja(nombre + "_f", f, (w / 2, 0.006, h / 2), _m("lienzo_%02x%02x%02x" % tuple(col), col, 0.7))
    if pinta:
        pinta(nombre, (f[0], f[1] + 0.012, f[2]), w, h)


def _pinta_campo(nombre, c, w, h):
    """Pizarra táctica: líneas del campo, fichas de dos colores y una flecha."""
    bl = _m("tiza", (250, 250, 250), 0.6, 0.15)
    x, y, z = c
    for a, b in (((0, -h / 2 + 0.03), (0, h / 2 - 0.03)),):
        tubo(nombre + "_l", (x + a[0], y, z + a[1]), (x + b[0], y, z + b[1]), 0.006, bl)
    for sx in (-1, 1):
        q = [(x + sx * (w / 2 - 0.02), y, z - h * 0.24), (x + sx * (w / 2 - 0.2), y, z - h * 0.24), (x + sx * (w / 2 - 0.2), y, z + h * 0.24), (x + sx * (w / 2 - 0.02), y, z + h * 0.24)]
        for i in range(3):
            tubo(f"{nombre}_a{sx}{i}", q[i], q[i + 1], 0.006, bl)
    N = 28
    ps = [(x + 0.12 * math.cos(2 * math.pi * i / N), y, z + 0.12 * math.sin(2 * math.pi * i / N)) for i in range(N + 1)]
    cable(nombre + "_o", ps, 0.006, bl)
    rng = random.Random(4)
    for i in range(10):
        s = 1 if i < 5 else -1
        bola(f"{nombre}_j{i}", (x + s * rng.uniform(0.12, w / 2 - 0.08), y + 0.01, z + rng.uniform(-h / 2 + 0.07, h / 2 - 0.07)), (0.036, 0.016, 0.036), _m("ficha_r", (236, 44, 54), 0.3, 0.2) if s > 0 else _m("ficha_a", (40, 110, 240), 0.3, 0.2), seg=14)
    am = _m("flecha", (255, 220, 60), 0.5, 0.6)
    cable(nombre + "_f", [(x + w * 0.30, y + 0.01, z - h * 0.30), (x + w * 0.05, y + 0.01, z - h * 0.05), (x - w * 0.10, y + 0.01, z + h * 0.28), (x - w * 0.32, y + 0.01, z + h * 0.12)], 0.011, am)
    tubo(nombre + "_p", (x - w * 0.31, y + 0.01, z + h * 0.125), (x - w * 0.37, y + 0.01, z + h * 0.075), 0.035, am, 0.001, lados=12)


def planta(nombre, c, s=1.0):
    g = bpy.data.objects.new("de_" + nombre, None)
    _coleccion().objects.link(g)
    g.location, g.scale = c, (s,) * 3
    tubo(nombre + "_t", (0, 0, 0), (0, 0, 0.34), 0.15, _m("tiesto", (224, 120, 84), 0.7), 0.2, g, 28)
    v = [_m(f"hoja{i}", q, 0.55) for i, q in enumerate(((52, 150, 84), (84, 184, 96), (36, 122, 74)))]
    rng = random.Random(nombre)
    for i in range(13):
        a, e, L = 2.4 * i, rng.uniform(0.55, 1.35), rng.uniform(0.45, 0.8)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e) * 0.7, math.sin(e)))
        o = bola(f"{nombre}_h{i}", Vector((0, 0, 0.36)) + d * L * 0.62, (0.085, 0.02, L * 0.52), v[i % 3], g, 14)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        _mece(o, 1, 0.03, 2.4, i)
    return g


def vapor(nombre, c, n, col=(255, 255, 255), sube=1.6, ancho=0.35, talla=0.32, fuerza=0.35, per=3.0, semilla=1):
    """Volutas que suben despacio en bucle: usa el humo de fx, con menos cuerpo."""
    from . import fx
    if not fx.activos():
        return
    m = fx._mat("fx_vapor_%02x%02x%02x" % tuple(col), col, 0.5, blando=True)
    rng = random.Random(semilla)
    for i in range(n):
        o = fx._pieza(fx._bola(m))
        f0, x0, y0, s0 = i / n, rng.uniform(-ancho, ancho), rng.uniform(-0.15, 0.15), talla * rng.uniform(0.75, 1.3)
        for f in range(1, 150, 4):
            u = (f0 + f / 24 / per) % 1.0
            o.location = Vector(c) + Vector((x0 + 0.16 * math.sin(3.1 * u + i), y0, sube * u))
            q = s0 * (0.45 + 0.9 * u)
            o.scale = (q, q, q)
            o.color = (1, 1, 1, fuerza * min(1.0, u / 0.2) * max(0.0, 1 - u) ** 0.8 * 2)
            for path in ("location", "scale", "color"):
                o.keyframe_insert(path, frame=f)
        for fc in all_fcurves(o):                                     # al volver a empezar no cruza la pantalla
            ks = fc.keyframe_points
            for a, b in zip(ks, ks[1:]):
                a.interpolation = "CONSTANT" if (f0 + b.co.x / 24 / per) % 1.0 < (f0 + a.co.x / 24 / per) % 1.0 else "LINEAR"


# ------------------------------------------------------------------ sitios
def _vestuario(sc):
    pared("pared_v", _bloques(0.62, 0.31), arriba=0.60, z1=5.0)
    suelo("baldosa", 0.10, 0.34, 0.93)
    yb = -8.80
    caja("franja_v", (0, yb, 2.98), (5, 0.012, 0.075), _m("franja_v", (250, 196, 50), 0.5))
    caja("franja_v2", (0, yb, 2.84), (5, 0.012, 0.03), _m("franja_v2", (30, 74, 168), 0.5))
    cuadro("pizarra", (-0.95, yb + 0.02, 3.62), 1.35, 0.78, (44, 140, 84), (226, 230, 238), _pinta_campo)
    for i, x in enumerate((-1.2, 1.2)):                               # fluorescentes
        caja(f"tubo_s{i}", (x, -7.7, 4.62), (0.62, 0.09, 0.03), _m("chapa", (210, 216, 226), 0.4))
        tubo(f"tubo{i}", (x - 0.56, -7.7, 4.55), (x + 0.56, -7.7, 4.55), 0.032, _m("fluor", (232, 244, 255), 0.3, 9.0))
        h = halo(f"tubo_h{i}", (x, -7.6, 4.55), 1.0, (206, 228, 255), 0.5)
        h.scale = (1.15, 0.55, 1)
    cable("tuberia", [(-5, yb + 0.1, 4.25), (0, yb + 0.1, 4.25), (5, yb + 0.1, 4.25)], 0.055, _m("tuberia", (214, 104, 60), 0.35, barniz=0.4))
    for x in (-2.6, -0.2, 2.2):
        tubo(f"abraz{x}", (x - 0.05, yb + 0.1, 4.25), (x + 0.05, yb + 0.1, 4.25), 0.075, _m("abraz", (150, 158, 172), 0.35))
    # percha con camisetas en la segunda y la penúltima taquilla
    for i, (x, c, v, nu) in enumerate(((2.52, (250, 214, 40), (24, 120, 60), "9"), (-2.52, (214, 40, 54), (250, 250, 250), "4"), (0.9, (250, 250, 252), (40, 100, 220), "11"))):
        if cabe((x, -8.02, 1.72), (0.36, 0.05, 0.32)):
            tubo(f"gancho{i}", (x, -8.18, 2.09), (x, -8.0, 2.09), 0.014, _m("abraz", (150, 158, 172), 0.35))
            camiseta(f"camv{i}", (x, -8.03, 1.74), c, v, nu, 0.98, 0.05 * (-1) ** i)
    # sobre el banco y debajo
    for i, x in enumerate((1.35, 1.12)):
        if cabe((x, -7.6, 0.57), (0.12, 0.14, 0.08)):
            tubo(f"toalla{i}", (x, -7.78, 0.56), (x, -7.42, 0.56), 0.085, _m("toalla", ((255, 255, 255), (120, 196, 240))[i], 0.95) if i == 0 else _m("toalla2", (120, 196, 240), 0.95))
    for i, x in enumerate((-1.30, -1.50)):
        if cabe((x, -7.6, 0.6), (0.06, 0.06, 0.14)):
            tubo(f"bote{i}", (x, -7.6, 0.48), (x, -7.6, 0.70), 0.05, _m("bote", (60, 170, 250), 0.15, barniz=0.8))
            tubo(f"bote_t{i}", (x, -7.6, 0.70), (x, -7.6, 0.755), 0.034, _m("bote_t", (255, 120, 40), 0.4), 0.02)
    for i, q in enumerate(((-2.75, -7.75, 0.19), (-2.42, -7.62, 0.19), (-2.6, -7.45, 0.19), (-2.6, -7.62, 0.47))):
        if cabe(q, (0.19,) * 3):
            balon_deco(f"bv{i}", q, 0.19)
    foco_area("taq_l", (0, -7.35, 4.4), (0, -0.62, -1), 95, 3.4, 0.2, (226, 240, 255), 120)
    vapor("ducha", (2.7, -8.0, 0.4), 7, (236, 244, 255), 2.4, 0.5, 0.5, 0.20, 4.2)
    return dict(motas=((0, -6.6, 1.6), (232, 244, 255), 26))


def _garaje(sc):
    pared("hormigon", _bloques(1.7, 1.05, 0.014, 0.9), arriba=0.42, z1=4.4, grano=0.16)
    suelo("asfalto", 0.06, 0.42, 0.72)
    y = -9.47
    ro, ce = (255, 60, 170), (50, 214, 255)
    neon("neon_a", [(5.0, y, 2.62), (1.6, y, 2.62)], ro, 0.026)
    neon("neon_b", [(0.20, y, 2.62), (-5.0, y, 2.62)], ro, 0.026)
    neon("neon_c", [(5.0, y, 2.86), (1.6, y, 2.86)], ce, 0.026)
    neon("neon_d", [(0.20, y, 2.86), (-5.0, y, 2.86)], ce, 0.026)
    for i, x in enumerate((-1.35, 1.35)):                             # campanas con su cono
        cable(f"cab_l{i}", [(x, -7.6, 6.2), (x, -7.6, 4.5)], 0.012, _m("cuerda", (60, 52, 58), 0.8))
        tubo(f"camp{i}", (x, -7.6, 4.28), (x, -7.6, 4.55), 0.34, _m("campana", (36, 44, 60), 0.4, barniz=0.5), 0.07, lados=32)
        bola(f"camp_b{i}", (x, -7.6, 4.27), (0.15, 0.15, 0.07), _m("camp_luz", (255, 226, 170), 0.3, 14.0), seg=16)
        cono(f"camp_c{i}", (x, -7.6, 4.26), (x, -7.6, 0.02), 0.22, 1.5, (255, 224, 170), 0.22)
        halo(f"camp_h{i}", (x, -7.4, 4.27), 0.75, (255, 224, 170), 0.8)
        foco_area(f"camp_f{i}", (x, -7.6, 4.2), (0, 0, -1), 130, 0.5, 0.5, (255, 222, 168), 100)
    go = _m("goma", (28, 28, 34), 0.75)
    for i in range(4):
        c = (3.15 + 0.03 * (i % 2), -8.75, 0.13 + 0.25 * i)
        if cabe(c, (0.4, 0.4, 0.12)):
            bm = bmesh.new()
            N, K, R, r = 32, 12, 0.29, 0.125
            for a in range(N):
                for b in range(K):
                    A, B = 2 * math.pi * a / N, 2 * math.pi * b / K
                    bm.verts.new(((R + r * math.cos(B)) * math.cos(A), (R + r * math.cos(B)) * math.sin(A), r * math.sin(B)))
            bm.verts.ensure_lookup_table()
            for a in range(N):
                for b in range(K):
                    bm.faces.new([bm.verts[q] for q in (a * K + b, ((a + 1) % N) * K + b, ((a + 1) % N) * K + (b + 1) % K, a * K + (b + 1) % K)])
            _obj(f"rueda{i}", _bm("rueda", bm, True), go, c)
    for i, x in enumerate((-3.1, -2.75)):
        if cabe((x, -8.6, 0.28), (0.2, 0.2, 0.28)):
            tubo(f"cono{i}", (x, -8.6, 0.03), (x, -8.6, 0.55), 0.16, _m("cono_t", (255, 110, 30), 0.5), 0.03, lados=28)
            tubo(f"cono_b{i}", (x, -8.6, 0.24), (x, -8.6, 0.35), 0.118, _m("cono_b", (250, 250, 250), 0.5), 0.092, lados=28)
            caja(f"cono_p{i}", (x, -8.6, 0.02), (0.2, 0.2, 0.02), _m("cono_t", (255, 110, 30), 0.5), bisel=0.01)
    for z, r, c in ((5.0, 0.09, (200, 70, 60)), (5.28, 0.06, (150, 160, 176))):
        cable(f"tub{z}", [(-6, -9.3, z), (0, -9.3, z), (6, -9.3, z)], r, _m("tub_%d" % c[0], c, 0.4))
    foco_area("neon_l", (1.0, -9.0, 2.75), (0.05, 1, -0.25), 75, 7.0, 0.3, (214, 120, 240), 160)
    return dict(motas=((0, -6.8, 1.8), (255, 226, 180), 24))


def _ventana_oscura():
    m = bpy.data.materials.get("ventana_c")
    if m is None or not m.use_nodes:
        return False
    b = m.node_tree.nodes.get("Principled BSDF")
    c = b.inputs["Base Color"].default_value
    return c[0] + c[1] + c[2] < 0.55


def _casa(sc):
    pared("pared_casa", _rayas_papel(0.34, 1.16), arriba=0.58, z1=4.6)
    suelo("tarima", 0.16, 0.42, 0.92, 0.24)
    noche = _ventana_oscura()
    dentro = bpy.data.objects.get("casa_fondo") is not None
    if not dentro:
        return {}
    y = -8.69
    # cuadros a la izquierda de la pantalla (x > 0)
    cuadro("cuadro_a", (2.35, y, 3.18), 0.62, 0.78, (238, 230, 214), (110, 66, 38))
    camiseta("cam_marco", (2.35, y + 0.05, 3.18), (206, 30, 46), (250, 250, 250), "7", 0.86)
    if cabe((1.62, y + 0.02, 3.62), (0.22, 0.03, 0.18)):
        cuadro("cuadro_b", (1.62, y, 3.66), 0.36, 0.28, (120, 190, 240), (250, 246, 238))
        bola("cuadro_bola", (1.62, y + 0.05, 3.64), (0.075, 0.02, 0.075), _m("tiza", (250, 250, 250), 0.6, 0.15), seg=18)
    guirnalda("luces", (3.4, y + 0.08, 4.35), (-3.4, y + 0.08, 4.35), 0.24, 13, ((255, 214, 140), (255, 190, 110)), brillo=10.0)
    if cabe((-3.05, -8.2, 0.7), (0.3, 0.3, 0.7)):
        planta("ficus", (-3.05, -8.2, 0), 1.45)
    for i, (x, c) in enumerate(((0.92, (250, 186, 60)), (-0.92, (240, 112, 92)))):
        if cabe((x, -8.12, 0.78), (0.2, 0.06, 0.2), 0.0) or bpy.data.objects.get("sofa_base") is not None:
            caja(f"cojin{i}", (x, -8.13, 0.72), (0.2, 0.075, 0.2), _m(f"cojin{i}", c, 0.9), (0.25, 0.12 * (-1) ** i, 0.1), 0.07)
    # cortinas de la ventana y luz que entra
    te = _m("cortina", (250, 240, 226), 0.9)
    for sx in (-1, 1):
        x0 = -2.15 + sx * 0.92
        for i in range(5):
            tubo(f"cort{sx}{i}", (x0 + 0.075 * (i - 2), -8.58 + 0.035 * (i % 2), 1.35), (x0 + 0.060 * (i - 2), -8.58 + 0.035 * (i % 2), 3.45), 0.055, te, 0.045)
    tubo("cort_b", (-3.35, -8.58, 3.47), (-0.95, -8.58, 3.47), 0.022, _m("cort_b", (120, 76, 44), 0.4))
    if noche:
        haz("luna_h", (-2.15, -8.62, 2.45), 1.4, 1.5, (0.55, 1.0, -0.62), 3.6, (130, 160, 255), 0.09)
    else:
        haz("sol_h", (-2.15, -8.62, 2.45), 1.4, 1.5, (0.55, 1.0, -0.62), 4.2, (255, 222, 160), 0.15)
        foco_area("sol_v", (-2.15, -8.5, 2.5), (0.55, 1.0, -0.62), 90, 1.3, 1.4, (255, 220, 160), 24)
        m = bpy.data.materials["ventana_c"]
        b = m.node_tree.nodes["Principled BSDF"]
        k = Nodos(m.node_tree)
        z = k.sep(k.n("ShaderNodeNewGeometry").outputs["Position"])[2]
        c = k.rampa(k.suave(z, 1.65, 3.25), [(0.0, _col((255, 224, 170))), (0.45, _col((190, 226, 255))), (1.0, _col((96, 176, 250)))])
        k.pon(b, "Emission Color", c)
        b.inputs["Emission Strength"].default_value = 1.15
    halo("lamp_h", (2.35, -7.85, 1.93), 0.95, (255, 214, 140), 0.55)
    if bpy.data.objects.get("coc_fondo") is not None:
        _cocina(bpy.data.objects["coc_fondo"].location.x)
    return dict(motas=((-0.6, -6.6, 1.7), (255, 232, 190), 34))


def _sala(sc):
    def tablero(k, x, z, c):
        jx = k.m("LESS_THAN", k.m("FLOORED_MODULO", k.m("ADD", x, 0.45), 0.9), 0.02)
        zo = k.m("LESS_THAN", k.m("ABSOLUTE", k.m("SUBTRACT", z, 1.25)), 0.02)
        return k.mezcla(k.m("MAXIMUM", jx, zo), c, tuple(v * 0.45 for v in c))
    pared("s_pared", tablero, arriba=0.50, z1=5.0)
    suelo("s_suelo", 0.07, 0.24, 0.80)
    from .video_robo import YV
    oro = _m("oro_d", (250, 190, 70), 0.25, 0.15, 0.6)
    yb = YV - 0.48
    caja("moldura", (0, yb, 4.55), (6, 0.03, 0.035), oro)
    caja("moldura2", (0, yb, 4.72), (6, 0.03, 0.018), oro)
    for i, x in enumerate((-1.25, -0.42, 0.42, 1.25)):                # focos con su cono sobre la vitrina
        tubo(f"foco_s{i}", (x, YV + 0.95, 4.86), (x, YV + 0.80, 4.62), 0.07, _m("campana", (36, 44, 60), 0.4, barniz=0.5), 0.09, lados=20)
        bola(f"foco_b{i}", (x, YV + 0.795, 4.61), (0.06, 0.06, 0.03), _m("camp_luz", (255, 226, 170), 0.3, 14.0), seg=12)
        cono(f"foco_c{i}", (x, YV + 0.79, 4.6), (x * 1.05, YV + 0.05, 1.0), 0.07, 0.62, (255, 220, 150), 0.26)
        halo(f"foco_h{i}", (x, YV + 0.9, 4.6), 0.42, (255, 224, 170), 0.8)
    for i, (x, c, v, nu) in enumerate(((2.62, (120, 185, 235), (250, 250, 252), "10"), (-2.62, (250, 250, 252), (40, 100, 220), "8"))):
        cuadro(f"marco{i}", (x, yb, 2.55), 0.92, 1.12, (240, 234, 222), (212, 158, 60))
        camiseta(f"cam_s{i}", (x, yb + 0.07, 2.55), c, v, nu, 1.18)
        foco_area(f"marco_l{i}", (x, yb + 0.9, 3.9), (0, -0.55, -1), 22, 0.4, 0.2, (255, 226, 180), 60)
    te = _m("terciopelo", (170, 24, 48), 0.85)
    for sx in (-1, 1):                                                # postes con cordón a los lados
        ps = [(sx * 2.05, YV + 0.75), (sx * 2.95, YV + 0.95)]
        for i, (x, y) in enumerate(ps):
            if cabe((x, y, 0.45), (0.13, 0.13, 0.45)):
                tubo(f"poste{sx}{i}", (x, y, 0.0), (x, y, 0.86), 0.028, oro)
                tubo(f"poste_b{sx}{i}", (x, y, 0.0), (x, y, 0.035), 0.14, oro, 0.12, lados=28)
                bola(f"poste_c{sx}{i}", (x, y, 0.9), 0.05, oro, seg=16)
        (x0, y0), (x1, y1) = ps
        if cabe(((x0 + x1) / 2, (y0 + y1) / 2, 0.6), (0.4, 0.12, 0.2)):
            cable(f"cordon{sx}", [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 0.80 - 0.9 * u * (1 - u)) for u in [i / 10 for i in range(11)]], 0.032, te)
    from . import fx
    if fx.activos():                                                  # destellos en el oro
        rng = random.Random(2)
        bs = [o for o in bpy.data.objects if o.name.startswith("bo") and o.name[2:3].isdigit() and o.parent is None and not o.name.startswith("bo_")]
        for j in range(7):
            if bs:
                o = rng.choice(bs)
                fx.destello(o.matrix_world.translation + Vector((rng.uniform(-0.1, 0.1), 0.24, rng.uniform(0.02, 0.14))), 5 + 10 * j + rng.randrange(5), 0.20, 8)
    return dict(motas=((0, YV + 1.6, 1.9), (255, 226, 170), 34))


def _gimnasio(sc):
    pared("g_pared", _bloques(0.72, 0.36, 0.012, 0.92), arriba=0.66, z1=6.0, grano=0.08)
    suelo("g_suelo", 0.26, 0.46, 0.93, 0.21)
    from .video_profe import FONDO
    y = FONDO + 0.04
    m = bpy.data.materials.get("ven_c")
    if m is not None:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*_col((214, 238, 255)), 1)
        b.inputs["Emission Strength"].default_value = 1.5
    for j, x0 in enumerate((-2.15, 0.0, 2.15)):
        haz(f"gh{j}", (x0, FONDO + 0.12, 4.35), 1.6, 1.25, (0.30, 1.0, -0.98), 5.4, (255, 240, 206), 0.12, 6)
    foco_area("gsol", (0.0, FONDO + 0.4, 4.5), (0.30, 1.0, -0.98), 95, 6.0, 1.2, (255, 236, 200), 30)
    guirnalda("bander", (3.6, y + 0.12, 3.52), (-3.6, y + 0.12, 3.52), 0.16, 22, ((236, 60, 66), (255, 206, 50), (50, 130, 236), (250, 250, 250)), "banderines")
    if cabe((2.95, FONDO + 0.42, 3.2), (0.3, 0.3, 0.45)):             # canasta
        caja("tablero", (2.95, FONDO + 0.12, 3.25), (0.46, 0.03, 0.32), _m("tablero", (250, 250, 252), 0.3, barniz=0.5), bisel=0.02)
        for a, b_ in (((-0.16, -0.12), (0.16, -0.12)), ((-0.16, 0.12), (0.16, 0.12)), ((-0.16, -0.12), (-0.16, 0.12)), ((0.16, -0.12), (0.16, 0.12))):
            tubo(f"tab{a}{b_}", (2.95 + a[0], FONDO + 0.16, 3.2 + a[1]), (2.95 + b_[0], FONDO + 0.16, 3.2 + b_[1]), 0.012, _m("aro", (240, 80, 40), 0.4))
        N = 26
        cable("aro", [(2.95 + 0.21 * math.cos(2 * math.pi * i / N), FONDO + 0.38 + 0.21 * math.sin(2 * math.pi * i / N), 3.05) for i in range(N + 1)], 0.017, _m("aro", (240, 80, 40), 0.4))
        for i in range(10):
            g = 2 * math.pi * i / 10
            tubo(f"red{i}", (2.95 + 0.2 * math.cos(g), FONDO + 0.38 + 0.2 * math.sin(g), 3.04), (2.95 + 0.11 * math.cos(g + 0.5), FONDO + 0.38 + 0.11 * math.sin(g + 0.5), 2.68), 0.007, _m("tiza", (250, 250, 250), 0.6, 0.15), lados=6)
    for i, x in enumerate((-1.08, 1.08)):                             # cuerdas de trepar
        cable(f"soga{i}", [(x, FONDO + 0.55, 6.5), (x, FONDO + 0.55, 3.2), (x + 0.03, FONDO + 0.55, 1.1)], 0.030, _m("soga", (216, 178, 120), 0.95))
        bola(f"nudo{i}", (x + 0.03, FONDO + 0.55, 1.05), (0.06, 0.06, 0.085), _m("soga", (216, 178, 120), 0.95), seg=14)
    for i, q in enumerate(((2.95, FONDO + 0.45, 0.17), (2.62, FONDO + 0.52, 0.17), (2.8, FONDO + 0.42, 0.45))):
        if cabe(q, (0.17,) * 3):
            balon_deco(f"bg{i}", q, 0.17)
    return dict(motas=((0.2, -6.6, 2.0), (255, 244, 214), 44))


def _maternidad(sc):
    pared("m_pared", None, arriba=0.66, z1=4.8)
    suelo("m_suelo", 0.16, 0.36, 0.95, 0.27)
    y = -8.42
    guirnalda("ban_m", (3.5, y, 3.35), (-3.5, y, 3.35), 0.30, 17, ((120, 186, 240), (250, 250, 250), (232, 70, 80), (255, 206, 90)), "banderines")
    rng = random.Random(3)
    for sx, cs in ((1, ((96, 170, 240), (180, 218, 250), (250, 250, 252))), (-1, ((230, 60, 72), (250, 150, 150), (60, 160, 90)))):
        for i in range(4):                                            # globos, a los lados
            x, z = sx * (2.35 + 0.30 * (i % 2) + 0.12 * i), 2.35 + 0.34 * i
            o = bola(f"globo{sx}{i}", (x, -8.0 + 0.1 * (i % 2), z), (0.21, 0.21, 0.26), _m("globo_%02x%02x%02x" % cs[i % 3], cs[i % 3], 0.12, barniz=1.0), seg=28)
            cable(f"hilo{sx}{i}", [(x, -8.0, z - 0.25), (x + 0.05, -8.0, z - 0.8), (sx * 2.5, -8.0, 0.5)], 0.005, _m("tiza", (250, 250, 250), 0.6, 0.15))
            _mece(o, 1, 0.10, 2.6, i)
    for i, (c, l) in enumerate((((240, 90, 80), "A"), ((70, 150, 230), "B"), ((255, 200, 60), "C"))):
        q = (0.22 - 0.22 * i, -7.9, 0.13) if i < 2 else (0.11, -7.9, 0.39)
        if cabe(q, (0.12,) * 3):
            caja(f"cubo{i}", q, (0.12,) * 3, _m(f"cubo{i}", c, 0.5, barniz=0.3), (0, 0, 0.12 * (i - 1)), 0.02)
            letra(f"cubo_l{i}", l, (q[0], q[1] + 0.125, q[2]), 0.17, _m("tiza", (250, 250, 250), 0.6, 0.15), 0.004)
    haz("mh", (-2.6, y, 3.7), 1.6, 1.6, (0.62, 1.0, -0.86), 5.0, (255, 232, 180), 0.13)
    return dict(motas=((0, -6.6, 2.0), (255, 240, 200), 40))


def _calle(sc):
    pared("pared_h", _bloques(0.46, 0.21, 0.014, 0.94), arriba=0.72, z1=3.6)
    suelo("acera_n", 0.05, 0.38, 0.62)
    # ciudad al fondo: bloques con ventanas encendidas
    def fachada(k):
        p = k.n("ShaderNodeNewGeometry").outputs["Position"]
        x, _, z = k.sep(p)[:3]
        fx_, fz = k.m("FLOORED_MODULO", x, 0.62), k.m("FLOORED_MODULO", z, 0.80)
        v = k.m("MULTIPLY", k.m("MULTIPLY", k.m("GREATER_THAN", fx_, 0.16), k.m("LESS_THAN", fx_, 0.46)), k.m("MULTIPLY", k.m("GREATER_THAN", fz, 0.22), k.m("LESS_THAN", fz, 0.62)))
        w = k.n("ShaderNodeTexWhiteNoise", k.xyz(k.m("FLOOR", k.m("DIVIDE", x, 0.62)), k.m("FLOOR", k.m("DIVIDE", z, 0.80)), 3.0))
        on = k.m("MULTIPLY", v, k.m("GREATER_THAN", w.outputs["Value"], 0.52))
        tono = k.mezcla(k.m("GREATER_THAN", k.sep(w.outputs["Color"])[1], 0.75), _col((255, 206, 120)), _col((150, 214, 255)))
        return _col((38, 46, 92)), 0.8, (tono, k.m("MULTIPLY", on, 1.5))
    fa = fondos._material("de_fachada", fachada, bruma=False)
    rng = random.Random(6)
    for i in range(13):
        x, w, h = -10.5 + 1.75 * i, rng.uniform(0.7, 1.05), rng.uniform(4.6, 9.8)
        caja(f"torre{i}", (x, -15.5 - rng.uniform(0, 2.5), h / 2), (w, 0.6, h / 2), fa)
    bola("luna", (3.4, -30, 13.8), (1.55, 0.3, 1.55), _m("luna_c", (255, 246, 214), 0.9, 2.4), seg=40)
    halo("luna_h", (3.4, -29, 13.8), 6.4, (170, 180, 255), 0.5)
    try:
        from .video_hamburguesa import XV, YF
    except ImportError:
        return {}
    neon("neo_c", [(XV + 1.06, YF + 0.2, 3.18), (XV - 1.06, YF + 0.2, 3.18)], (255, 70, 130), 0.02, resplandor=0.42)
    guirnalda("bomb_c", (3.1, YF + 0.55, 3.42), (-1.4, YF + 0.9, 3.55), 0.32, 13, ((255, 210, 130), (255, 180, 100)), brillo=12.0)
    cono("farola_c", (1.2, -7.05, 3.7), (1.2, -7.05, 0.02), 0.10, 1.25, (255, 222, 150), 0.24)
    halo("farola_h", (1.2, -6.85, 3.76), 0.95, (255, 224, 160), 0.8)
    vapor("humo_h", (XV + 0.3, YF - 0.35, 4.4), 6, (226, 226, 246), 1.8, 0.22, 0.30, 0.24, 3.4)
    return dict(motas=((0, -6.6, 1.9), (255, 220, 160), 22))


def arbol(nombre, c, h=2.6, cols=((86, 168, 80), (120, 196, 92), (64, 142, 74)), semilla=0):
    g = bpy.data.objects.new("de_" + nombre, None)
    _coleccion().objects.link(g)
    g.location = c
    tubo(nombre + "_t", (0, 0, 0), (0.04, 0, h * 0.55), 0.09, _m("tronco", (136, 86, 54), 0.85), 0.06, g)
    rng = random.Random(semilla)
    for i in range(9):
        a, r = 2.4 * i, h * rng.uniform(0.05, 0.22)
        q = h * rng.uniform(0.17, 0.25)
        o = bola(f"{nombre}_c{i}", (r * math.cos(a), 0.7 * r * math.sin(a), h * rng.uniform(0.60, 0.92)), (q, q * 0.9, q * 0.85), _m("copa_%02x%02x%02x" % cols[i % 3], cols[i % 3], 0.85), g, 18)
        _mece(o, 1, 0.03, 2.8, i)
    return g


def mat_arena(nombre="arena_v", oscuro=(222, 162, 88), claro=(248, 208, 134)):
    """Arena con ondas del viento y manchas."""
    def monta(k):
        p = k.n("ShaderNodeNewGeometry").outputs["Position"]
        on = k.n("ShaderNodeTexWave", k.v("MULTIPLY", p, (0.35, 1.0, 1.0)))
        on.bands_direction = "Y"
        on.inputs["Scale"].default_value, on.inputs["Distortion"].default_value, on.inputs["Detail"].default_value = 1.1, 5.0, 2.0
        no = k.n("ShaderNodeTexNoise", p)
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.25, 3.0
        f = k.m("ADD", k.m("MULTIPLY", on.outputs["Fac"], 0.35), k.m("MULTIPLY", k.suave(no.outputs[0], 0.35, 0.68), 0.65))
        return k.mezcla(f, _col(oscuro), _col(claro)), 0.95, None
    return fondos._material(nombre, monta)


def mat_bloques(nombre, c1=(236, 186, 108), c2=(214, 158, 82), junta=(150, 100, 52), ancho=1.5, alto=0.62, centro=None, radio=1.0, fina=0.035):
    """Sillares en hiladas. Con `centro` (x, y), las hiladas dan la vuelta a un muro redondo de ese radio."""
    def monta(k):
        p = k.sep(k.n("ShaderNodeNewGeometry").outputs["Position"])
        if centro is None:
            u = k.m("ADD", p[0], k.m("MULTIPLY", p[1], 0.83))
        else:
            u = k.m("MULTIPLY", k.m("ARCTAN2", k.m("SUBTRACT", p[1], centro[1]), k.m("SUBTRACT", p[0], centro[0])), radio)
        br = k.n("ShaderNodeTexBrick", k.xyz(u, p[2], 0.0))
        for q, v in (("Color1", (*_col(c1), 1)), ("Color2", (*_col(c2), 1)), ("Mortar", (*_col(junta), 1)), ("Scale", 1.0),
                     ("Mortar Size", fina), ("Brick Width", ancho), ("Row Height", alto)):
            br.inputs[q].default_value = v
        no = k.n("ShaderNodeTexNoise", k.n("ShaderNodeNewGeometry").outputs["Position"])
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 0.8, 4.0
        return k.mezcla(1.0, br.outputs["Color"], k.rampa(no.outputs[0], [(0.32, (0.80, 0.76, 0.72)), (0.66, (1.08, 1.05, 1.0))]), "MULTIPLY"), 0.9, None
    return fondos._material(nombre, monta)


def palmera(nombre, c, h=5.0, ladeo=0.6, semilla=0):
    """Tronco curvo con anillos y nueve hojas que caen y se mecen. ladeo: metros que se inclina hacia +x."""
    g = bpy.data.objects.new("de_" + nombre, None)
    _coleccion().objects.link(g)
    g.location = c
    m1, m2 = _m("tronco_p1", (166, 118, 74), 0.9), _m("tronco_p2", (128, 86, 54), 0.9)
    pts = [Vector((ladeo * (i / 9) ** 1.7, 0, h * i / 9)) for i in range(10)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        r = 0.045 * h * (1 - 0.45 * i / 9)
        tubo(f"{nombre}_t{i}", a, b + (b - a) * 0.10, r * 0.86, (m1, m2)[i % 2], r * 1.12, g)
    rng = random.Random(semilla)
    mo = [_m("hoja_p%d" % i, q, 0.55) for i, q in enumerate(((60, 150, 66), (94, 178, 74), (40, 122, 60)))]
    for i in range(9):
        cu = bpy.data.objects.new(f"de_{nombre}_h{i}", None)
        _coleccion().objects.link(cu)
        cu.parent, cu.location = g, pts[-1]
        cu.rotation_euler = (0, 0, 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2))
        L, w, cae = h * rng.uniform(0.36, 0.46), h * 0.050, rng.uniform(0.62, 0.95)
        v, f = [], []
        for j in range(9):                                            # la hoja sube, dobla y cuelga; en V a lo ancho
            u = j / 8
            x, z, a = L * u, L * (0.42 * u - cae * u * u), w * math.sin(math.pi * min(1, u * 0.93 + 0.07)) ** 0.6
            v += [(x, -a, z - a * 0.55), (x, 0, z), (x, a, z - a * 0.55)]
            if j:
                k = 3 * j
                f += [(k - 3, k - 2, k + 1, k), (k - 2, k - 1, k + 2, k + 1)]
        me = bpy.data.meshes.new("hoja")
        me.from_pydata(v, [], f)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        _obj(f"{nombre}_ho{i}", me, mo[i % 3], padre=cu)
        _mece(cu, 1, 0.05, 2.6, i * 0.9)
    for i in range(3):
        bola(f"{nombre}_co{i}", pts[-1] + Vector((0.055 * h * math.cos(2.1 * i), 0.055 * h * math.sin(2.1 * i), -0.03 * h)), 0.030 * h, _m("coco_p", (112, 70, 42), 0.7), g, 14)
    return g


def camello(c, giro=0.0, s=1.0):
    """Camello con cara de aburrido: rumia y parpadea despacio. Mira hacia su +x."""
    g = bpy.data.objects.new("de_camello", None)
    _coleccion().objects.link(g)
    g.location, g.rotation_euler, g.scale = c, (0, 0, giro), (s, s, s)
    m, cl, os_ = _m("camello", (208, 150, 90), 0.85), _m("camello_c", (238, 198, 142), 0.85), _m("camello_o", (120, 78, 46), 0.9)
    bl, ng = _m("camello_b", (252, 250, 244), 0.25), _m("camello_n", (26, 18, 16), 0.2)
    bola("cam_cuerpo", (0, 0, 1.28), (0.78, 0.40, 0.42), m, g, 28)
    for x in (-0.30, 0.30):
        bola(f"cam_joroba{x}", (x, 0, 1.66), (0.25, 0.23, 0.32), m, g, 24)
        bola(f"cam_mechon{x}", (x, 0, 1.92), (0.13, 0.12, 0.08), os_, g, 16)
    for i, (x, y) in enumerate(((0.48, 0.2), (0.48, -0.2), (-0.48, 0.2), (-0.48, -0.2))):
        tubo(f"cam_pata{i}", (x, y, 1.12), (x, y, 0.06), 0.115, m, 0.070, g)
        bola(f"cam_rodilla{i}", (x, y, 0.60), 0.098, os_, g, 14)
        bola(f"cam_pie{i}", (x + 0.03, y, 0.06), (0.13, 0.11, 0.07), os_, g, 14)
    tubo("cam_cola", (-0.74, 0, 1.38), (-0.92, 0, 0.92), 0.035, m, 0.025, g)
    bola("cam_borla", (-0.93, 0, 0.88), (0.06, 0.06, 0.09), os_, g, 12)
    k = bpy.data.objects.new("de_cam_cuello", None)
    _coleccion().objects.link(k)
    k.parent, k.location = g, (0.60, 0, 1.36)
    tubo("cam_cuello", (0, 0, 0), (0.42, 0, 0.72), 0.19, m, 0.13, k)
    bola("cam_cabeza", (0.52, 0, 0.84), (0.29, 0.19, 0.20), m, k, 24)
    bola("cam_flequillo", (0.42, 0, 1.03), (0.15, 0.13, 0.08), os_, k, 16)
    for sy in (-1, 1):
        bola(f"cam_ojo{sy}", (0.60, 0.13 * sy, 0.95), 0.085, bl, k, 18)
        bola(f"cam_pupila{sy}", (0.655, 0.155 * sy, 0.945), 0.045, ng, k, 14)
        bola(f"cam_parpado{sy}", (0.592, 0.132 * sy, 0.975), (0.094, 0.090, 0.066), m, k, 16)
        bola(f"cam_oreja{sy}", (0.34, 0.20 * sy, 0.98), (0.05, 0.10, 0.06), m, k, 12)
        bola(f"cam_nariz{sy}", (0.985, 0.045 * sy, 0.83), (0.015, 0.022, 0.014), ng, k, 10)
    bola("cam_morro", (0.82, 0, 0.79), (0.19, 0.155, 0.125), cl, k, 20)
    j = bpy.data.objects.new("de_cam_mandibula", None)
    _coleccion().objects.link(j)
    j.parent, j.location = k, (0.70, 0, 0.72)
    bola("cam_labio", (0.10, 0, -0.03), (0.15, 0.12, 0.065), cl, j, 18)
    for f in range(1, 145, 3):                                        # rumia de lado a lado
        t = f / 24
        j.location = (0.70, 0.035 * math.sin(2 * math.pi * t / 0.7), 0.715 + 0.022 * math.cos(4 * math.pi * t / 0.7))
        j.keyframe_insert("location", frame=f)
    _mece(k, 2, 0.05, 3.1, 0.4)
    return g


def _barrio(sc):
    """Calle de casas de colores: puertas, balcones con flores, toldos, farola, árboles y baldosas."""
    for i in range(6):
        pared(f"casa_col{i}", _bloques(0.55, 0.26, 0.012, 1.05), arriba=1.0, z1=9.0, grano=0.10, rincon=0.0)
    m = bpy.data.materials.get("acera")
    if m is not None:
        b = m.node_tree.nodes["Principled BSDF"]
        k = Nodos(m.node_tree)
        x, y = k.sep(k.n("ShaderNodeNewGeometry").outputs["Position"])[:2]
        j = k.m("MAXIMUM", k.m("LESS_THAN", k.m("FLOORED_MODULO", x, 0.55), 0.016), k.m("LESS_THAN", k.m("FLOORED_MODULO", y, 0.55), 0.016))
        w = k.n("ShaderNodeTexWhiteNoise", k.xyz(k.m("FLOOR", k.m("DIVIDE", x, 0.55)), k.m("FLOOR", k.m("DIVIDE", y, 0.55)), 0.0)).outputs["Value"]
        k.pon(b, "Base Color", k.mezcla(j, k.mezcla(w, _col((176, 166, 160)), _col((206, 194, 184))), _col((128, 120, 120))))
        m["vinilo"] = m["pulido"] = True
    vb = _m("forja", (44, 48, 60), 0.45)
    fl = [_m(f"flor{i}", c, 0.8) for i, c in enumerate(((236, 70, 90), (255, 206, 70), (250, 250, 250), (226, 110, 190)))]
    ho = _m("hoja1", (84, 184, 96), 0.55)
    rng = random.Random(11)
    pu = ((60, 120, 90), (150, 60, 60), (56, 92, 150), (120, 80, 50))
    for i in range(3, 10):
        x = (i - 6) * 3.4
        casa = bpy.data.objects.get(f"casa_c{i}")
        h = casa.location.z * 2 if casa else 6.0
        caja(f"cornisa{i}", (x, -12.12, h - 0.10), (1.74, 0.16, 0.10), _m("vent_b", (250, 246, 240), 0.6), bisel=0.02)
        caja(f"zocalo{i}", (x, -12.17, 0.28), (1.69, 0.04, 0.20), _m("zocalo", (150, 140, 140), 0.8))
        caja(f"puerta{i}", (x, -12.16, 0.98), (0.36, 0.05, 0.88), _m(f"puerta{i % 4}", pu[i % 4], 0.45, barniz=0.4), bisel=0.02)
        caja(f"puerta_m{i}", (x, -12.19, 1.0), (0.43, 0.04, 0.95), _m("vent_b", (250, 246, 240), 0.6), bisel=0.02)
        bola(f"pomo{i}", (x - 0.26, -12.08, 0.95), 0.035, _m("oro_d", (250, 190, 70), 0.25, 0.15, 0.6), seg=12)
        for px in (-0.8, 0.8):                                        # jardineras con flores en las ventanas de arriba
            for pz in (1, 2):
                z = 1.3 + 1.7 * pz
                if z > h - 0.7:
                    continue
                caja(f"jard{i}{px}{pz}", (x + px, -12.02, z - 0.62), (0.40, 0.10, 0.07), _m("tiesto", (224, 120, 84), 0.7), bisel=0.02)
                for q in range(9):
                    bola(f"jf{i}{px}{pz}{q}", (x + px - 0.34 + 0.085 * q, -12.0 + 0.05 * (-1) ** q, z - 0.52 + rng.uniform(0, 0.07)), rng.uniform(0.045, 0.07), fl[(q + i) % 4] if q % 2 else ho, seg=10)
    for i, (x, c) in enumerate(((3.4, (236, 90, 80)), (-3.4, (70, 150, 200)))):       # toldos
        for q in range(8):
            caja(f"toldo{i}{q}", (x - 0.70 + 0.2 * q, -11.85, 2.18), (0.1, 0.42, 0.02), _m("toldo_b", (250, 250, 250), 0.8) if q % 2 else _m(f"toldo{i}", c, 0.8), (0.55, 0, 0))
    for i, (x, s) in enumerate(((2.05, 1), (-2.35, 2), (6.2, 3), (-6.4, 4))):
        arbol(f"arbol{i}", (x, -11.55, 0.1), 3.3 + 0.3 * (i % 2), semilla=s)
        tubo(f"alcorque{i}", (x, -11.55, 0.10), (x, -11.55, 0.13), 0.3, _m("tierra_f", (170, 112, 70), 0.9), lados=28)
    x = 0.62                                                          # farola
    tubo("faro_p", (x, -11.75, 0.1), (x, -11.75, 3.1), 0.045, vb)
    tubo("faro_b", (x, -11.75, 0.1), (x, -11.75, 0.42), 0.09, vb, 0.06)
    tubo("faro_c", (x, -11.75, 3.12), (x, -11.75, 3.48), 0.11, _m("faro_l", (255, 232, 180), 0.2, 1.6), 0.16)
    tubo("faro_t", (x, -11.75, 3.48), (x, -11.75, 3.66), 0.2, vb, 0.02)
    guirnalda("calle_g", (4.6, -11.2, 4.5), (-4.6, -11.2, 4.7), 0.5, 26, ((236, 60, 66), (255, 206, 50), (50, 130, 236), (250, 250, 250)), "banderines")
    return dict(motas=None)


def _lamas(alto=0.21, sombra=0.66):
    """Tablas horizontales: cada una con su canto en sombra."""
    def d(k, x, z, c):
        f = k.m("FRACT", k.m("DIVIDE", z, alto))
        v = k.m("SUBTRACT", k.m("ADD", sombra, k.m("MULTIPLY", k.suave(f, 0.0, 0.14), 1.05 - sombra)), k.m("MULTIPLY", f, 0.09))
        return k.mezcla(1.0, (*c, 1), k.xyz(v, v, v), "MULTIPLY")
    return d


def _cristal(nombre, cortina):
    """Vidrio con cortinas a los lados y un reflejo en diagonal (en coordenadas de cada ventana)."""
    m = bpy.data.materials.get(nombre)
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m is not None and m.use_nodes else None
    if b is None or b.inputs["Base Color"].is_linked:
        return
    k = Nodos(m.node_tree)
    c = tuple(b.inputs["Base Color"].default_value)[:3]
    gx, _, gz = k.sep(k.n("ShaderNodeTexCoord").outputs["Generated"])[:3]
    lado = k.m("ABSOLUTE", k.m("SUBTRACT", gx, 0.5))
    tela = k.m("GREATER_THAN", lado, k.m("ADD", 0.24, k.m("MULTIPLY", k.m("POWER", k.m("ABSOLUTE", k.m("SUBTRACT", gz, 0.35)), 1.5), -0.22)))
    pliegue = k.m("ADD", 0.86, k.m("MULTIPLY", k.m("SINE", k.m("MULTIPLY", gx, 75.0)), 0.14))
    r = k.m("ADD", gx, k.m("MULTIPLY", gz, 0.7))
    brillo = k.m("MULTIPLY", k.suave(r, 0.70, 0.74), k.m("SUBTRACT", 1.0, k.suave(r, 0.90, 0.94)))
    v = k.mezcla(k.m("MULTIPLY", brillo, 0.45), k.mezcla(k.suave(gz, 0.0, 1.0), tuple(q * 0.72 for q in c), c), (1.0, 1.0, 1.0))
    col = k.mezcla(tela, v, k.mezcla(1.0, (*_col(cortina), 1), k.xyz(pliegue, pliegue, pliegue), "MULTIPLY"))
    k.pon(b, "Base Color", col)
    if b.inputs["Emission Strength"].default_value > 0:
        k.pon(b, "Emission Color", col)
    m["vinilo"] = m["pulido"] = True


def _jardin(sc):
    """Las dos casas vecinas: tablas y ladrillo, tejas, contraventanas, setos con flores, buzones, tendedero y árboles que se mecen."""
    YF, noche = -10.6, bpy.data.objects.get("luna_b") is not None
    pared("casa_m0", _lamas(), arriba=0.92, z0=0.0, z1=6.0, grano=0.05, rincon=0.0)
    pared("casa_m1", _bloques(0.34, 0.135, 0.014, 0.84), arriba=0.92, z0=0.0, z1=6.0, grano=0.08, rincon=0.0)
    for i in (0, 1):
        pared(f"tejado_m{i}", _bloques(0.40, 0.19, 0.022, 0.78), arriba=1.0, z0=0.0, z1=9.0, grano=0.08, rincon=0.0)
    _cristal("vidrio_dia", (255, 240, 214))
    _cristal("vidrio_noche", (255, 170, 84))
    bl = _m("vent_b", (250, 246, 240), 0.6)
    ho, ho2 = _m("hoja1", (84, 184, 96), 0.7), _m("hoja2", (56, 146, 80), 0.7)
    fl = [_m(f"flor{i}_j", c, 0.8) for i, c in enumerate(((236, 70, 90), (255, 206, 70), (250, 250, 250), (226, 110, 190)))]
    rng = random.Random(21)
    ang = math.atan2(1.9, 2.75)
    for i, (x, cv, num, cp) in enumerate(((2.75, (255, 202, 74), "10", (120, 190, 240)), (-2.75, (74, 160, 108), "7", (214, 40, 50)))):
        d = 1 if i == 0 else -1
        for s in (-1, 1):                                             # remate blanco del tejado, contraventanas y esquinas
            caja(f"remate{i}{s}", (x + 1.375 * s, YF + 0.42, 4.33), (1.72, 0.05, 0.10), bl, (0, ang * s, 0), bisel=0.02)
            xv = x - d * 0.55
            caja(f"contrav{i}{s}", (xv + s * 0.86, YF + 0.06, 1.75), (0.20, 0.035, 0.66), _m(f"contrav{i}", cv, 0.55, barniz=0.3), bisel=0.02)
            for q in range(7):
                caja(f"lama{i}{s}{q}", (xv + s * 0.86, YF + 0.10, 1.27 + 0.16 * q), (0.145, 0.012, 0.028), _m(f"contrav_o{i}", tuple(int(v * 0.72) for v in cv), 0.6), (0.5, 0, 0))
            caja(f"esquina{i}{s}", (x + 2.33 * s, YF + 0.02, 1.7), (0.08, 0.05, 1.7), bl, bisel=0.02)
        caja(f"pico{i}", (x, YF + 0.42, 5.27), (0.11, 0.055, 0.11), bl, (0, math.pi / 4, 0), bisel=0.02)
        caja(f"alero{i}", (x, YF + 0.22, 3.36), (2.45, 0.16, 0.06), bl, bisel=0.02)
        caja(f"zocalo_j{i}", (x, YF + 0.03, 0.16), (2.36, 0.05, 0.16), _m("piedra_z", (168, 160, 158), 0.85), bisel=0.02)
        px = x + d * 1.35                                             # puerta: marco, cuarterones, felpudo y farolillo
        caja(f"marco_p{i}", (px, YF + 0.02, 1.0), (0.57, 0.05, 1.03), bl, bisel=0.02)
        for s in (-1, 1):
            for z in (0.55, 1.3):
                caja(f"cuarteron{i}{s}{z}", (px + 0.21 * s, YF + 0.10, z), (0.15, 0.02, 0.27), _m(f"puerta_c{i}", cp, 0.45, barniz=0.3), bisel=0.015)
        caja(f"felpudo{i}", (px, YF + 0.55, 0.03), (0.5, 0.26, 0.02), _m("felpudo", (150, 108, 66), 0.95), bisel=0.01)
        # número de la casa: el dorsal de cada uno
        tubo(f"placa{i}", (xv, YF + 0.02, 2.88), (xv, YF + 0.10, 2.88), 0.27, _m(f"placa{i}", cp, 0.4, barniz=0.4), lados=36)
        tubo(f"placa_b{i}", (xv, YF + 0.01, 2.88), (xv, YF + 0.07, 2.88), 0.32, bl, lados=36)
        letra(f"num{i}", num, (xv, YF + 0.115, 2.88), 0.30, _m("num_b", (255, 255, 255), 0.5), 0.02)
        z = 3.52                                                      # jardinera de la ventana de arriba
        caja(f"jard_a{i}", (x, YF + 0.50, z), (0.46, 0.11, 0.08), _m("tiesto", (224, 120, 84), 0.7), bisel=0.02)
        for q in range(11):
            bola(f"jfa{i}{q}", (x - 0.40 + 0.08 * q, YF + 0.52 + 0.05 * (-1) ** q, z + 0.12 + rng.uniform(0, 0.06)), rng.uniform(0.05, 0.075), fl[(q + i) % 4] if q % 2 else ho, seg=10)
        for q in range(8):                                            # seto con flores al pie de la fachada
            sx = d * (0.62 + 0.40 * q)
            if abs(sx - px) < 0.62:
                continue
            r = rng.uniform(0.25, 0.33)
            g = bola(f"seto{i}{q}", (sx, YF + 0.55 + rng.uniform(-0.05, 0.05), r * 0.80), (r * 1.12, r, r), ho if q % 2 else ho2, seg=18)
            for w in range(5):
                a, b = rng.uniform(0.5, 2.6), rng.uniform(0.35, 1.2)
                n = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)))
                bola(f"sflor{i}{q}{w}", g.location + Vector((n.x * r * 1.12, n.y * r, n.z * r)), rng.uniform(0.032, 0.05), fl[(q + w) % 4], seg=10)
        bx = d * 0.40                                                 # buzón
        by = -8.75 if bpy.data.objects.get("tabla10") is not None else -9.4
        tubo(f"buzon_p{i}", (bx, by, 0), (bx, by, 0.72), 0.035, _m("tronco", (136, 86, 54), 0.85))
        caja(f"buzon{i}", (bx, by, 0.84), (0.13, 0.20, 0.11), _m(f"placa{i}", cp, 0.4, barniz=0.4), bisel=0.05)
        caja(f"buzon_b{i}", (bx + 0.145 * d, by, 0.98), (0.012, 0.012, 0.10), _m("rojo_b", (236, 60, 60), 0.5))
    # tendedero de casa a casa, con las dos camisetas
    a, b = Vector((1.15, YF + 0.30, 3.18)), Vector((-1.15, YF + 0.30, 3.18))
    cable("tendedero", [a.lerp(b, t) - Vector((0, 0, 0.16 * 4 * t * (1 - t))) for t in (0, 0.25, 0.5, 0.75, 1)], 0.010, _m("cuerda", (240, 236, 226), 0.8))
    for j, (x, c, v, n) in enumerate(((0.62, (130, 196, 240), (255, 255, 255), "10"), (0.0, (250, 250, 250), (250, 250, 250), None), (-0.62, (214, 34, 46), (40, 130, 70), "7"))):
        camiseta(f"tendida{j}", (x, YF + 0.32, 2.72), c, v, n, 0.62)
    for o in bpy.data.objects:                                        # árboles de antes: fuera
        if o.name.startswith(("copa", "tronco", "estrella")) and o.type == "MESH":
            o.hide_render = True
    for i, (x, y, h) in enumerate(((6.6, -11.8, 5.6), (-6.8, -12.2, 6.0), (0.15, -16.0, 5.6), (9.8, -15.5, 7.0), (-10.2, -16.0, 7.2), (1.7, -19.0, 7.0), (-1.7, -19.5, 7.4))):
        arbol(f"arbolj{i}", (x, y, 0), h, semilla=i + 3)
    for i, (x, y, sx, sz) in enumerate(((15, -52, 22, 9), (-17, -56, 26, 11), (0, -64, 30, 8))):
        bola(f"colina{i}", (x, y, -1.5), (sx, 12, sz), _m(f"colina{i}", ((92, 178, 104), (78, 164, 100), (104, 188, 120))[i], 0.95), seg=48)
    pi = _m("losa", (206, 200, 192), 0.9)                             # losas que van hacia el fondo y margaritas
    for q in range(9):
        o = bola(f"losa{q}", (0.10 * math.sin(q * 1.7), -8.2 - 0.62 * q, 0.0), (0.26 + rng.uniform(-0.03, 0.05), 0.20, 0.035), pi, seg=20)
        o.rotation_euler = (0, 0, rng.uniform(-0.5, 0.5))
    am = _m("marg_c", (255, 200, 50), 0.7)
    for q in range(70):
        x, y = rng.uniform(-4.4, 4.4), rng.uniform(-9.0, -5.7)
        if abs(x) < 1.7 and y > -7.4:
            continue
        z = rng.uniform(0.05, 0.09)
        bola(f"marg{q}", (x, y, z), (0.050, 0.050, 0.014), fl[2], seg=10)
        bola(f"margc{q}", (x, y, z + 0.012), (0.018, 0.018, 0.014), am, seg=8)
    if noche:
        halo("luna_h", (-7.5, -45.4, 21), 5.2, (255, 240, 200), 0.55)
        return dict(motas=((0, -6.4, 1.3), (255, 226, 110), 34))      # luciérnagas
    return dict(motas=None)


def _veta(alto=0.55):
    """Madera de tabla en vertical: vetas finas y cada tabla con su tono."""
    def d(k, x, z, c):
        no = k.n("ShaderNodeTexNoise", k.v("MULTIPLY", k.n("ShaderNodeNewGeometry").outputs["Position"], (16.0, 16.0, 0.9)))
        no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.0, 4.0
        w = k.n("ShaderNodeObjectInfo").outputs["Random"]
        v = k.m("ADD", k.m("ADD", alto, k.m("MULTIPLY", no.outputs[0], 0.62)), k.m("MULTIPLY", w, 0.26))
        return k.mezcla(1.0, (*c, 1), k.xyz(v, v, v), "MULTIPLY")
    return d


def _patio(sc):
    """Jardín de domingo: valla de madera con seto, árboles que se mecen, bombillas, banderines y la mesa puesta."""
    YV = bpy.data.objects["tabla0"].location.y                        # la valla
    pared("valla", _veta(), arriba=1.0, z0=0.0, z1=9.0, grano=0.05, rincon=0.0)
    for o in bpy.data.objects:                                        # los árboles de bolas, fuera
        if o.name.startswith(("copa", "tronco")) and o.type == "MESH":
            o.hide_render = True
    rng = random.Random(31)
    for i, (x, y, h) in enumerate(((-4.4, -2.0, 4.6), (-1.7, -3.4, 5.4), (1.3, -2.2, 4.9), (4.1, -2.8, 5.6), (6.8, -2.4, 5.0), (-7.0, -3.2, 5.6))):
        arbol(f"arbolp{i}", (x, YV + y, 0), h, semilla=i + 11)
    for i, (x, sx, sz) in enumerate(((13, 20, 7.5), (-15, 24, 9), (0, 30, 6))):
        bola(f"colinap{i}", (x, YV - 40 - 3 * i, -1.0), (sx, 11, sz), _m(f"colina{i}", ((92, 178, 104), (78, 164, 100), (104, 188, 120))[i], 0.95), seg=48)
    ho, ho2 = _m("hoja1", (84, 184, 96), 0.7), _m("hoja2", (56, 146, 80), 0.7)
    fl = [_m(f"flor{i}_j", c, 0.8) for i, c in enumerate(((236, 70, 90), (255, 206, 70), (250, 250, 250), (226, 110, 190)))]
    for q in range(17):
        r = rng.uniform(0.24, 0.36)
        c = Vector((-5.2 + 0.64 * q, YV + 0.42 + rng.uniform(-0.05, 0.05), r * 0.8))
        bola(f"setop{q}", c, (r * 1.15, r, r), ho if q % 2 else ho2, seg=18)
        for w in range(5):
            a, b = rng.uniform(0.5, 2.6), rng.uniform(0.35, 1.2)
            bola(f"sflorp{q}{w}", c + Vector((math.cos(a) * math.cos(b) * r * 1.15, math.sin(a) * math.cos(b) * r, math.sin(b) * r)), rng.uniform(0.032, 0.05), fl[(q + w) % 4], seg=10)
    pos = _m("poste_m", (150, 100, 62), 0.8)
    for x in (-4.0, 4.0):
        tubo(f"poste_p{x}", (x, YV + 0.2, 0), (x, YV + 0.2, 3.35), 0.06, pos)
    guirnalda("patio_g", (4.0, YV + 0.2, 3.3), (-4.0, YV + 0.2, 3.3), 0.55, 21, ((255, 214, 120), (255, 190, 90), (255, 230, 170)), "bombillas", 8.0)
    guirnalda("patio_b", (4.0, YV + 0.24, 2.75), (-4.0, YV + 0.24, 2.75), 0.40, 25, ((122, 190, 236), (250, 250, 252), (122, 190, 236), (255, 206, 70)), "banderines")
    # la mesa, con mantel de cuadros, jarra, vasos y pan
    mx, my = -1.95, YV + 1.15
    caja("mesa_p", (mx, my, 0.74), (0.86, 0.42, 0.035), _m("mesa_m", (176, 120, 74), 0.6), bisel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tubo(f"mesa_t{sx}{sy}", (mx + 0.74 * sx, my + 0.32 * sy, 0), (mx + 0.74 * sx, my + 0.32 * sy, 0.72), 0.045, _m("mesa_m", (176, 120, 74), 0.6))
    ro, bl = _m("mantel_r", (222, 60, 60), 0.85), _m("mantel_b", (250, 248, 244), 0.85)
    for i in range(11):
        for j in range(5):
            caja(f"mantel{i}{j}", (mx - 0.75 + 0.15 * i, my - 0.32 + 0.16 * j, 0.785), (0.075, 0.08, 0.006), ro if (i + j) % 2 else bl)
        caja(f"mantel_c{i}", (mx - 0.75 + 0.15 * i, my + 0.425, 0.70), (0.075, 0.006, 0.085), bl if i % 2 else ro)
    vi, ag = _m("jarra_v", (176, 224, 246), 0.08, barniz=1.0), _m("zumo", (255, 170, 40), 0.25, 0.10)
    tubo("jarra", (mx - 0.35, my + 0.05, 0.79), (mx - 0.35, my + 0.05, 1.08), 0.095, ag, 0.08)
    tubo("jarra_c", (mx - 0.35, my + 0.05, 1.08), (mx - 0.35, my + 0.05, 1.15), 0.082, vi, 0.09)
    for i, x in enumerate((-0.08, 0.14, 0.34)):
        tubo(f"vaso{i}", (mx + x, my + 0.16 * (-1) ** i, 0.79), (mx + x, my + 0.16 * (-1) ** i, 0.93), 0.045, ag if i != 1 else vi, 0.055)
    for i in range(3):
        bola(f"pan{i}", (mx + 0.58 + 0.09 * (i - 1), my - 0.08 + 0.09 * i, 0.85), (0.13, 0.075, 0.06), _m("pan_m", (226, 160, 84), 0.7), seg=18)
    am = _m("marg_c", (255, 200, 50), 0.7)
    for q in range(46):
        x, y = rng.uniform(-4.2, 4.2), rng.uniform(YV + 0.9, YV + 4.6)
        if abs(x) < 1.7 and y > YV + 1.9:
            continue
        z = rng.uniform(0.05, 0.09)
        bola(f"marg{q}", (x, y, z), (0.050, 0.050, 0.014), fl[2], seg=10)
        bola(f"margc{q}", (x, y, z + 0.012), (0.018, 0.018, 0.014), am, seg=8)
    return dict(motas=((0, YV + 2.4, 1.3), (255, 232, 170), 26))


def estrella(nombre, c, r, m, giro=0.0, puntas=5, hueco=0.45):
    """Estrella plana de cara a la cámara."""
    v = []
    for i in range(2 * puntas):
        a, q = giro + math.pi * i / puntas, r if i % 2 == 0 else r * hueco
        v.append((q * math.sin(a), 0.0, q * math.cos(a)))
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(v + [(0, 0.02, 0)], [], [(i, (i + 1) % (2 * puntas), 2 * puntas) for i in range(2 * puntas)])
    return _obj(nombre, me, m, c)


def _litera(sc):
    """Cuarto de dos hermanos: cada mitad a rayas de su color, banderines, estrellas que brillan, pósteres, baldas y juguetes."""
    y = -7.5
    for n in ("pared1", "pared-1"):
        pared(n, _rayas_papel(0.29, 1.20 if n == "pared1" else 1.32), arriba=0.62, z0=0.6, z1=6.6, grano=0.05, rincon=0.30)
    suelo("tarima", 0.16, 0.42, 0.92, 0.26)
    guirnalda("cuarto_b", (2.7, y + 0.10, 5.25), (-2.7, y + 0.10, 5.25), 0.42, 19, ((250, 250, 252), (255, 206, 70), (60, 160, 90), (250, 250, 252), (70, 120, 220)), "banderines")
    guirnalda("cuarto_l", (2.7, y + 0.06, 4.55), (-2.7, y + 0.06, 4.55), 0.30, 15, ((255, 214, 140), (255, 190, 110)), "bombillas", 9.0)
    es = _m("estrella_b", (255, 238, 150), 0.6, 0.55)
    rng = random.Random(14)
    for i in range(13):
        estrella(f"estr{i}", (rng.uniform(-2.5, 2.5), y + 0.03, rng.uniform(5.35, 6.7)), rng.uniform(0.07, 0.15), es, rng.uniform(0, 1.2))
    for s, col, num, vivo, marco in ((1, (108, 182, 236), "10", (250, 250, 252), (250, 246, 238)), (-1, (206, 26, 42), "7", (40, 130, 70), (60, 44, 40))):
        cuadro(f"poster{s}", (1.92 * s, y + 0.02, 3.62), 0.74, 0.96, (246, 238, 220) if s > 0 else (252, 214, 96), marco)
        camiseta(f"poster_c{s}", (1.92 * s, y + 0.08, 3.62), col, vivo, num, 1.0)
        caja(f"balda_c{s}", (1.92 * s, y + 0.16, 2.52), (0.50, 0.16, 0.03), _m("vent_b", (250, 246, 240), 0.6), bisel=0.01)
        oro = _m("oro_d", (250, 190, 70), 0.25, 0.15, 0.6)
        for k, dx in enumerate((-0.32, 0.0, 0.32)):
            tubo(f"trofeo_b{s}{k}", (1.92 * s + dx, y + 0.16, 2.55), (1.92 * s + dx, y + 0.16, 2.60), 0.075, _m("negro_t", (40, 38, 46), 0.4))
            tubo(f"trofeo_c{s}{k}", (1.92 * s + dx, y + 0.16, 2.60), (1.92 * s + dx, y + 0.16, 2.70), 0.02, oro, 0.045)
            bola(f"trofeo_o{s}{k}", (1.92 * s + dx, y + 0.16, 2.78), 0.095, oro, seg=18)
    # juguetes: el cajón de los balones, las botas y la alfombra convertida en campo
    caja("cajon", (-1.95, -6.0, 0.24), (0.38, 0.28, 0.24), _m("cajon_m", (70, 130, 214), 0.6, barniz=0.2), bisel=0.03)
    caja("cajon_f", (-1.95, -5.71, 0.24), (0.30, 0.01, 0.10), _m("vent_b", (250, 246, 240), 0.6), bisel=0.01)
    for i, (dx, dz) in enumerate(((-0.17, 0.50), (0.16, 0.52), (0.0, 0.72))):
        balon_deco(f"bal_j{i}", (-1.95 + dx, -6.0, dz), 0.165)
    for i, (x, g) in enumerate(((1.86, 0.4), (2.08, 0.15))):
        o = bola(f"bota{i}", (x, -4.75, 0.075), (0.085, 0.17, 0.075), _m("bota_j", (255, 120, 40), 0.4, barniz=0.5), seg=20)
        o.rotation_euler = (0, 0, g)
        q = bola(f"bota_s{i}", (x, -4.75, 0.02), (0.09, 0.18, 0.025), _m("vent_b", (250, 246, 240), 0.6), seg=20)
        q.rotation_euler = (0, 0, g)
    ce, bl = _m("alf_v", (84, 168, 104), 0.9), _m("alf_b", (240, 246, 238), 0.9)
    tubo("alf_l", (0, -4.9, 0.024), (0, -4.9, 0.030), 1.28, bl, lados=64)
    tubo("alf_i", (0, -4.9, 0.026), (0, -4.9, 0.034), 1.21, ce, lados=64)
    caja("alf_m", (0, -4.9, 0.030), (1.22, 0.035, 0.006), bl)
    tubo("alf_c", (0, -4.9, 0.028), (0, -4.9, 0.037), 0.40, bl, lados=48)
    tubo("alf_d", (0, -4.9, 0.030), (0, -4.9, 0.040), 0.34, ce, lados=48)
    return dict(motas=((0, -6.2, 2.4), (255, 236, 200), 24))


def _pasillo(sc):
    """Pasillo de casa: papel de rayas, zócalo de madera blanca, fotos, un reloj que vuela y el cartel de «OCUPADO» en la puerta."""
    y = -5.62
    pared("pared_p", _rayas_papel(0.15, 1.12), arriba=0.60, z0=0.8, z1=5.2, grano=0.05, rincon=0.22)
    pared("azulejo", _bloques(0.26, 0.26, 0.014, 0.94), arriba=1.0, z0=0.0, z1=9.0, grano=0.04, rincon=0.0)
    suelo("tarima", 0.14, 0.40, 0.92, 0.24)
    bl, li = _m("vent_b", (250, 246, 240), 0.6), _m("junta_z", (214, 204, 192), 0.7)
    for s, a, b in ((1, 0.62, 4.7), (-1, -0.86, -4.9)):               # friso
        m, h = (a + b) / 2, abs(b - a) / 2
        caja(f"friso{s}", (m, y + 0.01, 0.52), (h, 0.025, 0.52), bl)
        caja(f"friso_r{s}", (m, y + 0.045, 1.06), (h, 0.05, 0.035), bl, bisel=0.015)
        for q in range(int(2 * h / 0.26)):
            caja(f"friso_j{s}{q}", (min(a, b) + 0.13 + 0.26 * q, y + 0.037, 0.55), (0.008, 0.003, 0.46), li)
    # el reloj: dos vueltas de aguja, dos horas
    c = Vector((1.34, y + 0.03, 2.86))
    tubo("reloj_m", c, c + Vector((0, 0.05, 0)), 0.36, _m("reloj_r", (222, 60, 60), 0.4, barniz=0.5), lados=48)
    tubo("reloj_e", c, c + Vector((0, 0.06, 0)), 0.31, bl, lados=48)
    ne = _m("negro_t", (40, 38, 46), 0.4)
    for i in range(12):
        a = math.pi * i / 6
        caja(f"reloj_h{i}", c + Vector((0.26 * math.sin(a), 0.065, 0.26 * math.cos(a))), (0.010, 0.004, 0.030 if i % 3 == 0 else 0.018), ne, (0, a, 0))
    fin = sc.frame_end or 60
    for nm, l, w, v in (("hora", 0.15, 0.018, 2 / 12), ("minuto", 0.24, 0.012, 2.0)):
        g = bpy.data.objects.new(f"de_reloj_{nm}", None)
        _coleccion().objects.link(g)
        g.location = c + Vector((0, 0.075 if nm == "hora" else 0.085, 0))
        caja(f"reloj_{nm}", (0, 0, l / 2), (w, 0.004, l / 2), ne, padre=g)
        for f in (1, fin + 6):
            g.rotation_euler = (0, -(0.6 + 2 * math.pi * v * (f - 1) / max(1, fin - 1)), 0)
            g.keyframe_insert("rotation_euler", index=1, frame=f)
        for fc in all_fcurves(g):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    bola("reloj_p", c + Vector((0, 0.09, 0)), 0.024, _m("oro_d", (250, 190, 70), 0.25, 0.15, 0.6), seg=12)
    for i, (x, z, w, h, col, cam, num) in enumerate(((-1.42, 2.62, 0.50, 0.62, (246, 238, 220), (108, 182, 236), "10"), (-2.12, 2.36, 0.46, 0.56, (252, 214, 96), (206, 26, 42), "7"), (2.10, 2.30, 0.46, 0.58, (200, 226, 210), (250, 250, 252), None))):
        cuadro(f"foto{i}", (x, y + 0.02, z), w, h, col, (120, 76, 44))
        camiseta(f"foto_c{i}", (x, y + 0.075, z), cam, (250, 250, 252), num, 0.62)
    # cartel colgado de la puerta: gira con ella
    h = bpy.data.objects.get("puerta")
    if h is not None:
        o = Vector((-0.72, -5.7, 0))
        for nm, q, d, m in (("cartel_f", Vector((-0.12, -5.625, 1.98)), (0.35, 0.012, 0.135), bl), ("cartel_r", Vector((-0.12, -5.619, 1.98)), (0.325, 0.012, 0.112), _m("rojo_c", (222, 40, 46), 0.5, barniz=0.3))):
            caja(nm, q - o, d, m, bisel=0.012, padre=h)
        t = letra("cartel_t", "OCUPADO", (0, 0, 0), 0.145, _m("num_b", (255, 255, 255), 0.5), 0.008)
        if t is not None:
            t.parent, t.location = h, Vector((-0.12, -5.600, 1.98)) - o
        for i, (a, b) in enumerate((((-0.40, 2.10), (-0.12, 2.32)), ((0.16, 2.10), (-0.12, 2.32)))):
            tubo(f"cartel_h{i}", Vector((a[0], -5.63, a[1])) - o, Vector((b[0], -5.63, b[1])) - o, 0.008, _m("cuerda", (60, 52, 58), 0.8), padre=h, lados=8)
    caja("alfombrilla", (-0.12, -5.12, 0.014), (0.56, 0.30, 0.014), _m("alfombrilla_m", (92, 176, 200), 0.95), bisel=0.01)
    caja("alfombrilla_i", (-0.12, -5.12, 0.020), (0.47, 0.22, 0.012), _m("alfombrilla_c", (240, 236, 220), 0.95), bisel=0.01)
    planta("ficus_p", (2.0, -5.22, 0), 1.25)
    return dict(motas=((0.4, -4.6, 1.8), (255, 240, 214), 22))


def _cocina(X):
    """Ventana con sol, armarios, baldas con botes, sartenes colgadas y puertas en la encimera."""
    y = -7.91
    bl, ve, ma = _m("vent_b", (250, 246, 240), 0.6), _m("armario_v", (92, 168, 150), 0.5, barniz=0.3), _m("mesa_m", (176, 120, 74), 0.6)
    vo, oro = _m("armario_o", (70, 140, 124), 0.55), _m("oro_d", (250, 190, 70), 0.25, 0.15, 0.6)
    pared("pared_coc", _rayas_papel(0.24, 1.10), arriba=0.66, z0=1.0, z1=5.6, grano=0.05, rincon=0.0)
    for i in range(6):                                                # armarios de arriba
        x = X - 2.15 + 0.86 * i
        caja(f"arm{i}", (x, y + 0.20, 4.75), (0.42, 0.20, 0.52), ve, bisel=0.02)
        caja(f"arm_p{i}", (x, y + 0.405, 4.75), (0.33, 0.012, 0.42), vo, bisel=0.015)
        bola(f"arm_t{i}", (x + 0.27 * (-1) ** i, y + 0.44, 4.44), 0.035, oro, seg=12)
    x, z, w, h = X + 1.05, 3.12, 0.62, 0.72                           # ventana
    caja("vc_m", (x, y + 0.03, z), (w + 0.09, 0.05, h + 0.09), bl, bisel=0.02)
    g = _m("vc_cielo", (150, 208, 255), 0.4, 1.15)
    caja("vc_v", (x, y + 0.075, z), (w, 0.012, h), g)
    b = g.node_tree.nodes["Principled BSDF"]
    if not b.inputs["Emission Color"].is_linked:
        k = Nodos(g.node_tree)
        zz = k.sep(k.n("ShaderNodeNewGeometry").outputs["Position"])[2]
        k.pon(b, "Emission Color", k.rampa(k.suave(zz, z - h, z + h), [(0.0, _col((255, 226, 170))), (0.45, _col((190, 226, 255))), (1.0, _col((96, 176, 250)))]))
    caja("vc_1", (x, y + 0.095, z), (0.022, 0.015, h), bl)
    caja("vc_2", (x, y + 0.095, z), (w, 0.015, 0.022), bl)
    for q in range(12):                                               # visillo a cuadros
        caja(f"vc_c{q}", (x - 0.66 + 0.12 * q, y + 0.15 + 0.012 * (-1) ** q, z + 0.56), (0.06, 0.012, 0.20), _m("mantel_r", (222, 60, 60), 0.85) if q % 2 else _m("mantel_b", (250, 248, 244), 0.85))
    caja("vc_a", (x, y + 0.16, z - h - 0.12), (w + 0.16, 0.14, 0.03), bl, bisel=0.01)
    fl = [_m(f"flor{i}_j", c, 0.8) for i, c in enumerate(((236, 70, 90), (255, 206, 70), (250, 250, 250), (226, 110, 190)))]
    for i, dx in enumerate((-0.42, 0.42)):
        tubo(f"maceta{i}", (x + dx, y + 0.18, z - h - 0.09), (x + dx, y + 0.18, z - h + 0.07), 0.075, _m("tiesto", (224, 120, 84), 0.7), 0.10)
        for q in range(7):
            a = 0.9 * q
            bola(f"mflor{i}{q}", (x + dx + 0.08 * math.cos(a), y + 0.18 + 0.05 * math.sin(a), z - h + 0.13 + 0.035 * (q % 3)), 0.045, fl[(q + i) % 4] if q % 2 else _m("hoja1", (84, 184, 96), 0.7), seg=12)
    haz("sol_c", (x, y + 0.12, z), 1.1, 1.3, (-0.45, 1.0, -0.62), 3.6, (255, 226, 170), 0.12)
    bx = X - 1.15                                                     # balda con botes y sartenes colgadas
    caja("coc_b", (bx, y + 0.18, 3.02), (0.86, 0.18, 0.03), ma, bisel=0.01)
    for i, (dx, c, hh) in enumerate(((-0.68, (232, 92, 76), 0.30), (-0.40, (250, 190, 70), 0.24), (-0.13, (96, 170, 214), 0.34), (0.15, (120, 184, 104), 0.26))):
        tubo(f"bote{i}", (bx + dx, y + 0.18, 3.05), (bx + dx, y + 0.18, 3.05 + hh), 0.105, _m(f"bote{i}", c, 0.35, barniz=0.5), lados=28)
        tubo(f"bote_t{i}", (bx + dx, y + 0.18, 3.05 + hh), (bx + dx, y + 0.18, 3.09 + hh), 0.112, ma, lados=28)
    planta("albahaca", (bx + 0.58, y + 0.18, 3.05), 0.52)
    me = _m("sarten", (70, 72, 84), 0.3, barniz=0.4)
    for i, (dx, r) in enumerate(((-0.55, 0.17), (-0.08, 0.21), (0.42, 0.15))):
        tubo(f"sart{i}", (bx + dx, y + 0.10, 2.50 - r), (bx + dx, y + 0.15, 2.50 - r), r, me, lados=32)
        caja(f"sart_m{i}", (bx + dx, y + 0.12, 2.66), (0.022, 0.015, 0.20), ma, bisel=0.008)
        o = bola(f"sart_g{i}", (bx + dx, y + 0.12, 2.88), 0.02, oro, seg=10)
        o.name = f"de_sart_g{i}"
    yb = -4.03                                                        # frente de la encimera
    for i in range(6):
        x = X - 1.58 + 0.63 * i
        caja(f"enc_p{i}", (x, yb, 0.42), (0.27, 0.012, 0.34), _m("encimera_p", (112, 188, 170), 0.5, barniz=0.3), bisel=0.015)
        bola(f"enc_t{i}", (x + 0.20 * (-1) ** i, yb + 0.03, 0.66), 0.032, oro, seg=12)
    for q in range(5):                                                # paño a rayas
        caja(f"pano{q}", (X + 0.55 + 0.06 * q, yb + 0.05, 0.56), (0.03, 0.008, 0.20), _m("pano_a", (108, 182, 236), 0.9) if q % 2 else bl)


def _cuarto(sc):
    y = min((o.location.y for o in bpy.data.objects if o.type == "MESH" and max(o.dimensions) > 5 and o.location.y < -7), default=-8.6) + 0.16
    guirnalda("luces", (3.4, y, 3.5), (-3.4, y, 3.5), 0.3, 14, ((255, 214, 140), (170, 200, 255), (255, 150, 190)), brillo=9.0)
    cuadro("poster", (1.55, y, 2.35), 0.62, 0.84, (40, 120, 70), (240, 240, 246), _pinta_campo)
    return dict(motas=((0, -6.4, 1.8), (190, 206, 255), 26))


def _colada(i, x, y, w, h, m):
    """Lava que rebosa de una columna de basalto y cae por delante de ella hasta el mar."""
    ro = [_m(f"basalto{q}", c, 0.9) for q, c in enumerate(((82, 54, 66), (66, 44, 56), (98, 66, 74)))]
    rng = random.Random(40 + i)
    r = w * 1.55
    for q, (dx, dy, k, e) in enumerate(((0, -0.9, 1.0, 1.0), (-1.55, -0.75, 0.86, 0.80), (1.5, -0.85, 0.9, 1.12), (-2.3, -0.2, 0.62, 0.34),
                                        (2.25, -0.3, 0.6, 0.46), (-1.25, 0.05, 0.42, 0.13), (1.3, 0.1, 0.4, 0.09), (-3.1, -0.9, 0.8, 0.62), (3.0, -1.0, 0.8, 0.72))):
        o = tubo(f"colada_r{i}{q}", (x + dx * r * 0.62, y + dy * r, -0.4), (x + dx * r * 0.62, y + dy * r, h * e), r * k, ro[q % 3], r * k * 0.94, lados=6)
        o.rotation_euler.z += rng.uniform(-0.25, 0.25) if q else 0.0
    camino = [(-1.5 * r, h + 0.10), (-0.5 * r, h + 0.10), (-0.12 * r, h + 0.08), (0.02, h - 0.02), (0.08, h - 0.22), (0.11, h - 0.6), (0.12, h * 0.72),
              (0.13, h * 0.5), (0.15, h * 0.28), (0.18, h * 0.10), (0.22, 0.0), (0.24, -0.3)]
    ancho = [0.8, 0.8, 0.82, 0.86, 0.9, 0.86, 0.84, 0.88, 0.96, 1.12, 1.35, 1.5]
    K, vs, fs = 14, [], []
    for (d, z), a in zip(camino, ancho):
        for j in range(K + 1):
            u = 2 * j / K - 1
            panza = 0.16 * w / 0.42 * math.sqrt(max(0.0, 1 - u * u)) + rng.uniform(-0.008, 0.008)
            arriba = z > h
            vs.append((x + u * w * a, y + d + (0 if arriba else panza), z + (panza * 0.6 if arriba else 0)))
    for q in range(len(camino) - 1):
        for j in range(K):
            b = q * (K + 1) + j
            fs.append((b, b + K + 1, b + K + 2, b + 1))
    me = bpy.data.meshes.new(f"colada{i}")
    me.from_pydata(vs, [], fs)
    me.update()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = _obj(f"colada{i}", me, m)
    sb = o.modifiers.new("suave", "SUBSURF")
    sb.levels = sb.render_levels = 2
    halo(f"colada_h{i}", (x, y + 0.5, h * 0.42), 1.0, (255, 130, 50), 0.35).scale = (w * 4.2, h * 0.75, 1)
    halo(f"colada_b{i}", (x, y + 0.6, 0.12), 1.0, (255, 190, 90), 0.55).scale = (w * 3.0, 0.55, 1)      # donde toca el mar
    vapor(f"colada_v{i}", (x, y + 0.45, 0.1), 4, (196, 120, 104), 1.5, w * 1.1, 0.34, 0.26, 2.4, 7 + i)


def _orillas():
    """Lava más viva donde toca cada roca: sin eso parecen flotar."""
    mar = bpy.data.objects.get("lava_mar")
    rocas = [o for o in bpy.data.objects if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("roca_l")]
    if mar is None or not rocas:
        return
    m = bpy.data.materials.new("de_orilla")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    k = Nodos(m.node_tree)
    r = k.v("LENGTH", k.v("SUBTRACT", k.n("ShaderNodeUVMap").outputs[0], (0.5, 0.5, 0.0)))
    f = k.m("POWER", k.m("SUBTRACT", 1.0, k.suave(r, 0.27, 0.5)), 1.7)
    e = k.n("ShaderNodeEmission", (*_col((255, 206, 96)), 1), k.m("MULTIPLY", f, 1.5)).outputs[0]
    k.n("ShaderNodeOutputMaterial", k.n("ShaderNodeAddShader", k.n("ShaderNodeBsdfTransparent").outputs[0], e).outputs[0])
    m["vinilo"] = m["pulido"] = m["detalle"] = True
    bpy.context.view_layer.update()
    for i, o in enumerate(rocas):
        c, q = o.matrix_world.translation, 0.85 * max(o.dimensions.x, o.dimensions.y) / 2 * 1.75
        me = bpy.data.meshes.new(f"orilla{i}")
        me.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)])
        lay = me.uv_layers.new(name="UVMap")
        for j, w in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            lay.data[j].uv = w
        a = _sin_sombra(_obj(f"orilla{i}", me, m, (c.x, c.y, 0.012), padre=mar))
        a.location = (c.x - mar.location.x, c.y - mar.location.y, 0.012)


def _volcan(sc):
    # resplandor detrás de las columnas: el fondo deja de ser un muro negro
    m = bpy.data.materials.new("de_brasa")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    k = Nodos(m.node_tree)
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    x, _, z = k.sep(p)[:3]
    no = k.n("ShaderNodeTexNoise", k.v("MULTIPLY", p, (0.35, 0.35, 0.9)))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.0, 4.0
    h = k.m("ADD", z, k.m("MULTIPLY", k.m("SUBTRACT", no.outputs[0], 0.5), 4.0))
    c = k.rampa(k.suave(h, -0.5, 12.0), [(0.0, _col((255, 210, 90))), (0.16, _col((255, 128, 36))), (0.42, _col((206, 48, 40))), (0.75, _col((92, 26, 62))), (1.0, _col((34, 14, 44)))])
    k.n("ShaderNodeOutputMaterial", k.n("ShaderNodeEmission", c, 1.15).outputs[0])
    m["vinilo"] = m["pulido"] = m["detalle"] = True
    caja("brasa", (0, -19, 21), (30, 0.05, 23), m)
    # coladas de lava que bajan entre las columnas
    ml = bpy.data.materials.new("de_colada")
    ml.use_nodes = True
    ml.node_tree.nodes.clear()
    k = Nodos(ml.node_tree)
    q = k.sep(k.n("ShaderNodeTexCoord").outputs["Object"])
    nd = k.n("ShaderNodeValue")
    nd.name = "corre"
    baja = k.m("MULTIPLY", k.m("SUBTRACT", q[2], q[1]), 0.42)         # a lo largo de la caída, también por encima del borde
    no = k.n("ShaderNodeTexNoise", k.xyz(k.m("MULTIPLY", q[0], 6.5), 0.0, k.m("ADD", baja, nd.outputs[0])))
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 1.3, 3.0
    c = k.rampa(no.outputs[0], [(0.30, _col((190, 40, 14))), (0.48, _col((255, 112, 24))), (0.62, _col((255, 226, 110)))])
    k.n("ShaderNodeOutputMaterial", k.n("ShaderNodeEmission", c, 2.2).outputs[0])
    s = nd.outputs[0]
    for f, v in ((1, 0.0), (241, 11.0)):
        s.default_value = v
        s.keyframe_insert("default_value", frame=f)
    fondos._lineal(ml.node_tree)
    ml["vinilo"] = ml["pulido"] = ml["detalle"] = True
    for i, (x, y, w, h) in enumerate(((3.25, -11.9, 0.40, 4.3), (-3.45, -12.2, 0.52, 5.3))):
        _colada(i, x, y, w, h, ml)
    halo("horno", (0, -10.5, 0.5), 1.0, (255, 120, 40), 0.30).scale = (8.0, 2.6, 1)
    _orillas()
    vapor("humo_v", (1.6, -11.5, 0.3), 5, (110, 50, 52), 4.2, 0.9, 0.9, 0.24, 5.0, 3)
    return dict(motas=((0, -6.4, 1.6), (255, 176, 80), 34))


def _mar(sc):
    """Islas lejanas, gaviotas y espuma alrededor del barco."""
    ve = fondos._material("de_isla", lambda k: (_col((70, 120, 96)), 0.9, None))
    for i, (x, y, r, h) in enumerate(((19, -62, 11, 5.0), (-24, -72, 15, 7.5), (4, -95, 20, 6.0))):
        bola(f"isla{i}", (x, y, -0.4), (r, 4.0, h), ve, seg=32)
        bola(f"isla_b{i}", (x + r * 0.55, y - 1, -0.4), (r * 0.7, 3.5, h * 0.62), ve, seg=32)
    bl = _m("gaviota", (250, 250, 252), 0.7)
    rng = random.Random(8)
    for i in range(7):
        g = bpy.data.objects.new(f"de_gav{i}", None)
        _coleccion().objects.link(g)
        x0, y0, z0, v = rng.uniform(-9, 9), rng.uniform(-26, -13), rng.uniform(5.5, 9.5), rng.uniform(0.9, 1.6) * rng.choice((-1, 1))
        bola(f"gav_c{i}", (0, 0, 0), (0.24, 0.085, 0.085), bl, g, 14)
        for sx in (-1, 1):
            a = bpy.data.objects.new(f"de_gav_a{i}{sx}", None)
            _coleccion().objects.link(a)
            a.parent = g
            me = bpy.data.meshes.new("ala")
            me.from_pydata([(0.10, 0, 0), (-0.10, 0, 0), (-0.05, sx * 0.34, 0.07), (0.07, sx * 0.34, 0.07), (-0.10, sx * 0.66, 0.0)], [], [(0, 1, 2, 3), (3, 2, 4)])
            _obj(f"gav_m{i}{sx}", me, bl, padre=a)
            for f in range(1, 150, 3):
                a.rotation_euler = (sx * (0.12 + 0.5 * math.sin(2 * math.pi * f / 15 + i)), 0, 0)
                a.keyframe_insert("rotation_euler", index=0, frame=f)
        for f in (1, 145):
            g.location = (x0 + v * f / 24, y0, z0 + 0.25 * math.sin(f + i))
            g.keyframe_insert("location", frame=f)
        g.rotation_euler = (0, 0, 0 if v > 0 else math.pi)
    return dict(motas=None)


def _mundo_juego(sc):
    """Más capas: islas flotantes con árboles, flores y un castillo lejano con banderas."""
    ce, ti = _m("cesped_f", (112, 208, 92), 0.75), _m("tierra_f", (170, 112, 70), 0.9)
    co = [_m(f"copa{i}", c, 0.8) for i, c in enumerate(((64, 176, 86), (92, 200, 92), (255, 150, 176)))]
    tr = _m("tronco", (136, 86, 54), 0.85)
    for i, (x, y, z, r) in enumerate(((4.4, -17, 7.6, 1.5), (-4.6, -18, 9.8, 1.7), (-1.0, -23, 13.0, 1.9), (6.8, -24, 12.2, 1.6))):
        g = bpy.data.objects.new(f"de_iflo{i}", None)
        _coleccion().objects.link(g)
        bola(f"if_c{i}", (0, 0, 0), (r, r * 0.7, 0.24), ce, g, 32)
        tubo(f"if_t{i}", (0, 0, -0.06), (0, 0, -1.15 * r), r * 0.93, ti, 0.08, g, 26).scale[1] = 0.7
        for j, (dx, h) in enumerate(((-0.42 * r, 0.9), (0.38 * r, 0.66))):
            tubo(f"if_tr{i}{j}", (dx, 0, 0.1), (dx, 0, 0.1 + h * 0.6), 0.07, tr, 0.05, g)
            for q, (a, b, s) in enumerate(((0, 0.75, 0.42), (-0.24, 0.55, 0.30), (0.24, 0.56, 0.30))):
                bola(f"if_co{i}{j}{q}", (dx + a * h, 0, 0.1 + h * (0.45 + b * 0.75)), s * h, co[(i + j) % 3], g, 20)
        for f in range(1, 150, 12):
            g.location = (x, y, z + 0.14 * math.sin(2 * math.pi * f / 24 / 3.4 + i))
            g.keyframe_insert("location", frame=f)
    # castillo
    pi, te = fondos._material("de_castillo", lambda k: (_col((244, 226, 236)), 0.85, None)), fondos._material("de_tejado", lambda k: (_col((236, 84, 110)), 0.7, None))
    cx, cy = 3.2, -26.0
    for i, (dx, w, h) in enumerate(((0, 1.0, 6.4), (-1.5, 0.62, 5.0), (1.5, 0.62, 5.4), (-2.5, 0.46, 3.9), (2.5, 0.46, 3.9))):
        tubo(f"cas{i}", (cx + dx, cy, -1.0), (cx + dx, cy, h), w * 0.62, pi, lados=24)
        tubo(f"cas_t{i}", (cx + dx, cy, h), (cx + dx, cy, h + 1.7 * w + 0.4), w * 0.86, te, 0.01, lados=24)
        me = bpy.data.meshes.new("ban")
        me.from_pydata([(0, 0, 0), (0, 0, 0.42), (-0.7, 0, 0.21)], [], [(0, 1, 2)])
        o = _obj(f"cas_b{i}", me, _m("band_ffd23c", (255, 210, 60), 0.8), (cx + dx, cy, h + 1.7 * w + 0.4))
        _mece(o, 2, 0.35, 1.2, i)
    # flores en la isla de los personajes, pegadas al borde del fondo
    try:
        from .video_siu import Y
    except ImportError:
        return {}
    rng = random.Random(5)
    for i in range(26):
        x, y = rng.uniform(-3.6, 3.6), Y - rng.uniform(1.35, 2.2)
        if not cabe((x, y, 0.1), (0.08, 0.08, 0.1)):
            continue
        h = rng.uniform(0.14, 0.26)
        tubo(f"flor_t{i}", (x, y, 0), (x, y, h), 0.010, co[0], lados=6)
        c = ((255, 255, 255), (255, 214, 70), (255, 130, 170))[i % 3]
        for q in range(5):
            a = 2 * math.pi * q / 5
            bola(f"flor{i}{q}", (x + 0.042 * math.cos(a), y + 0.012, h + 0.042 * math.sin(a)), (0.032, 0.014, 0.032), _m("petalo%d" % (i % 3), c, 0.8), seg=8)
        bola(f"flor_c{i}", (x, y + 0.022, h), 0.022, _m("petalo_c", (255, 170, 40), 0.7), seg=8)
    return dict(motas=((0, Y, 1.7), (255, 255, 220), 22))


def _tunel(sc):
    """Túnel de vestuarios: ladrillo pintado a dos colores, arcos de luz hasta la boca y, al fondo, el campo de noche con la grada llena."""
    for o in bpy.data.objects:
        if o.name.startswith("tunel_"):
            o.hide_render = True
    if sc.world is None:
        sc.world = bpy.data.worlds.new("tunel")
        sc.world.use_nodes = True
        fo = sc.world.node_tree.nodes.get("Background")
        fo.inputs[0].default_value, fo.inputs[1].default_value = (*_col((150, 170, 220))[:3], 1.0), 0.35
    X, Z, y0, y1 = 1.75, 3.35, -1.2, -11.6
    ym, ly = (y0 + y1) / 2, (y0 - y1) / 2
    crema = mat_bloques("tunel_crema", (244, 236, 220), (232, 222, 204), (196, 184, 166), 0.62, 0.24)
    azul = mat_bloques("tunel_azul", (34, 78, 172), (28, 66, 152), (18, 44, 108), 0.62, 0.24)
    oro = _m("tunel_oro", (250, 196, 50), 0.35, barniz=0.5)
    for sx in (-1, 1):
        caja(f"de_tunel_b{sx}", (sx * (X + 0.05), ym, 0.66), (0.05, ly, 0.66), azul)
        caja(f"de_tunel_a{sx}", (sx * (X + 0.05), ym, 2.34), (0.05, ly, 1.02), crema)
        caja(f"de_tunel_f{sx}", (sx * (X - 0.01), ym, 1.34), (0.02, ly, 0.045), oro)
        for i, y in enumerate((-3.2, -5.65, -7.75, -9.5)):                 # cajas de luz en las paredes
            c = ((255, 206, 70), (120, 220, 255), (255, 120, 130), (150, 240, 160))[(i + (sx > 0)) % 4]
            caja(f"de_tunel_c{sx}{i}", (sx * (X - 0.02), y, 2.12), (0.03, 0.52, 0.36), _m("tunel_marco", (30, 34, 48), 0.3, barniz=0.6), bisel=0.02)
            caja(f"de_tunel_d{sx}{i}", (sx * (X - 0.055), y, 2.12), (0.006, 0.46, 0.30), _m("tunel_luz%02x%02x%02x" % c, c, 0.5, 1.5))
    caja("de_tunel_techo", (0, ym, Z + 0.05), (X + 0.1, ly, 0.05), _m("tunel_techo_d", (60, 66, 84), 0.8))
    caja("de_tunel_suelo", (0, ym, -0.03), (X + 0.1, ly, 0.034), _m("tunel_suelo_d", (52, 58, 78), 0.2, barniz=0.5))
    caja("de_tunel_alfombra", (0, ym, 0.006), (0.72, ly, 0.006), _m("tunel_alfombra", (214, 40, 54), 0.95))
    for y in (-4.35, -6.75, -8.55, -10.2):                                # arcos de luz
        r = 0.032
        cable(f"de_tunel_arco{y}", [(-X + 0.06, y, 0.02), (-X + 0.06, y, Z - 0.06), (X - 0.06, y, Z - 0.06), (X - 0.06, y, 0.02)], r,
              _m("tunel_led", (226, 242, 255), 0.4, 7.0))
        h = halo(f"de_tunel_arco_h{y}", (0, y + 0.02, Z - 0.12), 1.0, (170, 214, 255), 0.35)
        h.scale = (X + 0.2, 0.5, 1)
    # el campo, de noche
    caja("de_campo", (0, -24.0, -0.05), (15, 12.4, 0.05), _m("tunel_cesped", (74, 176, 70), 0.9))
    for i in range(6):
        caja(f"de_campo_r{i}", (0, -12.8 - 3.6 * i, 0.004), (15, 0.9, 0.004), _m("tunel_cesped2", (98, 204, 84), 0.9))
    caja("de_campo_l", (0, -12.4, 0.012), (15, 0.06, 0.006), _m("tunel_cal", (250, 250, 250), 0.8, 0.4))
    caja("de_valla", (0, -26.0, 0.45), (12, 0.06, 0.45), _m("tunel_valla", (214, 40, 54), 0.5, 0.7))
    caja("de_cielo", (0, -40.0, 7.0), (24, 0.05, 11), _m("tunel_cielo", (34, 48, 128), 1.0, 0.75))
    grad = _m("tunel_grada", (58, 66, 96), 0.9)
    pts = []
    for f in range(9):
        y, z = -26.8 - 0.85 * f, 0.55 + 0.62 * f
        caja(f"de_grada{f}", (0, y - 0.1, z / 2), (12, 0.45, z / 2), grad)
        pts += [(x * 0.62 + 0.31 * (f % 2), y, z, 0.0) for x in range(-12, 13)]
    o = fondos.publico_en(pts, [(98, 184, 240), (250, 250, 252), (214, 40, 54), (250, 200, 50)], 0.7, [(0.0, 99, 0.16)], 21)
    o.name = "de_grada_gente"                                             # no es un estadio: la luz es la del túnel
    for sx in (-1, 1):                                                    # focos del campo
        caja(f"de_torre{sx}", (sx * 3.1, -36.0, 9.0), (1.15, 0.1, 0.62), _m("tunel_foco", (255, 250, 236), 0.4, 14.0))
        halo(f"de_torre_h{sx}", (sx * 3.1, -35.7, 9.0), 4.2, (214, 232, 255), 0.8)
    halo("de_boca", (0, y1 + 0.2, 1.7), 2.9, (196, 226, 255), 0.42)
    haz("de_boca_haz", (0, y1 + 0.1, 1.9), 2.9, 2.3, (0, 1.0, -0.16), 5.2, (206, 230, 255), 0.055, 7)
    foco_area("boca_l", (0, y1 + 0.3, 2.2), (0, 1, -0.22), 260, 2.8, 2.2, (206, 228, 255), 120)
    foco_area("arcos_l", (0, -5.2, Z - 0.1), (0, 0, -1), 60, 2.6, 5.0, (232, 242, 255), 130)
    return dict(motas=((0, -6.4, 1.7), (222, 238, 255), 34))


def _desierto(sc):
    """Noche de Reyes: arena con ondas a la luz de la luna, palmeras, un pueblo con las ventanas encendidas y la luz de la estrella encima."""
    arena = mat_arena("arena_noche", (104, 84, 142), (206, 164, 150))
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.name.startswith("duna") or o.name == "arena"):
            o.data.materials.clear()
            o.data.materials.append(arena)
    rng = random.Random(158)
    cal = [_m(f"adobe{i}", c, 0.92) for i, c in enumerate(((214, 176, 150), (196, 156, 138), (228, 196, 168)))]
    luzv = [_m("ventana_v", (255, 196, 92), 0.5, 3.2), _m("ventana_v2", (255, 170, 70), 0.5, 2.4)]
    cup = _m("cupula", (120, 128, 190), 0.6)
    i = 0
    for fila, (y, base) in enumerate(((-30.0, 0.0), (-33.5, 1.1), (-37.0, 2.3))):          # tres filas de casas que suben por la loma
        x = -13.0 + fila
        while x < 13.0:
            w, h = rng.uniform(1.0, 1.9), rng.uniform(1.3, 2.7)
            caja(f"casa{i}", (x + w, y, base + h / 2), (w, 0.9, h / 2 + 0.6), cal[i % 3], bisel=0.08)
            caja(f"pretil{i}", (x + w, y + 0.1, base + h + 0.62), (w + 0.07, 0.95, 0.07), cal[(i + 1) % 3])
            if i % 4 == 1:
                bola(f"cupula{i}", (x + w, y, base + h + 0.62), w * 0.72, cup)
                tubo(f"aguja{i}", (x + w, y, base + h + 0.62 + w * 0.7), (x + w, y, base + h + 1.1 + w * 0.7), 0.04, _m("aguja", (255, 206, 90), 0.3, 0.6))
            for q in range(rng.choice((1, 2, 2, 3))):
                vx = x + w + (q - 0.8) * w * 0.55
                caja(f"vent{i}_{q}", (vx, y + 0.92, base + h * 0.62 + 0.1 * (q % 2)), (0.13, 0.02, 0.2), luzv[(i + q) % 2], bisel=0.015)
            x += 2 * w + rng.uniform(0.1, 0.9)
            i += 1
    caja("loma", (0, -36.5, 0.2), (15, 4.8, 1.0), arena, bisel=0.9)
    for k, (x, y, h, l) in enumerate(((-4.6, -13.5, 4.6, -0.7), (5.2, -14.5, 5.2, 0.8), (6.6, -16.0, 4.0, 0.5), (-7.4, -18.0, 5.4, -0.5), (-3.4, -23.0, 4.2, 0.5), (3.2, -24.0, 4.6, -0.6))):
        palmera(f"palmera{k}", (x, y, 0), h, l, 30 + k)
    for sx in (-1, 1):                                                    # antorchas
        p = (sx * 2.45, -8.6, 0)
        tubo(f"antorcha{sx}", p, (p[0], p[1], 1.25), 0.045, _m("palo_a", (120, 78, 48), 0.9), 0.055)
        tubo(f"cazo{sx}", (p[0], p[1], 1.22), (p[0], p[1], 1.38), 0.07, _m("cazo", (90, 76, 82), 0.4, barniz=0.4), 0.13)
        for q, (dx, r, alt, co) in enumerate(((0.0, 0.13, 0.42, (255, 96, 20)), (0.02, 0.095, 0.32, (255, 160, 30)), (-0.01, 0.06, 0.2, (255, 236, 120)))):
            tubo(f"fuego{sx}{q}", (p[0] + dx, p[1] + 0.02 * q, 1.36), (p[0] + dx, p[1] + 0.02 * q, 1.36 + alt), r, _m(f"llama{q}", co, 0.6, 1.0), 0.01)
        halo(f"antorcha_h{sx}", (p[0], p[1] + 0.12, 1.55), 1.25, (255, 150, 60), 0.75)
        L = bpy.data.lights.new(f"de_antorcha_l{sx}", "POINT")
        L.energy, L.color, L.shadow_soft_size = 130, _col((255, 150, 70)), 0.2
        o = bpy.data.objects.new(f"de_antorcha_l{sx}", L)
        _coleccion().objects.link(o)
        o.location = (p[0], p[1] + 0.3, 1.75)
        for f in range(1, sc.frame_end + 6, 3):
            L.energy = 130 * (0.82 + 0.36 * rng.random())
            L.keyframe_insert("energy", frame=f)
    est = bpy.data.objects.get("estrella_balon")                          # la luz de la estrella cae sobre el pueblo
    if est is not None:
        e = est.matrix_world.translation
        halo("estrella_h", (e.x, e.y + 1.2, e.z), 5.2, (255, 220, 130), 0.9)
        cono("estrella_rayo", (e.x, e.y - 0.3, e.z - 0.5), (e.x, e.y - 3.5, 0.4), 0.25, 2.6, (255, 226, 150), 0.22)
        cola = cono("estrella_cola", (e.x, e.y - 0.6, e.z), (e.x + 7.5, e.y - 2.0, e.z + 4.6), 0.55, 1.9, (255, 224, 150), 0.30)
        if cola is not None:
            cola.visible_shadow = False
    return dict(motas=((0, -6.6, 1.8), (255, 224, 170), 30))


SITIOS = {"vest": _vestuario, "garaje": _garaje, "casa": _casa, "sala": _sala, "gimnasio": _gimnasio, "maternidad": _maternidad, "noche_c": _calle,
          "cuarto_n": _cuarto, "cuarto": _litera, "pasillo": _pasillo, "volcan": _volcan, "cielo_j": _mundo_juego}
CLAVE = "decorado"


def sitio(sc):
    if bpy.data.objects.get("publico_vivo") is not None:
        return None
    for o, s in (("mar", "mar"), ("calle_acera", "barrio"), ("tejado0", "jardin"), ("liston0.5", "patio"), ("tunel_techo", "tunel"), ("estrellita0", "desierto")):
        if bpy.data.objects.get(o) is not None:
            return s
    w = sc.world
    n = w.name.split(".")[0] if w else ""
    return n if n in SITIOS else None


def montar(sc, n):
    """Al empezar finalizar(), todavía a 24 por segundo. Un adorno que falle no puede tirar un render de horas: se avisa y sigue."""
    if not fondos.activo():
        return None
    s = sitio(sc)
    if s is None:
        return None
    try:
        d = ({"mar": _mar, "barrio": _barrio, "jardin": _jardin, "patio": _patio, "tunel": _tunel, "desierto": _desierto}.get(s) or SITIOS[s])(sc) or {}
    except Exception as e:  # noqa: BLE001
        import traceback
        traceback.print_exc()
        print("decorado incompleto:", s, e, flush=True)
        d = {}
    sc[CLAVE] = s
    mo = d.get("motas")
    if mo:
        from . import fx
        if fx.activos():
            c, col, cuantas = mo
            fx.motas(int(n * 1.25) + 4, c, (2.6, 1.7, 1.9), cuantas, col, 4, (0.006, 0.016), 3.0)
            for o in bpy.data.collections["fx"].objects:              # las motas nacen a 30: se pasan a 24, que luego se estira
                if o.data and o.data.name.startswith("fx_bola_m_fx_mota") and not o.get("a24"):
                    o["a24"] = True
                    for fc in all_fcurves(o):
                        for kp in fc.keyframe_points:
                            kp.co.x = 1 + (kp.co.x - 1) * 0.8
                        fc.update()
    print("decorado:", s, flush=True)
    return s


# ------------------------------------------------------------------ luz de cada sitio
#   clave, relleno: luz de frente; contra: dos luces de borde; exp: exposición; areas: cuánto bajan las luces del guion
LUZ = {
    "vest": dict(clave=((255, 246, 236), 0.75), relleno=0.45, contra=(((150, 206, 255), 5.0), ((255, 214, 150), 3.4)), exp=0.10, areas=0.60, mundo=0.7),
    "garaje": dict(clave=((255, 240, 226), 0.85), relleno=0.55, contra=(((255, 90, 190), 7.0), ((70, 210, 255), 7.0)), exp=0.12, areas=0.42, mundo=0.55),
    "casa": dict(clave=((255, 238, 218), 0.80), relleno=0.45, contra=(((255, 206, 130), 5.0), ((170, 210, 255), 3.2)), exp=0.10, areas=0.72, mundo=0.7),
    "sala": dict(clave=((255, 238, 220), 0.95), relleno=0.60, contra=(((255, 200, 110), 6.0), ((130, 150, 255), 5.0)), exp=0.12, areas=0.72, mundo=0.7),
    "gimnasio": dict(clave=((255, 244, 230), 0.75), relleno=0.45, contra=(((255, 236, 190), 5.0), ((150, 210, 255), 4.0)), exp=0.05, areas=0.66, mundo=0.7),
    "maternidad": dict(clave=((255, 244, 232), 0.75), relleno=0.40, contra=(((255, 226, 170), 4.4), ((170, 210, 255), 3.4)), exp=0.05, areas=0.70, mundo=0.7),
    "noche_c": dict(clave=((255, 236, 214), 1.05), relleno=0.75, contra=(((255, 170, 90), 6.0), ((110, 150, 255), 6.0)), exp=0.18, areas=0.9, mundo=1.0),
    "cuarto_n": dict(clave=((214, 222, 255), 0.85), relleno=0.55, contra=(((140, 170, 255), 6.0), ((255, 200, 150), 3.0)), exp=0.12, areas=0.85, mundo=0.9),
    "cuarto": dict(clave=((255, 242, 228), 0.85), relleno=0.50, contra=(((255, 206, 130), 4.6), ((170, 210, 255), 3.8)), exp=0.08, areas=0.74, mundo=0.7),
    "pasillo": dict(clave=((255, 240, 222), 0.85), relleno=0.50, contra=(((255, 206, 130), 4.8), ((170, 220, 255), 3.8)), exp=0.08, areas=0.74, mundo=0.7),
    "tunel": dict(clave=((236, 242, 255), 0.95), relleno=0.50, contra=(((190, 220, 255), 8.0), ((255, 206, 110), 5.5)), exp=0.08, areas=0.12, mundo=0.7),
    "volcan": dict(clave=((236, 240, 255), 1.35), relleno=0.85, contra=(((255, 120, 40), 10.0), ((255, 70, 60), 7.0)), exp=0.02, areas=0.55, mundo=0.7),
}


def luz(sc):
    """Al final, con la cámara viva puesta: misma receta de color que el estadio y luz de borde a juego."""
    s = sc.get(CLAVE)
    if s is None:
        return
    if s in ("mar", "cielo_j", "barrio", "jardin", "patio", "desierto"):
        return _aire_libre(sc, s)
    p = LUZ[s]
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "AREA" and not o.name.startswith("de_"):
            o.data.energy *= p["areas"]
    w = sc.world.node_tree.nodes.get("Background")
    if w is not None and not w.inputs[1].is_linked:
        w.inputs[1].default_value *= p["mundo"] * 2.0                 # estilo.luz() lo había dejado a la mitad
    cl = bpy.data.objects.get("vinilo_clave")
    if cl is not None:
        cl.data.color, cl.data.energy = _col(p["clave"][0]), p["clave"][1]
    fondos.contraluces(sc, p["contra"], p["relleno"])
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Khronos PBR Neutral", "None", p["exp"]
    _apagon(sc)


def _apagon(sc):
    """Si el guion enciende o apaga la habitación (anima el fondo), las luces añadidas a los personajes van con ella."""
    nt = sc.world.node_tree
    if nt.animation_data is None or nt.animation_data.action is None:
        return
    fu = [fc for fc in all_fcurves(nt) if "inputs[1]" in fc.data_path and len(fc.keyframe_points) >= 2]
    if not fu:
        return
    kp = [(k.co.x, k.co.y) for k in fu[0].keyframe_points]
    top = max(v for _, v in kp)
    for n in ("vinilo_clave", "relleno", "contra0", "contra1"):
        o = bpy.data.objects.get(n)
        if o is None or top <= 0:
            continue
        e = o.data.energy
        for f, v in kp:
            o.data.energy = e * (1.0 if v >= 0.95 * top else 0.30)
            o.data.keyframe_insert("energy", frame=f)


def _aire_libre(sc, s):
    """Mar y mundo de juego: los cielos del estadio."""
    amb = dict(fondos.AMBIENTES[{"cielo_j": "dia", "jardin": fondos.ambiente(), "patio": fondos.ambiente(), "desierto": "noche"}.get(s, "tarde")])
    anim = sc.world.node_tree.animation_data is not None and sc.world.node_tree.animation_data.action is not None
    if not anim:                                                      # la escena de la luna anima el suyo (del día a la noche)
        w = fondos.cielo(sc, amb)
        fondos._viento(w, sc.render.fps, sc.frame_end)
    if s == "cielo_j":
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.data.type == "SUN" and not o.name.startswith(("vinilo", "contra", "relleno")) and o.name != "sol":
                o.data.energy *= 1.15
    fondos.luz(sc, amb)
