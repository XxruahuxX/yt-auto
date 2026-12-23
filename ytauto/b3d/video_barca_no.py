"""«El Barça dijo NO a Cristiano por 17 millones» (vídeo 156).

Datos (comprobados el 22-dic-2026; Laporta en «Iniestazo», enero de 2021, recogido por ESPN, Sky Sports, FourFourTwo):
en 2003 le ofrecieron al Barça a Cristiano (Sporting) por 17 millones (el United pagaba 19); Laporta dijo que no
porque acababan de invertir en Ronaldinho. Messi (nacido en junio de 1987) tenía 16 años y estaba en la cantera.
Cristiano fichó por el Manchester United (2003) y en 2009 por el Real Madrid.

Escenas: gancho (los dos con la misma camiseta a rayas granate y azul; un «NO» rojo cae entre ellos y se separan),
oferta (un agente abre un maletín y sale Cristiano adolescente; «17M»), motivo (Ronaldinho entra y se sienta en la
única silla; Cristiano se queda de pie), cantera (se abre una puerta y asoma Messi con 16 años y un balón), despues
(Cristiano se va con una maleta y vuelve de blanco frente a Messi) y cierre (los dos juntos y una montaña de copas).

Caricaturas (parodia), camisetas genéricas sin escudos ni logos.
Tiempos de la voz Orus (Whisper + 0,15 s), 23-dic-2026.
Uso: igual que video_mano.py. Guion y voz: guiones/156_barca_cristiano.yaml."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

OUT = "/tmp"
GRANATE, AZUL_B, BLANCO, ROJO_U, VERDE_S = (150, 16, 62), (26, 70, 170), (246, 246, 248), (200, 20, 30), (0, 128, 80)
TRAJE = (36, 38, 48)

if bpy is not None:
    from . import video_mano as vmn
    from . import video_temblor as vt
    from .core import key
    from .famosos import MESSI, CR7, RONALDINHO, rayas, tupe_cr
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import numero, oro_m, _mat
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, oculto
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, mirar_a


def _set_out(o):
    global OUT
    OUT = o
    vmn._set_out(o)


def planos(sc, tomas, temblores=()):
    return vmn.planos(sc, tomas, temblores)


def rojo_m():
    m = _mat("rojo_no", (222, 24, 36), 0.35, 0.3)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (0.9, 0.05, 0.05, 1)
    b.inputs["Emission Strength"].default_value = 0.8
    return m


def caja(n, loc, esc, col, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = n
    o.scale = esc
    o.data.materials.append(_mat(n + "_m", col, 0.5, 0.2))
    if parent is not None:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def pivote(n, loc):
    bpy.ops.object.empty_add(location=loc)
    e = bpy.context.active_object
    e.name = n
    return e


# ------------------------------------------------------------------ personajes
def cr7(n="cr7", kit="barca", alto=1.87):
    col = {"barca": GRANATE, "sporting": VERDE_S, "united": ROJO_U, "blanco": BLANCO}[kit]
    p = Personaje(n, kit=col, num="7", pelo="rapado", pelo_col=(38, 26, 18), piel=(222, 168, 128), ojos=(70, 45, 25),
                  pantalon=BLANCO if kit in ("blanco", "united", "sporting") else AZUL_B,
                  medias=BLANCO if kit != "united" else (20, 20, 24),
                  ribete=(214, 170, 60) if kit == "blanco" else BLANCO).build()
    tupe_cr(p, (38, 26, 18))
    if kit == "barca":
        rayas(p, GRANATE, AZUL_B, n=10)
    elif kit == "sporting":
        rayas(p, VERDE_S, BLANCO, n=10)
    return _alto(p, alto)


def messi(n="messi", kit="barca", alto=1.70):
    p = MESSI(n)
    if kit == "barca":
        rayas(p, GRANATE, AZUL_B, n=10)
    return _alto(p, alto)


def agente(n="agente"):
    p = Personaje(n, kit=TRAJE, num="", pelo="raya", pelo_col=(30, 24, 20), piel=(226, 182, 146), ojos=(50, 40, 30),
                  pantalon=TRAJE, medias=(20, 20, 24), ribete=(200, 200, 205)).build()
    return _alto(p, 1.80)


def estadio():
    vt.estadio(brazos=0.35, botes=[(0.0, 99, 0.08)])


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Fotograma 0: los dos juntos con la misma camiseta; «el Barça dijo que no» (2,4): cae un «NO» rojo entre ellos
    y se apartan."""
    a, b = messi("messi_g"), cr7("cr7_g")
    la, lb = Vector((-0.5, -6.0, 0)), Vector((0.5, -6.0, 0))
    a.place(tuple(la), mirar_a(la, (0, 0)), 1)
    b.place(tuple(lb), mirar_a(lb, (0, 0)), 1)
    for p in (a, b):
        p.reposo(1)
        p.expresion(1, "feliz")
    a.pose(F(0.3), shoulders=((-0.3, 0.2), (-1.0, -1.3)), elbows=(-0.2, -0.6))
    b.pose(F(0.3), shoulders=((-1.0, 1.3), (-0.3, -0.2)), elbows=(-0.6, -0.2))
    f_no = F(2.73)
    for p, l, d in ((a, la, -1), (b, lb, 1)):
        p.place(tuple(l), mirar_a(l, (0, 0)), f_no)
        p.place(tuple(l + Vector((0.55 * d, 0, 0))), mirar_a(l, (0, 0)), f_no + 8)
        p.reposo(f_no + 2)
        p.expresion(f_no, "sorpresa")
        p.expresion(f_no + 14, "triste")
    no = numero("no", "NO", (0.0, -6.15, 1.35), 1.0, rojo_m())
    key(no, 1, location=Vector((0, -6.15, 8)))
    key(no, f_no - 1, location=Vector((0, -6.15, 8)))
    key(no, f_no + 3, location=Vector((0, -6.15, 1.2)))
    key(no, f_no + 6, location=Vector((0, -6.15, 1.35)))
    vida(a, dur, 1561)
    vida(b, dur, 1562)
    estadio()
    planos(sc, [(30, [(1, (0.0, -2.4, 1.8), (0.0, -6.0, 1.6)), (f_no - 1, (0.0, -2.8, 1.8), (0.0, -6.0, 1.6))]),
                (26, [(f_no, (0.0, -2.2, 1.6), (0.0, -6.0, 1.45)), (F(dur), (0.0, -2.5, 1.65), (0.0, -6.0, 1.45))])],
           temblores=[(f_no + 3, 6, 0.05)])


