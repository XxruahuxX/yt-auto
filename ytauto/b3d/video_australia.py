"""«Australia 31 - 0 Samoa Americana»: la mayor goleada de la historia en un partido internacional oficial.

Escenas: el gol 31 (empieza «en caliente», con el marcador y la red llena de balones), la vuelta atrás a abril de
2001, por qué Samoa Americana jugó con chavales (pasaportes), el 16-0 al descanso y los 13 de Thompson, el 22-0 a
Tonga dos días antes, el giro (Australia no fue al Mundial: Uruguay) y el cierre en bucle (vuelve al primer plano).

Formato: jugadores genéricos con los colores de cada selección (no son réplicas), marcador del estadio que cuenta el
dato, balones de verdad apilados y efectos de edición de ytauto/b3d/efectos.py (docs/analisis_ref_EjNhfF9tbKc.md).
Estilo «vinilo» del canal.

Uso: python -m ytauto.b3d.video_australia SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_australia --post SALIDA_DIR ESCENA      (rótulos + efectos a 1080x1920)
Guion y voz: guiones/101_australia_31_0.yaml (tiempos de las palabras medidos con Whisper)."""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import video_bernabeu as vb
from . import video_iberia as vi
from . import video_maldicion as vm
from . import video_temblor as vt
from .core import key
from .escenario import balon
from .personaje import Personaje
from .pulido import finalizar
from .video_iberia import de_pie, fiesta, numero, oro_m, placa, temblar
from .video_maldicion import aparecer, confeti_desde, copa_mundo, temblor
from .video_penalti import FPS, F, chute, vida
from .video_piscina import brazos_arriba
from .video_temblor import camara, estirada, guardia, jarras, manos_cabeza, marcador, mirar_a, red_sacude

OUT = "/tmp"

# ------------------------------------------------------------------ datos (comprobados el 5-dic-2026)
# FIFA (inside.fifa.com, 10-4-2021) y Wikipedia: 11-4-2001, Coffs Harbour, clasificación OFC para el Mundial 2002.
# Australia 31-0 Samoa Americana (16-0 al descanso). Archie Thompson 13 goles (récord de un partido internacional),
# David Zdrilic 8. Samoa Americana: por los pasaportes solo 1 de sus 20 jugadores pudo jugar (el portero Nicky
# Salapu); el resto, juveniles (alguno de 15 años, media de 18). 9-4-2001: Australia 22-0 Tonga (récord que duró dos
# días). Repesca con Uruguay: 1-0 en Melbourne y 3-0 en Montevideo: Australia no fue al Mundial 2002.
ORO, VERDE_AU = (252, 200, 20), (0, 122, 64)
AZUL_AS, ROJO_AS, BLANCO = (32, 64, 156), (204, 22, 44), (248, 248, 250)
CELESTE, NEGRO = (108, 174, 232), (24, 24, 30)
ROJO_TO = (200, 16, 46)
vb.KITS.setdefault("aus", dict(kit=ORO, pantalon=VERDE_AU, medias=ORO, ribete=VERDE_AU))
vb.KITS.setdefault("asa", dict(kit=AZUL_AS, pantalon=BLANCO, medias=AZUL_AS, ribete=ROJO_AS))
vb.KITS.setdefault("uru", dict(kit=CELESTE, pantalon=NEGRO, medias=NEGRO, ribete=BLANCO))
vb.KITS.setdefault("ton", dict(kit=ROJO_TO, pantalon=BLANCO, medias=ROJO_TO, ribete=BLANCO))
COLS = [ORO, VERDE_AU, ORO, AZUL_AS, VERDE_AU, ORO, BLANCO, ROJO_AS]
ASIENTOS = ((0, 110, 60), (250, 196, 20), (236, 236, 240))

PORTERO_LOC = Vector((0.0, -10.55, 0.0))
DELANTERO_LOC = Vector((0.95, -7.6, 0.0))
BALON0 = Vector((1.02, -7.22, 0.11))
BALON_RED = Vector((1.55, -11.95, 1.25))
CAM0 = ((-0.2, -4.4, 1.7), (0.2, -11.0, 1.75))          # primer plano del gancho (= último del cierre)
MARC_LOC = Vector((0.0, -13.9, 0.0))


# ------------------------------------------------------------------ piezas
def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(COLS, ASIENTOS, brazos=brazos, botes=list(botes))


def marcador_aus(estados, loc=MARC_LOC, w=4.6, h=2.5, alto=2.75):
    """Pantalla del estadio detrás de la portería: estados [(t, arriba, abajo)]."""
    return marcador(loc, 0.0, estados, w=w, h=h, alto=alto)


