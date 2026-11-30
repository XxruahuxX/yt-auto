"""Física para el kit 3D: balón simulado (gravedad, rozamiento del aire, botes, rodadura sin deslizar,
efecto Magnus y aplastamiento al botar), conducción de balón sincronizada con la carrera, caída de un
jugador tras una entrada (barra que vuelca + impacto + deslizamiento) y contacto de todo el cuerpo con
el suelo.

Todo se calcula en Python y se hornea en keyframes (uno por fotograma, interpolación lineal), así que el
render no depende de la simulación de Blender y el resultado es determinista.
"""
from __future__ import annotations

import collections
import math

import bpy
from mathutils import Quaternion, Vector

from .core import key

G = 9.81
UP = Vector((0, 0, 1))


# ------------------------------------------------------------------ balón
class Balon:
    """Balón físico.

    b = Balon(obj, fps=24)
    b.patada(f, (vx, vy, vz), spin=(wx, wy, wz))      # o vel=callable(pos, f) -> Vector
    b.sujetar(f0, f1, fn)                              # fn(f) -> posición (en la mano, en el pie...)
    b.simular(f0, f1)                                  # hornea keyframes

    Constantes de un balón de talla 5 (0,43 kg, r=0,11 m): arrastre ≈ 0,5·ρ·Cd·A/m ≈ 0,013 1/m,
    restitución sobre césped ≈ 0,6, rodadura sobre césped ≈ 0,5-0,7 m/s² de frenada.
    """

    def __init__(self, obj, fps=24, r=0.11, e=0.62, drag=0.013, rodadura=0.6, friccion_bote=0.22,
                 magnus=0.004, suelo=0.0, squash=True):
        self.o, self.fps, self.r = obj, fps, r
        self.e, self.drag, self.rod, self.fb, self.mag, self.suelo = e, drag, rodadura, friccion_bote, magnus, suelo
        self.ev: dict[int, list] = collections.defaultdict(list)
        self.holds: list[tuple[int, int, object]] = []
        self.botes: list[tuple[int, float]] = []
        self.squash = squash
        # el balón gira dentro de un vacío que lleva posición y aplastamiento (si no, la escala giraría con él)
        self.base = None

    def patada(self, f, vel, spin=(0.0, 0.0, 0.0)):
        self.ev[int(f)].append((vel, Vector(spin)))
        return self

    def sujetar(self, f0, f1, fn):
        self.holds.append((int(f0), int(f1), fn))
        return self

    def _held(self, f):
        for a, b, fn in self.holds:
            if a <= f <= b:
                return fn
        return None

    def _rig(self):
        if self.base is not None:
            return
        o = self.o
        bpy.ops.object.empty_add(location=o.location)
        e = bpy.context.active_object
        e.name = o.name + "_fis"
        e.empty_display_size = 0.15
        mw = o.matrix_world.copy()
        o.parent = e
        o.matrix_parent_inverse.identity()
        o.location = (0, 0, 0)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = mw.to_quaternion()
        self.base = e
        e["fisica"] = o["fisica"] = True

    def simular(self, f0, f1, pos=None, vel=(0, 0, 0)):
        self._rig()
        o, e, r, fps = self.o, self.base, self.r, self.fps
        p = Vector(pos) if pos is not None else Vector(e.location)
        v = Vector(vel)
        w = Vector((0, 0, 0))
        q = o.rotation_quaternion.copy()
        sub = 10
        dt = 1.0 / (fps * sub)
        prev_hold = None
        imp = {}
        for f in range(int(f0), int(f1) + 1):
            fn = self._held(f)
            if fn is not None:
                np_ = Vector(fn(f))
                v = (np_ - p) * fps if prev_hold is not None else Vector((0, 0, 0))
                p = np_
                prev_hold = f
            else:
                if prev_hold is not None:           # al soltar conserva la velocidad que llevaba la mano
                    prev_hold = None
                for vv, spin in self.ev.get(f, []):
                    v = Vector(vv(p.copy(), f)) if callable(vv) else Vector(vv)
                    if spin.length:
                        w = spin.copy()
                for _ in range(sub):
                    on_ground = p.z <= self.suelo + r + 1e-4 and abs(v.z) < 0.35
                    if on_ground:
                        p.z = self.suelo + r
                        v.z = 0.0
                        vt = Vector((v.x, v.y, 0))
                        sp = vt.length
                        if sp > 1e-4:
                            dec = min(sp, (self.rod + 0.02 * sp * sp) * dt)   # rodadura + algo de aire
                            vt -= vt.normalized() * dec
                        v = vt
                        w_roll = UP.cross(v) / r
                        w = w.lerp(w_roll, min(1.0, 25 * dt))           # se agarra al césped enseguida
                    else:
                        sp = v.length
                        a = Vector((0, 0, -G)) - self.drag * sp * v + self.mag * w.cross(v)
                        v += a * dt
                        w *= math.exp(-0.15 * dt)
                    p += v * dt
                    if p.z < self.suelo + r:            # bote
                        p.z = self.suelo + r
                        if v.z < -0.35:
                            vn = -v.z
                            imp[f] = max(imp.get(f, 0.0), vn)
                            v.z = vn * self.e
                            vt = Vector((v.x, v.y, 0))
                            # el rozamiento en el bote frena la velocidad tangencial y la acopla al giro
                            slip = vt + w.cross(Vector((0, 0, -r)))      # velocidad del punto de contacto
                            vt -= slip * self.fb
                            v.x, v.y = vt.x, vt.y
                            w = w.lerp(UP.cross(vt) / r, 0.5)
                        else:
                            v.z = 0.0
                    # integra la rotación
                    ang = w.length * dt
                    if ang > 1e-7:
                        q = Quaternion(w.normalized(), ang) @ q
            e.location = p
            e.keyframe_insert("location", frame=f)
            o.rotation_quaternion = q
            o.keyframe_insert("rotation_quaternion", frame=f)
        self.botes = sorted(imp.items())
        if self.squash:
            self._squash(f0, f1, imp)
        _lineal(e)
        _lineal(o)
        return self

    def _squash(self, f0, f1, imp):
        e = self.base
        e.keyframe_insert("scale", frame=f0)
        for f, vn in imp.items():
            k = min(0.22, 0.035 * vn)              # aplasta más cuanto más fuerte bota
            if k < 0.03:
                continue
            e.scale = (1 + k * 0.6, 1 + k * 0.6, 1 - k)
            e.keyframe_insert("scale", frame=f)
            e.location.z -= self.r * k
            e.keyframe_insert("location", index=2, frame=f)
            e.scale = (1 - k * 0.25, 1 - k * 0.25, 1 + k * 0.4)     # estira al salir
            e.keyframe_insert("scale", frame=f + 1)
            e.scale = (1, 1, 1)
            e.keyframe_insert("scale", frame=f + 3)


