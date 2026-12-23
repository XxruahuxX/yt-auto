"""«Metió tres goles y acabó de portero»: Kane, Giroud y Pelé con los guantes puestos.

Escenas: gancho, kane (roja al portero), falta (se le escapa), giroud (la salva en el 90+14), semana (portero de la
semana), pele (cuatro partidos, cero goles) y cierre (Messi y Cristiano, cada uno con sus guantes).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_guantes_delanteros SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_guantes_delanteros --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/163_delanteros_porteros.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(tres=0.45, goles=0.63, acabo=1.21, portero=1.71),
    "kane": dict(expulsan=0.15, portero=0.69, kane=1.99, guantes=2.73),
    "falta": dict(tiro=0.39, escapa=1.37),
    "giroud": dict(giroud=0.15, minuto=1.29, cuatro=1.95, lanza=2.83, salva=3.45),
    "semana": dict(liga=0.23, eligio=0.95, portero=1.29, semana=2.11),
    "pele": dict(pele=0.25, cuatro=0.65, portero=1.51, goles=2.07, cero=2.99),
    "cierre": dict(messi=0.31, cristiano=0.67, quien=1.39),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import key, mat, srgb
    from .escenario import balon
    from .famosos import KANE, barba, rayas
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_fusion import balon_dorado, fuera
    from .video_iberia import _mat, de_pie, fiesta, numero, oro_m
    from .video_maldicion import _metal, aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, chute, vida
    from .video_robots import Y_GOL, campo, cr7, disparo, messi, pelota, red_ondea
    from .video_temblor import _alto, _caja, estirada, guardia, jarras, manos_cabeza

OUT = "/tmp"
VERDE_G, ORO_G = (150, 230, 50), (255, 196, 60)


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes
def kane():
    return _alto(KANE("kane"), 1.88)


def giroud():
    p = Personaje("giroud", kit=(196, 20, 34), num="9", pelo="raya", pelo_col=(36, 26, 20), piel=(238, 196, 164),
                  ojos=(80, 110, 130), pantalon=(245, 245, 248), medias=(24, 24, 28), ribete=(24, 24, 28)).build()
    rayas(p, (196, 20, 34), (24, 24, 28), n=15)
    barba(p, (44, 32, 24), densa=True)
    return _alto(p, 1.92)


def pele():
    p = Personaje("pele", kit=(246, 246, 250), num="10", pelo="rapado", pelo_col=(22, 16, 12), piel=(108, 70, 46),
                  ojos=(46, 30, 20), pantalon=(246, 246, 250), medias=(246, 246, 250), ribete=(30, 30, 36)).build()
    return _alto(p, 1.73)


def guantes(p, f=1, col=VERDE_G, s=2.7, oro=False):
    """Manoplas de portero, enormes, encima de las manos; aparecen en f."""
    m = _metal("guante_oro", ORO_G, 0.22) if oro else _mat(f"guante_{p.n}", col, 0.5, 0.3)
    borde = _mat("guante_borde", (30, 32, 44), 0.5, 0.2)
    for lado, sx in (("L", -1), ("R", 1)):
        base = bpy.data.objects[f"{p.n}_mano{lado}"]
        for nom, dz, esc, mt in (("palma", -0.03, (1.35, 0.95, 1.25), m), ("dedos", -0.13, (1.25, 0.8, 0.85), m),
                                 ("puno", 0.07, (0.85, 0.75, 0.42), borde)):
            o = base.copy()
            o.data = base.data.copy()
            o.name = f"{p.n}_guante_{nom}{lado}"
            bpy.context.collection.objects.link(o)
            o.data.materials.clear()
            o.data.materials.append(mt)
            o.location = base.location + Vector((0, 0, dz))
            fin = Vector((0.06 * s * esc[0], 0.06 * s * esc[1], 0.06 * s * esc[2]))
            o.scale = fin
            if f > 1:
                key(o, 1, scale=(0.001,) * 3)
                key(o, f - 1, scale=(0.001,) * 3)
                key(o, f + 3, scale=fin * 1.25)
                key(o, f + 7, scale=fin)


def portero_generico():
    p = Personaje("gk", kit=(255, 130, 20), num="1", pelo="raya", pelo_col=(50, 34, 22), piel=(232, 188, 152),
                  ojos=(60, 42, 26), pantalon=(30, 30, 36), medias=(255, 130, 20), guantes=True).build()
    return _alto(p, 1.88)


def tarjeta(f, loc):
    r = _caja("tarjeta", loc, (0.62, 0.05, 0.86), mat("tarjeta_roja", srgb(230, 20, 30), 0.35, coat=0.5, emit=0.25), bisel=0.03)
    aparecer(r, f)
    return r


def palmas(p, f):
    """Mira los guantes: los dos antebrazos delante, palmas arriba."""
    p.pose(f, shoulders=((-0.75, 0.35), (-0.75, -0.35)), elbows=(-1.55, -1.55))


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Kane celebra; un balón dorado por gol encima de la cabeza. En «acabó», le caen los guantes: cara de susto."""
    t = T["gancho"]
    fc, fg = F(t["acabo"]) - 1, F(t["portero"])
    p = kane()
    l = Vector((0, -6.0, 0))
    de_pie(p, l, math.pi)
    p.expresion(1, "grito")
    fiesta(p, 1, fc - 4, l, math.pi, 0.2)
    p.expresion(fc - 1, "grito")
    p.expresion(fc + 3, "sorpresa")
    key(p.root, fc - 1, location=l, rotation_euler=(0, 0, math.pi))
    l2 = Vector((0, Y_GOL + 0.5, 0))
    key(p.root, fc, location=l2, rotation_euler=(0, 0, math.pi))
    p.reposo(fc)
    palmas(p, fc + 5)
    p.cabeza(fc, 0.0, 0.0)
    p.cabeza(fc + 5, 0.0, 0.25)
    p.cabeza(fg + 6, 0.0, 0.25)
    p.cabeza(fg + 11, 0.0, -0.05)
    guantes(p, fc + 3)
    for i, tt in enumerate((0.12, t["tres"] * 0.75, t["goles"])):
        b = balon_dorado(f"gol{i}", (0.75 - 0.75 * i, -6.1, 3.15 + (0.18 if i == 1 else 0)), 0.27)
        aparecer(b, max(2, F(tt)), 0.27)
        q = b.location.copy()
        key(b, fc - 1, location=q)
        key(b, fc, location=q - Vector((0, 0, 12)))
    campo(brazos=0.55, botes=[(0.0, 99, 0.18)])
    confeti_desde((0, -6.3, 0), 2.3, 4.0, 90, 2, fc, 511)
    cm = _planos(sc, [(30, [(1, (0.5, -2.2, 1.0), (0.0, -6.0, 1.95)), (fc - 1, (0.1, -2.6, 1.05), (0.0, -6.0, 2.05))]),
                      (30, [(fc, (-0.5, -6.0, 1.5), (0.0, Y_GOL, 1.65)), (F(dur), (0.0, -6.6, 1.55), (0.0, Y_GOL, 1.7))])])
    temblor(cm, F(t["goles"]), 5, 0.04, 11)
    temblor(cm, fc + 4, 6, 0.05, 12)


