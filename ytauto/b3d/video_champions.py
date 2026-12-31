"""«¿Quién tiene más Champions: Cristiano o TODO el Barça?» (vídeo 230): dos torres de copas que suben un piso con cada título.

Datos (comprobados el 30-dic-2026 en UEFA.com y realmadrid.com; la de 2026 la ganó el PSG): Barça 1992, 2006, 2009, 2011 y
2015. Cristiano 2008 (Manchester United), 2014, 2016, 2017 y 2018 (Real Madrid). Modrić 2014, 2016, 2017, 2018, 2022 y
2024 (Real Madrid). La final de 2009 fue Barça-Manchester United, con Cristiano; en 1992 tenía siete años.

Escenas: gancho (Cristiano tira de un asa de la copa; de la otra, todo el Barça en fila), siete (1-0; Cristiano, de niño),
dos (2-0), primera (2-1), final (la copa baja entre las dos torres y se la lleva Messi: 3-1), cinco (4-1, 4-2, 5-2), tres
(tres seguidas: 5-5), solo (los años de cada torre y el Barça apretado), modric (seis, en una tumbona) y cierre (las tres
torres para contarlas; cae otra copa y enlaza con el gancho).

Caricaturas (parodia); camisetas de color, sin escudos ni logos. +x sale a la izquierda en pantalla: ahí va el Barça.
Guion y voz: guiones/230_champions_barca.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = None
if "--rotulos" in sys.argv:                                              # solo dibuja encima de los fotogramas: Blender no hace falta
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(champions=0.65, cristiano=1.39, todo=2.45, barca=3.11),
    "siete": dict(primera=1.13, cristiano=2.13, siete=2.77, anos=3.27),
    "dos": dict(otra=1.07, dos=1.99, cero=2.23),
    "primera": dict(cristiano=0.91, ya=1.35, suya=1.99),
    "final": dict(final=1.45, y=1.75, gana=2.09, barca=2.93),
    "cinco": dict(cuatro=0.15, uno=0.49, cuatro2=0.89, dos=1.31, cinco=1.79, dos2=2.41),
    "tres": dict(perdido=0.37, entonces=1.13, gana=1.33, seguidas=2.03, tres=2.99, cuatro=3.53, cinco=4.09, empate=4.75),
    "solo": dict(solo=0.35, mismas=1.25, barca=1.79, toda=2.13, historia=2.53),
    "modric": dict(arriba=0.57, modric=1.13, tiene=1.49, seis=1.83),
    "cierre": dict(crees=0.39, cuentalas=0.91, otra=1.29, vez=1.43),
}
AMBIENTE = {"gancho": "noche", "siete": "retro", "dos": "dia", "primera": "tarde", "final": "noche", "cinco": "rosa", "": "noche"}
TOMAS = {e: [] for e in T}                                              # los cortes van a mano: manda la torre

ANIOS = {"b": (1992, 2006, 2009, 2011, 2015), "c": (2008, 2014, 2016, 2017, 2018), "m": (2014, 2016, 2017, 2018, 2022, 2024)}
Y = -6.0
H, S, TAPA = 1.2, 1.9, 0.42                                              # piso (una copa), escala de la copa y grosor de la plataforma
XB, XC, RB, RC = 1.28, -1.25, 1.2, 0.8
SUBE = 9                                                                # fotogramas que tarda en subir un piso
FRENTE = math.pi
GRANA, AZUL, BLANCO, ORO = (165, 0, 68), (0, 77, 152), (246, 246, 250), (255, 204, 58)
MARINO, ROJO, VERDE, MORADO = (16, 24, 66), (206, 24, 36), (0, 118, 72), (86, 66, 170)

OUT = "/tmp"

if bpy is not None:
    from . import fondos, fx
    from . import video_barca as vb
    from . import video_cabeza as vcab
    from . import video_mano as vmn
    from . import video_temblor as vt
    from .core import attach, cube, dome, key, limb, mat, pivot, smooth, sphere, srgb
    from .escenario import cesped, cielo, lineas, vallas
    from .famosos import GUARDIOLA, coronilla, diadema, melena, tupe_cr
    from .manos import PALMA, agarra
    from .personaje import HEAD_C, HEAD_R, PELVIS_Z, Personaje
    from .pulido import finalizar
    from .core import world
    from .video_barca import visible
    from .video_bernabeu import copa_europa
    from .video_iberia import _mat, numero
    from .video_maldicion import confeti_desde
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, _caja, _cilindro, _vacio


def _set_out(o):
    global OUT
    OUT = o
    vmn._set_out(o)


# ------------------------------------------------------------------ personajes
ROPA = {"blanco": dict(kit=BLANCO, pantalon=BLANCO, medias=BLANCO, ribete=ORO),
        "rojo": dict(kit=ROJO, pantalon=BLANCO, medias=(24, 24, 30), ribete=BLANCO)}


def cristiano(ropa="blanco", alto=1.87, n="cr7"):
    p = Personaje(n, num="7", pelo="rapado", pelo_col=(38, 26, 18), piel=(222, 168, 128), ojos=(70, 45, 25), **ROPA[ropa]).build()
    tupe_cr(p, (38, 26, 18))
    return _alto(p, alto)


def cristiano_crio():
    """Con siete años: flequillo, camiseta que le queda grande y pantalón verde."""
    p = Personaje("crio", kit=ROJO, num="7", pelo="raya", pelo_col=(58, 38, 24), piel=(228, 178, 140), ojos=(70, 45, 25),
                  pantalon=VERDE, medias=BLANCO, ribete=VERDE).build()
    return _alto(p, 1.22)


def _culé(n, num, alto, **kw):
    return _alto(vt.barca(n, num, **kw), alto)


def iniesta():
    p = _culé("iniesta", "8", 1.71, pelo="calvo", pelo_col=(120, 86, 56), piel=(246, 214, 192), ojos=(70, 50, 30))
    coronilla(p, (120, 86, 56))
    return p


def ronaldinho():
    p = _culé("ronaldinho", "10", 1.81, pelo="rizos", pelo_col=(20, 14, 10), piel=(120, 78, 50), ojos=(40, 26, 16))
    melena(p, (20, 14, 10), largo=0.32, flequillo=False)
    diadema(p)
    return p


def pedri():
    return _culé("pedri", "8", 1.74, pelo="raya", pelo_col=(30, 20, 14), piel=(232, 188, 150), ojos=(50, 34, 20))


def koeman():
    return _culé("koeman", "4", 1.81, pelo="raya", pelo_col=(222, 188, 116), piel=(244, 206, 178), ojos=(90, 120, 150))


def stoichkov():
    return _culé("stoichkov", "8", 1.78, pelo="rizos", pelo_col=(24, 18, 14), piel=(226, 180, 144), ojos=(60, 44, 28))


def pep():
    return _culé("pep", "10", 1.80, pelo="raya", pelo_col=(26, 20, 16), piel=(236, 196, 166), ojos=(60, 44, 28))


def modric():
    """De blanco, con la melena rubia y la cinta."""
    p = Personaje("modric", kit=BLANCO, num="10", pelo="calvo", pelo_col=(196, 164, 110), piel=(248, 212, 186), ojos=(90, 110, 130),
                  pantalon=BLANCO, medias=BLANCO, ribete=MORADO).build()
    p.m_hair = mat("modric_pelo2", srgb(196, 164, 110), 0.5)
    cap = dome("modric_casco", (0, 0.015, HEAD_C.z + 0.01), (HEAD_R + 0.022,) * 2 + (HEAD_R + 0.03,), p.m_hair, p.neck, "top")
    cap.rotation_euler = (math.radians(-30), 0, 0)
    melena(p, (196, 164, 110), largo=0.3)
    diadema(p, (30, 34, 70))
    return _alto(p, 1.72)


# ------------------------------------------------------------------ las torres
def _brilla(nombre, col, luz=0.5, rug=0.35):
    m = bpy.data.materials.get(nombre)
    return m or mat(nombre, srgb(*col), rug, emit=luz, coat=0.5)


def _aro(nombre, r, fino, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=fino, location=(0, 0, 0), major_segments=72, minor_segments=10)
    o = bpy.context.active_object
    o.name = nombre
    o.data.materials.append(m)
    smooth(o)
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    return o


def tambor(nombre, r, cols, parent, gajos=24):
    """Plataforma de circo: gajos de dos colores, dos aros dorados y un medallón delante para la cuenta."""
    N, paso = gajos * 4, 4
    ve, ca, mi = [], [], []
    for s in range(N):
        a = 2 * math.pi * s / N
        ve += [(r * math.cos(a), r * math.sin(a), 0.0), (r * math.cos(a), r * math.sin(a), TAPA)]
    ve += [(0, 0, 0), (0, 0, TAPA)]
    for s in range(N):
        t = (s + 1) % N
        ca += [(2 * s, 2 * t, 2 * t + 1, 2 * s + 1), (2 * s + 1, 2 * t + 1, 2 * N + 1), (2 * t, 2 * s, 2 * N)]
        mi += [(s // paso) % 2] * 3
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(ve, [], ca)
    for i, c in enumerate(cols):
        me.materials.append(_mat(f"{nombre}_m{i}", c, 0.35, 0.6))
    for q, k in zip(me.polygons, mi):
        q.material_index = k
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    oro = _brilla("oro_t", ORO, 0.35, 0.25)
    for z in (0.03, TAPA - 0.03):
        _aro(f"{nombre}_aro{z}", r, 0.035, (0, 0, z), oro, parent)
    _cilindro(nombre + "_med", (0, r - 0.05, TAPA / 2), (0, r + 0.05, TAPA / 2), 0.215, _mat("medallon", MARINO, 0.3, 0.6), parent, 40)
    _aro(nombre + "_medaro", 0.215, 0.022, (0, r + 0.05, TAPA / 2), oro, parent, (math.pi / 2, 0, 0))
    return o


def _salto(u):
    """De 0 a 1 de golpe, con un poco de rebote al llegar."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    c = 1.5
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def _cifra(nombre, texto, loc, alto, m, parent):
    """Número pequeño que se lee de lejos: Inter Bold, y el bisel hacia dentro para no cerrar los huecos del 0, el 6, el 8 y el 9."""
    o = numero(nombre, texto, loc, alto, m, parent=parent)
    cu, f = o.data, "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
    if os.path.exists(f):
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    cu.extrude, cu.bevel_depth, cu.offset, cu.space_character = alto * 0.06, alto * 0.012, -alto * 0.014, 1.07
    return o


