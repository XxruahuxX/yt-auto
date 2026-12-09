"""«La verdad sobre los 1.000 goles de Pelé»: carrera de goles OFICIALES entre Romário, Pelé, Messi y Cristiano.

Mismo formato que el 099/102 (video_rioplata.py): cracks caricaturizados en un estadio, columnas que crecen con
los goles, la línea dorada de los 1.000 y una pregunta para comentar.

Escenas: gancho (los «1.000» de Pelé y Romário se caen), carrera (salen las cuatro columnas), romario (~750),
pele (757), messi (937), cristiano (988), meta (la línea de 1.000: le faltan 12) y cierre.

Caricaturas (parodia); sin escudos ni logos.

Uso: python -m ytauto.b3d.video_goles SALIDA_DIR ESCENA DURACION [ancho alto] [fotogramas]
     python -m ytauto.b3d.video_goles --rotulos SALIDA_DIR ESCENA
Guion y voz: guiones/103_mil_goles.yaml (tiempos medidos con Whisper; +0,15 s)."""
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
# Goles oficiales: Cristiano 988 (ESPN goal tracker), Messi 937, Pelé 757 (ESPN Stats & Info; él decía 1.283 con
# amistosos), Romário unos 750 según la fuente (celebró el «gol 1.000» en 2007 contando amistosos).
GOLES = {"romario": 750, "pele": 757, "messi": 937, "cr7": 988}
AMARILLO_B, AZUL_B, VERDE_B = (252, 214, 30), (20, 60, 160), (0, 140, 70)
ROJO_P, VERDE_P = (200, 16, 46), (0, 105, 62)
CELESTE = (120, 185, 235)
ORO = (242, 188, 58)
H = 0.0045                                  # metros por gol (988 → 4,45 m)
Y_COL = -6.0
Y_JUG = -5.35
CARRILES = {"romario": 1.5, "pele": 0.5, "messi": -0.5, "cr7": -1.5}     # +x sale a la izquierda en cámara
COLORES = {"romario": AMARILLO_B, "pele": AMARILLO_B, "messi": CELESTE, "cr7": ROJO_P}
HINCHAS = [AMARILLO_B, (245, 245, 250), CELESTE, ROJO_P, VERDE_B, (30, 40, 90)]
ASIENTOS = ((60, 70, 90), (210, 210, 215), (60, 70, 90))

if bpy is not None:
    from . import video_bernabeu as vb
    from . import video_iberia as vi
    from . import video_maldicion as vm
    from . import video_temblor as vt
    from .core import key
    from .famosos import CR7, MESSI
    from .personaje import Personaje
    from .pulido import finalizar
    from .video_iberia import _mat, de_pie, fiesta, numero, oro_m, yo
    from .video_maldicion import aparecer, confeti_desde, oculto, temblor
    from .video_penalti import FPS, F, vida
    from .video_temblor import _caja, _vacio, _alto, camara, jarras, manos_cabeza, mirar_a

OUT = "/tmp"


def _set_out(o):
    global OUT
    OUT = vt.OUT = vb.OUT = vm.OUT = vi.OUT = o


# ------------------------------------------------------------------ personajes
def _brasil(n, num, piel, alto):
    p = Personaje(n, kit=AMARILLO_B, num=num, pelo="rapado", pelo_col=(22, 16, 12), piel=piel, ojos=(46, 30, 20),
                  pantalon=AZUL_B, medias=(245, 245, 250), ribete=VERDE_B).build()
    return _alto(p, alto)


def pele():
    return _brasil("pele", "10", (108, 70, 46), 1.73)


def romario():
    return _brasil("romario", "11", (168, 116, 82), 1.67)


def messi():
    return _alto(MESSI("messi"), 1.70)


def cr7():
    return _alto(CR7("cr7"), 1.87)


CRACKS = {"romario": romario, "pele": pele, "messi": messi, "cr7": cr7}


def estadio(brazos=0.45, botes=((0.0, 99, 0.12),)):
    vt.estadio(HINCHAS, ASIENTOS, brazos=brazos, botes=list(botes))