def s_kane(sc, dur):
    """Roja al portero; Kane recoge los guantes y se planta en la portería."""
    t = T["kane"]
    f1, fg = F(t["kane"]) - 3, F(t["guantes"])
    g = portero_generico()
    de_pie(g, (-0.1, -6.0, 0), math.pi)
    g.expresion(1, "sorpresa")
    manos_cabeza(g, F(0.5))
    g.expresion(F(t["portero"] + 0.3), "triste")
    fuera(g.root, [(1, f1 - 1)], (-0.1, -6.0, 0))
    c = tarjeta(F(t["expulsan"]), (0.88, -5.7, 2.35))
    fuera(c, [(F(t["expulsan"]) - 1 or 1, f1 - 1)], (0.88, -5.7, 2.35))
    p = kane()
    l = Vector((0.0, Y_GOL + 0.6, 0))
    de_pie(p, l, math.pi)
    p.expresion(1, "picaro")
    p.expresion(fg, "picaro")
    p.expresion(fg + 6, "feliz")
    for f, z in ((1, -9), (f1 - 1, -9), (f1, 0)):                 # Kane entra en el tercer plano
        key(p.root, f, location=l + Vector((0, 0, z)), rotation_euler=(0, 0, math.pi))
    p.reposo(f1)
    palmas(p, fg - 3)
    p.cabeza(f1, 0.0, 0.0)
    p.cabeza(fg, 0.0, 0.28)
    p.cabeza(fg + 8, 0.0, 0.28)
    p.cabeza(fg + 13, 0.0, 0.0)
    p.pose(fg + 14, shoulders=((-0.35, 1.45), (-0.35, -1.45)), elbows=(-0.5, -0.5))
    guantes(p, fg)
    campo(brazos=0.4, botes=[(t["guantes"], 99, 0.12)])
    vida(p, dur, 5201)
    cm = _planos(sc, [(30, [(1, (0.6, -2.4, 1.6), (0.2, -6.0, 1.8)), (F(1.05) - 1, (0.3, -2.8, 1.6), (0.2, -6.0, 1.8))]),
                      (32, [(F(1.05), (-0.5, -2.9, 1.9), (0.3, -6.0, 1.9)), (f1 - 1, (-0.2, -3.2, 1.9), (0.3, -6.0, 1.9))]),
                      (32, [(f1, (0.6, -5.7, 1.4), (0.0, Y_GOL, 1.6)), (fg - 1, (0.3, -6.2, 1.4), (0.0, Y_GOL, 1.65))]),
                      (28, [(fg, (-0.4, -6.5, 1.2), (0.0, Y_GOL, 1.6)), (F(dur), (0.0, -5.9, 1.3), (0.0, Y_GOL, 1.65))])])
    temblor(cm, F(t["expulsan"]) + 3, 6, 0.045, 21)
    temblor(cm, fg + 3, 5, 0.04, 22)


