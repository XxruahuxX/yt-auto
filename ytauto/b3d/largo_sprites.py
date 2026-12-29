"""Piezas del vídeo largo (ytauto/largo.py): cracks, bloques, nubes y fondos hechos una sola vez en Blender.

Un vídeo de 5 minutos son más de 7.000 fotogramas; renderizarlos enteros en Cycles tarda más de un día. Aquí se renderizan solo
clips cortos en bucle de cada crack con fondo transparente (unos 2 s por fotograma) y el montaje los coloca encima.

Uso: python -m ytauto.b3d.largo_sprites SALIDA [clip ...]     (sin clips: todos)
     Los clips se llaman <crack>_<camiseta>_<gesto>, p. ej. messi_barca_salto; y además bloque_*, nube_*, estadio.
     B3D_PARTE=1/4: solo la primera cuarta parte de la lista (para repartir entre procesos).
Caricaturas (parodia); sin escudos ni logos."""
from __future__ import annotations

import math
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

from . import famosos as fa
from . import video_temblor as vt
from .core import key, srgb
from .personaje import Personaje
from .pulido import finalizar
from .video_iberia import _mat, brazos_arriba, de_pie, yo
from .video_temblor import _alto, _caja, camara, jarras, manos_cabeza

FPS = 24
ANCHO, ALTO = 640, 860
BLANCO, NEGRO = (222, 224, 233), (22, 22, 30)      # blanco algo gris: con esta luz, el puro se quema

# camiseta: (color, pantalón, medias, ribete, rayas) — rayas: (color a, color b, cuántas) o None
CAMISETAS = {
    "messi": {
        "barca": ((150, 16, 62), (16, 32, 92), (16, 32, 92), (250, 204, 40), ((150, 16, 62), (20, 62, 160), 9)),
        "psg": ((20, 34, 88), (20, 34, 88), (20, 34, 88), (214, 30, 48), None),
        "miami": ((247, 160, 190), (247, 160, 190), (247, 160, 190), NEGRO, None),
        "arg": (BLANCO, NEGRO, BLANCO, (120, 185, 235), (BLANCO, (120, 185, 235), 15)),
    },
    "cr7": {
        "sporting": ((0, 128, 72), NEGRO, (0, 128, 72), BLANCO, None),
        "united": ((206, 20, 34), BLANCO, NEGRO, BLANCO, None),
        "madrid": (BLANCO, BLANCO, BLANCO, (200, 164, 74), None),
        "juve": (BLANCO, BLANCO, BLANCO, NEGRO, (BLANCO, (20, 20, 24), 9)),
        "nassr": ((250, 208, 30), (24, 60, 150), (250, 208, 30), (24, 60, 150), None),
        "por": ((200, 16, 46), (0, 105, 62), (200, 16, 46), (0, 105, 62), None),
    },
}
DORSAL = {"sporting": "28", "psg": "30"}
GESTOS = {                                  # solo los que usa el guion
    "messi": {"barca": "idle salto triste chulo", "psg": "idle salto", "miami": "idle salto",
              "arg": "idle salto triste chulo yo"},
    "cr7": {"sporting": "idle", "united": "idle salto triste", "madrid": "idle salto sorpresa chulo",
            "juve": "idle salto", "nassr": "idle salto triste chulo", "por": "idle salto sorpresa chulo yo"},
}


def crack(quien: str, cam: str):
    kit, pant, med, rib, ray = CAMISETAS[quien][cam]
    if quien == "messi":
        p = Personaje("messi", kit=kit, num=DORSAL.get(cam, "10"), pelo="raya", pelo_col=(92, 58, 32),
                      piel=(238, 192, 158), ojos=(80, 55, 30), pantalon=pant, medias=med, ribete=rib).build()
        if cam != "barca":                              # en el Barça, casi siempre sin barba
            fa.barba(p, (102, 66, 38), densa=True)
        alto = 1.70
    else:
        p = Personaje("cr7", kit=kit, num=DORSAL.get(cam, "7"), pelo="rapado", pelo_col=(38, 26, 18),
                      piel=(222, 168, 128), ojos=(70, 45, 25), pantalon=pant, medias=med, ribete=rib).build()
        fa.tupe_cr(p, (38, 26, 18))
        alto = 1.87
    if ray:
        fa.rayas(p, *ray)
    return _alto(p, alto)


