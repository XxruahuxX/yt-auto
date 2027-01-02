"""«Neymar agita el refresco de Cristiano»: la broma se vuelve contra ellos.

Escenas: gancho (la agita), esconden (detrás del cesto), nobebe (Cristiano saca su agua), regala (se la da a ellos), boom (salen volando) y
cierre (espuma y otra botella; enlaza con el gancho).

Dato: Cristiano no bebe refrescos (Falstaff, 2024; beIN Sports, abr-2026). La broma es ficción.

Caricaturas (parodia); sin escudos, logos ni marcas.

Uso: python -m ytauto.b3d.video_refresco SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_refresco --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/190_refresco_cristiano.yaml. Los tiempos de cada palabra están en T."""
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
    "gancho": dict(neymar=0.15, agita=0.61, refresco=1.21, cristiano=1.73),
    "esconden": dict(esconde=0.25, mbappe=0.67, esperan=1.45),
    "nobebe": dict(cristiano=0.35, no=0.79, bebe=0.93, refrescos=1.11),
    "regala": dict(regala=0.73, ellos=1.02),
    "boom": dict(pasa=0.23, esto=0.41),
    "cierre": dict(mandaselo=0.15, bromista=0.73, grupo=1.25, porque=1.77),
}

if bpy is not None:
    from . import video_goles as vg
    from .core import cube, key, mat, pivot, sphere, srgb
    from .famosos import CR7, MBAPPE
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_barca import visible
    from .video_broma import en_mano, neymar, vestuario as _vestuario
    from .video_iberia import _mat, de_pie, placa
    from .video_maldicion import _torno, temblor
    from .video_penalti import FPS, F
    from .video_temblor import _alto, _cilindro

OUT = "/tmp"
TOMAS = {"esconden": [(1.0, 1.5, "corto", "ney"), (1.5, 9.0, "corto", "mbappe")],   # asoma uno y luego el otro
         "regala": [(0.68, 9.0, "corto", "cr7")]}
Y = -5.9
YC = -7.0                                # cesto de la ropa
XB = 0.62


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ atrezo
def vestuario():
    """El de la broma a Neymar, con la luz más baja (las paredes se quemaban)."""
    _vestuario()
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.data.energy *= 0.5
    from . import fx
    if fx.activos():
        fx.algodon("espuma", (255, 250, 255), (214, 204, 232), 0.22, 0.34, 7.0)


def botella(nombre="botella", s=1.0):
    """Refresco morado sin marca. La raíz está en la base; mide 0,46 m. Devuelve (raíz, cuerpo que se hincha)."""
    g = pivot(nombre, (0, 0, 0))
    c = pivot(nombre + "_cuerpo", (0, 0, 0), g)
    li, et, ta = mat("refresco", srgb(120, 40, 160), 0.08, coat=1.0), _mat("etiqueta", (255, 206, 60), 0.5, 0.3), _mat("tapon", (240, 60, 70), 0.4, 0.4)
    _torno(nombre + "_v", [(0.0, 0.0), (0.085, 0.0), (0.1, 0.02), (0.1, 0.1), (0.092, 0.14), (0.1, 0.2), (0.1, 0.27), (0.07, 0.34), (0.036, 0.39), (0.034, 0.425), (0.0, 0.425)], li, 40, parent=c)
    _torno(nombre + "_e", [(0.1, 0.115), (0.104, 0.12), (0.107, 0.17), (0.107, 0.225), (0.104, 0.255), (0.1, 0.26)], et, 40, parent=c)
    _cilindro(nombre + "_t", (0, 0, 0.42), (0, 0, 0.46), 0.042, ta, g, verts=28)
    m = _mat("espuma", (255, 246, 252), 0.8, 0.1)
    rng = random.Random(2)
    for i in range(14):                                             # burbujas pegadas al cristal
        a = rng.uniform(0, 6.28)
        z = rng.uniform(0.04, 0.32)
        r = 0.098 if z < 0.27 else 0.075
        o = sphere(f"{nombre}_b{i}", (0, 0, 0), (0.011,) * 3, m, None, seg=10, rings=8)
        o.parent, o.location = c, (r * math.cos(a), r * math.sin(a), z)
    g.scale = (s,) * 3
    return g, c