def s_oferta(sc, dur):
    """«En 2003» (1,2): «2003»; el agente abre el maletín y sale Cristiano adolescente (verde y blanco);
    «diecisiete millones» (3,2): «17M»."""
    g = agente()
    lg = Vector((-0.75, -6.0, 0))
    g.place(tuple(lg), mirar_a(lg, (0.4, 0)), 1)
    g.reposo(1)
    g.expresion(1, "picaro")
    mal = pivote("maletin", (0.15, -6.0, 0.0))
    caja("maletin_base", (0.15, -6.0, 0.18), (0.75, 0.42, 0.34), (70, 46, 30), mal)
    bis = pivote("maletin_bisagra", (0.15, -5.79, 0.36))
    tapa = caja("maletin_tapa", (0.15, -6.0, 0.38), (0.75, 0.42, 0.05), (90, 60, 40), bis)
    f_abre, f_sale, f_17 = F(1.69), F(2.29), F(2.95)
    key(bis, 1, rotation_euler=(0, 0, 0))
    key(bis, f_abre, rotation_euler=(0, 0, 0))
    key(bis, f_abre + 6, rotation_euler=(-1.9, 0, 0))
    g.pose(f_abre, shoulders=((-0.9, 0.1), (-0.3, -0.1)), elbows=(-0.4, -0.2), lean=0.25)
    g.pose(f_abre + 10, shoulders=((-0.6, 0.7), (-0.6, -0.7)), elbows=(-0.3, -0.3))
    c = cr7("cr7_teen", "sporting", alto=1.60)
    lc = Vector((0.15, -6.05, 0.0))
    s = c.root.scale[0]
    c.place(tuple(lc), mirar_a(lc, (0, 0)), 1)
    oculto(c.root, f_sale)
    c.place(tuple(lc), mirar_a(lc, (0, 0)), f_sale)
    aparecer(c.root, f_sale, s)
    c.pose(f_sale + 6, shoulders=((-0.2, 1.4), (-0.2, -1.4)), elbows=(-0.2, -0.2))
    c.expresion(f_sale, "feliz")
    n1 = numero("anio", "2003", (0.0, -6.6, 2.6), 0.5, oro_m())
    aparecer(n1, F(1.07))
    n2 = numero("precio", "17M", (0.95, -6.3, 1.7), 0.55, oro_m())
    aparecer(n2, f_17)
    vida(g, dur, 1563)
    vida(c, dur, 1564)
    estadio()
    planos(sc, [(28, [(1, (-0.2, -2.6, 1.4), (-0.2, -6.0, 1.0)), (f_sale - 1, (-0.2, -2.8, 1.4), (-0.1, -6.0, 1.0))]),
                (32, [(f_sale, (0.5, -2.9, 1.5), (0.2, -6.0, 1.3)), (f_17 - 1, (0.5, -3.1, 1.5), (0.2, -6.0, 1.3))]),
                (28, [(f_17, (0.5, -2.6, 1.8), (0.5, -6.0, 1.6)), (F(dur), (0.5, -2.8, 1.8), (0.5, -6.0, 1.6))])])


