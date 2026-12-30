"""152 «Messi contra Cristiano: cuatro pruebas»: el mismo guion y la misma voz, pero cada prueba se ve jugada.

Escenas: gancho (chocan las frentes y caen las cuatro pruebas), cabeza (cabezazo entre dos defensas; Messi casi no llega), lejos (rosca de
Messi, disparo de Cristiano que mete al portero en la red), mala (bota izquierda de oro), falta (por encima de la barrera) y cierre (la corona
no sabe en qué cabeza quedarse).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_pruebas SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_pruebas --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/152 (plantilla vieja: video_up152.py). Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

T = {
    "gancho": dict(cuatro=1.95, quien=3.13),
    "cabeza": dict(cris=1.63, messi=3.03, gana=4.31),
    "lejos": dict(messi=1.77, cris=3.27, empate=4.49),
    "mala": dict(gana=1.39, cifra=2.29),
    "falta": dict(gana=0.95, dos=2.49),
    "cierre": dict(yo_a=1.55, yo_b=2.17),
}

if bpy is not None:
    from . import video_cr7portero as vp
    from .core import key, mat, srgb
    from .escenario import balon
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import aire, portero
    from .video_barca import visible
    from .video_iberia import _mat, corona, de_pie, numero, oro_m, yo
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, chute, chute_d
    from .video_porteros import estirada
    from .video_robots import cr7, messi
    from .video_temblor import guardia, jarras

OUT = "/tmp"
Y = -6.0
YG = -11.0                                # línea de gol en los disparos
R_BAL = 0.17
IZQ, DER = math.pi / 2, 3 * math.pi / 2   # mirando a +x (izquierda en pantalla) y a −x


def _set_out(o):
    global OUT
    OUT = o
    vp._set_out(o)


# ------------------------------------------------------------------ piezas
def campo(**kw):
    vp.campo(**kw)


def oro_vivo():
    """Oro con algo de luz propia: las cifras se leen también a contraluz y de noche."""
    m = _mat("oro_vivo", (255, 204, 58), 0.3, 0.6)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1.0, 0.62, 0.05, 1), 0.55
    return m


def bez(p, s):
    a, b, c, d = (Vector(q) for q in p)
    v = 1 - s
    return a * v ** 3 + b * 3 * v * v * s + c * 3 * v * s * s + d * s ** 3


def disparo(nombre, pts, f0, f1, espera=1, hasta=None, zig=0.0, red=True, estela=26):
    """Balón que sale en f0 y llega en f1 por la curva, con estela de oro; zig: culebreo; hasta: último fotograma en que se ve."""
    b = balon((0, 0, 0), R_BAL)
    b.name = nombre
    key(b, 1, location=Vector(pts[0]))
    key(b, f0, location=Vector(pts[0]), rotation_euler=(0, 0, 0))
    for f in range(f0 + 1, f1 + 1):
        s = (f - f0) / (f1 - f0)
        q = bez(pts, s) + Vector((zig * math.sin(3 * math.pi * s) * (1 - 0.3 * s), 0, 0.5 * zig * math.sin(4 * math.pi * s)))
        key(b, f, location=q, rotation_euler=(-s * 24, s * 5, s * 10))
    if red:
        d = Vector(pts[3])
        key(b, f1 + 3, location=Vector((d.x * 0.93, YG - 1.15, d.z * 0.92)), rotation_euler=(-27, 5, 11))
        key(b, f1 + 13, location=Vector((d.x * 0.9, YG - 1.0, R_BAL)), rotation_euler=(-30, 5, 11))
        r = bpy.data.objects.get("red_fondo")
        if r is not None:
            for df, y, z in ((1, 0, 0), (4, -0.40, 0.04), (8, 0.10, 0), (13, 0, 0)):
                key(r, f1 + df, location=Vector((0, y, z)))
    if espera > 1 or hasta:
        visible(b, espera, hasta)
    om = oro_m()
    for i in range(estela):
        s = i / estela
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028 + 0.034 * s, location=bez(pts, s) + Vector((zig * math.sin(3 * math.pi * s) * (1 - 0.3 * s), 0, 0.5 * zig * math.sin(4 * math.pi * s))),
                                             segments=12, ring_count=8)
        o = bpy.context.active_object
        o.name = f"{nombre}_estela{i}"
        o.data.materials.append(om)
        o.visible_shadow = False
        visible(o, f0 + 1 + round((f1 - f0) * s), min(hasta or 9999, f1 + 16))
    return b


def hacia_gol(p, fk, x, y, dcha=False):
    """Carrera corta desde la cámara y golpeo en fk al balón que está en (x, y)."""
    sx = 0.16 if dcha else -0.16                                            # la bota que golpea queda justo detrás del balón
    fin = (x + sx, y + 0.52, 0)
    f0 = max(1, fk - 15)
    if fk - 4 > f0 + 2:
        p.correr(f0, fk - 4, (x + 2.2 * sx, y + 2.1, 0), fin, 0.0, pasos_s=3.0, amp=0.8)
    (chute_d if dcha else chute)(p, fk - 3, fin, 0.0)
    p.reposo(fk + 13)
    return fin


def abajo(p, f0, f1=None):
    """Fuera de escena (bajo el césped) hasta f0 o desde f1."""
    q = Vector(p.root.location)
    if f0 > 1:
        for f in (1, f0 - 1):
            key(p.root, f, location=Vector((q.x, q.y, -12)))
    if f1:
        key(p.root, f1, location=Vector((q.x, q.y, -12)))


def marcador(f, va, vb, y, x=0.80, z=2.72, alto=0.62):
    """El tanteo, cada número sobre su cabeza."""
    for nm, s, v, c in (("tanteo_a", 1, va, (120, 196, 250)), ("tanteo_b", -1, vb, (255, 70, 80))):
        n = numero(f"{nm}{f}", v, (x * s, y, z), alto, _mat(f"{nm}_m", c, 0.3, 0.6))
        aparecer(n, f + (0 if s > 0 else 3))
        visible(n, f - 1)


def duelo(a, b, f, y, x=0.62):
    """Los dos de cara, uno al lado del otro."""
    for p, s in ((a, 1), (b, -1)):
        p.place((x * s, y, 0), math.pi - 0.12 * s, f)
        p.reposo(f)
        p.cabeza(f, 0.0, 0.0)


def _pedestal(n, xy, h, r=0.23):
    """Columna blanca con remates de oro y cojín rojo. Devuelve la raíz (en el suelo)."""
    raiz = bpy.data.objects.new(n, None)
    bpy.context.collection.objects.link(raiz)
    raiz.location = (xy[0], xy[1], 0)
    bl, om, ro = _mat("marmol_p", (240, 238, 246), 0.35, 0.2), oro_m(), _mat("cojin_p", (196, 24, 44), 0.8, 0.0)
    for k, (rr, zz, hh, m) in enumerate(((r * 1.25, 0.05, 0.10, bl), (r * 0.82, h / 2, h - 0.12, bl), (r * 0.98, 0.13, 0.05, om), (r * 0.98, h - 0.11, 0.05, om), (r * 1.2, h - 0.04, 0.08, bl))):
        bpy.ops.mesh.primitive_cylinder_add(radius=rr, depth=hh, location=(0, 0, zz), vertices=40)
        o = bpy.context.active_object
        o.name = f"{n}_{k}"
        o.data.materials.append(m)
        o.parent = raiz
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, h + 0.04), segments=32, ring_count=16)
    o = bpy.context.active_object
    o.name = f"{n}_cojin"
    o.scale = (r * 1.08, r * 1.08, 0.085)
    o.data.materials.append(ro)
    o.parent = raiz
    return raiz


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Fotograma 0: corren el uno contra el otro; chocan las frentes, caen las cuatro pruebas y sube la corona que se juegan."""
    t = T["gancho"]
    fc, f4, fq = F(0.50), F(t["cuatro"]), F(t["quien"])
    a, b = messi(), cr7()
    for p, s, yaw in ((a, 1, DER), (b, -1, IZQ)):
        p.expresion(1, "enfadado")
        p.correr(1, fc - 1, (1.46 * s, Y - 0.1, 0), (0.78 * s, Y, 0), yaw - 0.52 * s, pasos_s=3.8)
        for i, f in enumerate(range(fc, f4 - 3, 4)):                       # frente contra frente, empujan
            e = 0.035 * (1 if i % 2 else -1)
            p.place((0.715 * s + e, Y, 0), yaw - 0.52 * s, f)
            p.pose(f, hips=(-0.55, 0.45), knees=(0.55, 0.35), shoulders=((0.75, 0.4), (0.75, -0.4)), elbows=(-0.5, -0.5), lean=0.17, pelvis_z=-0.05)
        p.cabeza(fc, 0.0, 0.0)
        p.place((0.70 * s, Y, 0), math.pi - 0.1 * s, f4 + 2)
        p.reposo(f4 + 2)
        p.cabeza(f4 + 3, 0.0, -0.45)                                        # miran las pruebas
        p.expresion(f4 + 1, "sorpresa")
        # sube la corona del ganador: se lanzan los dos a la vez y se dan un cabezazo
        x0, yw = 0.70 * s, math.pi - 0.1 * s
        p.cabeza(fq - 4, 0.0, -0.35)
        p.cabeza(fq + 2, 0.62 * s, 0.12)
        p.expresion(fq + 2, "feliz")
        p.place((x0, Y, 0), yw, fq + 5)
        p.place((0.79 * s, Y, 0), yw, fq + 9)                               # coge impulso
        p.pose(fq + 9, hips=(-0.2, -0.2), knees=(0.4, 0.4), shoulders=((0.5, 0.4), (0.5, -0.4)), elbows=(-0.6, -0.6), pelvis_z=-0.05)
        p.place((0.665 * s, Y + 0.02, 0.05), yw + 0.35 * s, fq + 13)
        p.pose(fq + 13, hips=(0.1, 0.1), knees=(0.2, 0.2), shoulders=((0.3, 0.3), (-0.7, -1.0)) if s > 0 else ((-0.7, 1.0), (0.3, -0.3)), elbows=(-0.15, -0.15))
        p.expresion(fq + 13, "dolor")
        p.place((0.84 * s, Y - 0.05, 0.07), yw - 0.1 * s, fq + 17)
        p.place((0.80 * s, Y - 0.05, 0), yw, fq + 21)
        p.pose(fq + 17, hips=(0.2, 0.2), knees=(0.3, 0.3), shoulders=((-1.9, 0.5), (-1.9, -0.5)), elbows=(-1.6, -1.6), lean=-0.16)
        p.cabeza(fq + 17, 0.1 * s, -0.25)
        p.cabeza(fq + 21, 0.35 * s, -0.40)                                  # miran la corona, que ha salido volando
        p.expresion(fq + 21, "sorpresa")
        p.cabeza(fq + 29, 0.55 * s, 0.0)
        jarras(p, fq + 30)
        p.expresion(fq + 29, "enfadado")
        p.cabeza(F(dur), 0.68 * s, 0.0)
    for k in range(4):
        n = numero(f"prueba{k}", str(k + 1), (1.02 - 0.68 * k, Y + 0.1, 3.08), 0.70, oro_vivo())
        fk = f4 + 3 * k
        for f, z in ((1, 7.5), (fk - 3, 7.5), (fk + 2, 2.96), (fk + 5, 3.25), (fk + 8, 3.08)):
            key(n, f, location=Vector((1.02 - 0.68 * k, Y + 0.1, z)))
    hp = 1.12                                                               # el pedestal, con su cojín y su corona
    pd = _pedestal("pedestal", (0, Y + 0.08), hp)
    for f, z in ((1, -2.2), (fq - 5, -2.2), (fq + 2, 0.07), (fq + 5, -0.02), (fq + 7, 0.0)):
        key(pd, f, location=Vector((0, Y + 0.08, z)))
    k = corona("corona_g", (0, Y + 0.08, 0), 1.05)
    zc = hp + 0.13
    for f, z, g in ((1, zc - 2.2, 0.0), (fq - 5, zc - 2.2, 0.0), (fq + 2, zc + 0.12, 0.9), (fq + 5, zc, 1.3), (fq + 12, zc, 2.1), (fq + 16, zc + 0.75, 5.0),
                    (fq + 20, zc + 1.0, 8.0), (fq + 24, zc + 0.72, 10.5), (fq + 28, zc, 12.6), (fq + 31, zc + 0.09, 13.2), (fq + 34, zc, 13.6), (F(dur) + 4, zc, 14.4)):
        key(k, f, location=Vector((0, Y + 0.08, z)), rotation_euler=(0.16 * math.sin(g) if fq + 12 < f < fq + 28 else 0.0, 0, g))
    b_ = balon((0, 0, 0), R_BAL)
    b_.name = "pelota"
    for f, y, z in ((1, 0.5, R_BAL), (fc, 0.5, R_BAL), (fc + 5, 0.55, 0.75), (fc + 10, 0.6, R_BAL), (fc + 13, 0.6, 0.34), (fc + 16, 0.6, R_BAL)):
        key(b_, f, location=Vector((0, Y + y, z)))
    campo(botes=[(t["quien"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.35, -2.0, 1.15), (0.0, Y, 1.35)), (f4 - 1, (0.1, -2.7, 1.3), (0.0, Y, 1.45))]),
                      (28, [(f4, (-0.1, -1.75, 1.25), (0.0, Y, 1.88)), (F(dur), (0.0, -2.05, 1.3), (0.0, Y, 1.82))])])
    temblor(cm, fc, 8, 0.06, 11)
    for k in range(4):
        temblor(cm, f4 + 3 * k + 2, 3, 0.02, 12 + k)
    temblor(cm, fq - 3, 6, 0.03, 17)
    temblor(cm, fq + 13, 6, 0.06, 18)


