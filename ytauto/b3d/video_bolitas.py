"""«¿Y si quitamos las bolitas negras del césped artificial?» Parodia animada con caricaturas.
Datos reales: el relleno negro es caucho de neumáticos al final de su vida útil; un campo de fútbol 11 lleva unas
100 toneladas, más de 22.000 neumáticos de turismo (SIGNUS). Mantiene de pie la fibra de plástico y amortigua.
La UE prohíbe vender ese granulado desde el 17-10-2031 (Reglamento UE 2023/2055, comercio.ec.europa.eu).
Uso: python -m ytauto.b3d.video_bolitas SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas,sueltos]"""
from __future__ import annotations

import math
import os
import random
import sys

import bpy
from mathutils import Vector

from . import cap01 as C1
from .cap06 import rotulo, vestuario as estadio_lleno
from .cap07 import mister
from .core import apoyar_pies, cube, key, limb, mat, sphere, srgb
from .famosos import FAMOSOS
from .pulido import finalizar, hierba
from .video_hierro import sacudida
from .video_penalti import FPS, F, camera, vida

RP = 0.008            # radio de una bolita (las de verdad miden 0,5-2,5 mm: así se ven en el móvil)
RR = 0.8              # radio de la aspiradora robot gigante
DENS = 1100           # bolitas por m²


def crack(k):
    return FAMOSOS[k]()


def _caucho():
    return mat("caucho", srgb(16, 16, 19), 0.72)


def _proto(nombre):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=RP, location=(0, 0, -0.5))
    s = bpy.context.active_object
    s.name = nombre
    s.data.materials.append(_caucho())
    return s


def bolitas(nombre, x0, x1, y0, y1, dens=DENS, seed=1):
    """Capa de bolitas negras (una instancia por vértice): miles sin coste de memoria."""
    rng = random.Random(seed)
    n = int(dens * (x1 - x0) * (y1 - y0))
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0.005, 0.013)) for _ in range(n)], [], [])
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    o.instance_type = "VERTS"
    s = _proto(nombre + "_b")
    s.location = (0, 0, 0)
    s.parent = o
    return o


def hierba_tumbada(centro=(0, 1.0), tam=(11, 11)):
    """Fibra de plástico sin relleno: tumbada en todas direcciones."""
    pl = hierba(centro, tam, densidad=3400, alto=0.05, semilla=4)
    st = pl.particle_systems[0].settings
    nf = st.normal_factor                     # «alto» se guarda como velocidad normal: se reparte, no se suma
    st.tangent_factor = nf
    st.normal_factor = 0.15 * nf
    st.phase_factor_random = 2.0
    st.factor_random = 0.1 * nf
    return pl


def neumatico(n, loc, m):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.1, major_segments=40, minor_segments=14,
                                     location=loc)
    t = bpy.context.active_object
    t.name = n
    t.scale = (1, 1, 0.95)
    bpy.ops.object.shade_smooth()
    t.data.materials.append(m)
    return t


