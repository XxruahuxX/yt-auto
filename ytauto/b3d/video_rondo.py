"""«MODRIC vs PEDRI en un rondo imposible». Parodia animada con caricaturas.
Uso: python -m ytauto.b3d.video_rondo SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]
Estadio con portería y grada detrás (+Y): todas las cámaras miran hacia +Y.
Modric a la derecha de pantalla (+x) y Pedri a la izquierda (−x): Modric, de cara a cámara, toca con el
exterior de la pierna de la izquierda de pantalla (su derecha) y el balón va hacia Pedri sin que él mire.
Reglas: nada atraviesa nada (balón y piernas medidos con sondas), los trofeos van cogidos con las dos manos
(Child Of al antebrazo, hueco entre manos = ancho del trofeo) y los rótulos van por encima de la cabeza más
alta (Ramos mide 2,41 m con el pelo)."""
from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import apoyar_pies, cube, key, mat, pivot, sphere, srgb
from .escenario import balon
from .famosos import FAMOSOS
from .pulido import finalizar
from .video_penalti import FPS, F, bola, camera, jarras, vida

MO = Vector((1.3, 1.8, 0))           # Modric (derecha de pantalla)
PE = Vector((-1.3, 1.8, 0))          # Pedri (izquierda)
RA = Vector((0.45, 2.45, 0))         # Ramos (en medio, lado de Modric)
BE = Vector((-0.45, 2.45, 0))        # Bellingham (en medio, lado de Pedri)
RB = 0.11                            # radio del balón
BLANCO, AMARILLO = (255, 255, 255), (255, 210, 0)
MANOS = ("_mano", "_dedo", "_pulgar")


# ------------------------------------------------------------------ utilidades
def yaw_hacia(a, b):
    d = Vector(b) - Vector(a)
    return math.atan2(d.x, -d.y)


def frente(yaw):
    return Vector((math.sin(yaw), -math.cos(yaw), 0))


def lado_l(yaw):
    """Hacia el lado L del muñeco: la izquierda de pantalla cuando mira a cámara."""
    return Vector((-math.cos(yaw), -math.sin(yaw), 0))


