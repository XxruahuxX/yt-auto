"""«¿Y si Inglaterra y Escocia fueran un solo país?»: juntamos las dos selecciones.

Mismo formato que el 099/102 (video_rioplata.py): mapa en losas con la frontera que se hunde, el primer partido
internacional (1872, 0-0), el bloque de Mundiales (Inglaterra 1, Escocia 0), los dos cracks y el brazalete.

Escenas: gancho, mapa, historia (1872), empate (0-0), mundiales, kane, mctominay y cierre.

Caricaturas (parodia) de Kane y McTominay; jugadores genéricos; trofeos estilizados; sin escudos.

Uso: python -m ytauto.b3d.video_britania SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_britania --rotulos SALIDA_DIR ESCENA
     python -m ytauto.b3d.video_britania --comprobar
Guion y voz: guiones/105_inglaterra_escocia.yaml (tiempos medidos con Whisper; +0,15 s)."""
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
# 30-11-1872, Hamilton Crescent (Glasgow): Escocia 0-0 Inglaterra, primer partido oficial entre selecciones (FIFA).
# Mundiales: Inglaterra 1 (1966), Escocia 0. Kane: máximo goleador de la historia de Inglaterra. McTominay: MVP de la
# Serie A 2024-25 con el Nápoles.
BLANCO = (246, 246, 250)
MARINO = (24, 30, 72)
ROJO = (206, 17, 36)
AZUL_E = (0, 94, 184)
ORO = (242, 188, 58)
HINCHAS = [BLANCO, ROJO, AZUL_E, MARINO, BLANCO, AZUL_E]
ASIENTOS = ((30, 50, 120), (232, 232, 236), (170, 24, 40))

# ------------------------------------------------------------------ mapa (lon, lat) → césped
K = 0.9                                    # metros por grado de latitud
CL = math.cos(math.radians(54.5))
LON0, LAT0 = -2.6, 54.4
MAPA_Y = -6.0
Z_MAR, Z_TIERRA = 0.06, 0.14


def xy(lon, lat):
    """La cámara mira a −y: el oeste sale a la izquierda (+x) y el norte, al fondo (−y)."""
    return (-(lon - LON0) * K * CL, MAPA_Y - (lat - LAT0) * K)


# frontera, del golfo de Solway (oeste) a Berwick (este)
FRONTERA = [(-3.05, 54.98), (-2.70, 55.30), (-2.30, 55.65), (-2.03, 55.81)]
COSTA_EN = [(-1.60, 55.60), (-1.45, 55.00), (-1.15, 54.60), (-0.50, 54.45), (-0.10, 54.10), (0.10, 53.60),
            (0.35, 53.10), (0.80, 52.95), (1.70, 52.70), (1.75, 52.30), (1.50, 51.95), (0.90, 51.60), (1.40, 51.35),
            (1.00, 51.00), (0.30, 50.75), (-0.80, 50.75), (-1.90, 50.65), (-3.00, 50.65), (-3.50, 50.35),
            (-4.20, 50.35), (-5.10, 50.00), (-5.70, 50.05), (-5.00, 50.50), (-4.50, 50.95), (-3.50, 51.20),
            (-2.70, 51.50)]
GALES_BORDE = [(-2.70, 51.50), (-2.65, 51.80), (-3.05, 52.10), (-3.00, 52.60), (-3.10, 52.95), (-3.00, 53.25)]
COSTA_EN_NO = [(-3.05, 53.40), (-2.95, 53.90), (-3.20, 54.10), (-3.60, 54.50), (-3.40, 54.85)]
COSTA_GALES = [(-3.00, 53.25), (-4.40, 53.20), (-4.75, 52.80), (-4.20, 52.90), (-4.10, 52.50), (-5.00, 52.00),
               (-5.20, 51.70), (-4.30, 51.65), (-3.20, 51.40)]
COSTA_SC = [(-2.10, 55.90), (-2.60, 56.00), (-2.80, 56.35), (-2.50, 56.60), (-2.10, 57.10), (-1.80, 57.60),
            (-3.00, 57.70), (-4.10, 57.60), (-3.90, 57.85), (-3.10, 58.30), (-3.00, 58.65), (-4.00, 58.55),
            (-5.00, 58.60), (-5.10, 58.30), (-5.80, 57.85), (-5.70, 57.20), (-6.20, 56.70), (-5.60, 56.30),
            (-5.80, 55.80), (-5.60, 55.30), (-4.95, 55.75), (-4.85, 55.30), (-5.15, 54.85), (-4.90, 54.65),
            (-4.40, 54.75), (-3.60, 54.95)]
