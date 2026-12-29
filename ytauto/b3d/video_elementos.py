"""«Messi es de hielo. Cristiano es de fuego.»: duelo de poderes que gana el portero.

Escenas: gancho (los dos, de frente), hielo (congela al portero), fuego (quema la red), choque (los dos balones), lluvia (el paraguas) y
cierre (vuelven a encenderse y a helarse; enlaza con el gancho).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_elementos SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_elementos --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/192_hielo_fuego.yaml. Los tiempos de cada palabra están en T."""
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

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(messi=0.15, hielo=0.87, cristiano=1.55, fuego=2.45),
    "hielo": dict(chuta=0.55, congela=1.05, portero=1.59),
    "fuego": dict(chuta=0.55, quema=1.13, red=1.57),
    "choque": dict(chutan=0.79, vez=1.27),
    "lluvia": dict(llover=0.57, gana=1.05, portero=1.33),
    "cierre": dict(escribe=0.15, hielo=0.51, fuego=1.17, porque=1.75),
}

if bpy is not None:
    from . import fx as efectos
    from . import video_goles as vg
    from .core import attach, cube, key, limb, mat, pivot, smooth, sphere, srgb
    from .escenario import balon
    from .famosos import CR7, MESSI
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_dieces import campo
    from .video_iberia import _mat, de_pie
    from .video_lava import _lava_mat
    from .video_madrid import porteria
    from .video_maldicion import _torno, temblor
    from .video_penalti import FPS, F, chute
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"gancho": [(0.55, 1.50, "corto", "messi"), (1.50, 2.35, "corto", "cr7"), (2.35, 9.0, "bajo", "cr7")],
         "hielo": [(0.0, 0.25, "base"), (0.25, 0.66, "pie", "messi"), (0.66, 0.98, "base"), (0.98, 1.72, "corto", "port")],
         "fuego": [(0.0, 0.25, "base"), (0.25, 0.66, "pie", "cr7", {"giro": 0.95, "dist": 1.6}), (0.66, 9.0, "base")],
         "choque": [(0.0, 0.42, "corto", "messi"), (0.42, 0.80, "corto", "cr7")],
         "lluvia": [(1.02, 9.0, "bajo", "port")],
         "cierre": [(0.45, 1.13, "corto", "messi"), (1.13, 1.85, "corto", "cr7"), (1.85, 9.0, "bajo", "cr7")]}
Y = -6.0
YG = -9.6                                # portería
R_BAL = 0.17
XM, XR = 0.68, -0.68                     # Messi, a la izquierda de la pantalla; Cristiano, a la derecha
HIELO, FUEGO = (142, 202, 242), (255, 128, 50)


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ materiales y efectos
def _tinta(m, col, rug=None, luz=0.0, capa=None):
    """Cambia el color de un material ya hecho."""
    if m is None:
        return
    b = m.node_tree.nodes["Principled BSDF"]
    for l in list(b.inputs["Base Color"].links):
        m.node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = (*srgb(*col)[:3], 1)
    if rug is not None:
        b.inputs["Roughness"].default_value = rug
    if capa is not None:
        b.inputs["Coat Weight"].default_value = capa
    if luz:
        b.inputs["Emission Color"].default_value = (*srgb(*col)[:3], 1)
        b.inputs["Emission Strength"].default_value = luz


def _gota(nombre, m, parent, segs=20):
    """Forma de llama: panza abajo y punta arriba; la raíz, en la base. Mide 1 de alto."""
    return _torno(nombre, [(0.0, 0.0), (0.2, 0.05), (0.3, 0.2), (0.29, 0.36), (0.2, 0.58), (0.09, 0.8), (0.0, 1.0)], m, segs, parent=parent)


def llamas(n, parent, puntos, dur_f, f0=1, f1=None, semilla=1, frente=1):
    """Llamas que bailan. puntos: [(posición en el padre, tamaño)]. Tres capas: roja, naranja y amarilla; las de dentro se adelantan
    hacia la cámara (frente=1 en el mundo, −1 en un personaje, que mira hacia −y)."""
    ms = [mat(f"llama{i}", srgb(*c), 0.5, emit=e) for i, (c, e) in enumerate((((255, 60, 16), 1.6), ((255, 140, 24), 2.4), ((255, 226, 90), 3.4)))]
    rng = random.Random(semilla)
    for i, (q, s) in enumerate(puntos):
        for k, e in enumerate((1.0, 0.68, 0.38)):
            o = _gota(f"{n}{i}_{k}", ms[k], parent, 14)
            o.location = Vector(q) + Vector((0, frente * 0.13 * k * s, 0))
            fase = rng.uniform(0, 6)
            for j, f in enumerate(range(1, dur_f + 6, 3)):
                a = s * e * (0.85 + 0.28 * math.sin(1.9 * j + fase))
                w = s * e * (0.95 - 0.14 * math.sin(1.9 * j + fase))
                key(o, f, scale=(w, w, a), rotation_euler=(0.12 * math.sin(1.3 * j + fase), 0.2 * math.sin(1.1 * j + 2 * fase), 0))
            if f0 > 1 or f1:
                visible(o, f0, f1)


