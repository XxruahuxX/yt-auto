"""Efectos de vídeo 2D sobre los fotogramas ya renderizados (y rotulados) de una escena.

Salen del análisis del Short de referencia (docs/analisis_ref_EjNhfF9tbKc.md): lo que allí se hace en edición
—destellos y ondas en cada golpe, congelado en gris con la pregunta, «rebobinado» a otra fecha, cortinillas con los
colores de un equipo, viñeta roja cuando alguien se enfada, grietas de «¡CRAC!», etiquetas con el nombre sobre la
cabeza, placas inferiores y letras que caen una a una— se hace aquí con PIL + numpy, sin Blender, para que sirva para
cualquier vídeo.

    from ytauto.b3d.efectos import aplicar_dir
    aplicar_dir("salida/x_3d_gancho", [("destello", dict(t=1.0)), ("onda", dict(t=1.0, x=540, y=900))], fps=24)

Cada efecto es (nombre, parámetros) con tiempos en segundos de la escena. `aplicar_dir` sobrescribe los f_*.png de
la carpeta (1080x1920). Uso desde la línea de órdenes: python -m ytauto.b3d.efectos --demo SALIDA.png
"""
from __future__ import annotations

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .rotulos import COLORES, FUENTES, FUENTES_LINEA, _fuente

W, H = 1080, 1920


# ------------------------------------------------------------------ utilidades
def _u(t, t0, dur):
    """Avance 0..1 dentro de [t0, t0 + dur] (None si está fuera)."""
    if t < t0 or t > t0 + dur:
        return None
    return (t - t0) / dur if dur > 0 else 1.0


def _ease_out(u):
    return 1 - (1 - u) ** 3


def _ease_in_out(u):
    return u * u * (3 - 2 * u)


def _zoom(im, z, cx=None, cy=None, dx=0, dy=0):
    """Zoom digital centrado en (cx, cy), con desplazamiento (dx, dy) para sacudidas."""
    w, h = im.size
    cx = w / 2 if cx is None else cx
    cy = h / 2 if cy is None else cy
    cw, ch = w / z, h / z
    x0 = min(max(cx - cw / 2 + dx, 0), w - cw)
    y0 = min(max(cy - ch / 2 + dy, 0), h - ch)
    return im.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def _gris(im, k=1.0):
    g = im.convert("L").convert("RGB")
    return Image.blend(im, g, k)


# ------------------------------------------------------------------ efectos de un fotograma: f(im, t, **kw) -> im
def destello(im, t, t0, dur=0.2, color=(255, 255, 255), fuerza=0.95):
    """Fogonazo que tapa casi toda la imagen y se apaga rápido (en cada impacto)."""
    u = _u(t, t0, dur)
    if u is None:
        return im
    a = fuerza * (1 - u) ** 2
    return Image.blend(im, Image.new("RGB", im.size, color), a)


def onda(im, t, t0, x=W / 2, y=H / 2, dur=0.45, rmax=620, grosor=7, mira=True):
    """Onda expansiva: un aro blanco fino que crece y se desvanece, con una mirilla pequeña en el centro
    (el «¡pum!» de la referencia)."""
    u = _u(t, t0, dur)
    if u is None:
        return im
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    r = 60 + (rmax - 60) * _ease_out(u)
    a = int(255 * (1 - u))
    d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, a), width=max(2, int(grosor * (1 - 0.6 * u))))
    if mira and u < 0.6:
        rm = 70 + 25 * u
        am = int(255 * (1 - u / 0.6))
        d.ellipse((x - rm, y - rm, x + rm, y + rm), outline=(255, 255, 255, am), width=6)
        d.ellipse((x - rm * 0.45, y - rm * 0.45, x + rm * 0.45, y + rm * 0.45), outline=(255, 255, 255, am), width=5)
    out = im.convert("RGBA")
    out.alpha_composite(capa)
    return out.convert("RGB")


