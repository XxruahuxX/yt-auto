"""151 «Messi vs Cristiano: goles sin penaltis» (plantilla video_unpais.py, sin mapa).

Cada crack va subido a una columna a escala (1,6 mm por gol); el tramo de penaltis es la parte roja de arriba. Al
quitarlo sale disparado, los dos caen a su nueva altura y la corona cambia de cabeza («columnas», 27-dic).

Datos (CADUCAN: revisar el día de la voz y antes de publicar): a 27-dic-2026, goles
oficiales Cristiano 992 y Messi 937; de penalti (sin tandas) Cristiano 186 y Messi 115 -> sin penaltis Messi 822 y
Cristiano 806. Las cifras están en CIFRAS: si cambian, se cambian ahí y en el guion (y se rehace la voz).
Tiempos medidos con Whisper sobre la voz del 27-dic.
Guion y voz: guiones/151_sin_penaltis.yaml."""
from .video_rioplata import ARGENTINA
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  (planos suaves en «bloques» y «cierre»)
from . import video_unpais as U

Vector = getattr(U, "Vector", None)

CELESTE, BLANCO, NEGRO, ROJ_P, VERDE_P, AMA = (120, 185, 235), (245, 245, 250), (22, 22, 30), (200, 16, 46), \
    (0, 102, 51), (252, 214, 30)
KIT_AR = dict(kit=CELESTE, pantalon=NEGRO, medias=BLANCO, ribete=BLANCO)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)

_PT = [(-8.9, 41.9), (-8.2, 42.1), (-6.2, 41.9), (-6.9, 41.0), (-6.9, 40.2), (-7.0, 39.6), (-7.5, 39.6), (-7.0, 38.9),
       (-7.3, 38.2), (-7.5, 37.2), (-8.9, 37.0), (-8.8, 38.7), (-9.5, 38.8), (-8.9, 40.3)]
_C, _S, _POS = (-7.8, 39.5), 2.6, (-47.5, -37.0)
PORTUGAL = [(_POS[0] + (x - _C[0]) * _S, _POS[1] + (y - _C[1]) * _S) for x, y in _PT]

CIFRAS = dict(total_m="937", total_c="992", pen_m="115", pen_c="186", sin_m="822", sin_c="806")
C = CIFRAS

K = 0.0016                                    # metros de columna por gol
XC, Y0, ESC = {"a": 0.72, "b": -0.72}, -6.0, 0.76     # Messi (a) a la izquierda de la pantalla
GOLES = {"a": (int(C["total_m"]), int(C["pen_m"])), "b": (int(C["total_c"]), int(C["pen_c"]))}
ALTO = {k: g * K for k, (g, _) in GOLES.items()}
BASE = {k: (g - n) * K for k, (g, n) in GOLES.items()}