class Torre:
    """Plataforma sobre una columna de copas. base: copas que ya tiene al empezar; subidas: fotograma (24 por segundo) en que sale
    del césped cada una de las siguientes. La más antigua queda arriba, pegada a la plataforma."""

    def __init__(self, k, x, r, cols, base=0, subidas=(), fin=100, y=Y, fase=0.0, quieta=False):
        self.k, self.x, self.y, self.r, self.base, self.subidas, self.fin, self.fase, self.quieta = k, x, y, r, base, sorted(subidas), fin, fase, quieta
        self.root = _vacio("torre_" + k)
        tambor("tambor_" + k, r, cols, self.root)
        anios, total = ANIOS[k], base + len(subidas)
        for j in range(min(total + 1, len(anios)) if subidas else total):
            c = copa_europa(f"copa_{k}{j}", (0, 0, -H * (j + 1)), S)
            c.parent = self.root
            self._placa(j, anios[j])
        if total == len(anios) and subidas:                               # debajo de la última, otra: con el rebote asoma el borde
            copa_europa(f"copa_{k}x", (0, 0, -H * (total + 1)), S).parent = self.root
        for f in range(1, fin + 1):
            m = self.matriz(f)
            key(self.root, f, location=m.translation, rotation_euler=(0, self.ladeo(f), 0))
        nm = _brilla("cifra_t", (255, 216, 84), 0.7)
        fs = [1, *self.subidas, None]
        for i, (a, b) in enumerate(zip(fs, fs[1:])):
            n = _cifra(f"cuenta_{k}{i}", str(base + i), (0, r + 0.075, TAPA / 2 - 0.01), 0.35, nm, self.root)
            visible(n, a, b)
            if a > 1:
                for df, e in ((0, 0.4), (3, 1.9), (7, 1.0)):
                    key(n, a + df, scale=(e,) * 3)
        _aro(f"boca_{k}", 0.80, 0.05, (x, y, 0.02), _brilla("oro_t", ORO, 0.35, 0.25))
        _cilindro(f"hueco_{k}", (x, y, 0.004), (x, y, 0.012), 0.79, _mat("hueco", (10, 12, 26), 0.8, 0.0), verts=48)
        for i, f0 in enumerate(self.subidas):
            self._estalla(f0, i)

    def _placa(self, j, anio):
        fondo, tinta = {"b": ((150, 14, 62), ORO), "m": (BLANCO, MORADO)}.get(self.k) or ((ROJO, BLANCO) if anio == 2008 else (BLANCO, MARINO))
        z = -H * (j + 1) + 0.80
        _caja(f"placa_{self.k}{j}", (0, 0.36, z), (0.88, 0.05, 0.36), _mat(f"placa_m{fondo}", fondo, 0.4, 0.5), self.root, bisel=0.03)
        _cifra(f"anio_{self.k}{j}", str(anio), (0, 0.392, z), 0.32, _brilla(f"anio_m{tinta}", tinta, 0.25 if tinta != MARINO else 0.0), self.root)

    def _estalla(self, f0, i):
        """Sale una copa del césped: polvo, hierba, aro y un destello en la plata."""
        if not fx.activos():
            return
        p = (self.x, self.y + 0.35, 0.05)
        fx.polvo(p, f0, n=16, r=1.35, talla=0.34, fps=FPS, semilla=i, a_mano=True)
        fx.briznas(p, f0, n=34, fuerza=1.35, fps=FPS, semilla=i)
        fx.onda((self.x, self.y, 0.05), f0, r=2.0, dura=9)
        fx.destello((self.x + 0.34, self.y + 0.55, H * 0.72), f0 + 7, talla=0.55, dura=9)

    def z(self, f):
        return H * (self.base + sum(_salto((f - f0) / SUBE) for f0 in self.subidas))

    def ladeo(self, f):
        """Una torre alta se cimbrea; más, recién subida."""
        if self.quieta:
            return 0.0
        n = self.z(f) / H
        a = 0.0045 * n * math.sin(2 * math.pi * f / 62 + self.fase)
        return a + sum(0.011 * math.sqrt(min(3, n)) * math.exp(-(f - f0) / 11) * math.sin((f - f0) / 2.3) for f0 in self.subidas if f > f0)

    def matriz(self, f):
        a, z = self.ladeo(f), self.z(f)
        return Matrix.Translation((self.x + z * math.sin(a), self.y, z * math.cos(a))) @ Matrix.Rotation(a, 4, "Y")

    def punto(self, f, dx=0.0, dy=0.0, dz=0.0):
        """Punto sobre la plataforma, en el mundo."""
        return self.matriz(f) @ Vector((dx, dy, TAPA + dz))


BARÇA, CR = (GRANA, AZUL), (ROJO, BLANCO)


def torres(b0, c0, fb=(), fc=(), fin=100, cr=CR):
    return Torre("b", XB, RB, BARÇA, b0, fb, fin, fase=0.6), Torre("c", XC, RC, cr, c0, fc, fin, fase=2.4)


def mundo(brazos=0.7, botes=()):
    """Medio estadio de cada uno: a la izquierda de la pantalla, el del Barça; a la derecha, el de Cristiano."""
    cielo(sol_elev=34)
    for n in bpy.context.scene.world.node_tree.nodes:
        if n.type == "TEX_SKY":
            n.sun_rotation = math.radians(330)
    cesped()
    lineas()
    vallas(OUT)
    vt.publico([GRANA, AZUL, GRANA, (250, 204, 40), AZUL, GRANA, AZUL], ((58, 44, 120), (86, 66, 170), (48, 38, 104)), brazos=brazos, botes=list(botes),
               cols2=[BLANCO, BLANCO, (250, 210, 80), BLANCO, MORADO, BLANCO, ROJO])
    luz = 0.26 if fondos.ambiente() == "noche" else 0.06                  # de noche la plata solo refleja cielo oscuro
    for m in bpy.data.materials:
        if m.name.startswith("plata_europa"):
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (0.72, 0.80, 1.0, 1), luz


# ------------------------------------------------------------------ movimiento
def viaja(p, torre, dx, dy, yaw=FRENTE, saltos=(), hasta=None):
    """De pie sobre la plataforma, en cada fotograma. saltos: [(fotograma, altura, duración)]; yaw: número o [(fotograma, giro)]."""
    p.root["pisa"], p.root["pisa_z"] = torre.root.name, TAPA
    giros = [(1, yaw)] if isinstance(yaw, (int, float)) else yaw

    def giro(f):
        for (a, u), (b, v) in zip(giros, giros[1:]):
            if a <= f < b:
                s = (f - a) / (b - a)
                return u + (v - u) * s * s * (3 - 2 * s)
        return giros[-1][1] if f >= giros[-1][0] else giros[0][1]
    for f in range(1, (hasta or torre.fin) + 1):
        h = sum(4 * a * u * (1 - u) for f0, a, d in saltos for u in [(f - f0) / d] if 0 < u < 1)
        p.place(torre.punto(f, dx, dy, h), giro(f), f)


def botes_de(torre, alto=0.30, retraso=0):
    return [(f0 + 4 + retraso, alto, 10) for f0 in torre.subidas]


def sacude(p, f0, alza=(2.25, 2.25), d=0):
    """La plataforma sube de golpe: dobla las piernas, despega un palmo con los brazos arriba y cae flexionado."""
    f0 += d
    p.pose(f0 + 2, hips=(-0.8, -0.8), knees=(1.45, 1.45), shoulders=((0.35, 0.5), (0.35, -0.5)), elbows=(-0.5, -0.5), lean=0.28, pelvis_z=-0.14)
    p.pose(f0 + 7, hips=(-0.25, 0.12), knees=(0.45, 0.3), shoulders=((-0.5, alza[0]), (-0.5, -alza[1])), elbows=(-0.4, -0.4), lean=-0.06)
    p.pose(f0 + 14, hips=(-0.5, -0.5), knees=(1.0, 1.0), shoulders=((0.0, 1.35), (0.0, -1.35)), elbows=(-0.5, -0.5), lean=0.16, pelvis_z=-0.07)


def fiesta(p, f0, f1, cada=6, alto=2.2, d=0):
    """Brazos arriba, uno más que otro, y la cabeza a su ritmo."""
    for k, f in enumerate(range(f0 + d, f1 + 1, cada)):
        a, b = (alto, alto - 0.5) if k % 2 else (alto - 0.5, alto)
        p.pose(f, hips=(-0.12 * (k % 2), -0.12 * (1 - k % 2)), knees=(0.28 * (k % 2) + 0.05, 0.28 * (1 - k % 2) + 0.05), shoulders=((-0.35, a), (-0.35, -b)),
               elbows=(-0.35, -0.35), lean=-0.04)
        p.cabeza(f, 0.10 * (-1) ** k, 0.06, 0.08 * (-1) ** k)


def frota(p, f, k):
    """Se frota las manos: palma con palma delante del pecho."""
    p.pose(f, lean=0.10)
    m, d = world(p.torso) @ Matrix.Translation((0, 0, -PELVIS_Z - 0.05)), 0.035 * (-1) ** k
    agarra(p, f, codo_fuera=0.7, L=m @ Vector((-0.045, -0.38, 1.10 + d)), R=m @ Vector((0.045, -0.38, 1.10 - d)))


def yo_solo(p, f, d=0.0):
    """Las dos manos se señalan el pecho."""
    p.pose(f, lean=-0.08)
    m = world(p.torso) @ Matrix.Translation((0, 0, -PELVIS_Z - 0.05))
    agarra(p, f, codo_fuera=1.1, L=m @ Vector((-0.12, -0.33 - d, 1.16)), R=m @ Vector((0.12, -0.33 - d, 1.16)))


