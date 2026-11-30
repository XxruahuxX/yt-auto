"""Escena «la caza» (vídeo 064) rehecha con el pipeline nuevo, para comparar con la versión antigua.

Misma historia y misma duración que video_penalti.s_caza: el 9 conduce hacia la portería, el 4 le alcanza
y le hace una entrada en plancha, el 9 sale volando y, en el segundo plano, está sentado en el césped
mosqueado mientras el 4 se encoge de hombros.

Qué cambia:
- el balón es físico (toques sincronizados con la zancada, rodadura con frenada, bote con aplastamiento);
- la entrada es una plancha que desliza y frena por rozamiento, sin teletransportes;
- la caída del 9 es una barra que vuelca con inercia, impacta, rebota y desliza;
- todo el cuerpo apoya en el césped (nada atraviesa el suelo y nada flota);
- cámara de seguimiento con muelle, por delante del jugador, y contraplano con la grada detrás;
- pulido global (follow-through, micro-movimiento, motion blur, DOF, luz, materiales, hierba).

Uso: python -m ytauto.b3d.demo_calidad SALIDA_DIR [DURACION] [ancho alto] [fotogramas,sueltos]
"""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from .core import key
from .escenario import GY, balon, estadio
from .fisica import Balon, apoyar_cuerpo, caida, conducir, frenada, toques_zancada
from .personaje import PELVIS_Z
from .pulido import _muelle, finalizar
from .video_penalti import FPS, F, P_def, P_del, P_gk, encoger, vida


def camara_seguimiento(sc, nm, f0, f1, sujeto, offset, mira_off=(0, 0, 1.0), lens=35, w=4.0, mira_ade=None):
    """Cámara que acompaña al sujeto (objeto raíz) con un muelle crítico: posición = sujeto suavizado + offset."""
    pts = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        pts.append(sujeto.matrix_world.translation.copy())
    sc.frame_set(1)
    sm = _muelle(pts, FPS, w)
    sm_m = _muelle(pts, FPS, w * 1.6)
    bpy.ops.object.camera_add()
    cm = bpy.context.active_object
    cm.name = nm
    cm.data.lens = lens
    bpy.ops.object.empty_add()
    tr = bpy.context.active_object
    tr.name = nm + "_mira"
    c = cm.constraints.new("TRACK_TO")
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    c.target = tr
    for i, f in enumerate(range(f0, f1 + 1)):
        p = sm[i]
        cm.location = Vector((p.x, p.y, 0)) + Vector(offset)
        cm.keyframe_insert("location", frame=f)
        q = sm_m[i]
        tr.location = q + Vector(mira_off)
        tr.keyframe_insert("location", frame=f)
    mk = sc.timeline_markers.new(nm, frame=f0)
    mk.camera = cm
    if f0 == 1:
        sc.camera = cm
    return cm


def camara_fija(sc, nm, f0, f1, p0, p1, t0, t1, lens=35):
    bpy.ops.object.camera_add()
    cm = bpy.context.active_object
    cm.name = nm
    cm.data.lens = lens
    bpy.ops.object.empty_add(location=t0)
    tr = bpy.context.active_object
    tr.name = nm + "_mira"
    c = cm.constraints.new("TRACK_TO")
    c.track_axis, c.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    c.target = tr
    key(tr, f0, location=Vector(t0))
    key(tr, f1, location=Vector(t1))
    key(cm, f0, location=Vector(p0))
    key(cm, f1, location=Vector(p1))
    mk = sc.timeline_markers.new(nm, frame=f0)
    mk.camera = cm
    return cm