def golpe(im, t, t0, dur=0.3, zoom=0.09, sacude=14, semilla=1):
    """Punch-in: zoom brusco que vuelve con muelle + sacudida que se apaga."""
    u = _u(t, t0, dur)
    if u is None:
        return im
    z = 1 + zoom * (1 - u) ** 2
    rng = random.Random(semilla * 1000 + int(t * 240))
    a = sacude * max(0.0, 1 - u) ** 1.5
    return _zoom(im, z, dx=rng.uniform(-a, a), dy=rng.uniform(-a, a))


def acercar(im, t, t0, t1, z0=1.0, z1=1.18, cx=None, cy=None):
    """Push-in lento (cámara que se mete en la cara cuando alguien explota)."""
    if t < t0:
        return im
    u = min(1.0, (t - t0) / max(1e-6, t1 - t0))
    return _zoom(im, z0 + (z1 - z0) * _ease_in_out(u), cx, cy)


def vineta(im, t, t0, t1, color=(200, 0, 0), fuerza=0.75, entra=0.25, late=True):
    """Viñeta de color (rojo = enfado) que entra en `entra` s y late."""
    if t < t0 or t > t1:
        return im
    k = min(1.0, (t - t0) / entra) * min(1.0, (t1 - t) / 0.12 + 0.001)
    if late:
        k *= 0.85 + 0.15 * math.sin((t - t0) * 2 * math.pi * 2.2)
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h / 2) / (h * 0.6)) ** 2)
    m = np.clip((dist - 0.45) / 0.55, 0, 1) ** 1.6 * fuerza * k
    a = np.asarray(im).astype(np.float32)
    c = np.array(color, np.float32)
    a = a * (1 - m[..., None]) + c * m[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def resplandor(im, t, t0, dur=0.5, color=(255, 170, 60), x=None, y=None):
    """Fuga de luz cálida (light leak) que pasa por delante: transición a otro momento."""
    u = _u(t, t0, dur)
    if u is None:
        return im
    w, h = im.size
    x = w * (0.2 + 0.6 * u) if x is None else x
    y = h * 0.4 if y is None else y
    k = math.sin(math.pi * u)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.exp(-(((xx - x) / (w * 0.45)) ** 2 + ((yy - y) / (h * 0.3)) ** 2)) * k
    a = np.asarray(im).astype(np.float32)
    c = np.array(color, np.float32)
    a = a + (c * 1.1) * g[..., None]                # suma (screen aproximado)
    a = a * (1 + 0.25 * k)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def grietas(im, t, t0, x=W / 2, y=H / 2, dur=1.0, semilla=3, ramas=9):
    """Cristal roto: líneas negras con filo blanco que salen de (x, y) en 0,1 s y aguantan `dur`."""
    u = _u(t, t0, dur)
    if u is None:
        return im
    rng = random.Random(semilla)
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    crece = min(1.0, u * dur / 0.1)
    a = int(255 * min(1.0, (1 - u) / 0.25))
    for k in range(ramas):
        ang = 2 * math.pi * k / ramas + rng.uniform(-0.25, 0.25)
        pts = [(x, y)]
        px, py = x, y
        largo = rng.uniform(380, 900) * crece
        n = 5
        for _ in range(n):
            ang += rng.uniform(-0.35, 0.35)
            px += math.cos(ang) * largo / n
            py += math.sin(ang) * largo / n
            pts.append((px, py))
        d.line(pts, fill=(255, 255, 255, a), width=9, joint="curve")
        d.line(pts, fill=(15, 15, 20, a), width=4, joint="curve")
    for r in (55, 120):
        if crece > 0.5:
            d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, int(a * 0.8)), width=4)
    out = im.convert("RGBA")
    out.alpha_composite(capa)
    return out.convert("RGB")