def _mat_neumatico():
    m = bpy.data.materials.new("neumatico")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1)
    bs.inputs["Roughness"].default_value = 0.78
    tx = nt.nodes.new("ShaderNodeTexWave")                       # dibujo de la banda de rodadura
    tx.inputs["Scale"].default_value = 18.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    nt.links.new(tx.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


# ------------------------------------------------------------------ aspiradora robot gigante
def robot_aspiradora(n="robot"):
    r = bpy.data.objects.new(n, None)
    bpy.context.scene.collection.objects.link(r)
    negro = mat(n + "_negro", srgb(28, 30, 36), 0.3, coat=0.7)
    naranja = mat(n + "_naranja", srgb(255, 120, 20), 0.28, coat=0.8)
    gris = mat(n + "_gris", srgb(70, 72, 80), 0.45)
    cian = mat(n + "_led", srgb(0, 230, 255), 0.3, emit=12.0)
    rojo = mat(n + "_ledr", srgb(255, 30, 30), 0.3, emit=16.0)
    piezas = []
    bpy.ops.mesh.primitive_cylinder_add(radius=RR, depth=0.22, vertices=64, location=(0, 0, 0.13))
    piezas.append((bpy.context.active_object, negro, "cuerpo"))
    bpy.ops.mesh.primitive_cylinder_add(radius=RR - 0.05, depth=0.04, vertices=64, location=(0, 0, 0.255))
    piezas.append((bpy.context.active_object, naranja, "tapa"))
    bpy.ops.mesh.primitive_torus_add(major_radius=RR, minor_radius=0.045, major_segments=64, location=(0, 0, 0.1))
    piezas.append((bpy.context.active_object, gris, "parachoques"))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.013, major_segments=64, location=(0, 0, 0.278))
    piezas.append((bpy.context.active_object, cian, "led"))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.09, vertices=32, location=(0.45, 0, 0.32))
    piezas.append((bpy.context.active_object, gris, "torreta"))
    for o, m, nm in piezas:
        o.name = f"{n}_{nm}"
        o.data.materials.append(m)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth()
        o.parent = r
    sphere(f"{n}_ojo", (0.6, 0, 0.34), (0.03, 0.03, 0.03), rojo, r)
    cube(f"{n}_boca", (RR - 0.01, 0, 0.07), (0.03, 0.5, 0.03), mat(n + "_boca_m", srgb(5, 5, 6), 0.9), r)
    cepillos = []
    for i, sy in enumerate((-1, 1)):                            # cepillos laterales que giran
        c = bpy.data.objects.new(f"{n}_cepillo{i}", None)
        bpy.context.scene.collection.objects.link(c)
        c.location = (0.6, sy * 0.5, 0.025)
        c.parent = r
        for k in range(3):
            a = 2 * math.pi * k / 3
            limb(f"{n}_cerda{i}{k}", (0, 0, 0), (0.24 * math.cos(a), 0.24 * math.sin(a), -0.01), 0.008, gris, c,
                 r2=0.004, verts=8)
        cepillos.append(c)
    return r, cepillos


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """La aspiradora robot gigante cruza el campo con el Míster subido encima y deja un carril sin bolitas."""
    n = F(dur)
    ps = {k: crack(k) for k in ("cr7", "vini", "messi", "haaland")}
    mi = mister()
    estadio_lleno()
    yr = 1.0
    xr = lambda f: -2.6 + 5.6 * (f - 1) / max(1, n - 1)
    r, cep = robot_aspiradora()
    for f in range(1, n + 1):
        key(r, f, location=Vector((xr(f), yr, 0)), rotation_euler=(0, 0, 0))
        for i, c in enumerate(cep):
            key(c, f, rotation_euler=(0, 0, (1 if i else -1) * f * 0.9))
    # el Míster, de pie encima, señalando adelante
    mi.reposo(1)
    mi.expresion(1, "feliz")
    for f in range(1, n + 1, 2):
        mi.place((xr(f) - 0.15, yr, 0.275), 0.65, f)
    mi.pose(1, shoulders=((0.05, 0.3), (-1.45, -0.15)), elbows=(-0.3, -0.05), lean=-0.05)
    mi.mirar(1, 0.3, 0.0)
    vida(mi, dur, 860)
    # bolitas: zonas fijas a los lados del carril y franjas que desaparecen al pasar el robot
    bolitas("bol_fondo", -4.0, 4.0, yr + RR + 0.05, 4.6, seed=2)
    bolitas("bol_delante", -4.0, 4.0, -1.2, yr - RR - 0.05, seed=3)
    w = 0.25
    x = xr(1) + 0.3
    k = 0
    while x < 4.0:
        fr = bolitas(f"bol_franja{k}", x, x + w, yr - RR - 0.05, yr + RR + 0.05, seed=10 + k)
        fx = next((f for f in range(1, n + 1) if xr(f) >= x + w / 2), None)
        if fx is not None:                                        # se hunde bajo el césped cuando el robot la tapa
            key(fr, 1, location=Vector((0, 0, 0)))
            key(fr, max(1, fx - 1), location=Vector((0, 0, 0)))
            key(fr, fx, location=Vector((0, 0, -0.2)))
        x += w
        k += 1
    # bolitas que salen volando hacia la boca del robot
    rng = random.Random(7)
    proto = bpy.data.objects["bol_fondo_b"]
    for i in range(110):
        f0 = rng.randint(1, n - 6)
        x0 = xr(f0) + RR + rng.uniform(0.05, 0.5)
        y0 = yr + rng.uniform(-0.65, 0.65)
        o = bpy.data.objects.new(f"vuela{i}", proto.data)
        sc.collection.objects.link(o)
        p0 = Vector((x0, y0, 0.01))
        key(o, 1, location=p0, scale=(1, 1, 1))
        key(o, f0, location=p0, scale=(1, 1, 1))
        for j in range(1, 6):
            u = j / 5
            dest = Vector((xr(f0 + j) + RR - 0.02, yr + (y0 - yr) * 0.5, 0.07))
            q = p0.lerp(dest, u)
            q.z += 0.25 * math.sin(math.pi * u)
            key(o, f0 + j, location=q, scale=(1, 1, 1) if j < 5 else (0.001,) * 3)
    for j, (k_, x_, y_) in enumerate((("cr7", -1.45, 2.75), ("vini", -0.5, 2.9), ("messi", 0.5, 2.9),
                                       ("haaland", 1.45, 2.75))):
        p = ps[k_]
        p.place((x_, y_, 0), 0.0, 1)
        p.reposo(1)
        p.expresion(1, "sorpresa")
        p.mirar(1, 0.5, -0.25)                                    # siguen al robot con la mirada
        p.mirar(n, -0.5, -0.25)
        p.cabeza(1, 0.25, 0, 0)
        p.cabeza(n, -0.25, 0, 0)
        if j == 1:
            p.pose(F(0.8), shoulders=((-0.4, 0.7), (-0.4, -0.7)), elbows=(-1.0, -1.0))
        vida(p, dur, 870 + j)
    cm = camera(sc, "c1", 0, dur, (0.0, -1.7, 1.9), (0.5, -1.5, 1.85), (-0.6, 1.4, 0.35), (0.7, 1.4, 0.4), lens=20)
    mira = bpy.data.objects["c1_mira"]
    for f in range(1, n + 1):                                     # la cámara acompaña al robot (con paralaje)
        u = (f - 1) / max(1, n - 1)
        key(cm, f, location=Vector((0.55 * xr(f), -2.15 + 0.2 * u, 2.0 - 0.05 * u)))
        key(mira, f, location=Vector((0.85 * xr(f) + 0.2, 1.4, 0.75)))