def monton(n, semilla=4, x=(-2.4, 2.4), y=(-11.4, -12.5), capa=10):
    """n balones amontonados dentro de la portería (copias enlazadas de uno solo)."""
    rng = random.Random(semilla)
    b0 = balon((0, 0, -30))
    out = []
    for k in range(n):
        b = b0.copy()
        bpy.context.scene.collection.objects.link(b)
        nivel = k // capa
        b.location = (rng.uniform(*x) * (1 - 0.25 * nivel), rng.uniform(*y), 0.11 + 0.19 * nivel + rng.uniform(0, 0.04))
        b.rotation_euler = (rng.uniform(0, 6.3), rng.uniform(0, 6.3), 0)
        out.append(b)
    return b0, out


def portero_asa(n="portero"):
    return Personaje(n, kit=(44, 46, 56), num="1", pelo="rizos", pelo_col=(24, 18, 14), piel=(176, 120, 86),
                     ojos=(50, 34, 22), pantalon=(30, 30, 36), medias=(44, 46, 56), guantes=True,
                     ribete=(190, 240, 60)).build()


def australiano(n, num="9", pelo="rapado", pelo_col=(60, 40, 24), piel=(236, 196, 164), ojos=(70, 110, 150)):
    return vb.jugador(n, "aus", num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=ojos)


def samoano(n, num="5", pelo="pinchos", pelo_col=(22, 16, 12), piel=(172, 118, 84), ojos=(46, 30, 20)):
    return vb.jugador(n, "asa", num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=ojos)


def desaparecer(o, f, s=1.0):
    """Se infla un poco y se encoge hasta desaparecer (pop)."""
    key(o, f - 1, scale=(s,) * 3)
    key(o, f + 2, scale=(1.15 * s,) * 3)
    key(o, f + 6, scale=(0.001,) * 3)


def sentado(p, f, loc, yaw, triste=True):
    """Sentado en el césped con las piernas delante."""
    p.place((loc[0], loc[1], -0.48), yaw, f)
    p.pose(f, shoulders=((0.15, 0.3), (0.15, -0.3)), elbows=(-0.6, -0.6), hips=(-1.5, -1.45), knees=(0.2, 0.3),
           lean=-0.12)
    if triste:
        p.expresion(f, "triste")
        p.cabeza(f, 0.0, -0.25, 0.0)


def senala_camara(p, f):
    """Brazo derecho recto hacia la cámara: «¡tú!»."""
    p.pose(f, shoulders=((0.05, 0.12), (-1.85, -0.1)), elbows=(-0.2, -0.05))


def _rot_hold(o, f0, f1):
    for f in (f0, f1):
        key(o, f, rotation_euler=tuple(o.rotation_euler))


# ------------------------------------------------------------------ el plano del gol (gancho y cierre)
class Porteria:
    """La portería con la red llena (30 balones), el portero de Samoa Americana, el delantero australiano, el balón
    del 31 y el marcador. `inicial(f)` deja todo como en el primer fotograma del gancho (para el bucle)."""

    def __init__(self, estados, dur):
        self.b0, self.balones = monton(30)
        self.balon = balon(tuple(BALON0))
        self.gk = portero_asa()
        self.dl = australiano("delantero")
        self.y_dl = mirar_a(DELANTERO_LOC, (0.3, -11.0))
        self.marc = marcador_aus(estados)
        self.dur = dur

    def inicial(self, f):
        gk, dl = self.gk, self.dl
        gk.place(tuple(PORTERO_LOC), math.pi, f)
        guardia(gk, f)
        gk.expresion(f, "sorpresa", 0.5)
        gk.cabeza(f, 0.0, 0.0, 0.0)
        gk.mirar(f, 0.15, -0.05)
        dl.place(tuple(DELANTERO_LOC), self.y_dl, f)
        dl.pose(f, hips=(-0.2, 1.0), knees=(0.2, 1.5), shoulders=((-0.2, 1.0), (0.3, -1.1)), elbows=(-0.4, -0.4),
                lean=0.05)
        dl.expresion(f, "enfadado")
        key(self.balon, f, location=BALON0, rotation_euler=(0, 0, 0))