def hincha(c, claves):
    for f, e in claves:
        key(c, f, scale=(e, e, 1 + 0.12 * (e - 1)))


def vaso(nombre="vaso"):
    """Vaso de agua; la raíz, a media altura; hacia arriba es −y (para la mano con el antebrazo hacia delante)."""
    g = pivot(nombre, (0, 0, 0))
    v = mat("vaso_v", srgb(216, 236, 250), 0.05, coat=1.0)
    v.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.35
    _cilindro(nombre + "_v", (0, 0.13, 0), (0, -0.17, 0), 0.085, v, g, verts=32)
    _cilindro(nombre + "_l", (0, 0.12, 0), (0, -0.11, 0), 0.077, _mat("agua_v", (120, 200, 250), 0.08, 0.9), g, verts=32)
    return g


def cesto():
    """Cesto de la ropa con toallas, delante de donde se esconden."""
    m, b = _mat("cesto", (236, 190, 116), 0.75, 0.0), _mat("cesto_b", (206, 150, 84), 0.75, 0.0)
    cube("cesto_c", (XB, YC, 0.42), (0.78, 0.36, 0.42), m, bevel=0.05)
    for i in range(5):
        cube(f"cesto_h{i}", (XB, YC + 0.362, 0.12 + 0.15 * i), (0.76, 0.012, 0.02), b, bevel=0.008)
    for i in range(9):
        cube(f"cesto_v{i}", (XB - 0.68 + 0.17 * i, YC + 0.364, 0.42), (0.02, 0.012, 0.4), b, bevel=0.008)
    cube("cesto_a", (XB, YC, 0.85), (0.81, 0.39, 0.035), b, bevel=0.02)
    cols = ((250, 250, 252), (90, 170, 230), (250, 120, 110), (250, 250, 252), (120, 200, 150))
    for i, x in enumerate((-0.52, -0.26, 0.02, 0.28, 0.54)):
        o = sphere(f"toalla{i}", (XB + x, YC + 0.05 * (-1) ** i, 0.87), (0.21, 0.24, 0.12), _mat(f"toalla{i}", cols[i], 0.95, 0.0), None, seg=24, rings=14)
        o.rotation_euler = (0.2 * (-1) ** i, 0.25, 0.3 * i)


def espuma(nombre, q, d, f0, f1, por_f=3, vel=0.32, abre=0.35, semilla=1, r=0.09):
    """Chorro de bolas de espuma desde q en la dirección d entre f0 y f1. q y d pueden ser funciones del fotograma."""
    m = _mat("espuma", (255, 246, 252), 0.8, 0.1)
    rng = random.Random(semilla)
    i = 0
    for f in range(f0, f1):
        qa = Vector(q(f)) if callable(q) else Vector(q)
        da = Vector(d(f)) if callable(d) else Vector(d)
        for _ in range(por_f):
            v = da * vel * rng.uniform(0.7, 1.15) + Vector([rng.uniform(-abre, abre) * vel for _k in range(3)])
            o = sphere(f"{nombre}{i}", (0, 0, 0), (1, 1, 1), m, None, seg=12, rings=8)
            e = r * rng.uniform(0.6, 1.3)
            for df, k in ((0, 0.4), (3, 1.0), (8, 1.0), (13, 0.05)):
                p = qa + v * df + Vector((0, 0, -0.006 * df * df))
                p.z = max(p.z, 0.05)
                key(o, f + df, location=p, scale=(e * k,) * 3)
            visible(o, f, f + 14)
            i += 1


# ------------------------------------------------------------------ personajes
def cristiano():
    return _alto(CR7("cr7"), 1.87)


def mbappe():
    return _alto(MBAPPE("mbappe"), 1.76)


def escondidos(ne, mb, n, f0=1, z=-0.5):
    """Los dos detrás del cesto: solo asoman las cabezas."""
    for p, x, y in ((ne, XB - 0.48, 0.06), (mb, XB + 0.5, -0.06)):
        p.place((x, YC - 0.72, z), math.pi + y, f0)
        p.pose(f0, shoulders=((-1.5, 0.2), (-1.5, -0.2)), elbows=(-0.9, -0.9))


