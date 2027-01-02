"""«¿Dónde está Cristiano?»: juego de buscar en una grada de 25, en tres niveles.

Escenas: gancho (Cristiano entre futbolistas, con cuenta atrás), aqui (la solución), messi (hinchas; Messi es el árbitro), arbitro (la
solución), haaland (25 rubios: el bueno se come un chuletón; no se da la solución) y cierre (barrido por las filas).

Cada figurante se construye una vez y se repite con instancias de colección: 25 personajes cuestan como 10.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_busca SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_busca --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/182_donde_esta_cristiano.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import random
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(donde=0.15, cristiano=0.49, tienes=1.23, tres=1.57, segundos=1.81),
    "aqui": dict(aqui=0.15, facil=1.15),
    "messi": dict(messi=0.51, disfrazado=1.23),
    "arbitro": dict(arbitro=0.51),
    "haaland": dict(dificil=0.33, fila=1.43, haaland=1.89),
    "cierre": dict(escribe=0.15, numero=0.57, dudas=1.31, otra=2.15),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, mat, pivot, sphere, srgb
    from .escenario import cesped, cielo
    from .famosos import CR7, HAALAND, KANE, LAMINE, MBAPPE, NEYMAR, PEDRI, RAMOS, SALAH, VINI, barba, coleta_larga, gafas, rayas
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_dieta import chuleton
    from .video_iberia import _mat, numero, oro_m
    from .video_leyendas import contador
    from .video_maldicion import temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto

OUT = "/tmp"
TOMAS = {"gancho": [], "messi": [], "haaland": [], "cierre": []}      # es un juego: ningún plano puede dar la respuesta
FILAS, COLS = 5, 5
Y0, DY, DZ = -7.0, 0.78, 0.98            # primera fila; cada fila, más atrás y más alta
PASO = 0.86                              # entre asientos
LEJOS = 60.0                             # los modelos esperan detrás de la cámara


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ grada e instancias
def sitio(fila, col):
    """Punto del suelo del asiento; fila 0 es la de abajo y la columna 0, la de la izquierda de la pantalla."""
    return Vector(((COLS - 1) / 2 * PASO - col * PASO, Y0 - fila * DY, fila * DZ))


def grada(col=(70, 96, 170), numeros=False):
    a, b = _mat("grada_a", col, 0.7, 0.1), _mat("grada_b", tuple(min(255, c + 34) for c in col), 0.7, 0.1)
    for i in range(FILAS + 1):
        z = i * DZ
        cube(f"grada{i}", (0, Y0 - i * DY - 0.05, z - DZ / 2 - 0.01), (4.2, DY / 2 + 0.02, DZ / 2), a if i % 2 else b, bevel=0.02)
        if i:
            cube(f"filo{i}", (0, Y0 - (i - 0.5) * DY - 0.06, z - 0.03), (4.2, 0.03, 0.03), _mat("filo", (250, 226, 90), 0.6, 0.1))
    if numeros:
        for i in range(FILAS):
            q = sitio(i, 0)
            numero(f"fila{i}", str(i + 1), (q.x + 0.63, q.y + 0.45, q.z + 1.8), 0.5, oro_m())


def ambiente():
    cielo(sol_elev=34)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    cesped()


def modelo(p, i, brazos="abajo"):
    """Coloca al personaje fuera de plano, lo anima en bucle y lo mete en su colección."""
    loc = Vector((-12 + 2.5 * i, LEJOS, 0))
    p.place(tuple(loc), math.pi, 1)
    rng = random.Random(i * 7 + 1)
    for f in range(1, 130, 9):
        k = rng.random()
        arriba = brazos == "arriba" and rng.random() < 0.55
        s = (-0.3, 2.35 + 0.3 * k) if arriba else (-0.25 * k, 0.22)
        p.pose(f, shoulders=(s, (s[0], -s[1])), elbows=(-0.25, -0.25), lean=0.04 * k)
        p.cabeza(f, rng.uniform(-0.45, 0.45), rng.uniform(-0.08, 0.12))
    p.expresion(1, rng.choice(("feliz", "picaro", "feliz", "sorpresa")))
    p.expresion(60, "feliz")
    c = bpy.data.collections.new("col_" + p.n)
    for o in [p.root] + list(p.root.children_recursive):
        c.objects.link(o)
    c.instance_offset = loc
    return c


def pon(c, nombre, q, giro=0.0, fase=0, bote=0.06):
    """Una copia de la colección en q, con su propio bote."""
    o = bpy.data.objects.new(nombre, None)
    bpy.context.collection.objects.link(o)
    o.instance_type, o.instance_collection = "COLLECTION", c
    o.empty_display_size = 0.01
    for k, f in enumerate(range(1 - fase % 10, 140, 5)):
        key(o, f, location=Vector(q) + Vector((0, 0, bote * (k % 2))), rotation_euler=(0, 0, giro))
    return o


def llena(cols, especial, semilla, agacha=()):
    """Reparte las colecciones por la grada sin repetir vecino; `especial` = {(fila, col): colección}."""
    rng = random.Random(semilla)
    puesto = {}
    for i in range(FILAS):
        for j in range(COLS):
            c = especial.get((i, j))
            if c is None:
                veto = {puesto.get((i, j - 1)), puesto.get((i - 1, j)), puesto.get((i - 1, j - 1)), puesto.get((i - 1, j + 1))}
                c = rng.choice([k for k in cols if k not in veto] or cols)
            puesto[(i, j)] = c
            o = pon(c, f"as{i}{j}", sitio(i, j) + Vector((rng.uniform(-0.05, 0.05), 0.12, 0)), rng.uniform(-0.18, 0.18), rng.randrange(10))
            if (i, j) in agacha:                          # se quitan de delante cuando llega la cámara
                q = sitio(i, j) + Vector((0, 0.12, 0))
                o.animation_data_clear()
                for f, z in ((1, 0.0), (5, 0.0), (10, -1.25), (200, -1.25)):
                    key(o, f, location=q + Vector((0, 0, z)))


def reloj(f0, f1):
    """Barra de tiempo que se vacía y 3, 2, 1, delante de la primera fila."""
    y, z = Y0 + 1.3, -0.02
    cube("barra_f", (0, y - 0.03, z), (1.45, 0.02, 0.11), _mat("barra_f", (30, 34, 50), 0.6, 0.1), bevel=0.03)
    b = pivot("barra_r", (1.4, y, z))
    o = cube("barra", (0, y, z), (1.4, 0.02, 0.075), mat("barra_m", srgb(255, 210, 40), 0.4, emit=0.5), bevel=0.02)
    bpy.context.view_layer.update()
    o.parent = b
    o.location = (-1.4, 0, 0)
    for f, k in ((1, 1.0), (f0, 1.0), (f1, 0.001)):
        key(b, f, scale=(k, 1, 1))
    contador("cuenta", ["3", "2", "1"], f0, f1 - (f1 - f0) / 3, (0, y, z + 0.5), 0.62)


# ------------------------------------------------------------------ repartos
def _futbolistas(cr=True):
    ps = [_alto(NEYMAR("ney"), 1.75), _alto(LAMINE("lamine"), 1.76), _alto(MBAPPE("mbappe"), 1.76), _alto(VINI("vini"), 1.76), _alto(HAALAND("haaland"), 1.84),
          _alto(KANE("kane"), 1.82), _alto(SALAH("salah"), 1.74), _alto(PEDRI("pedri"), 1.74), _alto(RAMOS("ramos"), 1.80)]
    cols = [modelo(p, i, "arriba" if i % 2 else "abajo") for i, p in enumerate(ps)]
    c = _alto(CR7("cr7"), 1.80)
    return cols, c


SITIO_CR = (3, 3)


def _nivel1(salto=None):
    cols, c = _futbolistas()
    esp = modelo(c, 10)
    if salto:                                             # la solución: Cristiano es de verdad (no copia) y salta
        esp = bpy.data.collections.new("vacia")
        q = sitio(*SITIO_CR) + Vector((0, 0.12, 0))
        c.root.animation_data_clear()
        c.place(tuple(q), math.pi, 1)
        salto(c, q)
    llena(cols, {SITIO_CR: esp}, 5, [(2, 2), (2, 3), (2, 4), (1, 3)] if salto else ())
    grada()


def hincha(i):
    """Hinchas albicelestes, cada uno con su pelo, gorra, gafas o barba."""
    pelo, pc, piel, extra = (("rizos", (40, 26, 18), (226, 180, 146), "barba"), ("raya", (92, 58, 32), (238, 192, 158), "gafas"), ("calvo", (80, 60, 40), (232, 188, 152), "barba"),
                             ("coleta", (120, 72, 36), (244, 204, 172), ""), ("raya", (150, 104, 60), (244, 206, 176), ""), ("pinchos", (44, 30, 22), (214, 166, 128), "gafas"),
                             ("rapado", (60, 42, 28), (222, 174, 138), "gafas"), ("raya", (70, 46, 28), (230, 184, 148), "barba"))[i]
    n = f"hincha{i}"
    p = Personaje(n, kit=(245, 245, 250), num="", pelo=pelo, pelo_col=pc, piel=piel, ojos=(70, 50, 34), pantalon=(60, 90, 160), medias=(245, 245, 250), ribete=(120, 185, 235)).build()
    rayas(p, (245, 245, 250), (120, 185, 235), n=15)
    if extra == "barba":
        barba(p, pc, densa=bool(i % 2))
    elif extra == "gafas":
        gafas(p, (30, 30, 40) if i % 2 else (200, 60, 60), 0.016)
    return _alto(p, 1.66 + 0.03 * i)


def messi_arbitro():
    """Messi con el traje negro de árbitro, silbato al cuello y tarjeta amarilla en la mano."""
    p = Personaje("arbitro", kit=(LENTE, 28, 34), num="", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158), ojos=(80, 55, 30), pantalon=(LENTE, 28, 34), medias=(LENTE, 28, 34),
                  ribete=(250, 220, 60)).build()
    barba(p, (102, 66, 38), densa=True)
    cube("bolsillo", (0.13, -0.27, 1.2), (0.055, 0.02, 0.05), _mat("bols", (250, 220, 60), 0.6, 0.1), p.torso, bevel=0.01)
    sphere("silbato", (0, -0.31, 1.12), (0.05, 0.035, 0.035), _mat("silb", (240, 60, 50), 0.3, 0.6), p.torso, seg=18, rings=12)
    p = _alto(p, 1.70)
    t = cube("tarjeta", (0, 0, 0), (0.075, 0.008, 0.11), _mat("tarj", (255, 220, 30), 0.4, 0.3), bevel=0.01)
    t.parent = p.el["R"]
    t.location = (0.03, -0.06, -0.45)
    t.rotation_euler = (0, 0, 0)
    return p, t


Q_ARB = Vector((-1.12, Y0 + 1.45, 0))


def _nivel2():
    ps = [hincha(i) for i in range(8)]
    llena([modelo(p, i, "arriba" if i % 3 else "abajo") for i, p in enumerate(ps)], {}, 12)
    grada((96, 150, 214))
    a, t = messi_arbitro()
    a.place(tuple(Q_ARB), math.pi + 0.15, 1)
    return a, t


def rubio(i):
    """Rubios con coleta vestidos igual: imitadores, cada uno con su tono, su barba o sus gafas."""
    rub, piel, extra = (((236, 202, 125), (252, 214, 190), "gafas"), ((226, 184, 96), (240, 196, 164), "barba"), ((246, 222, 150), (232, 184, 148), ""), ((214, 168, 84), (250, 212, 186), "bigote"),
                        ((240, 208, 120), (206, 150, 112), ""), ((250, 230, 170), (244, 204, 174), "gafas"))[i]
    n = f"rubio{i}"
    p = Personaje(n, kit=(110, 190, 240), num="9", pelo="rapado", pelo_col=rub, piel=piel, ojos=((90, 60, 40), (60, 90, 60), (80, 56, 36), (70, 50, 40), (50, 34, 24), (90, 110, 90))[i],
                  pantalon=(245, 245, 250), medias=(110, 190, 240), ribete=(20, 34, 90)).build()
    coleta_larga(p, rub)
    if extra == "gafas":
        gafas(p, (200, 60, 60) if i else (30, 30, 40), 0.016)
    elif extra in ("barba", "bigote"):
        barba(p, tuple(int(c * 0.8) for c in rub), densa=extra == "barba")
    return _alto(p, 1.72 + 0.02 * i)


SITIO_HA = (2, 1)                        # fila 3


def _nivel3():
    cols = [modelo(rubio(i), i, "arriba" if i % 2 else "abajo") for i in range(6)]
    h = HAALAND("haaland")
    h.m_shirt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(110, 190, 240)[:3], 1)
    h.m_socks.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(110, 190, 240)[:3], 1)
    _alto(h, 1.84)
    q = sitio(*SITIO_HA) + Vector((0, 0.12, 0))
    h.place(tuple(q), math.pi, 1)
    g = chuleton("chuleton")
    g.parent = h.el["R"]
    g.location = (0.03, -0.05, -0.36)
    g.scale = (0.85,) * 3
    for i, f in enumerate(range(1, 140, 6)):              # come sin parar
        h.pose(f, shoulders=((-0.1, 0.2), (-0.95 - 0.35 * (i % 2), 0.12)), elbows=(-0.3, -1.15 - 0.35 * (i % 2)))
        h.cabeza(f, 0.12, 0.12 if i % 2 else 0.0)
        h.expresion(f, "grito" if i % 2 == 0 else "feliz")
    llena(cols, {SITIO_HA: bpy.data.collections.new("vacia")}, 21)
    grada((58, 74, 130), numeros=True)


CENTRO = Vector((0, Y0 - 1.0, 2.62))
LENTE = 50                               # teleobjetivo: las filas de atrás se ven casi tan grandes como las de delante


def _general(f0, f1, x=0.0, dz=0.0):
    """Claves de cámara con toda la grada en cuadro y un acercamiento lento."""
    c = CENTRO + Vector((x, 0, dz))
    return [(f0, tuple(c + Vector((0, 11.6, 0.5))), tuple(c)), (f1, tuple(c + Vector((0, 11.1, 0.45))), tuple(c))]


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """La grada llena y una cuenta atrás. Cristiano está en la cuarta fila."""
    t = T["gancho"]
    _nivel1()
    reloj(F(t["tienes"]), F(dur) - 2)
    ambiente()
    _planos(sc, [(LENTE, _general(1, F(dur)))])


def s_aqui(sc, dur):
    """La cámara vuela hasta Cristiano, que da un salto y abre los brazos."""
    n = F(dur)

    def salto(c, q):
        for f, z in ((1, 0), (9, 0), (14, 0.42), (19, 0.0), (n + 2, 0.0)):
            c.place((q.x, q.y + (0.0 if f < 9 else 0.12), q.z + z), math.pi, f)
        c.pose(1, shoulders=((-0.1, 0.2), (-0.1, -0.2)), elbows=(-0.25, -0.25))
        c.pose(9, hips=(-0.4, -0.4), knees=(0.7, 0.7), shoulders=((0.4, 0.4), (0.4, -0.4)), elbows=(-0.5, -0.5), lean=0.2, pelvis_z=-0.08)
        c.pose(14, hips=(0.1, -0.5), knees=(0.3, 0.8), shoulders=((-0.4, 2.4), (-0.4, -2.4)), elbows=(-0.2, -0.2))
        c.pose(19, hips=(0, 0), knees=(0.1, 0.1), shoulders=((0.35, 0.75), (0.35, -0.75)), elbows=(-0.1, -0.1), lean=-0.05)
        c.pose(n + 2, hips=(0, 0), knees=(0.1, 0.1), shoulders=((0.35, 0.8), (0.35, -0.8)), elbows=(-0.1, -0.1), lean=-0.05)
        c.cabeza(1, 0.2, 0.0)
        c.cabeza(9, 0.0, 0.0)
        c.expresion(1, "picaro")
        c.expresion(12, "grito")
        c.expresion(n - 4, "feliz")
    _nivel1(salto)
    ambiente()
    q = sitio(*SITIO_CR) + Vector((0, 0, 1.3))
    g = _general(1, 2)[1]
    cm = _planos(sc, [(LENTE, [(1, g[1], g[2]), (8, tuple(q + Vector((0.1, 4.6, 0.15))), tuple(q)), (n, tuple(q + Vector((0, 4.2, 0.1))), tuple(q))])])
    temblor(cm, 19, 6, 0.03, 121)


def s_messi(sc, dur):
    """Hinchas con la camiseta de Messi por todas partes; el árbitro, delante, silba y mira a otro lado."""
    t = T["messi"]
    a, tj = _nivel2()
    tj.hide_render = True
    n = F(dur)
    a.pose(1, shoulders=((0.35, 0.3), (0.35, -0.3)), elbows=(-0.5, -0.5))
    a.expresion(1, "picaro")
    for i, f in enumerate(range(1, n + 8, 14)):           # disimula: mira a un lado y a otro
        a.cabeza(f, 0.55 if i % 2 else -0.3, -0.12)
        a.cabeza(f + 9, 0.55 if i % 2 else -0.3, -0.12)
    reloj(F(t["disfrazado"]) - 4, n - 2)
    ambiente()
    _planos(sc, [(LENTE, _general(1, n))])


def s_arbitro(sc, dur):
    """La cámara baja al árbitro: es Messi. Saca la tarjeta amarilla."""
    a, tj = _nivel2()
    n = F(dur)
    a.place(tuple(Q_ARB), math.pi, 6)
    a.cabeza(1, -0.3, -0.12)
    a.cabeza(7, 0.0, 0.0)
    a.pose(1, shoulders=((0.35, 0.3), (0.35, -0.3)), elbows=(-0.5, -0.5))
    a.pose(8, shoulders=((0.2, 0.6), (-0.5, -0.4)), elbows=(-1.3, -1.2))
    a.pose(12, shoulders=((0.2, 0.7), (-0.4, -2.45)), elbows=(-1.5, -0.1))
    a.pose(n + 2, shoulders=((0.2, 0.7), (-0.4, -2.35)), elbows=(-1.5, -0.1))
    a.expresion(1, "picaro")
    a.expresion(11, "feliz")
    ambiente()
    q = Q_ARB + Vector((0, 0, 1.5))
    g = _general(1, 2)[1]
    cm = _planos(sc, [(LENTE, [(1, g[1], g[2]), (8, tuple(q + Vector((0.25, 5.4, 0.05))), tuple(q + Vector((0.05, 0, 0)))), (n, tuple(q + Vector((0.2, 4.9, 0.0))), tuple(q + Vector((0.02, 0, 0.02))))])])
    temblor(cm, 12, 5, 0.025, 122)


def s_haaland(sc, dur):
    """Todos rubios, todos con la misma camiseta. Solo uno está comiendo."""
    t = T["haaland"]
    _nivel3()
    reloj(F(t["haaland"]), F(dur) - 2)
    ambiente()
    _planos(sc, [(LENTE, _general(1, F(dur), 0.12))])


def s_cierre(sc, dur):
    """Barrido lento por las filas, de abajo arriba, sin pararse en ninguna."""
    n = F(dur)
    _nivel3()
    ambiente()
    c = CENTRO + Vector((0.12, 0, 0))
    a, b = c + Vector((0, 0, -1.0)), c + Vector((0, 0, 0.75))
    _planos(sc, [(LENTE, [(1, tuple(a + Vector((0, 8.4, 0.4))), tuple(a)), (n - 12, tuple(b + Vector((0, 8.2, 0.4))), tuple(b)), (n, tuple(c + Vector((0, 11.6, 0.5))), tuple(c))])])


ESCENAS = {"gancho": s_gancho, "aqui": s_aqui, "messi": s_messi, "arbitro": s_arbitro, "haaland": s_haaland, "cierre": s_cierre}
ROTULOS = {
    "gancho": [],
    "aqui": [("¡AQUÍ!", "amarillo", T["aqui"]["aqui"] + 0.2, None)],
    "messi": [],
    "arbitro": [("¡EL ÁRBITRO!", "amarillo", T["arbitro"]["arbitro"], None)],
    "haaland": [],
    "cierre": [("¿QUÉ FILA?", "amarillo", T["cierre"]["escribe"], None)],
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