def s_gancho(sc, dur):
    """En «31» (0,59) entra el balón: la red se sacude y el marcador pasa de 30-0 a 31-0. El portero se tira tarde
    (0,42), queda tumbado y se sienta (2,3) con las manos en la cabeza (3,1). El delantero lo celebra de cara."""
    pt = Porteria([(0, "AUS  -  ASA", "30 - 0"), (0.62, "AUS  -  ASA", "31 - 0")], dur)
    gk, dl, b = pt.gk, pt.dl, pt.balon
    pt.inicial(1)
    chute(dl, F(0.12), tuple(DELANTERO_LOC), pt.y_dl)
    f_tiro = F(0.12) + 3
    key(b, f_tiro, location=BALON0, rotation_euler=(0, 0, 0))
    key(b, F(0.59), location=BALON_RED, rotation_euler=(-9, 3, 0))
    key(b, F(0.59) + 4, location=BALON_RED + Vector((0.1, -0.55, -0.35)), rotation_euler=(-10, 3.5, 0))
    key(b, F(0.59) + 12, location=Vector((1.7, -12.4, 0.5)), rotation_euler=(-11, 4, 0))
    red_sacude(F(0.59), 0.32)
    estirada(gk, F(0.42), PORTERO_LOC, -1)
    gk.expresion(F(0.45), "dolor")
    gk.expresion(F(1.2), "triste")
    base_gk = PORTERO_LOC + Vector((-0.45, 0, 0))
    key(gk.root, F(2.05), location=base_gk + Vector((0, 0, 0.12)), rotation_euler=(0, 1.5, math.pi))
    sentado(gk, F(2.35), base_gk + Vector((0, 0.25, 0)), math.pi - 0.2)
    manos_cabeza(gk, F(3.1))
    gk.pose(F(3.1), shoulders=((-2.3, 0.85), (-2.3, -0.85)), elbows=(-2.3, -2.3), hips=(-1.5, -1.45),
            knees=(0.2, 0.3), lean=-0.12)
    vida(gk, dur, 101, skip=[(0, 2.6)])
    # el delantero: tira, se gira a cámara y lo celebra
    dl.expresion(F(0.6), "grito")
    l_dl = DELANTERO_LOC + Vector((0.25, -0.8, 0))
    y_cam = mirar_a(l_dl, CAM0[0])
    dl.place(tuple(DELANTERO_LOC), pt.y_dl, F(0.75))
    dl.place(tuple(l_dl), y_cam, F(1.1))
    fiesta(dl, F(1.1), F(dur) + 4, l_dl, y_cam, 0.15)
    vida(dl, dur, 102, skip=[(0, 1.5)])
    estadio(brazos=0.5, botes=[(0.62, 99, 0.2)])
    cm = camara(sc, "c1", [(1, *CAM0), (F(0.59), (-0.15, -4.6, 1.68), (0.25, -11.0, 1.7)),
                           (F(2.2), (0.3, -4.9, 1.6), (0.3, -10.2, 1.2)),
                           (F(dur), (0.3, -5.1, 1.58), (0.25, -10.3, 1.15))], lens=26)
    temblor(cm, F(0.6), 9, 0.07, 3)


def s_cierre(sc, dur):
    """«Manda esto a tu amigo» (0,15): el delantero señala a cámara; el portero, sentado en el césped, se encoge de
    hombros en «malo» (1,89). En «recuérdale» (2,35) corte al primer plano del gancho, con todo como en su primer
    fotograma (red llena, 30-0), así el final enlaza con «31 a 0»."""
    corte = F(2.35)
    pt = Porteria([(0, "AUS  -  ASA", "31 - 0"), (2.35, "AUS  -  ASA", "30 - 0")], dur)
    gk, dl, b = pt.gk, pt.dl, pt.balon
    key(b, 1, location=Vector((1.7, -12.4, 0.5)))
    key(b, corte - 1, location=Vector((1.7, -12.4, 0.5)))
    l_gk = PORTERO_LOC + Vector((-0.2, 0.6, 0))
    sentado(gk, 1, l_gk, math.pi - 0.15)
    gk.expresion(F(1.75), "picaro")
    gk.pose(F(1.89), shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4), hips=(-1.5, -1.45), knees=(0.2, 0.3),
            lean=-0.12)
    gk.expresion(F(1.95), "triste")
    sentado(gk, corte - 1, l_gk, math.pi - 0.15, triste=False)
    l_dl = Vector((0.55, -7.2, 0))
    y_dl = mirar_a(l_dl, (0.2, -4.0))
    de_pie(dl, l_dl, y_dl)
    dl.expresion(1, "picaro")
    jarras(dl, 1)
    senala_camara(dl, F(0.25))
    senala_camara(dl, F(1.3))
    dl.expresion(F(1.0), "feliz")
    jarras(dl, F(1.7))
    dl.place(tuple(l_dl), y_dl, corte - 1)
    jarras(dl, corte - 1)
    pt.inicial(corte)                                   # = primer fotograma del gancho
    vida(gk, 2.2, 111)
    vida(dl, 2.2, 112)
    estadio(brazos=0.45, botes=[])
    camara(sc, "c1", [(1, (0.2, -4.3, 1.55), (0.1, -8.6, 1.2)), (corte - 1, (0.3, -4.6, 1.5), (0.1, -8.6, 1.15)),
                      (corte, (-0.15, -4.25, 1.72), (0.2, -11.0, 1.75)), (F(dur) + 1, *CAM0)], lens=26)
    vt.corte(sc, 2.35)


