"""«¿Y si Haaland fuera tu compañero de piso?»: comedia de piso compartido con Mbappé y Lamine.

Escenas: gancho (se sienta en el sofá y los otros salen volando), nevera (6.000 calorías), desayuno (corazón e hígado), gafas
(naranjas, antes de dormir), cinta (en la boca) y cierre (se creen solos y vuelve a temblar el suelo: enlaza con el gancho).

Datos: hasta 6.000 calorías, corazón e hígado (Expreso, 10-jul-2026); gafas naranjas y cinta en la boca (Trendencias, 12-sep-2026).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_piso SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_piso --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/179_haaland_piso.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(haaland=0.57, fuera=0.91, companero=1.35, piso=2.01),
    "nevera": dict(come=0.15, seis=0.51, calorias=1.19),
    "desayuno": dict(menu=0.35, corazon=0.81, higado=1.53, vaca=1.95),
    "gafas": dict(noche=0.21, gafas=0.79, naranjas=1.05),
    "cinta": dict(dormir=0.35, cinta=1.03, boca=1.55),
    "cierre": dict(vivirias=0.33, si=1.29, no=1.57),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import attach, cube, key, mat, pivot, sphere, srgb
    from .famosos import HAALAND, LAMINE, MBAPPE
    from .hotel import _area, _mundo
    from .personaje import HEAD_C, HEAD_R
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_iberia import _mat, de_pie
    from .video_leyendas import contador
    from .video_maldicion import temblor
    from .video_padre import casa
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
YS = -7.72                               # donde se sientan en el sofá
ZS = 0.04                                # raíz de un personaje sentado en él


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes y muebles
def haaland():
    """Con camiseta celeste lisa de andar por casa: el corazón rojo se ve delante. Algo más grande que en la realidad."""
    p = HAALAND("haaland")
    p.m_shirt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(110, 190, 240)[:3], 1)
    return _alto(p, 2.05)


def mbappe():
    return _alto(MBAPPE("mbappe"), 1.72)


def lamine():
    return _alto(LAMINE("lamine"), 1.72)


def sentado(p, f, brazos=((-0.35, 0.12), (-0.35, -0.12)), codos=(-0.8, -0.8), lean=-0.05):
    p.pose(f, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=brazos, elbows=codos, lean=lean)


def ojeras(p):
    m = _mat("ojera", (110, 84, 120), 0.7, 0.0)
    for s in (-1, 1):
        o = sphere(f"{p.n}_ojera{s}", tuple(HEAD_C + Vector((s * 0.128, -0.3, -0.075))), (0.075, 0.02, 0.022), m, None, seg=16, rings=10)
        o.parent = p.neck
        o.location = HEAD_C + Vector((s * 0.128, -0.3, -0.075)) - Vector((0, 0, 1.55))


def dormido(p):
    """Ojos cerrados toda la escena: párpado liso y una pestaña en arco (el párpado normal deja asomar la pupila)."""
    piel, tinta = mat(f"{p.n}_parpado_m", srgb(*p.piel), 0.5), _mat("pestana", (60, 40, 30), 0.6, 0.0)
    for sx, er, lk in zip((-1, 1), p.eyes, p.look):
        pivot(f"{p.n}_brillo2x{sx}", (0, 0, 0)).parent = lk          # así el estilo no añade otro brillo encima
        for o in list(lk.children) + list(er.children) + [bpy.data.objects[f"{p.n}_esclera{sx}"]]:
            o.hide_render = True
        o = sphere(f"{p.n}_cerrado{sx}", (0, 0, 0), (1.03,) * 3, piel, None, seg=32, rings=20)
        o.parent = er
        for i in range(15):
            a = math.radians(205 + 130 * i / 14)
            x, z = 0.78 * math.cos(a), 0.12 + 0.62 * math.sin(a)
            o = sphere(f"{p.n}_pestana{sx}_{i}", (x, -math.sqrt(max(0.0, 1.06 ** 2 - x * x - z * z)), z), (0.085, 0.1, 0.075), tinta, None, seg=10, rings=8)
            o.parent = er


def sin_piernas(p):
    """Tapado con la manta: las piernas no se dibujan, para que no asomen al botar."""
    def baja(o):
        for c in o.children:
            c.hide_render = True
            baja(c)
    for h in p.hip.values():
        baja(h)


def maleta(nombre, col, s=1.0):
    r = pivot(nombre, (0, 0, 0))
    m, g = _mat(f"{nombre}_m", col, 0.45, 0.4), _mat("maleta_g", (40, 42, 50), 0.6, 0.1)
    cube(f"{nombre}_c", (0, 0, 0.42 * s), (0.2 * s, 0.36 * s, 0.4 * s), m, r, bevel=0.05)
    for k in (-1, 0, 1):
        cube(f"{nombre}_r{k}", (0, 0.2 * k * s, 0.42 * s), (0.212 * s, 0.018 * s, 0.38 * s), g, r, bevel=0.005)
    cube(f"{nombre}_a", (0, 0, 0.93 * s), (0.025 * s, 0.13 * s, 0.02 * s), g, r, bevel=0.01)
    for k in (-1, 1):
        cube(f"{nombre}_p{k}", (0, 0.12 * k * s, 0.88 * s), (0.02 * s, 0.015 * s, 0.06 * s), g, r)
    return r


def pisotones(cm, fs, amp=0.05):
    for i, f in enumerate(fs):
        temblor(cm, f, 5, amp, 61 + i)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Tranquilos en el sofá; tiembla el suelo, entra Haaland, se deja caer en medio y los otros salen despedidos."""
    t = T["gancho"]
    fc = F(t["companero"]) + 3                            # se sienta
    casa()
    h, m, l = haaland(), mbappe(), lamine()
    for p, s in ((m, 1), (l, -1)):
        x = 0.72 * s
        p.place((x, YS, ZS), math.pi, 1)
        sentado(p, 1)
        p.expresion(1, "feliz")
        p.cabeza(1, -0.35 * s, 0.0)
        p.cabeza(6, -0.35 * s, 0.0)
        p.cabeza(11, 0.75 if s > 0 else 0.6, 0.0)         # miran hacia donde suena
        p.expresion(10, "sorpresa")
        for k, f in enumerate(range(5, fc - 6, 7)):       # cada pisotón los levanta un poco
            p.place((x, YS, ZS), math.pi, f)
            p.place((x, YS, ZS + 0.07), math.pi, f + 2)
            p.place((x, YS, ZS), math.pi, f + 5)
        p.cabeza(fc - 3, 0.0, -0.4)
        p.expresion(fc + 1, "grito")
        p.place((x, YS, ZS), math.pi, fc)
        for df, z, g in ((4, 1.15, 0.5), (8, 1.75, 1.1), (12, 1.9, 1.7), (17, 1.3, 2.6), (22, ZS + 0.05, 2 * math.pi / 2.1)):
            key(p.root, fc + df, location=Vector((x + 0.12 * s * min(1, df / 10), YS + 0.1, z)), rotation_euler=(0.0 if df > 20 else 0.35 * math.sin(df / 4), -0.16 * s * g if df < 20 else -0.25 * s, math.pi))
        p.pose(fc + 5, hips=(-0.7, -0.2), knees=(0.8, 0.5), shoulders=((-0.6, 2.4), (-0.6, -2.4)), elbows=(-0.3, -0.3))
        p.pose(fc + 11, hips=(-0.2, -0.9), knees=(0.5, 0.9), shoulders=((-0.6, 1.7), (-0.6, -1.7)), elbows=(-0.3, -0.3))
        p.pose(fc + 17, hips=(-0.9, -0.4), knees=(0.8, 0.8), shoulders=((-0.6, 2.5), (-0.6, -2.5)), elbows=(-0.3, -0.3))
        sentado(p, fc + 22, brazos=((-0.6, 0.6), (-0.6, -0.6)), codos=(-0.4, -0.4))
        p.expresion(fc + 24, "dolor")
        p.cabeza(fc + 22, -0.2 * s, 0.1)
        p.cabeza(fc + 28, 0.55 * s * -1, -0.1)
    # Haaland: de derecha (pantalla) a la mesa del centro
    xf = 0.0
    h.correr(1, fc - 8, (-3.3, YS + 1.15, 0), (xf, YS + 0.75, 0), math.pi + math.pi / 2 * -0.8, pasos_s=1.75, amp=0.9)
    h.expresion(1, "feliz")
    h.place((xf, YS + 0.75, 0), math.pi, fc - 6)
    h.pose(fc - 6, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((0.5, 0.5), (0.5, -0.5)), elbows=(-0.3, -0.3), lean=0.25, pelvis_z=-0.1)
    h.place((xf, YS + 0.4, 0.55), math.pi, fc - 2)
    h.place((xf, YS, ZS - 0.12), math.pi, fc)
    sentado(h, fc, brazos=((-0.1, 0.95), (-0.1, -0.95)), codos=(-0.25, -0.25), lean=-0.15)
    h.place((xf, YS, ZS), math.pi, fc + 5)
    sentado(h, fc + 8, brazos=((-0.1, 0.8), (-0.1, -0.8)), codos=(-0.25, -0.25), lean=-0.12)
    h.expresion(fc, "grito")
    h.expresion(fc + 12, "feliz")
    h.cabeza(fc + 2, 0.0, 0.0)
    ma = maleta("maleta_h", (40, 90, 190), 1.15)
    for f, x, y, z in ((1, -3.75, YS + 1.35, 0.0), (fc - 9, -0.62, YS + 1.1, 0.0), (fc - 4, -0.95, YS + 0.95, 0.0), (F(dur) + 2, -0.95, YS + 0.95, 0.0)):
        key(ma, f, location=Vector((x, y, z)), rotation_euler=(0, 0, 0.5))
    base = bpy.data.objects["sofa_base"]                  # el sofá se hunde
    q, e = base.location.copy(), base.scale.copy()
    for f, k in ((1, 1.0), (fc, 1.0), (fc + 2, 0.7), (fc + 6, 1.08), (fc + 10, 1.0)):
        key(base, f, scale=Vector((e.x, e.y, e.z * k)), location=q - Vector((0, 0, e.z * (1 - k))))
    cm = _planos(sc, [(28, [(1, (0.2, -3.9, 1.5), (0.0, YS, 1.15)), (fc, (0.05, -3.9, 1.5), (0.0, YS, 1.3)), (F(dur), (-0.05, -2.95, 1.5), (0.0, YS, 1.3))])])
    pisotones(cm, range(5, fc - 6, 7), 0.03)
    temblor(cm, fc, 10, 0.07, 71)


