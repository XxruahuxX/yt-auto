"""Vídeo suelto: un portero droide con brazos elásticos contra los cracks (avance de «La Concentración»).
Uso: python -m ytauto.b3d.video_droide SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from .core import all_fcurves, apoyar_pies, cube, key, mat, pivot, setup_render, sphere, srgb
from .droides import droide, encender_ojos, hablar_droide
from .escenario import GH, GW, GY, balon, estadio
from .famosos import FAMOSOS
from .video_penalti import FPS, F, bola, camera, celebrar, chute, jarras, vida

KY = GY + 0.45          # línea del portero droide
HOMBRO_Z = 1.15
BRAZO = 0.62            # largo del brazo sin estirar (hasta el centro del guante)
CRACK = os.environ.get("CRACK", "cr7")   # el crack de las escenas genéricas


# ------------------------------------------------------------------ portero droide
def portero():
    r, ojos, boca = droide("gkd", (0, 0, 0))
    metal = bpy.data.materials["droide_metal"]
    oscuro = bpy.data.materials["droide_oscuro"]
    cube("gkd_torso", (0, 0, 0.68), (0.34, 0.24, 0.32), metal, r, bevel=0.08)
    chorro = mat("chorro", srgb(80, 170, 255), 0.3, emit=10.0)
    bpy.ops.mesh.primitive_cone_add(radius1=0.2, radius2=0.04, depth=0.32, location=(0, 0, 0.2), rotation=(math.pi, 0, 0))
    cono = bpy.context.active_object
    cono.name = "gkd_chorro"
    cono.data.materials.append(chorro)
    from .core import attach
    attach(cono, r)
    guante = mat("guante_droide", srgb(255, 120, 20), 0.4)
    brazos = {}
    for sx in (-1, 1):
        pv = pivot(f"gkd_hombro{sx}", (sx * 0.52, 0, HOMBRO_Z), r)
        pv.rotation_mode = "XYZ"
        cube(f"gkd_brazo{sx}", (sx * 0.52, 0, HOMBRO_Z - 0.3), (0.06, 0.06, 0.3), oscuro, pv)
        sphere(f"gkd_guante{sx}", (sx * 0.52, 0, HOMBRO_Z - BRAZO), (0.14, 0.09, 0.15), guante, pv)
        brazos[sx] = pv
    r.location = (0, KY, 0.25)
    r.rotation_mode = "XYZ"
    r.rotation_euler = (0, 0, math.pi)                     # mira hacia el campo (+Y)
    return r, brazos, ojos, boca


def flotar(r, f0, f1, base=(0.0, KY, 0.25)):
    for f in range(f0, f1 + 1, 6):
        key(r, f, location=Vector((base[0], base[1], base[2] + 0.04 * math.sin(f * 0.35))))


def brazo_a(r, brazos, f, target, sx=None):
    """Estira el brazo del lado del balón hasta `target` (coordenadas del mundo) en el fotograma f."""
    rl = r.location
    lx, ly, lz = -(target[0] - rl.x), -(target[1] - rl.y), target[2] - rl.z   # local: el droide está girado 180°
    if sx is None:
        sx = 1 if lx >= 0 else -1
    s = Vector((sx * 0.52, 0, HOMBRO_Z))
    v = Vector((lx, ly, lz)) - s
    ang_y = math.atan2(-v.x, -v.z)                         # gira -Z hacia v en el plano XZ
    ang_x = math.atan2(v.y, math.hypot(v.x, v.z))
    largo = v.length / BRAZO
    pv = brazos[sx]
    key(pv, f, rotation_euler=(ang_x, ang_y, 0), scale=(1, 1, max(1.0, largo)))
    return sx


def brazos_reposo(brazos, f):
    for sx, pv in brazos.items():
        key(pv, f, rotation_euler=(0, -sx * 0.35, 0), scale=(1, 1, 1))


def tiro(ball, kick_f, target, dur_f, arco=0.25):
    """Balón del punto de penalti al objetivo en 0,45 s."""
    a, b = Vector((0, 0, 0.11)), Vector(target)
    bola(ball, 1, tuple(a), (0, 0, 0))
    bola(ball, kick_f, tuple(a), (0, 0, 0))
    n = F(0.45) - 1
    for i in range(1, n + 1, 2):
        u = i / n
        p = a.lerp(b, u)
        p.z += arco * 4 * u * (1 - u)
        bola(ball, kick_f + i, tuple(p), (-u * 25, 0, 0))
    return kick_f + n


def carrera(p, f0, f1, desde=(0.7, 2.8, 0), pasos=2.2):
    p.correr(f0, f1, desde, (0.25, 0.75, 0), yaw=math.radians(-10), pasos_s=pasos)


def crack(k):
    return FAMOSOS[k]()


def chispas(loc, f0, n=10, seed=3):
    rng = random.Random(seed)
    m = mat("chispa", srgb(255, 200, 80), 0.3, emit=20.0)
    for i in range(n):
        o = sphere(f"chispa{i}", loc, (0.025,) * 3, m)
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 1.5))).normalized() * rng.uniform(0.4, 0.9)
        key(o, 1, scale=(0, 0, 0), location=Vector(loc))
        key(o, f0, scale=(0, 0, 0), location=Vector(loc))
        key(o, f0 + 1, scale=(0.025,) * 3, location=Vector(loc))
        key(o, f0 + 10, scale=(0, 0, 0), location=Vector(loc) + d)


# ------------------------------------------------------------------ escenas
def _parada(sc, dur, k, target, t_kick, desde=(0.7, 2.8, 0), pasos=2.2, extra=None):
    p = crack(k)
    ball = balon((0, 0, 0.11))
    r, brazos, ojos, boca = portero()
    flotar(r, 1, F(dur))
    brazos_reposo(brazos, 1)
    p.expresion(1, "enfadado")
    p.place(desde, math.radians(-10), 1)
    p.reposo(1)
    fk = F(t_kick)
    if extra:
        extra(p, fk)
    else:
        carrera(p, F(t_kick - 0.85), fk - 4, desde, pasos)
    chute(p, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    p.reposo(fk + 14)
    llega = tiro(ball, fk, target, F(dur))
    brazos_reposo(brazos, fk)
    sx = brazo_a(r, brazos, llega - 2, target)
    brazo_a(r, brazos, llega + 6, target, sx)
    brazos_reposo(brazos, llega + 18)
    # el balón se queda en el guante y vuelve con el brazo
    bola(ball, llega + 6, target)
    pecho = (r.location.x, KY + 0.35, 0.95)
    bola(ball, llega + 18, pecho)
    p.expresion(llega + 2, "sorpresa")
    p.expresion(llega + 10, "enfadado")
    jarras(p, llega + 14)
    vida(p, dur, hash(k) % 100, skip=((t_kick - 1, t_kick + 0.5),))
    tc = t_kick + 0.3
    camera(sc, "c1", 0, tc, (1.3, 6.0, 2.0), (1.1, 5.2, 1.9), (0, GY + 2, 1.0), lens=32)
    camera(sc, "c2", tc, dur, (2.6, GY + 4.2, 1.45), (2.3, GY + 3.7, 1.45), (0.2, KY, 1.25), lens=30)
    return p, r, brazos, ojos, boca, ball, llega


def s_gancho(sc, dur):
    r, brazos, ojos, boca = portero()
    flotar(r, 1, F(dur))
    encender_ojos(ojos, F(0.2), F(0.5))
    brazos_reposo(brazos, 1)
    brazos_reposo(brazos, F(1.0))
    for sx in (-1, 1):                                       # abre los brazos hasta los postes
        brazo_a(r, brazos, F(1.6), (sx * (GW - 0.3), KY, 1.2), -sx)
    hablar_droide(boca, F(1.8), F(dur - 0.2))
    camera(sc, "c1", 0, dur, (0.0, GY + 6.5, 1.0), (0.0, GY + 4.2, 1.15), (0, KY, 1.3), lens=26)


def s_cr7(sc, dur):
    _parada(sc, dur, CRACK, (-2.3, KY - 0.1, 1.9), 1.5)


def s_mbappe(sc, dur):
    _parada(sc, dur, "mbappe", (2.4, KY - 0.1, 0.45), 1.15, desde=(1.6, 6.5, 0), pasos=3.2)


def s_haaland(sc, dur, k="haaland"):
    p, r, brazos, ojos, boca, ball, llega = _parada(sc, dur, k, (0.6, KY - 0.1, 1.35), 1.1)
    for i, f in enumerate(range(llega, llega + 30, 2)):         # sale despedido hacia atrás y tiembla
        j = 0.06 * math.sin(i * 2.7) * max(0, 1 - i / 15)
        key(r, f, location=Vector((j, KY - 0.35 * min(1, i / 5), 0.25)), rotation_euler=(0, j * 2, math.pi + j))
    chispas((0.3, KY - 0.2, 1.7), llega + 2)
    s = ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for i, f in enumerate(range(llega + 4, F(dur), 3)):
        s.default_value = 12.0 if i % 2 else 1.5
        s.keyframe_insert("default_value", frame=f)


def s_neymar(sc, dur):
    def paradinha(p, fk):
        carrera(p, F(0.1), F(0.7), (0.7, 2.8, 0), 2.0)
        p.place((0.4, 1.45, 0), math.radians(-10), F(0.7))     # se para en seco
        p.pose(F(0.7), knees=(0.3, 0.3), shoulders=((0.2, 0.6), (0.2, -0.6)), elbows=(-0.5, -0.5), lean=0.1)
        p.expresion(F(0.75), "picaro")
        p.place((0.4, 1.45, 0), math.radians(-10), F(1.3))
        p.correr(F(1.3), fk - 4, (0.4, 1.45, 0), (0.25, 0.75, 0), yaw=math.radians(-10), pasos_s=2.0)
    _parada(sc, dur, "neymar", (-2.5, KY - 0.1, 0.6), 1.65, extra=paradinha)


def s_messi(sc, dur):
    p = crack("messi")
    ball = balon((0, 0, 0.11))
    r, brazos, ojos, boca = portero()
    flotar(r, 1, F(dur))
    brazos_reposo(brazos, 1)
    p.expresion(1, "neutral")
    p.place((0.7, 2.8, 0), math.radians(-10), 1)
    p.reposo(1)
    tk = 1.2
    fk = F(tk)
    carrera(p, F(0.3), fk - 4, (0.7, 2.8, 0), 1.8)
    chute(p, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    p.reposo(fk + 14)
    p.expresion(fk + 2, "picaro")
    # el droide se tira abajo con los brazos abiertos... y el balón le pasa por encima
    for sx in (-1, 1):
        brazo_a(r, brazos, fk + 8, (sx * 2.6, KY, 0.35), -sx)
    a, top, fin = Vector((0, 0, 0.11)), Vector((0, KY + 2.5, 2.9)), Vector((0.1, GY - 0.7, 1.1))
    bola(ball, fk, tuple(a), (0, 0, 0))
    n = F(1.0) - 1
    for i in range(1, n + 1, 2):                           # vaselina lenta (bezier de 2 tramos)
        u = i / n
        q = (1 - u) ** 2 * a + 2 * (1 - u) * u * top + u ** 2 * fin
        bola(ball, fk + i, tuple(q), (-u * 8, 0, 0))
    gol = fk + n
    bola(ball, gol + 10, (0.15, GY - 0.9, 0.11))
    # la cabeza del droide gira como loca y los ojos parpadean
    brazos_reposo(brazos, gol + 3)
    key(r, gol, rotation_euler=(0, 0, math.pi))
    key(r, gol + 30, rotation_euler=(0, 0, math.pi + 4 * math.pi))
    chispas((0, KY, 1.9), gol + 4, 14, seed=9)
    celebrar(p, gol + 2, F(dur), (0.15, 0.6, 0), (1.6, 3.2, 0), yaw=math.radians(160))
    p.expresion(gol + 2, "feliz")
    vida(p, dur, 31, skip=((0, dur),))
    tc = tk + 0.55
    camera(sc, "c1", 0, tc, (1.3, 6.0, 2.0), (1.1, 5.2, 1.9), (0, GY + 2, 1.0), lens=32)
    camera(sc, "c2", tc, dur, (-4.4, GY + 5.4, 2.0), (-4.0, GY + 5.0, 1.9), (0.0, KY, 1.5), (0, GY, 1.1), lens=28)


def s_cierre(sc, dur):
    p = crack(CRACK)
    r, brazos, ojos, boca = portero()
    key(r, 1, location=Vector((0, KY, 0.25)), rotation_euler=(0.35, 0.2, math.pi))     # tumbado de lado, humeando
    key(r, F(dur), location=Vector((0, KY, 0.25)), rotation_euler=(0.35, 0.2, math.pi))
    brazos_reposo(brazos, 1)
    s = ojos.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for i, f in enumerate(range(1, F(dur), 4)):
        s.default_value = 10.0 if i % 3 == 0 else 0.5
        s.keyframe_insert("default_value", frame=f)
    humo = mat("humo", srgb(60, 60, 65), 1.0)
    for i in range(6):
        o = sphere(f"humo{i}", (0, KY, 2.0), (0.08,) * 3, humo)
        t0 = 1 + i * 12
        key(o, 1, scale=(0, 0, 0), location=Vector((0, KY, 2.0)))
        key(o, t0, scale=(0.03,) * 3, location=Vector((0, KY, 2.0)))
        key(o, t0 + 30, scale=(0.16,) * 3, location=Vector((0.1 * (i % 3), KY + 0.2, 3.0)))
    p.place((1.5, KY + 1.4, 0), math.radians(215), 1)
    p.reposo(1)
    p.expresion(1, "picaro")
    p.pose(F(0.8), shoulders=((0.05, 0.12), (-2.8, -0.3)), elbows=(-0.2, -0.2))     # se despide con la mano
    p.mirar(F(0.8), 0.0, 0.0)
    vida(p, dur, 40)
    camera(sc, "c1", 0, dur, (0.2, KY + 5.0, 1.7), (0.3, KY + 4.4, 1.6), (0.8, KY + 0.6, 1.2), lens=26)


def s_raso(sc, dur):
    _parada(sc, dur, CRACK, (2.4, KY - 0.1, 0.45), 1.15, desde=(1.6, 6.5, 0), pasos=3.2)


def s_fuerte(sc, dur):
    s_haaland(sc, dur, k=CRACK)


def s_falta(sc, dur):
    """Cristiano se planta con las piernas abiertas, respira... y la clava en la escuadra contraria."""
    p = crack("cr7")
    ball = balon((0, 0, 0.11))
    r, brazos, ojos, boca = portero()
    flotar(r, 1, F(dur))
    brazos_reposo(brazos, 1)
    p.expresion(1, "neutral")
    st = (0.55, 2.2, 0)
    p.place(st, math.radians(-10), 1)
    p.reposo(1)
    p.pose(F(0.4), knees=(0.25, 0.25), shoulders=((0.15, 0.45), (0.15, -0.45)), elbows=(-0.3, -0.3), lean=0.05)
    p.expresion(F(0.4), "enfadado")
    p.pose(F(1.6), knees=(0.25, 0.25), shoulders=((0.15, 0.45), (0.15, -0.45)), elbows=(-0.3, -0.3), lean=0.0)
    tk = dur - 1.5
    fk = F(tk)
    carrera(p, F(1.7), fk - 4, st, 2.4)
    chute(p, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    p.reposo(fk + 14)
    # el droide se estira hacia el lado equivocado; el balón hace la curva al otro
    sx = brazo_a(r, brazos, fk + 5, (2.4, KY, 1.6))
    brazo_a(r, brazos, fk + F(0.6) + 1, (2.4, KY, 1.5), sx)
    a, ctl, fin = Vector((0, 0, 0.11)), Vector((1.9, KY + 4.0, 2.0)), Vector((-2.0, GY - 0.4, 1.95))
    bola(ball, fk, tuple(a), (0, 0, 0))
    n = F(0.6) - 1
    for i in range(1, n + 1, 2):
        u = i / n
        q = (1 - u) ** 2 * a + 2 * (1 - u) * u * ctl + u ** 2 * fin
        bola(ball, fk + i, tuple(q), (-u * 20, 0, 0))
    gol = fk + n
    bola(ball, gol + 10, (-1.9, GY - 0.9, 0.11))
    brazos_reposo(brazos, gol + 8)
    key(r, gol, rotation_euler=(0, 0, math.pi))
    key(r, gol + 30, rotation_euler=(0, 0, math.pi + 4 * math.pi))
    chispas((0, KY, 1.9), gol + 4, 14, seed=9)
    celebrar(p, gol + 2, F(dur), (0.15, 0.6, 0), (1.6, 3.2, 0), yaw=math.radians(160))
    p.expresion(gol + 2, "feliz")
    vida(p, dur, 31, skip=((0, dur),))
    tc = tk + 0.3
    camera(sc, "c1", 0, tc, (1.3, 4.6, 1.7), (1.2, 4.3, 1.65), (0.4, 1.6, 1.2), lens=32)
    camera(sc, "c2", tc, dur, (-4.4, GY + 5.4, 2.0), (-4.0, GY + 5.0, 1.9), (0.0, KY, 1.5), (-1.0, GY, 1.4), lens=28)


ESCENAS = {"gancho": s_gancho, "cr7": s_cr7, "mbappe": s_mbappe, "haaland": s_haaland, "neymar": s_neymar,
           "messi": s_messi, "cierre": s_cierre,
           "raso": s_raso, "fuerte": s_fuerte, "falta": s_falta}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    estadio(tmpdir=out)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    cuts = sorted(m.frame for m in sc.timeline_markers if m.frame > 1)
    for o in bpy.data.objects:
        for fc in all_fcurves(o):
            if fc.modifiers:
                continue
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            for i, kp in enumerate(kps):
                kp.interpolation = "BEZIER"
                if i + 1 < len(kps):
                    nf = kps[i + 1].co.x
                    if any(kp.co.x < c and c <= nf <= c + 1 for c in cuts):
                        kp.interpolation = "CONSTANT"
    setup_render(sc, rw, rh, FPS, F(dur), 12)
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