# ------------------------------------------------------------------ las escenas del medio
def _fila_aus(xs, y, cam_x=0.0):
    ps = []
    for k, x in enumerate(xs):
        p = australiano(f"au{k}", num=("9", "7", "4")[k % 3], pelo=("rapado", "raya", "pinchos")[k % 3],
                        pelo_col=((60, 40, 24), (190, 140, 70), (40, 28, 18))[k % 3],
                        piel=((236, 196, 164), (244, 206, 176), (214, 166, 126))[k % 3])
        ps.append((p, Vector((x, y, 0))))
    return ps


def s_rebobina(sc, dur):
    """«Abril de 2001» (en gris, rebobinando): las dos selecciones frente a frente; en «Australia» (1,49) los
    australianos sacan pecho, en «Samoa Americana» (2,33) los samoanos (más bajitos) se miran; en «Mundial» (3,97)
    aparece la copa entre los dos equipos."""
    au = _fila_aus((-1.3, -0.62), -6.7)
    asa = [(samoano(f"as{k}", num=str(5 + k), pelo=("pinchos", "rizos")[k % 2]), Vector((x, -6.7, 0)))
           for k, x in enumerate((0.62, 1.3))]
    for p, l in au + asa:
        hacia = (l.x * 0.35, -2.0)
        y = mirar_a(l, hacia)
        de_pie(p, l, y)
    for k, (p, l) in enumerate(au):
        p.expresion(1, "picaro")
        jarras(p, F(1.45) + k * 2)
        p.expresion(F(1.5), "feliz")
        vida(p, dur, 120 + k)
    for k, (p, l) in enumerate(asa):
        p.root.scale = (0.8,) * 3
        key(p.root, 1, scale=(0.8,) * 3)
        p.expresion(1, "neutral")
        p.expresion(F(2.35), "sorpresa")
        p.cabeza(F(2.4), 0.3 if k else -0.3, 0.1, 0.0)
        vida(p, dur, 130 + k)
    copa = copa_mundo("copa", (0.0, -7.1, 0.9), 1.6)
    aparecer(copa, F(3.97), 1.6)
    for f in range(1, F(dur) + 2, 3):
        key(copa, f, rotation_euler=(0, 0, f / 10))
    confeti_desde((0, -7.0, 0), 2.5, 4.0, 90, F(3.97), F(dur) + 20, 21)
    estadio(brazos=0.4, botes=[(3.97, 99, 0.15)])
    camara(sc, "c1", [(1, (0.0, 0.2, 2.8), (0.0, -7.0, 1.1)), (F(1.3), (0.0, -1.4, 1.95), (0.0, -7.0, 1.15)),
                      (F(dur), (0.0, -1.75, 1.9), (0.0, -7.0, 1.2))], lens=26)


# «porque» se volvió a narrar («El resto, chavales: tres tenían solo 15 años.», 8,17 s en vez de 6,52 s):
# los tiempos de la escena se escriben en la escala antigua y rp() los lleva a las palabras de la frase nueva.
_RP = [(0.0, 0.0), (1.0, 1.0), (3.63, 4.35), (5.07, 5.63), (5.65, 6.99), (6.52, 8.37)]


def rp(t):
    for (a0, b0), (a1, b1) in zip(_RP, _RP[1:]):
        if t <= a1:
            return b0 + (t - a0) * (b1 - b0) / (a1 - a0)
    return t - _RP[-1][0] + _RP[-1][1]