def s_falta(sc, dur):
    """El tiro va flojo y al centro, le pasa entre los guantes y entra."""
    t = T["falta"]
    k, l, fe = F(0.45), F(t["escapa"] - 0.1), F(t["escapa"] + 0.22)
    p = kane()
    q = Vector((0.0, Y_GOL + 0.7, 0))
    de_pie(p, q, math.pi)
    guantes(p)
    guardia(p, 1)
    guardia(p, l - 5)
    p.pose(l, hips=(-0.9, -0.9), knees=(1.5, 1.5), shoulders=((-0.8, 0.5), (-0.8, -0.5)), elbows=(-0.5, -0.5), lean=0.55,
           pelvis_z=-0.25)
    p.pose(l + 6, hips=(-0.9, -0.9), knees=(1.5, 1.5), shoulders=((-0.6, 0.15), (-0.6, -0.15)), elbows=(-0.6, -0.6), lean=0.7,
           pelvis_z=-0.25)
    p.expresion(1, "enfadado")
    p.expresion(l, "enfadado")
    p.expresion(fe, "sorpresa")
    p.cabeza(l + 4, 0.0, 0.35)
    manos_cabeza(p, F(dur) + 3)
    pelota([(1, (0.1, -4.6, 0.17))] + disparo(k, l, (0.0, Y_GOL + 1.15, 0.3), ini=(0.1, -4.6, 0.17), arco=0.12) +
           [(l + 4, (0.0, Y_GOL + 0.75, 0.55)), (fe, (0.02, Y_GOL - 0.2, 0.3)), (fe + 6, (0.03, Y_GOL - 1.2, 0.2)),
            (F(dur) + 3, (0.03, Y_GOL - 1.15, 0.17))])
    campo(brazos=0.4)
    red_ondea(fe + 5)
    f1 = l - 3
    cm = _planos(sc, [(40, [(1, (0.7, -3.2, 0.75), (0.0, Y_GOL, 1.2)), (f1 - 1, (0.4, -4.1, 0.7), (0.0, Y_GOL, 1.25))]),
                      (30, [(f1, (-0.7, -6.9, 0.8), (0.0, Y_GOL, 1.05)), (F(dur), (-0.4, -6.5, 0.85), (0.0, Y_GOL, 1.15))])])
    temblor(cm, fe, 7, 0.045, 31)