def s_dato(sc, dur):
    """Torres de neumáticos que caen apilándose detrás de Haaland."""
    ha = crack("haaland")
    estadio_lleno()
    bolitas("bol_dato", -3.5, 3.5, -1.5, 4.5, seed=21)
    m = _mat_neumatico()
    cols = (-1.25, -0.42, 0.42, 1.25)
    alto = 13
    orden = [(c, h) for h in range(alto) for c in range(len(cols))]
    for i, (c, h) in enumerate(orden):
        x, y, z = cols[c], 2.35 + 0.05 * (c % 2), 0.1 + h * 0.19
        t = neumatico(f"neu{c}_{h}", (x, y, z + 3.5), m)
        fl = 6 + int(i * 1.15)
        key(t, 1, location=Vector((x, y, z + 3.5)), rotation_euler=(0, 0, 0.3 * c + h))
        key(t, fl - 6, location=Vector((x, y, z + 3.5)), rotation_euler=(0, 0, 0.3 * c + h))
        for j in range(1, 7):                                    # cae con gravedad
            u = j / 6
            key(t, fl - 6 + j, location=Vector((x, y, z + 3.5 * (1 - u * u))))
        key(t, fl + 1, location=Vector((x, y, z - 0.015)), scale=(1.03, 1.03, 0.85))
        key(t, fl + 3, location=Vector((x, y, z)), scale=(1, 1, 0.95))
    ha.place((0.05, 1.15, 0), 0.0, 1)
    ha.reposo(1)
    ha.expresion(1, "neutral")
    ha.mirar(1, 0, 0.2)
    ha.cabeza(F(1.2), 0, 0.35, 0)
    ha.mirar(F(1.2), 0, 0.5)
    ha.expresion(F(1.3), "sorpresa")
    ha.pose(F(2.0), shoulders=((-0.2, 0.5), (-0.2, -0.5)), elbows=(-0.8, -0.8), lean=-0.12)
    rotulo("txt_dato", "DATO REAL\n100 t = 22.000\nNEUMÁTICOS", (0.0, 1.2, 3.0), F(2.2), size=0.24,
           col=(255, 210, 0))
    vida(ha, dur, 880)
    camera(sc, "c1", 0, dur, (0.35, -2.5, 0.85), (0.25, -2.2, 0.95), (0.0, 1.8, 1.6), (0.0, 1.8, 1.9), lens=20)