def cortinilla(im, t, t0, colores=((200, 20, 40), (20, 40, 140)), dur=0.28, entra=False, franjas=5,
               anterior=None):
    """Barrido lateral con franjas de los colores de un equipo. entra=False: al principio de la escena la cortina
    tapa todo y se va hacia la izquierda; entra=True: entra por la derecha y tapa (al final de una escena)."""
    u = _u(t, t0, dur)
    if u is None:
        return im
    w, h = im.size
    p = _ease_in_out(u)
    ancho = int(w * 1.25)
    x0 = int(-ancho * p) if not entra else int(w - (w + 0.25 * w) * p)
    capa = Image.new("RGB", (ancho, h))
    d = ImageDraw.Draw(capa)
    fw = ancho / franjas
    for k in range(franjas):
        d.polygon([(k * fw, 0), ((k + 1) * fw + 120, 0), ((k + 1) * fw, h), (k * fw - 120, h)],
                  fill=colores[k % len(colores)])
    # desenfoque de movimiento horizontal (más fuerte a mitad de barrido)
    rad = int(40 * math.sin(math.pi * u)) + 1
    capa = capa.resize((max(1, ancho // rad), h), Image.BILINEAR).resize((ancho, h), Image.BILINEAR)
    out = im.copy()
    out.paste(capa, (x0, 0))
    return out


def rebobinado(im, t, t0, t1, texto="◀◀ ABRIL 2001", gris=0.85, rayas=True):
    """«Vuelta atrás»: imagen casi en gris, algo más oscura, líneas de VHS que bajan, un poco de aberración de color
    los primeros 0,3 s y una chapa abajo con ◀◀ y la fecha."""
    if t < t0 or t > t1:
        return im
    lt = t - t0
    out = _gris(im, gris)
    a = np.asarray(out).astype(np.float32) * 0.86
    if lt < 0.35:                                   # aberración + temblor horizontal al «rebobinar»
        k = 1 - lt / 0.35
        s = int(14 * k)
        a[..., 0] = np.roll(a[..., 0], s, axis=1)
        a[..., 2] = np.roll(a[..., 2], -s, axis=1)
        sh = int(18 * k * math.sin(lt * 90))
        a = np.roll(a, sh, axis=1)
    if rayas:
        h = a.shape[0]
        a[::4] *= 0.82                              # líneas de barrido
        yb = int((lt * 900) % (h + 200)) - 100      # franja de ruido que baja
        y0, y1 = max(0, yb), min(h, yb + 46)
        if y1 > y0:
            a[y0:y1] = a[y0:y1] * 0.7 + 60
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
    if texto:
        f = _fuente(FUENTES, 64)
        d = ImageDraw.Draw(out)
        tw = d.textlength(texto, font=f)
        x, y = (W - tw) / 2, int(H * 0.79)
        d.rounded_rectangle((x - 34, y - 18, x + tw + 34, y + 86), 18, fill=(15, 15, 20, 215),
                            outline=(255, 255, 255, 255), width=5)
        d.text((x, y), texto, font=f, fill=(255, 255, 255))
    return out.convert("RGB")


def etiqueta(im, t, t0, t1, texto, x, y, fondo=(200, 20, 40), tinta=(255, 255, 255), tam=40):
    """Chapa con el nombre encima de la cabeza (entra con un pop de 0,15 s)."""
    if t < t0 or t > t1:
        return im
    s = min(1.0, (t - t0) / 0.15)
    s = 0.5 + 0.5 * s + 0.15 * math.sin(math.pi * s) * (1 - s)
    f = _fuente(FUENTES, int(tam * s))
    d0 = ImageDraw.Draw(im)
    tw = d0.textlength(texto, font=f)
    pw, ph = tw + 44 * s, tam * 1.5 * s
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), int(ph / 2), fill=(*fondo, 255),
                        outline=(255, 255, 255, 255), width=max(2, int(5 * s)))
    d.text((x, y), texto, font=f, fill=tinta, anchor="mm")
    out = im.convert("RGBA")
    out.alpha_composite(capa)
    return out.convert("RGB")


def placa(im, t, t0, t1, titulo, sub="", y=int(H * 0.86), fondo=(18, 22, 40), borde=(255, 214, 0)):
    """Placa inferior (dónde y cuándo): título en mayúsculas y una línea pequeña debajo; entra subiendo."""
    if t < t0 or t > t1:
        return im
    u = _ease_out(min(1.0, (t - t0) / 0.2))
    f1 = _fuente(FUENTES, 50)
    f2 = _fuente(FUENTES_LINEA, 30)
    d0 = ImageDraw.Draw(im)
    tw = max(d0.textlength(titulo, font=f1), d0.textlength(sub, font=f2) if sub else 0)
    pw, ph = tw + 70, 100 if sub else 74
    yy = y + (1 - u) * 60
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    a = int(255 * u)
    d.rounded_rectangle((W / 2 - pw / 2, yy - ph / 2, W / 2 + pw / 2, yy + ph / 2), 14, fill=(*fondo, int(a * 0.92)),
                        outline=(*borde, a), width=5)
    d.text((W / 2, yy - (14 if sub else 0)), titulo, font=f1, fill=(255, 255, 255, a), anchor="mm")
    if sub:
        d.text((W / 2, yy + 30), sub, font=f2, fill=(230, 230, 230, a), anchor="mm")
    out = im.convert("RGBA")
    out.alpha_composite(capa)
    return out.convert("RGB")


_LETRAS = {}


def _sprites_letras(texto, color, alto):
    """Cada letra del rótulo grande por separado, con el mismo relleno/contorno que rotulos.py."""
    clave = (texto, color, alto)
    if clave in _LETRAS:
        return _LETRAS[clave]
    relleno, contorno = COLORES.get(color, COLORES["amarillo"])
    size = int(H * 0.105)
    f = _fuente(FUENTES, size)
    while f.getlength(texto) > W * 0.86 and size > 30:
        size -= 4
        f = _fuente(FUENTES, size)
    borde = max(6, int(size * 0.11))
    total = f.getlength(texto)
    x0 = (W - total) / 2
    sprites = []
    for i, ch in enumerate(texto):
        if ch == " ":
            continue
        x = x0 + f.getlength(texto[:i])
        bb = f.getbbox(ch, stroke_width=borde)
        sp = Image.new("RGBA", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(sp)
        d.text((12 - bb[0], 12 - bb[1]), ch, font=f, fill=relleno, stroke_width=borde, stroke_fill=contorno)
        sombra = Image.new("RGBA", sp.size, (0, 0, 0, 0))
        sombra.putalpha(sp.getchannel("A").point(lambda v: int(v * 0.55)))
        sombra = sombra.filter(ImageFilter.GaussianBlur(3))
        sp2 = Image.new("RGBA", (sp.width + 12, sp.height + 12), (0, 0, 0, 0))
        sp2.alpha_composite(sombra, (10, 12))
        sp2.alpha_composite(sp, (0, 0))
        cy = H * alto + (bb[1] + bb[3]) / 2 - size * 0.55
        sprites.append((sp2, x + bb[0] - 12, cy - sp.height / 2, i))
    _LETRAS[clave] = sprites
    return sprites


def letras(im, t, t0, t1, texto, color="amarillo", alto=0.72, cada=0.045, caida=0.16, inclina=4.0):
    """Rótulo grande que se escribe letra a letra: cada letra cae desde arriba girada y rebota al sitio."""
    if t < t0 or (t1 is not None and t > t1):
        return im
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0))
    n = len(texto)
    for sp, x, y, i in _sprites_letras(texto.upper(), color, alto):
        ti = t0 + i * cada
        if t < ti:
            continue
        u = min(1.0, (t - ti) / caida)
        dy = -90 * (1 - _ease_out(u)) + 14 * math.sin(math.pi * min(1.0, u * 1.0)) * (1 - u)
        rot = 35 * (1 - u) * (1 if i % 2 else -1)
        s = sp if u >= 1 else sp.rotate(rot, resample=Image.BICUBIC, expand=True)
        capa.alpha_composite(s, (int(x - (s.width - sp.width) / 2), int(y + dy - (s.height - sp.height) / 2)))
    if t1 is not None and t > t1 - 0.12:
        k = max(0.0, (t1 - t) / 0.12)
        capa.putalpha(capa.getchannel("A").point(lambda v: int(v * k)))
    capa = capa.rotate(inclina, resample=Image.BICUBIC, center=(W / 2, H * alto))
    out = im.convert("RGBA")
    out.alpha_composite(capa)
    return out.convert("RGB")