def nevera(x, y, f_abre):
    """Nevera de dos puertas de cara a la cámara; la de arriba se abre en `f_abre`. Devuelve los puntos de las baldas."""
    bl, gr = _mat("nevera_m", (214, 232, 238), 0.25, 0.6), _mat("nevera_t", (150, 160, 172), 0.3, 0.5)
    w, d, h = 0.52, 0.34, 1.12
    for nom, q, e in (("fondo", (0, -d, h), (w, 0.03, h)), ("izq", (w, 0, h), (0.035, d, h)), ("der", (-w, 0, h), (0.035, d, h)), ("techo", (0, 0, 2 * h), (w, d, 0.035)), ("suelo", (0, 0, 0.05), (w, d, 0.05))):
        cube(f"nev_{nom}", (x + q[0], y + q[1], q[2]), e, bl, bevel=0.015)
    luz = mat("nevera_luz", srgb(255, 250, 225), 0.6, emit=0.9)
    cube("nev_luz", (x, y - d + 0.04, h), (w - 0.04, 0.008, h - 0.06), luz)
    for k in range(4):
        cube(f"nev_balda{k}", (x, y, 0.42 + 0.45 * k), (w - 0.03, d - 0.05, 0.012), _mat("vidrio_n", (210, 236, 244), 0.1, 0.8))
    p = pivot("nev_puerta", (x + w, y + d, 0))
    cube("nev_p", (x, y + d + 0.04, h), (w, 0.04, h), bl, p, bevel=0.02)
    cube("nev_tirador", (x - w + 0.09, y + d + 0.1, h), (0.018, 0.018, 0.3), gr, p, bevel=0.01)
    for f, a in ((1, 0.0), (f_abre, 0.0), (f_abre + 6, 2.15), (f_abre + 9, 1.95)):
        key(p, f, rotation_euler=(0, 0, a))
    return [(x + dx, y + 0.02, 0.43 + 0.45 * k) for k in range(4) for dx in (0.32, 0.1, -0.12, -0.34)]


