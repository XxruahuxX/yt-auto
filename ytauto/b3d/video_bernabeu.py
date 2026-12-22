"""«El único estadio con estas 4 finales»: el Bernabéu ha acogido finales de Mundial, Eurocopa, Copa de Europa y
Libertadores. Cada final sale en un podio en el césped: el campeón levanta su trofeo, el finalista se sienta en la
hierba y la pantalla del estadio enseña el resultado.

Formato: podio + pantalla + trofeos estilizados (no son réplicas), jugadores genéricos con los colores de cada
equipo (sin escudos ni caras reales), rótulos grandes abajo y subtítulo arriba. Estilo «vinilo» del canal.

Uso: B3D_ESTILO=vinilo python -m ytauto.b3d.video_bernabeu SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_bernabeu --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/098_bernabeu_finales.yaml (tiempos de las palabras medidos con Whisper)."""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import video_temblor as vt
from .core import key, mat, smooth, srgb
from .escenario import balon, cesped, cielo, lineas, porteria, vallas
from .famosos import rayas
from .personaje import Personaje
from .pulido import finalizar
from .video_maldicion import _fuente, _mat_img, _metal, _plano, _torno, aparecer, confeti_desde, copa_euro, copa_mundo
from .video_penalti import FPS, F, vida
from .video_temblor import _caja, _cilindro, _vacio, camara, marcador, mirar_a, publico

OUT = "/tmp"

# ------------------------------------------------------------------ datos (web del Real Madrid, 3-dic-2026)
# Copa de Europa 1957 Real Madrid 2-0 Fiorentina · Eurocopa 1964 España 2-1 URSS · Copa de Europa 1969 Milan 4-1
# Ajax · 1980 Nottingham Forest 1-0 Hamburgo · Mundial 1982 Italia 3-1 RFA · Champions 2010 Inter 2-0 Bayern ·
# Libertadores 2018 River 3-1 Boca (vuelta; la ida fue 2-2 en Buenos Aires). La Libertadores sólo ha tenido una
# final en Europa (esa) y la Eurocopa sólo en Europa: ningún otro estadio junta las cuatro.
BLANCO = (248, 248, 250)
KITS = {
    "rm": dict(kit=BLANCO, pantalon=BLANCO, medias=BLANCO, ribete=(120, 60, 170)),
    "fiore": dict(kit=(110, 44, 150), pantalon=BLANCO, medias=(110, 44, 150), ribete=BLANCO),
    "esp": dict(kit=(200, 18, 34), pantalon=(20, 32, 96), medias=(20, 32, 96), ribete=(250, 204, 40)),
    "urss": dict(kit=BLANCO, pantalon=BLANCO, medias=(200, 20, 30), ribete=(200, 20, 30)),
    "milan": dict(kit=(200, 20, 30), pantalon=BLANCO, medias=(22, 22, 26), ribete=(22, 22, 26),
                  rayas=((200, 20, 30), (22, 22, 26))),
    "nott": dict(kit=(206, 20, 36), pantalon=BLANCO, medias=(206, 20, 36), ribete=BLANCO),
    "ita": dict(kit=(36, 110, 206), pantalon=BLANCO, medias=(36, 110, 206), ribete=BLANCO),
    "rfa": dict(kit=BLANCO, pantalon=(22, 22, 26), medias=BLANCO, ribete=(22, 22, 26)),
    "inter": dict(kit=(20, 70, 180), pantalon=(22, 22, 26), medias=(22, 22, 26), ribete=(20, 70, 180),
                  rayas=((20, 70, 180), (20, 20, 26))),
    "bayern": dict(kit=(212, 20, 40), pantalon=(212, 20, 40), medias=(212, 20, 40), ribete=BLANCO),
    "river": dict(kit=BLANCO, pantalon=(22, 22, 26), medias=BLANCO, ribete=(220, 30, 40),
                  banda=("diagonal", (220, 30, 40))),
    "boca": dict(kit=(22, 52, 140), pantalon=(22, 52, 140), medias=(22, 52, 140), ribete=(250, 200, 0),
                 banda=("horizontal", (250, 200, 0))),
}
NEUTRO = [BLANCO, BLANCO, (120, 60, 170), (250, 200, 30), (30, 90, 200), (220, 30, 40), BLANCO, (20, 20, 26)]
ASIENTOS = ((36, 56, 120), (236, 236, 240), (236, 236, 240))
PODIO = Vector((0.0, -6.0, 0.0))
ALTO_PODIO = 0.4