def s_cabeza(sc, dur):
    """Cristiano sube entre dos defensas y remata; a Messi le llega el balón a la coronilla; uno a cero."""
    t = T["cabeza"]
    fr, fm, fg = F(t["cris"]), F(t["messi"]) - 3, F(t["gana"])
    y = -6.4
    c, m = cr7(), messi()
    d1, d2 = vp.rival("def1", "3", (60, 42, 28)), vp.rival("def2", "5", (150, 100, 50))
    fs = fr - 10
    c.expresion(1, "enfadado")
    c.correr(1, fs - 5, (0.2, y - 2.6, 0), (0.0, y - 0.1, 0), math.pi, pasos_s=3.4)
    c.pose(fs - 1, hips=(-0.75, -0.75), knees=(1.35, 1.35), shoulders=((0.9, 0.35), (0.9, -0.35)), elbows=(-0.4, -0.4), lean=0.35, pelvis_z=-0.2)
    c.place((0, y, 0), math.pi, fs)
    for f, z in ((fs + 4, 0.78), (fs + 8, 1.18), (fr + 1, 1.28), (fr + 9, 1.24), (fr + 16, 1.05), (fr + 22, 0.0)):      # se queda colgado
        c.place((0, y, z), math.pi, f)
    aire(c, fs + 5, 1.2)
    c.cabeza(fr - 5, 0.0, -0.5)
    c.cabeza(fr, 0.0, 0.32)
    c.cabeza(fr + 7, 0.0, 0.0)
    c.expresion(fr - 1, "grito")
    c.pose(fr + 1, hips=(0.4, 0.3), knees=(1.0, 0.8), shoulders=((0.3, 1.1), (0.3, -1.1)), elbows=(-0.5, -0.5), lean=0.16)
    aire(c, fr + 12, 1.25)
    c.reposo(fr + 23)
    for q, s, d in ((d1, 1, 0), (d2, -1, 2)):
        x = 0.95 * s
        q.place((x, y - 0.15, 0), math.pi - 0.3 * s, 1)
        q.reposo(1)
        q.expresion(1, "enfadado")
        q.cabeza(1, -0.2 * s, -0.25)
        q.place((x, y - 0.15, 0), math.pi - 0.3 * s, fs + 1 + d)
        q.place((x, y - 0.15, 0.32), math.pi - 0.3 * s, fs + 7 + d)
        q.pose(fs + 7 + d, hips=(0.3, 0.2), knees=(0.8, 0.8), shoulders=((-0.3, 1.2), (-0.3, -1.2)), elbows=(-0.4, -0.4))
        q.place((x, y - 0.15, 0), math.pi - 0.3 * s, fs + 13 + d)
        q.reposo(fs + 14 + d)
        q.expresion(fr + 1, "sorpresa")
        q.cabeza(fr, 0.45 * s, -0.6)                                        # lo miran desde abajo
        q.cabeza(fr + 16, 0.4 * s, -0.4)
        q.place((x, y - 0.15, 0), math.pi - 0.3 * s, fm - 1)
        key(q.root, fm, location=Vector((x, y, -12)))
    # el balón: centro, cabezazo hacia la cámara; luego, el de Messi
    b = balon((0, 0, 0), R_BAL)
    b.name = "pelota"
    for f, q in ((1, (3.8, y - 0.8, 1.4)), (round(fr * 0.5), (2.2, y - 0.2, 4.1)), (fr, (0.0, y + 0.42, 3.42)), (fr + 4, (-0.45, y + 2.2, 2.6)), (fr + 8, (-1.4, y + 5.2, 1.2))):
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.4, 0, f * 0.15))
    visible(b, 1, fr + 9)
    n = numero("mas150", "+150", (0.0, y - 0.55, 4.62), 0.86, oro_vivo())
    aparecer(n, fr + 2)
    visible(n, fr + 1, fm)
    # Messi: salta lo que puede y el balón le bota en la coronilla
    fh = fm + 13
    m.place((0.0, y, -12), math.pi, 1)
    m.place((0.0, y, -12), math.pi, fm - 1)
    m.place((0.0, y, 0), math.pi, fm)
    m.reposo(fm)
    m.expresion(1, "enfadado")
    m.cabeza(fm, 0.0, -0.55)
    m.pose(fh - 7, hips=(-0.6, -0.6), knees=(1.1, 1.1), shoulders=((0.8, 0.35), (0.8, -0.35)), elbows=(-0.4, -0.4), lean=0.2, pelvis_z=-0.15)
    m.place((0.0, y, 0), math.pi, fh - 5)
    m.place((0.0, y, 0.30), math.pi, fh)
    m.pose(fh, hips=(0.1, 0.0), knees=(0.7, 0.6), shoulders=((-0.2, 1.3), (-0.2, -1.3)), elbows=(-0.4, -0.4))
    m.place((0.0, y, 0), math.pi, fh + 5)
    m.pose(fh + 6, hips=(-0.35, -0.35), knees=(0.7, 0.7), shoulders=((0.2, 0.5), (0.2, -0.5)), elbows=(-0.3, -0.3), lean=0.1, pelvis_z=-0.07)
    m.cabeza(fh, 0.0, -0.2)
    m.cabeza(fh + 3, 0.0, 0.35)
    m.expresion(fh, "dolor")
    m.pose(fh + 14, shoulders=((-2.5, 0.35), (0.1, -0.15)), elbows=(-1.0, -0.2))              # se rasca la coronilla
    m.cabeza(fh + 12, 0.15, 0.1)
    m.expresion(fh + 12, "picaro")
    b2 = balon((0, 0, 0), R_BAL)
    b2.name = "pelota2"
    for f, q in ((1, (1.6, y, 4.6)), (fm, (1.6, y + 0.1, 4.6)), (fh, (0.0, y + 0.1, 2.66)), (fh + 8, (-0.35, y + 0.3, 3.5)), (fh + 17, (-1.15, y + 0.5, R_BAL)),
                 (fh + 21, (-1.35, y + 0.55, 0.5)), (fh + 26, (-1.55, y + 0.6, R_BAL))):
        key(b2, f, location=Vector(q), rotation_euler=(-f * 0.4, 0, f * 0.15))
    visible(b2, fm, fg)
    n = numero("m30", "30", (0.98, y - 0.3, 2.35), 0.80, _mat("celeste_n", (120, 196, 250), 0.3, 0.6))
    aparecer(n, fh + 3)
    visible(n, fh + 2, fg)
    # uno a cero
    m.place((0.0, y, 0), math.pi, fg - 1)
    duelo(m, c, fg, y, 0.72)
    key(c.root, fm - 1, location=Vector((0, y, 0)))
    key(c.root, fm, location=Vector((0, y, -12)))
    key(c.root, fg - 1, location=Vector((-0.72, y, -12)))
    c.expresion(fg, "feliz")
    m.expresion(fg, "enfadado")
    m.cabeza(fg + 6, 0.6, -0.05)
    jarras(m, fg + 5)
    for i, f in enumerate(range(fg + 3, F(dur) + 8, 5)):
        c.place((-0.72, y, 0.30 if i % 2 else 0.0), math.pi + 0.12, f)
        c.pose(f, shoulders=((-0.2, 2.4), (-0.2, -2.4)), elbows=(-0.2, -0.2), knees=(0.4, 0.4) if i % 2 else (0.1, 0.1))
    marcador(fg, "0", "1", y - 0.25, 0.78, 3.42, 0.78)
    campo(botes=[(t["cris"], t["messi"] - 0.1, 0.35), (t["gana"], 99, 0.35)])
    confeti_desde((-0.6, y + 0.4, 0), 1.6, 4.2, 40, fg, F(dur) + 24, 1521)
    cm = _planos(sc, [(28, [(1, (0.45, -2.0, 1.05), (0.0, y, 1.55)), (fr - 6, (0.3, -2.3, 1.0), (0.0, y, 1.95))]),
                      (38, [(fr - 5, (1.55, -2.7, 2.15), (0.05, y + 0.15, 2.85)), (fr + 6, (1.25, -2.6, 2.2), (0.0, y + 0.2, 2.95))]),   # el golpe, de cerca
                      (26, [(fr + 7, (-0.45, -1.5, 0.85), (0.0, y, 2.45)), (fm - 1, (-0.2, -1.2, 0.95), (0.0, y, 2.55))]),
                      (28, [(fm, (0.2, -2.3, 1.45), (0.1, y, 1.75)), (fg - 1, (0.1, -2.6, 1.45), (0.0, y, 1.7))]),
                      (28, [(fg, (0.0, -1.9, 1.35), (0.0, y, 1.75)), (F(dur), (0.0, -2.2, 1.4), (0.0, y, 1.75))])])
    temblor(cm, fr, 7, 0.05, 21)
    temblor(cm, fh, 4, 0.02, 22)