INGLATERRA = FRONTERA + COSTA_EN + GALES_BORDE[1:] + COSTA_EN_NO
GALES = GALES_BORDE[::-1] + COSTA_GALES[::-1][:-1]
ESCOCIA = FRONTERA + COSTA_SC
CENTRO_EN = (-1.6, 52.6)
CENTRO_SC = (-4.0, 56.9)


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


def comprobar():
    ok = True
    for nom, pts in (("inglaterra", INGLATERRA), ("escocia", ESCOCIA), ("gales", GALES)):
        s, ij = simple(pts)
        print(nom, len(pts), "ok" if s else f"se cruza en {ij}")
        ok &= s
    return ok


if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .famosos import KANE
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _losa, _mat, a_oro, bloque, brazalete, cambiar, de_pie, fiesta, hundir, numero, oro_m, \
        temblar, yo
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, oculto, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _caja, _vacio, _alto, camara, corte, jarras, manos_cabeza, marcador, mirar_a

    vb.KITS.setdefault("eng", dict(kit=BLANCO, pantalon=MARINO, medias=BLANCO, ribete=ROJO))
    vb.KITS.setdefault("sco", dict(kit=MARINO, pantalon=BLANCO, medias=MARINO, ribete=BLANCO))

OUT = "/tmp"


def tablero(muro=True):
    """Mar, Inglaterra (blanco con borde rojo), Escocia (azul), Gales en gris y la frontera (murete)."""
    root = _vacio("tablero")
    mar = _mat("mar", (70, 150, 220), 0.3, 0.5)
    x0, x1 = xy(2.4, 0)[0], xy(-8.2, 0)[0]
    y0, y1 = xy(0, 49.4)[1], xy(0, 59.4)[1]
    _caja("mar", ((x0 + x1) / 2, (y0 + y1) / 2, Z_MAR / 2), (abs(x1 - x0), abs(y1 - y0), Z_MAR), mar, root,
          bisel=0.04)
    tierra = lambda pts: [xy(*p) for p in pts]                               # noqa: E731
    gris = _mat("vecinos", (206, 200, 188), 0.6, 0.2)
    _losa("gales", tierra(GALES), Z_MAR, Z_TIERRA * 0.55, gris, root)
    m_en = _mat("tierra_en", (236, 236, 240), 0.4, 0.5)
    m_sc = _mat("tierra_sc", AZUL_E, 0.4, 0.5)
    en = _losa("inglaterra", tierra(INGLATERRA), Z_MAR, Z_TIERRA, m_en, root)
    sc = _losa("escocia", tierra(ESCOCIA), Z_MAR, Z_TIERRA, m_sc, root)
    mu = None
    if muro:
        mu = _vacio("muro", parent=root)
        rojo = _mat("muro", (250, 250, 250), 0.35, 0.5)
        ps = [Vector((*xy(*p), 0)) for p in FRONTERA]
        for i in range(len(ps) - 1):
            a, b = ps[i], ps[i + 1]
            d = b - a
            _caja(f"muro{i}", (a + b) / 2 + Vector((0, 0, Z_MAR + Z_TIERRA + 0.05)), (d.length + 0.045, 0.045, 0.2),
                  rojo, mu, rot=(0, 0, math.atan2(d.y, d.x)))
    return root, en, sc, mu, (m_en, m_sc)