def manos_cabeza(p, f):
    p.pose(f, shoulders=((-2.3, 0.85), (-2.3, -0.85)), elbows=(-2.3, -2.3), lean=-0.05)


def clavado(p, f, golpe=0.0):
    """El final del salto de Cristiano: pecho fuera, piernas abiertas y brazos abajo y atrás."""
    p.pose(f, hips=(-0.12 - 0.35 * golpe,) * 2, knees=(0.12 + 0.6 * golpe,) * 2, shoulders=((0.4, 0.62), (0.4, -0.62)), elbows=(-0.08, -0.08),
           lean=-0.12 + 0.3 * golpe, pelvis_z=-0.03 - 0.07 * golpe)
    for nm, sg in (("L", 1), ("R", -1)):
        r = p.hip[nm].rotation_euler
        key(p.hip[nm], f, rotation_euler=(r[0], sg * 0.30, 0))


def con(torre, f0, f1, cam, mira, k=1.0, kc=None, paso=3):
    """Claves de una cámara que acompaña a la plataforma: cam y mira van a la altura de la tapa (por k y kc)."""
    kc = k if kc is None else kc
    fs = [*range(f0, f1, paso), f1]
    return [(f, (cam[0], cam[1], cam[2] + kc * torre.z(f)), (mira[0], mira[1], mira[2] + k * torre.z(f))) for f in fs]


PUESTOS = {"messi": (-0.43, 0.34), "iniesta": (0.43, 0.34), "ronaldinho": (0.90, -0.56), "ney": (-0.90, -0.56)}


def plantel(torre, quien=("messi", "iniesta", "ronaldinho", "ney"), joven=False, saltos=None):
    """Los del Barça, cada uno en su sitio de la plataforma."""
    crea = {"messi": vcab.messi_2009 if joven else vb.messi, "iniesta": iniesta, "ronaldinho": ronaldinho, "ney": vt.neymar}
    out = {}
    for i, q in enumerate(quien):
        p = out[q] = crea[q]()
        p.reposo(1)
        dx, dy = PUESTOS[q]
        viaja(p, torre, dx, dy, FRENTE, botes_de(torre, 0.24 + 0.05 * (i % 3), i % 3) if saltos is None else saltos)
    return out


# ------------------------------------------------------------------ escenas
def _tira(p, f, x, yaw, echado, manos, cabeza, lean=0.10):
    """Un fotograma tirando: el cuerpo entero echado hacia atrás sobre los pies y las palmas en su sitio."""
    key(p.root, f, location=Vector((x, Y, 0)), rotation_euler=(echado, 0, yaw))
    p.pose(f, hips=(-0.62, -0.02), knees=(0.62, 0.22), lean=lean)
    p.cabeza(f, cabeza, 0.16 - 0.75 * (lean - 0.10), 0.0)
    return agarra(p, f, **manos)


def _espalda(p):
    """Los dos agarres en la espalda del de delante."""
    m = world(p.torso)
    return [m @ Vector((sx * 0.22, 0.18, 1.10 - PELVIS_Z - 0.05)) for sx in (-1, 1)]


def s_gancho(sc, dur):
    """Fotograma 0: ya están tirando de las asas. A la derecha, Cristiano; a la izquierda, Messi y, detrás, todo el Barça en fila."""
    t = T["gancho"]
    fin, s = F(dur) + 4, 2.6
    fc, fb, fz = F(t["cristiano"]), F(t["todo"]), F(t["barca"])
    copa = copa_europa("copa_g", (0, Y, 0), s)
    c = cristiano()
    fila = [vb.messi(), iniesta(), ronaldinho(), vt.neymar(), _alto(GUARDIOLA("pep"), 1.80)]

    def centro(f):                                                      # gana terreno Cristiano y luego se lo llevan
        cl = [(1, 0.0), (fc + 8, -0.16), (fb, -0.02), (F(dur) + 4, 0.62)]
        for (a, u), (b, v) in zip(cl, cl[1:]):
            if a <= f <= b:
                q = (f - a) / (b - a)
                return u + (v - u) * q * q * (3 - 2 * q) + 0.05 * math.sin(2 * math.pi * f / 13)
        return cl[-1][1]
    corto = {}
    for f in range(1, fin + 1):
        cx = centro(f)
        a = 0.35 * cx + 0.07 * math.sin(2 * math.pi * f / 13 + 0.5)
        key(copa, f, location=Vector((cx, Y, 0)), rotation_euler=(0, a, 0))
        m = Matrix.Translation((cx, Y, 0)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Scale(s, 4)
        asa = lambda sg, z, y: m @ Vector((sg * 0.352, y, z))            # noqa: E731
        yb, yc = -(math.pi / 2 + 0.42), math.pi / 2 + 0.42
        xc, xb = asa(-1, 0.47, 0).x + 0.05, asa(1, 0.47, 0).x - 0.05       # los pies, casi debajo del asa
        r = [_tira(c, f, xc, yc, -0.35 + 0.05 * math.sin(2 * math.pi * f / 13), dict(L=asa(-1, 0.52, 0.03), R=asa(-1, 0.43, -0.02)), 0.55)]
        antes = None
        for i, p in enumerate(fila):
            x, lean, echado = xb + (0.42 + 0.87 * i if i else 0.0), 0.10 if i == 0 else 0.50, -0.32 if i == 0 else -0.24
            if i == 0:
                mn = dict(R=asa(1, 0.52, 0.03), L=asa(1, 0.43, -0.02))
            else:
                i0, d0 = _espalda(antes)
                mn = dict(L=i0, R=d0)
            r.append(_tira(p, f, x, yb, echado - 0.05 * math.sin(2 * math.pi * f / 13 - 0.35 * i), mn, -0.55 - 0.12 * (i % 2), lean))
            antes = p
        for i, q in enumerate(r):
            corto[i] = max(corto.get(i, 0), *q.values())
    print("manos, lo que falta (m):", {i: round(v, 2) for i, v in corto.items()}, flush=True)
    c.expresion(1, "enfadado")
    c.expresion(fc - 1, "grito")
    c.expresion(fz, "sorpresa")
    for i, p in enumerate(fila):
        p.expresion(1, ("enfadado", "grito", "feliz", "grito", "enfadado")[i])
        vida(p, dur, 2301 + i)
    vida(c, dur, 2300)
    for i, f in enumerate(range(fb, F(dur), 7)):                         # le patinan los tacos
        fx.briznas((centro(f) - 0.8, Y + 0.1, 0.03), f, n=12, fuerza=0.7, fps=FPS, semilla=i, rumbo=(0.8, 0.2, 0))
    mundo(brazos=0.9, botes=[(0.0, 99, 0.2)])
    vmn.planos(sc, [(24, [(1, (-0.40, -1.35, 1.10), (-0.06, Y, 1.50)), (fc - 2, (-0.2, -1.75, 1.2), (-0.10, Y, 1.46))]),
                    (38, [(fc - 1, (-0.35, -3.1, 1.45), (-1.18, Y, 1.62)), (F(1.98), (-0.42, -3.4, 1.45), (-1.22, Y, 1.62))]),
                    (27, [(F(1.98) + 1, (0.95, -2.7, 1.35), (1.15, Y, 1.35)), (fz - 1, (4.3, -2.5, 1.5), (4.1, Y, 1.35))]),
                    (24, [(fz, (0.9, -0.7, 1.9), (1.05, Y, 1.15)), (F(dur), (0.95, -0.4, 2.1), (1.2, Y, 1.15))])],
               temblores=[(fz, 8, 0.03)])


def _globo_siete(p, f_fin):
    """Globo dorado con forma de 7, atado a la mano izquierda: cumple siete. Llámalo con la mano ya en su sitio."""
    r = _vacio("globo7", world(p.el["L"]) @ PALMA["L"])
    n = numero("globo7_n", "7", (0, 0, 0.98), 0.62, _brilla("globo_oro", (255, 196, 40), 0.25, 0.18), parent=r)
    n.data.extrude, n.data.bevel_depth = 0.055, 0.05
    limb("hilo7", (0, 0, -0.10), (0, 0, 0.70), 0.011, _brilla("hilo", (250, 250, 250), 0.3), None, verts=8).parent = r
    for f in range(1, f_fin + 1, 4):
        key(r, f, rotation_euler=(0.03 * math.sin(f / 7), 0.05 + 0.06 * math.sin(f / 11), 0))
    return r


def _piruleta(p):
    """En la mano derecha, con el antebrazo hacia arriba: queda de cara a la cámara, junto a la boca."""
    e = p.el["R"]
    limb("palo_pi", (0.03, 0.0, -0.32), (-0.02, -0.02, -0.52), 0.016, _mat("palo_pi_m", (250, 250, 250), 0.4, 0.3), None, verts=10).parent = e
    for i, (r, c) in enumerate(((0.185, (244, 70, 120)), (0.130, (255, 250, 250)), (0.075, (244, 70, 120)))):
        g = 0.030 + 0.006 * i
        _cilindro(f"piru{i}", (-0.03, -g, -0.66), (-0.03, g, -0.66), r, _mat(f"piru_m{i % 2}", c, 0.15, 1.0), None, 40).parent = e


def s_siete(sc, dur):
    """1992: sale la primera copa bajo los del Barça. En la otra plataforma, a ras de suelo, un Cristiano de siete años con su piruleta."""
    t = T["siete"]
    fin = F(dur) + 4
    f1, fc, fa = F(t["primera"]) - 2, F(t["cristiano"]) - 2, F(t["anos"])
    b, c = torres(0, 0, (f1,), (), fin)
    for i, (p, (dx, dy)) in enumerate(zip((pep(), koeman(), stoichkov()), ((-0.74, -0.10), (0.0, 0.48), (0.74, -0.10)))):
        p.reposo(1)
        viaja(p, b, dx, dy, FRENTE, botes_de(b, 0.26 + 0.06 * i, i))
        p.expresion(1, ("picaro", "feliz", "feliz")[i])
        jarras(p, 8 + 2 * i)
        jarras(p, f1 - 1)
        sacude(p, f1, d=i)
        fiesta(p, f1 + 20, fin, d=i)
        p.expresion(f1 + 2, "sorpresa")
        p.expresion(f1 + 8, "grito" if i == 1 else "feliz")
        vida(p, dur, 2310 + i)
    k = cristiano_crio()
    viaja(k, c, 0.0, 0.25, FRENTE)
    lame = dict(shoulders=((-0.25, 0.55), (-1.05, 0.05)), elbows=(-1.0, -2.05))
    for i, f in enumerate(range(1, fa - 3, 7)):                          # lame la piruleta sin quitar ojo a la torre
        k.pose(f, shoulders=(lame["shoulders"][0], (-1.05 - 0.10 * (i % 2), 0.05)), elbows=(-1.0, -2.05 - 0.12 * (i % 2)))
    k.pose(fa + 3, shoulders=((-0.25, 0.55), (-0.35, -0.35)), elbows=(-1.0, -1.3))      # baja la piruleta: «algún día…»
    k.expresion(1, "sorpresa")
    k.cabeza(1, -0.45, -0.32)
    k.cabeza(F(t["siete"]) - 3, -0.45, -0.32)
    k.cabeza(F(t["siete"]) + 4, 0.0, 0.0)
    k.expresion(F(t["siete"]) + 3, "feliz")
    k.expresion(fa + 2, "picaro")
    k.cabeza(fa + 4, 0.0, 0.10, 0.10)
    _piruleta(k)
    _globo_siete(k, fin)
    vida(k, dur, 2314)
    confeti_desde((XB, Y, 1.6), 1.6, 3.4, 90, f1, fin + 12, 2315, [GRANA, AZUL, ORO, BLANCO])
    mundo(brazos=0.6, botes=[(t["primera"], 2.1, 0.3)])
    vmn.planos(sc, [(30, [(1, (XB - 0.5, -2.1, 1.35), (XB - 0.02, Y, 1.62)), (f1 - 3, (XB - 0.35, -2.4, 1.35), (XB - 0.02, Y, 1.62))]),
                    (25, con(b, f1 - 2, fc - 1, (XB + 1.35, -1.8, 0.60), (XB - 0.05, Y, 1.24), 0.95, 0.35)),
                    (32, [(fc, (XC + 0.55, -2.55, 1.25), (XC + 0.12, Y, 1.42)), (F(dur), (XC + 0.25, -3.05, 1.35), (XC + 0.10, Y, 1.50))])],
               temblores=[(f1 + 1, 9, 0.07)])


def jarras(p, f, lean=0.0):
    p.pose(f, shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5), lean=lean)


