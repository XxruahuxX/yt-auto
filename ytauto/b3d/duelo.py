"""Motor de los «duelos de cifras» (197 en adelante): dos rivales, un marcador doble siempre visible, cifras que
cuentan y un corte de plano por segundo. Cada vídeo pone su escenario y sus planos en video_up<NUM>.py.

Dos partes:
- 3D (dentro de Blender): `Escena` guarda marcador, cifras, chapas y efectos, monta la cámara plano a plano siguiendo a
  un objeto y deja todo lo 2D en SALIDA/meta/<escena>.json (con la posición en pantalla de cada chapa).
- 2D (Python normal): `rotular(SALIDA, escena)` lee crudo/x_3d_<escena> y escribe x_3d_<escena> con los rótulos, así se
  puede cambiar un texto sin volver a renderizar.

Uso desde video_up<NUM>.py:  duelo.main(ESCENAS, sys.argv)"""
from __future__ import annotations

import json
import math
import os
import random
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None
if "--rotulos" in sys.argv:        # solo dibuja encima de los fotogramas: con Blender cargado, los procesos hijos se quedaban colgados en la nube
    bpy = None

FPS = 30
W, H = 1080, 1920


def fr(t):
    return int(round(1 + t * FPS))


def sin_cortos(tomas, dur, minimo=.3):
    """Quita los planos que durarían menos de `minimo` segundos: al medir la voz real, dos palabras pueden quedar pegadas."""
    fuera = [tomas[0]]
    for tm in tomas[1:]:
        while len(fuera) > 1 and tm["t"] - fuera[-1]["t"] < minimo:
            fuera.pop()
        if tm["t"] - fuera[-1]["t"] >= minimo:
            fuera.append(tm)
    while len(fuera) > 1 and dur - fuera[-1]["t"] < minimo:
        fuera.pop()
    return fuera