def _corona(s=1.0):
    """Sitios de las llamas en la cabeza (coordenadas del mundo, con el personaje en el origen)."""
    pts = []
    for a, e, t in ((-0.9, 0.95, 0.3), (-0.45, 1.15, 0.4), (0.0, 1.3, 0.5), (0.45, 1.15, 0.4), (0.9, 0.95, 0.3), (-0.6, 1.2, 0.34), (0.6, 1.2, 0.34)):
        y = 0.05 if t < 0.36 else -0.02
        pts.append((HEAD_C + Vector((math.sin(a) * (HEAD_R - 0.03), y, math.cos(a) * (HEAD_R - 0.05))), t * s))
    return pts


def messi_hielo():
    p = MESSI("messi")
    _tinta(p.m_skin, HIELO, 0.12, 0.12, 1.0)
    _tinta(bpy.data.materials.get("messi_parpado_m"), HIELO, 0.12, 0.12, 1.0)
    _tinta(p.m_hair, (60, 134, 214), 0.12, 0.03, 1.0)
    _tinta(bpy.data.materials.get("messi_barba_m"), (226, 244, 255), 0.2, 0.15, 1.0)
    h = mat("carambano", srgb(214, 240, 255), 0.06, coat=1.0, emit=0.2)
    for i, (a, l) in enumerate(((-0.75, 0.2), (-0.4, 0.3), (0.0, 0.36), (0.4, 0.3), (0.75, 0.2))):      # cresta de cristales
        d = Vector((math.sin(a), 0.12, math.cos(a)))
        b = HEAD_C + d * (HEAD_R + 0.0)
        limb(f"cris{i}", tuple(b), tuple(b + d * l), 0.075, h, p.neck, r2=0.004)
    for i, (x, z, l) in enumerate(((-0.17, 1.33, 0.13), (-0.07, 1.27, 0.2), (0.05, 1.27, 0.16), (0.16, 1.33, 0.12))):      # carámbanos de la barba
        limb(f"cara{i}", (x, -HEAD_R + 0.07, z), (x, -HEAD_R + 0.04, z - l), 0.035, h, p.neck, r2=0.003)
    for nm in ("L", "R"):
        q = p.el[nm].matrix_world.translation
        for i in range(2):
            limb(f"car_b{nm}{i}", (q.x, q.y - 0.02 + 0.05 * i, q.z - 0.02), (q.x, q.y - 0.02 + 0.05 * i, q.z - 0.17 - 0.05 * i), 0.026, h, p.el[nm], r2=0.003)
    return _alto(p, 1.7)


def cristiano_fuego(n, f0=1, f1=None):
    p = CR7("cr7")
    _tinta(p.m_skin, FUEGO, 0.5, 0.35)
    _tinta(bpy.data.materials.get("cr7_parpado_m"), FUEGO, 0.5, 0.35)
    for o in p.neck.children_recursive:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(("cr7_pelo", "cr7_tupe")):
            _tinta(o.data.materials[0], (150, 30, 14), 0.6, 0.3)
    g = pivot("corona", (0, 0, 0))
    attach(g, p.neck)
    llamas("ll", g, _corona(), n, f0, f1, frente=-1)
    return _alto(p, 1.87)


def portero():
    p = Personaje("port", kit=(96, 200, 90), num="1", pelo="rizos", pelo_col=(120, 70, 36), piel=(236, 190, 156), ojos=(60, 90, 60), pantalon=(36, 60, 44),
                  medias=(96, 200, 90), guantes=True, ribete=(250, 250, 252)).build()
    return _alto(p, 1.85)


def suelos(n, borde=0.0):
    """Medio campo de hielo (+x) y medio de tierra quemada con vetas de lava (−x)."""
    cube("s_hielo", (4 + borde, -7, 0.006), (4, 7, 0.006), mat("s_hielo", srgb(150, 204, 236), 0.1, coat=1.0))
    lv = _lava_mat(n)
    b = lv.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Strength"].default_value = 0.9
    cube("s_fuego", (-4 + borde, -7, 0.006), (4, 7, 0.006), lv)
    h = mat("carambano", srgb(214, 240, 255), 0.06, coat=1.0, emit=0.2)
    rng = random.Random(8)
    for i in range(26):                                             # cristales
        x, y = rng.uniform(0.9, 3.6), rng.uniform(-10.5, -7.2)
        for k in range(3):
            l = rng.uniform(0.2, 0.75)
            limb(f"cri{i}{k}", (x, y, 0), (x + rng.uniform(-0.25, 0.25) * l, y + rng.uniform(-0.2, 0.2) * l, l), 0.09 * l + 0.03, h, None, r2=0.004)
    g = pivot("hogueras", (0, 0, 0))
    llamas("hog", g, [((-rng.uniform(1.0, 3.6), rng.uniform(-10.5, -7.4), 0), rng.uniform(0.35, 0.85)) for _ in range(16)], n, semilla=4)


