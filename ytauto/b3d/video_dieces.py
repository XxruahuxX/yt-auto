"""«¿Y si Messi y Maradona jugaran en el mismo equipo?»: comedia con dos dieces.

Escenas: gancho (los dos de frente), diez (el 1 y el 0), guarda (Diego, guardaespaldas), bus (el balón pasa por debajo del autobús) y
cierre (una copa cada uno y empiezan a llover más; enlaza con el gancho).

Dato: Maradona ganó el Mundial de 1986 y Messi el de 2022, los dos de capitanes y con el 10.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_dieces SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_dieces --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/174_messi_maradona.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(messi=0.39, maradona=0.71, mismo=1.65, equipo=1.81),
    "diez": dict(diez=0.27, medias=0.89, uno=1.79, cero=2.55),
    "guarda": dict(pegan=0.23, leo=0.53, contesta=1.11, diego=1.45),
    "bus": dict(aparca=0.47, autobus=1.11, no=1.71),
    "cierre": dict(mundial=0.27, uno=0.63, cuantos=1.21, juntos=1.89),
}

CELESTE, BLANCO, ROJO = (120, 185, 235), (245, 245, 250), (206, 28, 40)

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import cube, key, pivot
    from .escenario import balon, cesped, cielo
    from .famosos import MARADONA, MESSI, barba, rayas
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_iberia import _mat, de_pie
    from .video_madrid import porteria
    from .video_maldicion import confeti_desde, copa_mundo, temblor
    from .video_penalti import FPS, F, chute
    from .video_temblor import _alto, _cilindro, jarras, manos_cabeza

OUT = "/tmp"
Y = -6.0
R_BAL = 0.17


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
    vt.publico([CELESTE, BLANCO, CELESTE, BLANCO, (250, 206, 60), CELESTE, BLANCO, CELESTE], ((70, 120, 180), (96, 150, 206), (58, 100, 156)),
               brazos=brazos, botes=list(botes))


def _dorsal(p):
    """Número azul marino: el celeste se pierde sobre las rayas."""
    for lado in ("d", "p"):
        o = bpy.data.objects.get(f"{p.n}_num{lado}")
        if o:
            o.data.materials[0] = _mat("dorsal_m", (20, 30, 70), 0.5, 0.2)
    return p


def messi():
    return _alto(_dorsal(MESSI("messi")), 1.70)


def diego():
    return _alto(_dorsal(MARADONA("diego")), 1.65)


def con_numero(quien, num):
    """Messi o Maradona con otro dorsal."""
    if quien == "messi":
        p = Personaje("messi", kit=BLANCO, num=num, pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158), ojos=(80, 55, 30),
                      pantalon=(22, 22, 30), medias=BLANCO, ribete=CELESTE).build()
        barba(p, (102, 66, 38), densa=True)
    else:
        p = Personaje("diego", kit=BLANCO, num=num, pelo="rizos", pelo_col=(16, 12, 10), piel=(214, 164, 124), ojos=(40, 26, 16),
                      pantalon=(22, 22, 30), medias=BLANCO, ribete=CELESTE).build()
    rayas(p, BLANCO, CELESTE, n=15)
    return _alto(_dorsal(p), 1.70 if quien == "messi" else 1.65)


def rival(n="rival", num="4", alto=1.84):
    p = Personaje(n, kit=ROJO, num=num, pelo="rapado", pelo_col=(60, 40, 26), piel=(238, 198, 168), ojos=(70, 100, 130), pantalon=BLANCO,
                  medias=ROJO, ribete=BLANCO).build()
    return _alto(p, alto)


def pelota(claves):
    b = balon((0, 0, 0), R_BAL)
    b.name = "pelota"
    for f, q in claves:
        key(b, f, location=Vector(q), rotation_euler=(-f * 0.35, 0, f * 0.12))
    return b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Los dos con el 10; cae un balón entre ellos, se miran y se abrazan."""
    t = T["gancho"]
    fm = F(t["mismo"])
    a, b = messi(), diego()
    for p, s, w in ((a, 1, "messi"), (b, -1, "maradona")):
        de_pie(p, (0.68 * s, Y, 0), math.pi)
        p.expresion(1, "sorpresa")
        p.cabeza(1, 0.35 * s, -0.3)
        p.cabeza(10, 0.4 * s, 0.25)
        f = F(t[w])
        p.cabeza(f, 0.0, 0.0)
        p.expresion(f, "picaro")
        jarras(p, 1)
        jarras(p, fm - 6)
        p.cabeza(fm - 5, 0.0, 0.0)
        p.cabeza(fm, 0.7 * s, 0.0)
        p.expresion(fm + 2, "feliz")
        p.place((0.68 * s, Y, 0), math.pi, fm - 4)
        p.place((0.53 * s, Y, 0), math.pi, fm + 5)          # se tocan las cabezas, no se meten una en otra
        fuera, dentro = (-0.2, 2.3 * s), (0.15, -1.35 * s)      # brazo por el hombro y puño arriba
        for i, ff in enumerate(range(fm + 5, F(dur) + 6, 6)):
            q = 0.2 if i % 2 else 0.0
            f1 = (fuera[0], fuera[1] + q * s)
            p.pose(ff, shoulders=(f1, dentro) if s > 0 else (dentro, f1), elbows=(-0.1, -0.1))
        p.cabeza(fm + 9, 0.0, 0.0)
    pelota([(1, (0, Y + 0.45, 2.75)), (10, (0, Y + 0.45, R_BAL)), (17, (0, Y + 0.45, 0.95)), (24, (0, Y + 0.45, R_BAL)), (29, (0, Y + 0.45, 0.45)),
            (34, (0, Y + 0.45, R_BAL)), (F(dur) + 3, (0, Y + 0.45, R_BAL))])
    campo(botes=[(t["mismo"], 99, 0.35)])
    cm = _planos(sc, [(28, [(1, (0.3, -2.5, 1.3), (0.0, Y, 1.55)), (F(dur), (-0.1, -2.7, 1.3), (0.0, Y, 1.5))])])
    temblor(cm, fm + 5, 5, 0.025, 11)