def comida(i, q):
    """Un alimento de los siete modelos, con el origen en q."""
    r = pivot(f"comida{i}", (0, 0, 0))
    k = i % 7
    if k == 0:                                            # chuletón
        sphere(f"c{i}a", (0, 0, 0.1), (0.13, 0.04, 0.1), _mat("chuleta", (196, 60, 56), 0.4, 0.4), r, seg=20, rings=12)
        sphere(f"c{i}b", (0.0, 0.0, 0.1), (0.145, 0.03, 0.115), _mat("grasa_c", (250, 232, 214), 0.5, 0.2), r, seg=20, rings=12)
    elif k == 1:                                          # botella de leche
        _cilindro(f"c{i}a", (0, 0, 0), (0, 0, 0.2), 0.055, _mat("leche", (250, 250, 252), 0.25, 0.6), r)
        _cilindro(f"c{i}b", (0, 0, 0.2), (0, 0, 0.27), 0.03, _mat("tapon", (60, 130, 220), 0.4, 0.3), r)
    elif k == 2:                                          # queso
        cube(f"c{i}a", (0, 0, 0.07), (0.1, 0.06, 0.065), _mat("queso", (252, 200, 60), 0.45, 0.2), r, bevel=0.015)
    elif k == 3:                                          # muslo
        sphere(f"c{i}a", (0.03, 0, 0.09), (0.095, 0.07, 0.075), _mat("pollo", (206, 126, 58), 0.35, 0.5), r, seg=18, rings=12)
        _cilindro(f"c{i}b", (-0.05, 0, 0.08), (-0.15, 0, 0.06), 0.02, _mat("hueso", (250, 244, 230), 0.5, 0.2), r)
    elif k == 4:                                          # sandía
        sphere(f"c{i}a", (0, 0, 0.1), (0.1, 0.1, 0.1), _mat("sandia", (46, 140, 66), 0.35, 0.5), r, seg=20, rings=14)
    elif k == 5:                                          # huevos
        for d in (-0.07, 0.0, 0.07):
            sphere(f"c{i}{d}", (d, 0, 0.045), (0.035, 0.035, 0.045), _mat("huevo", (244, 214, 180), 0.45, 0.2), r, seg=14, rings=10)
    else:                                                 # tarta
        _cilindro(f"c{i}a", (0, 0, 0), (0, 0, 0.1), 0.11, _mat("tarta", (250, 150, 180), 0.5, 0.2), r, verts=28)
        sphere(f"c{i}b", (0, 0, 0.13), (0.035,) * 3, _mat("guinda", (214, 24, 40), 0.25, 0.7), r, seg=14, rings=10)
    r.location = q
    return r