def s_lejos(sc, dur):
    """Rosca de Messi a la escuadra; Cristiano la revienta y mete al portero en la red con el balón; empate a uno."""
    t = T["lejos"]
    f1, f2, fe = F(t["messi"]) - 10, F(t["cris"]) - 7, F(t["empate"])
    corte = F(t["cris"]) - 20
    yb = -4.7
    vp.porteria(YG)
    m, c = messi(), cr7()
    g = portero((0.0, YG + 0.4, 0), math.pi)
    guardia(g, 1)
    m.expresion(1, "enfadado")
    x1 = 0.15
    hacia_gol(m, f1, x1, yb)
    fin1 = f1 + 11
    disparo("pelota", ((x1, yb, R_BAL), (2.35, -6.7, 2.2), (2.75, -9.3, 4.1), (1.72, YG, 2.62)), f1, fin1, hasta=corte - 1)
    for f, x, z, ry in ((f1 + 3, 0.0, 0.0, 0.0), (f1 + 9, 0.55, 0.55, -0.8), (fin1 + 1, 0.95, 0.62, -1.15), (fin1 + 8, 1.15, 0.34, -1.52)):          # tarde
        key(g.root, f, location=Vector((x, YG + 0.4, z)), rotation_euler=(0, ry, math.pi))
    g.pose(f1 + 9, hips=(0.1, -0.2), knees=(0.2, 0.5), shoulders=((0, 2.8), (0, -2.8)), elbows=(0, 0))
    g.expresion(f1 + 6, "sorpresa")
    m.expresion(fin1, "grito")
    m.pose(fin1 + 5, shoulders=((-0.2, 2.4), (-0.2, -2.4)), elbows=(-0.15, -0.15))
    n = numero("m100", "100", (0.45, YG - 0.2, 4.55), 1.9, oro_vivo())
    aparecer(n, F(t["messi"]))
    visible(n, F(t["messi"]) - 1, corte)
    m.place((x1 - 0.16, yb + 0.52, 0), 0.0, corte - 1)
    key(m.root, corte, location=Vector((x1 - 0.16, yb + 0.52, -12)))
    # Cristiano
    x2 = -0.1
    c.expresion(1, "enfadado")
    c.place((x2 + 0.35, yb + 2.1, -12), 0.0, 1)
    c.place((x2 + 0.35, yb + 2.1, -12), 0.0, corte - 1)
    hacia_gol(c, f2, x2, yb, dcha=True)
    key(c.root, corte, location=Vector((x2 + 0.35, yb + 2.1, 0)))
    g.place((0.0, YG + 0.4, 0), math.pi, corte)
    guardia(g, corte)
    g.expresion(corte, "enfadado")
    fin2 = f2 + 6
    b2 = disparo("pelota2", ((x2, yb, R_BAL), (x2 - 0.3, -6.8, 1.0), (0.3, -8.8, 1.7), (0.0, YG + 0.75, 1.15)), f2, fin2, espera=corte, hasta=fe - 1, zig=0.22, red=False, estela=20)
    guardia(g, f2 + 2)
    g.place((0.0, YG + 0.4, 0), math.pi, fin2)
    g.pose(fin2 + 1, hips=(-0.9, -0.9), knees=(0.4, 0.4), shoulders=((-1.3, -0.15), (-1.3, 0.15)), elbows=(-0.5, -0.5), lean=0.35)       # la abraza y sale disparado
    g.expresion(fin2, "grito")
    for df, y, z in ((3, YG - 0.45, 0.35), (5, YG - 0.85, 0.42), (9, YG - 0.75, -0.30), (12, YG - 0.75, -0.42)):
        g.place((0.0, y, z), math.pi, fin2 + df)
        key(b2, fin2 + df, location=Vector((0.0, y + 0.42, z + 1.10)))
    g.pose(fin2 + 12, hips=(-1.45, -1.5), knees=(0.2, 0.3), shoulders=((-1.1, 0.0), (-1.1, 0.0)), elbows=(-0.7, -0.7), lean=0.05)
    r = bpy.data.objects.get("red_fondo")
    if r is not None:
        for df, y, z in ((3, 0, 0), (6, -0.7, 0.06), (11, -0.35, 0.02), (16, -0.42, 0.02)):
            key(r, fin2 + df, location=Vector((0, y, z)))
    c.expresion(fin2 + 2, "grito")
    c.pose(fin2 + 9, shoulders=((0.3, 0.8), (0.3, -0.8)), elbows=(-0.05, -0.05), lean=-0.06)
    n = numero("c70", "70", (-0.35, YG - 0.2, 4.15), 1.9, oro_vivo())
    aparecer(n, F(t["cris"]) + 1)
    visible(n, F(t["cris"]), fe)
    # empate: chocan esos cinco
    ye = yb + 0.3
    c.place((x2 + 0.16, yb + 0.52, 0), 0.0, fe - 1)
    key(m.root, fe - 1, location=Vector((0.72, ye, -12)))
    duelo(m, c, fe, ye, 0.74)
    fch = fe + 8
    for p, s, i in ((m, 1, 1), (c, -1, 0)):
        p.expresion(fe, "picaro")
        p.cabeza(fe + 4, 0.5 * s, 0.0)
        sh, el = [(0.1, 0.2), (0.1, -0.2)], [-0.2, -0.2]
        sh[i], el[i] = (-1.2, -0.9 if i == 0 else 0.9), -0.4
        p.pose(fch, shoulders=tuple(sh), elbows=tuple(el))
        p.expresion(fch, "feliz")
        p.reposo(fch + 8)
    marcador(fe, "1", "1", ye - 0.25, 0.80, 2.95, 0.72)
    campo(botes=[(t["messi"] - 0.3, t["cris"] - 0.8, 0.35), (t["cris"], 99, 0.35)])
    cm = _planos(sc, [(26, [(1, (2.75, -0.9, 2.2), (-1.15, -9.0, 1.3)), (f1, (2.65, -1.0, 2.2), (-1.1, -9.4, 1.45)), (corte - 1, (2.1, -2.8, 2.1), (0.15, -10.6, 1.95))]),
                      (26, [(corte, (-2.75, -0.9, 1.9), (1.15, -9.0, 1.2)), (f2 + 1, (-2.6, -1.2, 1.9), (1.1, -9.4, 1.35)), (fe - 1, (-1.9, -3.6, 1.8), (0.05, -10.8, 1.75))]),
                      (28, [(fe, (0.0, 0.15, 1.35), (0.0, ye, 1.75)), (F(dur), (0.0, -0.15, 1.4), (0.0, ye, 1.75))])])
    temblor(cm, f1, 4, 0.03, 31)
    temblor(cm, f2, 6, 0.06, 32)
    temblor(cm, fin2 + 5, 7, 0.06, 33)