def silla(loc):
    root = pivote("silla", loc)
    x, y, _ = loc
    madera = (140, 92, 54)
    caja("silla_asiento", (x, y, 0.5), (0.5, 0.5, 0.06), madera, root)
    caja("silla_respaldo", (x, y + 0.23, 0.82), (0.5, 0.05, 0.6), madera, root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            caja(f"silla_pata{sx}{sy}", (x + 0.21 * sx, y + 0.21 * sy, 0.24), (0.05, 0.05, 0.48), madera, root)
    return root


def s_motivo(sc, dur):
    """«¿El problema?» (0,15): Cristiano mira la única silla; «Ronaldinho» (1,3): entra y se sienta; Cristiano, de pie."""
    silla((0.3, -6.2, 0))
    c = cr7("cr7_m", "sporting", alto=1.65)
    lc = Vector((-1.15, -6.0, 0))
    c.place(tuple(lc), mirar_a(lc, (0.3, -6.2)), 1)
    c.reposo(1)
    c.expresion(1, "feliz")
    r = _alto(RONALDINHO("ronaldinho_m"), 1.81)
    f_entra, f_sienta = F(0.75), F(1.79)
    r.correr(f_entra, f_sienta - 4, (2.6, -6.0, 0), (0.3, -6.0, 0), yaw=mirar_a((2.6, -6.0), (0.3, -6.0)), amp=0.5)
    oculto(r.root, f_entra)
    r.place((0.3, -6.05, 0), mirar_a((0.3, -6.2), (0.3, 0)), f_sienta)
    r.pose(f_sienta, hips=(-1.5, -1.5), knees=(1.5, 1.5), pelvis_z=-0.1,
           shoulders=((-0.2, 0.8), (-0.2, -0.8)), elbows=(-0.2, -0.2))
    r.expresion(f_entra, "feliz")
    r.expresion(f_sienta, "grito")
    c.mirar(f_sienta, 0.6)
    c.expresion(f_sienta + 4, "triste")
    c.pose(f_sienta + 4, shoulders=((-0.1, 0.5), (-0.1, -0.5)), elbows=(-0.9, -0.9))
    vida(c, dur, 1565)
    vida(r, dur, 1566, skip=((0.5, 1.8),))
    estadio()
    planos(sc, [(28, [(1, (0.0, -2.4, 1.5), (-0.1, -6.0, 1.1)), (f_sienta - 1, (0.1, -2.7, 1.5), (0.0, -6.0, 1.1))]),
                (28, [(f_sienta, (2.1, -3.2, 1.5), (-0.1, -6.1, 0.95)), (F(dur), (2.2, -3.4, 1.5), (-0.1, -6.1, 0.95))])])


def s_cantera(sc, dur):
    """«En la cantera» (0,6): se abre una puerta; «dieciséis» (2,0): «16»; «Messi» (2,9): asoma con el balón."""
    x0 = -0.6
    caja("marco_l", (x0 - 0.05, -6.3, 1.1), (0.1, 0.12, 2.2), (240, 240, 240))
    caja("marco_r", (x0 + 1.05, -6.3, 1.1), (0.1, 0.12, 2.2), (240, 240, 240))
    caja("marco_t", (x0 + 0.5, -6.3, 2.25), (1.2, 0.12, 0.1), (240, 240, 240))
    caja("pared", (x0 + 0.5, -6.45, 1.3), (5.0, 0.1, 2.6), (60, 70, 120))
    bis = pivote("puerta_bisagra", (x0, -6.25, 0))
    caja("puerta", (x0 + 0.5, -6.25, 1.1), (1.0, 0.06, 2.2), GRANATE, bis)
    f_abre = F(0.49)
    key(bis, 1, rotation_euler=(0, 0, 0))
    key(bis, f_abre, rotation_euler=(0, 0, 0))
    key(bis, f_abre + 10, rotation_euler=(0, 0, -1.7))
    m = messi("messi_j", alto=1.45)
    lm = Vector((x0 + 0.5, -6.2, 0))
    m.place(tuple(lm + Vector((0, -0.3, 0))), mirar_a(lm, (0, 0)), 1)
    m.place(tuple(lm + Vector((0, -0.3, 0))), mirar_a(lm, (0, 0)), f_abre + 6)
    m.place(tuple(lm + Vector((0, 1.0, 0))), mirar_a(lm, (0, 0)), F(1.9))
    m.reposo(1)
    m.expresion(1, "feliz")
    m.pose(F(3.07), shoulders=((-0.2, 1.3), (0.05, -0.12)), elbows=(-0.3, -0.2))
    m.expresion(F(3.07), "grito")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0, 0, 0), segments=20, ring_count=10)
    bal = bpy.context.active_object
    bal.name = "balon_m"
    bal.data.materials.append(_mat("balon_b", (250, 250, 250), 0.4, 0.3))
    for f in range(1, F(dur) + 2, 3):
        mz = 0.11 + 0.35 * abs(math.sin(f / 4.0))
        y = -6.5 if f < f_abre + 6 else min(-5.1, -6.5 + (f - f_abre - 6) * 0.06)
        key(bal, f, location=(x0 + 0.85, y, mz))
    n = numero("dieciseis", "16", (x0 + 1.5, -6.3, 1.8), 0.6, oro_m())
    aparecer(n, F(1.91))
    vida(m, dur, 1567)
    estadio()
    planos(sc, [(28, [(1, (0.6, -2.2, 1.6), (0.1, -6.2, 1.2)), (F(1.9), (0.5, -2.5, 1.5), (0.0, -6.2, 1.1))]),
                (32, [(F(1.9) + 1, (0.3, -2.4, 1.3), (0.0, -6.0, 1.1)), (F(dur), (0.3, -2.6, 1.3), (0.0, -6.0, 1.1))])])