def s_nevera(sc, dur):
    """Abre la nevera y aspira: todo vuela a su boca. El contador llega a 6.000."""
    t = T["nevera"]
    fa = 3
    fn = F(t["calorias"]) + 4
    casa(balda=False)
    for n in ("sofa_base", "sofa_resp", "sofa_brazo-1", "sofa_brazo1"):
        bpy.data.objects[n].hide_render = True
    xn, yn = 0.62, -7.6
    huecos = nevera(xn, yn, fa)
    h = haaland()
    xh, yh = -0.42, yn + 0.75
    yaw = math.pi - 0.62
    h.place((xh, yh, 0), yaw, 1)
    h.expresion(1, "picaro")
    h.pose(1, shoulders=((-0.6, 0.2), (0.1, -0.3)), elbows=(-0.5, -0.4))
    h.pose(fa + 7, shoulders=((0.15, 0.7), (0.15, -0.7)), elbows=(-0.9, -0.9), lean=0.14)
    h.cabeza(1, -0.3, 0.1)
    k = 2.05 / 1.80
    boca = Vector((xh + 0.30 * math.sin(math.pi - yaw - 0.25) * k, yh + 0.36 * k, (HEAD_C.z - 0.13) * k - 0.03))
    n = len(huecos)
    f0, f1 = fa + 8, F(dur) - 8
    for i, q in enumerate(huecos):
        c = comida(i, q)
        fs = f0 + round((f1 - f0 - 7) * i / (n - 1))
        q = Vector(q)
        key(c, 1, location=q, rotation_euler=(0, 0, 0), scale=(1, 1, 1))
        key(c, fs, location=q, rotation_euler=(0, 0, 0), scale=(1, 1, 1))
        key(c, fs + 3, location=q.lerp(boca, 0.45) + Vector((0, 0.35, 0.15)), rotation_euler=(1.5, 2.0, 0), scale=(1.15,) * 3)
        key(c, fs + 6, location=boca, rotation_euler=(3, 4, 0), scale=(0.75,) * 3)
        key(c, fs + 7, location=boca + Vector((0.0, -0.12, 0)), rotation_euler=(3, 4, 0), scale=(0.01,) * 3)
    for i, f in enumerate(range(f0 + 1, f1, 5)):
        h.expresion(f, "grito" if i % 2 == 0 else "sorpresa")
        h.cabeza(f, -0.3, -0.06 if i % 2 else 0.06)
    cu, nu = bpy.data.objects["haaland_cuerpo"], bpy.data.objects["haaland_numd"]
    ec, ln = cu.scale.copy(), nu.location.copy()
    for f, g in ((1, 1.0), (f0, 1.0), (f1, 1.3), (f1 + 4, 1.36), (f1 + 7, 1.3)):       # se le hincha la barriga
        key(cu, f, scale=Vector((ec.x * (1 + (g - 1) * 0.7), ec.y * g, ec.z)))
        key(nu, f, location=Vector((ln.x, ln.y * (1 + (g - 1) * 1.05), ln.z)))
    h.expresion(f1 + 2, "feliz")
    h.cabeza(f1 + 3, 0.0, 0.0)
    h.pose(f1 + 3, shoulders=((-0.45, -0.35), (-0.45, 0.35)), elbows=(-1.2, -1.2), lean=-0.08)       # manos a la barriga
    contador("kcal", ["500", "1.200", "1.900", "2.700", "3.400", "4.200", "4.900", "5.500", "6.000"], f0, fn, (0.5, yn + 0.9, 2.68), 0.4)
    for p, x, y in ((mbappe(), -1.32, yn + 0.1),):        # Mbappé, con el plato vacío
        de_pie(p, (x, y, 0), math.pi - 0.35)
        p.expresion(1, "feliz")
        p.pose(1, shoulders=((-0.8, 0.0), (-0.7, 0.1)), elbows=(-0.75, -0.9))
        p.expresion(f0 + 4, "sorpresa")
        p.expresion(f1 - 6, "triste")
        p.cabeza(1, -0.3, 0.0)
        p.cabeza(f1 - 4, -0.3, 0.3)
        r = _cilindro(f"plato_{p.n}", (0, 0, 0), (0, 0, 0.02), 0.16, _mat("plato", (250, 250, 252), 0.2, 0.7), verts=32)
        r.location = (x + 0.12, y + 0.5, 1.02)
    cm = _planos(sc, [(28, [(1, (0.15, -3.0, 1.6), (0.0, yn, 1.5)), (F(dur), (-0.1, -3.3, 1.6), (-0.1, yn, 1.55))])])
    temblor(cm, fa + 6, 4, 0.02, 72)
    temblor(cm, f1 + 2, 5, 0.03, 73)


def corazon(nombre, s=1.0):
    """Corazón de dibujo animado, hinchado: contorno clásico en capas que se estrechan hacia delante y hacia atrás."""
    r = pivot(nombre, (0, 0, 0))
    n, capas = 64, 17
    vs, fs = [], []
    for c in range(capas):
        u = math.pi * (c / (capas - 1) - 0.5) * 0.985
        k, y = math.cos(u) ** 0.55, 0.085 * math.sin(u)
        for i in range(n):
            a = 2 * math.pi * i / n
            x, z = 16 * math.sin(a) ** 3, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            vs.append((x * 0.0105 * k * s, y * s, (0.18 + (z + 1.5) * 0.0105 * k) * s))
    for c in range(capas - 1):
        for i in range(n):
            fs.append((c * n + i, c * n + (i + 1) % n, (c + 1) * n + (i + 1) % n, (c + 1) * n + i))
    fs += [tuple(range(n))[::-1], tuple(range((capas - 1) * n, capas * n))]
    me = bpy.data.meshes.new(nombre + "_m")
    me.from_pydata(vs, [], fs)
    me.update()
    o = bpy.data.objects.new(nombre + "_o", me)
    bpy.context.collection.objects.link(o)
    me.materials.append(_mat("corazon_m", (222, 24, 48), 0.25, 0.8))
    for q in me.polygons:
        q.use_smooth = True
    o.parent = r
    sphere(f"{nombre}_b", (0.085 * s, 0.075 * s, 0.25 * s), (0.028 * s, 0.012 * s, 0.018 * s), mat("brillo_c", (1, 1, 1), 0.1, emit=1.0), r, seg=12, rings=8)
    return r