def s_sin(sc, dur):
    """Sin relleno la fibra está tumbada y el suelo es duro: Cristiano cae de un salto y se resiente."""
    cr = crack("cr7")
    estadio_lleno()
    hierba_tumbada((0, 1.2), (9, 9))
    fs, fp, fl = F(0.95), F(1.25), F(1.6)                        # despega, pico, aterriza
    a, b = Vector((1.6, 1.6, 0)), Vector((0.1, 1.2, 0))
    yaw = -1.31                                                   # corre hacia −x (de cara: sin θ, −cos θ)
    cr.place(tuple(a), yaw, 1)
    cr.reposo(1)
    cr.expresion(1, "feliz")
    cr.correr(F(0.05), fs - 2, tuple(a), (0.5, 1.3, 0), yaw=yaw, pasos_s=2.6)
    # sin tobillo, la bota gira con la espinilla: espinilla vertical (rodilla = −cadera) para no clavar la puntera
    cr.pose(fs, hips=(-0.4, -0.4), knees=(0.4, 0.4), shoulders=((0.3, 0.3), (0.3, -0.3)), elbows=(-0.5, -0.5),
            lean=0.25, pelvis_z=-0.024)
    for f in range(fs, fl + 1):                                  # salto de celebración con media vuelta
        u = (f - fs) / (fl - fs)
        q = Vector((0.5, 1.3, 0)).lerp(b, u)
        q.z = 0.55 * 4 * u * (1 - u)
        cr.place(tuple(q), yaw * (1 - u), f)                    # gira en el aire y cae de cara a cámara
    cr.pose(fp, hips=(0.1, 0.1), knees=(0.3, 0.3), shoulders=((-0.2, 1.3), (-0.2, -1.3)), elbows=(-0.2, -0.2),
            lean=-0.15)
    cr.pose(fl, hips=(-0.7, -0.7), knees=(0.7, 0.7), shoulders=((-0.5, 0.9), (-0.5, -0.9)), elbows=(-0.6, -0.6),
            lean=0.35, pelvis_z=-0.071)                          # botas justo en el suelo: ni flota ni se hunde
    cr.expresion(fl, "dolor")
    cr.mirar(fl, 0, -0.3)
    for i, f in enumerate(range(fl + 6, F(dur), 5)):              # sacude las piernas: el golpe ha dolido
        cr.place((b.x, b.y, 0), 0.0, f)
        cr.pose(f, hips=((-0.5, 0.0) if i % 2 else (0.0, -0.5)), knees=((0.9, 0.05) if i % 2 else (0.05, 0.9)),
                shoulders=((-0.3, 0.8), (-0.3, -0.8)), elbows=(-0.7, -0.7), lean=0.1)
    vida(cr, dur, 890, skip=((0, dur),))
    cm = camera(sc, "c1", 0, dur, (0.75, -1.8, 0.95), (0.55, -1.55, 1.0), (0.3, 1.2, 0.75), (0.1, 1.2, 1.1),
                lens=20)
    mira = bpy.data.objects["c1_mira"]                            # la cámara sube con el salto: la cabeza no se sale
    key(mira, fs - 4, location=Vector((0.4, 1.25, 0.9)))
    key(mira, fp, location=Vector((0.3, 1.22, 1.4)))
    key(mira, fl + 4, location=Vector((0.12, 1.2, 1.05)))
    sacudida(cm, fl, 0.035, 7)


