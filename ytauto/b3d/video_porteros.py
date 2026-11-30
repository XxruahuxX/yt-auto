"""«¿Y si SEIS PORTEROS defendieran la misma portería?» Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.video_porteros SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo as _rotulo
from .core import all_fcurves, apoyar_pies, key
from .escenario import GH, GW, GY, balon, estadio
from .famosos import FAMOSOS
from .pulido import finalizar
from .video_droide import carrera, chispas
from .video_penalti import FPS, F, bola, camera, celebrar, chute, jarras, vida

LEJOS = (40, 60, 0)
RY = GY + 5.5                                      # Ronaldinho en el gancho
LY = GY + 0.45                                     # línea de los porteros
ORDEN = ("unai", "alisson", "casillas", "buffon", "neuer", "courtois")   # de -x a +x
XS = {k: -3.05 + 1.22 * i for i, k in enumerate(ORDEN)}                # 7,32 m / 6 = 1,22 m cada uno


def rotulo(*a, **kw):
    """Rótulo mirando a +Y (aquí la cámara está en el lado del campo)."""
    t = _rotulo(*a, **kw)
    t.rotation_euler = (math.radians(90), 0, math.pi)
    return t


def crack(k):
    return FAMOSOS[k]()


def guardia(p, f, x, y=LY):
    """Posición de espera del portero: rodillas flexionadas y brazos abiertos."""
    p.place((x, y, 0), math.pi, f)
    p.pose(f, knees=(0.35, 0.35), hips=(-0.15, -0.15), shoulders=((0, 0.9), (0, -0.9)), elbows=(-0.3, -0.3),
           lean=0.25, pelvis_z=-0.08)


def porteros(keys=ORDEN, f=1):
    ps = {}
    for j, k in enumerate(keys):
        p = crack(k)
        guardia(p, f, XS[k])
        p.expresion(f, "enfadado")
        ps[k] = p
    return ps


def apretados(ps, f0, f1, seed=0):
    """Se dan codazos por el sitio: vaivén lateral pequeño y desfasado."""
    for j, (k, p) in enumerate(ps.items()):
        for f in range(f0, f1 + 1, 4):
            dx = 0.07 * math.sin(0.5 * f + 1.7 * j + seed)
            guardia(p, f, XS[k] + dx)


def tiro(ball, f0, a, b, t, arco=0.3, spin=25):
    """Balón de a a b en t segundos (clave cada fotograma). Devuelve el fotograma de llegada."""
    a, b = Vector(a), Vector(b)
    n = max(2, int(t * FPS))
    for i in range(n + 1):
        u = i / n
        q = a.lerp(b, u)
        q.z += arco * 4 * u * (1 - u)
        bola(ball, f0 + i, tuple(q), (-u * spin, 0, 0))
    return f0 + n


def estirada(p, f0, x0, lado, alto=1.0, lejos=1.0, y=LY, t=0.35):
    """Estirada lateral (lado = +1 hacia +x). El portero mira a +y (yaw pi)."""
    p.root.rotation_mode = "XYZ"
    p.place((x0, y, 0), math.pi, f0)
    p.pose(f0, knees=(0.6, 0.6), hips=(-0.3, -0.3), shoulders=((0, 0.9), (0, -0.9)), elbows=(-0.3, -0.3),
           lean=0.3, pelvis_z=-0.15)
    f1 = f0 + int(t * FPS)
    key(p.root, f1, location=Vector((x0 + lado * lejos, y, alto)), rotation_euler=(0, -lado * math.radians(72), math.pi))
    p.pose(f1, hips=(0.1, -0.2), knees=(0.2, 0.5), shoulders=((0, 2.9), (0, -2.9)), elbows=(0, 0))
    f2 = f1 + int(0.4 * FPS)
    key(p.root, f2, location=Vector((x0 + lado * (lejos + 0.5), y + 0.1, 0.32)),
        rotation_euler=(0, -lado * math.radians(90), math.pi))
    p.pose(f2, hips=(0.1, -0.1), knees=(0.3, 0.4), shoulders=((0, 2.6), (0, -2.6)), elbows=(-0.2, -0.2))
    return f1, f2


def ronaldinho(f=1, loc=(0.7, 2.8, 0)):
    r = crack("ronaldinho")
    r.place(loc, math.radians(-10), f)
    r.reposo(f)
    r.expresion(f, "feliz")
    return r


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    ps = porteros()
    apretados(ps, 1, F(dur))
    ro = crack("ronaldinho")
    ro.place((0.0, RY, 0), 0, 1)
    ro.reposo(1)
    ro.expresion(1, "picaro")
    ball = balon((0.12, RY - 0.2, 0.11))
    # toques con el empeine mientras sonríe
    t, k = 0.3, 0
    while t < dur - 0.4:
        f = F(t)
        ro.pose(f, hips=(0.0, -0.5), knees=(0.05, 0.5), shoulders=((0.05, 0.4), (0.05, -0.4)), elbows=(-0.4, -0.4))
        bola(ball, f, (0.12, RY - 0.2, 0.25), (k * 2.0, 0, 0))
        bola(ball, F(t + 0.25), (0.12, RY - 0.2, 0.95), (k * 2.0 + 1.0, 0, 0))
        ro.reposo(F(t + 0.25))
        t += 0.5
        k += 1
    for j, p in enumerate(ps.values()):
        p.mirar(1, 0, -0.1)
        vida(p, dur, 500 + j)
    vida(ro, dur, 510)
    tc = dur * 0.5
    camera(sc, "c1", 0, tc, (1.0, RY + 3.4, 1.7), (0.7, RY + 2.6, 1.6), (0, GY, 1.2), lens=18)
    camera(sc, "c2", tc, dur, (0.45, RY - 2.8, 1.6), (0.35, RY - 2.3, 1.65), (0.0, RY, 1.55), lens=30)


def s_dato(sc, dur):
    ps = porteros()
    apretados(ps, 1, F(dur), seed=2)
    rotulo("txt_ancho", "7,32 m", (0, LY + 0.3, GH + 0.75), F(0.5), size=0.7, col=(255, 210, 0))
    for j, (k, p) in enumerate(ps.items()):
        rotulo(f"txt_{k}", "1,22", (XS[k], LY + 0.6, 2.2), F(2.6 + 0.12 * j), size=0.3, col=(255, 255, 255))
        p.expresion(F(2.6 + 0.12 * j), "sorpresa")
        p.mirar(F(2.6), 0.35 if j % 2 else -0.35, 0)
        p.expresion(F(3.6 + 0.1 * j), "enfadado")
        vida(p, dur, 520 + j)
    camera(sc, "c1", 0, dur, (0, GY + 6.8, 1.3), (0, GY + 6.2, 1.35), (0, GY, 1.75), lens=16)


def s_courtois(sc, dur):
    ps = porteros()
    ro = ronaldinho()
    ball = balon((0, 0, 0.11))
    bola(ball, 1, (0, 0, 0.11), (0, 0, 0))
    tk = 0.9
    fk = F(tk)
    carrera(ro, F(0.1), fk - 4, (0.7, 2.8, 0), pasos=2.4)
    chute(ro, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    ro.reposo(fk + 14)
    target = (GW - 0.3, GY + 0.1, GH - 0.25)
    llega = tiro(ball, fk, (0, 0, 0.11), target, 0.42, arco=0.4)
    co = ps["courtois"]
    estirada(co, llega - int(0.35 * FPS), XS["courtois"], +1, alto=1.05, lejos=0.35)
    co.expresion(llega - 6, "grito")
    # roza con la punta de los dedos: el balón sube por encima del larguero y cae detrás
    tiro(ball, llega, target, (GW + 0.4, GY - 1.6, 0.11), 0.7, arco=1.6)
    for k, p in ps.items():
        if k != "courtois":
            apretados({k: p}, 1, fk)
            p.mirar(llega - 4, -0.5, 0.25)
            p.expresion(llega + 4, "sorpresa")
    ro.expresion(llega + 3, "sorpresa")
    ro.expresion(llega + 18, "feliz")
    for j, p in enumerate(ps.values()):
        vida(p, dur, 530 + j)
    vida(ro, dur, 539)
    tc = tk + 0.25
    camera(sc, "c1", 0, tc, (1.6, 6.2, 2.0), (1.3, 5.2, 1.9), (0.5, GY + 2.0, 1.1), lens=24)
    camera(sc, "c2", tc, dur, (GW + 2.6, GY + 4.4, 1.5), (GW + 2.3, GY + 3.9, 1.6), (GW - 0.4, GY + 0.2, 1.5),
           (GW - 0.1, GY, 1.6), lens=24)


def s_neuer(sc, dur):
    ps = porteros(keys=("unai", "alisson", "casillas", "buffon", "neuer"))
    ne = ps.pop("neuer")
    apretados(ps, 1, F(dur), seed=4)
    ball = balon((XS["courtois"], GY + 1.2, 0.11))
    # el rechace sale botando hacia el campo
    a, b = Vector((XS["courtois"], GY + 1.2, 0.11)), Vector((1.0, GY + 26.0, 0.11))
    n = F(1.6)
    for i in range(0, n, 2):
        u = i / n
        q = a.lerp(b, 1 - (1 - u) ** 2)
        q.z = 0.11 + 1.2 * abs(math.sin(u * math.pi * 3)) * (1 - u)
        bola(ball, 1 + i, tuple(q), (u * 40, 0, 0))
    bola(ball, F(dur), (1.2, GY + 30.0, 0.11), (45, 0, 0))
    hy = GY + 52.5                                         # línea de medio campo
    ne.expresion(1, "grito")
    llega = F(dur * 0.72)
    ne.correr(F(0.1), llega, (XS["neuer"], LY, 0), (0.6, hy, 0), yaw=math.pi, pasos_s=3.4, arranque=0.2, frenada=0.35)
    ne.place((0.6, hy, 0), math.pi, llega + 1)
    ne.reposo(llega + 4)
    ne.cabeza(llega + 6, 0.0, 0.0, 0)
    ne.cabeza(llega + 14, 0.9, 0.1, 0)                     # mira a un lado y a otro: ¿dónde está la portería?
    ne.cabeza(F(dur) - 2, -0.9, 0.1, 0)
    ne.expresion(llega + 6, "sorpresa")
    jarras(ne, llega + 10)
    for j, p in enumerate(ps.values()):
        p.mirar(F(1.0), 0, 0.1)
        vida(p, dur, 540 + j)
    vida(ne, dur, 549)
    # cámara de travelling al lado de Neuer y, al final, plano del centro del campo con él solo
    cab = bpy.data.objects["neuer_cabeza"] if "neuer_cabeza" in bpy.data.objects else ne.root
    c1 = camera(sc, "c1", 0, dur * 0.72, (4.0, GY + 1.0, 1.7), (4.0, hy - 6.0, 1.7), None, lens=24, follow=cab)
    # travelling: la cámara va por delante de Neuer, en diagonal, a su misma velocidad
    c1.animation_data_clear()
    for f in range(1, llega + 1, 2):
        q = Vector([next((fc.evaluate(f) for fc in all_fcurves(ne.root) if fc.data_path == "location"
                          and fc.array_index == i), 0.0) for i in range(3)])
        key(c1, f, location=q + Vector((2.2, 4.2 - 2.0 * f / llega, 1.5)))
    camera(sc, "c2", dur * 0.72, dur, (2.3, hy + 3.4, 1.5), (2.1, hy + 3.0, 1.5), (0.6, hy, 1.4), lens=26)


def s_choque(sc, dur):
    keys = ("unai", "alisson", "casillas", "buffon")
    ps = porteros(keys=keys)
    co = crack("courtois")
    guardia(co, 1, XS["courtois"])
    co.expresion(1, "neutral")
    ro = ronaldinho()
    ball = balon((0, 0, 0.11))
    bola(ball, 1, (0, 0, 0.11), (0, 0, 0))
    tk = 1.0
    fk = F(tk)
    carrera(ro, F(0.15), fk - 4, (0.7, 2.8, 0), pasos=2.4)
    chute(ro, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    ro.reposo(fk + 14)
    centro = Vector((-0.9, LY + 0.5, 0.0))
    llega = tiro(ball, fk, (0, 0, 0.11), (centro.x, centro.y + 0.4, 0.5), 0.5, arco=0.2)
    # los cuatro se lanzan al mismo sitio y chocan en el aire
    fc = llega
    for j, k in enumerate(keys):
        p = ps[k]
        x0 = XS[k]
        lado = 1 if x0 < centro.x else -1
        f0 = fc - int(0.38 * FPS)
        p.root.rotation_mode = "XYZ"
        guardia(p, f0, x0)
        key(p.root, fc, location=Vector((centro.x - lado * 0.35, LY + 0.05 * j, 0.75)),
            rotation_euler=(0, -lado * math.radians(70), math.pi))
        p.pose(fc, hips=(0.1, -0.2), knees=(0.2, 0.5), shoulders=((0, 2.9), (0, -2.9)), elbows=(0, 0))
        p.expresion(f0, "grito")
        p.expresion(fc + 1, "sorpresa")
        # rebote y caída: quedan tirados alrededor del choque
        sal = Vector((-lado * (0.9 + 0.25 * j), 0.35 * (j - 1.5), 0))
        key(p.root, fc + 6, location=Vector((centro.x - lado * 0.6, LY + 0.1 * j, 0.9)) + sal * 0.3,
            rotation_euler=(0, -lado * math.radians(95), math.pi + 0.3 * lado))
        key(p.root, fc + 16, location=Vector((centro.x, LY, 0.3)) + sal,
            rotation_euler=(0, -lado * math.radians(90), math.pi + 0.5 * lado))
        p.pose(fc + 16, hips=(-0.4, 0.2), knees=(0.8, 0.4), shoulders=((0.2, 1.4), (0.2, -1.2)), elbows=(-0.6, -0.3))
        p.expresion(fc + 18, "triste")
        vida(p, dur, 550 + j, skip=((0, dur),))
    chispas((centro.x, LY + 0.1, 0.95), fc, n=14, seed=7)
    # el balón choca con el montón y sale rechazado hacia arriba
    tiro(ball, llega, (centro.x, centro.y + 0.4, 0.5), (1.5, GY + 4.5, 0.11), 0.9, arco=2.2)
    co.mirar(fc - 6, -0.6, 0)
    co.expresion(fc + 2, "sorpresa")
    ro.expresion(fc + 2, "sorpresa")
    ro.expresion(fc + 16, "feliz")
    vida(co, dur, 558)
    vida(ro, dur, 559)
    tc = tk + 0.15
    camera(sc, "c1", 0, tc, (1.4, 6.0, 2.0), (1.2, 5.2, 1.9), (0.0, GY + 2.0, 1.1), lens=24)
    camera(sc, "c2", tc, dur, (centro.x + 0.7, GY + 6.8, 1.7), (centro.x + 0.5, GY + 5.9, 1.4), (centro.x, LY, 0.9),
           (centro.x, LY, 0.5), lens=19)


def s_cierre(sc, dur):
    keys = ("unai", "alisson", "casillas", "buffon")
    ps = {k: crack(k) for k in keys}
    pila = Vector((-2.9, GY + 2.6, 0))
    for j, (k, p) in enumerate(ps.items()):
        p.root.rotation_mode = "XYZ"
        loc = pila + Vector((0.55 * (j % 2) - 0.25, 0.5 * (j // 2), 0.3))
        p.place(tuple(loc), 0, 1)
        key(p.root, 1, location=loc, rotation_euler=(0, math.radians(90 if j % 2 else -90), 0.8 * j))
        p.pose(1, hips=(-0.4, 0.2), knees=(0.8, 0.4), shoulders=((0.2, 1.4), (0.2, -1.2)), elbows=(-0.6, -0.3))
        p.expresion(1, "triste")
        vida(p, dur, 560 + j)
    co = crack("courtois")                                  # junto al poste, mirándose los dedos
    co.place((GW + 0.7, GY + 1.0, 0), math.pi * 0.85, 1)
    co.pose(1, shoulders=((-1.2, 0.25), (-1.2, -0.25)), elbows=(-1.6, -1.6), lean=0.15)
    co.cabeza(1, 0, -0.35, 0)
    co.expresion(1, "triste")
    vida(co, dur, 566)
    ro = ronaldinho(loc=(0.7, 2.6, 0))
    ball = balon((0, 0, 0.11))
    bola(ball, 1, (0, 0, 0.11), (0, 0, 0))
    tk = 1.7
    fk = F(tk)
    ro.expresion(1, "picaro")
    carrera(ro, F(0.6), fk - 4, (0.7, 2.6, 0), pasos=2.0)
    chute(ro, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    # mira a la grada (a su izquierda) mientras la toca
    ro.cabeza(F(0.9), 1.1, 0.15, 0)
    ro.mirar(F(0.9), 0.4, 0.1)
    ro.cabeza(fk + 18, 1.1, 0.15, 0)
    ro.reposo(fk + 14)
    llega = tiro(ball, fk, (0, 0, 0.11), (0.3, GY - 0.6, 0.11), 1.6, arco=0.0, spin=60)
    bola(ball, llega + 8, (0.32, GY - 1.0, 0.11))
    ro.cabeza(llega + 2, 0.0, 0.0, 0)
    ro.mirar(llega + 2, 0, 0)
    ro.expresion(llega, "feliz")
    celebrar(ro, llega + 4, F(dur), (0.15, 0.6, 0), (0.6, -0.6, 0), yaw=0.0)
    vida(ro, dur, 567, skip=((tk - 0.5, tk + 0.6),))
    t0, tc = 1.25, 3.5
    camera(sc, "c0", 0, t0, (0.9, GY + 5.6, 1.5), (0.6, GY + 5.0, 1.4), (-1.4, GY + 1.2, 0.7), (-1.6, GY + 1.0, 0.6),
           lens=20)
    camera(sc, "c1", t0, tc, (2.0, 4.6, 2.0), (1.6, 3.8, 1.9), (-0.4, GY + 1.0, 0.8), lens=20)
    camera(sc, "c2", tc, dur, (0.9, -2.4, 1.55), (0.8, -2.0, 1.6), (0.2, 0.2, 1.4), (0.5, -0.4, 1.55), lens=24)


ESCENAS = {"gancho": s_gancho, "dato": s_dato, "courtois": s_courtois, "neuer": s_neuer, "choque": s_choque,
           "cierre": s_cierre}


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