def s_caza(sc, dur):
    d, m, g = P_del(), P_def(), P_gk()
    ball = balon((0.0, 6.0 - 0.42, 0.11))
    n = F(dur)
    tf = 2.4                                    # la entrada
    ftf = F(tf)
    t2 = 3.3                                    # corte al segundo plano
    f2 = F(t2)

    # --- portero: atento, flexionado; reacciona a la entrada
    g.place((0, GY + 0.5, 0), math.pi, 1)
    g.pose(1, knees=(0.35, 0.35), shoulders=((0, 0.9), (0, -0.9)), elbows=(-0.3, -0.3), lean=0.25, pelvis_z=-0.08)
    g.expresion(1, "neutral")
    g.pose(ftf + 4, knees=(0.2, 0.2), shoulders=((-0.3, 0.5), (-0.3, -0.5)), elbows=(-1.2, -1.2), lean=0.05,
           pelvis_z=-0.03)
    g.expresion(ftf + 3, "sorpresa")

    # --- el 9 conduce: carrera a velocidad real y balón tocado en cada zancada del pie derecho
    a0, a1 = Vector((0.0, 6.0, 0)), Vector((0.0, -1.5, 0))
    d.expresion(1, "feliz")
    d.correr(1, ftf, a0, a1, yaw=0.0, pasos_s=2.6)
    toques = [1] + [t for t in toques_zancada(d, 1, ftf - 3) if t > 4]

    def pie(f):
        f = min(max(1, f), ftf)
        u = (f - 1) / (ftf - 1)
        return a0.lerp(a1, u), Vector((0, -1, 0))

    bal = Balon(ball, FPS)
    conducir(bal, toques, ftf, pie, adelanto=0.42)
    # la plancha le da al balón con la bota y lo saca hacia un lado
    bal.patada(ftf + 1, (-2.4, -2.2, 2.6), spin=(8, -4, 6))

    # --- el 4 persigue y entra en plancha (desliza y frena por rozamiento)
    fs = ftf - 6
    m.expresion(1, "enfadado")
    s0 = Vector((0.35, 0.35, 0))
    m.correr(1, fs, (0.7, 9.4, 0), s0, yaw=0.0, pasos_s=3.0)
    plancha = dict(hips=(-0.5, -0.15), knees=(0.55, 0.05), shoulders=((0.45, 1.0), (-0.7, -0.75)),
                   elbows=(-0.6, -0.4), lean=0.3, pelvis_z=0.0)
    m.pose(fs + 5, **plancha)
    m.expresion(fs + 2, "grito")
    f_stop, x_stop = frenada(m, fs, s0, 0.0, 4.6, mu=0.55, fps=FPS, pitch=-1.3, pitch_frames=6)
    m.expresion(min(f_stop + 2, f2 - 1), "picaro")
    m.pose(min(f_stop + 6, f2 - 1), **dict(plancha, lean=0.45, knees=(0.7, 0.15)))

    # --- el 9 sale volando: barra que vuelca con la inercia de la carrera
    d.root.rotation_mode = "XYZ"
    d.expresion(ftf, "sorpresa")
    d.expresion(ftf + 5, "grito")
    d.pose(ftf + 3, hips=(0.55, 0.35), knees=(0.7, 0.9), shoulders=((-1.9, 0.5), (-1.7, -0.5)), elbows=(-0.25, -0.3),
           lean=-0.15)
    f_land = caida(d, ftf, a1, 0.0, 3.1, fps=FPS, vz0=1.3, w0=2.6, mu=0.6, frames=f2 - ftf - 1)
    d.pose(ftf + 12, hips=(0.25, 0.6), knees=(0.9, 1.4), shoulders=((-2.5, 0.9), (-2.4, -0.9)), elbows=(-0.2, -0.2),
           lean=0.0)
    d.pose(f2 - 2, hips=(0.15, 0.35), knees=(0.7, 1.0), shoulders=((-2.6, 1.0), (-2.5, -1.0)), elbows=(-0.3, -0.3))
    d.cabeza(ftf + 12, 0.0, -0.45, 0.0)                     # levanta la cabeza al quedar tumbado

    # --- plano 2: sentado en el césped, mosqueado; el 4 se encoge de hombros
    pd = Vector((0.25, -2.4, 0))
    d.place(tuple(pd), -2.03, f2)
    key(d.root, f2, rotation_euler=(0, 0, -2.03))
    sentado = dict(hips=(-2.1, -1.85), knees=(1.6, 1.15), lean=0.22, pelvis_z=-(PELVIS_Z - 0.14))
    d.pose(f2, shoulders=((0.35, 0.35), (0.35, -0.35)), elbows=(-0.2, -0.2), **sentado)      # manos atrás, apoyado
    d.pose(F(t2 + 1.1), shoulders=((0.35, 0.35), (0.35, -0.35)), elbows=(-0.2, -0.2), **sentado)
    d.pose(F(t2 + 1.5), shoulders=((-0.75, -0.25), (-0.75, 0.25)), elbows=(-1.9, -1.9), **sentado)   # se cruza
    d.expresion(f2, "enfadado")
    d.cabeza(f2, 0.15, -0.05, 0.0)
    d.mirar(f2, 0.15, 0.1)
    d.cabeza(F(t2 + 1.4), 0.25, 0.0, -0.08)
    d.cabeza(F(t2 + 3.6), -0.65, 0.1, 0.05)                     # mira a cámara: «¿en serio?»
    d.mirar(F(t2 + 3.6), -0.4, 0.05)
    d.expresion(F(t2 + 3.7), "triste")

    pm = Vector((-0.95, -2.05, 0))
    m.place(tuple(pm), 2.09, f2)
    m.reposo(f2)
    m.expresion(f2, "picaro")
    m.cabeza(f2, -0.45, -0.15, 0.0)
    m.mirar(f2, -0.3, -0.25)
    # encogerse de hombros con anticipación (baja un poco antes de subir) y asentamiento
    for tt in (0.55, 2.15):
        fa = F(t2 + tt)
        m.pose(fa - 4, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3), pelvis_z=-0.03)
        encoger(m, fa + 2)
        m.pose(fa + 3, shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4), pelvis_z=0.015)
        m.cabeza(fa + 2, 0.15, 0.0, 0.2)
        m.mirar(fa + 2, 0.1, 0.0)
        m.pose(fa + 18, shoulders=((-0.45, 0.45), (-0.45, -0.45)), elbows=(-1.35, -1.35))
    m.reposo(F(t2 + 3.2))
    m.cabeza(F(t2 + 3.2), -0.35, -0.1, 0.0)
    m.mirar(F(t2 + 3.2), -0.3, -0.2)
    m.expresion(F(t2 + 2.2), "feliz")

    vida(d, dur, 3, skip=[(tf - 0.2, t2 + 0.2)])
    vida(m, dur, 4, skip=[(tf - 0.4, tf + 0.6)])
    vida(g, dur, 5)

    # --- física del balón (después de animar a los jugadores) y apoyo de cuerpos en el césped
    bal.simular(1, n)

    def contacto():
        apoyar_cuerpo(sc, [d, m, g], 1, n)
        _pegar(sc, d, min(f_land, getattr(d, "_impacto", f_land) + 3), f2 - 1)   # tumbado: toca el césped
        _pegar(sc, d, f2, n)                      # sentado
        _pegar(sc, m, fs + 3, f2 - 1)             # en plancha
    CONTACTO.append(contacto)

    # --- cámaras (la de seguimiento se calcula con la caída ya apoyada en el suelo)
    contacto_previo = CONTACTO[-1]
    contacto_previo()
    camara_seguimiento(sc, "c1", 1, f2 - 1, bpy.data.objects["del_cuerpo"], (2.0, -5.9, 1.2),
                       mira_off=(-0.35, 0.35, -0.25), lens=32, w=3.0)
    camara_fija(sc, "c2", f2, n, (0.85, 2.3, 1.5), (0.75, 1.75, 1.45), (-0.35, -2.2, 1.12), (-0.38, -2.25, 1.12),
                lens=36)
    return d, m, g


