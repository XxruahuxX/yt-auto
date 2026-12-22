"""«Este gol lo marcó... con la mano»: la mano de Dios de Maradona (Mundial 1986, cuartos de final, Estadio
Azteca, 22-jun-1986, Argentina 2-1 Inglaterra).

Mismo armazón que el 104 (video_escorpion.py). Gancho desde el fotograma 0 (regla del 11-dic): la jugada ya
congelada en el aire y la cámara girando.

Escenas: gancho (Maradona y el portero en el aire, el balón entra), azteca (marcador 0-0, «1986»), salto (minuto 51:
el balón cae, los dos saltan; el portero, mucho más alto), mano (la mete con la mano; el árbitro da el gol), dios
(«la mano de Dios»: brazo al cielo), siglo (cuatro minutos después: regatea a medio equipo y marca), campeon (2-1 y
la copa) y cierre (¿trampa o genialidad?).

Caricaturas (parodia): Maradona bajito, rizos negros, el 10; jugadores genéricos; sin escudos ni logos. En aquel
partido Argentina jugó de azul.

Uso: python -m ytauto.b3d.video_mano SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_mano --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/127_mano_de_dios.yaml (tiempos medidos con Whisper; +0,15 s)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None


# ------------------------------------------------------------------ datos (comprobados el 11-dic-2026)
# 22-jun-1986, Estadio Azteca, cuartos de final: Argentina 2-1 Inglaterra. Minuto 51: la mano (Maradona salta con
# Peter Shilton, unos 20 cm más alto); minuto 55: el «gol del siglo». Argentina, campeona del Mundial 1986
# (FIFA, UEFA, ESPN, Wikipedia).
AZUL_A, NEGRO = (34, 64, 150), (22, 22, 28)
CELESTE, BLANCO, MARINO, ROJO = (110, 180, 235), (246, 246, 248), (24, 32, 70), (200, 20, 40)
HINCHAS = [CELESTE, BLANCO, ROJO, MARINO, CELESTE, BLANCO]
ASIENTOS = ((40, 110, 70), (232, 232, 236), (40, 110, 70))
GY = -11.0
BASE = Vector((0.0, -10.2, 0)) if bpy is not None else None   # el portero, delante de la línea, mira a +y
YAW = math.pi

if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .escenario import balon
    from .famosos import rayas
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _mat, fiesta, numero, oro_m
    from .video_maldicion import aparecer, confeti_desde, oculto, temblor, copa_mundo
    from .video_penalti import FPS, F, vida, chute, celebrar
    from .video_temblor import _alto, camara, jarras, marcador, mirar_a
    from .video_escorpion import juez as _juez_bandera, balon_bombeado

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


# ------------------------------------------------------------------ personajes
def maradona(n="diego", albiceleste=False):
    kit = CELESTE if albiceleste else AZUL_A
    p = Personaje(n, kit=kit, num="10", pelo="rizos", pelo_col=(16, 12, 10), piel=(214, 164, 124),
                  ojos=(40, 26, 16), pantalon=NEGRO, medias=kit if not albiceleste else BLANCO,
                  ribete=BLANCO).build()
    if albiceleste:
        rayas(p, CELESTE, BLANCO)
    return _alto(p, 1.62)


def portero(n="portero"):
    p = Personaje(n, kit=(150, 156, 166), num="1", pelo="raya", pelo_col=(110, 80, 50), piel=(240, 204, 178),
                  ojos=(70, 90, 120), pantalon=(40, 40, 46), medias=(150, 156, 166), guantes=True,
                  ribete=BLANCO).build()
    return _alto(p, 1.92)


def ingles(n="ing", num="4", pelo="raya", pelo_col=(150, 100, 50), piel=(240, 200, 170)):
    p = Personaje(n, kit=BLANCO, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=(70, 100, 140),
                  pantalon=MARINO, medias=BLANCO, ribete=ROJO).build()
    return _alto(p, 1.82)


def arbitro(n="arbitro"):
    p = Personaje(n, kit=(22, 22, 26), num="", pelo="rapado", pelo_col=(40, 30, 24), piel=(200, 160, 120),
                  ojos=(40, 30, 20), pantalon=(22, 22, 26), medias=(22, 22, 26), ribete=(240, 240, 240)).build()
    return _alto(p, 1.78)


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def mano_arriba(p, f, lado="L"):
    """Brazo estirado hacia arriba (el puño en lo alto)."""
    if lado == "L":
        p.pose(f, hips=(0.25, 0.6), knees=(0.4, 0.9), shoulders=((-0.2, 2.2), (0.4, -0.5)), elbows=(-0.05, -0.4))
    else:
        p.pose(f, hips=(0.25, 0.6), knees=(0.4, 0.9), shoulders=((0.4, 0.5), (-0.2, -2.2)), elbows=(-0.4, -0.05))


def salto_portero(p, f):
    p.pose(f, hips=(0.3, 0.3), knees=(0.6, 0.6), shoulders=((-0.2, 2.1), (-0.2, -2.1)), elbows=(-0.4, -0.4))


# puntos de la jugada (el portero sale unos pasos)
PG = None if bpy is None else BASE + Vector((0.0, 0.7, 0))          # dónde salta el portero
PD = None if bpy is None else BASE + Vector((-0.25, 1.75, 0))       # dónde salta Maradona (delante del portero)
Z_SALTO = 0.55


def jugada_congelada(f):
    """Los dos en el aire en el instante de la mano (para el gancho)."""
    d, g = maradona(), portero()
    d.place(tuple(PD + Vector((0, 0, Z_SALTO))), YAW + math.pi, f)       # Maradona mira a −y (hacia la portería)
    mano_arriba(d, f, "L")
    d.expresion(f, "picaro")
    g.place(tuple(PG + Vector((0, 0, Z_SALTO * 0.7))), YAW, f)
    salto_portero(g, f)
    g.expresion(f, "sorpresa")
    return d, g


def mano_pos(p, sc, f):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    o = bpy.data.objects.get(p.n + "_manoL") or bpy.data.objects.get(p.n + "_antebrazoL")
    return o.matrix_world.translation.copy()


def planos(sc, tomas, temblores=()):
    """Montaje con cortes secos (regla del 13-dic: más cambios de cámara). tomas = [(lente, [(f, pos, mira), ...])];
    cada toma empieza en el fotograma siguiente a la última clave de la anterior (marcador de corte)."""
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


# ------------------------------------------------------------------ escenas (tiempos: Whisper + 0,15)
def s_gancho(sc, dur):
    """Fotograma 0: los dos en el aire; plano general, corte a primer plano de la mano con el balón en «con la
    mano» y corte a detrás de la portería cuando entra."""
    d, g = jugada_congelada(1)
    for f in (F(1.8), F(dur) + 2):
        d.place(tuple(PD + Vector((0, 0, Z_SALTO + 0.03 * (f > F(1.8))))), YAW + math.pi, f)
        mano_arriba(d, f, "L")
        g.place(tuple(PG + Vector((0, 0, Z_SALTO * 0.7))), YAW, f)
        salto_portero(g, f)
    b = balon()
    tope = mano_pos(d, sc, 1) + Vector((0, -0.05, 0.14))
    sc.frame_set(1)
    key(b, 1, location=tope)
    key(b, F(1.8), location=tope + Vector((0, -0.08, 0.02)))
    gol = Vector((0.5, GY - 0.5, 0.9))
    balon_bombeado(b, F(1.85), F(2.15), tope, gol, 0.3)
    key(b, F(dur) + 2, location=gol + Vector((0, -0.2, -0.7)))
    vt.red_sacude(F(2.15))
    d.expresion(F(1.9), "grito")
    vida(d, dur, 4001)
    vida(g, dur, 4002)
    estadio(brazos=0.6, botes=[(1.85, 99, 0.2)])
    c = (PD + PG) / 2 + Vector((0, 0, 1.6))
    lado = lambda ang, r, z: (c.x + r * math.sin(ang), c.y + r * math.cos(ang), z)
    f1, f2 = F(1.15), F(1.85)
    planos(sc, [
        (28, [(1, lado(-1.25, 4.0, 2.3), tuple(c)), (f1, lado(-1.5, 3.6, 2.2), tuple(c))]),
        (48, [(f1 + 1, tuple(tope + Vector((-1.0, 0.55, 0.15))), tuple(tope)),
              (f2, tuple(tope + Vector((-0.85, 0.45, 0.1))), tuple(tope))]),
        (30, [(f2 + 1, (1.3, GY - 2.3, 1.2), (0.0, -9.3, 1.5)), (F(dur), (1.0, GY - 2.0, 1.3), (0.0, -9.3, 1.4))]),
    ], temblores=[(2, 6, 0.06), (f1 + 1, 6, 0.04), (F(2.15), 8, 0.07)])


def s_azteca(sc, dur):
    """Marcador (0-0) y «1986»; salen un argentino (Maradona) y un inglés."""
    marcador((0.0, -15.5, 0), 0.0, [(0.0, "ARGENTINA 0", "INGLATERRA 0")], w=4.2, h=2.2, alto=3.2)
    n = numero("anio", "1986", (0.0, -9.0, 2.6), 0.9, oro_m())
    aparecer(n, F(0.49))
    key(n, F(2.2), location=(0.0, -9.0, 2.6))
    key(n, F(2.35), location=(0.0, -9.0, 4.8))
    d, ing = maradona(), ingles()
    ld, li = Vector((0.9, -7.0, 0)), Vector((-0.9, -7.0, 0))
    for p, l, t, s in ((d, ld, 2.35, 4101), (ing, li, 3.09, 4102)):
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
    a = F(1.3)
    planos(sc, [(28, [(1, (0.0, 1.5, 3.4), (0.0, -9.5, 2.0)), (a, (0.0, 0.6, 3.2), (0.0, -9.5, 2.1))]),
                (34, [(a + 1, (-3.5, -3.0, 0.7), (0.0, -10.5, 2.6)), (F(2.3), (-3.0, -3.6, 0.8), (0.0, -10.0, 2.4))]),
                (28, [(F(2.3) + 1, (0.0, -2.0, 1.9), (0.0, -7.0, 1.3)), (F(dur), (0.0, -2.6, 1.8), (0.0, -7.0, 1.3))])])


def s_salto(sc, dur):
    """Minuto 51: el balón cae hacia el área; Maradona entra corriendo, salta (en «salta») con el portero, que
    sale; la escena acaba justo antes del toque. En «alto», «+20 CM» sobre el portero."""
    n = numero("min", "51'", (-1.3, -9.2, 3.0), 0.6, oro_m())
    aparecer(n, F(0.53))
    key(n, F(1.2), location=(-1.3, -9.2, 3.0))
    key(n, F(1.3), location=(-1.3, -9.2, 6.0))
    d, g = maradona(), portero()
    f_s = F(1.73)
    p0 = PD + Vector((-0.6, 4.5, 0))
    y_d = YAW + math.pi
    d.place(tuple(p0), y_d, 1)
    d.correr(1, f_s - 2, p0, PD, yaw=y_d, pasos_s=2.8)
    key(d.root, f_s, location=PD, rotation_euler=(0, 0, y_d))
    d.pose(f_s, hips=(0.6, 0.6), knees=(1.0, 1.0), shoulders=((0.3, 0.3), (0.3, -0.3)), lean=0.15)
    key(d.root, F(dur) + 2, location=PD + Vector((0, 0, Z_SALTO)), rotation_euler=(0, 0, y_d))
    mano_arriba(d, F(dur) + 2, "L")
    d.expresion(f_s, "picaro")
    g.place(tuple(BASE), YAW, 1)
    vt.guardia(g, 1)
    f_g = F(2.0)
    key(g.root, f_g, location=PG, rotation_euler=(0, 0, YAW))
    vt.guardia(g, f_g)
    key(g.root, F(dur) + 2, location=PG + Vector((0, 0, Z_SALTO * 0.7)), rotation_euler=(0, 0, YAW))
    salto_portero(g, F(dur) + 2)
    g.expresion(F(1.5), "sorpresa", 0.6)
    vida(d, dur, 4201, skip=[(1.5, 9)])
    vida(g, dur, 4202)
    alto = numero("alto", "+20 CM", (0.0, -9.4, 3.55), 0.38, _mat("rojo_m", (235, 50, 50), 0.35, 0.4))
    aparecer(alto, F(2.79))
    b = balon()
    tope = PD + Vector((0.0, -0.25, 2.55))
    balon_bombeado(b, 1, F(dur) + 2, tope + Vector((5.0, 6.0, 1.5)), tope + Vector((0, 0.3, 0.2)), 2.2)
    estadio(brazos=0.45, botes=[(1.73, 99, 0.12)])
    a, bb, cc = F(1.25), F(2.2), F(2.75)
    planos(sc, [
        (26, [(1, (-3.2, -1.0, 5.6), (0.0, -8.0, 0.8)), (a, (-2.8, -2.2, 5.0), (0.0, -8.3, 0.9))]),        # picado
        (28, [(a + 1, (-3.8, -2.0, 0.6), tuple(PD + Vector((-0.3, 2.2, 1.0)))),                            # contrapicado
              (bb, (-3.6, -4.2, 0.7), tuple(PD + Vector((0, 0, 1.3))))]),
        (34, [(bb + 1, (-2.6, -7.0, 2.6), tuple(PD + Vector((0.1, -0.3, 1.7)))),                           # los dos, de lado
              (cc, (-2.4, -7.4, 2.5), tuple(PD + Vector((0.1, -0.3, 1.8))))]),
        (32, [(cc + 1, (-2.2, -9.0, 0.5), (-0.1, -9.3, 1.9)), (F(dur), (-1.9, -9.0, 0.6), (-0.1, -9.3, 2.1))]),
    ], temblores=[(F(1.73), 5, 0.04)])


def s_mano(sc, dur):
    """Toque con la mano en «mete» (0,55 s); el balón entra; Maradona sale a celebrar y el árbitro señala el centro
    en «gol»."""
    d, g = jugada_congelada(1)
    f_t = F(0.6)
    for f in (f_t,):
        d.place(tuple(PD + Vector((0, 0, Z_SALTO + 0.05))), YAW + math.pi, f)
        mano_arriba(d, f, "L")
        g.place(tuple(PG + Vector((0, 0, Z_SALTO * 0.75))), YAW, f)
        salto_portero(g, f)
    b = balon()
    tope = mano_pos(d, sc, f_t) + Vector((0, -0.05, 0.14))
    sc.frame_set(1)
    balon_bombeado(b, 1, f_t, tope + Vector((0, 0.8, 0.5)), tope, 0.1)
    gol = Vector((0.5, GY - 0.5, 0.9))
    balon_bombeado(b, f_t + 1, F(0.95), tope, gol, 0.3)
    key(b, F(dur) + 2, location=gol + Vector((0, -0.2, -0.75)))
    vt.red_sacude(F(0.95))
    # caen: el portero al suelo, Maradona corre a celebrar
    key(g.root, F(1.2), location=PG, rotation_euler=(0, 0, YAW))
    g.reposo(F(1.2))
    g.pose(F(1.5), shoulders=((-0.4, 0.9), (-0.4, -0.9)), elbows=(-1.2, -1.2))   # protesta
    g.expresion(F(1.0), "enfadado")
    f_c = F(1.15)
    key(d.root, f_c, location=PD, rotation_euler=(0, 0, YAW + math.pi))
    d.reposo(f_c)
    celebrar(d, f_c + 1, F(dur) + 2, PD, PD + Vector((2.0, 1.8, 0)), YAW + math.pi - 0.6)
    d.expresion(f_c, "grito")
    a = arbitro()
    la = Vector((3.4, -4.6, 0))
    a.place(tuple(la), mirar_a(la, (0.0, -10.0)), 1)
    a.reposo(1)
    a.pose(F(2.11), shoulders=((-1.4, 0.2), (0.0, 0.0)), elbows=(-0.05, 0.1))      # señala el centro
    vida(a, dur, 4303)
    vida(g, dur, 4302)
    estadio(brazos=0.6, botes=[(0.95, 99, 0.22)])
    a, bb = F(0.9), F(1.6)
    planos(sc, [
        (50, [(1, tuple(tope + Vector((-0.85, 0.5, 0.25))), tuple(tope)),                                  # detalle mano
              (a, tuple(tope + Vector((-0.7, 0.42, 0.18))), tuple(tope + Vector((0, -0.1, 0)))) ]),
        (30, [(a + 1, (1.3, GY - 2.3, 1.2), (0.0, -9.3, 1.3)), (bb, (1.1, GY - 2.1, 1.25), (0.0, -9.2, 1.2))]),
        (28, [(bb + 1, (-2.6, -3.0, 2.2), (1.0, -7.8, 1.2)), (F(dur), (-2.2, -1.8, 2.3), (1.3, -7.0, 1.1))]),
    ], temblores=[(F(0.62), 5, 0.05), (F(0.95), 8, 0.07)])


def s_dios(sc, dur):
    """Maradona levanta la mano al cielo en «mano»; luz dorada y confeti."""
    d = maradona()
    l = Vector((0.0, -6.0, 0))
    y = mirar_a(l, (0.0, 0.0))
    d.place(tuple(l), y, 1)
    d.reposo(1)
    d.expresion(1, "picaro")
    f_m = F(1.29)
    d.pose(f_m - 4, shoulders=((-0.5, 0.2), (0.0, 0.0)), elbows=(-0.8, 0.1))
    d.pose(f_m, shoulders=((-0.2, 2.25), (0.0, -0.1)), elbows=(-0.02, 0.1))
    d.cabeza(f_m, 0.0, -0.35, 0.0)
    d.mirar(f_m, 0.0, -0.3)
    d.expresion(f_m, "feliz")
    halo = numero("halo", "*", (0.33, -6.0, 3.05), 0.5, oro_m())
    aparecer(halo, f_m + 2, 1.0)
    for f in range(f_m + 6, F(dur) + 3, 3):
        key(halo, f, rotation_euler=(0, 0.3 * f, 0))
    confeti_desde((0, -6.0, 0), 2.4, 4.0, 100, f_m, F(dur) + 24, 4401)
    vida(d, dur, 4401)
    estadio(brazos=0.55, botes=[(1.29, 99, 0.15)])
    planos(sc, [(30, [(1, (0.0, -2.4, 1.5), (0.0, -6.0, 1.6)), (f_m, (0.0, -2.6, 1.45), (0.0, -6.0, 1.7))]),
                (24, [(f_m + 1, (-0.6, -3.6, 0.35), (0.2, -6.0, 2.4)), (F(dur), (-0.5, -3.3, 0.3), (0.2, -6.0, 2.6))])],
           temblores=[(f_m + 1, 5, 0.04)])


RUTA = [(0.0, 12.0), (1.3, 8.3), (-1.1, 4.4), (1.0, 0.6), (-0.9, -3.4), (0.4, -7.0)]
DEFENSAS = [(1.9, 10.4), (0.2, 6.4), (-0.1, 2.5), (0.2, -1.4), (-0.2, -5.3)]


def s_siglo(sc, dur):
    """Cuatro minutos después: Maradona sale desde su campo con el balón, deja atrás a cinco ingleses en zigzag y
    marca (red en «equipo»)."""
    n = numero("min", "55'", (0.0, -9.0, 3.6), 0.6, oro_m())
    aparecer(n, F(0.25))
    d = maradona()
    f0, f1 = F(0.2), F(3.65)
    pts = [Vector((x, yv, 0)) for x, yv in RUTA]
    seg = (f1 - f0) / (len(pts) - 1)
    b = balon()
    for i in range(len(pts) - 1):
        fa, fb = int(f0 + i * seg), int(f0 + (i + 1) * seg)
        yw = mirar_a(pts[i], tuple(pts[i + 1])[:2])
        d.correr(fa, fb, pts[i], pts[i + 1], yaw=yw, pasos_s=3.0)
        for f in range(fa, fb + 1, 2):
            u = (f - fa) / max(1, fb - fa)
            q = pts[i].lerp(pts[i + 1], u)
            dirv = (pts[i + 1] - pts[i]).normalized()
            key(b, f, location=q + dirv * 0.45 + Vector((0, 0, 0.11)), rotation_euler=(-f * 0.6, 0, 0))
    d.place(tuple(pts[0]), mirar_a(pts[0], tuple(pts[1])[:2]), 1)
    d.expresion(1, "picaro")
    yk = mirar_a(pts[-1], (0.4, GY))
    chute(d, f1, tuple(pts[-1]), yk)
    d.expresion(f1, "grito")
    p0 = pts[-1] + Vector((0, -0.4, 0.11))
    gol = Vector((-1.4, GY - 0.5, 0.6))
    balon_bombeado(b, f1 + 3, F(3.95), p0, gol, 0.3)
    key(b, F(dur) + 2, location=gol + Vector((0, -0.2, -0.5)))
    vt.red_sacude(F(3.95))
    celebrar(d, F(4.0), F(dur) + 2, pts[-1], pts[-1] + Vector((1.6, 0.8, 0)), YAW + math.pi - 0.5)
    # defensas: cada uno a un lado del tramo que recorre Maradona (nunca encima de la ruta); se lanza al pasar,
    # se queda a ~0,8 m (sin atravesarlo) y cae al suelo
    for k in range(len(pts) - 1):
        a_, b_ = pts[k], pts[k + 1]
        m_ = (a_ + b_) / 2
        dv = (b_ - a_).normalized()
        nv = Vector((-dv.y, dv.x, 0)) * (1 if k % 2 else -1)
        le = m_ + nv * 1.6
        ye = mirar_a(le, tuple(a_)[:2])
        e = ingles(f"ing{k}", num=str(2 + k * 2), pelo=("raya", "rapado")[k % 2],
                   pelo_col=((150, 100, 50), (60, 40, 26), (200, 160, 100))[k % 3])
        e.place(tuple(le), ye, 1)
        vt.guardia(e, 1)
        fp = int(f0 + (k + 0.5) * seg)
        key(e.root, fp - 5, location=le, rotation_euler=(0, 0, ye))
        lj = m_ + nv * 1.05
        yl = mirar_a(lj, tuple(m_)[:2])
        key(e.root, fp, location=lj, rotation_euler=(0.25, 0, yl))
        e.pose(fp, hips=(-0.7, 0.3), knees=(0.2, 0.8), shoulders=((-0.8, 0.4), (-0.8, -0.4)), lean=0.3)
        key(e.root, fp + 7, location=lj + nv * 0.15 + Vector((0, 0, -0.05)), rotation_euler=(1.25, 0, yl))
        e.pose(fp + 7, hips=(0.2, 0.2), knees=(0.3, 0.3), shoulders=((-1.2, 0.6), (-1.2, -0.6)))
        e.expresion(fp - 3, "sorpresa")
        vida(e, dur, 4500 + k)
    g = portero()
    g.place(tuple(BASE), YAW, 1)
    vt.guardia(g, 1)
    key(g.root, f1 - 2, location=BASE + Vector((0, 1.4, 0)), rotation_euler=(0, 0, YAW))
    key(g.root, f1 + 6, location=BASE + Vector((0.6, 1.6, 0.25)), rotation_euler=(0, 1.3, YAW))
    g.expresion(f1, "sorpresa")
    estadio(brazos=0.55, botes=[(3.95, 99, 0.22)])
    def pos(f):
        u = min(max((f - f0) / seg, 0.0), len(pts) - 1.001)
        i_ = int(u)
        return pts[i_].lerp(pts[i_ + 1], u - i_)
    a, bb, cc = F(1.6), F(2.85), f1 - 1
    t1 = [(1, (4.5, 15.0, 4.0), (0.0, 11.0, 0.6))]
    for f in range(f0 + 6, a, 8):
        q = pos(f)
        t1.append((f, tuple(q + Vector((4.2, 3.2, 3.6))), tuple(q + Vector((-0.4, -1.5, 0.6)))))
    t1.append((a, tuple(pos(a) + Vector((4.2, 3.2, 3.4))), tuple(pos(a) + Vector((-0.4, -1.5, 0.6)))))
    t2 = [(f, tuple(pos(f) + Vector((0.3, -3.6, 0.45))), tuple(pos(f) + Vector((0, 0, 1.0))))
          for f in range(a + 1, bb, 6)] + [(bb, tuple(pos(bb) + Vector((0.3, -3.6, 0.45))),
                                            tuple(pos(bb) + Vector((0, 0, 1.0))))]
    t3 = [(f, tuple(pos(f) + Vector((-2.6, 0.6, 1.1))), tuple(pos(f) + Vector((0, -0.4, 0.8))))
          for f in range(bb + 1, cc, 5)] + [(cc, tuple(pos(cc) + Vector((-2.6, 0.6, 1.1))),
                                             tuple(pos(cc) + Vector((0, -0.4, 0.8))))]
    t4 = [(cc + 1, (0.2, GY - 2.6, 1.2), (0.0, -8.0, 0.9)), (F(dur), (0.0, GY - 2.3, 1.3), (0.2, -7.8, 1.0))]
    planos(sc, [(26, t1), (30, t2), (34, t3), (30, t4)], temblores=[(F(3.95), 8, 0.06)])


def s_campeon(sc, dur):
    """Marcador 2-1 y, en «campeona», Maradona (albiceleste) levanta la copa; confeti."""
    marcador((0.0, -15.5, 0), 0.0, [(0.0, "ARGENTINA 2", "INGLATERRA 1")], w=4.2, h=2.2, alto=3.2)
    d = maradona("diego_c", albiceleste=True)
    l = Vector((0.0, -6.5, 0))
    y = mirar_a(l, (0.0, 0.0))
    d.place(tuple(l), y, 1)
    d.reposo(1)
    d.expresion(1, "feliz")
    f_c = F(1.95)
    co = copa_mundo("copa", (0.0, -6.3, 2.05), 1.8)
    key(co, f_c - 1, location=(0.0, -6.3, 2.05))
    aparecer(co, f_c, 1.0)
    key(co, F(dur) + 2, location=(0.0, -6.3, 2.25))
    d.pose(f_c, shoulders=((-0.2, 2.15), (-0.2, -2.15)), elbows=(-0.3, -0.3))
    d.expresion(f_c, "grito")
    confeti_desde((0, -6.5, 0), 3.0, 4.5, 160, f_c, F(dur) + 24, 4601)
    vida(d, dur, 4601)
    estadio(brazos=0.6, botes=[(1.95, 99, 0.22)])
    planos(sc, [(28, [(1, (0.0, 0.5, 3.0), (0.0, -10.0, 2.6)), (f_c - 1, (0.0, -0.6, 2.7), (0.0, -10.0, 2.4))]),
                (26, [(f_c, (0.8, -3.4, 0.5), (0.0, -6.5, 2.2)), (F(dur), (0.5, -3.0, 0.45), (0.0, -6.5, 2.4))])],
           temblores=[(f_c, 6, 0.05)])


def s_cierre(sc, dur):
    """Maradona entre «TRAMPA» (rojo) y «GENIO» (oro); mira a uno y a otro y sonríe."""
    h = maradona("diego_f", albiceleste=True)
    lh = Vector((0.0, -6.0, 0))
    h.place(tuple(lh), YAW, 1)
    h.reposo(1)
    h.expresion(1, "picaro")
    tr = numero("trampa", "TRAMPA", (0.62, -6.1, 2.1), 0.26, _mat("rojo_m", (235, 50, 50), 0.35, 0.4))
    ge = numero("genio", "GENIO", (-0.62, -6.1, 2.1), 0.26, oro_m())
    aparecer(tr, F(0.15))
    aparecer(ge, F(0.65))
    h.cabeza(F(0.3), -0.45, 0.25, 0.0)
    h.mirar(F(0.3), -0.4, 0.3)
    h.cabeza(F(0.8), 0.45, 0.25, 0.0)
    h.mirar(F(0.8), 0.4, 0.3)
    h.cabeza(F(1.3), 0.0, 0.0, 0.0)
    h.mirar(F(1.3), 0.0, 0.0)
    h.pose(F(1.4), shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4))
    h.expresion(F(1.4), "feliz")
    vida(h, dur, 4701)
    estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    planos(sc, [(30, [(1, (0.0, -2.4, 1.6), (0.0, -6.0, 1.6)), (F(0.62), (0.0, -2.5, 1.6), (0.0, -6.0, 1.6))]),
                (44, [(F(0.62) + 1, (0.3, -2.9, 1.7), (0.0, -6.0, 1.85)), (F(dur), (0.2, -3.1, 1.7), (0.0, -6.0, 1.85))])])


ESCENAS = {"gancho": s_gancho, "azteca": s_azteca, "salto": s_salto, "mano": s_mano, "dios": s_dios,
           "siglo": s_siglo, "campeon": s_campeon, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("ESTE GOL...", "blanco", 0.0, 1.15), ("¡CON LA MANO!", "rojo", 1.19, None)],
    "azteca": [("MÉXICO 86", "blanco", 0.15, 1.3), ("CUARTOS DE FINAL", "amarillo", 1.33, 2.3),
               ("ARGENTINA - INGLATERRA", "blanco", 2.35, None)],
    "salto": [("MINUTO 51", "amarillo", 0.5, 1.3), ("MARADONA", "blanco", 1.31, 2.75),
              ("20 CM MÁS ALTO", "rojo", 2.79, None)],
    "mano": [("¡CON LA MANO!", "rojo", 0.55, 1.6), ("¡Y ES GOL!", "amarillo", 1.67, None)],
    "dios": [("«LA MANO DE DIOS»", "amarillo", 0.93, None)],
    "siglo": [("4 MINUTOS DESPUÉS", "blanco", 0.25, 1.6), ("EL GOL DEL SIGLO", "amarillo", 1.67, None)],
    "campeon": [("ARGENTINA 2-1", "blanco", 0.15, 1.9), ("¡CAMPEONA DEL MUNDO!", "amarillo", 1.95, None)],
    "cierre": [("¿TRAMPA O GENIALIDAD?", "amarillo", 0.15, None)],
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
