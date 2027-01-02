"""Efectos 3D automáticos: polvo, hierba que salta, ondas, chispas, estelas, rayas de velocidad, motas de luz, flases del
público y destellos en el oro. Los lanza `pulido.finalizar()` a partir de los golpes que detecta `vida.animar()`.

Todo son mallas pequeñas con claves en cada fotograma (nada de simulaciones): sale igual en todas las máquinas de la
nube, aunque cada una renderice un trozo distinto. La transparencia va en el alfa del color del objeto, así que con
cuatro materiales basta para todo. B3D_FX=0 los apaga; los que quiera una escena a mano se llaman igual:

    fx.polvo((x, y, z), f), fx.briznas(...), fx.onda(...), fx.chispas(...), fx.estela(objeto, n), fx.asombro(p, f)
"""
from __future__ import annotations

import math
import os
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

from .core import srgb
from .vida import CONST, LINEAL, _crea_curva, _curva


def activos():
    return os.environ.get("B3D_FX", "1") != "0"


# ------------------------------------------------------------------ materiales y mallas compartidas
def _mat(nombre, col, emite=0.0, rugoso=0.9, blando=False):
    """Material con el alfa en el color del objeto (Object Info). blando: los bordes se deshacen, como el humo."""
    m = bpy.data.materials.get(nombre)
    if m is not None:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    m["vinilo"] = m["pulido"] = True
    nt, ln = m.node_tree.nodes, m.node_tree.links
    b = nt["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(*col), 1)
    b.inputs["Roughness"].default_value = rugoso
    b.inputs["Specular IOR Level"].default_value = 0.1
    if emite:
        b.inputs["Emission Color"].default_value = (*srgb(*col), 1)
        b.inputs["Emission Strength"].default_value = emite
    oi = nt.new("ShaderNodeObjectInfo")
    if not blando:
        ln.new(oi.outputs["Alpha"], b.inputs["Alpha"])
        return m
    lw = nt.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    mr = nt.new("ShaderNodeMapRange")                     # de frente, opaco; en el borde, nada
    mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.88, 0.12
    ln.new(lw.outputs["Facing"], mr.inputs["Value"])
    # jirones: el humo se deshace por dentro a la vez que se apaga, en vez de quedarse en una bola lisa
    co, su = nt.new("ShaderNodeTexCoord"), nt.new("ShaderNodeVectorMath")
    es = nt.new("ShaderNodeMath")
    es.operation, es.inputs[1].default_value = "MULTIPLY", 37.0
    ln.new(oi.outputs["Random"], es.inputs[0])
    ln.new(co.outputs["Object"], su.inputs[0])
    ln.new(es.outputs[0], su.inputs[1])
    no = nt.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = 1.5, 2.0, 0.45
    ln.new(su.outputs[0], no.inputs["Vector"])
    s1 = nt.new("ShaderNodeMath")
    s1.operation, s1.inputs[1].default_value = "MULTIPLY", 0.62
    ln.new(oi.outputs["Alpha"], s1.inputs[0])
    s2 = nt.new("ShaderNodeMath")
    s2.operation = "ADD"
    ln.new(no.outputs[0], s2.inputs[0])
    ln.new(s1.outputs[0], s2.inputs[1])
    m2 = nt.new("ShaderNodeMapRange")
    m2.interpolation_type = "SMOOTHSTEP"
    m2.inputs["From Min"].default_value, m2.inputs["From Max"].default_value = 0.60, 1.02
    ln.new(s2.outputs[0], m2.inputs["Value"])
    ant = mr.outputs["Result"]
    for q in (m2.outputs["Result"], oi.outputs["Alpha"]):
        mu = nt.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        ln.new(ant, mu.inputs[0])
        ln.new(q, mu.inputs[1])
        ant = mu.outputs[0]
    k = nt.new("ShaderNodeMath")
    k.operation, k.use_clamp, k.inputs[1].default_value = "MULTIPLY", True, 1.7
    ln.new(ant, k.inputs[0])
    ln.new(k.outputs[0], b.inputs["Alpha"])
    return m


def algodon(nombre, claro=(255, 255, 255), oscuro=(176, 190, 222), brillo=0.22, borde=0.55, grano=2.6):
    """Convierte un material liso de «nube de bolas» en nube de verdad: bordes que se deshacen, bultos y sombra por debajo."""
    m = bpy.data.materials.get(nombre)
    if m is None or not m.use_nodes or m.get("algodon"):
        return m
    from .fondos import Nodos, _col
    nt = m.node_tree
    nt.nodes.clear()
    k = Nodos(nt)
    g = k.n("ShaderNodeNewGeometry")
    no = k.n("ShaderNodeTexNoise", g.outputs["Position"])
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = grano, 3.0
    lw = k.n("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    cara = k.m("SUBTRACT", 1.0, lw.outputs["Facing"])                 # 1 de frente, 0 en el borde
    a = k.suave(k.m("ADD", cara, k.m("MULTIPLY", k.m("SUBTRACT", no.outputs[0], 0.5), 0.55)), 0.03, borde)
    z = k.sep(g.outputs["Normal"])[2]
    c = k.mezcla(k.suave(k.m("ADD", z, k.m("MULTIPLY", k.m("SUBTRACT", no.outputs[0], 0.5), 0.9)), -0.75, 0.65), _col(oscuro), _col(claro))
    b = k.n("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 1.0, 0.0
    b.inputs["Emission Strength"].default_value = brillo
    n2 = k.n("ShaderNodeTexNoise", g.outputs["Position"])
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = grano * 2.2, 2.0
    bu = k.n("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 0.55, 0.16
    k.pon(bu, "Height", n2.outputs[0])
    for q, v in (("Base Color", c), ("Emission Color", c), ("Alpha", a), ("Normal", bu.outputs[0])):
        k.pon(b, q, v)
    k.n("ShaderNodeOutputMaterial", b.outputs[0])
    m["algodon"] = m["vinilo"] = m["pulido"] = m["detalle"] = True
    return m


def llama(m, capa=0):
    """Fuego de dibujo para cualquier malla alargada en Z: corazón amarillo, cuerpo naranja y borde rojo que se deshace en lenguas
    que suben. capa: 0 la de fuera, 2 la de dentro. La emisión no pasa de 1: con este revelado, un rojo más fuerte sale rosa."""
    from .fondos import Nodos, _col, _lineal
    nt = m.node_tree
    nt.nodes.clear()
    k = Nodos(nt)
    g = k.sep(k.n("ShaderNodeTexCoord").outputs["Generated"])
    azar = k.m("MULTIPLY", k.n("ShaderNodeObjectInfo").outputs["Random"], 40.0)
    t = k.n("ShaderNodeValue")
    t.name = "sube"
    v = k.xyz(k.m("ADD", k.m("MULTIPLY", g[0], 2.6), azar), k.m("MULTIPLY", g[1], 2.6), k.m("SUBTRACT", k.m("MULTIPLY", g[2], 2.4), t.outputs[0]))
    no = k.n("ShaderNodeTexNoise", v)
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value, no.inputs["Roughness"].default_value = 1.25, 2.0, 0.5
    lw = k.n("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    cara = k.m("SUBTRACT", 1.0, lw.outputs["Facing"])
    q = k.m("ADD", k.m("MULTIPLY", cara, 0.72), k.m("MULTIPLY", k.m("SUBTRACT", 0.62, g[2]), 0.62))
    q = k.m("ADD", q, k.m("ADD", k.m("MULTIPLY", k.m("SUBTRACT", no.outputs[0], 0.5), 1.05), 0.17 * capa))
    c = k.rampa(q, [(0.08, _col((176, 14, 4))), (0.32, _col((238, 58, 6))), (0.56, _col((255, 128, 12))), (0.80, _col((255, 204, 52))), (1.0, _col((255, 244, 176)))])
    e = k.n("ShaderNodeEmission", c, 0.98).outputs[0]
    k.n("ShaderNodeOutputMaterial", k.n("ShaderNodeMixShader", k.suave(q, 0.02, 0.24), k.n("ShaderNodeBsdfTransparent").outputs[0], e).outputs[0])
    for f, z in ((1, 0.0), (241, 13.0)):
        t.outputs[0].default_value = z
        t.outputs[0].keyframe_insert("default_value", frame=f)
    _lineal(nt)
    m["vinilo"] = m["pulido"] = m["detalle"] = True
    return m


def _malla(nombre, verts, caras, m, suave=False):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, [], caras)
    me.materials.append(m)
    if suave:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return me


def _me(nombre, crea):
    return bpy.data.meshes.get(nombre) or crea(nombre)


def _bola(m, nombre="fx_bola", seg=14, an=9):
    def crea(nm):
        vs = [(0, 0, 1)]
        for j in range(1, an):
            a = math.pi * j / an
            vs += [(math.sin(a) * math.cos(2 * math.pi * i / seg), math.sin(a) * math.sin(2 * math.pi * i / seg), math.cos(a)) for i in range(seg)]
        vs.append((0, 0, -1))
        cs = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
        for j in range(an - 2):
            p, q = 1 + j * seg, 1 + (j + 1) * seg
            cs += [(p + i, q + i, q + (i + 1) % seg, p + (i + 1) % seg) for i in range(seg)]
        p = 1 + (an - 2) * seg
        cs += [(p + i, len(vs) - 1, p + (i + 1) % seg) for i in range(seg)]
        return _malla(nm, vs, cs, m, True)
    return _me(f"{nombre}_{m.name}", crea)


def _aguja(m, lados=6):
    """Raya afilada por los dos lados, de z=0 a z=1 y radio 1 en el centro."""
    def crea(nm):
        vs = [(0, 0, 0)] + [(math.cos(2 * math.pi * i / lados), math.sin(2 * math.pi * i / lados), 0.35) for i in range(lados)] + [(0, 0, 1)]
        cs = [(0, 1 + (i + 1) % lados, 1 + i) for i in range(lados)] + [(lados + 1, 1 + i, 1 + (i + 1) % lados) for i in range(lados)]
        return _malla(nm, vs, cs, m, True)
    return _me(f"fx_aguja_{m.name}", crea)


def _brizna(m):
    return _me(f"fx_brizna_{m.name}", lambda nm: _malla(nm, [(-0.5, 0, 0), (0.5, 0, 0), (0.32, 0.12, 0.6), (-0.32, 0.12, 0.6), (0, 0.3, 1)],
                                                         [(0, 1, 2, 3), (3, 2, 4)], m))


def _aro(m, lados=56, fino=0.12):
    def crea(nm):
        vs, cs = [], []
        for i in range(lados):
            a = 2 * math.pi * i / lados
            vs += [(math.cos(a) * (1 - fino), math.sin(a) * (1 - fino), 0), (math.cos(a), math.sin(a), 0)]
            j = (i + 1) % lados
            cs.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
        return _malla(nm, vs, cs, m)
    return _me(f"fx_aro_{m.name}", crea)


def _estrella(m, puntas=4, hueco=0.13):
    """Destello de cuatro puntas, plano (mira a +z)."""
    def crea(nm):
        vs = [(0, 0, 0)]
        for i in range(2 * puntas):
            a = math.pi * i / puntas
            r = 1.0 if i % 2 == 0 else hueco
            vs.append((r * math.cos(a), r * math.sin(a), 0))
        k = 2 * puntas
        return _malla(nm, vs, [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], m)
    return _me(f"fx_estrella_{puntas}_{m.name}", crea)


# ------------------------------------------------------------------ animar una pieza durante su vida
_COL = "fx"
_SEMILLA = [0]


def _coleccion():
    c = bpy.data.collections.get(_COL)
    if c is None:
        c = bpy.data.collections.new(_COL)
        bpy.context.scene.collection.children.link(c)
    return c


def _pieza(me, padre=None):
    _SEMILLA[0] += 1
    o = bpy.data.objects.new(f"fx{_SEMILLA[0]:04d}", me)
    _coleccion().objects.link(o)
    o["encuadre"] = False
    if padre is not None:
        o.parent = padre
    return o


def _clava(o, path, f0, arr):
    """Una clave por fotograma desde f0; constante en los extremos (fuera de su vida no se mueve)."""
    arr = np.asarray(arr, dtype=np.float32)
    if arr.ndim == 1:
        arr = arr[:, None]
    n = len(arr)
    for i in range(arr.shape[1]):
        fc = _curva(o, path, i) or _crea_curva(o, path, i)
        while len(fc.keyframe_points):
            fc.keyframe_points.remove(fc.keyframe_points[len(fc.keyframe_points) - 1], fast=True)
        fc.keyframe_points.add(n)
        co = np.empty(2 * n, dtype=np.float32)
        co[0::2], co[1::2] = np.arange(f0, f0 + n), arr[:, i]
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", np.full(n, LINEAL, dtype=np.int32))
        fc.update()


def _vive(o, f0, dura, loc, esc, alfa, rot=None):
    """loc, esc, alfa, rot: funciones de u = 0..1 (y del segundo t). Fuera de su vida la pieza no se ve."""
    us = [i / dura for i in range(dura + 1)]
    _clava(o, "location", f0, [loc(u) for u in us])
    e = [esc(u) for u in us]
    e = [(v, v, v) if isinstance(v, (int, float)) else tuple(v) for v in e]
    _clava(o, "scale", f0, e)
    _clava(o, "color", f0, [(1, 1, 1, max(0.0, min(1.0, alfa(u)))) for u in us])
    if rot is not None:
        _clava(o, "rotation_euler", f0, [rot(u) for u in us])
    for f, h in ((f0 - 1, True), (f0, False), (f0 + dura, True)):
        o.hide_render = h
        o.keyframe_insert("hide_render", frame=f)


def _frena(u, k=3.2):
    return (1 - math.exp(-k * u)) / (1 - math.exp(-k))


# ------------------------------------------------------------------ efectos sueltos
def polvo(pos, f, n=12, r=0.75, talla=0.2, col=(255, 250, 240), fps=30, semilla=0, a_mano=False):
    """Nube que sale en corro del punto de caída, frena, crece y se deshace. a_mano: la pone el guion; auto() no la repite."""
    m = _mat("fx_polvo_%02x%02x%02x" % tuple(int(c) for c in col), col, 0.3, blando=True)
    rng = random.Random(1000 * f + semilla)
    p = Vector(pos)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.35, 0.35)) / n
        d = Vector((math.cos(a), math.sin(a), 0)) * r * rng.uniform(0.55, 1.15)
        s, sube, dura = talla * rng.uniform(0.7, 1.25), rng.uniform(0.05, 0.3), int(fps * rng.uniform(0.4, 0.68))
        achata = rng.uniform(0.7, 0.95)
        o = _pieza(_bola(m))
        if a_mano:
            o["polvo_a_mano"] = True
        _vive(o, f + rng.choice((0, 0, 1)), dura,
              lambda u, d=d, sube=sube, s=s: p + d * (0.2 + 0.8 * _frena(u)) + Vector((0, 0, s * 0.55 + sube * u)),
              lambda u, s=s, z=achata: (s * (0.5 + 0.75 * _frena(u, 2.5)),) * 2 + (s * z * (0.5 + 0.75 * _frena(u, 2.5)),),
              lambda u: 0.88 * (1 - u) ** 1.15)                      # se deshila desde el principio: opaco parecían palomitas


def briznas(pos, f, n=24, fuerza=1.0, cols=((86, 168, 62), (128, 205, 88), (60, 130, 50)), fps=30, semilla=0, rumbo=None):
    """Trocitos de césped que saltan y caen. rumbo: hacia dónde salen (un resbalón los echa hacia delante)."""
    ms = [_mat(f"fx_brizna{i}", c, 0.05) for i, c in enumerate(cols)]
    rng = random.Random(77 * f + semilla)
    p = Vector(pos)
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        h = Vector((math.cos(a), math.sin(a), 0)) * rng.uniform(0.4, 1.7) * fuerza
        if rumbo is not None:
            h = h * 0.5 + Vector(rumbo) * rng.uniform(0.5, 1.4) * fuerza
        v = h + Vector((0, 0, rng.uniform(1.4, 3.4) * math.sqrt(fuerza)))
        g = 7.0
        tv = 2 * v.z / g
        dura = max(6, int(tv * fps))
        an, la = rng.uniform(0.010, 0.018), rng.uniform(0.05, 0.10)
        r0 = [rng.uniform(0, 6.28) for _ in range(3)]
        w = [rng.uniform(-14, 14) for _ in range(3)]
        q0 = p + Vector((0.12 * math.cos(a), 0.12 * math.sin(a), 0.02))
        o = _pieza(_brizna(ms[i % len(ms)]))
        _vive(o, f, dura, lambda u, q0=q0, v=v, tv=tv: q0 + v * (u * tv) - Vector((0, 0, 0.5 * g * (u * tv) ** 2)),
              lambda u, an=an, la=la: (an, la, la), lambda u: 1.0 if u < 0.85 else (1 - u) / 0.15,
              lambda u, r0=r0, w=w, tv=tv: [a0 + b * u * tv for a0, b in zip(r0, w)])


def onda(pos, f, r=1.3, dura=11, col=(255, 255, 255), alfa=0.75, normal=(0, 0, 1)):
    """Aro que se abre pegado al suelo (o de cara a cámara, con `normal`) y se apaga."""
    m = _mat("fx_onda_%02x%02x%02x" % tuple(col), col, 0.9)
    o = _pieza(_aro(m))
    o.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
    p = Vector(pos) + Vector(normal) * 0.02
    _vive(o, f, dura, lambda u: p, lambda u: 0.12 + r * _frena(u, 2.6), lambda u: alfa * (1 - u) ** 1.4)


def chispas(pos, f, n=12, r=0.55, col=(255, 236, 150), dura=6, hacia=None, semilla=0, grueso=0.016):
    """Rayas que salen disparadas del punto de un golpe, como en un cómic. hacia: eje que mira a cámara."""
    m = _mat("fx_chispa_%02x%02x%02x" % tuple(col), col, 2.2)
    rng = random.Random(31 * f + semilla)
    p = Vector(pos)
    eje = Vector(hacia if hacia is not None else (0, 1, 0)).normalized()
    u1 = eje.orthogonal().normalized()
    u2 = eje.cross(u1)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / n
        d = (u1 * math.cos(a) + u2 * math.sin(a) + eje * rng.uniform(-0.2, 0.35)).normalized()
        q = d.to_track_quat("Z", "Y").to_euler()
        la, k = r * rng.uniform(0.45, 0.9), rng.uniform(0.8, 1.25)
        o = _pieza(_aguja(m))
        o.rotation_euler = q
        _vive(o, f, dura, lambda u, d=d, k=k: p + d * r * k * (0.18 + 0.85 * _frena(u)),
              lambda u, la=la: (grueso * (1 - 0.7 * u), grueso * (1 - 0.7 * u), la * (0.5 + 0.7 * math.sin(math.pi * min(1, u + 0.15))) + 0.001),
              lambda u: 1.0 if u < 0.55 else (1 - u) / 0.45)


def explosion(pos, f, r=1.6, cols=((255, 236, 150),), normal=(0, 1, 0), dura=9, semilla=0):
    """Golpe de cómic: dos aros de cara a cámara y un abanico de rayas de cada color."""
    onda(pos, f, r * 1.25, dura, (255, 255, 255), 0.95, normal)
    onda(pos, f + 2, r * 0.85, dura, cols[-1], 0.8, normal)
    for i, c in enumerate(cols):
        chispas(pos, f + i % 2, 20, r, c, dura, normal, semilla + i, 0.03)


def destello(pos, f, talla=0.32, dura=9, col=(255, 250, 225), giro=0.5, camara=None):
    """Estrella de cuatro puntas que crece y se apaga, de cara a cámara (oro, sonrisas, trofeos)."""
    m = _mat("fx_destello_%02x%02x%02x" % tuple(col), col, 6.0)
    o = _pieza(_estrella(m))
    p = Vector(pos)
    q = (Vector(camara) - p).normalized().to_track_quat("Z", "Y") if camara is not None else Euler((math.radians(90), 0, 0)).to_quaternion()
    _vive(o, f, dura, lambda u: p, lambda u: talla * math.sin(math.pi * u) ** 0.7 + 0.0005, lambda u: 1.0,
          lambda u: (q @ Euler((0, 0, giro * u)).to_quaternion()).to_euler())


def rayas_velocidad(pos, vel, f0, fps, semilla=0, talla=1.0, minimo=4.6, col=(255, 255, 255)):
    """Rayas que quedan atrás cuando algo se mueve muy deprisa. pos, vel: (n, 3) desde el fotograma f0."""
    m = _mat("fx_raya", col, 1.3)
    rng = random.Random(5 + semilla)
    n = len(pos)
    v = np.linalg.norm(vel, axis=1)
    k = 0
    for i in range(n):
        if v[i] < minimo or k > 70:
            continue
        d = Vector(vel[i]).normalized()
        a, b = d.orthogonal().normalized(), None
        b = d.cross(a)
        for _ in range(2 if v[i] > 1.6 * minimo else 1):
            an, rr = rng.uniform(0, 6.283), talla * rng.uniform(0.42, 0.85)
            la = talla * min(1.5, 0.10 * v[i]) * rng.uniform(0.6, 1.1)
            q = Vector(pos[i]) + (a * math.cos(an) + b * math.sin(an)) * rr - d * la * rng.uniform(0.4, 1.0)
            o = _pieza(_aguja(m))
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            g = 0.011 * talla * rng.uniform(0.7, 1.3)
            _vive(o, f0 + i, 5, lambda u, q=q, d=d: q - d * 0.12 * u, lambda u, la=la, g=g: (g, g, la * (1 - 0.55 * u)),
                  lambda u: 0.62 * (1 - u) ** 0.8)
            k += 1
    return k


def estela(o, n, fps, minimo=5.0, cola=7, col=(255, 255, 255), radio=None):
    """Cola de cometa detrás de un balón que va fuerte: fantasmas cada vez más pequeños y transparentes."""
    m = _mat("fx_estela", col, 1.0)
    sc = bpy.context.scene
    ps, rs, cerca = [], [], np.ones(n)
    for f in range(1, n + 1):
        sc.frame_set(f)
        ps.append(np.array(o.matrix_world.translation))
        if sc.camera is not None:                             # pegado a la cámara, la cola taparía media pantalla
            cerca[f - 1] = min(1.0, max(0.0, ((sc.camera.matrix_world.translation - o.matrix_world.translation).length - 1.6) / 2.6))
        rs.append(max(o.dimensions) / 2 if radio is None else radio)
    ps = np.array(ps)
    v = np.zeros(n)
    v[1:] = np.linalg.norm(np.diff(ps, axis=0), axis=1) * fps
    v[v > 60] = 0                                             # salto de plano, no movimiento
    act = v > minimo
    if not act.any():
        return 0
    k = 0
    for j in range(1, cola + 1):
        d = 0.45 * j                                          # medio fotograma entre fantasmas
        loc, esc, alf = np.zeros((n, 3)), np.zeros(n), np.zeros(n)
        for i in range(n):
            x = max(0.0, i - d)
            a, b = int(x), min(n - 1, int(x) + 1)
            roto = np.linalg.norm(ps[b] - ps[a]) * fps > 60 or np.linalg.norm(ps[i] - ps[a]) * fps > 60 * max(1, i - a)
            loc[i] = ps[i] if roto else ps[a] + (ps[b] - ps[a]) * (x - a)
            g = max(act[max(0, i - 1):i + 1]) if i else act[0]
            esc[i] = rs[i] * (0.92 - 0.8 * j / (cola + 1)) if g and not roto else 0.0001
            alf[i] = 0.24 * cerca[i] * (1 - j / (cola + 1)) if g and not roto else 0.0
        q = _pieza(_bola(m, "fx_bola_e"))
        _clava(q, "location", 1, loc)
        _clava(q, "scale", 1, np.repeat(esc[:, None], 3, axis=1))
        _clava(q, "color", 1, np.stack([np.ones(n)] * 3 + [alf], axis=1))
        k += 1
    return k


def asombro(cuello, f, n=5, dura=11, col=(255, 224, 60), radio=0.50, largo=0.17):
    """Rayitas que salen de la cabeza cuando algo sorprende a un personaje (cuelgan de la cabeza)."""
    m = _mat("fx_asombro", col, 1.5)
    for i in range(n):
        a = math.radians(-52 + 104 * i / (n - 1))
        d = Vector((math.sin(a), 0.12, math.cos(a))).normalized()
        o = _pieza(_aguja(m), cuello)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        c = Vector((0, 0.02, 0.37))
        la = largo * (1.0 if i % 2 == 0 else 0.7)
        _vive(o, f + abs(i - n // 2) // 2, dura, lambda u, d=d: c + d * (radio + 0.14 * _frena(u, 4)),
              lambda u, la=la: (0.03, 0.03, la * math.sin(math.pi * min(1, 0.18 + 0.82 * u)) + 0.001),
              lambda u: 1.0 if u < 0.7 else (1 - u) / 0.3)


def gotas(pos, f, n=7, fuerza=1.0, col=(150, 215, 255), fps=30, semilla=0, talla=0.03):
    """Gotas de sudor o de agua que salen despedidas."""
    m = _mat("fx_gota", col, 0.35, 0.05)
    rng = random.Random(13 * f + semilla)
    p = Vector(pos)
    for i in range(n):
        a = rng.uniform(0, 6.283)
        v = Vector((math.cos(a) * rng.uniform(0.8, 1.9), math.sin(a) * rng.uniform(0.5, 1.4), rng.uniform(0.9, 2.4))) * fuerza
        dura = int(fps * rng.uniform(0.38, 0.6))
        s = talla * rng.uniform(0.6, 1.2)
        o = _pieza(_bola(m))
        _vive(o, f, dura, lambda u, v=v, dura=dura: p + v * (u * dura / fps) - Vector((0, 0, 4.2 * (u * dura / fps) ** 2)),
              lambda u, s=s: (s * 0.8, s * 0.8, s * 1.25), lambda u: 0.95 if u < 0.7 else (1 - u) / 0.3)


# ------------------------------------------------------------------ ambiente
def motas(n, centro, caja=(3.2, 3.4, 2.6), cuantas=46, col=(255, 240, 205), semilla=3, talla=(0.005, 0.012), emite=2.4):
    """Motas de luz que flotan delante y detrás de los personajes: con el fondo desenfocado se ven como luces suaves."""
    m = _mat("fx_mota_%02x%02x%02x" % tuple(col), col, emite)
    rng = random.Random(semilla)
    c = Vector(centro)
    t = np.arange(n) / 30
    for i in range(cuantas):
        p = c + Vector((rng.uniform(-caja[0], caja[0]), rng.uniform(-caja[1], caja[1]), rng.uniform(-0.9, caja[2])))
        a, b, ph = rng.uniform(0.06, 0.22), rng.uniform(0.03, 0.12), rng.uniform(0, 6.28)
        o = _pieza(_bola(m, "fx_bola_m", 8, 6))
        loc = np.stack([p.x + a * np.sin(0.9 * t + ph), p.y + a * np.cos(0.7 * t + ph), p.z + b * t + 0.05 * np.sin(1.3 * t + 2 * ph)], axis=1)
        _clava(o, "location", 1, loc)
        s = rng.uniform(*talla)
        o.scale = (s, s, s)
        _clava(o, "color", 1, np.stack([np.ones(n)] * 3 + [0.35 + 0.35 * np.sin(2.1 * t + 3 * ph)], axis=1))


def despeja(plan, minimo=2.1):
    """Quita de cada plano las motas que pasan pegadas a la cámara: desenfocadas, serían bolas delante de la cara."""
    k = 0
    for o in list(getattr(bpy.data.collections.get(_COL), "objects", ())):
        if o.data is None or not o.data.name.startswith("fx_bola_m_"):
            continue
        cs = [_curva(o, "location", i) for i in range(3)]
        if None in cs:
            continue
        for p in plan["planos"]:
            a, b = p["a"], p["b"]
            if any(np.linalg.norm([c.evaluate(f + 1) - v for c, v in zip(cs, plan["C"][f])]) < minimo for f in {a, (a + b) // 2, b - 1}):
                for f, h in ((a + 1, True), (b + 1, False)):
                    o.hide_render = h
                    o.keyframe_insert("hide_render", frame=f)
                k += 1
    return k


def flases(n, camara, cuantos=34, semilla=9, talla=0.30):
    """Flases de cámaras entre el público: destellos de uno o dos fotogramas repartidos por la grada."""
    rng = random.Random(semilla)
    vivo = bpy.data.objects.get("publico_vivo")
    if vivo is not None:                                              # estadio nuevo: los sitios son vértices; solo la grada del fondo
        fans = [v.co for v in vivo.data.vertices if v.co.y < -16.5 and abs(v.co.x) < 16]
    else:
        pub = bpy.data.collections.get("publico")
        fans = [o.matrix_world.translation for o in pub.objects if o.location.z > 1.6] if pub else []
    fans = [Vector(fans[rng.randrange(len(fans))]) for _ in range(cuantos)] if fans else []
    m = _mat("fx_flas", (255, 255, 255), 14.0)
    cam = Vector(camara)
    for i, q0 in enumerate(fans):
        p = q0 + (cam - q0).normalized() * 0.6 + Vector((0, 0, 1.25))
        q = _pieza(_estrella(m, 4, 0.2))
        q.rotation_euler = (cam - p).to_track_quat("Z", "Y").to_euler()
        f = rng.randrange(1, max(2, n - 3))
        s = talla * rng.uniform(0.6, 1.25)
        _vive(q, f, 4, lambda u, p=p: p, lambda u, s=s: s * (1.0, 1.0, 0.7, 0.35, 0.01)[min(4, int(u * 4 + 0.01))], lambda u: 1.0)
    return len(fans)


# ------------------------------------------------------------------ automático
def _suelo_hierba(z):
    return bpy.data.materials.get("cesped") is not None and abs(z) < 0.12


def _camara_en(sc, f):
    cam = sc.camera
    for m in sorted(sc.timeline_markers, key=lambda m: m.frame):
        if m.frame <= f and m.camera is not None:
            cam = m.camera
    return cam


def _ojo(sc, vivo, f):
    """Dónde está la cámara en el fotograma f: con la cámara viva, lo que dice el plan (su matriz es la del fotograma actual)."""
    C = vivo.get("camara")
    if C is not None and 1 <= f <= len(C):
        return Vector(C[f - 1])
    cam = _camara_en(sc, f)
    return cam.matrix_world.translation if cam else None


def _hay_polvo():
    """Fotogramas (ya a 30) en que la escena puso su propio polvo a mano."""
    out = []
    for o in bpy.data.objects:
        if (o.name.startswith("polvo") or o.get("polvo_a_mano")) and o.type == "MESH":
            fc = _curva(o, "scale", 0)
            if fc is not None:
                ks = [k.co.x for k in fc.keyframe_points if k.co.y > 0.05]
                if ks:
                    out.append(min(ks))
    return out


def auto(sc, fps, n, vivo):
    """Pone los efectos que piden los golpes, los balones y los sustos de la escena. vivo: lo que devuelve vida.animar."""
    if not activos():
        return {}
    cuenta = dict(polvo=0, hierba=0, ondas=0, rayas=0, estelas=0, asombro=0, flases=0)
    ya = _hay_polvo()
    ultimos = []
    for e in vivo["golpes"]:
        f, p, fz = e["f"], Vector(e["pos"]), e["fuerza"]
        if any(abs(f - g) < 4 and (p - q).length < 0.8 for g, q in ultimos) or len(ultimos) > 14:
            continue
        ultimos.append((f, p))
        k = min(1.6, 0.55 + 0.16 * fz)
        r = vivo["rigs"][e["quien"]]
        if e["tipo"] == "choca":
            q, ojo = Vector(r.cabeza[e["f"] - 1]), _ojo(sc, vivo, f)
            hacia = (ojo - q) if ojo else None
            chispas(q, f, n=11, r=0.42 * k, hacia=hacia, semilla=len(ultimos))
            continue
        hierba = _suelo_hierba(p.z)
        if not any(abs(f - g) < 5 for g in ya):
            polvo(p, f, n=int(8 + 4 * k), r=0.62 * k, talla=0.17 * k, col=(236, 244, 214) if hierba else (255, 250, 240), fps=fps)
            cuenta["polvo"] += 1
        if hierba:
            briznas(p, f, n=int(12 + 12 * k), fuerza=0.75 * k, fps=fps)
            cuenta["hierba"] += 1
        if e["tipo"] == "cae" and fz > 2.4:
            onda(p, f, r=1.05 * k)
            cuenta["ondas"] += 1
    for j, q in enumerate([q for q in vivo.get("toques") or [] if q["quien"]][:5]):      # la bota al balón: chispazo y césped al aire
        f, p, d = q["i"] + 2, Vector(q["punto"]), Vector((*q["rumbo"], 0.0))
        ojo = _ojo(sc, vivo, f)
        chispas(p - d * 0.08, f, n=10, r=0.40, col=(255, 246, 205), hacia=(ojo - p) if ojo else None, semilla=50 + j, grueso=0.012)
        if _suelo_hierba(p.z - q["radio"]):
            briznas((p.x, p.y, 0.0), f, n=20, fuerza=0.62, fps=fps, semilla=j, rumbo=d)
        cuenta["chuts"] = cuenta.get("chuts", 0) + 1
    for j, (nm, r) in enumerate(sorted(vivo["rigs"].items())):
        info = vivo["infos"][nm]
        if len(vivo["rigs"]) <= 6:
            medio = r.pos.copy()
            medio[:, 2] += 1.0 * r.talla
            cuenta["rayas"] += rayas_velocidad(medio, info["vel"], 1, fps, semilla=j)
    sustos = sorted((f, nm) for nm, r in vivo["rigs"].items() for f in vivo["infos"][nm].get("sustos", []))[:3]
    for f, nm in sustos:
        asombro(vivo["rigs"][nm].neck, f)
        cuenta["asombro"] += 1
    for o in list(bpy.data.objects):
        if o.type == "MESH" and ("balon" in o.name.lower() or o.name.lower().startswith("pelota")) and o.name.count("fx") == 0 and cuenta["estelas"] < 6:
            g = o
            while g is not None and not (g.animation_data and g.animation_data.action):
                g = g.parent
            if g is not None and 0.05 < max(o.dimensions) < 0.8:
                cuenta["estelas"] += 1 if estela(o, n, fps) else 0
    cam = _camara_en(sc, 1)
    if cam is not None:
        cuenta["flases"] = flases(n, cam.matrix_world.translation)
    sc.frame_set(1)
    print("fx:", {k: v for k, v in cuenta.items() if v}, flush=True)
    return cuenta