def s_desayuno(sc, dur):
    """Desayuno: a Lamine, cereales; a Haaland, un corazón que late y un hígado. Lamine se desmaya."""
    t = T["desayuno"]
    fc, fh = F(t["corazon"]), F(t["higado"])
    casa()
    h, l = haaland(), lamine()
    yt = -6.55
    top = 0.88
    mad = _mat("mesa_c", (250, 246, 238), 0.35, 0.5)
    cube("mesa_t", (0, yt, top - 0.04), (1.25, 0.42, 0.04), mad, bevel=0.02)
    for sx in (-1, 1):
        cube(f"mesa_p{sx}", (sx * 1.1, yt, top / 2 - 0.04), (0.05, 0.34, top / 2 - 0.04), mad)
    de_pie(h, (-0.52, yt - 0.72, 0), math.pi + 0.12)
    de_pie(l, (0.72, yt - 0.72, 0.12), math.pi - 0.15)
    bl = _mat("plato", (250, 250, 252), 0.2, 0.7)
    # cereales
    bol = sphere("bol", (0.68, yt + 0.02, top + 0.09), (0.17, 0.17, 0.11), _mat("bol_a", (70, 140, 220), 0.3, 0.5), seg=28, rings=16)
    for v in bol.data.vertices:
        v.co.z = min(v.co.z, 0.25)
    rng = random.Random(3)
    for i in range(16):
        a, r = rng.uniform(0, 6.28), 0.13 * math.sqrt(rng.random())
        sphere(f"cereal{i}", (0.68 + r * math.cos(a), yt + 0.02 + r * math.sin(a), top + 0.13), (0.026, 0.026, 0.016), _mat(f"cer{i % 3}", ((236, 170, 70), (232, 90, 80), (250, 216, 110))[i % 3], 0.6, 0.1), seg=12, rings=8)
    # corazón e hígado con tapa de camarero
    xp = -0.5
    _cilindro("fuente", (xp, yt + 0.05, top), (xp, yt + 0.05, top + 0.025), 0.4, bl, verts=40)
    c = corazon("corazon", 1.35)
    c.location = (xp + 0.12, yt + 0.0, top + 0.03)
    key(c, 1, location=c.location.copy(), scale=(1, 1, 1))
    for i, f in enumerate(range(fc, F(dur) + 8, 5)):      # late
        key(c, f, scale=(1.13, 1.1, 1.1) if i % 2 == 0 else (0.98, 0.98, 0.98))
    for dx, e in ((-0.19, (0.17, 0.12, 0.075)), (-0.27, (0.1, 0.1, 0.09))):
        sphere(f"higado{dx}", (xp + dx, yt + 0.2, top + 0.09), e, _mat("higado_m", (120, 44, 40), 0.25, 0.8), seg=24, rings=14)
    tapa = pivot("tapa", (0, 0, 0))
    o = sphere("tapa_c", (0, 0, 0), (0.41, 0.41, 0.44), _mat("tapa_m", (214, 220, 230), 0.12, 0.9), tapa, seg=40, rings=24)
    for v in o.data.vertices:
        v.co.z = max(v.co.z, 0.0)
    sphere("tapa_p", (0, 0, 0.47), (0.04,) * 3, _mat("tapa_o", (250, 200, 70), 0.25, 0.7), tapa)
    q0 = Vector((xp, yt + 0.05, top + 0.03))
    for f, d, a in ((1, (0, 0, 0), 0), (fc - 4, (0, 0, 0), 0), (fc + 2, (-0.35, 0.0, 0.75), -0.5), (fc + 7, (-1.3, 0.1, 1.0), -1.2), (fc + 12, (-2.4, 0.2, 0.6), -2.0)):
        key(tapa, f, location=q0 + Vector(d), rotation_euler=(0, a, 0))
    h.expresion(1, "picaro")
    h.cabeza(1, 0.0, 0.2)
    h.pose(1, shoulders=((-0.5, 0.1), (-0.95, -0.1)), elbows=(-0.9, -0.7))
    h.pose(fc - 4, shoulders=((-0.5, 0.1), (-0.95, -0.1)), elbows=(-0.9, -0.7))
    h.pose(fc + 3, shoulders=((-0.6, 0.15), (-0.5, -1.7)), elbows=(-1.2, -0.3))
    h.expresion(fc + 1, "grito")
    h.pose(fc + 11, shoulders=((-0.85, 0.05), (-0.85, -0.05)), elbows=(-1.1, -1.1))
    for i, f in enumerate(range(fh - 2, F(dur) + 6, 5)):  # se frota las manos y se relame
        g = 0.1 if i % 2 else -0.12
        h.pose(f, shoulders=((-0.85 + g, 0.05), (-0.85 - g, -0.05)), elbows=(-1.15, -1.15), lean=0.1)
        h.expresion(f, "feliz")
    h.cabeza(fc + 8, 0.0, 0.3)
    l.expresion(1, "feliz")
    l.cabeza(1, 0.0, 0.25)
    l.pose(1, shoulders=((-0.6, 0.05), (-0.75, -0.05)), elbows=(-1.0, -1.1))
    l.cabeza(fc - 3, 0.0, 0.2)
    l.cabeza(fc + 5, 0.7, 0.3)
    l.expresion(fc + 4, "sorpresa")
    fd = fh + 2                                           # se desmaya, tieso, hacia atrás
    l.pose(fd - 4, shoulders=((-0.4, 0.3), (-0.4, -0.3)), elbows=(-1.0, -1.0))
    l.expresion(fd - 2, "dolor")
    l.pose(fd + 2, shoulders=((0.0, 0.1), (0.0, -0.1)), elbows=(-0.05, -0.05))
    l.cabeza(fd, 0.0, -0.1)
    b = Vector((0.72, yt - 0.72, 0.12))
    for df, a in ((-1, 0.0), (3, 0.12), (7, 0.6), (11, 1.35), (13, 1.5), (15, 1.44), (17, 1.5)):
        key(l.root, fd + df, location=b + Vector((0, -0.1 * a, 0.12 * a - 0.0)), rotation_euler=(-a, 0, math.pi - 0.15))
    cube("banqueta", (0.72, yt - 0.72, 0.06), (0.26, 0.22, 0.06), _mat("taburete_m", (206, 90, 70), 0.6, 0.2), bevel=0.03)
    cm = _planos(sc, [(28, [(1, (0.25, -2.9, 1.75), (0.05, yt - 0.4, 1.35)), (F(dur), (-0.1, -3.2, 1.85), (0.0, yt - 0.4, 1.3))])])
    temblor(cm, fd + 12, 6, 0.045, 74)