def s_mala(sc, dur):
    """La bota izquierda de Cristiano brilla como el oro; la pega con esa y el larguero ni la ve pasar: +150."""
    t = T["mala"]
    fg, f150 = F(t["gana"]), F(t["cifra"])
    yb = -4.7
    vp.porteria(YG)
    c = cr7()
    g = portero((0.3, YG + 0.4, 0), math.pi)
    guardia(g, 1)
    # la izquierda del muñeco es la que el código llama «R»
    oro = _mat("bota_oro", (255, 196, 50), 0.15, 0.9)
    b0 = oro.node_tree.nodes["Principled BSDF"]
    b0.inputs["Emission Color"].default_value, b0.inputs["Emission Strength"].default_value = (1.0, 0.62, 0.08, 1), 0.5
    bo = next(o for o in bpy.data.objects if o.name.startswith("cr7_botaR"))
    bo.data.materials.clear()
    bo.data.materials.append(oro)
    x, fk = 0.0, fg - 2
    f_pie = F(0.62)
    # presume de bota: la levanta y la gira
    base = (x - 0.05, yb + 1.05, 0)
    c.place(base, math.pi - 0.25, 1)
    c.expresion(1, "picaro")
    for i, f in enumerate(range(1, f_pie, 5)):
        c.pose(f, hips=(0.05, -1.15 - 0.12 * (i % 2)), knees=(0.1, 0.55 + 0.35 * (i % 2)), shoulders=((0.1, 0.9), (0.1, -0.9)), elbows=(-0.3, -0.3), lean=-0.06)
        c.cabeza(f, 0.0, 0.35)
    c.pose(f_pie, shoulders=((0.1, 0.2), (0.1, -0.2)), elbows=(-0.3, -0.3))
    c.cabeza(f_pie + 1, 0.0, 0.0)
    c.expresion(f_pie + 1, "enfadado")
    c.place((x - 0.35, yb + 1.7, 0), 0.0, f_pie + 1)
    c.correr(f_pie + 2, fk - 4, (x - 0.35, yb + 1.7, 0), (x - 0.16, yb + 0.52, 0), 0.0, pasos_s=3.2, amp=0.8)
    chute(c, fk - 3, (x - 0.16, yb + 0.52, 0), 0.0)
    fin = fk + 7
    disparo("pelota", ((x, yb, R_BAL), (0.5, -6.6, 1.6), (1.5, -9.0, 2.7), (1.78, YG, 2.55)), fk, fin, zig=0.0)
    g.expresion(fk + 2, "sorpresa")
    f_a, f_b = estirada(g, fk + 2, 0.3, 1, alto=0.6, lejos=0.75, y=YG + 0.4, t=8 / FPS)
    c.reposo(fk + 12)
    # y lo celebra mirando a cámara
    yc = yb + 0.52
    fs = f150 - 2
    c.expresion(fin, "grito")
    c.place((x - 0.16, yc, 0), 0.0, fs - 7)
    c.place((x - 0.06, yc, 0.55), math.pi * 0.75, fs - 2)
    c.pose(fs - 2, hips=(0.1, -0.1), knees=(0.7, 0.7), shoulders=((-0.3, 2.3), (-0.3, -2.3)), elbows=(-0.4, -0.4))
    c.place((0.0, yc, 0), math.pi, fs + 3)
    c.pose(fs + 3, hips=(-0.1, -0.1), knees=(0.15, 0.15), shoulders=((0.3, 0.8), (0.3, -0.8)), elbows=(-0.05, -0.05), lean=-0.08)
    n = numero("izq150", "+150", (0.0, yc - 1.2, 3.55), 0.86, oro_vivo())
    aparecer(n, f150)
    visible(n, f150 - 1)
    # y ahora a ráfagas: los balones le llegan rodando y los va clavando todos con la bota de oro
    fm = f150 + 14
    for ff, q, e in ((fm - 1, (0.0, yc - 1.2, 3.55), 1.0), (fm, (0.55, -9.4, 3.82), 1.25)):
        key(n, ff, location=Vector(q), scale=(e, e, e))
    c.place((0.0, yc, 0), math.pi, fm - 1)
    c.place((x - 0.16, yb + 0.52, 0), 0.0, fm)
    c.cabeza(fm - 1, 0.0, 0.0)
    c.cabeza(fm, 0.0, 0.1)
    atras = dict(hips=(-0.12, 0.95), knees=(0.2, 1.45), shoulders=((-0.3, 0.9), (0.4, -1.0)), elbows=(-0.4, -0.4), lean=0.03)
    dale = dict(hips=(0.12, -0.75), knees=(0.15, 0.05), shoulders=((0.45, 1.0), (-0.5, -0.8)), elbows=(-0.3, -0.3), lean=-0.1)
    donde = ((-1.5, 2.2), (0.5, 2.3), (-0.6, 0.6), (-1.6, 1.0), (1.5, 2.35), (-0.9, 1.7), (-0.1, 1.3), (-1.4, 2.4), (0.8, 2.2), (-0.4, 2.0))
    c.pose(fm, **atras)
    tiros = list(range(fm + 3, F(dur) + 5, 5))
    for i, f in enumerate(tiros):
        c.pose(f, **dale)
        c.pose(f + 2, **atras)
        c.place((x - 0.16, yb + 0.52, 0.0), 0.0, f)
        c.place((x - 0.16, yb + 0.52, 0.035), 0.0, f + 2)
        b = balon((0, 0, 0), R_BAL)
        b.name = f"pelota_r{i}"
        b["a_mano"] = True                                                  # la bota ya le da: que no recoloquen al muñeco cinco veces por segundo
        tx, tz = donde[i % len(donde)]
        llega = max(fm, f - 7)
        for ff, q in ((1, (x + 2.2, yb + 0.1, -9)), (llega - 1, (x + 2.2, yb + 0.1, -9)), (llega, (x + 0.27 * (f - llega), yb + 0.08, R_BAL)), (f, (x, yb, R_BAL)),
                      (f + 7, (tx, YG - 0.55, tz)), (f + 9, (tx * 0.95, YG - 0.85, tz * 0.93)), (f + 17, (tx * 0.9, YG - 0.55 - 0.05 * i, R_BAL)), (f + 21, (tx * 0.88, YG - 0.5 - 0.05 * i, 0.3)),
                      (f + 25, (tx * 0.86, YG - 0.45 - 0.05 * i, R_BAL))):
            if ff >= 1:
                key(b, ff, location=Vector(q), rotation_euler=(-0.55 * ff, 0.2 * i, -0.2 * ff))
    red = bpy.data.objects.get("red_fondo")
    if red is not None:
        for i, f in enumerate(tiros):
            key(red, f + 7, location=Vector((0, -0.02, 0)))
            key(red, f + 9, location=Vector((0, -0.24, 0.02)))
    campo(botes=[(t["gana"], 99, 0.35)])
    confeti_desde((0.0, yc - 0.6, 0), 1.8, 4.2, 50, f150, F(dur) + 24, 1523)
    cm = _planos(sc, [(30, [(1, (-0.55, -0.75, 0.55), (-0.05, yb + 1.0, 0.95)), (f_pie, (-0.35, -1.0, 0.6), (0.0, yb + 1.0, 1.10))]),
                      (33, [(f_pie + 1, (2.9, 0.4, 1.6), (-1.3, -8.0, 0.95)), (fk, (2.75, 0.0, 1.6), (-1.2, -8.6, 1.15)), (fs - 8, (2.2, -1.6, 1.8), (-0.15, -10.4, 1.75))]),
                      (28, [(fs - 7, (0.0, -0.45, 1.2), (0.0, yc, 1.7)), (fm - 1, (0.0, -0.75, 1.3), (0.0, yc, 1.75))]),
                      (30, [(fm, (1.5, -0.8, 1.05), (-0.5, -8.0, 1.35)), (F(dur), (1.35, -1.25, 1.15), (-0.5, -8.0, 1.4))])])
    for i, f in enumerate(tiros):
        temblor(cm, f, 3, 0.025, 43 + i)
    temblor(cm, fk, 5, 0.05, 41)
    temblor(cm, fs + 3, 6, 0.05, 42)


