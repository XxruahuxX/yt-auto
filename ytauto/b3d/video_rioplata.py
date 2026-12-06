"""«¿Y si Argentina y Uruguay fueran un solo país?»: juntamos las dos selecciones y sumamos sus títulos.

Mismo formato que el 099 (video_iberia.py): mapa en losas con la frontera que se hunde, bloques con las copas,
el rival que se queda corto, los dos cracks juntos y el brazalete de capitán.

Escenas: gancho, mapa, mundiales (3 + 2 = 5), brasil (igualan sus 5), copas (Copa América 16 + 15 = 31 en columnas),
contra (Brasil 9), equipo (Messi 39 años y Valverde 28) y cierre.

Caricaturas (parodia) de Messi y Valverde; jugadores genéricos; trofeos estilizados (no son réplicas).

Uso: python -m ytauto.b3d.video_rioplata SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_rioplata --rotulos SALIDA_DIR ESCENA
     python -m ytauto.b3d.video_rioplata --comprobar
Guion y voz: guiones/102_argentina_uruguay.yaml (tiempos de las palabras medidos con Whisper; el vídeo
empieza cada escena 0,15 s antes de la voz)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:                         # --comprobar sin Blender
    bpy = None

# ------------------------------------------------------------------ datos (comprobados el 6-dic-2026)
# Mundiales: Argentina 1978, 1986 y 2022 (3); Uruguay 1930 y 1950 (2). Juntas 5 = Brasil (5, el que más).
# Copa América: Argentina 16 (la última, 2024), Uruguay 15 (juntas 31); Brasil 9.
# Messi nació el 24-6-1987 (39 años) y Federico Valverde el 22-7-1998 (28).
CELESTE = (116, 178, 230)
BLANCO = (248, 248, 250)
SOL = (252, 196, 30)
NEGRO = (24, 24, 28)
AMARILLO_B, AZUL_B, VERDE_B = (252, 214, 30), (20, 60, 160), (0, 140, 70)
ORO = (242, 188, 58)
RIO = [CELESTE, BLANCO, CELESTE, SOL, BLANCO, CELESTE, BLANCO, CELESTE]
ASIENTOS = ((92, 160, 220), (236, 236, 240), (92, 160, 220))

# ------------------------------------------------------------------ mapa (lon, lat) → césped
K = 0.24                                   # metros por grado de latitud
CL = math.cos(math.radians(38.0))          # y por grado de longitud, a 38° S
LON0, LAT0 = -62.6, -38.5
MAPA_Y = -6.0
Z_MAR, Z_TIERRA = 0.06, 0.14


def xy(lon, lat):
    """La cámara mira a −y: el oeste (Chile) sale a la izquierda (+x) y el norte, al fondo (−y)."""
    return (-(lon - LON0) * K * CL, MAPA_Y - (lat - LAT0) * K)


# río Uruguay, de Punta Gorda (río de la Plata) a Bella Unión (frontera con Brasil): de sur a norte
FRONTERA = [(-58.42, -33.92), (-58.30, -33.12), (-58.08, -32.32), (-57.96, -31.39), (-57.80, -30.75),
            (-57.60, -30.20)]
RESTO_AR = [(-57.60, -30.20), (-57.10, -29.75), (-56.40, -28.95), (-55.60, -28.10), (-54.60, -27.40),
            (-53.75, -26.95), (-53.65, -26.25), (-54.00, -25.75), (-54.60, -25.60), (-55.00, -26.60),
            (-55.90, -27.40), (-56.80, -27.50), (-58.60, -27.30), (-58.40, -26.60), (-58.00, -25.80),
            (-57.60, -25.30), (-60.00, -23.90), (-61.00, -23.30), (-62.30, -22.30), (-62.80, -22.00),
            (-64.30, -22.80), (-65.00, -22.10), (-65.75, -22.10), (-66.80, -22.40), (-67.20, -23.00),
            (-67.40, -24.00), (-68.40, -24.50), (-68.40, -26.20), (-68.80, -27.20), (-69.60, -28.40),
            (-70.00, -29.60), (-69.90, -31.20), (-70.10, -33.00), (-70.00, -34.30), (-70.50, -36.00),
            (-71.00, -37.00), (-71.10, -38.50), (-71.50, -40.00), (-71.80, -41.50), (-71.70, -43.00),
            (-71.70, -44.50), (-71.90, -46.00), (-72.30, -47.50), (-73.30, -49.00), (-73.20, -50.50),
            (-72.30, -51.50), (-71.90, -52.00), (-69.50, -52.15), (-68.35, -52.35),
            # costa atlántica, de sur a norte
            (-69.00, -51.70), (-69.20, -51.00), (-68.90, -50.30), (-67.90, -49.30), (-67.00, -48.50),
            (-65.90, -47.75), (-67.00, -46.80), (-67.50, -45.90), (-66.70, -45.10), (-65.50, -44.90),
            (-65.20, -44.00), (-65.00, -43.30), (-64.30, -42.90), (-63.60, -42.60), (-64.40, -42.20),
            (-65.00, -41.80), (-65.10, -40.80), (-64.60, -40.80), (-63.40, -41.10), (-62.30, -40.60),
            (-62.20, -39.60), (-62.30, -38.90), (-61.00, -38.98), (-59.70, -38.80), (-58.70, -38.60),
            (-57.55, -38.05), (-57.50, -37.30), (-56.70, -36.40), (-57.10, -36.00), (-57.40, -35.50),
            (-57.90, -34.90), (-58.35, -34.60), (-58.50, -34.25)]
COSTA_UY = [(-58.42, -33.92), (-57.85, -34.47), (-57.10, -34.45), (-56.20, -34.90), (-55.40, -34.80),
            (-54.95, -34.97), (-54.15, -34.66), (-53.75, -34.30), (-53.37, -33.75), (-53.20, -33.10),
            (-53.40, -32.60), (-54.40, -31.90), (-55.55, -30.90), (-56.47, -30.40), (-57.00, -30.15)]
FUEGO = [(-68.60, -52.65), (-68.25, -53.10), (-67.60, -53.80), (-66.50, -54.45), (-65.20, -54.65),
         (-65.40, -54.95), (-66.60, -55.05), (-68.60, -54.90)]
ARGENTINA = FRONTERA + RESTO_AR[1:]
URUGUAY = FRONTERA[::-1] + COSTA_UY
CENTRO_AR = (-64.6, -35.2)
CENTRO_UY = (-56.0, -32.75)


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
    for nom, pts in (("argentina", ARGENTINA), ("uruguay", URUGUAY), ("fuego", FUEGO)):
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
    from .famosos import MESSI, barba
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _losa, _mat, a_oro, bloque, brazalete, cambiar, de_pie, fiesta, hundir, numero, oro_m, \
        temblar, yo
    from .video_maldicion import aparecer, confeti_desde, copa_mundo, oculto, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _caja, _vacio, _alto, camara, corte, jarras, manos_cabeza, mirar_a

    vb.KITS.setdefault("arg", dict(kit=BLANCO, pantalon=NEGRO, medias=BLANCO, ribete=CELESTE,
                                   rayas=(BLANCO, CELESTE)))
    vb.KITS.setdefault("uru", dict(kit=CELESTE, pantalon=NEGRO, medias=NEGRO, ribete=BLANCO))
    vb.KITS.setdefault("bra", dict(kit=AMARILLO_B, pantalon=AZUL_B, medias=BLANCO, ribete=VERDE_B))

OUT = "/tmp"


def tablero(muro=True):
    """Mar, Argentina (celeste), Uruguay (azul claro con borde blanco) y la frontera del río Uruguay (murete)."""
    root = _vacio("tablero")
    mar = _mat("mar", (70, 150, 220), 0.3, 0.5)
    x0, x1 = xy(-50.8, 0)[0], xy(-75.0, 0)[0]
    y0, y1 = xy(0, -56.2)[1], xy(0, -20.8)[1]
    _caja("mar", ((x0 + x1) / 2, (y0 + y1) / 2, Z_MAR / 2), (abs(x1 - x0), abs(y1 - y0), Z_MAR), mar, root,
          bisel=0.04)
    # el resto de Sudamérica, en gris (Chile al oeste y Brasil, Paraguay y Bolivia al norte)
    gris = _mat("vecinos", (206, 200, 188), 0.6, 0.2)
    tierra = lambda pts: [xy(*p) for p in pts]                               # noqa: E731
    norte = [(-57.0, -30.15), (-56.47, -30.40), (-55.55, -30.90), (-54.40, -31.90), (-53.40, -32.60),
             (-53.20, -33.10), (-53.37, -33.75), (-52.6, -33.2), (-51.0, -31.8), (-51.0, -21.0), (-70.2, -21.0),
             (-70.0, -29.6), (-69.6, -28.4), (-68.8, -27.2), (-68.4, -26.2), (-68.4, -24.5), (-67.4, -24.0),
             (-67.2, -23.0), (-66.8, -22.4), (-65.75, -22.1), (-65.0, -22.1), (-64.3, -22.8), (-62.8, -22.0),
             (-62.3, -22.3), (-61.0, -23.3), (-60.0, -23.9), (-57.6, -25.3), (-58.0, -25.8), (-58.4, -26.6),
             (-58.6, -27.3), (-56.8, -27.5), (-55.9, -27.4), (-55.0, -26.6), (-54.6, -25.6), (-54.0, -25.75),
             (-53.65, -26.25), (-53.75, -26.95), (-54.6, -27.4), (-55.6, -28.1), (-56.4, -28.95), (-57.1, -29.75),
             (-57.6, -30.2)]
    _losa("norte", tierra(norte), Z_MAR, Z_TIERRA * 0.55, gris, root)
    chile = [(-70.0, -29.6), (-70.2, -21.0), (-71.2, -21.0), (-71.6, -30.0), (-71.7, -33.5), (-73.6, -37.5),
             (-73.8, -41.5), (-74.6, -45.0), (-75.0, -50.0), (-74.0, -52.8), (-71.0, -53.4), (-69.5, -52.6),
             (-69.5, -52.15), (-71.9, -52.0), (-72.3, -51.5), (-73.2, -50.5), (-73.3, -49.0), (-72.3, -47.5),
             (-71.9, -46.0), (-71.7, -44.5), (-71.7, -43.0), (-71.8, -41.5), (-71.5, -40.0), (-71.1, -38.5),
             (-71.0, -37.0), (-70.5, -36.0), (-70.0, -34.3), (-70.1, -33.0), (-69.9, -31.2)]
    _losa("chile", tierra(chile), Z_MAR, Z_TIERRA * 0.55, gris, root)
    m_ar = _mat("tierra_ar", CELESTE, 0.4, 0.5)
    m_uy = _mat("tierra_uy", (40, 90, 190), 0.4, 0.5)
    ar = _losa("argentina", tierra(ARGENTINA), Z_MAR, Z_TIERRA, m_ar, root)
    _losa("fuego", tierra(FUEGO), Z_MAR, Z_TIERRA, m_ar, ar)
    uy = _losa("uruguay", tierra(URUGUAY), Z_MAR, Z_TIERRA, m_uy, root)
    mu = None
    if muro:
        mu = _vacio("muro", parent=root)
        blanco = _mat("muro", (250, 250, 250), 0.35, 0.5)
        ps = [Vector((*xy(*p), 0)) for p in FRONTERA]
        for i in range(len(ps) - 1):
            a, b = ps[i], ps[i + 1]
            d = b - a
            _caja(f"muro{i}", (a + b) / 2 + Vector((0, 0, Z_MAR + Z_TIERRA + 0.05)), (d.length + 0.045, 0.045, 0.2),
                  blanco, mu, rot=(0, 0, math.atan2(d.y, d.x)))
    return root, ar, uy, mu, (m_ar, m_uy)


# ------------------------------------------------------------------ atrezo
def _png_rio():
    from PIL import Image, ImageDraw
    w, h = 600, 400
    im = Image.new("RGB", (w, h), BLANCO)
    d = ImageDraw.Draw(im)
    # junto al mástil: Argentina (celeste, blanco, celeste y el sol); al vuelo: Uruguay (franjas y sol)
    for k, c in enumerate((CELESTE, BLANCO, CELESTE)):
        d.rectangle((0, k * h // 3, w // 2, (k + 1) * h // 3), fill=c)
    d.ellipse((w // 4 - 30, h // 2 - 30, w // 4 + 30, h // 2 + 30), fill=SOL)
    azul = (0, 56, 168)
    for k in range(9):
        d.rectangle((w // 2, k * h // 9, w, (k + 1) * h // 9), fill=BLANCO if k % 2 == 0 else azul)
    d.rectangle((w // 2, 0, w // 2 + 130, 5 * h // 9), fill=BLANCO)
    d.ellipse((w // 2 + 35, 50, w // 2 + 95, 110), fill=SOL)
    d.line((w // 2, 0, w // 2, h), fill=(255, 255, 255), width=10)
    p = os.path.join(OUT, "bandera_rio.png")
    im.save(p)
    return p


def bandera_rio(loc, f_in, s=1.5):
    padre = _vacio("bandera_rio_esc", loc)
    padre.scale = (s, s, s)
    orig = vm._png_bandera
    vm._png_bandera = lambda clave: _png_rio()
    try:
        b = vm.bandera("bandera_rio", "rio", (0, 0, 0), f_in)
    finally:
        vm._png_bandera = orig
    b.parent = padre
    return padre


def messi():
    return _alto(MESSI("messi"), 1.70)


def valverde():
    p = Personaje("valverde", kit=CELESTE, num="15", pelo="raya", pelo_col=(44, 30, 20), piel=(228, 186, 150),
                  ojos=(70, 46, 26), pantalon=NEGRO, medias=NEGRO, ribete=BLANCO).build()
    barba(p, (52, 36, 24), grosor=0.01, densa=False)
    return _alto(p, 1.82)


def brasileno(n="brasil"):
    return vb.jugador(n, "bra", "10", pelo="rizos", pelo_col=(30, 22, 16), piel=(180, 126, 90))


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(RIO, ASIENTOS, brazos=brazos, botes=list(botes))


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


# tiempos de la voz (s desde el inicio de la escena: Whisper + 0,15)
def s_gancho(sc, dur):
    """Plano 1: suben Argentina (con Messi) y Uruguay (con Valverde). Plano 2: los dos frente a un portero que
    tiembla («daría miedo»)."""
    fc = corte(sc, 2.65)
    root, ar, uy, mu, _ = tablero()
    for o, t in ((ar, 0.15), (uy, 1.01)):
        key(o, F(t) - 1, scale=(1, 1, 0.001))
        key(o, F(t) + 4, scale=(1, 1, 1.25))
        key(o, F(t) + 8, scale=(1, 1, 1))
    key(mu, 1, scale=(1, 1, 0.001))
    key(mu, F(1.01) + 2, scale=(1, 1, 0.001))
    key(mu, F(1.01) + 8, scale=(1, 1, 1))
    key(root, fc - 1, location=(0, 0, 0))
    key(root, fc, location=(0, 0, -30))
    zt = Z_MAR + Z_TIERRA
    me, va = messi(), valverde()
    lm = Vector((*xy(*CENTRO_AR), zt))
    lv = Vector((*xy(*CENTRO_UY), zt))
    ym, yv = mirar_a(lm, (0.3, 4.0)), mirar_a(lv, (-0.3, 4.0))
    de_pie(me, lm, ym)
    de_pie(va, lv, yv)
    aparecer(me.root, F(0.15), me.root.scale[0])
    aparecer(va.root, F(1.01), va.root.scale[0])
    for p, l0, y0, otro in ((me, lm, ym, lv), (va, lv, yv, lm)):
        p.expresion(1, "feliz")
        key(p.root, F(1.6), location=l0, rotation_euler=(0, 0, y0))
        y1 = mirar_a(l0, otro)
        key(p.root, F(2.0), location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
        p.expresion(F(1.7), "picaro")
        key(p.root, fc - 1, location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
    qx = (xy(*CENTRO_AR)[0] + xy(*CENTRO_UY)[0]) / 2
    qy = MAPA_Y + 0.2
    q = numero("interroga", "?", (qx, qy, 2.0), 1.5, oro_m())
    aparecer(q, F(1.97))
    key(q, F(1.97) + 8, location=(qx, qy, 2.0))
    key(q, fc - 1, location=(qx, qy, 2.2))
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
    manos_cabeza(gk, F(3.53))
    gk.expresion(F(3.47), "sorpresa")
    gk.cabeza(F(3.53), 0.0, 0.08, 0.0)
    vida(gk, dur, 1991, skip=[(0, 3.0)])
    filas = [(me, Vector((-0.95, -8.2, 0))), (va, Vector((0.95, -8.15, 0)))]
    extras = [vb.jugador("rp1", "arg", "7", pelo="rizos", pelo_col=(30, 22, 16), piel=(214, 170, 130)),
              vb.jugador("rp2", "uru", "9", pelo="pinchos", pelo_col=(40, 28, 18), piel=(222, 178, 140))]
    filas += [(extras[0], Vector((-1.75, -8.85, 0))), (extras[1], Vector((1.75, -8.9, 0)))]
    for k, (p, l) in enumerate(filas):
        if p in extras:
            oculto(p.root, fc)
        y = mirar_a(l, (0, -10.6))
        p.place(tuple(l), y, fc)
        jarras(p, fc)
        p.expresion(fc, "picaro")
        key(p.root, F(3.25), location=l, rotation_euler=(0, 0, y))
        key(p.root, F(3.53), location=l + Vector((0, -0.18, 0)), rotation_euler=(0, 0, y))
        if p in extras:
            vida(p, dur, 1990 + k)
    vida(me, dur, 1993)
    vida(va, dur, 1994)
    estadio(brazos=0.4, botes=[(0.15, 2.5, 0.12)])
    cm = camara(sc, "c1", [(1, (0.0, -0.4, 9.6), (-0.1, -6.4, 0.3)),
                           (F(1.6), (0.0, -0.7, 9.2), (-0.1, -6.3, 0.4)),
                           (fc - 1, (0.1, -1.0, 8.8), (0.0, -6.2, 0.5)),
                           (fc, (0.0, -4.3, 2.2), (0.0, -10.6, 1.15)),
                           (F(3.47), (0.0, -4.6, 2.15), (0.0, -10.6, 1.2)),
                           (F(dur), (0.0, -5.2, 2.05), (0.0, -10.6, 1.4))], lens=30)
    lente = cm.data
    for f, v in ((fc - 1, 30.0), (fc, 30.0), (F(3.47), 30.0), (F(3.72), 44.0)):
        lente.lens = v
        lente.keyframe_insert("lens", frame=f)
    temblor(cm, F(3.53), 8, 0.05, 3)


def s_mapa(sc, dur):
    """Se hunde la frontera, las dos losas se vuelven doradas y sale la bandera de las dos."""
    root, ar, uy, mu, ms = tablero()
    hundir(mu, F(0.65), 0.32, 9)
    a_oro(ms, F(1.29), F(1.5))
    zt = Z_MAR + Z_TIERRA
    bandera_rio((*xy(-60.5, -31.0), zt), F(2.09), 1.5)
    me, va = messi(), valverde()
    lm = Vector((*xy(*CENTRO_AR), zt))
    lv = Vector((*xy(*CENTRO_UY), zt))
    ym, yv = mirar_a(lm, (0.3, 4.0)), mirar_a(lv, (-0.3, 4.0))
    for p, l, y, s in ((me, lm, ym, 1501), (va, lv, yv, 1502)):
        de_pie(p, l, y)
        p.expresion(1, "picaro")
        p.cabeza(F(0.6), 0.0, -0.12, 0.0)
        p.cabeza(F(1.2), 0.0, 0.0, 0.0)
        p.expresion(F(1.3), "feliz")
        fiesta(p, F(2.12), F(dur) + 4, l, y)
        p.expresion(F(2.12), "grito")
        vida(p, dur, s)
    estadio(brazos=0.5, botes=[(2.1, 99, 0.2)])
    camara(sc, "c1", [(1, (0.6, -0.6, 9.4), (-0.1, -6.3, 0.4)),
                      (F(dur), (-0.6, -0.9, 9.0), (-0.15, -6.2, 0.45))], lens=30)


# Mundiales: bloque de Argentina (3 copas y dos huecos) y de Uruguay (2); los jugadores, detrás
X_UY, X_AR, ANCHO_AR = 1.25, -0.25, 1.6
SLOTS = [X_AR + 0.6 - 0.3 * i for i in range(5)]           # los dos primeros (izquierda en cámara), libres
ALTO_B = 0.55
S_COPA = 0.62


def s_mundiales(sc, dur):
    _, m_ar, pl_ar = bloque("b_ar", (X_AR, -6.0, 0), ANCHO_AR, ALTO_B, CELESTE, "ARGENTINA", (30, 70, 130),
                            (255, 255, 255))
    _, _, pl_rp = bloque("b_rp", (X_AR, -6.0, -40), ANCHO_AR, ALTO_B, ORO, "ARGENTINA + URUGUAY")
    pl_rp.parent = None
    pl_rp.location = (X_AR, -6.0 + 0.354, ALTO_B * 0.55)
    cambiar(pl_ar, pl_rp, F(2.85))
    a_oro([m_ar], F(2.8), F(3.05))
    b_uy, _, _ = bloque("b_uy", (X_UY, -6.0, 0), 0.62, ALTO_B, (40, 90, 190), "URUGUAY", (20, 40, 110),
                        (255, 255, 255))
    hundir(b_uy, F(3.0), ALTO_B + 0.1, 10)
    copas = []
    for i, t in enumerate((1.51, 1.62, 1.73)):
        c = copa_mundo(f"mundo_ar{i}", (SLOTS[i + 2], -6.0, ALTO_B + 0.04), S_COPA)
        aparecer(c, F(t), S_COPA)
        copas.append(c)
    vuelan = []
    for i, t in enumerate((2.31, 2.42)):
        x = X_UY + 0.14 - 0.28 * i
        c = copa_mundo(f"mundo_uy{i}", (x, -6.0, ALTO_B + 0.04), S_COPA)
        aparecer(c, F(t), S_COPA)
        vuelan.append((c, Vector((x, -6.0, ALTO_B + 0.04)), Vector((SLOTS[1 - i], -6.0, ALTO_B + 0.04))))
    f0, f1 = F(2.6), F(3.0)
    for k, (c, p0, p1) in enumerate(vuelan):
        a, b = f0 + 2 * k, f1 + 2 * k
        for f in range(a, b + 1):
            u = (f - a) / (b - a)
            key(c, f, location=p0.lerp(p1, u) + Vector((0, 0, 0.7 * math.sin(math.pi * u))),
                rotation_euler=(0, 0, 2 * math.pi * u))
        c["lineal"] = True
        copas.insert(0, c)
    cinco = numero("cinco", "5", (0.4, -6.25, 2.1), 0.95, oro_m())
    aparecer(cinco, F(3.35))
    for i, c in enumerate(copas):
        f = F(3.38) + 2 * i
        key(c, f, scale=(S_COPA,) * 3)
        key(c, f + 3, scale=(S_COPA * 1.18,) * 3)
        key(c, f + 7, scale=(S_COPA,) * 3)
    confeti_desde((X_AR, -6.2, 0), 3.0, 4.0, 160, F(3.35), F(dur) + 24, 121)
    me, va = messi(), valverde()
    lm, lv = Vector((-0.5, -6.8, 0)), Vector((1.25, -6.75, 0))
    for p, l, s in ((me, lm, 1511), (va, lv, 1512)):
        y = mirar_a(l, (0.3, 0.0))
        de_pie(p, l, y)
        p.expresion(1, "feliz")
        fiesta(p, F(3.38), F(dur) + 4, l, y, 0.14)
        p.expresion(F(3.35), "grito")
        vida(p, dur, s)
    jarras(me, F(1.0))
    me.pose(F(1.75), shoulders=((0.05, 0.12), (-1.3, -0.5)), elbows=(-0.2, -0.1))      # señala sus copas
    me.pose(F(2.3), shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    jarras(va, F(2.0))
    va.cabeza(F(2.7), 0.3, 0.0, 0.0)
    va.cabeza(F(3.0), 0.0, 0.0, 0.0)
    estadio(brazos=0.5, botes=[(3.35, 99, 0.18)])
    camara(sc, "c1", [(1, (0.3, -1.7, 1.9), (0.3, -6.1, 1.25)),
                      (F(dur), (0.3, -2.0, 1.88), (0.3, -6.1, 1.28))], lens=28)


def _bloque5(nombre, x, col, texto, fondo, tinta, franjas=None):
    root, _, _ = bloque(nombre, (x, -6.0, 0), ANCHO_AR, ALTO_B, col, texto, fondo, tinta, franjas)
    copas = [copa_mundo(f"{nombre}_c{i}", (x + 0.6 - 0.3 * i, -6.0, ALTO_B + 0.04), S_COPA) for i in range(5)]
    return root, copas


def s_brasil(sc, dur):
    """«Igual que Brasil»: sube el bloque de Brasil con sus 5 copas, a la misma altura; un «=» entre los dos."""
    xr, xb = 0.95, -0.95
    _bloque5("b_rp", xr, ORO, "ARG + URU", (24, 30, 60), (255, 214, 80))
    b_br, copas = _bloque5("b_br", xb, AMARILLO_B, "BRASIL", (0, 110, 60), (255, 230, 60))
    key(b_br, F(0.45) - 1, location=(xb, -6.0, -ALTO_B - 0.7))
    key(b_br, F(0.45) + 6, location=(xb, -6.0, 0.03))
    key(b_br, F(0.45) + 9, location=(xb, -6.0, 0))
    for i, c in enumerate(copas):
        key(c, F(0.45) - 1, location=Vector(c.location) - Vector((0, 0, ALTO_B + 0.7)))
        key(c, F(0.45) + 6, location=Vector(c.location) + Vector((0, 0, 0.03)))
        key(c, F(0.45) + 9, location=Vector(c.location))
    ig = numero("igual", "=", (0.0, -6.0, 1.05), 0.7, oro_m())
    aparecer(ig, F(0.9))
    br = brasileno()
    pb = Vector((xb, -6.8, 0))
    yb = mirar_a(pb, (0.0, 0.0))
    de_pie(br, pb, yb)
    oculto(br.root, F(0.45))
    br.place(tuple(pb - Vector((0, 0, 1.2))), yb, F(0.45))
    br.place(tuple(pb), yb, F(0.45) + 7)
    br.expresion(1, "picaro")
    jarras(br, F(0.6))
    br.expresion(F(1.2), "sorpresa", 0.7)
    vida(br, dur, 1521)
    me, va = messi(), valverde()
    for p, l, s in ((me, Vector((0.25, -6.85, 0)), 1522), (va, Vector((1.7, -6.85, 0)), 1523)):
        y = mirar_a(l, (-0.4, 0.0))
        de_pie(p, l, y)
        p.expresion(1, "picaro")
        jarras(p, F(0.5))
        vida(p, dur, s)
    estadio(brazos=0.4)
    camara(sc, "c1", [(1, (0.0, -1.2, 1.95), (0.0, -6.2, 1.3)),
                      (F(dur), (0.0, -1.5, 1.93), (0.0, -6.2, 1.32))], lens=28)


# Copa América: columnas de altura proporcional a los títulos
H_TIT = 0.085                       # metros por título


def _columna(nombre, x, n, col, texto, fondo, tinta, f_in, ancho=0.7):
    """Columna que crece de 0 a n títulos entre f_in y f_in + 10, con su número encima. Devuelve (raíz, número)."""
    root = _vacio(nombre, (x, -6.0, 0))
    m = _mat(nombre + "_m", col, 0.35, 0.5)
    cu = _caja(nombre + "_caja", (0, 0, 0.5), (ancho, 0.7, 1.0), m, root, bisel=0.02)
    alto = n * H_TIT
    key(cu, f_in - 1, scale=(1, 1, 0.001), location=(0, 0, 0))
    key(cu, f_in + 10, scale=(1, 1, alto), location=(0, 0, alto / 2))
    cu.scale = (1, 1, 0.001)
    vi.placa(nombre + "_placa", texto, ancho * 0.9, 0.2, (0, 0.353, 0.16), fondo, tinta, root)
    nu = numero(nombre + "_n", str(n), (0, 0.0, alto + 0.42), 0.55, oro_m(), parent=root)
    aparecer(nu, f_in + 8, 1.0)
    return root, nu


def s_copas(sc, dur):
    xa, xu = 0.55, -0.55
    ca, na = _columna("col_ar", xa, 16, CELESTE, "ARGENTINA", (30, 70, 130), (255, 255, 255), F(0.75))
    cu, nu = _columna("col_uy", xu, 15, (40, 90, 190), "URUGUAY", (20, 40, 110), (255, 255, 255), F(1.87))
    # «juntas»: se acercan y en «treinta y una» salen juntas en una columna dorada de 31
    for o, x in ((ca, xa), (cu, xu)):
        key(o, F(2.43), location=(x, -6.0, 0))
        key(o, F(2.8), location=(0.0, -6.0, 0))
        key(o, F(2.8) + 1, location=(0.0, -6.0, -40))
    oro, n31 = _columna("col_rp", 0.0, 31, ORO, "ARG + URU", (24, 30, 60), (255, 214, 80), F(2.81), ancho=0.9)
    oculto(oro, F(2.81))
    key(oro, F(2.81), location=(0.0, -6.0, 0))
    confeti_desde((0, -6.2, 0), 3.0, 4.5, 160, F(3.0), F(dur) + 24, 131)
    me, va = messi(), valverde()
    for p, l, s in ((me, Vector((1.35, -6.7, 0)), 1531), (va, Vector((-1.35, -6.7, 0)), 1532)):
        y = mirar_a(l, (0.0, 0.0))
        de_pie(p, l, y)
        p.expresion(1, "feliz")
        jarras(p, F(0.6))
        fiesta(p, F(3.0), F(dur) + 4, l, y, 0.14)
        p.expresion(F(2.95), "grito")
        vida(p, dur, s)
    estadio(brazos=0.5, botes=[(3.0, 99, 0.18)])
    camara(sc, "c1", [(1, (0.0, -1.1, 2.0), (0.0, -6.2, 1.3)),
                      (F(2.4), (0.0, -1.3, 2.1), (0.0, -6.2, 1.45)),
                      (F(dur), (0.0, -1.0, 2.4), (0.0, -6.2, 1.9))], lens=26)


def s_contra(sc, dur):
    """La columna dorada de 31 y la de Brasil, que sube y se queda en 9."""
    _columna("col_rp", 0.6, 31, ORO, "ARG + URU", (24, 30, 60), (255, 214, 80), -20, ancho=0.9)
    _columna("col_br", -0.7, 9, AMARILLO_B, "BRASIL", (0, 110, 60), (255, 230, 60), F(0.4))
    co = vi.corona("corona", (0.6, -6.0, 31 * H_TIT + 1.05), 1.0)
    aparecer(co, F(1.75), 1.0)
    br = brasileno()
    pb = Vector((-0.75, -6.75, 0))
    yb = mirar_a(pb, (0.0, 0.0))
    de_pie(br, pb, yb)
    br.expresion(1, "picaro")
    jarras(br, F(0.4))
    br.expresion(F(1.75), "triste")
    br.reposo(F(1.85))
    br.cabeza(F(1.9), 0.0, -0.35, 0.0)
    vida(br, dur, 1541)
    me = messi()
    l = Vector((1.35, -6.75, 0))
    de_pie(me, l, mirar_a(l, (0.3, 0.0)))
    me.expresion(1, "feliz")
    jarras(me, F(0.5))
    me.expresion(F(1.75), "picaro")
    vida(me, dur, 1542)
    estadio(brazos=0.4)
    camara(sc, "c1", [(1, (0.0, -1.2, 2.2), (0.0, -6.2, 1.6)),
                      (F(dur), (0.0, -1.4, 2.25), (0.0, -6.2, 1.65))], lens=26)


def s_equipo(sc, dur):
    me, va = messi(), valverde()
    lm, lv = Vector((0.85, -6.0, 0)), Vector((-0.85, -6.0, 0))
    de_pie(me, lm, mirar_a(lm, (0.3, 0.0)))
    de_pie(va, lv, mirar_a(lv, (-0.3, 0.0)))
    me.expresion(1, "picaro")
    jarras(me, F(0.85))
    key(me.root, F(1.3), location=lm)
    key(me.root, F(1.45), location=lm + Vector((0, 0, 0.22)))
    key(me.root, F(1.62), location=lm)
    me.expresion(F(1.35), "feliz")
    vida(me, dur, 1551)
    va.expresion(1, "feliz")
    from .escenario import balon
    b = balon((-0.62, -5.72, 0.11))
    va.pose(F(2.35), hips=(0.0, -0.35), knees=(0.05, 0.25), shoulders=((0.1, 0.35), (0.1, -0.35)),
            elbows=(-0.3, -0.3))
    va.pose(F(2.65), hips=(0.0, 0.0), knees=(0.05, 0.05), shoulders=((0.05, 0.12), (0.05, -0.12)),
            elbows=(-0.2, -0.2))
    key(b, F(2.35), location=(-0.62, -5.72, 0.11), rotation_euler=(0, 0, 0))
    key(b, F(2.65), location=(-0.66, -5.6, 0.11), rotation_euler=(-1.2, 0, 0))
    va.pose(F(3.03), shoulders=((0.05, 0.12), (-1.9, -0.9)), elbows=(-0.2, -0.3))
    va.expresion(F(3.03), "picaro")
    vida(va, dur, 1552)
    m = oro_m()
    n39 = numero("n39", "39", (0.85, -6.0, 2.85), 0.62, m)
    aparecer(n39, F(1.41))
    n28 = numero("n28", "28", (-0.85, -6.0, 2.95), 0.62, m)
    aparecer(n28, F(3.03))
    estadio(brazos=0.4)
    camara(sc, "c1", [(1, (1.05, -2.4, 1.9), (0.85, -6.0, 1.9)),
                      (F(1.9), (0.95, -2.6, 1.95), (0.8, -6.0, 1.95)),
                      (F(2.3), (-0.85, -2.6, 2.0), (-0.85, -6.0, 2.0)),
                      (F(3.2), (-0.8, -2.5, 2.0), (-0.8, -6.0, 2.0)),
                      (F(dur), (0.0, -1.2, 2.2), (0.0, -6.0, 1.8))], lens=30)


def s_cierre(sc, dur):
    me, va = messi(), valverde()
    lm, lv = Vector((0.78, -6.0, 0)), Vector((-0.78, -6.0, 0))
    de_pie(me, lm, mirar_a(lm, (0.25, 0.0)))
    de_pie(va, lv, mirar_a(lv, (-0.25, 0.0)))
    br = brazalete("brazalete", (0.0, -5.35, 2.2), 1.5)
    aparecer(br, F(0.69), 1.5)
    for f in range(1, F(dur) + 2, 4):
        key(br, f, location=(0.0, -5.35, 2.2 + 0.05 * math.sin(f / 6)), rotation_euler=(0, 0, 0.35 * math.sin(f / 7)))
    for p, sg, s in ((me, 1, 1561), (va, -1, 1562)):
        p.expresion(1, "feliz")
        p.mirar(F(0.8), -0.35 * sg, 0.25)
        p.cabeza(F(0.8), -0.3 * sg, 0.12, 0.0)
        p.expresion(F(0.9), "sorpresa", 0.6)
        vida(p, dur, s)
    yo(me, F(1.27), "R")
    yo(va, F(1.45), "L")
    me.mirar(F(1.27), 0.0, 0.0)
    me.cabeza(F(1.27), 0.0, 0.0, 0.0)
    me.expresion(F(1.32), "picaro")
    va.mirar(F(1.45), 0.0, 0.0)
    va.cabeza(F(1.45), 0.0, 0.0, 0.0)
    va.expresion(F(1.5), "picaro")
    estadio(brazos=0.4, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (0.0, -1.55, 1.9), (0.0, -6.0, 1.62)),
                      (F(dur), (0.0, -1.9, 1.9), (0.0, -6.0, 1.64))], lens=30)


ESCENAS = {"gancho": s_gancho, "mapa": s_mapa, "mundiales": s_mundiales, "brasil": s_brasil, "copas": s_copas,
           "contra": s_contra, "equipo": s_equipo, "cierre": s_cierre}

# rótulos grandes de cada escena: [(texto, color, entra, sale)]
ROTULOS = {
    "gancho": [("¿ARGENTINA + URUGUAY?", "amarillo", 0.15, 2.6), ("DARÍA MIEDO", "rojo", 3.47, None)],
    "mapa": [("SIN FRONTERA", "blanco", 0.6, 1.25), ("UN PAÍS", "amarillo", 1.27, 2.05),
             ("UNA SELECCIÓN", "amarillo", 2.07, None)],
    "mundiales": [("ARGENTINA: 3", "blanco", 1.45, 2.25), ("URUGUAY: 2", "blanco", 2.27, 3.3),
                  ("¡5 MUNDIALES!", "amarillo", 3.33, None)],
    "brasil": [("= BRASIL", "verde", 0.4, None)],
    "copas": [("COPA AMÉRICA", "blanco", 0.1, 0.72), ("16 + 15", "amarillo", 0.74, 2.75),
              ("¡31!", "amarillo", 2.79, None)],
    "contra": [("BRASIL: 9", "verde", 0.12, None)],
    "equipo": [("MESSI", "blanco", 0.85, 2.3), ("VALVERDE", "amarillo", 2.35, None)],
    "cierre": [("¿CAPITÁN?", "amarillo", 0.65, 1.25), ("¿MESSI O VALVERDE?", "verde", 1.27, None)],
}


def main():
    if sys.argv[1] == "--comprobar":
        sys.exit(0 if comprobar() else 1)
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], FPS)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    _set_out(os.path.join(out, "tex_" + name))       # texturas por escena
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