def pelota(claves, tipo=None, n=60):
    """Balón con las claves [(f, posición)]. tipo: «hielo» o «fuego». Devuelve el balón."""
    b = balon((0, 0, 0), R_BAL)
    b.name = f"pelota_{tipo}"
    if tipo == "hielo":
        b.data.materials[0] = mat("bh_a", srgb(206, 238, 255), 0.06, coat=1.0, emit=0.25)
        b.data.materials[1] = mat("bh_b", srgb(80, 160, 236), 0.06, coat=1.0, emit=0.15)
    elif tipo == "fuego":
        b.data.materials[0] = mat("bf_a", srgb(255, 150, 40), 0.5, emit=1.8)
        b.data.materials[1] = mat("bf_b", srgb(110, 20, 10), 0.7, emit=0.2)
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.35, 0, f * 0.12))
    return b


def estela(nombre, tipo, f0, f1, pos, por_f=3, vida=11, r=0.13, semilla=1):
    """Rastro de escarcha o de llamas detrás del balón. pos(f): posición."""
    if tipo == "hielo":
        ms = [mat("est_h0", srgb(224, 244, 255), 0.1, coat=1.0, emit=0.6), mat("est_h1", srgb(130, 200, 250), 0.1, coat=1.0, emit=0.5)]
    else:
        ms = [mat("est_f0", srgb(255, 90, 20), 0.5), mat("est_f1", srgb(255, 206, 70), 0.5)]
        for k, m in enumerate(ms):                                  # lenguas de fuego, no bolas de luz
            if not m.get("detalle"):
                efectos.llama(m, k)
    rng = random.Random(semilla)
    i = 0
    for f in range(f0, f1 + 1):
        for j in range(por_f):
            q = Vector(pos(f - j / por_f)) + Vector([rng.uniform(-0.09, 0.09) for _ in range(3)])
            o = sphere(f"{nombre}{i}", (0, 0, 0), (1, 1, 1), ms[i % 2], None, seg=10, rings=8)
            e = r * rng.uniform(0.5, 1.2)
            dz = -0.25 if tipo == "hielo" else 0.35
            for df, k in ((0, 0.5), (2, 1.0), (vida, 0.02)):
                key(o, f + df, location=q + Vector((0, 0, dz * df / vida)), scale=(e * k,) * 3 if tipo == "hielo" else (e * k * 1.15, e * k * 1.15, e * k * 2.1))
            visible(o, f, f + vida)
            i += 1


def recta(a, b, fa, fb, alto=0.0):
    a, b = Vector(a), Vector(b)

    def pos(f):
        u = min(1.0, max(0.0, (f - fa) / (fb - fa)))
        return a.lerp(b, u) + Vector((0, 0, 4 * alto * u * (1 - u)))
    return pos


# ------------------------------------------------------------------ escenas
def _duelo(n):
    return messi_hielo(), cristiano_fuego(n)


def s_gancho(sc, dur):
    """De frente: a cada uno, cuando lo nombran, se le enciende el balón en la mano."""
    t = T["gancho"]
    n = F(dur)
    m, c = _duelo(n)
    km, kc = m.root.scale.x, c.root.scale.x
    de_pie(m, (XM, Y, 0.01), math.pi)
    de_pie(c, (XR, Y - 0.05, 0.01), math.pi)
    fh, ff = F(t["hielo"]), F(t["fuego"])
    for p, f0, lado in ((m, fh, "L"), (c, ff, "R")):
        s0, s1 = ((0.25, 0.7), (0.25, -0.7)), None
        p.pose(1, shoulders=s0, elbows=(-1.4, -1.4))
        p.pose(f0 - 7, shoulders=s0, elbows=(-1.4, -1.4))
        s1 = ((-1.1, 0.35), (0.25, -0.7)) if lado == "L" else ((0.25, 0.7), (-1.1, -0.35))
        p.pose(f0, shoulders=s1, elbows=(-1.0, -1.4) if lado == "L" else (-1.4, -1.0), lean=-0.04)
        p.pose(n + 2, shoulders=s1, elbows=(-1.05, -1.4) if lado == "L" else (-1.4, -1.05), lean=-0.06)
        p.cabeza(1, 0.0, 0.0)
        p.expresion(1, "neutral")
        p.expresion(f0 - 2, "picaro" if p is m else "grito")
    qm, qc = Vector((XM + 0.36, Y + 0.5, 1.42 * km)), Vector((XR - 0.36, Y + 0.45, 1.42 * kc))
    for q, tipo, f0 in ((qm, "hielo", fh), (qc, "fuego", ff)):
        b = pelota([(1, q), (n + 2, q + Vector((0, 0, 0.05)))], tipo)
        for f, e in ((1, 0.001), (f0 - 3, 0.001), (f0 + 2, 1.35), (f0 + 5, 1.1)):
            key(b, f, scale=(e,) * 3)
    g = pivot("ll_balon", tuple(qc + Vector((0, -0.05, -0.02))))
    llamas("lb", g, [((0, 0, 0), 0.5), ((-0.1, 0, 0), 0.36), ((0.1, 0, 0), 0.36)], n, ff, None, 6)
    estela("esc", "hielo", fh - 2, n, lambda f: qm + Vector((0.22 * math.sin(f), 0, 0.22 * math.cos(f))), 1, 10, 0.05, 3)
    suelos(n)
    campo()
    _planos(sc, [(28, [(1, (0.0, -1.7, 1.55), (0.0, Y, 1.4)), (n, (0.0, -1.35, 1.55), (0.0, Y, 1.42))])])