def s_falta(sc, dur):
    """Falta de Messi: la barrera salta y el balón pasa por encima y baja a la escuadra; el portero ni se mueve; dos a dos."""
    t = T["falta"]
    fg, fd = F(t["gana"]), F(t["dos"])
    yb = -4.5
    vp.porteria(YG)
    m = messi()
    g = portero((-0.75, YG + 0.4, 0), math.pi)
    guardia(g, 1)
    fk = max(9, fg - 13)
    x = 0.35
    m.expresion(1, "enfadado")
    hacia_gol(m, fk, x, yb)
    fin = fk + 13
    disparo("pelota", ((x, yb, R_BAL), (1.65, -6.8, 4.5), (2.45, -9.4, 4.5), (1.72, YG, 2.55)), fk, fin)
    for i in range(4):                                                      # la barrera
        r = vp.rival(f"barrera{i}", str(3 + i), ((60, 42, 28), (150, 100, 50), (30, 24, 22), (120, 60, 30))[i])
        xb = 1.02 - 0.92 * i - 0.25
        de_pie(r, (xb, -7.35, 0), math.pi)
        r.pose(1, shoulders=((-0.35, -0.25), (-0.35, 0.25)), elbows=(-0.9, -0.9))
        r.expresion(1, "enfadado")
        r.place((xb, -7.35, 0), math.pi, fk + i % 2)
        r.place((xb, -7.35, 0.50), math.pi, fk + 5 + i % 2)
        r.pose(fk + 5, hips=(0.1, 0.1), knees=(0.5, 0.5), shoulders=((-0.35, -0.25), (-0.35, 0.25)), elbows=(-0.9, -0.9))
        r.cabeza(fk + 5, 0.0, -0.6)
        r.place((xb, -7.35, 0), math.pi, fk + 11 + i % 2)
        r.pose(fk + 12, shoulders=((-0.35, -0.25), (-0.35, 0.25)), elbows=(-0.9, -0.9))
        r.cabeza(fk + 13, 1.3 if i % 2 else -1.3, 0.0)                     # se giran a mirar
        r.expresion(fk + 8, "sorpresa")
        r.place((xb, -7.35, 0), math.pi, F(dur) + 4)
    g.cabeza(fk + 8, -0.9, -0.3)
    g.expresion(fk + 8, "sorpresa")
    # de rodillas, brazos al cielo
    yc = yb + 0.52
    fcel = max(fin + 9, F(1.55))
    m.expresion(fin, "grito")
    m.place((x - 0.16, yc, 0), 0.0, fcel - 1)
    m.place((0.0, yc + 0.2, 0), math.pi, fcel)
    m.correr(fcel, fd - 3, (0.0, yc - 0.6, 0), (0.0, yc + 0.35, 0), math.pi, pasos_s=3.2)
    for f in range(fcel, fd - 2, 4):
        for nm, sg in (("L", 1), ("R", -1)):
            key(m.sh[nm], f, rotation_euler=(-0.1, sg * (1.55 + 0.15 * (f % 8 > 3)), 0))
            key(m.el[nm], f, rotation_euler=(0, 0, 0))
    for i, f in enumerate(range(fd, F(dur) + 8, 5)):
        m.place((0.0, yc + 0.35, 0.36 if i % 2 else 0.0), math.pi, f)
        m.pose(f, knees=(0.5, 0.5) if i % 2 else (0.1, 0.1), shoulders=((-0.2, 2.45), (-0.2, -2.45)), elbows=(-0.15, -0.15))
    marcador(fd, "2", "2", yc - 0.4, 0.92, 2.60, 0.85)
    campo(botes=[(t["gana"] + 0.3, 99, 0.35)])
    confeti_desde((0.0, yc, 0), 1.8, 4.2, 50, fd, F(dur) + 24, 1524)
    cm = _planos(sc, [(26, [(1, (2.95, -0.7, 2.35), (-1.15, -8.6, 1.35)), (fk, (2.85, -0.9, 2.35), (-1.1, -9.2, 1.55)), (fcel - 1, (2.25, -2.9, 2.35), (0.15, -10.6, 2.15))]),
                      (28, [(fcel, (0.0, 0.35, 1.15), (0.0, yc, 1.6)), (F(dur), (0.0, 0.05, 1.3), (0.0, yc, 1.75))])])
    temblor(cm, fk, 4, 0.03, 51)
    temblor(cm, fin + 2, 5, 0.03, 52)