def s_diez(sc, dur):
    """De espaldas, con el 1 y el 0: dan un paso, se juntan y forman el 10; miran a la cámara por encima del hombro."""
    t = T["diez"]
    fj = F(t["cero"]) + 4
    a, b = con_numero("messi", "1"), con_numero("diego", "0")
    for p, s, w in ((a, 1, "uno"), (b, -1, "cero")):
        fw = F(t[w])
        x0, x1 = 0.82 * s, 0.46 * s
        de_pie(p, (x0, Y, 0), 0.0)
        p.cabeza(1, 0.0, 0.0)
        p.place((x0, Y, 0), 0.0, fw - 6)
        p.place(((x0 + x1) / 2, Y, 0.14), 0.0, fw - 2)    # saltito de lado
        p.place((x1, Y, 0), 0.0, fw + 3)
        p.expresion(1, "picaro")
        ab = 0.9
        p.pose(fw - 2, shoulders=((0.1, ab), (0.1, -ab)), elbows=(-0.3, -0.3))
        p.reposo(fw + 5)
        p.cabeza(fj, 0.0, 0.0)
        p.cabeza(fj + 6, 1.25 * s, 0.0)
        p.pose(fj + 9, shoulders=((0.05, 0.12), (0.5, -1.7)) if s < 0 else ((0.5, 1.7), (0.05, -0.12)), elbows=(-0.2, -0.2))
    campo(botes=[(t["cero"], 99, 0.3)])
    cm = _planos(sc, [(30, [(1, (0.25, -2.4, 1.2), (0.0, Y, 1.4)), (fj, (0.0, -2.75, 1.2), (0.0, Y, 1.35)), (F(dur), (0.0, -2.9, 1.2), (0.0, Y, 1.35))])])
    temblor(cm, fj - 1, 5, 0.03, 21)


