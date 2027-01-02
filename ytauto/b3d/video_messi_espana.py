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

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(espana=0.15, y=1.35, dijo=1.63),
    "partido": dict(dosmil=0.41, amistoso=1.83, escapara=2.77),
    "gol": dict(ocho=0.65, paraguay=1.30, messi=2.00, marco=2.39),
    "final": dict(anios=0.15, ultima=2.47, quien=3.83, espana=5.01),
    "derrota": dict(gana=0.41, uno=0.99),
    "cierre": dict(eligio=0.15, comenta=0.89),
}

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
    f_no = F(T["gancho"]["dijo"])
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


def _dirigente(n, traje, ribete, pelo, alto):
    return _alto(Personaje(n, kit=traje, num="", pelo="raya", pelo_col=pelo, piel=(226, 182, 146), ojos=(50, 40, 30),
                           pantalon=traje, medias=(20, 20, 24), ribete=ribete).build(), alto)


def _cazamariposas(n):
    """Red de cazar mariposas: el palo sale de la raíz hacia delante y hacia arriba."""
    r = pivote(n, (0, 0, 0))
    madera, tela = _mat("palo_caza", (150, 96, 48), 0.6, 0.1), _mat("tela_caza", (244, 246, 252), 0.8, 0.0)
    a = 1.18                                                        # casi de pie, para que el saco se vea
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.9, location=(0.17, 0, 0.42), rotation=(0, math.pi / 2 - a, 0), vertices=14)
    palo = bpy.context.active_object
    bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.022, location=(0.44, 0, 1.08), rotation=(0, 0.55, 0))
    aro = bpy.context.active_object
    bpy.ops.mesh.primitive_cone_add(radius1=0.265, radius2=0.05, depth=0.5, location=(0.57, 0, 1.29), rotation=(0, 0.55, 0), vertices=24, end_fill_type="NOTHING")
    saco = bpy.context.active_object
    saco.modifiers.new("trama", "WIREFRAME").thickness = 0.018
    for o, m, k in ((palo, madera, "palo"), (aro, madera, "aro"), (saco, tela, "saco")):
        o.name = f"{n}_{k}"
        o.data.materials.append(m)
        o.parent = r
    return r


