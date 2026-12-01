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


def _puntos(sc, co, f, solo_manos=False):
    """Vértices (en el mundo) del portero en el fotograma f: guantes y pulgares, o todo el cuerpo."""
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith(co.n + "_"):
            continue
        if solo_manos and "_mano" not in o.name and "_pulgar" not in o.name:
            continue
        oe = o.evaluated_get(dg)
        vs = oe.data.vertices
        pts += [oe.matrix_world @ v.co for v in list(vs)[:: max(1, len(vs) // 300)]]
    return pts


def _catmull(cps, f):
    """Posición en el fotograma f de una curva Catmull-Rom que pasa por cps = [(fotograma, Vector), ...]."""
    for i in range(len(cps) - 1):
        (f1, p1), (f2, p2) = cps[i], cps[i + 1]
        if f1 <= f <= f2:
            p0 = cps[i - 1][1] if i > 0 else p1 + (p1 - p2)
            p3 = cps[i + 2][1] if i + 2 < len(cps) else p2 + (p2 - p1)
            t = (f - f1) / (f2 - f1)
            return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
    return cps[-1][1]


def _manos(co, f, x, giro, codo, **kw):
    """Brazos al frente; giro (rad) junta las manos: con 0,27 queda entre las palmas el ancho del balón."""
    co.pose(f, shoulders=((x, 0), (x, 0)), elbows=(codo, codo), **kw)
    key(co.sh["L"], f, rotation_euler=(x, 0, giro))
    key(co.sh["R"], f, rotation_euler=(x, 0, -giro))


def _contacto(sc, co, f):
    """Centro del balón justo entre los dos guantes en el fotograma f (tocando las dos palmas)."""
    g = _puntos(sc, co, f, solo_manos=True)
    izq = [q for q in g if q.x > 0]
    der = [q for q in g if q.x <= 0]
    b0 = (sum(izq, Vector()) / len(izq) + sum(der, Vector()) / len(der)) / 2
    b0.z += 0.02
    return b0


def _atrapa(sc, co, sa, ball, fk, dur):
    """Guantes húmedos: el balón entra entre las palmas y se queda clavado, sin girar; salpica un poco de agua,
    se lo lleva al pecho (el balón va pegado a los guantes) y sonríe."""
    L = fk + int(0.45 * FPS)
    _manos(co, L - 5, -1.3, 0.27, -0.55, knees=(0.25, 0.25), lean=0.15)
    _manos(co, L + 2, -1.3, 0.27, -0.55, knees=(0.25, 0.25), lean=0.15)
    _manos(co, L + 10, -1.1, 0.29, -1.0, knees=(0.15, 0.15), lean=0.05)     # se lo lleva al pecho
    _manos(co, F(dur), -1.1, 0.29, -1.0, knees=(0.15, 0.15), lean=0.05)
    co.expresion(L - 6, "enfadado")
    co.expresion(L, "enfadado")                         # concentrado hasta que lo atrapa
    co.expresion(L + 4, "feliz")
    co.expresion(L + 16, "picaro")
    co.cabeza(L + 2, 0, 0.0, 0)
    co.cabeza(L + 9, 0, 0.3, 0)                         # mira el balón en sus manos
    co.cabeza(L + 18, -0.2, -0.05, 0)                   # y luego a cámara, orgulloso
    co.mirar(L + 9, 0, -0.3)
    co.mirar(L + 18, -0.2, 0.0)
    sa.expresion(L + 8, "triste")
    b0 = _contacto(sc, co, L + 1)
    tiro(ball, fk, (0, 0, 0.11), tuple(b0), 0.45, arco=0.2)
    for f in range(L + 1, F(dur) + 1):
        bola(ball, f, tuple(b0), (-25.0, 0, 0))         # quieto respecto a las manos: no gira
    # pegado a los guantes: hijo del antebrazo derecho desde el contacto
    sc.frame_set(L)
    con = ball.constraints.new("CHILD_OF")
    con.target = co.el["R"]
    con.inverse_matrix = co.el["R"].matrix_world.inverted()
    con.influence = 0.0
    con.keyframe_insert("influence", frame=L - 1)
    con.influence = 1.0
    con.keyframe_insert("influence", frame=L)
    key(ball, L - 1, scale=(1, 1, 1))
    key(ball, L + 1, scale=(0.9, 1.05, 1.05))           # se aplasta un poco al clavarse
    key(ball, L + 4, scale=(1, 1, 1))
    gotas(L, tuple(b0 + Vector((0.12, 0.05, 0.05))), tuple(b0 + Vector((0.42, 0.2, 0.18))), n=9, seed=7,
          col=(170, 215, 255), nombre="salpica_i")
    gotas(L, tuple(b0 + Vector((-0.12, 0.05, 0.05))), tuple(b0 + Vector((-0.42, 0.2, 0.18))), n=9, seed=8,
          col=(170, 215, 255), nombre="salpica_d")
    return L


def _escurre(sc, co, sa, ball, fk, dur):
    """Guantes secos: el balón entra entre las palmas, gira sin agarre, al apretar sale disparado hacia arriba
    (las manos aplauden en el vacío), pasa junto a su cabeza y cae dentro de la portería."""
    L = fk + int(0.45 * FPS)                           # llegada a las manos (como tiro(..., 0.45))
    _manos(co, L - 5, -1.3, 0.27, -0.55, knees=(0.25, 0.25), lean=0.15)
    _manos(co, L + 3, -1.3, 0.27, -0.55, knees=(0.25, 0.25), lean=0.15)
    # aprieta: las palmas se juntan donde estaba el balón (aplauden en el vacío)
    _manos(co, L + 7, -1.38, 0.41, -0.62, knees=(0.25, 0.25), lean=0.13)
    # intenta atraparlo en el aire, tarde; se gira a verlo entrar y acaba mirándose los guantes
    co.pose(L + 13, knees=(0.15, 0.15), shoulders=((-2.3, 0.25), (-2.0, -0.05)), elbows=(-0.35, -0.45), lean=-0.05)
    co.pose(L + 21, knees=(0.2, 0.2), shoulders=((-0.5, 0.25), (-0.4, -0.2)), elbows=(-0.4, -0.4), lean=0.1)
    co.pose(L + 30, knees=(0.15, 0.15), shoulders=((-0.75, 0.12), (-0.75, -0.12)), elbows=(-1.55, -1.55), lean=0.2)
    co.expresion(L - 6, "enfadado")
    co.expresion(L + 4, "sorpresa")
    co.expresion(L + 8, "dolor")
    co.expresion(L + 24, "triste")
    co.cabeza(L + 2, 0, 0.0, 0)
    co.cabeza(L + 11, 0.35, -0.45, 0)                 # cabeza: pitch < 0 mira arriba
    co.cabeza(L + 20, 1.1, 0.1, 0)
    co.cabeza(L + 25, 1.1, 0.1, 0)
    co.cabeza(L + 31, 0.0, 0.35, 0)                   # se mira los guantes
    co.mirar(L + 2, 0, 0)
    co.mirar(L + 11, 0.3, 0.4)
    co.mirar(L + 20, 0.5, 0.0)
    co.mirar(L + 31, 0.0, -0.3)
    sa.expresion(L + 22, "feliz")
    # punto de contacto: centrado entre los dos guantes, a su altura y profundidad
    g = _puntos(sc, co, L + 1, solo_manos=True)
    izq = [q for q in g if q.x > 0]
    der = [q for q in g if q.x <= 0]
    ci = sum(izq, Vector()) / len(izq)
    cd = sum(der, Vector()) / len(der)
    b0 = (ci + cd) / 2
    b0.z += 0.02
    rb = 0.11
    cps = [(L, b0), (L + 3, b0 + Vector((0.0, 0.01, 0.03))), (L + 5, b0 + Vector((0.05, 0.02, 0.15))),
           (L + 8, b0 + Vector((0.35, 0.02, 0.42))), (L + 12, Vector((0.75, KY + 0.3, 2.15))),
           (L + 17, Vector((1.1, KY - 0.4, 1.7))), (L + 22, Vector((1.35, GY - 0.9, rb))),
           (L + 27, Vector((1.38, GY - 1.05, 0.24))), (L + 31, Vector((1.4, GY - 1.12, rb))),
           (L + 36, Vector((1.4, GY - 1.15, rb)))]
    tiro(ball, fk, (0, 0, 0.11), tuple(b0), 0.45, arco=0.2)
    rot = Vector((-25.0, 0.0, 0.0))
    for f in range(L + 1, F(dur) + 1):
        if f <= L + 5:
            rot += Vector((-0.55, 0.8, 0.35))           # gira sin agarre entre las palmas
        elif f <= L + 22:
            rot += Vector((-0.5, 0.3, 0.1))
        elif f <= L + 34:
            rot += Vector((-0.25 * (L + 34 - f) / 12, 0, 0))
        q = _catmull(cps, min(f, L + 36))
        q.z = max(q.z, rb)                              # el bote no se hunde en el césped
        bola(ball, f, tuple(q), tuple(rot))
    # se aplasta entre las palmas y sale estirado
    key(ball, L - 1, scale=(1, 1, 1))
    key(ball, L + 1, scale=(0.9, 1.05, 1.05))
    key(ball, L + 3, scale=(0.97, 1.0, 1.02))
    key(ball, L + 5, scale=(0.84, 1.08, 1.1))
    key(ball, L + 7, scale=(1.0, 1.0, 1.0))
    return L


def _parada(sc, dur, pega, seed, tk=1.2):
    co, sa = crack("courtois"), crack("salah")
    ball = balon((0, 0, 0.11))
    bola(ball, 1, (0, 0, 0.11), (0, 0, 0))
    guardia(co, 1)
    co.expresion(1, "enfadado")
    sa.place((0.7, 2.8, 0), math.radians(-10), 1)
    sa.reposo(1)
    sa.expresion(1, "enfadado")
    fk = F(tk)
    carrera(sa, F(tk - 0.7), fk - 4, (0.7, 2.8, 0), pasos=2.4)
    chute(sa, fk - 3, (0.15, 0.6, 0), math.radians(-10))
    sa.reposo(fk + 14)
    guardia(co, fk - 2)
    if pega:
        _atrapa(sc, co, sa, ball, fk, dur)
    else:
        _escurre(sc, co, sa, ball, fk, dur)
    vida(co, dur, seed, skip=((0, dur),))
    vida(sa, dur, seed + 1)
    tc = tk + 0.25
    camera(sc, "c1", 0, tc, (1.4, 5.6, 1.9), (1.2, 4.8, 1.8), (0.0, GY + 2.0, 1.1), lens=26)
    # desde su derecha: el balón sale hacia su izquierda y nunca pasa por delante de la cara en pantalla
    camera(sc, "c2", tc, dur, (-1.3, KY + 2.6, 1.5), (-1.1, KY + 2.3, 1.55), (0.3, KY + 0.1, 1.5), lens=28)


def s_seco(sc, dur):
    t = rotulo("txt_seco", "SECOS", (0.0, KY + 0.45, 2.72), F(0.2), size=0.3, col=(255, 210, 0))
    t.rotation_euler.z = math.pi + 0.25                 # algo girado hacia la cámara del fallo
    _parada(sc, dur, False, 820)


def s_humedo(sc, dur):
    t = rotulo("txt_hum", "MOJADOS", (0.0, KY + 0.45, 2.72), F(0.2), size=0.26, col=(80, 200, 255))
    t.rotation_euler.z = math.pi + 0.25
    _parada(sc, dur, True, 830)


def _frote(co, f0, f1, giro=0.48, x=-1.2, codo=-0.9):
    """Se frota los guantes: con giro 0,48 las palmas se tocan, y suben y bajan alternándose."""
    for i, f in enumerate(range(f0, f1, 3)):
        d = 0.12 if i % 2 else -0.12
        co.pose(f, knees=(0.1, 0.1), shoulders=((x + d, 0), (x - d, 0)), elbows=(codo, codo), lean=0.08)
        key(co.sh["L"], f, rotation_euler=(x + d, 0, giro))
        key(co.sh["R"], f, rotation_euler=(x - d, 0, -giro))


def s_cierre(sc, dur):
    co, sa = crack("courtois"), crack("salah")
    co.place((0, KY, 0), math.pi, 1)
    co.reposo(1)
    co.expresion(1, "neutral")
    rotulo("txt_latex", "LÁTEX", (0.55, KY + 0.5, 2.8), F(0.3), size=0.3, col=(255, 210, 0))   # centrado en el plano
    # la botella va en su mano derecha (hija del antebrazo): con el brazo caído apunta adelante y,
    # al levantar el brazo, hacia arriba
    der = [q for q in _puntos(sc, co, 1, solo_manos=True) if q.x < 0]
    cR = sum(der, Vector()) / len(der)
    b = botella(tuple(cR + Vector((0, 0.17, 0))))
    b.rotation_euler = (-math.pi / 2, 0, 0)
    sc.frame_set(1)
    con = b.constraints.new("CHILD_OF")
    con.target = co.el["R"]
    con.inverse_matrix = co.el["R"].matrix_world.inverted()
    co.reposo(F(0.9))
    # levanta la botella sobre el guante izquierdo y lo moja (tres chorritos)
    fa = F(1.8)
    r = F(3.0)                                          # la suelta con el brazo aún quieto
    for f in (fa, r + 2):
        co.pose(f, knees=(0.1, 0.1), shoulders=((-1.1, 0), (-1.45, 0)), elbows=(-0.7, 0.0), lean=0.05)
        key(co.sh["L"], f, rotation_euler=(-1.1, 0, 0.12))
        key(co.sh["R"], f, rotation_euler=(-1.45, 0, -0.32))
    co.expresion(fa, "picaro")
    co.cabeza(fa, 0.15, 0.25, 0)                         # mira cómo se moja el guante
    co.mirar(fa, 0.15, -0.3)
    tope = Vector((0, 0, max(v[2] for v in b.bound_box)))
    for k, f in enumerate(range(fa + 2, F(2.8), 6)):
        sc.frame_set(f)
        boca = b.matrix_world @ tope
        izq = [q for q in _puntos(sc, co, f, solo_manos=True) if q.x > 0]
        cL = sum(izq, Vector()) / len(izq)
        gotas(f, tuple(boca), tuple(cL + Vector((0, 0, 0.12))), n=10, seed=20 + k, col=(90, 180, 255),
              nombre=f"agua{k}")
    # la suelta: cae al césped y se queda tumbada
    sc.frame_set(r)
    dg = bpy.context.evaluated_depsgraph_get()
    loc, rot, _ = b.evaluated_get(dg).matrix_world.decompose()
    e = rot.to_euler("XYZ")
    key(b, r - 1, location=b.location.copy(), rotation_euler=b.rotation_euler.copy())
    con.influence = 1.0
    con.keyframe_insert("influence", frame=r - 1)
    con.influence = 0.0
    con.keyframe_insert("influence", frame=r)
    n = int(math.ceil(math.sqrt(2 * (loc.z - 0.04) / 9.81) * FPS))   # caída libre hasta tocar el césped
    fin = Vector((-math.pi / 2, 0, 0.7))
    for k in range(n + 1):
        t = k / FPS
        q = loc + Vector((-0.03 * k, 0.012 * k, 0))
        q.z = max(0.04, loc.z - 4.905 * t * t)
        u = k / n
        key(b, r + k, location=q, rotation_euler=(e.x + (fin.x - e.x) * u, e.y * (1 - u), e.z + (fin.z - e.z) * u))
    key(b, r + n + 3, location=q + Vector((-0.04, 0.02, 0)), rotation_euler=tuple(fin))   # rueda un poco y para
    co.cabeza(r + 2, 0, 0.0, 0)
    co.mirar(r + 2, 0, 0)
    # se frota los guantes (las palmas se tocan) y pulgar arriba: «Con agua. No con babas»
    _frote(co, F(3.5), F(5.3))
    co.expresion(F(3.5), "feliz")
    co.pose(F(5.7), shoulders=((0.05, 0.12), (-1.3, -0.3)), elbows=(-0.2, -1.4))
    co.expresion(F(5.7), "picaro")
    sa.place((1.15, KY + 0.2, 0), math.pi + 0.35, 1)          # al lado del portero, entero en el plano
    sa.reposo(1)
    sa.expresion(1, "triste")
    for i, f in enumerate(range(F(dur * 0.7), F(dur), 6)):
        sa.pose(f, shoulders=((0.05, 0.12), (-1.7, -0.2 - 0.25 * (i % 2))), elbows=(-0.2, -1.9))
    vida(co, dur, 840)
    vida(sa, dur, 841)
    camera(sc, "c1", 0, dur, (0.7, KY + 3.0, 1.6), (0.65, KY + 2.8, 1.6), (0.55, KY + 0.4, 1.45), lens=23)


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