def s_guarda(sc, dur):
    """Un defensa barre a Messi; llega Diego, remangado, y el defensa sale corriendo con Diego detrás."""
    t = T["guarda"]
    fg = F(t["pegan"] + 0.2)
    fd, fh = F(t["contesta"]), F(t["diego"])
    a, r, b = messi(), rival(), diego()
    # Messi: controla, vuela y cae sentado
    a.correr(1, fg, (0.95, Y - 0.9, 0), (0.3, Y, 0), math.pi - 0.3)
    a.expresion(1, "feliz")
    a.expresion(fg, "dolor")
    for df, x, z, g in ((2, 0.34, 0.3, -0.35), (6, 0.5, 0.5, -0.6), (11, 0.72, 0.0, -0.25), (14, 0.78, -0.47, 0.0), (17, 0.78, -0.4, 0.0), (20, 0.78, -0.47, 0.0)):
        key(a.root, fg + df, location=Vector((x, Y + 0.1, z)), rotation_euler=(0, g, math.pi - 0.15))
    a.pose(fg + 2, hips=(-0.4, -0.9), knees=(0.6, 0.4), shoulders=((-0.5, 1.6), (-0.5, -1.6)), elbows=(-0.2, -0.2))
    a.pose(fg + 13, hips=(-1.45, -1.5), knees=(0.1, 0.3), shoulders=((0.5, 0.45), (0.5, -0.45)), elbows=(-0.1, -0.1), lean=-0.1)
    a.cabeza(fg + 8, 0.0, 0.0)
    a.cabeza(fd + 6, 0.0, 0.0)
    a.cabeza(fd + 12, 0.8, -0.1)                          # mira la persecución
    a.expresion(fd + 10, "feliz")
    # el defensa: entrada con los pies por delante; luego huye
    yaw = math.pi / 2 + 0.35
    for f, x in ((1, -2.2), (fg, -0.35), (fg + 8, -0.62), (fd + 2, -0.66)):
        key(r.root, f, location=Vector((x, Y + 0.15, -0.46)), rotation_euler=(0, 0, yaw))
    r.pose(1, hips=(-1.5, -1.2), knees=(0.1, 0.9), shoulders=((0.6, 0.6), (0.6, -0.6)), elbows=(-0.2, -0.2), lean=-0.35)
    r.pose(fd + 2, hips=(-1.5, -1.2), knees=(0.1, 0.9), shoulders=((0.6, 0.6), (0.6, -0.6)), elbows=(-0.2, -0.2), lean=-0.25)
    r.expresion(1, "enfadado")
    r.cabeza(1, 0.0, 0.0)
    r.cabeza(fd - 2, 0.0, 0.0)
    r.expresion(fd, "sorpresa")
    r.cabeza(fd + 2, 0.0, -0.25)
    key(r.root, fd + 7, location=Vector((-0.75, Y + 0.15, 0.1)), rotation_euler=(0, 0, math.pi))
    r.correr(fd + 9, F(dur) + 6, (-0.85, Y + 0.2, 0), (-3.9, Y + 0.9, 0), -math.pi / 2 - 0.45 + 2 * math.pi, pasos_s=3.6)
    r.cabeza(fd + 9, 0.0, 0.0)
    r.expresion(fd + 8, "grito")
    # Diego: entra por detrás de Messi, puños en alto
    b.expresion(1, "enfadado")
    b.place((2.6, Y - 1.25, 0), math.pi / 2 + math.pi, 1)
    b.correr(fd - 12, fd + 4, (2.6, Y - 1.25, 0), (0.02, Y - 0.62, 0), -math.pi / 2 + 2 * math.pi, pasos_s=3.4)
    b.place((0.0, Y - 0.5, 0), math.pi + 0.7, fd + 7)
    b.pose(fd + 7, shoulders=((-0.3, 2.4), (-1.3, -0.1)), elbows=(-0.7, -0.6), lean=0.12)
    b.pose(fd + 11, shoulders=((-0.3, 2.1), (-1.4, -0.1)), elbows=(-1.0, -0.4), lean=0.18)
    b.correr(fd + 13, F(dur) + 6, (0.0, Y - 0.5, 0), (-2.4, Y + 0.65, 0), -math.pi / 2 - 0.4 + 2 * math.pi, pasos_s=3.6)
    b.expresion(fh, "grito")
    pelota([(1, (0.7, Y - 0.4, R_BAL)), (fg, (0.15, Y + 0.55, R_BAL)), (fg + 8, (0.7, Y + 1.1, 0.6)), (fg + 16, (1.0, Y + 1.0, R_BAL)), (F(dur) + 3, (1.05, Y + 1.0, R_BAL))])
    campo()
    cm = _planos(sc, [(28, [(1, (0.35, -1.75, 1.3), (0.12, Y, 1.3)), (F(dur), (-0.05, -1.9, 1.3), (0.05, Y, 1.3))])])
    temblor(cm, fg, 7, 0.045, 31)