class Lado:
    """Un crack en su columna: z(f, h) lo pone (a él) a la altura h."""

    def __init__(self, cfg, k, rojo, placa=True):
        from .video_iberia import placa as vplaca
        self.k, x = k, XC[k]
        self.x = x
        m = U._mat("col_" + k, (36, 104, 200) if k == "a" else (0, 122, 72), 0.35, 0.5)
        r = U._mat("pen_rojo", (226, 24, 40), 0.35, 0.5)
        b, h = BASE[k], ALTO[k]
        self.base = U._caja("base_" + k, (x, Y0, b / 2), (1.04, 0.9, b), m, None, bisel=0.03)
        self.tramo = U._vacio("tramo_" + k, (x, Y0, (b + h) / 2))
        U._caja("tramo_c_" + k, (0, 0, 0), (1.04, 0.9, h - b), r if rojo else m, self.tramo, bisel=0.03)
        if rojo and placa:
            vplaca("tramo_p_" + k, "PENALTIS", 0.94, min(0.2, (h - b) * 0.84), (0, 0.456, 0), (226, 24, 40),
                   (255, 255, 255), self.tramo)
        self.p = U.crack(cfg, k)
        self.p.root.scale = [v * ESC for v in self.p.root.scale]
        self.yaw = U.mirar_a((x, Y0), (x * 0.35, 0.0))
        U.de_pie(self.p, (x, Y0, h), self.yaw)

    def z(self, f, h, dx=0.0):
        U.key(self.p.root, f, location=Vector((self.x + dx, Y0, h)), rotation_euler=(0, 0, self.yaw))

    def fiesta(self, f0, f1, h, alto=0.07):
        U.fiesta(self.p, f0, f1, (self.x, Y0, h), self.yaw, alto)

    def quitar(self, f):
        """El tramo rojo sale disparado hacia fuera; el crack se queda un instante en el aire y cae."""
        s = 1 if self.k == "a" else -1
        z = (BASE[self.k] + ALTO[self.k]) / 2
        for i in range(0, 25, 2):
            u = i / 24
            U.key(self.tramo, f + i, location=Vector((self.x + s * 3.4 * u, Y0 + 1.1 * u, z + 1.5 * u - 3.0 * u * u)),
                  rotation_euler=(0.5 * u, s * 5.0 * u, 0.6 * s * u))
        h, b = ALTO[self.k], BASE[self.k]
        self.z(f, h)
        self.z(f + 5, h + 0.03)
        self.z(f + 10, b)
        self.z(f + 13, b + 0.07)
        self.z(f + 16, b)
        self.p.expresion(f + 1, "sorpresa")
        self.p.pose(f + 5, shoulders=((-0.4, 1.35), (-0.4, -1.35)), elbows=(-0.3, -0.3))
        self.p.reposo(f + 20)


def _corona(lado, f_cambio=None, otro=None, desde=None, vuelo=14):
    """Corona pegada a la cabeza de `lado`; en f_cambio salta a la de `otro`. desde: fotograma en que le cae."""
    from .core import attach
    from .video_iberia import corona

    def sobre(l):
        U.bpy.context.scene.frame_set(1)
        U.bpy.context.view_layer.update()
        h = l.p.head
        r = h.dimensions.z / 2 or 0.3
        return h.matrix_world.translation + Vector((0, 0, r * 0.86)), 0.62 * r / 0.215

    def ver(o, tramos):
        """tramos: [(fotograma, visible)]; con escala constante, que vale también para los hijos."""
        e, antes = o.scale.x, None
        for f, si in tramos:
            v = (e, e, e) if si else (0.0001,) * 3
            if antes and f > 2:
                U.key(o, f - 1, scale=antes)             # finalizar() suaviza las curvas: clave también justo antes
            U.key(o, f, scale=v)
            antes = v

    pos, s = sobre(lado)
    c = corona("corona_1", pos, s)
    if desde:
        v = corona("corona_cae", pos, s)
        U.key(v, desde, location=pos + Vector((0, 0, 1.6)))
        U.key(v, desde + 9, location=pos)
        ver(v, [(1, False), (desde, True), (desde + 10, False)])
    attach(c, lado.p.head)
    if desde:
        ver(c, [(1, False), (desde + 10, True)])
    if not f_cambio:
        return
    ver(c, [(1, True), (f_cambio, False)])
    pos2, s2 = sobre(otro)
    c2 = corona("corona_2", pos2, s2)
    attach(c2, otro.p.head)
    ver(c2, [(1, False), (f_cambio + vuelo, True)])
    v = corona("corona_v", pos, (s + s2) / 2)
    a = pos + Vector((0, 0, BASE[lado.k] - ALTO[lado.k]))
    b = pos2 + Vector((0, 0, BASE[otro.k] - ALTO[otro.k]))
    for i in range(0, vuelo + 1, 2):
        u = i / vuelo
        q = a.lerp(b, u) + Vector((0, 0.15 * 4 * u * (1 - u), 0.75 * 4 * u * (1 - u)))
        U.key(v, f_cambio + i, location=q, rotation_euler=(0, 6.283 * u, 0))
    ver(v, [(1, False), (f_cambio, True), (f_cambio + vuelo, False)])


