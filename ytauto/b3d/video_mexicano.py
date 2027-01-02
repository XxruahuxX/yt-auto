"""«¿Y si Messi fuera mexicano?»: el muro de los octavos.

Escenas: gancho (el enmascarado es Messi), muro (ocho Mundiales fuera en octavos), culpable (2006 y 2010, contra la Argentina de
Messi), salsa (taco y fuego), adios (revienta el muro) y cierre (copa y máscara: enlaza con el gancho).

Datos: México, eliminado en octavos en 1994, 1998, 2002, 2006, 2010, 2014, 2018 y 2026; en 2006 y 2010, por Argentina con Messi.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_mexicano SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_mexicano --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/178_messi_mexicano.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.35, fuera=0.53, mexicano=0.79),
    "muro": dict(mexico=0.15, octavos=1.21, ocho=1.97, mundiales=2.35),
    "culpable": dict(dos=0.15, argentina=1.59, messi=2.21),
    "salsa": dict(messi=0.53, verde=1.01, salsa=2.21),
    "adios": dict(adios=0.15, muro=0.55),
    "cierre": dict(campeon=1.03, si=1.69, no=1.89),
}

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import cube, key, mat, pivot, sphere, srgb
    from .escenario import balon, cesped, cielo
    from .famosos import barba
    from .personaje import HEAD_C, HEAD_R, Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_dieces import messi
    from .video_iberia import _mat, de_pie, numero, oro_m
    from .video_leyendas import contador
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto

OUT = "/tmp"
Y = -6.0
R_BAL = 0.17
VERDE, BLANCO, ROJO = (0, 122, 78), (248, 248, 250), (206, 28, 40)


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
    vt.publico([VERDE, BLANCO, VERDE, ROJO, VERDE, BLANCO, (250, 206, 60), VERDE], ((20, 90, 64), (30, 116, 82), (16, 70, 50)), brazos=brazos, botes=list(botes))


def messi_mex():
    p = Personaje("messi", kit=VERDE, num="10", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158), ojos=(80, 55, 30), pantalon=BLANCO,
                  medias=ROJO, ribete=BLANCO).build()
    barba(p, (102, 66, 38), densa=True)
    return _alto(p, 1.70)


def compa(n, num, pelo="pinchos", alto=1.80, piel=(196, 140, 100)):
    p = Personaje(n, kit=VERDE, num=num, pelo=pelo, pelo_col=(30, 22, 16), piel=piel, ojos=(70, 46, 26), pantalon=BLANCO, medias=ROJO, ribete=BLANCO).build()
    return _alto(p, alto)


def mascara(p, f_fuera=None, f_puesta=None):
    """Máscara de lucha libre sobre la cabeza (tapa pelo y barba mientras está puesta). Devuelve las piezas."""
    pelo = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o.name.startswith(p.n + "_") and any(s in o.name for s in ("casco", "flequillo", "patilla", "rizo", "mono", "barba", "bigote", "perilla", "oreja", "ceja"))]
    c, k0 = HEAD_C, p.root.scale.copy()
    p.root.scale = (1, 1, 1)                              # las piezas se crean en medidas sin escalar
    bpy.context.view_layer.update()
    ve, bl = _mat("mascara_v", (0, 150, 92), 0.3, 0.6), _mat("mascara_b", (250, 250, 252), 0.35, 0.5)
    m = sphere("mascara", tuple(c + Vector((0, 0.005, 0.01))), (HEAD_R + 0.03, HEAD_R + 0.025, HEAD_R + 0.045), ve, p.neck, seg=96, rings=64)
    ojos = [Vector((s * 0.128, -0.33, 0.05)) for s in (-1, 1)]
    boca = Vector((0, -0.33, -0.16))
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(m.data)
    esc = Vector(m.scale)
    fuera = []
    for v in bm.verts:
        q = Vector((v.co.x * esc.x, v.co.y * esc.y, v.co.z * esc.z))
        if q.y < 0 and (any(((q.x - o.x) / 0.108) ** 2 + ((q.z - o.z) / 0.122) ** 2 < 1 for o in ojos) or ((q.x - boca.x) / 0.15) ** 2 + ((q.z - boca.z) / 0.075) ** 2 < 1
                        or (abs(q.x) < 0.055 and -0.1 < q.z < 0.01)):
            fuera.append(v)
    bmesh.ops.delete(bm, geom=fuera, context="VERTS")
    bm.to_mesh(m.data)
    bm.free()
    ps = [m]

    def cinta(nombre, pts, r, mt):
        cu = bpy.data.curves.new(nombre, "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 4
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, (x, z) in enumerate(pts):
            y = -math.sqrt(max((HEAD_R + 0.032) ** 2 - x * x - z * z, 1e-4))
            sp.points[i].co = (x, y, z, 1)
        sp.use_cyclic_u = True
        cu.materials.append(mt)
        o = bpy.data.objects.new(nombre, cu)
        bpy.context.scene.collection.objects.link(o)
        o.parent = m
        o.scale = (1 / esc.x, 1 / esc.y, 1 / esc.z)
        ps.append(o)
    for i, o in enumerate(ojos):
        cinta(f"mascara_ojo{i}", [(o.x + 0.116 * math.cos(a) * (1 + 0.12 * (1 if i else -1) * math.cos(a)), o.z + 0.13 * math.sin(a)) for a in [2 * math.pi * k / 28 for k in range(28)]], 0.019, bl)
    cinta("mascara_boca", [(0.158 * math.cos(a), boca.z + 0.083 * math.sin(a)) for a in [2 * math.pi * k / 28 for k in range(28)]], 0.019, bl)
    ro = _mat("mascara_r", ROJO, 0.35, 0.5)
    for s in (-1, 1):                                     # llamas de la frente
        cinta(f"mascara_llama{s}", [(s * x, z) for x, z in ((0.02, 0.21), (0.1, 0.2), (0.19, 0.24), (0.12, 0.24), (0.15, 0.31), (0.08, 0.26), (0.05, 0.335), (0.03, 0.27))], 0.012, ro)
    p.root.scale = k0
    for f0, f1 in ([(1, f_fuera)] if f_fuera else []) + ([(f_puesta, None)] if f_puesta else []):
        for o in ps:
            visible(o, f0, f1)
        for o in pelo:
            for f, h in ([(f0, True)] + ([(f1, False)] if f1 else [])) + ([(1, False)] if f0 > 1 else []):
                o.hide_render = h
                o.keyframe_insert("hide_render", frame=f)
    return ps


def mascara_mano(p, lado, f0, f1=None):
    """La máscara vacía, colgando de la mano."""
    ve, bl = _mat("mascara_v", (0, 150, 92), 0.3, 0.6), _mat("mascara_b", (250, 250, 252), 0.35, 0.5)
    r = pivot("mascara_m", (0, 0, 0))
    ps = [sphere("mm_tela", (0, 0, -0.16), (0.16, 0.07, 0.2), ve, r, seg=24, rings=16)]
    for s in (-1, 1):
        ps.append(sphere(f"mm_ojo{s}", (0.062 * s, -0.055, -0.13), (0.045, 0.02, 0.055), bl, r, seg=16, rings=10))
        ps.append(sphere(f"mm_ojon{s}", (0.062 * s, -0.066, -0.13), (0.03, 0.016, 0.04), _mat("negro_m", (20, 20, 26), 0.6, 0.0), r, seg=16, rings=10))
    ps.append(sphere("mm_boca", (0, -0.05, -0.25), (0.06, 0.02, 0.03), bl, r, seg=16, rings=10))
    r.parent = p.el[lado]
    r.location = (0.03 if lado == "R" else -0.03, -0.04, -0.36)
    for o in ps:
        visible(o, f0, f1)
    return r


def pelota(claves, nombre="pelota"):
    b = balon((0, 0, 0), R_BAL)
    b.name = nombre
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.4, 0, f * 0.15))
    return b


def muro(yw, f_roto=None, texto="OCTAVOS", filas=9, cols=9):
    """Muro de ladrillo con letrero. En `f_roto` revienta hacia +y (la cámara)."""
    a, h = 0.52, 0.3
    rng = random.Random(12)
    for i in range(filas):
        for j in range(cols + i % 2):
            x = (j - (cols - 1 + i % 2) / 2) * a
            col = ((196, 92, 66), (182, 80, 58), (208, 106, 76))[rng.randrange(3)]
            o = cube(f"ladr{i}_{j}", (x, yw, h * (i + 0.5)), (a / 2 - 0.012, 0.13, h / 2 - 0.012), _mat(f"ladr_m{col[0]}", col, 0.85, 0.0), bevel=0.02)
            if f_roto:
                z0 = h * (i + 0.5)
                v = Vector((x * rng.uniform(1.0, 2.2) + rng.uniform(-0.8, 0.8), rng.uniform(1.5, 6.5), (z0 - 1.0) * 1.8 + rng.uniform(0.8, 3.6)))
                w = [rng.uniform(-9, 9) for _ in range(3)]
                key(o, 1, location=Vector((x, yw, z0)), rotation_euler=(0, 0, 0))
                for f in range(f_roto, f_roto + 44, 2):
                    t = (f - f_roto) / FPS
                    q = Vector((x, yw, z0)) + v * t + Vector((0, 0, -4.9 * t * t))
                    para = q.z < 0.12
                    q.z = max(q.z, 0.12)
                    key(o, f, location=q, rotation_euler=[k * min(t, 0.9 if para else 9) for k in w])
    bl = _mat("letrero", (252, 250, 244), 0.5, 0.2)
    paso = 0.4
    for k, l in enumerate(texto):
        x = -(k - (len(texto) - 1) / 2) * paso            # +x es la izquierda de la pantalla
        o = numero(f"letra{k}", l, (x, yw + 0.16, 2.33), 0.52, bl)
        if f_roto:
            v = Vector((x * 1.6, rng.uniform(3, 6), rng.uniform(1.5, 3.5)))
            r0 = o.rotation_euler.copy()
            key(o, 1, location=o.location.copy(), rotation_euler=r0)
            q0 = o.location.copy()
            for f in range(f_roto, f_roto + 40, 2):
                t = (f - f_roto) / FPS
                q = q0 + v * t + Vector((0, 0, -4.9 * t * t))
                key(o, f, location=Vector((q.x, q.y, max(q.z, 0.1))), rotation_euler=(r0.x + 4 * t, r0.y + 3 * t * (-1) ** k, r0.z))


def polvo(c, f0, n=16, r=0.5):
    """Nube de polvo que se abre."""
    m = _mat("polvo_m", (232, 214, 196), 1.0, 0.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
    from . import fondos, fx
    blando = fondos.activo() and fx.activos()
    if blando:                                            # polvo que se deshilacha, no bolas de cristal
        m = fx._mat("fx_polvo_muro", (236, 214, 192), 0.35, blando=True)
    rng = random.Random(6)
    for i in range(n):
        o = sphere(f"polvo{i}", (0, 0, -9), (0.01,) * 3, m, seg=20, rings=12)
        v = Vector((rng.uniform(-1.6, 1.6), rng.uniform(-0.9, 0.1), rng.uniform(-0.1, 1.0)))
        for df, u in ((0, 0.05), (3, 0.6), (8, 1.0), (14, 1.25), (20, 1.4)):
            s = r * rng.uniform(0.8, 1.1) * (u if u <= 1 else max(0.0, 3.4 - 2.4 * u)) + 1e-3
            key(o, f0 + df, location=Vector(c) + v * u, scale=(s * (1.3 if blando else 1.0),) * 3)
        if blando:
            for df, a in ((0, 0.75), (8, 0.5), (18, 0.0)):
                o.color = (1, 1, 1, a)
                o.keyframe_insert("color", frame=f0 + df)
        visible(o, f0)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Un enmascarado da toques; se lleva la mano a la cabeza, se quita la máscara y es Messi."""
    t = T["gancho"]
    fm = F(t["fuera"])
    p = messi_mex()
    mascara(p, f_fuera=fm)
    mascara_mano(p, "R", fm)
    p.place((0, Y, 0), math.pi, 1)
    p.expresion(1, "picaro")
    p.cabeza(1, 0.0, 0.0)
    p.pose(1, hips=(-0.1, -0.1), knees=(0.2, 0.2), shoulders=((0.1, 0.8), (0.1, -0.8)), elbows=(-1.6, -1.6), lean=0.05)
    p.pose(6, hips=(-0.1, -0.1), knees=(0.2, 0.2), shoulders=((0.1, 1.1), (0.1, -1.1)), elbows=(-1.9, -1.9), lean=0.0)
    p.pose(fm - 2, shoulders=((0.1, 0.5), (-1.5, -1.5)), elbows=(-0.4, -1.5), lean=0.12)
    p.cabeza(fm - 2, 0.0, 0.3)
    p.pose(fm + 5, shoulders=((0.1, 0.5), (-0.2, -2.35)), elbows=(-0.4, -0.2), lean=-0.05)
    p.cabeza(fm + 4, 0.0, -0.1)
    p.cabeza(fm + 9, 0.0, 0.0)
    p.expresion(fm + 1, "grito")
    p.expresion(fm + 14, "feliz")
    for i, f in enumerate(range(fm + 8, F(dur) + 8, 5)):
        p.place((0, Y, 0.24 if i % 2 == 0 else 0.0), math.pi, f)
        p.pose(f, shoulders=((-0.2, 2.2 if i % 2 else 1.8), (-0.2, -2.5 if i % 2 else -2.2)), elbows=(-0.3, -0.2))
    p.place((0, Y, 0), math.pi, fm + 5)
    campo(botes=[(t["fuera"], 99, 0.35)])
    confeti_desde((0, Y, 0), 2.0, 4.2, 60, fm, F(dur) + 24, 811)
    cm = _planos(sc, [(28, [(1, (0.2, -3.0, 1.5), (0.0, Y, 1.52)), (fm, (0.1, -2.9, 1.5), (0.0, Y, 1.52)), (F(dur), (-0.1, -2.5, 1.45), (0.0, Y, 1.5))])])
    temblor(cm, fm, 5, 0.03, 11)