def s_despues(sc, dur):
    """«Se fue al United» (0,8): se va con la maleta (de rojo); «al Real Madrid» (2,2): vuelve de blanco, frente a
    Messi."""
    c = cr7("cr7_u", "united")
    f_cambio = F(2.3)
    c.correr(1, f_cambio - 2, (-0.2, -6.0, 0), (2.4, -6.6, 0), yaw=mirar_a((-0.2, -6.0), (2.4, -6.6)), amp=0.4)
    c.expresion(1, "picaro")
    mal = caja("maleta", (0, 0, 0), (0.42, 0.18, 0.55), (60, 40, 30))
    mal.parent = c.hand["R"] if hasattr(c, "hand") else c.el["R"]
    mal.location = (0.0, 0.0, -0.45)
    key(c.root, f_cambio - 1, scale=tuple(c.root.scale))
    key(c.root, f_cambio, scale=(0.001, 0.001, 0.001))
    b = cr7("cr7_rm", "blanco")
    m = messi("messi_d")
    lb, lm = Vector((0.62, -6.0, 0)), Vector((-0.62, -6.0, 0))
    s = b.root.scale[0]
    oculto(b.root, f_cambio)
    b.place(tuple(lb), mirar_a(lb, (-1.0, 0.0)), f_cambio)
    aparecer(b.root, f_cambio, s)
    b.reposo(f_cambio)
    b.pose(f_cambio + 6, shoulders=((-1.0, 0.45), (-1.0, -0.45)), elbows=(-1.9, -1.9))
    b.expresion(f_cambio, "picaro")
    sm = m.root.scale[0]
    oculto(m.root, f_cambio)
    m.place(tuple(lm), mirar_a(lm, (1.0, 0.0)), f_cambio)
    aparecer(m.root, f_cambio, sm)
    m.reposo(f_cambio)
    m.expresion(f_cambio, "picaro")
    vida(b, dur, 1568)
    vida(m, dur, 1569)
    estadio()
    planos(sc, [(28, [(1, (0.2, -2.4, 1.6), (0.3, -6.2, 1.2)), (f_cambio - 1, (0.6, -2.6, 1.6), (1.4, -6.4, 1.2))]),
                (30, [(f_cambio, (0.0, -2.6, 1.7), (0.0, -6.0, 1.5)), (F(dur), (0.0, -2.9, 1.7), (0.0, -6.0, 1.5))])])