def _ang(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def mira(p, f, pos, yaw_cuerpo, punto, pitch=0.0, roll=0.0, tope=1.1):
    """Gira la cabeza hacia un punto del mundo (cabeza yaw + = hacia +x cuando mira a cámara)."""
    rel = _ang(yaw_hacia(pos, punto) - yaw_cuerpo)
    p.cabeza(f, max(-tope, min(tope, rel)), pitch, roll)


def suave(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _perfil(u, frena):
    """Avance 0..1: velocidad constante y frenada suave en la última fracción `frena` del tiempo."""
    if frena <= 0:
        return u
    a = 1 - frena
    tot = a + frena / 2
    if u <= a:
        return u / tot
    x = u - a
    return (a + x - x * x / (2 * frena)) / tot


class Rueda:
    """Balón que rueda sin patinar: el giro sale de lo que avanza."""

    def __init__(self, ball, loc):
        self.ball, self.prev, self.ang = ball, Vector(loc), Vector((0, 0, 0))
        self.prev.z = RB
        bola(ball, 1, tuple(self.prev), tuple(self.ang))

    def a(self, f, loc):
        q = Vector(loc)
        q.z = max(RB, q.z)
        d = q - self.prev
        self.ang.x -= d.y / RB
        self.ang.y += d.x / RB
        bola(self.ball, f, tuple(q), tuple(self.ang))
        self.prev = q

    def rodar(self, f0, camino, t, frena=0.0):
        n = max(2, int(round(t * FPS)))
        for i in range(n + 1):
            self.a(f0 + i, camino(_perfil(i / n, frena)))
        return f0 + n


def recta(a, b, comba=0.0):
    """Camino de a a b; comba > 0 lo curva hacia cámara (−y) por el centro."""
    a, b = Vector(a), Vector(b)
    return lambda s: a.lerp(b, s) + Vector((0, -comba * 4 * s * (1 - s), 0))


def cuando(s_obj, f0, t, frena):
    """Fotograma en que un balón que sale en f0 (rodar con t y frena) pasa por la fracción s_obj."""
    n = max(2, int(round(t * FPS)))
    for i in range(n + 1):
        if _perfil(i / n, frena) >= s_obj:
            return f0 + i
    return f0 + n


def _verts(p, f, contiene):
    sc = bpy.context.scene
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(p.n + "_") and any(s in o.name[len(p.n):] for s in contiene):
            oe = o.evaluated_get(dg)
            out += [oe.matrix_world @ v.co for v in oe.data.vertices]
    return out


def toque(p, f, pierna, d):
    """Dónde poner el balón para que la bota `pierna` lo toque en el fotograma f empujándolo hacia d."""
    vs = _verts(p, f, (f"_bota{pierna}", f"_suela{pierna}"))
    d = Vector((d.x, d.y, 0)).normalized()
    cen = sum(vs, Vector()) / len(vs)
    ext = max(v.dot(d) for v in vs) - cen.dot(d)
    return Vector((cen.x, cen.y, RB)) + d * (ext + RB + 0.006)


def rotulo_a(nombre, texto, loc, f_in, cam, size, col):
    """Rótulo que mira a la cámara `cam`."""
    t = rotulo(nombre, texto, loc, f_in, size=size, col=col)
    t.rotation_euler = (math.radians(90), 0, yaw_hacia(loc, cam))
    return t


def lejos(p, f0, f1=None):
    p.place(C1.LEJOS, 0, f0)
    if f1 is not None:
        p.place(C1.LEJOS, 0, f1)


def sujeta(p, f, x=-1.0, codo=-0.9, giro=0.36, **kw):
    """Brazos al frente con las manos juntas: `giro` (rotación Z del hombro) fija el hueco entre las manos
    (medido: x −1,0/codo −0,9 → giro 0,36 = 0,25 m; giro 0,48 = 0,115 m)."""
    p.pose(f, shoulders=((x, 0), (x, 0)), elbows=(codo, codo), **kw)
    key(p.sh["L"], f, rotation_euler=(x, 0, giro))
    key(p.sh["R"], f, rotation_euler=(x, 0, -giro))


def trofeo(sc, nombre, p, f, tipo):
    """Trofeo dorado entre las manos de p en el fotograma f, pegado al antebrazo R (Child Of): sigue al
    brazo sin flotar ni atravesar los dedos."""
    oro = mat("oro", srgb(255, 196, 40), 0.15, coat=0.8)
    negro = mat("trofeo_base", srgb(30, 30, 34), 0.4)
    raiz = pivot(nombre, (0, 0, 0))
    if tipo == "balon":
        sphere(nombre + "_bola", (0, 0, 0), (0.13, 0.13, 0.13), oro, raiz)
        cube(nombre + "_base", (0, 0, -0.175), (0.07, 0.07, 0.045), negro, raiz, bevel=0.01)
    else:
        cube(nombre + "_copa", (0, 0, 0.02), (0.055, 0.05, 0.12), oro, raiz, bevel=0.02)
        sphere(nombre + "_bola", (0, 0, 0.2), (0.075, 0.075, 0.075), oro, raiz)
        cube(nombre + "_base", (0, 0, -0.135), (0.075, 0.065, 0.035), negro, raiz, bevel=0.01)
    manos = _verts(p, f, MANOS)
    c = sum(manos, Vector()) / len(manos)
    raiz.location = c
    con = raiz.constraints.new("CHILD_OF")
    con.target = p.el["R"]
    sc.frame_set(f)
    con.inverse_matrix = p.el["R"].matrix_world.inverted()
    print("TROFEO", nombre, tuple(round(v, 3) for v in c), flush=True)
    return raiz


def piernas_abiertas(p, f, abre=0.32, **kw):
    """Postura de defensa con las piernas abiertas (hueco entre botas medido: 0,37 m con abre 0,32)."""
    base = dict(knees=(0.3, 0.3), shoulders=((0, 0.6), (0, -0.6)), elbows=(-0.4, -0.4), lean=0.2)
    base.update(kw)
    p.pose(f, **base)
    hx = base.get("hips", (0, 0))
    key(p.hip["L"], f, rotation_euler=(hx[0], abre, 0))
    key(p.hip["R"], f, rotation_euler=(hx[1], -abre, 0))


def sentado(p, f, pos, yaw):
    """Sentado en el césped (culo en el suelo, piernas delante, manos atrás)."""
    p.place((pos.x, pos.y, -0.47), yaw, f)
    p.pose(f, hips=(-1.45, -1.4), knees=(0.35, 0.55), shoulders=((0.65, 0.35), (0.65, -0.35)),
           elbows=(-0.1, -0.1), lean=-0.3)


def pase_pie(p, fk, pierna="R"):
    """Pase con el interior: pierna atrás (fk−5), contacto (fk), acompaña (fk+5) y reposo."""
    i = 0 if pierna == "L" else 1

    def par(a, b):
        return (a, b) if i == 0 else (b, a)
    p.pose(fk - 5, hips=par(0.45, -0.05), knees=par(0.6, 0.2), shoulders=((0.1, 0.45), (0.1, -0.45)),
           elbows=(-0.4, -0.4), lean=0.1)
    p.pose(fk, hips=par(-0.3, 0.0), knees=par(0.15, 0.2), shoulders=((0.1, 0.5), (0.1, -0.5)),
           elbows=(-0.4, -0.4), lean=0.05)
    p.pose(fk + 5, hips=par(-0.55, 0.0), knees=par(0.2, 0.2), shoulders=((0.1, 0.45), (0.1, -0.45)),
           elbows=(-0.4, -0.4))
    p.reposo(fk + 13)


def reparto(f=1):
    ps = {k: FAMOSOS[k]() for k in ("modric", "pedri", "ramos", "bellingham")}
    pos = {"modric": MO, "pedri": PE, "ramos": RA, "bellingham": BE}
    hacia = {"modric": PE + Vector((0, -2.0, 0)), "pedri": MO + Vector((0, -2.0, 0)), "ramos": MO,
             "bellingham": PE}
    for k, p in ps.items():
        p.place(tuple(pos[k]), yaw_hacia(pos[k], hacia[k]), f)
        p.reposo(f)
        p.expresion(f, "feliz" if k in ("modric", "pedri") else "enfadado")
    return ps


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """0–0,9 s Modric (primer plano), 0,9–1,5 s Pedri, 1,5 s→ plano 3/4 del rondo: entran Ramos y Bellingham."""
    estadio_lleno()
    ps = reparto()
    mo, pe, ra, be = (ps[k] for k in ("modric", "pedri", "ramos", "bellingham"))
    ym, yp = -0.3, 0.3
    mo.place(tuple(MO), ym, 1)
    pe.place(tuple(PE), yp, 1)
    b0 = MO + frente(ym) * 0.28 - lado_l(ym) * 0.32         # junto a su bota de la derecha de pantalla
    Rueda(balon(tuple(b0 + Vector((0, 0, RB)))), b0)
    # plano 1: Modric, chulito, mira a cámara
    c1 = MO + Vector((-0.35, -2.05, 1.35))
    camera(sc, "c1", 0, 0.9, tuple(c1), tuple(c1 + Vector((0.03, 0.12, 0.02))), (MO.x, MO.y, 1.15), lens=26)
    t_mo = rotulo_a("txt_mo", "MODRIC", (MO.x, MO.y - 0.1, 2.31), F(0.1), c1, 0.2, BLANCO)
    mo.expresion(F(0.15), "picaro")
    mira(mo, 1, MO, ym, c1)
    mira(mo, F(0.25), MO, ym, c1, pitch=-0.12)
    mira(mo, F(0.6), MO, ym, c1, pitch=0.02)
    # plano 2: Pedri sonríe
    c2 = PE + Vector((0.35, -2.05, 1.35))
    camera(sc, "c2", 0.9, 1.5, tuple(c2), tuple(c2 + Vector((-0.03, 0.1, 0.02))), (PE.x, PE.y, 1.28), lens=26)
    t_pe = rotulo_a("txt_pe", "PEDRI", (PE.x, PE.y - 0.1, 2.52), F(0.95), c2, 0.2, BLANCO)
    pe.expresion(1, "neutral")
    pe.expresion(F(0.95), "feliz")
    mira(pe, 1, PE, yp, c2)
    mira(pe, F(1.0), PE, yp, c2, pitch=-0.08)
    # plano 3: el rondo de frente («VS»); plano 4: más cerca, Ramos y Bellingham entran corriendo al medio
    c3a = Vector((0.0, -2.2, 1.6))
    camera(sc, "c3", 1.5, 2.3, tuple(c3a), (0.0, -2.0, 1.6), (0.0, 1.9, 1.15), lens=21)
    t_vs = rotulo_a("txt_vs", "VS", (0.0, 1.6, 2.6), F(1.55), c3a, 0.42, AMARILLO)
    c3b = Vector((0.0, -0.85, 1.45))
    camera(sc, "c4", 2.3, dur, tuple(c3b), (0.0, -0.78, 1.45), (0.0, 2.6, 1.35), lens=26)
    # en el plano 4 fuera los nombres (del MODRIC solo se veía la «M» en el borde) y el VS más alto (la luz
    # del techo tocaba la «S»); el corte de plano esconde el cambio
    fc4 = F(2.3)
    for t in (t_mo, t_pe):
        key(t, fc4 - 1, scale=(1, 1, 1))
        key(t, fc4, scale=(0, 0, 0))
    key(t_vs, fc4 - 1, location=(0.0, 1.6, 2.6))
    key(t_vs, fc4, location=(0.0, 1.6, 2.68))
    for i, (p, base, rival) in enumerate(((ra, RA, MO), (be, BE, PE))):
        atras = base + Vector((0, 1.35, 0))
        lejos(p, 1, F(1.5) - 1)
        p.place(tuple(atras), 0, F(1.5))
        p.reposo(F(1.5))
        p.reposo(F(2.3) - 2)
        p.correr(F(2.3) + i * 2, F(3.0) + i * 2, tuple(atras), tuple(base), yaw=0.0, pasos_s=3.0, frenada=0.25)
        yd = yaw_hacia(base, rival + Vector((0, -1.2, 0)))
        f0 = F(3.1) + i * 2
        for j, f in enumerate(range(f0, F(dur) + 1, 5)):          # saltitos de defensa
            p.place((base.x, base.y, 0.06 if j % 2 else 0.0), yd, f)
            p.pose(f, knees=(0.35, 0.35), shoulders=((0, 0.6), (0, -0.6)), elbows=(-0.4, -0.4), lean=0.2)
    ra.expresion(F(3.05), "grito")
    be.expresion(F(3.55), "enfadado")
    mira(be, F(3.5), BE, yaw_hacia(BE, PE + Vector((0, -1.2, 0))), c3b)
    mo.expresion(F(1.6), "picaro")
    mira(mo, F(1.6), MO, ym, c3a)
    mira(pe, F(1.6), PE, yp, c3a)
    for i, p in enumerate(ps.values()):
        vida(p, dur, 900 + i)


def s_dato(sc, dur):
    """Los dos con su trofeo cogido con las dos manos; lo levantan al nombrarlo."""
    estadio_lleno()
    ps = reparto()
    mo, pe = ps["modric"], ps["pedri"]
    xm, xp = Vector((0.5, 1.2, 0)), Vector((-0.5, 1.2, 0))
    mo.place(tuple(xm), 0, 1)
    pe.place(tuple(xp), 0, 1)
    for k in ("ramos", "bellingham"):
        lejos(ps[k], 1)
    fm, fp = F(1.2), F(3.25)
    # hueco entre manos = ancho del trofeo (balón 0,26 m; copa 0,11 m), también con los brazos arriba
    sujeta(mo, 1, giro=0.36)
    sujeta(mo, fm - 5, giro=0.36)
    sujeta(mo, fm + 4, x=-1.25, codo=-0.7, giro=0.348)
    sujeta(pe, 1, giro=0.48)
    sujeta(pe, fp - 5, giro=0.48)
    sujeta(pe, fp + 4, x=-1.25, codo=-0.7, giro=0.462)
    trofeo(sc, "trofeo_bo", mo, 1, "balon")
    trofeo(sc, "trofeo_gb", pe, 1, "copa")
    cam = Vector((0.0, -1.3, 1.6))
    rotulo_a("txt_bo", "BALÓN DE ORO\n2018", (0.42, xm.y, 2.42), F(1.25), cam, 0.1, AMARILLO)
    # delante de la cabeza de Pedri (su pelo tapaba el «2021» y más arriba lo borra la luz del techo):
    # misma posición y tamaño en pantalla que a y = 1,2, pero a y = 0,7 y sin sombra
    gb = rotulo_a("txt_gb", "GOLDEN BOY\n2021", (-0.334, 0.7, 2.237), F(3.3), cam, 0.08, AMARILLO)
    gb.visible_shadow = False
    mo.expresion(1, "neutral")
    pe.expresion(1, "neutral")
    mo.expresion(F(1.25), "feliz")
    pe.expresion(F(3.3), "feliz")
    mira(mo, 1, xm, 0, cam)
    mira(pe, 1, xp, 0, cam)
    mira(mo, F(1.3), xm, 0, cam, pitch=-0.1)
    mira(pe, F(3.35), xp, 0, cam, pitch=-0.1)
    mo.cabeza(F(4.55), -0.5, 0.05, 0)                        # se miran de reojo
    pe.cabeza(F(4.7), 0.5, 0.05, 0)
    mo.expresion(F(4.6), "picaro")
    pe.expresion(F(4.75), "picaro")
    vida(mo, dur, 910)
    vida(pe, dur, 911)
    camera(sc, "c1", 0, dur, tuple(cam), (0.0, -1.2, 1.6), (0.0, 1.2, 1.5), lens=26)


def s_modric(sc, dur):
    """Exterior sin mirar: Modric mira a cámara mientras la pasa (plano 1), el balón cruza y llega a Pedri
    (plano 2) y primer plano de Modric con cara de pícaro («sin mirar»)."""
    estadio_lleno()
    ps = reparto()
    mo, pe, ra, be = (ps[k] for k in ("modric", "pedri", "ramos", "bellingham"))
    ym = 0.2
    yp = yaw_hacia(PE, Vector((MO.x, 1.0, 0)))
    mo.place(tuple(MO), ym, 1)
    pe.place(tuple(PE), yp, 1)
    fk = F(0.75)
    # exterior con la pierna L (izquierda de pantalla = su derecha): la cruza un poco y la abre de golpe
    mo.pose(1, shoulders=((0.05, 0.12), (0.05, -0.12)), elbows=(-0.2, -0.2))
    mo.pose(fk - 6, hips=(-0.2, 0.0), knees=(0.45, 0.15), shoulders=((0.1, 0.5), (0.1, -0.5)), elbows=(-0.3, -0.3))
    key(mo.hip["L"], fk - 6, rotation_euler=(-0.2, -0.12, 0))
    mo.pose(fk, hips=(-0.2, 0.0), knees=(0.2, 0.15), shoulders=((0.1, 0.7), (0.1, -0.7)), elbows=(-0.3, -0.3),
            twist=0.1)
    key(mo.hip["L"], fk, rotation_euler=(-0.2, 0.12, 0))
    mo.pose(fk + 4, hips=(-0.15, 0.0), knees=(0.15, 0.15), shoulders=((0.1, 0.8), (0.1, -0.8)),
            elbows=(-0.3, -0.3), twist=0.15)
    key(mo.hip["L"], fk + 4, rotation_euler=(-0.15, 0.45, 0))
    mo.reposo(fk + 14)
    s = toque(mo, fk, "L", lado_l(ym))
    e = PE + frente(yp) * 0.5 + Vector((0, 0, RB))
    rd = Rueda(balon(tuple(s)), s)
    rd.a(fk - 1, s)
    fa = rd.rodar(fk, recta(s, e, comba=0.3), 0.85, 0.4)
    print("PASE", tuple(round(v, 2) for v in s), "->", tuple(round(v, 2) for v in e), "llega", fa, flush=True)
    # Ramos se estira tarde y no llega; Bellingham lo mira pasar
    yr0 = yaw_hacia(RA, MO)
    ra.place(tuple(RA), yr0, 1)
    ra.place(tuple(RA), yr0, fk - 2)
    ra.pose(fk - 2, knees=(0.35, 0.35), shoulders=((0, 0.5), (0, -0.5)), elbows=(-0.4, -0.4), lean=0.15)
    ra.place(tuple(RA + Vector((0, -0.25, 0))), 0.1, fk + 5)
    ra.pose(fk + 5, hips=(-1.0, 0.35), knees=(0.05, 0.9), shoulders=((-0.3, 0.9), (0.2, -0.9)),
            elbows=(-0.3, -0.3), lean=0.3, pelvis_z=-0.2)
    ra.pose(fk + 16, hips=(-0.9, 0.3), knees=(0.1, 0.85), shoulders=((-0.2, 0.8), (0.2, -0.8)),
            elbows=(-0.3, -0.3), lean=0.3, pelvis_z=-0.2)
    ra.expresion(fk + 2, "grito")
    ra.expresion(fk + 12, "sorpresa")
    yb = yaw_hacia(BE, MO)
    be.place(tuple(BE), yb, 1)
    mira(be, fk, BE, yb, s)
    mira(be, fk + 12, BE, yb, e, pitch=0.2)
    be.expresion(fk + 6, "sorpresa")
    # Pedri la ve llegar y la recibe
    mira(pe, 1, PE, yp, MO + Vector((0, 0, 1.4)))
    mira(pe, fa - 8, PE, yp, e, pitch=0.35)
    pe.expresion(fa - 4, "feliz")
    pe.pose(fa - 2, knees=(0.25, 0.2), shoulders=((0.05, 0.25), (0.05, -0.25)), elbows=(-0.3, -0.3))
    pe.reposo(fa + 8)
    # planos: Modric y Ramos (golpeo) → Pedri y Bellingham (llega) → primer plano de Modric
    c1 = Vector((1.0, -0.75, 1.3))
    camera(sc, "c1", 0, 0.95, tuple(c1), (0.95, -0.65, 1.3), (1.05, 1.8, 0.95), lens=26)
    camera(sc, "c1b", 0.95, 1.75, (-0.95, -0.7, 1.3), (-1.0, -0.6, 1.3), (-0.9, 1.8, 0.95), lens=26)
    c2 = Vector((1.08, 0.2, 1.62))
    camera(sc, "c2", 1.75, dur, tuple(c2), (1.1, 0.32, 1.62), (MO.x, MO.y, 1.6), lens=28)
    # Modric no mira el pase: mira a cámara todo el rato, con cara de pícaro
    mo.expresion(F(0.2), "picaro")
    mira(mo, 1, MO, ym, c1)
    mira(mo, fk, MO, ym, c1, pitch=-0.05)
    mira(mo, F(1.75), MO, ym, c2, pitch=-0.05, roll=0.08)
    mo.expresion(F(1.75) + 4, "picaro")
    for i, p in enumerate(ps.values()):
        vida(p, dur, 920 + i)


def s_pedri(sc, dur):
    """Pedri hace la ruleta casi sin moverse (él y el balón giran alrededor de su punto medio, siempre a
    0,52 m): Bellingham llega, se estira a por el balón (ya no está) y cae de culo hacia atrás, lejos de Pedri."""
    estadio_lleno()
    ps = reparto()
    pe, be, mo, ra = (ps[k] for k in ("pedri", "bellingham", "modric", "ramos"))
    lejos(mo, 1)
    r_pos = RA + Vector((0.3, 0.2, 0))
    ra.place(tuple(r_pos), yaw_hacia(r_pos, PE), 1)
    yp0 = yaw_hacia(PE, Vector((MO.x, 1.0, 0)))
    pe.place(tuple(PE), yp0, 1)
    b0 = PE + frente(yp0) * 0.5
    rd = Rueda(balon(tuple(b0 + Vector((0, 0, RB)))), b0)
    f0, f1 = F(0.8), F(1.6)
    rd.a(f0 - 1, b0)
    c0 = (PE + b0) / 2
    c_fin = c0 + Vector((-0.1, -0.35, 0))
    phi0 = math.atan2((PE - c0).y, (PE - c0).x)
    r = 0.26
    pos_pe, yaw_prev = {}, yp0
    for f in range(f0, f1 + 1):
        u = suave((f - f0) / (f1 - f0))
        c = c0.lerp(c_fin, u)
        phi = phi0 - 2 * math.pi * u
        q = c + Vector((math.cos(phi), math.sin(phi), 0)) * r
        bq = c - Vector((math.cos(phi), math.sin(phi), 0)) * r
        yaw_prev += _ang(yaw_hacia(q, bq) - yaw_prev)              # sin saltos de 2π
        pe.place((q.x, q.y, 0), yaw_prev, f)
        pos_pe[f] = q
        rd.a(f, bq)
    for j, f in enumerate(range(f0, f1 + 1, 3)):                   # pasitos durante el giro
        a = j % 2
        pe.pose(f, hips=(0.1 if a else -0.1, -0.1 if a else 0.1), knees=(0.55 if a else 0.2, 0.2 if a else 0.55),
                shoulders=((0.1, 0.45), (0.1, -0.45)), elbows=(-0.5, -0.5), lean=0.12)
    pe.expresion(f0, "picaro")
    pe.reposo(f1 + 6)
    q_fin = pos_pe[f1]
    cam = Vector((-0.35, -1.7, 1.38))
    yf = yaw_prev + _ang(yaw_hacia(q_fin, cam) - yaw_prev)
    pe.place((q_fin.x, q_fin.y, 0), yaw_prev, f1 + 2)
    pe.place((q_fin.x, q_fin.y, 0), yf, f1 + 10)
    pe.expresion(f1 + 6, "feliz")
    # Bellingham llega a presionar desde la derecha y se estira a por el balón (que ya se ha ido)
    bi, bf = Vector((0.7, 2.4, 0)), Vector((0.2, 1.85, 0))
    be.expresion(1, "enfadado")
    be.correr(1, F(0.7), tuple(bi), tuple(bf), yaw=yaw_hacia(bi, bf), pasos_s=3.2, frenada=0.2)
    yb = yaw_hacia(bf, b0)
    fl = F(0.95)
    be.place(tuple(bf), yb, F(0.75))
    be.pose(F(0.75), knees=(0.35, 0.35), shoulders=((0, 0.5), (0, -0.5)), elbows=(-0.4, -0.4), lean=0.2)
    bl = bf + frente(yb) * 0.15
    be.place(tuple(bl), yb, fl)
    be.pose(fl, hips=(-1.0, 0.35), knees=(0.05, 0.9), shoulders=((-0.4, 0.55), (0.2, -0.55)), elbows=(-0.4, -0.4),
            lean=0.3, pelvis_z=-0.18)
    be.expresion(fl, "sorpresa")
    # pierde el equilibrio buscando el balón y cae de culo hacia atrás (+x: lejos de Pedri y de cámara)
    fg = F(1.3)
    be.place(tuple(bl), yb, fg)
    be.pose(fg, hips=(-0.4, 0.2), knees=(0.4, 0.6), shoulders=((-0.3, 1.0), (-0.3, -1.0)), elbows=(-0.3, -0.3),
            lean=-0.1, pelvis_z=-0.1)
    fc = F(1.7)
    be.place(tuple(bl - frente(yb) * 0.12 + Vector((0, 0, -0.25))), yb, fc - 4)
    sentado(be, fc, bl - frente(yb) * 0.25, yb)
    be.expresion(fc, "dolor")
    be.expresion(fc + 12, "triste")
    sentado(be, F(dur), bl - frente(yb) * 0.25, yb)
    mira(be, fc + 8, bl - frente(yb) * 0.25, yb, q_fin, pitch=-0.1)
    mira(ra, F(1.0), r_pos, yaw_hacia(r_pos, PE), b0)
    ra.expresion(F(1.8), "sorpresa")
    camera(sc, "c1", 0, dur, tuple(cam), (-0.3, -1.55, 1.36), (-0.35, 1.6, 0.9), lens=24)
    for i, p in enumerate(ps.values()):
        vida(p, dur, 930 + i)


def lateral(p, f0, f1, a, b, yaw=0.0, pasos_s=4.2):
    """Desplazamiento lateral de defensa, de cara (yaw), con pasitos: las piernas se abren y cierran por turnos
    y la raíz bota un poco. Clave en cada fotograma."""
    a, b = Vector(a), Vector(b)
    for f in range(f0, f1 + 1):
        u = suave((f - f0) / max(1, f1 - f0))
        q = a.lerp(b, u)
        ph = 2 * math.pi * pasos_s * (f - f0) / FPS
        sa, sb = max(0.0, math.sin(ph)), max(0.0, -math.sin(ph))
        p.place((q.x, q.y, 0.035 * abs(math.sin(ph))), yaw, f)
        p.pose(f, knees=(0.3 + 0.3 * sa, 0.3 + 0.3 * sb), lean=0.15, shoulders=((0, 1.4), (0, -1.4)),
               elbows=(-0.15, -0.15))
        key(p.hip["L"], f, rotation_euler=(-0.1 * sa, 0.1 + 0.16 * sb, 0))
        key(p.hip["R"], f, rotation_euler=(-0.1 * sb, -0.1 - 0.16 * sa, 0))


def s_ramos(sc, dur):
    """Ramos, harto, va a por los dos a la vez: de cara, brazos abiertos, de un lado a otro (por detrás de la
    línea de pase) y se la pasan dos veces delante de él. Bellingham sigue sentado al fondo."""
    estadio_lleno()
    ps = reparto()
    ra, mo, pe, be = (ps[k] for k in ("ramos", "modric", "pedri", "bellingham"))
    ym = yaw_hacia(MO, PE + Vector((0, -0.6, 0)))
    yp = yaw_hacia(PE, MO + Vector((0, -0.6, 0)))
    mo.place(tuple(MO), ym, 1)
    pe.place(tuple(PE), yp, 1)
    sentado(be, 1, Vector((-0.75, 3.6, 0)), 0.2)
    sentado(be, F(dur), Vector((-0.75, 3.6, 0)), 0.2)
    be.expresion(1, "triste")
    # pases al primer toque: Pedri → Modric → Pedri, con la pierna del lado de cámara; el balón se para
    # justo donde el siguiente lo golpea
    fk1, fk2 = F(0.3), F(1.2)
    pase_pie(pe, fk1, "L")
    pase_pie(mo, fk2, "R")
    s1 = toque(pe, fk1, "L", MO - PE)
    s2 = toque(mo, fk2, "R", PE - MO)
    e2 = PE + frente(yp) * 0.55 + Vector((0, 0, RB))
    rd = Rueda(balon(tuple(s1)), s1)
    rd.a(fk1 - 1, s1)
    fa = rd.rodar(fk1, recta(s1, s2, comba=0.12), (fk2 - fk1 - 3) / FPS, 0.3)
    rd.a(fk2 - 1, s2)
    fb = rd.rodar(fk2, recta(s2, e2, comba=0.12), 0.7, 0.35)
    print("PASES", fa, fb, flush=True)
    mira(mo, fa - 10, MO, ym, s1, pitch=0.3)
    mira(pe, fb - 8, PE, yp, e2, pitch=0.3)
    mo.expresion(F(0.6), "picaro")
    pe.expresion(F(1.5), "picaro")
    # Ramos: se enfada y va a por los dos a la vez, de cara y con los brazos abiertos
    r0 = Vector((0.0, 2.45, 0))
    ra.place(tuple(r0), 0, 1)
    ra.pose(1, knees=(0.3, 0.3), shoulders=((0, 0.4), (0, -0.4)), elbows=(-0.5, -0.5), lean=0.15)
    ra.expresion(1, "enfadado")
    ra.expresion(F(0.4), "grito")
    pts = [r0, Vector((0.75, 2.4, 0)), Vector((-0.75, 2.4, 0)), Vector((-0.15, 2.45, 0))]
    fs = [F(0.55), F(1.15), F(1.9), F(2.3)]
    for (a0, a1), g0, g1 in zip(zip(pts, pts[1:]), fs, fs[1:]):
        lateral(ra, g0, g1, a0, a1, yaw=0.25 * (1 if a1.x > a0.x else -1))
    ra.pose(F(0.45), knees=(0.3, 0.3), shoulders=((0, 1.4), (0, -1.4)), elbows=(-0.15, -0.15), lean=0.15)
    for i, p in enumerate(ps.values()):
        vida(p, dur, 940 + i)
    camera(sc, "c1", 0, dur, (0.05, -1.6, 1.45), (0.05, -1.45, 1.45), (0.05, 2.1, 1.1), lens=20)


def s_cierre(sc, dur):
    """Plano bajo: el balón pasa entre las piernas de Ramos y luego de Bellingham hasta Pedri. Después,
    Modric y Pedri a cámara: «¿para ti quién gana?»."""
    estadio_lleno()
    ps = reparto()
    ra, be, mo, pe = (ps[k] for k in ("ramos", "bellingham", "modric", "pedri"))
    u = Vector((0.3, 1.0, 0)).normalized()
    s0 = Vector((-0.35, 0.0, 0))
    yd = yaw_hacia(Vector((0, 0, 0)), -u)                  # los defensas miran al balón que llega
    rpos, bpos, ppos = s0 + u * 1.6, s0 + u * 2.7, s0 + u * 3.95
    tc = 1.75
    fcorte = F(tc)
    for p, q in ((ra, rpos), (be, bpos)):
        p.place(tuple(q), yd, 1)
        p.place(tuple(q), yd, fcorte - 1)
        piernas_abiertas(p, 1)
        piernas_abiertas(p, fcorte - 1)
        p.expresion(1, "enfadado")
    pe.place(tuple(ppos), yd, 1)
    pe.place(tuple(ppos), yd, fcorte - 1)
    lejos(mo, 1, fcorte - 1)
    # el balón entra por abajo, pasa por el centro de los dos huecos y se para delante de Pedri
    t, frena, f0, largo = 1.3, 0.3, F(0.1), 3.42
    rd = Rueda(balon(tuple(s0 + Vector((0, 0, RB)))), s0)
    rd.a(f0 - 1, s0)
    fin = rd.rodar(f0, lambda s: s0 + u * (largo * s), t, frena)
    fr, fb = cuando(1.6 / largo, f0, t, frena), cuando(2.7 / largo, f0, t, frena)
    print("CAÑOS", fr, fb, "llega", fin, flush=True)
    for p, f in ((ra, fr), (be, fb)):
        p.cabeza(f - 3, 0, 0.1, 0)
        p.cabeza(f + 2, 0, 0.6, 0)                           # mira abajo, entre sus piernas
        p.expresion(f + 1, "sorpresa")
        p.cabeza(f + 12, 0.9, 0.3, 0)                        # y se gira a buscarlo
    pe.expresion(fin - 4, "feliz")
    pe.pose(fin + 2, shoulders=((-0.2, 1.9), (-0.2, -1.9)), elbows=(-0.3, -0.3))
    pe.pose(fcorte - 1, shoulders=((-0.2, 2.1), (-0.2, -2.1)), elbows=(-0.3, -0.3))
    camera(sc, "c1", 0, tc, (0.8, -0.6, 0.45), (0.8, -0.45, 0.47), (0.25, 2.06, 0.95), lens=18)
    # plano 2: Modric y Pedri a cámara; los defensas detrás, a los lados, en jarras
    xm, xp = Vector((0.42, 1.0, 0)), Vector((-0.42, 1.0, 0))
    mo.place(tuple(xm), 0, fcorte)
    pe.place(tuple(xp), 0, fcorte)
    ra.place((0.98, 2.5, 0), -0.2, fcorte)
    be.place((-0.98, 2.5, 0), 0.2, fcorte)
    for p in (ra, be):
        jarras(p, fcorte)
        p.expresion(fcorte, "enfadado")
        p.cabeza(fcorte, 0, 0, 0)
    ra.cabeza(F(2.6), 0.6, 0.05, 0)                          # se miran entre ellos, mosqueados
    be.cabeza(F(2.7), -0.6, 0.05, 0)
    for p in (mo, pe):
        p.reposo(fcorte)
        p.expresion(fcorte, "feliz")
        p.cabeza(fcorte, 0, -0.05, 0)
    fq = F(1.85)
    mo.pose(fq, shoulders=((0.05, 0.12), (-1.45, -0.2)), elbows=(-0.2, -0.1))   # señalan a cámara
    pe.pose(fq, shoulders=((-1.45, 0.2), (0.05, -0.12)), elbows=(-0.1, -0.2))
    mo.pose(F(2.55), shoulders=((0.05, 0.12), (-1.4, -0.2)), elbows=(-0.2, -0.1))
    pe.pose(F(2.55), shoulders=((-1.4, 0.2), (0.05, -0.12)), elbows=(-0.1, -0.2))
    mo.reposo(F(2.85))
    pe.reposo(F(2.85))
    fm, fp = F(3.25), F(3.8)
    mo.pose(fm, shoulders=((0.05, 0.12), (-2.6, -0.35)), elbows=(-0.2, -0.1))    # «Modric»: brazo arriba
    mo.expresion(fm, "grito")
    mo.reposo(fp)
    mo.expresion(fp + 2, "picaro")
    pe.pose(fp, shoulders=((-2.6, 0.35), (0.05, -0.12)), elbows=(-0.1, -0.2))    # «Pedri»
    pe.expresion(fp, "grito")
    pe.pose(F(dur), shoulders=((-2.6, 0.35), (0.05, -0.12)), elbows=(-0.1, -0.2))
    c2 = Vector((0.0, -1.3, 1.6))
    # 0,21: con 0,24 el «?» tocaba el borde derecho al acercarse la cámara
    rotulo_a("txt_q", "¿QUIÉN GANA?", (0.0, 1.0, 2.75), F(1.85), c2, 0.21, AMARILLO)
    camera(sc, "c2", tc, dur, tuple(c2), (0.0, -1.15, 1.6), (0.0, 1.4, 1.45), lens=25)
    for i, p in enumerate(ps.values()):
        vida(p, dur, 950 + i)


ESCENAS = {"gancho": s_gancho, "dato": s_dato, "modric": s_modric, "pedri": s_pedri, "ramos": s_ramos,
           "cierre": s_cierre}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    finalizar(sc, FPS, F(dur), rw, rh, 12)
    d = f"{out}/x_3d_{name}"
    if only:
        for fr in only:
            sc.frame_set(fr)
            sc.render.filepath = f"{d}/s_{fr:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = d + "/f_"
        sc.render.use_overwrite = False         # reanudable: salta los fotogramas ya hechos
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