def s_muro(sc, dur):
    """Corren y se estampan contra OCTAVOS, uno detrás de otro; el contador llega a 8."""
    t = T["muro"]
    yw = Y - 2.2
    ps = [compa("ma", "9", "pinchos"), compa("mb", "11", "raya", 1.76), compa("mc", "7", "rizos", 1.84, (170, 116, 80))]
    golpes = [8, F(t["octavos"]) - 4, F(t["ocho"]) - 3]
    for p, x, fg in zip(ps, (0.95, -0.95, 0.0), golpes):
        yf = yw + 0.42
        f0 = max(1, fg - 16)
        x0 = 2.7 if x >= 0 else -2.7                      # entran por los lados, en diagonal
        y0 = yf + (1.5 if x else 3.1)                     # el tercero, por delante del que ya está sentado
        if fg < 16:
            x0, y0 = x + (x0 - x) * fg / 16, yf + 1.5 * fg / 16
        p.correr(f0, fg - 1, (x0, y0, 0), (x, yf + 0.15, 0), math.atan2(x - x0, y0 - yf - 0.15), pasos_s=3.6)
        p.place((x, yf + 0.15, 0), 0.0, fg - 1)
        p.place((x, yf - 0.02, 0.25), 0.0, fg + 1)        # pegatina
        p.pose(fg + 1, hips=(0.1, 0.1), knees=(0.5, 0.5), shoulders=((-0.6, 2.3), (-0.6, -2.3)), elbows=(-0.2, -0.2), lean=-0.05)
        p.place((x, yf - 0.02, 0.22), 0.0, fg + 6)
        p.pose(fg + 7, hips=(-0.1, -0.1), knees=(0.4, 0.4), shoulders=((-0.6, 2.2), (-0.6, -2.2)), elbows=(-0.2, -0.2), lean=-0.05)
        p.place((x, yf + 0.25, -0.45), 0.35 * (1 if x >= 0 else -1), fg + 14)       # resbala y se queda sentado
        p.pose(fg + 14, hips=(-1.45, -1.45), knees=(0.9, 0.9), shoulders=((-0.2, 0.4), (-0.2, -0.4)), elbows=(-0.4, -0.4), lean=0.1)
        p.cabeza(fg - 2, 0.0, 0.0)
        p.cabeza(fg + 14, 0.0, 0.35)
        for i, f in enumerate(range(fg + 18, F(dur) + 8, 7)):
            p.cabeza(f, 0.2 if i % 2 else -0.2, 0.3)
    muro(yw)
    contador("nmex", [1, 2, 3, 4, 5, 6, 7, 8], golpes[0], golpes[2] + 2, (0, yw + 0.1, 3.3), 0.95)
    campo(brazos=0.3)
    cm = _planos(sc, [(28, [(1, (0.35, yw + 4.7, 1.7), (0.0, yw, 1.75)), (F(dur), (-0.1, yw + 4.3, 1.7), (0.0, yw, 1.8))])])
    for i, fg in enumerate(golpes):
        temblor(cm, fg, 6, 0.045, 21 + i)