EFECTOS = {"destello": destello, "onda": onda, "golpe": golpe, "acercar": acercar, "vineta": vineta,
           "resplandor": resplandor, "grietas": grietas, "cortinilla": cortinilla, "rebobinado": rebobinado,
           "etiqueta": etiqueta, "placa": placa, "letras": letras}
# orden de aplicación: primero lo que mueve la imagen (zoom, sacudida), luego color, luego lo que va encima
ORDEN = ["congelar", "acercar", "golpe", "rebobinado", "vineta", "resplandor", "grietas", "onda", "destello",
         "etiqueta", "placa", "letras", "cortinilla"]


def aplicar_dir(d, lista, fps=24, w=W, h=H):
    """Aplica la lista de efectos [(nombre, kw)] a los f_*.png de `d` (ya a w×h, p. ej. tras rotular_dir).

    Además de los de EFECTOS admite ("congelar", dict(t0=, t1=, gris=0.9)): de t0 a t1 se repite el fotograma de t0
    en gris y algo oscuro (pausa dramática con la pregunta encima)."""
    fs = sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png"))
    lista = sorted(lista, key=lambda e: ORDEN.index(e[0]))
    congelados = [kw for nm, kw in lista if nm == "congelar"]
    originales = {}
    for c in congelados:                            # guardar el fotograma que se congela antes de tocar nada
        i0 = min(len(fs) - 1, int(round(c["t0"] * fps)))
        originales[i0] = Image.open(os.path.join(d, fs[i0])).convert("RGB").resize((w, h), Image.LANCZOS)
    for i, fn in enumerate(fs):
        t = i / fps
        im = Image.open(os.path.join(d, fn)).convert("RGB")
        if im.size != (w, h):
            im = im.resize((w, h), Image.LANCZOS)
        for nm, kw in lista:
            if nm == "congelar":
                if kw["t0"] <= t <= kw["t1"]:
                    base = originales[min(len(fs) - 1, int(round(kw["t0"] * fps)))]
                    k = min(1.0, (t - kw["t0"]) / 0.08)
                    g = _gris(base, kw.get("gris", 0.9) * k)
                    im = Image.eval(g, lambda v, k=k: int(v * (1 - 0.18 * k)))
                continue
            im = EFECTOS[nm](im, t, **kw)
        im.save(os.path.join(d, fn))