def empapado(p, n=24, semilla=3):
    """Gorro y barba de espuma."""
    from .personaje import HEAD_C, HEAD_R
    m = _mat("espuma", (255, 246, 252), 0.8, 0.1)
    rng = random.Random(semilla)
    for i in range(n):
        a, e = rng.uniform(0, 6.28), rng.uniform(0.55, 1.5)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        sphere(f"esp_{p.n}{i}", tuple(HEAD_C + d * (HEAD_R + 0.09)), (rng.uniform(0.12, 0.18),) * 3, m, p.neck, seg=18, rings=12)
    for i, (x, y, z, r) in enumerate(((0.24, -0.16, 1.4, 0.11), (-0.26, -0.12, 1.38, 0.12), (0.05, -0.28, 1.2, 0.09), (-0.12, -0.27, 1.05, 0.08), (0.2, -0.24, 1.0, 0.07))):
        sphere(f"esp_t{p.n}{i}", (x, y, z), (r,) * 3, m, p.torso, seg=18, rings=12)


# ------------------------------------------------------------------ escenas
def agita(ne, g, f0, f1, x, y, paso=2):
    """Neymar, de cara, sacude la botella con las dos manos."""
    k = ne.root.scale.x
    for i, f in enumerate(range(f0, f1, paso)):
        s = (-1) ** i
        a = -1.15 + 0.32 * s
        ne.pose(f, shoulders=((a, -0.3), (a, 0.3)), elbows=(-0.95, -0.95), lean=0.05 + 0.04 * s, hips=(-0.12, -0.12), knees=(0.25, 0.25), pelvis_z=-0.03 + 0.02 * s)
        key(g, f, location=(x, y + 0.5 * k, (1.12 - 0.17 * s) * k - 0.2), rotation_euler=(0.12 * s, 0.22 * s, 0))


def s_gancho(sc, dur):
    """La botella, en primer plano, se hincha con cada sacudida; Mbappé se tapa la boca para no reírse."""
    t = T["gancho"]
    n = F(dur)
    ne, mb = neymar(), mbappe()
    g, c = botella(s=1.25)
    x, y = 0.18, Y + 0.5
    de_pie(ne, (x, y, 0), math.pi)
    agita(ne, g, 1, n + 3, x, y)
    ne.expresion(1, "picaro")
    ne.expresion(F(t["agita"]), "feliz")
    ne.cabeza(1, 0.0, 0.15)
    ne.cabeza(F(t["cristiano"]), 0.0, 0.0)
    fh = F(t["refresco"])
    hincha(c, ((1, 1.0), (fh - 6, 1.12), (fh, 1.3), (n - 6, 1.55), (n + 2, 1.65)))
    de_pie(mb, (-0.75, y - 0.75, 0), math.pi - 0.3)
    mb.expresion(1, "feliz")
    for i, f in enumerate(range(1, n + 6, 4)):                      # risita con la mano en la boca
        mb.pose(f, shoulders=((0.1, 0.2), (-1.55, 0.35)), elbows=(-0.4, -1.75), lean=0.05 + 0.06 * (i % 2))
        mb.cabeza(f, -0.4, 0.1 + 0.08 * (i % 2))
    vestuario()
    _planos(sc, [(28, [(1, (0.1, -2.15, 1.55), (0.02, Y, 1.35)), (n, (0.05, -1.75, 1.55), (-0.05, Y, 1.35))])])


