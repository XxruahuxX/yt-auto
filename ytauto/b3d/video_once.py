"""«Once Messis contra once Cristianos»: dos equipos de clones.

Escenas: gancho (los dos ejércitos), tocan (los Messis se pasan el balón), falta (los once Cristianos la piden), siu (once saltos a la
vez), cielo (once Messis señalan arriba) y cierre (marcador 10-10; enlaza con el gancho).

Los clones son instancias de una colección: se anima un solo personaje y los demás lo repiten (`clonar`, `crear_clones`).

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_once SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_once --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/195_once_contra_once.yaml. Los tiempos de cada palabra están en T."""
from __future__ import annotations

import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None

# segundos dentro de la escena en que empieza cada palabra clave (Whisper + 0,15)
T = {
    "gancho": dict(once=0.15, messis=0.39, contra=0.91, cristianos=1.53, quien=2.39, gana=2.57),
    "tocan": dict(messis=0.43, tocan=0.79, tocan2=1.43, tocan3=1.99),
    "falta": dict(cristianos=0.41, once=1.33, piden=1.55, falta=1.99),
    "siu": dict(gol=0.15, cristiano=0.63, once=1.31, siu=1.59, vez=2.53),
    "cielo": dict(gol=0.15, messi=0.61, once=1.07, dedos=1.31, cielo=1.81),
    "cierre": dict(diez=0.53, diez2=0.93, quien=1.33, ultimo=1.81),
}

# planos a mano: [(desde, hasta, tipo, personaje)] en segundos; lo que falta, el de la escena (direccion.py)
TOMAS = {"tocan": [(1.40, 2.05, "corto", "cr7")]}

if bpy is not None:
    from . import fondos, video_goles as vg
    from .core import cube, key, limb, sphere
    from .escenario import balon
    from .pulido import finalizar
    from .unpais_arreglos import _planos
    from .video_dieces import campo, messi
    from .video_iberia import _mat, cristiano, de_pie, numero
    from .video_maldicion import confeti_desde, temblor
    from .video_penalti import FPS, F
    from .video_siu import clavado, piernas, polvo, siu

OUT = "/tmp"
Y = -6.0
JARRAS = dict(shoulders=((0.25, 0.75), (0.25, -0.75)), elbows=(-1.5, -1.5))
CLONES: list = []                        # (personaje, sitio del original, sitios de las copias)


def _set_out(o):
    global OUT
    OUT = o
    vg._set_out(o)


# ------------------------------------------------------------------ clones
def clonar(p, q0, sitios):
    """Apunta copias de p. `sitios`: [(x, y, giro)]. Se crean al final, cuando el estilo ya ha retocado al original."""
    CLONES.append((p, Vector(q0), sitios))


def crear_clones(sc):
    for i, (p, q0, sitios) in enumerate(CLONES):
        col = bpy.data.collections.new(f"clon{i}")
        for o in [p.root, *p.root.children_recursive]:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
            fondos.enlaza(o)                                         # al sacarlo de sus colecciones perdía la luz de borde
        sc.collection.children.link(col)
        col.instance_offset = q0
        for k, (x, y, g) in enumerate(sitios):
            e = bpy.data.objects.new(f"clon{i}_{k}", None)
            e.instance_type, e.instance_collection = "COLLECTION", col
            e.location, e.rotation_euler = (x, y, q0.z), (0, 0, g)
            sc.collection.objects.link(e)
            fondos.enlaza(e)


# once en tres filas, para verlos a todos de frente
EQUIPO = ((0.0, 0.0), (0.92, -0.1), (-0.92, -0.1), (0.46, -1.0), (-0.46, -1.0), (1.4, -1.05), (-1.4, -1.05), (0.0, -1.95), (0.95, -2.0), (-0.95, -2.0), (1.9, -2.05))


def equipo(p):
    clonar(p, (0, Y, 0), [(x, Y + y, 0.0) for x, y in EQUIPO[1:]])


