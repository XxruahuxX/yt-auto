"""«¿Y si Cristiano jugara solo contra 100 niños?» Parodia animada con caricaturas.
Cien niños de 1,08 m (escala 0,6) contra Cristiano. Los niños se copian de cuatro modelos con la API de datos
(sin bpy.ops): construir cien personajes con operadores tarda minutos, copiarlos, segundos.
Al final, la pantalla «Tú eliges» con los tres siguientes «¿Y si…?» del banco de ideas.
Uso: python -m ytauto.b3d.video_ninos SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import copy
import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import vestuario as estadio_lleno
from .core import apoyar_pies, cube, key, mat, skin_mat, srgb
from .escenario import balon
from .famosos import FAMOSOS
from .personaje import Personaje, _font
from .pulido import finalizar
from .video_penalti import FPS, F, brazos_cruzados, camera, celebrar, chute, vida

RB = 0.11
K = 0.6                                    # escala de los niños: 1,08 m frente a 1,87 m de Cristiano
KIT = (95, 175, 240)                       # equipación celeste, pantalón blanco
PIELES = [(250, 203, 170), (170, 110, 75), (255, 215, 185), (225, 170, 130), (200, 140, 100), (120, 80, 55)]
PELOS = [(48, 32, 22), (20, 14, 10), (220, 170, 80), (120, 70, 35), (190, 90, 40), (70, 45, 25)]
ESTILOS = ("pinchos", "rizos", "raya", "coleta")


# ------------------------------------------------------------------ niños
def _yaw(d):
    """Yaw para mirar en la dirección d (yaw 0 = mira a -Y)."""
    return math.atan2(d.x, -d.y)


def clonar(p, nombre, num=None):
    """Copia un Personaje construido (toda su jerarquía) con la API de datos. Las mallas se comparten salvo las
    que llevan shape keys (boca: cada niño pone su cara) y los dorsales (cada uno con su número)."""
    objs = [p.root] + list(p.root.children_recursive)
    mapa = {}
    for o in objs:
        c = o.copy()
        if o.type == "FONT" or (o.type == "MESH" and o.data.shape_keys is not None):
            c.data = o.data.copy()
        c.name = nombre + o.name[len(p.n):]
        for col in o.users_collection:
            col.objects.link(c)
        mapa[o.name] = c
    for o in objs:
        if o.parent is not None and o.parent.name in mapa:
            c = mapa[o.name]
            c.parent = mapa[o.parent.name]
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()     # asignar .parent la pone a identidad
    if num is not None:
        for c in mapa.values():
            if c.type == "FONT":
                c.data.body = num
    q = copy.copy(p)
    q.n = nombre

    def m(v):
        return mapa.get(v.name, v) if isinstance(v, bpy.types.Object) else v
    for k, v in list(vars(q).items()):
        if isinstance(v, bpy.types.Object):
            setattr(q, k, m(v))
        elif isinstance(v, list):
            setattr(q, k, [m(x) for x in v])
        elif isinstance(v, dict):
            setattr(q, k, {a: m(b) for a, b in v.items()})
    return q


def _recolorear(q, t, piel, pelo):
    """Piel y pelo propios para un clon: el hueco de material pasa a ser del objeto (la malla es compartida)."""
    for o in [q.root] + list(q.root.children_recursive):
        if o.type != "MESH":
            continue
        for s in o.material_slots:
            if s.material is t.m_skin:
                s.link = "OBJECT"
                s.material = piel
            elif s.material is t.m_hair:
                s.link = "OBJECT"
                s.material = pelo
    q.m_skin, q.m_hair = piel, pelo


def ninos(n, seed=1, k=K):
    """n niños del mismo equipo (dorsales 1..n), con peinado, piel, pelo y altura variados."""
    rng = random.Random(seed)
    plant = [Personaje(f"nt{i}", kit=KIT, num=str(i + 1), pelo=e, pelo_col=PELOS[(2 * i) % len(PELOS)],
                       piel=PIELES[(3 * i) % len(PIELES)], pantalon=(245, 245, 248), medias=KIT,
                       ribete=(255, 255, 255)).build() for i, e in enumerate(ESTILOS[:max(1, min(n, len(ESTILOS)))])]
    pieles = [skin_mat(f"piel_n{j}", srgb(*c)) for j, c in enumerate(PIELES)]
    pelos = [mat(f"pelo_n{j}", srgb(*c), 0.5) for j, c in enumerate(PELOS)]
    out = []
    for i in range(n):
        if i < len(plant):
            p = plant[i]
        else:
            t = plant[i % len(plant)]
            p = clonar(t, f"n{i:02d}", str(i + 1))
            _recolorear(p, t, pieles[rng.randrange(len(pieles))], pelos[rng.randrange(len(pelos))])
        s = k * rng.uniform(0.94, 1.06)
        p.root.scale = (s, s, s)
        out.append(p)
    return out


def seguir(p, f0, f1, pos, amp=1.0, yaw=None, fase0=0.0):
    """Corre siguiendo pos(t) (t en s desde f0, Vector). Orientación según la velocidad (o yaw fijo) y
    cadencia según la velocidad real y el largo de zancada de SU escala: los pies no patinan."""
    s = p.root.scale.z
    zm = s * 4 * 0.55 * math.sin(0.65 * max(amp, 0.2))
    fase = fase0
    prev = pos(0.0)
    y_prev = yaw if yaw is not None else 0.0
    for i in range(0, f1 - f0 + 1):
        t = i / FPS
        q = pos(t)
        d = q - prev if i else pos(1 / FPS) - q
        v = d.length * FPS
        if yaw is None and d.length > 1e-4:
            y = _yaw(d)
            y = y_prev + math.atan2(math.sin(y - y_prev), math.cos(y - y_prev))     # sin saltos de 2π
            y_prev = y
        cad = v / max(zm, 1e-3)
        if i:
            fase += 2 * math.pi * cad / FPS
        p.place(tuple(q), y_prev, f0 + i)
        a = amp * min(1.0, 0.35 + v / 2.0)
        p.zancada(f0 + i, fase, a, bote=0.05 * min(1.0, (2.2 / max(cad, 0.1)) ** 2))
        prev = q
    return fase


def recta(p0, p1, T, ta=0.25, tb=0.0, t0=0.0):
    """pos(t) de p0 a p1 en T s (empieza en t0), arrancando y frenando suave."""
    p0, p1 = Vector(p0), Vector(p1)
    n = 200

    def vr(t):
        v = 1.0
        if ta > 0 and t < ta:
            u = t / ta
            v = u * u * (3 - 2 * u)
        if tb > 0 and t > T - tb:
            u = max(0.0, (T - t) / tb)
            v = min(v, u * u * (3 - 2 * u))
        return v
    acc = [0.0]
    for i in range(1, n + 1):
        acc.append(acc[-1] + 0.5 * (vr((i - 1) * T / n) + vr(i * T / n)))

    def pos(t):
        u = min(1.0, max(0.0, (t - t0) / T))
        j = u * n
        a = acc[int(j)] if j >= n else acc[int(j)] + (acc[int(j) + 1] - acc[int(j)]) * (j - int(j))
        return p0.lerp(p1, a / acc[-1])
    return pos


def preparado(p, f):
    """Agachado y listo para salir corriendo."""
    p.pose(f, hips=(-0.35, -0.35), knees=(0.6, 0.6), shoulders=((-0.2, 0.35), (-0.2, -0.35)), elbows=(-0.9, -0.9),
           lean=0.3, pelvis_z=-0.08)


def brazos_arriba(p, f, abre=2.6):
    p.pose(f, shoulders=((-0.1, abre), (-0.1, -abre)), elbows=(-0.3, -0.3))


def manos_cabeza(p, f):
    p.pose(f, shoulders=((-0.35, 2.25), (-0.35, -2.25)), elbows=(-2.2, -2.2), lean=-0.05)


def mira_a(p, f, punto, ojo_z=None):
    """Ojos hacia un punto del mundo (aprox.: respecto a la orientación de la raíz)."""
    r = p.root
    s = r.scale.z
    ojo = Vector((r.location.x, r.location.y, (ojo_z or 1.95) * s))
    d = Vector(punto) - ojo
    yaw_root = r.rotation_euler.z
    ang = _yaw(Vector((d.x, d.y, 0)))
    rel = math.atan2(math.sin(ang - yaw_root), math.cos(ang - yaw_root))
    pitch = math.atan2(d.z, Vector((d.x, d.y)).length)
    p.mirar(f, max(-0.55, min(0.55, -rel)), max(-0.5, min(0.5, pitch)))


def mira_cuerpo(p, f, punto):
    """Gira toda la raíz hacia un punto (sin moverla)."""
    r = p.root
    d = Vector(punto) - r.location
    p.place(tuple(r.location), _yaw(Vector((d.x, d.y, 0))), f)


def grid(n, cols, x0, y0, dx, dy, rng, jit=0.05):
    pts = []
    for i in range(n):
        r, c = divmod(i, cols)
        pts.append(Vector((x0 + c * dx + rng.uniform(-jit, jit), y0 + r * dy + rng.uniform(-jit, jit), 0)))
    return pts


def cr7():
    return FAMOSOS["cr7"]()


def rodar(b, f0, f1, pos, z=RB):
    """Balón que rueda por pos(t): gira según lo que avanza."""
    rx = ry = 0.0
    prev = pos(0.0)
    for i in range(0, f1 - f0 + 1):
        q = pos(i / FPS)
        d = q - prev
        rx -= d.y / RB
        ry += d.x / RB
        key(b, f0 + i, location=Vector((q.x, q.y, z)), rotation_euler=(rx, ry, 0))
        prev = q


def vuelo(b, f0, f1, a, c, alto, spin=0.25):
    """Parábola de a a c con altura extra `alto` en el centro."""
    a, c = Vector(a), Vector(c)
    n = max(1, f1 - f0)
    for i in range(n + 1):
        u = i / n
        q = a.lerp(c, u)
        q.z += 4 * alto * u * (1 - u)
        key(b, f0 + i, location=q, rotation_euler=(-i * spin, i * 0.1, 0))


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Plano corto de Cristiano, muy seguro; contraplano por encima de su hombro: cien niños le miran."""
    rng = random.Random(3)
    cr = cr7()
    ks = ninos(100, seed=11)
    estadio_lleno()
    balon((0.2, 2.5, RB))
    cr.place((0.0, 3.0, 0), 0.0, 1)
    cr.reposo(1)
    brazos_cruzados(cr, 1)
    cr.expresion(1, "picaro")
    cr.mirar(1, 0.0, -0.05)
    cr.cabeza(1, 0.0, 0.05, 0)
    cr.cabeza(F(0.9), -0.05, -0.02, 0.04)
    vida(cr, dur, 900)
    pts = grid(100, 10, -3.5, -1.2, 0.78, -0.92, rng)
    caras = ("enfadado", "enfadado", "picaro", "neutral", "enfadado")
    for i, (p, q) in enumerate(zip(ks, pts)):
        p.place(tuple(q), math.pi + rng.uniform(-0.12, 0.12), 1)
        p.reposo(1)
        p.expresion(1, rng.choice(caras))
        mira_a(p, 1, (0.0, 3.0, 2.0))
        fr = F(1.85) + rng.randint(0, 4)
        p.reposo(fr - 4)
        preparado(p, fr)
        p.expresion(fr, rng.choice(("enfadado", "grito", "enfadado")))
        vida(p, dur, 1000 + i)
    camera(sc, "c1", 0, 1.3, (0.45, -0.55, 1.85), (0.38, -0.2, 1.85), (0.0, 3.0, 1.75), (0.0, 3.0, 1.77), lens=50)
    camera(sc, "c2", 1.3, dur, (0.95, 5.0, 1.85), (1.25, 6.3, 3.7), (0.0, -3.6, 0.75), (0.0, -4.6, 0.45), lens=24)


