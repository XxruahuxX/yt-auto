"""«El gol de falta que parecía imposible»: Roberto Carlos contra Francia (Torneo de Francia, Lyon, 3-jun-1997,
Brasil 1-1 Francia).

Mismo formato que el 104 (video_escorpion.py): jugada legendaria en un estadio, caricaturas, rótulos y pregunta final.

Escenas: gancho (la trayectoria completa vista desde arriba, con estela), contexto (marcador y «1997»), carrerilla
(«35 m» y Roberto Carlos que se aleja del balón), disparo (golpea con el exterior y el balón sale muy abierto),
curva (gira y entra junto al palo), barthez (ni se mueve), ciencia (la espiral de los físicos) y cierre.

Caricaturas (parodia); jugadores genéricos; sin escudos ni logos.

Uso: python -m ytauto.b3d.video_falta SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_falta --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/106_falta_roberto_carlos.yaml (tiempos medidos con Whisper; +0,15 s)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# ------------------------------------------------------------------ datos (comprobados el 9-dic-2026)
# 3-jun-1997, Torneo de Francia (Lyon), Brasil 1-1 Francia. Falta desde unos 30-35 m con el exterior de la zurda; el
# balón sale por fuera de la barrera y se cierra hasta entrar junto al palo; Barthez no se mueve. 2010: Dupeux, Le Goff,
# Quéré y Clanet (École Polytechnique, New Journal of Physics) explican la «espiral» del balón que gira.
AMARILLO_B, AZUL_B, VERDE_B = (252, 214, 30), (20, 60, 160), (0, 140, 70)
AZUL_F, ROJO_F, BLANCO = (24, 44, 130), (210, 30, 45), (246, 246, 250)
HINCHAS = [AZUL_F, BLANCO, ROJO_F, AMARILLO_B, AZUL_F, BLANCO]
ASIENTOS = ((40, 60, 140), (232, 232, 236), (190, 40, 50))
GY = -11.0
P0 = (0.6, 24.0, 0.11)                       # balón en el punto de la falta (35 m)
CURVA = [(0.6, 24.0, 0.11), (-5.0, 13.0, 1.9), (-10.5, -3.0, 1.6), (-3.25, -11.05, 0.95)]
RED = (-2.9, -12.6, 0.55)

if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .escenario import balon
    from .famosos import gafas
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _mat, de_pie, fiesta, numero, oro_m, yo
    from .video_maldicion import aparecer, confeti_desde, oculto, temblor
    from .video_penalti import FPS, F, vida, chute, celebrar
    from .video_temblor import _caja, _vacio, _alto, camara, guardia, jarras, manos_cabeza, marcador, mirar_a

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


# ------------------------------------------------------------------ personajes
def roberto_carlos(n="rc"):
    p = Personaje(n, kit=AMARILLO_B, num="6", pelo="rapado", pelo_col=(24, 18, 14), piel=(150, 100, 70),
                  ojos=(46, 30, 20), pantalon=AZUL_B, medias=BLANCO, ribete=VERDE_B).build()
    return _alto(p, 1.68)


def frances(n="fr", num="4", pelo="raya", pelo_col=(60, 40, 26), piel=(232, 190, 156)):
    p = Personaje(n, kit=AZUL_F, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=(60, 80, 110),
                  pantalon=BLANCO, medias=ROJO_F, ribete=BLANCO).build()
    return _alto(p, 1.82)


def barthez(n="barthez"):
    p = Personaje(n, kit=(60, 64, 74), num="16", pelo="calvo", pelo_col=(30, 30, 30), piel=(240, 200, 170),
                  ojos=(70, 90, 110), pantalon=(40, 42, 50), medias=(60, 64, 74), guantes=True,
                  ribete=(240, 240, 240)).build()
    return _alto(p, 1.80)


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def planos(sc, tomas, temblores=()):
    """Cortes secos (regla del 13-dic): tomas = [(lente, [(f, pos, mira), ...])]."""
    claves, lentes = [], []
    for k, (lente, cl) in enumerate(tomas):
        if k:
            sc.timeline_markers.new(f"corte{cl[0][0]}", frame=cl[0][0])
        claves += cl
        lentes += [(cl[0][0], lente), (cl[-1][0], lente)]
    cm = camara(sc, "c1", claves, lens=tomas[0][0])
    for f, v in lentes:
        cm.data.lens = v
        cm.data.keyframe_insert("lens", frame=f)
    for f, n, a in temblores:
        temblor(cm, f, n, a, f % 7 + 1)
    return cm


def pos_balon(s):
    return bezier(u_de(min(max(s, 0.0), 1.0)))


# ------------------------------------------------------------------ la trayectoria
def bezier(u, pts=CURVA):
    a, b, c, d = (Vector(p) for p in pts)
    v = 1 - u
    return a * v ** 3 + b * 3 * v * v * u + c * 3 * v * u * u + d * u ** 3


def u_de(s):
    """Reparte el vuelo de forma no lineal: rápido al principio y algo más lento en la curva final."""
    return 1 - (1 - s) ** 1.35


def vuelo_balon(b, f0, f1, s0=0.0, s1=1.0):
    """Balón por la curva entre las fracciones s0 y s1 del vuelo, del fotograma f0 al f1."""
    for f in range(f0, f1 + 1):
        s = s0 + (s1 - s0) * (f - f0) / max(1, f1 - f0)
        key(b, f, location=bezier(u_de(s)), rotation_euler=(-s * 30, s * 6, s * 14))
    b["lineal"] = True


def a_la_red(b, f0, n=10):
    p0, p1 = bezier(1.0), Vector(RED)
    for k in range(n + 1):
        key(b, f0 + k, location=p0.lerp(p1, k / n) + Vector((0, 0, -0.3 * (k / n) ** 2)))


def estela(nombre, s_desde, s_hasta, t_desde, t_hasta, n=46, r=0.09):
    """Puntos dorados a lo largo de la curva que aparecen al paso del balón."""
    m = oro_m()
    for i in range(n):
        s = s_desde + (s_hasta - s_desde) * i / (n - 1)
        p = bezier(u_de(s))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=tuple(p), segments=12, ring_count=8)
        o = bpy.context.active_object
        o.name = f"{nombre}{i}"
        o.data.materials.append(m)
        aparecer(o, F(t_desde + (t_hasta - t_desde) * i / (n - 1)), 1.0)


def barrera(n=4, y=14.85, x0=-0.2):
    js = []
    for i in range(n):
        p = frances(f"barrera{i}", str(4 + i), pelo=("raya", "rapado", "pinchos", "raya")[i % 4],
                    pelo_col=((60, 40, 26), (24, 18, 14), (90, 60, 30), (40, 28, 20))[i % 4],
                    piel=((232, 190, 156), (150, 100, 70), (236, 196, 164), (200, 150, 110))[i % 4])
        loc = Vector((x0 + 0.55 * i, y, 0))
        p.place(tuple(loc), mirar_a(loc, P0), 1)
        p.pose(1, shoulders=((-0.6, -0.2), (-0.6, 0.2)), elbows=(-1.6, -1.6))       # manos delante
        p.expresion(1, "sorpresa", 0.5)
        js.append((p, loc))
    return js


def salto_barrera(js, f):
    for p, loc in js:
        y = mirar_a(loc, P0)
        key(p.root, f - 2, location=loc, rotation_euler=(0, 0, y))
        key(p.root, f + 4, location=loc + Vector((0, 0, 0.45)), rotation_euler=(0, 0, y))
        key(p.root, f + 10, location=loc, rotation_euler=(0, 0, y))


def portero(f_mira=None):
    g = barthez()
    base = Vector((0.4, -10.5, 0))
    g.place(tuple(base), mirar_a(base, P0), 1)
    guardia(g, 1)
    g.expresion(1, "picaro")
    return g, base


# ------------------------------------------------------------------ escenas (tiempos: Whisper + 0,15)
def s_gancho(sc, dur):
    """Fotograma 0: el balón ya en el aire, saliendo muy abierto (cámara persiguiéndolo); en «imposible» corte al
    portero y la barrera que lo ven irse fuera; en «volvió» (3,3) corte detrás de la portería: se cierra y entra."""
    b = balon(P0)
    s0, f1 = 0.12, F(3.33)
    vuelo_balon(b, 1, f1, s0, 1.0)
    a_la_red(b, f1 + 1)
    estela("estela", 0.0, 1.0, 0.0, 3.33, n=60, r=0.16)
    vt.red_sacude(f1 + 2)
    js = barrera()
    g, base = portero()
    rc = roberto_carlos()
    lr = Vector(P0) + Vector((0.35, 0.55, -0.11))
    rc.place(tuple(lr), mirar_a(lr, (0.0, GY)), 1)
    rc.pose(1, hips=(0.0, -1.3), knees=(0.1, 0.3), shoulders=((-0.2, 0.9), (0.2, -0.9)), elbows=(-0.4, -0.4), lean=-0.2)
    rc.expresion(1, "grito")
    vida(rc, dur, 4001)
    estadio(brazos=0.5, botes=[(3.4, 99, 0.2)])
    S = lambda t: s0 + (1 - s0) * F(t) / f1
    fa, fb = F(1.0), F(2.55)
    def chase(f):
        q = pos_balon(S(f / FPS))
        d = (pos_balon(S(f / FPS) + 0.03) - q).normalized()
        return tuple(q - d * 2.4 + Vector((0.5, 0, 0.55))), tuple(q + d * 4.0 + Vector((0, 0, -0.2)))
    t1 = [(f, *chase(f)) for f in range(1, fa, 3)] + [(fa - 1, *chase(fa - 1))]
    t2 = [(fa, (1.6, -6.0, 1.6), tuple(pos_balon(S(fa / FPS)))), (fb - 1, (1.4, -6.3, 1.6), tuple(pos_balon(S((fb - 1) / FPS))))]
    t3 = [(fb, (2.2, GY - 3.0, 1.5), (-4.0, -6.0, 1.2)), (F(dur), (1.8, GY - 2.6, 1.5), (-3.2, -8.0, 1.0))]
    planos(sc, [(28, t1), (32, t2), (26, t3)], temblores=[(2, 6, 0.05), (f1 + 2, 8, 0.07)])


def s_contexto(sc, dur):
    marcador((0.0, -15.5, 0), 0.0, [(0.0, "TORNEO DE FRANCIA", "BRASIL - FRANCIA")], w=4.2, h=2.2, alto=3.2)
    n = numero("anio", "1997", (0.0, -9.0, 2.6), 0.9, oro_m())
    aparecer(n, F(0.81))
    key(n, F(2.1), location=(0.0, -9.0, 2.6))
    key(n, F(2.29), location=(0.0, -9.0, 4.9))
    rc, fr = roberto_carlos(), frances("fr_c", "10")
    lr, lf = Vector((0.9, -7.0, 0)), Vector((-0.9, -7.0, 0))
    for p, l, t, s in ((rc, lr, 2.29, 4011), (fr, lf, 2.91, 4012)):
        y = mirar_a(l, (0.0, 0.0))
        p.place(tuple(l), y, 1)
        p.reposo(1)
        oculto(p.root, F(t))
        p.place(tuple(l), y, F(t))
        aparecer(p.root, F(t), p.root.scale[0])
        p.expresion(1, "picaro")
        jarras(p, F(t) + 6)
        vida(p, dur, s)
    estadio(brazos=0.35)
    camara(sc, "c1", [(1, (0.0, 1.5, 3.4), (0.0, -9.5, 2.0)),
                      (F(2.0), (0.0, 0.0, 3.0), (0.0, -9.5, 2.2)),
                      (F(dur), (0.0, -1.5, 2.6), (0.0, -8.0, 1.5))], lens=28)


def s_carrerilla(sc, dur):
    """Balón en el suelo, barrera al fondo, «35 m»; Roberto Carlos se aleja muchos pasos hacia atrás."""
    b = balon(P0)
    js = barrera()
    g, base = portero()
    n = numero("n35", "35 m", (-1.2, 19.0, 2.6), 0.9, oro_m(), yaw=0.0)
    aparecer(n, F(0.87))
    key(n, F(2.0), location=(-1.2, 19.0, 2.6))
    key(n, F(2.13), location=(-1.2, 19.0, -3.0))
    rc = roberto_carlos()
    l0 = Vector(P0) + Vector((0.2, 0.7, -0.11))
    y = mirar_a(l0, P0)
    rc.place(tuple(l0), y, 1)
    rc.reposo(1)
    rc.expresion(1, "picaro")
    rc.cabeza(F(2.2), 0.0, -0.25, 0.0)
    # se aleja de espaldas, mirando el balón (pasos cortos con bote)
    f0, f1 = F(2.77), F(dur) + 2
    lf = l0 + Vector((0.9, 6.0, 0))
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        q = l0.lerp(lf, u)
        fase = 2 * math.pi * 2.0 * (f - f0) / FPS
        key(rc.root, f, location=q + Vector((0, 0, 0.04 * abs(math.sin(fase)))), rotation_euler=(0, 0, y))
        rc.zancada(f, fase, 0.35)
    rc.expresion(F(3.1), "enfadado")
    vida(rc, dur, 4021)
    estadio(brazos=0.4)
    pb = Vector(P0)
    planos(sc, [
        (40, [(1, tuple(pb + Vector((-0.9, -1.3, 0.35))), tuple(pb + Vector((0.2, 0.6, 0.35)))),          # balón y botas
              (F(0.85), tuple(pb + Vector((-0.8, -1.1, 0.4))), tuple(pb + Vector((0.2, 0.6, 0.4))))]),
        (26, [(F(0.85) + 1, (2.2, 31.0, 2.4), (0.0, 16.0, 1.0)), (F(2.1), (2.4, 31.5, 2.5), (0.0, 16.0, 1.2))]),
        (36, [(F(2.1) + 1, tuple(l0 + Vector((0.4, -2.4, 1.55))), tuple(l0 + Vector((0, 0, 1.5)))),         # su cara
              (F(2.75), tuple(l0 + Vector((0.4, -2.2, 1.55))), tuple(l0 + Vector((0, 0, 1.5))))]),
        (28, [(F(2.75) + 1, tuple(pb + Vector((3.5, -1.5, 1.4))), tuple(l0 + Vector((0.4, 2.5, 0.9)))),
              (F(dur), tuple(pb + Vector((4.2, 0.5, 1.5))), tuple(lf + Vector((0, 0, 0.9))))]),
    ])


def s_disparo(sc, dur):
    """Carrera, golpe con el exterior de la zurda y el balón que sale muy abierto (primera mitad del vuelo)."""
    b = balon(P0)
    js = barrera()
    g, base = portero()
    rc = roberto_carlos()
    lk = Vector(P0) + Vector((0.35, 0.55, -0.11))
    y = mirar_a(lk, (0.0, GY))
    l_ini = lk + Vector((0.9, 6.0, 0))
    rc.expresion(1, "enfadado")
    rc.correr(1, F(0.95), l_ini, lk, yaw=y, pasos_s=3.0)
    f_k = F(1.11)
    chute(rc, f_k - 3, tuple(lk), y)
    rc.expresion(f_k, "grito")
    key(b, 1, location=P0)
    key(b, f_k, location=P0)
    vuelo_balon(b, f_k + 1, F(dur) + 2, 0.0, 0.55)
    estela("estela_d", 0.0, 0.55, 1.15, dur, n=34, r=0.12)
    salto_barrera(js, f_k + 8)
    vida(rc, dur, 4031, skip=[(0.5, 2.0)])
    estadio(brazos=0.45, botes=[(1.2, 99, 0.12)])
    pb = Vector(P0)
    fc = F(0.8)
    planos(sc, [
        (30, [(f, tuple(l_ini.lerp(lk, min(1.0, f / F(0.95))) + Vector((3.0, -1.0, 1.2))),
               tuple(l_ini.lerp(lk, min(1.0, f / F(0.95))) + Vector((0, 0, 0.9)))) for f in list(range(1, fc - 1, 3)) + [fc - 1]]),
        (50, [(fc, tuple(pb + Vector((1.25, -0.9, 0.25))), tuple(pb + Vector((0.15, 0.2, 0.1)))),         # el exterior
              (F(1.6), tuple(pb + Vector((1.15, -0.8, 0.25))), tuple(pb + Vector((0.1, 0.1, 0.1))))]),
        (28, [(F(1.6) + 1, tuple(pb + Vector((1.2, 5.0, 2.2))), tuple(pos_balon(0.3))),
              (F(2.75), tuple(pb + Vector((0.6, 4.0, 2.4))), tuple(pos_balon(0.45)))]),
        (24, [(F(2.75) + 1, (5.0, 6.0, 9.0), (-6.5, 9.0, 0.5)), (F(dur), (4.5, 4.0, 9.5), (-7.5, 6.0, 0.5))]),
    ], temblores=[(f_k, 6, 0.04)])


def s_curva(sc, dur):
    """Desde detrás de la portería: el balón llega muy abierto, gira de repente y entra junto al palo."""
    b = balon(bezier(u_de(0.55)))
    f_in = F(1.75)
    vuelo_balon(b, 1, f_in, 0.55, 1.0)
    a_la_red(b, f_in + 1)
    estela("estela_c", 0.55, 1.0, 0.0, 1.75, n=28, r=0.11)
    vt.red_sacude(f_in + 2)
    g, base = portero()
    g.mirar(1, 0.3, 0.1)
    g.expresion(F(1.8), "sorpresa")
    vida(g, dur, 4041, skip=[(0.0, 2.5)])
    js = barrera()
    estadio(brazos=0.6, botes=[(1.9, 99, 0.2)])
    camara(sc, "c1", [(1, (-6.5, -15.5, 2.6), (-4.0, -3.0, 1.2)),
                      (F(1.4), (-6.0, -15.5, 2.4), (-3.6, -8.0, 1.0)),
                      (F(dur), (-5.6, -15.2, 2.2), (-3.0, -11.0, 0.9))], lens=26)


def s_barthez(sc, dur):
    """Barthez, quieto como una estatua; el balón ya está en la red detrás."""
    g, base = portero()
    g.expresion(1, "sorpresa")
    g.mirar(1, 0.4, 0.0)
    g.cabeza(F(0.6), 0.0, 0.0, 0.0)
    g.parpadeo(F(1.05), 6)
    b = balon(RED)
    estadio(brazos=0.6, botes=[(0.0, 99, 0.2)])
    camara(sc, "c1", [(1, (0.6, -6.8, 1.6), (0.4, -10.5, 1.45)),
                      (F(dur), (0.55, -7.6, 1.55), (0.4, -10.5, 1.45))], lens=32)


def s_ciencia(sc, dur):
    """La espiral: el balón dibuja una espiral de puntos en el césped; Roberto Carlos con gafas de científico."""
    m = oro_m()
    c = Vector((0.0, -6.0, 0.06))
    n = 60
    for i in range(n):
        a = 4.2 * math.pi * i / n
        r = 1.55 * (1 - i / n) ** 1.2 + 0.06
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(c.x + r * math.cos(a), c.y + r * math.sin(a),
                                                                    0.08), segments=12, ring_count=8)
        o = bpy.context.active_object
        o.data.materials.append(m)
        aparecer(o, F(0.3 + 2.4 * i / n), 1.0)
    b = balon()
    for f in range(F(0.3), F(2.7) + 1):
        i = (f - F(0.3)) / (F(2.7) - F(0.3)) * n
        a = 4.2 * math.pi * i / n
        r = 1.55 * max(0.0, 1 - i / n) ** 1.2 + 0.06
        key(b, f, location=(c.x + r * math.cos(a), c.y + r * math.sin(a), 0.2), rotation_euler=(f * 0.3, 0, 0))
    b["lineal"] = True
    rc = roberto_carlos()
    gafas(rc)
    l = Vector((1.5, -6.9, 0))
    de_pie(rc, l, mirar_a(l, (0.0, 0.0)))
    rc.expresion(1, "picaro")
    rc.pose(F(1.4), shoulders=((0.05, 0.12), (-1.2, -0.6)), elbows=(-0.2, -0.1))         # señala la espiral
    rc.cabeza(F(1.4), -0.4, -0.3, 0.0)
    rc.cabeza(F(3.05), 0.0, 0.0, 0.0)
    rc.reposo(F(3.05))
    rc.expresion(F(3.05), "feliz")
    yo(rc, F(3.2), "R")
    vida(rc, dur, 4061)
    estadio(brazos=0.3)
    planos(sc, [
        (26, [(1, (0.2, -4.0, 5.2), (0.0, -6.0, 0.0)), (F(1.25), (0.3, -4.3, 5.0), (0.0, -6.0, 0.0))]),     # espiral
        (36, [(F(1.25) + 1, tuple(l + Vector((-0.6, 2.3, 1.6))), tuple(l + Vector((0, 0, 1.55)))),         # gafas
              (F(2.6), tuple(l + Vector((-0.5, 2.1, 1.6))), tuple(l + Vector((0, 0, 1.55))))]),
        (28, [(F(2.6) + 1, (-1.0, -1.8, 1.4), (0.5, -6.3, 0.8)), (F(dur), (-0.6, -1.5, 1.5), (0.6, -6.4, 0.9))]),
    ])


def s_cierre(sc, dur):
    rc = roberto_carlos()
    l = Vector((0.0, -6.0, 0))
    de_pie(rc, l, mirar_a(l, (0.0, 0.0)))
    rc.expresion(1, "picaro")
    jarras(rc, F(0.4))
    q = numero("interroga", "?", (-0.85, -6.3, 2.0), 1.0, oro_m())
    aparecer(q, F(0.27))
    for f in range(F(0.27) + 8, F(dur) + 2, 4):
        key(q, f, location=(-0.85, -6.3, 2.0 + 0.05 * math.sin(f / 5)),
            rotation_euler=(math.pi / 2, 0, math.pi + 0.25 * math.sin(f / 7)))
    yo(rc, F(1.81), "R")
    rc.expresion(F(1.85), "feliz")
    vida(rc, dur, 4071)
    estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (-0.3, -2.7, 1.6), (-0.3, -6.0, 1.55)),
                      (F(dur), (-0.3, -3.0, 1.6), (-0.3, -6.0, 1.6))], lens=30)


ESCENAS = {"gancho": s_gancho, "contexto": s_contexto, "carrerilla": s_carrerilla, "disparo": s_disparo,
           "curva": s_curva, "barthez": s_barthez, "ciencia": s_ciencia, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("IMPOSIBLE", "amarillo", 1.0, 2.5), ("¡Y VOLVIÓ!", "verde", 3.3, None)],
    "contexto": [("FRANCIA 1997", "blanco", 0.8, 2.25), ("BRASIL - FRANCIA", "amarillo", 2.29, None)],
    "carrerilla": [("35 METROS", "amarillo", 0.85, 2.1), ("ROBERTO CARLOS", "blanco", 2.13, None)],
    "disparo": [("EXTERIOR DE LA ZURDA", "amarillo", 1.1, 2.3), ("MUY ABIERTO", "rojo", 2.79, None)],
    "curva": [("¡GIRA!", "amarillo", 0.85, 1.45), ("¡GOL!", "verde", 1.75, None)],
    "barthez": [("NI SE MUEVE", "rojo", 0.6, None)],
    "ciencia": [("FÍSICA", "blanco", 1.3, 3.0), ("NO FUE SUERTE", "amarillo", 3.05, None)],
    "cierre": [("¿LA MEJOR FALTA?", "amarillo", 0.25, None)],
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