# ------------------------------------------------------------------ texturas
def _png_placa(nombre, texto, fondo=(24, 30, 60), tinta=(255, 214, 80)):
    from PIL import Image, ImageDraw
    w, h = 600, 200
    im = Image.new("RGB", (w, h), fondo)
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 6, h - 6), outline=(220, 180, 70), width=8)
    size = 120
    f = _fuente(size)
    while d.textlength(texto, font=f) > w - 60:
        size -= 4
        f = _fuente(size)
    d.text((w / 2, h / 2 + 4), texto, font=f, fill=tinta, anchor="mm")
    p = os.path.join(OUT, f"placa_{nombre}.png")
    im.save(p)
    return p


# ------------------------------------------------------------------ trofeos (estilizados, no réplicas)
def copa_europa(nombre, loc, s=1.0):
    """Copa de plata de asas enormes («orejona»)."""
    root = _vacio(nombre, loc)
    root.scale = (s, s, s)
    plata = _metal("plata_europa", (226, 229, 236), 0.15)
    perfil = [(0.0, 0.0), (0.13, 0.0), (0.13, 0.05), (0.09, 0.07), (0.05, 0.13), (0.04, 0.25), (0.06, 0.33),
              (0.13, 0.45), (0.165, 0.57), (0.17, 0.63), (0.155, 0.635), (0.0, 0.635)]
    _torno(nombre + "_cuerpo", perfil, plata, parent=root)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.022, location=(0, 0, 0),
                                         major_segments=40, minor_segments=10)
        a = bpy.context.active_object
        a.name = f"{nombre}_asa{sx}"
        a.data.materials.append(plata)
        smooth(a)
        a.rotation_euler = (math.pi / 2, 0, 0)
        a.scale = (0.75, 1.25, 1.0)
        a.location = (sx * 0.2, 0, 0.43)
        a.parent = root
    return root


def copa_libertadores(nombre, loc, s=1.0):
    """Copa de plata sobre peana de madera, con un jugador diminuto encima."""
    root = _vacio(nombre, loc)
    root.scale = (s, s, s)
    plata = _metal("plata_liberta", (222, 224, 230), 0.18)
    madera = mat("liberta_madera", srgb(92, 52, 30), 0.35, coat=0.6)
    _torno(nombre + "_peana", [(0.0, 0.0), (0.16, 0.0), (0.16, 0.12), (0.12, 0.15), (0.0, 0.15)], madera, parent=root)
    perfil = [(0.0, 0.15), (0.1, 0.15), (0.06, 0.2), (0.035, 0.32), (0.05, 0.38), (0.12, 0.46), (0.15, 0.56),
              (0.13, 0.6), (0.06, 0.62), (0.0, 0.63)]
    _torno(nombre + "_cuerpo", perfil, plata, parent=root)
    _cilindro(nombre + "_mu_cuerpo", (0, 0, 0.63), (0, 0, 0.71), 0.022, plata, root, 12)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=(0, 0, 0.735), segments=16, ring_count=8)
    c = bpy.context.active_object
    c.name = nombre + "_mu_cabeza"
    c.data.materials.append(plata)
    smooth(c)
    c.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(0.035, -0.01, 0.645), segments=16, ring_count=8)
    b = bpy.context.active_object
    b.name = nombre + "_mu_balon"
    b.data.materials.append(plata)
    b.parent = root
    return root


TROFEO = {"mundo": copa_mundo, "euro": copa_euro, "europa": copa_europa, "liberta": copa_libertadores}