# ------------------------------------------------------------------ gestos (se reproducen de ida y vuelta)
def g_idle(p, lado):
    p.expresion(1, "feliz")
    p.pose(1, shoulders=((0.05, 0.14), (0.05, -0.14)), elbows=(-0.25, -0.25))
    p.pose(18, shoulders=((-0.08, 0.2), (-0.08, -0.2)), elbows=(-0.4, -0.4), pelvis_z=-0.025, knees=(0.16, 0.16),
           hips=(-0.08, -0.08))
    p.pose(36, shoulders=((0.05, 0.14), (0.05, -0.14)), elbows=(-0.25, -0.25))
    p.cabeza(1, 0, 0, 0.05)
    p.cabeza(20, 0.3 * lado, 0, -0.04)
    p.cabeza(36, 0.38 * lado, 0, -0.05)
    p.mirar(1, 0, 0)
    p.mirar(18, 0.35 * lado, 0)
    p.mirar(36, 0.4 * lado, 0)
    p.parpadeo(10, 4)
    return 36


def g_salto(p, lado):
    p.expresion(1, "grito")
    y = p.root.rotation_euler.z
    for f, z, a in ((1, 0.0, 1.5), (5, 0.0, 1.9), (12, 0.3, 2.45), (16, 0.33, 2.5)):
        brazos_arriba(p, f, a, 0.12)
        key(p.root, f, location=Vector((0, 0, z)), rotation_euler=(0, 0, y))
    p.pose(3, shoulders=((0.5, 0.6), (0.5, -0.6)), elbows=(-0.6, -0.6), pelvis_z=-0.12, knees=(0.75, 0.75),
           hips=(-0.4, -0.4))
    return 16


def g_triste(p, lado):
    p.expresion(1, "triste")
    p.pose(1, shoulders=((-0.1, 0.03), (-0.1, -0.03)), elbows=(-0.1, -0.1), lean=0.16)
    p.pose(30, shoulders=((-0.16, 0.0), (-0.16, 0.0)), elbows=(-0.1, -0.1), lean=0.24, pelvis_z=-0.02, knees=(0.12, 0.12))
    p.cabeza(1, -0.12, 0.16)
    p.cabeza(30, 0.12, 0.24)
    p.mirar(1, 0, -0.25)
    return 30


def g_sorpresa(p, lado):
    p.expresion(1, "sorpresa")
    manos_cabeza(p, 1)
    p.cabeza(1, 0.15 * lado, 0, -0.1)
    p.cabeza(12, 0.35 * lado, 0, 0.1)
    p.cabeza(24, 0.2 * lado, 0, -0.06)
    p.mirar(1, 0.3 * lado, 0.05)
    return 24


def g_chulo(p, lado):
    p.expresion(1, "picaro")
    jarras(p, 1)
    p.cabeza(1, 0.0, 0.0, 0.0)
    p.cabeza(14, 0.3 * lado, 0.1, 0.08)
    p.cabeza(30, 0.15 * lado, -0.05, -0.06)
    p.mirar(1, 0, 0)
    p.mirar(14, 0.4 * lado, 0)
    p.parpadeo(20, 4)
    return 30


def g_yo(p, lado):
    p.expresion(1, "feliz")
    p.pose(1, shoulders=((0.05, 0.14), (0.05, -0.14)), elbows=(-0.25, -0.25))
    yo(p, 9, "L" if lado > 0 else "R")
    yo(p, 24, "L" if lado > 0 else "R")
    p.cabeza(1)
    p.cabeza(12, 0, 0.12, 0.1)
    p.cabeza(24, 0, 0, -0.08)
    return 24