def _png_union():
    """Bandera inventada: la cruz de San Jorge junto al mástil y el aspa de San Andrés al vuelo."""
    from PIL import Image, ImageDraw
    w, h = 600, 400
    im = Image.new("RGB", (w, h), BLANCO)
    d = ImageDraw.Draw(im)
    t = h // 6
    d.rectangle((0, (h - t) // 2, w // 2, (h + t) // 2), fill=ROJO)
    d.rectangle((w // 4 - t // 2, 0, w // 4 + t // 2, h), fill=ROJO)
    d.rectangle((w // 2, 0, w, h), fill=AZUL_E)
    d.line((w // 2, 0, w, h), fill=(255, 255, 255), width=t)
    d.line((w // 2, h, w, 0), fill=(255, 255, 255), width=t)
    p = os.path.join(OUT, "bandera_union.png")
    im.save(p)
    return p


def bandera_union(loc, f_in, s=1.5):
    padre = _vacio("bandera_union_esc", loc)
    padre.scale = (s, s, s)
    orig = vm._png_bandera
    vm._png_bandera = lambda clave: _png_union()
    try:
        b = vm.bandera("bandera_union", "union", (0, 0, 0), f_in)
    finally:
        vm._png_bandera = orig
    b.parent = padre
    return padre


def kane():
    return _alto(KANE("kane"), 1.88)


def mctominay():
    p = Personaje("mctominay", kit=MARINO, num="4", pelo="raya", pelo_col=(60, 40, 26), piel=(244, 204, 176),
                  ojos=(70, 90, 110), pantalon=BLANCO, medias=MARINO, ribete=BLANCO).build()
    return _alto(p, 1.91)


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


# ------------------------------------------------------------------ escenas (tiempos: Whisper + 0,15)
def s_gancho(sc, dur):
    """Plano 1: suben Inglaterra (con Kane) y Escocia (con McTominay). Plano 2: los dos frente a un portero que
    tiembla («daría miedo»)."""
    fc = corte(sc, 3.35)
    root, en, sco, mu, _ = tablero()
    for o, t in ((en, 0.45), (sco, 1.11)):
        key(o, F(t) - 1, scale=(1, 1, 0.001))
        key(o, F(t) + 4, scale=(1, 1, 1.25))
        key(o, F(t) + 8, scale=(1, 1, 1))
    key(mu, 1, scale=(1, 1, 0.001))
    key(mu, F(1.11) + 2, scale=(1, 1, 0.001))
    key(mu, F(1.11) + 8, scale=(1, 1, 1))
    key(root, fc - 1, location=(0, 0, 0))
    key(root, fc, location=(0, 0, -30))
    zt = Z_MAR + Z_TIERRA
    ka, mc = kane(), mctominay()
    lk = Vector((*xy(*CENTRO_EN), zt))
    lm = Vector((*xy(*CENTRO_SC), zt))
    yk, ym = mirar_a(lk, (0.3, 4.0)), mirar_a(lm, (-0.3, 4.0))
    de_pie(ka, lk, yk)
    de_pie(mc, lm, ym)
    aparecer(ka.root, F(0.45), ka.root.scale[0])
    aparecer(mc.root, F(1.11), mc.root.scale[0])
    for p, l0, y0, otro in ((ka, lk, yk, lm), (mc, lm, ym, lk)):
        p.expresion(1, "feliz")
        key(p.root, F(1.7), location=l0, rotation_euler=(0, 0, y0))
        y1 = mirar_a(l0, otro)
        key(p.root, F(2.2), location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
        p.expresion(F(1.8), "picaro")
        key(p.root, fc - 1, location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
    qx = (lk.x + lm.x) / 2
    qy = (lk.y + lm.y) / 2
    q = numero("interroga", "?", (qx + 1.2, qy, 2.0), 1.5, oro_m())
    aparecer(q, F(2.63))
    key(q, F(2.63) + 8, location=(qx + 1.2, qy, 2.0))
    key(q, fc - 1, location=(qx + 1.2, qy, 2.2))
    key(q, fc, location=(qx, qy, -30))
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
    manos_cabeza(gk, F(4.81))
    gk.expresion(F(4.75), "sorpresa")
    gk.cabeza(F(4.81), 0.0, 0.08, 0.0)
    vida(gk, dur, 2991, skip=[(0, 4.2)])
    filas = [(ka, Vector((-0.95, -8.2, 0))), (mc, Vector((0.95, -8.15, 0)))]
    extras = [vb.jugador("en1", "eng", "7", pelo="rapado", pelo_col=(30, 22, 16), piel=(150, 100, 70)),
              vb.jugador("sc1", "sco", "11", pelo="pinchos", pelo_col=(170, 80, 40), piel=(244, 206, 180))]
    filas += [(extras[0], Vector((-1.75, -8.85, 0))), (extras[1], Vector((1.75, -8.9, 0)))]
    for k, (p, l) in enumerate(filas):
        if p in extras:
            oculto(p.root, fc)
        y = mirar_a(l, (0, -10.6))
        p.place(tuple(l), y, fc)
        jarras(p, fc)
        p.expresion(fc, "picaro")
        key(p.root, F(4.5), location=l, rotation_euler=(0, 0, y))
        key(p.root, F(4.81), location=l + Vector((0, -0.18, 0)), rotation_euler=(0, 0, y))
        if p in extras:
            vida(p, dur, 2990 + k)
    vida(ka, dur, 2993)
    vida(mc, dur, 2994)
    estadio(brazos=0.4, botes=[(0.45, 3.3, 0.12)])
    c0 = Vector((*xy(-2.8, 54.6), 0.3))
    cm = camara(sc, "c1", [(1, (c0.x, c0.y + 6.0, 9.6), tuple(c0)),
                           (F(2.0), (c0.x, c0.y + 5.7, 9.2), tuple(c0 + Vector((0, 0, 0.1)))),
                           (fc - 1, (c0.x + 0.1, c0.y + 5.3, 8.8), tuple(c0 + Vector((0, 0.1, 0.2)))),
                           (fc, (0.0, -4.3, 2.2), (0.0, -10.6, 1.15)),
                           (F(4.75), (0.0, -4.6, 2.15), (0.0, -10.6, 1.2)),
                           (F(dur), (0.0, -5.2, 2.05), (0.0, -10.6, 1.4))], lens=30)
    lente = cm.data
    for f, v in ((fc - 1, 30.0), (fc, 30.0), (F(4.75), 30.0), (F(5.0), 44.0)):
        lente.lens = v
        lente.keyframe_insert("lens", frame=f)
    temblor(cm, F(4.81), 8, 0.05, 3)


def s_mapa(sc, dur):
    root, en, sco, mu, ms = tablero()
    hundir(mu, F(0.95), 0.32, 9)
    a_oro(ms, F(1.57), F(1.8))
    zt = Z_MAR + Z_TIERRA
    bandera_union((*xy(0.6, 55.6), zt), F(2.01), 1.5)
    ka, mc = kane(), mctominay()
    lk = Vector((*xy(*CENTRO_EN), zt))
    lm = Vector((*xy(*CENTRO_SC), zt))
    for p, l, s in ((ka, lk, 2995), (mc, lm, 2996)):
        y = mirar_a(l, (Vector(l).x * 0.3, 4.0))
        de_pie(p, l, y)
        p.expresion(1, "picaro")
        p.cabeza(F(0.9), 0.0, -0.12, 0.0)
        p.cabeza(F(1.5), 0.0, 0.0, 0.0)
        p.expresion(F(1.6), "feliz")
        fiesta(p, F(2.05), F(dur) + 4, l, y)
        p.expresion(F(2.05), "grito")
        vida(p, dur, s)
    estadio(brazos=0.5, botes=[(2.0, 99, 0.2)])
    c0 = Vector((*xy(-2.8, 54.6), 0.3))
    camara(sc, "c1", [(1, (c0.x + 0.5, c0.y + 5.7, 9.2), tuple(c0)),
                      (F(dur), (c0.x - 0.5, c0.y + 5.4, 8.8), tuple(c0 + Vector((0, 0.1, 0.1))))], lens=30)


def s_historia(sc, dur):
    """Dos jugadores «de 1872» (generales, con gorra y pantalón largo) frente a frente y el «1872» en oro."""
    from .famosos import pantalon_largo, gorra
    a = vb.jugador("ing1872", "eng", "", pelo="raya", pelo_col=(120, 80, 40), piel=(244, 206, 180))
    b = vb.jugador("esc1872", "sco", "", pelo="raya", pelo_col=(80, 50, 30), piel=(240, 200, 170))
    gorra(a, (236, 236, 240), (236, 236, 240))
    gorra(b, (180, 30, 50), (180, 30, 50))
    pantalon_largo(a)
    pantalon_largo(b)
    la, lb = Vector((0.75, -6.0, 0)), Vector((-0.75, -6.0, 0))
    de_pie(a, la, mirar_a(la, lb))
    de_pie(b, lb, mirar_a(lb, la))
    from .escenario import balon
    bal = balon((0.0, -6.0, 0.11))
    for p, s in ((a, 3001), (b, 3002)):
        p.expresion(1, "picaro")
        jarras(p, F(0.5))
        vida(p, dur, s)
    a.cabeza(F(2.4), 0.6, 0.0, 0.0)
    b.cabeza(F(2.4), -0.6, 0.0, 0.0)
    n = numero("n1872", "1872", (0.0, -6.6, 2.75), 0.62, oro_m())
    aparecer(n, F(3.19))
    a.expresion(F(3.2), "feliz")
    b.expresion(F(3.2), "feliz")
    key(bal, 1, location=(0, -6.0, 0.11))
    estadio(brazos=0.35, botes=[(3.2, 99, 0.12)])
    camara(sc, "c1", [(1, (0.0, -1.0, 1.5), (0.0, -6.0, 1.3)),
                      (F(dur), (0.0, -1.5, 1.7), (0.0, -6.0, 1.75))], lens=26)


def s_empate(sc, dur):
    marcador((0.0, -9.0, 0), 0.0, [(0.0, "ESCOCIA - INGLATERRA", "0 - 0")], w=3.4, h=1.9, alto=1.2)
    n = numero("n00", "0-0", (0.0, -7.4, 3.9), 0.7, oro_m())
    aparecer(n, F(0.73))
    estadio(brazos=0.2)
    camara(sc, "c1", [(1, (0.0, -3.0, 2.3), (0.0, -9.0, 2.3)),
                      (F(dur), (0.0, -3.5, 2.4), (0.0, -9.0, 2.5))], lens=30)


ALTO_B = 0.55
S_COPA = 0.62


def s_mundiales(sc, dur):
    """Bloque de Inglaterra con 1 copa (1966) y bloque de Escocia vacío."""
    xe, xs = 0.75, -0.75
    bloque("b_en", (xe, -6.0, 0), 1.0, ALTO_B, (236, 236, 240), "INGLATERRA", (24, 30, 72), (255, 255, 255))
    bloque("b_sc", (xs, -6.0, 0), 1.0, ALTO_B, AZUL_E, "ESCOCIA", (20, 40, 110), (255, 255, 255))
    c = copa_mundo("mundo_en", (xe, -6.0, ALTO_B + 0.04), S_COPA)
    aparecer(c, F(1.97), S_COPA)
    n = numero("n1966", "1966", (xe, -6.1, 1.85), 0.32, oro_m())
    aparecer(n, F(2.75))
    cero = numero("n0", "0", (xs, -6.1, 1.2), 0.5, _mat("gris_m", (200, 200, 205), 0.4, 0.2))
    aparecer(cero, F(5.05))
    ka, mc = kane(), mctominay()
    lk, lm = Vector((1.55, -6.6, 0)), Vector((-1.55, -6.6, 0))
    for p, l, s in ((ka, lk, 3011), (mc, lm, 3012)):
        de_pie(p, l, mirar_a(l, (0.0, 0.0)))
        p.expresion(1, "feliz")
        jarras(p, F(0.6))
        vida(p, dur, s)
    ka.expresion(F(2.0), "grito")
    ka.pose(F(2.05), shoulders=((-2.6, 0.5), (-2.6, -0.5)), elbows=(-0.2, -0.2))
    ka.reposo(F(3.6))
    ka.expresion(F(3.6), "picaro")
    mc.expresion(F(5.05), "triste")
    mc.cabeza(F(5.1), 0.0, -0.3, 0.0)
    estadio(brazos=0.4, botes=[(2.0, 3.4, 0.14)])
    camara(sc, "c1", [(1, (0.0, -1.5, 1.95), (0.0, -6.2, 1.3)),
                      (F(4.3), (0.3, -1.7, 1.9), (0.3, -6.2, 1.3)),
                      (F(dur), (-0.4, -2.0, 1.85), (-0.5, -6.2, 1.25))], lens=28)


def s_kane(sc, dur):
    """Kane solo, con una corona y el «Nº1» dorado (máximo goleador de la historia de Inglaterra)."""
    ka = kane()
    l = Vector((0.0, -6.0, 0))
    de_pie(ka, l, mirar_a(l, (0.0, 0.0)))
    ka.expresion(1, "picaro")
    jarras(ka, F(0.4))
    from .escenario import balon
    b = balon((0.35, -5.6, 0.11))
    ka.pose(F(1.13), shoulders=((0.05, 0.12), (-2.7, -0.3)), elbows=(-0.2, -0.1))
    ka.expresion(F(1.15), "feliz")
    n = numero("n1", "Nº1", (0.0, -6.5, 3.25), 0.55, oro_m())
    aparecer(n, F(1.75))
    co = vi.corona("corona", (0.0, -6.0, 2.3), 0.55)
    aparecer(co, F(1.75), 0.55)
    confeti_desde((0, -6.2, 0), 2.5, 4.0, 120, F(1.8), F(dur) + 24, 301)
    key(b, 1, location=(0.35, -5.6, 0.11))
    vida(ka, dur, 3021)
    estadio(brazos=0.5, botes=[(1.8, 99, 0.18)])
    camara(sc, "c1", [(1, (0.4, -3.0, 1.7), (0.0, -6.0, 1.75)),
                      (F(dur), (0.0, -2.3, 2.0), (0.0, -6.0, 2.4))], lens=28)


def s_mctominay(sc, dur):
    """McTominay aparece de un salto y sale «MVP» en oro."""
    mc = mctominay()
    l = Vector((0.0, -6.0, 0))
    y = mirar_a(l, (0.0, 0.0))
    de_pie(mc, l, y)
    oculto(mc.root, F(0.77))
    mc.place(tuple(l), y, F(0.77))
    aparecer(mc.root, F(0.77), mc.root.scale[0])
    mc.expresion(1, "picaro")
    jarras(mc, F(1.0))
    m = numero("mvp", "MVP", (0.0, -6.5, 3.3), 0.6, oro_m())
    aparecer(m, F(1.95))
    mc.expresion(F(1.95), "grito")
    fiesta(mc, F(2.0), F(dur) + 4, l, y, 0.16)
    confeti_desde((0, -6.2, 0), 2.5, 4.0, 120, F(2.0), F(dur) + 24, 311)
    vida(mc, dur, 3031)
    estadio(brazos=0.5, botes=[(2.0, 99, 0.18)])
    camara(sc, "c1", [(1, (-0.4, -3.0, 1.75), (0.0, -6.0, 1.8)),
                      (F(dur), (0.0, -2.3, 2.0), (0.0, -6.0, 2.4))], lens=28)


def s_cierre(sc, dur):
    ka, mc = kane(), mctominay()
    lk, lm = Vector((0.78, -6.0, 0)), Vector((-0.78, -6.0, 0))
    de_pie(ka, lk, mirar_a(lk, (0.25, 0.0)))
    de_pie(mc, lm, mirar_a(lm, (-0.25, 0.0)))
    br = brazalete("brazalete", (0.0, -5.35, 2.3), 1.5)
    aparecer(br, F(0.65), 1.5)
    for f in range(1, F(dur) + 2, 4):
        key(br, f, location=(0.0, -5.35, 2.3 + 0.05 * math.sin(f / 6)), rotation_euler=(0, 0, 0.35 * math.sin(f / 7)))
    for p, sg, s in ((ka, 1, 3041), (mc, -1, 3042)):
        p.expresion(1, "feliz")
        p.mirar(F(0.75), -0.35 * sg, 0.25)
        p.cabeza(F(0.75), -0.3 * sg, 0.12, 0.0)
        p.expresion(F(0.85), "sorpresa", 0.6)
        vida(p, dur, s)
    yo(ka, F(1.2), "R")
    yo(mc, F(1.4), "L")
    for p, f in ((ka, F(1.2)), (mc, F(1.4))):
        p.mirar(f, 0.0, 0.0)
        p.cabeza(f, 0.0, 0.0, 0.0)
        p.expresion(f + 2, "picaro")
    estadio(brazos=0.4, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (0.0, -1.45, 2.0), (0.0, -6.0, 1.7)),
                      (F(dur), (0.0, -1.8, 2.0), (0.0, -6.0, 1.72))], lens=30)


ESCENAS = {"gancho": s_gancho, "mapa": s_mapa, "historia": s_historia, "empate": s_empate,
           "mundiales": s_mundiales, "kane": s_kane, "mctominay": s_mctominay, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("¿INGLATERRA + ESCOCIA?", "amarillo", 0.45, 3.3), ("DARÍA MIEDO", "rojo", 4.75, None)],
    "mapa": [("SIN FRONTERA", "blanco", 0.9, 1.55), ("UN PAÍS", "amarillo", 1.57, 2.0),
             ("UNA SELECCIÓN", "amarillo", 2.01, None)],
    "historia": [("EL PRIMER PARTIDO", "blanco", 0.85, 3.1), ("1872", "amarillo", 3.15, None)],
    "empate": [("0-0", "amarillo", 0.7, None)],
    "mundiales": [("INGLATERRA: 1", "blanco", 1.95, 4.4), ("ESCOCIA: 0", "rojo", 4.45, None)],
    "kane": [("KANE", "blanco", 1.1, 1.7), ("MÁXIMO GOLEADOR", "amarillo", 1.75, None)],
    "mctominay": [("McTOMINAY", "blanco", 0.75, 1.9), ("MVP SERIE A", "amarillo", 1.95, None)],
    "cierre": [("¿CAPITÁN?", "amarillo", 0.6, 1.15), ("¿KANE O McTOMINAY?", "verde", 1.2, None)],
}


def main():
    if sys.argv[1] == "--comprobar":
        sys.exit(0 if comprobar() else 1)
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