def s_vini(sc, dur):
    """Vinicius celebra deslizándose de rodillas... y sin relleno se frena en seco."""
    vi = crack("vini")
    estadio_lleno()
    hierba_tumbada((0, 1.5), (9, 9))
    a, b = (0.15, 3.6, 0), (0.05, 1.75, 0)
    fd, fs = F(0.62), F(0.9)                                      # empieza a deslizar, se frena en seco
    vi.place(a, 0.0, 1)
    vi.reposo(1)
    vi.expresion(1, "feliz")
    vi.correr(1, fd, a, b, yaw=0.0, pasos_s=3.0)
    # de rodillas: pose buscada para que las rodillas toquen el césped y las botas queden por encima
    rod = dict(hips=(0.3, 0.3), knees=(2.1, 2.1), shoulders=((-0.3, 1.3), (-0.3, -1.3)), elbows=(-0.2, -0.2))
    vi.pose(fd + 1, lean=-0.1, pelvis_z=-0.1, **rod)              # se deja caer de rodillas (pies atrás, en el aire)
    vi.pose(fd + 3, lean=-0.25, pelvis_z=-0.26, **rod)
    vi.place((b[0], b[1] - 0.12, 0), 0.0, fs)
    vi.place((b[0], b[1] - 0.13, 0), 0.0, F(dur))
    vi.pose(fs, lean=0.3, pelvis_z=-0.26, **rod)                  # el frenazo le lanza hacia delante
    vi.pose(fs + 4, lean=-0.05, pelvis_z=-0.26, **rod)
    vi.expresion(fs, "dolor")
    vi.pose(fs + 10, lean=0.15, pelvis_z=-0.26, hips=(0.3, 0.3), knees=(2.1, 2.1),
            shoulders=((-0.6, 0.5), (-0.6, -0.5)), elbows=(-1.3, -1.3))
    vi.mirar(fs + 10, 0, -0.45)
    vida(vi, dur, 900, skip=((0, dur),))
    cm = camera(sc, "c1", 0, dur, (0.5, -1.25, 0.9), (0.45, -1.05, 0.8), (0.1, 2.4, 0.8), (0.05, 1.7, 0.5),
                lens=22)
    sacudida(cm, fs, 0.03, 6)


