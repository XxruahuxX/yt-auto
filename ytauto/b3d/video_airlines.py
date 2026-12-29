"""«CR7 Airlines»: los dos saltos de Cristiano, contados como si fueran vuelos.

Escenas: gancho (cabezazo por encima del larguero), embarque (piloto en la pista), genova (2,56 m), larguero (2,44 m),
madrid (2,93 m), aro (3,05 m) y cierre (el amigo que no salta).

Las alturas van a escala: M unidades por metro. Los muñecos tienen la cabeza grande y miden unas 2,6 unidades, así que
el larguero (2,44 m) y las marcas se agrandan igual (M = 1,39); un poste de la portería normal les llegaría a la frente.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_airlines SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_airlines --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/161_cr7_airlines.yaml (tiempos medidos con Whisper; +0,15 s)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

M = 1.39
LARGUERO, GENOVA, MADRID, ARO = 2.44 * M, 2.56 * M, 2.93 * M, 3.05 * M
FRENTE = 2.44                       # altura a la que golpea Cristiano con los pies en el suelo
EXTRA = 0.34                       # con la cabeza tan grande, 12 cm no se ven: junto al larguero sube un poco más
Y = -6.0
Y_GOL = -4.7                        # línea de gol: la portería abre hacia −y y la cámara mira desde detrás de la red
MARINO = (24, 34, 78)
ORO = (250, 200, 60)

if bpy is not None:
    from . import video_goles as vg
    from . import video_iberia as vi
    from . import video_temblor as vt
    from .core import key, mat, smooth, sphere, srgb
    from .escenario import _net, balon, cesped, cielo, lineas
    from .famosos import CR7, rayas, traje
    from .personaje import Personaje
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_iberia import _mat, de_pie, numero, oro_m, placa
    from .video_leyendas import ASIENTOS, HINCHAS, contador
    from .personaje import HEAD_C, HEAD_R
    from .video_maldicion import aparecer, confeti_desde, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _alto, _caja, _cilindro, _vacio, jarras

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ personajes
def cr7(ropa="portugal"):
    p = _alto(CR7("cr7"), 1.87)
    if ropa == "genova":                            # blanco y negro a rayas, sin escudo
        rayas(p, (245, 245, 248), (18, 18, 22), n=15)
        _pinta(p.m_shorts, (245, 245, 248))
        _pinta(p.m_socks, (245, 245, 248))
        _pinta(p.m_trim, (250, 205, 60))
    elif ropa == "madrid":
        for m in (p.m_shirt, p.m_shorts, p.m_socks):
            _pinta(m, (246, 246, 250))
        _pinta(p.m_trim, (40, 60, 140))
    elif ropa == "piloto":
        p.kit = MARINO
        for m in (p.m_shirt, p.m_shorts, p.m_socks):
            _pinta(m, MARINO)
        traje(p, corbata=(16, 18, 30))
        _gorra_piloto(p)
        oro = _mat("galones", ORO, 0.3, 0.6)
        for lado, sx in (("L", -1), ("R", 1)):
            h = bpy.data.objects[f"{p.n}_hombrera{lado}"]
            for k in range(3):
                _caja(f"galon{lado}{k}", (sx * (0.02 + 0.035 * k), 0, 0.112 - 0.012 * k), (0.018, 0.12, 0.012), oro,
                      parent=h.parent).location = Vector((sx * (0.02 + 0.035 * k), 0, 0.112 - 0.012 * k))
    return p


def _gorra_piloto(p):
    """Gorra de plato por encima del tupé: banda azul, plato blanco, visera negra y chapa dorada."""
    c, R = HEAD_C, HEAD_R
    piezas = (("banda", (0, 0.03, c.z + R - 0.03), (R + 0.015, R + 0.02, 0.1), MARINO),
              ("plato", (0, 0.0, c.z + R + 0.085), (R + 0.1, R + 0.1, 0.085), (246, 246, 250)),
              ("visera", (0, -R - 0.03, c.z + R - 0.07), (0.24, 0.15, 0.02), (14, 16, 24)),
              ("chapa", (0, -R - 0.06, c.z + R + 0.05), (0.055, 0.02, 0.05), ORO))
    for nom, loc, esc, col in piezas:
        sphere(f"{p.n}_gorra_{nom}", loc, esc, _mat(f"gorra_{nom}", col, 0.4, 0.5), p.neck)


def _pinta(m, col):
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(*col), 1)


def portero(loc, yaw=0.0):
    p = _alto(Personaje("gk", kit=(255, 130, 20), num="1", pelo="raya", pelo_col=(50, 34, 22), piel=(232, 188, 152),
                        ojos=(60, 42, 26), pantalon=(30, 30, 36), medias=(255, 130, 20), guantes=True).build(), 1.85)
    de_pie(p, loc, yaw)
    return p


def aire(p, f, brazos=1.15):
    """Postura de cabezazo colgado en el aire: rodillas dobladas, brazos abiertos y pecho fuera."""
    p.pose(f, hips=(0.55, 0.3), knees=(1.25, 0.85), shoulders=((0.35, brazos), (0.35, -brazos)), elbows=(-0.55, -0.55),
           lean=-0.12)


def salto(p, f0, fp, base, alto, yaw=math.pi, f_fin=None):
    """Se agacha, despega en f0, llega arriba en fp y se queda flotando (apenas baja) hasta f_fin."""
    base = Vector(base)
    key(p.root, max(1, f0 - 7), location=base, rotation_euler=(0, 0, yaw))
    p.reposo(max(1, f0 - 7))
    if f0 > 4:
        p.pose(f0 - 3, hips=(-0.75, -0.75), knees=(1.35, 1.35), shoulders=((0.9, 0.35), (0.9, -0.35)),
               elbows=(-0.4, -0.4), lean=0.4, pelvis_z=-0.2)
    key(p.root, f0, location=base, rotation_euler=(0, 0, yaw))
    n = fp - f0
    for u in (0.25, 0.5, 0.75, 1.0):
        key(p.root, round(f0 + n * u), location=base + Vector((0, 0, alto * (1 - (1 - u) ** 2))),
            rotation_euler=(0, 0, yaw))
    aire(p, f0 + max(3, n // 2))
    aire(p, fp, 1.3)
    if f_fin:
        flotar(p, fp, f_fin, base + Vector((0, 0, alto)), yaw)


def flotar(p, f0, f1, loc, yaw=math.pi, amp=0.035):
    k = 0
    for f in range(f0, f1 + 9, 9):
        key(p.root, f, location=Vector(loc) + Vector((0, 0, amp if k % 2 else 0.0)), rotation_euler=(0, 0.02 if k % 2 else -0.02, yaw))
        aire(p, f, 1.3 if k % 2 else 1.1)
        k += 1


# ------------------------------------------------------------------ utilería
def estadio(brazos=0.4, botes=(), rayado=True):
    cielo(sol_elev=34)
    cesped()
    if rayado:
        lineas()
    vt.publico(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def porteria(ancho=5.2, fondo=1.3, techo=True):
    """Portería a escala de los muñecos, abierta hacia −y."""
    post = mat("poste", srgb(250, 250, 250), 0.25, coat=0.5)
    r, a, h = 0.085, ancho / 2, LARGUERO
    for sx in (-1, 1):
        _cilindro(f"poste{sx}", (sx * a, Y_GOL, 0), (sx * a, Y_GOL, h), r, post, verts=24)
    lar = mat("larguero_m", srgb(250, 250, 250), 0.25, coat=0.5)
    _cilindro("larguero", (-a - r, Y_GOL, h), (a + r, Y_GOL, h), r, lar, verts=24)
    red = mat("red", srgb(245, 245, 245), 0.6)
    y1, y2 = Y_GOL + fondo * 0.55, Y_GOL + fondo
    if techo:
        _net("red_techo", [(-a, Y_GOL, h), (a, Y_GOL, h), (a, y1, h), (-a, y1, h)], 26, 4, red)
    for o in (_net("red_lado-1", [(-a, Y_GOL, 0), (-a, y2, 0), (-a, y1, h), (-a, Y_GOL, h)], 7, 17, red),
              _net("red_lado1", [(a, Y_GOL, 0), (a, y2, 0), (a, y1, h), (a, Y_GOL, h)], 7, 17, red)):
        o.modifiers["hilos"].thickness = 0.018
    return lar


def regla(x, y, z0=1.8, z1=3.3, yaw=0.0):
    """Regla gigante con una marca cada 10 cm y número cada 50."""
    root = _vacio("regla", (x, y, 0))
    root.rotation_euler = (0, 0, yaw)
    fondo, tinta = _mat("regla_m", (255, 206, 40), 0.45, 0.4), _mat("regla_t", (24, 26, 36), 0.5, 0.2)
    _caja("regla_tabla", (0, 0, z1 * M / 2), (0.62, 0.07, z1 * M), fondo, parent=root, bisel=0.03)
    k = round(z0 * 10)
    while k / 10 <= z1 - 0.05:
        largo = 0.3 if k % 5 == 0 else 0.16
        _caja(f"marca{k}", (-0.31 + largo / 2, 0.04, k / 10 * M), (largo, 0.012, 0.022), tinta, parent=root)
        if k % 5 == 0:
            numero(f"num{k}", f"{k / 10:.1f}".replace(".", ","), (0.13, 0.045, k / 10 * M + 0.12), 0.15, tinta, parent=root)
        k += 1
    return root


def flecha(x, y, claves, col=(235, 40, 50), sentido=1):
    """Marcador que recorre la regla: claves [(fotograma, metros)]."""
    m = _mat("flecha", col, 0.35, 0.5)
    r = _vacio("flecha_r", (x, y, claves[0][1] * M))
    _caja("flecha_b", (sentido * 0.3, 0, 0), (0.6, 0.05, 0.05), m, parent=r)
    bpy.ops.mesh.primitive_cone_add(radius1=0.12, radius2=0.0, depth=0.22, location=(0, 0, 0))
    c = bpy.context.active_object
    c.name = "flecha_punta"
    c.data.materials.append(m)
    c.parent = r
    c.location, c.rotation_euler = (-sentido * 0.08, 0, 0), (0, -sentido * math.pi / 2, 0)
    for f, z in claves:
        key(r, f, location=Vector((x, y, z * M)))
    return r


def nube(nombre, loc, s=1.0):
    m = mat("nube", srgb(250, 251, 255), 0.95, emit=0.15)
    r = _vacio(nombre, loc)
    for i, (x, y, z, q) in enumerate(((0, 0, 0, 0.5), (0.5, 0.05, -0.05, 0.38), (-0.5, 0.0, -0.06, 0.4),
                                      (0.22, -0.1, 0.25, 0.36), (-0.25, 0.08, 0.2, 0.34), (0.85, 0, -0.14, 0.24),
                                      (-0.88, 0, -0.14, 0.25))):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=q, location=(0, 0, 0), segments=32, ring_count=16)
        o = bpy.context.active_object
        o.name = f"{nombre}_{i}"
        o.data.materials.append(m)
        smooth(o)
        o.parent, o.location, o.scale = r, (x, y, z), (1, 0.8, 0.8)
    r.scale = (s, s, s)
    return r


def pelota(claves, r=0.17):
    b = balon((0, 0, 0), r)
    b.name = "pelota"                               # sin «balon» en el nombre: roza la frente a propósito
    for f, p in claves:
        key(b, f, location=Vector(p), rotation_euler=(0.35 * f, 0, 0.1 * f))
    return b


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Colgado por encima del larguero; el balón le llega a la frente y sale hacia la cámara. Luego, de lado."""
    fc, fg = F(1.38), F(0.53)
    p = cr7()
    alto = GENOVA - FRENTE + EXTRA
    base = Vector((0.1, Y + 0.15, 0))
    key(p.root, 1, location=base + Vector((0, 0, alto * 0.93)), rotation_euler=(0, 0, math.pi))
    aire(p, 1)
    flotar(p, 9, F(dur) + 4, base + Vector((0, 0, alto)))
    p.expresion(1, "grito")
    p.cabeza(1, 0.0, -0.2)
    p.cabeza(fg, 0.0, 0.18)
    p.cabeza(fg + 8, 0.0, 0.0)
    b0 = (0.1, Y + 0.66, GENOVA + EXTRA + 0.12)
    pelota([(1, (1.7, Y + 1.0, GENOVA + 0.75)), (fg, b0), (fg + 10, (-0.75, -1.6, LARGUERO - 0.5)),
            (fc - 1, (-0.9, -0.2, 2.2)), (fc, b0), (F(dur), b0)])
    g = portero((-1.15, Y_GOL - 0.35, 0), 0.0)
    g.expresion(1, "sorpresa")
    g.cabeza(1, 0.35, -0.45)
    g.pose(1, shoulders=((-2.2, 0.5), (-2.2, -0.5)), elbows=(-0.4, -0.4))
    porteria(techo=False)                           # la malla de arriba tapaba la cara
    estadio(botes=[(0.5, 99, 0.16)])
    raya = _caja("raya", (0, -6.0, LARGUERO), (0.03, 7.0, 0.035), mat("raya_m", srgb(255, 40, 50), 0.4, emit=2.5))
    key(raya, 1, scale=(1, 0.001, 1))
    key(raya, F(1.9), scale=(1, 0.001, 1))
    key(raya, F(2.15), scale=(1, 1, 1))
    cm = _planos(sc, [(32, [(1, (0.95, -1.0, 4.5), (0.0, Y, 3.0)), (fc - 1, (0.6, -1.3, 4.45), (0.0, Y, 3.1))]),
                      (28, [(fc, (5.6, -4.7, 3.2), (0.0, -5.45, 3.05)), (F(dur), (4.9, -4.9, 3.3), (0.0, -5.45, 3.15))])])
    temblor(cm, fg, 6, 0.05, 11)
    temblor(cm, F(2.0), 5, 0.03, 12)