def plantilla(quien=None, mira=(0.0, 0.0)):
    """Los cuatro cracks delante de sus carriles. Devuelve {clave: (personaje, loc, yaw)}."""
    out = {}
    for k in quien or CARRILES:
        p = CRACKS[k]()
        loc = Vector((CARRILES[k], Y_JUG, 0))
        y = mirar_a(loc, mira)
        de_pie(p, loc, y)
        out[k] = (p, loc, y)
    return out


# ------------------------------------------------------------------ columnas
def columna(k, claves, ancho=0.62):
    """Columna del carril k; claves [(fotograma, goles)] (crecimiento lineal entre claves)."""
    root = _vacio("col_" + k, (CARRILES[k], Y_COL, 0))
    m = _mat("col_" + k + "_m", COLORES[k], 0.35, 0.5)
    cu = _caja("col_" + k + "_caja", (0, 0, 0.5), (ancho, ancho, 1.0), m, root, bisel=0.02)
    for f, v in claves:
        h = max(v * H, 0.001)
        key(cu, f, scale=(1, 1, h), location=(0, 0, h / 2))
    cu["lineal"] = True
    # base blanca con el color del carril (para que se vea el carril aunque la columna esté a 0)
    _caja("col_" + k + "_base", (0, 0, 0.02), (ancho + 0.12, ancho + 0.12, 0.04), _mat("base_m", (245, 245, 248)),
          root)
    return root


def cifra(k, texto, f, goles, alto=0.55):
    n = numero("n_" + k, texto, (CARRILES[k], Y_COL, goles * H + 0.45), alto, oro_m())
    aparecer(n, f)
    return n


def linea_mil(f_in=None):
    """Cinta dorada a la altura de 1.000 goles, de lado a lado, con «1000» a la derecha."""
    z = 1000 * H
    m = oro_m()
    root = _vacio("mil")
    _caja("mil_cinta", (0, Y_COL, z), (4.3, 0.05, 0.05), m, root)
    for x in (2.2, -2.2):
        _caja(f"mil_poste{x}", (x, Y_COL, z / 2), (0.05, 0.05, z), _mat("poste_m", (245, 245, 248)), root)
    numero("mil_n", "1000", (2.2, Y_COL, z + 0.38), 0.45, m, parent=root)
    if f_in is not None:
        oculto(root, f_in)
        key(root, f_in, location=(0, 0, 0.6))
        key(root, f_in + 7, location=(0, 0, 0))
    return root


def tramos(*pares):
    return [(F(t), v) for t, v in pares]


def camara_carrera(sc, dur, z_mira=2.6, d=7.2, lens=24, z_cam=2.3):
    camara(sc, "c1", [(1, (0.0, Y_COL + d, z_cam), (0.0, Y_COL, z_mira)),
                      (F(dur), (0.0, Y_COL + d - 0.35, z_cam + 0.05), (0.0, Y_COL, z_mira + 0.05))], lens=lens)


# ------------------------------------------------------------------ escenas (tiempos: Whisper + 0,15)
def s_gancho(sc, dur):
    """Pelé y Romário con un «1000» dorado encima; en «trampa» los números se caen."""
    lp, lr = Vector((-0.55, -6.0, 0)), Vector((0.55, -6.0, 0))
    pe, ro = pele(), romario()
    de_pie(pe, lp, mirar_a(lp, (-0.2, 0.0)))
    de_pie(ro, lr, mirar_a(lr, (0.2, 0.0)))
    m = oro_m()
    nums = []
    for k, (p, l, t) in enumerate(((pe, lp, 0.15), (ro, lr, 0.47))):
        n = numero(f"mil{k}", "1000", (l.x, l.y, 2.55), 0.5, m)
        aparecer(n, F(t))
        key(n, F(1.69), location=(l.x, l.y, 2.55))
        key(n, F(1.85), location=(l.x, l.y, 2.75))
        key(n, F(2.05), location=(l.x, l.y, 2.55))
        key(n, F(3.1), location=(l.x, l.y, 2.55), rotation_euler=(math.pi / 2, 0, math.pi))
        sg = 1 if k else -1
        key(n, F(3.55), location=(l.x + 0.35 * sg, l.y + 0.2, 0.25),
            rotation_euler=(math.pi / 2 + 0.9, 0.4 * sg, math.pi + 0.6 * sg))
        nums.append(n)
        p.expresion(1, "feliz")
        yo(p, F(0.3 + 0.35 * k), "R" if k else "L")
        p.pose(F(1.6), shoulders=((-2.6, 0.5), (-2.6, -0.5)), elbows=(-0.2, -0.2))      # brazos arriba
        p.expresion(F(1.6), "grito")
        p.reposo(F(2.4))
        p.expresion(F(3.25), "sorpresa")
        manos_cabeza(p, F(3.4))
        vida(p, dur, 2001 + k)
    estadio(brazos=0.5, botes=[(1.6, 2.4, 0.15)])
    cm = camara(sc, "c1", [(1, (0.0, -2.2, 1.75), (0.0, -6.0, 1.7)),
                           (F(dur), (0.0, -2.6, 1.7), (0.0, -6.0, 1.55))], lens=30)
    temblor(cm, F(3.5), 8, 0.05, 3)