def _tiro(sc, p, t, n, tipo, destino, fch):
    """El crack, de espaldas, chuta a la portería del fondo. Devuelve (balón, fotograma en que llega, posición(f))."""
    x = 0.42
    p.correr(1, fch - 3, (x + 0.25, Y + 1.7, 0.0), (x + 0.12, Y + 0.45, 0.0), 0.0, pasos_s=2.2, amp=0.7)
    chute(p, fch - 3, (x + 0.12, Y + 0.45, 0), 0.0)
    fl = fch + 9
    a, b = (x, Y, R_BAL), destino
    pos = recta(a, b, fch, fl, 0.35)
    bal = pelota([(1, a), (fch - 1, a)] + [(f, pos(f)) for f in range(fch, fl + 1)], tipo)
    estela("rastro", tipo, fch + 1, fl, pos, 4, 12, 0.14, 2)
    p.cabeza(1, 0.0, 0.0)
    fv = fl + 9                                                     # y se vuelve hacia la cámara
    p.place((x + 0.12, Y + 0.45, 0), 0.0, fch + 9)
    p.place((x + 0.2, Y + 0.3, 0), -math.pi * 0.82, fv)
    p.pose(fv, shoulders=((-0.5, 0.5), (-0.5, -0.5)) if tipo == "hielo" else ((0.0, 1.5), (0.0, -1.5)), elbows=(-1.4, -1.4) if tipo == "hielo" else (-2.1, -2.1))
    p.pose(n + 2, shoulders=((-0.55, 0.5), (-0.55, -0.5)) if tipo == "hielo" else ((0.0, 1.6), (0.0, -1.6)), elbows=(-1.45, -1.45) if tipo == "hielo" else (-2.3, -2.3))
    p.expresion(1, "neutral")
    p.expresion(fv - 2, "picaro" if tipo == "hielo" else "grito")
    return bal, fl, pos


def s_hielo(sc, dur):
    """El portero para el balón... y se queda dentro de un cubito, con la cara de susto."""
    t = T["hielo"]
    n = F(dur)
    m, g = messi_hielo(), portero()
    fch = F(t["chuta"])
    xg = -0.62
    bal, fl, pos = _tiro(sc, m, t, n, "hielo", (xg, YG + 0.75, 1.0), fch)
    de_pie(g, (xg, YG + 0.25, 0), math.pi)
    g.expresion(1, "neutral")
    for i, f in enumerate(range(1, fl - 3, 4)):
        g.pose(f, hips=(-0.35, -0.35), knees=(0.7, 0.7), shoulders=((-0.6, 0.75), (-0.6, -0.75)), elbows=(-0.6, -0.6), lean=0.2, pelvis_z=-0.06 - 0.03 * (i % 2))
    g.pose(fl, shoulders=((-1.25, -0.1), (-1.25, 0.1)), elbows=(-0.35, -0.35), lean=0.1)
    g.expresion(fl - 1, "grito")
    g.pose(fl + 3, shoulders=((-1.0, 0.4), (-1.0, -0.4)), elbows=(-0.7, -0.7), lean=0.0)
    ic = mat("cubito", srgb(110, 186, 242), 0.04, coat=1.0, emit=0.05)
    ic.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.42
    o = cube("cubito", (0, 0, 0), (0.72, 0.62, 1.24), ic, bevel=0.09)
    e = o.scale.copy()
    fc = max(fl + 2, F(t["congela"]))
    for f, s in ((1, 0.001), (fc - 1, 0.001), (fc + 3, 1.08), (fc + 5, 1.0)):
        key(o, f, location=(xg, YG + 0.35, 1.25 * s), scale=e * s)
    ni = _mat("nieve_c", (250, 252, 255), 0.9, 0.0)
    for i in range(7):
        q = sphere(f"nieve{i}", (xg - 0.55 + 0.18 * i, YG + 0.35 + 0.1 * (-1) ** i, 2.50), (0.2, 0.3, 0.09), ni, None, seg=20, rings=12)
        visible(q, fc + 4)
    porteria(YG - 0.3)
    cube("s_hielo", (0, -7, 0.006), (8, 8, 0.006), mat("s_hielo", srgb(150, 204, 236), 0.1, coat=1.0))
    visible(bpy.data.objects["s_hielo"], fc)
    campo()
    fk = F(1.35)                                                    # el corte queda debajo del primer plano del portero
    _planos(sc, [(28, [(1, (2.95, -1.6, 1.95), (-0.65, -9.3, 1.15)), (fch, (2.85, -1.9, 1.95), (-0.65, -9.3, 1.2)), (fk - 1, (2.4, -2.9, 1.85), (-0.55, YG, 1.3))]),
                 (28, [(fk, (0.12, -1.8, 1.7), (0.0, YG, 1.3)), (n, (0.1, -2.2, 1.7), (0.08, YG, 1.32))])])
    temblor(sc.camera, fl, 7, 0.04)