def s_porque(sc, dur):
    """«¿Por qué tanto?» (congelado). Cinco samoanos en fila con el portero en medio; a cada uno le sale un pasaporte
    (1,0-1,5) y desaparecen uno a uno (2,0-2,9). Queda el portero (3,63). En «chavales» (5,07) salen tres más bajitos y
    en «15» (5,65) un 15 dorado encima de uno."""
    Fp = lambda t: F(rp(t))  # noqa: E731  (tiempos del montaje original, reajustados a la frase nueva)
    xs = (-1.3, -0.65, 0.0, 0.65, 1.3)
    gk = portero_asa()
    fila = []
    for k, x in enumerate(xs):
        l = Vector((x, -6.6, 0))
        if x == 0.0:
            p = gk
        else:
            p = samoano(f"as{k}", num=str(3 + k), pelo=("pinchos", "rizos", "raya", "rapado")[k % 4],
                        pelo_col=((22, 16, 12), (30, 20, 14), (50, 34, 22), (20, 14, 10))[k % 4])
        de_pie(p, l, mirar_a(l, (x * 0.3, -2.0)))
        p.expresion(1, "sorpresa")
        fila.append((p, l))
    fuera = [(p, l) for p, l in fila if p is not gk]
    for k, (p, l) in enumerate(fuera):
        pas = placa(f"pasaporte{k}", "PASAPORTE", 0.5, 0.34, (l.x, l.y + 0.45, 2.55), fondo=(22, 36, 96),
                    tinta=(255, 214, 80))
        aparecer(pas, Fp(1.0) + 3 * k)
        f_out = Fp(2.0 + 0.3 * k)
        p.expresion(f_out - 4, "triste")
        desaparecer(p.root, f_out, p.root.scale[0])
        desaparecer(pas, f_out)
        vida(p, rp(2.5), 140 + k)
    gk.expresion(Fp(1.9), "neutral")
    gk.cabeza(Fp(2.0), 0.4, 0.0, 0.0)
    gk.cabeza(Fp(2.9), -0.4, 0.0, 0.0)
    gk.cabeza(Fp(3.5), 0.0, 0.05, 0.0)
    vi.yo(gk, Fp(3.63))
    gk.expresion(Fp(3.63), "sorpresa")
    gk.reposo(Fp(4.5))
    vida(gk, dur, 150, skip=[(0, 1.0)])
    chicos = []
    for k, x in enumerate((-0.85, 0.75, 1.4)):
        p = samoano(f"chico{k}", num=str(12 + k), pelo=("rizos", "pinchos", "raya")[k],
                    piel=((180, 124, 90), (168, 112, 80), (186, 130, 96))[k])
        l = Vector((x, -6.4, 0))
        de_pie(p, l, mirar_a(l, (x * 0.3, -2.0)))
        aparecer(p.root, Fp(5.07) + 2 * k, 0.72)
        p.expresion(1, "sorpresa")
        temblar(p, Fp(5.2), F(dur) + 2, l, mirar_a(l, (x * 0.3, -2.0)), 0.015, 160 + k)
        vida(p, dur, 170 + k, skip=[(0, rp(5.0))])
        chicos.append((p, l))
    # antes de su entrada, fuera de cámara (aparecer ya los deja a escala 0)
    q = numero("n15", "15", (0.75, -6.2, 1.95), 0.5, oro_m())
    aparecer(q, Fp(5.65))
    estadio(brazos=0.3)
    camara(sc, "c1", [(1, (0.0, -1.5, 2.1), (0.0, -6.6, 1.4)), (Fp(3.4), (0.0, -1.8, 2.05), (0.0, -6.6, 1.4)),
                      (Fp(4.2), (0.0, -3.0, 1.75), (0.0, -6.6, 1.15)), (F(dur), (0.1, -2.6, 1.8), (0.1, -6.5, 1.2))],
           lens=26)


