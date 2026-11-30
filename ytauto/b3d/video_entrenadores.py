"""«Todos hemos tenido un ENTRENADOR así…» Tipos de entrenador con caricaturas (parodia).
Uso: python -m ytauto.b3d.video_entrenadores SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]
Escenario: el estadio girado (portería y grada llena detrás); los personajes miran a cámara (-Y)."""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import apoyar_pies, cube, key, mat, srgb
from .famosos import FAMOSOS
from .personaje import Personaje
from .pulido import finalizar
from .video_penalti import FPS, F, brazos_cruzados, camera, jarras, vida

BANCO_Y = 4.0


def crack(k):
    return FAMOSOS[k]()


def jugador(n, kit=(40, 110, 215), num="8", pelo="pinchos", pc=(48, 32, 22), piel=(240, 200, 170)):
    return Personaje(n, kit=kit, num=num, pelo=pelo, pelo_col=pc, piel=piel).build()


def arbitro(n="arb"):
    return Personaje(n, kit=(24, 24, 28), num="", pelo="rapado", pelo_col=(30, 24, 20), piel=(236, 196, 166),
                     pantalon=(24, 24, 28), medias=(24, 24, 28), ribete=(250, 210, 0)).build()


def banco(y=BANCO_Y, largo=3.0):
    madera = mat("banco_m", srgb(40, 120, 200), 0.5)
    metal = mat("banco_metal", srgb(150, 150, 156), 0.35)
    cube("banco", (0, y, 0.44), (largo, 0.22, 0.035), madera, bevel=0.01)
    cube("banco_resp", (0, y + 0.22, 0.75), (largo, 0.03, 0.28), madera, bevel=0.01)
    for x in (-largo + 0.2, 0, largo - 0.2):
        cube(f"banco_pata{x}", (x, y, 0.21), (0.04, 0.18, 0.21), metal)


def pizarra(loc=(0.9, 1.2, 0)):
    """Pizarra táctica en caballete con flechas y crucecitas por todas partes."""
    x, y, _ = loc
    blanco = mat("pizarra_m", srgb(245, 245, 240), 0.35)
    marco = mat("pizarra_marco", srgb(60, 60, 66), 0.4)
    rojo = mat("tiza_roja", srgb(220, 30, 40), 0.5)
    azul = mat("tiza_azul", srgb(30, 70, 200), 0.5)
    cube("pizarra", (x, y, 1.35), (0.75, 0.02, 0.5), blanco)
    cube("pizarra_borde", (x, y + 0.01, 1.35), (0.79, 0.015, 0.54), marco)
    for sx in (-1, 1):
        cube(f"pizarra_pata{sx}", (x + sx * 0.55, y + 0.05, 0.45), (0.025, 0.025, 0.45), marco)
    import random
    rng = random.Random(3)
    for i in range(26):
        cx, cz = x + rng.uniform(-0.62, 0.62), 1.35 + rng.uniform(-0.38, 0.38)
        ang = rng.uniform(0, math.pi)
        o = cube(f"flecha{i}", (cx, y - 0.025, cz), (rng.uniform(0.08, 0.22), 0.004, 0.008), azul if i % 3 else rojo)
        o.rotation_euler = (0, ang, 0)
    for i in range(8):
        cx, cz = x + rng.uniform(-0.6, 0.6), 1.35 + rng.uniform(-0.35, 0.35)
        for a in (0.785, -0.785):
            o = cube(f"cruz{i}_{a}", (cx, y - 0.026, cz), (0.04, 0.004, 0.008), rojo)
            o.rotation_euler = (0, a, 0)


def senalar(p, f, lado="R", alto=0.0):
    """Brazo estirado señalando al frente (alto > 0: hacia arriba)."""
    sh = ((-1.4 - alto, 0.2), (0.05, -0.12)) if lado == "L" else ((0.05, 0.12), (-1.4 - alto, -0.2))
    el = (-0.1, -0.2) if lado == "L" else (-0.2, -0.1)
    p.pose(f, shoulders=sh, elbows=el)


