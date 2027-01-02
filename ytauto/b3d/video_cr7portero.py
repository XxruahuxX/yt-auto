"""«¿Y si Cristiano fuera portero?»: comedia bajo palos.

Escenas: gancho (lo para todo), salto (2,56 contra el larguero de 2,44), penalti (lo para, se va a celebrarlo y Messi marca el
rebote), corner (sube a rematar con guantes) y cierre (enlaza con el gancho).

Dato: 2,56 m de salto contra la Sampdoria, 19-dic-2019 (Goal); larguero a 2,44 m.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_cr7portero SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_cr7portero --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/175_cristiano_portero.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(cristiano=0.33, portero=1.07),
    "salto": dict(salta=0.15, dos=0.67, larguero=2.31, cuarenta=3.27),
    "penalti": dict(para=0.15, penalti=0.41, celebrarlo=1.65),
    "corner": dict(corner=0.47, sube=1.15, rematar=1.57),
    "cierre": dict(pondrias=0.27, porteria=0.85),
}

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import cube, key, mat, sphere, srgb
    from .escenario import _net, balon, cesped, cielo
    from .famosos import CR7
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import aire
    from .video_dieces import messi
    from .video_guantes_delanteros import guantes
    from .video_iberia import _mat, de_pie, numero, oro_m
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, chute
    from .video_porteros import estirada
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
YG = -8.0                                # línea de gol
R_BAL = 0.17
ALTO_CR7 = 2.35                          # coronilla del muñeco de 1,87 m
BARRA = ALTO_CR7 * 2.44 / 1.87           # el larguero, a la misma escala (3,07)


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ decorado y personajes
def campo(brazos=0.45, botes=()):
    cielo(sol_elev=32)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    cesped()
    vt.publico([(206, 28, 40), (250, 250, 252), (0, 120, 70), (250, 206, 60), (206, 28, 40), (40, 90, 180), (250, 250, 252), (206, 28, 40)],
               ((40, 60, 120), (60, 84, 150), (30, 46, 96)), brazos=brazos, botes=list(botes))


def porteria(yg=YG, a=2.1, golpe=None):
    """Portería a la escala del muñeco. En `golpe` el larguero vibra."""
    post, r = mat("poste", srgb(250, 250, 250), 0.25, coat=0.5), 0.08
    for sx in (-1, 1):
        _cilindro(f"poste{sx}", (sx * a, yg, 0), (sx * a, yg, BARRA + r), r, post, verts=24)
    lar = _cilindro("larguero", (-a - r, yg, BARRA + r), (a + r, yg, BARRA + r), r, post, verts=24)
    red = mat("red", srgb(245, 245, 245), 0.6)
    y1, y2 = yg - 0.9, yg - 1.8
    h = BARRA + r
    for o in (_net("red_fondo", [(-a, y2, 0), (a, y2, 0), (a, y1, h), (-a, y1, h)], 26, 19, red),
              _net("red_techo", [(-a, y1, h), (a, y1, h), (a, yg, h), (-a, yg, h)], 26, 5, red),
              _net("red_lado-1", [(-a, yg, 0), (-a, y2, 0), (-a, y1, h), (-a, yg, h)], 9, 19, red),
              _net("red_lado1", [(a, yg, 0), (a, y2, 0), (a, y1, h), (a, yg, h)], 9, 19, red)):
        o.modifiers["hilos"].thickness = 0.02
    if golpe:
        q = lar.location.copy()
        for df, dz in ((-1, 0), (1, 0.12), (3, -0.08), (5, 0.06), (7, -0.04), (9, 0.02), (11, 0)):
            key(lar, golpe + df, location=q + Vector((0, 0, dz)))


def cr7():
    p = CR7("cr7")
    guantes(p)
    return _alto(p, 1.87)


def rival(n, num, pelo_col):
    p = Personaje(n, kit=(250, 206, 60), num=num, pelo="raya", pelo_col=pelo_col, piel=(238, 198, 168), ojos=(70, 100, 130), pantalon=(30, 60, 140),
                  medias=(250, 206, 60), ribete=(30, 60, 140)).build()
    return _alto(p, 1.80)


def pelota(claves, nombre="pelota"):
    b = balon((0, 0, 0), R_BAL)
    b.name = nombre
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.4, 0, f * 0.15))
    return b


def en_guardia(p, f, x=0.0, y=YG + 0.35, bote=0.0):
    p.place((x, y, bote), math.pi, f)
    p.pose(f, hips=(-0.3, -0.3), knees=(0.55, 0.55), shoulders=((-0.35, 1.25), (-0.35, -1.25)), elbows=(-0.55, -0.55), lean=0.18, pelvis_z=-0.09)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Tres tiros seguidos: mano izquierda, mano derecha y al pecho. Se señala."""
    t = T["gancho"]
    p = cr7()
    y = YG + 0.35
    p.expresion(1, "enfadado")
    en_guardia(p, 1)
    # (fotograma de la parada, x, z del balón, brazos)
    paradas = ((9, 0.85, 1.95, ((-0.25, 2.15), (-0.35, -0.9))), (20, -0.85, 1.9, ((-0.35, 0.9), (-0.25, -2.15))), (31, 0.0, 1.05, ((-1.15, -0.25), (-1.15, 0.25))))
    for k, (f, x, z, br) in enumerate(paradas):
        q = Vector((x, y + 0.42, z))
        ini = Vector((x * 0.4, y + 5.2, 1.2))
        if k < 2:
            cl = [(1, ini + Vector((0, 0, -9))), (max(1, f - 9), ini), (f, q), (f + 5, q + Vector((x * 1.1, 1.2, 0.7))), (f + 11, q + Vector((x * 2.6, 1.9, 0.2)))]
            if f - 9 < 2:
                cl = [(1, ini.lerp(q, 0.1))] + cl[2:]
        else:
            cl = [(1, ini + Vector((0, 0, -9))), (f - 9, ini), (f, q), (F(dur) + 3, q)]
        pelota(cl, f"tiro{k}")
        en_guardia(p, f - 4, bote=0.0)
        p.place((x * 0.32, y, 0.16 if k < 2 else 0.0), math.pi, f)
        p.pose(f, hips=(-0.15, -0.3), knees=(0.3, 0.5), shoulders=br, elbows=(-0.1, -0.1) if k < 2 else (-0.75, -0.75), lean=0.05)
        p.cabeza(f, -0.4 * (x > 0) + 0.4 * (x < 0), -0.2 if k < 2 else 0.2)
        p.expresion(f, "grito" if k < 2 else "picaro")
    f = paradas[-1][0]
    p.cabeza(f + 5, 0.0, 0.0)
    p.expresion(f + 6, "feliz")
    p.pose(f + 6, shoulders=((-1.15, -0.25), (-1.15, 0.25)), elbows=(-0.75, -0.75))
    p.place((0, y, 0), math.pi, f + 5)
    p.place((0, y, 0), math.pi, F(dur) + 3)
    porteria()
    campo(botes=[(t["portero"], 99, 0.3)])
    cm = _planos(sc, [(28, [(1, (0.35, YG + 4.1, 1.35), (0.0, YG, 1.75)), (F(dur), (-0.1, YG + 3.7, 1.35), (0.0, YG, 1.68))])])
    for k, (f, *_) in enumerate(paradas):
        temblor(cm, f, 4, 0.03, 11 + k)


