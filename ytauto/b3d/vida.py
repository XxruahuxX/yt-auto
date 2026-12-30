"""Vida: movimiento secundario automático para todos los personajes, a 30 imágenes por segundo reales.

Lo llama `pulido.finalizar()` cuando la animación de la escena ya está cerrada (a 24 fps) y antes de las cámaras:

    fps, n = vida.a_fps(sc, 24, n, 30)      # estira la línea de tiempo: el vídeo final va a 30 y se acaban los repetidos
    eventos = vida.animar(sc, fps, n)       # muelles, inercia, aplastamiento, pelo, caras y golpes detectados

Qué añade, sin tocar el guion de cada escena:
- brazos, tronco y cabeza llegan tarde, se pasan un poco y vuelven (muelle amortiguado);
- inercia: al arrancar, frenar, girar y caer, el tronco, la cabeza y los brazos se quedan atrás;
- aplastar y estirar el cuerpo conservando el volumen, según la velocidad y cada golpe;
- pelo y coletas con su propio muelle;
- caras: la expresión aguanta y cambia de golpe (antes se deformaba despacio durante segundos), con rebote;
  parpadeos, miradas que van por delante de la cabeza y ojos que se abren con la sorpresa;
- respiración y balanceo cuando nadie hace nada;
- los clones dejan de moverse todos a la vez.

Una mano apoyada en algo que no es suyo (un muro, un volante, un compañero) se queda en su sitio: ahí no hay rebote.
B3D_VIDA=0 lo apaga todo y vuelve a los 24 fps de antes."""
from __future__ import annotations

import math
import os
import random

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector

from ..fps3d import ultimo
from . import detalle
from .core import all_fcurves
from .personaje import HEAD_C

FPS_SALIDA = 30
CONST, LINEAL = 0, 1


def activa():
    return os.environ.get("B3D_VIDA", "1") != "0"


# ------------------------------------------------------------------ línea de tiempo a 30 fps
def mapa_tiempo(cortes, fps0, fps1):
    """f (fps0) -> f' (fps1). Los cortes caen en un fotograma entero; entre cortes, lineal."""
    k = fps1 / fps0
    nudos = [(1.0, 1.0)] + [(float(c), float(round(1 + (c - 1) * k))) for c in sorted(set(cortes)) if c > 1]

    def T(x):
        i = max((j for j, (a, _) in enumerate(nudos) if a <= x), default=0)
        x0, y0 = nudos[i]
        if i + 1 < len(nudos):
            x1, y1 = nudos[i + 1]
            return y0 + (x - x0) * (y1 - y0) / (x1 - x0)
        return y0 + (x - x0) * k
    return T


def _todas_las_curvas():
    for act in bpy.data.actions:
        for capa in act.layers:
            for tira in capa.strips:
                for bolsa in tira.channelbags:
                    yield from bolsa.fcurves


def cortes_de(sc):
    return sorted({m.frame for m in sc.timeline_markers if m.frame > 1})


def a_fps(sc, fps0, n, fps1=FPS_SALIDA):
    """Pasa toda la animación del fichero de fps0 a fps1. Devuelve (fps1, último fotograma)."""
    if fps0 == fps1:
        return fps0, n
    k = fps1 / fps0
    T = mapa_tiempo(cortes_de(sc), fps0, fps1)
    for fc in _todas_las_curvas():
        for kp in fc.keyframe_points:
            x = kp.co.x
            nx = T(x)
            if kp.handle_left_type in ("FREE", "ALIGNED"):
                kp.handle_left.x = nx + (kp.handle_left.x - x) * k
            if kp.handle_right_type in ("FREE", "ALIGNED"):
                kp.handle_right.x = nx + (kp.handle_right.x - x) * k
            kp.co.x = nx
        for md in fc.modifiers:
            if md.type == "NOISE":
                md.scale *= k
                md.offset *= k
        fc.update()
    for m in sc.timeline_markers:
        m.frame = int(round(T(m.frame)))
    return fps1, ultimo(n, fps0, fps1)


def apunta_fps(sc, fps):
    """Escribe fps.txt en la carpeta de los fotogramas al empezar el render (cada escena fija su ruta después de
    finalizar). Lo leen rotulos.rotular_dir y anim_extra: nadie tiene que saber a cuántos fps se hizo."""
    def escribe(*_):
        d = os.path.dirname(bpy.path.abspath(bpy.context.scene.render.filepath))
        if d:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, "fps.txt"), "w") as f:
                f.write(str(int(fps)))
    escribe.__name__ = "apunta_fps"
    for h in [h for h in bpy.app.handlers.render_init if getattr(h, "__name__", "") == "apunta_fps"]:
        bpy.app.handlers.render_init.remove(h)
    bpy.app.handlers.render_init.append(escribe)


# ------------------------------------------------------------------ leer y escribir curvas
def _curva(o, path, idx=0):
    for fc in all_fcurves(o):
        if fc.data_path == path and fc.array_index == idx:
            return fc
    return None


def _crea_curva(o, path, idx):
    varios = not isinstance(o.path_resolve(path), (int, float))
    o.keyframe_insert(path, index=idx if varios else -1, frame=1)
    return _curva(o, path, idx)


def _lee(o, path, n):
    """Valores de `path` en los fotogramas 1..n: matriz (n, componentes)."""
    v = getattr(o, path)
    v = [v] if isinstance(v, (int, float)) else list(v)
    out = np.empty((n, len(v)))
    for i, base in enumerate(v):
        fc = _curva(o, path, i)
        out[:, i] = base if fc is None else [fc.evaluate(f) for f in range(1, n + 1)]
    return out