def gafas_naranjas(p):
    """Gafas de cristales naranjas; raíz en el cuello para poder subirlas y bajarlas."""
    r = pivot(f"{p.n}_gafas_r", (0, 0, 0))
    mo, cr = _mat("montura_n", (30, 30, 36), 0.35, 0.6), mat("cristal_n", srgb(255, 120, 10), 0.08, coat=0.9, emit=0.35)
    for s in (-1, 1):
        c = Vector((s * 0.135, -0.372, 0.05))
        bpy.ops.mesh.primitive_torus_add(location=c, major_radius=0.125, minor_radius=0.02, rotation=(math.pi / 2, 0, 0))
        o = bpy.context.active_object
        o.name = f"montura_n{s}"
        o.data.materials.append(mo)
        attach(o, r)
        sphere(f"cristal_n{s}", tuple(c), (0.12, 0.016, 0.12), cr, r, seg=28, rings=14)
        _cilindro(f"patilla_n{s}", (s * 0.255, -0.35, 0.06), (s * 0.35, 0.05, 0.06), 0.016, mo, r)
    r.parent = p.neck
    r.location = HEAD_C - Vector((0, 0, 1.55))
    return r


def s_gafas(sc, dur):
    """Los tres viendo la tele (somos la tele); se baja las gafas naranjas y apaga la luz: queda todo naranja."""
    t = T["gafas"]
    fg = F(t["gafas"])
    fo = F(t["naranjas"]) + 5
    casa()
    h, m, l = haaland(), mbappe(), lamine()
    for p, x in ((h, 0.0), (m, 0.82), (l, -0.82)):
        p.place((x, YS, ZS), math.pi, 1)
        sentado(p, 1)
        p.expresion(1, "feliz")
        p.cabeza(1, 0.0, 0.05)
    for p, s in ((m, 1), (l, -1)):                        # animados con el partido
        for i, f in enumerate(range(1, fo, 4)):
            sentado(p, f, brazos=((-0.7, -0.05), (-0.7, 0.05)), codos=(-0.95 + (0.12 if i % 2 else 0), -0.95 - (0.12 if i % 2 else 0)))
        p.cabeza(fg + 2, 0.0, 0.05)
        p.cabeza(fg + 8, -0.75 * s, -0.1)
        p.expresion(fg + 6, "sorpresa")
        p.cabeza(fo + 6, 0.0, 0.0)
        p.expresion(fo + 6, "triste")
    r = gafas_naranjas(h)
    q = r.location.copy()
    for f, d, a in ((1, (0, -0.02, 0.09), -0.8), (fg - 3, (0, -0.02, 0.09), -0.8), (fg + 2, (0, -0.02, 0), 0.0)):      # de la frente a los ojos
        key(r, f, location=q + Vector(d), rotation_euler=(a, 0, 0))
    h.pose(fg - 8, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=((-0.35, 0.12), (-0.35, -0.12)), elbows=(-0.8, -0.8), lean=-0.05)
    h.pose(fg - 3, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=((-1.7, 0.5), (-1.7, -0.5)), elbows=(-1.5, -1.5), lean=-0.05)
    h.pose(fg + 2, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=((-1.4, 0.5), (-1.4, -0.5)), elbows=(-1.6, -1.6), lean=-0.05)
    h.pose(fg + 9, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=((-0.35, 0.12), (-1.1, -0.1)), elbows=(-0.8, -0.35), lean=-0.05)      # apunta con el mando
    h.pose(F(dur) + 3, hips=(-1.45, -1.45), knees=(1.3, 1.3), shoulders=((-0.35, 0.12), (-1.0, -0.1)), elbows=(-0.8, -0.4), lean=-0.05)
    h.expresion(fg + 3, "picaro")
    ma = cube("mando_tv", (0, 0, 0), (0.035, 0.09, 0.02), _mat("mando", (40, 42, 52), 0.4, 0.4), bevel=0.01)
    ma.parent = h.el["R"]
    ma.location = (0.03, -0.1, -0.36)
    # luces: tele azul que parpadea hasta que apaga; luego, lámpara naranja
    tele = _area((0, -3.0, 1.2), 90, 1.6, (0.45, 0.65, 1.0), rot=(math.radians(84), 0, math.pi))
    tv = tele if tele is not None else bpy.context.active_object
    rng = random.Random(2)
    for f in range(1, fo, 3):
        tv.data.energy = rng.uniform(70, 150)
        tv.data.keyframe_insert("energy", frame=f)
    tv.data.energy = 0
    tv.data.keyframe_insert("energy", frame=fo)
    bg = sc.world.node_tree.nodes["Background"]
    for f, col, fu in ((1, (120, 140, 220), 0.16), (fo - 1, (120, 140, 220), 0.16), (fo + 1, (255, 120, 20), 0.3)):
        bg.inputs[0].default_value = (*srgb(*col), 1)
        bg.inputs[1].default_value = fu
        bg.inputs[0].keyframe_insert("default_value", frame=f)
        bg.inputs[1].keyframe_insert("default_value", frame=f)
    for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o is not tv]:
        e = o.data.energy
        for f, k, c in ((1, 0.28, (0.6, 0.7, 1.0)), (fo - 1, 0.28, (0.6, 0.7, 1.0)), (fo + 1, 0.5, (1.0, 0.42, 0.06))):
            o.data.energy, o.data.color = e * k, c
            o.data.keyframe_insert("energy", frame=f)
            o.data.keyframe_insert("color", frame=f)
    cm = _planos(sc, [(28, [(1, (0.15, -3.9, 1.5), (0.0, YS, 1.3)), (F(dur), (0.0, -4.3, 1.5), (0.0, YS, 1.4))])])
    temblor(cm, fo, 3, 0.015, 75)