def _ejercitos(n, saltos_m, saltos_c):
    """Capitanes en el centro, de perfil, y diez clones detrás de cada uno. saltos_*: fotogramas en que saltan los clones."""
    a, b = messi(), cristiano()
    for p, s in ((a, 1), (b, -1)):
        de_pie(p, (0.56 * s, Y + 0.7, 0), math.pi + 0.6 * s)
        p.pose(1, lean=0.12, **JARRAS)
        p.expresion(1, "enfadado")
        p.cabeza(1, 0.4 * s, 0.05)
        for i, f in enumerate(range(1, n + 8, 8)):                   # se empujan con la mirada
            key(p.root, f, location=(0.56 * s - 0.05 * s * (i % 2), Y + 0.7, 0))
    tropas = []
    for quien, s, saltos in ((messi, 1, saltos_m), (cristiano, -1, saltos_c)):
        p = quien()
        p.n = p.n + "_t"
        q = Vector((0.75 * s, Y - 0.75, 0))
        de_pie(p, q, math.pi + 0.35 * s)
        p.expresion(1, "enfadado")
        p.pose(1, **JARRAS)
        for f in saltos:
            for df, z, sh in ((0, 0.0, None), (3, 0.0, -0.4), (7, 0.28, -2.7), (11, 0.0, -2.4), (16, 0.0, None)):
                key(p.root, f + df, location=q + Vector((0, 0, z)))
                if sh is None:
                    p.pose(f + df, **JARRAS)
                else:
                    p.pose(f + df, shoulders=((0.25, 0.75), (sh, -0.3)) if s < 0 else ((sh, 0.3), (0.25, -0.75)), elbows=(-1.5, -0.3) if s < 0 else (-0.3, -1.5), hips=(-0.3, -0.3) if z == 0.0 else (0, 0), knees=(0.6, 0.6) if z == 0.0 else (0.1, 0.1), pelvis_z=-0.06 if z == 0.0 else 0.0)
            p.expresion(f + 3, "grito")
        clonar(p, q, [(s * x, Y + y, 0.0) for x, y in ((1.6, -0.85), (2.45, -0.95), (0.42, -1.75), (1.25, -1.8), (2.1, -1.85), (0.75, -2.7), (1.6, -2.75), (2.45, -2.8), (1.2, -3.7))])
        tropas.append(p)
    return a, b, tropas


# ------------------------------------------------------------------ escenas
def s_gancho(sc, dur):
    """Cada equipo salta cuando lo nombran; al final los capitanes miran a la cámara."""
    t = T["gancho"]
    n = F(dur)
    a, b, _ = _ejercitos(n, (max(2, F(t["messis"]) - 5),), (F(t["cristianos"]) - 5,))
    fq = F(t["quien"])
    for p, s in ((a, 1), (b, -1)):
        p.cabeza(fq - 2, 0.4 * s, 0.05)
        p.cabeza(fq + 4, -0.5 * s, 0.0)
        p.expresion(fq + 3, "picaro")
    campo(brazos=1.2)
    _planos(sc, [(28, [(1, (0.25, -0.5, 3.5), (0.1, Y - 0.6, 1.0)), (F(t["cristianos"]), (-0.15, 0.1, 3.8), (-0.05, Y - 0.8, 1.0)), (n, (0.0, -0.4, 3.4), (0.0, Y - 0.6, 1.05))])])