def _shaka(p, f, k):
    """Ronaldinho baila con el pulgar y el meñique fuera."""
    a = 0.35 * (-1) ** k
    p.pose(f, hips=(-0.18 * (k % 2), -0.18 * (1 - k % 2)), knees=(0.36 * (k % 2), 0.36 * (1 - k % 2)), shoulders=((-0.9 + a, 1.5), (-0.9 - a, -1.5)), elbows=(-1.5, -1.5), twist=0.10 * (-1) ** k)
    p.cabeza(f, 0.0, 0.05, 0.12 * (-1) ** k)


def s_dos(sc, dur):
    """2006: segundo piso con Ronaldinho bailando. Cristiano, ya mayor y de rojo, los mira desde abajo con los brazos en jarras."""
    t = T["dos"]
    fin = F(dur) + 4
    f1, fd = F(t["otra"]) - 1, F(t["dos"]) - 2
    b, c = torres(1, 0, (f1,), (), fin)
    ps = plantel(b, ("messi", "iniesta", "ronaldinho"), joven=True)
    viaja(ps["ronaldinho"], b, -0.02, 0.50, FRENTE, botes_de(b, 0.34))    # hoy va delante
    viaja(ps["messi"], b, -0.72, -0.12, FRENTE, botes_de(b, 0.26, 1))
    viaja(ps["iniesta"], b, 0.72, -0.12, FRENTE, botes_de(b, 0.22, 2))
    for i, (q, p) in enumerate(ps.items()):
        p.expresion(1, "feliz" if q == "ronaldinho" else "picaro")
        if q == "ronaldinho":
            for k, f in enumerate(range(1, f1 - 2, 6)):
                _shaka(p, f, k)
        else:
            p.reposo(f1 - 1)
        sacude(p, f1, d=i)
        p.expresion(f1 + 2, "sorpresa")
        p.expresion(f1 + 9, "feliz")
        fiesta(p, f1 + 20, fin, d=i)
        vida(p, dur, 2320 + i)
    r = cristiano("rojo")
    viaja(r, c, 0.0, 0.1, FRENTE + 0.25)
    jarras(r, 1, -0.05)
    jarras(r, fin, -0.05)
    r.expresion(1, "enfadado")
    r.cabeza(1, -0.95, -0.45)
    r.cabeza(F(t["cero"]) - 3, -0.95, -0.45)
    r.cabeza(F(t["cero"]) + 3, -0.62, -0.42)                             # y a cámara: «ya veréis»
    r.expresion(F(t["cero"]) + 2, "picaro")
    for i, f in enumerate(range(fd, fin, 4)):                            # tamborilea con el pie
        key(r.hip["R"], f, rotation_euler=(-0.22 * (i % 2), 0, 0))
    vida(r, dur, 2324)
    confeti_desde((XB, Y, 2.8), 1.6, 3.4, 90, f1, fin + 12, 2325, [GRANA, AZUL, ORO, BLANCO])
    mundo(brazos=0.8, botes=[(t["otra"], 2.0, 0.3)])
    vmn.planos(sc, [(30, [(1, (XB - 0.45, -2.0, 2.55), (XB - 0.02, Y, 2.95)), (f1 - 3, (XB - 0.25, -2.4, 2.6), (XB - 0.02, Y, 2.95))]),
                    (24, con(b, f1 - 2, fd - 1, (XB + 1.5, -1.75, -0.60), (XB - 0.05, Y, 0.86), 1.0, 1.0)),
                    (30, [(fd, (XC + 1.55, -2.9, 4.6), (XC + 0.12, Y, 1.25)), (F(dur), (XC + 1.05, -2.7, 3.9), (XC + 0.05, Y, 1.40))])],
               temblores=[(f1 + 1, 9, 0.07)])


