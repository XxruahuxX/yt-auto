"""«La injusta historia del penalti de Baggio»: final del Mundial 1994 (Pasadena, 17-jul-1994, Brasil 0-0 Italia,
3-2 en los penaltis).

Formato del 104 (video_escorpion.py): jugada legendaria en un estadio, caricaturas, rótulos y pregunta final.

Escenas: gancho (el balón por encima del larguero y Baggio cabizbajo), final (marcador 0-0 y «1994»), baggio (sus 5
goles), penaltis (antes fallaron Baresi y Massaro), tiro, brasil (campeón), injusto y cierre.

Caricaturas (parodia): Baggio con su coleta; los demás, jugadores genéricos; sin escudos ni logos.

Uso: python -m ytauto.b3d.video_baggio SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_baggio --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/110_penalti_baggio.yaml (tiempos medidos con Whisper; +0,15 s)."""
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
# 17-jul-1994, Rose Bowl (Pasadena): Brasil 0-0 Italia, 3-2 en los penaltis. Fallaron Baresi, Massaro y, en el último,
# Baggio (por encima del larguero). Baggio marcó 5 goles en el torneo.
AZUL_I, BLANCO = (30, 80, 190), (246, 246, 250)
AMARILLO_B, AZUL_B, VERDE_B = (252, 214, 30), (20, 60, 160), (0, 140, 70)
HINCHAS = [AMARILLO_B, AZUL_I, BLANCO, VERDE_B, AZUL_I, AMARILLO_B]
ASIENTOS = ((150, 150, 160), (232, 232, 236), (150, 150, 160))
GY = -11.0
PUNTO = (0.0, 0.0, 0.11)

if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .escenario import balon
    from .famosos import coleta_larga
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _mat, de_pie, fiesta, numero, oro_m, yo
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, oculto, temblor
    from .video_penalti import FPS, F, vida, chute, celebrar
    from .video_temblor import _alto, camara, estirada, guardia, jarras, manos_cabeza, marcador, mirar_a

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


def baggio(n="baggio"):
    p = Personaje(n, kit=AZUL_I, num="10", pelo="raya", pelo_col=(46, 30, 20), piel=(232, 190, 150),
                  ojos=(60, 40, 24), pantalon=BLANCO, medias=AZUL_I, ribete=BLANCO).build()
    coleta_larga(p, (46, 30, 20))
    return _alto(p, 1.74)


def italiano(n, num, pelo="raya", pelo_col=(40, 28, 20), piel=(236, 196, 160)):
    p = Personaje(n, kit=AZUL_I, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=(60, 40, 24),
                  pantalon=BLANCO, medias=AZUL_I, ribete=BLANCO).build()
    return _alto(p, 1.78)


def brasileno(n, num, pelo="rizos", pelo_col=(24, 18, 14), piel=(150, 100, 70)):
    p = Personaje(n, kit=AMARILLO_B, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=(40, 26, 16),
                  pantalon=AZUL_B, medias=BLANCO, ribete=VERDE_B).build()
    return _alto(p, 1.78)


def portero():
    g = Personaje("portero", kit=(60, 64, 74), num="1", pelo="raya", pelo_col=(40, 28, 20), piel=(226, 180, 140),
                  ojos=(50, 34, 20), pantalon=(40, 42, 50), medias=(60, 64, 74), guantes=True,
                  ribete=(240, 240, 240)).build()
    _alto(g, 1.82)
    base = Vector((0.0, -10.6, 0))
    g.place(tuple(base), math.pi, 1)
    guardia(g, 1)
    g.expresion(1, "picaro")
    return g, base


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def cabizbajo(p, f):
    """La pose del penalti: manos en la cintura y la cabeza hacia el suelo."""
    jarras(p, f)
    p.cabeza(f, 0.0, -0.55, 0.0)
    p.expresion(f, "triste")