def _pegar(sc, p, f0, f1):
    """Ajusta la raíz para que el punto más bajo del cuerpo toque exactamente el césped (ni flota ni se hunde)."""
    from .fisica import _raiz
    obs = [o for o in bpy.data.objects if o.type == "MESH" and _raiz(o) is p.root]
    vs = {o: [Vector(v.co) for v in list(o.data.vertices)[:: max(1, len(o.data.vertices) // 120)]] for o in obs}
    plan = []
    for f in range(int(f0), int(f1) + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        mz = min((o.evaluated_get(dg).matrix_world @ v).z for o in obs for v in vs[o])
        plan.append((f, p.root.location.z - mz))
    for f, z in plan:
        p.root.location.z = z
        p.root.keyframe_insert("location", index=2, frame=f)


def estadio_doble(tmp):
    """Estadio con grada en los dos fondos (la cámara nueva también mira hacia el centro del campo)."""
    from .escenario import gradas, porteria, vallas
    estadio(tmpdir=tmp)
    antes = set(bpy.data.objects)
    porteria()
    vallas(tmp)
    gradas(semilla=11)
    bpy.ops.object.empty_add(location=(0, 0, 0))
    giro = bpy.context.active_object
    giro.name = "fondo_norte"
    for o in list(bpy.data.objects):
        if o not in antes and o is not giro and o.parent is None:
            o.parent = giro
    giro.rotation_euler = (0, 0, math.pi)


ESCENAS = {"caza": s_caza}
CONTACTO: list = []


def main():
    out = sys.argv[1]
    dur = float(sys.argv[2]) if len(sys.argv) > 2 else 8.85
    rw, rh = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (576, 1024)
    only = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    s_caza(sc, dur)
    estadio_doble(out)
    finalizar(sc, FPS, F(dur), rw, rh, hierba_en=None if os.environ.get("B3D_SIN_HIERBA") else ((0.0, 1.5), (5, 13)),
              contacto=CONTACTO[-1] if CONTACTO else None)
    if os.environ.get("B3D_MUESTRAS"):
        sc.cycles.samples = int(os.environ["B3D_MUESTRAS"])
    if os.environ.get("B3D_RANGO"):                       # p. ej. "1-106": reparte el render entre procesos
        a, b = (int(x) for x in os.environ["B3D_RANGO"].split("-"))
        sc.frame_start, sc.frame_end = a, b
    if os.environ.get("B3D_REANUDAR"):                    # no repite fotogramas hechos; varios procesos se reparten
        sc.render.use_overwrite = False
        sc.render.use_placeholder = True
    if os.environ.get("B3D_HILOS"):
        sc.render.threads_mode = "FIXED"
        sc.render.threads = int(os.environ["B3D_HILOS"])
    d = f"{out}/x_3d_caza"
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