def valor(claves, t):
    """Contador por tramos [(t, v)] con entrada y salida suaves."""
    if t <= claves[0][0]:
        return claves[0][1]
    for (t0, v0), (t1, v1) in zip(claves, claves[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return claves[-1][1]


# ================================================================== 3D
if bpy is not None:
    from .core import key, mat, smooth, srgb
    from .video_temblor import _alto, _caja, _cilindro, _vacio

    def degradado(paradas, fuerza=1.0):
        """Cielo degradado: [(altura 0-1, (r, g, b))]; 0,5 es el horizonte. Con sol cálido desde detrás de la cámara."""
        from .escenario import cielo
        cielo(sol_elev=42, sol_rot=150)
        w = bpy.context.scene.world
        nt = w.node_tree
        for n in [n for n in nt.nodes if n.type == "TEX_SKY"]:
            nt.nodes.remove(n)
        bg = nt.nodes["Background"]
        tc, sp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
        mr, cr = nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeValToRGB")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1, 1
        e = cr.color_ramp.elements
        while len(e) < len(paradas):
            e.new(0.5)
        for el, (p, c) in zip(e, paradas):
            el.position = p
            el.color = (*srgb(*c), 1)
        nt.links.new(tc.outputs["Generated"], sp.inputs[0])
        nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], cr.inputs[0])
        nt.links.new(cr.outputs[0], bg.inputs[0])
        bg.inputs[1].default_value = 1.6 * fuerza

    def esfera(nombre, loc, escala, m, padre=None, seg=24):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg, ring_count=max(8, seg // 2))
        o = bpy.context.active_object
        o.name = nombre
        o.location, o.scale = loc, escala
        o.data.materials.append(m)
        smooth(o)
        if padre is not None:
            o.parent = padre
        return o

    def copia(o, nombre, loc, escala=None, padre=None):
        c = o.copy()
        c.name = nombre
        bpy.context.scene.collection.objects.link(c)
        c.location = loc
        if escala is not None:
            c.scale = escala
        c.parent = padre
        return c

    def nubes(n, caja, semilla=1, col=(255, 250, 245), tam=(0.8, 1.8)):
        """Nubes de bolas dentro de caja ((x0, x1), (y0, y1), (z0, z1))."""
        rng = random.Random(semilla)
        m = mat("nube_m", srgb(*col), 0.9, emit=0.25)
        base = esfera("nube_base", (0, 0, -60), (1, 1, 1), m)
        for i in range(n):
            c = Vector([rng.uniform(*r) for r in caja])
            s = rng.uniform(*tam)
            for k in range(6):
                dx = (k - 2.5) * 0.62 * s
                r = s * rng.uniform(0.5, 0.75) * (1 - 0.11 * abs(k - 2.5))
                copia(base, f"nube{i}_{k}", c + Vector((dx, rng.uniform(-.3, .3) * s, r * 0.35)), (r * 1.1, r, r * 0.8))

    _PEL = {}

    def pelota(nombre, r=0.17):
        from .escenario import balon
        try:
            base = _PEL.get("b")
            base = base if base and base.name in bpy.data.objects else None
        except ReferenceError:
            base = None
        if base is None:
            base = balon((0, 0, -50), 1.0)
            base.name = "pelota_base"
            _PEL["b"] = base
        return copia(base, nombre, (0, 0, -50), (r, r, r))

    def lluvia(padre, destino, t0, t1, n, semilla=1, dur=0.5, r=0.17, abre=2.6, frente=0.5):
        """n balones que llegan volando a `destino` (coordenadas de `padre`) repartidos entre t0 y t1."""
        rng = random.Random(semilla)
        for i in range(n):
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            b = pelota(f"pelota{semilla}_{i}", r)
            b.parent = padre
            lado = 1 if i % 2 else -1
            a = Vector(destino) + Vector((lado * rng.uniform(0.7, 1) * abre, rng.uniform(0, 1) * frente * 2, rng.uniform(.4, 1.8)))
            d = Vector(destino)
            f0, f1 = fr(t), fr(t + dur)
            key(b, f0 - 1, scale=(0.001,) * 3, location=a)
            key(b, f0, scale=(r,) * 3)
            for k in range(0, f1 - f0 + 1, 2):
                u = k / (f1 - f0)
                p = a.lerp(d, u) + Vector((0, 0, 1.5 * u * (1 - u) * 2))
                key(b, f0 + k, location=p, rotation_euler=(u * 9 + i, u * 5, 0))
            key(b, f1 - 1, scale=(r,) * 3)
            key(b, f1 + 1, scale=(0.001,) * 3)

    def aparta():
        """Saca de la vista todo lo creado hasta ahora: con el escenario puesto, cada pieza nueva tarda diez veces más."""
        sc, vl = bpy.context.scene, bpy.context.view_layer
        c = bpy.data.collections.get("aparte")
        if c is None:
            c = bpy.data.collections.new("aparte")
            sc.collection.children.link(c)
        vl.layer_collection.children["aparte"].exclude = False
        for o in list(sc.collection.objects):
            c.objects.link(o)
            sc.collection.objects.unlink(o)
        vl.layer_collection.children["aparte"].exclude = True

    def vuelve():
        sc, vl, c = bpy.context.scene, bpy.context.view_layer, bpy.data.collections.get("aparte")
        if c is None:
            return
        for o in list(c.objects):
            sc.collection.objects.link(o)
        bpy.data.collections.remove(c)
        vl.update()

    class Escena:
        """Todo lo de una escena: planos, marcador y rótulos."""

        def __init__(self, sc, nombre, dur, fondo_a, fondo_b, etq_a, etq_b):
            self.sc, self.nombre, self.dur = sc, nombre, dur
            self.meta = {"marcador": None, "titulo": None, "cifras": [], "gritos": [], "chapas": [], "fx": [],
                         "fondos": [fondo_a, fondo_b], "nombres": [etq_a, etq_b], "dur": dur}
            self._chapas = []
            self.luego = []                                      # público y demás bultos: se crean al final, que con ellos todo va lento

        def marcador(self, a, b):
            self.meta["marcador"] = [a, b]

        def ranuras(self, rs):
            """Tres casillas arriba: [(etiqueta, [(t, texto, "gris" | "verde" | "rojo")])]."""
            self.meta["ranuras"] = rs

        def contadores(self, cs, meta=0):
            """Tres contadores arriba: [(etiqueta, claves, (r, g, b), t_apagado)]; con `meta`, barra de avance hasta ese número."""
            self.meta["contadores"] = [cs, meta]

        def titulo(self, l1, l2, t1=99):
            self.meta["titulo"] = [l1, l2, t1]

        def cifra(self, t0, t1, texto, sub="", color="amarillo", cuenta=None, y=1085):
            """texto con {} si `cuenta` = [(t, v)]."""
            self.meta["cifras"].append([t0, t1, texto, sub, color, cuenta, y])

        def grito(self, t0, t1, texto, color="amarillo", y=1120):
            self.meta["gritos"].append([t0, t1, texto, color, y])

        def chapa(self, t0, t1, texto, obj, alto, fondo):
            """Etiqueta que sigue en pantalla al punto `alto` por encima del origen de `obj`."""
            self._chapas.append((t0, t1, texto, obj, alto, fondo))

        def fx(self, nombre, **kw):
            self.meta["fx"].append([nombre, kw])

        def planos(self, tomas, latigos=(), temblores=()):
            """tomas = [dict(t=inicio, sigue=función(t)->Vector | None, de=(cam0, cam1), mira=(m0, m1), lente=30)].
            cam y mira son relativos a `sigue`. Clave en cada fotograma: la cámara no se despega de lo que sube.
            fin: hasta cuándo duraría el movimiento si no hubiera un corte antes; con él, los fotogramas ya hechos siguen valiendo."""
            from .video_maldicion import temblor
            todas, tomas = tomas, sin_cortos(tomas, self.dur)
            quitados = {t["t"] for t in todas} - {t["t"] for t in tomas}
            latigos = [t for t in latigos if t not in quitados]
            for f in self.luego:
                aparta()
                f()
            self.luego = []
            vuelve()
            bpy.ops.object.camera_add()
            cm = bpy.context.active_object
            cm.name = "c1"
            tr = _vacio("c1_mira")
            c = cm.constraints.new("TRACK_TO")
            c.track_axis, c.up_axis, c.target = "TRACK_NEGATIVE_Z", "UP_Y", tr
            n = fr(self.dur)
            for i, tm in enumerate(tomas):
                f0 = fr(tm["t"])
                f1 = fr(tomas[i + 1]["t"]) - 1 if i + 1 < len(tomas) else n + 2
                if i:
                    self.sc.timeline_markers.new(f"corte{f0}", frame=f0)
                for f in range(f0, f1 + 1):
                    u = (f - f0) / max(1, (fr(tm["fin"]) - 1 if "fin" in tm else f1) - f0)
                    u = u * (2 - u) if tm.get("frena") else u
                    base = tm["sigue"]((f - 1) / FPS) if tm.get("sigue") else Vector((0, 0, 0))
                    key(cm, f, location=base + Vector(tm["de"][0]).lerp(Vector(tm["de"][-1]), u))
                    key(tr, f, location=base + Vector(tm["mira"][0]).lerp(Vector(tm["mira"][-1]), u))
                    lt = tm.get("lente", 30)
                    lt = lt if isinstance(lt, (tuple, list)) else (lt, lt)
                    cm.data.lens = lt[0] + (lt[1] - lt[0]) * u
                    cm.data.keyframe_insert("lens", frame=f)
            for t, k, a in temblores:
                temblor(cm, fr(t), k, a, fr(t) % 7 + 1)
            self.sc.camera = cm
            self.meta["latigos"] = list(latigos)
            return cm

        def guardar(self, out):
            from bpy_extras.object_utils import world_to_camera_view as wc
            for t0, t1, tx, obj, alto, fondo in self._chapas:
                pos = {}
                for f in range(fr(t0), min(fr(t1), fr(self.dur)) + 1):
                    self.sc.frame_set(f)
                    dg = bpy.context.evaluated_depsgraph_get()
                    p = obj.evaluated_get(dg).matrix_world.translation + Vector((0, 0, alto))
                    v = wc(self.sc, self.sc.camera, p)
                    pos[f] = [v.x * W, (1 - v.y) * H, v.z]
                self.meta["chapas"].append([t0, t1, tx, fondo, pos])
            os.makedirs(f"{out}/meta", exist_ok=True)
            with open(f"{out}/meta/{self.nombre}.json", "w", encoding="utf8") as fh:
                json.dump(self.meta, fh, ensure_ascii=False)


# ================================================================== 2D
COL = {"morado": (190, 130, 255), "amarillo": (255, 214, 0), "blanco": (255, 255, 255), "rojo": (255, 92, 80), "celeste": (120, 205, 255),
       "verde": (90, 230, 120), "naranja": (255, 160, 40)}
_FU, _SP = {}, {}


def _f(size):
    from PIL import ImageFont
    size = max(8, int(size))
    if size not in _FU:
        for f in ("C:/Windows/Fonts/ariblk.ttf", "/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
            if os.path.exists(f):
                _FU[size] = ImageFont.truetype(f, size)
                break
    return _FU[size]


def _texto(txt, size, color, borde=None, wmax=980, inclina=0):
    """Texto grueso con contorno y sombra dura, recortado."""
    from PIL import Image, ImageDraw
    k = (txt, size, color, borde, wmax, inclina)
    if k in _SP:
        return _SP[k]
    f = _f(size)
    while f.getlength(txt) > wmax and size > 20:
        size -= 4
        f = _f(size)
    b = borde if borde is not None else max(5, int(size * 0.1))
    x0, y0, x1, y1 = f.getbbox(txt, stroke_width=b)
    im = Image.new("RGBA", (x1 - x0 + 24, y1 - y0 + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = max(3, int(size * 0.05))
    d.text((8 - x0 + o, 8 - y0 + o), txt, font=f, fill=(12, 10, 25), stroke_width=b, stroke_fill=(12, 10, 25))
    d.text((8 - x0, 8 - y0), txt, font=f, fill=color, stroke_width=b, stroke_fill=(22, 16, 40))
    if inclina:
        im = im.rotate(inclina, resample=Image.BICUBIC, expand=True)
    _SP[k] = im
    return im


def _pega(im, sp, cx, cy, s=1.0):
    from PIL import Image
    if s <= 0.03:
        return
    if abs(s - 1) > 0.01:
        sp = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BILINEAR)
    im.alpha_composite(sp, (max(0, int(cx - sp.width / 2)), max(0, int(cy - sp.height / 2)))) if (
        cx - sp.width / 2 < W and cy - sp.height / 2 < H and cx + sp.width / 2 > 0 and cy + sp.height / 2 > 0) else None


def _pop(t, t0, t1):
    if t < t0 or t >= t1:
        return 0
    u = min(1.0, (t - t0) / 0.2)
    s = 0.35 + 0.65 * u + 0.5 * math.sin(math.pi * u) * (1 - u)
    return s * max(0.0, min(1.0, (t1 - t) / 0.08))


def _marcador(im, meta, t):
    from PIL import Image, ImageDraw
    d = ImageDraw.Draw(im)
    vals = [int(round(valor(c, t))) for c in meta["marcador"]]
    for i, (v, x0) in enumerate(zip(vals, (62, 550))):
        fondo = tuple(meta["fondos"][i])
        gana = v > vals[1 - i]
        d.rounded_rectangle((x0, 78, x0 + 468, 218), 30, fill=(18, 14, 36, 255))
        d.rounded_rectangle((x0 + 5, 83, x0 + 463, 213), 26, fill=(*fondo, 255),
                            outline=(255, 214, 0, 255) if gana else (255, 255, 255, 255), width=7)
        ant = int(round(valor(meta["marcador"][i], t - 0.09)))
        txt = "¿?" if v < 0 else f"{v / 100:.2f}".replace(".", ",") if meta.get("centesimas") else str(v)
        _pega(im, _texto(txt, 84, (255, 255, 255), 7), x0 + 234, 128, 1.1 if ant != v else 1.0)
        f = _f(25)
        d.text((x0 + 234, 190), meta["nombres"][i], font=f, fill=(255, 255, 255), anchor="mm", stroke_width=3,
               stroke_fill=(22, 16, 40))


def _ranuras(im, meta, t):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    fondo = {"gris": (70, 64, 110), "verde": (20, 160, 80), "rojo": (214, 26, 48)}
    for i, (etq, cl) in enumerate(meta["ranuras"]):
        t0, tx, est = [c for c in cl if c[0] <= t][-1]
        x0 = 52 + i * 330
        d.rounded_rectangle((x0, 78, x0 + 316, 238), 30, fill=(18, 14, 36, 255))
        d.rounded_rectangle((x0 + 5, 83, x0 + 311, 233), 26, fill=(*fondo[est], 255),
                            outline=(255, 214, 0, 255) if est == "verde" else (255, 255, 255, 255), width=7)
        s = 1.0 if t0 <= 0 or t - t0 > 0.3 else 1 + 0.6 * math.sin(math.pi * (t - t0) / 0.3)
        _pega(im, _texto(tx, 92, (255, 255, 255), 8), x0 + 158, 136, s)
        d.text((x0 + 158, 206), etq, font=_f(27), fill=(255, 255, 255), anchor="mm", stroke_width=3,
               stroke_fill=(22, 16, 40))


def _contadores(im, meta, t):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    cs, tope = meta["contadores"]
    vs = [int(round(valor(c[1], t))) for c in cs]
    for i, ((etq, cl, col, off), v) in enumerate(zip(cs, vs)):
        x0 = 52 + i * 330
        ap = t >= off
        d.rounded_rectangle((x0, 78, x0 + 316, 222), 30, fill=(18, 14, 36, 255))
        d.rounded_rectangle((x0 + 5, 83, x0 + 311, 217), 26, fill=(110, 112, 124, 255) if ap else (*col, 255),
                            outline=(255, 214, 0, 255) if v and v == max(vs) else (255, 255, 255, 255), width=7)
        txt = f"+{v // 10 * 10}" if etq.endswith("+") and v and v >= cl[-1][1] else str(v)      # «INIESTA+»: la cifra final es un mínimo
        _pega(im, _texto("¿?" if v < 0 else txt, 84, (255, 255, 255), 7), x0 + 158, 130, 1.1 if int(round(valor(cl, t - .09))) != v else 1.0)
        d.text((x0 + 158, 193), etq.rstrip("+"), font=_f(27), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(22, 16, 40))
    if tope:
        d.rounded_rectangle((60, 240, 1020, 262), 11, fill=(18, 14, 36, 255), outline=(255, 255, 255, 255), width=3)
        for (etq, cl, col, off), v in sorted(zip(cs, vs), key=lambda q: q[1]):
            x = 66 + 940 * min(1, v / tope)
            d.ellipse((x - 19, 232, x + 19, 270), fill=(110, 112, 124, 255) if t >= off else (*col, 255), outline=(255, 255, 255, 255), width=4)
        d.text((1012, 290), f"{tope:,}".replace(",", "."), font=_f(30), fill=(255, 214, 0), anchor="rm", stroke_width=4, stroke_fill=(22, 16, 40))


def _chapa(im, txt, fondo, x, y, s):
    from PIL import Image, ImageDraw
    k = ("chapa", txt, tuple(fondo))
    if k not in _SP:
        f = _f(42)
        w = int(f.getlength(txt)) + 56
        sp = Image.new("RGBA", (w, 74), (0, 0, 0, 0))
        d = ImageDraw.Draw(sp)
        d.rounded_rectangle((0, 0, w - 1, 73), 36, fill=(*fondo, 255), outline=(255, 255, 255, 255), width=6)
        d.text((w / 2, 36), txt, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(22, 16, 40))
        _SP[k] = sp
    _pega(im, _SP[k], x, y, s)


def _fotograma(arg):
    from PIL import Image, ImageFilter
    from .efectos import EFECTOS
    src, dst, i, meta = arg
    t = i / FPS
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    for lt in meta.get("latigos", []):                       # barrido con desenfoque en el corte
        k = 1 - abs(t - lt) / 0.1
        if k > 0:
            w = max(24, int(W / (1 + 26 * k)))
            im = im.resize((w, H), Image.BOX).resize((W, H), Image.BICUBIC)
    for nm, kw in meta["fx"]:
        im = EFECTOS[nm](im, t, **kw)
    im = im.convert("RGBA")
    for t0, t1, tx, fondo, pos in meta["chapas"]:
        p = pos.get(str(i + 1))
        if p and p[2] > 0 and _pop(t, t0, t1):
            _chapa(im, tx, fondo, min(W - 170, max(170, p[0])), max(350 if meta["titulo"] and t < meta["titulo"][2] else 290, p[1]), _pop(t, t0, t1))
    if meta["marcador"]:
        _marcador(im, meta, t)
    if meta.get("ranuras"):
        _ranuras(im, meta, t)
    if meta.get("contadores"):
        _contadores(im, meta, t)
    if meta["titulo"] and t < meta["titulo"][2]:
        _pega(im, _texto(meta["titulo"][0], 100, COL["blanco"]), W / 2, 130)
        _pega(im, _texto(meta["titulo"][1], 100, COL["amarillo"]), W / 2, 245)
    for t0, t1, tx, sub, col, cuenta, y in meta["cifras"]:
        s = _pop(t, t0, t1)
        if s:
            tt = tx.replace("{}", str(int(round(valor(cuenta, t))))) if cuenta else tx
            _pega(im, _texto(tt, 200, COL[col], 16), W / 2, y, s)
            if sub:
                _pega(im, _texto(sub, 50, COL["blanco"], 8), W / 2, y + 128, min(1, s))
    for t0, t1, tx, col, y in meta["gritos"]:
        s = _pop(t, t0, t1)
        if s:
            _pega(im, _texto(tx, 150, COL[col], 14, 960, 4), W / 2, y, s)
    im.convert("RGB").save(dst, compress_level=1)


def _de_la_nube(out, escena):
    """La nube solo sube x_3d_*: si los fotogramas sin rotular y su meta.json están ahí, pasan a crudo/ y meta/."""
    import shutil
    a, m = f"{out}/x_3d_{escena}", f"{out}/x_3d_{escena}/meta.json"
    if os.path.exists(m):
        os.makedirs(f"{out}/crudo", exist_ok=True)
        os.makedirs(f"{out}/meta", exist_ok=True)
        shutil.copyfile(m, f"{out}/meta/{escena}.json")
        os.remove(m)
        shutil.rmtree(f"{out}/crudo/x_3d_{escena}", ignore_errors=True)
        shutil.move(a, f"{out}/crudo/x_3d_{escena}")


def rotular(out, escena):
    from concurrent.futures import ProcessPoolExecutor
    _de_la_nube(out, escena)
    with open(f"{out}/meta/{escena}.json", encoding="utf8") as fh:
        meta = json.load(fh)
    a, b = f"{out}/crudo/x_3d_{escena}", f"{out}/x_3d_{escena}"
    os.makedirs(b, exist_ok=True)
    fs = sorted(f for f in os.listdir(a) if f.startswith("f_"))
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(_fotograma, [(f"{a}/{f}", f"{b}/{f}", int(f[2:6]) - 1, meta) for f in fs], chunksize=8))
    print(escena, len(fs), "rotulados")


# ================================================================== arranque
def main(escenas):
    """[--rotulos] SALIDA ESCENA [DUR] [ancho alto] [fotogramas,sueltos]"""
    if sys.argv[1] == "--rotulos":
        rotular(sys.argv[2], sys.argv[3])
        return
    os.environ["B3D_SIN_HIERBA"] = "1"
    # el duelo trae sus planos, su escenario y sus efectos; y sus balones no se chutan: sin esto, quien está sobre un tubo se corría hacia ellos
    for k in ("B3D_DIRECCION", "B3D_FONDOS", "B3D_FX", "B3D_TOQUES"):
        os.environ.setdefault(k, "0")
    trozo = os.environ.get("B3D_TROZO")
    from .pulido import finalizar
    out, name, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    rw, rh = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (720, 1280)
    only = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    os.makedirs(out, exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = rw, rh
    e = escenas[name](sc, dur)
    finalizar(sc, FPS, fr(dur), rw, rh, 12, encuadre_auto=False)
    sc.frame_end = math.ceil(dur * FPS)
    e.guardar(out)
    d = f"{out}/crudo/x_3d_{name}"
    if trozo:                                                    # nube: solo estos fotogramas, en la carpeta que se sube
        import shutil
        d = f"{out}/x_3d_{name}"
        os.makedirs(d, exist_ok=True)
        shutil.copyfile(f"{out}/meta/{name}.json", f"{d}/meta.json")
        sc.frame_start, sc.frame_end = (int(x) for x in trozo.split("-"))
    if only:
        for f in only:
            sc.frame_set(f)
            sc.render.filepath = f"{d}/f_{f:04d}.png"
            bpy.ops.render.render(write_still=True)
    else:
        sc.render.filepath = d + "/f_"
        bpy.ops.render.render(animation=True)