def s_carrera(sc, dur):
    """Salen las cuatro columnas (a cero) y en «empieza» empiezan a crecer a la vez."""
    f0 = F(2.13)
    for i, k in enumerate(CARRILES):
        columna(k, [(1, 0), (f0, 0), (F(dur) + 1, 260)])
    linea_mil()
    js = plantilla()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        oculto(p.root, F(0.15 + 0.22 * i))
        p.place(tuple(l), y, F(0.15 + 0.22 * i))
        aparecer(p.root, F(0.15 + 0.22 * i), p.root.scale[0])
        p.expresion(1, "picaro")
        jarras(p, F(0.9))
        p.pose(F(2.0), hips=(-0.2, -0.2), knees=(0.4, 0.4), shoulders=((-0.4, 0.3), (0.5, -0.3)),
               elbows=(-1.2, -1.2), lean=0.35, pelvis_z=-0.06)                 # posición de salida
        p.expresion(F(2.1), "grito")
        vida(p, dur, 2011 + i)
    estadio(brazos=0.4, botes=[(2.13, 99, 0.14)])
    camara_carrera(sc, dur, z_mira=2.4)


def _escena_tramo(sc, dur, v0, quien, t_para, v_para, v_fin_otros, z_mira, seed, cifras_previas=()):
    """Las columnas siguen creciendo desde v0; la de `quien` se para en v_para en t_para; las que ya se pararon
    (cifras_previas: [(k, valor, texto)]) se quedan quietas con su cifra."""
    paradas = {k: v for k, v, _ in cifras_previas}
    for k in CARRILES:
        if k in paradas:
            columna(k, [(1, paradas[k])])
        elif k == quien:
            columna(k, tramos((0.0, v0), (t_para, v_para)))
        else:
            columna(k, tramos((0.0, v0), (dur + 0.05, v_fin_otros)))
    for k, v, tx in cifras_previas:
        cifra(k, tx, -20, v)
    linea_mil()
    js = plantilla()
    for i, (k, (p, l, y)) in enumerate(js.items()):
        p.expresion(1, "feliz" if k not in paradas else "triste")
        jarras(p, F(0.3))
        p.cabeza(1, 0.0, 0.25, 0.0)
        vida(p, dur, seed + i)
    return js


def s_romario(sc, dur):
    js = _escena_tramo(sc, dur, 260, "romario", 1.39, 750, 790, 1.5, 2021)
    cifra("romario", "~750", F(1.39), 750)
    p = js["romario"][0]
    p.expresion(F(1.45), "triste")
    p.reposo(F(1.5))
    p.cabeza(F(1.6), 0.0, -0.3, 0.0)
    estadio(brazos=0.4)
    camara_carrera(sc, dur, z_mira=2.6)


