"""«Messi pudo jugar con España... y pasó esto» (vídeo 155).

Datos (comprobados el 22-dic-2026; ESPN, Goal, La Nación, Telemundo, FIFA): España intentó convencer a Messi de jugar
con ella; el 29-jun-2004 Argentina jugó un amistoso sub-20 contra Paraguay (8-0) y Messi salió y marcó. El
19-jul-2026 España ganó 1-0 a Argentina la final del Mundial, la última de Messi. Messi ganó el Mundial 2022.

Escenas: gancho (una camiseta roja en una percha; Messi la aparta con la mano), partido (estadio y un dirigente con un
calendario: «2004»), gol (Messi joven se va del portero y marca: «8-0»), final (túnel de vestuarios; Messi mira al
rival, que va de rojo: «2026»), derrota (Messi pasa junto a una copa genérica sin tocarla: «1-0») y cierre (Messi
levanta la copa de 2022 y, al lado, la percha con la camiseta roja).

Caricaturas (parodia), camisetas genéricas sin escudos ni logos.
Tiempos de la voz Orus (Whisper + 0,15 s), 23-dic-2026.
Uso: igual que video_mano.py. Guion y voz: guiones/155_messi_con_espana.yaml."""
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
CELESTE, BLANCO, ROJO_E, AZUL_O = (120, 185, 235), (245, 245, 250), (190, 18, 32), (20, 30, 80)
HINCHAS_AR = [CELESTE, BLANCO, CELESTE, BLANCO, (250, 200, 30), CELESTE]
ASIENTOS = ((120, 185, 235), (232, 232, 236), (120, 185, 235))

if bpy is not None:
    from . import video_mano as vmn
    from . import video_temblor as vt
    from .core import key
    from .famosos import MESSI, LAMINE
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


def estadio(brazos=0.4, botes=((0.0, 99, 0.1),)):
    vt.estadio(HINCHAS_AR, ASIENTOS, brazos=brazos, botes=list(botes))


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


def messi(n="messi", alto=1.70):
    return _alto(MESSI(n), alto)