def s_tocan(sc, dur):
    """Arco de Messis; el balón va de uno a otro cada vez más deprisa. Dos Cristianos sentados lo siguen con la cabeza."""
    t = T["tocan"]
    n = F(dur)
    arco = [(2.1 * math.sin(math.radians(a)), Y + 0.2 - 2.0 * math.cos(math.radians(a))) for a in (-72, -48, -24, 0, 24, 48, 72)]
    m = messi()
    q0 = (*arco[3], 0)
    de_pie(m, q0, math.pi)
    m.expresion(1, "feliz")
    # pases
    orden = (0, 4, 1, 6, 2, 5, 0, 3, 6, 1, 5, 2, 4, 0, 6, 3)
    fs, f = [1], 1
    for k in range(len(orden) - 1):
        f += max(5, 9 - k)
        fs.append(f)
    b = balon((0, 0, 0), 0.17)
    b.name = "pelota"
    pos = []
    for i in orden:
        x, y = arco[i]
        g = math.atan2(-x, y - (Y + 0.9))
        pos.append(Vector((x * 0.8, y + 0.5, 0.17)))
    for k in range(len(orden) - 1):
        for j in range(fs[k], fs[k + 1]):
            u = (j - fs[k]) / (fs[k + 1] - fs[k])
            key(b, j, location=pos[k].lerp(pos[k + 1], u) + Vector((0, 0, 1.0 * u * (1 - u))), rotation_euler=(-0.5 * j, 0.3 * j, 0))
    for k, f in enumerate(fs):                                       # todos golpean a la vez
        if f > n + 8:
            break
        if f > 3:
            m.pose(f - 2, hips=(0.4, 0.0), knees=(0.6, 0.1), shoulders=((0.3, 0.5), (-0.3, -0.5)), elbows=(-0.6, -0.6))
        m.pose(f + 1, hips=(-0.55, 0.0), knees=(0.15, 0.1), shoulders=((-0.3, 0.5), (0.3, -0.5)), elbows=(-0.6, -0.6))
        i = orden[min(k + 1, len(orden) - 1)]
        m.cabeza(f + 2, -0.45 * (1 if arco[i][0] > 0 else -1), 0.15)
    clonar(m, q0, [(x, y, math.atan2(x, 2.6)) for i, (x, y) in enumerate(arco) if i != 3])
    c = cristiano()
    qc = Vector((1.0, Y + 0.95, -0.5))
    c.place(tuple(qc), math.pi, 1)
    c.pose(1, hips=(-1.5, -1.5), knees=(0.15, 0.15), shoulders=((0.5, 0.35), (0.5, -0.35)), elbows=(-0.1, -0.1), lean=-0.12)
    piernas(c, 1, 0.22)
    c.expresion(1, "triste")
    c.expresion(F(t["tocan3"]), "dolor")
    for k, f in enumerate(fs):
        if f > n + 8:
            break
        c.cabeza(f + 2, -0.75 * max(-1.0, min(1.0, pos[min(k + 1, len(pos) - 1)].x / 1.2)), -0.1)
    clonar(c, qc, [(-1.0, Y + 0.95, 0.0)])
    campo()
    _planos(sc, [(28, [(1, (0.0, 0.5, 3.4), (0.0, Y - 0.4, 0.75)), (n, (0.0, 0.0, 3.2), (0.0, Y - 0.4, 0.75))])])


def s_falta(sc, dur):
    """Los once abren las piernas y soplan a la vez; en «los once», once manos arriba. Un solo balón."""
    t = T["falta"]
    n, fo = F(dur), F(t["once"])
    c = cristiano()
    q = (0, Y, 0)
    c.place(q, math.pi, 1)
    f0 = F(t["cristianos"])
    c.pose(1, **JARRAS)
    piernas(c, 1, 0.0)
    clavado(c, f0 + 1, 0.8)                                          # ¡pum!, piernas abiertas
    clavado(c, f0 + 6, 0.0)
    clavado(c, fo - 4, 0.0)
    c.expresion(1, "enfadado")
    c.expresion(fo, "grito")
    c.cabeza(1, 0.0, 0.0)
    c.cabeza(f0 + 8, 0.0, 0.3)                                       # mira el balón
    c.cabeza(fo - 3, 0.0, 0.3)
    c.cabeza(fo + 2, 0.0, 0.0)
    for i, f in enumerate(range(fo + 1, n + 8, 5)):                  # ¡yo, yo!
        z = 0.12 * (i % 2)
        key(c.root, f, location=(0, Y, z))
        c.pose(f, shoulders=((0.4, 0.62), (-2.75, 0.2 + 0.25 * (i % 2))), elbows=(-0.08, -0.15), lean=-0.05)
        piernas(c, f, 0.3)
    key(c.root, fo - 2, location=q)
    equipo(c)
    b = balon((0, 0, 0), 0.2)
    b.location = (0, Y + 1.5, 0.2)
    campo()
    cm = _planos(sc, [(28, [(1, (0.35, -1.2, 2.2), (0.1, Y - 0.2, 1.05)), (fo, (0.1, -0.3, 3.5), (0.0, Y - 0.6, 0.95)), (n, (0.0, -0.1, 3.7), (0.0, Y - 0.6, 0.95))])])
    temblor(cm, f0, 8, 0.04)