def s_thompson(sc, dur):
    """El marcador cuenta de 0 a 16 (0,25-1,15) y pone DESCANSO; la cámara baja al delantero (Thompson, genérico)
    que se gira en «Thompson» (2,31); en «13» (3,21) le crece al lado una torre de 13 balones; en «récord» (4,65)
    lo celebra con confeti."""
    estados = [(0, "AUS  -  ASA", "0 - 0")]
    for k in range(1, 17):
        estados.append((0.25 + 0.9 * (k - 1) / 15, "AUS  -  ASA", f"{k} - 0"))
    estados.append((1.2, "DESCANSO", "16 - 0"))
    marcador_aus(estados, loc=Vector((0.0, -12.6, 0)), w=5.0, h=2.7, alto=2.2)
    th = australiano("thompson", num="9")
    l = Vector((-0.35, -7.4, 0))
    y_marc = mirar_a(l, (0.0, -12.6))
    y_cam = mirar_a(l, (0.0, -3.0))
    th.place(tuple(l), y_marc, 1)
    jarras(th, 1)
    th.expresion(1, "picaro")
    th.place(tuple(l), y_marc, F(2.0))
    th.place(tuple(l), y_cam, F(2.4))
    th.expresion(F(2.31), "feliz")
    jarras(th, F(2.4))
    vi.yo(th, F(3.0))
    th.expresion(F(3.21), "picaro")
    th.expresion(F(4.65), "grito")
    fiesta(th, F(4.65), F(dur) + 4, l, y_cam, 0.15)
    vida(th, dur, 180, skip=[(4.4, 5.0)])
    b0 = balon((0, 0, -30))
    for k in range(13):
        b = b0.copy()
        bpy.context.scene.collection.objects.link(b)
        b.location = (0.6 + 0.012 * math.sin(k * 2.1), -7.35, 0.11 + 0.215 * k)
        b.rotation_euler = (k * 0.7, k * 1.3, 0)
        aparecer(b, F(3.21 + 0.055 * k))
    confeti_desde((0, -7.4, 0), 2.6, 4.0, 120, F(4.65), F(dur) + 20, 31)
    estadio(brazos=0.45, botes=[(1.2, 1.8, 0.12), (4.65, 99, 0.18)])
    camara(sc, "c1", [(1, (0.0, -3.4, 2.2), (0.0, -11.0, 2.9)), (F(1.4), (0.0, -3.6, 2.1), (0.0, -11.0, 2.8)),
                      (F(2.3), (0.05, -4.0, 1.75), (0.0, -7.4, 1.45)), (F(dur), (0.1, -4.2, 1.7), (0.05, -7.4, 1.45))],
           lens=26)


def s_tonga(sc, dur):
    """«Dos días antes» (en gris): el marcador AUS-TON pasa a 22-0 en «22» (2,61); el portero de Tonga se lleva las
    manos a la cabeza y un australiano lo celebra. En «dos días» (4,13) el marcador salta a 31-0 (el récord roto)."""
    marcador_aus([(0, "9 ABRIL 2001", "AUS 0 - 0 TON"), (2.61, "9 ABRIL 2001", "AUS 22 - 0 TON"),
                  (4.13, "11 ABRIL 2001", "AUS 31 - 0 ASA")], loc=Vector((0.0, -12.6, 0)), w=5.0, h=2.7, alto=2.75)
    gk = Personaje("portero_to", kit=(250, 150, 30), num="1", pelo="raya", pelo_col=(26, 18, 12), piel=(178, 124, 90),
                   ojos=(50, 34, 22), pantalon=(30, 30, 36), medias=(250, 150, 30), guantes=True,
                   ribete=BLANCO).build()
    to = vb.jugador("tongano", "ton", "6", pelo="pinchos", pelo_col=(20, 14, 10), piel=(170, 116, 84),
                    ojos=(46, 30, 20))
    au = australiano("au_t", num="7", pelo="raya", pelo_col=(190, 140, 70), piel=(244, 206, 176))
    sitios = {gk: Vector((0.75, -8.0, 0)), to: Vector((1.5, -7.6, 0)), au: Vector((-0.9, -7.4, 0))}
    for p, l in sitios.items():
        de_pie(p, l, mirar_a(l, (l.x * 0.3, -3.0)))
        p.expresion(1, "neutral")
    gk.expresion(F(2.65), "sorpresa")
    manos_cabeza(gk, F(2.7))
    to.expresion(F(2.65), "triste")
    au.expresion(F(2.6), "grito")
    fiesta(au, F(2.62), F(dur) + 4, sitios[au], mirar_a(sitios[au], (0, -3.0)), 0.14)
    gk.expresion(F(4.15), "sorpresa")
    to.expresion(F(4.15), "sorpresa")
    for k, p in enumerate((gk, to, au)):
        vida(p, dur, 190 + k)
    estadio(brazos=0.4, botes=[(2.62, 99, 0.15)])
    cm = camara(sc, "c1", [(1, (0.1, -1.6, 2.3), (0.15, -10.0, 2.55)), (F(2.5), (0.1, -2.0, 2.25), (0.15, -10.0, 2.5)),
                           (F(dur), (0.1, -2.3, 2.2), (0.15, -10.0, 2.5))], lens=26)
    temblor(cm, F(2.62), 8, 0.05, 5)
    temblor(cm, F(4.14), 10, 0.08, 6)