def s_salto(sc, dur):
    """Salta: el 2,56 queda por encima del 2,44. En «larguero» se la pega y cae sentado con estrellas."""
    t = T["salto"]
    fd, fl = F(t["dos"]), F(t["larguero"])
    p = cr7()
    alto = ALTO_CR7 * 2.56 / 1.87 - ALTO_CR7               # lo que sube
    y = YG + 0.62                                         # primero salta delante del larguero
    p.expresion(1, "picaro")
    p.place((0, y, 0), math.pi, 1)
    p.pose(1, hips=(-0.75, -0.75), knees=(1.35, 1.35), shoulders=((0.9, 0.35), (0.9, -0.35)), elbows=(-0.4, -0.4), lean=0.35, pelvis_z=-0.2)
    for u in (0.0, 0.25, 0.5, 0.75, 1.0):
        p.place((0, y, alto * (1 - (1 - u) ** 2)), math.pi, round(5 + (fd - 5) * u))
    aire(p, fd - 4)
    aire(p, fd, 1.3)
    p.expresion(fd - 2, "grito")
    fb = fl - 12                                          # flota mientras se lee el 2,56 y baja
    p.place((0, y, alto * 0.96), math.pi, fb)
    aire(p, fb, 1.3)
    p.place((0, y - 0.3, 0), math.pi, fb + 5)
    p.pose(fb + 6, hips=(-0.75, -0.75), knees=(1.35, 1.35), shoulders=((0.9, 0.35), (0.9, -0.35)), elbows=(-0.4, -0.4), lean=0.2, pelvis_z=-0.2)
    p.expresion(fb + 5, "picaro")
    p.place((0, YG, 0), math.pi, fb + 7)
    tope = BARRA - ALTO_CR7 - 0.02                        # segundo salto: ahora justo debajo de la barra
    p.place((0, YG, tope), math.pi, fl + 1)
    p.pose(fl + 1, hips=(0.2, 0.1), knees=(0.3, 0.2), shoulders=((-0.3, 1.6), (-0.3, -1.6)), elbows=(-0.3, -0.3))
    p.cabeza(fl - 2, 0.0, 0.0)
    p.cabeza(fl + 2, 0.0, 0.3)
    p.expresion(fl + 1, "dolor")
    p.place((0, YG + 0.25, 0.1), math.pi, fl + 8)
    p.pose(fl + 13, hips=(-1.45, -1.5), knees=(0.1, 0.1), shoulders=((0.5, 0.45), (0.5, -0.45)), elbows=(-0.1, -0.1), lean=-0.12)
    for df, z in ((13, -0.5), (16, -0.43), (19, -0.5)):
        p.place((0, YG + 0.45, z), math.pi, fl + df)
    for i, f in enumerate(range(fl + 14, F(dur) + 8, 8)):
        p.cabeza(f, 0.25 if i % 2 else -0.25, 0.12, roll=0.15 if i % 2 else -0.15)
    est = mat("estrella_o", srgb(255, 214, 60), 0.3, emit=1.6)
    for i in range(5):                                    # estrellas alrededor de la cabeza
        o = sphere(f"mareo{i}", (0, 0, 0), (1, 1, 1), est, None, seg=5, rings=3)
        for f in range(fl + 14, F(dur) + 8, 2):
            a = 0.28 * (f - fl) + 2 * math.pi * i / 5
            key(o, f, location=Vector((0.52 * math.cos(a), YG + 0.42 + 0.42 * math.sin(a), 2.2 + 0.05 * math.sin(2 * a))), rotation_euler=(0, 0, a), scale=(0.115,) * 3)
        key(o, fl + 13, scale=(0.001,) * 3)
        key(o, 1, scale=(0.001,) * 3)
    oro, rojo = oro_m(), _mat("num_r", (226, 40, 48), 0.35, 0.5)
    zc = ALTO_CR7 * 2.56 / 1.87
    n = numero("n256", "2,56", (-1.0, y - 0.1, zc + 0.32), 0.5, oro)
    aparecer(n, fd)
    raya = cube("raya256", (0.0, y - 0.1, zc + 0.06), (0.95, 0.02, 0.022), oro)
    for f, e in ((1, 0.001), (fd - 1, 0.001), (fd + 5, 1.0)):
        key(raya, f, scale=(0.95 * e, 0.02 * e, 0.022 * e))
    for o in (n, raya):
        for f, h in ((1, False), (fl - 2, True)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
    m = numero("n244", "2,44", (0.0, YG + 0.12, BARRA + 0.5), 0.55, rojo)
    aparecer(m, F(t["cuarenta"]))
    porteria(golpe=fl + 1)
    campo()
    cm = _planos(sc, [(28, [(1, (0.3, YG + 4.9, 1.5), (0.0, YG, 2.0)), (fl - 1, (0.1, YG + 4.8, 1.6), (0.0, YG, 2.05)), (F(dur), (-0.1, YG + 4.7, 1.5), (0.0, YG, 1.85))])])
    temblor(cm, fl + 1, 8, 0.05, 21)
    temblor(cm, fl + 13, 4, 0.03, 22)


def s_penalti(sc, dur):
    """Messi chuta, Cristiano la para y se va a celebrarlo; Messi empuja el rebote a puerta vacía."""
    t = T["penalti"]
    fk = 6
    fs = F(t["penalti"]) + 1                              # la para
    fc = F(t["celebrarlo"])
    p, m = cr7(), messi()
    p.expresion(1, "enfadado")
    f1, f2 = estirada(p, fs - 8, 0.45, -1, alto=0.75, lejos=0.6, y=YG + 0.35, t=8 / FPS)
    p.expresion(fs, "grito")
    p.place((-0.95, YG + 0.6, 0), math.pi, f2 + 6)        # se levanta y se va hacia la cámara
    p.reposo(f2 + 6)
    p.correr(f2 + 7, fc - 3, (-0.95, YG + 0.6, 0), (-0.85, YG + 2.0, 0), math.pi, pasos_s=3.2)
    p.expresion(f2 + 6, "feliz")
    base = Vector((-0.85, YG + 2.0, 0))                   # salto con media vuelta y brazos abiertos
    p.place(tuple(base), math.pi, fc - 2)
    p.place(tuple(base + Vector((0, 0, 0.5))), math.pi, fc + 4)
    p.pose(fc + 4, hips=(0.1, -0.1), knees=(0.7, 0.7), shoulders=((-0.3, 2.3), (-0.3, -2.3)), elbows=(-0.4, -0.4))
    p.place(tuple(base), math.pi, fc + 9)
    p.pose(fc + 9, hips=(-0.1, -0.1), knees=(0.15, 0.15), shoulders=((0.3, 0.75), (0.3, -0.75)), elbows=(-0.05, -0.05), lean=-0.08)
    p.place(tuple(base), math.pi, F(dur) + 3)
    p.expresion(fc + 3, "grito")
    y0 = YG + 3.3
    de_pie(m, (0.98, y0, 0), 0.15)
    m.expresion(1, "enfadado")
    chute(m, fk - 3, (0.98, y0, 0), 0.1)
    fr = fc + 1                                           # el rebote
    m.reposo(fk + 14)
    m.correr(fk + 15, fr - 5, (0.98, y0, 0), (0.95, YG + 1.9, 0), 0.15, pasos_s=2.6)
    chute(m, fr - 3, (0.95, YG + 1.75, 0), 0.05)
    m.expresion(fr, "picaro")
    m.place((0.95, YG + 1.75, 0), 0.05, fr + 7)
    m.place((0.95, YG + 1.8, 0), math.pi - 0.1, fr + 14)
    m.pose(fr + 15, shoulders=((-0.2, 2.4), (-0.2, -2.4)), elbows=(-0.15, -0.15))
    m.expresion(fr + 11, "feliz")
    pelota([(1, (0.7, y0 - 0.55, R_BAL)), (fk, (0.7, y0 - 0.55, R_BAL)), (fs, (-0.95, YG + 0.75, 1.35)), (fs + 6, (0.0, YG + 1.1, 0.7)), (fs + 11, (0.55, YG + 1.3, R_BAL)),
            (fr, (0.72, YG + 1.3, R_BAL)), (fr + 6, (0.45, YG - 0.6, 0.55)), (fr + 9, (0.4, YG - 1.25, 0.6)), (fr + 14, (0.4, YG - 1.0, R_BAL)), (F(dur) + 3, (0.4, YG - 0.95, R_BAL))])
    porteria()
    campo(botes=[(t["celebrarlo"], 99, 0.35)])
    confeti_desde((0.6, YG + 0.6, 0), 2.0, 4.4, 60, fr + 6, F(dur) + 24, 751)
    cm = _planos(sc, [(26, [(1, (0.2, YG + 6.3, 1.8), (0.0, YG + 0.6, 1.45)), (F(dur), (-0.05, YG + 5.8, 1.6), (0.0, YG + 0.6, 1.45))])])
    temblor(cm, fs, 6, 0.035, 31)
    temblor(cm, fr + 7, 5, 0.03, 32)


def s_corner(sc, dur):
    """El portero, con los guantes puestos, cabecea entre dos defensas hacia la cámara."""
    t = T["corner"]
    fr = F(t["rematar"])
    fs = fr - 9
    y = YG + 2.2
    p = cr7()
    a, b = rival("def1", "3", (60, 42, 28)), rival("def2", "5", (150, 100, 50))
    p.correr(1, fs - 5, (0.15, y - 2.0, 0), (0.0, y - 0.1, 0), math.pi, pasos_s=3.4)
    p.expresion(1, "enfadado")
    p.pose(fs - 1, hips=(-0.75, -0.75), knees=(1.35, 1.35), shoulders=((0.9, 0.35), (0.9, -0.35)), elbows=(-0.4, -0.4), lean=0.35, pelvis_z=-0.2)
    p.place((0, y, 0), math.pi, fs)
    for u, z in ((0.4, 0.68), (0.75, 0.98), (1.0, 1.05), (1.5, 0.98), (2.0, 0.6), (2.5, 0.0)):
        p.place((0, y, z), math.pi, round(fs + 9 * u))
    aire(p, fs + 5, 1.2)
    p.cabeza(fr - 4, 0.0, -0.4)
    p.cabeza(fr, 0.0, 0.3)
    p.cabeza(fr + 8, 0.0, 0.0)
    p.expresion(fr - 2, "grito")
    p.pose(fr, hips=(0.4, 0.3), knees=(1.0, 0.8), shoulders=((0.3, 1.1), (0.3, -1.1)), elbows=(-0.5, -0.5), lean=0.15)
    p.reposo(fs + 24)
    p.pose(fs + 28, shoulders=((0.3, 0.75), (0.3, -0.75)), elbows=(-0.05, -0.05))
    for q, s, d in ((a, 1, 0), (b, -1, 2)):
        x = 0.93 * s
        q.place((x, y - 0.15, 0), math.pi - 0.3 * s, 1)
        q.reposo(1)
        q.expresion(1, "enfadado")
        q.cabeza(1, -0.2 * s, -0.25)
        q.place((x, y - 0.15, 0), math.pi - 0.3 * s, fs + d)
        q.place((x, y - 0.15, 0.3), math.pi - 0.3 * s, fs + 6 + d)
        q.pose(fs + 6 + d, hips=(0.3, 0.2), knees=(0.8, 0.8), shoulders=((-0.3, 1.2), (-0.3, -1.2)), elbows=(-0.4, -0.4))
        q.place((x, y - 0.15, 0), math.pi - 0.3 * s, fs + 13 + d)
        q.reposo(fs + 14 + d)
        q.expresion(fr + 2, "sorpresa")
        q.cabeza(fr, 0.45 * s, -0.45)
        q.cabeza(fs + 20, 0.5 * s, -0.1)
    pelota([(1, (3.6, y - 0.6, 1.2)), (round(fr * 0.5), (1.9, y - 0.1, 3.7)), (fr, (0.0, y + 0.42, 3.22)), (fr + 4, (-0.2, y + 1.7, 2.4)), (fr + 8, (-0.55, y + 3.6, 1.3))])
    porteria()
    campo(botes=[(t["rematar"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.3, YG + 6.6, 1.35), (0.0, y, 1.75)), (F(dur), (-0.1, YG + 6.3, 1.4), (0.0, y, 1.9))])])
    temblor(cm, fr, 6, 0.04, 41)