def _camaras(sc, dur, tomas):
    """tomas: [(segundo, posición, posición final, objetivo[, objetivo final])]; corte seco entre ellas."""
    from .unpais_arreglos import _planos
    fin = U.F(dur) + 1
    fs = [1 if not i else U.F(x[0]) for i, x in enumerate(tomas)] + [fin]
    _planos(sc, [(28, [(fs[i], p0, tg), (fs[i + 1] - 1, p1, (t1 or [tg])[0])])
                 for i, (_, p0, p1, tg, *t1) in enumerate(tomas)])


def _num(nombre, texto, k, f=None, z=1.0, alto=0.52, m=None, y=0.52):
    n = U.numero(nombre, texto, (XC[k], Y0 + y, z), alto, m or U._mat("num_blanco", (250, 250, 250), 0.35, 0.4))
    n.data.space_character = 1.1                         # en blanco, las cifras pegadas y gruesas se confunden
    n.data.extrude, n.data.bevel_depth = alto * 0.04, alto * 0.012
    if f:
        U.aparecer(n, f)
    return n


def s_gancho(cfg, sc, dur, t):
    F = U.F
    U._kits(cfg)
    a, b = Lado(cfg, "a", True), Lado(cfg, "b", True)
    f0, fc = F(t["fuera"]), F(t["corona"])
    _corona(b, fc, a)
    b.p.expresion(1, "grito")
    b.fiesta(1, f0 - 2, ALTO["b"])
    a.p.expresion(1, "triste")
    U.jarras(a.p, 2)
    for l in (a, b):
        l.quitar(f0)
    b.p.expresion(fc + 4, "triste")
    U.manos_cabeza(b.p, fc + 6)
    a.p.expresion(fc + 10, "grito")
    a.fiesta(fc + 14, F(dur) + 4, BASE["a"])
    for l, s in ((a, 3051), (b, 3052)):
        U.vida(l.p, dur, s)
    U.confeti_desde((0.7, -6.2, 0), 2.0, 4.0, 90, fc + 12, F(dur) + 24, 377)
    U.estadio(cfg, brazos=0.6, botes=[(0.0, 99, 0.16)])
    _camaras(sc, dur, [(0, (-0.35, -1.33, 2.32), (-0.25, -1.53, 2.27), (0.0, Y0, 2.1)),
                       (t["corte"], (0.45, -1.28, 1.87), (0.3, -1.53, 1.92), (0.0, Y0, 2.1))])


def s_total(cfg, sc, dur, t):
    F = U.F
    U._kits(cfg)
    a, b = Lado(cfg, "a", False), Lado(cfg, "b", False)
    f1 = F(t["arriba"])
    _corona(b, desde=F(t["corona"]))
    for l in (a, b):                                     # suben desde el césped
        h, bb = ALTO[l.k], BASE[l.k]
        for f, d in ((1, h - 0.25), (f1, 0.0)):
            U.key(l.base, f, location=Vector((l.x, Y0, bb / 2 - d)))
            U.key(l.tramo, f, location=Vector((l.x, Y0, (bb + h) / 2 - d)))
            l.z(f, h - d)
        l.p.expresion(1, "sorpresa")
        l.p.expresion(f1, "feliz")
        U.jarras(l.p, f1 + 4)
    fb, fa = F(t["cifra_b"]), F(t["cifra_a"])
    b.p.expresion(F(t["corona"]) + 8, "grito")
    b.fiesta(F(t["corona"]) + 10, fb + 40, ALTO["b"])
    b.p.reposo(fb + 46)
    a.p.expresion(fb, "sorpresa")
    a.p.expresion(fa, "picaro")
    _num("cifra_b", C["total_c"], "b", fb)
    _num("cifra_a", C["total_m"], "a", fa)
    for l, s in ((a, 3011), (b, 3012)):
        U.vida(l.p, dur, s)
    U.estadio(cfg, brazos=0.45, botes=[(t["corona"], 99, 0.14)])
    _camaras(sc, dur, [(0, (0.3, -1.08, 1.1), (0.2, -1.28, 2.02), (0.0, Y0, 1.25), (0.0, Y0, 2.1)),
                       (t["corte1"], (-0.75, -1.48, 2.02), (-0.55, -1.53, 2.07), (0.0, Y0, 2.1)),
                       (t["corte2"], (0.35, -1.33, 2.42), (0.2, -1.43, 2.37), (0.0, Y0, 2.1))])


