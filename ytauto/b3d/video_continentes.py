"""«¿Y si Sudamérica y Europa jugaran una final?»: sumamos los Mundiales de cada continente.

Formato 099/102/103: dos columnas apiladas por países (un tramo de color por país) que crecen con la voz, el
marcador final (Europa 13-10), el último campeón (España 2026) y Brasil, el país con más títulos.

Escenas: gancho, sudamerica (5 + 3 + 2 = 10), europa (4 + 4 + 2 + 2 + 1), total (13), espana (2026), marcador,
brasil y cierre.

Caricaturas (parodia); trofeos estilizados; sin escudos ni logos.

Uso: python -m ytauto.b3d.video_continentes SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_continentes --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/108_sudamerica_europa.yaml (tiempos medidos con Whisper; +0,15 s)."""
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
# Sudamérica 10: Brasil 5, Argentina 3, Uruguay 2. Europa 13: Alemania 4, Italia 4, Francia 2, España 2 (2010 y 2026,
# final 1-0 a Argentina en la prórroga), Inglaterra 1. Brasil sigue siendo el país con más títulos.
SUD = [("BRASIL", 5, (252, 214, 30)), ("ARGENTINA", 3, (120, 185, 235)), ("URUGUAY", 2, (40, 90, 190))]
EUR = [("ALEMANIA", 4, (40, 40, 46)), ("ITALIA", 4, (30, 110, 210)), ("FRANCIA", 2, (24, 40, 110)),
       ("ESPAÑA", 2, (200, 20, 40)), ("INGLATERRA", 1, (240, 240, 244))]
H = 0.3                                     # metros por Mundial (13 → 3,9 m)
X_SUD, X_EUR, Y_COL = 1.0, -1.0, -6.0       # Sudamérica a la izquierda en cámara (+x)
HINCHAS = [(252, 214, 30), (120, 185, 235), (200, 20, 40), (24, 40, 110), (246, 246, 250), (40, 90, 190)]
ASIENTOS = ((60, 70, 90), (210, 210, 215), (60, 70, 90))

if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .famosos import LAMINE, MBAPPE, MESSI, VINI
    from .pulido import finalizar
    from .video_iberia import _mat, bloque, de_pie, fiesta, numero, oro_m, yo
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, oculto, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _caja, _vacio, _alto, camara, jarras, manos_cabeza, marcador, mirar_a

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


def messi():
    return _alto(MESSI("messi"), 1.70)


def vini():
    return _alto(VINI("vini"), 1.76)


def mbappe():
    return _alto(MBAPPE("mbappe"), 1.78)


def lamine():
    return _alto(LAMINE("lamine"), 1.80)


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def columna(nombre, x, tramos, tiempos=None, ancho=0.9):
    """Columna apilada: un tramo por país [(país, n, color)]. tiempos: segundo en que sale cada tramo (None: ya está).
    Devuelve la altura total."""
    root = _vacio(nombre, (x, Y_COL, 0))
    _caja(nombre + "_base", (0, 0, 0.02), (ancho + 0.14, ancho + 0.14, 0.04), _mat("base_m", (245, 245, 248)), root)
    z = 0.04
    for i, (pais, n, col) in enumerate(tramos):
        h = n * H
        m = _mat(f"{nombre}_{i}_m", col, 0.35, 0.5)
        o = _caja(f"{nombre}_{i}", (0, 0, z + h / 2), (ancho, ancho, h - 0.02), m, root, bisel=0.015)
        # rayita de separación por cada Mundial
        for k in range(1, n):
            _caja(f"{nombre}_{i}_r{k}", (0, -ancho / 2 - 0.005, z + k * H), (ancho * 0.9, 0.012, 0.015),
                  _mat("raya_m", (255, 255, 255), 0.4, 0.2), root)
        if tiempos is not None and tiempos[i] is not None:
            f = F(tiempos[i])
            key(o, 1, scale=(1, 1, 0.001), location=(0, 0, z))
            key(o, f - 1, scale=(1, 1, 0.001), location=(0, 0, z))
            key(o, f + 6, scale=(1, 1, 1.0), location=(0, 0, z + h / 2))
            for k in range(1, n):
                r = bpy.data.objects[f"{nombre}_{i}_r{k}"]
                oculto(r, f + 6)
                key(r, f + 6, location=(0, -ancho / 2 - 0.005, z + k * H))
        z += h
    return z