def tiro_alto(b, f0, f1):
    """Del punto de penalti por encima del larguero (parábola), y sigue hacia la grada."""
    p0, p1 = Vector(PUNTO), Vector((0.5, -15.5, 5.2))
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        q = p0.lerp(p1, u) + Vector((0, 0, 1.2 * 4 * u * (1 - u)))
        key(b, f, location=q, rotation_euler=(-u * 20, 0, 0))
    b["lineal"] = True


def lanzar(p, b, f_k, g=None, gbase=None):
    """Baggio corre (4 pasos) y golpea en f_k; el balón va por encima; el portero se lanza a su izquierda."""
    lk = Vector((0.25, 0.45, 0))
    y = mirar_a(lk, (0.0, GY))
    p.correr(max(1, f_k - 26), f_k - 3, lk + Vector((1.2, 3.2, 0)), lk, yaw=y, pasos_s=2.4)
    chute(p, f_k - 3, tuple(lk), y)
    key(b, 1, location=PUNTO)
    key(b, f_k, location=PUNTO)
    tiro_alto(b, f_k + 1, f_k + 26)
    if g is not None:
        estirada(g, f_k + 2, gbase, -1)
    return lk, y


def planos(sc, tomas, temblores=()):
    """Cortes secos (regla del 13-dic): tomas = [(lente, [(f, pos, mira), ...])]."""
    claves, lentes = [], []
    for k, (lente, cl) in enumerate(tomas):
        if k:
            sc.timeline_markers.new(f"corte{cl[0][0]}", frame=cl[0][0])
        claves += cl
        lentes += [(cl[0][0], lente), (cl[-1][0], lente)]
    cm = camara(sc, "c1", claves, lens=tomas[0][0])
    for f, v in lentes:
        cm.data.lens = v
        cm.data.keyframe_insert("lens", frame=f)
    for f, n, a in temblores:
        temblor(cm, f, n, a, f % 7 + 1)
    return cm


def carrera_pos(f, f_k):
    """Dónde está Baggio en el fotograma f (corre de lk+(1.2,3.2) a lk entre f_k-26 y f_k-3)."""
    lk = Vector((0.25, 0.45, 0))
    a, b = max(1, f_k - 26), f_k - 3
    u = min(max((f - a) / (b - a), 0.0), 1.0)
    return (lk + Vector((1.2, 3.2, 0))).lerp(lk, u)


# ------------------------------------------------------------------ escenas (tiempos: Whisper + 0,15)
def s_gancho(sc, dur):
    ba = baggio()
    b = balon(PUNTO)
    g, gb = portero()
    lk, y = lanzar(ba, b, F(1.73), g, gb)
    ba.expresion(1, "enfadado")
    cabizbajo(ba, F(2.9))
    vida(ba, dur, 7001, skip=[(1.0, 2.5)])
    estadio(brazos=0.4, botes=[(2.3, 99, 0.2)])
    fk = F(1.73)
    cara = lambda f: (tuple(carrera_pos(f, fk) + Vector((-0.9, -2.3, 1.55))), tuple(carrera_pos(f, fk) + Vector((0, 0, 1.5))))
    planos(sc, [
        (40, [(f, *cara(f)) for f in list(range(1, F(1.0), 3)) + [F(1.0)]]),                   # su cara, corriendo
        (28, [(F(1.0) + 1, (1.9, 6.2, 1.2), (0.0, -4.0, 1.0)), (F(1.85), (1.7, 5.4, 1.2), (0.0, -6.0, 1.3))]),
        (24, [(F(1.85) + 1, (-1.0, -14.5, 1.6), (0.2, -6.0, 2.6)), (F(2.75), (-0.8, -14.7, 1.7), (0.3, -7.0, 3.0))]),
        (36, [(F(2.75) + 1, (0.9, -1.8, 1.6), (0.25, 0.45, 1.35)), (F(dur), (0.7, -1.5, 1.55), (0.25, 0.45, 1.3))]),
    ], temblores=[(fk, 6, 0.04)])