def s_fuego(sc, dur):
    """El balón atraviesa la red y la deja ardiendo; al portero le echan humo los guantes."""
    t = T["fuego"]
    n = F(dur)
    c, g = cristiano_fuego(n), portero()
    fch = F(t["chuta"])
    xg = -0.62
    porteria(YG - 0.3)
    redes = [o for o in bpy.data.objects if o.name.startswith("red_")]
    bal, fl, pos = _tiro(sc, c, t, n, "fuego", (0.55, YG - 2.0, 1.5), fch)
    fq = max(fl, F(t["quema"]))
    b1 = Vector((0.75, -16.0, 3.6))
    key(bal, fl + 10, location=b1)
    visible(bal, 1, fl + 11)
    g.place((xg, YG + 0.25, 0), math.pi, 1)
    g.expresion(1, "neutral")
    for i, f in enumerate(range(1, fl - 5, 4)):
        g.pose(f, hips=(-0.35, -0.35), knees=(0.7, 0.7), shoulders=((-0.6, 0.75), (-0.6, -0.75)), elbows=(-0.6, -0.6), lean=0.2, pelvis_z=-0.06 - 0.03 * (i % 2))
    g.expresion(fl - 4, "grito")
    g.pose(fl - 1, shoulders=((-1.9, 0.6), (-1.9, -0.2)), elbows=(-0.2, -0.2))
    for i, f in enumerate(range(fl + 4, n + 6, 3)):                 # salta y sacude los guantes
        s = i % 2
        g.place((xg - 0.02 * i, YG + 0.3, 0.16 * s), math.pi, f)
        g.pose(f, shoulders=((-1.35 - 0.5 * s, 0.35), (-1.35 - 0.5 * (1 - s), -0.35)), elbows=(-0.6, -0.6), knees=(0.2 + 0.5 * s, 0.7 - 0.5 * s), hips=(-0.1 - 0.3 * s, -0.4 + 0.3 * s))
    for nm in ("L", "R"):
        k = pivot(f"fg{nm}", (0, 0, -0.4), g.el[nm])
        k.rotation_euler = (math.pi / 2 * 0.9, 0, 0)
        llamas(f"gu{nm}", k, [((0, 0, 0), 0.34)], n, fl + 2, None, 9)
    r = pivot("llr", (0, 0, 0))
    a, h = 1.72, 2.65
    pts = [((-a + 0.43 * i, YG - 0.28, h - 0.05), 0.75 + 0.2 * (i % 2)) for i in range(9)] + [((-a + 0.38 * i, YG - 0.75, 0.25 + 0.62 * k + 0.2 * (i % 2)), 0.95) for i in range(10) for k in range(3)] + [((s * a, YG - 0.25, 0.3 + 0.6 * k), 0.6) for s in (-1, 1) for k in range(4)]
    rng = random.Random(5)
    for i, (q, s) in enumerate(pts):
        q, s = (q[0] + rng.uniform(-0.1, 0.1), q[1], q[2] + rng.uniform(-0.15, 0.15)), s * rng.uniform(0.65, 1.25)
        llamas(f"lr{i}_", r, [(q, s)], n, fq + (i * 5) % 9, None, i)
    ce = mat("red", srgb(245, 245, 245), 0.6)
    b = ce.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    for f, col in ((1, (245, 245, 245)), (fq, (245, 245, 245)), (fq + 8, (60, 30, 24))):
        b.default_value = (*srgb(*col)[:3], 1)
        b.keyframe_insert("default_value", frame=f)
    for o in redes:
        visible(o, 1, fq + 22)
    campo()
    _planos(sc, [(28, [(1, (2.95, -1.6, 1.95), (-0.55, -9.3, 1.15)), (fch, (2.85, -1.9, 1.95), (-0.5, -9.3, 1.2)), (fl + 1, (2.5, -2.7, 1.9), (-0.2, YG, 1.35))]),
                 (28, [(fl + 2, (0.12, -1.8, 1.7), (0.0, YG, 1.35)), (n, (0.1, -2.2, 1.7), (0.08, YG, 1.4))])])
    temblor(sc.camera, fq, 9, 0.05)


