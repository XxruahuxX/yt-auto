"""«¿Y si solo valieran los goles de cabeza?»: Messi se queda en unos 30, Cristiano en más de 150 y el rey de los
Mundiales es Klose (7, y los cinco de 2002, de cabeza).

Escenas: gancho (golazo con el pie anulado), messi (937 → 30), final (cabezazo de 2009), cristiano (+150), klose (corona),
cinco (cinco cabezazos seguidos) y cierre.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_cabeza SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_cabeza --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/165_solo_cabeza.yaml. Los tiempos de cada palabra están en T."""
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

Y = -6.0
# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(solo=0.51, cabeza=1.67),
    "messi": dict(novecientos=0.95, treinta=2.81),
    "final": dict(uno=0.53, final=1.69, champions=2.07),
    "cristiano": dict(conservaria=0.65, ciento=1.57),
    "klose": dict(mundiales=0.41, rey=1.33, klose=2.05, siete=2.69),
    "cinco": dict(dosmildos=0.23, cinco=1.15, los=2.27, cabeza=2.97),
    "cierre": dict(mejor=0.39, cabeza=0.77),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key
    from .escenario import balon
    from .famosos import rayas
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import FRENTE, aire, flotar, nube, portero, salto
    from .video_iberia import _mat, corona, de_pie, numero, oro_m
    from .video_leyendas import contador
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, vida
    from .video_robots import ALTO, Y_BAL, Y_GOL, campo, chuta, cr7, disparo, messi, pelota, red_ondea
    from .video_temblor import _alto, jarras, manos_cabeza

OUT = "/tmp"
GRANATE, AZUL = (165, 20, 60), (20, 60, 150)


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes y utilería
def klose():
    p = Personaje("klose", kit=(246, 246, 248), num="11", pelo="raya", pelo_col=(74, 50, 30), piel=(240, 200, 172),
                  ojos=(80, 110, 130), pantalon=(22, 22, 26), medias=(246, 246, 248), ribete=(22, 22, 26)).build()
    return _alto(p, 1.84)


def messi_2009():
    """Messi de 2009: melena corta sin barba y rayas azulgranas."""
    p = Personaje("messi", kit=GRANATE, num="10", pelo="raya", pelo_col=(84, 54, 32), piel=(238, 196, 164), ojos=(76, 50, 28),
                  pantalon=AZUL, medias=AZUL, ribete=(250, 204, 40)).build()
    rayas(p, GRANATE, AZUL, n=9)
    return _alto(p, 1.70)


def fuera(o, f0, f1, loc):
    """El objeto está en `loc` entre f0 y f1 y bajo tierra el resto."""
    loc = Vector(loc)
    if f0 > 1:
        key(o, 1, location=loc - Vector((0, 0, 12)))
        key(o, f0 - 1, location=loc - Vector((0, 0, 12)))
    key(o, f0, location=loc)
    key(o, f1, location=loc)
    key(o, f1 + 1, location=loc - Vector((0, 0, 12)))


def esconder(p, f0, f1, loc, yaw):
    loc = Vector(loc)
    if f0 > 1:
        for f in (1, f0 - 1):
            key(p.root, f, location=loc - Vector((0, 0, 12)), rotation_euler=(0, 0, yaw))
    for f, dz in ((f0, 0), (f1, 0), (f1 + 1, -12)):
        key(p.root, f, location=loc + Vector((0, 0, dz)), rotation_euler=(0, 0, yaw))


def equis(nombre, loc, alto, f):
    """Aspa roja de pie, de cara a la cámara, que cae de golpe en f."""
    m = _mat("rojo_x", (232, 30, 44), 0.35, 0.5)
    bpy.ops.object.empty_add(location=loc)
    r = bpy.context.active_object
    r.name = nombre
    for s in (-1, 1):
        o = cube(f"{nombre}{s}", loc, (alto * 0.62, 0.07, alto * 0.12), m, r, bevel=0.03)
        o.rotation_euler = (0, s * math.pi / 4, 0)
    aparecer(r, f)
    return r