def s_final(sc, dur):
    marcador((0.0, -15.5, 0), 0.0, [(0.0, "FINAL DEL MUNDIAL", "BRASIL 0 - 0 ITALIA")], w=4.2, h=2.2, alto=3.2)
    n = numero("anio", "1994", (0.0, -9.0, 2.6), 0.9, oro_m())
    aparecer(n, F(1.35))
    key(n, F(3.9), location=(0.0, -9.0, 2.6))
    key(n, F(4.05), location=(0.0, -9.0, 4.9))
    br, it = brasileno("br_f", "9"), italiano("it_f", "4")
    lb, li = Vector((0.9, -7.0, 0)), Vector((-0.9, -7.0, 0))
    for p, l, t, s in ((br, lb, 4.05, 7011), (it, li, 4.57, 7012)):
        y = mirar_a(l, (0.0, 0.0))
        p.place(tuple(l), y, 1)
        p.reposo(1)
        oculto(p.root, F(t))
        p.place(tuple(l), y, F(t))
        aparecer(p.root, F(t), p.root.scale[0])
        p.expresion(1, "picaro")
        jarras(p, F(t) + 6)
        vida(p, dur, s)
    estadio(brazos=0.35)
    planos(sc, [
        (26, [(1, (0.0, 1.5, 3.4), (0.0, -12.5, 2.6)), (F(1.3), (0.0, 0.6, 3.2), (0.0, -12.5, 2.8))]),
        (34, [(F(1.3) + 1, (-3.4, -3.6, 0.8), (0.0, -10.0, 2.7)), (F(2.6), (-3.0, -4.2, 0.9), (0.0, -10.0, 2.6))]),
        (30, [(F(2.6) + 1, (3.0, -2.4, 2.4), (0.0, -9.0, 2.4)), (F(3.95), (2.6, -3.0, 2.3), (0.0, -9.0, 2.4))]),
        (28, [(F(3.95) + 1, (0.0, -2.2, 1.8), (0.0, -7.0, 1.3)), (F(dur), (0.0, -2.8, 1.75), (0.0, -7.0, 1.3))]),
    ])


def s_baggio(sc, dur):
    ba = baggio()
    l = Vector((0.0, -6.0, 0))
    y = mirar_a(l, (0.0, 0.0))
    de_pie(ba, l, y)
    ba.expresion(1, "picaro")
    jarras(ba, F(0.5))
    n5 = numero("n5", "5", (0.0, -6.4, 2.6), 0.8, oro_m())
    aparecer(n5, F(2.63))
    for i in range(5):
        a = math.pi * (0.15 + 0.7 * i / 4)
        bb = balon((1.05 * math.cos(a), -6.1 + 0.3 * math.sin(a), 0.9 + 0.75 * math.sin(a)))
        aparecer(bb, F(2.63) + 2 * i, 1.0)
    ba.expresion(F(2.65), "feliz")
    yo(ba, F(2.7), "R")
    vida(ba, dur, 7021)
    estadio(brazos=0.45, botes=[(2.65, 99, 0.14)])
    planos(sc, [
        (28, [(1, (1.2, -2.6, 1.4), (0.0, -6.0, 1.3)), (F(1.3), (1.0, -2.8, 1.45), (0.0, -6.0, 1.35))]),
        (40, [(F(1.3) + 1, (-0.3, -3.6, 1.75), (0.0, -6.0, 1.7)), (F(2.6), (-0.25, -3.8, 1.75), (0.0, -6.0, 1.7))]),
        (28, [(F(2.6) + 1, (0.0, -2.4, 1.9), (0.0, -6.0, 1.9)), (F(dur), (0.0, -2.6, 1.95), (0.0, -6.0, 1.95))]),
    ])