def s_choque(sc, dur):
    """De perfil: chutan a la vez, los balones chocan en el centro y sale una nube enorme."""
    t = T["choque"]
    n = F(dur)
    m, c = _duelo(n)
    xm = 1.36
    fch = F(t["chutan"])
    fx = max(fch + 8, F(t["vez"]))
    izq, der = -0.5 * math.pi, 0.5 * math.pi                        # Messi mira a la derecha de la pantalla; Cristiano, a la izquierda
    for p, x, yaw in ((m, xm, izq), (c, -xm, der)):
        s = 1 if x > 0 else -1
        p.place((x + 0.15 * s, Y, 0.01), yaw, 1)
        p.pose(1, hips=(0.1, 0.4), knees=(0.2, 0.7), shoulders=((-0.3, 0.6), (0.3, -0.6)), elbows=(-0.5, -0.5), lean=0.15)
        chute(p, fch - 3, (x, Y, 0.01), yaw)
        p.expresion(1, "enfadado")
        p.expresion(fch, "grito")
        p.cabeza(1, 0.35 * -s, 0.0)
        p.pose(fx + 5, shoulders=((-1.3, 0.3), (-1.3, -0.3)), elbows=(-1.5, -1.5), lean=-0.15)      # se tapan
        p.expresion(fx + 3, "sorpresa")
    for x, tipo in ((xm - 0.45, "hielo"), (-xm + 0.45, "fuego")):
        a, b = (x, Y + 0.05, R_BAL), (0.14 * (1 if x > 0 else -1), Y + 0.05, 1.05)
        pos = recta(a, b, fch, fx, 0.15)
        o = pelota([(1, a), (fch - 1, a)] + [(f, pos(f)) for f in range(fch, fx + 1)], tipo)
        visible(o, 1, fx + 3)
        estela(f"es{tipo}", tipo, fch + 1, fx, pos, 4, 10, 0.12, 4)
    des = sphere("destello", (0, Y + 0.05, 1.05), (1, 1, 1), mat("destello_c", srgb(255, 255, 255), 0.3, emit=9.0), None, seg=32, rings=20)
    for f, e in ((1, 0.001), (fx - 1, 0.001), (fx + 1, 0.5), (fx + 4, 0.001)):
        key(des, f, scale=(e,) * 3)
    va = _mat("vapor", (206, 214, 230), 0.95, 0.0)
    rng = random.Random(2)
    for i in range(64):
        a, e = rng.uniform(0, 6.28), rng.uniform(-0.4, 1.4)
        d = Vector((math.cos(a) * math.cos(e), 0.6 * math.sin(a) * math.cos(e), math.sin(e)))
        o = sphere(f"vap{i}", (0, 0, 0), (1, 1, 1), va, None, seg=22, rings=14)
        r, s = rng.uniform(0.6, 1.6), rng.uniform(0.28, 0.6)
        f0 = fx + rng.randrange(3)
        for df, u, k in ((-1, 0, 0.001), (3, 0.55, 0.8), (9, 0.9, 1.0), (30, 1.15, 1.15)):
            q = Vector((0, Y + 0.05, 1.05)) + d * r * u + Vector((0, 0, 0.035 * max(0, df)))
            key(o, f0 + df, location=(q.x, q.y, max(0.12, q.z)), scale=(s * k,) * 3)
        visible(o, f0)
    if efectos.activos():
        efectos.algodon("vapor", (250, 252, 255), (150, 176, 226), 0.30)
        efectos.explosion((0, Y + 0.35, 1.05), fx, 1.9, ((150, 226, 255), (255, 170, 60)))
    suelos(n)
    campo()
    _planos(sc, [(28, [(1, (0.0, 0.1, 1.6), (0.0, Y, 1.35)), (fx, (0.0, -0.2, 1.55), (0.0, Y, 1.35)), (n, (0.0, 0.3, 1.65), (0.0, Y, 1.5))])])
    temblor(sc.camera, fx, 12, 0.08)


def paraguas(p, f, cima):
    """En la mano derecha; en el fotograma f queda con la punta en «cima» (coordenadas del mundo)."""
    bpy.context.scene.frame_set(f)
    k = p.root.scale.x
    mano = p.el["R"].matrix_world @ Vector((0, -0.04, -0.36))
    d = Vector(cima) - mano
    largo = d.length / k
    g = pivot("paraguas", (0, 0, 0))
    limb("par_p", (0, 0.1, 0), (0, -largo + 0.03, 0), 0.016, _mat("acero", (214, 220, 232), 0.12, 0.9), g)
    giro = Vector((0, -1, 0)).rotation_difference(d)
    tela = pivot("tela", (0, 0, 0))                                 # la tela, casi horizontal: enseña los gajos a la cámara
    tela.parent, tela.location = g, (0, -largo, 0)
    tela.rotation_euler = (giro.inverted() @ Vector((0, -1, 0)).rotation_difference(Vector((0, 0.16, 1)))).to_euler()
    cols = ((250, 80, 70), (252, 250, 244))
    n = 8
    for i in range(n):                                              # gajos
        vs, fs = [(0, 0, 0)], []
        K = 6
        for k in range(1, K + 1):
            u = k / K
            r, h = 0.82 * math.sin(u * 1.25) / math.sin(1.25), 0.36 * (1 - math.cos(u * 1.25)) / (1 - math.cos(1.25))
            for j in range(4):
                a = 2 * math.pi * (i + j / 3) / n
                vs.append((r * math.cos(a), h, r * math.sin(a)))
        fs += [(0, 1 + j, 2 + j) for j in range(3)]
        for k in range(K - 1):
            for j in range(3):
                q = 1 + 4 * k + j
                fs.append((q, q + 4, q + 5, q + 1))
        me = bpy.data.meshes.new(f"gajo{i}")
        me.from_pydata(vs, [], fs)
        o = bpy.data.objects.new(f"gajo{i}", me)
        bpy.context.collection.objects.link(o)
        me.materials.append(_mat(f"par_{i % 2}", cols[i % 2], 0.6, 0.2))
        smooth(o)
        o.modifiers.new("grosor", "SOLIDIFY").thickness = 0.012
        o.parent = tela
    q = (p.el["R"].matrix_world.to_quaternion().inverted() @ giro)
    g.parent, g.location, g.rotation_euler = p.el["R"], (0.0, -0.04, -0.36), q.to_euler()
    return g