def s_salida(sc, dur):
    """Saca de centro... y los cien salen a por él (plano por encima de su hombro derecho)."""
    rng = random.Random(5)
    cr = cr7()
    ks = ninos(100, seed=12)
    estadio_lleno()
    b = balon((0.0, 2.45, RB))
    cr.place((0.0, 3.0, 0), 0.0, 1)
    cr.reposo(1)
    cr.expresion(1, "picaro")
    ft = F(0.3)
    cr.pose(ft - 3, hips=(0.0, -0.15), knees=(0.05, 0.25), shoulders=((0.05, 0.2), (0.05, -0.2)), elbows=(-0.3, -0.3))
    cr.pose(ft, hips=(0.0, -0.55), knees=(0.05, 0.3), shoulders=((0.1, 0.25), (-0.1, -0.25)), elbows=(-0.3, -0.3),
            lean=-0.05)
    cr.pose(ft + 5, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    key(b, 1, location=Vector((0.0, 2.45, RB)), rotation_euler=(0, 0, 0))
    rodar(b, ft + 1, ft + 14, recta((0.0, 2.45, 0), (0.0, 1.95, 0), 13 / FPS, ta=0.0, tb=0.4))
    fs = F(1.45)                                            # los ve venir... y se gira a cámara: «¿y esto?»
    cr.expresion(fs, "sorpresa")
    cr.pose(fs, shoulders=((-0.5, 0.9), (-0.5, -0.9)), elbows=(-1.1, -1.1), lean=-0.12)
    cr.place((0.0, 3.0, 0), 0.0, fs + 1)
    cr.place((0.0, 3.0, 0), 2.25, fs + 8)
    cr.cabeza(fs + 1, 0.0, 0.0, 0)
    cr.cabeza(fs + 9, 0.3, 0.05, 0.06)
    cr.pose(fs + 11, shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4))            # palmas arriba
    vida(cr, dur, 901)
    pts = grid(100, 10, -3.5, -4.4, 0.78, -0.92, rng, 0.03)
    t_sal = 1.15
    for i, (p, q) in enumerate(zip(ks, pts)):
        r = i // 10
        p.place(tuple(q), math.pi, 1)
        p.reposo(1)
        preparado(p, 2)
        p.expresion(1, "enfadado")
        mira_a(p, 1, (0.0, 3.0, 1.0))
        t0 = t_sal + 0.035 * r + rng.uniform(0.0, 0.04)
        f0 = F(t0)
        T = dur - t0
        fin = q + Vector((0.0, 5.3, 0))
        seguir(p, f0, F(dur), recta(q, fin, 1.6, ta=0.2), amp=1.25, yaw=math.pi, fase0=rng.uniform(0, 6.28))
        p.expresion(f0 + 2, rng.choice(("grito", "grito", "enfadado", "feliz")))
        vida(p, dur, 1100 + i, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (1.35, 5.1, 1.5), (1.55, 5.7, 1.7), (-0.2, -2.0, 0.75), (-0.2, -0.6, 0.8), lens=24)


