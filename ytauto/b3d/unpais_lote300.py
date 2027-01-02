"""Piezas comunes de los 300-305 («¿Y si fueran un solo país?», plantilla video_unpais.py): equipaciones, contornos llevados
al Atlántico frente al otro país y cracks que no están en famosos.py. Los segundos salen del reloj de cada guion.
Caricaturas (parodia), sin escudos ni logos."""
import math
import random

from ..reloj import Reloj

CELESTE, BLANCO, NEGRO, ROJO_E, AMA_E, MARINO, ROJ_P, VERDE_P, VERDE_M, ROJO_M, AZUL_F, ROJO_F, AMA, VERDE, AZU, ROJ_C = \
    (117, 170, 219), (245, 245, 250), (22, 22, 30), (190, 18, 32), (250, 196, 0), (20, 30, 80), (200, 16, 46), (0, 102, 51), \
    (0, 104, 71), (206, 17, 38), (22, 36, 92), (206, 17, 38), (252, 214, 30), (0, 150, 64), (20, 60, 160), (206, 17, 38)
KIT_AR = dict(kit=CELESTE, pantalon=NEGRO, medias=BLANCO, ribete=BLANCO)
KIT_ES = dict(kit=ROJO_E, pantalon=MARINO, medias=MARINO, ribete=AMA_E)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)
KIT_MX = dict(kit=VERDE_M, pantalon=BLANCO, medias=ROJO_M, ribete=BLANCO)
KIT_FR = dict(kit=AZUL_F, pantalon=BLANCO, medias=ROJO_F, ribete=BLANCO)
KIT_BR = dict(kit=AMA, pantalon=AZU, medias=BLANCO, ribete=VERDE)
KIT_CO = dict(kit=AMA, pantalon=AZU, medias=ROJ_C, ribete=AZU)

JAMES = dict(kit=AMA, num="10", pelo="raya", pelo_col=(40, 26, 18), piel=(214, 160, 120), ojos=(50, 34, 20), pantalon=AZU,
             medias=ROJ_C, ribete=AZU, alto=1.80)
HUGO = dict(kit=VERDE_M, num="9", pelo="rizos", pelo_col=(24, 16, 12), piel=(212, 160, 118), ojos=(44, 30, 20), pantalon=BLANCO,
            medias=ROJO_M, ribete=BLANCO, alto=1.75)
OCHOA = dict(kit=VERDE_M, num="13", pelo="rizos", pelo_col=(36, 22, 14), piel=(224, 174, 134), ojos=(60, 40, 24),
             pantalon=BLANCO, medias=ROJO_M, ribete=BLANCO, guantes=True, alto=1.83)


def rizos_ochoa(p):
    """Melena de rizos con cinta, como en el 206."""
    import bpy
    from mathutils import Vector

    from .core import mat, sphere, srgb
    from .famosos import diadema
    from .personaje import HEAD_C, HEAD_R
    m, rng = mat(p.n + "_rizo", srgb(40, 25, 16), .55), random.Random(13)
    for i in range(44):
        a, el = rng.uniform(0, 6.28), rng.uniform(-.45, 1.2)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        if d.y < -.25 and el < .85:
            continue
        r = rng.uniform(.1, .135)
        sphere(f"{p.n}_r{i}", tuple(HEAD_C + d * (HEAD_R + .085)), (r, r, r), m, p.neck)
    bpy.context.view_layer.update()
    diadema(p, (250, 250, 250))


def lleva(pts, a, escala):
    """El contorno, centrado en el punto `a` del mapa y agrandado."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    k = math.cos(math.radians(cy)) / math.cos(math.radians(a[1]))      # que no se ensanche al cambiar de latitud
    return [(a[0] + (x - cx) * escala * k, a[1] + (y - cy) * escala) for x, y in pts]


def mapa(num, quita="OCÉANO"):
    w = Reloj(num, "mapa")
    a, b, c = w(quita) - .04, w("un") - .04, w("selección") - .25
    return ("mapa", dict(hunde=a, oro=b, bandera=c)), [("SIN " + quita.upper(), "blanco", a, b - .03), ("UN PAÍS", "amarillo", b, c - .03),
                                                       ("UNA SELECCIÓN", "amarillo", c, None)]


def golpe(num, nombres, colores):
    """Un rótulo por nombre, cuando se dice, y la pregunta."""
    w = Reloj(num, "golpe")
    ts = [max(.12, w(n.split()[0]) - .05) for n in nombres] + [w("misma") - .25]
    rot = [(n.upper(), c, ts[i], ts[i + 1] - .03) for i, (n, c) in enumerate(zip(nombres, colores))]
    return ("golpe", dict(texto=("", .6), fiesta=ts[-1])), rot + [("¿MISMA SELECCIÓN?", "amarillo", ts[-1], None)]


def cierre(num, palabra, pregunta, cuatro=False):
    w = Reloj(num, "cierre")
    a, b = w(palabra) - .04, w("comenta") - .04
    t = dict(brazalete=a if palabra == "capitán" else 99, yo=b) if cuatro else dict(brazalete=a if palabra == "capitán" else 99, yo_a=b, yo_b=b + .15)
    return ("cierre4" if cuatro else "cierre", t), [(pregunta, "amarillo", a, b - .03), ("COMENTA", "blanco", b, None)]


def arma(**esc):
    """(escenas, rótulos) a partir de nombre=(escena, rótulos)."""
    return dict(escenas={k: v[0] for k, v in esc.items()}, rotulos={k: v[1] for k, v in esc.items()})