def s_giroud(sc, dur):
    """Primero, él con los guantes y el minuto; después, se tira a los pies del delantero y se queda el balón."""
    t = T["giroud"]
    f1, fl = F(t["lanza"]) - 8, F(t["lanza"] + 0.25)
    p = giroud()
    q = Vector((0.0, Y_GOL + 0.7, 0))
    de_pie(p, q, math.pi)
    guantes(p, col=(255, 120, 30))
    p.expresion(1, "picaro")
    p.expresion(F(t["minuto"]), "enfadado")
    jarras(p, F(0.4))
    jarras(p, f1 - 8)
    guardia(p, f1 - 1)
    n = numero("reloj", "104'", (0.0, Y_GOL + 0.2, 3.75), 0.85, _mat("reloj", (255, 214, 60), 0.3, 0.5))
    aparecer(n, F(t["cuatro"]))
    d = _alto(Personaje("riv", kit=(20, 34, 92), num="37", pelo="rapado", pelo_col=(60, 44, 30), piel=(236, 196, 166),
                        pantalon=(196, 24, 40), medias=(20, 34, 92)).build(), 1.88)
    d.expresion(1, "enfadado")
    fs = F(t["salva"] + 0.35)
    for f in (1, f1 - 1, fs, F(dur) + 4):           # solo en el plano de la parada; en el último tapaba a Giroud
        key(d.root, f, location=Vector((1.2, -5.4, -9)), rotation_euler=(0, 0, 0))
    d.place((1.2, -7.0, 0), 0.0, f1)
    chute(d, fl - 8, (1.1, -7.2, 0))
    d.reposo(fl + 5)
    key(d.root, fs - 1, location=Vector((1.1, -7.2, 0)), rotation_euler=(0, 0, 0))
    estirada(p, fl - 3, q + Vector((0.95, 0.3, 0)), -1)
    key(p.root, f1 - 1, location=q, rotation_euler=(0, 0, math.pi))
    pos = (-1.25, Y_GOL + 1.5, 0.42)
    pelota([(1, (0.8, -7.7, 0.17)), (fl - 5, (0.8, -7.7, 0.17)), (fl + 2, pos), (F(dur) + 3, pos)])
    p.expresion(F(t["salva"]), "grito")
    campo(brazos=0.55, botes=[(t["salva"], 99, 0.2)])
    confeti_desde((0, -8.6, 0), 2.5, 4.0, 90, F(t["salva"]), F(dur) + 24, 541)
    f0 = F(t["minuto"]) - 2
    q0 = n.location.copy()
    key(n, f1 - 1, location=q0)
    key(n, f1, location=q0 - Vector((0, 0, 15)))
    cm = _planos(sc, [(34, [(1, (0.6, -6.4, 1.5), (0.0, Y_GOL, 1.75)), (f0 - 1, (0.2, -6.9, 1.5), (0.0, Y_GOL, 1.8))]),
                      (28, [(f0, (-0.5, -5.4, 0.9), (0.0, Y_GOL, 2.2)), (f1 - 1, (-0.2, -5.0, 0.9), (0.0, Y_GOL, 2.3))]),
                      (28, [(f1, (-0.6, -3.1, 1.6), (0.0, -9.2, 1.1)), (fs - 1, (-0.7, -3.6, 1.5), (-0.1, -9.2, 1.0))]),
                      (26, [(fs, (-0.9, -5.3, 1.1), (-0.85, -9.5, 0.8)), (F(dur), (-1.0, -5.9, 0.95), (-0.95, -9.5, 0.75))])])
    temblor(cm, F(t["cuatro"]), 5, 0.035, 41)
    temblor(cm, fl, 8, 0.055, 42)


def s_semana(sc, dur):
    """Giroud en el podio, con guantes de oro."""
    t = T["semana"]
    p = giroud()
    fg = F(t["portero"])
    pod = _caja("podio", (0, -6.0, 0.3), (1.7, 1.2, 0.6), _mat("podio", (28, 38, 84), 0.4, 0.5), bisel=0.05)
    pod["solido"] = False
    numero("podio_n", "1", (0, -5.38, 0.3), 0.42, oro_m())
    l = Vector((0, -6.0, 0.6))
    de_pie(p, l, math.pi)
    p.expresion(1, "picaro")
    guantes(p, fg - 2, oro=True, s=3.0)
    palmas(p, F(0.4))
    palmas(p, fg - 3)
    p.expresion(fg - 3, "picaro")
    p.expresion(fg, "grito")
    fiesta(p, fg + 2, F(dur) + 4, l, math.pi, 0.12)
    confeti_desde((0, -6.2, 0), 2.4, 4.4, 140, fg, F(dur) + 24, 551)
    campo(brazos=0.55, botes=[(t["portero"], 99, 0.18)])
    cm = _planos(sc, [(32, [(1, (0.7, -2.4, 1.6), (0.0, -6.0, 1.95)), (fg - 3, (0.3, -2.8, 1.6), (0.0, -6.0, 2.0))]),
                      (28, [(fg - 2, (-0.6, -2.4, 1.0), (0.0, -6.0, 1.95)), (F(dur), (0.0, -2.0, 1.05), (0.0, -6.0, 2.0))])])
    temblor(cm, fg, 6, 0.045, 51)


