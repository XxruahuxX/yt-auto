"""«¿Y si el campo fuera una CAMA ELÁSTICA?» Parodia animada con caricaturas (pipeline 3D con pulido pro).
Uso: python -m ytauto.b3d.video_trampolin SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]

Saltos con física de verdad: cada bote es una parábola con gravedad (z = v0·t − g·t²/2), con fase de
contacto (aterriza, se hunde la lona, se agacha y sale despedido). La lona se hunde bajo cada pie en el
contacto y el balón usa fisica.Balon."""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .core import key, mat, srgb
from .escenario import balon
from .famosos import FAMOSOS
from .fisica import Balon, apoyar_cuerpo
from .personaje import Personaje
from .pulido import finalizar
from .video_penalti import FPS, F, camera, chute, vida

G = 9.81
PORTERIA_Y = 9.0            # en el estadio girado (vestuario) la portería y la grada llena quedan en +Y
ARCOIRIS = [(235, 40, 60), (255, 140, 20), (255, 215, 0), (40, 200, 90), (30, 150, 255), (150, 70, 230)]
PERSONAJES: list = []
BOTES: list = []            # (fotograma, x, y, fuerza): ondas en la lona
PEGAR: dict = {}            # raíz -> fotogramas en los que los pies están sobre la lona


# ------------------------------------------------------------------ escenario
def lona():
    """El césped pasa a ser una lona elástica: franjas de colores, brillo de goma y costuras oscuras."""
    m = bpy.data.materials.get("cesped")
    if not m:
        return
    nt, ln = m.node_tree.nodes, m.node_tree.links
    b = nt["Principled BSDF"]
    for lk in list(b.inputs["Base Color"].links) + list(b.inputs["Normal"].links):
        ln.remove(lk)
    geo = nt.new("ShaderNodeNewGeometry")
    sep = nt.new("ShaderNodeSeparateXYZ")
    ln.new(geo.outputs["Position"], sep.inputs[0])
    div = nt.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.inputs[1].default_value = 2.4
    ln.new(sep.outputs["Y"], div.inputs[0])
    fl = nt.new("ShaderNodeMath"); fl.operation = "FLOOR"
    ln.new(div.outputs[0], fl.inputs[0])
    md = nt.new("ShaderNodeMath"); md.operation = "FLOORED_MODULO"; md.inputs[1].default_value = 6.0
    ln.new(fl.outputs[0], md.inputs[0])
    nrm = nt.new("ShaderNodeMath"); nrm.operation = "DIVIDE"; nrm.inputs[1].default_value = 6.0
    ln.new(md.outputs[0], nrm.inputs[0])
    off = nt.new("ShaderNodeMath"); off.operation = "ADD"; off.inputs[1].default_value = 1 / 12
    ln.new(nrm.outputs[0], off.inputs[0])
    ramp = nt.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*srgb(*ARCOIRIS[0]), 1)
    els[1].position, els[1].color = 1 / 6, (*srgb(*ARCOIRIS[1]), 1)
    for i in range(2, 6):
        e = els.new(i / 6)
        e.color = (*srgb(*ARCOIRIS[i]), 1)
    ln.new(off.outputs[0], ramp.inputs["Fac"])
    # costuras: franja oscura fina en el borde de cada banda
    fr = nt.new("ShaderNodeMath"); fr.operation = "FRACT"
    ln.new(div.outputs[0], fr.inputs[0])
    cost = nt.new("ShaderNodeMapRange")
    cost.inputs["From Min"].default_value, cost.inputs["From Max"].default_value = 0.0, 0.03
    cost.inputs["To Min"].default_value, cost.inputs["To Max"].default_value = 0.25, 1.0
    ln.new(fr.outputs[0], cost.inputs["Value"])
    mul = nt.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    ln.new(ramp.outputs["Color"], mul.inputs["A"])
    ln.new(cost.outputs["Result"], mul.inputs["B"])
    ln.new(mul.outputs["Result"], b.inputs["Base Color"])
    # trama de la lona (relieve fino)
    w = nt.new("ShaderNodeTexWave"); w.wave_type = "BANDS"
    w.inputs["Scale"].default_value = 40.0
    w.inputs["Distortion"].default_value = 0.6
    ln.new(geo.outputs["Position"], w.inputs["Vector"])
    bump = nt.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    ln.new(w.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.55
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.2
    for nm, v in (("Coat Weight", 0.1), ("Coat Roughness", 0.2), ("Sheen Weight", 0.0)):
        if nm in b.inputs:
            b.inputs[nm].default_value = v
    m["pulido"] = True                 # el pulido no le mete calvas de césped


def hundimientos(sc):
    """Abolladuras de la lona: una esfera aplastada bajo el suelo no sirve (no se ve), así que se usa un
    disco oscuro de sombra de contacto + anillo que se expande, como la onda de la goma al botar."""
    m = mat("onda_m", srgb(255, 255, 255), 0.3, emit=2.5)
    for i, (f, x, y, fu) in enumerate(BOTES):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.018, location=(x, y, 0.01))
        t = bpy.context.active_object
        t.name = f"onda_{i}"
        t.data.materials.append(m)
        s1 = 1.0 + 2.2 * fu
        key(t, 1, scale=(0, 0, 0))
        key(t, max(1, f - 1), scale=(0, 0, 0))
        key(t, f, scale=(0.6, 0.6, 1))
        key(t, f + 7, scale=(s1, s1, 1))
        key(t, f + 8, scale=(0, 0, 0))