def _lineal(o):
    from .core import all_fcurves
    for fc in all_fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def tiro_a(p0, p1, t, drag=0.013):
    """Velocidad inicial para ir de p0 a p1 en t segundos (balística con corrección aproximada de arrastre)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    v = Vector((d.x / t, d.y / t, (d.z + 0.5 * G * t * t) / t))
    k = 1 + 0.5 * drag * v.length * t          # el aire frena: hay que chutar algo más fuerte
    v.x *= k
    v.y *= k
    return v


def toques_zancada(p, f0, f1, pie="R"):
    """Fotogramas en que el pie (R o L) va más adelantado en el ciclo de carrera de `p` (tras p.correr)."""
    off = math.pi / 2 if pie == "R" else 3 * math.pi / 2
    fs = getattr(p, "_fases", {})
    out = []
    for f in range(int(f0) + 1, int(f1) + 1):
        if f in fs and f - 1 in fs and math.floor((fs[f] - off) / (2 * math.pi)) > math.floor((fs[f - 1] - off) / (2 * math.pi)):
            out.append(f)
    return out


def conducir(bal: Balon, toques, f_fin, pie_fn, adelanto=0.42, salto=0.55, fps=24):
    """Conducción de balón: en cada fotograma de `toques` el jugador le da un toque y el balón rueda (y frena
    por el césped) hasta quedar `adelanto` m por delante del pie en el siguiente toque.
    pie_fn(f) -> (posición del jugador, dirección de avance). Usa toques_zancada() para sincronizarlo con
    la carrera."""
    toques = sorted(toques)
    for i, ft in enumerate(toques):
        fn = toques[i + 1] if i + 1 < len(toques) else int(f_fin)

        def vel(pos, _f, fn=fn, ft=ft):
            pj, dv = pie_fn(fn)
            tgt = Vector(pj) + Vector(dv).normalized() * adelanto
            dd = Vector((tgt.x - pos.x, tgt.y - pos.y, 0))
            T = max(1, fn - ft) / fps
            v0 = dd.length / T + 0.5 * bal.rod * T          # llega justo, contando la frenada de la rodadura
            out = dd.normalized() * v0 if dd.length > 1e-4 else Vector((0, 0, 0))
            out.z = salto
            return out
        bal.patada(ft, vel)
    return toques


# ------------------------------------------------------------------ caída tras una entrada
def caida(p, f0, pos, yaw, v_avance, fps=24, altura=2.15, vz0=1.6, w0=3.2, mu=0.55, rebote=0.22,
          lado=0.0, frames=None):
    """El jugador `p` (Personaje) sale despedido hacia delante al recibir una entrada en f0.

    Se modela como una barra de longitud `altura` que pivota sobre los pies: θ'' = 3g/(2L)·sin θ (vuelco),
    con impulso inicial w0 (rad/s) porque le barren los pies. La raíz avanza con la inercia de la carrera,
    se levanta vz0 y cae por gravedad; al tocar el suelo con el cuerpo rebota un poco (rebote) y desliza
    con rozamiento mu hasta parar. Hornea location y rotation_euler de la raíz (yaw fijo, pitch = θ).
    Devuelve el fotograma en que queda quieto."""
    root = p.root
    root.rotation_mode = "XYZ"
    L = altura
    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))     # el personaje mira a -Y con yaw 0
    x = Vector(pos)
    vh = v_avance
    vz = vz0
    th, w = 0.08, w0
    sub = 10
    dt = 1.0 / (fps * sub)
    landed_body = False
    quieto = None
    n = frames or int(2.5 * fps)
    for i in range(n + 1):
        f = int(f0) + i
        for _ in range(sub):
            # vuelco
            if not landed_body:
                alpha = 3 * G / (2 * L) * math.sin(th)
                w += alpha * dt
                th += w * dt
                if th >= math.radians(86):
                    th = math.radians(86)
                    p._impacto = f
                    w = -abs(w) * rebote            # golpe contra el césped: rebota un poco
                    vz = max(vz, 0.0) + abs(vh) * 0.06
                    landed_body = True
            else:
                # amortiguado hacia tumbado (≈86°): muelle crítico
                k, c = 160.0, 2 * math.sqrt(160.0) * 0.55
                acc = -k * (th - math.radians(86)) - c * w
                w += acc * dt
                th += w * dt
            # traslación de la raíz (los pies)
            if x.z > 0 or vz > 0:
                vz -= G * dt
                x.z += vz * dt
                if x.z < 0:
                    x.z, vz = 0.0, 0.0
            dec = mu * G if (landed_body or x.z <= 0.0) else 0.0
            vh = max(0.0, vh - dec * dt)
            x += fwd * vh * dt
        root.location = x
        root.rotation_euler = (th, lado * math.sin(th) * 0.3, yaw)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        if quieto is None and landed_body and vh < 0.02 and abs(w) < 0.05 and x.z <= 0:
            quieto = f
            break
    return quieto or int(f0) + n


def frenada(p, f0, pos, yaw, v0, mu=0.9, fps=24, pitch=0.0, pitch_frames=4):
    """Desliza la raíz desde pos con velocidad v0 (m/s) hasta pararse por rozamiento (entrada en plancha).
    pitch: inclinación final de todo el cuerpo hacia atrás (rad, negativo = tumbado hacia atrás).
    Devuelve (fotograma final, posición final)."""
    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
    x, v = Vector(pos), v0
    f = int(f0)
    p.root.rotation_mode = "XYZ"

    def ang(f):
        u = min(1.0, (f - f0) / max(1, pitch_frames))
        return pitch * u * u * (3 - 2 * u)
    while v > 0.01:
        p.place(tuple(x), yaw, f)
        key(p.root, f, rotation_euler=(ang(f), 0, yaw))
        dt = 1.0 / fps
        dec = mu * G * dt
        dx = v * dt - 0.5 * min(dec, v) * dt
        v = max(0.0, v - dec)
        x += fwd * dx
        f += 1
    p.place(tuple(x), yaw, f)
    key(p.root, f, rotation_euler=(ang(f), 0, yaw))
    return f, x


# ------------------------------------------------------------------ contacto del cuerpo con el suelo
def apoyar_cuerpo(sc, personajes, f0, f1, suelo=0.0, tol=0.003, paso=1):
    """Como apoyar_pies pero con TODO el cuerpo (tumbado, sentado, de rodillas...): mide el punto más bajo de
    las mallas de cada personaje y sube la raíz si atraviesa el suelo. Devuelve el hundimiento máximo."""
    grupos = {}
    for p in personajes:
        obs = [o for o in bpy.data.objects if o.type == "MESH" and _raiz(o) is p.root]
        grupos[p.root] = [(o, [Vector(v.co) for v in list(o.data.vertices)[:: max(1, len(o.data.vertices) // 120)]])
                          for o in obs]
    plan, peor = [], 0.0
    for f in range(int(f0), int(f1) + 1, paso):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for r, obs in grupos.items():
            mz = 1e9
            for o, vs in obs:
                mw = o.evaluated_get(dg).matrix_world
                for v in vs:
                    z = (mw @ v).z
                    if z < mz:
                        mz = z
            d = suelo - mz if mz < suelo - tol else 0.0
            peor = max(peor, d)
            plan.append((r, f, r.evaluated_get(dg).matrix_world.translation.z, d))
    tocadas = {r for r, f, z, d in plan if d > 0}
    for r in tocadas:
        fil = [(f, z, d) for rr, f, z, d in plan if rr is r]
        ds = [d for f, z, d in fil]
        ds = suavizar_elevacion(ds)
        for (f, z, _), d in zip(fil, ds):
            r.location.z = z + d
            r.keyframe_insert("location", index=2, frame=f)
    sc.frame_set(int(f0))
    return peor


def suavizar_elevacion(ds, ventana=3, sigma=1.6):
    """Corrección de altura sin tirones: envolvente máxima + suavizado gaussiano, nunca por debajo de lo
    necesario (así no se hunde) pero sin escalones de un fotograma a otro."""
    n = len(ds)
    env = [max(ds[max(0, i - ventana):i + ventana + 1]) for i in range(n)]
    k = [math.exp(-0.5 * (j / sigma) ** 2) for j in range(-4, 5)]
    out = []
    for i in range(n):
        acc = w = 0.0
        for j, kk in zip(range(-4, 5), k):
            if 0 <= i + j < n:
                acc += env[i + j] * kk
                w += kk
        out.append(max(ds[i], acc / w))
    return out


def _raiz(o):
    while o.parent:
        o = o.parent
    return o