def s_cierre(sc, dur):
    """La corona salta de una cabeza a la otra; «¿Messi?», «¿o Cristiano?»: cada uno se señala y se queda girando en medio."""
    t = T["cierre"]
    fa, fb = F(t["yo_a"]), F(t["yo_b"])
    a, b = messi(), cr7()
    x = 0.68
    for p, s in ((a, 1), (b, -1)):
        de_pie(p, (x * s, Y, 0), math.pi - 0.1 * s)
        p.expresion(1, "feliz")
    k = corona("corona_d", (0, Y, 3.2), 1.45)
    za, zb = 2.27, 2.50
    pasos = [(1, x, za), (6, x, za - 0.02), (12, 0.0, 3.35), (17, -x, zb), (22, -x, zb - 0.02), (28, 0.0, 3.35), (33, x, za), (fa - 6, x, za - 0.02), (fa, 0.0, 3.15)]
    pasos = [q for i, q in enumerate(pasos) if q[0] < fa - 6 or i >= 7]
    for f, xx, z in pasos:
        key(k, f, location=Vector((xx, Y, z)))
    fj = fb + 13
    for f in range(fa, F(dur) + 6, 2):                                      # se queda dando vueltas entre los dos y, cuando saltan a por ella, se les escapa
        z = 3.02 + 0.07 * math.sin(f / 4.0) + (0.16 * max(0.0, math.sin((f - fj) * math.pi / 4.5)) if f > fj else 0.0)
        key(k, f, location=Vector((0.10 * math.sin(f / 5.0), Y - 0.05, z)), rotation_euler=(0.18, 0, (f - fa) * 0.22))
    for f, q in ((6, 1), (17, -1), (33, 1)):
        if f < fa - 6:
            for p, s in ((a, 1), (b, -1)):
                p.expresion(f, "grito" if s == q else "enfadado")
                p.cabeza(f + 2, 0.0 if s == q else 0.55 * s, 0.0 if s == q else -0.25)
                p.pose(f + 1, shoulders=((-0.2, 2.35), (-0.2, -2.35)) if s == q else ((0.25, 0.75), (0.25, -0.75)), elbows=(-0.2, -0.2) if s == q else (-1.5, -1.5))
    for p, s, f in ((a, 1, fa), (b, -1, fb)):
        p.cabeza(f, 0.0, 0.0)
        p.expresion(f, "picaro")
        yo(p, f + 2, "R" if s > 0 else "L")
        p.place((x * s, Y, 0), math.pi - 0.1 * s, f)
        p.place((x * s, Y + 0.12, 0.14), math.pi - 0.1 * s, f + 3)
        p.place((x * s, Y + 0.12, 0), math.pi - 0.1 * s, f + 6)
        p.cabeza(fj, 0.45 * s, -0.4)
        p.expresion(fj, "grito")
        yw, arriba = math.pi - 0.1 * s, ((0.2, 0.4), (-0.3, -2.75)) if s > 0 else ((-0.3, 2.75), (0.2, -0.4))
        for f0 in range(fj + (0 if s > 0 else 4), F(dur) + 4, 9):                # saltan por turnos a cogerla
            p.place((x * s, Y + 0.12, 0), yw, f0)
            p.pose(f0, hips=(-0.35, -0.35), knees=(0.7, 0.7), shoulders=((0.4, 0.3), (0.4, -0.3)), elbows=(-0.5, -0.5), pelvis_z=-0.07)
            p.place((0.63 * s, Y + 0.12, 0.32), yw, f0 + 4)
            p.pose(f0 + 4, hips=(0.1, 0.25), knees=(0.2, 0.7), shoulders=arriba, elbows=(-0.05, -0.05))
            p.place((x * s, Y + 0.12, 0), yw, f0 + 8)
    campo(botes=[(t["yo_a"], 99, 0.25)])
    cm = _planos(sc, [(28, [(1, (0.3, -2.0, 1.4), (0.0, Y, 1.80)), (F(dur), (-0.1, -1.7, 1.35), (0.0, Y, 1.85))])])
    temblor(cm, fa, 4, 0.02, 61)