def s_culpable(sc, dur):
    """Messi, de albiceleste, asoma por encima del muro, saluda y salen los años."""
    t = T["culpable"]
    fa = F(t["argentina"])
    yw = Y - 2.2
    top = 2.7
    muro(yw)
    m = messi()
    zc = top - 0.02                                       # de pie detrás, subido a algo
    m.place((0, yw - 0.45, zc - 2.1), math.pi, 1)
    m.place((0, yw - 0.45, zc - 2.1), math.pi, max(4, fa - 14))
    m.place((0, yw - 0.45, zc - 0.62), math.pi, fa - 6)
    m.place((0, yw - 0.45, zc - 0.75), math.pi, fa - 2)
    m.reposo(1)
    m.expresion(1, "picaro")
    m.cabeza(1, 0.0, 0.1)
    for i, f in enumerate(range(fa, F(dur) + 8, 5)):      # saluda
        m.pose(f, shoulders=((-0.9, 0.35), (-0.3, -2.5 if i % 2 else -2.05)), elbows=(-0.9, -0.3))
    m.expresion(fa + 2, "feliz")
    m.cabeza(fa + 2, 0.0, 0.25)
    m.cabeza(F(t["messi"]) + 6, 0.0, 0.15)
    m.expresion(F(t["messi"]) + 4, "picaro")
    for x, tx, f in ((0.95, "2006", F(t["dos"]) + 6), (-0.95, "2010", F(t["dos"]) + 13)):
        n = numero(f"n{tx}", tx, (x, yw + 0.2, 2.95), 0.38, oro_m())
        aparecer(n, f)
    ps = [compa("ma", "9", "pinchos"), compa("mb", "11", "raya", 1.76)]
    for p, s in zip(ps, (1, -1)):                         # los de abajo, sentados, miran hacia arriba
        p.place((0.85 * s, yw + 0.6, -0.45), 0.5 * s, 1)
        p.pose(1, hips=(-1.45, -1.45), knees=(0.9, 0.9), shoulders=((-0.2, 0.4), (-0.2, -0.4)), elbows=(-0.4, -0.4), lean=0.0)
        p.cabeza(1, 0.0, 0.2)
        p.cabeza(fa - 8, 0.0, 0.2)
        p.cabeza(fa, -0.3 * s, -0.5)
    campo(brazos=0.3)
    _planos(sc, [(28, [(1, (0.25, yw + 4.4, 1.9), (0.0, yw, 1.85)), (fa, (0.05, yw + 4.3, 2.2), (0.0, yw, 2.2)), (F(dur), (-0.05, yw + 4.1, 2.3), (0.0, yw, 2.4))])])