def percha(n, loc):
    """Perchero de pie con una camiseta roja genérica (sin escudo). Devuelve (raíz, camiseta)."""
    x, y, z = loc
    root = pivote(n, loc)
    metal = (180, 180, 190)
    caja(n + "_poste", (x, y, 0.95), (0.05, 0.05, 1.9), metal, root)
    caja(n + "_pie", (x, y, 0.02), (0.6, 0.6, 0.04), metal, root)
    caja(n + "_barra", (x, y, 1.86), (0.5, 0.04, 0.04), metal, root)
    cam = pivote(n + "_cam", (x, y - 0.06, 1.84))
    cam.parent = root
    cam.matrix_parent_inverse = root.matrix_world.inverted()
    caja(n + "_cuerpo", (x, y - 0.06, 1.47), (0.5, 0.06, 0.66), ROJO_E, cam)
    for sx in (-1, 1):
        caja(f"{n}_manga{sx}", (x + 0.33 * sx, y - 0.06, 1.68), (0.2, 0.06, 0.22), ROJO_E, cam, rot=(0, 0.5 * sx, 0))
    caja(n + "_cuello", (x, y - 0.1, 1.79), (0.18, 0.02, 0.04), (250, 196, 0), cam)
    return root, cam


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Fotograma 0: la camiseta roja en primer plano; «Y él dijo que no» (1,5): Messi la aparta con la mano."""
    _, cam = percha("percha", (0.47, -5.6, 0))
    m = messi("messi_g")
    lm = Vector((-0.55, -6.1, 0))
    m.place(tuple(lm), mirar_a(lm, (0.25, -5.6)), 1)
    m.reposo(1)
    m.expresion(1, "picaro")
    f_no = F(1.63)
    m.pose(f_no - 4, shoulders=((-0.3, 0.1), (-1.3, -0.4)), elbows=(-0.2, -0.3))
    m.pose(f_no + 4, shoulders=((-0.3, 0.1), (-1.2, 0.5)), elbows=(-0.2, -0.2))
    key(cam, 1, rotation_euler=(0, 0, 0))
    key(cam, f_no, rotation_euler=(0, 0, 0))
    key(cam, f_no + 6, rotation_euler=(0, 0, -1.0))
    key(cam, f_no + 14, rotation_euler=(0, 0, -0.75))
    m.place(tuple(lm), mirar_a(lm, (0, 0)), f_no + 8)
    m.cabeza(f_no + 8, 0.0, 0.0)
    m.expresion(f_no + 6, "feliz")
    vida(m, dur, 1551)
    estadio()
    planos(sc, [(26, [(1, (0.05, -3.4, 1.6), (-0.1, -5.8, 1.45)), (f_no - 1, (0.0, -3.6, 1.6), (-0.1, -5.8, 1.45))]),
                (28, [(f_no, (-0.1, -2.6, 1.6), (-0.2, -6.0, 1.4)), (F(dur), (-0.1, -2.9, 1.6), (-0.2, -6.0, 1.4))])])


def s_partido(sc, dur):
    """«En 2004» (0,15): «2004» en un calendario que sostiene un dirigente; «amistoso» (1,6): el balón en el centro."""
    d = Personaje("dirigente", kit=(36, 38, 48), num="", pelo="raya", pelo_col=(140, 140, 140), piel=(226, 182, 146),
                  ojos=(50, 40, 30), pantalon=(36, 38, 48), medias=(20, 20, 24), ribete=CELESTE).build()
    _alto(d, 1.78)
    ld = Vector((0.0, -6.15, 0))
    d.place(tuple(ld), mirar_a(ld, (0, 0)), 1)
    d.reposo(1)
    d.pose(F(0.2), shoulders=((-1.1, 0.25), (-1.1, -0.25)), elbows=(-0.4, -0.4))
    d.expresion(1, "picaro")
    cal = caja("calendario", (0.0, -5.6, 1.15), (0.6, 0.03, 0.7), (250, 250, 250))
    caja("calendario_top", (0.0, -5.575, 1.45), (0.6, 0.02, 0.12), (200, 30, 40))
    n = numero("anio", "2004", (0.0, -5.57, 0.98), 0.26, _mat("tinta", (30, 30, 40), 0.6, 0.0))
    nb = numero("vs", "ARG - PAR", (0.0, -7.0, 2.6), 0.4, oro_m())
    aparecer(nb, F(1.83))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0.9, -6.3, 0.11), segments=20, ring_count=10)
    bpy.context.active_object.data.materials.append(_mat("balon_b", (250, 250, 250), 0.4, 0.3))
    vida(d, dur, 1552)
    estadio(brazos=0.25)
    planos(sc, [(30, [(1, (0.0, -3.2, 1.55), (0.0, -5.8, 1.45)), (F(1.79), (0.0, -3.5, 1.55), (0.0, -5.8, 1.45))]),
                (26, [(F(1.79) + 1, (0.2, -2.8, 1.9), (0.0, -6.5, 1.8)), (F(dur), (0.2, -3.1, 1.9), (0.0, -6.5, 1.8))])])


def s_gol(sc, dur):
    """Messi joven conduce, deja atrás al portero y marca («marcó», 2,4); «8-0» sobre la portería."""
    from .video_chilena import portero, BASE_P, YAW
    from .escenario import GY
    m = messi("messi_j", alto=1.55)
    f_reg, f_tiro, f_red = F(1.3), F(2.0), F(2.39)
    p0, p1 = Vector((0.4, -3.0, 0)), Vector((-1.1, -8.6, 0))
    m.correr(1, f_tiro, p0, p1, yaw=mirar_a(p0, p1), amp=0.9)
    m.expresion(1, "picaro")
    m.pose(f_tiro + 3, shoulders=((-0.2, 1.4), (-0.2, -1.4)), elbows=(-0.2, -0.2))
    m.expresion(f_red, "grito")
    y0 = mirar_a(p0, p1)
    giro = y0 + ((math.pi - y0 + math.pi) % (2 * math.pi) - math.pi)              # se vuelve hacia la cámara por el lado corto
    m.place(tuple(p1), y0, f_red + 1)
    for df, z in ((8, 0.0), (12, 0.42), (16, 0.0), (18, 0.0), (22, 0.38), (26, 0.0)):   # y lo celebra dando saltos
        key(m.root, f_red + df, location=p1 + Vector((0, 0, z)), rotation_euler=(0, 0, giro))
    for df in (8, 12, 16, 22, 26):
        q = 0.25 if df % 4 else 0.0
        m.pose(f_red + df, hips=(0.0, 0.0), knees=(0.0, 0.0), shoulders=((-0.2, 2.45 + q), (-0.2, -2.45 - q)), elbows=(-0.2, -0.2))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0, 0, 0), segments=20, ring_count=10)
    b = bpy.context.active_object
    b.name = "balon_gol"
    b.data.materials.append(_mat("balon_b", (250, 250, 250), 0.4, 0.3))
    for f in range(1, f_tiro + 1, 2):
        u = (f - 1) / max(1, f_tiro - 1)
        q = p0.lerp(p1, u) + Vector((0.15, -0.45, 0.11))
        key(b, f, location=q)
    key(b, f_red, location=Vector((-0.6, GY - 0.75, 0.62)))
    for df, y, z in ((5, -0.6, 0.11), (9, -0.45, 0.24), (13, -0.35, 0.11)):          # toca la red y cae
        key(b, f_red + df, location=Vector((-0.6, GY + y, z)))
    g = portero("portero_par")
    g.place(tuple(BASE_P), YAW, 1)
    vt.guardia(g, 1)
    key(g.root, f_reg, location=BASE_P, rotation_euler=(0, 0, YAW))
    for df, dx, z, gi in ((9, 0.85, 0.55, 1.10), (16, 1.25, 0.34, 1.52), (19, 1.3, 0.42, 1.50), (22, 1.32, 0.34, 1.52)):   # vuela y cae
        key(g.root, f_reg + df, location=BASE_P + Vector((dx, 0.3, z)), rotation_euler=(0, gi, YAW))
    g.pose(f_reg + 10, shoulders=((-0.3, 1.5), (-0.3, -1.5)), elbows=(-0.1, -0.1))
    g.expresion(f_reg, "sorpresa")
    n = numero("ocho", "8-0", (0.0, GY - 0.6, 3.2), 0.7, oro_m())
    aparecer(n, f_red + 2)
    confeti_desde((0.0, GY + 1.0, 3.0), 2.5, 3.0, 100, f_red, F(dur) + 24, 1553)
    vida(m, dur, 1554)
    estadio(brazos=0.4, botes=[(2.39, 99, 0.2)])
    planos(sc, [(28, [(1, (2.2, 0.2, 1.6), (0.0, -4.5, 0.9)), (f_reg - 1, (1.6, -2.4, 1.6), (-0.4, -6.4, 0.9))]),
                (30, [(f_reg, (1.6, -4.6, 1.5), (-0.8, -8.8, 0.9)), (f_red + 6, (1.2, -5.2, 1.6), (-0.8, -9.4, 1.2))]),
                (26, [(f_red + 7, (-0.6, -5.0, 1.5), (-1.0, -8.6, 1.4)), (F(dur), (-0.6, -5.3, 1.5), (-1.0, -8.6, 1.4))])],
           temblores=[(f_red, 6, 0.04)])


def s_final(sc, dur):
    """Túnel de vestuarios: «veintidós años después» (0,15): «2026»; «¿contra quién?» (3,4): Messi gira la cabeza; el
    rival va de rojo; «contra España» (4,3)."""
    gris = (70, 72, 82)
    caja("tunel_suelo", (0, -6.0, 0.01), (3.2, 8.0, 0.02), (60, 60, 66))
    for sx in (-1, 1):
        caja(f"tunel_pared{sx}", (1.6 * sx, -6.0, 1.6), (0.1, 8.0, 3.2), gris)
    caja("tunel_techo", (0, -6.0, 3.2), (3.3, 8.0, 0.1), gris)
    bpy.ops.object.light_add(type="AREA", location=(0, -4.5, 3.0))
    lu = bpy.context.active_object
    lu.data.energy = 400
    lu.data.size = 2.5
    f_q, f_es = F(3.83), F(5.01)
    m = messi("messi_t")
    r = LAMINE("rival_t")
    _alto(r, 1.80)
    # Messi llega andando por el túnel; el rival espera a su lado y no se le ve hasta «España»
    l0, lm, lr = Vector((-0.55, -9.6, 0)), Vector((-0.62, -6.0, 0)), Vector((0.72, -6.1, 0))
    m.correr(1, F(3.3), l0, lm, yaw=math.pi, amp=0.42, pasos_s=1.9)
    m.place(tuple(lm), math.pi, F(3.3) + 3)
    m.reposo(F(3.3) + 3)
    r.place(tuple(lr), mirar_a(lr, (0.6, 0)), 1)
    r.reposo(1)
    m.expresion(1, "picaro")
    r.expresion(1, "picaro")
    m.cabeza(1, 0.0)
    m.cabeza(f_q, 0.0)
    m.cabeza(f_q + 8, 0.8)
    m.expresion(f_q + 6, "sorpresa")
    r.cabeza(1, 0.0)
    r.cabeza(f_es, 0.0)
    r.cabeza(f_es + 8, -0.7)
    r.expresion(f_es + 4, "feliz")
    n = numero("anio", "2026", (0.42, -6.35, 2.52), 0.42, oro_m())
    aparecer(n, F(0.2))
    vida(r, dur, 1556)
    for o in (o for p in [r] for o in bpy.data.objects if o.name.startswith("rival_t")):   # sorpresa: ni él ni su sombra antes de tiempo
        for f, h in ((1, True), (f_q, False)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
    planos(sc, [(28, [(1, (0.35, -4.6, 1.35), (-0.25, -8.6, 1.75)), (F(2.41), (0.3, -3.4, 1.4), (-0.3, -7.2, 1.6))]),
                (30, [(F(2.41) + 1, (-1.25, -3.1, 0.62), (-0.55, -6.6, 1.5)), (f_q - 1, (-1.1, -2.7, 0.7), (-0.55, -6.0, 1.45))]),
                (28, [(f_q, (-0.55, -3.7, 1.6), (-0.5, -6.0, 1.42)), (f_es - 1, (-0.5, -3.9, 1.6), (-0.45, -6.0, 1.42))]),
                (28, [(f_es, (0.75, -3.5, 1.6), (0.62, -6.1, 1.45)), (F(dur), (0.45, -3.0, 1.6), (0.12, -6.05, 1.45))])])


def s_derrota(sc, dur):
    """Messi, triste, pasa junto a la copa (genérica) sin tocarla; «uno a cero» (1,2): «1-0»."""
    copa = copa_mundo("copa_d", (0.45, -6.2, 0.9), 1.0)
    caja("peana", (0.45, -6.2, 0.45), (0.45, 0.45, 0.9), (30, 30, 36))
    m = messi("messi_d")
    p0, p1 = Vector((-1.4, -6.7, 0)), Vector((1.6, -6.9, 0))
    m.correr(1, F(dur), p0, p1, yaw=mirar_a(p0, p1), amp=0.35, pasos_s=1.6)
    m.expresion(1, "triste")
    for f in range(1, F(dur) + 1, 6):
        m.cabeza(f, -0.6 if f > F(0.6) else 0.0, 0.25)
    n = numero("marcador", "1-0", (0.0, -7.6, 2.6), 0.6, _mat("rojo_m", (210, 24, 36), 0.4, 0.2))
    aparecer(n, F(0.99))
    vida(m, dur, 1557)
    estadio(brazos=0.6, botes=[(0.0, 99, 0.2)])
    planos(sc, [(28, [(1, (-1.0, -3.2, 1.5), (-1.2, -6.6, 1.2)), (F(dur), (1.2, -3.4, 1.5), (1.4, -6.8, 1.2))])])   # sigue a Messi


def s_cierre(sc, dur):
    """Messi levanta la copa de 2022 («2022»); a su lado la percha con la camiseta roja; «¿eligió bien?»."""
    percha("percha_c", (0.85, -6.0, 0))
    m = messi("messi_c")
    lm = Vector((-0.3, -6.0, 0))
    m.place(tuple(lm), mirar_a(lm, (0, 0)), 1)
    m.pose(1, shoulders=((-2.9, 0.2), (-2.9, -0.2)), elbows=(-0.3, -0.3))
    m.expresion(1, "grito")
    copa = copa_mundo("copa_c", (-0.3, -6.05, 2.55), 0.8)
    for f in range(1, F(dur) + 2, 6):
        key(copa, f, location=(-0.3, -6.05, 2.55 + 0.04 * math.sin(f / 4)))
    n = numero("anio", "2022", (-0.3, -6.3, 3.25), 0.35, oro_m())
    aparecer(n, F(0.2))
    confeti_desde((0.0, -6.0, 3.5), 2.0, 3.0, 90, 1, F(dur) + 24, 1558)
    vida(m, dur, 1559)
    estadio(brazos=0.6)
    planos(sc, [(26, [(1, (0.2, -2.4, 1.9), (0.2, -6.0, 1.95)), (F(dur), (0.2, -2.7, 1.9), (0.2, -6.0, 1.95))])])


ESCENAS = {"gancho": s_gancho, "partido": s_partido, "gol": s_gol, "final": s_final, "derrota": s_derrota,
           "cierre": s_cierre}

TOMAS = {"gancho": [(0.8, 1.6, "punch", "messi_g")],                       # la manga le tapaba la boca
         "partido": [(2.75, 3.4, "punch", "dirigente")],                  # el calendario, siempre a la vista
         "final": [], "derrota": [(1.2, 9.0, "punch", "messi_d")], "cierre": [(1.0, 9.0, "punch", "messi_c")]}
ROTULOS = {
    "gancho": [("ESPAÑA LO QUISO", "rojo", 0.15, 1.3), ("Y DIJO QUE NO", "amarillo", 1.35, None)],
    "partido": [("2004", "blanco", 0.41, 1.75), ("UN AMISTOSO PARA ÉL", "amarillo", 1.83, None)],
    "gol": [("ARGENTINA 8-0 PARAGUAY", "blanco", 0.65, 2.33), ("¡Y MARCÓ!", "amarillo", 2.39, None)],
    "final": [("22 AÑOS DESPUÉS", "blanco", 0.15, 2.4), ("SU ÚLTIMA FINAL", "amarillo", 2.47, 3.77),
              ("¿CONTRA QUIÉN?", "blanco", 3.83, 4.95), ("¡ESPAÑA!", "rojo", 5.01, None)],
    "derrota": [("GANA ESPAÑA", "rojo", 0.41, None)],
    "cierre": [("¿ELIGIÓ BIEN?", "amarillo", 0.15, 0.84), ("COMENTA", "blanco", 0.89, None)],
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