def s_pele(sc, dur):
    js = _escena_tramo(sc, dur, 750, "pele", 0.85, 757, 830, 1.7, 2031,
                       cifras_previas=[("romario", 750, "~750")])
    cifra("pele", "757", F(0.85), 757)
    p = js["pele"][0]
    p.expresion(F(0.9), "picaro")
    # «sus mil incluían amistosos»: aparece un «1000» encima que se tacha (cae al suelo)
    n = numero("pele_mil", "1000", (CARRILES["pele"], Y_COL + 0.3, 757 * H + 1.0), 0.34,
               _mat("gris_m", (200, 200, 205), 0.4, 0.2))
    aparecer(n, F(2.37))
    raya = _caja("pele_raya", (CARRILES["pele"], Y_COL + 0.42, 757 * H + 1.0), (0.9, 0.04, 0.07),
                 _mat("raya_m", (230, 40, 40), 0.4, 0.3))
    oculto(raya, F(3.2))
    key(raya, F(3.2), location=(CARRILES["pele"], Y_COL + 0.42, 757 * H + 1.0), rotation_euler=(0, 0.25, 0))
    p.expresion(F(3.25), "sorpresa", 0.7)
    encog = p.pose
    encog(F(3.25), shoulders=((-0.5, 0.5), (-0.5, -0.5)), elbows=(-1.4, -1.4))
    estadio(brazos=0.4)
    camara_carrera(sc, dur, z_mira=2.7)


def s_messi(sc, dur):
    js = _escena_tramo(sc, dur, 830, "messi", 2.25, 937, 945, 2.1, 2041,
                       cifras_previas=[("romario", 750, "~750"), ("pele", 757, "757")])
    cifra("messi", "937", F(2.25), 937)
    p, l, y = js["messi"]
    p.expresion(F(0.2), "picaro")
    p.expresion(F(2.3), "grito")
    fiesta(p, F(2.3), F(dur) + 4, l, y, 0.14)
    for k in ("romario", "pele"):
        q = js[k][0]
        q.cabeza(F(0.9), -0.5, 0.2, 0.0)            # miran cómo los adelanta
    estadio(brazos=0.5, botes=[(2.3, 99, 0.16)])
    camara_carrera(sc, dur, z_mira=2.9, d=7.0)


def s_cristiano(sc, dur):
    js = _escena_tramo(sc, dur, 945, "cr7", 1.75, 988, 988, 2.3, 2051,
                       cifras_previas=[("romario", 750, "~750"), ("pele", 757, "757"), ("messi", 937, "937")])
    cifra("cr7", "988", F(1.75), 988, alto=0.5)
    co = vi.corona("corona", (CARRILES["cr7"], Y_COL, 988 * H + 0.95), 0.9)
    aparecer(co, F(1.85), 0.9)
    p, l, y = js["cr7"]
    p.expresion(F(1.1), "picaro")
    p.expresion(F(1.8), "grito")
    fiesta(p, F(1.8), F(dur) + 4, l, y, 0.16)
    js["messi"][0].expresion(F(1.9), "sorpresa", 0.6)
    confeti_desde((CARRILES["cr7"], Y_COL, 0), 1.5, 4.0, 120, F(1.8), F(dur) + 24, 151)
    estadio(brazos=0.55, botes=[(1.8, 99, 0.2)])
    cm = camara(sc, "c1", [(1, (-0.6, Y_COL + 6.4, 2.6), (-0.8, Y_COL, 3.0)),
                           (F(dur), (-0.9, Y_COL + 5.4, 2.8), (-1.2, Y_COL, 3.4))], lens=24)
    temblor(cm, F(1.8), 8, 0.04, 5)