def taco(nombre="taco"):
    """Tortilla doblada con carne, lechuga y salsa. Origen en el centro; el lomo, abajo."""
    r = pivot(nombre, (0, 0, 0))
    ma, bo = _mat("maiz", (246, 200, 96), 0.7, 0.0), 0.26
    for s in (-1, 1):
        me = bpy.data.meshes.new(f"{nombre}_h{s}")
        n = 20
        v = [(0, 0, 0)] + [(bo * math.cos(math.pi * k / n), s * 0.075 * math.sin(math.pi * k / n), bo * 0.95 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        me.from_pydata(v, [], [(0, k + 1, k + 2) for k in range(n)])
        me.materials.append(ma)
        o = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(o)
        so = o.modifiers.new("g", "SOLIDIFY")
        so.thickness = 0.018
        o.parent = r
    rng = random.Random(8)
    for i in range(22):
        a = math.pi * rng.uniform(0.12, 0.88)
        q = (bo * 0.93 * math.cos(a), rng.uniform(-0.05, 0.05), bo * 0.93 * math.sin(a))
        col, nom = (((104, 60, 38), "carne_t"), ((110, 200, 80), "lechu_t"), ((226, 40, 30), "salsa_t"))[i % 3]
        sphere(f"{nombre}_r{i}", q, (0.05, 0.04, 0.035), _mat(nom, col, 0.4, 0.4), r, seg=12, rings=8)
    return r


def s_salsa(sc, dur):
    """Muerde el taco con salsa; se pone rojo y echa fuego por la boca."""
    t = T["salsa"]
    fs = F(t["salsa"])
    fb = F(t["verde"]) + 6                                # mordisco
    p = messi_mex()
    p.place((0, Y, 0), math.pi, 1)
    p.expresion(1, "feliz")
    p.cabeza(1, 0.0, 0.0)
    coge = dict(shoulders=((-0.75, -0.1), (-0.75, 0.1)), elbows=(-1.0, -1.0))
    boca = dict(shoulders=((-1.15, -0.15), (-1.15, 0.15)), elbows=(-1.25, -1.25))
    p.pose(1, **coge)
    p.pose(fb - 8, **coge)
    p.expresion(fb - 7, "grito")
    p.pose(fb - 1, **boca)
    p.cabeza(fb - 1, 0.0, 0.12)
    p.expresion(fb + 1, "feliz")
    p.pose(fb + 5, **coge)
    p.cabeza(fb + 6, 0.0, 0.0)
    for i, f in enumerate(range(fb + 6, fs - 6, 4)):      # mastica
        p.cabeza(f, 0.0, 0.08 if i % 2 else -0.02)
    p.expresion(fs - 9, "sorpresa")
    tc = taco()
    da, db = Vector((0, Y + 0.6, 1.15)), Vector((0, Y + 0.52, 1.52))
    for f, q in ((1, da), (fb - 8, da), (fb - 1, db), (fb + 1, db), (fb + 5, da), (fs - 4, da), (fs + 2, da + Vector((0.5, 0.2, 0.3))), (fs + 9, da + Vector((1.1, 0.3, -1.05)))):
        key(tc, f, location=q, rotation_euler=(0.35, 0.12 * math.sin(f), 0))
    for m in (p.m_skin, bpy.data.materials["messi_parpado_m"]):               # se pone rojo
        m["vinilo"] = True                                # si no, estilo.py enlaza el color y la animación no se ve
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.62
        b = b.inputs["Base Color"]
        c0 = tuple(b.default_value)
        for f, c in ((1, c0), (fb + 8, c0), (fs - 2, (*srgb(236, 72, 48), 1)), (F(dur) + 2, (*srgb(240, 50, 34), 1))):
            b.default_value = c
            b.keyframe_insert("default_value", frame=f)
    p.pose(fs - 3, hips=(-0.2, -0.2), knees=(0.4, 0.4), shoulders=((-0.3, 0.4), (-0.3, -0.4)), elbows=(-0.6, -0.6), lean=-0.12, pelvis_z=-0.03)
    p.cabeza(fs - 3, 0.0, -0.25)
    p.pose(fs + 3, shoulders=((0.5, 1.2), (0.5, -1.2)), elbows=(-0.3, -0.3), lean=0.2)
    p.cabeza(fs + 2, -0.95, 0.0)
    p.cabeza(F(dur), -0.55, -0.05)
    p.expresion(fs, "grito")
    colores = [mat("llama2", srgb(255, 236, 120), 0.6, emit=1.0), mat("llama1", srgb(255, 150, 30), 0.6, emit=1.0), mat("llama0", srgb(240, 60, 20), 0.6, emit=1.0)]
    rng = random.Random(4)
    vida = 9
    esc = 1.70 / 1.80
    for i in range(54):                                   # llamarada: sale de la boca y gira con la cabeza
        f0 = fs + 1 + i * (F(dur) + 4 - fs) / 54
        f0 = int(f0)
        u = (f0 - fs - 2) / max(1, F(dur) - fs - 2)
        yaw = -0.95 + 0.4 * min(1, max(0, u))
        d = Vector((-math.sin(yaw), math.cos(yaw), 0.0))  # de cara a la cámara: gira al revés que en reposo
        q0 = Vector((0, Y - 0.12, (HEAD_C.z - 0.14) * esc)) + d * 0.42
        o = sphere(f"llama{i}", (0, 0, 0), (0.001,) * 3, colores[0], seg=20, rings=14)
        o.data.materials.clear()
        o.data.materials.append(colores[i % 3])
        s = Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.1, 0.1), rng.uniform(-0.05, 0.2)))
        for k in range(0, vida + 1, 3):
            w = k / vida
            r = 0.05 + 0.17 * math.sin(math.pi * min(1, w * 0.95 + 0.05))
            r = r if 0 < k < vida else 0.001              # lenguas alargadas en la dirección del soplo: la raíz, en la boca
            key(o, f0 + k, location=q0 + d * 1.15 * w + s * w + Vector((0, 0, 0.12 * w)), scale=(r * 0.95, r * 0.95, r * 1.75),
                rotation_euler=(d + s * 0.8 + Vector((0, 0, 0.12))).to_track_quat("Z", "Y").to_euler())
        visible(o, f0)
    campo(botes=[(t["salsa"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.25, -3.2, 1.6), (0.0, Y, 1.5)), (fs - 4, (0.05, -3.4, 1.6), (0.0, Y, 1.55)), (F(dur), (0.0, -2.7, 1.5), (0.0, Y, 1.55))])])
    temblor(cm, fs, 10, 0.04, 41)