def s_ley(sc, dur):
    """Señal de prohibido sobre un montón de bolitas («desde 2031») y llueven corcho y cocos."""
    me, ha = crack("messi"), crack("haaland")
    estadio_lleno()
    bolitas("bol_ley", -3.5, 3.5, -1.5, 4.5, seed=31)
    # montón de bolitas
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=48, ring_count=24, location=(0, 1.7, 0))
    mo = bpy.context.active_object
    mo.name = "monton"
    mo.scale = (1, 1, 0.55)
    bpy.ops.object.shade_smooth()
    mo.data.materials.append(_granos("monton_m"))
    # señal de prohibido (fondo blanco, aro y barra rojos) y cartel «PROHIBIDAS DESDE 2031»
    rojo = mat("prohibido_m", srgb(230, 20, 20), 0.35, emit=2.2)
    blanco = mat("prohibido_fondo", srgb(250, 250, 250), 0.4, emit=1.2)
    sg = bpy.data.objects.new("senal", None)
    sc.collection.objects.link(sg)
    sg.location = (0, 1.25, 2.75)
    piezas = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.44, depth=0.02, vertices=64, location=(0, 0.012, 0),
                                        rotation=(math.pi / 2, 0, 0))
    piezas.append((bpy.context.active_object, blanco, "senal_fondo"))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.44, minor_radius=0.06, major_segments=64, location=(0, 0, 0),
                                     rotation=(math.pi / 2, 0, 0))
    piezas.append((bpy.context.active_object, rojo, "senal_aro"))
    bpy.ops.mesh.primitive_cube_add(location=(0, -0.005, 0), rotation=(0, math.radians(-45), 0))
    piezas.append((bpy.context.active_object, rojo, "senal_barra"))
    for o, m, nm in piezas:
        o.name = nm
        o.data.materials.append(m)
        o.parent = sg                                           # relativo a la señal (sin inversa)
    bpy.data.objects["senal_barra"].scale = (0.42, 0.03, 0.055)
    fi = F(0.55)
    key(sg, 1, scale=(0.001,) * 3)
    key(sg, fi, scale=(0.001,) * 3)
    key(sg, fi + 4, scale=(1.2,) * 3)
    key(sg, fi + 7, scale=(1,) * 3)
    cartel = cube("cartel", (0, 1.0, 1.87), (0.55, 0.012, 0.22), rojo)
    t = rotulo("txt_ley", "PROHIBIDAS\nDESDE 2031", (0, 0.978, 1.87), fi + 6, size=0.15, col=(255, 255, 255))
    t.data.materials[0] = mat("txt_ley_blanco", srgb(255, 255, 255), 0.3, emit=3.0)
    key(cartel, 1, scale=(0.0001,) * 3)
    key(cartel, fi + 5, scale=(0.0001,) * 3)
    key(cartel, fi + 10, scale=(0.63, 0.012, 0.25))
    key(cartel, fi + 13, scale=(0.55, 0.012, 0.22))
    # llueven corcho y cocos (lejos de las cabezas)
    rng = random.Random(5)
    fc = F(dur * 0.62)
    corcho = mat("corcho", srgb(196, 150, 96), 0.85)
    for i in range(36):
        x, y = rng.choice((-1, 1)) * rng.uniform(1.55, 2.4), rng.uniform(0.3, 3.2)   # ni personajes ni montón
        o = cube(f"corcho{i}", (x, y, 6.0), (0.04, 0.03, 0.03), corcho)
        f0 = fc + rng.randint(-4, 10)
        key(o, 1, location=Vector((x, y, 6.0)), scale=(0.0001,) * 3)
        key(o, f0 - 1, location=Vector((x, y, 6.0)), scale=(0.0001,) * 3)
        key(o, f0, location=Vector((x, y, 6.0)), scale=(0.04, 0.03, 0.03))
        key(o, f0 + 11, location=Vector((x, y, 0.03)), rotation_euler=(rng.uniform(0, 6), rng.uniform(0, 6), 0))
    coco_m = _coco_m()
    for i, (x, y) in enumerate(((-2.0, 2.6), (0.55, 0.6), (2.1, 2.2))):
        o = sphere(f"coco{i}", (x, y, 6.0), (0.11, 0.11, 0.12), coco_m)
        f0 = fc + 3 * i
        key(o, 1, location=Vector((x, y, 6.0)), scale=(0.0001,) * 3)
        key(o, f0 - 1, location=Vector((x, y, 6.0)), scale=(0.0001,) * 3)
        key(o, f0, location=Vector((x, y, 6.0)), scale=(0.11, 0.11, 0.12))
        for j in range(1, 11):                                    # cae y da dos botes
            u = j / 10
            key(o, f0 + j, location=Vector((x, y, 0.12 + 5.88 * (1 - u * u))))
        key(o, f0 + 15, location=Vector((x + 0.1, y, 0.45)))
        key(o, f0 + 20, location=Vector((x + 0.2, y, 0.12)))
        key(o, f0 + 23, location=Vector((x + 0.24, y, 0.2)))
        key(o, f0 + 26, location=Vector((x + 0.27, y, 0.12)))
    for j, (p, x, ex) in enumerate(((me, -1.0, "picaro"), (ha, 1.0, "sorpresa"))):
        p.place((x, 1.45, 0), 0.0, 1)
        p.reposo(1)
        p.expresion(1, "neutral")
        p.mirar(1, -0.4 * x, 0.1)                                  # miran la señal
        p.mirar(fi + 2, -0.3 * x, 0.45)
        p.expresion(fi + 3, ex)
        p.mirar(fc + 2, 0.0, 0.5)                                  # ¿qué cae del cielo?
        p.expresion(fc + 4, "sorpresa")
        p.pose(fc + 6, shoulders=((-0.4, 0.8), (-0.4, -0.8)), elbows=(-1.0, -1.0), lean=-0.1)
        vida(p, dur, 910 + j)
    camera(sc, "c1", 0, dur, (0.0, -2.2, 1.25), (0.1, -1.9, 1.3), (0.0, 1.6, 1.35), (0.0, 1.6, 1.25), lens=21)