def _vuelca(fc, vals, cortes):
    """Cambia las claves de una curva por una en cada fotograma. Antes de un corte, constante."""
    n = len(vals)
    while len(fc.keyframe_points):
        fc.keyframe_points.remove(fc.keyframe_points[len(fc.keyframe_points) - 1], fast=True)
    fc.keyframe_points.add(n)
    co = np.empty(2 * n, dtype=np.float32)
    co[0::2] = np.arange(1, n + 1)
    co[1::2] = vals
    fc.keyframe_points.foreach_set("co", co)
    ip = np.full(n, LINEAL, dtype=np.int32)
    for c in cortes:
        if 2 <= c <= n:
            ip[c - 2] = CONST
    fc.keyframe_points.foreach_set("interpolation", ip)
    fc.update()


def _escribe(o, path, arr, cortes):
    arr = np.asarray(arr, dtype=float)
    if arr.ndim == 1:
        arr = arr[:, None]
    for i in range(arr.shape[1]):
        fc = _curva(o, path, i) or _crea_curva(o, path, i)
        _vuelca(fc, arr[:, i], cortes)


# ------------------------------------------------------------------ matemáticas
def _gauss(x, s):
    x = np.asarray(x, dtype=float)
    if s <= 0 or len(x) < 3:
        return x.copy()
    r = max(1, int(3 * s))
    w = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    w /= w.sum()
    p = np.pad(x, [(r, r)] + [(0, 0)] * (x.ndim - 1), mode="edge")
    if x.ndim == 1:
        return np.convolve(p, w, mode="valid")
    return np.stack([np.convolve(p[:, i], w, mode="valid") for i in range(x.shape[1])], axis=1)


def _tope(x, lim):
    return lim * np.tanh(np.asarray(x) / lim)


def _tramos(cortes, n):
    """Índices [a, b) entre cortes (fotograma f = índice + 1)."""
    ks = [0] + [c - 1 for c in sorted(set(cortes)) if 1 < c <= n] + [n]
    return [(a, b) for a, b in zip(ks, ks[1:]) if b > a]


def muelle(x, fps, w, z, tramos, sub=6):
    """Muelle amortiguado que persigue a x: llega un poco tarde y, si z < 1, se pasa y vuelve."""
    x = np.asarray(x, dtype=float)
    y = x.copy()
    dt = 1.0 / fps / sub
    for a, b in tramos:
        pos = x[a].copy() if x.ndim > 1 else x[a]
        vel = (x[a + 1] - x[a]) * fps if b - a > 1 else pos * 0
        for i in range(a + 1, b):
            d = x[i] - x[i - 1]
            for s in range(1, sub + 1):
                t = x[i - 1] + d * (s / sub)
                vel = vel + (w * w * (t - pos) - 2 * z * w * vel) * dt
                pos = pos + vel * dt
            y[i] = pos
    return y


def _deriva(x, fps, tramos):
    out = np.zeros_like(x)
    for a, b in tramos:
        if b - a > 1:
            out[a:b] = np.gradient(x[a:b], axis=0) * fps
    return out


# ------------------------------------------------------------------ matrices sin evaluar la escena entera
def _base(o, cache, i):
    """matrix_basis del objeto en el índice i, a partir de sus curvas (también las de sus deltas)."""
    c = cache.get(o)
    if c is None:
        n = cache["n"]
        ks = {fc.data_path for fc in all_fcurves(o)}
        rot = "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler"
        if not ks & {"location", rot, "scale", "delta_location", "delta_scale"}:
            c = o.matrix_basis.copy()
        else:
            c = (_lee(o, "location", n) + _lee(o, "delta_location", n), rot, _lee(o, rot, n),
                 _lee(o, "scale", n) * _lee(o, "delta_scale", n))
        cache[o] = c
    if isinstance(c, Matrix):
        return c
    loc, rot, r, s = c
    q = Quaternion(r[i]) if rot == "rotation_quaternion" else Euler(r[i], o.rotation_mode).to_quaternion()
    return Matrix.LocRotScale(Vector(loc[i]), q, Vector(s[i]))


def mundo(o, cache, i):
    m = _base(o, cache, i)
    if o.parent is not None:
        m = mundo(o.parent, cache, i) @ o.matrix_parent_inverse @ m
    return m


def _a_euler(o, n):
    """Deja el objeto en giros XYZ sin perder los que tuviera animados de otra forma (los que vuelan van en cuaterniones)."""
    if o.rotation_mode == "XYZ":
        return
    path = "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler"
    v, e, out = _lee(o, path, n), None, []
    for r in v:
        q = Quaternion(r).normalized() if path == "rotation_quaternion" else Euler(r, o.rotation_mode).to_quaternion()
        e = q.to_euler("XYZ") if e is None else q.to_euler("XYZ", e)
        out.append(tuple(e))
    movido = any(fc.data_path == path for fc in all_fcurves(o))
    o.rotation_mode = "XYZ"
    o.rotation_euler = out[0]
    if movido:
        _escribe(o, "rotation_euler", out, [])


# ------------------------------------------------------------------ personajes
def personajes():
    return sorted({o.name[:-len("_codoL")] for o in bpy.data.objects if o.name.endswith("_codoL")})