def s_penaltis(sc, dur):
    """Dos italianos cabizbajos (Baresi y Massaro, genéricos) con una X roja encima de cada uno."""
    a = italiano("ita6", "6", pelo="calvo")
    b = italiano("ita19", "19", pelo="raya", pelo_col=(30, 22, 16))
    rojo = _mat("x_m", (235, 40, 40), 0.35, 0.4)
    for p, x, t, s in ((a, 0.75, 1.21, 7031), (b, -0.75, 1.71, 7032)):
        l = Vector((x, -6.0, 0))
        de_pie(p, l, mirar_a(l, (0.0, 0.0)))
        p.expresion(1, "picaro")
        cabizbajo(p, F(t) + 2)
        xm = numero(f"x{x}", "X", (x, -6.3, 2.35), 0.6, rojo)
        aparecer(xm, F(t))
        vida(p, dur, s)
    ba = baggio()
    lb = Vector((0.0, -5.2, 0))
    de_pie(ba, lb, mirar_a(lb, (0.0, 0.0)))
    oculto(ba.root, F(2.5))                      # fuera de los dos primeros planos (asomaba cortado por el borde)
    ba.place(tuple(lb), mirar_a(lb, (0.0, 0.0)), F(2.5))
    ba.expresion(1, "sorpresa", 0.6)
    ba.expresion(F(2.6), "triste")
    vida(ba, dur, 7033)
    estadio(brazos=0.3)
    planos(sc, [
        (34, [(1, (1.6, -3.1, 2.0), (0.8, -6.0, 1.95)), (F(1.66), (1.55, -3.3, 2.0), (0.8, -6.0, 1.95))]),
        (34, [(F(1.66) + 1, (-1.6, -3.1, 2.0), (-0.8, -6.0, 1.95)), (F(2.5), (-1.55, -3.3, 2.0), (-0.8, -6.0, 1.95))]),
        (22, [(F(2.5) + 1, (0.0, -1.0, 1.85), (0.0, -5.6, 1.5)), (F(dur), (0.0, -1.2, 1.85), (0.0, -5.6, 1.5))]),   # los tres enteros
    ])


def s_tiro(sc, dur):
    """Desde detrás de la portería: Baggio corre, golpea y el balón pasa por encima del larguero."""
    ba = baggio()
    b = balon(PUNTO)
    g, gb = portero()
    lanzar(ba, b, F(1.43), g, gb)
    ba.expresion(1, "enfadado")
    ba.expresion(F(2.3), "sorpresa")
    manos_cabeza(ba, F(2.6))
    vida(ba, dur, 7041, skip=[(0.5, 2.6)])
    estadio(brazos=0.4, botes=[(2.3, 99, 0.2)])
    fk = F(1.43)
    detras = lambda f: (tuple(carrera_pos(f, fk) + Vector((0.6, 3.0, 1.5))), tuple(carrera_pos(f, fk) + Vector((-0.4, -4.0, 1.0))))
    planos(sc, [
        (30, [(f, *detras(f)) for f in list(range(1, F(1.15), 3)) + [F(1.15)]]),
        (46, [(F(1.15) + 1, (1.5, -0.7, 0.35), (0.1, 0.2, 0.2)), (fk + 4, (1.4, -0.6, 0.35), (0.1, 0.1, 0.2))]),   # el golpeo
        (24, [(fk + 5, (-1.0, -14.5, 1.6), (0.2, -6.0, 2.6)), (F(2.5), (-0.8, -14.7, 1.7), (0.3, -7.0, 3.0))]),
        (36, [(F(2.5) + 1, (0.9, -1.8, 1.6), (0.25, 0.45, 1.4)), (F(dur), (0.7, -1.5, 1.6), (0.25, 0.45, 1.4))]),
    ], temblores=[(F(2.25), 6, 0.03)])