# ------------------------------------------------------------------ luz, cámara y render
def _nuevo():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from . import personaje
    personaje.REGISTRO.clear()
    return bpy.context.scene


def _luz(sc):
    w = bpy.data.worlds.new("estudio")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*srgb(196, 214, 255), 1)
    bg.inputs[1].default_value = 1.05
    for nm, e, col, rot in (("sol", 2.3, (1.0, 0.9, 0.74), (48, 0, -34)), ("contra", 2.6, (0.8, 0.9, 1.0), (-62, 0, 24))):
        bpy.ops.object.light_add(type="SUN")
        li = bpy.context.active_object
        li.name, li.data.energy, li.data.color = nm, e, col
        li.data.angle = math.radians(12)
        li.rotation_euler = [math.radians(a) for a in rot]


def _render(sc, n, carpeta: Path, w=ANCHO, h=ALTO, borde=None):
    finalizar(sc, FPS, n, w, h, 12, encuadre_auto=False)
    c = sc.cycles
    c.samples = int(os.environ.get("B3D_MUESTRAS", 10))      # las mismas que en el PC
    c.denoising_prefilter, c.denoising_quality = "FAST", "BALANCED"
    sc.render.use_motion_blur = False
    sc.render.use_compositing = False
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.compression = 15
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 4, 2, 2
    c.adaptive_min_samples = 4
    if borde:                                            # solo la zona del personaje: el resto queda transparente
        r = sc.render
        r.use_border, r.use_crop_to_border = True, False
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = borde
    if os.environ.get("B3D_HILOS"):
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["B3D_HILOS"])
    if os.environ.get("B3D_SOLO"):                       # B3D_SOLO=1,12: prueba con unos pocos fotogramas
        fs = [int(x) for x in os.environ["B3D_SOLO"].split(",") if int(x) <= n]
    else:
        fs = range(1, n + 1)
    for f in fs:
        out = carpeta / f"f_{f:03d}.png"
        if out.exists():
            continue
        t0 = time.time()
        sc.frame_set(f)
        sc.render.filepath = str(out.with_suffix(".tmp.png"))
        bpy.ops.render.render(write_still=True)
        out.with_suffix(".tmp.png").replace(out)
        print("FOT", f, round(time.time() - t0, 1), flush=True)


def clip_crack(nombre, carpeta):
    quien, cam, gesto = nombre.split("_")
    sc = _nuevo()
    _luz(sc)
    lado = -1 if quien == "messi" else 1                # Cristiano va a la izquierda del plano y Messi a la derecha
    p = crack(quien, cam)
    de_pie(p, Vector((0, 0, 0)), 0.16 * lado)
    n = globals()["g_" + gesto](p, lado)
    camara(sc, "c1", [(1, (0, -14.0, 1.75), (0, 0, 1.24))], lens=150)
    os.environ["B3D_SIN_HIERBA"] = "1"
    _render(sc, n, carpeta, borde=(0.02, 0.98, 0.09, 0.995) if gesto == "salto" else (0.22, 0.78, 0.09, 0.95))


def _orto(sc, escala, alto_mira, z=6.0, d=16.0):
    cm = camara(sc, "c1", [(1, (0, -d, alto_mira + z), (0, 0, alto_mira))], lens=150)
    cm.data.type = "ORTHO"
    cm.data.ortho_scale = escala


def clip_bloque(nombre, carpeta):
    """Bloque de la torre visto de frente y un poco desde arriba; el montaje lo estira sin deformar los bordes."""
    col = {"azul": (70, 150, 230), "rojo": (214, 32, 52), "oro": (250, 190, 50), "gris": (120, 130, 150)}[nombre.split("_")[1]]
    sc = _nuevo()
    _luz(sc)
    m = _mat("bloque_m", col, 0.35, 0.0)
    _caja("bloque", (0, 0, 1.0), (3.2, 1.6, 2.0), m, None, bisel=0.1)
    _orto(sc, 3.5, 1.0, z=4.0)
    os.environ["B3D_SIN_HIERBA"] = "1"
    _render(sc, 1, carpeta, 700, 620)


