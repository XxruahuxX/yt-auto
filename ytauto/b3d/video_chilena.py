"""«El estadio RIVAL le aplaudió este gol» (vídeo 140): la chilena de Cristiano en Turín.

Datos (comprobados el 22-dic-2026): 3-abr-2018, ida de cuartos de la Champions en Turín, Juventus 0-3 Real Madrid.
Minuto 64: Cristiano marca de chilena (su segundo gol); Buffon no llega; la afición de la Juventus le aplaude. UEFA lo
eligió gol de la temporada. 10-jul-2018: fichó por la Juventus (UEFA, FIFA, SI, CBS Sports, Juventus.com).

Escenas: gancho (fotograma 0: Cristiano ya en el aire, la cámara gira; chuta, red, y la grada se levanta), contexto
(«TURÍN 2018», marcador 0-1 y los dos equipos), centro («64'»: centro alto desde la banda), chilena (salto a cámara
lenta, de espaldas, y primer plano del pie en el contacto), buffon (el portero solo mira; red), aplausos (la grada
rival de pie aplaudiendo), fichaje (Cristiano cambia la camiseta blanca por una a rayas blancas y negras) y cierre.

Caricaturas (parodia): Cristiano (tupé) y un portero con barba; camisetas genéricas sin escudos ni logos.
Uso: igual que video_mano.py. Guion y voz: guiones/140_chilena_cristiano.yaml (Whisper + 0,15 s)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

GY = -11.0
YAW = math.pi                       # mira a +y (de espaldas a la portería)
BLANCO, NEGRO, ORO = (246, 246, 248), (24, 24, 28), (214, 170, 60)
HINCHAS = [BLANCO, NEGRO, BLANCO, NEGRO, (200, 200, 205), NEGRO]
ASIENTOS = ((30, 30, 36), (232, 232, 236), (30, 30, 36))
C = None if bpy is None else Vector((0.4, -3.6, 0))          # donde salta Cristiano (dentro del área)
DESTINO = None if bpy is None else Vector((-1.5, GY - 0.35, 1.55))
OUT = "/tmp"

if bpy is not None:
    from . import video_mano as vmn
    from . import video_temblor as vt
    from .core import key
    from .escenario import balon
    from .famosos import tupe_cr, rayas, barba, manga_larga
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import numero, oro_m, _mat, yo
    from .video_maldicion import aparecer, confeti_desde, oculto
    from .video_penalti import FPS, F, vida, celebrar
    from .video_temblor import _alto, jarras, marcador, mirar_a
    from .video_escorpion import balon_bombeado


def _set_out(o):
    global OUT
    OUT = o
    vmn._set_out(o)


def cr7(n="cr7", juve=False):
    p = Personaje(n, kit=BLANCO, num="7", pelo="rapado", pelo_col=(38, 26, 18), piel=(222, 168, 128),
                  ojos=(70, 45, 25), pantalon=NEGRO if juve else BLANCO, medias=BLANCO,
                  ribete=NEGRO if juve else ORO).build()
    tupe_cr(p, (38, 26, 18))
    if juve:
        rayas(p, BLANCO, NEGRO, n=10)
    return _alto(p, 1.87)


def juventino(n, k=0):
    p = Personaje(n, kit=BLANCO, num=str(3 + 2 * k), pelo=("raya", "rapado", "rizos")[k % 3],
                  pelo_col=((40, 30, 20), (110, 80, 50), (20, 14, 10))[k % 3],
                  piel=((236, 196, 164), (190, 140, 100))[k % 2], ojos=(50, 40, 30), pantalon=BLANCO,
                  medias=BLANCO, ribete=NEGRO).build()
    rayas(p, BLANCO, NEGRO, n=10)
    return _alto(p, 1.84)


def madridista(n, k=0):
    p = Personaje(n, kit=BLANCO, num=str(2 + 2 * k), pelo=("raya", "rapado")[k % 2],
                  pelo_col=((60, 40, 26), (30, 22, 16))[k % 2], piel=((236, 196, 164), (200, 150, 110))[k % 2],
                  ojos=(50, 40, 30), pantalon=BLANCO, medias=BLANCO, ribete=ORO).build()
    return _alto(p, 1.78)


def portero(n="buffon"):
    col = (60, 60, 70)
    p = Personaje(n, kit=col, num="1", pelo="raya", pelo_col=(46, 32, 22), piel=(232, 190, 152),
                  ojos=(60, 44, 28), pantalon=col, medias=col, guantes=True, ribete=(120, 190, 240)).build()
    barba(p, (60, 44, 30), grosor=0.008, densa=True)
    manga_larga(p)
    return _alto(p, 1.92)


BASE_P = None if bpy is None else Vector((0.0, -10.3, 0))


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def pie(p, sc, f):
    sc.frame_set(f)
    bpy.context.view_layer.update()
    return bpy.data.objects[p.n + "_botaR"].matrix_world.translation.copy()


# ------------------------------------------------------------------ la chilena
def pose_chilena(p, f, z, rx, kick):
    """De espaldas a la portería, tumbado boca arriba en el aire (rx < 0) con la pierna derecha arriba.
    kick: 0 = pierna cargada (abajo), 1 = contacto (por encima de la cabeza)."""
    key(p.root, f, location=C + Vector((0, 0.15 * kick, z)), rotation_euler=(rx, 0, YAW))
    p.pose(f, hips=(-0.5 + 0.2 * kick, -0.6 - 1.9 * kick), knees=(1.3, 0.9 - 0.8 * kick),
           shoulders=((-0.2, 1.2), (-0.2, -1.2)), elbows=(-0.3, -0.3), lean=-0.25)
    p.cabeza(f, 0.0, 0.35, 0.0)


def chilena(p, sc, f_salto, f_toque, f_suelo, lento=1.0):
    """De pie → salto (f_salto) → en el aire (cámara lenta, `lento` multiplica la subida) → contacto (f_toque) →
    cae de espaldas y apoya las manos (f_suelo). Devuelve la posición del pie en el contacto."""
    p.place(tuple(C), YAW, 1)
    p.reposo(1)
    key(p.root, f_salto - 4, location=C, rotation_euler=(0, 0, YAW))
    p.pose(f_salto - 4, hips=(-0.2, -0.2), knees=(0.7, 0.7), shoulders=((0.3, 0.3), (0.3, -0.3)), lean=0.25)
    sube = f_salto + int(6 * lento)
    pose_chilena(p, sube, 0.75, -0.7, 0.0)
    pose_chilena(p, f_toque - 3, 1.05, -1.25, 0.35)
    pose_chilena(p, f_toque, 1.08, -1.4, 1.0)
    pose_chilena(p, f_toque + 4, 0.95, -1.5, 0.9)
    key(p.root, f_suelo, location=C + Vector((0, 0.5, 0.28)), rotation_euler=(-1.45, 0, YAW))
    p.pose(f_suelo, hips=(-0.9, -1.1), knees=(0.6, 0.4), shoulders=((0.4, 0.9), (0.4, -0.9)), elbows=(-0.3, -0.3))
    return pie(p, sc, f_toque) + Vector((0, -0.08, 0.06))


def balon_chilena(b, sc, f_toque, f_red, toque, f0=1):
    """Centro desde la banda derecha (bombeado) hasta el pie y, tras el toque, disparo recto a la escuadra."""
    sc.frame_set(1)
    balon_bombeado(b, f0, f_toque, toque + Vector((7.5, 6.0, 0.6)), toque, 3.2)
    balon_bombeado(b, f_toque + 1, f_red, toque, DESTINO, 0.25)
    key(b, f_red + 30, location=DESTINO + Vector((0, -0.25, -1.35)))


def portero_vuela(g, f_tiro, f_red, mira=True):
    g.place(tuple(BASE_P), YAW, 1)
    vt.guardia(g, 1)
    key(g.root, f_tiro, location=BASE_P, rotation_euler=(0, 0, YAW))
    vt.guardia(g, f_tiro)
    # Buffon solo puede mirarla: un paso y medio salto tarde
    key(g.root, f_red, location=BASE_P + Vector((-0.45, 0.1, 0.12)), rotation_euler=(0, -0.35, YAW))
    g.pose(f_red, shoulders=((-0.6, 1.6), (-0.6, -0.4)), elbows=(-0.1, -0.2))
    g.expresion(f_tiro, "sorpresa")


def planos(sc, tomas, temblores=()):
    return vmn.planos(sc, tomas, temblores)


# ------------------------------------------------------------------ escenas (Whisper + 0,15)
def s_gancho(sc, dur):
    """Fotograma 0: Cristiano ya en el aire, la cámara gira a su alrededor; chuta en 1,0 s; red; la grada se
    levanta en «levantó» (1,53) y aplaude en «aplaudir» (2,55)."""
    c = cr7()
    f_t, f_r = F(1.0), F(1.3)
    # ya en el aire en el fotograma 1: arrancamos la animación «a mitad»
    pose_chilena(c, 1, 1.05, -1.25, 0.3)
    pose_chilena(c, f_t, 1.08, -1.4, 1.0)
    pose_chilena(c, f_t + 4, 0.95, -1.5, 0.9)
    key(c.root, F(1.7), location=C + Vector((0, 0.5, 0.28)), rotation_euler=(-1.45, 0, YAW))
    c.pose(F(1.7), hips=(-0.9, -1.1), knees=(0.6, 0.4), shoulders=((0.4, 0.9), (0.4, -0.9)))
    key(c.root, F(2.3), location=C + Vector((0, 0.6, 0)), rotation_euler=(0, 0, YAW + math.pi))
    c.reposo(F(2.3))
    celebrar(c, F(2.4), F(dur) + 2, C + Vector((0, 0.6, 0)), C + Vector((2.2, 2.0, 0)), 0.6)
    c.expresion(1, "grito")
    toque = pie(c, sc, f_t) + Vector((0, -0.08, 0.06))
    b = balon()
    sc.frame_set(1)
    balon_bombeado(b, 1, f_t, toque + Vector((1.6, 1.3, 0.9)), toque, 0.2)
    balon_bombeado(b, f_t + 1, f_r, toque, DESTINO, 0.25)
    key(b, F(dur) + 2, location=DESTINO + Vector((0, -0.25, -1.35)))
    vt.red_sacude(f_r)
    g = portero()
    portero_vuela(g, f_t, f_r)
    vida(c, dur, 6001, skip=[(0, 2.4)])
    estadio(brazos=0.75, botes=[(1.53, 99, 0.3)])
    cc = C + Vector((0, -0.8, 1.1))
    lado = lambda a, r, z: (cc.x + r * math.sin(a), cc.y + r * math.cos(a), z)
    planos(sc, [
        (26, [(1, lado(1.35, 4.4, 1.3), tuple(cc)), (f_t - 1, lado(1.9, 4.2, 1.2), tuple(cc))]),          # gira
        (30, [(f_t, (1.6, GY - 2.4, 1.4), (0.0, -8.5, 1.3)), (F(1.5), (1.4, GY - 2.2, 1.45), (0.0, -8.5, 1.3))]),
        (22, [(F(1.5) + 1, (3.2, -7.6, 1.1), (3.6, -17.0, 5.0)), (F(2.5), (3.0, -8.0, 1.2), (3.6, -17.0, 5.4))]),   # grada
        (30, [(F(2.5) + 1, (0.8, 4.5, 1.6), tuple(C + Vector((1.5, 1.5, 1.2)))),
              (F(dur), (1.6, 6.0, 1.7), tuple(C + Vector((2.2, 2.0, 1.2))))]),
    ], temblores=[(2, 6, 0.05), (f_r, 8, 0.07), (F(1.53), 6, 0.04)])


def s_contexto(sc, dur):
    """«TURÍN 2018» y marcador; un juventino (rayas) y Cristiano cara a cara."""
    marcador((0.0, -15.5, 0), 0.0, [(0.0, "JUVENTUS 0", "REAL MADRID 1")], w=4.2, h=2.2, alto=3.2)
    n = numero("anio", "2018", (0.0, -9.0, 2.6), 0.9, oro_m())
    aparecer(n, F(0.41))
    key(n, F(1.55), location=(0.0, -9.0, 2.6))
    key(n, F(1.7), location=(0.0, -9.0, 4.8))
    c, j = cr7(), juventino("juve0")
    lc, lj = Vector((-0.8, -6.8, 0)), Vector((0.8, -6.8, 0))
    for p, l, t, s in ((j, lj, 2.83, 6101), (c, lc, 3.63, 6102)):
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
    a, bb = F(1.6), F(2.8)
    planos(sc, [(28, [(1, (0.0, 1.5, 3.4), (0.0, -9.5, 2.0)), (a, (0.0, 0.6, 3.2), (0.0, -9.5, 2.1))]),
                (34, [(a + 1, (-3.5, -3.0, 0.7), (0.0, -11.5, 2.9)), (bb, (-3.0, -3.6, 0.8), (0.0, -11.0, 2.7))]),
                (28, [(bb + 1, (0.0, -2.2, 1.8), (0.0, -6.8, 1.3)), (F(dur), (0.0, -2.8, 1.75), (0.0, -6.8, 1.3))])])


def s_centro(sc, dur):
    """«64'»; un compañero en la banda derecha centra («centro», 1,97) y el balón vuela alto por detrás de
    Cristiano, que espera de espaldas a la portería mirándolo."""
    n = numero("min", "64'", (0.0, -9.0, 3.4), 0.7, oro_m())
    aparecer(n, F(0.63))
    c = cr7()
    c.place(tuple(C), YAW + 0.5, 1)
    c.reposo(1)
    c.correr(F(1.2), F(2.6), C + Vector((-0.6, -0.9, 0)), C, yaw=YAW + 0.4, pasos_s=2.2, amp=0.6)
    c.place(tuple(C + Vector((-0.6, -0.9, 0))), YAW + 0.4, 1)
    c.mirar(F(2.0), 0.4, 0.5)
    c.cabeza(F(2.8), 0.3, 0.45, 0.0)
    c.expresion(F(2.8), "picaro")
    m = madridista("lateral", 0)
    lm = Vector((8.0, 3.5, 0))
    m.correr(1, F(1.8), lm + Vector((0, 3.0, 0)), lm, yaw=mirar_a(lm + Vector((0, 3, 0)), tuple(lm)[:2]), pasos_s=3.0)
    from .video_penalti import chute
    chute(m, F(1.85), tuple(lm), mirar_a(lm, tuple(C)[:2]))
    b = balon()
    for f in range(1, F(1.9), 2):
        u = f / F(1.9)
        q = (lm + Vector((0, 3.0, 0))).lerp(lm, u) + Vector((-0.4, -0.4, 0.11))
        key(b, f, location=q, rotation_euler=(-f * 0.5, 0, 0))
    toque = C + Vector((0.1, 0.2, 1.75))
    balon_bombeado(b, F(1.95), F(dur) + 6, lm + Vector((-0.4, -0.4, 0.11)), toque + Vector((0.6, 0.5, 0.4)), 3.0)
    defs = [juventino(f"jd{k}", k) for k in range(2)]
    for k, e in enumerate(defs):
        le = C + (Vector((-2.2, -0.6, 0)), Vector((-1.0, 1.9, 0)))[k]
        e.place(tuple(le), mirar_a(le, tuple(lm)[:2]), 1)
        vt.guardia(e, 1)
        e.mirar(F(2.0), 0.0, 0.5)
        vida(e, dur, 6200 + k)
    g = portero()
    g.place(tuple(BASE_P), YAW, 1)
    vt.guardia(g, 1)
    vida(c, dur, 6201)
    vida(g, dur, 6202)
    estadio(brazos=0.4)
    a, bb = F(1.5), F(2.9)
    planos(sc, [
        (26, [(1, (-3.0, -9.5, 3.0), (3.0, 0.5, 0.6)), (a, (-2.6, -9.0, 3.0), (4.0, 1.0, 0.6))]),
        (30, [(a + 1, tuple(lm + Vector((3.0, 2.0, 1.5))), tuple(lm + Vector((-1.0, -1.0, 0.8)))),
              (bb, tuple(lm + Vector((2.4, 1.4, 1.6))), tuple(lm + Vector((-2.5, -2.0, 1.6))))]),
        (28, [(bb + 1, tuple(C + Vector((1.6, -3.0, 1.2))), tuple(C + Vector((0.2, 0.6, 1.6)))),
              (F(dur), tuple(C + Vector((1.3, -2.6, 1.3))), tuple(C + Vector((0.3, 0.8, 1.9))))]),
    ])


def s_chilena(sc, dur):
    """«Salta» (0,15): sube a cámara lenta; «de espaldas» (1,27): ya horizontal; «chuta» (2,75): contacto,
    primer plano del pie con el balón; «chilena» (3,17): el balón sale hacia la portería."""
    c = cr7()
    f_t = F(2.8)
    toque = chilena(c, sc, F(0.2), f_t, F(3.6), lento=2.5)
    c.expresion(F(0.2), "grito")
    b = balon()
    balon_chilena(b, sc, f_t, F(3.25), toque)
    g = portero()
    portero_vuela(g, f_t, F(3.25))
    defs = [juventino(f"jc{k}", k) for k in range(2)]
    for k, e in enumerate(defs):
        le = C + (Vector((-2.3, -0.5, 0)), Vector((-1.0, 1.9, 0)))[k]
        e.place(tuple(le), mirar_a(le, tuple(C)[:2]), 1)
        vt.guardia(e, 1)
        e.expresion(F(1.3), "sorpresa")
        vida(e, dur, 6300 + k)
    estadio(brazos=0.45, botes=[(3.25, 99, 0.25)])
    cc = C + Vector((0, -0.8, 1.0))
    planos(sc, [
        (30, [(1, tuple(cc + Vector((3.6, 0.6, 0.0))), tuple(cc)), (F(1.25), tuple(cc + Vector((3.4, 1.2, 0.2))), tuple(cc))]),
        (26, [(F(1.25) + 1, tuple(cc + Vector((-0.6, -3.2, -0.6))), tuple(cc + Vector((0, 0.3, 0.3)))),
              (F(2.45), tuple(cc + Vector((-0.4, -2.9, -0.5))), tuple(cc + Vector((0, 0.3, 0.35))))]),
        (36, [(F(2.45) + 1, (C.x + 3.4, C.y - 0.2, 1.35), (C.x, C.y - 0.3, 1.15)),                     # pie y balón
              (f_t + 4, (C.x + 3.1, C.y - 0.3, 1.3), (C.x, C.y - 0.3, 1.15))]),
        (26, [(f_t + 5, (1.5, GY - 2.4, 1.4), (0.0, -8.0, 1.3)), (F(dur), (1.3, GY - 2.2, 1.45), (0.0, -8.0, 1.3))]),
    ], temblores=[(f_t, 7, 0.06)])


def s_buffon(sc, dur):
    """El portero solo puede mirarla: primer plano de su cara girando hacia la escuadra; «golazo» (1,79): red."""
    g = portero()
    g.place(tuple(BASE_P), YAW, 1)
    vt.guardia(g, 1)
    g.expresion(1, "sorpresa")
    f_r = F(0.75)
    b = balon()
    balon_bombeado(b, 1, f_r, C + Vector((0.2, 0.2, 1.3)), DESTINO, 0.25)
    key(b, F(dur) + 2, location=DESTINO + Vector((0, -0.25, -1.35)))
    key(g.root, f_r, location=BASE_P + Vector((-0.4, 0.1, 0.1)), rotation_euler=(0, -0.3, YAW))
    g.pose(f_r, shoulders=((-0.6, 1.6), (-0.6, -0.4)), elbows=(-0.1, -0.2))
    g.cabeza(f_r, 0.9, 0.1, 0.0)
    g.mirar(f_r, 0.7, 0.0)
    key(g.root, F(1.5), location=BASE_P + Vector((-0.4, 0.1, 0.0)), rotation_euler=(0, 0, YAW))
    g.reposo(F(1.5))
    g.pose(F(1.7), shoulders=((-1.0, 0.3), (-1.0, -0.3)), elbows=(-1.8, -1.8))                  # manos a la cabeza
    vt.red_sacude(F(1.79))
    c = cr7()
    celebrar(c, F(1.79), F(dur) + 2, C + Vector((0, 0.6, 0)), C + Vector((2.0, 1.8, 0)), 0.6)
    c.expresion(F(1.79), "grito")
    confeti_desde((0, -8.0, 0), 3.0, 4.0, 120, F(1.79), F(dur) + 24, 6401)
    vida(g, dur, 6402)
    estadio(brazos=0.7, botes=[(1.79, 99, 0.25)])
    h = BASE_P + Vector((0, 0, 1.75))
    planos(sc, [
        (42, [(1, tuple(h + Vector((0.6, 2.6, 0.0))), tuple(h)), (F(1.0), tuple(h + Vector((0.5, 2.3, 0.0))), tuple(h))]),
        (28, [(F(1.0) + 1, (1.6, GY - 2.4, 1.4), (0.0, -8.5, 1.4)), (F(1.75), (1.4, GY - 2.2, 1.45), (0.0, -8.5, 1.4))]),
        (30, [(F(1.75) + 1, tuple(C + Vector((2.5, 5.0, 1.5))), tuple(C + Vector((1.2, 1.2, 1.1)))),
              (F(dur), tuple(C + Vector((3.2, 6.0, 1.6))), tuple(C + Vector((2.0, 1.8, 1.1))))]),
    ], temblores=[(F(1.79), 8, 0.07)])


def s_aplausos(sc, dur):
    """La grada de la Juventus en pie aplaudiendo (brazos muy arriba); Cristiano en primer término, se gira hacia
    la grada y se lleva la mano al pecho en «aplaudirle» (3,17)."""
    c = cr7()
    lc = Vector((0.0, -6.0, 0))
    c.place(tuple(lc), 0.0, 1)                     # de cara a la grada de detrás de la portería
    c.reposo(1)
    c.expresion(1, "sorpresa")
    c.cabeza(F(1.5), 0.0, -0.25, 0.0)
    c.pose(F(3.17), shoulders=((-1.1, 0.5), (0.05, -0.12)), elbows=(-1.9, -0.2))
    c.expresion(F(3.17), "feliz")
    vida(c, dur, 6501)
    estadio(brazos=0.95, botes=[(1.0, 99, 0.35), (2.0, 99, 0.35), (3.17, 99, 0.4)])
    planos(sc, [
        (22, [(1, (0.8, -1.0, 1.5), (0.0, -17.0, 4.6)), (F(1.4), (0.6, -1.8, 1.6), (0.0, -17.0, 5.0))]),         # grada
        (24, [(F(1.4) + 1, (-1.5, -8.4, 1.1), (0.0, -17.0, 5.2)), (F(2.6), (-1.2, -8.8, 1.2), (0.0, -17.0, 5.6))]),
        (32, [(F(2.6) + 1, tuple(lc + Vector((0.4, -2.4, 1.6))), tuple(lc + Vector((0, 0, 1.55)))),          # su cara
              (F(dur), tuple(lc + Vector((0.3, -2.1, 1.6))), tuple(lc + Vector((0, 0, 1.6))))]),
    ])


def s_fichaje(sc, dur):
    """«Tres meses después» (0,15): «JULIO 2018»; en «fichó» (1,55) Cristiano de blanco desaparece con un
    estallido y aparece con la camiseta a rayas; confeti."""
    n = numero("mes", "JULIO 2018", (0.0, -9.0, 3.0), 0.5, oro_m())
    aparecer(n, F(0.2))
    lc = Vector((0.0, -6.0, 0))
    a, b = cr7("cr7_a"), cr7("cr7_b", juve=True)
    y = mirar_a(lc, (0.0, 0.0))
    f_c = F(1.55)
    a.place(tuple(lc), y, 1)
    a.reposo(1)
    a.expresion(1, "picaro")
    key(a.root, f_c - 1, scale=tuple(a.root.scale))
    key(a.root, f_c + 2, scale=(0.001, 0.001, 0.001))
    s = b.root.scale[0]
    b.place(tuple(lc), y, 1)
    oculto(b.root, f_c)
    b.place(tuple(lc), y, f_c)
    aparecer(b.root, f_c, s)
    b.pose(f_c + 6, shoulders=((-0.2, 1.4), (-0.2, -1.4)), elbows=(-0.2, -0.2))
    b.expresion(f_c, "grito")
    confeti_desde(tuple(lc), 2.0, 3.5, 140, f_c, F(dur) + 24, 6601)
    vida(a, dur, 6602)
    vida(b, dur, 6603)
    estadio(brazos=0.5, botes=[(1.55, 99, 0.2)])
    planos(sc, [(30, [(1, (0.0, -1.6, 2.4), (0.0, -6.0, 1.9)), (F(1.0), (0.0, -1.9, 2.3), (0.0, -6.0, 1.9))]),
                (34, [(F(1.0) + 1, (0.6, -3.2, 1.5), (0.0, -6.0, 1.3)), (F(dur), (0.4, -3.6, 1.55), (0.0, -6.0, 1.35))])],
           temblores=[(f_c, 6, 0.05)])


def s_cierre(sc, dur):
    """Cristiano (de blanco) con los brazos cruzados y una interrogación dorada; levanta la mano en «comenta»."""
    c = cr7("cr7_f")
    lc = Vector((0.0, -6.0, 0))
    c.place(tuple(lc), mirar_a(lc, (0.0, 0.0)), 1)
    c.reposo(1)
    c.pose(F(0.2), shoulders=((-1.0, 0.45), (-1.0, -0.45)), elbows=(-1.9, -1.9))
    c.expresion(1, "picaro")
    q = numero("preg", "?", (0.75, -6.1, 2.05), 0.5, oro_m())
    aparecer(q, F(0.3))
    yo(c, F(1.45), "R")
    vida(c, dur, 6701)
    estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    planos(sc, [(30, [(1, (0.0, -2.2, 1.7), (0.0, -6.0, 1.55)), (F(0.9), (0.0, -2.4, 1.7), (0.0, -6.0, 1.55))]),
                (36, [(F(0.9) + 1, (0.4, -2.8, 1.65), (0.1, -6.0, 1.6)), (F(dur), (0.3, -3.0, 1.7), (0.1, -6.0, 1.6))])])


ESCENAS = {"gancho": s_gancho, "contexto": s_contexto, "centro": s_centro, "chilena": s_chilena,
           "buffon": s_buffon, "aplausos": s_aplausos, "fichaje": s_fichaje, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("¡EL ESTADIO RIVAL!", "amarillo", 0.15, 2.5), ("APLAUDIÓ ESTE GOL", "blanco", 2.55, None)],
    "contexto": [("TURÍN 2018", "blanco", 0.15, 1.55), ("CUARTOS DE CHAMPIONS", "amarillo", 1.63, 2.75),
                 ("JUVENTUS - REAL MADRID", "blanco", 2.83, None)],
    "centro": [("MINUTO 64", "amarillo", 0.15, 1.5), ("CENTRO ALTO", "blanco", 1.97, 3.4),
               ("POR DETRÁS", "blanco", 3.47, None)],
    "chilena": [("SALTA...", "blanco", 0.15, 1.2), ("DE ESPALDAS", "blanco", 1.27, 2.7), ("¡DE CHILENA!", "amarillo", 2.75, None)],
    "buffon": [("BUFFON SOLO MIRA", "blanco", 0.15, 1.7), ("¡GOLAZO!", "amarillo", 1.79, None)],
    "aplausos": [("LA AFICIÓN RIVAL...", "blanco", 1.05, 3.1), ("¡LE APLAUDE!", "amarillo", 3.17, None)],
    "fichaje": [("3 MESES DESPUÉS", "blanco", 0.15, 1.5), ("¡FICHÓ POR LA JUVENTUS!", "amarillo", 1.55, None)],
    "cierre": [("¿LA MEJOR CHILENA?", "amarillo", 0.15, 1.4), ("COMENTA", "blanco", 1.45, None)],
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