ESCENAS = {"gancho": s_gancho, "cabeza": s_cabeza, "lejos": s_lejos, "mala": s_mala, "falta": s_falta, "cierre": s_cierre}
# segundo en que cada bota da al balón: el mismo cálculo que hacen las escenas
_G = dict(messi=T["lejos"]["messi"] - 10 / 24, cris=T["lejos"]["cris"] - 7 / 24, mala=T["mala"]["gana"] - 2 / 24, falta=max(8 / 24, T["falta"]["gana"] - 13 / 24))
TOMAS = {
    "gancho": [(T["gancho"]["cuatro"] - 1.0, T["gancho"]["cuatro"] - 0.03, "bajo", "cr7"), (T["gancho"]["cuatro"] - 0.03, 99, "base")],
    "cabeza": [],
    "lejos": [(_G["messi"] - 0.32, _G["messi"] + 0.13, "pie", "messi"), (_G["cris"] - 0.28, _G["cris"] + 0.13, "pie", "cr7", {"giro": 1.15, "dist": 1.7})],
    "mala": [(_G["mala"] - 0.32, _G["mala"] + 0.11, "pie", "cr7")],
    "falta": [(0.0, _G["falta"] + 0.13, "pie", "messi", {"giro": 0.1})],
    "cierre": [(T["cierre"]["yo_a"], T["cierre"]["yo_b"] - 0.05, "corto", "messi"), (T["cierre"]["yo_b"] - 0.05, T["cierre"]["yo_b"] + 0.58, "corto", "cr7"),
               (T["cierre"]["yo_b"] + 0.58, 99, "base")],
}