def s_pele(sc, dur):
    """Cuatro balones, cuatro paradas; al final, un cero de oro."""
    t = T["pele"]
    fz = F(t["cero"]) - 2
    f1 = F(t["cuatro"]) - 2
    p = pele()
    q = Vector((0.0, Y_GOL + 0.6, 0))
    de_pie(p, q, math.pi)
    guantes(p, col=(150, 96, 50))
    p.expresion(1, "picaro")
    p.expresion(f1, "enfadado")
    jarras(p, F(0.25))
    guardia(p, f1)
    ini = F(t["cuatro"] + 0.1)
    paso = max(7, (fz - 4 - ini) // 4)
    for i, (x, z, s) in enumerate(((1.2, 1.8, 1), (-1.2, 1.2, -1), (1.15, 0.9, 1), (-1.2, 1.9, -1))):
        a = ini + i * paso
        b = a + max(4, paso - 4)
        key(p.root, a, location=q + Vector((0, 0, 0)), rotation_euler=(0, 0, math.pi))
        key(p.root, b, location=q + Vector((0.32 * s, 0, 0.18)), rotation_euler=(0, -0.32 * s, math.pi))
        alto = -1.15 - 0.55 * z
        ext, cer = (alto, 0.55 * s), (-0.9, 0.2 * s)
        p.pose(b, hips=(-0.1, 0.25), knees=(0.3, 0.5), shoulders=(ext, cer) if s > 0 else (cer, ext), elbows=(-0.15, -0.15))
        bl = balon((0, 0, 0), 0.17)
        bl.name = f"tiro{i}"
        fin = Vector((x, Y_GOL + 1.35, z))
        for f, pos in ((1, (x * 1.4, 4.0, -5)), (a - 1, (x * 1.4, 4.0, -5)), (a, (x * 1.3, -4.6, z + 0.3)), (b, fin),
                       (b + 7, (x * 2.6, -7.2, 0.6)), (b + 12, (x * 3.4, -6.4, 0.17))):
            key(bl, f, location=Vector(pos), rotation_euler=(0.4 * f, 0, 0))
    key(p.root, fz, location=q, rotation_euler=(0, 0, math.pi))
    p.expresion(fz, "feliz")
    jarras(p, fz + 5)
    n = numero("cero", "0", (0.0, Y_GOL + 0.2, 3.85), 1.7, oro_m())
    aparecer(n, fz + 2)
    confeti_desde((0, -9.6, 0), 2.6, 4.2, 100, fz + 2, F(dur) + 24, 561)
    campo(brazos=0.5, botes=[(t["cero"], 99, 0.18)])
    cm = _planos(sc, [(34, [(1, (0.6, -6.6, 1.5), (0.0, Y_GOL, 1.65)), (f1 - 1, (0.3, -7.0, 1.5), (0.0, Y_GOL, 1.65))]),
                      (25, [(f1, (0.4, -4.9, 1.2), (0.0, Y_GOL, 1.45)), (F(t["goles"]) - 1, (0.2, -5.2, 1.2), (0.0, Y_GOL, 1.45))]),
                      (25, [(F(t["goles"]), (-0.6, -5.0, 1.7), (0.0, Y_GOL, 1.45)), (fz - 1, (-0.4, -5.3, 1.6), (0.0, Y_GOL, 1.45))]),
                      (28, [(fz, (0.0, -5.6, 0.9), (0.0, Y_GOL, 2.35)), (F(dur), (0.0, -5.1, 0.9), (0.0, Y_GOL, 2.45))])])
    temblor(cm, fz + 4, 7, 0.05, 61)


def s_cierre(sc, dur):
    """Messi y Cristiano en la portería, con guantes que les quedan enormes; se miran y se encogen de hombros."""
    t = T["cierre"]
    a, b = messi(), cr7()
    fq = F(t["quien"])
    for p, s, col in ((a, 1, VERDE_G), (b, -1, (255, 120, 30))):
        l = Vector((0.82 * s, Y_GOL + 0.7, 0))
        de_pie(p, l, math.pi)
        guantes(p, col=col, s=3.0)
        p.expresion(1, "picaro")
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(F(t["cristiano"] + 0.3), 0.0, 0.0)
        p.cabeza(F(t["cristiano"] + 0.5), 0.5 * s, 0.0)
        p.cabeza(fq, 0.5 * s, 0.0)
        p.cabeza(fq + 5, 0.0, 0.0)
        p.expresion(fq + 4, "sorpresa" if s > 0 else "feliz")
        ft = F(t["messi"] if s > 0 else t["cristiano"])
        palmas(p, max(2, ft - 5))
        p.pose(ft + 3, shoulders=((-0.3, 1.9), (-0.3, -1.9)), elbows=(-0.7, -0.7))
        p.pose(ft + 9, shoulders=((-0.35, 1.0), (-0.35, -1.0)), elbows=(-1.2, -1.2))
        p.pose(fq + 5, shoulders=((-0.5, 0.6), (-0.5, -0.6)), elbows=(-1.5, -1.5))
        vida(p, dur, 5601 + s)
    campo(brazos=0.45, botes=[(t["quien"], 99, 0.14)])
    f1, f2 = F(t["cristiano"]) - 2, F(t["cristiano"] + 0.45)
    cm = _planos(sc, [(38, [(1, (1.05, -6.6, 1.5), (0.82, Y_GOL, 1.6)), (f1 - 1, (0.9, -7.0, 1.5), (0.82, Y_GOL, 1.6))]),
                      (38, [(f1, (-1.05, -6.4, 1.6), (-0.82, Y_GOL, 1.75)), (f2 - 1, (-0.9, -6.7, 1.6), (-0.82, Y_GOL, 1.75))]),
                      (26, [(f2, (0.2, -5.3, 1.3), (-0.05, Y_GOL, 1.65)), (F(dur), (0.0, -5.7, 1.3), (-0.05, Y_GOL, 1.7))])])
    temblor(cm, f1 + 1, 5, 0.03, 71)
    temblor(cm, fq + 4, 5, 0.03, 72)


ESCENAS = {"gancho": s_gancho, "kane": s_kane, "falta": s_falta, "giroud": s_giroud, "semana": s_semana, "pele": s_pele,
           "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡3 GOLES!", "amarillo", T["gancho"]["tres"], T["gancho"]["acabo"] - 0.1),
               ("¡DE PORTERO!", "amarillo", T["gancho"]["portero"], None)],
    "kane": [("¡ROJA!", "rojo", 0.2, 1.5), ("HARRY KANE", "blanco", T["kane"]["kane"], T["kane"]["guantes"] - 0.1),
             ("A LA PORTERÍA", "amarillo", T["kane"]["guantes"], None)],
    "falta": [("PRIMER TIRO", "blanco", 0.15, T["falta"]["escapa"] - 0.2), ("¡UY!", "rojo", T["falta"]["escapa"] + 0.1, None)],
    "giroud": [("GIROUD", "blanco", 0.15, T["giroud"]["minuto"] - 0.1), ("MINUTO 104", "amarillo", T["giroud"]["cuatro"], T["giroud"]["lanza"] - 0.2),
               ("¡PARADÓN!", "amarillo", T["giroud"]["salva"], None)],
    "semana": [("PORTERO DE LA SEMANA", "amarillo", T["semana"]["portero"], None)],
    "pele": [("¿Y PELÉ?", "blanco", 0.15, T["pele"]["cuatro"] - 0.1), ("4 PARTIDOS", "blanco", T["pele"]["cuatro"], T["pele"]["goles"]),
             ("0 GOLES", "amarillo", T["pele"]["cero"], None)],
    "cierre": [("¿MESSI", "blanco", T["cierre"]["messi"], T["cierre"]["cristiano"] - 0.1),
               ("O CRISTIANO?", "blanco", T["cierre"]["cristiano"], T["cierre"]["quien"] - 0.1),
               ("¿A QUIÉN PONES?", "amarillo", T["cierre"]["quien"], None)],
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