def s_brasil(sc, dur):
    js = [brasileno(f"br{i}", n, pelo=pe, piel=pi) for i, (n, pe, pi) in
          enumerate((("1", "raya", (226, 180, 140)), ("9", "rapado", (150, 100, 70)), ("11", "rizos", (112, 72, 48))))]
    for i, p in enumerate(js):
        l0 = Vector((-1.2 + 1.2 * i, -6.4, 0))
        celebrar(p, 1, F(dur) + 2, l0, l0 + Vector((0.2 * (i - 1), 0.9, 0)), math.pi)
        p.expresion(1, "grito")
        vida(p, dur, 7051 + i)
    copa = copa_mundo("copa", (0.0, -7.2, 0.0), 1.3)
    aparecer(copa, F(0.75), 1.3)
    confeti_desde((0, -6.5, 0), 3.0, 4.5, 160, F(0.2), F(dur) + 24, 701)
    estadio(brazos=0.6, botes=[(0.0, 99, 0.2)])
    planos(sc, [
        (26, [(1, (0.0, -1.6, 1.7), (0.0, -6.5, 1.4)), (F(0.95), (0.0, -1.9, 1.8), (0.0, -6.5, 1.5))]),
        (20, [(F(0.95) + 1, (0.0, -0.4, 2.0), (0.0, -6.6, 1.25)), (F(dur), (0.0, -0.7, 2.0), (0.0, -6.6, 1.3))]),   # los tres enteros y la copa
    ])


def s_injusto(sc, dur):
    ba = baggio()
    l = Vector((0.0, 0.45, 0))
    y = mirar_a(l, (0.0, GY))
    de_pie(ba, l, y)
    cabizbajo(ba, 1)
    vida(ba, dur, 7061)
    b = balon((0.6, -16.0, 0.11))
    estadio(brazos=0.2)
    planos(sc, [
        (30, [(1, (2.4, 3.4, 1.4), (0.0, 0.3, 1.2)), (F(1.4), (2.0, 3.0, 1.38), (0.0, 0.3, 1.2))]),        # de espaldas
        (40, [(F(1.4) + 1, (0.6, -1.9, 1.3), (0.0, 0.45, 1.4)), (F(dur), (0.5, -1.7, 1.3), (0.0, 0.45, 1.4))]),
    ])


def s_cierre(sc, dur):
    ba = baggio()
    l = Vector((0.0, -6.0, 0))
    de_pie(ba, l, mirar_a(l, (0.0, 0.0)))
    ba.expresion(1, "triste")
    ba.cabeza(1, 0.0, -0.3, 0.0)
    ba.cabeza(F(0.6), 0.0, 0.0, 0.0)
    ba.expresion(F(0.7), "picaro")
    jarras(ba, F(0.7))
    q = numero("interroga", "?", (-0.8, -6.3, 2.0), 1.0, oro_m())
    aparecer(q, F(0.25))
    vida(ba, dur, 7071)
    estadio(brazos=0.4, botes=[(0.0, 99, 0.1)])
    planos(sc, [
        (40, [(1, (0.0, -3.4, 1.7), (0.0, -6.0, 1.65)), (F(0.65), (0.0, -3.5, 1.7), (0.0, -6.0, 1.65))]),
        (30, [(F(0.65) + 1, (-0.3, -2.7, 1.6), (-0.3, -6.0, 1.55)), (F(dur), (-0.3, -3.0, 1.6), (-0.3, -6.0, 1.6))]),
    ])


ESCENAS = {"gancho": s_gancho, "final": s_final, "baggio": s_baggio, "penaltis": s_penaltis, "tiro": s_tiro,
           "brasil": s_brasil, "injusto": s_injusto, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("EL MEJOR DE ITALIA", "blanco", 0.3, 1.7), ("FALLÓ", "rojo", 1.73, None)],
    "final": [("MUNDIAL 1994", "blanco", 1.3, 3.15), ("PASADENA", "amarillo", 3.2, 4.0),
              ("BRASIL - ITALIA", "amarillo", 4.05, None)],
    "baggio": [("ROBERTO BAGGIO", "blanco", 0.3, 2.6), ("5 GOLES", "amarillo", 2.63, None)],
    "penaltis": [("BARESI: FALLA", "rojo", 1.2, 1.7), ("MASSARO: FALLA", "rojo", 1.71, None)],
    "tiro": [("¡FUERA!", "rojo", 2.2, None)],
    "brasil": [("BRASIL CAMPEÓN", "verde", 0.15, None)],
    "injusto": [("SOLO SU FALLO", "rojo", 1.4, None)],
    "cierre": [("¿ES JUSTO?", "amarillo", 0.2, None)],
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