def autobus_rojo(x0, y, claves):
    r = pivot("bus", (0, 0, 0))
    roj, bla, vid = _mat("bus_r", ROJO, 0.3, 0.7), _mat("bus_b", (250, 250, 252), 0.35, 0.5), _mat("bus_v", (34, 50, 78), 0.1, 1.0)
    cube("bus_caja", (0, 0, 1.62), (2.35, 0.75, 0.98), roj, r, bevel=0.12)
    cube("bus_franja", (0, 0, 0.98), (2.38, 0.78, 0.1), bla, r, bevel=0.02)
    for i in range(5):
        cube(f"bus_w{i}", (-1.72 + 0.86 * i, 0.76, 1.98), (0.36, 0.015, 0.34), vid, r, bevel=0.03)
    cube("bus_techo", (0, 0, 2.62), (2.1, 0.6, 0.05), bla, r, bevel=0.02)
    goma, lla = _mat("rueda_m", (28, 28, 32), 0.7, 0.1), _mat("llanta_m", (212, 216, 224), 0.3, 0.6)
    for i, x in enumerate((-1.6, 1.6)):
        for sy in (-1, 1):
            _cilindro(f"rueda{i}{sy}", (x, sy * 0.45, 0.42), (x, sy * 0.74, 0.42), 0.42, goma, r, verts=32)
            _cilindro(f"llanta{i}{sy}", (x, sy * 0.6, 0.42), (x, sy * 0.76, 0.42), 0.2, lla, r, verts=24)
    for f, x in claves:
        key(r, f, location=Vector((x0 + x, y, 0)))
    return r