def s_adios(sc, dur):
    """El muro, de cara; revienta hacia la cámara y del polvo sale Messi con el balón y los suyos."""
    t = T["adios"]
    fr = F(t["adios"])
    yw = Y + 0.5
    muro(yw, f_roto=fr)
    p = messi_mex()
    p.expresion(1, "enfadado")
    p.correr(1, fr + 12, (0, Y - 3.2, 0), (0, Y - 0.1, 0), math.pi, pasos_s=3.4)
    p.place((0, Y - 0.1, 0), math.pi, fr + 12)
    p.reposo(fr + 14)
    p.pose(fr + 18, shoulders=((-0.2, 2.3), (-0.2, -2.3)), elbows=(-0.2, -0.2))
    p.expresion(fr + 10, "grito")
    p.pose(F(dur) + 3, shoulders=((-0.2, 2.45), (-0.2, -2.45)), elbows=(-0.1, -0.1))
    for q, s, d in ((compa("ma", "9", "pinchos"), 1, 3), (compa("mb", "11", "raya", 1.76), -1, 6)):
        q.expresion(1, "feliz")
        q.correr(1, fr + 15 + d, (1.0 * s, Y - 4.4, 0), (0.86 * s, Y - 0.75, 0), math.pi, pasos_s=3.2)
        for i, f in enumerate(range(fr + 17 + d, F(dur) + 8, 5)):
            q.place((0.86 * s, Y - 0.75, 0.26 if i % 2 == 0 else 0.0), math.pi, f)
            q.pose(f, shoulders=((-0.2, 2.3), (-0.2, -2.3)), elbows=(-0.2, -0.2))
    pelota([(1, (0.1, yw - 1.6, 0.6)), (fr - 5, (0.1, yw - 1.2, 0.8)), (fr, (0.05, yw, 1.2)), (fr + 6, (0.0, yw + 2.4, 1.6)), (fr + 9, (-0.2, yw + 4.4, 1.9))])
    polvo((0, yw - 0.1, 0.7), fr, r=0.34)
    campo(botes=[(t["adios"], 99, 0.4)])
    confeti_desde((0, Y, 0), 2.0, 4.4, 60, fr + 6, F(dur) + 24, 821)
    cm = _planos(sc, [(28, [(1, (0.1, -1.6, 1.4), (0.0, Y, 1.45)), (F(dur), (-0.05, -2.2, 1.4), (0.0, Y, 1.5))])])
    temblor(cm, fr, 12, 0.07, 51)