def _pista(y0=-16.5, y1=-1.0):
    _caja("pista", (0, (y0 + y1) / 2, 0.012), (3.0, y1 - y0, 0.02), _mat("asfalto", (58, 62, 74), 0.8, 0.0))
    blanco = _mat("pista_blanco", (248, 248, 250), 0.6, 0.1)
    y = y0 + 0.6
    while y < y1:
        _caja(f"dash{y:.1f}", (0, y, 0.026), (0.13, 0.8, 0.012), blanco)
        y += 1.6
    luz = mat("balizas", srgb(255, 190, 60), 0.3, emit=5.0)
    y = y0 + 0.4
    while y < y1:
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(sx * 1.62, y, 0.07), segments=16, ring_count=8)
            bpy.context.active_object.data.materials.append(luz)
        y += 1.2


def s_embarque(sc, dur):
    """El comandante saluda delante de su cartel; en «abróchense», corre por la pista con los brazos en cruz."""
    fc = F(1.7)
    p = cr7("piloto")
    de_pie(p, (0, Y, 0), math.pi)
    p.expresion(1, "picaro")
    jarras(p, F(0.35))
    jarras(p, fc - 1)
    p.expresion(F(0.7), "feliz")
    key(p.root, fc - 1, location=Vector((0, Y, 0)), rotation_euler=(0, 0, math.pi))
    p.expresion(fc, "grito")
    f_d = F(2.45)
    p.correr(fc, f_d, (0, -9.6, 0), (0, -6.9, 0), math.pi, pasos_s=3.2, amp=1.0)
    for f in range(fc, F(dur) + 5, 4):                                                          # alas
        s = 0.12 if (f - fc) % 8 else -0.12
        for nm, sg in (("L", 1), ("R", -1)):
            key(p.sh[nm], f, rotation_euler=(0.0, sg * (1.5 + (s if nm == "L" else -s)), 0))
            key(p.el[nm], f, rotation_euler=(0.0, 0, 0))
    key(p.root, F(dur) + 2, location=Vector((0, -5.0, 2.0)), rotation_euler=(-0.35, 0, math.pi))
    p.pose(f_d + 6, hips=(0.6, 0.6), knees=(0.5, 0.5), shoulders=((0, 1.5), (0, -1.5)), elbows=(0, 0), lean=0.25)
    placa("cartel", "CR7 AIRLINES", 3.3, 0.78, (0, Y - 0.9, 3.35), fondo=MARINO, tinta=(255, 214, 80))
    poste = _mat("cartel_poste", (210, 214, 224), 0.4, 0.4)
    for sx in (-1, 1):
        _cilindro(f"cartel_poste{sx}", (sx * 1.35, Y - 0.96, 0), (sx * 1.35, Y - 0.96, 3.0), 0.05, poste)
    for o in [o for o in bpy.data.objects if o.name.startswith("cartel")]:          # en el despegue taparía el subtítulo
        for f, h in ((1, False), (fc, True)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
    _pista()
    estadio(brazos=0.4, botes=[(1.7, 99, 0.14)], rayado=False)
    vida(p, 1.6, 6102)
    cm = _planos(sc, [(28, [(1, (0.7, -1.9, 1.7), (0.0, Y, 2.05)), (fc - 1, (0.2, -2.4, 1.75), (0.0, Y, 2.1))]),
                      (24, [(fc, (0.6, -4.4, 0.5), (0.0, -9.5, 1.25)), (f_d, (0.55, -3.0, 0.5), (0.0, -7.2, 1.5)),
                            (F(dur), (0.5, -1.2, 0.7), (0.0, -5.4, 2.9))])])
    temblor(cm, fc + 1, 6, 0.03, 21)
    temblor(cm, f_d, 8, 0.03, 22)


def _vuelo(sc, dur, ropa, metros, cortes, t_salto, t_marca, valores, semilla, t_rotulo):
    """Un «vuelo»: coge impulso, salta junto a la regla y la flecha y el contador suben hasta la altura."""
    f1, f2 = (F(t) for t in cortes)
    p = cr7(ropa)
    base = Vector((-0.55, Y, 0))
    alto = metros * M - FRENTE
    fs, fp = F(t_salto), F(t_marca)
    p.expresion(1, "picaro")
    salto(p, fs, fp, base, alto, f_fin=F(dur) + 4)
    p.expresion(fs, "grito")
    zb = metros * M
    pelota([(1, (-3.6, Y + 1.2, zb + 1.0)), (fs, (-3.6, Y + 1.2, zb + 1.0)), (fp, (base.x, Y + 0.75, zb)),
            (fp + 4, (base.x, Y + 0.78, zb)), (fp + 12, (-2.6, -2.8, zb - 1.0)), (F(dur) + 3, (-5.0, 1.0, zb - 2.5))])
    regla(0.95, Y - 0.25)
    flecha(0.55, Y - 0.05, [(1, 1.8), (fs, 1.8), (fp, metros), (F(dur) + 4, metros)], sentido=-1)
    # el número sube con la cabeza: si no, al empezar el salto queda detrás del subtítulo
    contador("metros", valores, fs + 2, fp,
             [(-0.4, Y - 0.4, float(v.replace(",", ".")) * M + 1.02) for v in valores], 0.62)
    return p, base, f1, f2, fs, fp, zb


def s_genova(sc, dur):
    p, base, f1, f2, fs, fp, zb = _vuelo(sc, dur, "genova", 2.56, (0.87, 1.63), 1.5, 2.55,
                                         ("1,87", "2,05", "2,21", "2,38", "2,49", "2,56"), 6200, 0.15)
    estadio(brazos=0.45, botes=[(2.4, 99, 0.16)])
    cm = _planos(sc, [(30, [(1, (0.5, -2.2, 0.7), (-0.1, Y, 1.7)), (f1 - 1, (0.2, -2.5, 0.75), (-0.1, Y, 1.75))]),
                      (36, [(f1, (-1.5, -2.9, 1.9), (-0.45, Y, 1.85)), (fs - 1, (-1.1, -3.3, 1.7), (-0.35, Y, 1.7))]),
                      (28, [(fs, (0.3, -1.6, 0.9), (0.05, Y, 1.8)), (fp, (0.25, -1.4, 2.3), (0.05, Y, 3.15)),
                            (F(dur), (0.1, -1.7, 2.4), (0.05, Y, 3.25))])])
    temblor(cm, fs + 1, 5, 0.03, 31)
    temblor(cm, fp, 6, 0.04, 32)


def s_larguero(sc, dur):
    """De lado, congelado: el larguero queda por debajo de la frente. Después, Cristiano lo mira desde arriba."""
    fc = F(1.62)
    p = cr7("genova")
    loc = Vector((0.0, Y + 0.2, GENOVA - FRENTE + EXTRA))
    pelota([(1, (0.0, Y + 0.78, GENOVA + EXTRA)), (fc - 1, (0.0, Y + 0.78, GENOVA + EXTRA)), (fc, (0, Y, -9))])
    flotar(p, 1, F(dur) + 4, loc)
    p.expresion(1, "picaro")
    p.cabeza(1, 0.0, 0.0)
    p.cabeza(F(1.5), 0.0, 0.0)
    p.cabeza(F(1.8), 0.0, 0.42)
    p.mirar(F(1.5), 0.0, 0.0)
    p.mirar(F(1.8), 0.0, -0.35)
    p.expresion(F(1.8), "feliz")
    lar = porteria()
    bs = lar.node_tree.nodes["Principled BSDF"].inputs
    bs["Emission Color"].default_value = (*srgb(255, 60, 50), 1)
    for f, v in ((1, 0.0), (F(0.23) - 1, 0.0), (F(0.23), 2.5), (F(0.45), 0.6), (F(0.67), 2.5), (F(0.9), 0.8)):
        bs["Emission Strength"].default_value = v
        bs["Emission Strength"].keyframe_insert("default_value", frame=f)
    raya = _caja("raya", (0, -6.0, LARGUERO), (0.03, 7.0, 0.035), mat("raya_m", srgb(255, 40, 50), 0.4, emit=2.5))
    key(raya, 1, scale=(1, 0.001, 1))
    key(raya, F(0.3), scale=(1, 0.001, 1))
    key(raya, F(0.55), scale=(1, 1, 1))
    key(raya, fc - 1, location=Vector((0, -6.0, LARGUERO)))
    key(raya, fc, location=Vector((0, -6.0, -9)))
    n = numero("l244", "2,44", (0.1, Y - 1.15, LARGUERO - 0.48), 0.5, _mat("rojo_n", (235, 40, 50), 0.35, 0.5), yaw=-math.pi / 2)
    aparecer(n, F(0.67))
    n2 = numero("l256", "2,56", (0.1, Y - 1.15, GENOVA + EXTRA + 0.05), 0.5, oro_m(), yaw=-math.pi / 2)
    key(n2, 1, scale=(1, 1, 1))
    for o in (n, n2):
        key(o, fc - 1, location=o.location)
        key(o, fc, location=Vector((0, 0, -9)))
    g = portero((-1.0, Y_GOL - 0.4, 0), 0.0)
    g.cabeza(1, 0.3, -0.5)
    g.expresion(1, "sorpresa")
    estadio(brazos=0.4)
    cm = _planos(sc, [(28, [(1, (6.4, -5.3, 3.3), (0.0, -6.0, 3.15)), (fc - 1, (5.7, -5.4, 3.35), (0.0, -6.0, 3.2))]),
                      (36, [(fc, (0.5, -1.7, 5.0), (0.0, Y + 0.3, 3.1)), (F(dur), (0.25, -2.0, 4.8), (0.0, Y + 0.3, 3.2))])])
    temblor(cm, F(0.23), 5, 0.03, 41)
    temblor(cm, fc + 1, 5, 0.03, 42)


def s_madrid(sc, dur):
    p, base, f1, f2, fs, fp, zb = _vuelo(sc, dur, "madrid", 2.93, (0.79, 1.55), 1.95, 2.95,
                                         ("1,87", "2,10", "2,34", "2,56", "2,78", "2,93"), 6400, 0.15)
    r = _alto(Personaje("rival", kit=(206, 24, 34), num="4", pelo="raya", pelo_col=(120, 78, 40), piel=(240, 200, 170),
                        pantalon=(245, 245, 248), medias=(20, 20, 24)).build(), 1.85)
    de_pie(r, (-1.65, Y - 0.6, 0), math.pi)
    r.expresion(1, "picaro")
    r.cabeza(fs, 0.0, 0.0)
    r.cabeza(fs + 8, -0.4, -0.5)
    r.expresion(fs + 6, "sorpresa")
    for i, (x, z, s) in enumerate(((-1.9, 3.7, 0.5), (2.1, 4.9, 0.6), (-1.7, 5.7, 0.45))):
        n = nube(f"nube{i}", (x, Y - 1.8, z), s)
        key(n, 1, location=Vector((x, Y - 1.8, z)))
        key(n, F(dur), location=Vector((x + 0.5, Y - 1.8, z)))
    estadio(brazos=0.45, botes=[(2.8, 99, 0.18)])
    cm = _planos(sc, [(30, [(1, (0.5, -2.0, 0.7), (-0.65, Y, 1.7)), (f1 - 1, (0.3, -2.3, 0.75), (-0.65, Y, 1.75))]),
                      (34, [(f1, (0.9, -2.7, 1.5), (-1.0, Y, 1.75)), (fs - 1, (0.6, -3.0, 1.6), (-1.0, Y, 1.75))]),
                      (24, [(fs, (0.0, -1.7, 1.0), (-0.25, Y, 1.9)), (fp, (0.0, -1.3, 2.5), (-0.25, Y, 3.45)),
                            (F(dur), (-0.1, -1.5, 2.6), (-0.25, Y, 3.55))])])
    temblor(cm, fs + 1, 5, 0.03, 51)
    temblor(cm, fp, 6, 0.045, 52)


def _canasta(x, y):
    """Canasta a escala (aro a 3,05 m), sin marcas."""
    tab, nar = _mat("tablero", (205, 214, 232), 0.35, 0.4), _mat("aro_m", (240, 92, 30), 0.35, 0.5)
    _cilindro("canasta_poste", (x, y - 1.15, 0), (x, y - 1.15, ARO + 0.3), 0.09, _mat("canasta_p", (40, 46, 70), 0.4, 0.4))
    _caja("canasta_tab", (x, y - 0.62, ARO + 0.42), (1.7, 0.06, 1.15), tab, bisel=0.02)
    for i, (dx, dz, w, h) in enumerate(((0, 0.52, 0.62, 0.05), (0, 0.12, 0.62, 0.05), (-0.29, 0.32, 0.05, 0.4),
                                        (0.29, 0.32, 0.05, 0.4))):
        _caja(f"canasta_c{i}", (x + dx, y - 0.58, ARO + dz), (w, 0.02, h), nar)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.03, location=(x, y - 0.2, ARO))
    t = bpy.context.active_object
    t.name = "aro"
    t.data.materials.append(nar)
    smooth(t)
    hilo = _mat("canasta_red", (248, 248, 250), 0.6, 0.0)
    for k in range(12):
        a, b = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        p0 = (x + 0.33 * math.cos(a), y - 0.2 + 0.33 * math.sin(a), ARO)
        for c in (a + (b - a) * 1.5, a - (b - a) * 1.5):
            _cilindro(f"hilo{k}{c:.2f}", p0, (x + 0.2 * math.cos(c), y - 0.2 + 0.2 * math.sin(c), ARO - 0.5), 0.009, hilo, verts=6)