def s_penaltis(cfg, sc, dur, t):
    F = U.F
    U._kits(cfg)
    lados = Lado(cfg, "a", False), Lado(cfg, "b", False)
    a, b = lados
    _corona(b)
    rojo = U._mat("pen_rojo", (226, 24, 40), 0.35, 0.5)
    blanco = U._mat("pen_blanco", (250, 250, 250), 0.35, 0.4)
    for l, tt, tx in ((b, t["b"], C["pen_c"]), (a, t["a"], C["pen_m"])):
        h, bb = ALTO[l.k], BASE[l.k]
        r = U._caja("rojo_" + l.k, (l.x, Y0, (h + bb) / 2), (1.08, 0.94, h - bb + 0.02), rojo, None, bisel=0.03)
        U.aparecer(r, F(tt))
        _num("pen_" + l.k, tx, l.k, F(tt) + 3, (h + bb) / 2 + 0.015, 0.3 if l is b else 0.22, blanco, 0.56)
        l.p.expresion(1, "picaro")
        U.jarras(l.p, 2)
        l.p.expresion(F(tt), "sorpresa")
        l.p.pose(F(tt) + 5, shoulders=((-0.5, 0.9), (-0.5, -0.9)), elbows=(-1.4, -1.4))
        l.p.cabeza(F(tt) + 4, 0.0, 0.3, 0.0)
        l.p.cabeza(F(tt) + 22, 0.0, 0.0, 0.0)
        l.p.expresion(F(tt) + 24, "picaro")
        U.vida(l.p, dur, 3021 if l is a else 3022)
    U.estadio(cfg, brazos=0.4, botes=[(t["b"], 99, 0.12)])
    _camaras(sc, dur, [(0, (0.5, -1.38, 2.12), (0.4, -1.53, 2.12), (0.0, Y0, 2.1)),
                       (t["b"] - 0.05, (-0.5, -1.33, 1.72), (-0.35, -1.53, 1.77), (0.0, Y0, 2.1)),
                       (t["a"] - 0.5, (0.5, -1.33, 1.72), (0.35, -1.53, 1.77), (0.0, Y0, 2.1))])


def s_quita(cfg, sc, dur, t):
    F = U.F
    U._kits(cfg)
    a, b = Lado(cfg, "a", True), Lado(cfg, "b", True)
    f0, fc = F(t["fuera"]), F(t["corona"])
    _corona(b, fc, a)
    a.p.expresion(1, "picaro")
    b.p.expresion(1, "picaro")
    for l in (a, b):
        l.quitar(f0)
    _num("sin_a", C["sin_m"], "a", F(t["a"]))
    _num("sin_b", C["sin_c"], "b", F(t["b"]))
    a.p.expresion(fc + 10, "grito")
    a.fiesta(fc + 14, F(dur) + 4, BASE["a"])
    b.p.expresion(fc + 4, "sorpresa")
    b.p.cabeza(fc + 8, 0.45, 0.05, 0.0)
    b.p.expresion(F(t["b"]), "triste")
    b.p.cabeza(F(t["b"]) + 4, 0.0, -0.25, 0.0)
    for l, s in ((a, 3031), (b, 3032)):
        U.vida(l.p, dur, s)
    U.confeti_desde((0.7, -6.2, 0), 2.0, 4.0, 120, F(t["a"]), F(dur) + 24, 379)
    U.estadio(cfg, brazos=0.6, botes=[(t["corona"], 99, 0.18)])
    _camaras(sc, dur, [(0, (0.9, -1.33, 1.42), (0.75, -1.53, 1.52), (0.0, Y0, 2.1)),
                       (t["corte1"], (0, -1.28, 2.42), (0, -1.43, 2.37), (0.0, Y0, 2.1)),
                       (t["corte2"], (-0.4, -1.43, 1.92), (-0.25, -1.53, 1.92), (0.0, Y0, 2.1))])