# ------------------------------------------------------------------ jugadores
def banda(p, col, modo="horizontal", ancho=0.2, off=0.12):
    """Banda en el cuerpo de la camiseta: horizontal (Boca) o diagonal (River)."""
    body = bpy.data.objects.get(p.n + "_cuerpo")
    m = p.m_shirt.copy()
    m.name = p.n + "_banda_cam"
    body.data.materials[0] = m
    nt, ln = m.node_tree.nodes, m.node_tree.links
    bsdf = nt["Principled BSDF"]
    tc = nt.new("ShaderNodeTexCoord")
    dp = nt.new("ShaderNodeVectorMath")
    dp.operation = "DOT_PRODUCT"
    dp.inputs[1].default_value = (0.0, 0.0, 1.0) if modo == "horizontal" else (0.62, 0.0, 0.78)
    sub = nt.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = off if modo == "horizontal" else 0.0
    ab = nt.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    lt = nt.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = ancho
    mix = nt.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*srgb(*p.kit), 1)
    mix.inputs["B"].default_value = (*srgb(*col), 1)
    ln.new(tc.outputs["Object"], dp.inputs[0])
    ln.new(dp.outputs["Value"], sub.inputs[0])
    ln.new(sub.outputs[0], ab.inputs[0])
    ln.new(ab.outputs[0], lt.inputs[0])
    ln.new(lt.outputs[0], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def jugador(n, equipo, num, pelo="raya", pelo_col=(46, 32, 22), piel=(234, 190, 156), ojos=(70, 46, 26)):
    """Jugador genérico con los colores de un equipo (no es nadie en concreto)."""
    k = KITS[equipo]
    p = Personaje(n, kit=k["kit"], num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=ojos,
                  pantalon=k["pantalon"], medias=k["medias"], ribete=k["ribete"]).build()
    if "rayas" in k:
        rayas(p, *k["rayas"], n=9)
    if "banda" in k:
        banda(p, k["banda"][1], k["banda"][0])
    return p


SIGUE = []          # (trofeo, personaje, f0, f1, dz): el trofeo va entre las manos (se calcula al final)


def sujetar(p, f):
    """Trofeo a la altura del pecho, con las dos manos."""
    p.pose(f, shoulders=((-1.15, 0.2), (-1.15, -0.2)), elbows=(-1.15, -1.15))


def levantar(p, f, k=0):
    """Trofeo en alto a un lado: la mano derecha sale de la silueta de la cabeza (con la cabeza grande del
    estilo vinilo los brazos no llegan por encima); puño izquierdo arriba."""
    sw = 0.1 if k % 2 else 0.0
    p.pose(f, shoulders=((-0.3, 2.35 + sw), (-0.3, -2.1 - sw)), elbows=(-0.55, -0.15), lean=-0.05)


def _seguir_trofeos(sc):
    for tro, p, f0, f1, dz in SIGUE:
        hr = bpy.data.objects[p.n + "_manoR"]
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            tro.location = hr.matrix_world.translation + Vector((0, 0, dz))
            tro.keyframe_insert("location", frame=f)


def campeon(p, loc, tro, t_lev, dur, salto=True):
    """En el podio: sujeta el trofeo y lo levanta en t_lev; luego bota con él en alto."""
    loc = Vector(loc)
    yaw = math.pi
    p.place(tuple(loc), yaw, 1)
    p.reposo(1)
    sujetar(p, 1)
    p.expresion(1, "feliz")
    fl = F(t_lev)
    sujetar(p, fl - 4)
    levantar(p, fl + 3)
    p.expresion(fl, "grito")
    if salto:
        k = 0
        f = fl + 4
        while f < F(dur):
            key(p.root, f, location=loc + Vector((0, 0, 0.16 if k % 2 else 0.0)))
            levantar(p, f, k)
            f += 6
            k += 1
    SIGUE.append((tro, p, 1, F(dur), -0.12))


def finalista(p, loc, yaw=math.pi - 0.25):
    """Sentado en el césped, cabizbajo."""
    sent = dict(hips=(-1.5, -1.45), knees=(0.2, 0.3), lean=-0.12)
    p.place((loc[0], loc[1], -0.48), yaw, 1)
    p.pose(1, shoulders=((0.15, 0.3), (0.15, -0.3)), elbows=(-0.6, -0.6), **sent)
    p.expresion(1, "triste")
    p.cabeza(1, 0.0, -0.3, 0.0)
    p.mirar(1, 0.0, -0.3)


# ------------------------------------------------------------------ atrezo
def podio(ancho=1.3):
    blanco = mat("podio_blanco", srgb(246, 246, 248), 0.3, coat=0.5)
    oro = _metal("podio_oro", (240, 190, 70), 0.25)
    bpy.ops.mesh.primitive_cylinder_add(radius=ancho, depth=ALTO_PODIO, location=PODIO + Vector((0, 0, ALTO_PODIO / 2)),
                                        vertices=64)
    o = bpy.context.active_object
    o.name = "podio"
    o.data.materials.append(blanco)
    smooth(o)
    bpy.ops.mesh.primitive_torus_add(major_radius=ancho, minor_radius=0.035, location=PODIO + Vector((0, 0, ALTO_PODIO)),
                                     major_segments=96, minor_segments=10)
    t = bpy.context.active_object
    t.name = "podio_aro"
    t.data.materials.append(oro)
    smooth(t)


def pedestal(nombre, loc, alto, texto, trofeo=None, t_in=None, s=0.9):
    """Columna blanca con placa delante y, encima, un trofeo (que aparece en t_in)."""
    loc = Vector(loc)
    blanco = mat("ped_blanco", srgb(246, 246, 248), 0.3, coat=0.5)
    oro = _metal("ped_oro", (240, 190, 70), 0.25)
    _caja(nombre + "_col", loc + Vector((0, 0, alto / 2)), (0.62, 0.62, alto), blanco, bisel=0.03)
    _caja(nombre + "_tapa", loc + Vector((0, 0, alto + 0.02)), (0.7, 0.7, 0.04), oro, bisel=0.01)
    _plano(nombre + "_placa", 0.58, 0.2, _mat_img(nombre + "_placa_m", _png_placa(nombre, texto), emit=0.6,
                                                    alpha=False), loc + Vector((0, 0.313, alto * 0.72)))
    if trofeo:
        c = TROFEO[trofeo](nombre + "_trofeo", loc + Vector((0, 0, alto + 0.04)), s)
        if t_in is not None:
            aparecer(c, F(t_in), s)
        return c
    return None


def estadio(cols=NEUTRO, brazos=0.45, botes=((0.0, 99, 0.12),), pantalla=None, px=-3.4):
    cielo()
    cesped()
    lineas()
    porteria()
    vallas(OUT)
    if pantalla:
        marcador(Vector((px, -12.9, 0)), mirar_a((px, -12.9), (1.4, 1.0)) - math.pi, pantalla, w=4.8, h=2.7,
                 alto=2.5)
    publico(cols, ASIENTOS, brazos=brazos, botes=list(botes))


def cols_de(a, b):
    ka, kb = KITS[a], KITS[b]
    return [ka["kit"], kb["kit"], ka["ribete"], kb["ribete"], ka["kit"], kb["kit"], BLANCO, ka["pantalon"]]


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    vt._png_marcador = _png_marcador_gancho    # sólo en este proceso (una escena por proceso)
    for k, (x, y, h, txt, tro, t) in enumerate(((0.8, -5.2, 0.75, "MUNDIAL", "mundo", 2.27),
                                                (-0.8, -5.2, 0.75, "EUROCOPA", "euro", 2.87),
                                                (0.8, -6.9, 1.3, "COPA DE EUROPA", "europa", 3.53),
                                                (-0.8, -6.9, 1.3, "LIBERTADORES", "liberta", 4.57))):
        pedestal(f"ped{k}", (x, y, 0), h, txt, tro, t, 1.0)
    confeti_desde((0, -7.0, 0), 5.0, 5.0, 260, F(5.8), F(dur) + 24, 11)
    estadio(brazos=0.5, botes=[(5.75, 99, 0.25)],
            pantalla=[(0, "FINALES", "★ ★ ★ ★"), (5.6, "SANTIAGO", "BERNABÉU")], px=-1.9)
    camara(sc, "c1", [(1, (2.6, 6.0, 6.4), (0.0, -6.2, 1.0)),
                      (F(2.0), (0.3, -1.4, 2.2), (0.0, -6.0, 1.3)),
                      (F(4.9), (0.2, -1.7, 2.15), (-0.05, -6.0, 1.35)),
                      (F(5.6), (0.35, -1.2, 2.3), (-0.4, -6.4, 1.5)),
                      (F(dur), (1.6, 3.0, 4.0), (-1.2, -8.2, 2.0))], lens=30)


def _final(sc, dur, gana, pierde, trofeo, t_lev, pantalla, num=("10", "5"), aspecto=None, cam=None):
    a = aspecto or {}
    p = jugador("campeon", gana, num[0], **a.get("gana", {}))
    tro = TROFEO[trofeo]("trofeo", (0, 0, -20), 0.85)
    campeon(p, PODIO + Vector((0, 0, ALTO_PODIO)), tro, t_lev, dur)
    vida(p, dur, 201)
    q = jugador("finalista", pierde, num[1], **a.get("pierde", {}))
    finalista(q, (1.25, -5.25))
    vida(q, dur, 202)
    podio()
    confeti_desde((0, -6.0, 0), 4.5, 5.0, 220, F(t_lev), F(dur) + 24, 12)
    estadio(cols=cols_de(gana, pierde), botes=[(t_lev, 99, 0.26)], pantalla=pantalla)
    camara(sc, "c1", cam or [(1, (1.5, 1.2, 2.4), (-0.4, -6.4, 1.6)),
                             (F(t_lev), (1.25, 0.2, 2.35), (-0.3, -6.3, 1.8)),
                             (F(dur), (1.1, -0.4, 2.35), (-0.25, -6.2, 1.9))], lens=30)


def s_f1957(sc, dur):
    _final(sc, dur, "rm", "fiore", "europa", 3.5,
           [(0, "COPA DE EUROPA 1957", "REAL MADRID 2-0 FIORENTINA")],
           aspecto={"gana": dict(pelo="raya", pelo_col=(30, 22, 16)),
                    "pierde": dict(pelo="rizos", pelo_col=(40, 28, 20), piel=(226, 180, 140))})


def s_f1964(sc, dur):
    _final(sc, dur, "esp", "urss", "euro", 2.7,
           [(0, "EUROCOPA 1964", "ESPAÑA 2-1 URSS")], num=("9", "4"),
           aspecto={"gana": dict(pelo="pinchos", pelo_col=(36, 26, 18)),
                    "pierde": dict(pelo="rapado", pelo_col=(170, 130, 80), piel=(244, 206, 178))})


def s_f6980(sc, dur):
    for nombre, eq, x, t, num, pelo in (("milan", "milan", 0.55, 1.75, "6", ("raya", (30, 22, 16))),
                                        ("forest", "nott", -0.55, 3.75, "7", ("rizos", (120, 70, 40)))):
        p = jugador(nombre, eq, num, pelo=pelo[0], pelo_col=pelo[1])
        loc = PODIO + Vector((x, 0, ALTO_PODIO))
        tro = copa_europa(nombre + "_copa", (0, 0, -20), 0.85)
        campeon(p, loc, tro, t + 0.45, dur)
        f = F(t)                                   # sube al podio de un salto en t
        key(p.root, 1, location=loc + Vector((0, 0, -30)))
        key(p.root, f - 1, location=loc + Vector((0, 0, -30)))
        key(p.root, f, location=loc + Vector((0, 0, 0.9)), scale=(0.01, 0.01, 0.01))
        key(p.root, f + 5, location=loc + Vector((0, 0, 0.3)), scale=(1.1, 1.1, 1.1))
        key(p.root, f + 9, location=loc, scale=(1, 1, 1))
        vida(p, dur, 203 if eq == "milan" else 204)
    podio(1.5)
    confeti_desde((0, -6.0, 0), 4.5, 5.0, 220, F(1.8), F(dur) + 24, 13)
    estadio(cols=[(200, 20, 30), (22, 22, 26), BLANCO, (206, 20, 36), (200, 20, 30), BLANCO, (22, 22, 26), BLANCO],
            botes=[(1.8, 99, 0.24)],
            pantalla=[(0, "COPA DE EUROPA", "★ ★ ★ ★"), (1.7, "COPA DE EUROPA 1969", "MILAN 4-1 AJAX"),
                      (3.7, "COPA DE EUROPA 1980", "NOTTINGHAM FOREST 1-0 HAMBURGO")])
    camara(sc, "c1", [(1, (1.5, 0.6, 2.4), (-0.4, -6.4, 1.55)),
                      (F(dur), (1.1, -0.6, 2.25), (-0.3, -6.2, 1.75))], lens=30)


def s_f1982(sc, dur):
    _final(sc, dur, "ita", "rfa", "mundo", 2.8,
           [(0, "MUNDIAL 1982", "ITALIA 3-1 RFA")], num=("20", "11"),
           aspecto={"gana": dict(pelo="rizos", pelo_col=(30, 22, 16), piel=(226, 182, 146)),
                    "pierde": dict(pelo="raya", pelo_col=(190, 150, 90), piel=(246, 210, 184))})


def s_f2010(sc, dur):
    _final(sc, dur, "inter", "bayern", "europa", 2.2,
           [(0, "CHAMPIONS 2010", "INTER 2-0 BAYERN")], num=("22", "7"),
           aspecto={"gana": dict(pelo="rapado", pelo_col=(30, 22, 16), piel=(150, 100, 70)),
                    "pierde": dict(pelo="pinchos", pelo_col=(200, 160, 100), piel=(246, 210, 184))})


def s_f2018(sc, dur):
    _final(sc, dur, "river", "boca", "liberta", 4.15,
           [(0, "LIBERTADORES 2018", "FINAL EN MADRID"), (2.3, "PRIMERA VEZ", "FUERA DE AMÉRICA"),
            (4.05, "LIBERTADORES 2018", "RIVER 3-1 BOCA")], num=("10", "10"),
           aspecto={"gana": dict(pelo="raya", pelo_col=(40, 28, 20), piel=(232, 188, 150)),
                    "pierde": dict(pelo="rizos", pelo_col=(30, 22, 16), piel=(200, 150, 110))})


def _png_marcador_bajo(i, arriba, abajo, estrellas=7):
    """Pantalla con el texto en la mitad de abajo: el subtítulo cae sobre la franja de arriba de la pantalla, así
    que arriba sólo van estrellas (una por final). Con una sola línea, ésta va más grande."""
    from PIL import Image, ImageDraw
    w, h = 1020, 570
    im = Image.new("RGB", (w, h), (12, 16, 36))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 8, h - 8), outline=(70, 90, 150), width=10)
    if estrellas:
        d.text((w / 2, 125), " ".join("★" * estrellas), font=_fuente(78), fill=(255, 208, 40), anchor="mm")
    lineas = [(arriba, 335, 128, (255, 208, 40)), (abajo, 470, 118, (255, 255, 255))]
    if not abajo:
        lineas = [(arriba, 400, 190, (255, 208, 40))]
    for txt, y, size, col in lineas:
        f = _fuente(size)
        while d.textlength(txt, font=f) > w - 70:
            size -= 6
            f = _fuente(size)
        d.text((w / 2, y), txt, font=f, fill=col, anchor="mm")
    p = os.path.join(vt.OUT, f"marcador_{i}.png")
    im.save(p)
    return p