def _demo(out):
    """Hoja de prueba: un fondo de colores con cada efecto en su momento fuerte."""
    base = Image.new("RGB", (W, H))
    dd = ImageDraw.Draw(base)
    for k in range(12):
        dd.rectangle((0, k * H // 12, W, (k + 1) * H // 12), fill=(40 + 15 * k, 120, 200 - 12 * k))
    pruebas = [("destello", dict(t0=0), 0.05), ("onda", dict(t0=0, x=540, y=900), 0.15),
               ("golpe", dict(t0=0), 0.05), ("vineta", dict(t0=0, t1=2), 0.6),
               ("resplandor", dict(t0=0), 0.25), ("grietas", dict(t0=0, x=540, y=1000), 0.3),
               ("cortinilla", dict(t0=0), 0.12), ("rebobinado", dict(t0=0, t1=2), 0.1),
               ("etiqueta", dict(t0=0, t1=2, texto="THOMPSON", x=540, y=500), 0.5),
               ("placa", dict(t0=0, t1=2, titulo="COFFS HARBOUR, 2001", sub="Australia - Samoa Americana"), 0.5),
               ("letras", dict(t0=0, t1=None, texto="¿POR QUÉ?", color="amarillo"), 0.25)]
    tiles = []
    for nm, kw, t in pruebas:
        tiles.append(EFECTOS[nm](base.copy(), t, **kw).resize((270, 480)))
    hoja = Image.new("RGB", (270 * 6, 480 * 2), (0, 0, 0))
    for k, tl in enumerate(tiles):
        hoja.paste(tl, ((k % 6) * 270, (k // 6) * 480))
    hoja.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "--demo":
        _demo(sys.argv[2])
