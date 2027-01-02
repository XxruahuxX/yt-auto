"""«¿Quién ha marcado más goles con su selección?»: carrera de goles internacionales entre Chhetri, Ali Daei,
Messi y Cristiano. Reutiliza las columnas y la plantilla de video_goles.py (103) con otros carriles y escala.

Escenas: gancho (los cuatro y la corona del número uno), carrera, chhetri (95), daei (108), messi (más de 120),
cristiano (146), record y cierre.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_goles_sel SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_goles_sel --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/107_goles_seleccion.yaml (tiempos medidos con Whisper; +0,15 s)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# ------------------------------------------------------------------ datos (comprobados el 9-dic-2026)
# Goles con la selección: Cristiano 146 (récord), Messi 125-126 según la fuente («más de 120»), Ali Daei 108, Sunil
# Chhetri 95 (Wikipedia, UEFA, ESPN).
GOLES = {"chhetri": 95, "daei": 108, "messi": 125, "cr7": 146}
AZUL_IN = (40, 90, 200)
BLANCO = (246, 246, 250)
ROJO_P = (200, 16, 46)
CELESTE = (120, 185, 235)

from . import video_goles as vg                                        # noqa: E402

if bpy is not None:
    from .core import key
    from .famosos import barba
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import fiesta, numero, oro_m, yo
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, camara, jarras

    def chhetri():
        p = Personaje("chhetri", kit=AZUL_IN, num="11", pelo="raya", pelo_col=(22, 18, 16), piel=(184, 132, 96),
                      ojos=(40, 28, 20), pantalon=AZUL_IN, medias=AZUL_IN, ribete=(250, 150, 40)).build()
        barba(p, (26, 20, 16), grosor=0.012, densa=False)
        return _alto(p, 1.70)

    def daei():
        p = Personaje("daei", kit=BLANCO, num="10", pelo="rapado", pelo_col=(30, 24, 20), piel=(220, 172, 132),
                      ojos=(40, 28, 20), pantalon=BLANCO, medias=BLANCO, ribete=(30, 150, 70)).build()
        return _alto(p, 1.92)

    vg.CARRILES = {"chhetri": 1.5, "daei": 0.5, "messi": -0.5, "cr7": -1.5}
    vg.COLORES = {"chhetri": AZUL_IN, "daei": (230, 230, 236), "messi": CELESTE, "cr7": ROJO_P}
    vg.CRACKS = {"chhetri": chhetri, "daei": daei, "messi": vg.messi, "cr7": vg.cr7}
    vg.H = 0.029                                                       # 146 → 4,2 m
    vg.linea_mil = lambda *a, **k: None                                # aquí no hay meta de 1.000

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


def s_gancho(sc, dur):
    """Los cuatro en fila; en «número uno» sale la corona sobre Cristiano y los demás lo miran."""
    js = vg.plantilla()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        p.expresion(1, "picaro")
        jarras(p, F(0.6 + 0.1 * i))
        vida(p, dur, 5001 + i)
    q = numero("interroga", "?", (0.0, vg.Y_COL, 2.6), 1.1, oro_m())
    aparecer(q, F(1.35))
    key(q, F(2.2), location=(0.0, vg.Y_COL, 2.6))
    key(q, F(2.45), location=(0.0, vg.Y_COL, -4.0))
    x = vg.CARRILES["cr7"]
    from . import video_iberia as vi
    co = vi.corona("corona", (x, vg.Y_JUG, 2.35), 0.6)
    aparecer(co, F(2.57), 0.6)
    p, l, y = js["cr7"]
    p.expresion(F(2.6), "grito")
    fiesta(p, F(2.6), F(dur) + 4, l, y, 0.14)
    for k in ("chhetri", "daei", "messi"):
        q2 = js[k][0]
        q2.cabeza(F(2.9), -0.55, 0.05, 0.0)
        q2.expresion(F(3.0), "sorpresa", 0.7)
    vg.estadio(brazos=0.45, botes=[(2.6, 99, 0.16)])
    cm = camara(sc, "c1", [(1, (0.0, vg.Y_COL + 5.8, 1.7), (0.0, vg.Y_COL, 1.5)),
                           (F(2.4), (0.0, vg.Y_COL + 5.4, 1.75), (0.0, vg.Y_COL, 1.55)),
                           (F(dur), (-0.9, vg.Y_COL + 4.0, 1.8), (-1.2, vg.Y_COL, 1.8))], lens=26)
    temblor(cm, F(2.6), 6, 0.03, 2)


def s_carrera(sc, dur):
    f0 = F(0.53)
    for k in vg.CARRILES:
        vg.columna(k, [(1, 0), (f0, 0), (F(dur) + 1, 40)])
    js = vg.plantilla()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        p.expresion(1, "picaro")
        p.pose(F(0.3), hips=(-0.2, -0.2), knees=(0.4, 0.4), shoulders=((-0.4, 0.3), (0.5, -0.3)),
               elbows=(-1.2, -1.2), lean=0.35, pelvis_z=-0.06)
        p.expresion(F(0.6), "grito")
        vida(p, dur, 5011 + i)
    vg.estadio(brazos=0.4, botes=[(0.53, 99, 0.14)])
    vg.camara_carrera(sc, dur, z_mira=2.2)


def s_chhetri(sc, dur):
    js = vg._escena_tramo(sc, dur, 40, "chhetri", 2.07, 95, 100, 2.4, 5021)
    vg.cifra("chhetri", "95", F(2.07), 95)
    p = js["chhetri"][0]
    p.expresion(F(2.1), "triste")
    p.reposo(F(2.15))
    vg.estadio(brazos=0.4)
    vg.camara_carrera(sc, dur, z_mira=2.4)


def s_daei(sc, dur):
    js = vg._escena_tramo(sc, dur, 100, "daei", 1.53, 108, 112, 2.6, 5031,
                          cifras_previas=[("chhetri", 95, "95")])
    vg.cifra("daei", "108", F(1.53), 108)
    p = js["daei"][0]
    p.expresion(F(1.55), "picaro")
    vg.estadio(brazos=0.4)
    vg.camara_carrera(sc, dur, z_mira=2.6)


def s_messi(sc, dur):
    js = vg._escena_tramo(sc, dur, 112, "messi", 1.45, 125, 128, 2.8, 5041,
                          cifras_previas=[("chhetri", 95, "95"), ("daei", 108, "108")])
    vg.cifra("messi", "+120", F(1.45), 125)
    p, l, y = js["messi"]
    p.expresion(F(1.5), "grito")
    fiesta(p, F(1.5), F(dur) + 4, l, y, 0.14)
    js["daei"][0].cabeza(F(0.6), -0.5, 0.2, 0.0)
    vg.estadio(brazos=0.5, botes=[(1.5, 99, 0.16)])
    vg.camara_carrera(sc, dur, z_mira=2.9, d=7.0)


def s_cristiano(sc, dur):
    js = vg._escena_tramo(sc, dur, 128, "cr7", 1.95, 146, 146, 3.0, 5051,
                          cifras_previas=[("chhetri", 95, "95"), ("daei", 108, "108"), ("messi", 125, "+120")])
    vg.cifra("cr7", "146", F(1.95), 146, alto=0.6)
    from . import video_iberia as vi
    co = vi.corona("corona", (vg.CARRILES["cr7"], vg.Y_COL, 146 * vg.H + 1.05), 0.9)
    aparecer(co, F(2.05), 0.9)
    p, l, y = js["cr7"]
    p.expresion(F(2.0), "grito")
    fiesta(p, F(2.0), F(dur) + 4, l, y, 0.16)
    confeti_desde((vg.CARRILES["cr7"], vg.Y_COL, 0), 1.5, 4.5, 120, F(2.0), F(dur) + 24, 501)
    vg.estadio(brazos=0.55, botes=[(2.0, 99, 0.2)])
    cm = camara(sc, "c1", [(1, (-0.6, vg.Y_COL + 6.4, 2.6), (-0.8, vg.Y_COL, 3.0)),
                           (F(dur), (-0.9, vg.Y_COL + 5.4, 2.8), (-1.2, vg.Y_COL, 3.4))], lens=24)
    temblor(cm, F(2.0), 8, 0.04, 5)


def s_record(sc, dur):
    """Las cuatro columnas con sus cifras; la cámara sube por la de Cristiano hasta el 146."""
    previas = [("chhetri", 95, "95"), ("daei", 108, "108"), ("messi", 125, "+120"), ("cr7", 146, "146")]
    for k, v, tx in previas:
        vg.columna(k, [(1, v)])
        vg.cifra(k, tx, -20, v, alto=0.6 if k == "cr7" else 0.55)
    from . import video_iberia as vi
    co = vi.corona("corona", (vg.CARRILES["cr7"], vg.Y_COL, 146 * vg.H + 1.05), 0.9)
    js = vg.plantilla()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        p.expresion(1, "feliz" if k == "cr7" else "sorpresa")
        jarras(p, F(0.3))
        p.cabeza(1, 0.0, 0.3, 0.0)
        vida(p, dur, 5061 + i)
    confeti_desde((0, vg.Y_COL, 0), 3.0, 5.0, 140, F(0.2), F(dur) + 24, 511)
    vg.estadio(brazos=0.5, botes=[(0.0, 99, 0.16)])
    camara(sc, "c1", [(1, (0.0, vg.Y_COL + 7.4, 2.2), (0.0, vg.Y_COL, 2.4)),
                      (F(dur), (-1.0, vg.Y_COL + 4.8, 4.0), (-1.4, vg.Y_COL, 4.3))], lens=24)


def s_cierre(sc, dur):
    vg.columna("cr7", [(1, 146)])
    js = vg.plantilla(["cr7", "messi"])
    p, l, y = js["cr7"]
    p.expresion(1, "picaro")
    jarras(p, F(0.4))
    yo(p, F(1.41), "R")
    p.expresion(F(1.45), "feliz")
    vida(p, dur, 5071)
    m = js["messi"][0]
    m.expresion(1, "picaro")
    m.cabeza(F(0.5), -0.4, 0.1, 0.0)
    vida(m, dur, 5072)
    q = numero("interroga", "?", (0.1, vg.Y_COL + 0.2, 2.9), 0.9, oro_m())
    aparecer(q, F(0.45))
    vg.estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (-1.0, vg.Y_COL + 3.8, 1.8), (-1.0, vg.Y_COL, 1.9)),
                      (F(dur), (-1.0, vg.Y_COL + 3.4, 1.85), (-1.0, vg.Y_COL, 1.95))], lens=28)


ESCENAS = {"gancho": s_gancho, "carrera": s_carrera, "chhetri": s_chhetri, "daei": s_daei, "messi": s_messi,
           "cristiano": s_cristiano, "record": s_record, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("¿MÁS GOLES CON SU SELECCIÓN?", "amarillo", 0.6, 2.25), ("Nº1", "amarillo", 2.3, None)],
    "carrera": [("¡YA!", "amarillo", 0.5, None)],
    "chhetri": [("CHHETRI (INDIA): 95", "blanco", 2.0, None)],
    "daei": [("ALI DAEI (IRÁN): 108", "blanco", 1.5, None)],
    "messi": [("MESSI: +120", "blanco", 1.4, None)],
    "cristiano": [("CRISTIANO: 146", "amarillo", 1.9, None)],
    "record": [("RÉCORD MUNDIAL", "amarillo", 0.15, None)],
    "cierre": [("¿ALGUIEN LO SUPERARÁ?", "amarillo", 0.15, None)],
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