def campo():
    estadio_lleno()
    lona()
    marcador()


def marcador():
    """Videomarcador colgado sobre la grada del fondo (a 14 m): sitio al que llega Cristiano."""
    bpy.ops.mesh.primitive_cube_add(location=(0, PORTERIA_Y + 7.5, 14.0))
    c = bpy.context.active_object
    c.name = "marcador"
    c.scale = (3.6, 0.25, 1.4)
    c.data.materials.append(mat("marcador_m", srgb(18, 18, 24), 0.4))
    bpy.ops.mesh.primitive_plane_add(location=(0, PORTERIA_Y + 7.24, 14.0), rotation=(math.radians(90), 0, 0))
    p = bpy.context.active_object
    p.name = "pantalla"
    p.scale = (3.4, 1.25, 1)
    p.data.materials.append(mat("pantalla_m", srgb(10, 40, 120), 0.3, emit=1.2))
    for nm, txt, z, size, col in (("mk1", "DATOCRACK", 14.55, 0.55, (255, 215, 0)),
                                  ("mk2", "1 - 0", 13.55, 0.9, (255, 255, 255))):
        bpy.ops.object.text_add(location=(0, PORTERIA_Y + 7.2, z))
        t = bpy.context.active_object
        t.name = nm
        t.data.body = txt
        t.data.align_x = t.data.align_y = "CENTER"
        t.data.size = size
        t.rotation_euler = (math.radians(90), 0, 0)
        t.data.materials.append(mat(nm + "_m", srgb(*col), 0.3, emit=6.0))
    for sx in (-1, 1):                                  # dos postes
        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=12.6, location=(sx * 2.8, PORTERIA_Y + 7.6, 6.3))
        bpy.context.active_object.data.materials.append(mat("poste_m", srgb(60, 60, 70), 0.4))


# ------------------------------------------------------------------ poses de salto
def agachado(p, f, k=1.0, brazos="atras"):
    sh = ((0.6, 0.35), (0.6, -0.35)) if brazos == "atras" else ((-0.4, 0.5), (-0.4, -0.5))
    p.pose(f, hips=(-0.85 * k, -0.85 * k), knees=(1.25 * k, 1.25 * k), shoulders=sh, elbows=(-0.3, -0.3),
           lean=0.3 * k)


def impulso(p, f):
    p.pose(f, hips=(0.15, 0.15), knees=(0.05, 0.05), shoulders=((-2.7, 0.25), (-2.7, -0.25)), elbows=(-0.1, -0.1),
           lean=-0.08)