class Rig:
    """Las articulaciones de un muñeco, leídas en todos los fotogramas."""

    def __init__(self, nombre, n):
        g = lambda s: bpy.data.objects.get(nombre + s)          # noqa: E731
        self.n = nombre
        self.root, self.pelvis, self.torso, self.neck = g(""), g("_pelvis"), g("_torso"), g("_cuello")
        self.hom = {k: g("_hombro" + k) for k in "LR"}
        self.cod = {k: g("_codo" + k) for k in "LR"}
        self.lids = [g(f"_parpado{s}") for s in (-1, 1)]
        self.lidsi = [g(f"_parpadoinf{s}") for s in (-1, 1)]
        self.cejas = [g(f"_cejapiv{s}") for s in (-1, 1)]
        self.mira = [g(f"_mira{s}") for s in (-1, 1)]
        self.ojos = [g(f"_ojo{s}") for s in (-1, 1)]
        self.boca = [o for o in (g("_boca"), g("_lengua"), g("_dientes")) if o is not None and o.data.shape_keys]
        self.cache = {"n": n}
        for o in [self.root, self.torso, self.neck, *self.hom.values(), *self.cod.values()]:
            _a_euler(o, n)
        M = [mundo(self.root, self.cache, i) for i in range(n)]
        self.pos = np.array([m.translation for m in M])
        self.yaw = np.unwrap([m.to_euler("XYZ").z for m in M])
        self.arriba = np.array([(m.to_3x3() @ Vector((0, 0, 1))).normalized().z for m in M])   # 1: de pie; 0: tumbado
        self.talla = M[0].to_scale().z
        self.r_torso = _lee(self.torso, "rotation_euler", n)
        self.r_neck = _lee(self.neck, "rotation_euler", n)
        self.r_hom = {k: _lee(o, "rotation_euler", n) for k, o in self.hom.items()}
        self.r_cod = {k: _lee(o, "rotation_euler", n) for k, o in self.cod.items()}
        self.r_root = _lee(self.root, "rotation_euler", n)
        self.pelvis_z = np.array([mundo(self.pelvis, self.cache, i).translation.z for i in range(n)])
        self.cabeza = np.array([mundo(self.neck, self.cache, i) @ Vector((0, 0, 0.37)) for i in range(n)])


MANO_LOCAL = {"L": Vector((-0.034, -0.0, -0.305)), "R": Vector((0.034, -0.0, -0.305))}      # respecto al codo