def s_siu(sc, dur):
    """Los once saltan, dan la vuelta y caen clavados: el campo tiembla."""
    t = T["siu"]
    n, f1 = F(dur), F(t["siu"]) + 4
    f0 = f1 - 15
    c = cristiano()
    q = (0, Y, 0)
    c.place(q, math.pi, 1)
    c.pose(1, shoulders=((-0.3, 2.3), (-0.3, -2.3)), elbows=(-0.3, -0.3))
    c.pose(max(2, f0 - 7), shoulders=((-0.3, 2.3), (-0.3, -2.3)), elbows=(-0.3, -0.3))
    c.expresion(1, "feliz")
    c.cabeza(1, 0.0, 0.0)
    siu(c, f0, f1, q, q, 0.95, vueltas=1, yaw0=math.pi)
    equipo(c)
    for i, (x, y) in enumerate(EQUIPO[:7]):
        polvo((x, Y + y + 0.1, 0), f1, 7, 0.6, 3 + i)
    campo(brazos=1.9)
    cm = _planos(sc, [(28, [(1, (0.0, -0.4, 3.3), (0.0, Y - 0.6, 1.0)), (f0, (0.0, -0.2, 3.2), (0.0, Y - 0.6, 1.15)), (f1, (0.0, 0.1, 3.3), (0.0, Y - 0.6, 1.2)), (n, (0.0, -0.3, 3.2), (0.0, Y - 0.6, 1.0))])])
    temblor(cm, f1, 14, 0.13)


def dedo_espuma(p):
    """Mano gigante de espuma con el índice estirado, puesta en la derecha."""
    m = _mat("espuma", (36, 96, 214), 0.85, 0.0)
    for o in (sphere("esp_p", (0, 0, -0.12), (0.17, 0.09, 0.2), m, None, seg=32, rings=20), limb("esp_i", (0.04, 0, -0.2), (0.04, 0, -0.82), 0.078, m, None),
              limb("esp_g", (-0.12, 0, -0.12), (-0.25, 0, -0.32), 0.058, m, None)):
        o.parent = p.el["R"]
        o.location = o.location + Vector((0, 0, -0.52))