def s_lluvia(sc, dur):
    """Llueve: a Cristiano se le apagan las llamas, Messi gotea y el portero, en medio, abre el paraguas."""
    t = T["lluvia"]
    n = F(dur)
    fa = F(t["llover"]) + 8                                         # se apagan
    m, c, g = messi_hielo(), cristiano_fuego(n, 1, fa), portero()
    de_pie(m, (1.02, Y - 0.35, 0.01), math.pi)
    de_pie(c, (-1.02, Y - 0.35, 0.01), math.pi)
    for p in (m, c):
        p.expresion(1, "sorpresa")
        p.cabeza(1, 0.0, -0.4)
        p.cabeza(fa - 4, 0.0, -0.4)
        p.cabeza(fa + 5, 0.0, 0.25)
        p.expresion(fa, "triste")
        p.pose(1, shoulders=((-0.4, 0.4), (-0.4, -0.4)), elbows=(-1.3, -1.3))
        p.pose(fa - 2, shoulders=((-0.4, 0.4), (-0.4, -0.4)), elbows=(-1.3, -1.3))
        p.pose(fa + 6, shoulders=((0.0, 0.1), (0.0, -0.1)), elbows=(-0.1, -0.1), lean=0.14)
        p.pose(n + 2, shoulders=((0.0, 0.1), (0.0, -0.1)), elbows=(-0.1, -0.1), lean=0.2)
    e = m.root.scale.copy()                                         # Messi se derrite un poco
    for f, z, w in ((1, 1.0, 1.0), (fa, 1.0, 1.0), (n + 2, 0.86, 1.1)):
        key(m.root, f, scale=(e.x * w, e.y * w, e.z * z))
    ag = mat("charco_h", srgb(150, 210, 246), 0.04, coat=1.0)
    ch = _cilindro("charco_m", (1.02, Y - 0.3, 0.012), (1.02, Y - 0.3, 0.02), 1.0, ag, verts=48)
    for f, s in ((1, 0.001), (fa - 4, 0.001), (n + 2, 0.72)):
        key(ch, f, scale=(s, s * 0.8, 1))
    # humo donde estaban las llamas
    hu = _mat("humo_g", (186, 188, 198), 0.95, 0.0)
    kc = c.root.scale.x
    for i in range(16):
        f0 = fa + (i * 3) % 20
        o = sphere(f"humo{i}", (0, 0, 0), (1, 1, 1), hu, None, seg=16, rings=10)
        x = -1.02 + 0.2 * math.sin(2.1 * i)
        for df, dz, s in ((0, 0.0, 0.05), (8, 0.35, 0.14), (18, 0.8, 0.02)):
            key(o, f0 + df, location=(x + 0.05 * df / 8, Y - 0.35, 1.9 * kc + dz), scale=(s,) * 3)
        visible(o, f0, f0 + 18)
    # portero con paraguas
    fg = F(t["gana"])
    g.place((0.0, Y + 0.1, 0.01), math.pi, 1)
    g.pose(1, shoulders=((0.1, 0.25), (-1.2, -0.1)), elbows=(-0.5, -1.75))
    pa = paraguas(g, 1, (0.0, Y + 0.2, 3.0))
    g.expresion(1, "neutral")
    g.cabeza(1, 0.0, 0.0)
    for f, s in ((1, 0.12), (fg - 5, 0.12), (fg, 1.12), (fg + 3, 1.0)):
        key(pa, f, scale=(s, 1.0, s))
    g.expresion(fg + 1, "feliz")
    for i, f in enumerate(range(fg + 4, n + 6, 5)):                 # baila
        g.pose(f, shoulders=((-0.4, 1.9 + 0.35 * (-1) ** i), (-1.2, -0.1)), elbows=(-0.6, -1.75), hips=(-0.2 * (i % 2), -0.2 * ((i + 1) % 2)), knees=(0.4 * (i % 2), 0.4 * ((i + 1) % 2)))
        g.cabeza(f, 0.15 * (-1) ** i, 0.0, 0.1 * (-1) ** i)
    ll = mat("lluvia", srgb(190, 224, 250), 0.05, coat=1.0, emit=0.5)
    rng = random.Random(3)
    fl0 = max(1, F(t["llover"]) - 10)
    base = limb("lluv0", (0, 0, -0.09), (0, 0, 0.09), 0.008, ll, None)
    for i in range(210):
        o = base if i == 0 else bpy.data.objects.new(f"lluv{i}", base.data)
        if i:
            bpy.context.collection.objects.link(o)
        x, y = rng.uniform(-2.3, 2.3), rng.uniform(-9.5, -3.2)
        bajo = 2.8 if abs(x) < 0.8 and abs(y - (Y + 0.3)) < 0.9 else 0.05
        f0 = fl0 + rng.randrange(12)
        while f0 < n + 4:
            key(o, f0, location=(x, y, 6.2))
            key(o, f0 + 11, location=(x, y, bajo))
            f0 += 12
        key(o, 1, location=(x, y, 9.0))
    nu = _mat("nube_g", (150, 158, 176), 0.95, 0.0)
    for i in range(46):
        s = rng.uniform(0.34, 0.78)
        sphere(f"nubg{i}", (rng.uniform(-3.1, 3.1), -7.6 + rng.uniform(-0.4, 1.2), 5.05 + rng.uniform(-0.28, 0.42)), (s * 1.25, s, s * 0.8), nu, None, seg=24, rings=14)
    if efectos.activos():
        efectos.algodon("nube_g", (206, 214, 234), (74, 84, 118), 0.10, 0.6, 1.7)
        efectos.algodon("humo_g", (240, 242, 248), (150, 156, 176), 0.2)
    suelos(n)
    campo(brazos=1.9)
    for o in bpy.data.objects:                                      # se nubla
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.energy *= 0.55
    _planos(sc, [(28, [(1, (0.0, -0.6, 1.75), (0.0, Y, 1.6)), (n, (0.0, -1.0, 1.7), (0.0, Y, 1.55))])])