def s_giro(sc, dur):
    """«Lo raro»: el australiano con un 31 dorado encima y la copa al lado (1,45). En «ni fue al Mundial» (2,91) la
    copa se hunde y él se pone triste. En «Uruguay» (4,85) llega un uruguayo, el australiano cae sentado y el 31 se
    cae."""
    au = australiano("au_g", num="9")
    l = Vector((-0.45, -6.9, 0))
    y = mirar_a(l, (0.0, -3.0))
    de_pie(au, l, y)
    au.expresion(1, "picaro")
    jarras(au, F(1.4))
    au.expresion(F(1.5), "feliz")
    n31 = numero("n31", "31", (-0.45, -6.95, 2.3), 0.5, oro_m())
    aparecer(n31, F(1.45))
    copa = copa_mundo("copa", (0.7, -7.05, 0.0), 1.5)
    for f in range(1, F(dur) + 2, 3):
        key(copa, f, rotation_euler=(0, 0, f / 10))
    key(copa, F(2.91) - 1, location=(0.7, -7.05, 0.0), scale=(1.5,) * 3)
    key(copa, F(2.91) + 3, location=(0.7, -7.05, 0.25), scale=(1.6,) * 3)
    key(copa, F(3.55), location=(0.7, -7.05, -1.4), scale=(0.6,) * 3)
    au.expresion(F(2.95), "sorpresa")
    au.reposo(F(3.0))
    au.expresion(F(3.6), "triste")
    au.cabeza(F(3.6), 0.0, -0.25, 0.0)
    uy = vb.jugador("uruguayo", "uru", "10", pelo="rizos", pelo_col=(30, 22, 16), piel=(214, 170, 130),
                    ojos=(60, 40, 24))
    lu = Vector((0.85, -6.8, 0))
    yu = mirar_a(lu, (-0.2, -3.0))
    de_pie(uy, lu, yu)
    aparecer(uy.root, F(4.31), uy.root.scale[0])
    uy.expresion(1, "picaro")
    jarras(uy, F(4.4))
    uy.expresion(F(4.85), "grito")
    brazos_arriba(uy, F(4.95), 2.3)
    # el golpe: el australiano cae sentado y el 31 se cae dando vueltas
    au.expresion(F(4.85), "dolor")
    sentado(au, F(4.85) + 4, l + Vector((-0.15, 0.2, 0)), y)
    key(n31, F(4.85), location=(-0.45, -6.95, 2.3), rotation_euler=(math.pi / 2, 0, math.pi))
    key(n31, F(4.85) + 8, location=(-0.9, -6.6, 0.2), rotation_euler=(math.pi / 2 + 1.4, 0.6, math.pi))
    vida(au, dur, 200, skip=[(2.8, 3.2)])
    vida(uy, dur, 201)
    estadio(brazos=0.35, botes=[(4.85, 99, 0.15)])
    cm = camara(sc, "c1", [(1, (0.1, -2.6, 1.95), (0.1, -6.9, 1.35)), (F(2.9), (0.1, -2.8, 1.9), (0.1, -6.9, 1.3)),
                           (F(4.2), (0.0, -3.4, 1.75), (-0.1, -6.9, 1.2)), (F(dur), (0.15, -2.5, 1.95), (0.15, -6.9, 1.3))],
                    lens=26)
    temblor(cm, F(4.86), 10, 0.08, 7)


ESCENAS = {"gancho": s_gancho, "rebobina": s_rebobina, "porque": s_porque, "thompson": s_thompson,
           "tonga": s_tonga, "giro": s_giro, "cierre": s_cierre}

# rótulos grandes (rotulos.py): [(texto, color, entra, sale)]
ROTULOS = {
    "gancho": [("¡DE VERDAD!", "blanco", 3.13, None)],
    "rebobina": [("¡AL MUNDIAL!", "amarillo", 3.97, None)],
    "porque": [("PASAPORTES", "rojo", 1.85, 4.1), ("SOLO EL PORTERO", "blanco", 4.35, 5.55), ("TRES CON 15 AÑOS", "amarillo", 6.27, None)],
    "thompson": [("16-0 AL DESCANSO", "blanco", 1.15, 2.25), ("RÉCORD MUNDIAL", "amarillo", 4.65, None)],
    "tonga": [("22-0 A TONGA", "rojo", 2.61, 3.33), ("¡DURÓ 2 DÍAS!", "amarillo", 4.13, None)],
    "giro": [("SIN MUNDIAL", "rojo", 2.91, 4.25), ("URUGUAY", "blanco", 4.85, None)],
    "cierre": [("A TU AMIGO", "verde", 0.63, 2.2)],
}