def saltos(p, f0, f1, loc, yaw=0.0, cada=10, alto=0.12):
    """Saltos de calentamiento (jumping jacks)."""
    for i, f in enumerate(range(f0, f1, cada)):
        arriba = i % 2 == 0
        p.place((loc[0], loc[1], alto if arriba else 0.0), yaw, f + cada // 2)
        p.place(tuple(loc), yaw, f)
        if arriba:
            p.pose(f + cada // 2, hips=(0, 0), knees=(0.1, 0.1), shoulders=((0.0, 2.7), (0.0, -2.7)), elbows=(0, 0))
        else:
            p.reposo(f + cada // 2)


# ------------------------------------------------------------------ escenas
def s_simeone(sc, dur):
    estadio_lleno()
    si = crack("simeone")
    j1, j2 = jugador("j1"), jugador("j2", kit=(40, 110, 215), num="10", pelo="rizos", pc=(20, 14, 10),
                                         piel=(170, 110, 75))
    # los jugadores pasean al fondo, sin prisa
    j1.correr(1, F(dur), (-2.6, 5.0, 0), (-1.2, 5.0, 0), yaw=math.pi / 2, pasos_s=1.4, amp=0.35)
    j2.correr(1, F(dur), (2.4, 5.6, 0), (1.3, 5.6, 0), yaw=-math.pi / 2, pasos_s=1.4, amp=0.35)
    j1.expresion(1, "neutral")
    j2.expresion(1, "neutral")
    # Simeone va y viene por la banda a toda velocidad, gritando y moviendo los brazos
    si.expresion(1, "grito")
    xs = (-1.25, 1.25)
    t, i = 0.0, 0
    while t < dur - 0.2:
        t1 = min(dur, t + 0.9)
        a, b = xs[i % 2], xs[(i + 1) % 2]
        si.correr(F(t), F(t1) - 1, (a, 1.6, 0), (b, 1.6, 0), yaw=(math.pi / 2 if b > a else -math.pi / 2),
                  pasos_s=3.4, amp=1.0)
        i += 1
        t = t1
    for f in range(1, F(dur), 6):                            # aspavientos encima de la carrera
        s = 1 if (f // 6) % 2 else -1
        key(si.sh["L"], f, rotation_euler=(-1.0 - 0.8 * s, 0.6, 0))
        key(si.sh["R"], f, rotation_euler=(-1.0 + 0.8 * s, -0.6, 0))
    vida(si, dur, 600)
    vida(j1, dur, 601)
    vida(j2, dur, 602)
    camera(sc, "c1", 0, dur, (0.0, -2.6, 1.45), (0.0, -2.2, 1.45), (0, 2.4, 1.15), lens=20)


def s_guardiola(sc, dur):
    estadio_lleno()
    pizarra((0.55, 1.6, 0))
    gu = crack("guardiola")
    j = jugador("j1")
    gu.place((-0.45, 1.3, 0), math.radians(35), 1)
    gu.reposo(1)
    gu.expresion(1, "enfadado")
    for i, f in enumerate(range(1, F(dur), 9)):              # explica señalando la pizarra sin parar
        gu.pose(f, shoulders=((0.05, 0.12), (-1.3 - 0.25 * (i % 2), -0.5)), elbows=(-0.3, -0.15 - 0.2 * (i % 2)))
        gu.cabeza(f, 0.15 * (1 if i % 2 else -1), 0, 0)
    j.place((-0.85, 0.3, 0), math.radians(160), 1)
    j.reposo(1)
    j.expresion(1, "neutral")
    # el jugador se va durmiendo
    j.cabeza(F(dur * 0.35), 0, -0.25, 0.1)
    C1.ojos_cerrados(j, F(dur * 0.4))
    j.cabeza(F(dur * 0.55), 0, -0.45, 0.2)
    rotulo("txt_banda", "SAQUE\nDE BANDA", (0.55, 1.5, 2.25), F(dur * 0.62), size=0.22, col=(255, 210, 0))
    gu.expresion(F(dur * 0.62), "feliz")
    vida(gu, dur, 610)
    camera(sc, "c1", 0, dur, (-0.55, -2.0, 1.6), (-0.45, -1.6, 1.6), (0.0, 1.1, 1.4), lens=22)


def s_mourinho(sc, dur):
    estadio_lleno()
    mo, ar = crack("mourinho"), arbitro()
    j1, j2 = jugador("j1"), jugador("j2", num="5", pelo="raya", pc=(190, 120, 50))
    saltos(j1, 1, F(dur), (-2.2, 5.2, 0))
    saltos(j2, 4, F(dur), (2.0, 5.6, 0))
    ar.place((0.55, 1.6, 0), math.radians(-80), 1)
    ar.reposo(1)
    ar.expresion(1, "neutral")
    brazos_cruzados(ar, F(0.3))
    mo.place((-0.55, 1.6, 0), math.radians(80), 1)
    mo.expresion(1, "enfadado")
    for i, f in enumerate(range(1, F(dur), 7)):             # discute: dedo al frente, manos abiertas
        if i % 2:
            mo.pose(f, shoulders=((0.05, 0.12), (-1.45, -0.15)), elbows=(-0.2, -0.1), lean=0.12)
        else:
            mo.pose(f, shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4), lean=0.05)
        mo.expresion(f, "grito" if i % 2 else "enfadado")
    ar.cabeza(F(dur * 0.6), 0, 0.05, 0.15)
    ar.expresion(F(dur * 0.6), "triste")
    vida(mo, dur, 620)
    vida(ar, dur, 621)
    camera(sc, "c1", 0, dur, (0.3, -1.4, 1.65), (0.2, -1.1, 1.65), (0.0, 1.6, 1.5), lens=26)


def s_klopp(sc, dur):
    estadio_lleno()
    kl = crack("klopp")
    j = jugador("j1", num="11", pelo="rizos", pc=(20, 14, 10), piel=(170, 110, 75))
    j.place((0.35, 1.6, 0), math.radians(-90), 1)
    j.reposo(1)
    j.expresion(1, "feliz")
    kl.expresion(1, "feliz")
    fa = F(0.7)
    kl.correr(1, fa - 2, (-1.8, 1.6, 0), (-0.25, 1.6, 0), yaw=-math.pi / 2 + math.pi, pasos_s=2.6, amp=0.8)
    kl.place((-0.25, 1.6, 0), -math.pi / 2 + math.pi, fa)
    # abrazo: brazos rodeando y le levanta del suelo
    kl.pose(fa, shoulders=((-1.5, 0.3), (-1.5, -0.3)), elbows=(-1.3, -1.3), lean=-0.05)
    kl.pose(fa + 6, shoulders=((-1.4, 0.15), (-1.4, -0.15)), elbows=(-1.6, -1.6), lean=-0.1)
    kl.expresion(fa + 2, "grito")
    j.expresion(fa + 3, "sorpresa")
    j.place((0.35, 1.6, 0), math.radians(-90), fa + 3)
    for k, f in enumerate(range(fa + 8, F(dur), 6)):
        z = 0.38 + 0.05 * math.sin(k * 1.3)
        j.place((0.33, 1.6, z), math.radians(-90) + 0.08 * math.sin(k), f)
        j.pose(f, hips=(0.2 * math.sin(k * 2.1), -0.2 * math.sin(k * 2.1)), knees=(0.5, 0.5),
               shoulders=((0.1, 0.9), (0.1, -0.9)), elbows=(-0.2, -0.2))
        kl.place((-0.25, 1.6, 0), math.pi / 2 + 0.08 * math.sin(k), f)
    vida(kl, dur, 630)
    vida(j, dur, 631)
    camera(sc, "c1", 0, dur, (0.2, -1.6, 1.4), (0.1, -1.25, 1.5), (0.0, 1.6, 1.4), lens=26)


def s_ancelotti(sc, dur):
    estadio_lleno()
    an = crack("ancelotti")
    js = [jugador(f"j{i}", num=str(5 + i), pelo=("pinchos", "raya", "rizos")[i], pc=((48, 32, 22), (190, 120, 50),
                                                                                    (20, 14, 10))[i]) for i in range(3)]
    an.place((0.0, 1.4, 0), 0, 1)
    an.reposo(1)
    brazos_cruzados(an, 1)
    an.expresion(1, "neutral")
    fc = F(dur * 0.45)
    an.expresion(fc, "picaro")                              # una ceja arriba
    an.cabeza(fc, 0.0, -0.05, 0.08)
    for i, j in enumerate(js):
        x = (-1.6, 1.5, -0.4)[i]
        j.place((x, 4.6, 0), 0, 1)
        j.reposo(1)
        j.expresion(1, "neutral")
        j.expresion(fc + 4 + i, "sorpresa")
        # al ver la ceja, salen corriendo a entrenar
        j.correr(fc + 8 + 2 * i, F(dur), (x, 4.6, 0), (x + (3.0 if x > 0 else -3.0), 7.5, 0),
                 yaw=math.atan2(3.0 if x > 0 else -3.0, -2.9), pasos_s=3.2, arranque=0.15)
        vida(j, dur, 641 + i)
    vida(an, dur, 640)
    camera(sc, "c1", 0, dur * 0.45, (0.0, -0.9, 1.55), (0.0, -0.7, 1.55), (0.0, 1.4, 1.5), lens=34)
    camera(sc, "c2", dur * 0.45, dur, (0.6, -1.8, 1.7), (0.5, -2.2, 1.8), (0.0, 2.6, 1.3), lens=22)


def s_cierre(sc, dur):
    estadio_lleno()
    orden = ("simeone", "mourinho", "guardiola", "klopp", "ancelotti")
    cs = {k: crack(k) for k in orden}
    for i, (k, p) in enumerate(cs.items()):
        x = -2.4 + 1.2 * i
        p.place((x, BANCO_Y - 0.6, 0), 0, 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        vida(p, dur, 650 + i)
    fa = F(0.5)
    # Simeone de pie dando saltos
    si = cs["simeone"]
    x = -2.4
    for k, f in enumerate(range(fa, F(dur), 6)):
        si.place((x, BANCO_Y - 0.6, 0.15 if k % 2 else 0.0), 0, f)
        si.pose(f, shoulders=((-0.3, 2.4 if k % 2 else 1.6), (-0.3, -2.4 if k % 2 else -1.6)), elbows=(-0.2, -0.2))
    si.expresion(fa, "grito")
    # Mourinho de pie señalando al árbitro
    mo = cs["mourinho"]
    mo.place((-1.2, BANCO_Y - 0.7, 0), 0, fa + 4)
    senalar(mo, fa + 4)
    mo.expresion(fa + 4, "enfadado")
    # Guardiola explica con las manos y Klopp le abraza
    gu, kl = cs["guardiola"], cs["klopp"]
    for k, f in enumerate(range(fa, F(dur), 8)):
        gu.pose(f, shoulders=((-0.9, 0.4 + 0.3 * (k % 2)), (-0.9, -0.4)), elbows=(-1.0, -1.2))
    kl.place((0.15, BANCO_Y - 0.6, 0), -0.5, fa + 6)
    kl.pose(fa + 6, shoulders=((-1.3, 0.6), (-1.3, -0.1)), elbows=(-1.4, -1.0), lean=0.1)
    kl.expresion(fa + 6, "feliz")
    gu.expresion(fa + 8, "sorpresa")
    an = cs["ancelotti"]
    an.expresion(fa + 10, "picaro")
    # el árbitro ve el panorama y sale corriendo
    ar = arbitro()
    ar.place((0.3, 1.6, 0), math.pi, 1)
    ar.reposo(1)
    ar.expresion(1, "neutral")
    fr = F(dur * 0.4)
    ar.expresion(fr - 4, "sorpresa")
    ar.correr(fr, F(dur), (0.3, 1.6, 0), (3.5, -2.5, 0), yaw=math.atan2(3.2, 4.1), pasos_s=3.4,
              arranque=0.2)
    ar.expresion(fr + 6, "grito")
    vida(ar, dur, 659)
    camera(sc, "c1", 0, dur, (0.3, -1.4, 1.5), (0.5, -1.9, 1.6), (-0.4, BANCO_Y - 1.2, 1.1), lens=18)


ESCENAS = {"simeone": s_simeone, "guardiola": s_guardiola, "mourinho": s_mourinho, "klopp": s_klopp,
           "ancelotti": s_ancelotti, "cierre": s_cierre}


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