def s_partido(sc, dur):
    """«En 2004»: el dirigente argentino enseña el calendario y por detrás, de puntillas, uno de rojo va a cazar a Messi con una red;
    «amistoso»: tira y afloja con el niño en medio; «escapara»: el de rojo se cae de culo y Messi se queda."""
    t = T["partido"]
    fc, fe, n = F(t["amistoso"]) - 1, F(t["escapara"]) - 2, F(dur)
    d = _dirigente("dirigente", (36, 38, 48), CELESTE, (140, 140, 140), 1.78)
    e = _dirigente("de_rojo", (176, 22, 34), (250, 196, 0), (44, 32, 26), 1.74)
    m = messi("messi_p", alto=1.40)
    # 1. el calendario, el niño dando toques y el de rojo de puntillas
    ld = Vector((0.12, -5.95, 0))
    d.place(tuple(ld), mirar_a(ld, (0, 0)), 1)
    d.reposo(1)
    d.pose(F(0.2), shoulders=((-1.1, 0.25), (-1.1, -0.25)), elbows=(-0.4, -0.4))
    d.expresion(1, "picaro")
    fv = fc - 12                                                    # se huele algo y mira de reojo
    d.cabeza(fv, 0.0, 0.0)
    d.cabeza(fv + 5, 0.75, 0.0)
    d.expresion(fv + 4, "sorpresa")
    cal = pivote("cal", (0.12, -5.4, 1.15))
    caja("calendario", (0.12, -5.4, 1.15), (0.6, 0.03, 0.7), (250, 250, 250), cal)
    caja("calendario_top", (0.12, -5.375, 1.45), (0.6, 0.02, 0.12), (200, 30, 40), cal)
    a = numero("anio", "2004", (0.12, -5.37, 0.98), 0.26, _mat("tinta", (30, 30, 40), 0.6, 0.0))
    for o in (cal, a):
        q = o.location.copy()
        key(o, fc - 1, location=q)
        key(o, fc, location=q - Vector((0, 0, 12)))
    y1, xm = -7.35, 0.90
    m.place((xm, y1, 0), math.pi * 0.9, 1)
    m.expresion(1, "feliz")
    for i, f in enumerate(range(1, fc, 9)):                          # toques con el pie
        m.pose(f, hips=(0.0, -0.85), knees=(0.05, 0.7), shoulders=((0.1, 0.7), (0.1, -0.7)), elbows=(-0.4, -0.4))
        if f + 4 < fc:
            m.pose(f + 4, hips=(0.0, 0.0), knees=(0.05, 0.05), shoulders=((0.1, 0.5), (0.1, -0.5)), elbows=(-0.4, -0.4))
    b = vmn.balon((0, 0, 0), 0.13) if hasattr(vmn, "balon") else None
    if b is None:
        from .escenario import balon
        b = balon((0, 0, 0), 0.13)
    b.name = "balon_t"
    for f in range(1, fc):
        u = ((f - 1) % 9) / 9
        key(b, f, location=Vector((xm - 0.16, y1 + 0.42, 0.55 + 2.6 * u * (1 - u))), rotation_euler=(-0.35 * f, 0, 0))
    key(b, fc, location=Vector((2.0, -8.2, 0.13)))
    x0, x1 = -1.75, -0.62
    yaw_e = mirar_a((x0, y1), (5, y1))
    red = _cazamariposas("caza")
    for i, f in enumerate(range(1, fc, 5)):                          # de puntillas, rodilla arriba
        x = x0 + (x1 - x0) * (f - 1) / max(1, fc - 2)
        s = i % 2
        e.place((x, y1, 0.05 * s), yaw_e, f)
        e.pose(f, hips=(-0.9, 0.15) if s else (0.15, -0.9), knees=(1.1, 0.15) if s else (0.15, 1.1), shoulders=((-1.75, 0.15), (-1.75, -0.15)), elbows=(-0.35, -0.35), lean=0.12)
        key(red, f, location=Vector((x + 0.50, y1, 1.36 + 0.05 * s)), rotation_euler=(0, 0.05 - 0.1 * s, 0))
    key(red, fc, location=Vector((-1.35, -7.3, 0.05)), rotation_euler=(0, 1.0, 0.6))
    e.expresion(1, "picaro")
    # 2. tira y afloja
    y2, xs, inc = -6.3, 1.03, 0.50                                    # inc: giro de la cuerda respecto a la pantalla
    ux, uy = math.cos(inc), math.sin(inc)
    yd, yr = mirar_a((ux, uy), (0, 0)), mirar_a((-ux, -uy), (0, 0))
    tira = dict(shoulders=((-1.42, 0.12), (-1.42, -0.12)), elbows=(-0.12, -0.12))
    for f in range(fc, fe + 1, 3):
        o = math.sin((f - fc) * 0.62)
        dx = 0.20 * o
        d.place(((xs + dx) * ux, y2 + (xs + dx) * uy, 0), yd, f)
        e.place(((-xs + dx) * ux, y2 + (-xs + dx) * uy, 0), yr, f)
        d.pose(f, hips=(-0.55, 0.35), knees=(0.25 + 0.25 * o, 0.25), lean=-0.16 - 0.14 * o, **tira)
        e.pose(f, hips=(0.35, -0.55), knees=(0.25, 0.25 - 0.25 * o), lean=-0.16 + 0.14 * o, **tira)
        key(m.root, f, location=Vector((dx * ux, y2 + dx * uy, 0.05 * abs(o))), rotation_euler=(0, -0.16 * o, math.pi + inc))
        m.pose(f, hips=(0.25 * o, -0.25 * o), knees=(0.2, 0.2), shoulders=((0.0, 1.42), (0.0, -1.42)), elbows=(-0.02, -0.02))
        m.cabeza(f, 0.35 * o, -0.05, roll=-0.15 * o)
    d.cabeza(fc, 0.0, 0.0)
    for p in (d, e):
        p.expresion(fc, "enfadado")
    m.expresion(fc, "sorpresa")
    m.expresion((fc + fe) // 2, "grito")
    # el de rojo se suelta y se cae de culo; Messi se queda
    e.expresion(fe + 1, "sorpresa")
    for df, x, z in ((4, -1.25, 0.22), (9, -1.5, -0.44), (12, -1.5, -0.38), (15, -1.5, -0.44)):
        e.place((x * ux, y2 + x * uy, z), yr + 0.35, fe + df)
    e.pose(fe + 4, hips=(-0.9, -0.9), knees=(0.4, 0.4), shoulders=((-0.6, 1.1), (-0.6, -1.1)), elbows=(-0.3, -0.3), lean=-0.25)
    e.pose(fe + 9, hips=(-1.5, -1.35), knees=(0.15, 0.3), shoulders=((0.55, 0.5), (0.55, -0.5)), elbows=(-0.1, -0.1), lean=-0.12)
    d.place(((xs + 0.08) * ux, y2 + (xs + 0.08) * uy, 0), yd, fe + 3)
    d.place(((xs + 0.02) * ux, y2 + (xs + 0.02) * uy, 0), math.pi + 0.12, fe + 10)
    d.pose(fe + 10, hips=(0, 0), knees=(0, 0), shoulders=((0.1, 0.25), (-0.35, -0.75)), elbows=(-0.2, -0.75), lean=0.0)
    d.expresion(fe + 7, "feliz")
    d.pose(n + 3, hips=(0, 0), knees=(0, 0), shoulders=((0.1, 0.25), (-0.35, -0.75)), elbows=(-0.2, -0.75), lean=0.0)
    key(m.root, fe + 6, location=Vector((0.22, y2 + 0.08, 0.16)), rotation_euler=(0, 0.1, math.pi + 0.2))
    key(m.root, fe + 10, location=Vector((0.26, y2 + 0.10, 0)), rotation_euler=(0, 0, math.pi))
    m.pose(fe + 10, hips=(0, 0), knees=(0, 0), shoulders=((-0.2, 2.3), (0.1, -0.5)), elbows=(-0.2, -0.4))
    m.cabeza(fe + 10, 0.0, -0.05)
    m.expresion(fe + 6, "feliz")
    nb = numero("vs", "ARG - PAR", (0.0, -8.4, 3.55), 0.62, oro_m())
    aparecer(nb, F(t["amistoso"]))
    estadio(brazos=0.4, botes=[(t["escapara"], 99, 0.25)])
    planos(sc, [(30, [(1, (0.05, -2.9, 1.6), (0.05, -6.2, 1.3)), (fc - 1, (0.0, -3.2, 1.6), (0.0, -6.4, 1.3))]),
                (27, [(fc, (0.25, -1.9, 1.35), (0.0, y2, 1.30)), (n, (-0.1, -2.1, 1.3), (-0.05, y2, 1.28))])])


def s_gol(sc, dur):
    """Messi joven conduce, deja atrás al portero y marca («marcó», 2,4); «8-0» sobre la portería."""
    from .video_chilena import portero, BASE_P, YAW
    from .escenario import GY
    m = messi("messi_j", alto=1.55)
    t = T["gol"]
    f_reg, f_tiro, f_red = F(t["paraguay"]), F(t["marco"] - 0.39), F(t["marco"])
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
    estadio(brazos=0.4, botes=[(t["marco"], 99, 0.2)])
    planos(sc, [(28, [(1, (2.2, 0.2, 1.6), (0.0, -4.5, 0.9)), (f_reg - 1, (1.6, -2.4, 1.6), (-0.4, -6.4, 0.9))]),
                (30, [(f_reg, (1.6, -4.6, 1.5), (-0.8, -8.8, 0.9)), (f_red + 6, (1.2, -5.2, 1.6), (-0.8, -9.4, 1.2))]),
                (26, [(f_red + 7, (-0.6, -5.0, 1.5), (-1.0, -8.6, 1.4)), (F(dur), (-0.6, -5.3, 1.5), (-1.0, -8.6, 1.4))])],
           temblores=[(f_red, 6, 0.04)])


def en_cuadro(C, M, lente, x, y, alto):
    """Punto que una cámara en C mirando a M ve en (x, y) del cuadro, a la distancia en que un metro ocupa «alto» del encuadre."""
    from .direccion import ALTO, ANCHO, SENSOR, _ejes
    f, r, u = _ejes(C, M)
    return Vector(C) + f * (lente / SENSOR / alto) + r * ((x - 0.5) * ANCHO / ALTO / alto) + u * ((0.5 - y) / alto)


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
    t = T["final"]
    f_q, f_es, f_u, f_ll = F(t["quien"]), F(t["espana"]), F(t["ultima"] - 0.06), F(t["quien"] - 0.5)
    m = messi("messi_t")
    r = LAMINE("rival_t")
    _alto(r, 1.80)
    # Messi llega andando por el túnel; el rival espera a su lado y no se le ve hasta «España»
    l0, lm, lr = Vector((-0.55, -9.6, 0)), Vector((-0.62, -6.0, 0)), Vector((0.72, -6.1, 0))
    m.correr(1, f_ll, l0, lm, yaw=math.pi, amp=0.42, pasos_s=1.9)
    m.place(tuple(lm), math.pi, f_ll + 3)
    m.reposo(f_ll + 3)
    r.place(tuple(lr), mirar_a(lr, (0.6, 0)), 1)
    r.reposo(1)
    m.expresion(1, "picaro")
    r.expresion(1, "picaro")
    m.cabeza(1, 0.0)
    m.cabeza(f_q, 0.0)
    m.cabeza(f_q + 8, -0.85)                                       # el rival está a su izquierda (+x)
    m.expresion(f_q + 6, "sorpresa")
    r.cabeza(1, 0.0)
    r.cabeza(f_es, 0.0)
    r.cabeza(f_es + 8, 0.6)
    r.expresion(f_es + 4, "feliz")
    n = numero("anio", "2026", (0.42, -6.35, 2.52), 0.42, oro_m())
    aparecer(n, F(0.2))
    for f, q in ((1, en_cuadro((0.35, -4.6, 1.35), (-0.25, -8.6, 1.75), 28, 0.31, 0.275, 0.26)),      # debajo del subtítulo, no detrás
                 (f_u, en_cuadro((0.3, -3.4, 1.4), (-0.3, -7.2, 1.6), 28, 0.33, 0.275, 0.26)),
                 (f_u + 1, (0.42, -6.35, 2.52)), (f_q - 1, (0.42, -6.35, 2.52)), (f_q, (0.42, -6.35, -9.0)), (f_es - 1, (0.42, -6.35, -9.0)),
                 (f_es, (0.42, -6.35, 2.52))):
        key(n, f, location=Vector(q))
    vida(r, dur, 1556)
    for o in (o for p in [r] for o in bpy.data.objects if o.name.startswith("rival_t")):   # sorpresa: ni él ni su sombra antes de tiempo
        for f, h in ((1, True), (f_q, False)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
    planos(sc, [(28, [(1, (0.35, -4.6, 1.35), (-0.25, -8.6, 1.75)), (f_u, (0.3, -3.4, 1.4), (-0.3, -7.2, 1.6))]),
                (30, [(f_u + 1, (-1.25, -3.1, 0.62), (-0.55, -6.6, 1.5)), (f_q - 1, (-1.1, -2.7, 0.7), (-0.55, -6.0, 1.45))]),
                (28, [(f_q, (-0.55, -3.7, 1.6), (-0.5, -6.0, 1.42)), (f_es - 1, (-0.5, -3.9, 1.6), (-0.45, -6.0, 1.42))]),
                (28, [(f_es, (0.75, -3.5, 1.6), (0.62, -6.1, 1.45)), (F(dur), (0.45, -3.0, 1.6), (0.12, -6.05, 1.45))])])


def s_derrota(sc, dur):
    """Messi, triste, pasa junto a la copa (genérica) sin tocarla, bajo un confeti rojo y amarillo que no es para él."""
    copa = copa_mundo("copa_d", (0.45, -6.2, 0.9), 1.0)
    caja("peana", (0.45, -6.2, 0.45), (0.45, 0.45, 0.9), (30, 30, 36))
    m = messi("messi_d")
    p0, p1 = Vector((-1.4, -6.7, 0)), Vector((1.6, -6.9, 0))
    m.correr(1, F(dur), p0, p1, yaw=mirar_a(p0, p1), amp=0.35, pasos_s=1.6)
    m.expresion(1, "triste")
    for f in range(1, F(dur) + 1):                                  # en cada fotograma: correr() ya pone claves en el cuello
        u = max(0.0, min(1.0, (f - F(0.3)) / 7))
        m.cabeza(f, 0.35 + 0.45 * u * u * (3 - 2 * u), 0.22)          # hacia la copa, que queda del lado de la cámara
    confeti_desde((0.2, -6.4, 0.2), 2.6, 4.2, 150, 1, F(dur) + 24, 1556, [(214, 22, 36), (252, 202, 24), (214, 22, 36)])     # la fiesta es de otro
    vida(m, dur, 1557)
    estadio(brazos=0.6, botes=[(0.0, 99, 0.2)])
    planos(sc, [(28, [(1, (-1.0, -3.2, 1.5), (-1.2, -6.6, 1.2)), (F(dur), (1.2, -3.4, 1.5), (1.4, -6.8, 1.2))])])   # sigue a Messi


def s_cierre(sc, dur):
    """Messi levanta la copa de 2022 con una mano y con la otra aparta la percha de la camiseta roja; «¿eligió bien?»."""
    raiz, cam = percha("percha_c", (0.88, -6.0, 0))
    m = messi("messi_c")
    lm, n = Vector((-0.22, -6.0, 0)), F(dur)
    m.place(tuple(lm), mirar_a(lm, (0, 0)), 1)
    m.expresion(1, "grito")
    copa = copa_mundo("copa_c", (0, 0, 0), 0.95)
    for i, f in enumerate(range(1, n + 8, 6)):                       # la sube y la baja, celebrándolo
        u = i % 2
        m.pose(f, shoulders=((-0.25, 1.05), (-0.1, -2.6 if u else -2.35)), elbows=(-0.35, -0.05))
        key(copa, f, location=lm + Vector((-0.58 if u else -0.68, 0.08, 1.74 if u else 1.62)), rotation_euler=(0, -0.06 if u else -0.16, 0))
        m.cabeza(f, 0.0, -0.1 if u else 0.0)
    fe = F(T["cierre"]["comenta"] + 0.06)                          # el empujoncito a la percha
    for f, x in ((fe - 4, 0.95), (fe, 1.5), (fe + 5, 1.15)):
        m.pose(f, shoulders=((-0.25, x), (-0.1, -2.5)), elbows=(-0.75 if f < fe else -0.05, -0.05))
    for f, a in ((1, 0.0), (fe, 0.0), (fe + 4, 0.30), (fe + 9, -0.12), (fe + 14, 0.08), (fe + 19, -0.03), (fe + 24, 0.0)):
        key(raiz, f, rotation_euler=(0, a, 0))
    for f, a in ((1, 0.0), (fe + 1, 0.0), (fe + 6, 0.5), (fe + 12, -0.35), (fe + 18, 0.2), (fe + 24, 0.0)):
        key(cam, f, rotation_euler=(0, 0, a))
    nb = numero("anio", "2022", (0.42, -6.7, 3.22), 0.56, _mat("blanco_n", (252, 252, 255), 0.35, 0.0))
    aparecer(nb, F(0.2))
    confeti_desde((0.0, -6.0, 3.5), 2.0, 3.0, 90, 1, n + 24, 1558)
    vida(m, dur, 1559)
    estadio(brazos=0.6)
    planos(sc, [(26, [(1, (0.2, -2.4, 1.9), (0.2, -6.0, 1.95)), (n, (0.2, -2.7, 1.9), (0.2, -6.0, 1.95))])])


ESCENAS = {"gancho": s_gancho, "partido": s_partido, "gol": s_gol, "final": s_final, "derrota": s_derrota,
           "cierre": s_cierre}

TOMAS = {"gancho": [(T["gancho"]["y"] - 0.55, T["gancho"]["y"] + 0.25, "punch", "messi_g")],                       # la manga le tapaba la boca
         "partido": [(T["partido"]["amistoso"] + 0.42, T["partido"]["escapara"] - 0.14, "corto", "messi_p")],     # la cara de Messi, de un lado a otro
         "final": [], "derrota": [(T["derrota"]["uno"] + 0.21, 9.0, "punch", "messi_d")], "cierre": [(T["cierre"]["comenta"] + 0.11, 9.0, "bajo", "messi_c")]}


def _rot(esc, *tramos):
    """[(texto, color, palabra)] -> cada rótulo dura hasta que entra el siguiente."""
    t = T[esc]
    ini = [t[k] for _, _, k in tramos]
    return [(tx, col, a, (ini[i + 1] - 0.06) if i + 1 < len(ini) else None) for i, ((tx, col, _), a) in enumerate(zip(tramos, ini))]


ROTULOS = {
    "gancho": _rot("gancho", ("ESPAÑA LO QUISO", "rojo", "espana"), ("Y DIJO QUE NO", "amarillo", "y")),
    "partido": _rot("partido", ("2004", "blanco", "dosmil"), ("UN AMISTOSO PARA ÉL", "amarillo", "amistoso")),
    "gol": _rot("gol", ("ARGENTINA 8-0 PARAGUAY", "blanco", "ocho"), ("¡Y MARCÓ!", "amarillo", "marco")),
    "final": _rot("final", ("22 AÑOS DESPUÉS", "blanco", "anios"), ("SU ÚLTIMA FINAL", "amarillo", "ultima"), ("¿CONTRA QUIÉN?", "blanco", "quien"),
                  ("¡ESPAÑA!", "rojo", "espana")),
    "derrota": _rot("derrota", ("GANA ESPAÑA", "rojo", "gana"), ("1-0", "amarillo", "uno")),
    "cierre": _rot("cierre", ("¿ELIGIÓ BIEN?", "amarillo", "eligio"), ("COMENTA", "blanco", "comenta")),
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