def s_esconden(sc, dur):
    """La botella tiembla en primer plano sobre un taburete; detrás, dos cabezas asoman por encima del cesto."""
    t = T["esconden"]
    n = F(dur)
    ne, mb = neymar(), mbappe()
    fe, fm = F(t["esconde"]) + 3, F(t["mbappe"])
    for p, x, a, f0 in ((ne, XB - 0.48, 0.06, fe), (mb, XB + 0.5, -0.06, fm)):
        p.pose(1, shoulders=((-1.5, 0.2), (-1.5, -0.2)), elbows=(-0.9, -0.9))
        for f, z in ((1, -1.7), (f0, -1.7), (f0 + 5, -0.42), (f0 + 8, -0.52), (n + 2, -0.52)):
            p.place((x, YC - 0.72, z), math.pi + a, f)
        p.expresion(1, "picaro")
        p.cabeza(1, 0.0, 0.05)
    fs = F(t["esperan"])
    ne.cabeza(fs - 3, 0.0, 0.05)
    mb.cabeza(fs - 3, 0.0, 0.05)
    ne.cabeza(fs + 3, 0.55, 0.0)                                    # se miran y se ríen
    mb.cabeza(fs + 3, -0.55, 0.0)
    ne.expresion(fs + 2, "feliz")
    mb.expresion(fs + 4, "feliz")
    m = _mat("taburete", (206, 150, 92), 0.45, 0.4)
    xt, yt, h = -0.62, Y + 0.35, 0.62
    _cilindro("tab_a", (xt, yt, h - 0.06), (xt, yt, h), 0.26, m, verts=36)
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.5
        _cilindro(f"tab_p{i}", (xt + 0.16 * math.cos(a), yt + 0.16 * math.sin(a), h - 0.05), (xt + 0.23 * math.cos(a), yt + 0.23 * math.sin(a), 0), 0.028, _mat("rejilla", (24, 54, 120), 0.6, 0.1), verts=14)
    placa("tab_n", "CRISTIANO", 0.46, 0.12, (xt, yt + 0.275, h - 0.1), fondo=(250, 250, 252), tinta=(30, 60, 130))
    g, c = botella(s=1.35)
    for i, f in enumerate(range(1, n + 4, 2)):
        key(g, f, location=(xt + 0.012 * (-1) ** i, yt, h), rotation_euler=(0, 0.05 * (-1) ** i, 0))
    hincha(c, ((1, 1.45), (n // 2, 1.62), (n + 2, 1.8)))
    cesto()
    vestuario()
    _planos(sc, [(28, [(1, (0.0, -2.3, 1.5), (0.02, Y, 1.0)), (n, (0.05, -2.75, 1.5), (0.05, Y, 1.0))])])


def s_nobebe(sc, dur):
    """Cristiano mira la botella, dice que no con la cabeza y con la otra mano saca un vaso de agua."""
    t = T["nobebe"]
    n = F(dur)
    h, ne, mb = cristiano(), neymar(), mbappe()
    k = h.root.scale.x
    x, y = -0.32, Y + 0.3
    de_pie(h, (x, y, 0), math.pi)
    g, c = botella(s=1.3)
    g.parent, g.rotation_euler = h.el["R"], (math.pi / 2, 0, 0)     # de pie con el antebrazo hacia delante
    g.location = (0.0, 0.16, -0.4)
    hincha(c, ((1, 1.75), (n + 2, 1.95)))
    v = vaso()
    en_mano(v, h, "L")
    fn, fb = F(t["no"]), F(t["refrescos"])
    for f, e in ((1, 0.001), (fn - 1, 0.001), (fn + 3, 1.3), (fn + 5, 1.2)):
        key(v, f, scale=(e,) * 3)
    h.expresion(1, "neutral")
    ba = (-0.75, -0.12)                                             # la botella, a un lado
    h.pose(1, shoulders=((0.1, 0.2), ba), elbows=(-0.4, -0.85))
    h.pose(fn - 3, shoulders=((0.1, 0.2), ba), elbows=(-0.4, -0.85))
    h.pose(fn + 4, shoulders=((-0.75, 0.12), ba), elbows=(-0.85, -0.85))
    h.pose(fb + 2, shoulders=((-0.75, 0.12), ba), elbows=(-0.85, -0.85))
    h.pose(fb + 9, shoulders=((-1.35, -0.1), ba), elbows=(-1.2, -0.85), lean=-0.05)      # bebe
    h.pose(n + 2, shoulders=((-1.4, -0.1), ba), elbows=(-1.25, -0.85), lean=-0.1)
    h.cabeza(1, 0.45, 0.35)
    h.cabeza(fn - 4, 0.45, 0.35)
    for i in range(4):                                              # que no
        h.cabeza(fn - 1 + 4 * i, 0.4 * (-1) ** i, 0.05)
    h.cabeza(fb + 6, 0.0, 0.0)
    h.cabeza(fb + 10, -0.1, -0.15)
    h.expresion(fb + 1, "feliz")
    escondidos(ne, mb, n)
    ne.expresion(1, "feliz")
    mb.expresion(1, "feliz")
    ne.expresion(fb, "sorpresa")
    mb.expresion(fb + 2, "sorpresa")
    for p in (ne, mb):
        p.cabeza(1, 0.3, -0.1)
    cesto()
    vestuario()
    _planos(sc, [(28, [(1, (0.05, -1.75, 1.6), (0.05, Y, 1.4)), (n, (0.0, -1.45, 1.65), (0.0, Y, 1.45))])])


def s_regala(sc, dur):
    """Se vuelve hacia el cesto y se la ofrece, todo sonrisa. La botella ya parece un globo."""
    t = T["regala"]
    n = F(dur)
    h, ne, mb = cristiano(), neymar(), mbappe()
    x, y = -0.86, YC + 0.7
    fr = F(t["regala"])
    h.place((x, y, 0), math.pi, 1)
    h.place((x, y, 0), math.pi, fr - 6)
    h.place((x, y, 0), 0.72 * math.pi, fr + 1)
    g, c = botella(s=1.3)
    g.parent, g.rotation_euler = h.el["R"], (math.pi / 2, 0, 0)
    g.location = (0.0, 0.16, -0.4)
    hincha(c, ((1, 1.75), (fr, 1.85), (n + 2, 2.1)))
    v = vaso()
    en_mano(v, h, "L")
    v.scale = (1.2,) * 3
    h.expresion(1, "feliz")
    h.pose(1, shoulders=((-0.6, 0.15), (-0.75, -0.1)), elbows=(-1.0, -0.85))
    h.pose(fr - 5, shoulders=((-0.6, 0.15), (-0.75, -0.1)), elbows=(-1.0, -0.85))
    h.pose(fr + 4, shoulders=((-0.6, 0.15), (-1.25, 0.0)), elbows=(-1.0, -0.3), lean=0.1)
    h.pose(n + 2, shoulders=((-0.6, 0.15), (-1.3, 0.0)), elbows=(-1.0, -0.25), lean=0.12)
    h.cabeza(1, 0.0, 0.0)
    h.cabeza(fr + 2, 0.35, 0.1)
    escondidos(ne, mb, n)
    fe = F(t["ellos"])
    for i, p in enumerate((ne, mb)):
        p.expresion(1, "sorpresa")
        p.cabeza(1, 0.5, -0.1)
        p.expresion(fr + 5 + 3 * i, "grito")
        q = p.root.location.copy()
        for j, f in enumerate(range(fr + 5, n + 4, 2)):             # tiemblan
            p.place((q.x + 0.02 * (-1) ** (i + j), q.y, q.z + 0.12), math.pi, f)
        p.cabeza(fe, 0.45, -0.05)
    ga = _mat("gota_s", (120, 200, 255), 0.05, 0.9)
    for i, (gx, gz) in enumerate(((XB - 0.72, 1.62), (XB + 0.05, 1.7), (XB + 0.8, 1.6))):
        o = sphere(f"sudor{i}", (0, 0, 0), (0.035, 0.03, 0.055), ga, None, seg=14, rings=10)
        for f, dz in ((fr + 4 + 3 * i, 0.12), (fr + 14 + 3 * i, -0.25)):
            key(o, f, location=(gx, YC - 0.3, gz + dz))
        visible(o, fr + 4 + 3 * i, fr + 14 + 3 * i)
    cesto()
    vestuario()
    _planos(sc, [(28, [(1, (-0.1, -2.1, 1.65), (0.0, YC, 1.25)), (fr, (-0.08, -2.3, 1.65), (0.0, YC, 1.25)), (n, (0.0, -2.75, 1.65), (0.06, YC, 1.28))])])


def s_boom(sc, dur):
    """¡Fsss! La botella tira de los dos por todo el vestuario; Cristiano sigue con su agua."""
    t = T["boom"]
    n = F(dur)
    h, ne, mb = cristiano(), neymar(), mbappe()
    de_pie(h, (-0.05, Y + 0.7, 0), math.pi)
    v = vaso()
    en_mano(v, h, "L")
    v.scale = (1.2,) * 3
    h.expresion(1, "neutral")
    h.cabeza(1, 0.0, 0.0)
    for f in (1, n + 2):
        h.pose(f, shoulders=((-0.75, 0.12), (0.1, -0.2)), elbows=(-0.9, -0.4))
    fb = F(t["esto"]) + 6
    h.pose(fb, shoulders=((-0.75, 0.12), (0.1, -0.2)), elbows=(-0.9, -0.4))
    h.pose(fb + 8, shoulders=((-1.35, -0.1), (0.1, -0.2)), elbows=(-1.2, -0.4), lean=-0.06)
    h.cabeza(fb + 8, -0.05, -0.12)
    # trayectoria de la botella: un ocho por detrás de Cristiano
    cl = [(1, (1.5, -7.0, 0.9)), (6, (0.9, -7.2, 2.6)), (12, (-1.1, -7.0, 3.3)), (17, (-1.5, -7.2, 1.7)), (22, (-0.2, -7.5, 2.9)), (28, (1.4, -7.1, 3.4)), (33, (1.5, -7.3, 1.6)), (38, (0.1, -7.4, 3.0)), (44, (-1.4, -7.1, 3.5)), (50, (-2.6, -7.0, 2.4)), (58, (-3.6, -7.0, 3.6))]

    def sitio(f):
        f = max(1, min(f, cl[-1][0]))
        for i, ((fa, a), (fb_, b)) in enumerate(zip(cl, cl[1:])):
            if fa <= f <= fb_:                                      # curva que pasa por todos los puntos, sin esquinas
                z, y_ = Vector(cl[max(0, i - 1)][1]), Vector(cl[min(len(cl) - 1, i + 2)][1])
                a, b, u = Vector(a), Vector(b), (f - fa) / (fb_ - fa)
                return 0.5 * (2 * a + (b - z) * u + (2 * z - 5 * a + 4 * b - y_) * u * u + (3 * a - z - 3 * b + y_) * u ** 3)
        return Vector(cl[-1][1])

    ang = [math.pi / 9]                                             # hacia dónde tira, sin giros bruscos: si no, los dos se cruzan
    for f in range(-7, n + 12):
        v = sitio(f + 1) - sitio(f - 1)
        a = math.atan2(v.x, v.z) if v.length > 1e-3 else ang[-1]
        a += 2 * math.pi * round((ang[-1] - a) / (2 * math.pi))
        ang.append(ang[-1] + max(-0.42, min(0.42, 0.45 * (a - ang[-1]))))

    def rumbo(f):
        g_ = max(0.0, min(len(ang) - 1.001, f + 8))
        i = int(g_)
        a = ang[i] + (ang[i + 1] - ang[i]) * (g_ - i)
        return Vector((math.sin(a), 0.0, math.cos(a)))
    g, c = botella(s=1.75)                                          # la botella tira: va delante de las dos cabezas
    hincha(c, ((1, 1.7), (n, 1.0)))
    g.rotation_mode = ne.root.rotation_mode = mb.root.rotation_mode = "QUATERNION"
    for f in range(1, n + 3):                                       # el culo de la botella va delante; ellos, colgando detrás
        q, d = sitio(f), rumbo(f)
        g.location, g.rotation_quaternion = q, (-d).to_track_quat("Z", "Y")
        g.keyframe_insert("location", frame=f)
        g.keyframe_insert("rotation_quaternion", frame=f)
        for p, lado in ((ne, 1), (mb, -1)):
            kk = p.root.scale.x
            fr = d.cross(Vector((0, 1, 0)))
            e = q + fr * 0.49 * lado - d * 2.45 * kk + Vector((0, 0.12, 0))
            p.root.location, p.root.rotation_quaternion = e, _hacia(d)
            p.root.keyframe_insert("location", frame=f)
            p.root.keyframe_insert("rotation_quaternion", frame=f)
    for p, lado in ((ne, 1), (mb, -1)):
        p.expresion(1, "grito")
        p.cabeza(1, 0.0, 0.0)
        for i, f in enumerate(range(1, n + 5, 4)):                  # un brazo a la botella y las piernas al viento
            s = (-1) ** i
            p.pose(f, hips=(0.3 * s, -0.3 * s), knees=(0.5, 0.5), shoulders=((-0.2, 2.75), (-0.2, -2.75)), elbows=(-0.1, -0.1))
    espuma("chorro", lambda f: sitio(f) - rumbo(f) * 0.8, lambda f: -rumbo(f), 1, n, 4, 0.22, 0.3, 5, 0.1)
    cesto()
    vestuario()
    _planos(sc, [(28, [(1, (0.05, -0.6, 1.8), (0.0, Y, 1.75)), (n, (0.0, -0.3, 1.8), (0.0, Y, 1.8))])])
    temblor(sc.camera, 2, 12, 0.05)


def _hacia(d):
    """Giro con los pies hacia atrás y la cabeza en la dirección d, de cara a la cámara."""
    from mathutils import Matrix
    z = d.normalized()
    y = Vector((0, -1, 0))                                          # la espalda (+y local) mira al fondo
    x = y.cross(z).normalized()
    y = z.cross(x).normalized()
    return Matrix((x, y, z)).transposed().to_quaternion()


def s_cierre(sc, dur):
    """Cubiertos de espuma. Se miran... y Neymar saca otra botella."""
    t = T["cierre"]
    n = F(dur)
    ne, mb = neymar(), mbappe()
    empapado(ne, 16, 3)
    empapado(mb, 16, 8)
    x, y = 0.18, Y + 0.5
    de_pie(ne, (x, y, 0), math.pi)
    de_pie(mb, (-0.75, y - 0.75, 0), math.pi - 0.3)
    fb, fg = F(t["bromista"]), F(t["grupo"])
    ne.expresion(1, "triste")
    mb.expresion(1, "enfadado")
    ne.cabeza(1, 0.0, 0.05)
    mb.cabeza(1, -0.45, 0.05)
    ne.pose(1, shoulders=((0.05, 0.4), (0.05, -0.4)), elbows=(-0.2, -0.2))
    ne.pose(fb - 4, shoulders=((0.05, 0.4), (0.05, -0.4)), elbows=(-0.2, -0.2))
    ne.expresion(fb, "picaro")
    g, c = botella(s=1.25)
    k = ne.root.scale.x
    ne.pose(fb + 4, shoulders=((-0.83, -0.3), (-0.83, 0.3)), elbows=(-0.95, -0.95))
    agita(ne, g, fg - 4, n + 3, x, y)
    for f, e in ((1, 0.001), (fb, 0.001), (fb + 4, 1.4), (fb + 6, 1.25)):
        key(g, f, scale=(e,) * 3)
    key(g, 1, location=(x, y + 0.5 * k, 0.95 * k - 0.2), rotation_euler=(0, 0, 0))
    hincha(c, ((1, 1.0), (n + 2, 1.02)))
    mb.expresion(fb + 5, "sorpresa")
    mb.expresion(fg + 6, "feliz")
    mb.pose(1, shoulders=((-0.75, -0.25), (-0.75, 0.25)), elbows=(-1.9, -1.9))
    mb.pose(fg, shoulders=((-0.75, -0.25), (-0.75, 0.25)), elbows=(-1.9, -1.9))
    mb.pose(fg + 7, shoulders=((0.1, 0.2), (-1.55, 0.35)), elbows=(-0.4, -1.75), lean=0.08)
    m = _mat("espuma", (255, 246, 252), 0.8, 0.1)
    rng = random.Random(6)
    for i in range(34):                                             # charcos de espuma
        a, r = rng.uniform(0, 6.28), rng.uniform(0.4, 1.9)
        sphere(f"charco{i}", (0.0 + r * math.cos(a), Y - 0.1 + 0.7 * r * math.sin(a), 0.03), (rng.uniform(0.1, 0.24), rng.uniform(0.1, 0.24), rng.uniform(0.04, 0.1)), m, None, seg=18, rings=10)
    vestuario()
    _planos(sc, [(28, [(1, (0.05, -1.5, 1.6), (-0.05, Y, 1.5)), (n, (0.1, -1.9, 1.6), (0.0, Y, 1.62))])])


ESCENAS = {"gancho": s_gancho, "esconden": s_esconden, "nobebe": s_nobebe, "regala": s_regala, "boom": s_boom, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("¡AGITA!", "blanco", T["gancho"]["agita"], None)],
    "esconden": [("SHHH…", "blanco", T["esconden"]["esperan"], None)],
    "nobebe": [("¡AGUA!", "blanco", T["nobebe"]["no"], None)],
    "regala": [("PARA VOSOTROS", "amarillo", T["regala"]["ellos"], None)],
    "boom": [("¡FSSSS!", "rojo", 0.05, None)],
    "cierre": [("MÁNDASELO", "amarillo", T["cierre"]["mandaselo"], None)],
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
