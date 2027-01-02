"""«¿Y si Messi y Cristiano fueran un solo jugador?»: un personaje nuevo con el pelo de uno, la barba del otro y la
camiseta partida en dos colores (dorsal 17).

Escenas: gancho (corren, destello y sale el fusionado), goles (937 + 991), trofeos (13 balones dorados y 9 copas),
poderes (zurda y salto a 2,56 m) y cierre (el fusionado contra un equipo que recula).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_fusion SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_fusion --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/153_un_solo_jugador.yaml. Los tiempos de cada palabra están en T."""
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

Y = -6.0
CELESTE, ROJO = (120, 185, 235), (200, 16, 46)
# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(fusionan=1.67, esto=2.55),
    "goles": dict(mas=0.61, mil=1.11, goles=2.05),
    "trofeos": dict(trece=0.15, oro=1.01, nueve=1.49, champions=1.93),
    "poderes": dict(zurda=0.39, messi=0.75, salto=1.59, cristiano=2.09, remato=2.81, dos=3.23, altura=4.17),
    "cierre": dict(quien=0.15, pararlo=0.63, comenta=1.23),
}

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import key, mat, sphere, srgb
    from .escenario import cesped, cielo, lineas
    from .famosos import CR7, MESSI, barba, rayas, tupe_cr
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_airlines import GENOVA, FRENTE, aire, flecha, pelota, regla, salto
    from .video_bernabeu import copa_europa
    from .video_iberia import _mat, de_pie, fiesta, numero, oro_m, yo
    from .video_leyendas import ASIENTOS, HINCHAS
    from .video_maldicion import _metal, aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, _cilindro, jarras, manos_cabeza

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes
def fusionado(n="fus"):
    """Tupé negro de Cristiano, barba castaña de Messi y media camiseta de cada uno."""
    p = Personaje(n, kit=CELESTE, num="17", pelo="rapado", pelo_col=(38, 26, 18), piel=(230, 180, 143), ojos=(76, 50, 28),
                  pantalon=(26, 28, 44), medias=(245, 245, 250), ribete=(250, 205, 70)).build()
    tupe_cr(p, (38, 26, 18))
    barba(p, (102, 66, 38), densa=True)
    rayas(p, ROJO, CELESTE, n=3)                    # con n = 3, una sola frontera: mitad y mitad
    for lado, col in (("L", CELESTE), ("R", ROJO)):
        m = _mat(f"{n}_manga{lado}", col, 0.5, 0.25)
        for pieza in ("hombrera", "manga"):
            bpy.data.objects[f"{n}_{pieza}{lado}"].data.materials[0] = m
    return _alto(p, 1.80)