def s_cinta(sc, dur):
    """Los tres en la misma cama; Haaland ronca con la boca tapada y a cada ronquido los otros botan."""
    t = T["cinta"]
    casa(balda=False)
    for n in ("sofa_base", "sofa_resp", "sofa_brazo-1", "sofa_brazo1"):
        bpy.data.objects[n].hide_render = True
    yb = -7.4
    ma, sa = _mat("cama_m", (150, 98, 60), 0.5, 0.3), _mat("sabana", (246, 246, 250), 0.85, 0.0)
    cube("cabecero", (0, yb - 0.75, 0.95), (1.5, 0.07, 0.6), ma, bevel=0.05)
    cube("colchon", (0, yb + 0.35, 0.36), (1.42, 1.1, 0.18), sa, bevel=0.08)
    cube("cama_b", (0, yb + 0.35, 0.14), (1.46, 1.12, 0.12), ma, bevel=0.03)
    h, m, l = haaland(), mbappe(), lamine()
    ron = list(range(6, F(dur) + 6, 12))                  # ronquidos
    for p in (h, m, l):
        sin_piernas(p)
    for p, x, z in ((h, 0.0, 0.52), (m, 0.92, 0.52), (l, -0.92, 0.52)):
        cube(f"almohada_{p.n}", (x, yb - 0.56, 1.02), (0.42, 0.13, 0.3), sa, bevel=0.1).rotation_euler = (-0.25, 0, 0)
        k = p.root.scale.x
        zr = z - 0.62 * k + 0.1
        p.pose(1, hips=(-1.5, -1.5), knees=(0.05, 0.05), shoulders=((-0.3, 0.15), (-0.3, -0.15)), elbows=(-0.9, -0.9), lean=-0.22)
        p.place((x, yb - 0.2, zr), math.pi, 1)
        if p is h:
            for f in ron:
                key(p.torso, f, scale=(1, 1, 1))
                key(p.torso, f + 5, scale=(1.05, 1.1, 1.05))
                key(p.torso, f + 11, scale=(1, 1, 1))
            continue
        ojeras(p)
        s = 1 if x > 0 else -1
        p.expresion(1, "triste")
        p.pose(3, hips=(-1.5, -1.5), knees=(0.05, 0.05), shoulders=((-1.5, 0.75), (-1.5, -0.75)), elbows=(-2.2, -2.2), lean=-0.22)      # se tapan los oídos
        p.pose(F(dur) + 4, hips=(-1.5, -1.5), knees=(0.05, 0.05), shoulders=((-1.5, 0.75), (-1.5, -0.75)), elbows=(-2.2, -2.2), lean=-0.22)
        p.cabeza(1, 0.0, 0.1)
        for i, f in enumerate(ron):
            p.place((x, yb - 0.2, zr), math.pi, f + 5)
            p.place((x, yb - 0.2, zr + 0.2), math.pi, f + 8)
            p.place((x, yb - 0.2, zr), math.pi, f + 11)
            p.expresion(f + 6, "sorpresa" if i % 2 else "dolor")
        p.cabeza(F(t["boca"]) - 2, 0.0, 0.1)
        p.cabeza(F(t["boca"]) + 4, 0.55 * s, 0.05)              # los dos miran a Haaland, que está en medio
    h.expresion(1, "neutral")
    dormido(h)
    h.cabeza(1, 0.0, 0.12)
    # cinta: tira plateada pegada a la cara, siguiendo la curva
    ci = _mat("cinta_m", (196, 202, 212), 0.3, 0.6)
    fci = F(t["cinta"])
    for k in range(-5, 6):
        a = k * 0.09
        R = HEAD_R + 0.012
        o = cube(f"cinta{k}", (0, 0, 0), (0.0185, 0.007, 0.055), ci)
        o.parent = h.neck
        z = -0.155
        rr = math.sqrt(R * R - z * z)
        q = Vector((rr * math.sin(a), -rr * math.cos(a), HEAD_C.z + z - 1.55))
        o.rotation_euler = (0.45, 0, a)
        key(o, 1, location=q + Vector((0, -0.9, 0.5)), scale=(0.001,) * 3)
        key(o, fci - 5, location=q + Vector((0, -0.9, 0.5)), scale=(0.0185 * 1.6, 0.007, 0.09))
        key(o, fci, location=q, scale=(0.0185, 0.007, 0.055))
    # manta: sube y baja con los ronquidos
    man = cube("manta", (0, yb + 0.55, 0.68), (1.46, 0.92, 0.2), _mat("manta_m", (70, 110, 200), 0.9, 0.0), bevel=0.16)
    cube("manta_v", (0, yb - 0.33, 0.8), (1.46, 0.1, 0.11), sa, bevel=0.08)
    e = man.scale.copy()
    for f in ron:
        key(man, f, scale=e)
        key(man, f + 5, scale=(e.x, e.y, e.z * 1.35))
        key(man, f + 11, scale=e)
    # no cabe: los pies le asoman por delante, y los dedos se mueven
    for sx in (-1, 1):
        r = pivot(f"pie{sx}", (0, 0, 0))
        sphere(f"pie{sx}_a", (0, 0, 0.17), (0.125, 0.09, 0.2), h.m_skin, r, seg=28, rings=18)
        for i in range(5):
            g = (0.058, 0.046, 0.042, 0.038, 0.034)[i]
            sphere(f"pie{sx}_d{i}", (-sx * (0.085 - 0.046 * i), 0.02, 0.385 - 0.012 * i * i * 0.6), (g, g, g * 1.15), h.m_skin, r, seg=16, rings=12)
        for f in range(1, F(dur) + 8, 6):
            key(r, f, location=Vector((sx * 0.19, yb + 1.56, 0.5)), rotation_euler=(0.1 if f % 12 == 1 else -0.12, 0.22 * sx, 0))
    # pompa de la nariz
    po = sphere("pompa", (0, 0, 0), (0.001,) * 3, mat("pompa_m", srgb(190, 226, 255), 0.05, coat=1.0), None, seg=28, rings=18)
    po.active_material.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.4
    po.parent = h.neck
    b = HEAD_C + Vector((0.05, -HEAD_R - 0.04, -0.075)) - Vector((0, 0, 1.55))
    for f in ron:
        for df, r in ((0, 0.02), (5, 0.03), (10, 0.13), (12, 0.02)):
            key(po, f + df, location=b + Vector((r * 0.7, -r, -r * 0.2)), scale=(r,) * 3)
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*srgb(90, 120, 220), 1), 0.22
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy, o.data.color = o.data.energy * 0.42, (0.55, 0.66, 1.0)
    bpy.data.materials["ventana_c"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*srgb(20, 34, 90), 1)
    bpy.data.materials["ventana_c"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(20, 34, 90), 1)
    cm = _planos(sc, [(28, [(1, (0.15, -3.55, 2.0), (0.0, yb, 1.35)), (F(dur), (0.0, -3.8, 2.0), (0.0, yb, 1.35))])])
    for i, f in enumerate(ron):
        temblor(cm, f + 6, 5, 0.03, 81 + i)