def s_cierre(sc, dur):
    """Balón bajo el brazo y guante en alto; se encoge de hombros, tira el balón y vuelve a ponerse en guardia."""
    t = T["cierre"]
    fp = F(t["porteria"])
    p = cr7()
    y = YG + 0.35
    p.place((0, y, 0), math.pi, 1)
    p.expresion(1, "picaro")
    p.pose(1, shoulders=((0.05, 0.35), (-0.4, -2.0)), elbows=(-1.3, -0.4))
    for i, f in enumerate(range(5, fp - 4, 6)):           # saluda con el guante
        p.pose(f, shoulders=((0.05, 0.35), (-0.4, -2.35 if i % 2 else -2.0)), elbows=(-1.3, -0.4))
    p.cabeza(1, 0.0, 0.0)
    p.pose(fp + 2, shoulders=((-0.35, 0.55), (-0.35, -0.55)), elbows=(-1.35, -1.35))      # «¿qué?»
    p.cabeza(fp + 2, 0.0, 0.0, roll=0.18)
    p.expresion(fp + 1, "feliz")
    p.cabeza(F(dur) - 12, 0.0, 0.0, roll=0.18)
    p.cabeza(F(dur) - 5, 0.0, 0.0)
    p.pose(F(dur) - 12, shoulders=((-0.35, 0.55), (-0.35, -0.55)), elbows=(-1.35, -1.35))
    en_guardia(p, F(dur) - 3)
    en_guardia(p, F(dur) + 3)
    p.expresion(F(dur) - 5, "enfadado")
    pelota([(1, (0.62, y + 0.36, 0.92)), (fp - 3, (0.62, y + 0.36, 0.92)), (fp + 3, (0.75, y + 0.35, R_BAL)), (fp + 7, (0.9, y + 0.5, 0.35)), (fp + 11, (1.0, y + 0.6, R_BAL)), (F(dur) + 3, (1.05, y + 0.65, R_BAL))])
    porteria()
    campo()
    _planos(sc, [(28, [(1, (-0.15, YG + 3.6, 1.35), (0.0, YG, 1.7)), (F(dur), (0.35, YG + 4.1, 1.35), (0.0, YG, 1.75))])])


ESCENAS = {"gancho": s_gancho, "salto": s_salto, "penalti": s_penalti, "corner": s_corner, "cierre": s_cierre}
TOMAS = {"salto": [], "penalti": [(0.0, 0.33, "pie", "messi", {"giro": 0.75}), (0.33, 1.2, "base"), (1.2, 1.72, "lateral", "cr7")]}        # el 2,56 y el gol de Messi a puerta vacía, a la vista
ROTULOS = {
    "gancho": [("¿PORTERO?", "amarillo", T["gancho"]["portero"], None)],
    "salto": [("2,56 METROS", "amarillo", T["salto"]["dos"], T["salto"]["larguero"] - 0.12), ("¡PUM!", "rojo", T["salto"]["larguero"], None)],
    "penalti": [("¡PARADÓN!", "amarillo", T["penalti"]["penalti"], T["penalti"]["celebrarlo"] - 0.12), ("¿Y EL REBOTE?", "rojo", T["penalti"]["celebrarlo"] + 0.2, None)],
    "corner": [("¡CON GUANTES!", "amarillo", T["corner"]["sube"], None)],
    "cierre": [("¿SÍ O NO?", "amarillo", T["cierre"]["porteria"], None)],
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