def s_cierre(cfg, sc, dur, t):
    """El cierre de la plantilla con el balón en el punto de penalti, entre los dos."""
    U.balon((0.0, -5.3, 0.13))
    U._caja("punto", (0.0, -5.3, 0.008), (0.34, 0.34, 0.016), U._mat("punto", (250, 250, 250), 0.6, 0.0), None,
            bisel=0.007)
    U.s_cierre(cfg, sc, dur, t)
    sc.camera.data.lens = 27                             # que no roce los bordes nadie al cerrar el plano


U.TIPOS.update(col_gancho=s_gancho, col_total=s_total, col_penaltis=s_penaltis, col_quita=s_quita, pen_cierre=s_cierre)
_cortes_de_antes = U.cortes_auto


def _cortes(sc, tipo, dur, t):
    if tipo.startswith("col_"):                          # estas escenas ya traen sus cortes
        return None
    return _cortes_de_antes(sc, "cierre" if tipo == "pen_cierre" else tipo, dur, t)


U.cortes_auto = _cortes

CFG = dict(
    nombre_a="MESSI", nombre_b="CRISTIANO",
    lon0=-60.0, lat0=-37.0, k=0.2, vista=(-57.0, -37.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-78.0, -56.0), (-36.0, -18.0)),
    poly_a=ARGENTINA, poly_b=PORTUGAL, acerca_b=(-6.8, 0.0),
    centro_a=(-65.0, -33.0), centro_b=(-47.5, -37.0), bandera_en=(-46.0, -49.0),
    col_a=CELESTE, col_b=ROJ_P, kit_a=KIT_AR, kit_b=KIT_PT,
    bandera=([CELESTE, BLANCO, CELESTE], ("v", VERDE_P, ROJ_P, ROJ_P)),
    hinchas=[CELESTE, BLANCO, ROJ_P, VERDE_P, CELESTE, AMA],
    asientos=((120, 185, 235), (232, 232, 236), (200, 16, 46)),
    estrella_a="messi", estrella_b="cr7",
    cracks=dict(messi=("MESSI", 1.70), cr7=("CR7", 1.87)),
    extras_gancho=(("10", "rizos", (24, 18, 14), (150, 100, 70)), ("7", "raya", (40, 28, 20), (226, 180, 140))),
    escenas=dict(
        gancho=("col_gancho", dict(fuera=0.65, corte=1.5, corona=2.05)),
        total=("col_total", dict(arriba=1.6, corte1=1.85, corona=2.0, cifra_b=2.85, corte2=3.8, cifra_a=4.35)),
        penaltis=("col_penaltis", dict(b=1.6, a=4.0)),
        quita=("col_quita", dict(fuera=0.35, corona=1.2, corte1=2.3, a=2.4, corte2=3.45, b=3.55)),
        cierre=("pen_cierre", dict(brazalete=99, yo_a=1.2, yo_b=1.5)),
    ),
    rotulos={
        "gancho": [("SIN PENALTIS", "amarillo", 0.0, 1.47), ("ADIÓS, CORONA", "rojo", 2.05, None)],
        "total": [("TODOS LOS GOLES", "blanco", 0.15, 2.75)],
        "penaltis": [("DE PENALTI", "amarillo", 0.15, 1.55), (f"CRISTIANO: {C['pen_c']}", "rojo", 1.6, 3.45),
                     (f"MESSI: {C['pen_m']}", "blanco", 4.0, None)],
        "quita": [("SIN PENALTIS", "amarillo", 0.35, 2.3)],
        "cierre": [("¿DEBEN CONTAR IGUAL?", "amarillo", 0.15, 2.0), ("COMENTA", "blanco", 2.05, None)],
    },
)


TOMAS = {"total": [(2.70, 9.0, "base")],                              # las cifras salen en las columnas: nada de primeros planos ahí
         "penaltis": [(0.0, 2.55, "base"), (2.55, 3.50, "corto", "cr7"), (3.50, 9.0, "base")]}


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