def _manos_ocupadas(rigs, n, cada=3, radio=0.17):
    """{(personaje, mano): peso 0..1 por fotograma}. 1 = la mano toca algo que no es suyo y no se puede mover."""
    propios = {}
    for r in rigs:
        for o in [r.root, *r.root.children_recursive]:
            propios[o] = r.n
    fuera = {o for nm in ("publico", "estadio", "decorado_v") if (c := bpy.data.collections.get(nm)) for o in c.objects}
    cand = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o in fuera or o.name.startswith(("grada", "hierba", "confeti", "cesped")) or not o.data.vertices:
            continue
        bb = [Vector(c) for c in o.bound_box]
        c = sum(bb, Vector()) / 8
        cand.append((o, c, max((q - c).length for q in bb), max(1, len(o.data.vertices) // 160)))
    caches = {"n": n}
    out = {}
    pts = {}
    for r in rigs:
        for k in "LR":
            pts[(r.n, k)] = {i: mundo(r.cod[k], r.cache, i) @ MANO_LOCAL[k] for i in range(0, n, cada)}
            out[(r.n, k)] = np.zeros(n)
    for o, c, rad, paso in cand:
        dueno = propios.get(o)
        for i in range(0, n, cada):
            M = None
            for clave, ps in pts.items():
                if clave[0] == dueno:
                    continue
                if M is None:
                    cache = next((r.cache for r in rigs if r.n == dueno), caches)
                    M = mundo(o, cache, i)
                    esc = max(abs(v) for v in M.to_scale())
                    cen = M @ c
                p = ps[i]
                if (p - cen).length > rad * esc + radio or esc < 1e-4:
                    continue
                q = M.inverted_safe() @ p
                ok, cerca, _, _ = o.closest_point_on_mesh(q)
                if ok and (M @ cerca - p).length < radio:
                    out[clave][max(0, i - cada):i + cada + 1] = 1.0
    return {k: np.clip(_gauss(v, 1.5) * 1.6, 0, 1) for k, v in out.items()}


# ------------------------------------------------------------------ golpes (aterrizajes, choques, despegues)
def golpes(r, vel, acc, fps, tramos, umbral=1.5):
    """[(índice, fuerza en m/s, tipo)]: cambios bruscos de la velocidad del cuerpo."""
    def cambio(i, a, b):
        dv = vel[min(b - 1, i + 1)] - vel[max(a, i - 2)]
        return dv, vel[max(a, i - 2)], vel[min(b - 1, i + 1)]

    def cae(i, a, b):
        dv, antes, _ = cambio(i, a, b)
        return i < b - 1 and dv[2] > umbral and antes[2] < -0.8

    out = []
    for a, b in tramos:
        i = a + 1
        while i < b - 1:
            dv, antes, luego = cambio(i, a, b)
            h = float(np.hypot(dv[0], dv[1]))
            if cae(i, a, b):                                                   # caía y se para: aterriza
                j = max(range(i, min(b - 1, i + 3)), key=lambda q: acc[q][2])
                out.append((j, float(max(dv[2], cambio(j, a, b)[0][2])), "cae"))
                i = j + 5
            elif dv[2] > umbral * 1.4 and antes[2] > -0.5 and luego[2] > 1.5:   # sale disparado hacia arriba
                out.append((i, float(dv[2]), "salta"))
                i += 5
            elif h > umbral * 1.8 and np.hypot(*luego[:2]) < 0.45 * np.hypot(*antes[:2]) and \
                    not any(cae(q, a, b) for q in range(i, i + 4)):             # iba lanzado y se para en seco: choca
                out.append((i, h, "choca"))
                i += 5
            else:
                i += 1
    return out


# ------------------------------------------------------------------ cuerpo
def _cuerpo(r, fps, n, cortes, semilla, ocupadas, fuerza=1.0):
    rng = random.Random(semilla)
    saltos = [i + 1 for i in range(1, n) if np.linalg.norm(r.pos[i] - r.pos[i - 1]) > 1.1]     # teletransportes
    trs = _tramos(list(cortes) + saltos, n)
    pos = r.pos.copy()
    for a, b in trs:
        pos[a:b] = _gauss(pos[a:b], 0.7)
    vel = _deriva(pos, fps, trs)
    acc = _deriva(vel, fps, trs)
    gol = golpes(r, vel, acc, fps, trs)
    c, s = np.cos(r.yaw), np.sin(r.yaw)
    ax, ay = c * acc[:, 0] + s * acc[:, 1], -s * acc[:, 0] + c * acc[:, 1]        # en los ejes del muñeco (mira a -y)
    az = acc[:, 2]
    pie = np.clip(r.arriba, 0, 1)                    # tumbado no hay inercia de pie
    t = np.arange(n) / fps
    fase = rng.uniform(0, 6.28)

    # --- actividad: cuánto se está moviendo cada uno (para respirar y balancearse solo en reposo)
    act = np.abs(_deriva(np.concatenate([r.r_torso, r.r_neck, *r.r_hom.values(), *r.r_cod.values()], axis=1), fps, trs)).max(axis=1)
    act = _gauss(act + 0.8 * np.linalg.norm(vel, axis=1), 3)
    quieto = 1 / (1 + (act / 0.9) ** 2)

    # --- tronco: muelle + inercia + balanceo
    tr = muelle(r.r_torso, fps, 24, 0.6, trs)
    inx = muelle(_tope(0.0065 * ay * pie, 0.13), fps, 15, 0.42, trs) * fuerza
    iny = muelle(_tope(-0.0065 * ax * pie, 0.13), fps, 15, 0.42, trs) * fuerza
    tr[:, 0] += inx + quieto * 0.018 * np.sin(2 * math.pi * 0.37 * t + fase)
    tr[:, 1] += iny + quieto * 0.030 * np.sin(2 * math.pi * 0.27 * t + 1.7 * fase)
    tr[:, 2] += quieto * 0.035 * np.sin(2 * math.pi * 0.19 * t + 2.3 * fase)
    _escribe(r.torso, "rotation_euler", tr, cortes)

    # --- cabeza: más pesada, tarda más y cabecea al caer
    giro = r.yaw + r.r_torso[:, 2] + r.r_neck[:, 2]
    tarde = _tope(muelle(giro, fps, 17, 0.62, trs) - giro, 0.32)
    ne = muelle(r.r_neck, fps, 21, 0.52, trs)
    ne[:, 2] = r.r_neck[:, 2] + tarde
    cc, ss = np.cos(r.r_neck[:, 2]), np.sin(r.r_neck[:, 2])
    hx = muelle(_tope(0.0085 * ay * pie + 0.0042 * az * pie, 0.24), fps, 15, 0.34, trs) * fuerza
    hy = muelle(_tope(-0.0085 * ax * pie, 0.22), fps, 15, 0.34, trs) * fuerza
    ne[:, 0] += cc * hx + ss * hy + quieto * 0.035 * np.sin(2 * math.pi * 0.31 * t + 0.6 * fase)
    ne[:, 1] += -ss * hx + cc * hy + quieto * 0.045 * np.sin(2 * math.pi * 0.23 * t + 3.1 * fase)
    ne[:, 2] += quieto * 0.05 * np.sin(2 * math.pi * 0.21 * t + 1.1 * fase)
    _escribe(r.neck, "rotation_euler", ne, cortes)

    # --- brazos
    for k, sg in (("L", 1), ("R", -1)):
        libre = 1 - ocupadas.get((r.n, k), np.zeros(n))
        x, e = r.r_hom[k], r.r_cod[k]
        y = muelle(x, fps, 20, 0.47, trs)
        cuelga = np.cos(x[:, 0]) * np.cos(x[:, 1])
        d = y - x
        d[:, 0] += muelle(_tope(-0.009 * ay * cuelga * pie, 0.3), fps, 14, 0.36, trs) * fuerza
        d[:, 1] += muelle(_tope(0.009 * ax * cuelga * pie, 0.25), fps, 14, 0.36, trs) * fuerza
        flota = muelle(_tope(np.clip(-0.075 * vel[:, 2], -0.1, 0.6), 0.42) * pie, fps, 14, 0.45, trs)
        d[:, 1] += sg * flota * np.clip(cuelga, 0, 1) * fuerza
        d[:, 0] += quieto * 0.035 * np.sin(2 * math.pi * 0.33 * t + fase + sg)
        d[:, 1] += quieto * 0.022 * np.sin(2 * math.pi * 0.27 * t + 1.4 * fase + sg)
        d *= libre[:, None]
        _escribe(r.hom[k], "rotation_euler", x + d, cortes)
        # el antebrazo va a remolque del brazo: se retrasa el ángulo de los dos juntos
        glob = x[:, 0] + e[:, 0]
        yg = muelle(glob, fps, 17, 0.42, trs)
        de = _tope(yg - glob - d[:, 0], 0.7) + quieto * 0.05 * np.sin(2 * math.pi * 0.41 * t + 2 * fase + sg)
        fin = e[:, 0] + de * libre
        fin = np.minimum(fin, np.maximum(0.12, e[:, 0] + 0.04))              # el codo no se dobla al revés
        ee = e.copy()
        ee[:, 0] = fin
        _escribe(r.cod[k], "rotation_euler", ee, cortes)
        o = r.hom[k]                                                       # los hombros suben al respirar
        dl = np.zeros((n, 3)) + np.array(o.delta_location)
        dl[:, 2] += 0.008 * np.sin(2 * math.pi * 0.42 * t + fase)
        _escribe(o, "delta_location", dl, cortes)

    # --- aplastar y estirar, con el volumen constante
    eje = np.abs(vel[:, 2]) * pie + np.linalg.norm(vel, axis=1) * (1 - pie) * 0.5
    meta = _tope(0.017 * np.maximum(0, eje - 0.8) - 0.0016 * az * pie, 0.24)
    sq = muelle(meta, fps, 21, 0.3, trs) * fuerza
    sq = np.clip(sq, -0.2, 0.17)
    sq = sq + quieto * 0.006 * np.sin(2 * math.pi * 0.42 * t + fase)
    ds = np.array(r.root.delta_scale)
    es = np.stack([1 / np.sqrt(1 + sq), 1 / np.sqrt(1 + sq), 1 + sq], axis=1) * ds
    _escribe(r.root, "delta_scale", es, cortes)

    # --- balanceo de todo el cuerpo sobre los pies
    rr = r.r_root.copy()
    rr[:, 1] += quieto * pie * 0.012 * np.sin(2 * math.pi * 0.27 * t + 1.7 * fase)
    _escribe(r.root, "rotation_euler", rr, cortes)
    return dict(tramos=trs, vel=vel, acc=acc, golpes=gol, sq=sq, quieto=quieto, hx=hx, hy=hy, tarde=tarde)


# ------------------------------------------------------------------ pies
TOBILLO = -0.24                                                     # altura del tobillo respecto a la rodilla
DEL_PIE = -0.17                                                     # lo que cuelga de la rodilla por debajo de aquí va con el pie


def _liso(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _suelo(r, n, cortes):
    """Altura de lo que pisa en cada fotograma; nan si no pisa nada (tumbado, sentado, dentro de algo).
    Sobre algo que se mueve: p.root["pisa"] = nombre del objeto y p.root["pisa_z"] = altura de su tapa en sus coordenadas."""
    lleva = bpy.data.objects.get(r.root.get("pisa", ""))
    if lleva is not None:
        cache, tapa, out = {"n": n}, float(r.root.get("pisa_z", 0.0)), np.empty(n)
        for i in range(n):
            m = mundo(lleva, cache, i)
            q = m.inverted() @ Vector(r.pos[i])
            out[i] = (m @ Vector((q.x, q.y, tapa))).z
        return out
    out = np.full(n, np.nan)
    z = r.pos[:, 2]
    for a, b in _tramos(list(cortes), n):
        if b > a:
            out[a:b] = 0.0 if (np.abs(z[a:b]) < 0.06).any() else z[a:b].min() if z[a:b].min() > 0 else np.nan
    return out


def _tobillo(r, k):
    """Articulación nueva entre la espinilla y la bota: todo lo que va con el pie pasa a colgar de ella."""
    rod = bpy.data.objects.get(f"{r.n}_rodilla{k}")
    if rod is None or bpy.data.objects.get(f"{r.n}_bota{k}") is None or bpy.data.objects[f"{r.n}_bota{k}"].parent is not rod:
        return None
    pies = []
    for o in rod.children:
        if o.type != "MESH" or o.name.startswith((f"{r.n}_media", f"{r.n}_banda", f"{r.n}_rodillaesf")):
            continue
        c = sum((Vector(q) for q in o.bound_box), Vector()) / 8
        if (o.matrix_parent_inverse @ o.matrix_basis @ c).z < DEL_PIE:
            pies.append(o)
    pv = bpy.data.objects.new(f"{r.n}_tobillo{k}", None)
    pv.empty_display_size = 0.05
    rod.users_collection[0].objects.link(pv)
    pv.parent, pv.location, pv.rotation_mode = rod, (0, 0, TOBILLO), "XYZ"
    for o in pies:
        inv = Matrix.Translation((0, 0, -TOBILLO)) @ o.matrix_parent_inverse
        o.parent = pv
        o.matrix_parent_inverse = inv
    return pv


def _pies(r, n, cortes):
    """La suela, plana cuando pisa; y nadie hundido en el suelo: al agacharse sube el cuerpo, sentado sube la pierna."""
    if r.root.parent is not None:
        return
    suelo = _suelo(r, n, cortes)
    if np.isnan(suelo).all():
        return
    cache = {"n": n}
    arriba = Vector((0, 0, 1))
    for k in "LR":
        pv = _tobillo(r, k)
        if pv is None:
            return
        giro, peso = [], np.zeros(n)
        for i in range(n):
            m = mundo(pv.parent, cache, i)
            q = m.to_quaternion()
            alza = q @ arriba
            giro.append(q.inverted() @ alza.rotation_difference(arriba) @ q)
            if not np.isnan(suelo[i]):
                alto = ((m @ Vector((0, 0, TOBILLO))).z - suelo[i]) / r.talla
                peso[i] = (1 - _liso(alto, 0.16, 0.34)) * (1 - _liso(alza.angle(arriba), 0.8, 1.2))
        for a, b in _tramos(list(cortes), n):
            peso[a:b] = _gauss(peso[a:b], 1.0)
        estira = np.abs(_lee(bpy.data.objects[f"{r.n}_cadera{k}"], "scale", n)[:, 2] - 1)
        peso *= 1 - _liso(estira, 0.02, 0.15)                       # con las piernas estiradas (194), girar el pie lo deformaría
        e, eu = [], None
        for i in range(n):
            q = Quaternion().slerp(giro[i], float(peso[i]))
            eu = q.to_euler("XYZ") if eu is None else q.to_euler("XYZ", eu)
            e.append(tuple(eu))
        _escribe(pv, "rotation_euler", e, cortes)
    cache = {"n": n}
    hunde = np.zeros((n, 2))
    lejos = np.zeros((n, 2))                                        # de la cadera a la bota, en horizontal
    for j, k in enumerate("LR"):
        piezas = [o for o in (bpy.data.objects.get(f"{r.n}_{q}{k}") for q in ("bota", "suela")) if o is not None]
        cad = bpy.data.objects[f"{r.n}_cadera{k}"]
        for i in range(n):
            if not np.isnan(suelo[i]):
                ms = [mundo(o, cache, i) for o in piezas]
                hunde[i, j] = max(0.0, suelo[i] - 0.012 - min(m.translation.z - Vector(m[2][:3]).length for m in ms))
                lejos[i, j] = (ms[0].translation - mundo(cad, cache, i).translation).xy.length
    # con el cuerpo bajado a mano (sentado, escondido) no se mueve el cuerpo: sube la pierna que se mete en el suelo
    bajado = ~np.isnan(suelo) & (r.pos[:, 2] < np.nan_to_num(suelo) - 0.06)
    for j, k in enumerate("LR"):
        d = np.where(bajado & (lejos[:, j] > 0.2), hunde[:, j] * (1 - _liso(hunde[:, j], 0.2, 0.34)), 0.0)
        if d.max() > 0.02:
            alza = np.arctan2(d, np.maximum(lejos[:, j], 0.2))
            for a, b in _tramos(list(cortes), n):
                alza[a:b] = _gauss(alza[a:b], 1.0)
            cad = bpy.data.objects[f"{r.n}_cadera{k}"]
            h = _lee(cad, "rotation_euler", n)
            h[:, 0] -= alza
            _escribe(cad, "rotation_euler", h, cortes)
    falta = np.where(bajado, 0.0, hunde.max(axis=1))
    if falta.max() > 0.01:
        for a, b in _tramos(list(cortes), n):
            falta[a:b] = np.maximum(falta[a:b], _gauss(falta[a:b], 1.2))
        dl = _lee(r.root, "delta_location", n)
        dl[:, 2] += np.minimum(falta, 0.45)
        _escribe(r.root, "delta_location", dl, cortes)


# ------------------------------------------------------------------ pelo
CEJA_Z = HEAD_C.z + 0.17                                            # altura de la ceja en reposo
NO_PELO = ("_barba", "_bigote", "_perilla", "_ceja", "_patilla")
COLETAS = ("_coleta", "_mono", "_goma", "_melena_nuca")


def _pelo(r, info, fps, n, cortes):
    """El pelo cuelga de un pivote con muelle en el centro de la cabeza; la coleta, de otro más suelto en la goma."""
    hijos = [o for o in r.neck.children if o.type in ("MESH", "CURVE")]
    con_pelo = [o for o in hijos if o.material_slots and o.material_slots[0].material
                and "_pelo" in o.material_slots[0].material.name and not any(t in o.name for t in NO_PELO)]
    if not con_pelo:
        return
    otros = [o for o in hijos if o not in con_pelo]
    # con gorro, sombrero o pañuelo encima, el pelo va sujeto
    sombrero = any(o.type == "MESH" and (o.matrix_parent_inverse @ o.matrix_basis).translation.z > 0.62
                   and max(o.dimensions) > 0.3 for o in otros)
    grupos = {"coleta": [o for o in con_pelo if any(t in o.name for t in COLETAS)]}
    grupos["pelo"] = [] if sombrero else [o for o in con_pelo if o not in grupos["coleta"] and "_casco" not in o.name]
    trs = info["tramos"]
    for g, objs in grupos.items():
        if not objs:
            continue
        if g == "coleta":
            for o in [x for x in otros if "_goma" in x.name]:
                objs.append(o)
            ps = [(o.matrix_parent_inverse @ o.matrix_basis).translation for o in objs]
            alto = max(ps, key=lambda p: p.z)
            q = Vector((0, 0.33, alto.z))
        else:
            q = Vector((0, 0, 0.37 + 0.12))                       # algo por encima del centro de la cabeza
        e = bpy.data.objects.new(f"{r.n}_{g}piv", None)
        bpy.context.scene.collection.objects.link(e)
        e.empty_display_size = 0.05
        e.parent = r.neck
        e.location = q
        inv = Matrix.Translation(-q)
        for o in objs:
            m = o.matrix_parent_inverse.copy()
            o.parent = e
            o.matrix_parent_inverse = inv @ m
        if g == "coleta":
            x = np.stack([-2.6 * info["hx"], -2.2 * info["hy"], -1.3 * info["tarde"]], axis=1)
            rot = muelle(_tope(x, 0.75), fps, 9.5, 0.2, trs)
            rot[:, 0] += 0.05 * np.sin(np.arange(n) / fps * 2 * math.pi * 0.8)
        else:
            x = np.stack([0.42 * info["hx"], 0.42 * info["hy"], 0.5 * info["tarde"]], axis=1)
            rot = muelle(_tope(x, 0.12), fps, 17, 0.2, trs)
        e.rotation_mode = "XYZ"
        _escribe(e, "rotation_euler", rot, cortes)
        b = np.clip(muelle(1.25 * info["sq"], fps, 23, 0.18, trs), -0.2, 0.24)
        _escribe(e, "scale", np.stack([1 / np.sqrt(1 + 0.6 * b), 1 / np.sqrt(1 + 0.6 * b), 1 + b], axis=1), cortes)


# ------------------------------------------------------------------ caras
def _de_golpe(o, path, idx, n, cortes, fps, dur=0.13, hueco=0.3):
    """Con claves separadas, la cara se deformaba despacio de una a otra. Aquí aguanta y cambia en `dur` segundos.
    Devuelve los valores por fotograma o None si no hay curva."""
    fc = _curva(o, path, idx)
    if fc is None or not len(fc.keyframe_points):
        return None
    ks = sorted((k.co.x, k.co.y) for k in fc.keyframe_points)
    v = np.array([fc.evaluate(f) for f in range(1, n + 1)])
    d = dur * fps
    for (xa, ya), (xb, yb) in zip(ks, ks[1:]):
        if xb - xa < hueco * fps or abs(yb - ya) < 1e-5:
            continue
        for i in range(max(0, int(math.ceil(xa)) - 1), min(n, int(xb))):
            u = (i + 1 - (xb - d)) / d
            v[i] = ya if u <= 0 else ya + (yb - ya) * (3 * min(u, 1) ** 2 - 2 * min(u, 1) ** 3)
    return v


def _cara(r, info, fps, n, cortes, semilla, parpadeos=True):
    trs = info["tramos"]
    rng = random.Random(semilla * 7 + 3)
    t = np.arange(n) / fps
    # boca: cambia rápido, se pasa un poco y no se queda congelada mientras está abierta
    vivo = 1 + 0.10 * np.sin(2 * math.pi * 4.3 * t + rng.uniform(0, 6)) * (0.6 + 0.4 * np.sin(2 * math.pi * 0.9 * t + 1))
    for o in r.boca:
        sk = o.data.shape_keys
        for kb in sk.key_blocks[1:]:
            path = f'key_blocks["{kb.name}"].value'
            v = _de_golpe(sk, path, 0, n, cortes, fps)
            if v is None:
                continue
            kb.slider_min, kb.slider_max = -0.2, 1.3
            v = muelle(v, fps, 38, 0.5, trs)
            if kb.name in ("feliz", "grito", "enfadado", "sorpresa"):
                v = v * vivo
            _vuelca(_curva(sk, path, 0), np.clip(v, -0.12, 1.22), cortes)
    # cejas
    sube = np.zeros(n)
    for o in r.cejas:
        for path, w, z in (("location", 30, 0.42), ("rotation_euler", 28, 0.45)):
            for idx in range(3):
                v = _de_golpe(o, path, idx, n, cortes, fps)
                if v is None or np.ptp(v) < 1e-6:
                    continue
                v = muelle(v, fps, w, z, trs)
                if path == "location" and idx == 2:
                    sube = v - v.min()
                    alto = v - CEJA_Z
                    if abs(np.median(alto)) < 0.12:                 # sin meterse en el pelo por mucho que se asombre
                        v = CEJA_Z + np.where(alto > 0, 0.036 * np.tanh(alto / 0.036), alto)
                _vuelca(_curva(o, path, idx), v, cortes)
    # sustos: las cejas suben de golpe (los usa fx.asombro)
    dsube = _deriva(sube, fps, trs)
    info["sustos"] = []
    for i in range(2, n - 6):
        if dsube[i] > 0.35 and sube[min(n - 1, i + 3)] > 0.035 and not any(abs(i - q) < fps for q in info["sustos"]):
            info["sustos"].append(i + 1)
    # ojos que se abren con la sorpresa
    if sube.max() > 0.02:
        pop = 1 + np.clip(dsube * 0.10, -0.05, 0.16)
        pop = muelle(pop, fps, 24, 0.35, trs)
        for o in r.ojos:
            _escribe(o, "scale", _lee(o, "scale", n) * pop[:, None], cortes)
    # párpados
    abierto = {}
    for o in r.lids + r.lidsi:
        for idx in range(3):
            v = _de_golpe(o, "rotation_euler", idx, n, cortes, fps, dur=0.1)
            if v is None:
                continue
            abierto[(o, idx)] = v
    if parpadeos and r.lids[0] is not None:
        base = abierto.get((r.lids[0], 0))
        base = np.full(n, r.lids[0].rotation_euler[0]) if base is None else base
        hechos = [i for i in range(n) if base[i] > math.radians(35)]
        env = np.zeros(n)
        f = rng.uniform(0.5, 2.6)
        while f < n / fps - 0.2:
            i = int(f * fps)
            if not any(abs(i - h) < 0.7 * fps for h in hechos) and base[min(i, n - 1)] < math.radians(-8):
                for q, a in enumerate((0.55, 1.0, 1.0, 0.6, 0.2)):
                    if i + q < n:
                        env[i + q] = max(env[i + q], a)
            f += rng.uniform(1.8, 3.8)
        for o in r.lids:
            v = abierto.get((o, 0))
            v = np.full(n, o.rotation_euler[0]) if v is None else v
            abierto[(o, 0)] = v + (math.radians(92) - v) * env
    for (o, idx), v in abierto.items():
        _vuelca(_curva(o, "rotation_euler", idx) or _crea_curva(o, "rotation_euler", idx), v, cortes)
    detalle.parpados(r.lidsi, n, cortes, _lee, _escribe)
    for o, q in zip(r.lids, r.mira):                                  # al cerrar el ojo, la pupila (que sobresale) se mete detrás del párpado
        v = abierto.get((o, 0))
        if q is None or v is None:
            continue
        c = np.clip((np.degrees(v) - 22.0) / 34.0, 0, 1)
        if c.max() > 0:
            _escribe(q, "delta_location", np.stack([np.zeros(n), 0.24 * c * c * (3 - 2 * c), np.zeros(n)], axis=1), cortes)
    # mirada: los ojos llegan antes que la cabeza, y de vez en cuando dan un saltito
    giro = r.r_neck[:, 2] + r.r_torso[:, 2]
    ad = 3
    adel = np.zeros(n)
    for a, b in trs:
        adel[a:b] = np.concatenate([giro[a + ad:b], np.full(min(ad, b - a), giro[b - 1])])[:b - a] - giro[a:b]
    adel = _tope(0.9 * adel, 0.3)
    sac = np.zeros((n, 2))
    f, cur = 0.0, (0.0, 0.0)
    while f < n / fps:
        i, dur = int(f * fps), rng.uniform(0.35, 1.0)
        sac[i:int((f + dur) * fps) + 1] = cur
        cur = (rng.uniform(-0.05, 0.05), rng.uniform(-0.035, 0.035))
        f += dur
    sac = _gauss(sac, 0.6)
    for o in r.mira:
        if o is None:
            continue
        o.rotation_mode = "XYZ"
        v = _lee(o, "rotation_euler", n)
        for idx in range(3):
            g = _de_golpe(o, "rotation_euler", idx, n, cortes, fps, dur=0.09)
            if g is not None:
                v[:, idx] = g
        v[:, 2] += adel + sac[:, 0]
        v[:, 0] += sac[:, 1]
        _escribe(o, "rotation_euler", v, cortes)


# ------------------------------------------------------------------ clones
def _desfase_clones(nombres, n, cortes):
    """Personajes con la misma coreografía (once Messis saltando a la vez): cada uno sale unos fotogramas después."""
    firmas = {}
    for nm in nombres:
        o = bpy.data.objects.get(nm + "_hombroL")
        fc = _curva(o, "rotation_euler", 0) if o else None
        if fc is None or len(fc.keyframe_points) < 2:
            continue
        firma = tuple(round(fc.evaluate(1 + i * (n - 1) / 11), 2) for i in range(12))
        if max(firma) - min(firma) > 0.15:
            firmas.setdefault(firma, []).append(nm)
    out = {}
    for grupo in firmas.values():
        if len(grupo) < 3:
            continue
        def cerca(nm):
            return bpy.data.objects[nm].matrix_world.translation.y
        orden = sorted(grupo, key=cerca, reverse=True)            # el de delante no se retrasa: lleva el balón y el ritmo
        for j, nm in enumerate(orden[1:], start=1):
            out[nm] = (j * 2) % 5 + (1 if j % 3 == 0 else 0)
    for nm, d in out.items():
        if not d:
            continue
        r = bpy.data.objects[nm]
        ids = [r, *r.children_recursive]
        ids += [o.data.shape_keys for o in ids if o.type == "MESH" and o.data.shape_keys]
        for o in ids:
            for fc in all_fcurves(o):
                v = np.array([fc.evaluate(f) for f in range(1, n + 1)])
                w = v.copy()
                for a, b in _tramos(cortes, n):
                    for i in range(a, b):
                        w[i] = v[max(a, i - d)]
                _vuelca(fc, w, cortes)
    return out


# ------------------------------------------------------------------ todo junto
def animar(sc, fps, n):
    """Aplica la vida a todos los personajes. Devuelve los golpes detectados: [dict(f, fuerza, tipo, quien, pos)]."""
    cortes = cortes_de(sc)
    bpy.context.view_layer.update()
    nombres = personajes()
    clones = _desfase_clones(nombres, n, cortes)
    rigs = [Rig(nm, n) for nm in nombres]
    ocup = _manos_ocupadas(rigs, n) if len(rigs) <= 14 else {}
    eventos, infos = [], {}
    for j, r in enumerate(rigs):
        info = _cuerpo(r, fps, n, cortes, 101 + 17 * j, ocup)
        _pies(r, n, cortes)
        _pelo(r, info, fps, n, cortes)
        _cara(r, info, fps, n, cortes, 11 + 5 * j)
        infos[r.n] = info
    from . import toques                                            # la bota, al balón
    tq = toques.corrige(rigs, n, fps, cortes)
    for r in rigs:
        for i, fz, tipo in infos[r.n]["golpes"]:
            eventos.append(dict(f=i + 1, fuerza=round(float(fz), 2), tipo=tipo, quien=r.n,
                                pos=[round(float(v), 3) for v in r.pos[i]], pie=round(float(r.arriba[i]), 2)))
    eventos.sort(key=lambda e: e["f"])
    print("vida:", len(rigs), "personajes; clones con desfase:", len(clones), "; golpes:",
          [(e["f"], e["tipo"], e["fuerza"], e["quien"]) for e in eventos][:12], flush=True)
    return dict(golpes=eventos, infos=infos, rigs={r.n: r for r in rigs}, toques=tq)