def s_cierre(sc, dur):
    """Copa en alto entre dos compañeros; la deja en el suelo, se pone la máscara y queda como en el gancho."""
    t = T["cierre"]
    fs = F(t["si"])
    fin = F(dur) - 9                                      # máscara puesta
    p = messi_mex()
    mascara(p, f_puesta=fin)
    mascara_mano(p, "R", 1, fin)
    p.place((0, Y, 0), math.pi, 1)
    p.expresion(1, "feliz")
    p.cabeza(1, 0.0, 0.0)
    for i, f in enumerate(range(1, fs - 2, 6)):
        p.pose(f, shoulders=((-0.1, 0.35), (-0.2, -2.5 if i % 2 else -2.2)), elbows=(-0.9, -0.2))
    p.expresion(fs, "picaro")
    p.pose(fs + 2, shoulders=((-0.1, 0.35), (-0.2, -1.4)), elbows=(-0.9, -1.2))
    p.pose(fin - 2, shoulders=((0.1, 0.5), (-1.5, -1.5)), elbows=(-0.4, -1.5), lean=0.12)
    p.cabeza(fin - 2, 0.0, 0.3)
    p.cabeza(fin + 4, 0.0, 0.0)
    p.pose(fin + 5, hips=(-0.1, -0.1), knees=(0.2, 0.2), shoulders=((0.1, 0.8), (0.1, -0.8)), elbows=(-1.6, -1.6), lean=0.05)
    p.pose(F(dur) + 3, hips=(-0.1, -0.1), knees=(0.2, 0.2), shoulders=((0.1, 0.8), (0.1, -0.8)), elbows=(-1.6, -1.6), lean=0.05)
    for q, s in ((compa("ma", "9", "pinchos"), 1), (compa("mb", "11", "raya", 1.76), -1)):
        de_pie(q, (0.86 * s, Y - 0.45, 0), math.pi)
        q.expresion(1, "feliz")
        q.cabeza(1, 0.2 * s, 0.05)
        for i, f in enumerate(range(1 if s > 0 else 3, fs, 5)):
            q.place((0.86 * s, Y - 0.45, 0.2 if i % 2 == 0 else 0.0), math.pi, f)
            q.pose(f, shoulders=((-0.2, 2.7 if s > 0 else 2.3), (-0.2, -2.3)), elbows=(-0.1, -0.2))
        q.place((0.86 * s, Y - 0.45, 0), math.pi, fs + 4)
        q.pose(fs + 6, shoulders=((-0.1, 2.75) if s > 0 else (0.05, 0.12), (0.05, -0.12)), elbows=(-0.1, -0.2))
        q.cabeza(fs + 4, 0.55 * s, 0.05)
        q.expresion(fin, "sorpresa")
        q.place((0.86 * s, Y - 0.45, 0), math.pi, fin - 1)
        q.place((2.6 * s, Y - 0.8, 0), math.pi, F(dur) + 2)      # se apartan: el gancho empieza solo
        if s > 0:                                         # la copa va en la mano del 9
            co = copa_mundo("copa", (0, 0, 0), 1.0)
            co.parent = q.el["L"]
            co.location, co.rotation_euler = (-0.03, -0.02, -0.3), (math.pi, 0, 0)
    campo(botes=[(t["campeon"], t["si"], 0.35)])
    confeti_desde((0, Y, 0), 2.0, 4.2, 50, 1, F(dur) + 24, 831)
    _planos(sc, [(28, [(1, (-0.05, -1.5, 1.5), (0.12, Y, 1.6)), (fs, (0.05, -1.9, 1.5), (0.06, Y, 1.55)), (F(dur), (0.2, -3.0, 1.5), (0.0, Y, 1.52))])])


ESCENAS = {"gancho": s_gancho, "muro": s_muro, "culpable": s_culpable, "salsa": s_salsa, "adios": s_adios, "cierre": s_cierre}
TOMAS = {"culpable": [],                                                  # de espaldas: un primer plano sería una nuca
         "cierre": [(0.8, 1.55, "corto", "messi"), (1.55, 9.0, "base")]}   # se pone la máscara: de frente y entero
ROTULOS = {
    "gancho": [("¿QUIÉN ES?", "blanco", 0.1, T["gancho"]["fuera"] - 0.02), ("¿MEXICANO?", "amarillo", T["gancho"]["mexicano"], None)],
    "muro": [("8 MUNDIALES", "rojo", T["muro"]["ocho"], None)],
    "culpable": [("¡FUE MESSI!", "amarillo", T["culpable"]["argentina"], None)],
    "salsa": [("¡PICA!", "rojo", T["salsa"]["salsa"], None)],
    "adios": [("¡ADIÓS, MURO!", "amarillo", T["adios"]["muro"], None)],
    "cierre": [("¿CAMPEÓN?", "amarillo", T["cierre"]["campeon"], T["cierre"]["si"] - 0.05), ("¿SÍ O NO?", "blanco", T["cierre"]["si"], None)],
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
