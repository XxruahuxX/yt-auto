"""«Messi y Cristiano contra un portero robot»: dos robots distintos (el de los brazos elásticos y el del raíl).

Escenas: gancho, messi (falla dos), messi_gol (el tercero), cristiano (el robot del raíl, 66 km/h), paradas (tres
seguidas), esquina (el raíl torcido) y cierre (el robot señala a la cámara).

El campo mira hacia −y: la portería está en y = Y_GOL y la cámara, casi siempre, detrás del que chuta.
Robots originales, sin marcas; caricaturas (parodia), sin escudos ni logos.

Uso: python -m ytauto.b3d.video_robots SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_robots --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/162_porteros_robot.yaml (tiempos medidos con Whisper; +0,15 s)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

Y_GOL = -10.5
Y_ROB = -10.0
Y_BAL = -6.2
ALTO, MEDIO = 3.3, 2.5              # larguero y media portería, a escala de los muñecos
ESC = 1.35                          # tamaño del robot de los brazos

if bpy is not None:
    from . import video_goles as vg
    from . import video_temblor as vt
    from .core import cube, key, mat, sphere, srgb
    from .escenario import _net, balon, cesped, cielo, lineas
    from .famosos import CR7, MESSI
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_droide import BRAZO, HOMBRO_Z, chispas
    from .video_droide import portero as _droide
    from .droides import encender_ojos, hablar_droide
    from .video_iberia import _mat, de_pie, numero, oro_m
    from .video_leyendas import ASIENTOS, HINCHAS
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, chute, vida
    from .video_temblor import _alto, _caja, _cilindro, _vacio, jarras, manos_cabeza

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ campo
def campo(brazos=0.4, botes=(), porteria=True):
    cielo(sol_elev=30)
    cesped()
    lineas()
    vt.publico(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))
    if not porteria:
        return
    post, r, a, h = mat("poste", srgb(250, 250, 250), 0.25, coat=0.5), 0.085, MEDIO, ALTO
    for sx in (-1, 1):
        _cilindro(f"poste{sx}", (sx * a, Y_GOL, 0), (sx * a, Y_GOL, h), r, post, verts=24)
    _cilindro("larguero", (-a - r, Y_GOL, h), (a + r, Y_GOL, h), r, post, verts=24)
    red = mat("red", srgb(245, 245, 245), 0.6)
    y1, y2 = Y_GOL - 0.8, Y_GOL - 1.5
    for o in (_net("red_fondo", [(-a, y2, 0), (a, y2, 0), (a, y1, h), (-a, y1, h)], 26, 17, red),
              _net("red_techo", [(-a, y1, h), (a, y1, h), (a, Y_GOL, h), (-a, Y_GOL, h)], 26, 4, red),
              _net("red_lado-1", [(-a, Y_GOL, 0), (-a, y2, 0), (-a, y1, h), (-a, Y_GOL, h)], 8, 17, red),
              _net("red_lado1", [(a, Y_GOL, 0), (a, y2, 0), (a, y1, h), (a, Y_GOL, h)], 8, 17, red)):
        o.modifiers["hilos"].thickness = 0.02


def pelota(claves, r=0.17):
    """Balón con claves [(fotograma, posición)]; gira según avanza."""
    b = balon((0, 0, 0), r)
    b.name = "pelota"
    giro = 0.0
    ant = None
    for f, p in claves:
        p = Vector(p)
        giro += 0.0 if ant is None else (p - ant).length / r
        key(b, f, location=p, rotation_euler=(giro, 0, 0))
        ant = p
    return b


def disparo(f0, f1, fin, ini=(0.0, Y_BAL, 0.17), arco=0.35, n=4):
    """Claves de un tiro de `ini` a `fin` con algo de parábola."""
    a, b = Vector(ini), Vector(fin)
    out = []
    for i in range(n + 1):
        u = i / n
        q = a.lerp(b, u)
        q.z += arco * 4 * u * (1 - u)
        out.append((round(f0 + (f1 - f0) * u), q))
    return out


def messi():
    p = _alto(MESSI("messi"), 1.70)
    for lado in ("d", "p"):
        bpy.data.objects[f"messi_num{lado}"].data.materials[0] = _mat("messi_dorsal", (20, 30, 70), 0.5, 0.2)
    return p


def cr7():
    return _alto(CR7("cr7"), 1.87)


def chuta(p, fk, x=0.32, y=None):
    """Dos pasos y golpeo en fk, de espaldas a la cámara."""
    y = Y_BAL + 0.52 if y is None else y
    f0 = max(1, fk - 9)
    if fk - 3 > f0 + 2:
        p.correr(f0, fk - 4, (x + 0.25, y + 0.9, 0), (x, y, 0), 0.0, pasos_s=3.0, amp=0.7)
    chute(p, fk - 3, (x, y, 0))


# ------------------------------------------------------------------ robot 1: brazos elásticos
class Brazos:
    def __init__(self, loc=(0.0, Y_ROB, 0.25), esc=ESC):
        self.r, self.br, self.ojos, self.boca = _droide()
        self.r.scale = (esc,) * 3
        self.esc, self.loc = esc, Vector(loc)
        self.guante = {sx: bpy.data.objects[f"gkd_guante{sx}"] for sx in (-1, 1)}
        self.g0 = {sx: g.scale.copy() for sx, g in self.guante.items()}
        self.mover(1, 0.0)

    def mover(self, f, x=0.0, z=0.0, giro=0.0):
        key(self.r, f, location=self.loc + Vector((x, 0, z)), rotation_euler=(0, giro, math.pi))
        self.x, self.z = x, z

    def flotar(self, f0, f1):
        for i, f in enumerate(range(f0, f1 + 1, 7)):
            self.mover(f, 0.0, 0.06 if i % 2 else -0.02)

    def _brazo(self, f, sx, ax, ay, k):
        key(self.br[sx], f, rotation_euler=(ax, ay, 0), scale=(1, 1, k))
        g = self.g0[sx]
        key(self.guante[sx], f, scale=(g.x, g.y, g.z / k))          # el guante no se estira con el brazo

    def reposo(self, f):
        for sx in (-1, 1):
            self._brazo(f, sx, 0.0, -sx * 0.4, 1.0)

    def a(self, f, objetivo, sx=None):
        """El guante llega a `objetivo` (mundo) en f. +x de la cámara es la izquierda; el robot está girado 180°."""
        d = (Vector(objetivo) - self.loc) / self.esc
        v0 = Vector((-d.x, -d.y, d.z))
        sx = sx or (1 if v0.x >= 0 else -1)
        v = v0 - Vector((sx * 0.52, 0, HOMBRO_Z))
        self._brazo(f, sx, math.atan2(v.y, math.hypot(v.x, v.z)), math.atan2(-v.x, -v.z), max(1.0, v.length / BRAZO))
        return sx

    def parada(self, f, objetivo, aguanta=6):
        sx = self.a(f, objetivo)
        self.a(f + aguanta, objetivo, sx)
        return sx


# ------------------------------------------------------------------ robot 2: escudo sobre un raíl
class Rail:
    def __init__(self, torcido=True):
        fibra, amarillo = _mat("fibra", (30, 33, 42), 0.35, 0.6), _mat("rob_amarillo", (255, 200, 20), 0.4, 0.5)
        acero = _mat("rob_acero", (176, 184, 200), 0.3, 0.6)
        self.ojos = mat("rail_ojos", srgb(60, 190, 255), 0.3, emit=6.0)
        r = self.r = _vacio("rail_robot", (0, Y_ROB, 0))
        _caja("rail_carro", (0, 0, 0.32), (1.0, 0.7, 0.3), amarillo, parent=r, bisel=0.06)
        for i, x in enumerate((-0.35, 0.35)):
            c = _cilindro(f"rail_rueda{i}", (x, -0.42, 0.2), (x, 0.42, 0.2), 0.15, fibra, parent=r, verts=24)
            c.name = f"rail_rueda{i}"
        _caja("rail_mastil", (0, -0.12, 1.2), (0.3, 0.24, 1.7), acero, parent=r, bisel=0.03)
        _caja("rail_escudo", (0, 0.1, 1.55), (1.35, 0.16, 1.9), fibra, parent=r, bisel=0.1)
        for sx in (-1, 1):
            _caja(f"rail_aleta{sx}", (sx * 0.86, 0.05, 1.55), (0.5, 0.1, 1.5), amarillo, parent=r, rot=(0, 0, -sx * 0.35), bisel=0.05)
            _caja(f"rail_borde{sx}", (sx * 0.58, 0.195, 1.55), (0.06, 0.02, 1.6), amarillo, parent=r, bisel=0.008)
        _caja("rail_cabeza", (0, 0.0, 2.78), (0.78, 0.6, 0.56), acero, parent=r, bisel=0.12)
        _caja("rail_visor", (0, 0.29, 2.8), (0.62, 0.05, 0.26), fibra, parent=r, bisel=0.06)
        for sx in (-1, 1):
            o = _caja(f"rail_ojo{sx}", (sx * 0.15, 0.325, 2.8), (0.16, 0.02, 0.09), self.ojos, parent=r, bisel=0.02)
            o.rotation_euler = (0, sx * 0.28, 0)
            _caja(f"rail_oreja{sx}", (sx * 0.43, 0, 2.8), (0.08, 0.22, 0.26), amarillo, parent=r, bisel=0.03)
        for y in (-0.22, 0.22):                                      # raíl: el tramo de la esquina, doblado
            _caja(f"via{y}", (0.42, Y_ROB + y, 0.06), (4.0, 0.07, 0.07), acero)
            o = _caja(f"via_mal{y}", (-2.0, Y_ROB + y, 0.12 if torcido else 0.06), (0.95, 0.07, 0.07), acero)
            if torcido:
                o.rotation_euler = (0, 0.2 if y > 0 else -0.1, 0.12 if y > 0 else 0.03)
        for i in range(9):
            _caja(f"traviesa{i}", (-2.3 + 0.575 * i, Y_ROB, 0.02), (0.12, 0.75, 0.035), fibra)
        self.mover(1, 0.0)

    def mover(self, f, x, giro=0.0, z=0.0):
        key(self.r, f, location=Vector((x, Y_ROB, z)), rotation_euler=(0, giro, 0))

    def patrulla(self, f0, f1, amp=1.45, medio=5):
        s, f = 1, f0
        while f <= f1:
            self.mover(f, s * amp, -0.07 * s)
            s, f = -s, f + medio

    def temblar(self, f0, f1, x):
        for i, f in enumerate(range(f0, f1 + 1, 2)):
            self.mover(f, x + (0.05 if i % 2 else -0.05), 0.09 if i % 2 else 0.02)


# ------------------------------------------------------------------ escenas
def _duo():
    a, b = messi(), cr7()
    for p, x in ((a, 0.68), (b, -0.68)):
        de_pie(p, (x, -5.4, 0), math.pi)
    return a, b


def s_gancho(sc, dur):
    """Los dos de cara y el robot, enorme, que se enciende detrás. Luego, el robot abre los brazos hasta los postes."""
    f1, f2 = F(1.37), F(3.05)
    a, b = _duo()
    for p, s in ((a, 1), (b, -1)):
        p.expresion(1, "sorpresa")
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(F(0.35), -0.35 * s, 0.0)
        p.mirar(1, 0.0, 0.0)
        p.mirar(F(0.35), 0.4 * s, 0.25)
        p.cabeza(f2 - 1, -0.35 * s, 0.0)
        p.cabeza(f2, 0.0, 0.0)
        p.mirar(f2 - 1, 0.4 * s, 0.25)
        p.mirar(f2, 0.0, 0.0)
        p.cabeza(F(3.35), 0.45 * s, 0.0)
        p.expresion(f2, "picaro")
        jarras(p, F(0.5))
        x = 0.68 * s
        key(p.root, f1 - 1, location=Vector((x, -5.4, 0)), rotation_euler=(0, 0, math.pi))    # solo en los planos 1 y 3
        key(p.root, f1, location=Vector((x, -5.4, -9)), rotation_euler=(0, 0, math.pi))
        key(p.root, f2 - 1, location=Vector((x, -5.4, -9)), rotation_euler=(0, 0, math.pi))
        key(p.root, f2, location=Vector((x, -5.4, 0)), rotation_euler=(0, 0, math.pi))
    g = Brazos((0.0, -7.6, 0.35), 2.15)
    encender_ojos(g.ojos, 1, 5)
    g.reposo(1)
    g.a(F(0.55), (2.3, -7.4, 4.5), -1)
    g.a(F(0.55), (-2.3, -7.4, 4.5), 1)
    g.a(f1 - 1, (2.0, -7.2, 4.2), -1)
    g.a(f1 - 1, (-2.0, -7.2, 4.2), 1)
    # en el corte vuelve a su tamaño y a su portería
    key(g.r, 1, scale=(2.15,) * 3)
    key(g.r, f1 - 1, scale=(2.15,) * 3, location=g.loc, rotation_euler=(0, 0, math.pi))
    g.esc, g.loc = ESC, Vector((0.0, Y_ROB, 0.25))
    key(g.r, f1, scale=(ESC,) * 3, location=g.loc, rotation_euler=(0, 0, math.pi))
    g.reposo(f1)
    g.reposo(F(1.75))
    g.a(F(2.05), (MEDIO - 0.15, Y_GOL + 0.15, 2.5), -1)
    g.a(F(2.05), (-MEDIO + 0.15, Y_GOL + 0.15, 2.5), 1)
    g.a(f2 - 1, (MEDIO - 0.15, Y_GOL + 0.15, 2.7), -1)
    g.a(f2 - 1, (-MEDIO + 0.15, Y_GOL + 0.15, 2.7), 1)
    key(g.r, f2 - 1, scale=(ESC,) * 3, location=g.loc, rotation_euler=(0, 0, math.pi))
    g.esc, g.loc = 2.15, Vector((0.0, -7.6, 0.35))
    key(g.r, f2, scale=(2.15,) * 3, location=g.loc, rotation_euler=(0, 0, math.pi))
    g.a(f2, (2.0, -7.2, 4.2), -1)
    g.a(f2, (-2.0, -7.2, 4.2), 1)
    g.a(F(dur), (1.5, -6.6, 3.7), -1)
    g.a(F(dur), (-1.5, -6.6, 3.7), 1)
    hablar_droide(g.boca, F(1.5), F(2.9))
    campo(botes=[(2.0, 99, 0.12)])
    cm = _planos(sc, [(26, [(1, (0.35, -1.5, 1.5), (0.0, -6.0, 2.35)), (f1 - 1, (0.1, -1.9, 1.4), (0.0, -6.0, 2.5))]),
                      (30, [(f1, (0.5, -4.4, 1.1), (0.0, Y_ROB, 1.95)), (f2 - 1, (0.1, -3.2, 1.0), (0.0, Y_ROB, 2.0))]),
                      (26, [(f2, (-0.3, -2.0, 1.5), (0.0, -6.0, 2.2)), (F(dur), (0.0, -1.6, 1.5), (0.0, -6.0, 2.3))])])
    temblor(cm, 3, 6, 0.05, 11)
    temblor(cm, F(2.05), 6, 0.05, 12)


def s_messi(sc, dur):
    """Dos penaltis, dos paradas: a la izquierda y a la derecha."""
    fc = F(1.4)
    p = messi()
    g = Brazos()
    g.flotar(1, F(dur) + 7)
    k1, l1 = F(0.42), F(0.8)
    t1, t2 = (1.95, Y_ROB + 0.35, 2.35), (-2.0, Y_ROB + 0.35, 0.95)
    p.place((0.55, Y_BAL + 1.3, 0), 0.0, 1)
    chuta(p, k1)
    p.reposo(k1 + 11)
    manos_cabeza(p, l1 + 7)
    manos_cabeza(p, fc - 1)
    k2, l2 = F(1.45), F(1.72)
    chute(p, fc - 1 if fc >= k2 - 2 else fc, (0.32, Y_BAL + 0.52, 0))
    manos_cabeza(p, l2 + 6)
    g.reposo(1)
    g.reposo(k1 + 2)
    g.parada(l1, t1, 5)
    g.reposo(fc - 1)
    g.reposo(k2 + 1)
    g.parada(l2, t2, 14)
    pelota([(1, (0, Y_BAL, 0.17))] + disparo(k1, l1, (t1[0], t1[1] + 0.2, t1[2])) +
           [(l1 + 4, (t1[0], t1[1] + 0.25, t1[2])), (fc - 1, (1.2, -6.9, 0.17)), (fc, (0, Y_BAL, 0.17))] +
           disparo(k2, l2, (t2[0], t2[1] + 0.2, t2[2]), arco=0.15) + [(l2 + 3, (t2[0], t2[1] + 0.25, t2[2])), (F(dur) + 3, (-1.4, -6.6, 0.6))])
    campo(brazos=0.4)
    cm = _planos(sc, [(28, [(1, (2.15, -2.2, 2.3), (-0.2, Y_ROB, 1.5)), (fc - 1, (2.0, -2.6, 2.2), (-0.2, Y_ROB, 1.55))]),
                      (28, [(fc, (-1.55, -1.9, 1.8), (0.35, Y_ROB, 1.45)), (F(dur), (-1.45, -2.2, 1.75), (0.35, Y_ROB, 1.45))])])
    temblor(cm, l1, 6, 0.045, 21)
    temblor(cm, l2, 6, 0.045, 22)


def s_messi_gol(sc, dur):
    """El tercero pasa raso por debajo del robot, que flota."""
    p = messi()
    g = Brazos()
    k, l = F(0.33), F(0.62)
    p.place((0.5, Y_BAL + 1.1, 0), 0.0, 1)
    chute(p, k - 3, (0.32, Y_BAL + 0.52, 0))
    fg = F(0.85)
    p.reposo(k + 9)
    p.pose(fg, shoulders=((-0.2, 2.2), (-0.2, -2.2)), elbows=(-0.4, -0.4))
    key(p.root, fg, location=Vector((0.32, Y_BAL + 0.52, 0.28)), rotation_euler=(0, 0, 0))
    key(p.root, fg + 5, location=Vector((0.32, Y_BAL + 0.52, 0)), rotation_euler=(0, 0, 0))
    g.reposo(1)
    g.reposo(k + 1)
    g.mover(1, 0.0)
    g.mover(k + 1, 0.0)
    g.mover(l, 0.0, 0.22)
    g.a(l + 1, (1.2, Y_ROB + 0.2, 0.75), -1)
    g.a(l + 1, (-1.2, Y_ROB + 0.2, 0.75), 1)
    g.mover(l + 6, 0.1, 0.3, 0.25)
    g.mover(F(dur) + 2, 0.12, 0.2, 0.4)
    pelota([(1, (0, Y_BAL, 0.17))] + disparo(k, l, (0.0, Y_ROB + 0.1, 0.17), arco=0.0) +
           [(l + 4, (0.02, Y_GOL - 1.2, 0.3)), (l + 8, (0.03, Y_GOL - 1.25, 0.5)), (F(dur) + 3, (0.05, Y_GOL - 0.9, 0.17))])
    campo(brazos=0.6, botes=[(0.7, 99, 0.2)])
    red_ondea(l + 4)
    chispas((0.15, Y_ROB + 0.45, 2.4), l + 4, n=14)
    confeti_desde((0, -8.4, 0), 2.6, 4.0, 90, fg, F(dur) + 24, 371)
    cm = _planos(sc, [(28, [(1, (-1.6, -1.8, 0.75), (0.35, Y_ROB, 1.3)), (F(dur), (-1.45, -2.3, 0.65), (0.35, Y_ROB, 1.35))])])
    temblor(cm, fg, 7, 0.05, 31)


def red_ondea(f, x=0.0):
    r = bpy.data.objects.get("red_fondo")
    if r is None:
        return
    for df, y, z in ((-1, 0, 0), (2, -0.35, 0.03), (6, 0.08, 0), (11, 0, 0)):
        key(r, f + df, location=Vector((0, y, z)))


def s_cristiano(sc, dur):
    """Cristiano sigue con la cabeza algo que va y viene; corte al robot del raíl; el 66 de oro."""
    f1, f2 = F(1.39), F(2.67)
    p = cr7()
    de_pie(p, (0.0, -5.4, 0), math.pi)
    p.expresion(1, "picaro")
    p.expresion(F(0.45), "picaro")
    p.expresion(F(0.6), "sorpresa")
    jarras(p, F(0.3))
    for i, t in enumerate((0.55, 0.8, 1.05, 1.3)):
        s = 1 if i % 2 else -1
        p.cabeza(F(t), 0.55 * s, 0.0)
        p.mirar(F(t), 0.2 * s, 0.0)
    p.cabeza(1, 0.0, 0.0)
    p.mirar(1, 0.0, 0.0)
    key(p.root, f1 - 1, location=Vector((0, -5.4, 0)), rotation_euler=(0, 0, math.pi))
    key(p.root, f1, location=Vector((1.05, -5.0, 0)), rotation_euler=(0, 0, 0))
    p.reposo(f1)
    p.cabeza(f1, 0.0, 0.0)
    r = Rail()
    r.mover(1, 0.0, z=-9.0)
    r.mover(f1 - 1, 0.0, z=-9.0)
    r.patrulla(f1, F(2.55))
    r.mover(F(2.75), 0.0)
    r.mover(F(dur) + 2, 0.0)
    n = numero("kmh", "66", (0.0, Y_ROB + 0.2, 4.45), 1.5, oro_m())
    aparecer(n, F(2.75))
    n2 = numero("kmh2", "km/h", (0.0, Y_ROB + 0.2, 3.5), 0.55, oro_m())
    aparecer(n2, F(2.9))
    vida(p, 1.3, 8101)
    campo(brazos=0.4)
    cm = _planos(sc, [(32, [(1, (0.4, -2.4, 1.75), (0.0, -5.4, 1.85)), (f1 - 1, (0.1, -2.9, 1.75), (0.0, -5.4, 1.85))]),
                      (30, [(f1, (-0.5, -3.2, 1.8), (0.0, Y_ROB, 1.6)), (f2 - 1, (-0.3, -3.8, 1.7), (0.0, Y_ROB, 1.7))]),
                      (28, [(f2, (0.0, -5.2, 0.8), (0.0, Y_ROB, 2.7)), (F(dur), (0.0, -4.5, 0.8), (0.0, Y_ROB, 2.8))])])
    temblor(cm, f1 + 1, 6, 0.03, 41)
    temblor(cm, F(2.75), 6, 0.05, 42)


def s_paradas(sc, dur):
    """Tres tiros, tres paradas y tres ángulos."""
    f1, f2 = F(1.0), F(1.7)
    p = cr7()
    r = Rail()
    r.mover(1, 0.6)
    tiros = [(F(0.3), F(0.55), 1.35, 1.9, 1), (F(1.05), F(1.27), -1.1, 1.2, -1), (F(1.72), F(1.95), 0.9, 2.2, 1)]
    claves = [(1, (0, Y_BAL, 0.17))]
    cortes = [1, f1, f2, F(dur) + 4]
    for i, (k, l, x, z, s) in enumerate(tiros):
        chute(p, max(cortes[i], k - 3), (0.32, Y_BAL + 0.52, 0))
        r.mover(max(cortes[i], k + 1), -0.5 * x)
        r.mover(l, x, -0.08 * s)
        r.mover(l + 4, x, 0.03 * s)
        claves += disparo(k, l, (x, Y_ROB + 0.42, z), arco=0.2)
        claves += [(l + 6, (x * 1.5, Y_BAL - 1.0, 1.7)), (cortes[i + 1] - 1, (x * 2.0, Y_BAL + 0.5, 0.6))]
        if i < 2:
            claves.append((cortes[i + 1], (0, Y_BAL, 0.17)))
        r.mover(cortes[i + 1] - 1, x)
    pelota(claves)
    campo(brazos=0.35)
    cm = _planos(sc, [(28, [(1, (2.2, -1.9, 2.3), (-0.2, Y_ROB, 1.5)), (f1 - 1, (2.05, -2.3, 2.2), (-0.2, Y_ROB, 1.55))]),
                      (28, [(f1, (-1.75, -1.6, 1.3), (0.35, Y_ROB, 1.5)), (f2 - 1, (-1.6, -1.9, 1.25), (0.35, Y_ROB, 1.5))]),
                      (30, [(f2, (2.1, -1.9, 3.3), (-0.1, Y_ROB, 1.4)), (F(dur), (1.95, -2.2, 3.2), (-0.1, Y_ROB, 1.4))])])
    for i, t in enumerate(tiros):
        temblor(cm, t[1], 5, 0.05, 51 + i)


def s_esquina(sc, dur):
    """Cristiano entorna los ojos; el raíl está torcido y el robot se atasca; la clava justo ahí."""
    f1, f2 = F(1.4), F(2.42)
    p = cr7()
    de_pie(p, (0.0, -5.4, 0), math.pi)
    p.expresion(1, "enfadado")
    p.expresion(F(0.6), "enfadado")
    p.expresion(F(0.9), "picaro")
    p.pose(F(0.8), shoulders=((0.05, 0.12), (-1.15, 0.25)), elbows=(-0.2, -2.2))               # mano a la barbilla
    p.cabeza(1, 0.0, 0.1)
    p.cabeza(F(0.8), 0.0, 0.1)
    p.cabeza(F(1.0), 0.35, 0.0, 0.12)
    p.mirar(F(0.8), 0.0, 0.0)
    p.mirar(F(1.0), 0.45, 0.0)
    key(p.root, f1 - 1, location=Vector((0, -5.4, 0)), rotation_euler=(0, 0, math.pi))
    key(p.root, f1, location=Vector((0.6, -5.0, 0)), rotation_euler=(0, 0, 0))
    p.cabeza(f1, 0.0, 0.0)
    p.reposo(f1)
    k, l = F(2.62), F(2.97)
    chute(p, k - 3, (0.32, Y_BAL + 0.52, 0))
    p.reposo(l)
    p.pose(l + 5, shoulders=((-0.2, 2.2), (-0.2, -2.2)), elbows=(-0.4, -0.4))
    key(p.root, l, location=Vector((0.32, Y_BAL + 0.52, 0)), rotation_euler=(0, 0, 0))
    key(p.root, l + 5, location=Vector((0.32, Y_BAL + 0.52, 0.42)), rotation_euler=(0, 0, math.pi * 0.7))
    key(p.root, l + 9, location=Vector((0.32, Y_BAL + 0.52, 0)), rotation_euler=(0, 0, math.pi))
    p.pose(l + 9, hips=(-0.15, -0.15), knees=(0.3, 0.3), shoulders=((0.5, 0.75), (0.5, -0.75)), elbows=(-0.05, -0.05), lean=-0.08)
    p.expresion(l + 4, "grito")
    r = Rail()
    r.mover(f1, 0.8)
    r.mover(F(1.75), -1.2, 0.1)
    r.temblar(F(1.8), f2 - 1, -1.2)
    r.mover(f2, 0.9)
    r.mover(k + 1, 0.9)
    r.mover(l - 3, -0.85, 0.12)
    r.temblar(l - 2, F(dur) + 2, -0.85)
    esc = (-2.15, Y_GOL + 0.1, 2.75)
    pelota([(1, (0, Y_BAL, 0.17)), (k, (0, Y_BAL, 0.17))] + disparo(k, l, esc, arco=0.25)[1:] +
           [(l + 4, (-2.1, Y_GOL - 0.95, 2.2)), (F(dur) + 3, (-2.0, Y_GOL - 0.9, 0.5))])
    campo(brazos=0.6, botes=[(3.0, 99, 0.2)])
    red_ondea(l + 4)
    chispas((-1.7, Y_ROB + 0.35, 0.3), F(1.8), n=16, seed=5)
    cm = _planos(sc, [(36, [(1, (0.35, -2.9, 1.8), (0.0, -5.4, 1.95)), (f1 - 1, (0.1, -3.3, 1.8), (0.0, -5.4, 1.95))]),
                      (30, [(f1, (-0.5, -5.5, 1.0), (-1.4, Y_ROB, 0.95)), (f2 - 1, (-0.9, -6.2, 0.85), (-1.5, Y_ROB, 0.8))]),
                      (28, [(f2, (-1.85, -1.8, 1.7), (0.35, Y_ROB, 1.6)), (F(dur), (-1.7, -2.0, 1.65), (0.35, Y_ROB, 1.65))])])
    temblor(cm, F(1.78), 8, 0.035, 61)
    temblor(cm, l, 8, 0.05, 62)


def s_cierre(sc, dur):
    """El robot se vuelve a encender, señala a la cámara y enlaza con el primer plano del gancho."""
    fc = F(1.3)
    g = Brazos()
    g.reposo(1)
    g.a(F(0.35), (0.12, -7.2, 1.55), -1)
    g.a(F(0.75), (0.08, -6.8, 1.6), -1)
    g.a(fc - 1, (0.08, -6.7, 1.55), -1)
    g._brazo(1, 1, 0.0, -0.4, 1.0)
    g.flotar(1, fc - 1)
    hablar_droide(g.boca, F(0.1), F(1.6))
    a, b = _duo()
    for p, s in ((a, 1), (b, -1)):
        x = 0.68 * s
        key(p.root, 1, location=Vector((x, -5.4, -9)), rotation_euler=(0, 0, math.pi))
        key(p.root, fc - 1, location=Vector((x, -5.4, -9)), rotation_euler=(0, 0, math.pi))
        key(p.root, fc, location=Vector((x, -5.4, 0)), rotation_euler=(0, 0, math.pi))
        p.expresion(1, "feliz")
        jarras(p, 1)
        p.expresion(F(1.75), "feliz")
        p.expresion(F(dur), "sorpresa")
    key(g.r, 1, scale=(ESC,) * 3)
    key(g.r, fc - 1, scale=(ESC,) * 3, location=g.loc, rotation_euler=(0, 0, math.pi))
    g.esc, g.loc = 2.15, Vector((0.0, -7.6, 0.35))
    key(g.r, fc, scale=(2.15,) * 3, location=g.loc, rotation_euler=(0, 0, math.pi))
    g.reposo(fc)
    g.a(F(dur), (2.3, -7.4, 4.3), -1)
    g.a(F(dur), (-2.3, -7.4, 4.3), 1)
    campo()
    cm = _planos(sc, [(28, [(1, (0.15, -4.4, 1.6), (0.0, Y_ROB, 2.0)), (fc - 1, (0.0, -4.9, 1.6), (0.0, Y_ROB, 2.05))]),
                      (26, [(fc, (0.45, -1.7, 1.5), (0.0, -6.0, 2.3)), (F(dur), (0.35, -1.5, 1.5), (0.0, -6.0, 2.35))])])
    temblor(cm, F(0.35), 6, 0.04, 71)


ESCENAS = {"gancho": s_gancho, "messi": s_messi, "messi_gol": s_messi_gol, "cristiano": s_cristiano,
           "paradas": s_paradas, "esquina": s_esquina, "cierre": s_cierre}
TOMAS = {"messi": [(0.0, 0.53, "pie", "messi"), (0.53, 9.0, "base")],      # el golpeo, de cerca
         "esquina": [(0.0, 2.43, "base"), (2.43, 2.80, "pie", "cr7", {"giro": 1.0, "dist": 1.6}), (2.80, 9.0, "base")]}
ROTULOS = {
    "gancho": [("PORTERO ROBOT", "amarillo", 2.05, 3.0), ("¿QUIÉN LE MARCA?", "amarillo", 3.1, None)],
    "messi": [("FALLO 1", "rojo", 0.82, 1.35), ("FALLO 2", "rojo", 1.74, None)],
    "messi_gol": [("¡GOL!", "amarillo", 0.83, None)],
    "cristiano": [("OTRO ROBOT", "blanco", 0.95, 1.4), ("A 66 KM/H", "amarillo", 2.8, None)],
    "paradas": [("PARADA 1", "rojo", 0.57, 0.95), ("PARADA 2", "rojo", 1.29, 1.65), ("PARADA 3", "rojo", 1.97, None)],
    "esquina": [("MMM...", "blanco", 0.8, 1.35), ("¡SE ATASCA!", "amarillo", 1.75, 2.35), ("¡GOLAZO!", "amarillo", 3.0, None)],
    "cierre": [("¿QUIÉN CHUTA?", "amarillo", 0.4, None)],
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