def s_cierre(sc, dur):
    """Solos en el sofá, felices; niegan con la cabeza. En «no» vuelve a temblar el suelo y miran a un lado."""
    t = T["cierre"]
    fs = F(t["si"])
    casa()
    m, l = mbappe(), lamine()
    for p, s in ((m, 1), (l, -1)):
        x = 0.72 * s
        p.place((x, YS, ZS), math.pi, 1)
        ojeras(p)
        p.expresion(1, "feliz")
        sentado(p, 1, brazos=((-1.1, 0.35), (-1.1, -0.35)), codos=(-2.0, -2.0))
        sentado(p, 7, brazos=((-0.35, 0.3), (-0.35, -0.3)), codos=(-0.5, -0.5), lean=-0.18)       # suspiro
        p.cabeza(1, 0.0, 0.2)
        p.cabeza(7, 0.0, -0.2)
        for i, f in enumerate(range(F(t["vivirias"]) + 3, fs - 2, 4)):      # «no, no, no»
            p.cabeza(f, 0.4 if i % 2 else -0.4, 0.0)
        p.expresion(F(t["vivirias"]) + 2, "enfadado")
        p.cabeza(fs + 2, 0.0, 0.0)
        p.expresion(fs, "feliz")
        for k, f in enumerate(range(fs + 4, F(dur) - 2, 7)):
            p.place((x, YS, ZS), math.pi, f)
            p.place((x, YS, ZS + 0.07 + 0.02 * k), math.pi, f + 2)
            p.place((x, YS, ZS), math.pi, f + 5)
        p.expresion(fs + 6, "sorpresa")
        p.cabeza(fs + 8, 0.7, 0.0)
        p.cabeza(F(dur) - 7, 0.7, 0.0)
        p.cabeza(F(dur), -0.35 * s, 0.0)                  # como en el primer fotograma del gancho
        p.expresion(F(dur) - 1, "feliz")
        sentado(p, F(dur) - 8, brazos=((-0.35, 0.12), (-0.35, -0.12)))
    cm = _planos(sc, [(28, [(1, (-0.1, -3.7, 1.5), (0.0, YS, 1.2)), (F(dur), (0.2, -3.9, 1.5), (0.0, YS, 1.15))])])
    pisotones(cm, range(fs + 4, F(dur) - 2, 7), 0.03)


ESCENAS = {"gancho": s_gancho, "nevera": s_nevera, "desayuno": s_desayuno, "gafas": s_gafas, "cinta": s_cinta, "cierre": s_cierre}
TOMAS = {"nevera": [(0.95, 1.5, "lateral", "haaland")], "cinta": []}         # la nevera, el contador y la cinta, a la vista
ROTULOS = {
    "gancho": [("¿TU COMPAÑERO?", "amarillo", T["gancho"]["companero"], None)],
    "nevera": [("6.000 CALORÍAS", "amarillo", T["nevera"]["seis"], None)],
    "desayuno": [("¡CORAZÓN!", "rojo", T["desayuno"]["corazon"], T["desayuno"]["higado"] - 0.05), ("E HÍGADO", "blanco", T["desayuno"]["higado"], None)],
    "gafas": [("GAFAS NARANJAS", "amarillo", T["gafas"]["gafas"], None)],
    "cinta": [("¡CINTA!", "rojo", T["cinta"]["cinta"], None)],
    "cierre": [("¿VIVIRÍAS CON ÉL?", "blanco", T["cierre"]["vivirias"], T["cierre"]["si"] - 0.05), ("¿SÍ O NO?", "amarillo", T["cierre"]["si"], None)],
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
