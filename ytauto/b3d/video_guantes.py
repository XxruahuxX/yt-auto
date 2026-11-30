"""«¿Por qué los PORTEROS escupen en los guantes?» Con Courtois en caricatura.
Uso: python -m ytauto.b3d.video_guantes SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo as _rotulo
from .core import apoyar_pies, cube, key, mat, sphere, srgb
from .escenario import GH, GW, GY, balon, estadio
from .famosos import FAMOSOS
from .pulido import finalizar
from .video_droide import carrera
from .video_penalti import FPS, F, bola, camera, chute, jarras, vida

KY = GY + 0.45
ESC = 2.0 / 1.8                       # Courtois mide 2 m: el muñeco base, 1,80


def rotulo(*a, **kw):
    """Rótulo mirando a +Y (la cámara está en el lado del campo)."""
    t = _rotulo(*a, **kw)
    t.rotation_euler = (math.radians(90), 0, math.pi)
    return t


def crack(k):
    return FAMOSOS[k]()


def guardia(p, f, x=0.0):
    p.place((x, KY, 0), math.pi, f)
    p.pose(f, knees=(0.35, 0.35), hips=(-0.15, -0.15), shoulders=((0, 0.9), (0, -0.9)), elbows=(-0.3, -0.3),
           lean=0.25, pelvis_z=-0.08)


def manos_boca(p, f):
    p.pose(f, shoulders=((-1.75, 0.25), (-1.75, -0.25)), elbows=(-1.75, -1.75), lean=0.05)


def frotar(p, f0, f1):
    for i, f in enumerate(range(f0, f1, 3)):
        s = 0.12 if i % 2 else -0.12
        p.pose(f, shoulders=((-1.25 + s, 0.3), (-1.25 - s, -0.3)), elbows=(-1.25, -1.25), lean=0.08)


def gotas(f0, a, b, n=10, seed=1, col=(200, 230, 255), nombre="gota"):
    """Gotitas que van de a a b en ~6 fotogramas (saliva o agua)."""
    rng = random.Random(seed)
    m = mat(nombre + "_m", srgb(*col), 0.05, emit=1.5)
    a, b = Vector(a), Vector(b)
    for i in range(n):
        o = sphere(f"{nombre}{i}", tuple(a), (0.012,) * 3, m, seg=12, rings=6)
        d0 = f0 + rng.randint(0, 3)
        jit = Vector((rng.uniform(-0.05, 0.05), rng.uniform(-0.03, 0.03), rng.uniform(-0.04, 0.04)))
        key(o, 1, scale=(0, 0, 0), location=a)
        key(o, d0, scale=(0, 0, 0), location=a)
        key(o, d0 + 1, scale=(0.012,) * 3, location=a)
        key(o, d0 + 6, scale=(0.012,) * 3, location=b + jit)
        key(o, d0 + 8, scale=(0, 0, 0), location=b + jit)


def botella(loc):
    m = mat("botella_m", srgb(60, 160, 255), 0.1)
    return cube("botella", loc, (0.04, 0.04, 0.12), m, bevel=0.02)


def tiro(ball, f0, a, b, t, arco=0.25):
    a, b = Vector(a), Vector(b)
    n = max(2, int(t * FPS))
    for i in range(n + 1):
        u = i / n
        q = a.lerp(b, u)
        q.z += arco * 4 * u * (1 - u)
        bola(ball, f0 + i, tuple(q), (-u * 25, 0, 0))
    return f0 + n


def blocar(p, f):
    """Brazos al frente, manos juntas a la altura del pecho."""
    p.pose(f, knees=(0.25, 0.25), shoulders=((-1.35, -0.15), (-1.35, 0.15)), elbows=(-0.5, -0.5), lean=0.15)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    co = crack("courtois")
    guardia(co, 1)
    co.expresion(1, "enfadado")
    fb = F(0.5)
    manos_boca(co, fb)
    co.expresion(fb, "picaro")
    fe = F(0.85)
    gotas(fe, (0.0, KY + 0.18, 1.86), (0.0, KY + 0.32, 1.6), n=12, seed=2)
    co.expresion(fe, "grito")
    co.expresion(fe + 6, "enfadado")
    frotar(co, fe + 8, F(dur) - 6)
    guardia(co, F(dur))
    vida(co, dur, 800)
    camera(sc, "c1", 0, dur, (0.25, KY + 2.4, 1.85), (0.2, KY + 2.0, 1.85), (0.0, KY, 1.75), lens=32)


def s_asco(sc, dur):
    co, sa = crack("courtois"), crack("salah")
    guardia(co, 1, x=-0.35)
    co.expresion(1, "picaro")
    manos_boca(co, F(0.2))
    gotas(F(0.45), (-0.35, KY + 0.18, 1.86), (-0.35, KY + 0.32, 1.6), n=10, seed=3)
    frotar(co, F(0.7), F(dur))
    sa.place((0.55, KY + 1.3, 0), math.radians(200), 1)     # mira al portero (de cara a cámara en diagonal)
    sa.reposo(1)
    sa.expresion(1, "neutral")
    sa.expresion(F(0.6), "triste")
    sa.place((0.75, KY + 1.65, 0), math.radians(200), F(1.1))   # da un paso atrás
    sa.pose(F(1.1), shoulders=((-0.9, 0.3), (-0.9, -0.3)), elbows=(-1.7, -1.7), lean=-0.15)
    sa.cabeza(F(1.1), 0.3, 0.1, 0.15)
    vida(co, dur, 810)
    vida(sa, dur, 811)
    camera(sc, "c1", 0, dur, (0.9, KY + 4.2, 1.6), (0.7, KY + 3.7, 1.6), (0.1, KY + 0.6, 1.5), lens=28)


def _parada(sc, dur, pega, seed):
    co, sa = crack("courtois"), crack("salah")
    ball = balon((0, 0, 0.11))
    bola(ball, 1, (0, 0, 0.11), (0, 0, 0))
    guardia(co, 1)
    co.expresion(1, "enfadado")
    sa.place((0.7, 2.8, 0), math.radians(-10), 1)
    sa.reposo(1)
    sa.expresion(1, "enfadado")
    tk = 0.75
    fk = F(tk)
    carrera(sa, F(0.05), fk - 4, (0.7, 2.8, 0), pasos=2.4)
    chute(sa, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    sa.reposo(fk + 14)
    manos = (0.0, KY + 0.55, 1.25 * ESC / 1.11)
    llega = tiro(ball, fk, (0, 0, 0.11), manos, 0.45, arco=0.2)
    blocar(co, llega - 4)
    if pega:
        bola(ball, llega + 4, (0.0, KY + 0.35, 1.18))
        bola(ball, F(dur), (0.0, KY + 0.33, 1.2))
        co.pose(llega + 6, shoulders=((-1.0, -0.2), (-1.0, 0.2)), elbows=(-1.6, -1.6), lean=0.1)
        co.expresion(llega + 4, "feliz")
        sa.expresion(llega + 6, "triste")
    else:
        # se le escurre: rebota hacia arriba, le pasa por encima y entra
        tiro(ball, llega, manos, (0.1, KY + 0.1, 2.2), 0.2, arco=0.1)
        tiro(ball, llega + int(0.2 * FPS), (0.1, KY + 0.1, 2.2), (0.15, GY - 1.2, 0.3), 0.45, arco=0.5)
        co.expresion(llega + 2, "sorpresa")
        co.cabeza(llega + 8, 0, 0.6, 0)
        co.mirar(llega + 8, 0, 0.4)
        sa.expresion(llega + 14, "feliz")
    vida(co, dur, seed, skip=((0, dur),))
    vida(sa, dur, seed + 1)
    tc = tk + 0.25
    camera(sc, "c1", 0, tc, (1.4, 5.6, 1.9), (1.2, 4.8, 1.8), (0.0, GY + 2.0, 1.1), lens=26)
    camera(sc, "c2", tc, dur, (1.3, KY + 2.6, 1.5), (1.1, KY + 2.3, 1.55), (0.0, KY + 0.3, 1.4), lens=30)


def s_seco(sc, dur):
    rotulo("txt_seco", "SECOS", (0.0, KY + 0.2, 2.42), F(0.2), size=0.4, col=(255, 210, 0))
    _parada(sc, dur, False, 820)


def s_humedo(sc, dur):
    rotulo("txt_hum", "MOJADOS", (0.0, KY + 0.2, 2.42), F(0.2), size=0.36, col=(80, 200, 255))
    _parada(sc, dur, True, 830)


def s_cierre(sc, dur):
    co, sa = crack("courtois"), crack("salah")
    guardia(co, 1)
    co.place((0, KY, 0), math.pi, 1)
    co.reposo(1)
    co.expresion(1, "neutral")
    rotulo("txt_latex", "LÁTEX", (-0.45, KY + 0.3, 2.2), F(0.3), size=0.3, col=(255, 210, 0))
    # coge la botella y se moja los guantes con agua
    b = botella((0.3, KY + 0.35, 1.0))
    f1 = F(dur * 0.4)
    co.pose(f1, shoulders=((-1.2, 0.2), (-1.6, -0.1)), elbows=(-1.0, -1.3), lean=0.05)
    key(b, 1, location=Vector((0.3, KY + 0.35, 1.0)), rotation_euler=(0, 0, 0))
    key(b, f1 - 4, location=Vector((0.3, KY + 0.35, 1.0)), rotation_euler=(0, 0, 0))
    key(b, f1, location=Vector((0.2, KY + 0.4, 1.45)), rotation_euler=(0, math.radians(110), 0))
    gotas(f1 + 2, (0.12, KY + 0.4, 1.4), (-0.05, KY + 0.42, 1.15), n=14, seed=5, col=(90, 180, 255), nombre="agua")
    gotas(f1 + 8, (0.12, KY + 0.4, 1.4), (-0.05, KY + 0.42, 1.15), n=14, seed=6, col=(90, 180, 255), nombre="agua2")
    key(b, F(dur * 0.62), location=Vector((0.2, KY + 0.4, 1.45)), rotation_euler=(0, math.radians(110), 0))
    key(b, F(dur * 0.66), location=Vector((0.6, KY + 0.6, 0.11)), rotation_euler=(0, math.radians(90), 0.4))
    frotar(co, F(dur * 0.62), F(dur * 0.8))
    # «Con agua. No con babas»: pulgar arriba y Salah se limpia la cara al fondo
    co.pose(F(dur * 0.84), shoulders=((0.05, 0.12), (-1.3, -0.3)), elbows=(-0.2, -1.4))
    co.expresion(F(dur * 0.84), "picaro")
    sa.place((1.05, KY + 1.0, 0), math.pi + 0.5, 1)
    sa.reposo(1)
    sa.expresion(1, "triste")
    for i, f in enumerate(range(F(dur * 0.7), F(dur), 6)):
        sa.pose(f, shoulders=((0.05, 0.12), (-1.7, -0.2 - 0.25 * (i % 2))), elbows=(-0.2, -1.9))
    vida(co, dur, 840)
    vida(sa, dur, 841)
    camera(sc, "c1", 0, dur, (0.55, KY + 3.0, 1.6), (0.45, KY + 2.6, 1.6), (0.25, KY + 0.6, 1.55), lens=28)


ESCENAS = {"gancho": s_gancho, "asco": s_asco, "seco": s_seco, "humedo": s_humedo, "cierre": s_cierre}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    estadio(tmpdir=out)
    finalizar(sc, FPS, F(dur), rw, rh, 12)
    d = f"{out}/x_3d_{name}"
    if only:
        for fr in only:
            sc.frame_set(fr)
            sc.render.filepath = f"{d}/s_{fr:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = d + "/f_"
        sc.render.use_overwrite = False         # reanudable: salta los fotogramas ya hechos
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