def s_bus(sc, dur):
    """El autobús frena delante de la portería; Diego la pasa por debajo y es gol; el portero, en el techo, no se lo cree."""
    t = T["bus"]
    yg = Y - 3.4
    fa, fk = F(t["autobus"] - 0.25), F(t["no"] - 0.2)
    porteria(yg, a=2.5, h=3.2)
    autobus_rojo(0.0, yg + 1.15, ((1, -4.6), (fa - 6, -0.5), (fa, 0.16), (fa + 4, -0.05), (fa + 7, 0.0), (F(dur) + 3, 0.0)))
    g = _alto(Personaje("gk", kit=(250, 206, 60), num="1", pelo="raya", pelo_col=(50, 34, 22), piel=(238, 198, 168), ojos=(60, 42, 26),
                        pantalon=(30, 30, 36), medias=(250, 206, 60), guantes=True).build(), 1.8)
    for f, x in ((1, -4.6), (fa - 6, -0.5), (fa, 0.16), (fa + 4, -0.05), (fa + 7, 0.0), (F(dur) + 3, 0.0)):
        g.place((x - 0.2, yg + 1.15, 2.68), math.pi, f)
    g.expresion(1, "picaro")
    jarras(g, 1)
    jarras(g, fk + 5)
    g.cabeza(1, 0.0, 0.15)
    g.expresion(fk + 6, "sorpresa")
    manos_cabeza(g, fk + 11)
    g.cabeza(fk + 9, 0.0, 0.45)
    a, b = messi(), diego()
    de_pie(a, (1.0, Y + 0.9, 0), 0.35)
    a.expresion(1, "picaro")
    a.cabeza(1, 0.0, -0.1)
    a.cabeza(fk + 6, 0.0, -0.1)
    a.place((1.0, Y + 0.9, 0), 0.35, fk + 6)
    a.place((0.9, Y + 0.95, 0), math.pi + 0.35, fk + 13)
    a.expresion(fk + 10, "grito")
    a.cabeza(fk + 12, 0.0, 0.0)
    a.pose(fk + 13, shoulders=((-0.2, 2.4), (-0.2, -2.4)), elbows=(-0.15, -0.15))
    chute(b, fk - 3, (-0.55, Y + 0.7, 0), -0.1)
    b.place((-0.55, Y + 0.7, 0), -0.1, 1)
    b.reposo(1)
    b.reposo(fk - 8)
    b.expresion(1, "picaro")
    b.place((-0.55, Y + 0.7, 0), -0.1, fk + 9)
    b.place((-0.6, Y + 0.75, 0), math.pi - 0.3, fk + 16)
    b.pose(fk + 17, shoulders=((-0.2, 2.4), (-0.2, -2.4)), elbows=(-0.15, -0.15))
    b.expresion(fk + 12, "grito")
    pelota([(1, (-0.3, Y + 0.3, R_BAL)), (fk, (-0.3, Y + 0.3, R_BAL)), (fk + 6, (-0.05, yg + 1.6, 0.25)), (fk + 9, (0.0, yg + 0.2, 0.3)), (fk + 11, (0.0, yg - 1.1, 0.45)),
            (fk + 16, (0.0, yg - 0.9, R_BAL)), (F(dur) + 3, (0.0, yg - 0.8, R_BAL))])
    campo(botes=[(t["no"] + 0.3, 99, 0.35)])
    confeti_desde((0, yg + 0.6, 0), 2.6, 4.8, 90, fk + 10, F(dur) + 24, 741)
    cm = _planos(sc, [(26, [(1, (0.35, -0.6, 1.9), (0.0, Y - 0.8, 1.85)), (F(dur), (-0.1, -0.9, 1.8), (0.0, Y - 0.8, 1.85))])])
    temblor(cm, fa, 7, 0.04, 41)
    temblor(cm, fk + 10, 6, 0.03, 42)