def s_meta(sc, dur):
    """La línea de los 1.000 brilla y una llave dorada marca los 12 que faltan."""
    previas = [("romario", 750, "~750"), ("pele", 757, "757"), ("messi", 937, "937"), ("cr7", 988, "988")]
    for k, v, _ in previas:
        columna(k, [(1, v)])
    for k, v, tx in previas:
        if k != "cr7":
            cifra(k, tx, -20, v)
    mil = linea_mil()
    key(mil, F(1.57), scale=(1, 1, 1))
    key(mil, F(1.75), scale=(1, 1.0, 1.0), location=(0, 0, 0.05))
    key(mil, F(1.95), location=(0, 0, 0))
    # hueco entre 988 y 1000, con flechas y un «12»
    x = CARRILES["cr7"]
    z0, z1 = 988 * H, 1000 * H
    roja = _mat("hueco_m", (240, 60, 60), 0.4, 0.3)
    hueco = _caja("hueco", (x, Y_COL + 0.33, (z0 + z1) / 2), (0.7, 0.03, z1 - z0), roja)
    oculto(hueco, F(1.03))
    key(hueco, F(1.03), location=(x, Y_COL + 0.33, (z0 + z1) / 2))
    n12 = numero("n12", "12", (x - 0.62, Y_COL + 0.35, (z0 + z1) / 2), 0.3, roja)
    aparecer(n12, F(1.03))
    js = plantilla(["messi", "cr7"])
    p, l, y = js["cr7"]
    p.expresion(1, "picaro")
    p.cabeza(F(0.4), 0.0, 0.45, 0.0)
    p.mirar(F(0.4), 0.0, 0.4)
    p.pose(F(1.6), shoulders=((0.05, 0.12), (-2.7, -0.3)), elbows=(-0.2, -0.1))        # señala arriba
    vida(p, dur, 2061)
    q = js["messi"][0]
    q.expresion(1, "picaro")
    jarras(q, F(0.4))
    q.cabeza(F(1.2), -0.4, 0.3, 0.0)
    vida(q, dur, 2062)
    estadio(brazos=0.4)
    camara(sc, "c1", [(1, (-1.0, Y_COL + 4.6, 3.5), (-1.4, Y_COL, 4.0)),
                      (F(dur), (-1.3, Y_COL + 3.0, 4.55), (-1.6, Y_COL, 4.42))], lens=30)


def s_cierre(sc, dur):
    """Cristiano mira la línea de los 1.000; sale un «?» enorme."""
    columna("cr7", [(1, 988)])
    linea_mil()
    js = plantilla(["cr7"], mira=(-1.5, 0.0))
    p, l, y = js["cr7"]
    p.expresion(1, "picaro")
    p.cabeza(1, 0.0, 0.3, 0.0)
    p.mirar(1, 0.0, 0.35)
    p.cabeza(F(0.6), 0.0, 0.0, 0.0)
    p.mirar(F(0.6), 0.0, 0.0)
    jarras(p, F(0.6))
    p.expresion(F(1.13), "feliz")
    yo(p, F(1.15), "R")
    q = numero("interroga", "?", (-0.55, Y_COL + 0.4, 2.1), 1.1, oro_m())
    aparecer(q, F(0.55))
    for f in range(F(0.55) + 8, F(dur) + 2, 4):
        key(q, f, location=(-0.55, Y_COL + 0.4, 2.1 + 0.05 * math.sin(f / 5)), rotation_euler=(
            math.pi / 2, 0, math.pi + 0.25 * math.sin(f / 7)))
    vida(p, dur, 2071)
    estadio(brazos=0.45, botes=[(0.0, 99, 0.1)])
    camara(sc, "c1", [(1, (-1.0, Y_COL + 3.6, 1.8), (-1.0, Y_COL, 1.9)),
                      (F(dur), (-1.0, Y_COL + 3.3, 1.85), (-1.0, Y_COL, 1.95))], lens=28)


ESCENAS = {"gancho": s_gancho, "carrera": s_carrera, "romario": s_romario, "pele": s_pele, "messi": s_messi,
           "cristiano": s_cristiano, "meta": s_meta, "cierre": s_cierre}

ROTULOS = {
    "gancho": [("¿1.000 GOLES?", "amarillo", 1.6, 3.2), ("TRAMPA", "rojo", 3.25, None)],
    "carrera": [("SOLO OFICIALES", "blanco", 0.9, 2.05), ("¡YA!", "amarillo", 2.1, None)],
    "romario": [("ROMÁRIO: ~750", "amarillo", 1.35, None)],
    "pele": [("PELÉ: 757", "amarillo", 0.8, 2.3), ("1.000 = AMISTOSOS", "rojo", 2.35, None)],
    "messi": [("MESSI: 937", "blanco", 2.2, None)],
    "cristiano": [("CRISTIANO: 988", "amarillo", 1.7, None)],
    "meta": [("FALTAN 12", "rojo", 1.0, None)],
    "cierre": [("¿LLEGARÁ A 1.000?", "amarillo", 0.15, None)],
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