def _tiras(e, *filas):
    """Rótulos seguidos: cada uno entra con su palabra y se va justo antes del siguiente. filas: (texto, color, palabra o segundo)."""
    ts = [T[e][x] if isinstance(x, str) else x for _, _, x in filas] + [None]
    return [(txt, col, a, b and b - 0.04) for (txt, col, _), a, b in zip(filas, ts, ts[1:])]


ROTULOS = {
    "gancho": _tiras("gancho", ("MESSI VS CRISTIANO", "amarillo", 0.15), ("4 PRUEBAS", "blanco", "cuatro"), ("¿QUIÉN SE LA LLEVA?", "amarillo", "quien")),
    "cabeza": _tiras("cabeza", ("DE CABEZA", "amarillo", 0.15), ("CRISTIANO: +150", "rojo", "cris"), ("MESSI: UNOS 30", "blanco", "messi"), ("1-0 CRISTIANO", "rojo", "gana")),
    "lejos": _tiras("lejos", ("DESDE FUERA DEL ÁREA", "amarillo", 0.15), ("MESSI: UNOS 100", "blanco", "messi"), ("CRISTIANO: UNOS 70", "rojo", "cris"), ("EMPATE 1-1", "amarillo", "empate")),
    "mala": _tiras("mala", ("PIERNA MALA", "amarillo", 0.15), ("GANA CRISTIANO", "rojo", "gana"), ("+150 CON LA IZQUIERDA", "rojo", "cifra")),
    "falta": _tiras("falta", ("DE FALTA", "amarillo", 0.15), ("GANA MESSI", "blanco", "gana"), ("¡2-2!", "amarillo", "dos")),
    "cierre": _tiras("cierre", ("EL DESEMPATE", "amarillo", 0.15), ("¿MESSI O CRISTIANO?", "blanco", "yo_a")),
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