def s_cierre(sc, dur):
    """Cada uno levanta su copa; en «cuántos» empiezan a caer más alrededor. Acaban mirando arriba: cae el balón del gancho."""
    t = T["cierre"]
    fm, fc = F(t["mundial"]), F(t["cuantos"])
    a, b = messi(), diego()
    for p, s in ((a, 1), (b, -1)):
        x = 0.68 * s
        de_pie(p, (x, Y, 0), math.pi)
        p.expresion(1, "feliz")
        p.pose(1, shoulders=((-0.8, -0.1), (-0.8, 0.1)), elbows=(-0.7, -0.7))
        for i, f in enumerate(range(fm + 4, fc, 7)):
            q = 0.12 if i % 2 else 0.0
            p.pose(f, shoulders=((-2.55 - q, 0.12), (-2.55 - q, -0.12)), elbows=(-0.25, -0.25))
        p.expresion(fm + 3, "grito")
        copa = copa_mundo(f"copa{s}", (x, Y + 0.42, 1.12), 0.95)
        for f, y, z in ((1, Y + 0.46, 0.82), (fm, Y + 0.46, 0.82), (fm + 4, Y + 0.3, 2.28), (fc - 2, Y + 0.3, 2.28), (fc + 6, Y + 0.46, 0.82), (F(dur) + 3, Y + 0.46, 0.82)):
            key(copa, f, location=Vector((x, y, z)))
        p.pose(fc + 6, shoulders=((-0.8, -0.1), (-0.8, 0.1)), elbows=(-0.7, -0.7))
        p.expresion(fc + 5, "sorpresa")
        p.cabeza(fc - 3, 0.0, 0.0)
        p.cabeza(fc + 4, 0.2 * s, -0.4)
        p.cabeza(F(t["juntos"]) - 4, -0.3 * s, 0.1)
        p.cabeza(F(t["juntos"]) + 4, 0.0, 0.0)
        p.cabeza(F(dur) - 5, 0.0, 0.0)
        p.cabeza(F(dur) + 1, 0.35 * s, -0.3)              # miran el balón que cae en el gancho
    rng = random.Random(8622)
    sitios = [(1.35, 0.55), (-1.35, 0.6), (0.0, 0.75), (1.45, -0.55), (-1.45, -0.5), (0.68, 0.95), (-0.68, 0.95), (0.0, -0.7), (1.1, 1.25), (-1.1, 1.25), (0.32, 1.35), (-0.36, 1.35)]
    for i, (x, dy) in enumerate(sitios):
        c = copa_mundo(f"lluvia{i}", (0, 0, 0), 0.8)
        f0 = fc + 2 * i
        q = Vector((x, Y + dy, 0.02))
        for f, z in ((1, 6.0), (f0, 6.0), (f0 + 8, 0.0), (f0 + 10, 0.1), (f0 + 12, 0.0)):
            key(c, f, location=q + Vector((0, 0, z)), rotation_euler=(0.0, 0.0, rng.uniform(-0.4, 0.4)))
    campo(brazos=0.6, botes=[(t["mundial"], 99, 0.3)])
    cm = _planos(sc, [(28, [(1, (-0.15, -2.35, 1.35), (0.0, Y, 1.55)), (F(dur), (0.25, -2.25, 1.35), (0.0, Y, 1.5))])])
    for k in range(4):
        temblor(cm, fc + 8 + 6 * k, 3, 0.02, 51 + k)


ESCENAS = {"gancho": s_gancho, "diez": s_diez, "guarda": s_guarda, "bus": s_bus, "cierre": s_cierre}
TOMAS = {"bus": [(0.0, 1.22, "base"), (1.22, 1.6, "pie", "diego"), (1.6, 9.0, "base")],   # el frenazo se tiene que ver
         "cierre": [(1.25, 1.95, "picado", "messi")],                     # las copas que caen alrededor, desde arriba
         "diez": [],                                                      # el 1 y el 0 se leen juntos
         "gancho": [(0.3, 0.72, "corto", "messi"), (0.72, 1.35, "corto", "diego"), (1.35, 9.0, "base")]}   # cada nombre, su cara; el abrazo, entero
ROTULOS = {
    "gancho": [("DOS DIECES", "amarillo", T["gancho"]["mismo"], None)],
    "diez": [("1 + 0 = 10", "amarillo", T["diez"]["cero"] + 0.15, None)],
    "guarda": [("¡FALTA!", "rojo", T["guarda"]["pegan"] + 0.2, T["guarda"]["contesta"] - 0.12), ("¡CORRE!", "amarillo", T["guarda"]["diego"], None)],
    "bus": [("AUTOBÚS", "rojo", T["bus"]["autobus"] - 0.2, T["bus"]["no"] - 0.12), ("¡POR DEBAJO!", "amarillo", T["bus"]["no"] + 0.15, None)],
    "cierre": [("1986 Y 2022", "blanco", T["cierre"]["mundial"], T["cierre"]["cuantos"] - 0.12), ("¿CUÁNTOS?", "amarillo", T["cierre"]["cuantos"], None)],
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
