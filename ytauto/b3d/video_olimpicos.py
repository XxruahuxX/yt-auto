"""«El gol que Messi y Cristiano nunca han metido»: el gol olímpico (directo de córner).

Escenas: gancho (la curva pasa por encima de los dos y entra), cero (del banderín a la escuadra; un 0 para cada uno),
neymar (lo mete y se lleva la mano a la oreja), mundial (Colombia 1962, a Yashin), rey (Gülesin sobre 32 balones) y
cierre (los dos se pelean por el banderín y enlaza con el gancho).

El córner y la portería van sobre una línea de fondo girada: L(u, v, z) = u metros desde el banderín hacia la portería,
v metros hacia dentro del campo.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_olimpicos SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_olimpicos --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/167_goles_olimpicos.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(nunca=1.19, gol=2.59),
    "cero": dict(corner=0.53, olimpico=1.51, dos=2.79, cero=3.27),
    "neymar": dict(si=0.45, clavo=0.99, santos=1.63),
    "mundial": dict(colombiano=1.01, ano=1.77, yashin=3.47),
    "rey": dict(rey=0.25, gulesin=1.23, cuentan=2.07, treinta=2.43),
    "cierre": dict(suyo=0.79, messi=1.37, cristiano=1.85),
}

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import key, mat, srgb
    from .escenario import _net, _strip, balon, cesped, cielo
    from .famosos import barba, gorra
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import portero
    from .video_iberia import _mat, corona, de_pie, numero, oro_m
    from .video_leyendas import ASIENTOS, HINCHAS, contador
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, chute
    from .video_robots import cr7, messi
    from .video_temblor import _alto, _caja, _cilindro, _vacio, guardia, jarras, manos_cabeza, mirar_a

OUT = "/tmp"
C = (2.0, -4.2)                       # banderín
DIR, DENTRO = (-0.6, -0.8), (-0.8, 0.6)
U0, U1, ALTO = 4.4, 9.0, 3.1          # postes y larguero
YAW_G = math.atan2(DENTRO[0], -DENTRO[1])       # el que mira desde la portería hacia el campo
DUO = ((0.66, -5.0), (-0.66, -5.0))
R_BAL = 0.19
ONDAS: list = []


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


def L(u, v=0.0, z=0.0):
    return Vector((C[0] + DIR[0] * u + DENTRO[0] * v, C[1] + DIR[1] * u + DENTRO[1] * v, z))


CURVA = (L(0.15, 0.2, R_BAL), L(2.2, 2.5, 2.4), L(6.6, 3.2, 4.4), L(8.2, 0.05, 2.45))
CORTA = (L(0.15, 0.2, R_BAL), L(1.6, 2.6, 2.4), L(3.8, 2.2, 2.6), L(5.1, 0.05, 0.75))       # 1962: al primer palo
ARRIBA = (Vector((1.7, -4.3, 2.35)), Vector((0.7, -4.2, 2.9)), Vector((-0.6, -4.2, 2.95)), Vector((-1.8, -4.4, 2.5)))


def curva(s, pts=CURVA):
    a, b, c, d = pts
    v = 1 - s
    return a * v ** 3 + b * 3 * v * v * s + c * 3 * v * s * s + d * s ** 3


# ------------------------------------------------------------------ campo, balón y estela
def corner(brazos=0.45, botes=(), porteria=True, bandera=True):
    """Césped, grada, línea de fondo girada, área, cuarto de círculo, banderín y portería."""
    cielo(sol_elev=30)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)            # el sol del cielo, detrás de la cámara (si no, sale blanco junto al banderín)
    cesped()
    vt.publico(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))
    m = mat("linea", srgb(245, 245, 240), 0.7)
    for nom, pts in (("fondo", [L(0), L(11.8)]), ("banda", [L(0), L(0, 11)]), ("area", [L(2.9), L(2.9, 3.0), L(10.6, 3.0), L(10.6)]),
                     ("cuarto", [L(0.75 * math.cos(a), 0.75 * math.sin(a)) for a in [math.pi / 2 * i / 14 for i in range(15)]])):
        _strip("c_" + nom, [(p.x, p.y) for p in pts], 0.1, m)
    if bandera:
        banderin(L(0))
    if not porteria:
        return
    post, r = mat("poste", srgb(250, 250, 250), 0.25, coat=0.5), 0.085
    for i, u in enumerate((U0, U1)):
        _cilindro(f"poste{i}", L(u), L(u, 0, ALTO), r, post, verts=24)
    _cilindro("larguero", L(U0 - r, 0, ALTO), L(U1 + r, 0, ALTO), r, post, verts=24)
    red = mat("red", srgb(245, 245, 245), 0.6)
    v1, v2 = -0.7, -1.3
    for o in (_net("red_fondo", [L(U0, v2), L(U1, v2), L(U1, v1, ALTO), L(U0, v1, ALTO)], 26, 17, red),
              _net("red_techo", [L(U0, v1, ALTO), L(U1, v1, ALTO), L(U1, 0, ALTO), L(U0, 0, ALTO)], 26, 4, red),
              _net("red_lado0", [L(U0), L(U0, v2), L(U0, v1, ALTO), L(U0, 0, ALTO)], 8, 17, red),
              _net("red_lado1", [L(U1), L(U1, v2), L(U1, v1, ALTO), L(U1, 0, ALTO)], 8, 17, red)):
        o.modifiers["hilos"].thickness = 0.02
    while ONDAS:
        red_ondea(ONDAS.pop())


def banderin(loc, nombre="banderin", alto=1.45):
    r = _vacio(nombre, loc)
    _cilindro(nombre + "_palo", (0, 0, 0), (0, 0, alto), 0.028, _mat("palo", (250, 250, 250), 0.35, 0.4), r)
    tela = _mat("tela_corner", (232, 34, 48), 0.45, 0.3)
    for i in range(4):
        _caja(f"{nombre}_tela{i}", (-0.075 - 0.13 * i, 0.03 * math.sin(i * 1.7), alto - 0.2), (0.135, 0.018, 0.36 - 0.045 * i),
              tela, r)
    return r


def red_ondea(f):
    """La red se hincha en f. Si la portería aún no está montada, se apunta y lo hace corner()."""
    r = bpy.data.objects.get("red_fondo")
    if r is None:
        ONDAS.append(f)
        return
    for df, k, z in ((-1, 0, 0), (2, -0.35, 0.03), (6, 0.08, 0), (11, 0, 0)):
        r.location = Vector((DENTRO[0] * k, DENTRO[1] * k, z))
        r.keyframe_insert("location", frame=f + df)


def _clave(o, f, loc, **kw):
    o.location = Vector(loc)
    o.keyframe_insert("location", frame=f)
    for k, v in kw.items():
        setattr(o, k, v)
        o.keyframe_insert(k, frame=f)


def fuera(o, f0, f1):
    """Solo se ve entre f0 y f1."""
    for f, h in ((1, f0 > 1), (f0, False), (f1 + 1, True)):
        o.hide_render = h
        o.keyframe_insert("hide_render", frame=f)


def vuelo(nombre, pts, f0, f1, s0=0.0, s1=1.0, f_fin=None, n=30, red=True, r=R_BAL, espera=1):
    """Balón que recorre `pts` entre f0 y f1 (de s0 a s1) y deja una estela de oro. Con `red`, acaba dentro de la portería."""
    b = balon((0, 0, 0), r)
    b.name = nombre
    _clave(b, espera, curva(s0, pts), rotation_euler=(0, 0, 0))
    for f in range(f0, f1 + 1):
        s = s0 + (s1 - s0) * (f - f0) / max(1, f1 - f0)
        _clave(b, f, curva(s, pts), rotation_euler=(-s * 26, s * 5, s * 12))
    if red:
        p = pts[3]
        q = p + Vector((-DENTRO[0] * 0.85, -DENTRO[1] * 0.85, -0.15))
        _clave(b, f1 + 4, q, rotation_euler=(-29, 5, 13))
        _clave(b, f1 + 13, Vector((q.x, q.y, r)), rotation_euler=(-32, 5, 13))
        red_ondea(f1 + 3)
    o_m = oro_m()
    for i in range(n):
        s = i / n * s1
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03 + 0.03 * i / n, location=curva(s, pts), segments=12, ring_count=8)
        o = bpy.context.active_object
        o.name = f"{nombre}_estela{i}"
        o.data.materials.append(o_m)
        o.visible_shadow = False
        fa = max(f0, round(f0 + (f1 - f0) * (s - s0) / (s1 - s0)) + 1)
        if f_fin and fa > f_fin:
            o.hide_render = True
        elif fa > 1:
            fuera(o, fa, f_fin or 9999)
        elif f_fin:
            fuera(o, 1, f_fin)
    if f_fin:
        fuera(b, 1, f_fin)
    return b


# ------------------------------------------------------------------ personajes
def esconder(p, f0, f1, loc, yaw):
    loc = Vector(loc)
    if f0 > 1:
        for f in (1, f0 - 1):
            p.place(loc - Vector((0, 0, 12)), yaw, f)
    for f, dz in ((f0, 0), (f1, 0), (f1 + 1, -12)):
        p.place(loc + Vector((0, 0, dz)), yaw, f)


def lanza(p, fk, f_fin, hacia=(3.0, 2.4)):
    """Carrera corta y golpeo al balón del córner en fk; se queda mirando hasta f_fin."""
    b, d = L(0.15, 0.2), L(*hacia)
    yaw = mirar_a(b, d)
    c, s = math.cos(yaw), math.sin(yaw)

    def pos(x, y):
        return Vector((b.x + c * x - s * y, b.y + s * x + c * y, 0))

    f0 = max(1, fk - 11)
    if fk - 4 > f0 + 2:
        p.correr(f0, fk - 4, tuple(pos(0.55, 1.5)), tuple(pos(0.32, 0.52)), yaw, pasos_s=3.0, amp=0.7)
    chute(p, fk - 3, tuple(pos(0.32, 0.52)), yaw)
    p.reposo(fk + 13)
    p.place(tuple(pos(0.32, 0.52)), yaw, f_fin)
    return pos(0.32, 0.52), yaw


def vuela(p, f, base, lado, alto=0.55):
    """El portero se lanza en f; lado −1: hacia el segundo palo, +1: hacia el primero."""
    base = Vector(base)
    v = Vector((-DIR[0], -DIR[1], 0)) * lado
    p.place(base, YAW_G, f - 5)
    guardia(p, f - 5)
    for df, k, z, ry in ((3, 0.35, alto * 0.7, 0.8), (7, 0.75, alto, 1.2), (14, 1.0, 0.24, 1.5)):
        q = base + v * k + Vector((0, 0, z))
        p.root.location, p.root.rotation_euler = q, (0, -ry * lado, YAW_G)
        p.root.keyframe_insert("location", frame=f + df)
        p.root.keyframe_insert("rotation_euler", frame=f + df)
    p.pose(f + 3, hips=(-0.1, -0.1), knees=(0.15, 0.4), shoulders=((-2.7, 0.6), (-2.7, -0.6)), elbows=(-0.1, -0.1))
    p.pose(f + 14, hips=(-0.2, -0.1), knees=(0.3, 0.2), shoulders=((-2.5, 0.8), (-2.5, -0.8)), elbows=(-0.3, -0.3))


def mano_oreja(p, f):
    p.pose(f, shoulders=((0.25, 0.75), (-2.05, -0.9)), elbows=(-1.5, -1.75), lean=-0.05)


def ney_santos():
    p = Personaje("ney", kit=(248, 248, 250), num="10", pelo="rizos", pelo_col=(48, 32, 20), piel=(196, 140, 100),
                  ojos=(60, 40, 24), pantalon=(248, 248, 250), medias=(248, 248, 250), ribete=(20, 20, 24)).build()
    barba(p, (40, 28, 18), grosor=0.01, densa=False, perilla=True)
    return _alto(p, 1.75)


def coll():
    """Colombiano de 1962: camiseta azul oscuro."""
    return _alto(Personaje("coll", kit=(24, 40, 110), num="8", pelo="raya", pelo_col=(26, 18, 14), piel=(206, 154, 116),
                           ojos=(50, 34, 20), pantalon=(246, 246, 248), medias=(24, 40, 110), ribete=(250, 210, 40)).build(), 1.72)


def yashin():
    """Todo de negro y con gorra."""
    p = Personaje("yashin", kit=(20, 20, 26), num="1", pelo="raya", pelo_col=(70, 50, 34), piel=(238, 198, 170),
                  ojos=(80, 100, 120), pantalon=(20, 20, 26), medias=(20, 20, 26), ribete=(70, 70, 80), guantes=True).build()
    gorra(p, (34, 34, 44), (20, 20, 26))
    return _alto(p, 1.89)


def gulesin():
    p = Personaje("gulesin", kit=(214, 26, 40), num="9", pelo="raya", pelo_col=(30, 22, 16), piel=(226, 178, 142),
                  ojos=(60, 42, 26), pantalon=(248, 248, 250), medias=(214, 26, 40), ribete=(250, 250, 250)).build()
    barba(p, (34, 24, 18), grosor=0.014, densa=False, bigote=True)
    return _alto(p, 1.84)


def duo(f0, f1):
    a, b = messi(), cr7()
    for p, (x, y) in zip((a, b), DUO):
        p.reposo(1)
        esconder(p, f0, f1, (x, y, 0), math.pi)
    return a, b


def mira_curva(p, f0, f1, desfase=0.0):
    """La cabeza sigue el balón que pasa por encima, de izquierda a derecha en pantalla."""
    for i in range(5):
        u = i / 4
        p.cabeza(round(f0 + (f1 - f0) * u), -0.45 + 0.9 * u + desfase, -0.42)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """El balón pasa por encima de los dos, con la boca abierta, y entra por la escuadra."""
    t = T["gancho"]
    fc, fg = F(t["nunca"] - 0.05), F(t["gol"] + 0.15)
    a, b = duo(1, fc - 1)
    for p, d in ((a, 0.1), (b, -0.1)):
        p.expresion(1, "sorpresa")
        mira_curva(p, 1, fc - 2, d)
    a.pose(1, shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.2, -0.2))
    b.pose(1, shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.2, -0.2))
    manos_cabeza(b, fc - 4)
    vuelo("arriba", ARRIBA, 1, fc + 3, s0=0.3, s1=1.0, f_fin=fc - 1, red=False, r=0.21, n=26)
    pb = vuelo("pelota", CURVA, fc, fg, s0=0.18, n=60)
    fuera(pb, fc, 9999)
    g = portero(L(6.7, 0.35), YAW_G)
    g.expresion(1, "sorpresa")
    vuela(g, fg - 6, L(6.9, 0.35), -1)
    corner(botes=[(t["gol"], 99, 0.2)])
    confeti_desde(L(6.5, 1.0), 2.4, 4.2, 80, fg + 2, F(dur) + 24, 671)
    cm = _planos(sc, [(28, [(1, (0.25, -1.1, 1.45), (0.0, -5.0, 1.72)), (fc - 1, (-0.1, -1.4, 1.5), (0.0, -5.0, 1.78))]),
                      (26, [(fc, (-0.4, -0.8, 1.7), (-0.9, -8.0, 2.3)), (fg, (-1.0, -1.5, 1.6), (-2.2, -9.6, 2.1)),
                            (F(dur), (-1.2, -1.9, 1.55), (-2.4, -9.8, 2.0))])])
    temblor(cm, fg + 1, 7, 0.05, 11)


def s_cero(sc, dur):
    """La cámara va del banderín a la escuadra detrás del balón; después, un 0 de oro para cada uno."""
    t = T["cero"]
    fd, fz = F(t["dos"] - 0.08), F(t["cero"] - 0.2)        # el 0 aterriza con la palabra
    f0, fg = F(t["corner"] - 0.1), F(t["olimpico"] + 0.2)
    vuelo("pelota", CURVA, f0, fg, f_fin=fd - 1, n=60)
    g = portero(L(6.7, 0.35), YAW_G)
    g.expresion(1, "sorpresa")
    vuela(g, fg - 6, L(6.9, 0.35), -1)
    q = g.root.location.copy()
    g.place(q, YAW_G, fd - 1)
    g.root.rotation_euler = (0, 1.5, YAW_G)
    g.root.keyframe_insert("rotation_euler", frame=fd - 1)
    key(g.root, fd, location=q - Vector((0, 0, 12)))
    a, b = duo(fd, F(dur) + 4)
    for p, d in ((a, 0.12), (b, -0.12)):
        p.expresion(1, "neutral")
        p.cabeza(fd, d, -0.3)
        p.cabeza(fz + 4, d, -0.3)
        p.cabeza(fz + 10, 0.0, 0.08)
        p.expresion(fz + 4, "triste")
        p.pose(fd, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    b.expresion(fz + 4, "enfadado")
    b.pose(fz + 10, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
    a.pose(fz + 10, shoulders=((-0.25, 0.75), (-0.25, -0.75)), elbows=(-1.1, -1.1))
    m = oro_m()
    for i, (x, y) in enumerate(DUO):
        z = 2.95 if i == 0 else 3.12
        o = numero(f"cero{i}", "0", (x, y, z), 0.75, m)
        fi = fz + 2 * i
        for f, dz in ((fi - 1, 2.6), (fi + 4, 0.0), (fi + 6, 0.12), (fi + 8, 0.0)):
            _clave(o, f, (x, y, z + dz))
        fuera(o, fi - 1, 9999)
    corner(botes=[(t["olimpico"], t["dos"], 0.2)])
    cm = _planos(sc, [(28, [(1, (0.35, -0.9, 1.35), (1.7, -4.6, 0.95)), (f0, (0.3, -0.8, 1.4), (1.55, -4.8, 1.05)),
                            (round((f0 + fg) / 2), (-0.4, -1.1, 1.6), (-0.6, -7.4, 1.9)), (fg, (-1.0, -1.7, 1.6), (-2.1, -9.6, 2.0)),
                            (fd - 1, (-1.2, -2.3, 1.55), (-2.3, -9.7, 1.95))]),
                      (28, [(fd, (-0.2, -1.0, 1.45), (0.0, -5.0, 2.0)), (F(dur), (0.15, -0.8, 1.5), (0.0, -5.0, 2.05))])])
    temblor(cm, fg + 1, 6, 0.045, 21)
    temblor(cm, fz + 4, 5, 0.03, 22)


def s_neymar(sc, dur):
    """La pone en la escuadra desde el córner y se lleva la mano a la oreja."""
    t = T["neymar"]
    fk, fg, fs = F(t["si"] - 0.05), F(t["clavo"] + 0.3), F(t["santos"] - 0.08)
    p = ney_santos()
    p.expresion(1, "picaro")
    q, yaw = lanza(p, fk, fs - 1)
    vuelo("pelota", CURVA, fk, fg, f_fin=fs - 1, n=60)
    g = portero(L(6.7, 0.35), YAW_G)
    g.expresion(1, "sorpresa")
    vuela(g, fg - 6, L(6.9, 0.35), -1)
    p.place((0.0, -5.0, 0), math.pi, fs)
    p.expresion(fs, "feliz")
    p.cabeza(fs - 1, 0.0, 0.0)
    p.reposo(fs)
    mano_oreja(p, fs + 6)
    p.cabeza(fs + 6, 0.3, -0.05, 0.16)
    p.cabeza(F(dur), 0.4, -0.05, 0.2)
    corner(brazos=0.6, botes=[(t["clavo"] + 0.3, 99, 0.2)])
    confeti_desde((0, -5.4, 0), 2.4, 4.2, 90, fs, F(dur) + 24, 673)
    cm = _planos(sc, [(26, [(1, (0.5, -0.3, 1.4), (2.45, -4.6, 1.3)), (fk, (0.3, -0.5, 1.45), (2.0, -4.9, 1.35)),
                            (round((fk + fg) / 2), (-0.6, -1.2, 1.6), (-0.7, -7.6, 1.8)), (fg, (-1.0, -1.7, 1.6), (-2.1, -9.6, 2.0)),
                            (fs - 1, (-1.1, -2.1, 1.55), (-2.2, -9.7, 1.95))]),
                      (30, [(fs, (-0.35, -1.7, 1.4), (0.0, -5.0, 1.45)), (F(dur), (0.0, -2.1, 1.45), (0.0, -5.0, 1.5))])])
    temblor(cm, fg + 1, 6, 0.045, 31)


def s_mundial(sc, dur):
    """1962: el colombiano la pega cerrada, al primer palo, y Yashin no llega."""
    t = T["mundial"]
    fc, fy = F(t["ano"] + 0.55), F(t["yashin"] - 0.05)
    fg = fy + 4
    fk = min(fc - 6, F(t["ano"] + 0.2))
    c = coll()
    c.expresion(1, "picaro")
    c.cabeza(1, 0.0, 0.0)
    b, d = L(0.15, 0.2), L(3.0, 2.4)
    lanza(c, fk, fc)
    ya = mirar_a(b, d)
    k = Vector((c.root.location.x, c.root.location.y, 0))
    atras = Vector((-math.sin(ya), math.cos(ya), 0))
    c.place(k + atras * 1.1, math.pi - 0.15, 1)
    jarras(c, 1)
    fa = max(8, fk - 13)
    c.place(k + atras * 1.1, math.pi - 0.15, fa - 5)
    jarras(c, fa - 5)
    c.place(k + atras * 1.0, ya, fa)
    vuelo("pelota", CORTA, fk, fg, n=40)
    y = yashin()
    base = L(6.7, 0.45)
    y.place(base, YAW_G, 1)
    guardia(y, 1)
    y.expresion(1, "enfadado")
    y.expresion(fy, "sorpresa")
    vuela(y, fg - 5, base, 1, 0.35)
    y.cabeza(fg - 2, 0.0, 0.0)
    y.cabeza(fg + 7, 0.0, -0.6)                       # la cara, hacia la cámara
    corner(botes=[(t["yashin"] + 0.2, 99, 0.2)])
    confeti_desde(L(5.6, 1.2), 2.4, 4.2, 90, fg + 2, F(dur) + 24, 674)
    cm = _planos(sc, [(30, [(1, (0.9, -0.5, 1.35), (3.2, -4.6, 1.4)), (fc - 1, (0.5, -0.5, 1.45), (2.5, -4.7, 1.4))]),
                      (28, [(fc, (-2.6, -2.8, 1.15), (-1.6, -9.3, 1.6)), (fg, (-2.2, -3.4, 1.05), (-1.0, -8.8, 1.45)),
                            (F(dur), (-2.0, -3.7, 1.1), (-0.7, -8.6, 0.55))])])
    temblor(cm, fg + 1, 8, 0.055, 41)


def _monton(n=32, r=0.2):
    """32 balones apilados en cuatro capas; devuelve la altura de la cima."""
    b0 = Vector((0.0, -6.2, 0))
    k = 0
    for capa, cuantos in enumerate((14, 10, 6, 2)):
        dx, dy = (0.0, 0.0) if capa % 2 == 0 else (r, r * 0.58)
        pts = []
        for i in range(-5, 6):
            for j in range(-5, 6):
                pts.append((2 * r * (i + 0.5 * (j % 2)) + dx, 2 * r * 0.866 * j + dy))
        cx, cy = (0.1, 0.0) if capa < 3 else (0.0, 0.0)
        pts.sort(key=lambda q: (q[0] - cx) ** 2 + (q[1] - cy) ** 2 * 1.02)
        for x, y in pts[:cuantos]:
            o = balon(b0 + Vector((x, y, r + capa * r * 1.633)), r)
            o.name = f"monton{k}"
            o.rotation_euler = (k * 1.3, k * 0.7, k * 2.1)
            k += 1
    assert k == n
    return 2 * r + 3 * r * 1.633


def s_rey(sc, dur):
    """Gülesin en jarras sobre 32 balones; le cae la corona y el contador llega a 32."""
    t = T["rey"]
    fr, f0, f1 = F(t["rey"] + 0.1), F(t["cuentan"] - 0.1), F(t["treinta"] + 0.15)
    z = _monton() - 0.03
    p = gulesin()
    base = Vector((0.0, -6.2, z))
    p.place(base, math.pi, 1)
    jarras(p, 1)
    p.expresion(1, "sorpresa")
    p.cabeza(1, 0.0, -0.3)
    p.cabeza(fr + 3, 0.0, 0.12)
    p.cabeza(fr + 9, 0.0, 0.0)
    p.expresion(fr + 6, "feliz")
    k = corona("corona", (0, 0, 0), 1.35)
    k.parent = p.neck
    for f, dz in ((1, 0.9), (fr + 3, 0.0), (fr + 5, 0.08), (fr + 7, 0.0)):
        _clave(k, f, (0, 0.02, 0.72 + dz))
    for f in (f1, f1 + 6, f1 + 12):
        p.pose(f, shoulders=((-0.2, 2.3 if f != f1 + 6 else 2.0), (-0.2, -2.3 if f != f1 + 6 else -2.0)), elbows=(-0.1, -0.1))
    jarras(p, f1 - 7)
    contador("goles", ("8", "16", "24", "32"), f0, f1, (0, -6.4, z + 3.85), 0.9)
    corner(porteria=False, bandera=False, botes=[(t["treinta"], 99, 0.18)])
    confeti_desde((0, -6.4, 0), 2.6, 5.0, 110, f1, F(dur) + 24, 675)
    zm = z + 0.95
    cm = _planos(sc, [(28, [(1, (0.7, -2.4, 1.2), (0.0, -6.2, zm + 0.5)), (F(t["gulesin"]), (0.3, -2.0, 1.5), (0.0, -6.2, zm + 0.15)),
                            (f0 - 1, (0.1, -1.8, 1.6), (0.0, -6.2, zm + 0.1))]),
                      (28, [(f0, (-0.4, -0.7, 1.6), (0.0, -6.2, zm + 1.0)), (F(dur), (0.0, -0.3, 1.7), (0.0, -6.2, zm + 1.0))])])
    temblor(cm, fr + 3, 5, 0.03, 51)
    temblor(cm, f1 + 1, 6, 0.045, 52)


def s_cierre(sc, dur):
    """Cara a cara junto al banderín, cada uno tirando de su lado; pasa otro balón y vuelven a mirar arriba."""
    t = T["cierre"]
    fa = F(t["cristiano"] + 0.35)
    a, b = messi(), cr7()
    for p, s, (x, y) in ((a, 1, DUO[0]), (b, -1, DUO[1])):
        yaw = math.pi + s * 0.95                     # hacia dentro
        x0 = x * 0.92
        p.expresion(1, "enfadado")
        for i, f in enumerate(range(1, fa - 5, 6)):
            tira = 0.06 * (1 if i % 2 else -1)
            p.place((x0 + tira, y, 0), yaw, f)
            sh = [[-1.15, 0.12], [-1.15, -0.12]]
            p.pose(f, hips=(-0.35, 0.35), knees=(0.3, 0.3), shoulders=sh, elbows=(-0.25, -0.25),
                   lean=-0.08 * (1 if (i % 2) == (s > 0) else -1))
        fm = F(t["messi"] if s > 0 else t["cristiano"])
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(fm - 3, 0.0, 0.0)
        p.cabeza(fm + 2, -s * 0.8, 0.0)              # mira a cámara en su nombre
        p.expresion(fm + 2, "feliz" if s > 0 else "picaro")
        p.place((x, y, 0), math.pi, fa + 2)
        p.pose(fa + 2, shoulders=((0.05, 0.3), (0.05, -0.3)), elbows=(-0.2, -0.2))
        p.expresion(fa + 2, "sorpresa")
        p.cabeza(fa + 3, -0.45, -0.42)
        p.cabeza(F(dur) + 2, -0.2, -0.42)
    ban = banderin((0.0, -4.85, 0), "disputado")
    for i, f in enumerate(range(1, fa - 5, 6)):
        ban.rotation_euler = (0, 0.12 if i % 2 else -0.12, 0)
        ban.keyframe_insert("rotation_euler", frame=f)
    vuelo("arriba", ARRIBA, fa, F(dur) + 12, s0=0.0, s1=0.55, red=False, r=0.21, n=16)
    fuera(bpy.data.objects["arriba"], fa, 9999)
    corner(botes=[(0.5, 99, 0.16)], bandera=False)
    _planos(sc, [(28, [(1, (-0.35, -1.1, 1.35), (0.0, -5.0, 1.85)), (F(t["messi"]) - 1, (0.0, -1.2, 1.4), (0.0, -5.0, 1.85)),
                       (fa, (0.15, -1.2, 1.4), (0.0, -5.0, 1.8)), (F(dur), (0.25, -1.1, 1.45), (0.0, -5.0, 1.72))])])


ESCENAS = {"gancho": s_gancho, "cero": s_cero, "neymar": s_neymar, "mundial": s_mundial, "rey": s_rey, "cierre": s_cierre}
TOMAS = {"rey": [(1.2, 2.0, "corto", "gulesin"), (2.0, 9.0, "base")],     # el 32, entero
         "neymar": [(0.0, 0.53, "pie", "ney"), (0.53, 9.0, "base")],       # el golpeo, de cerca
         "mundial": [(0.0, 0.97, "corto", "coll"), (0.97, 1.70, "base"), (1.70, 2.10, "pie", "coll", {"giro": 0.2}), (2.10, 2.33, "base"), (2.33, 3.43, "contra", "yashin"), (3.43, 9.0, "base")]}
ROTULOS = {
    "gancho": [("NUNCA", "rojo", T["gancho"]["nunca"], None)],
    "cero": [("GOL OLÍMPICO", "amarillo", T["cero"]["olimpico"] - 0.1, T["cero"]["dos"] - 0.22), ("CERO", "rojo", T["cero"]["cero"], None)],
    "neymar": [("NEYMAR SÍ", "amarillo", T["neymar"]["si"], None)],
    "mundial": [("MUNDIAL 1962", "blanco", T["mundial"]["ano"], T["mundial"]["yashin"] - 0.2), ("¡A YASHIN!", "amarillo", T["mundial"]["yashin"], None)],
    "rey": [("GÜLESIN", "blanco", T["rey"]["gulesin"], T["rey"]["treinta"] - 0.1), ("32", "amarillo", T["rey"]["treinta"], None)],
    "cierre": [("¿MESSI O CR7?", "amarillo", T["cierre"]["messi"], None)],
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
