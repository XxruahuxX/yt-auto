"""Plantilla del formato 099/102/105 «¿Y si A y B fueran UN SOLO PAÍS? Su selección daría miedo».

Cada vídeo es un módulo pequeño (video_up115.py, …) con un diccionario CFG; aquí están las escenas genéricas:

- gancho: suben las dos losas del mapa con sus estrellas; corte a los dos frente a un portero que tiembla.
- mapa: la frontera se hunde, el mapa se vuelve oro y sale la bandera inventada (mitad y mitad).
- dato: dos jugadores (uno de cada kit) frente a frente y un texto dorado (año, cifra…).
- bloques: dos bloques con placa; encima, copas o una cifra; los dos cracks al lado.
- estrella: un crack solo, con texto dorado, corona opcional y confeti.
- cierre: los dos cracks y el brazalete de capitán.

Caricaturas (parodia); sin escudos ni logos; banderas inventadas.

CFG["escenas"]: {nombre: (tipo, parámetros)}; los tiempos (s) son los de Whisper + 0,15.
Uso: el de cada módulo (main(CFG)); --comprobar valida los polígonos del mapa."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

Z_MAR, Z_TIERRA = 0.06, 0.14
MAPA_Y = -6.0
OUT = "/tmp"

if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .escenario import balon
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _losa, _mat, a_oro, bloque, brazalete, de_pie, fiesta, hundir, numero, oro_m, temblar, yo
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, oculto, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _caja, _vacio, _alto, camara, corte, jarras, manos_cabeza, marcador, mirar_a


# ------------------------------------------------------------------ geometría
def _cruzan(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (o(a, b, c) * o(a, b, d) < 0) and (o(c, d, a) * o(c, d, b) < 0)


def simple(pts):
    n = len(pts)
    for i in range(n):
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if _cruzan(pts[i], pts[(i + 1) % n], pts[j], pts[(j + 1) % n]):
                return False, (i, j)
    return True, None


def comprobar(cfg):
    ok = True
    for nom in ("a", "b"):
        pts = poligono(cfg, nom)
        s, ij = simple(pts)
        print(nom, len(pts), "ok" if s else f"se cruza en {ij}")
        ok &= s
    for i, pts in enumerate(cfg.get("vecinos", [])):
        s, ij = simple(pts)
        print("vecino", i, len(pts), "ok" if s else f"se cruza en {ij}")
        ok &= s
    return ok


def poligono(cfg, nom):
    """Con frontera común: frontera + resto; si no son vecinos: cfg["poly_a"/"poly_b"]."""
    if "poly_" + nom in cfg:
        return cfg["poly_" + nom]
    return cfg["frontera"] + cfg["resto_" + nom]


class Mapa:
    def __init__(self, cfg):
        self.c = cfg
        self.k = cfg["k"]
        self.cl = math.cos(math.radians(cfg["lat0"]))

    def xy(self, lon, lat):
        """La cámara mira a −y: el oeste sale a la izquierda (+x) y el norte, al fondo (−y)."""
        c = self.c
        return (-(lon - c["lon0"]) * self.k * self.cl, MAPA_Y - (lat - c["lat0"]) * self.k)


# ------------------------------------------------------------------ piezas
def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


def tablero(cfg, muro=True):
    mp = Mapa(cfg)
    root = _vacio("tablero")
    mar = _mat("mar", (70, 150, 220), 0.3, 0.5)
    (lo0, la0), (lo1, la1) = cfg["caja_mar"]
    x0, x1 = mp.xy(lo0, 0)[0], mp.xy(lo1, 0)[0]
    y0, y1 = mp.xy(0, la0)[1], mp.xy(0, la1)[1]
    _caja("mar", ((x0 + x1) / 2, (y0 + y1) / 2, Z_MAR / 2), (abs(x1 - x0), abs(y1 - y0), Z_MAR), mar, root, bisel=0.04)
    tierra = lambda pts: [mp.xy(*p) for p in pts]                                 # noqa: E731
    gris = _mat("vecinos", (206, 200, 188), 0.6, 0.2)
    for i, pts in enumerate(cfg.get("vecinos", [])):
        _losa(f"vecino{i}", tierra(pts), Z_MAR, Z_TIERRA * 0.55, gris, root)
    ma = _mat("tierra_a", cfg["col_a"], 0.4, 0.5)
    mb = _mat("tierra_b", cfg["col_b"], 0.4, 0.5)
    a = _losa("pais_a", tierra(poligono(cfg, "a")), Z_MAR, Z_TIERRA, ma, root)
    b = _losa("pais_b", tierra(poligono(cfg, "b")), Z_MAR, Z_TIERRA, mb, root)
    mu = None
    if muro and "frontera" in cfg:
        mu = _vacio("muro", parent=root)
        m = _mat("muro", (250, 250, 250), 0.35, 0.5)
        ps = [Vector((*mp.xy(*p), 0)) for p in cfg["frontera"]]
        for i in range(len(ps) - 1):
            p, q = ps[i], ps[i + 1]
            d = q - p
            _caja(f"muro{i}", (p + q) / 2 + Vector((0, 0, Z_MAR + Z_TIERRA + 0.05)), (d.length + 0.045, 0.045, 0.2), m,
                  mu, rot=(0, 0, math.atan2(d.y, d.x)))
    return mp, root, a, b, mu, (ma, mb)


def _png_union(cfg):
    """Bandera inventada: franjas de A junto al mástil y de B al vuelo (cfg["bandera"] = (franjas_a, franjas_b),
    cada una lista de colores de arriba abajo; o "vertical:" delante para franjas verticales)."""
    from PIL import Image, ImageDraw
    w, h = 600, 400
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for mitad, fr in enumerate(cfg["bandera"]):
        x0 = mitad * w // 2
        vert = isinstance(fr, tuple) and fr and fr[0] == "v"
        cols = fr[1:] if vert else fr
        n = len(cols)
        for k, c in enumerate(cols):
            if vert:
                d.rectangle((x0 + k * (w // 2) // n, 0, x0 + (k + 1) * (w // 2) // n, h), fill=c)
            else:
                d.rectangle((x0, k * h // n, x0 + w // 2, (k + 1) * h // n), fill=c)
    p = os.path.join(OUT, "bandera_union.png")
    im.save(p)
    return p


def bandera_union(cfg, loc, f_in, s=1.5):
    padre = _vacio("bandera_union_esc", loc)
    padre.scale = (s, s, s)
    orig = vm._png_bandera
    vm._png_bandera = lambda clave: _png_union(cfg)
    try:
        b = vm.bandera("bandera_union", "union", (0, 0, 0), f_in)
    finally:
        vm._png_bandera = orig
    b.parent = padre
    return padre


def crack(cfg, quien):
    """quien: "a" o "b" (las dos estrellas) o el nombre de otra caricatura de cfg["cracks"]."""
    nom = cfg["estrella_" + quien] if quien in ("a", "b") else quien
    v = cfg["cracks"][nom]
    if isinstance(v, tuple):                                # (función de famosos, altura)
        from . import famosos
        p, alto = getattr(famosos, v[0])(nom), v[1]
    else:
        d = dict(v)
        alto = d.pop("alto", 1.8)
        p = Personaje(nom, **d).build()
    for extra in cfg.get("extras", {}).get(nom, []):
        extra(p)
    return _alto(p, alto)


def estadio(cfg, brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(cfg["hinchas"], cfg["asientos"], brazos=brazos, botes=list(botes))


def _kits(cfg):
    vb.KITS.setdefault("pa", cfg["kit_a"])
    vb.KITS.setdefault("pb", cfg["kit_b"])


# ------------------------------------------------------------------ escenas
def s_gancho(cfg, sc, dur, t):
    """t: a, b (salen las losas), q (sale «?»), corte, miedo."""
    fc = corte(sc, t["corte"])
    mp, root, a, b, mu, _ = tablero(cfg)
    for o, tt in ((a, t["a"]), (b, t["b"])):
        key(o, F(tt) - 1, scale=(1, 1, 0.001))
        key(o, F(tt) + 4, scale=(1, 1, 1.25))
        key(o, F(tt) + 8, scale=(1, 1, 1))
    if mu is not None:
        key(mu, 1, scale=(1, 1, 0.001))
        key(mu, F(t["b"]) + 2, scale=(1, 1, 0.001))
        key(mu, F(t["b"]) + 8, scale=(1, 1, 1))
    key(root, fc - 1, location=(0, 0, 0))
    key(root, fc, location=(0, 0, -30))
    zt = Z_MAR + Z_TIERRA
    pa, pb = crack(cfg, "a"), crack(cfg, "b")
    la = Vector((*mp.xy(*cfg["centro_a"]), zt))
    lb = Vector((*mp.xy(*cfg["centro_b"]), zt))
    ya, yb = mirar_a(la, (la.x * 0.3, 4.0)), mirar_a(lb, (lb.x * 0.3, 4.0))
    de_pie(pa, la, ya)
    de_pie(pb, lb, yb)
    aparecer(pa.root, F(t["a"]), pa.root.scale[0])
    aparecer(pb.root, F(t["b"]), pb.root.scale[0])
    for p, l0, y0, otro in ((pa, la, ya, lb), (pb, lb, yb, la)):
        p.expresion(1, "feliz")
        key(p.root, F(t["q"]) - 12, location=l0, rotation_euler=(0, 0, y0))
        y1 = mirar_a(l0, otro)
        key(p.root, F(t["q"]) - 2, location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
        p.expresion(F(t["q"]) - 10, "picaro")
        key(p.root, fc - 1, location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
    v = Vector(mp.xy(*cfg["vista"]))
    q = numero("interroga", "?", (v.x + cfg.get("q_dx", 1.6), v.y, 2.0), 1.5, oro_m())
    aparecer(q, F(t["q"]))
    key(q, F(t["q"]) + 8, location=(v.x + cfg.get("q_dx", 1.6), v.y, 2.0))
    key(q, fc - 1, location=(v.x + cfg.get("q_dx", 1.6), v.y, 2.2))
    key(q, fc, location=(v.x, v.y, -30))
    # plano 2: frente al portero (de espaldas a cámara)
    gk = Personaje("portero", kit=(44, 46, 56), num="1", pelo="raya", pelo_col=(60, 40, 24), piel=(236, 196, 164),
                   ojos=(60, 90, 140), pantalon=(30, 30, 36), medias=(44, 46, 56), guantes=True,
                   ribete=(190, 240, 60)).build()
    base = Vector((0.0, -10.55, 0))
    oculto(gk.root, fc)
    gk.place(tuple(base), math.pi, fc)
    vt.guardia(gk, fc)
    gk.expresion(fc, "sorpresa", 0.6)
    temblar(gk, fc + 2, F(dur) + 2, base, math.pi, 0.02, 7)
    manos_cabeza(gk, F(t["miedo"]))
    gk.expresion(F(t["miedo"]) - 2, "sorpresa")
    gk.cabeza(F(t["miedo"]), 0.0, 0.08, 0.0)
    vida(gk, dur, 2991, skip=[(0, t["corte"] + 0.6)])
    _kits(cfg)
    filas = [(pa, Vector((-0.95, -8.2, 0))), (pb, Vector((0.95, -8.15, 0)))]
    ex = cfg.get("extras_gancho", (("7", "rapado", (30, 22, 16), (150, 100, 70)),
                                   ("11", "pinchos", (40, 28, 20), (220, 180, 140))))
    extras = [vb.jugador("ex_a", "pa", ex[0][0], pelo=ex[0][1], pelo_col=ex[0][2], piel=ex[0][3]),
              vb.jugador("ex_b", "pb", ex[1][0], pelo=ex[1][1], pelo_col=ex[1][2], piel=ex[1][3])]
    filas += [(extras[0], Vector((-1.75, -8.85, 0))), (extras[1], Vector((1.75, -8.9, 0)))]
    for k, (p, l) in enumerate(filas):
        if p in extras:
            oculto(p.root, fc)
        y = mirar_a(l, (0, -10.6))
        p.place(tuple(l), y, fc)
        jarras(p, fc)
        p.expresion(fc, "picaro")
        key(p.root, F(t["miedo"]) - 7, location=l, rotation_euler=(0, 0, y))
        key(p.root, F(t["miedo"]), location=l + Vector((0, -0.18, 0)), rotation_euler=(0, 0, y))
        if p in extras:
            vida(p, dur, 2990 + k)
    vida(pa, dur, 2993)
    vida(pb, dur, 2994)
    estadio(cfg, brazos=0.4, botes=[(t["a"], t["corte"], 0.12)])
    h = cfg.get("cam_h", 9.6)
    cm = camara(sc, "c1", [(1, (v.x, v.y + 0.62 * h, h), (v.x, v.y, 0.3)),
                           (F(2.0), (v.x, v.y + 0.6 * h, 0.96 * h), (v.x, v.y, 0.4)),
                           (fc - 1, (v.x + 0.1, v.y + 0.55 * h, 0.92 * h), (v.x, v.y + 0.1, 0.5)),
                           (fc, (0.0, -4.3, 2.2), (0.0, -10.6, 1.15)),
                           (F(t["miedo"]) - 2, (0.0, -4.6, 2.15), (0.0, -10.6, 1.2)),
                           (F(dur), (0.0, -5.2, 2.05), (0.0, -10.6, 1.4))], lens=30)
    lente = cm.data
    for f, val in ((fc - 1, 30.0), (fc, 30.0), (F(t["miedo"]) - 2, 30.0), (F(t["miedo"]) + 4, 44.0)):
        lente.lens = val
        lente.keyframe_insert("lens", frame=f)
    temblor(cm, F(t["miedo"]), 8, 0.05, 3)


def s_mapa(cfg, sc, dur, t):
    """t: hunde (frontera), oro, bandera."""
    mp, root, a, b, mu, ms = tablero(cfg)
    dv = Vector((0, 0, 0))
    if mu is not None:
        hundir(mu, F(t["hunde"]), 0.32, 9)
    if "acerca_b" in cfg:
        dlon, dlat = cfg["acerca_b"]
        dv = Vector(mp.xy(cfg["lon0"] + dlon, cfg["lat0"] + dlat)) - Vector(mp.xy(cfg["lon0"], cfg["lat0"]))
        dv = Vector((dv.x, dv.y, 0))
        key(b, F(t["hunde"]) - 1, location=Vector(b.location))
        key(b, F(t["hunde"]) + 10, location=Vector(b.location) + dv)
    a_oro(ms, F(t["oro"]), F(t["oro"]) + 6)
    zt = Z_MAR + Z_TIERRA
    bandera_union(cfg, (*mp.xy(*cfg["bandera_en"]), zt), F(t["bandera"]), 1.5)
    pa, pb = crack(cfg, "a"), crack(cfg, "b")
    for p, l, s in ((pa, Vector((*mp.xy(*cfg["centro_a"]), zt)), 2995),
                    (pb, Vector((*mp.xy(*cfg["centro_b"]), zt)), 2996)):
        y = mirar_a(l, (l.x * 0.3, 4.0))
        de_pie(p, l, y)
        if s == 2996 and dv.length:
            key(p.root, F(t["hunde"]) - 1, location=l, rotation_euler=(0, 0, y))
            l = l + dv
            key(p.root, F(t["hunde"]) + 10, location=l, rotation_euler=(0, 0, y))
        p.expresion(1, "picaro")
        p.cabeza(F(t["hunde"]), 0.0, -0.12, 0.0)
        p.cabeza(F(t["oro"]), 0.0, 0.0, 0.0)
        p.expresion(F(t["oro"]), "feliz")
        fiesta(p, F(t["bandera"]) + 1, F(dur) + 4, l, y)
        p.expresion(F(t["bandera"]) + 1, "grito")
        vida(p, dur, s)
    estadio(cfg, brazos=0.5, botes=[(t["bandera"], 99, 0.2)])
    v = Vector(mp.xy(*cfg["vista"]))
    h = cfg.get("cam_h", 9.6) * 0.96
    camara(sc, "c1", [(1, (v.x + 0.5, v.y + 0.62 * h, h), (v.x, v.y, 0.3)),
                      (F(dur), (v.x - 0.5, v.y + 0.6 * h, 0.96 * h), (v.x, v.y + 0.1, 0.4))], lens=30)


def s_dato(cfg, sc, dur, t):
    """Dos jugadores (uno de cada kit) frente a frente; t["texto"] = [(texto, segundo, alto)] en oro; balón opcional.
    t["antiguo"]: gorra y pantalón largo (fútbol de época)."""
    _kits(cfg)
    a = vb.jugador("dato_a", "pa", "", pelo="raya", pelo_col=(60, 40, 26), piel=t.get("piel_a", (226, 180, 140)))
    b = vb.jugador("dato_b", "pb", "", pelo="raya", pelo_col=(40, 28, 20), piel=t.get("piel_b", (190, 140, 100)))
    if t.get("antiguo"):
        from .famosos import gorra, pantalon_largo
        for p, k in ((a, "kit_a"), (b, "kit_b")):
            gorra(p, cfg[k]["kit"], cfg[k]["kit"])
            pantalon_largo(p)
    la, lb = Vector((0.75, -6.0, 0)), Vector((-0.75, -6.0, 0))
    de_pie(a, la, mirar_a(la, lb))
    de_pie(b, lb, mirar_a(lb, la))
    balon((0.0, -6.0, 0.11))
    for p, s in ((a, 3001), (b, 3002)):
        p.expresion(1, "picaro")
        jarras(p, F(0.5))
        vida(p, dur, s)
    a.cabeza(F(1.2), 0.6, 0.0, 0.0)
    b.cabeza(F(1.2), -0.6, 0.0, 0.0)
    z = 2.75
    for i, (tx, tt, alto) in enumerate(t["texto"]):
        n = numero(f"dato{i}", tx, (0.0, -6.6, z), alto, oro_m())
        aparecer(n, F(tt))
        z += alto + 0.25
    for p in (a, b):
        p.expresion(F(t["texto"][-1][1]), "feliz")
    if t.get("abrazo"):
        for p, l, o in ((a, la, lb), (b, lb, la)):
            key(p.root, F(t["abrazo"]) - 1, location=l)
            key(p.root, F(t["abrazo"]) + 8, location=l + (o - l) * 0.18)
            p.pose(F(t["abrazo"]) + 6, shoulders=((-1.3, 0.3), (-1.3, -0.3)), elbows=(-0.6, -0.6))
    estadio(cfg, brazos=0.35, botes=[(t["texto"][-1][1], 99, 0.12)])
    zf = 1.75 + 0.6 * (len(t["texto"]) - 1)
    camara(sc, "c1", [(1, (0.0, -1.0, 1.5), (0.0, -6.0, 1.3)),
                      (F(dur), (0.0, -1.3 - 0.4 * len(t["texto"]), 1.7), (0.0, -6.0, zf))], lens=26)


def s_bloques(cfg, sc, dur, t):
    """t["a"], t["b"]: dict(copas=[segundos] o cifra=(texto, segundo), nota=(texto, segundo), cero=segundo,
    alegre=segundo, triste=segundo)."""
    xa, xb = 0.75, -0.75
    for lado, x, col in (("a", xa, cfg["col_a"]), ("b", xb, cfg["col_b"])):
        d = t[lado]
        bloque("b_" + lado, (x, -6.0, 0), 1.0, 0.55, col, cfg["nombre_" + lado], cfg.get("placa_fondo", (24, 30, 72)),
               (255, 255, 255))
        for i, tt in enumerate(d.get("copas", [])):
            n = len(d["copas"])
            c = copa_mundo(f"copa_{lado}{i}", (x + 0.3 * (i - (n - 1) / 2), -6.0, 0.59), 0.62 if n == 1 else 0.45)
            aparecer(c, F(tt), c.scale[0])
        if "cifra" in d:
            tx, tt = d["cifra"]
            n = numero("cifra_" + lado, tx, (x, -6.1, 0.95), 0.8, oro_m())
            aparecer(n, F(tt))
        if "nota" in d:
            tx, tt = d["nota"]
            n = numero("nota_" + lado, tx, (x, -6.1, 1.0), 0.3, oro_m())
            aparecer(n, F(tt))
        if "cero" in d:
            n = numero("cero_" + lado, "0", (x, -6.1, 1.2), 0.5, _mat("gris_m", (200, 200, 205), 0.4, 0.2))
            aparecer(n, F(d["cero"]))
    pa, pb = crack(cfg, "a"), crack(cfg, "b")
    for p, l, s, lado in ((pa, Vector((1.75, -6.3, 0)), 3011, "a"), (pb, Vector((-1.75, -6.3, 0)), 3012, "b")):
        de_pie(p, l, mirar_a(l, (0.0, 0.0)))
        p.expresion(1, "feliz")
        jarras(p, F(0.6))
        d = t[lado]
        if "alegre" in d:
            p.expresion(F(d["alegre"]), "grito")
            p.pose(F(d["alegre"]) + 1, shoulders=((-2.6, 0.5), (-2.6, -0.5)), elbows=(-0.2, -0.2))
            p.reposo(F(d["alegre"]) + 36)
            p.expresion(F(d["alegre"]) + 36, "picaro")
        if "triste" in d:
            p.expresion(F(d["triste"]), "triste")
            p.cabeza(F(d["triste"]) + 1, 0.0, -0.3, 0.0)
        vida(p, dur, s)
    estadio(cfg, brazos=0.4, botes=[(t.get("bote", 1.0), 99, 0.14)])
    camara(sc, "c1", [(1, (0.0, -1.0, 2.0), (0.0, -6.2, 1.1)),
                      (F(dur * 0.6), (0.3, -1.15, 1.95), (0.3, -6.2, 1.1)),
                      (F(dur), (-0.3, -1.35, 1.9), (-0.4, -6.2, 1.1))], lens=28)


def s_estrella(cfg, sc, dur, t):
    """t: quien ("a"/"b"/nombre), sale (segundo en que aparece de un salto; None = ya está), texto=(texto, segundo),
    corona (bool), balon (bool), fiesta (segundo)."""
    p = crack(cfg, t["quien"])
    l = Vector((0.0, -6.0, 0))
    y = mirar_a(l, (0.0, 0.0))
    de_pie(p, l, y)
    if t.get("sale"):
        oculto(p.root, F(t["sale"]))
        p.place(tuple(l), y, F(t["sale"]))
        aparecer(p.root, F(t["sale"]), p.root.scale[0])
    p.expresion(1, "picaro")
    jarras(p, F((t.get("sale") or 0) + 0.3))
    if t.get("balon"):
        balon((0.35, -5.6, 0.11))
    tx, tt = t.get("texto") or ("", None)
    if tx:
        n = numero("texto", tx, (0.0, -6.5, 3.25), t.get("alto", 0.55), oro_m())
        aparecer(n, F(tt))
    if t.get("corona"):
        tc = tt if t["corona"] is True else t["corona"]
        co = vi.corona("corona", (0.0, -6.0, 2.3), 0.55)
        aparecer(co, F(tc), 0.55)
    ff = t.get("fiesta", tt)
    p.expresion(F(ff), "grito")
    fiesta(p, F(ff) + 1, F(dur) + 4, l, y, 0.16)
    confeti_desde((0, -6.2, 0), 2.5, 4.0, 120, F(ff), F(dur) + 24, 301 + sum(map(ord, tx)) % 50)
    vida(p, dur, 3021)
    estadio(cfg, brazos=0.5, botes=[(ff, 99, 0.18)])
    camara(sc, "c1", [(1, (0.4 * t.get("lado", 1), -3.0, 1.7), (0.0, -6.0, 1.75)),
                      (F(dur), (0.0, -2.3, 2.0), (0.0, -6.0, 2.4))], lens=28)


def s_cierre(cfg, sc, dur, t):
    """t: brazalete, yo_a, yo_b (segundos)."""
    pa, pb = crack(cfg, "a"), crack(cfg, "b")
    la, lb = Vector((0.78, -6.0, 0)), Vector((-0.78, -6.0, 0))
    de_pie(pa, la, mirar_a(la, (0.25, 0.0)))
    de_pie(pb, lb, mirar_a(lb, (-0.25, 0.0)))
    br = brazalete("brazalete", (0.0, -5.35, 2.3), 1.5)
    aparecer(br, F(t["brazalete"]), 1.5)
    for f in range(1, F(dur) + 2, 4):
        key(br, f, location=(0.0, -5.35, 2.3 + 0.05 * math.sin(f / 6)), rotation_euler=(0, 0, 0.35 * math.sin(f / 7)))
    for p, sg, s in ((pa, 1, 3041), (pb, -1, 3042)):
        p.expresion(1, "feliz")
        p.mirar(F(t["brazalete"]) + 2, -0.35 * sg, 0.25)
        p.cabeza(F(t["brazalete"]) + 2, -0.3 * sg, 0.12, 0.0)
        p.expresion(F(t["brazalete"]) + 4, "sorpresa", 0.6)
        vida(p, dur, s)
    yo(pa, F(t["yo_a"]), "R")
    yo(pb, F(t["yo_b"]), "L")
    for p, f in ((pa, F(t["yo_a"])), (pb, F(t["yo_b"]))):
        p.mirar(f, 0.0, 0.0)
        p.cabeza(f, 0.0, 0.0, 0.0)
        p.expresion(f + 2, "picaro")
    estadio(cfg, brazos=0.4, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (0.0, -1.45, 2.0), (0.0, -6.0, 1.7)),
                      (F(dur), (0.0, -1.8, 2.0), (0.0, -6.0, 1.72))], lens=30)


def fila4(cfg, dur, cara, salto, sale=None):
    """Las cuatro figuras de cfg["cuatro"] en fila (las dos de A a la izquierda en cámara), separadas para que no
    se toquen ni se atraviesen al celebrar. sale: {nombre: segundo} para las que aparecen de un salto."""
    out = []
    for i, nom in enumerate(cfg["cuatro"]):
        x = (1.5 - i) * 0.92
        p = crack(cfg, nom)
        l = Vector((x, -6.0 - 0.25 * (i in (1, 2)), 0))
        y = mirar_a(l, (0.35 * x, 0.0))
        de_pie(p, l, y)
        f0 = 1
        if sale and sale.get(nom):
            f0 = F(sale[nom])
            oculto(p.root, f0)
            p.place(tuple(l), y, f0)
            aparecer(p.root, f0, p.root.scale[0])
        p.expresion(1, cara)
        if salto:
            fiesta(p, f0, F(dur) + 4, l, y, salto)
        vida(p, dur, 3061 + i)
        out.append((p, l))
    return out


def s_pareja(cfg, sc, dur, t):
    """Las dos figuras de un país juntas. t: quienes=(n1, n2), sale=(s1, s2), texto=(texto, segundo), fiesta."""
    n1, n2 = t["quienes"]
    s1, s2 = t.get("sale", (None, None))
    ff = t.get("fiesta", max(s1 or 0, s2 or 0) + 0.3)
    for nom, x, ss, sd in ((n1, 0.72, s1, 3071), (n2, -0.72, s2, 3072)):
        p = crack(cfg, nom)
        l = Vector((x, -6.0, 0))
        y = mirar_a(l, (0.3 * x, 0.0))
        de_pie(p, l, y)
        if ss:
            oculto(p.root, F(ss))
            p.place(tuple(l), y, F(ss))
            aparecer(p.root, F(ss), p.root.scale[0])
        p.expresion(1, "picaro")
        jarras(p, F((ss or 0) + 0.3))
        p.expresion(F(ff), "grito")
        fiesta(p, F(ff) + 1, F(dur) + 4, l, y, 0.15)
        vida(p, dur, sd)
    tx, tt = t.get("texto") or ("", None)
    if tx:
        n = numero("texto", tx, (0.0, -6.5, 3.25), t.get("alto", 0.5), oro_m())
        aparecer(n, F(tt))
    confeti_desde((0, -6.2, 0), 2.5, 4.0, 120, F(ff), F(dur) + 24, 331)
    estadio(cfg, brazos=0.5, botes=[(ff, 99, 0.18)])
    sg = t.get("lado", 1)
    camara(sc, "c1", [(1, (0.5 * sg, -3.0, 1.8), (0.0, -6.0, 1.45)),
                      (F(dur), (-0.2 * sg, -2.75, 1.95), (0.0, -6.0, 1.55))], lens=28)


def s_cierre4(cfg, sc, dur, t):
    """Cierre con las cuatro figuras y el brazalete encima. t: brazalete, yo (segundo en que levantan la mano)."""
    gente = fila4(cfg, dur, "feliz", 0.0)
    br = brazalete("brazalete", (0.0, -5.35, 2.5), 1.5)
    aparecer(br, F(t["brazalete"]), 1.5)
    for f in range(1, F(dur) + 2, 4):
        key(br, f, location=(0.0, -5.35, 2.5 + 0.05 * math.sin(f / 6)), rotation_euler=(0, 0, 0.35 * math.sin(f / 7)))
    for i, (p, l) in enumerate(gente):
        p.mirar(F(t["brazalete"]) + 2, 0.0, 0.35)
        p.expresion(F(t["brazalete"]) + 4, "sorpresa", 0.6)
        f = F(t["yo"]) + 3 * i
        yo(p, f, "R" if i < 2 else "L")
        p.expresion(f + 2, "picaro")
    estadio(cfg, brazos=0.4, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (0.0, 0.0, 2.1), (0.0, -6.0, 1.8)),
                      (F(dur), (0.0, -0.5, 2.1), (0.0, -6.0, 1.85))], lens=28)


def s_marcador(cfg, sc, dur, t):
    """t: rotulo, resultado, texto=(texto, segundo)."""
    marcador((0.0, -9.0, 0), 0.0, [(0.0, t["rotulo"], t["resultado"])], w=3.4, h=1.9, alto=1.2)
    if "texto" in t:
        n = numero("n_marc", t["texto"][0], (0.0, -7.4, 3.9), 0.7, oro_m())
        aparecer(n, F(t["texto"][1]))
    estadio(cfg, brazos=0.2)
    camara(sc, "c1", [(1, (0.0, -3.0, 2.3), (0.0, -9.0, 2.3)),
                      (F(dur), (0.0, -3.5, 2.4), (0.0, -9.0, 2.5))], lens=30)


def s_golpe(cfg, sc, dur, t):
    """Gancho desde el fotograma 0 (regla del 11-dic): las dos estrellas ya juntas celebrando, confeti y dato en oro
    gigante desde el primer fotograma, cámara que entra de golpe y tiembla. t: texto=(texto, alto), fiesta (segundo
    del segundo estallido, opcional)."""
    if cfg.get("cuatro"):
        fila4(cfg, dur, "grito", 0.18)
    else:
        pa, pb = crack(cfg, "a"), crack(cfg, "b")
        la, lb = Vector((0.8, -6.0, 0)), Vector((-0.8, -6.0, 0))
        ya, yb = mirar_a(la, (0.3, 0.0)), mirar_a(lb, (-0.3, 0.0))
        for p, l, y, s in ((pa, la, ya, 3051), (pb, lb, yb, 3052)):
            de_pie(p, l, y)
            p.expresion(1, "grito")
            fiesta(p, 1, F(dur) + 4, l, y, 0.18)
            vida(p, dur, s)
    tx, alto = t.get("texto", ("", 0.6))
    if tx:
        n = numero("golpe", tx, (0.0, -6.4, 3.3), alto, oro_m())
        key(n, 1, scale=(1.6, 1.6, 1.6))
        key(n, 5, scale=(0.92, 0.92, 0.92))
        key(n, 8, scale=(1, 1, 1))
    confeti_desde((0, -6.2, 0), 2.8, 4.5, 160, 1, F(dur) + 24, 377)
    if t.get("fiesta"):
        confeti_desde((0, -6.2, 0), 2.8, 4.5, 120, F(t["fiesta"]), F(dur) + 24, 388)
    estadio(cfg, brazos=0.6, botes=[(0.0, 99, 0.2)])
    d = 1.6 if cfg.get("cuatro") else 0.0              # con cuatro, más atrás para que quepan
    cm = camara(sc, "c1", [(1, (0.0, (1.2 if not d else 0.2) + d, 2.6 if not d else 2.3), (0.0, -6.0, 2.0)),
                           (7, (0.0, -2.2 + d, 2.1), (0.0, -6.0, 1.9 if d else 2.1)),
                           (F(dur), (0.0, -2.7 + d, 2.05), (0.0, -6.0, 1.95 if d else 2.15))], lens=28)
    temblor(cm, 7, 8, 0.06, 3)


TIPOS = {"gancho": s_gancho, "mapa": s_mapa, "dato": s_dato, "bloques": s_bloques, "estrella": s_estrella,
         "cierre": s_cierre, "marcador": s_marcador, "golpe": s_golpe, "pareja": s_pareja,
         "cierre4": s_cierre4}


def _tiempos(t):
    """Todos los segundos que aparecen en el dict de la escena (eventos)."""
    out = []
    if isinstance(t, bool):
        return out
    if isinstance(t, (int, float)):
        return [float(t)]
    if isinstance(t, dict):
        for v in t.values():
            out += _tiempos(v)
    elif isinstance(t, (list, tuple)):
        for v in t:
            if not isinstance(v, str):
                out += _tiempos(v)
    return out


PLANOS = [(None, 1.0), ((0.0, 0.0, 0.0), 1.55), ((1.3, 0.4, -0.5), 1.15), ((0.0, 0.3, -0.85), 1.05),
          ((-1.3, 0.4, -0.4), 1.25)]


def cortes_auto(sc, tipo, dur, t):
    """Regla del 13-dic (más dinamismo): corte de plano en cada evento de la escena y, si no, cada ~1,3 s, rotando
    entre plano base, plano corto (lente ×1,55), lateral, contrapicado y el otro lateral. La cámara sigue mirando
    a su objetivo, así que el corte cambia de ángulo sin perder la acción. En el mapa solo se cierra la lente."""
    cm = sc.camera
    if cm is None or tipo in ("golpe", "gancho"):
        return
    ev = sorted(x for x in _tiempos(t) if 0.55 < x < dur - 0.45)
    cortes = []
    for x in ev + [dur]:
        ult = cortes[-1] if cortes else 0.0
        while x - ult > 1.75:
            ult += 1.3
            cortes.append(ult)
        if x < dur and x - (cortes[-1] if cortes else 0.0) >= 0.9:
            cortes.append(x)
    if not cortes:
        return
    off = bpy.data.objects.new("c1_off", None)
    sc.collection.objects.link(off)
    cm.parent = off
    l0 = cm.data.lens
    for k, x in enumerate([0.0] + cortes):
        f = 1 if k == 0 else F(x)
        if k:
            sc.timeline_markers.new(f"corte{f}", frame=f)
        tipo_pl = PLANOS[k % len(PLANOS)] if tipo != "mapa" else (None, 1.0 + 0.3 * (k % 2))
        d, z = tipo_pl
        if tipo in ("pareja", "cierre4"):                 # varias figuras: que no se corten por los lados
            z = min(z, 1.12)
        off.location = d or (0, 0, 0)
        off.keyframe_insert("location", frame=f)
        cm.data.lens = l0 * z
        cm.data.keyframe_insert("lens", frame=f)
    from .core import all_fcurves
    for o in (off, cm.data):
        for fc in all_fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"



def main(cfg):
    if sys.argv[1] == "--comprobar":
        sys.exit(0 if comprobar(cfg) else 1)
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), cfg["rotulos"][sys.argv[3]], 24)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    _set_out(os.path.join(out, "tex_" + name))
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (540, 960)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    tipo, t = cfg["escenas"][name]
    TIPOS[tipo](cfg, sc, dur, t)
    cortes_auto(sc, tipo, dur, t)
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