def s_cielo(sc, dur):
    """Los once miran arriba y señalan al cielo, cada uno con un dedo de espuma."""
    t = T["cielo"]
    n, fd = F(dur), F(t["dedos"]) - 3
    m = messi()
    dedo_espuma(m)
    q = (0, Y, 0)
    m.place(q, math.pi, 1)
    m.expresion(1, "feliz")
    m.cabeza(1, 0.0, 0.0)
    for i, f in enumerate(range(1, fd - 5, 5)):                      # botan abrazando el aire
        key(m.root, f, location=(0, Y, 0.16 * (i % 2)))
        m.pose(f, shoulders=((0.25, 0.75), (-2.7 - 0.25 * (i % 2), 0.16)), elbows=(-1.5, -0.1))
    key(m.root, fd - 3, location=q)
    m.pose(fd - 3, shoulders=((0.25, 0.75), (-0.9, 0.1)), elbows=(-1.5, -1.4), hips=(-0.25, -0.25), knees=(0.5, 0.5), pelvis_z=-0.05, lean=0.15)
    m.cabeza(fd - 3, 0.0, 0.25)
    m.pose(fd + 3, shoulders=((0.25, 0.75), (-3.0, 0.16)), elbows=(-1.5, -0.02), lean=-0.02)
    m.pose(n + 2, shoulders=((0.25, 0.75), (-3.0, 0.24)), elbows=(-1.5, -0.02), lean=-0.02)
    m.cabeza(fd + 3, 0.0, -0.3)
    m.cabeza(n + 2, 0.0, -0.35)
    m.expresion(fd + 2, "grito")
    m.expresion(fd + 12, "feliz")
    equipo(m)
    confeti_desde((0, Y - 0.2, 4.2), 2.2, 1.6, 140, fd, n + 20, 3)
    campo(brazos=1.9)
    _planos(sc, [(28, [(1, (0.0, -0.5, 3.0), (0.0, Y - 0.6, 1.05)), (fd, (0.0, -0.2, 3.0), (0.0, Y - 0.6, 1.2)), (n, (0.0, 0.1, 3.1), (0.0, Y - 0.6, 1.25))])])


def s_cierre(sc, dur):
    """Marcador 10-10 detrás de los capitanes; los equipos saltan y ellos acaban mirando a la cámara."""
    t = T["cierre"]
    n = F(dur)
    fq = F(t["ultimo"])
    a, b, _ = _ejercitos(n, (F(t["quien"]) - 4,), (F(t["quien"]) + 2,))
    for p, s in ((a, 1), (b, -1)):
        p.cabeza(fq - 2, 0.4 * s, 0.05)
        p.cabeza(fq + 4, -0.5 * s, 0.0)
        p.expresion(fq + 3, "picaro")
    yb, zb = Y - 0.35, 3.0
    neg = _mat("marc", (20, 24, 44), 0.4, 0.4)
    cube("marc", (0, yb, zb), (1.05, 0.08, 0.38), neg, bevel=0.05)
    for s in (-1, 1):
        cube(f"marc_p{s}", (0.8 * s, yb, 1.32), (0.04, 0.04, 1.32), neg)
    for i, (x, tx, col, f0) in enumerate(((0.55, "10", (150, 210, 250), F(t["diez"])), (0.0, "-", (255, 255, 255), 1), (-0.55, "10", (255, 80, 80), F(t["diez2"])))):
        o = numero(f"marc_n{i}", tx, (x, yb + 0.13, zb), 0.58, _mat(f"marc_t{i}", col, 0.4, 0.3))
        if i != 1:
            for f, e in ((1, 1.0), (f0, 1.0), (f0 + 3, 1.3), (f0 + 7, 1.0)):
                key(o, f, scale=(e,) * 3)
    campo(brazos=1.2)
    _planos(sc, [(28, [(1, (0.0, 0.0, 3.1), (0.0, Y - 0.6, 1.6)), (n, (0.0, -0.2, 3.3), (0.0, Y - 0.6, 1.55))])])


ESCENAS = {"gancho": s_gancho, "tocan": s_tocan, "falta": s_falta, "siu": s_siu, "cielo": s_cielo, "cierre": s_cierre}
ROTULOS = {
    "gancho": [("11 VS 11", "amarillo", 0.1, None)],
    "tocan": [("TOCAN, TOCAN, TOCAN…", "blanco", T["tocan"]["tocan"], None)],
    "falta": [("¡LA TIRO YO!", "rojo", T["falta"]["once"], None)],
    "siu": [("GOL DE CR7", "rojo", T["siu"]["gol"], T["siu"]["siu"] - 0.05), ("SIUUU x 11", "amarillo", T["siu"]["siu"], None)],
    "cielo": [("GOL DE MESSI", "amarillo", T["cielo"]["gol"], None)],
    "cierre": [("¿QUIÉN GANA?", "amarillo", T["cierre"]["quien"], None)],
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
    crear_clones(sc)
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