def estadio(brazos=0.45, botes=()):
    cielo(sol_elev=30)
    cesped()
    lineas()
    vt.publico(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def fuera(o, tramos, loc):
    """El objeto solo está en `loc` dentro de los tramos [(f0, f1)]; el resto del tiempo, bajo tierra."""
    loc = Vector(loc)
    for f0, f1 in tramos:
        if f0 > 1:
            key(o, f0 - 1, location=loc - Vector((0, 0, 9)))
        key(o, f0, location=loc)
        key(o, f1, location=loc)
        key(o, f1 + 1, location=loc - Vector((0, 0, 9)))


def balon_dorado(nombre, loc, r=0.19):
    return sphere(nombre, loc, (r, r, r), _metal("oro_balon", (255, 196, 60), 0.2), None, 32, 16)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Corren uno hacia el otro, destello en «fusionan» y del humo sale el fusionado, de cara a la cámara."""
    t = T["gancho"]
    ff, fe = F(t["fusionan"] + 0.2), F(t["esto"])
    a, b = _alto(MESSI("messi"), 1.70), _alto(CR7("cr7"), 1.87)
    for p, s in ((a, 1), (b, -1)):
        yaw = math.pi + s * math.pi / 2 * 0.72      # de perfil, algo abierto hacia la cámara
        p.correr(1, ff, (1.4 * s, Y, 0), (0.52 * s, Y, 0), yaw, pasos_s=3.4, amp=1.0)
        p.expresion(1, "grito")
        key(p.root, ff + 1, location=Vector((0.52 * s, Y, -9)), rotation_euler=(0, 0, yaw))
        key(p.root, F(dur) + 2, location=Vector((0.52 * s, Y, -9)), rotation_euler=(0, 0, yaw))
    luz = mat("destello", srgb(255, 255, 255), 0.4, emit=14.0)
    d = sphere("destello", (0, Y + 0.3, 1.5), (1, 1, 1), luz, None, 32, 16)
    for f, e in ((1, 0.001), (ff - 3, 0.001), (ff + 1, 2.6), (ff + 4, 2.9), (ff + 10, 0.001)):
        key(d, f, scale=(e, e, e))
    rng = random.Random(4)
    for i in range(18):                             # estrellitas que salen disparadas
        m = _metal("oro_balon", (255, 196, 60), 0.2) if i % 2 else luz
        o = sphere(f"chispa{i}", (0, Y + 0.4, 1.6), (0.05,) * 3, m, None, 12, 8)
        an = 2 * math.pi * i / 18
        r = rng.uniform(1.6, 2.8)
        for f, u, e in ((1, 0, 0.001), (ff, 0, 0.001), (ff + 2, 0.25, 0.07), (ff + 12, 1.0, 0.045), (ff + 18, 1.15, 0.001)):
            key(o, f, location=Vector((r * u * math.cos(an), Y + 0.5 + 0.6 * u, 1.6 + r * u * math.sin(an))), scale=(e, e, e))
    p = fusionado()
    l = Vector((0, Y, 0))
    key(p.root, 1, location=l - Vector((0, 0, 9)), rotation_euler=(0, 0, math.pi * 3))
    key(p.root, ff + 2, location=l - Vector((0, 0, 9)), rotation_euler=(0, 0, math.pi * 3))
    key(p.root, ff + 3, location=l + Vector((0, 0, 0.9)), rotation_euler=(0, 0, math.pi * 3))
    key(p.root, ff + 11, location=l, rotation_euler=(0, 0, math.pi))
    aire(p, ff + 3)
    p.pose(ff + 11, hips=(-0.4, -0.4), knees=(0.75, 0.75), shoulders=((0.5, 0.9), (0.5, -0.9)), elbows=(-0.2, -0.2), lean=0.2,
           pelvis_z=-0.1)
    jarras(p, ff + 17)
    p.expresion(1, "enfadado")
    p.expresion(fe, "picaro")
    confeti_desde((0, Y - 0.3, 0), 2.4, 4.0, 100, ff + 4, F(dur) + 24, 411)
    estadio(botes=[(t["fusionan"], 99, 0.18)])
    cm = _planos(sc, [(26, [(1, (0.25, -1.6, 1.4), (0.0, Y, 1.55)), (ff + 5, (0.0, -2.1, 1.35), (0.0, Y, 1.6))]),
                      (28, [(ff + 6, (-0.5, -2.4, 0.7), (0.0, Y, 1.6)), (fe - 1, (-0.2, -2.9, 0.85), (0.0, Y, 1.6))]),
                      (36, [(fe, (0.5, -2.6, 1.75), (0.0, Y, 1.75)), (F(dur), (0.2, -2.9, 1.7), (0.0, Y, 1.75))])]
                 if fe - ff > 12 else
                 [(26, [(1, (0.25, -1.6, 1.4), (0.0, Y, 1.55)), (ff + 5, (0.0, -2.1, 1.35), (0.0, Y, 1.6))]),
                  (32, [(ff + 6, (-0.5, -2.4, 0.9), (0.0, Y, 1.65)), (F(dur), (0.1, -2.7, 1.4), (0.0, Y, 1.7))])])
    temblor(cm, ff, 9, 0.07, 11)


def s_goles(sc, dur):
    """937 y +990 (Cristiano sigue sumando) chocan encima de su cabeza y queda «+1.900»."""
    t = T["goles"]
    fc, fg = F(t["mil"]), F(t["goles"])
    p = fusionado()
    de_pie(p, (0, Y, 0), math.pi)
    p.expresion(1, "picaro")
    p.cabeza(1, 0.0, -0.25)
    p.cabeza(fc, 0.0, -0.25)
    p.cabeza(fc + 5, 0.0, 0.0)
    p.expresion(fc + 2, "grito")
    jarras(p, 6)
    fiesta(p, fc + 6, F(dur) + 4, (0, Y, 0), math.pi, 0.15)
    azul, rojo = _mat("n_celeste", CELESTE, 0.35, 0.5), _mat("n_rojo", (225, 30, 50), 0.35, 0.5)
    for nom, tx, s, m in (("n937", "937", 1, azul), ("n991", "+990", -1, rojo)):
        o = numero(nom, tx, (0.95 * s, Y + 0.1, 3.35), 0.72, m)
        for f, x in ((1, 1.02), (max(4, fc - 9), 1.02), (fc - 5, 1.2), (fc, 0.15)):
            key(o, f, location=Vector((x * s, Y + 0.1, 3.35)), scale=(1, 1, 1))
        key(o, fc + 2, location=Vector((0, Y + 0.1, 3.35)), scale=(0.001,) * 3)
    n = numero("total", "+1.900", (0.0, Y + 0.1, 3.45), 0.95, mat("total_oro", srgb(255, 190, 20), 0.3, emit=0.15))
    aparecer(n, fc)
    rng = random.Random(8)
    for i in range(26):                             # lluvia de balones detrás
        from .escenario import balon
        b = balon((0, 0, 0), 0.17)
        b.name = f"lluvia{i}"
        x, y, f0 = rng.uniform(-2.4, 2.4), Y - rng.uniform(0.9, 2.4), fc + rng.randrange(0, 22)
        for f, z in ((1, 9.5), (f0, 9.5), (f0 + 13, 0.17), (f0 + 18, 0.8), (f0 + 23, 0.17), (f0 + 26, 0.35), (f0 + 29, 0.17)):
            key(b, f, location=Vector((x, y, z)), rotation_euler=(0.2 * f, 0.1 * i, 0))
    estadio(brazos=0.5, botes=[(t["mil"], 99, 0.16)])
    f2 = max(fc + 14, fg)
    cm = _planos(sc, [(26, [(1, (0.35, -1.6, 1.5), (0.0, Y, 2.1)), (f2 - 1, (0.1, -2.0, 1.4), (0.0, Y, 2.2))]),
                      (28, [(f2, (-0.7, -1.7, 1.0), (0.0, Y, 2.05)), (F(dur), (-0.3, -1.4, 1.0), (0.0, Y, 2.15))])])
    temblor(cm, fc, 7, 0.055, 21)


def s_trofeos(sc, dur):
    """Trece balones dorados en pirámide a un lado y nueve copas al otro."""
    t = T["trofeos"]
    p = fusionado()
    de_pie(p, (0, Y - 0.2, 0), math.pi)
    p.expresion(1, "sorpresa")
    p.cabeza(1, 0.0, 0.0)
    p.cabeza(F(t["trece"] + 0.3), -0.5, 0.15)
    p.cabeza(F(t["nueve"]) - 2, -0.5, 0.15)
    p.cabeza(F(t["nueve"]) + 4, 0.5, 0.15)
    p.cabeza(F(t["champions"] + 0.45), 0.0, 0.0)
    p.expresion(F(t["champions"] + 0.3), "sorpresa")
    p.expresion(F(t["champions"] + 0.5), "feliz")
    jarras(p, F(0.3))
    r, f0 = 0.2, F(t["trece"])
    sitios = [(0.42 * (c - (n - 1) / 2), 0.36 * k) for k, n in enumerate((5, 4, 3, 1)) for c in range(n)]
    paso = max(1, (F(t["nueve"]) - f0 - 4) // 13)
    for i, (x, z) in enumerate(sitios):
        b = balon_dorado(f"oro{i}", (0, 0, 0), r)
        q = Vector((1.2 + 0.62 * x, Y + 0.35 + 0.05 * (i % 2), 0.2 + z))
        f = f0 + i * paso
        key(b, 1, location=q + Vector((0, 0, 7)))
        key(b, max(2, f), location=q + Vector((0, 0, 7)))
        key(b, max(2, f) + 6, location=q)
        key(b, max(2, f) + 8, location=q + Vector((0, 0, 0.07)))
        key(b, max(2, f) + 10, location=q)
    f1 = F(t["nueve"])
    paso = max(1, (F(dur) - f1 - 12) // 9)
    for i in range(9):
        c = copa_europa(f"copa{i}", (-0.8 - 0.46 * (i % 3), Y + 0.35 - 0.7 * (i // 3), 0.0), 1.15 + 0.12 * (i // 3))
        aparecer(c, f1 + i * paso, 1.15 + 0.12 * (i // 3))
    confeti_desde((0, Y - 0.4, 0), 2.6, 4.2, 110, f1, F(dur) + 24, 431)
    estadio(brazos=0.5, botes=[(t["oro"], 99, 0.15)])
    cm = _planos(sc, [(30, [(1, (0.2, -1.9, 1.5), (0.75, Y, 1.25)), (f1 - 1, (0.5, -2.2, 1.35), (0.75, Y, 1.25))]),
                      (30, [(f1, (-0.4, -2.0, 1.4), (-0.7, Y, 1.2)), (F(t["champions"] + 0.4) - 1, (-0.6, -2.2, 1.35), (-0.7, Y, 1.2))]),
                      (24, [(F(t["champions"] + 0.4), (0.3, -1.2, 1.3), (0.0, Y, 1.45)), (F(dur), (0.0, -0.9, 1.35), (0.0, Y, 1.5))])])
    temblor(cm, F(t["champions"] + 0.4), 5, 0.03, 31)


def _rival(i, x, y, num):
    pelos = ("raya", "rizos", "pinchos", "rapado")
    p = Personaje(f"riv{i}", kit=(250, 150, 30), num=str(num), pelo=pelos[i % 4],
                  pelo_col=((40, 28, 20), (120, 78, 40), (24, 18, 14), (90, 60, 34))[i % 4],
                  piel=((240, 200, 170), (150, 104, 74), (222, 170, 132), (108, 72, 50))[i % 4], ojos=(60, 42, 26),
                  pantalon=(30, 32, 44), medias=(250, 150, 30)).build()
    _alto(p, (1.80, 1.74, 1.86, 1.78)[i % 4])
    de_pie(p, (x, y, 0), mirar(x, y))
    return p


def mirar(x, y, hacia=(0.0, -3.0)):
    from .video_temblor import mirar_a
    return mirar_a((x, y), hacia)


def s_poderes(sc, dur):
    """Regatea con la zurda entre dos rivales y, después, salta junto a la regla hasta 2,56 m."""
    t = T["poderes"]
    fc, fs, fp = F(t["salto"]) - 3, F(t["cristiano"] + 0.35), F(t["dos"] + 0.3)
    p = fusionado()
    p.expresion(1, "picaro")
    pasos = [(1, -0.95, -9.6), (F(0.45), 0.55, -8.3), (F(0.95), -0.55, -7.0), (fc - 1, 0.35, -5.6)]
    fase = 0.0
    for f in range(1, fc):
        k = max(i for i, q in enumerate(pasos) if q[0] <= f)
        (fa, xa, ya), (fb, xb, yb) = pasos[k], pasos[min(k + 1, len(pasos) - 1)]
        u = 0 if fb == fa else (f - fa) / (fb - fa)
        s = u * u * (3 - 2 * u)
        q = Vector((xa + (xb - xa) * s, ya + (yb - ya) * u, 0))
        key(p.root, f, location=q, rotation_euler=(0, 0.16 * (1 if xb > xa else -1), math.pi + 0.35 * (1 if xb > xa else -1)))
        fase += 0.62
        p.zancada(f, fase, 0.75)
    claves = []
    for f in range(1, fc, 3):                       # el balón, pegado a la bota izquierda
        q = p.root.animation_data.action and [fc_.evaluate(f) for fc_ in vt_fcurvas(p.root, "location")]
        claves.append((f, (q[0] - 0.22, q[1] + 0.45, 0.17)))
    for i, (x, y) in enumerate(((0.95, -8.6), (-1.15, -7.2))):
        r = _rival(i, x, y, 4 + i)
        r.expresion(1, "enfadado")
        f = F(0.5 + 0.5 * i)
        r.expresion(f, "sorpresa")
        fuera(r.root, [(1, fc - 1)], (x, y, 0))
        r.pose(f, hips=(0.3, -0.9), knees=(0.4, 0.3), shoulders=((-0.6, 1.2), (-0.6, -1.2)), elbows=(-0.3, -0.3), lean=-0.25,
               pelvis_z=-0.15)
    base = Vector((-0.55, Y, 0))
    alto = GENOVA - FRENTE
    key(p.root, fc, location=base, rotation_euler=(0, 0, math.pi))
    salto(p, fs, fp, base, alto, f_fin=F(dur) + 4)
    p.reposo(fc)
    p.expresion(fs, "grito")
    claves += [(fc, (-3.6, Y + 1.2, GENOVA + 1.0)), (fs, (-3.6, Y + 1.2, GENOVA + 1.0)), (fp, (base.x, Y + 0.75, GENOVA)),
               (fp + 4, (base.x, Y + 0.78, GENOVA)), (fp + 12, (-2.6, -2.8, GENOVA - 1.0)), (F(dur) + 3, (-5, 1.0, 1.0))]
    pelota(claves)
    rg = regla(0.95, Y - 0.25)
    fl = flecha(0.55, Y - 0.05, [(1, 1.8), (fs, 1.8), (fp, 2.56), (F(dur) + 4, 2.56)], sentido=-1)
    for o in (rg, fl):
        for f, d in ((1, -12), (fc - 1, -12), (fc, 0)):
            key(o, f, delta_location=Vector((0, 0, d)))
    n = numero("m256", "2,56 m", (-0.35, Y - 0.4, GENOVA + 1.0), 0.6, oro_m())
    aparecer(n, fp)
    estadio(brazos=0.5, botes=[(t["dos"], 99, 0.17)])
    f1 = F(0.72)
    cm = _planos(sc, [(30, [(1, (0.7, -4.6, 0.8), (0.0, -8.6, 1.15)), (f1 - 1, (0.5, -4.1, 0.8), (0.0, -8.0, 1.15))]),
                      (30, [(f1, (-1.0, -2.6, 1.6), (0.0, -7.0, 1.2)), (fc - 1, (-0.6, -1.9, 1.5), (0.0, -6.3, 1.25))]),
                      (28, [(fc, (0.3, -1.8, 0.8), (0.05, Y, 1.7)), (fs, (0.3, -1.6, 0.9), (0.05, Y, 1.8)),
                            (fp, (0.25, -1.4, 2.3), (0.05, Y, 3.15)), (F(dur), (0.1, -1.7, 2.4), (0.05, Y, 3.25))])])
    temblor(cm, fs + 1, 5, 0.03, 41)
    temblor(cm, fp, 6, 0.04, 42)


def vt_fcurvas(o, ruta):
    from .core import all_fcurves
    return sorted((c for c in all_fcurves(o) if c.data_path == ruta), key=lambda c: c.array_index)


def s_cierre(sc, dur):
    """El fusionado avanza y el equipo entero recula; al final señala a la cámara («comenta un nombre»)."""
    t = T["cierre"]
    fc = F(t["comenta"])
    p = fusionado()
    p.correr(1, F(0.68) - 1, (0, -4.9, 0), (0, -5.5, 0), 0.0, pasos_s=1.5, amp=0.4)
    p.expresion(1, "picaro")
    key(p.root, fc, location=Vector((0, -5.6, 0)), rotation_euler=(0, 0, math.pi))
    p.reposo(fc)
    p.pose(fc + 6, shoulders=((0.05, 0.12), (-1.5, 0.12)), elbows=(-0.2, -0.15))
    for i in range(7):
        x = (i - 3) * 0.95
        y = -8.4 - 0.55 * (i % 2)
        r = _rival(i, x, y, i + 2)
        r.expresion(1, "sorpresa")
        for f in range(1, F(dur) + 5, 6):
            u = min(1.0, (f - 1) / max(1, fc))
            key(r.root, f, location=Vector((x + 0.03 * (-1) ** (f // 6 + i), y - 1.5 * u, 0.03 * ((f // 6 + i) % 2))),
                rotation_euler=(0, 0, math.pi))
        r.pose(1, shoulders=((-1.3, 0.35), (-1.3, -0.35)), elbows=(-0.9, -0.9), lean=-0.15)
        r.pose(F(t["pararlo"]), shoulders=((-1.5, 0.5), (-1.5, -0.5)), elbows=(-0.7, -0.7), lean=-0.22)
        if i in (2, 4):
            manos_cabeza(r, fc)
    estadio(brazos=0.45, botes=[(0.2, 99, 0.12)])
    cm = _planos(sc, [(28, [(1, (1.35, -1.9, 1.9), (-0.05, -8.0, 1.25)), (F(0.68) - 1, (1.2, -2.3, 1.85), (-0.05, -8.0, 1.25))]),
                      (30, [(F(0.68), (-0.5, -5.0, 1.2), (0.1, -9.6, 1.35)), (fc - 1, (-0.2, -5.6, 1.2), (0.1, -9.8, 1.35))]),
                      (30, [(fc, (0.45, -2.3, 1.5), (0.0, -5.6, 1.7)), (F(dur), (0.15, -1.9, 1.55), (0.0, -5.6, 1.75))])])
    # en el plano de los rivales, el fusionado no está delante de la cámara
    for f in (F(0.68), fc - 1):
        key(p.root, f, location=Vector((6.0, -5.4, 0)), rotation_euler=(0, 0, 0))
    temblor(cm, fc + 5, 5, 0.03, 51)


ESCENAS = {"gancho": s_gancho, "goles": s_goles, "trofeos": s_trofeos, "poderes": s_poderes, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡FUSIÓN!", "amarillo", T["gancho"]["fusionan"], T["gancho"]["esto"] - 0.1),
               ("¿QUÉ ES ESTO?", "amarillo", T["gancho"]["esto"], None)],
    "goles": [("MESSI + CR7", "blanco", 0.1, T["goles"]["mil"] - 0.1), ("+1.900 GOLES", "amarillo", T["goles"]["mil"], None)],
    "trofeos": [("13 BALONES DE ORO", "amarillo", 0.15, T["trofeos"]["nueve"] - 0.1),
                ("9 CHAMPIONS", "blanco", T["trofeos"]["nueve"], None)],
    "poderes": [("LA ZURDA DE MESSI", "blanco", T["poderes"]["zurda"], T["poderes"]["salto"] - 0.25),
                ("EL SALTO DE CR7", "blanco", T["poderes"]["salto"], T["poderes"]["remato"]),
                ("¡2,56 m!", "amarillo", T["poderes"]["dos"] + 0.3, None)],
    "cierre": [("¿QUIÉN LO PARA?", "amarillo", 0.15, T["cierre"]["comenta"] - 0.1),
               ("COMENTA", "blanco", T["cierre"]["comenta"], None)],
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