def clip_nube(nombre, carpeta):
    import random
    rng = random.Random(int(nombre.split("_")[1]) * 7 + 1)
    sc = _nuevo()
    _luz(sc)
    m = _mat("nube_m", (250, 251, 255), 0.95, 0.12)
    from .core import sphere
    k = 11
    for i in range(k):
        x = -1.9 + 3.8 * i / (k - 1)
        r = (0.42 + 0.55 * math.exp(-(x / 1.15) ** 2)) * rng.uniform(0.82, 1.15)
        sphere(f"b{i}", (x, rng.uniform(-0.3, 0.3), 0.55 + r * 0.45 + rng.uniform(-0.05, 0.1)), (r, r * 0.9, r * 0.8), m)
    _orto(sc, 5.6, 0.95, z=1.0)
    os.environ["B3D_SIN_HIERBA"] = "1"
    _render(sc, 1, carpeta, 800, 420)


def clip_estadio(nombre, carpeta):
    """Fondo del suelo: campo con las gradas llenas, a 1920x1080."""
    from . import estilo, video_goles as vg
    sc = _nuevo()
    vg._set_out(str(carpeta))
    vt.estadio([(120, 185, 235), BLANCO, (200, 16, 46), (252, 214, 30), (0, 105, 62), (30, 40, 90)],
               ((60, 70, 90), (210, 210, 215), (60, 70, 90)))
    if nombre == "estadio_bajo":
        camara(sc, "c1", [(1, (0, 2.0, 1.7), (0, -30.0, 5.2))], lens=26)
    else:
        camara(sc, "c1", [(1, (0, 4.0, 1.5), (0, -20.0, 2.3))], lens=30)
    os.environ.pop("B3D_SIN_HIERBA", None)
    medio = nombre == "estadio_bajo"                     # este fondo va desenfocado: a mitad de tamaño sale igual
    finalizar(sc, FPS, 2, *((960, 540) if medio else (1920, 1080)), 12, encuadre_auto=False)
    sc.cycles.samples = 24
    sc.render.use_motion_blur = False                    # foto fija: calcular el movimiento del público cuesta minutos
    sc.render.filepath = str(carpeta / "f_001.png")
    sc.frame_set(1)
    bpy.ops.render.render(write_still=True)


def lista() -> list[str]:
    out = ["estadio", "estadio_bajo"] + [f"bloque_{c}" for c in ("azul", "rojo", "oro", "gris")] + [f"nube_{i}" for i in range(4)]
    for q, cs in GESTOS.items():
        out += [f"{q}_{c}_{g}" for c, gs in cs.items() for g in gs.split()]
    return sorted(out, key=lambda c: (c[0] in "mc" and 1) + (not c.endswith(("idle", "salto")) and c[0] in "mc"))


def main():
    base = Path(sys.argv[1])
    pedidos = sys.argv[2:] or lista()
    if os.environ.get("B3D_PARTE"):
        i, k = (int(x) for x in os.environ["B3D_PARTE"].split("/"))
        pedidos = pedidos[i - 1::k]
    for nm in pedidos:
        d = base / nm
        d.mkdir(parents=True, exist_ok=True)
        if (d / "listo").exists():
            continue
        tipo = nm.split("_")[0]
        {"bloque": clip_bloque, "nube": clip_nube, "estadio": clip_estadio}.get(tipo, clip_crack)(nm, d)
        if not os.environ.get("B3D_SOLO"):
            (d / "listo").touch()
        print("CLIP", nm, flush=True)


if __name__ == "__main__":
    main()