_png_marcador_normal = vt._png_marcador


def _png_marcador_gancho(i, arriba, abajo):
    """Gancho: la primera pantalla («FINALES») queda bajo el subtítulo; la segunda sale con la cámara ya lejos."""
    if i == 0:
        return _png_marcador_bajo(i, arriba, "", estrellas=4)
    return _png_marcador_normal(i, arriba, abajo)


def s_cierre(sc, dur):
    vt._png_marcador = _png_marcador_bajo      # sólo en este proceso (una escena por proceso)
    datos = [(1.65, -7.4, 1.2, "1957", "europa"), (0.55, -7.4, 1.2, "1969", "europa"),
             (-0.55, -7.4, 1.2, "1980", "europa"), (-1.65, -7.4, 1.2, "2010", "europa"),
             (1.1, -5.7, 0.7, "1964", "euro"), (0.0, -5.7, 0.7, "1982", "mundo"), (-1.1, -5.7, 0.7, "2018", "liberta")]
    for k, (x, y, alto, txt, tro) in enumerate(datos):
        pedestal(f"ped{k}", (x, y, 0), alto, txt, tro, None, 0.85)
    confeti_desde((0, -6.5, 0), 5.0, 5.0, 220, 1, F(dur) + 24, 14)
    estadio(brazos=0.55, botes=[(0.0, 99, 0.2)], pantalla=[(0, "SANTIAGO BERNABÉU", "7 GRANDES FINALES")], px=-0.05)
    camara(sc, "c1", [(1, (-0.05, -0.6, 2.5), (-0.05, -6.6, 1.3)),
                      (F(dur), (-0.05, -1.2, 2.45), (-0.05, -6.6, 1.32))], lens=30)