def s_cierre(sc, dur):
    """Messi, descalzo de un pie, vuelca la bota: sale un chorro de bolitas que forma un montón."""
    me = crack("messi")
    estadio_lleno()
    bolitas("bol_cierre", -3.0, 3.0, -1.0, 4.5, seed=41)
    me.place((0.0, 1.0, 0), 0.25, 1)
    me.reposo(1)
    me.expresion(1, "picaro")
    me.pose(1, shoulders=((0.05, 0.15), (-1.25, -0.35)), elbows=(-0.2, -0.45))
    me.mirar(1, 0.25, -0.35)
    me.mirar(F(dur * 0.55), 0, 0)                                  # «dímelo en comentarios»
    me.expresion(F(dur * 0.55), "feliz")
    # pie derecho en calcetín; la bota, en la mano
    bota = bpy.data.objects["messi_botaR"]
    suela = bpy.data.objects["messi_suelaR"]
    cal = bota.copy()
    cal.data = bota.data.copy()
    cal.data.materials.clear()
    cal.data.materials.append(bpy.data.materials["messi_medias"] if "messi_medias" in bpy.data.materials
                              else mat("messi_calcetin", srgb(250, 250, 250), 0.8))
    cal.name = "messi_calcetinR"
    sc.collection.objects.link(cal)
    bota.hide_render = suela.hide_render = True
    sc.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    mano = bpy.data.objects["messi_manoR"].evaluated_get(dg).matrix_world.translation.copy()
    codo = bpy.data.objects["messi_codoR"]
    bm = mat("bota_mano_m", srgb(20, 20, 26), 0.25, coat=0.6)
    bt = sphere("bota_mano", tuple(mano + Vector((0, -0.02, -0.12))), (0.085, 0.16, 0.07), bm)
    bt.rotation_euler = (math.radians(70), 0, 0)                  # boca abajo: la abertura mira al suelo
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.08, location=tuple(mano + Vector((0, 0.02, -0.25))))
    cu = bpy.context.active_object
    cu.name = "bota_cana"
    cu.data.materials.append(bm)
    for o in (bt, cu):
        o.parent = codo
        o.matrix_parent_inverse = codo.matrix_world.inverted()
    sale = mano + Vector((0, 0.02, -0.3))
    # chorro de bolitas y montón que crece
    proto = bpy.data.objects["bol_cierre_b"]
    rng = random.Random(9)
    suelo = Vector((sale.x, sale.y, 0.0))
    n = F(dur)
    for i in range(260):                                          # chorro: bolitas algo más gordas para que se vean
        f0 = 4 + int(i * (n - 18) / 260)
        o = bpy.data.objects.new(f"cae{i}", proto.data)
        sc.collection.objects.link(o)
        o.scale = (2.0, 2.0, 2.0)
        dx, dy = rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03)
        key(o, 1, location=sale, scale=(0.001,) * 3)
        key(o, f0 - 1, location=sale, scale=(0.001,) * 3)
        caida = max(2, int(FPS * math.sqrt(2 * max(0.05, sale.z) / 9.81)))
        for j in range(0, caida + 1):
            u = j / caida
            q = sale + Vector((dx * u * 3, dy * u * 3, 0))
            q.z = sale.z - (sale.z - 0.03) * u * u
            key(o, f0 + j, location=q, scale=(2.0,) * 3)
        key(o, f0 + caida + 1, scale=(0.001,) * 3)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=40, ring_count=20, location=tuple(suelo))
    mo = bpy.context.active_object
    mo.name = "monton_bota"
    bpy.ops.object.shade_smooth()
    mo.data.materials.append(_granos("monton_bota_m"))
    for f in range(1, n + 1, 3):
        r = 0.02 + 0.2 * min(1.0, max(0.0, (f - 10) / (n - 10)))
        key(mo, f, scale=(r, r, r * 0.55))
    vida(me, dur, 920)
    camera(sc, "c1", 0, dur, (0.35, -1.5, 1.05), (0.25, -1.2, 1.0), (0.05, 1.0, 0.8), (0.05, 1.0, 0.7), lens=22)


def _granos(nombre):
    """Material de montón de granulado: negro mate con relieve de bolitas."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.009, 0.009, 0.011, 1)
    bs.inputs["Roughness"].default_value = 0.6
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 140.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.9
    nt.links.new(vo.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def _coco_m():
    m = bpy.data.materials.new("coco")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.16, 0.08, 0.03, 1)
    bs.inputs["Roughness"].default_value = 0.95
    nz = nt.nodes.new("ShaderNodeTexNoise")                      # fibra peluda
    nz.inputs["Scale"].default_value = 160.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.8
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


ESCENAS = {"gancho": s_gancho, "dato": s_dato, "sin": s_sin, "vini": s_vini, "ley": s_ley, "cierre": s_cierre}


def main():
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    C1.OUT = out
    os.makedirs(out, exist_ok=True)
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (576, 1024)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    if name in ("sin", "vini"):                     # ya ponen su propia fibra tumbada
        os.environ["B3D_SIN_HIERBA"] = "1"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    ESCENAS[name](sc, dur)
    print("HUNDIMIENTO", name, round(apoyar_pies(sc, 1, F(dur)), 3), flush=True)
    finalizar(sc, FPS, F(dur), rw, rh, 12, encuadre_auto=False)          # planos compuestos a mano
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