def s_primera(sc, dur):
    """2008: por fin la suya. Se frota las manos, sale la copa y cae clavado."""
    t = T["primera"]
    fin = F(dur) + 4
    f1, fs = F(t["ya"]) - 1, F(t["suya"])
    b, c = torres(2, 0, (), (f1,), fin)
    ps = plantel(b, ("messi", "iniesta", "ronaldinho"), joven=True)
    for i, (q, p) in enumerate(ps.items()):
        p.cabeza(1, 0.55, 0.28)
        jarras(p, 1)
        p.expresion(1, "picaro")
        p.expresion(f1 + 4 + i, "sorpresa")
        p.cabeza(f1 + 6, 0.55, 0.12)
        vida(p, dur, 2330 + i)
    r = cristiano("rojo")
    viaja(r, c, 0.0, 0.1, [(1, FRENTE + 0.3), (f1 + 4, FRENTE + 0.3), (fs + 1, FRENTE - 2 * math.pi)], [(f1 + 4, 0.62, fs - f1 - 3)])
    for k, f in enumerate(range(1, f1 - 5, 4)):                          # se frota las manos
        frota(r, f, k)
    r.expresion(1, "picaro")
    r.pose(f1 - 2, hips=(-0.9, -0.9), knees=(1.6, 1.6), shoulders=((0.8, 0.2), (0.8, -0.2)), elbows=(-0.3, -0.3), lean=0.45, pelvis_z=-0.20)
    r.pose(f1 + 5, hips=(0.2, -0.45), knees=(0.2, 0.9), shoulders=((-1.9, 0.9), (0.4, -0.6)), elbows=(-0.2, -0.4), lean=-0.05)
    r.pose((f1 + 4 + fs) // 2 + 1, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((-1.2, -0.4), (-1.2, 0.4)), elbows=(-1.7, -1.7))
    clavado(r, fs + 1, 1.0)
    clavado(r, fs + 5, 0.0)
    clavado(r, fin, 0.0)
    r.expresion(f1 - 2, "enfadado")
    r.expresion(f1 + 4, "grito")
    r.cabeza(1, 0.0, 0.05)
    r.cabeza(fs + 1, 0.0, 0.05)
    r.cabeza(fs + 5, 0.0, -0.10)
    vida(r, dur, 2334)
    confeti_desde((XC, Y, 1.8), 1.5, 3.4, 90, f1 + 6, fin + 12, 2335, [ROJO, BLANCO, ORO])
    mundo(brazos=0.8, botes=[(t["ya"], 9, 0.35)])
    vmn.planos(sc, [(32, [(1, (XC - 0.35, -2.3, 1.35), (XC, Y, 1.62)), (f1 - 3, (XC - 0.1, -2.6, 1.4), (XC, Y, 1.66))]),
                    (24, con(c, f1 - 2, fs - 1, (XC - 1.45, -1.75, 0.50), (XC + 0.05, Y, 1.22), 1.0, 0.25)),
                    (28, [(fs, (XC + 0.25, -2.0, 2.35), (XC + 0.05, Y, 2.75)), (F(dur), (XC + 0.45, -1.4, 2.5), (XC + 0.35, Y, 2.95))])],
               temblores=[(f1 + 1, 8, 0.06), (fs + 1, 7, 0.05)])


def s_final(sc, dur):
    """2009: la copa baja entre las dos torres. Saltan los dos: Cristiano, un piso más abajo, no llega; Messi la caza en el aire."""
    t = T["final"]
    fin = F(dur) + 4
    fv, fy, fg, fb = F(t["final"]), F(t["y"]), F(t["gana"]), F(t["barca"]) - 1
    b, c = torres(2, 1, (fb,), (), fin)
    sm = 1.25                                                            # escala de la copa
    ps = plantel(b, ("iniesta", "ney"), saltos=[(fb + 5, 0.26, 10)])
    viaja(ps["iniesta"], b, 0.74, 0.06, FRENTE - 0.5, [(fb + 5, 0.26, 10)])
    viaja(ps["ney"], b, 0.10, -0.74, FRENTE - 0.35, [(fb + 6, 0.3, 10)])
    messi = vcab.messi_2009()
    x0, x1, alto, f0, f1 = -0.42, -0.98, 1.42, fg - 1, fb - 5              # salta hacia el hueco y vuelve
    fc = f0 + round(0.52 * (f1 - f0))                                     # la caza en lo más alto
    messi.root["pisa"], messi.root["pisa_z"] = b.root.name, TAPA

    def sitio(f):
        u = min(1.0, max(0.0, (f - f0) / (f1 - f0)))
        h = 4 * alto * u * (1 - u)
        w = (f - fb - 4) / 10
        return b.punto(f, x0 + (x1 - x0) * math.sin(math.pi * u), 0.30, h + (4 * 0.24 * w * (1 - w) if 0 < w < 1 else 0))
    for f in range(1, fin + 1):
        messi.place(sitio(f), FRENTE - 0.35, f)
    copa = copa_europa("copa_f", (0, 0, 0), sm)
    abrazo = lambda f: sitio(f) + Vector((-0.10, 0.44, 0.52))             # noqa: E731
    pc = abrazo(fc)
    for f in range(1, fin + 1):
        if f <= fc:                                                      # baja del cielo dando vueltas y espera
            u = min(1.0, f / fv)
            q = pc + Vector((0, 0, 6.4 * (1 - u) ** 2 + 0.06 * math.sin(f / 5) * min(1, (fc - f) / 6)))
            g = 2 * math.pi * (1 - min(1.0, f / fc)) * 1.5
        else:
            q, g = abrazo(f), 0.0
        key(copa, f, location=q, rotation_euler=(0, 0, g))
    messi.expresion(1, "picaro")
    messi.cabeza(1, -0.25, -0.42)
    messi.cabeza(fg - 8, -0.25, -0.42)
    messi.reposo(1)
    messi.reposo(fg - 9)
    messi.pose(fg - 3, hips=(-1.0, -1.0), knees=(1.7, 1.7), shoulders=((0.9, 0.2), (0.9, -0.2)), elbows=(-0.3, -0.3), lean=0.45, pelvis_z=-0.22)
    messi.expresion(fg - 4, "enfadado")
    messi.expresion(fg + 2, "grito")
    messi.expresion(fc + 6, "feliz")
    messi.cabeza(fc - 1, -0.10, -0.05)
    messi.cabeza(fc + 10, 0.0, 0.0)
    for f in range(fg + 1, fin + 1):                                     # brazos hacia la copa y, desde que la caza, agarrado a las asas
        u = min(1.0, (f - fg) / max(1, fc - fg))
        cae = _cresta(f, f1, 4) + _cresta(f, fb + 14, 4)
        messi.pose(f, hips=(-0.35 * (f < f1) - 0.6 * cae, 0.35 * (f < f1) - 0.6 * cae), knees=(0.5 * (f < f1) + 1.0 * cae + 0.05, 0.8 * (f < f1) + 1.0 * cae + 0.05),
                   lean=0.18 * cae, pelvis_z=-0.08 * cae)
        q = Matrix.Translation(_en(copa, f)) @ Matrix.Rotation(_giro(copa, f), 4, "Z") @ Matrix.Scale(sm, 4)
        d = 1 - u
        agarra(messi, f, L=q @ Vector((0.33, 0.0, 0.42)) + Vector((0.05 * d, -0.25 * d, 0)), R=q @ Vector((-0.33, 0.0, 0.42)) + Vector((-0.05 * d, -0.25 * d, 0)))
    vida(messi, dur, 2340)
    for i, (q, p) in enumerate(ps.items()):
        p.expresion(1, "sorpresa")
        p.cabeza(1, 0.0, -0.40)
        p.cabeza(fb - 3, 0.1, 0.0)
        p.pose(1, shoulders=((-0.6, 0.3), (-0.6, -0.3)), elbows=(-1.4, -1.4))
        p.pose(fb - 2, shoulders=((-0.6, 0.3), (-0.6, -0.3)), elbows=(-1.4, -1.4))
        sacude(p, fb, d=i)
        fiesta(p, fb + 18, fin, d=i)
        p.expresion(fc, "grito")
        vida(p, dur, 2341 + i)
    r = cristiano("rojo")
    a0, a1 = fg - 1, fb - 9
    viaja(r, c, 0.16, 0.22, [(1, FRENTE + 0.35), (a1, FRENTE + 0.35), (a1 + 8, FRENTE)], [(a0, 0.62, a1 - a0)])
    r.reposo(1)
    r.expresion(1, "picaro")
    r.cabeza(1, 0.15, -0.50)
    r.reposo(fg - 9)
    r.pose(fg - 3, hips=(-1.0, -1.0), knees=(1.7, 1.7), shoulders=((0.9, 0.2), (0.9, -0.2)), elbows=(-0.3, -0.3), lean=0.45, pelvis_z=-0.22)
    r.pose(a0 + 5, hips=(-0.3, 0.3), knees=(0.4, 0.8), shoulders=((-2.75, 0.55), (-2.75, -0.55)), elbows=(-0.1, -0.1), lean=-0.08)
    r.pose(a1 - 2, hips=(-0.2, 0.2), knees=(0.3, 0.5), shoulders=((-2.6, 0.75), (-2.6, -0.75)), elbows=(-0.2, -0.2))
    r.pose(a1 + 2, hips=(-0.7, -0.7), knees=(1.3, 1.3), shoulders=((-0.4, 1.2), (-0.4, -1.2)), elbows=(-0.3, -0.3), lean=0.35, pelvis_z=-0.12)
    r.pose(a1 + 9, hips=(-0.1, -0.1), knees=(0.2, 0.2), shoulders=((0.1, 0.15), (0.1, -0.15)), elbows=(-0.1, -0.1), lean=0.22)     # hombros caídos
    r.expresion(fg - 4, "enfadado")
    r.expresion(fg + 2, "grito")
    r.expresion(a1 - 1, "sorpresa")
    r.expresion(a1 + 8, "triste")
    r.cabeza(a1 - 1, 0.15, -0.35)
    r.cabeza(a1 + 9, 0.0, 0.32)
    vida(r, dur, 2344)
    fx.destello(tuple(pc + Vector((0.42, 0.35, 0.15))), fc, talla=0.5, dura=8)
    confeti_desde((XB, Y, 4.0), 1.6, 3.4, 90, fb, fin + 12, 2345, [GRANA, AZUL, ORO, BLANCO])
    mundo(brazos=0.9, botes=[(t["gana"], 9, 0.3)])
    zc = pc.z
    vmn.planos(sc, [(23, [(1, (0.15, -0.3, 2.3), (0.10, Y, 3.9)), (fv - 3, (0.12, -0.7, 2.5), (0.10, Y, 3.7))]),
                    (42, [(fv - 2, (XC + 0.75, -2.9, 3.35), (XC + 0.12, Y, 3.62)), (fy - 1, (XC + 0.65, -3.1, 3.4), (XC + 0.12, Y, 3.62))]),
                    (42, [(fy, (XB - 1.0, -2.9, 4.55), (XB - 0.45, Y, 4.72)), (fg - 4, (XB - 0.9, -3.1, 4.55), (XB - 0.45, Y, 4.72))]),
                    (25, [(fg - 3, (-0.05, -1.0, 2.5), (-0.02, Y, 3.9)), (fc, (-0.05, -1.2, 2.9), (0.02, Y, zc - 0.6)), (fb - 3, (-0.05, -1.0, 3.1), (0.02, Y, 3.9))]),
                    (27, con(b, fb - 2, F(dur), (XB - 0.6, -1.7, 1.35), (XB - 0.30, Y, 1.55)))],
               temblores=[(fb + 1, 9, 0.07)])


def _cresta(f, f0, w):
    """1 en f0 y 0 a w fotogramas."""
    return max(0.0, 1 - abs(f - f0) / w)


def _en(o, f):
    """Posición con clave en el fotograma f."""
    from .core import _find_fcurve
    return Vector([_find_fcurve(o, "location", i).evaluate(f) for i in range(3)])


def _giro(o, f):
    from .core import _find_fcurve
    return _find_fcurve(o, "rotation_euler", 2).evaluate(f)


def s_cinco(sc, dur):
    """2011, 2014 y 2015, una copa por frase: a Cristiano le dura medio segundo la alegría."""
    t = T["cinco"]
    fin = F(dur) + 4
    f1, f2, f3 = F(t["cuatro"] + 0.05), F(t["cuatro2"] + 0.03), F(t["cinco"]) - 1
    b, c = torres(3, 1, (f1, f3), (f2,), fin)
    ps = plantel(b)
    for i, (q, p) in enumerate(ps.items()):
        if q in ("ney", "ronaldinho"):                                  # llegan con la de 2015 (en el corte)
            z = dict((f, None) for f in range(1, f3 - 1))
            for f in z:
                key(p.root, f, location=Vector((XB, Y, -30)))
        p.expresion(1, "feliz")
        sacude(p, f1, d=i % 2)
        fiesta(p, f1 + 18, f3 - 2, d=i)
        sacude(p, f3, d=i % 2)
        p.expresion(f3 + 3, "grito" if i % 2 else "feliz")
        for k, f in enumerate(range(f3 + 18, fin + 1, 4)):               # «¡adiós!»: saludan hacia abajo
            p.pose(f, shoulders=((0.05, 0.2), (-0.55, -1.85 + 0.35 * (-1) ** k)), elbows=(-0.2, -0.55), lean=0.10)
            p.cabeza(f, 0.45, 0.30)
        vida(p, dur, 2350 + i)
    r = cristiano()
    viaja(r, c, 0.0, 0.15, FRENTE, botes_de(c, 0.42))
    r.reposo(1)
    r.expresion(1, "enfadado")
    r.pose(f2 - 1, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    sacude(r, f2)
    r.expresion(f2 + 3, "grito")
    r.pose(f2 + 19, shoulders=((-0.4, 2.2), (-0.4, -2.2)), elbows=(-0.3, -0.3), lean=-0.06)
    r.expresion(f3 + 2, "sorpresa")
    r.cabeza(f3 - 2, 0.0, 0.0)
    r.cabeza(f3 + 5, -0.75, -0.50)
    r.pose(f3 + 8, shoulders=((0.0, 0.2), (0.0, -0.2)), elbows=(-0.1, -0.1), lean=0.10)     # se le caen los brazos
    r.expresion(F(t["dos2"]), "triste")
    vida(r, dur, 2354)
    confeti_desde((XB, Y, 5.0), 1.6, 3.6, 60, f1, f2 + 4, 2355, [GRANA, AZUL, ORO, BLANCO])
    confeti_desde((XC, Y, 3.0), 1.4, 3.2, 50, f2 + 3, f3 + 2, 2356, [BLANCO, ORO])
    confeti_desde((XB, Y, 6.2), 1.7, 3.6, 90, f3, fin + 14, 2357, [GRANA, AZUL, ORO, BLANCO])
    mundo(brazos=0.9, botes=[(0.2, 0.9, 0.3), (t["cinco"], 9, 0.35)])
    vmn.planos(sc, [(25, con(b, 1, f2 - 2, (XB + 1.35, -2.0, -0.95), (XB - 0.05, Y, 0.85), 1.0, 0.9)),
                    (28, con(c, f2 - 1, f3 - 2, (XC - 0.85, -1.85, 0.95), (XC + 0.05, Y, 1.50), 1.0, 0.85)),
                    (24, [(f3 - 1, (0.12, 1.0, 2.4), (0.12, Y, 4.6)), (f3 + 8, (0.12, 1.3, 2.9), (0.12, Y, 5.3)), (F(dur), (0.12, 1.55, 3.3), (0.12, Y, 5.4))])],
               temblores=[(f1 + 1, 7, 0.05), (f2 + 1, 7, 0.05), (f3 + 1, 10, 0.08)])


def _nube_lluvia(c, f_fin, f_adios):
    """Nube de tormenta particular, solo para él; se la lleva el grito."""
    r = _vacio("nube_t")
    m = _mat("nube_tm", (150, 158, 176), 0.95, 0.0)
    for i, (x, y, z, q) in enumerate(((0, 0, 0, 0.42), (0.42, 0.05, -0.04, 0.32), (-0.42, 0.0, -0.05, 0.34), (0.2, -0.1, 0.2, 0.30), (-0.22, 0.08, 0.17, 0.29),
                                      (0.72, 0, -0.10, 0.20), (-0.74, 0, -0.10, 0.21))):
        sphere(f"nube_t{i}", (0, 0, 0), (1, 1, 1), m, None, seg=28, rings=16)
        o = bpy.data.objects[f"nube_t{i}"]
        o.parent, o.location, o.scale = r, (x, y, z), (q, q * 0.85, q * 0.75)
    if fx.activos():
        fx.algodon("nube_tm", (206, 214, 234), (74, 84, 118), 0.10, 0.6, 1.7)
    alto = 3.14
    for f in range(1, f_adios + 1, 3):
        key(r, f, location=c.punto(f, 0.05 * math.sin(f / 6), 0.05, alto + 0.03 * math.sin(f / 4)), scale=(1, 1, 1))
    q = c.punto(f_adios, 0, 0.05, alto)
    key(r, f_adios + 3, location=q + Vector((0, 0, 0.12)), scale=(1.25, 1.25, 1.25))
    key(r, f_adios + 11, location=q + Vector((-2.6, -1.4, 2.4)), scale=(0.01,) * 3)
    ll = mat("lluvia_t", srgb(150, 205, 255), 0.05, coat=1.0, emit=0.6)
    base = limb("gota_t0", (0, 0, -0.075), (0, 0, 0.075), 0.010, ll, None)
    for i in range(30):
        o = base if i == 0 else bpy.data.objects.new(f"gota_t{i}", base.data)
        if i:
            bpy.context.scene.collection.objects.link(o)
        a, d = 2.399 * i, 0.62 * math.sqrt((i + 0.5) / 30)
        x, y = d * math.cos(a), 0.05 + 0.75 * d * math.sin(a)
        bajo = 2.35 if math.hypot(x, y - 0.1) < 0.42 else 0.02            # unas le dan en la cabeza y otras llegan al suelo
        f0 = 1 - (i * 5) % 9
        while f0 < f_adios:
            for f, z in ((f0, alto - 0.25), (f0 + 8, bajo)):
                if f >= 1:
                    key(o, f, location=c.punto(f, x, y, z))
            f0 += 9
        visible(o, 1, f_adios)
    return r


def s_tres(sc, dur):
    """5-2 y le llueve solo a él. Levanta la cabeza, grita y salen tres seguidas: aparece de golpe delante de los del Barça."""
    t = T["tres"]
    fin = F(dur) + 4
    f3, f4, f5 = (F(t[k]) - 1 for k in ("tres", "cuatro", "cinco"))
    fg, fs, fe = F(t["gana"]), F(t["seguidas"]), F(t["empate"])
    b, c = torres(5, 2, (), (f3, f4, f5), fin)
    r = cristiano()
    viaja(r, c, 0.0, 0.15, [(1, FRENTE), (f5 + 3, FRENTE), (fe, FRENTE - 2 * math.pi)], [(f3 + 4, 0.30, 9), (f4 + 4, 0.30, 9), (f5 + 3, 0.85, fe - f5 - 3)])
    r.pose(1, shoulders=((0.0, 0.10), (0.0, -0.10)), elbows=(-0.1, -0.1), lean=0.20)
    r.pose(fg - 7, shoulders=((0.0, 0.10), (0.0, -0.10)), elbows=(-0.1, -0.1), lean=0.20)
    r.expresion(1, "triste")
    r.cabeza(1, 0.0, 0.34)
    r.cabeza(12, -0.55, -0.40)                                           # mira a los de arriba…
    r.cabeza(20, 0.0, 0.34)                                              # …y otra vez al suelo
    r.cabeza(fg - 6, 0.0, 0.34)
    r.cabeza(fg + 1, 0.0, -0.10)
    r.expresion(fg - 3, "enfadado")
    r.expresion(fg + 1, "grito")
    r.pose(fg - 1, hips=(-0.45, -0.45), knees=(0.9, 0.9), shoulders=((-0.3, 0.25), (-0.3, -0.25)), elbows=(-2.0, -2.0), lean=0.32, pelvis_z=-0.06)
    r.pose(fg + 5, hips=(0.0, 0.0), knees=(0.05, 0.05), shoulders=((0.25, 1.05), (0.25, -1.05)), elbows=(-1.5, -1.5), lean=-0.16)       # saca pecho
    r.expresion(fs + 1, "enfadado")
    r.cabeza(fs + 2, 0.0, 0.06)
    for i, f in enumerate(range(fg + 9, f3 - 5, 4)):                     # tiembla de fuerza
        r.pose(f, shoulders=((0.10 + 0.05 * (i % 2), 0.72), (0.10 + 0.05 * (1 - i % 2), -0.72)), elbows=(-1.75, -1.75), lean=0.04 + 0.02 * (i % 2))
    r.pose(f3 - 2, hips=(-0.95, -0.95), knees=(1.65, 1.65), shoulders=((0.8, 0.2), (0.8, -0.2)), elbows=(-0.4, -0.4), lean=0.45, pelvis_z=-0.20)
    r.expresion(f3 + 2, "grito")
    for f0 in (f3, f4):
        r.pose(f0 + 6, hips=(0.15, -0.45), knees=(0.2, 0.9), shoulders=((-0.4, 2.1), (0.4, -0.7)), elbows=(-0.2, -0.6), lean=-0.05)
        r.pose(f0 + 11, hips=(-0.6, -0.6), knees=(1.2, 1.2), shoulders=((0.3, 0.6), (0.3, -0.6)), elbows=(-0.5, -0.5), lean=0.25, pelvis_z=-0.11)
    r.pose(f5 + 5, hips=(0.2, -0.45), knees=(0.2, 0.9), shoulders=((-1.9, 0.9), (0.4, -0.6)), elbows=(-0.2, -0.4), lean=-0.05)
    r.pose((f5 + 3 + fe) // 2 + 1, hips=(-0.5, -0.5), knees=(0.9, 0.9), shoulders=((-1.2, -0.4), (-1.2, 0.4)), elbows=(-1.7, -1.7))
    clavado(r, fe + 1, 1.0)
    clavado(r, fe + 5, 0.0)
    clavado(r, fin, 0.0)
    r.cabeza(fe, 0.0, 0.05)
    r.cabeza(fe + 5, 0.0, -0.10)
    vida(r, dur, 2360)
    ps = plantel(b)
    for i, (q, p) in enumerate(ps.items()):
        p.expresion(1, "feliz")
        fiesta(p, 1, f5 - 4, cada=7, d=i)
        p.expresion(f5 + 3 + i, "sorpresa")
        p.pose(f5 + 2 + i, shoulders=((-0.2, 0.9), (-0.2, -0.9)), elbows=(-0.6, -0.6))
        p.cabeza(f5 + 1 + i, 0.75, 0.25)                                 # se giran hacia él
        p.cabeza(f5 + 9 + i, 0.80, -0.05)
        if q in ("messi", "ney"):
            manos_cabeza(p, fe - 2 + i)
        else:
            p.pose(fe - 2 + i, shoulders=((-0.9, 0.5), (-0.9, -0.5)), elbows=(-1.6, -1.6), lean=-0.10)
        vida(p, dur, 2361 + i)
    _nube_lluvia(c, fin, fg)
    if fx.activos():
        q = c.punto(fg, 0.0, 0.3, 1.95)
        fx.onda(tuple(q), fg, r=2.4, dura=9, normal=(0, 1, 0))
        for i, f in enumerate(range(fg + 12, f3 - 3, 7)):                # coge fuerza: aros que suben
            fx.onda(tuple(c.punto(f, 0, 0.1, 0.05)), f, r=1.1, dura=9, col=(255, 214, 90), alfa=0.8)
    confeti_desde((XC, Y, 6.2), 1.6, 3.6, 110, f5 + 3, fin + 14, 2366, [BLANCO, ORO, (200, 210, 230)])
    mundo(brazos=1.0, botes=[(t["tres"], 9, 0.35)])
    vmn.planos(sc, [(30, [(1, (XC + 0.55, -1.75, 4.45), (XC + 0.05, Y, 5.05)), (F(1.0), (XC + 0.40, -2.05, 4.45), (XC + 0.05, Y, 5.02))]),
                    (30, [(F(1.0) + 1, (XC - 0.55, -2.7, 3.55), (XC, Y, 4.60)), (fs - 1, (XC - 0.35, -3.0, 3.55), (XC, Y, 4.65))]),
                    (46, [(fs, (XC + 0.10, -2.5, 4.62), (XC, Y, 4.72)), (f3 - 2, (XC + 0.05, -3.2, 4.62), (XC, Y, 4.70))]),
                    (24, con(c, f3 - 1, f4 - 2, (XC - 1.35, -2.3, 0.05), (XC + 0.05, Y, -0.62), 0.9, 0.2)),
                    (25, con(c, f4 - 1, f5 - 2, (XC - 1.30, -1.45, -0.35), (XC + 0.10, Y, 0.72), 1.0, 0.9)),
                    (24, [(f5 - 1, (0.12, -0.35, 7.9), (0.10, Y, 7.85)), (fe, (0.05, -0.45, 7.9), (0.05, Y, 7.90)), (F(dur), (-0.02, -0.75, 7.8), (-0.02, Y, 7.85))])],
               temblores=[(fg, 9, 0.05), (f3 + 1, 8, 0.07), (f4 + 1, 8, 0.07), (f5 + 1, 9, 0.08), (fe + 1, 8, 0.05)])


def s_solo(sc, dur):
    """5-5. Él solo, señalándose; los años de las dos torres; y el Barça «en toda su historia»: siete apretados en su plataforma."""
    t = T["solo"]
    fin = F(dur) + 4
    fm, ft = F(t["mismas"]) - 2, F(t["toda"]) - 2
    b, c = torres(5, 5, fin=fin)
    r = cristiano()
    viaja(r, c, 0.0, 0.15, FRENTE)
    r.expresion(1, "picaro")
    for k, f in enumerate(range(1, fm + 2, 5)):
        yo_solo(r, f, 0.05 * (k % 2))
    r.cabeza(1, 0.0, -0.10)
    r.cabeza(fm - 6, 0.12, -0.16)
    jarras(r, fm + 6, -0.05)
    jarras(r, fin, -0.05)
    r.cabeza(ft, -0.75, 0.0)
    vida(r, dur, 2370)
    gente = {"messi": vb.messi(), "iniesta": iniesta(), "ronaldinho": ronaldinho(), "ney": vt.neymar(), "koeman": koeman(), "stoichkov": stoichkov(), "pep": pep()}
    sitios = {"ney": (0.0, 0.0), "messi": (-0.49, 0.85), "iniesta": (0.49, 0.85), "ronaldinho": (0.99, 0.0), "koeman": (-0.99, 0.0), "stoichkov": (0.56, -0.82), "pep": (-0.56, -0.82)}
    for i, (q, p) in enumerate(gente.items()):                          # siete en corro, sin sitio: se empujan
        dx, dy = sitios[q]
        p.root["pisa"], p.root["pisa_z"] = b.root.name, TAPA
        a = 0.0 if q == "ney" else math.atan2(dy, dx)
        for f in range(1, fin + 1):
            e = 0.035 * math.sin(2 * math.pi * f / 17 + 1.1 * i)
            p.place(b.punto(f, dx + e * math.cos(a), dy + e * math.sin(a), 0.05 * abs(math.sin(math.pi * f / 9 + i)) * (q == "ney")), FRENTE - 0.25 * dx + 0.06 * math.sin(f / 8 + i), f)
        p.expresion(1, ("dolor", "enfadado", "feliz", "grito", "grito", "enfadado", "sorpresa")[i])
        for k, f in enumerate(range(1, fin + 1, 7)):
            v = 0.10 * (-1) ** (k + i)
            p.pose(f, shoulders=((-0.55 + v, 0.10), (-0.55 - v, -0.10)), elbows=(-1.55, -1.55), lean=0.05 + 0.4 * v, twist=v)
            p.cabeza(f, 0.9 * v, -0.05 - 0.10 * (dy < 0), 0.9 * v)
        vida(p, dur, 2371 + i)
    p, dx, dy = gente["iniesta"], *sitios["iniesta"]                     # Iniesta, en el borde, hace el molinillo para no caerse
    for f in range(ft - 1, fin + 1):
        u = (f - ft) / 5.5
        p.pose(f, hips=(-0.10, -0.55 - 0.15 * math.sin(u)), knees=(0.15, 0.5), shoulders=((-1.4 * math.sin(u), 1.35 + 0.35 * math.cos(u)), (1.4 * math.sin(u), -1.35 - 0.35 * math.cos(u))),
               elbows=(-0.2, -0.2), lean=0.16 + 0.12 * math.sin(u * 0.8))
        p.cabeza(f, 0.0, 0.25, 0.08 * math.sin(u))
    p.expresion(ft + 2, "sorpresa")
    mundo(brazos=0.7)
    vmn.planos(sc, [(34, [(1, (XC + 0.35, -2.3, 7.85), (XC, Y, 8.05)), (fm - 1, (XC + 0.15, -2.8, 7.95), (XC, Y, 8.05))]),
                    (25, [(fm, (0.10, 0.45, 2.2), (0.06, Y, 2.95)), (ft - 1, (0.10, 0.15, 3.6), (0.06, Y, 3.65))]),
                    (27, [(ft, (XB - 0.55, -1.75, 8.3), (XB - 0.02, Y, 8.10)), (F(dur), (XB - 0.25, -2.15, 8.4), (XB - 0.02, Y, 8.12))])])


YM = -8.5                                                               # la torre de Modrić, detrás y en medio


def _hamaca(torre):
    """Tumbona y sombrilla sobre la plataforma de Modrić, con los pies hacia la cámara. Suben con la torre."""
    g = _vacio("hamaca", (0, 0.32, TAPA), torre.root)
    g.rotation_euler = (0, 0, math.pi)
    te, bl, ma = _mat("tela_h", (214, 30, 44), 0.7, 0.0), _mat("tela_hb", (252, 250, 244), 0.7, 0.0), _mat("madera_h", (196, 146, 92), 0.5, 0.3)
    z = 0.4
    cube("ham_asiento", (0, -0.62, z), (0.36, 0.78, 0.035), te, None, bevel=0.02).parent = g
    for i in range(4):
        cube(f"ham_raya{i}", (0, -1.2 + 0.36 * i, z + 0.004), (0.362, 0.07, 0.036), bl, None, bevel=0.02).parent = g
    o = cube("ham_respaldo", (0, 0.44, z + 0.36), (0.36, 0.035, 0.5), te, None, bevel=0.02)
    o.rotation_euler, o.parent = (-0.62, 0, 0), g
    for sx in (-1, 1):
        cube(f"ham_lar{sx}", (0.38 * sx, -0.55, z - 0.02), (0.03, 0.9, 0.035), ma, None, bevel=0.01).parent = g
        for y in (-1.3, 0.1):
            cube(f"ham_pata{sx}{y}", (0.38 * sx, y, z / 2), (0.03, 0.03, z / 2), ma, None, bevel=0.01).parent = g
    px, py = -0.78, -0.55
    _cilindro("palo_h", (px, py, TAPA), (px, py, TAPA + 2.95), 0.035, bl, torre.root)
    for i in range(8):
        a0, a1 = math.pi / 4 * i, math.pi / 4 * (i + 1)
        me = bpy.data.meshes.new(f"gajo_h{i}")
        me.from_pydata([(px, py, TAPA + 3.05)] + [(px + 1.2 * math.cos(a), py + 1.2 * math.sin(a), TAPA + 2.62) for a in (a0, (a0 + a1) / 2, a1)], [], [(0, 1, 2), (0, 2, 3)])
        me.materials.append(te if i % 2 else bl)
        o = bpy.data.objects.new(f"gajo_h{i}", me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = torre.root
    return z


def _coco(p, lado="R"):
    e = p.el[lado]
    co = sphere("vaso_h", (0, 0, 0), (0.12, 0.12, 0.12), _mat("coco_h", (110, 186, 80), 0.5, 0.2), seg=24, rings=14)
    co.parent, co.location = e, (0.03, -0.12, -0.33)
    pa = limb("pajita_h", (0, 0, 0), (0, 0, 0.2), 0.012, _mat("pajita_hm", (240, 70, 90), 0.4, 0.2), None, verts=10)
    pa.parent, pa.location, pa.rotation_euler = e, (0.03, -0.27, -0.27), (1.35, 0.0, 0)


def modric_tumbado(fin, brinda=None, senala=None, sale=None):
    """Torre de seis copas y Modrić encima, en su tumbona. sale: fotograma en que brota del césped, de cero a seis;
    brinda, senala: en el que levanta el coco o cuenta hacia abajo."""
    m = Torre("m", 0.05, 1.22, (BLANCO, MORADO), 0 if sale else 6, [sale + 2 * i for i in range(6)] if sale else (), fin, y=YM, quieta=True)
    z = _hamaca(m)
    p = modric()
    k = p.root.scale.x
    for f in range(1, fin + 1):
        p.place(m.punto(f, 0, 0.32, z + 0.11 - 0.62 * k), FRENTE, f)
    pierna = dict(hips=(-1.5, -1.62), knees=(0.05, 0.35), lean=-0.5)
    nuca = (0.5, 2.55)
    p.pose(1, shoulders=(nuca, (-0.5, -0.35)), elbows=(-1.9, -1.0), **pierna)
    for f in (brinda and brinda - 5, senala and senala - 5):
        if f:
            p.pose(f, shoulders=(nuca, (-0.5, -0.35)), elbows=(-1.9, -1.0), **pierna)
    if brinda:
        p.pose(brinda + 2, shoulders=(nuca, (-1.15, -1.05)), elbows=(-1.9, -0.55), **pierna)
        p.pose(brinda + 6, shoulders=(nuca, (-1.0, -0.95)), elbows=(-1.9, -0.75), **pierna)
        p.pose(fin, shoulders=(nuca, (-1.0, -0.95)), elbows=(-1.9, -0.75), **pierna)
    if senala:
        for i, f in enumerate(range(senala, fin, 5)):                    # uno, dos, tres…: cuenta con el brazo
            p.pose(f, shoulders=((-0.95 + 0.30 * (i % 2), 0.55), (-0.5, -0.35)), elbows=(-0.15 - 0.35 * (i % 2), -1.0), **pierna)
    p.expresion(1, "picaro")
    p.cabeza(1, 0.05, 0.28)
    _coco(p)
    return m, p


def _esconde(p, f0, f1):
    """Fuera de la escena entre f0 y f1 (los dos, en un corte): la cámara pasa por donde está."""
    for f in range(f0, f1 + 1):
        q = p.root.location
        key(p.root, f, location=Vector((q.x, q.y, -30)))


def s_modric(sc, dur):
    """«Mira más arriba»: brota otra torre detrás, los adelanta y se para un piso por encima, con Modrić en una tumbona."""
    t = T["modric"]
    fin = F(dur) + 4
    fk, fs, f0 = F(t["modric"]) - 1, F(t["seis"]), F(t["arriba"]) - 5
    b, c = torres(5, 5, fin=fin)
    ps = plantel(b)
    ps["cr7"] = cristiano()
    for i, (q, p) in enumerate(ps.items()):
        lado = 1 if q != "cr7" else -1                                   # se vuelven hacia el centro y arriba
        fa = f0 - 3 + i
        giro = [(1, FRENTE), (fa, FRENTE), (fa + 8, FRENTE + 1.45 * lado)]
        viaja(p, *((b, *PUESTOS[q]) if q != "cr7" else (c, 0.0, 0.15)), giro, [(f0 + 1 + i % 2, 0.12, 6)])
        p.reposo(1)
        p.cabeza(fa, 0.0, 0.0)
        p.cabeza(fa + 5, 0.55 * lado, 0.20)
        p.cabeza(fa + 14, 0.60 * lado, -0.34)
        p.expresion(1, "picaro")
        p.expresion(fa + 2, "sorpresa")
        p.pose(fa + 9, shoulders=((-0.1, 0.45), (-0.1, -0.45)), elbows=(-0.5, -0.5), lean=-0.10)
        vida(p, dur, 2380 + i)
    m, mo = modric_tumbado(fin, brinda=fs, sale=f0)
    mo.expresion(fs, "feliz")
    mo.cabeza(fs - 3, 0.05, 0.28)
    mo.cabeza(fs + 3, 0.18, 0.22, 0.10)
    vida(mo, dur, 2386)
    if fx.activos():
        fx.destello((0.05 + 0.45, YM + 1.35, 6 * H + TAPA + 0.1), fs, talla=0.45, dura=9)
    confeti_desde((0.05, YM, 8.4), 1.6, 3.4, 90, f0 + 14, fin + 12, 2387, [BLANCO, ORO, MORADO, (214, 30, 44)])
    mundo(brazos=0.8, botes=[(t["arriba"], 9, 0.3)])
    vmn.planos(sc, [(25, [(1, (0.02, -1.2, 7.9), (0.02, Y, 7.95)), (f0, (0.02, -1.0, 7.9), (0.02, Y, 7.95)), (f0 + 12, (0.03, -0.7, 8.1), (0.04, Y, 8.55)), (fk - 1, (0.03, -0.6, 8.2), (0.04, Y, 8.70))]),
                    (36, [(fk, (-0.92, -2.3, 8.55), (0.02, YM + 0.2, 9.15)), (fs - 2, (-0.88, -2.7, 8.6), (0.02, YM + 0.2, 9.20)), (fs + 8, (-0.80, -3.3, 8.7), (0.02, YM + 0.2, 9.20)),
                          (F(dur), (-0.78, -3.5, 8.72), (0.02, YM + 0.2, 9.20))])],
               temblores=[(f0 + 1, 16, 0.05)])


def s_cierre(sc, dur):
    """Modrić señala hacia abajo; las tres torres, de abajo arriba, para contarlas; cae otra copa del cielo y vuelta a empezar."""
    t = T["cierre"]
    fin = F(dur) + 4
    fc = F(t["cuentalas"]) - 2
    b, c = torres(5, 5, fin=fin)
    ps = plantel(b)
    ps["cr7"] = cristiano()
    viaja(ps["cr7"], c, 0.0, 0.15, FRENTE)
    fa = F(dur) - 11                                                     # llega la copa
    for p in ps.values():
        _esconde(p, 1, fc - 1)
    for i, (q, p) in enumerate(ps.items()):
        p.expresion(1, "picaro")
        p.cabeza(1, 0.0, 0.0)
        p.cabeza(fc + 6 + 2 * i, 0.0, 0.42)                              # se ponen a contar hacia abajo
        p.cabeza(fa - 6, 0.0, 0.42)
        p.cabeza(fa - 1, 0.0, -0.30)
        p.expresion(fa - 3, "sorpresa")
        jarras(p, 1)
        jarras(p, fa - 8)
        p.pose(fa - 1, shoulders=((-0.4, 1.5), (-0.4, -1.5)), elbows=(-0.5, -0.5))
        vida(p, dur, 2390 + i)
    m, mo = modric_tumbado(fin, senala=8)
    mo.expresion(F(t["crees"]), "feliz")
    vida(mo, dur, 2396)
    s = 2.6
    copa = copa_europa("copa_g", (0, 0, 0), s)
    x, y, z = 0.05, -4.2, 17.0                                          # arriba del todo, fuera de cuadro hasta que cae
    for f in range(1, fin + 1):
        u = min(1.0, max(0.0, (f - (fa - 8)) / 8))
        k = f - fa
        bote = 0.16 * abs(math.sin(math.pi * k / 7)) * math.exp(-k / 6) if k > 0 else 0.0
        key(copa, f, location=Vector((x, y, z * (1 - u * u) + bote)), rotation_euler=(0, 0.10 * (1 - u) + (0.06 * math.exp(-k / 5) * math.sin(k / 1.6) if k > 0 else 0), 0))
    if fx.activos():
        fx.polvo((x, y + 0.2, 0.05), fa, n=18, r=1.6, talla=0.34, fps=FPS, a_mano=True)
        fx.briznas((x, y + 0.2, 0.05), fa, n=36, fuerza=1.3, fps=FPS)
        fx.onda((x, y, 0.05), fa, r=2.6, dura=9)
    mundo(brazos=0.8, botes=[(1.6, 9, 0.3)])
    vmn.planos(sc, [(32, [(1, (0.95, -4.3, 8.75), (0.0, YM + 0.25, 8.95)), (fc - 1, (0.65, -3.9, 8.8), (0.0, YM + 0.25, 8.95))]),
                    (26, [(fc, (-0.7, 4.1, 8.7), (0.0, Y, 6.01)), (F(dur), (-1.05, 4.6, 8.6), (0.0, Y, 5.92))])],                # cielo arriba para el botón; las 16 copas, sin nada encima
               temblores=[(fa + 1, 9, 0.07)])


ESCENAS = {"gancho": s_gancho, "siete": s_siete, "dos": s_dos, "primera": s_primera, "final": s_final, "cinco": s_cinco, "tres": s_tres, "solo": s_solo, "modric": s_modric, "cierre": s_cierre}


def _tiras(e, *filas):
    """Rótulos seguidos: cada uno entra con su palabra y se va justo antes del siguiente. filas: (texto, color, palabra o segundo)."""
    ts = [T[e][x] if isinstance(x, str) else x for _, _, x in filas] + [None]
    return [(txt, col, a, b and b - 0.12) for (txt, col, _), a, b in zip(filas, ts, ts[1:])]


# siempre Barça-Cristiano, como en la pantalla
ROTULOS = {
    "gancho": _tiras("gancho", ("¿QUIÉN TIENE MÁS?", "amarillo", 0.15), ("CRISTIANO", "blanco", "cristiano"), ("TODO EL BARÇA", "amarillo", "todo")),
    "siete": _tiras("siete", ("1992", "amarillo", 0.15), ("BARÇA 1-0", "amarillo", "primera"), ("7 AÑOS", "blanco", "siete")),
    "dos": _tiras("dos", ("2006", "amarillo", 0.15), ("BARÇA 2-0", "amarillo", "dos")),
    "primera": _tiras("primera", ("2008", "blanco", 0.15), ("¡2-1!", "blanco", "suya")),
    "final": _tiras("final", ("FINAL DE 2009", "amarillo", "final"), ("BARÇA 3-1", "amarillo", "barca")),
    "cinco": _tiras("cinco", ("2011: 4-1", "amarillo", "cuatro"), ("2014: 4-2", "blanco", "cuatro2"), ("2015: 5-2", "amarillo", "cinco")),
    "tres": _tiras("tres", ("¿PERDIDO?", "blanco", "perdido"), ("3 SEGUIDAS", "rojo", "gana"), ("2016: 5-3", "blanco", "tres"), ("2017: 5-4", "blanco", "cuatro"), ("2018: 5-5", "blanco", "cinco"),
                   ("¡EMPATE!", "amarillo", "empate")),
    "solo": _tiras("solo", ("ÉL SOLO", "blanco", "solo"), ("5 = 5", "amarillo", "mismas"), ("TODA SU HISTORIA", "amarillo", "toda")),
    "modric": _tiras("modric", ("¿Y ESTE?", "blanco", "arriba"), ("MODRIĆ: 6", "amarillo", "modric")),
    "cierre": [],                                                       # sin rótulo: taparía las copas que hay que contar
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