def total(n):
    return sum(t[1] for t in n)


def cifra(nombre, texto, x, z, f, alto=0.6):
    n = numero(nombre, texto, (x, Y_COL, z + 0.45), alto, oro_m())
    aparecer(n, f)
    return n


def equipos(mira=(0.0, 0.0), y=-5.5, fuera=True):
    """Sudamérica (Vini y Messi) delante de su columna; Europa (Mbappé y Lamine) delante de la suya."""
    out = {}
    pos = ((("vini", vini, 2.75, -0.35), ("messi", messi, 2.0, 0.0),
            ("mbappe", mbappe, -2.0, 0.0), ("lamine", lamine, -2.75, -0.35)) if fuera else
           (("vini", vini, X_SUD + 0.45, 0.0), ("messi", messi, X_SUD - 0.35, 0.0),
            ("mbappe", mbappe, X_EUR + 0.35, 0.0), ("lamine", lamine, X_EUR - 0.45, 0.0)))
    for k, fn, x, dy in pos:
        p = fn()
        l = Vector((x, y + dy, 0))
        yy = mirar_a(l, mira)
        de_pie(p, l, yy)
        out[k] = (p, l, yy)
    return out


def cam_cols(sc, dur, z=2.2, d=6.8, x=0.0, lens=26):
    camara(sc, "c1", [(1, (x, Y_COL + d, 1.7), (x, Y_COL, z)),
                      (F(dur), (x, Y_COL + d - 0.4, 1.75), (x, Y_COL, z + 0.05))], lens=lens)


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Los dos continentes frente a frente en el centro del campo; la copa sale en «final»."""
    js = {}
    for k, fn, l, mira in (("vini", vini, (1.6, -6.2), (0, -6)), ("messi", messi, (0.9, -6.4), (0, -6)),
                           ("mbappe", mbappe, (-0.9, -6.4), (0, -6)), ("lamine", lamine, (-1.6, -6.2), (0, -6))):
        p = fn()
        lv = Vector((*l, 0))
        de_pie(p, lv, mirar_a(lv, mira))
        p.expresion(1, "picaro")
        jarras(p, F(0.4))
        js[k] = p
    for k, t in (("vini", 0.25), ("messi", 0.4), ("mbappe", 1.05), ("lamine", 1.2)):
        p = js[k]
        loc, yaw = tuple(p.root.location), p.root.rotation_euler[2]
        oculto(p.root, F(t))
        p.place(loc, yaw, F(t))
        aparecer(p.root, F(t), p.root.scale[0])
    for i, k in enumerate(js):
        vida(js[k], dur, 6001 + i)
    copa = copa_mundo("copa", (0.0, -6.8, 0.0), 1.6)
    aparecer(copa, F(1.97), 1.6)
    for f in range(F(1.97) + 8, F(dur) + 2, 3):
        key(copa, f, rotation_euler=(0, 0, 0.05 * (f - F(1.97))))
    vs = numero("vs", "VS", (0.0, -6.6, 2.5), 0.6, oro_m())
    aparecer(vs, F(1.2))
    estadio(brazos=0.5, botes=[(1.97, 99, 0.15)])
    camara(sc, "c1", [(1, (0.0, -1.4, 1.9), (0.0, -6.4, 1.5)),
                      (F(dur), (0.0, -2.2, 2.1), (0.0, -6.4, 1.6))], lens=28)


def s_sudamerica(sc, dur):
    z = columna("col_sud", X_SUD, SUD, [1.49, 2.51, 3.61])
    columna("col_eur", X_EUR, [])
    cifra("n10", "10", X_SUD, z, F(4.07))
    js = equipos()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        p.expresion(1, "picaro" if k in ("vini", "messi") else "feliz")
        jarras(p, F(0.5))
        vida(p, dur, 6011 + i)
    js["vini"][0].expresion(F(1.5), "grito")
    js["messi"][0].expresion(F(2.5), "grito")
    estadio(brazos=0.45, botes=[(4.07, 99, 0.14)])
    camara(sc, "c1", [(1, (0.6, Y_COL + 7.2, 1.7), (0.4, Y_COL, 1.6)),
                      (F(dur), (0.4, Y_COL + 7.4, 1.9), (0.3, Y_COL, 2.1))], lens=24)


def s_europa(sc, dur):
    zs = columna("col_sud", X_SUD, SUD)
    cifra("n10", "10", X_SUD, zs, -20)
    columna("col_eur", X_EUR, EUR, [0.83, 1.71, 2.57, 3.31, 4.47])
    js = equipos()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        p.expresion(1, "picaro")
        jarras(p, F(0.4))
        vida(p, dur, 6021 + i)
    js["mbappe"][0].expresion(F(2.6), "grito")
    js["lamine"][0].expresion(F(3.35), "grito")
    js["messi"][0].cabeza(F(2.0), -0.5, 0.3, 0.0)
    estadio(brazos=0.45, botes=[(4.5, 99, 0.14)])
    camara(sc, "c1", [(1, (-0.4, Y_COL + 7.4, 1.7), (-0.3, Y_COL, 1.7)),
                      (F(dur), (-0.2, Y_COL + 7.6, 2.0), (-0.1, Y_COL, 2.4))], lens=24)


def s_total(sc, dur):
    zs = columna("col_sud", X_SUD, SUD)
    cifra("n10", "10", X_SUD, zs, -20)
    ze = columna("col_eur", X_EUR, EUR)
    cifra("n13", "13", X_EUR, ze, F(0.15), alto=0.8)
    confeti_desde((X_EUR, Y_COL, 0), 1.6, 4.8, 100, F(0.2), F(dur) + 24, 601)
    js = equipos()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        p.expresion(1, "grito" if k in ("mbappe", "lamine") else "sorpresa")
        if k in ("mbappe", "lamine"):
            fiesta(p, F(0.2), F(dur) + 4, l, y, 0.14)
        vida(p, dur, 6031 + i)
    estadio(brazos=0.55, botes=[(0.2, 99, 0.18)])
    cam_cols(sc, dur, z=2.4, d=7.6, lens=24)


def s_espana(sc, dur):
    """Lamine con la copa por encima de la cabeza y el «2026»; el tramo de España brilla."""
    la = lamine()
    l = Vector((0.0, -6.0, 0))
    y = mirar_a(l, (0.0, 0.0))
    de_pie(la, l, y)
    la.expresion(1, "feliz")
    la.pose(F(1.1), shoulders=((-2.9, 0.2), (-2.9, -0.2)), elbows=(-0.3, -0.3))
    la.expresion(F(1.15), "grito")
    copa = copa_mundo("copa", (0.0, -6.0, 2.15), 0.8)
    aparecer(copa, F(1.11), 0.8)
    n = numero("n2026", "2026", (0.0, -6.4, 3.25), 0.55, oro_m())
    aparecer(n, F(2.09))
    fiesta(la, F(2.2), F(dur) + 4, l, y, 0.1)
    confeti_desde((0, -6.2, 0), 2.5, 4.5, 140, F(1.15), F(dur) + 24, 611)
    vida(la, dur, 6041)
    estadio(brazos=0.6, botes=[(1.15, 99, 0.2)])
    camara(sc, "c1", [(1, (0.3, -3.0, 1.7), (0.0, -6.0, 1.8)),
                      (F(dur), (0.0, -2.6, 2.0), (0.0, -6.0, 2.3))], lens=28)


def s_marcador(sc, dur):
    marcador((0.0, -9.0, 0), 0.0, [(0.0, "EUROPA - SUDAMÉRICA", "13 - 10")], w=3.6, h=2.0, alto=1.3)
    js = equipos(y=-6.4, fuera=False)
    for i, (k, (p, l, y)) in enumerate(js.items()):
        eur = k in ("mbappe", "lamine")
        p.expresion(1, "picaro")
        if eur:
            fiesta(p, F(0.99), F(dur) + 4, l, y, 0.14)
            p.expresion(F(1.0), "grito")
        else:
            p.expresion(F(1.75), "triste")
            p.reposo(F(1.8))
            p.cabeza(F(1.85), 0.0, -0.3, 0.0)
        vida(p, dur, 6051 + i)
    estadio(brazos=0.5, botes=[(1.0, 99, 0.16)])
    camara(sc, "c1", [(1, (0.0, -1.8, 2.0), (0.0, -8.0, 2.1)),
                      (F(dur), (0.0, -2.3, 2.1), (0.0, -8.0, 2.2))], lens=26)


def s_brasil(sc, dur):
    """Vini con el bloque de Brasil y sus 5 copas; corona encima (el país con más títulos)."""
    bloque("b_br", (0.0, -6.0, 0), 1.6, 0.55, (252, 214, 30), "BRASIL", (0, 110, 60), (255, 230, 60))
    for i in range(5):
        c = copa_mundo(f"c{i}", (0.6 - 0.3 * i, -6.0, 0.59), 0.62)
        aparecer(c, F(0.87) + 2 * i, 0.62)
    co = vi.corona("corona", (0.0, -6.0, 1.75), 0.8)
    aparecer(co, F(2.09), 0.8)
    v = vini()
    l = Vector((1.25, -5.6, 0))
    y = mirar_a(l, (0.0, 0.0))
    de_pie(v, l, y)
    v.expresion(1, "picaro")
    jarras(v, F(0.4))
    v.expresion(F(2.1), "grito")
    fiesta(v, F(2.1), F(dur) + 4, l, y, 0.14)
    vida(v, dur, 6061)
    estadio(brazos=0.5, botes=[(2.1, 99, 0.16)])
    camara(sc, "c1", [(1, (0.4, -2.4, 1.6), (0.4, -6.0, 1.15)),
                      (F(dur), (0.4, -2.7, 1.7), (0.4, -6.0, 1.25))], lens=28)


def s_cierre(sc, dur):
    js = {}
    for k, fn, l in (("vini", vini, (1.35, -6.0)), ("messi", messi, (0.65, -6.1)),
                     ("mbappe", mbappe, (-0.65, -6.1)), ("lamine", lamine, (-1.35, -6.0))):
        p = fn()
        lv = Vector((*l, 0))
        de_pie(p, lv, mirar_a(lv, (0.0, 0.0)))
        p.expresion(1, "picaro")
        jarras(p, F(0.3))
        js[k] = p
    for i, (k, p) in enumerate(js.items()):
        p.cabeza(F(0.5), (-0.4 if i < 2 else 0.4), 0.0, 0.0)
        p.cabeza(F(1.2), 0.0, 0.0, 0.0)
        vida(p, dur, 6071 + i)
    yo(js["messi"], F(1.33), "R")
    yo(js["mbappe"], F(1.45), "L")
    q = numero("interroga", "?", (0.0, -6.4, 2.45), 0.9, oro_m())
    aparecer(q, F(0.33))
    estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (0.0, -2.2, 1.7), (0.0, -6.0, 1.6)),
                      (F(dur), (0.0, -2.5, 1.75), (0.0, -6.0, 1.65))], lens=28)


ESCENAS = {"gancho": s_gancho, "sudamerica": s_sudamerica, "europa": s_europa, "total": s_total,
           "espana": s_espana, "marcador": s_marcador, "brasil": s_brasil, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("SUDAMÉRICA VS EUROPA", "amarillo", 1.0, 2.6), ("¿MUNDIALES?", "blanco", 2.65, None)],
    "sudamerica": [("BRASIL 5", "amarillo", 1.45, 2.45), ("ARGENTINA 3", "blanco", 2.5, 3.55),
                   ("URUGUAY 2", "blanco", 3.6, 4.0), ("¡10!", "verde", 4.05, None)],
    "europa": [("ALEMANIA 4 · ITALIA 4", "blanco", 0.8, 2.5), ("FRANCIA 2 · ESPAÑA 2", "blanco", 2.55, 3.9),
               ("INGLATERRA 1", "blanco", 3.95, None)],
    "total": [("¡13!", "amarillo", 0.15, None)],
    "espana": [("ESPAÑA 2026", "rojo", 1.1, None)],
    "marcador": [("EUROPA 13 - 10", "amarillo", 0.95, None)],
    "brasil": [("BRASIL: 5, EL QUE MÁS", "verde", 0.85, None)],
    "cierre": [("¿QUIÉN GANARÍA?", "amarillo", 0.3, None)],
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