def s_aro(sc, dur):
    """Flota junto a la canasta; en «un aro de la NBA» el balón entra por el aro. El pívot no se lo cree."""
    fc = F(1.71)
    p = cr7("madrid")
    loc = Vector((-0.6, Y, MADRID - FRENTE))
    flotar(p, 1, F(dur) + 4, loc)
    p.expresion(1, "picaro")
    _canasta(0.75, Y)
    v = _alto(Personaje("pivot", kit=(92, 40, 150), num="0", pelo="rapado", pelo_col=(20, 16, 14), piel=(120, 80, 54),
                        ojos=(40, 26, 18), pantalon=(92, 40, 150), medias=(245, 245, 248), ribete=(255, 200, 60)).build(), 2.08)
    de_pie(v, (1.55, Y + 0.45, 0), math.pi)
    v.expresion(1, "sorpresa")
    v.cabeza(1, 0.45, -0.5)
    for f, z in ((1, -9), (fc - 1, -9), (fc, 0)):                                               # solo en el plano abierto
        key(v.root, f, location=Vector((1.55, Y + 0.45, z)), rotation_euler=(0, 0, math.pi))
    m = _mat("doce", (60, 210, 100), 0.35, 0.5)
    for nom, z in (("doce_a", MADRID), ("doce_b", ARO)):
        _caja(nom, (0.1, Y + 0.45, z), (0.62, 0.04, 0.03), m)
    _caja("doce_v", (0.1, Y + 0.45, (MADRID + ARO) / 2), (0.04, 0.04, ARO - MADRID), m)
    n = numero("doce_n", "12 cm", (0.05, Y + 0.45, ARO + 0.42), 0.36, m)
    aparecer(n, F(0.3))
    fb, fe = F(2.0), F(2.61)
    pelota([(1, (-0.6, Y + 0.6, MADRID + 0.1)), (fb, (-0.6, Y + 0.6, MADRID + 0.1)), (fb + 7, (0.2, Y + 0.3, ARO + 0.75)),
            (fe, (0.75, Y - 0.2, ARO + 0.08)), (fe + 7, (0.75, Y - 0.2, ARO - 1.1)), (fe + 14, (0.75, Y - 0.2, ARO - 2.6))])
    p.cabeza(fb - 4, 0.0, -0.2)
    p.cabeza(fb, 0.3, 0.12)
    p.expresion(fe, "grito")
    for i, (x, z, s) in enumerate(((-2.1, 4.9, 0.55), (2.3, 6.2, 0.6))):
        nube(f"nube{i}", (x, Y - 2.4, z), s)
    confeti_desde((0.6, Y, 1.5), 2.0, 4.0, 90, fe, F(dur) + 24, 361)
    estadio(brazos=0.5, botes=[(2.6, 99, 0.18)])
    cm = _planos(sc, [(32, [(1, (-0.3, -1.9, 3.75), (0.05, Y, 4.05)), (fc - 1, (0.1, -2.2, 3.8), (0.1, Y, 4.05))]),
                      (24, [(fc, (0.7, -0.9, 2.2), (0.35, Y, 3.25)), (F(dur), (0.5, -1.3, 2.3), (0.35, Y, 3.3))])])
    temblor(cm, F(0.3), 5, 0.025, 61)
    temblor(cm, fe, 6, 0.04, 62)