ESCENAS = {"gancho": s_gancho, "f1957": s_f1957, "f1964": s_f1964, "f6980": s_f6980, "f1982": s_f1982,
           "f2010": s_f2010, "f2018": s_f2018, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("MUNDIAL", "amarillo", 2.25, 2.8), ("EUROCOPA", "blanco", 2.85, 3.45),
               ("COPA DE EUROPA", "blanco", 3.5, 4.5), ("LIBERTADORES", "amarillo", 4.55, 5.7),
               ("EL BERNABÉU", "amarillo", 5.8, None)],
    "f1957": [("COPA DE EUROPA 1957", "blanco", 0.2, 3.4), ("REAL MADRID 2-0", "amarillo", 3.5, None)],
    "f1964": [("EUROCOPA 1964", "blanco", 0.2, 3.9), ("ESPAÑA 2-1 URSS", "rojo", 4.0, None)],
    "f6980": [("1969 · MILAN", "rojo", 1.75, 3.6), ("1980 · NOTTINGHAM", "rojo", 3.75, None)],
    "f1982": [("MUNDIAL 1982", "amarillo", 0.2, 2.7), ("ITALIA 3-1 RFA", "blanco", 2.8, None)],
    "f2010": [("CHAMPIONS 2010", "blanco", 0.2, 2.1), ("INTER 2-0 BAYERN", "amarillo", 2.2, None)],
    "f2018": [("LIBERTADORES 2018", "blanco", 0.3, 2.3), ("¡FUERA DE AMÉRICA!", "amarillo", 2.95, 4.05),
              ("RIVER 3-1 BOCA", "rojo", 4.15, None)],
    "cierre": [("¿CUÁL ELIGES?", "verde", 1.7, None)],
}


def main():
    global OUT
    if sys.argv[1] == "--rotulos":
        from .rotulos import rotular_dir
        rotular_dir(os.path.join(sys.argv[2], "x_3d_" + sys.argv[3]), ROTULOS[sys.argv[3]], FPS)
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    OUT = vt.OUT = os.path.join(out, "tex_" + name)      # texturas por escena: dos colas no se pisan
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (540, 960)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False)
    _seguir_trofeos(sc)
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