# efectos de edición (efectos.py), en segundos de la escena. Posiciones en píxeles del vídeo final (1080x1920).
AUS_C = (ORO, VERDE_AU)
EFECTOS = {
    "gancho": [("golpe", dict(t0=0.59)), ("destello", dict(t0=0.59, dur=0.16)),
               ("onda", dict(t0=0.59, x=700, y=820)),
               ("letras", dict(t0=0.6, t1=2.95, texto="¡31 A 0!", color="amarillo", alto=0.72))],
    "rebobina": [("rebobinado", dict(t0=0.0, t1=1.32, texto="◀◀ ABRIL 2001")), ("resplandor", dict(t0=1.15, dur=0.5)),
                 ("cortinilla", dict(t0=0.0, colores=AUS_C)),
                 ("etiqueta", dict(t0=1.49, t1=4.39, texto="AUSTRALIA", x=760, y=560, fondo=VERDE_AU)),
                 ("etiqueta", dict(t0=2.33, t1=4.39, texto="SAMOA AMERICANA", x=320, y=760, fondo=AZUL_AS)),
                 ("placa", dict(t0=1.5, t1=3.9, titulo="COFFS HARBOUR · 11-4-2001", sub="Clasificación para el Mundial 2002")),
                 ("onda", dict(t0=3.97, x=540, y=700)), ("destello", dict(t0=3.97, dur=0.14, fuerza=0.6))],
    "porque": [("congelar", dict(t0=0.1, t1=0.97)),
               ("letras", dict(t0=0.15, t1=0.97, texto="¿POR QUÉ?", color="amarillo", alto=0.6)),
               ("etiqueta", dict(t0=4.35, t1=5.55, texto="EL PORTERO", x=540, y=560, fondo=(44, 46, 56))),
               ("golpe", dict(t0=6.99, zoom=0.07))],
    "thompson": [("cortinilla", dict(t0=0.0, colores=AUS_C)), ("golpe", dict(t0=1.15, zoom=0.06)),
                 ("etiqueta", dict(t0=2.31, t1=4.6, texto="THOMPSON", x=480, y=560, fondo=VERDE_AU)),
                 ("letras", dict(t0=3.21, t1=4.55, texto="¡13 GOLES!", color="amarillo", alto=0.72)),
                 ("destello", dict(t0=4.65, dur=0.16, fuerza=0.7)), ("onda", dict(t0=4.65, x=500, y=900))],
    "tonga": [("rebobinado", dict(t0=0.8, t1=2.55, texto="◀◀ 2 DÍAS ANTES")), ("golpe", dict(t0=2.61, zoom=0.07)),
              ("destello", dict(t0=2.61, dur=0.14, fuerza=0.6)),
              ("grietas", dict(t0=4.13, x=540, y=760, dur=0.8)), ("golpe", dict(t0=4.13, zoom=0.1, sacude=22))],
    "giro": [("resplandor", dict(t0=0.0, dur=0.45, color=(255, 120, 40))),
             ("letras", dict(t0=0.69, t1=1.4, texto="¿LO RARO?", color="blanco", alto=0.72)),
             ("vineta", dict(t0=2.91, t1=4.3)), ("acercar", dict(t0=2.91, t1=4.3, z1=1.14, cy=900)),
             ("golpe", dict(t0=4.85, zoom=0.1, sacude=20)), ("destello", dict(t0=4.85, dur=0.16)),
             ("grietas", dict(t0=4.85, x=430, y=880, dur=0.45)),
             ("cortinilla", dict(t0=0.0, colores=(CELESTE, BLANCO))),
             ("placa", dict(t0=4.9, t1=6.0, titulo="REPESCA: URUGUAY 3 - 1", sub="1-0 en Melbourne · 3-0 en Montevideo"))],
    "cierre": [("cortinilla", dict(t0=2.21, dur=0.14, entra=True, colores=AUS_C)),
               ("cortinilla", dict(t0=2.35, dur=0.22, colores=AUS_C))],
}
ALTO_ROTULO = 0.72


def post(out, nombre):
    """Rótulos (escala a 1080x1920) y después los efectos."""
    from .efectos import aplicar_dir
    from .rotulos import rotular_dir
    import shutil
    d = os.path.join(out, "x_3d_" + nombre)
    crudo = os.path.join(out, "crudo_" + nombre)       # copia del render: así post() se puede repetir
    if not os.path.isdir(crudo):
        shutil.copytree(d, crudo)
    else:
        shutil.rmtree(d)
        shutil.copytree(crudo, d)
    rotular_dir(d, ROTULOS.get(nombre, []), FPS, alto_grande=ALTO_ROTULO)
    aplicar_dir(d, EFECTOS.get(nombre, []), FPS)


def main():
    global OUT
    if sys.argv[1] == "--post":
        post(sys.argv[2], sys.argv[3])
        return
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = os.path.join(out, "tex_" + name)   # texturas por escena
    os.makedirs(OUT, exist_ok=True)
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