def cabezazo(p, f, base, alto, yaw, salida=True):
    """Salto corto con golpe de frente en el fotograma f."""
    base = Vector(base)
    key(p.root, f - 7, location=base, rotation_euler=(0, 0, yaw))
    p.pose(f - 7, hips=(-0.6, -0.6), knees=(1.1, 1.1), shoulders=((0.7, 0.3), (0.7, -0.3)), elbows=(-0.4, -0.4), lean=0.3,
           pelvis_z=-0.14)
    key(p.root, f - 3, location=base + Vector((0, 0, alto * 0.8)), rotation_euler=(0, 0, yaw))
    aire(p, f - 3, 1.2)
    p.cabeza(f - 3, 0.0, -0.35)
    key(p.root, f, location=base + Vector((0, 0, alto)), rotation_euler=(0, 0, yaw))
    p.cabeza(f, 0.0, 0.3)
    if salida:
        key(p.root, f + 5, location=base, rotation_euler=(0, 0, yaw))
        p.cabeza(f + 6, 0.0, 0.0)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Messi la clava con el pie y un aspa tapa el gol; en «de cabeza», Cristiano la remata hacia la cámara."""
    t = T["gancho"]
    fk, fx, fc = 6, F(t["solo"]), F(t["cabeza"] - 0.3)
    m, c = messi(), cr7()
    chuta(m, fk)
    m.expresion(1, "grito")
    m.reposo(fx + 6)
    key(m.root, fx + 4, location=Vector((0.55, Y_BAL + 0.6, 0)), rotation_euler=(0, 0, 0))
    key(m.root, fx + 9, location=Vector((0.75, Y_BAL + 0.6, 0)), rotation_euler=(0, 0, math.pi * 0.94))
    m.expresion(fx + 5, "sorpresa")
    manos_cabeza(m, fx + 9)
    fin = Vector((-1.6, Y_GOL - 0.9, 2.5))
    b = pelota(disparo(fk, fk + 8, fin, arco=0.3) + [(fk + 14, fin - Vector((0, 0, 1.6))), (fx + 12, fin - Vector((0, 0.1, 2.3)))])
    x = equis("aspa", (-0.55, Y_GOL + 0.6, 1.75), 1.9, fx)
    key(x, fc - 1, location=x.location)
    key(x, fc, location=Vector((0, 0, -12)))
    key(m.root, fc - 1, location=Vector((0.75, Y_BAL + 0.6, 0)), rotation_euler=(0, 0, math.pi * 0.94))
    key(m.root, fc, location=Vector((0.75, Y_BAL + 0.6, -12)), rotation_euler=(0, 0, math.pi * 0.94))
    base = Vector((0, Y, 0))
    fp = F(t["cabeza"] + 0.1)
    key(c.root, 1, location=base - Vector((0, 0, 12)), rotation_euler=(0, 0, math.pi))
    key(c.root, fc - 1, location=base - Vector((0, 0, 12)), rotation_euler=(0, 0, math.pi))
    salto_c(c, fc, fp, base, 0.9, F(dur) + 4)
    c.expresion(1, "grito")
    z = 0.9 + FRENTE
    key(b, fc - 1, location=b.location)
    for f, q in ((fc, (-2.6, -4.2, z + 1.3)), (fp, (0.0, Y + 0.72, z)), (fp + 5, (0.25, -3.8, z - 0.15)),
                 (fp + 9, (0.55, -1.7, z - 0.2)), (fp + 12, (0.9, 1.5, z - 0.3)), (F(dur) + 3, (1.5, 6, z))):
        key(b, f, location=Vector(q), rotation_euler=(0.35 * f, 0, 0.1 * f))
    red_ondea(fk + 8)
    campo(botes=[(0.4, 99, 0.16)])
    cm = _planos(sc, [(24, [(1, (-0.35, -2.3, 1.5), (-0.1, -8.6, 1.65)), (fc - 1, (-0.25, -2.0, 1.55), (-0.05, -8.6, 1.65))]),
                      (28, [(fc, (0.5, -2.2, 1.9), (0.0, Y, 2.4)), (F(dur), (0.2, -1.7, 2.3), (0.0, Y, 2.75))])])
    temblor(cm, fx + 2, 6, 0.05, 11)
    temblor(cm, fp, 5, 0.04, 12)


def salto_c(p, f0, fp, base, alto, f_fin):
    """Como `salto`, pero arranca ya despegando (el plano empieza en el aire)."""
    base = Vector(base)
    n = fp - f0
    for u in (0.0, 0.5, 1.0):
        key(p.root, round(f0 + n * u), location=base + Vector((0, 0, alto * (0.35 + 0.65 * (1 - (1 - u) ** 2)))),
            rotation_euler=(0, 0, math.pi))
    aire(p, f0)
    p.cabeza(f0, 0.0, -0.3)
    p.cabeza(fp - 2, 0.0, -0.35)
    p.cabeza(fp + 1, 0.0, 0.25)
    flotar(p, fp, f_fin, base + Vector((0, 0, alto)))


def s_messi(sc, dur):
    """Detrás de Messi hay un muro de balones; se desploma mientras el contador baja de 937 a 30."""
    t = T["messi"]
    fa, fb = F(t["novecientos"]), F(t["treinta"])
    p = messi()
    de_pie(p, (0, Y + 0.3, 0), math.pi)
    jarras(p, 1)
    p.expresion(1, "picaro")
    p.expresion(fa + 14, "sorpresa")
    p.cabeza(fa, 0.0, 0.0)
    p.cabeza(fa + 14, 0.0, -0.3)
    manos_cabeza(p, fa + 26)
    p.cabeza(fb + 6, 0.0, 0.1)
    p.expresion(fb + 6, "triste")
    rng = random.Random(30)
    n = 0
    for fila in range(6):
        for col in range(9 - fila % 2):
            x = (col - (8 - fila % 2) / 2) * 0.43
            q = Vector((x, Y - 1.5, 0.21 + 0.375 * fila))
            b = balon(tuple(q), 0.21)
            b.name = f"muro{n}"
            queda = fila == 0 and col in (3, 5)
            key(b, 1, location=q, rotation_euler=(rng.uniform(0, 6), 0, rng.uniform(0, 6)))
            if not queda:
                f = fa + 6 + int((5 - fila) * 6 + rng.uniform(0, 9))
                sx = 1 if x > 0 else -1

                def pon(ff, ff0, **k):                             # una clave en el corte (o detrás) dejaría el balón quieto en el aire
                    key(b, fb - 1 if ff0 < fb - 1 and fb <= ff <= fb + 1 else ff, **k)
                key(b, f, location=q)
                pon(f + 5, f, location=q + Vector((sx * 0.5, 0.35, 0.25)))
                pon(f + 14, f + 5, location=Vector((q.x + sx * 1.9, q.y + 0.6, 0.21)), rotation_euler=(8, 0, 5 * sx))
                pon(f + 26, f + 14, location=Vector((q.x + sx * 5.5, q.y + 0.9, 0.21)), rotation_euler=(18, 0, 11 * sx))
            n += 1
    contador("goles", ("937", "812", "640", "455", "270", "120", "30"), fa, fb, (0, Y - 0.2, 3.12), 0.78)
    n0 = numero("goles_ini", "937", (0, Y - 0.2, 3.12), 0.78, oro_m())
    for f, h in ((1, False), (fa, True)):
        n0.hide_render = h
        n0.keyframe_insert("hide_render", frame=f)
    campo(porteria=False)
    cm = _planos(sc, [(26, [(1, (0.35, -2.2, 1.5), (0.0, Y, 2.05)), (fa - 1, (0.2, -2.0, 1.55), (0.0, Y, 2.05))]),
                      (28, [(fa, (-0.3, -1.6, 1.7), (0.0, Y, 1.95)), (fb - 1, (0.1, -1.2, 1.75), (0.0, Y, 1.95))]),
                      (32, [(fb, (0.3, -2.0, 1.75), (0.0, Y, 2.1)), (F(dur), (0.1, -2.4, 1.75), (0.0, Y, 2.1))])])
    temblor(cm, fa + 8, 14, 0.03, 21)
    temblor(cm, fb, 5, 0.05, 22)


def s_final(sc, dur):
    """2009: Messi flota de espaldas a su marcador y la pone de cabeza por encima del portero."""
    t = T["final"]
    fp, fg = F(t["uno"] + 0.35), F(t["final"] + 0.1)
    p = messi_2009()
    base = Vector((0.55, Y - 0.7, 0))
    yaw = 0.35                                       # hacia la portería, algo abierto
    p.reposo(1)
    n = fp - 1
    for u in (0.0, 0.33, 0.66, 1.0):
        key(p.root, round(1 + n * u), location=base + Vector((0, 0.5 * (1 - u), 1.15 * (1 - (1 - u) ** 2))), rotation_euler=(0, 0, yaw))
    aire(p, 3)
    aire(p, fp, 1.3)
    p.cabeza(1, 0.0, -0.3)
    p.cabeza(fp - 2, 0.0, -0.4)
    p.cabeza(fp + 2, 0.0, 0.25)
    p.expresion(1, "grito")
    key(p.root, fp + 12, location=base + Vector((0, -0.2, 0.25)), rotation_euler=(0, 0, yaw))
    key(p.root, fp + 15, location=base + Vector((0, -0.25, 0)), rotation_euler=(0, 0, yaw))
    p.reposo(fp + 17)
    fc = F(t["champions"] - 0.05)
    key(p.root, fc - 1, location=base + Vector((0, -0.25, 0)), rotation_euler=(0, 0, yaw))
    zc = 1.15 + FRENTE * 1.70 / 1.87
    key(p.root, fc, location=Vector((0, Y + 0.2, 0)), rotation_euler=(0, 0, math.pi))
    for i, f in enumerate(range(fc, F(dur) + 6, 6)):
        p.pose(f, shoulders=((-0.2, 2.35 if i % 2 else 2.0), (-0.2, -2.35 if i % 2 else -2.0)), elbows=(-0.1, -0.1))
        key(p.root, f, location=Vector((0, Y + 0.2, 0.18 if i % 2 else 0.0)), rotation_euler=(0, 0, math.pi))
    p.expresion(fc, "feliz")
    p.cabeza(fc, 0.0, 0.0)
    fin = Vector((-1.35, Y_GOL - 0.9, 2.55))
    pelota([(1, (3.4, Y + 1.6, 4.6)), (fp, (0.42, Y - 1.35, zc)), (fp + 5, (-0.3, -8.6, 3.35)), (fg, fin),
            (fg + 8, fin - Vector((0, 0, 2.2))), (F(dur) + 2, fin - Vector((0.1, 0, 2.37)))])
    g = portero((0.3, Y_GOL + 0.5, 0), math.pi)
    g.expresion(1, "sorpresa")
    g.cabeza(1, 0.3, -0.3)
    g.pose(fp, shoulders=((-0.6, 1.0), (-0.6, -1.0)), elbows=(-0.4, -0.4))
    key(g.root, fp, location=Vector((0.3, Y_GOL + 0.5, 0)), rotation_euler=(0, 0, math.pi))
    key(g.root, fg - 2, location=Vector((-0.35, Y_GOL + 0.4, 0.45)), rotation_euler=(0, 0.45, math.pi))
    g.pose(fg - 2, shoulders=((-0.3, 1.2), (-0.3, -2.5)), elbows=(-0.1, -0.1))
    key(g.root, fg + 8, location=Vector((-0.75, Y_GOL + 0.4, 0.1)), rotation_euler=(0, 0.9, math.pi))
    red_ondea(fg)
    confeti_desde((0, Y - 0.2, 0), 2.6, 4.4, 110, fc, F(dur) + 24, 651)
    campo(botes=[(t["final"], 99, 0.18)])
    cm = _planos(sc, [(24, [(1, (-1.3, -2.4, 1.6), (0.1, -8.0, 2.05)), (fc - 1, (-1.0, -2.9, 1.8), (-0.1, -8.4, 2.1))]),
                      (28, [(fc, (0.3, -2.4, 1.2), (0.0, Y, 1.65)), (F(dur), (0.0, -2.9, 1.3), (0.0, Y, 1.7))])])
    temblor(cm, fg, 6, 0.045, 31)


def s_cristiano(sc, dur):
    """Le llueven balones y los remata todos; el contador se planta en +150."""
    t = T["cristiano"]
    p = cr7()
    base = Vector((0, Y, 0))
    p.expresion(1, "grito")
    fc = F(t["ciento"])
    golpes = [f if f + 5 != fc and f + 6 != fc else fc - 6 for f in (6, 20, 34, 48)]      # que caiga antes del corte, no se quede colgado
    golpes = [f for f in golpes if f < F(t["ciento"] + 0.35)]
    for i, f in enumerate(golpes):
        if f > 8:
            cabezazo(p, f, base, 0.55, math.pi)
        else:
            key(p.root, 1, location=base + Vector((0, 0, 0.4)), rotation_euler=(0, 0, math.pi))
            aire(p, 1, 1.2)
            key(p.root, f, location=base + Vector((0, 0, 0.55)), rotation_euler=(0, 0, math.pi))
            key(p.root, f + 5, location=base, rotation_euler=(0, 0, math.pi))
        s = 1 if i % 2 else -1
        z = 0.55 + FRENTE
        b = balon((0, 0, 0), 0.17)
        b.name = f"pelota{i}"
        f0 = max(1, f - 11)
        for ff, q in ((1, (s * 3.4, Y + 1.0, -9)), (f0 - 1, (s * 3.4, Y + 1.0, -9)), (f0, (s * 2.6, Y + 1.5, z + 1.3)), (f, (0, Y + 0.7, z)),
                      (f + 7, (-s * 1.6, -2.6, z - 0.7)), (f + 11, (-s * 3.4, 0.5, z - 1.4)), (f + 12, (0, 0, -9))):
            if ff >= 1:
                key(b, ff, location=Vector(q), rotation_euler=(0.4 * ff, 0, 0.2 * ff))
    ff = golpes[-1] + 9
    p.reposo(ff)
    p.pose(ff + 5, shoulders=((0.35, 0.75), (0.35, -0.75)), elbows=(-0.05, -0.05), lean=-0.06)
    p.expresion(ff, "feliz")
    p.cabeza(ff, 0.0, -0.1)
    contador("goles", ("40", "80", "115", "140", "+150"), 6, F(t["ciento"] + 0.2), (0, Y - 0.6, 4.25), 0.72)
    confeti_desde((0, Y - 0.3, 0), 2.4, 4.6, 90, F(t["ciento"] + 0.2), F(dur) + 24, 652)
    campo(botes=[(t["ciento"], 99, 0.16)], porteria=False)
    fc = F(t["ciento"])
    cm = _planos(sc, [(24, [(1, (0.6, -2.0, 1.3), (0.0, Y, 2.35)), (fc - 1, (-0.4, -1.8, 1.4), (0.0, Y, 2.4))]),
                      (28, [(fc, (-0.2, -1.4, 1.5), (0.0, Y, 2.5)), (F(dur), (0.1, -1.8, 1.55), (0.0, Y, 2.45))])])
    for i, f in enumerate(golpes):
        temblor(cm, f, 4, 0.03, 40 + i)


def s_klose(sc, dur):
    """Klose baja de una nube; en «rey» le cae la corona; en «siete», el número de oro."""
    t = T["klose"]
    fr, fs = F(t["rey"]), F(t["siete"])
    p = klose()
    base = Vector((0, Y, 0))
    n = nube("trono", (0, Y - 0.1, 3.2), 0.9)
    for f, z in ((1, 1.25), (F(0.9), 0.0)):
        key(n, f, location=Vector((0, Y - 0.05, z - 0.05)))
        key(p.root, f, location=base + Vector((0, 0, z + 0.32)), rotation_euler=(0, 0, math.pi))
    key(n, F(dur) + 3, location=Vector((0, Y - 0.05, 0.0)))
    key(p.root, F(dur) + 3, location=base + Vector((0, 0, 0.37)), rotation_euler=(0, 0, math.pi))
    jarras(p, 1)
    p.expresion(1, "picaro")
    p.expresion(fr + 5, "sorpresa")
    p.cabeza(fr, 0.0, 0.0)
    p.cabeza(fr + 4, 0.0, 0.15)
    p.cabeza(fr + 9, 0.0, 0.0)
    p.expresion(fs, "feliz")
    k = corona("corona", (0, 0, 0), 1.45)
    z = 0.76                                          # sobre la coronilla, en coordenadas del cuello
    k.parent = p.neck
    for f, dz in ((1, 5.0), (fr - 5, 5.0), (fr + 3, 0.0), (fr + 5, 0.07), (fr + 7, 0.0)):
        key(k, f, location=Vector((0, 0.02, z + dz)))
    o = numero("siete", "7", (-1.05, Y - 0.1, 2.35), 1.5, oro_m())
    aparecer(o, fs)
    confeti_desde((0, Y - 0.3, 0), 2.6, 4.6, 110, fr, F(dur) + 24, 653)
    campo(botes=[(t["rey"], 99, 0.18)], porteria=False)
    fk = F(t["klose"])
    cm = _planos(sc, [(28, [(1, (0.5, -1.8, 1.1), (0.0, Y, 2.55)), (F(0.9), (0.3, -2.2, 1.2), (0.0, Y, 1.9)),
                            (fk - 1, (0.2, -2.3, 1.3), (0.0, Y, 1.9))]),
                      (30, [(fk, (-0.35, -2.4, 1.3), (-0.05, Y, 1.75)), (F(dur), (-0.1, -1.9, 1.45), (-0.3, Y, 1.85))])])
    temblor(cm, fr + 3, 6, 0.04, 51)
    temblor(cm, fs + 2, 5, 0.03, 52)


def s_cinco(sc, dur):
    """Cinco centros y cinco cabezazos a la red; cada gol suma uno en el marcador de oro."""
    t = T["cinco"]
    p = klose()
    base = Vector((0.0, -7.4, 0))
    f0, f1 = 8, F(t["los"] + 0.1)
    paso = (f1 - f0) / 4
    p.expresion(1, "grito")
    p.reposo(1)
    key(p.root, 1, location=base + Vector((0, 0, 0.2)), rotation_euler=(0, 0, 0.0))
    g = portero((0.0, Y_GOL + 0.4, 0), math.pi)
    g.expresion(1, "sorpresa")
    z = 0.5 + FRENTE * 1.84 / 1.87
    fines = [(-1.7, 2.6), (1.7, 0.6), (-1.6, 0.5), (1.6, 2.7), (0.0, 2.95)]
    for i in range(5):
        f = round(f0 + paso * i)
        cabezazo(p, f, base, 0.5, 0.0)
        s = 1 if i % 2 else -1
        fx, fz = fines[i]
        b = balon((0, 0, 0), 0.17)
        b.name = f"pelota{i}"
        fi = max(1, f - 9)
        reposo = Vector((fx * 0.9 + 0.1 * i, Y_GOL - 0.9, 0.17))
        claves = [(fi, (s * 2.6, -6.2, z + 1.2)), (f, (0.0, base.y - 0.7, z)), (f + 6, (fx, Y_GOL - 0.95, fz)),
                  (f + 13, tuple(reposo)), (F(dur) + 3, tuple(reposo))]
        if fi > 1:
            claves = [(1, (s * 3, -6, -9)), (fi - 1, (s * 3, -6, -9))] + claves
        for ff, q in claves:
            key(b, ff, location=Vector(q), rotation_euler=(0.4 * min(ff, f + 13), 0, 0.2 * min(ff, f + 13)))
        lado = -1 if fx < 0 else 1
        key(g.root, f + 1, location=Vector((0, Y_GOL + 0.4, 0)), rotation_euler=(0, 0, math.pi))
        key(g.root, f + 5, location=Vector((-0.45 * lado, Y_GOL + 0.4, 0.18)), rotation_euler=(0, 0.25 * lado, math.pi))
        g.pose(f + 5, shoulders=((-0.3, 1.9), (-0.3, -1.9)), elbows=(-0.2, -0.2))
        red_ondea(f + 6)
    m = oro_m()
    for i in range(5):
        o = numero(f"n{i + 1}", str(i + 1), (0, -8.6, 4.15), 1.05, m)
        fa = round(f0 + paso * i) + 5
        fb = round(f0 + paso * (i + 1)) + 5
        if i < 4:
            for f, h in ((1, True), (fa, False), (fb, True)):
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f)
        else:
            aparecer(o, fa)
    fc = max(F(t["cabeza"]), f1 + 9)
    key(o, fc - 1, location=o.location)               # en el primer plano, el 5 se pone al lado de la cara
    key(o, fc, location=Vector((-0.66, -7.3, 2.3)))
    key(g.root, fc - 1, location=g.root.location)
    key(g.root, fc, location=Vector((0, Y_GOL, -12)))
    key(p.root, fc - 1, location=base, rotation_euler=(0, 0, 0))
    key(p.root, fc, location=Vector((0.3, -7.2, 0)), rotation_euler=(0, 0, math.pi))
    p.pose(fc, shoulders=((0.05, 0.12), (-2.2, -0.75)), elbows=(-0.2, -1.6))      # se señala la cabeza
    p.expresion(fc, "picaro")
    p.cabeza(fc, 0.0, 0.0)
    campo(botes=[(0.4, 99, 0.16)])
    cm = _planos(sc, [(24, [(1, (-0.9, -3.6, 1.9), (0.0, -8.8, 2.45)), (fc - 1, (0.7, -3.4, 2.0), (0.0, -8.8, 2.45))]),
                      (32, [(fc, (0.3, -3.9, 1.6), (0.0, -7.2, 1.75)), (F(dur), (0.1, -4.3, 1.6), (0.0, -7.2, 1.75))])])
    for i in range(5):
        temblor(cm, round(f0 + paso * i) + 6, 4, 0.03, 60 + i)


def s_cierre(sc, dur):
    """Los tres miran un balón que baja del cielo y saltan a por él a la vez."""
    t = T["cierre"]
    a, b, c = messi(), cr7(), klose()
    fs = F(max(0.7, t["cabeza"] - 0.1))
    for p, x, k in ((a, 0.98, 0.45), (b, 0.0, 0.8), (c, -0.98, 0.6)):
        base = Vector((x, Y - (0.15 if p is b else 0), 0))
        yaw = math.pi + 0.15 * (1 if x > 0 else -1 if x < 0 else 0)
        de_pie(p, base, yaw)
        p.expresion(1, "sorpresa")
        p.cabeza(1, 0.0, -0.45)
        p.cabeza(fs + 3, 0.0, -0.4)
        salto(p, fs, fs + 12, base, k, yaw, f_fin=F(dur) + 4)
        p.expresion(fs, "grito")
    pelota([(1, (0.0, Y + 0.6, 4.1)), (fs + 12, (0.0, Y + 0.6, 3.72)), (F(dur) + 4, (0.0, Y + 0.6, 3.6))], 0.2)
    campo(botes=[(0.5, 99, 0.16)], porteria=False)
    cm = _planos(sc, [(24, [(1, (0.25, -1.4, 0.9), (0.0, Y, 2.65)), (fs - 1, (0.15, -1.6, 0.95), (0.0, Y, 2.6))]),
                      (24, [(fs, (0.0, -1.3, 1.2), (0.0, Y, 2.65)), (F(dur), (-0.1, -1.0, 1.4), (0.0, Y, 2.8))])])
    temblor(cm, fs + 1, 5, 0.03, 71)


ESCENAS = {"gancho": s_gancho, "messi": s_messi, "final": s_final, "cristiano": s_cristiano, "klose": s_klose,
           "cinco": s_cinco, "cierre": s_cierre}
TOMAS = {"gancho": [(0.0, 0.30, "pie", "messi", {"giro": 0.6}), (0.30, 9.0, "base")],      # arranca con el zapatazo
         "messi": [(1.9, 2.75, "lateral", "messi")],                      # el muro cae con el contador a la vista
         "final": [(0.55, 1.45, "lateral", "messi")],                    # el cabezazo, de lado
         "cinco": [(1.62, 2.967, "lateral", "klose")]}
ROTULOS = {
    "gancho": [("¡NO VALE!", "rojo", T["gancho"]["solo"], T["gancho"]["cabeza"] - 0.35),
               ("SOLO DE CABEZA", "amarillo", T["gancho"]["cabeza"] - 0.25, None)],
    "messi": [("937 GOLES", "blanco", T["messi"]["novecientos"], T["messi"]["treinta"] - 0.1),
              ("UNOS 30", "rojo", T["messi"]["treinta"], None)],
    "final": [("FINAL DE 2009", "blanco", T["final"]["uno"], T["final"]["champions"] - 0.1),
              ("¡DE CABEZA!", "amarillo", T["final"]["champions"], None)],
    "cristiano": [("CRISTIANO", "blanco", 0.15, T["cristiano"]["ciento"] - 0.1),
                  ("MÁS DE 150", "amarillo", T["cristiano"]["ciento"], None)],
    "klose": [("EL REY", "blanco", T["klose"]["rey"], T["klose"]["siete"] - 0.1),
              ("KLOSE: 7", "amarillo", T["klose"]["siete"], None)],
    "cinco": [("MUNDIAL 2002", "blanco", T["cinco"]["dosmildos"], T["cinco"]["los"] - 0.1),
              ("¡LOS 5!", "amarillo", T["cinco"]["los"], None)],
    "cierre": [("¿QUIÉN?", "amarillo", 0.15, None)],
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