def s_cierre(sc, dur):
    """El amigo se agacha con todas sus fuerzas, salta… y apenas despega. Cristiano le pasa volando por encima."""
    fc, f3 = F(1.25), F(2.05)
    a = _alto(Personaje("amigo", kit=(255, 150, 40), num="", pelo="rizos", pelo_col=(60, 38, 22), piel=(240, 196, 160),
                        ojos=(70, 46, 26), pantalon=(60, 66, 84), medias=(245, 245, 248)).build(), 1.72)
    base = Vector((0, Y, 0))
    de_pie(a, base, math.pi)
    a.expresion(1, "feliz")
    f0 = F(1.37)
    a.pose(F(0.9), hips=(-0.9, -0.9), knees=(1.6, 1.6), shoulders=((0.9, 0.4), (0.9, -0.4)), elbows=(-0.4, -0.4), lean=0.45,
           pelvis_z=-0.24)
    a.expresion(F(0.9), "enfadado")
    a.pose(f0, hips=(-0.9, -0.9), knees=(1.6, 1.6), shoulders=((0.9, 0.4), (0.9, -0.4)), elbows=(-0.4, -0.4), lean=0.45,
           pelvis_z=-0.24)
    for k in range(4):                              # saltitos de 4 cm
        f = f0 + 3 + 5 * k
        key(a.root, f, location=base, rotation_euler=(0, 0, math.pi))
        key(a.root, f + 2, location=base + Vector((0, 0, 0.055)), rotation_euler=(0, 0, math.pi))
        a.pose(f + 2, shoulders=((-0.2, 2.2), (-0.2, -2.2)), elbows=(-0.3, -0.3))
        a.pose(f + 5, hips=(-0.15, -0.15), knees=(0.3, 0.3), shoulders=((-0.2, 1.9), (-0.2, -1.9)), elbows=(-0.5, -0.5),
               pelvis_z=-0.03)
    key(a.root, f0 + 24, location=base, rotation_euler=(0, 0, math.pi))
    a.expresion(f0 + 2, "grito")
    a.expresion(f3 + 2, "sorpresa")
    a.cabeza(f3, 0.0, 0.0)
    a.cabeza(f3 + 6, 0.0, -0.45)
    p = cr7()
    aire(p, 1)
    p.expresion(1, "grito")
    key(p.root, 1, location=Vector((0.1, -13.0, 9.0)), rotation_euler=(0, 0, math.pi))
    key(p.root, f3, location=Vector((0.1, -13.0, 9.0)), rotation_euler=(0, 0, math.pi))
    key(p.root, f3 + 1, location=Vector((0.1, -9.5, 2.2)), rotation_euler=(0, 0, math.pi))
    key(p.root, F(dur) + 1, location=Vector((0.1, Y + 0.4, 2.85)), rotation_euler=(0, 0, math.pi))
    estadio(brazos=0.4, botes=[(2.05, 99, 0.16)])
    cm = _planos(sc, [(28, [(1, (0.6, -2.3, 1.3), (0.0, Y, 1.45)), (fc - 1, (0.2, -2.7, 1.3), (0.0, Y, 1.4))]),
                      (50, [(fc, (0.6, -4.2, 0.2), (0.0, Y, 0.28)), (f3 - 1, (0.35, -4.35, 0.2), (0.0, Y, 0.28))]),
                      (24, [(f3, (0.25, -0.9, 1.3), (0.0, Y, 2.2)), (F(dur), (0.35, -0.7, 1.4), (0.0, Y, 2.9))])])
    temblor(cm, f3 + 2, 7, 0.04, 71)