def s_cierre(sc, dur):
    """Los dos de azulgrana, juntos (sin tocarse la cabeza), detrás una montaña de copas genéricas; «?»."""
    a, b = messi("messi_c"), cr7("cr7_c")
    la, lb = Vector((-0.42, -6.0, 0)), Vector((0.42, -6.0, 0))
    a.place(tuple(la), mirar_a(la, (0, 0)), 1)
    b.place(tuple(lb), mirar_a(lb, (0, 0)), 1)
    a.pose(1, shoulders=((0.0, 0.15), (-0.2, -1.2)), elbows=(-0.2, -0.3))
    b.pose(1, shoulders=((-0.2, 1.2), (0.0, -0.15)), elbows=(-0.3, -0.2))
    a.expresion(1, "feliz")
    b.expresion(1, "feliz")
    k = 0
    for fila, (n, z, y) in enumerate(((5, 1.0, -8.6), (4, 1.95, -8.75), (3, 2.9, -8.9), (2, 3.85, -9.05))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.9
            cp = copa_mundo(f"copa{k}", (x, y, z), 1.4)
            aparecer(cp, F(0.15) + 2 * k, 1.4)
            k += 1
    q = numero("preg", "?", (0.0, -6.3, 2.45), 0.5, oro_m())
    aparecer(q, F(0.9))
    confeti_desde((0.0, -8.0, 4.5), 2.0, 3.0, 90, F(0.3), F(dur) + 24, 1570)
    vida(a, dur, 1571)
    vida(b, dur, 1572)
    estadio()
    planos(sc, [(26, [(1, (0.0, -2.4, 1.9), (0.0, -6.5, 1.9)), (F(dur), (0.0, -2.8, 1.95), (0.0, -6.5, 2.0))])])


ESCENAS = {"gancho": s_gancho, "oferta": s_oferta, "motivo": s_motivo, "cantera": s_cantera, "despues": s_despues,
           "cierre": s_cierre}

ROTULOS = {
    "gancho": [("MESSI + CRISTIANO", "amarillo", 0.15, 2.65), ("EL BARÇA DIJO NO", "rojo", 2.73, None)],
    "oferta": [("EN 2003", "blanco", 1.07, 2.9), ("POR 17 MILLONES", "amarillo", 2.95, None)],
    "motivo": [("¿EL PROBLEMA?", "blanco", 0.15, 1.72), ("RONALDINHO", "amarillo", 1.79, None)],
    "cantera": [("EN LA CANTERA...", "blanco", 0.49, 1.85), ("16 AÑOS...", "blanco", 1.91, 3.0), ("¡MESSI!", "amarillo", 3.07, None)],
    "despues": [("AL UNITED", "rojo", 0.87, 2.3), ("Y AL REAL MADRID", "blanco", 2.35, None)],
    "cierre": [("¿CUÁNTAS CHAMPIONS JUNTOS?", "amarillo", 0.15, None)],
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