def s_cierre(sc, dur):
    """Vuelven a la carga: a Cristiano se le enciende el pelo otra vez y Messi hace nevar; acaban como al principio."""
    t = T["cierre"]
    n = F(dur)
    fh, ff = F(t["hielo"]), F(t["fuego"])
    m, c = messi_hielo(), cristiano_fuego(n, ff)
    de_pie(m, (XM, Y, 0.01), math.pi)
    de_pie(c, (XR, Y - 0.05, 0.01), math.pi)
    for p, f0 in ((m, fh), (c, ff)):
        p.expresion(1, "neutral")
        p.cabeza(1, 0.4 * (-1 if p is c else 1), 0.0)
        p.cabeza(f0 - 5, 0.4 * (-1 if p is c else 1), 0.0)
        p.cabeza(f0, 0.0, 0.0)
        p.pose(1, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3))
        p.pose(f0 - 6, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3))
        p.pose(f0 - 1, shoulders=((-0.6, -0.2), (-0.6, 0.2)), elbows=(-1.9, -1.9), lean=0.18, pelvis_z=-0.05, hips=(-0.25, -0.25), knees=(0.5, 0.5))      # coge fuerza
        p.pose(f0 + 4, shoulders=((0.0, 1.6), (0.0, -1.6)), elbows=(-0.4, -0.4), lean=-0.15)
        p.pose(f0 + 12, shoulders=((0.25, 0.7), (0.25, -0.7)), elbows=(-1.4, -1.4))
        p.expresion(f0 - 2, "enfadado")
        p.expresion(f0 + 2, "grito")
        p.expresion(f0 + 13, "picaro" if p is m else "enfadado")
    km = m.root.scale.x
    h = mat("est_h0", srgb(224, 244, 255), 0.1, coat=1.0, emit=0.6)
    rng = random.Random(7)
    for i in range(46):                                             # explosión de escarcha
        a, e = rng.uniform(0, 6.28), rng.uniform(-0.5, 1.4)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        o = sphere(f"esca{i}", (0, 0, 0), (1, 1, 1), h, None, seg=8, rings=6)
        q = Vector((XM, Y, 0.9 * km))
        s = rng.uniform(0.025, 0.06)
        for df, u, k in ((0, 0.3, 0.5), (5, 1.1, 1.0), (22, 1.5, 0.1)):
            key(o, fh + df, location=q + d * u + Vector((0, 0, -0.012 * df)), scale=(s * k,) * 3)
        visible(o, fh, fh + 22)
    suelos(n)
    campo()
    _planos(sc, [(28, [(1, (0.0, -1.35, 1.55), (0.0, Y, 1.4)), (n, (0.0, -1.7, 1.55), (0.0, Y, 1.4))])])


ESCENAS = {"gancho": s_gancho, "hielo": s_hielo, "fuego": s_fuego, "choque": s_choque, "lluvia": s_lluvia, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("HIELO", "blanco", T["gancho"]["hielo"], T["gancho"]["cristiano"] - 0.05), ("FUEGO", "rojo", T["gancho"]["fuego"], None)],
    "hielo": [("¡CONGELADO!", "blanco", T["hielo"]["congela"] + 0.1, None)],
    "fuego": [("¡QUEMADA!", "rojo", T["fuego"]["quema"] + 0.1, None)],
    "choque": [("¡BUM!", "amarillo", T["choque"]["vez"], None)],
    "lluvia": [("GANA EL PORTERO", "amarillo", T["lluvia"]["gana"], None)],
    "cierre": [("¿HIELO O FUEGO?", "amarillo", T["cierre"]["hielo"], None)],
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