ESCENAS = {"gancho": s_gancho, "embarque": s_embarque, "genova": s_genova, "larguero": s_larguero, "madrid": s_madrid,
           "aro": s_aro, "cierre": s_cierre}
TOMAS = {"genova": [], "madrid": [], "larguero": []}                                     # desde abajo, la cabeza tapaba el contador
ROTULOS = {
    "gancho": [("¿MÁS ALTO?", "amarillo", 0.1, 1.3), ("¡QUE EL LARGUERO!", "amarillo", 1.67, None)],
    "embarque": [("CR7 AIRLINES", "amarillo", 0.73, 1.6), ("¡DESPEGAMOS!", "blanco", 1.8, None)],
    "genova": [("VUELO 1: GÉNOVA", "blanco", 0.15, 1.45), ("2,56 m", "amarillo", 2.6, None)],
    "larguero": [("LARGUERO: 2,44 m", "blanco", 0.25, 1.55), ("DESDE ARRIBA", "amarillo", 1.7, None)],
    "madrid": [("VUELO 2: MADRID", "blanco", 0.15, 1.85), ("2,93 m", "amarillo", 2.95, None)],
    "aro": [("A 12 cm...", "amarillo", 0.2, 1.65), ("¡DE UN ARO NBA!", "amarillo", 1.95, None)],
    "cierre": [("MÁNDASELO", "blanco", 0.15, 1.2), ("SALTO: 4 cm", "amarillo", 1.35, 2.0)],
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
    if name in ("gancho", "larguero"):              # larguero y cara, los dos nítidos
        sc.camera.data.dof.aperture_fstop = 11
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
