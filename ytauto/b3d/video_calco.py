"""«Messi marcó el MISMO gol que Maradona» (vídeo 139): el gol del siglo (México 86) y su calco (Getafe, 2007).

Datos (comprobados el 22-dic-2026): Maradona, 22-jun-1986, cuartos del Mundial, Argentina 2-1 Inglaterra: sale
desde su campo, regatea a medio equipo y al portero. Messi, 18-abr-2007, con 19 años, ida de semifinales de la Copa
del Rey, Barcelona 5-2 Getafe: el mismo gol. El 9-jun-2007, Espanyol 2-2 Barcelona: Messi también marcó con la mano.
(FC Barcelona, Sky Sports, FIFA, Wikipedia.)

Escenas: gancho (fotograma 0: los dos corriendo a la vez en dos carriles, «1986» y «2007»), maradona (la jugada
entera), messi (la misma con Messi), calco (otra vez los dos en paralelo, a la vez, y los dos marcan), mano (Messi
salta y la mete con la mano) y cierre (los dos, ¿cuál fue mejor?).

Caricaturas (parodia), sin escudos ni logos: Maradona de azul (como en aquel partido), Messi con una camiseta
a rayas granate y azul genérica; los rivales, blancos (Inglaterra) y azules (Getafe), genéricos.
Uso: igual que video_mano.py. Guion y voz: guiones/139_messi_calco_maradona.yaml."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

GY = -11.0
YAW = math.pi
GRANA, AZULG, AZUL_GE, BLANCO, NEGRO = (165, 0, 68), (0, 77, 152), (0, 85, 170), (246, 246, 248), (22, 22, 28)
OUT = "/tmp"

if bpy is not None:
    from . import video_mano as vmn
    from . import video_temblor as vt
    from .core import key
    from .escenario import balon
    from .famosos import rayas, barba
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _mat, numero, oro_m
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, vida, chute, celebrar
    from .video_temblor import _alto, jarras, mirar_a
    from .video_escorpion import balon_bombeado

# ruta del gol (de su campo a la portería, −y) y defensas, como en video_mano.s_siglo
RUTA = [(0.0, 12.0), (1.3, 8.3), (-1.1, 4.4), (1.0, 0.6), (-0.9, -3.4), (0.4, -7.0)]


def _set_out(o):
    global OUT
    OUT = o
    vmn._set_out(o)


def maradona(n="diego"):
    return vmn.maradona(n)


def messi(n="messi"):
    p = Personaje(n, kit=GRANA, num="19", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158),
                  ojos=(80, 55, 30), pantalon=AZULG, medias=AZULG, ribete=AZULG).build()
    rayas(p, GRANA, AZULG, n=10)
    return _alto(p, 1.69)


def rival(n, cual, k):
    if cual == "ing":
        return vmn.ingles(n, num=str(2 + k * 2), pelo=("raya", "rapado")[k % 2],
                          pelo_col=((150, 100, 50), (60, 40, 26), (200, 160, 100))[k % 3])
    p = Personaje(n, kit=AZUL_GE, num=str(3 + k * 2), pelo=("rapado", "raya")[k % 2],
                  pelo_col=((40, 30, 20), (90, 60, 36), (20, 14, 10))[k % 3], piel=((236, 196, 164), (200, 150, 110))[k % 2],
                  ojos=(50, 40, 30), pantalon=AZUL_GE, medias=AZUL_GE, ribete=BLANCO).build()
    return _alto(p, 1.82)


def portero(n, cual):
    col = (150, 156, 166) if cual == "ing" else (40, 160, 70)
    p = Personaje(n, kit=col, num="1", pelo="raya", pelo_col=(110, 80, 50), piel=(240, 204, 178), ojos=(70, 90, 120),
                  pantalon=(40, 40, 46), medias=col, guantes=True, ribete=BLANCO).build()
    return _alto(p, 1.9)


def carrera(quien, cual, dx, f0, f1, fnet, dur, u0=0.0, sem=0):
    """Un carril: el crack sale con el balón por RUTA (desplazada dx), los rivales se lanzan a un lado del tramo
    (a ~1 m, sin atravesarlo) y caen; el portero sale y se tira; tiro en f1, red en fnet. u0: fracción de la
    jugada ya hecha en el fotograma 1 (para el gancho). Devuelve pos(f)."""
    d = maradona(f"diego{sem}") if quien == "diego" else messi(f"messi{sem}")
    pts = [Vector((x * 0.85 + dx, y, 0)) for x, y in RUTA]
    nseg = len(pts) - 1
    seg = (f1 - f0) / (nseg * (1 - u0))
    fstart = f0 - u0 * nseg * seg                       # fotograma (virtual) en el que empezó la jugada

    def pos(f):
        u = min(max((f - fstart) / seg, 0.0), nseg - 0.001)
        i = int(u)
        return pts[i].lerp(pts[i + 1], u - i)

    b = balon()
    for i in range(nseg):
        fa, fb = int(fstart + i * seg), int(fstart + (i + 1) * seg)
        if fb < 1:
            continue
        yw = mirar_a(pts[i], tuple(pts[i + 1])[:2])
        d.correr(max(1, fa), fb, pos(max(1, fa)), pts[i + 1], yaw=yw, pasos_s=3.0)
        for f in range(max(1, fa), fb + 1, 2):
            dirv = (pts[i + 1] - pts[i]).normalized()
            key(b, f, location=pos(f) + dirv * 0.45 + Vector((0, 0, 0.11)), rotation_euler=(-f * 0.6, 0, 0))
    p1 = pos(1)
    d.place(tuple(p1), mirar_a(p1, tuple(pts[min(nseg, int(u0 * nseg) + 1)])[:2]), 1)
    d.expresion(1, "picaro")
    yk = mirar_a(pts[-1], (dx * 0.5, GY))
    chute(d, f1, tuple(pts[-1]), yk)
    d.expresion(f1, "grito")
    p0 = pts[-1] + Vector((0, -0.4, 0.11))
    gol = Vector((dx * 0.45 - 0.9 * (1 if dx >= 0 else -1) * (dx != 0) - 1.2 * (dx == 0), GY - 0.5, 0.6))
    balon_bombeado(b, f1 + 3, fnet, p0, gol, 0.3)
    key(b, F(dur) + 2, location=gol + Vector((0, -0.2, -0.5)))
    celebrar(d, fnet + 2, F(dur) + 2, pts[-1], pts[-1] + Vector((1.2 if dx >= 0 else -1.2, 0.8, 0)), YAW + math.pi - 0.5)
    # rivales a un lado de cada tramo
    for k in range(nseg):
        a_, b_ = pts[k], pts[k + 1]
        m_ = (a_ + b_) / 2
        dv = (b_ - a_).normalized()
        nv = Vector((-dv.y, dv.x, 0)) * (1 if k % 2 else -1)
        le = m_ + nv * 2.4
        ye = mirar_a(le, tuple(a_)[:2])
        e = rival(f"riv{sem}_{k}", cual, k)
        fp = int(fstart + (k + 0.5) * seg)
        lj = m_ + nv * 1.7                                 # se tira y cae de espaldas, lejos del crack (medido)
        yl = mirar_a(lj, tuple(m_)[:2])
        caido = fp + 7 < 1
        if caido:                                       # ya regateado antes del fotograma 1: en el suelo
            e.place(tuple(lj + nv * 0.15), yl, 1)
            key(e.root, 1, location=lj + nv * 0.15 + Vector((0, 0, -0.05)), rotation_euler=(-1.25, 0, yl))
            e.pose(1, hips=(0.2, 0.2), knees=(0.3, 0.3), shoulders=((-1.2, 0.6), (-1.2, -0.6)))
        else:
            e.place(tuple(le), ye, 1)
            vt.guardia(e, 1)
            key(e.root, max(1, fp - 5), location=le, rotation_euler=(0, 0, ye))
            key(e.root, max(2, fp), location=lj, rotation_euler=(0.25, 0, yl))
            e.pose(max(2, fp), hips=(-0.7, 0.3), knees=(0.2, 0.8), shoulders=((-0.8, 0.4), (-0.8, -0.4)), lean=0.3)
            key(e.root, max(3, fp + 7), location=lj + nv * 0.15 + Vector((0, 0, -0.05)), rotation_euler=(-1.25, 0, yl))
            e.pose(max(3, fp + 7), hips=(0.2, 0.2), knees=(0.3, 0.3), shoulders=((-1.2, 0.6), (-1.2, -0.6)))
            e.expresion(max(1, fp - 3), "sorpresa")
        vida(e, dur, 5500 + 10 * sem + k)
    g = portero(f"port{sem}", cual)
    bg = Vector((dx * 0.45, -10.2, 0))
    g.place(tuple(bg), YAW, 1)
    vt.guardia(g, 1)
    key(g.root, f1 - 2, location=bg + Vector((0, 1.4, 0)), rotation_euler=(0, 0, YAW))
    sl = 1 if gol.x < bg.x else -1
    key(g.root, f1 + 6, location=bg + Vector((0.6 * sl, 1.6, 0.25)), rotation_euler=(0, 1.3 * sl, YAW))
    g.expresion(f1, "sorpresa")
    vida(d, dur, 5400 + sem)
    return pos, d


def _tomas_carrera(pos, f0, a, bb, cc, dur, lens=(26, 30, 34, 30)):
    """Cuatro planos (general en diagonal, frontal alto, detrás del crack y detrás de la portería)."""
    t1 = [(1, tuple(pos(1) + Vector((2.4, 1.8, 6.4))), tuple(pos(1) + Vector((-0.4, -1.5, 0.6))))]
    for f in range(max(2, f0), a, 8):
        t1.append((f, tuple(pos(f) + Vector((2.4, 1.8, 6.4))), tuple(pos(f) + Vector((-0.4, -1.5, 0.6)))))
    t1.append((a, tuple(pos(a) + Vector((2.4, 1.8, 6.2))), tuple(pos(a) + Vector((-0.4, -1.5, 0.6)))))
    t2 = [(f, tuple(pos(f) + Vector((0.0, -3.9, 4.3))), tuple(pos(f) + Vector((0, 0, 0.5)))) for f in range(a + 1, bb, 6)]
    t2.append((bb, tuple(pos(bb) + Vector((0.0, -3.9, 4.3))), tuple(pos(bb) + Vector((0, 0, 0.5)))))
    t3 = [(f, tuple(pos(f) + Vector((0.0, 2.8, 2.7))), tuple(pos(f) + Vector((0, -1.2, 0.6)))) for f in range(bb + 1, cc, 5)]
    t3.append((cc, tuple(pos(cc) + Vector((0.0, 2.8, 2.7))), tuple(pos(cc) + Vector((0, -1.2, 0.6)))))
    t4 = [(cc + 1, (0.2, GY - 2.6, 1.2), (0.0, -8.0, 0.9)), (F(dur), (0.0, GY - 2.3, 1.3), (0.2, -7.8, 1.0))]
    return [(lens[0], t1), (lens[1], t2), (lens[2], t3), (lens[3], t4)]


def _solo(sc, dur, quien, cual, t_sale, t_tiro, t_red, textos, sem):
    """Jugada entera de uno: antes de salir, el crack espera con el balón (plano general con el año); luego
    carrera con cortes; red en t_red."""
    f0, f1, fn = F(t_sale), F(t_tiro), F(t_red)
    pos, d = carrera(quien, cual, 0.0, f0, f1, fn, dur, sem=sem)
    for i, (tx, tt, x) in enumerate(textos):
        n = numero(f"tx{i}", tx, (x, -9.0, 3.7), 0.55, oro_m())
        aparecer(n, F(tt))
    vmn.estadio(brazos=0.55, botes=[(t_red, 99, 0.22)])
    a = f0 + int((f1 - f0) * 0.4)
    bb = f0 + int((f1 - f0) * 0.75)
    tomas = _tomas_carrera(pos, f0, a, bb, f1 - 1, dur)
    if f0 > 12:                                         # antes de salir: plano alto del campo y acercamiento
        p = pos(1)
        pre = [(1, tuple(p + Vector((5.5, 6.0, 6.0))), tuple(p + Vector((0, -4.0, 0.5)))),
               (f0 - 1, tuple(p + Vector((4.4, 3.6, 3.8))), tuple(p + Vector((-0.4, -1.5, 0.6))))]
        tomas[0] = (24, pre + [x for x in tomas[0][1] if x[0] > f0])
    vmn.planos(sc, tomas, temblores=[(fn, 8, 0.06)])
    return d


def s_maradona(sc, dur):
    _solo(sc, dur, "diego", "ing", 2.9, 5.65, 6.03, [("1986", 0.15, 0.0)], 1)


def s_messi(sc, dur):
    _solo(sc, dur, "messi", "get", 1.35, 4.35, 4.8, [("2007", 0.15, 0.0)], 2)


def _mitad(sc, dur, quien, cual, t_sale, t_tiro, t_red, u0, sem):
    """Media pantalla en paralelo: un carril solo (se renderiza a 9:16 y se queda la franja central; ver
    componer_139.py, que apila Maradona arriba y Messi abajo, con los mismos cortes a la vez)."""
    f0, f1, fn = max(1, F(t_sale)), F(t_tiro), F(t_red)
    pos, d = carrera(quien, cual, 0.0, f0, f1, fn, dur, u0=u0, sem=sem)
    vmn.estadio(brazos=0.6, botes=[(t_red, 99, 0.22)])
    a = f0 + int((f1 - f0) * 0.4)
    bb = f0 + int((f1 - f0) * 0.75)
    vmn.planos(sc, _tomas_carrera(pos, f0, a, bb, f1 - 1, dur), temblores=[(2, 6, 0.05), (fn, 8, 0.06)])


ESC_G = (0.04, 2.9, 3.3, 0.35)     # gancho: ya a mitad de jugada en el fotograma 0
ESC_C = (0.15, 3.5, 3.9, 0.0)      # calco: la jugada entera


def s_gancho_a(sc, dur):
    _mitad(sc, dur, "diego", "ing", *ESC_G, 10)


def s_gancho_b(sc, dur):
    _mitad(sc, dur, "messi", "get", *ESC_G, 11)


def s_calco_a(sc, dur):
    _mitad(sc, dur, "diego", "ing", *ESC_C, 20)


def s_calco_b(sc, dur):
    _mitad(sc, dur, "messi", "get", *ESC_C, 21)


def s_mano(sc, dur):
    """Messi salta con el portero y la mete con la mano en «mano» (2,93 s); primer plano de la mano."""
    PG, PD, Z = vmn.PG, vmn.PD, vmn.Z_SALTO
    d = messi("messi_m")
    g = portero("port_m", "esp")
    fj, ft = F(2.25), F(2.93)
    # antes del salto: Messi entra al área, el portero espera
    d.correr(1, fj - 4, PD + Vector((0.6, 4.0, 0)), PD, yaw=YAW + math.pi, pasos_s=2.8)
    d.expresion(1, "picaro")
    g.place(tuple(PG), YAW, 1)
    vt.guardia(g, 1)
    for f in (fj, ft, ft + 4):
        d.place(tuple(PD + Vector((0, 0, Z + 0.04 * (f >= ft)))), YAW + math.pi, f)
        vmn.mano_arriba(d, f, "L")
        g.place(tuple(PG + Vector((0, 0, Z * 0.72))), YAW, f)
        vmn.salto_portero(g, f)
    key(d.root, ft + 10, location=PD, rotation_euler=(0, 0, YAW + math.pi))
    d.reposo(ft + 10)
    key(g.root, ft + 10, location=PG, rotation_euler=(0, 0, YAW))
    g.reposo(ft + 10)
    g.expresion(ft + 2, "enfadado")
    b = balon()
    tope = vmn.mano_pos(d, sc, ft) + Vector((0, -0.05, 0.14))
    sc.frame_set(1)
    balon_bombeado(b, 1, ft, Vector((3.5, -5.0, 1.0)), tope, 1.2)
    gol = Vector((0.5, GY - 0.5, 0.9))
    balon_bombeado(b, ft + 1, F(3.25), tope, gol, 0.3)
    key(b, F(dur) + 2, location=gol + Vector((0, -0.2, -0.75)))
    vt.red_sacude(F(3.25))
    d.expresion(ft, "grito")
    n = numero("tambien", "2007", (0.0, -9.0, 3.6), 0.55, oro_m())
    aparecer(n, F(0.35))
    vida(d, dur, 5601)
    vida(g, dur, 5602)
    vmn.estadio(brazos=0.6, botes=[(3.25, 99, 0.2)])
    c = (PD + PG) / 2 + Vector((0, 0, 1.6))
    vmn.planos(sc, [
        (26, [(1, (4.2, 1.0, 2.6), (1.0, -7.0, 1.1)), (fj - 1, (3.6, -1.5, 2.3), tuple(c))]),
        (38, [(fj, tuple(tope + Vector((2.4, 0.1, 0.15))), tuple(tope + Vector((0, 0, -0.3)))), (ft + 3, tuple(tope + Vector((2.2, 0.05, 0.1))), tuple(tope + Vector((0, 0, -0.3))))]),
        (30, [(ft + 4, (1.3, GY - 2.3, 1.2), (0.0, -9.3, 1.4)), (F(dur), (1.0, GY - 2.0, 1.3), (0.0, -9.3, 1.3))]),
    ], temblores=[(ft, 6, 0.05), (F(3.25), 8, 0.07)])


def s_cierre(sc, dur):
    """Maradona y Messi juntos, cada uno con su año encima; levantan la mano en «Comenta»."""
    from .video_iberia import yo
    da, ms = maradona("diego_f"), messi("messi_f")
    la, lb = Vector((0.75, -6.0, 0)), Vector((-0.75, -6.0, 0))
    da.place(tuple(la), mirar_a(la, (0.3, 0.0)), 1)
    ms.place(tuple(lb), mirar_a(lb, (-0.3, 0.0)), 1)
    for p, s in ((da, 5701), (ms, 5702)):
        p.reposo(1)
        p.expresion(1, "picaro")
        jarras(p, 3)
        vida(p, dur, s)
    for nom, x in (("1986", 0.75), ("2007", -0.75)):
        n = numero("c" + nom, nom, (x, -6.2, 2.0), 0.26, oro_m())
        aparecer(n, F(0.2))
    yo(da, F(1.15), "R")
    yo(ms, F(1.3), "L")
    vmn.estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    vmn.planos(sc, [(30, [(1, (0.0, -2.0, 1.75), (0.0, -6.0, 1.55)), (F(1.1), (0.0, -2.2, 1.75), (0.0, -6.0, 1.55))]),
                    (34, [(F(1.1) + 1, (0.4, -2.6, 1.6), (0.0, -6.0, 1.6)), (F(dur), (0.3, -2.8, 1.65), (0.0, -6.0, 1.6))])])


ESCENAS = {"ganchoA": s_gancho_a, "ganchoB": s_gancho_b, "maradona": s_maradona, "messi": s_messi,
           "calcoA": s_calco_a, "calcoB": s_calco_b, "mano": s_mano, "cierre": s_cierre}

ROTULOS = {
    "ganchoA": [], "ganchoB": [], "calcoA": [], "calcoB": [],
    "gancho": [("EL MISMO GOL", "amarillo", 0.0, 2.9), ("21 AÑOS DESPUÉS", "blanco", 2.95, None)],
    "maradona": [("MÉXICO 86", "blanco", 0.15, 1.5), ("ARGENTINA - INGLATERRA", "blanco", 1.53, 2.5),
                 ("MARADONA", "amarillo", 2.55, 4.2), ("¡MEDIO EQUIPO!", "amarillo", 4.23, 5.98),
                 ("¡GOLAZO!", "amarillo", 6.03, None)],
    "messi": [("ABRIL 2007", "blanco", 0.15, 1.35), ("COPA DEL REY · GETAFE", "blanco", 1.39, 2.75),
              ("MESSI, 19 AÑOS", "amarillo", 2.79, 4.3), ("¡LO MISMO!", "amarillo", 4.35, None)],
    "calco": [("MISMA SALIDA", "blanco", 0.15, 1.15), ("MISMOS REGATES", "blanco", 1.21, 2.35),
              ("MISMO FINAL", "blanco", 2.39, 3.5), ("UN CALCO", "amarillo", 3.57, None)],
    "mano": [("ESE MISMO AÑO", "blanco", 0.15, 0.85), ("CONTRA EL ESPANYOL", "blanco", 0.87, 2.2),
             ("¡CON LA MANO!", "rojo", 2.25, None)],
    "cierre": [("¿CUÁL FUE MEJOR?", "amarillo", 0.15, 1.1), ("COMENTA", "blanco", 1.15, None)],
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
