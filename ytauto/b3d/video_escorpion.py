"""«Lo que hizo este portero es una locura»: el escorpión de René Higuita (Wembley, 6-sep-1995, Inglaterra 0-0
Colombia, amistoso).

Mismo formato que el 099/102 (video_rioplata.py): estadio, portero caricaturizado, rótulos grandes y pregunta final.

Escenas: gancho (el escorpión congelado, la cámara gira alrededor), wembley (marcador 0-0 y «1995»), centro (el
inglés manda el balón bombeado), salto (no usa las manos: salta hacia delante), escorpion (despeje con los talones),
fuera (bandera de fuera de juego: daba igual), goles (Higuita también marcaba: más de 40) y cierre (¿loco o genio?).

Caricatura de Higuita (parodia): melena rizada y bigote; jugadores genéricos; sin escudos ni logos.

Uso: python -m ytauto.b3d.video_escorpion SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_escorpion --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/104_escorpion_higuita.yaml (tiempos medidos con Whisper; +0,15 s)."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# ------------------------------------------------------------------ datos (comprobados el 8-dic-2026)
# 6-sep-1995, Wembley, amistoso Inglaterra 0-0 Colombia. Jamie Redknapp manda un balón bombeado; Higuita salta hacia
# delante y despeja con los talones por encima de la cabeza; la jugada ya estaba parada por fuera de juego (FIFA,
# Britannica, Wikipedia). Higuita marcó más de 40 goles en su carrera siendo portero.
AMARILLO_C, AZUL_C, ROJO_C = (252, 210, 22), (20, 50, 140), (200, 20, 40)
BLANCO, MARINO = (246, 246, 248), (24, 32, 70)
HINCHAS = [BLANCO, ROJO_C, MARINO, AMARILLO_C, BLANCO, ROJO_C]
ASIENTOS = ((170, 24, 40), (232, 232, 236), (170, 24, 40))
GY = -11.0
BASE = Vector((0.0, -10.4, 0)) if bpy is not None else None   # Higuita, delante de la línea de gol, mira a +y

if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .escenario import balon
    from .famosos import barba, melena, manga_larga
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _mat, fiesta, numero, oro_m, yo
    from .video_maldicion import aparecer, confeti_desde, oculto, temblor
    from .video_penalti import FPS, F, vida, chute, celebrar
    from .video_temblor import _caja, _cilindro, _vacio, _alto, camara, corte, guardia, jarras, manos_cabeza, \
        marcador, mirar_a

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


# ------------------------------------------------------------------ personajes
def higuita(n="higuita"):
    p = Personaje(n, kit=(40, 120, 220), num="1", pelo="rizos", pelo_col=(26, 18, 12), piel=(196, 146, 104),
                  ojos=(46, 30, 20), pantalon=(24, 30, 60), medias=(40, 120, 220), guantes=True,
                  ribete=AMARILLO_C).build()
    manga_larga(p)
    melena(p, (26, 18, 12), largo=0.3, flequillo=True)
    barba(p, (30, 20, 14), grosor=0.01, bigote=True, densa=False)
    return _alto(p, 1.75)


def ingles(n="ing", num="8", pelo="raya", pelo_col=(150, 100, 50), piel=(240, 200, 170)):
    p = Personaje(n, kit=BLANCO, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=(70, 100, 140),
                  pantalon=MARINO, medias=BLANCO, ribete=ROJO_C).build()
    return _alto(p, 1.80)


def colombiano(n="col", num="10", pelo="rizos", pelo_col=(30, 20, 14), piel=(200, 150, 110)):
    p = Personaje(n, kit=AMARILLO_C, num=num, pelo=pelo, pelo_col=pelo_col, piel=piel, ojos=(46, 30, 20),
                  pantalon=AZUL_C, medias=ROJO_C, ribete=AZUL_C).build()
    return _alto(p, 1.78)


def juez(n="juez"):
    p = Personaje(n, kit=(22, 22, 26), num="", pelo="raya", pelo_col=(60, 44, 30), piel=(236, 196, 164),
                  ojos=(60, 80, 100), pantalon=(22, 22, 26), medias=(22, 22, 26), ribete=(240, 240, 240)).build()
    bandera(p, "R")
    return _alto(p, 1.78)


def bandera(p, lado="R"):
    """Banderín de linier (rojo y amarillo a cuadros) en la mano, que sigue al antebrazo. Llamar justo después
    de build() (cuerpo en el origen, sin escalar)."""
    from .core import attach
    sx = 1 if lado == "R" else -1
    root = _vacio(p.n + "_bandera", (sx * 0.39, -0.02, 0.76))
    attach(root, p.el[lado])
    palo = _mat("palo_m", (235, 235, 235), 0.4, 0.2)
    _cilindro(p.n + "_palo", (0, 0, 0.08), (0, 0, -0.55), 0.012, palo, root)
    rojo, ama = _mat("band_r", (230, 40, 40), 0.5, 0.1), _mat("band_a", (250, 210, 30), 0.5, 0.1)
    for i in range(2):
        for j in range(2):
            _caja(f"{p.n}_tela{i}{j}", (0, -0.05 - 0.09 * i, -0.37 - 0.09 * j), (0.008, 0.09, 0.09),
                  rojo if (i + j) % 2 == 0 else ama, root)
    return root


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


# ------------------------------------------------------------------ el escorpión
YAW = math.pi                                 # mira a +y (hacia el campo)


def pose_salto(p, f, loc):
    """Sale hacia delante, el cuerpo casi horizontal boca abajo, brazos atrás."""
    key(p.root, f, location=Vector(loc), rotation_euler=(math.radians(55), 0, YAW))
    p.pose(f, hips=(0.4, 0.4), knees=(0.8, 0.8), shoulders=((0.6, 0.4), (0.6, -0.4)), elbows=(-0.2, -0.2),
           lean=-0.2)


def pose_escorpion(p, f, loc):
    """Boca abajo en el aire, espalda arqueada y las piernas dobladas por encima de la cabeza."""
    key(p.root, f, location=Vector(loc), rotation_euler=(math.radians(88), 0, YAW))
    p.pose(f, hips=(1.1, 1.1), knees=(2.35, 2.35), shoulders=((-1.5, 0.45), (-1.5, -0.45)), elbows=(-0.2, -0.2),
           lean=-0.55, pelvis_z=0.0)
    p.cabeza(f, 0.0, 0.5, 0.0)


def talones(p, sc, f):
    """Posición en el mundo de los talones (media de las dos botas) en el fotograma f."""
    sc.frame_set(f)
    bpy.context.view_layer.update()
    a = bpy.data.objects[p.n + "_botaL"].matrix_world.translation
    b = bpy.data.objects[p.n + "_botaR"].matrix_world.translation
    return (a + b) / 2


def escorpion(p, sc, f_salto, f_toque, f_suelo, b=None, rapido=1.0):
    """Animación completa: guardia → salto (f_salto) → escorpión (f_toque) → cae de manos (f_suelo).
    Si se da el balón b, lo pone en los talones en f_toque y lo despeja hacia el campo."""
    p.place(tuple(BASE), YAW, 1)
    vt.guardia(p, f_salto - 6)
    key(p.root, f_salto - 6, location=BASE, rotation_euler=(0, 0, YAW))
    key(p.root, f_salto - 1, location=BASE + Vector((0, 0.1, -0.08)), rotation_euler=(0.15, 0, YAW))
    pose_salto(p, f_salto + int(3 * rapido), BASE + Vector((0, 0.5, 0.55)))
    loc_t = BASE + Vector((0, 1.05, 0.95))
    pose_escorpion(p, f_toque - int(3 * rapido), loc_t + Vector((0, -0.08, 0.0)))
    pose_escorpion(p, f_toque, loc_t)
    pose_escorpion(p, f_toque + int(4 * rapido), loc_t + Vector((0, 0.15, -0.05)))
    key(p.root, f_suelo, location=BASE + Vector((0, 1.75, 0.38)), rotation_euler=(math.radians(85), 0, YAW))
    p.pose(f_suelo, hips=(0.4, 0.4), knees=(0.5, 0.5), shoulders=((-1.6, 0.4), (-1.6, -0.4)), elbows=(-0.4, -0.4),
           lean=-0.2)
    p.cabeza(f_suelo, 0.0, 0.3, 0.0)
    if b is not None:
        tal = talones(p, sc, f_toque) + Vector((0, 0, 0.13))
        sc.frame_set(1)
        return tal
    return None


def balon_bombeado(b, f0, f1, p0, p1, alto):
    """Parábola de p0 a p1 entre f0 y f1."""
    p0, p1 = Vector(p0), Vector(p1)
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        q = p0.lerp(p1, u) + Vector((0, 0, alto * 4 * u * (1 - u)))
        key(b, f, location=q, rotation_euler=(-u * 18, u * 4, 0))
    b["lineal"] = True


def portero_en_guardia(p, f=1):
    p.place(tuple(BASE), YAW, f)
    vt.guardia(p, f)


# ------------------------------------------------------------------ escenas (tiempos: Whisper + 0,15)
def s_gancho(sc, dur):
    """El escorpión congelado en el aire, la cámara gira; en «talones» el balón sale despedido."""
    h = higuita()
    loc = BASE + Vector((0, 1.05, 0.95))
    p = h
    p.place(tuple(loc), YAW, 1)
    pose_escorpion(p, 1, loc)
    pose_escorpion(p, F(2.6), loc + Vector((0, 0.02, 0)))
    pose_escorpion(p, F(dur) + 2, loc + Vector((0, 0.3, -0.15)))
    p.expresion(1, "grito")
    b = balon()
    tal = talones(p, sc, F(2.6)) + Vector((0, 0, 0.13))
    sc.frame_set(1)
    key(b, 1, location=tal + Vector((0, 0.0, 0.02)))
    key(b, F(2.75), location=tal)
    key(b, F(dur) + 2, location=tal + Vector((0, 2.6, 1.6)), rotation_euler=(-8, 0, 0))
    estadio(brazos=0.5, botes=[(2.8, 99, 0.18)])
    c = loc + Vector((0, 0.75, 0.15))
    claves = []
    for i, (t, ang, r, z) in enumerate(((0.0, -2.1, 4.3, 1.2), (1.4, -1.75, 4.1, 1.3), (2.6, -1.45, 4.0, 1.4),
                                        (dur, -1.25, 4.3, 1.5))):
        claves.append((F(t), (c.x + r * math.sin(ang), c.y + r * math.cos(ang), z), tuple(c)))
    cm = camara(sc, "c1", claves, lens=28)
    temblor(cm, F(2.75), 8, 0.05, 4)


def s_wembley(sc, dur):
    """Plano general del estadio con el marcador (0-0) y «1995»; salen un inglés y un colombiano."""
    marcador((0.0, -15.5, 0), 0.0, [(0.0, "INGLATERRA 0", "COLOMBIA 0")], w=4.2, h=2.2, alto=3.2)
    n = numero("anio", "1995", (0.0, -9.0, 2.6), 0.9, oro_m())
    aparecer(n, F(0.57))
    key(n, F(2.0), location=(0.0, -9.0, 2.6))
    key(n, F(2.17), location=(0.0, -9.0, 4.8))
    ing, col = ingles(), colombiano()
    li, lc = Vector((0.9, -7.0, 0)), Vector((-0.9, -7.0, 0))
    for p, l, t, s in ((ing, li, 2.17, 3101), (col, lc, 3.01, 3102)):
        y = mirar_a(l, (0.0, 0.0))
        p.place(tuple(l), y, 1)
        p.reposo(1)
        oculto(p.root, F(t))
        p.place(tuple(l), y, F(t))
        aparecer(p.root, F(t), p.root.scale[0])
        p.expresion(1, "picaro")
        jarras(p, F(t) + 6)
        vida(p, dur, s)
    h = higuita()
    portero_en_guardia(h)
    h.expresion(1, "feliz")
    vida(h, dur, 3103)
    estadio(brazos=0.35)
    camara(sc, "c1", [(1, (0.0, 1.5, 3.4), (0.0, -9.5, 2.0)),
                      (F(1.9), (0.0, 0.0, 3.0), (0.0, -9.5, 2.2)),
                      (F(dur), (0.0, -1.5, 2.6), (0.0, -8.0, 1.5))], lens=28)


def s_centro(sc, dur):
    """El inglés manda un balón bombeado hacia la portería; la cámara sigue el balón."""
    ing = ingles()
    lk = Vector((0.6, 14.0, 0))
    y = mirar_a(lk, (0.0, GY))
    ing.place(tuple(lk), y, 1)
    ing.expresion(1, "picaro")
    ing.correr(1, F(0.45), lk + Vector((0.3, 2.2, 0)), lk, yaw=y, pasos_s=2.6)
    chute(ing, F(0.45), tuple(lk), y)
    ing.expresion(F(0.5), "grito")
    vida(ing, dur, 3201)
    b = balon()
    p0 = lk + Vector((-0.05, -0.35, 0.11))
    key(b, 1, location=p0)
    destino = BASE + Vector((0.0, 1.6, 1.5))
    # en el final de la escena el balón va por la mitad del vuelo (sigue en «salto»)
    medio = p0.lerp(destino, 0.62) + Vector((0, 0, 7.0 * 4 * 0.62 * 0.38))
    balon_bombeado(b, F(0.6), F(dur) + 1, p0, medio + Vector((0, 0, 0)), 3.0)
    h = higuita()
    portero_en_guardia(h)
    h.mirar(1, 0.0, 0.4)
    h.cabeza(1, 0.0, 0.3, 0.0)
    h.expresion(1, "sorpresa", 0.5)
    vida(h, dur, 3202)
    estadio(brazos=0.5, botes=[(0.6, 99, 0.12)])
    camara(sc, "c1", [(1, (2.6, 18.5, 1.8), (0.5, 13.5, 1.0)),
                      (F(0.6), (2.6, 18.2, 1.9), (0.4, 13.0, 1.2)),
                      (F(dur), (1.4, 4.2, 5.0), tuple(medio))], lens=26)


def s_salto(sc, dur):
    """Higuita de frente: no levanta las manos (las esconde detrás) y en «salta» se lanza hacia delante."""
    h = higuita()
    portero_en_guardia(h)
    h.expresion(1, "picaro")
    h.mirar(1, 0.0, 0.45)
    h.cabeza(1, 0.0, 0.35, 0.0)
    h.pose(F(0.91), shoulders=((0.7, 0.15), (0.7, -0.15)), elbows=(-0.3, -0.3), lean=0.05)   # manos atrás
    h.cabeza(F(1.0), 0.3, 0.3, 0.0)
    h.cabeza(F(1.2), -0.3, 0.3, 0.0)
    h.cabeza(F(1.4), 0.0, 0.35, 0.0)
    f_s = F(1.75)
    key(h.root, f_s - 4, location=BASE, rotation_euler=(0, 0, YAW))
    vt.guardia(h, f_s - 4)
    key(h.root, f_s, location=BASE + Vector((0, 0.1, -0.08)), rotation_euler=(0.15, 0, YAW))
    pose_salto(h, f_s + 6, BASE + Vector((0, 0.5, 0.55)))
    key(h.root, F(dur) + 2, location=BASE + Vector((0, 0.85, 0.85)), rotation_euler=(math.radians(75), 0, YAW))
    h.pose(F(dur) + 2, hips=(0.8, 0.8), knees=(1.6, 1.6), shoulders=((-0.6, 0.45), (-0.6, -0.45)),
           elbows=(-0.2, -0.2), lean=-0.4)
    h.expresion(F(1.75), "grito")
    vida(h, dur, 3301, skip=[(1.5, 3.2)])
    b = balon()
    destino = BASE + Vector((0, 1.3, 1.45))
    balon_bombeado(b, 1, F(dur) + 2, destino + Vector((0, 9.0, 4.5)), destino + Vector((0, 0.6, 0.2)), 0.6)
    estadio(brazos=0.45)
    camara(sc, "c1", [(1, (0.6, -4.4, 1.5), (0.0, -10.3, 1.3)),
                      (F(1.6), (0.6, -4.2, 1.5), (0.0, -10.2, 1.3)),
                      (F(dur), (0.5, -2.4, 1.6), (0.0, -9.0, 1.2))], lens=28)


def s_escorpion(sc, dur):
    """De lado: el balón llega, Higuita se dobla como un escorpión y lo despeja con los talones (en «talones»)."""
    h = higuita()
    f_t = F(1.31)
    b = balon()
    tal = escorpion(h, sc, F(0.2), f_t, F(2.3), b=b)
    h.expresion(1, "grito")
    h.expresion(F(2.4), "feliz")
    vida(h, dur, 3401, skip=[(0, 2.5)])
    # el balón baja hasta los talones y sale despedido hacia arriba y hacia el campo
    balon_bombeado(b, 1, f_t, tal + Vector((0, 3.2, 1.2)), tal, 0.5)
    for f in range(f_t + 1, F(dur) + 3):
        u = (f - f_t) / 24
        key(b, f, location=tal + Vector((0, 5.0 * u, 3.6 * u - 4.9 * u * u)), rotation_euler=(-u * 20, 0, 0))
    # se levanta y lo celebra con los brazos abiertos
    key(h.root, F(3.0), location=BASE + Vector((0, 1.75, 0.0)), rotation_euler=(0, 0, YAW - 0.6))
    h.reposo(F(3.0))
    h.pose(F(3.47), shoulders=((0.0, 1.5), (0.0, -1.5)), elbows=(-0.1, -0.1))
    h.expresion(F(3.47), "grito")
    confeti_desde((0, -8.5, 0), 3.0, 4.0, 120, F(3.47), F(dur) + 24, 141)
    estadio(brazos=0.55, botes=[(1.4, 99, 0.2)])
    cm = camara(sc, "c1", [(1, (5.4, -8.0, 1.5), (0.0, -8.5, 1.25)),
                           (f_t, (5.0, -8.3, 1.4), (0.0, -8.6, 1.2)),
                           (F(dur), (4.6, -6.8, 1.6), (0.0, -8.2, 1.1))], lens=28)
    temblor(cm, f_t + 1, 8, 0.05, 6)


def s_fuera(sc, dur):
    """El juez de línea levanta la bandera; Higuita, detrás, lo celebra igual."""
    j = juez()
    lj = Vector((-2.8, -8.4, 0))
    yj = mirar_a(lj, (0.0, -6.0))
    j.place(tuple(lj), yj, 1)
    j.reposo(1)
    j.expresion(1, "enfadado")
    j.pose(F(0.39), shoulders=((0.05, 0.12), (-0.3, -0.3)), elbows=(-0.2, -0.1))
    j.pose(F(0.67), shoulders=((0.05, 0.12), (-2.9, -0.2)), elbows=(-0.05, -0.05))      # bandera arriba
    vida(j, dur, 3501)
    h = higuita()
    lh = BASE + Vector((0.2, 1.8, 0))
    h.place(tuple(lh), YAW - 0.5, 1)
    h.expresion(1, "feliz")
    h.pose(1, shoulders=((0.0, 1.5), (0.0, -1.5)), elbows=(-0.1, -0.1))
    h.cabeza(F(0.8), -0.5, 0.0, 0.0)                       # mira al linier...
    h.expresion(F(1.0), "picaro")
    h.cabeza(F(1.59), 0.0, 0.0, 0.0)                       # ...y le da igual
    fiesta(h, F(1.59), F(dur) + 4, lh, YAW - 0.5, 0.16)
    h.expresion(F(1.6), "grito")
    vida(h, dur, 3502)
    estadio(brazos=0.6, botes=[(0.0, 99, 0.2)])
    camara(sc, "c1", [(1, (-1.3, -1.6, 1.7), (-1.3, -8.5, 1.4)),
                      (F(dur), (-1.2, -2.1, 1.7), (-1.2, -8.5, 1.4))], lens=24)


def s_goles(sc, dur):
    """Higuita lanza una falta y marca; sale «+40» y confeti."""
    h = higuita()
    lk = Vector((0.3, 7.5, 0))
    yk = mirar_a(lk, (0.0, GY))
    h.place(tuple(lk + Vector((0.4, 1.6, 0))), yk, 1)
    h.expresion(1, "picaro")
    h.correr(F(0.6), F(1.3), lk + Vector((0.4, 1.6, 0)), lk, yaw=yk, pasos_s=2.4)
    chute(h, F(1.3), tuple(lk), yk)
    h.expresion(F(1.35), "grito")
    b = balon()
    p0 = lk + Vector((-0.05, -0.35, 0.11))
    key(b, 1, location=p0)
    key(b, F(1.38), location=p0)
    gol = Vector((-2.4, GY - 0.6, 1.9))
    balon_bombeado(b, F(1.42), F(2.0), p0, gol, 1.4)
    key(b, F(2.4), location=gol + Vector((0.1, -0.9, -1.8)))
    vt.red_sacude(F(2.0))
    celebrar(h, F(2.1), F(dur) + 2, lk, lk + Vector((0.8, 1.6, 0)), math.pi)
    n = numero("mas40", "+40", (-0.3, 5.0, 2.9), 0.9, oro_m())
    aparecer(n, F(2.01))
    confeti_desde((0, 7.0, 0), 3.0, 4.5, 140, F(2.05), F(dur) + 24, 151)
    vida(h, dur, 3601)
    estadio(brazos=0.55, botes=[(2.0, 99, 0.2)])
    camara(sc, "c1", [(1, (2.4, 12.5, 1.7), (0.3, 6.5, 1.1)),
                      (F(1.4), (2.2, 11.5, 1.8), (0.1, 3.0, 1.3)),
                      (F(2.0), (1.6, 13.0, 2.0), (0.2, 4.0, 1.6)),
                      (F(dur), (0.7, 14.2, 2.2), (0.2, 6.5, 2.0))], lens=26)


def s_cierre(sc, dur):
    """Higuita entre «LOCO» y «GENIO»; mira a uno y a otro y se encoge de hombros."""
    h = higuita()
    lh = Vector((0.0, -6.0, 0))
    h.place(tuple(lh), YAW, 1)
    h.reposo(1)
    h.expresion(1, "picaro")
    loco = numero("loco", "LOCO", (0.62, -6.1, 2.3), 0.3, _mat("rojo_m", (235, 50, 50), 0.35, 0.4))
    genio = numero("genio", "GENIO", (-0.62, -6.1, 2.3), 0.3, oro_m())
    aparecer(loco, F(0.15))
    aparecer(genio, F(0.97))
    h.cabeza(F(0.3), -0.45, 0.25, 0.0)
    h.mirar(F(0.3), -0.4, 0.3)
    h.cabeza(F(1.05), 0.45, 0.25, 0.0)
    h.mirar(F(1.05), 0.4, 0.3)
    h.cabeza(F(1.5), 0.0, 0.0, 0.0)
    h.mirar(F(1.5), 0.0, 0.0)
    h.pose(F(1.55), shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4))          # encoge los hombros
    h.expresion(F(1.55), "feliz")
    vida(h, dur, 3701)
    estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (0.0, -2.3, 1.75), (0.0, -6.0, 1.75)),
                      (F(dur), (0.0, -2.6, 1.75), (0.0, -6.0, 1.78))], lens=30)


ESCENAS = {"gancho": s_gancho, "wembley": s_wembley, "centro": s_centro, "salto": s_salto,
           "escorpion": s_escorpion, "fuera": s_fuera, "goles": s_goles, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("¿DE ESPALDAS?", "amarillo", 1.5, 2.7), ("¡CON LOS TALONES!", "rojo", 2.75, None)],
    "wembley": [("WEMBLEY 1995", "blanco", 0.15, 2.1), ("INGLATERRA - COLOMBIA", "amarillo", 2.15, None)],
    "centro": [("BALÓN BOMBEADO", "blanco", 1.3, None)],
    "salto": [("SIN MANOS", "rojo", 0.9, 1.7), ("¡SALTA!", "amarillo", 1.75, None)],
    "escorpion": [("¡EL ESCORPIÓN!", "amarillo", 3.4, None)],
    "fuera": [("FUERA DE JUEGO", "rojo", 0.6, 1.55), ("DA IGUAL", "amarillo", 1.59, None)],
    "goles": [("+40 GOLES", "amarillo", 2.0, None)],
    "cierre": [("¿LOCO O GENIO?", "amarillo", 0.15, None)],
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