def _cr_regate():
    """Recorrido de Cristiano con el balón: avanza a +Y haciendo eses en los tres regates."""
    xs = [(0.0, 0.0), (0.95, -0.75), (1.55, 0.65), (2.09, -0.55), (2.7, -0.2), (4.3, -0.1)]

    def x_de(t):
        for (ta, xa), (tb, xb) in zip(xs, xs[1:]):
            if t <= tb:
                u = (t - ta) / (tb - ta)
                u = u * u * (3 - 2 * u)
                return xa + (xb - xa) * u
        return xs[-1][1]

    def pos(t):
        s = t - 3.3                                          # a partir de 3,3 s frena hasta pararse
        y = -5.0 + 2.8 * t if s < 0 else -5.0 + 2.8 * 3.3 + 2.8 * (min(s, 1.6) - min(s, 1.6) ** 2 / 3.2)
        return Vector((x_de(t), y, 0.0))
    return pos


def s_regate(sc, dur):
    """Regatea a uno, a dos, a tres... y quedan noventa y siete. Cámara desde la portería, siguiéndole."""
    rng = random.Random(7)
    cr = cr7()
    ks = ninos(26, seed=13)
    estadio_lleno()
    b = balon((0.0, -4.5, RB))
    pos = _cr_regate()
    cr.expresion(1, "picaro")
    seguir(cr, 1, F(dur), pos, amp=1.0)
    # balón delante del pie, con toques
    prev = None
    rx = ry = 0.0
    for i in range(0, F(dur)):
        t = i / FPS
        q, q2 = pos(t), pos(t + 0.12)
        d = q2 - q
        u = d.normalized() if d.length > 1e-4 else Vector((0, 1, 0))
        bq = q + u * (0.5 + 0.12 * abs(math.sin(math.pi * 1.4 * t)))
        if prev is not None:
            dd = bq - prev
            rx -= dd.y / RB
            ry += dd.x / RB
        key(b, 1 + i, location=Vector((bq.x, bq.y, RB)), rotation_euler=(rx, ry, 0))
        prev = bq
    cr.expresion(F(2.2), "feliz")
    vida(cr, dur, 902, skip=((0, dur),))
    # los tres regateados
    regs = ((0.95, 0.45), (1.55, -0.45), (2.09, 0.45))
    for j, (tb, x) in enumerate(regs):
        p = ks[j]
        y = pos(tb).y
        p.place((x, y, 0), 0.0, 1)
        p.reposo(1)
        preparado(p, 2)
        p.expresion(1, "enfadado")
        f = F(tb)
        lado = -1 if x > 0 else 1
        p.place((x, y, 0), 0.0, f - 7)
        p.place((x + lado * 0.25, y, 0), 0.0, f - 1)                       # se tira a por el balón
        p.pose(f - 1, hips=(-0.6, 0.4), knees=(0.7, 0.2), shoulders=((-1.2, lado * -0.6), (-1.2, lado * -0.6)),
               elbows=(-0.2, -0.2), lean=0.55, pelvis_z=-0.1)
        p.expresion(f - 1, "grito")
        p.place((x + lado * 0.25, y, 0), 0.0, f + 6)
        p.place((x + lado * 0.25, y + 0.05, 0), math.pi, f + 14)           # se gira: ya ha pasado
        p.reposo(f + 12)
        p.pose(f + 16, shoulders=((0.1, 0.1), (0.1, -0.1)), elbows=(-0.1, -0.1), lean=0.25)   # hombros caídos
        p.expresion(f + 12, "triste")
        vida(p, dur, 1200 + j, skip=((0, dur),))
    # perseguidores por las bandas (nunca se cruzan con nadie)
    carriles = (-3.2, -2.4, -1.6, 1.6, 2.4, 3.2)
    for j, p in enumerate(ks[3:15]):
        x = carriles[j % 6] + rng.uniform(-0.1, 0.1)
        y0 = -6.6 - 1.1 * (j // 6) + rng.uniform(-0.2, 0.2)
        p.place((x, y0, 0), math.pi, 1)
        p.reposo(1)
        p.expresion(1, rng.choice(("grito", "enfadado")))
        seguir(p, 1, F(dur), recta((x, y0, 0), (x, y0 + 2.3 * dur, 0), dur, ta=0.3), amp=1.2, yaw=math.pi,
               fase0=rng.uniform(0, 6.28))
        vida(p, dur, 1220 + j, skip=((0, dur),))
    # esperando cerca de la portería, a los lados
    for j, p in enumerate(ks[15:26]):
        x = (-1 if j % 2 else 1) * (3.7 + 0.4 * (j // 2)) + rng.uniform(-0.05, 0.05)
        y = 6.2 + 0.8 * (j % 3)
        p.place((x, y, 0), 0.0, 1)
        p.reposo(1)
        preparado(p, F(1.5) + j)
        p.expresion(1, "enfadado")
        mira_a(p, 1, (0.0, -1.0, 0.6))
        vida(p, dur, 1240 + j)
    cm = camera(sc, "c1", 0, dur, (2.6, -0.7, 1.55), (2.6, 8.3, 1.55), (0.0, -4.6, 0.85), (0.0, 6.0, 0.85), lens=28)
    mira = bpy.data.objects["c1_mira"]
    for f in range(1, F(dur) + 1, 3):                        # va por delante de él, a su izquierda
        q = pos((f - 1) / FPS)
        key(cm, f, location=Vector((2.6 + 0.3 * q.x, min(q.y + 4.3, 8.3), 1.55)))
        key(mira, f, location=Vector((q.x * 0.6, q.y + 0.4, 0.85)))


def s_porteria(sc, dur):
    """Chuta con todo... pero la portería está llena de niños: el balón rebota en la barriga del del centro."""
    rng = random.Random(9)
    cr = cr7()
    ks = ninos(29, seed=14)
    estadio_lleno()
    b = balon((0.0, 1.6, RB))
    # Cristiano: dos pasos y chut hacia la portería (+Y)
    pk = (-0.12, 1.15, 0)
    st = (0.35, 0.15, 0)
    cr.place(st, math.pi, 1)
    cr.reposo(1)
    cr.expresion(1, "enfadado")
    fk = F(0.42)
    seguir(cr, F(0.05), fk - 3, recta(st, pk, (fk - 3 - F(0.05)) / FPS, ta=0.1), amp=0.9, yaw=math.pi)
    chute(cr, fk - 3, pk, math.pi)
    cr.expresion(fk + 2, "grito")
    vida(cr, dur, 903, skip=((0, dur),))
    # balón: sale en fk, golpea la barriga del niño central del muro y rebota
    muro_y = 7.5
    imp = Vector((0.0, muro_y - 0.17 - RB - 0.012, 0.6))          # delante de la barriga
    f_imp = F(0.97)
    key(b, 1, location=Vector((0.0, 1.6, RB)))
    key(b, fk, location=Vector((0.0, 1.6, RB)))
    vuelo(b, fk, f_imp, (0.0, 1.6, RB), tuple(imp), 0.25, spin=0.35)
    vuelo(b, f_imp, F(1.75), tuple(imp), (-2.2, 5.8, RB), 0.9, spin=-0.3)
    rodar(b, F(1.75), F(dur), recta((-2.2, 5.8, 0), (-2.7, 5.3, 0), dur - 1.75, ta=0.0, tb=1.0))
    # niños: muro de 9 delante y dos filas dentro de la portería
    pos = [Vector((-3.0 + 0.75 * c, muro_y, 0)) for c in range(9)]
    pos += [Vector((-3.15 + 0.7 * c, 9.35, 0)) for c in range(10)]
    pos += [Vector((-3.15 + 0.7 * c, 9.95, 0)) for c in range(10)]
    golpeado = ks[4]                                                       # el del centro del muro (x = 0)
    for i, (p, q) in enumerate(zip(ks, pos)):
        p.place(tuple(q), rng.uniform(-0.08, 0.08), 1)
        p.reposo(1)
        p.expresion(1, rng.choice(("picaro", "feliz", "enfadado")))
        mira_a(p, 1, (0.0, 1.5, 0.6))
        if p is golpeado:
            p.place(tuple(q), 0.0, 1)
            brazos_cruzados(p, 1)
            p.expresion(1, "picaro")
            p.pose(f_imp - 1, shoulders=((-0.75, -0.25), (-0.75, 0.25)), elbows=(-1.9, -1.9))
            p.pose(f_imp + 2, shoulders=((-0.9, 0.5), (-0.9, -0.5)), elbows=(-1.6, -1.6), lean=0.45, pelvis_z=-0.05)
            p.expresion(f_imp + 1, "dolor")
            p.pose(f_imp + 16, shoulders=((-0.7, 0.4), (-0.7, -0.4)), elbows=(-1.5, -1.5), lean=0.2)
            p.expresion(F(2.0), "feliz")
            brazos_arriba(p, F(2.2))
            vida(p, dur, 1300 + i, skip=((0, dur),))
            continue
        f0 = f_imp + 4 + rng.randint(0, 6)
        p.expresion(f0, "feliz")
        celebrar(p, f0, F(dur), tuple(q), tuple(q), p.root.rotation_euler.z)
        vida(p, dur, 1300 + i, skip=((0, dur),))
    camera(sc, "c1", 0, 0.85, (1.1, -2.4, 1.25), (1.0, -2.1, 1.25), (0.0, 4.5, 0.9), (0.0, 4.8, 0.85), lens=26)
    camera(sc, "c2", 0.85, dur, (0.0, 5.0, 0.95), (0.0, 2.4, 1.45), (0.0, 8.0, 0.7), (0.0, 8.6, 0.85), lens=18)


def s_robo(sc, dur):
    """Le rodean... y entre todos le quitan el balón (plano cenital del corro)."""
    rng = random.Random(11)
    cr = cr7()
    ks = ninos(28, seed=15)
    estadio_lleno()
    c = Vector((0.0, 2.0, 0))
    b = balon((0.0, 1.6, RB))
    cr.place(tuple(c), 0.0, 1)
    cr.reposo(1)
    cr.expresion(1, "picaro")
    for j, (f, yw) in enumerate(((F(0.4), 0.6), (F(0.8), -0.6), (F(1.2), 0.35))):
        cr.cabeza(f, yw, -0.15, 0)
    cr.expresion(F(0.6), "sorpresa")
    cr.pose(F(0.6), shoulders=((-0.3, 0.5), (-0.3, -0.5)), elbows=(-0.9, -0.9), lean=-0.05)
    vida(cr, dur, 904)
    # anillo interior (12) y exterior (16, con hueco delante para que se vea el robo)
    rings = []
    for i in range(12):
        a = -math.pi / 2 + 2 * math.pi * i / 12
        rings.append((a, 3.0, 1.08))
    hueco = math.radians(20)
    for j in range(16):
        a = -math.pi / 2 + hueco + (2 * math.pi - 2 * hueco) * j / 15
        rings.append((a, 4.0, 1.8))
    f_fin = F(1.25)
    ladron = ks[0]
    for i, (p, (a, r0, r1)) in enumerate(zip(ks, rings)):
        u = Vector((math.cos(a), math.sin(a), 0))
        q0, q1 = c + u * r0, c + u * r1
        yaw = _yaw(-u)
        p.place(tuple(q0), yaw, 1)
        p.reposo(1)
        p.expresion(1, rng.choice(("enfadado", "picaro")))
        t0 = rng.uniform(0.0, 0.12)
        seguir(p, F(t0), f_fin, recta(q0, q1, (f_fin - F(t0)) / FPS, ta=0.2, tb=0.35), amp=0.8, yaw=yaw,
               fase0=rng.uniform(0, 6.28))
        p.reposo(f_fin + 3)
        mira_a(p, f_fin, (0.0, 1.6, 0.2))
        if p is ladron:
            continue
        f0 = F(2.0) + rng.randint(0, 4)
        p.expresion(f0, "feliz")
        brazos_arriba(p, f0 + 2, 2.4 + rng.uniform(-0.2, 0.2))
        vida(p, dur, 1400 + i)
    # el ladrón (delante, en -90°, mirando a Cristiano) entra, pisa el balón y se lo lleva hacia atrás
    q1 = c + Vector((0, -1.08, 0))
    fr = F(1.62)
    yl = math.pi                                            # mira a +Y, a Cristiano
    ladron.place(tuple(q1), yl, fr - 6)
    ladron.place((0.0, 1.17, 0), yl, fr)
    ladron.pose(fr - 6, shoulders=((0.1, 0.4), (0.1, -0.4)), elbows=(-0.6, -0.6))
    ladron.pose(fr, hips=(0.1, -0.75), knees=(0.15, 0.35), shoulders=((0.1, 0.45), (0.1, -0.45)), elbows=(-0.6, -0.6),
                lean=-0.12)
    ladron.pose(fr + 6, hips=(0.1, -0.25), knees=(0.15, 0.6), shoulders=((0.1, 0.45), (0.1, -0.45)), elbows=(-0.6, -0.6),
                lean=-0.15)
    ladron.place((0.0, 0.85, 0), yl, fr + 8)
    ladron.reposo(fr + 10)
    ladron.place((0.0, 0.85, 0), 0.0, fr + 16)              # se gira a cámara y lo celebra
    brazos_arriba(ladron, fr + 16)
    ladron.expresion(fr, "picaro")
    ladron.expresion(fr + 12, "feliz")
    vida(ladron, dur, 1450, skip=((0, dur),))
    key(b, 1, location=Vector((0.0, 1.6, RB)))
    rodar(b, fr + 1, fr + 9, recta((0.0, 1.6, 0), (0.0, 1.35, 0), 8 / FPS, ta=0.0, tb=0.25))
    # Cristiano: mira el balón, reclama con los brazos abiertos y mira arriba, a cámara (pitch + = abajo; − = arriba)
    cr.cabeza(fr + 2, 0.0, 0.3, 0)
    cr.mirar(1, 0.0, 0.0)
    cr.mirar(fr, 0.0, 0.0)
    cr.mirar(fr + 3, 0.0, 0.35)
    cr.expresion(fr + 5, "grito")
    # brazos hacia delante (medido: 6 cm de holgura con los niños del corro)
    cr.pose(fr + 6, shoulders=((-0.85, 1.1), (-0.85, -1.1)), elbows=(-0.5, -0.5), lean=-0.05)
    cr.cabeza(fr + 10, 0.0, -0.5, 0)
    cr.mirar(fr + 11, 0.0, -0.45)
    cr.expresion(F(2.15), "enfadado")
    cr.pose(F(2.2), shoulders=((-0.9, 1.2), (-0.9, -1.2)), elbows=(-0.35, -0.35), lean=-0.08)
    camera(sc, "c1", 0, dur, (0.0, 0.0, 7.2), (0.0, 0.25, 6.6), (0.0, 1.55, 0.0), (0.0, 1.6, 0.1), lens=26)


def s_gol(sc, dur):
    """El más bajito marca a puerta vacía; contraplano: Cristiano con las manos en la cabeza."""
    rng = random.Random(13)
    cr = cr7()
    ks = ninos(7, seed=16)
    estadio_lleno()
    peque = ks[0]
    peque.root.scale = (0.5, 0.5, 0.5)
    b = balon((0.15, 6.2, RB))
    st = (0.35, 5.05, 0)
    pk = (0.09, 5.975, 0)                                     # pie derecho junto al balón
    peque.place(st, math.pi, 1)
    peque.reposo(1)
    peque.expresion(1, "enfadado")
    fk = F(0.5)
    seguir(peque, 1, fk - 3, recta(st, pk, (fk - 4) / FPS, ta=0.15), amp=1.1, yaw=math.pi)
    chute(peque, fk - 3, pk, math.pi)
    key(b, 1, location=Vector((0.15, 6.2, RB)))
    rodar(b, fk, F(1.6), recta((0.15, 6.2, 0), (0.05, 10.3, 0), 1.6 - 0.5, ta=0.0, tb=0.5))
    peque.expresion(F(1.1), "feliz")
    celebrar(peque, F(1.15), F(dur), pk, (0.9, 4.6, 0), 0.0)
    vida(peque, dur, 1500, skip=((0, dur),))
    # Cristiano, lejos, con las manos en la cabeza (plano 2)
    cq = (0.0, -2.0, 0)
    cr.place(cq, 0.0, 1)
    cr.reposo(1)
    manos_cabeza(cr, F(1.75))
    cr.expresion(1, "dolor")
    cr.cabeza(F(1.8), 0.0, 0.12, 0)
    cr.cabeza(F(2.5), 0.15, 0.05, 0.08)
    vida(cr, dur, 905)
    # niños que pasan corriendo a celebrarlo, por los dos lados
    carr = ((-1.15, -3.3), (1.15, -3.5), (-1.85, -3.0), (1.9, -3.1), (-1.3, -4.4), (1.35, -4.6))
    for j, (p, (x, y0)) in enumerate(zip(ks[1:], carr)):
        p.place((x, y0, 0), math.pi, 1)
        p.reposo(1)
        f0 = F(1.75) + rng.randint(0, 5)
        celebrar(p, f0, F(dur), (x, y0, 0), (x * 1.1, y0 + 4.2, 0), math.pi)
        p.expresion(1, "feliz")
        vida(p, dur, 1510 + j, skip=((0, dur),))
    camera(sc, "c1", 0, 1.75, (0.65, 3.55, 0.62), (0.5, 4.1, 0.7), (0.1, 9.4, 0.55), (0.05, 9.6, 0.6), lens=24)
    camera(sc, "c2", 1.75, dur, (0.25, -4.5, 1.6), (0.18, -4.0, 1.62), (0.0, -2.0, 1.75), (0.0, -2.0, 1.78), lens=32)


def s_cierre(sc, dur):
    """¿Quién gana? Cristiano delante, de brazos cruzados; detrás, tres filas de niños que le imitan."""
    rng = random.Random(15)
    cr = cr7()
    ks = ninos(26, seed=17)
    estadio_lleno()
    balon((0.55, 1.35, RB))
    cr.place((0.0, 1.7, 0), 0.0, 1)
    cr.reposo(1)
    brazos_cruzados(cr, 1)
    cr.expresion(1, "picaro")
    cr.mirar(1, 0.0, -0.05)
    fc = F(0.95)
    cr.pose(fc, shoulders=((-0.9, 0.2), (-1.0, -0.35)), elbows=(-2.1, -1.0))                 # se señala
    cr.cabeza(fc, 0.0, 0.08, 0.05)
    cr.pose(F(1.5), shoulders=((-0.75, -0.25), (-0.75, 0.25)), elbows=(-1.9, -1.9))
    cr.expresion(F(1.55), "enfadado")
    cr.cabeza(F(1.6), 0.35, 0.0, 0)                                                         # mira a los niños
    cr.cabeza(F(2.35), 0.0, 0.0, 0)
    cr.expresion(F(2.4), "picaro")
    vida(cr, dur, 906)
    filas = [(2.75, [-2.55, -1.95, -1.35, -0.75, 0.75, 1.35, 1.95, 2.55]),
             (3.45, [-2.8, -2.1, -1.4, -0.7, 0.0, 0.7, 1.4, 2.1, 2.8]),
             (4.15, [-2.45, -1.75, -1.05, -0.35, 0.35, 1.05, 1.75, 2.45, 3.15])]
    pts = [Vector((x, y, 0)) for y, xs in filas for x in xs]
    for i, (p, q) in enumerate(zip(ks, pts)):
        p.place(tuple(q), rng.uniform(-0.1, 0.1), 1)
        p.reposo(1)
        brazos_cruzados(p, 1 + rng.randint(0, 3))
        p.expresion(1, "picaro")
        mira_a(p, 1, (0.0, -2.0, 1.9))
        fa = F(1.45) + rng.randint(0, 4)
        p.expresion(fa, "feliz")
        brazos_arriba(p, fa + 2, 2.5 + rng.uniform(-0.2, 0.2))
        p.place(tuple(q), p.root.rotation_euler.z, fa)
        p.place(tuple(q + Vector((0, 0, 0.1))), p.root.rotation_euler.z, fa + 3)
        p.place(tuple(q), p.root.rotation_euler.z, fa + 6)
        fb = F(2.35) + rng.randint(0, 3)
        brazos_cruzados(p, fb)
        p.expresion(fb, "picaro")
        vida(p, dur, 1600 + i)
    camera(sc, "c1", 0, dur, (0.0, -2.4, 2.65), (0.0, -1.9, 2.55), (0.0, 2.8, 0.85), (0.0, 2.8, 0.9), lens=24)


def tarjeta(n, num, texto, col, z, f_in, y=0.0, ancho=2.3, alto=0.5):
    """Tarjeta de votación: panel blanco, círculo de color con el número y el texto en tinta oscura.
    Aparece en f_in con un pequeño rebote."""
    bpy.ops.object.empty_add(location=(0.0, y, z))
    raiz = bpy.context.active_object
    raiz.name = n
    panel = cube(n + "_panel", (0.0, y, z), (ancho / 2, 0.035, alto / 2), mat(n + "_pm", srgb(250, 250, 252), 0.35,
                                                                                 coat=0.3), bevel=0.06)
    panel.parent = raiz
    panel.matrix_parent_inverse = raiz.matrix_world.inverted()
    bpy.ops.mesh.primitive_cylinder_add(radius=alto * 0.36, depth=0.03, location=(-ancho / 2 + alto * 0.5, y - 0.045, z),
                                        rotation=(math.radians(90), 0, 0), vertices=48)
    circ = bpy.context.active_object
    circ.name = n + "_circulo"
    circ.data.materials.append(mat(n + "_cm", srgb(*col), 0.4, emit=0.6))
    circ.parent = raiz
    circ.matrix_parent_inverse = raiz.matrix_world.inverted()
    fnt = _font()
    for nm, txt, x, size, cl, em, ax in ((n + "_num", num, -ancho / 2 + alto * 0.5, alto * 0.5, (255, 255, 255), 2.0,
                                          "CENTER"),
                                         (n + "_txt", texto, -ancho / 2 + alto * 1.0, alto * 0.36, (28, 30, 40), 0.0,
                                          "LEFT")):
        bpy.ops.object.text_add(location=(x, y - 0.065, z))
        t = bpy.context.active_object
        t.name = nm
        t.data.body = txt
        if fnt:
            t.data.font = fnt
        t.data.align_x, t.data.align_y = ax, "CENTER"
        t.data.size = size
        t.data.extrude = 0.004
        t.rotation_euler = (math.radians(90), 0, 0)
        t.data.materials.append(mat(nm + "_m", srgb(*cl), 0.3, emit=em))
        t.parent = raiz
        t.matrix_parent_inverse = raiz.matrix_world.inverted()
    key(raiz, 1, scale=(0.001, 0.001, 0.001))
    key(raiz, max(1, f_in - 1), scale=(0.001, 0.001, 0.001))
    key(raiz, f_in + 4, scale=(1.08, 1.08, 1.08))
    key(raiz, f_in + 7, scale=(1, 1, 1))
    return raiz


OPCIONES = (("1", "SUELO DE LAVA", (240, 80, 20)), ("2", "JÚPITER", (200, 140, 80)), ("3", "HAALAND GIGANTE", (50, 110, 225)))


def s_vota(sc, dur):
    """«Tú eliges»: tres tarjetas con los siguientes «¿Y si…?»; detrás, Cristiano y los niños saludan."""
    rng = random.Random(17)
    cr = cr7()
    ks = ninos(6, seed=18)
    estadio_lleno()
    zs = (3.42, 2.84, 2.26)                                  # entre el gancho de arriba y los subtítulos
    fins = (F(1.15), F(1.63), F(2.43))
    tarjetas = []
    for (num, txt, col), z, fi in zip(OPCIONES, zs, fins):
        tarjetas.append(tarjeta(f"tarjeta{num}", num, txt, col, z, fi))
    fv = F(3.4)
    for j, t in enumerate(tarjetas):                         # «vota»: botan una detrás de otra
        f = fv + 3 * j
        key(t, f, scale=(1, 1, 1))
        key(t, f + 3, scale=(1.07, 1.07, 1.07))
        key(t, f + 7, scale=(1, 1, 1))
    cr.place((0.85, 4.6, 0), -0.12, 1)
    cr.reposo(1)
    cr.expresion(1, "picaro")
    cr.pose(fv, shoulders=((-1.45, 0.1), (0.05, -0.15)), elbows=(-0.1, -0.2))               # señala a cámara
    cr.expresion(fv, "feliz")
    vida(cr, dur, 907)
    xs = (-1.75, -1.1, -0.45, 1.6, 2.2, -2.4)
    for i, (p, x) in enumerate(zip(ks, xs)):
        q = (x, 4.3 + 0.35 * (i % 2), 0)
        p.place(q, rng.uniform(-0.15, 0.15), 1)
        p.reposo(1)
        p.expresion(1, "feliz")
        f0 = F(0.3) + rng.randint(0, 8)
        celebrar(p, f0, F(dur), q, q, p.root.rotation_euler.z)
        vida(p, dur, 1700 + i, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.0, -4.1, 2.38), (0.0, -3.85, 2.38), (0.0, 0.0, 2.38), (0.0, 0.0, 2.38), lens=30)


ESCENAS = {"gancho": s_gancho, "salida": s_salida, "regate": s_regate, "porteria": s_porteria, "robo": s_robo,
           "gol": s_gol, "cierre": s_cierre, "vota": s_vota}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 and sys.argv[6] else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False)
    d = f"{out}/x_3d_{name}"
    if only:
        for fr in only:
            sc.frame_set(fr)
            sc.render.filepath = f"{d}/s_{fr:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.use_overwrite = False                     # reanudar sin repetir fotogramas
        sc.render.use_placeholder = True
        sc.render.filepath = d + "/f_"
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