def vuelo(p, f, fase, rng):
    """En el aire: piernas algo recogidas y brazos que reman para mantener el equilibrio."""
    a = 0.9 + 0.6 * math.sin(fase)
    p.pose(f, hips=(-0.35 + 0.15 * math.sin(fase), -0.35 - 0.15 * math.sin(fase)), knees=(0.55, 0.55),
           shoulders=((-0.3, 1.2 + a * 0.5), (-0.3, -(1.2 + (1.8 - a) * 0.5))), elbows=(-0.5, -0.5),
           lean=0.05 * math.sin(fase * 0.7))


def aterriza(p, f):
    p.pose(f, hips=(-0.2, -0.2), knees=(0.25, 0.25), shoulders=((-0.4, 0.9), (-0.4, -0.9)), elbows=(-0.3, -0.3))


def botar(p, f0, alturas, p0, p1, yaw=0.0, g=G, contacto=0.2, estilo=None, seed=0, onda=True, final=True, yaw1=None):
    """Encadena botes desde p0 a p1. alturas: apogeo (m) de cada bote. Devuelve el fotograma de la última
    caída y la lista de (f_despegue, f_apogeo, f_caida).
    estilo(p, f, i, u) puede sobreescribir la pose en el aire (u = 0..1 dentro del vuelo)."""
    rng = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    pg = PEGAR.setdefault(p.root.name, set())
    yaw1 = yaw if yaw1 is None else yaw1
    YW = lambda u: yaw + (yaw1 - yaw) * (u * u * (3 - 2 * u))
    nc = max(3, int(round(contacto * FPS)))
    vuelos = [2 * math.sqrt(2 * h / g) for h in alturas]
    total = sum(vuelos) + nc * len(alturas) / FPS
    t, f, out = 0.0, f0, []
    for i, (h, T) in enumerate(zip(alturas, vuelos)):
        # contacto: cae sobre la lona, se hunde (la raíz baja un poco: la lona cede) y sale despedido
        q = p0.lerp(p1, t / total)
        aterriza(p, f)
        agachado(p, f + nc // 2, k=min(1.0, 0.55 + 0.12 * h))
        impulso(p, f + nc)
        for j in range(nc + 1):
            u = j / nc
            qq = p0.lerp(p1, (t + j / FPS) / total)
            p.place((qq.x, qq.y, 0.0), YW((t + j / FPS) / total), f + j)
            pg.add(f + j)
        if onda:
            BOTES.append((f + 1, q.x, q.y, min(1.0, 0.25 + 0.1 * h)))
        t += nc / FPS
        f += nc
        fd = f
        v0 = math.sqrt(2 * g * h)
        nf = max(2, int(round(T * FPS)))
        for j in range(1, nf + 1):
            tt = j / FPS
            z = max(0.0, v0 * tt - 0.5 * g * tt * tt)
            qq = p0.lerp(p1, min(1.0, (t + tt) / total))
            p.place((qq.x, qq.y, z), YW(min(1.0, (t + tt) / total)), f + j)
            u = j / nf
            if j % 3 == 0 and 0.12 < u < 0.82:
                if estilo is None or not estilo(p, f + j, i, u):
                    vuelo(p, f + j, (f + j) * 0.5 + seed, rng)
        aterriza(p, f + nf - 2)
        out.append((fd, fd + nf // 2, f + nf))
        t += T
        f += nf
    if final:                                               # última caída: amortigua y se queda de pie
        BOTES.append((f + 1, p1.x, p1.y, 0.4))
        for j in range(12):
            p.place((p1.x, p1.y, 0.0), yaw1, f + 1 + j)
            pg.add(f + 1 + j)
        agachado(p, f + 3, 0.7, "delante")
        p.reposo(f + 10)
    return f, out


def seguir(nombre, p, f0, f1, dz=1.0, lag=0):
    """Vacío que sigue al personaje (a la altura del pecho): la cámara lo persigue con muelle."""
    bpy.ops.object.empty_add(location=(0, 0, 0))
    e = bpy.context.active_object
    e.name = nombre
    sc = bpy.context.scene
    for f in range(f0, f1 + 1):
        sc.frame_set(max(1, f - lag))
        loc = p.root.matrix_world.translation.copy()
        e.location = (loc.x, loc.y, loc.z + dz)
        e.keyframe_insert("location", frame=f)
    return e


def cam_keys(cm, fn, f0, f1, paso=2):
    """Reescribe la posición de la cámara fotograma a fotograma: fn(f) -> (x, y, z)."""
    for f in range(f0, f1 + 1, paso):
        key(cm, f, location=Vector(fn(f)))


def crack(k):
    p = FAMOSOS[k]()
    PERSONAJES.append(p)
    return p


def defensa(n, kit, pelo, pc, piel):
    p = Personaje(n, kit=kit, num=str(random.Random(n).randint(2, 6)), pelo=pelo, pelo_col=pc, piel=piel,
                  pantalon=(25, 25, 30), medias=kit, ribete=(250, 250, 250)).build()
    PERSONAJES.append(p)
    return p


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    ks = (("vini", -1.75, 0.5), ("haaland", -0.6, 0.0), ("cr7", 0.6, 0.0), ("lamine", 1.75, 0.5))
    ps = {k: crack(k) for k, _, _ in ks}
    campo()
    fs = F(0.35)
    for j, (k, x, y) in enumerate(ks):
        p = ps[k]
        p.place((x, y, 0), 0, 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        p.expresion(fs + 2, "sorpresa")
        p.expresion(F(1.9) + 2 * j, "feliz")
        alt = [(0.5, 1.4, 1.9), (0.6, 1.7, 2.3), (0.55, 1.6, 2.1), (0.45, 1.3, 1.8)][j]
        botar(p, fs + j, alt, (x, y, 0), (x + 0.15 * math.copysign(1, x), y - 0.25, 0), 0, seed=10 + j, final=False)
        vida(p, dur, 300 + j, skip=((0, dur),))
    cm = camera(sc, "c1", 0, dur, (0.0, -4.4, 0.7), (0.0, -5.4, 1.2), (0, 0.6, 1.5), (0, 0.6, 2.1), lens=20)
    return cm


def s_vini(sc, dur):
    vi = crack("vini")
    campo()
    vi.expresion(1, "feliz")
    a, b = (-2.2, 0.8, 0), (2.4, 0.2, 0)

    def samba(p, f, i, u):
        # paso de baile en el aire: un brazo arriba, el otro a la cintura, cadera que se mueve
        s = 1 if i % 2 == 0 else -1
        p.pose(f, hips=(-0.6 * s * math.sin(u * math.pi), 0.6 * s * math.sin(u * math.pi)), knees=(0.7, 0.4),
               shoulders=((-0.4, s * 2.6 if s > 0 else 0.5), (-0.4, -0.5 if s > 0 else -2.6)),
               elbows=(-1.4 if s < 0 else -0.2, -1.4 if s > 0 else -0.2), lean=0.08, twist=0.5 * s * math.sin(u * math.pi))
        return True

    vi.reposo(1)
    # primer paso en el suelo (baila) y cada pisada lo lanza a 3 m
    for k in range(3):
        f = 1 + 4 * k
        s = 1 if k % 2 == 0 else -1
        vi.pose(f, hips=(0.3 * s, -0.3 * s), knees=(0.4, 0.4), shoulders=((-0.6, 0.6 * s + 0.4), (-0.6, 0.6 * s - 0.4)),
                elbows=(-1.2, -1.2), twist=0.35 * s)
    fe, saltos = botar(vi, 12, (3.0, 3.0), a, b, math.radians(-15), estilo=samba, seed=3, contacto=0.25)
    vi.expresion(saltos[0][1], "picaro")
    vida(vi, dur, 310, skip=((0, dur),))
    tgt = seguir("vini_cam", vi, 1, F(dur), dz=1.1)
    cm = camera(sc, "c1", 0, dur, (0, -6.5, 1.4), (0, -6.5, 1.4), (0, 0, 1), lens=20, follow=tgt)
    cam_keys(cm, lambda f: (0.8 * _loc(tgt, f).x, -4.6 - 0.2 * _loc(tgt, f).z, 0.9 + 0.5 * _loc(tgt, f).z), 1, F(dur))


def _loc(o, f):
    bpy.context.scene.frame_set(f)
    return o.matrix_world.translation.copy()


def s_haaland(sc, dur):
    ha = crack("haaland")
    campo()
    ha.expresion(1, "enfadado")
    a, c = (0.0, -3.2, 0), (0.0, -0.6, 0)
    ha.correr(1, F(0.55), a, c, yaw=0.0 + math.pi, pasos_s=3.0, arranque=0.15)
    # salta a rematar: 9 m de apogeo (en la lona coge muchísima altura)
    g = 6.0                                     # «tarda tanto en bajar»: gravedad cómica, más flotante
    f0 = F(0.55)
    h = 8.5

    def remate(p, f, i, u):
        if u < 0.5:                             # sube estirado a por el balón
            p.pose(f, hips=(0.2, -0.3), knees=(0.3, 0.6), shoulders=((-0.2, 1.4), (-0.2, -1.4)), elbows=(-0.2, -0.2),
                   lean=-0.25)
        else:                                   # baja saludando a la grada con la mano derecha
            w = math.sin((f - f0) * 0.9)
            p.pose(f, hips=(-0.3, -0.3), knees=(0.5, 0.5), shoulders=((-0.2, 0.7), (-0.2, -(2.7 + 0.25 * w))),
                   elbows=(-0.3, -0.5 - 0.6 * w), lean=0.0)
        return True

    fe, saltos = botar(ha, f0, (h,), c, (0.0, -0.2, 0), math.pi, g=g, estilo=remate, seed=5, contacto=0.18,
                       yaw1=2 * math.pi)
    fd, fa, fc = saltos[0]
    ha.expresion(fd + 2, "grito")
    ha.expresion(fa - 2, "feliz")
    ha.cabeza(fa + 2, 0.5, 0.0, 0)
    ha.cabeza(fa + 18, -0.3, 0.0, 0)
    # el balón llega por el aire y él lo cabecea en lo más alto
    bo = balon((3.0, 2.0, 1.0))
    bal = Balon(bo, fps=FPS, drag=0.0, magnus=0.0)
    v0 = math.sqrt(2 * g * h)
    ta = v0 / g
    cabeza = Vector((0.0, -0.4, h + 1.75))
    bal.sujetar(1, 1, lambda f: (6.0, 6.0, 1.0))
    t_vuelo = ta + 0.18 + 0.4
    p_ini = Vector((6.0, 6.0, 1.0))
    T = (fa - 1) / FPS
    vx = (cabeza.x - p_ini.x) / T
    vy = (cabeza.y - p_ini.y) / T
    vz = (cabeza.z - p_ini.z + 0.5 * G * T * T) / T
    bal.patada(2, (vx, vy, vz))
    bal.patada(fa + 1, (-1.5, 9.0, 4.0))           # cabezazo hacia la portería
    bal.simular(1, F(dur))
    vida(ha, dur, 320, skip=((0, dur),))
    tgt = seguir("ha_cam", ha, 1, F(dur), dz=1.2)
    cm = camera(sc, "c1", 0, dur, (3.5, -7.5, 1.2), (3.5, -7.5, 1.2), (0, 0, 1), lens=18, follow=tgt)
    cam_keys(cm, lambda f: (2.0, -4.6 - 0.22 * _loc(tgt, f).z, 0.8 + 0.6 * _loc(tgt, f).z), 1, F(dur))
    del t_vuelo


def s_cr7(sc, dur):
    cr = crack("cr7")
    campo()
    cr.place((0, 0.6, 0), 0.0, 1)
    cr.reposo(1)
    cr.expresion(1, "picaro")
    # 1) primero el salto real: cabeza a 2,56 m (la cabeza del muñeco está a ~1,85 m: unos 0,7 m de salto)
    regla = rotulo("txt_dato", "DATO REAL\n2,56 m", (-0.85, -0.7, 2.25), F(0.2), size=0.22, col=(255, 210, 0))
    regla.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.mesh.primitive_cube_add(location=(-0.2, 0.9, 2.56))
    barra = bpy.context.active_object
    barra.name = "barra_256"
    barra.scale = (0.9, 0.02, 0.02)
    barra.data.materials.append(mat("barra_m", srgb(255, 210, 0), 0.3, emit=5.0))
    f1 = F(1.2)
    fe, s1 = botar(cr, f1, (0.72,), (0, 0.6, 0), (0, 0.6, 0), 0.0, seed=7, final=False, contacto=0.3)
    cr.expresion(s1[0][1], "feliz")
    # 2) y en la lona: cada bote más alto hasta el videomarcador (14 m)
    f2 = F(dur * 0.42)

    def cabezazo(p, f, i, u):
        if i == 2 and u > 0.45:
            p.pose(f, hips=(0.2, 0.2), knees=(0.6, 0.6), shoulders=((0.2, 1.5), (0.2, -1.5)), elbows=(-0.2, -0.2),
                   lean=-0.45)
            return True
        return False

    fe2, s2 = botar(cr, f2, (2.0, 5.5, 12.0), (0, 0.6, 0), (0, 3.2, 0), 0.0, estilo=cabezazo, seed=8,
                    contacto=0.16, final=False, yaw1=math.pi)
    cr.expresion(s2[1][0], "sorpresa")
    cr.expresion(s2[2][1] - 4, "feliz")
    vida(cr, dur, 330, skip=((0, dur),))
    tgt = seguir("cr_cam", cr, 1, F(dur), dz=1.3)
    cm = camera(sc, "c1", 0, dur, (0.4, -5.5, 1.5), (0.4, -5.5, 1.5), (0, 0, 1), lens=20, follow=tgt)
    cam_keys(cm, lambda f: (0.9, -3.6 - 0.3 * _loc(tgt, f).z, 1.1 + 0.6 * _loc(tgt, f).z), 1, F(dur))


def s_lamine(sc, dur):
    la = crack("lamine")
    ds = [defensa("d1", (40, 40, 48), "rapado", (30, 24, 20), (230, 190, 160)),
          defensa("d2", (40, 40, 48), "raya", (150, 100, 60), (250, 214, 190)),
          defensa("d3", (40, 40, 48), "rizos", (20, 14, 10), (150, 100, 70))]
    campo()
    la.expresion(1, "picaro")
    a, c = (0.0, -3.4, 0), (0.0, -0.2, 0)
    fs = F(1.2)
    la.correr(1, fs - 3, a, c, yaw=math.pi, pasos_s=3.0, arranque=0.2, frenada=0.15)
    # pisotón: se agacha y pisa con fuerza
    la.pose(fs - 2, hips=(-0.2, -1.2), knees=(0.2, 1.4), shoulders=((-0.6, 0.8), (-0.6, -0.8)), elbows=(-0.4, -0.4))
    la.pose(fs + 1, hips=(-0.3, 0.1), knees=(0.7, 0.1), shoulders=((0.3, 1.0), (0.3, -1.0)), elbows=(-0.3, -0.3),
            lean=0.25)
    la.reposo(fs + 8)
    BOTES.append((fs + 1, c[0], c[1], 1.0))
    # los defensas salen volando
    pos = ((-1.1, 1.0), (0.2, 1.4), (1.3, 0.9))
    for j, (d, (x, y)) in enumerate(zip(ds, pos)):
        d.place((x, y, 0), 0, 1)
        d.reposo(1)
        d.expresion(1, "enfadado")
        d.expresion(fs + 2, "grito")
        botar(d, fs + 1 + j, (4.5 + 1.2 * j, 1.5), (x, y, 0), (x * 1.8, y + 1.5, 0), random.Random(j).uniform(-0.4, 0.4),
              seed=20 + j, contacto=0.12)
        vida(d, dur, 340 + j, skip=((0, dur),))
    # balón: lo conduce y luego chuta a puerta (portería en +Y)
    bo = balon((0.0, -3.0, 0.11))
    bal = Balon(bo, fps=FPS)
    bal.sujetar(1, fs - 4, lambda f: (_loc(la.root, f).x - 0.05, _loc(la.root, f).y + 0.45, 0.11))
    fk = fs + 10
    la.correr(fs + 8, fk - 2, c, (0.0, 0.5, 0), yaw=math.pi, pasos_s=2.6)
    chute(la, fk - 3, (0.0, 0.5, 0), math.pi)
    bal.sujetar(fs - 3, fk, lambda f: (0.0, 0.5 + 0.45 * min(1.0, (f - fs + 3) / 8.0), 0.11))
    bal.patada(fk + 1, (0.8, 19.0, 3.2), spin=(0, 0, 4))
    bal.simular(1, F(dur))
    la.expresion(fk + 10, "feliz")
    from .video_penalti import celebrar
    celebrar(la, fk + 14, F(dur), (0.0, 0.5, 0), (0.6, -0.3, 0), yaw=0.0)
    vida(la, dur, 350, skip=((0, dur),))
    camera(sc, "c1", 0, dur * 0.5, (3.2, -6.4, 1.6), (2.8, -4.2, 2.0), (0, -1.0, 1.0), (0, 1.0, 2.5), lens=20)
    camera(sc, "c2", dur * 0.5, dur, (-3.0, -4.6, 1.5), (-2.6, -5.0, 1.7), (0.3, 4.0, 1.2), (0, PORTERIA_Y, 1.0),
           lens=24)


def s_cierre(sc, dur):
    ks = (("vini", -1.75, 0.6), ("haaland", -0.6, 0.0), ("cr7", 0.6, 0.0), ("lamine", 1.75, 0.6))
    ps = {k: crack(k) for k, _, _ in ks}
    campo()
    for j, (k, x, y) in enumerate(ks):
        p = ps[k]
        p.place((x, y, 0), 0, 1)
        p.expresion(1, ("feliz", "picaro", "feliz", "picaro")[j])
        alt = [(1.4, 2.6), (2.2, 3.4), (1.8, 3.0), (1.2, 2.4)][j]
        botar(p, 1 + 3 * j, alt, (x, y, 0), (x, y, 0), 0, seed=40 + j, final=False)
        vida(p, dur, 360 + j, skip=((0, dur),))
    camera(sc, "c1", 0, dur, (0.0, -5.6, 1.0), (0.0, -6.6, 1.7), (0, 0.6, 2.0), (0, 0.6, 2.5), lens=20)


ESCENAS = {"gancho": s_gancho, "vini": s_vini, "haaland": s_haaland, "cr7": s_cr7, "lamine": s_lamine,
           "cierre": s_cierre}


def pegar(sc):
    """En los fotogramas de contacto los pies van exactamente sobre la lona (ni flotan ni se hunden);
    en el resto, apoyar_cuerpo solo sube a quien atraviese el suelo."""
    from .fisica import _raiz
    for p in PERSONAJES:
        fr = sorted(PEGAR.get(p.root.name, ()))
        if not fr:
            continue
        obs = [o for o in bpy.data.objects if o.type == "MESH" and _raiz(o) is p.root]
        vs = {o: [Vector(v.co) for v in list(o.data.vertices)[:: max(1, len(o.data.vertices) // 120)]] for o in obs}
        plan = []
        for f in fr:
            sc.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            mz = min((o.evaluated_get(dg).matrix_world @ v).z for o in obs for v in vs[o])
            plan.append((f, p.root.location.z - mz))
        for f, z in plan:
            p.root.location.z = z
            p.root.keyframe_insert("location", index=2, frame=f)
    sc.frame_set(1)
    return apoyar_cuerpo(sc, PERSONAJES, 1, sc.frame_end)


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    hundimientos(sc)
    n = F(dur)
    sc.frame_end = n
    finalizar(sc, FPS, n, rw, rh, 12, contacto=lambda: print("HUNDIMIENTO", name, round(pegar(sc), 3), flush=True))
    if os.environ.get("B3D_MUESTRAS"):
        sc.cycles.samples = int(os.environ["B3D_MUESTRAS"])
    if os.environ.get("B3D_RANGO"):
        a, b = (int(x) for x in os.environ["B3D_RANGO"].split("-"))
        sc.frame_start, sc.frame_end = a, b
    if os.environ.get("B3D_REANUDAR"):
        sc.render.use_overwrite = False
        sc.render.use_placeholder = True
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
