"""Rótulos 2D del estilo «vinilo»: una línea corta arriba y un grito grande abajo en mayúsculas, con contorno
grueso, sombra y algo inclinado. Se dibujan con PIL sobre una capa transparente del tamaño del vídeo.

    from ytauto.b3d.rotulos import capa, sobre
    capa(1080, 1920, arriba="se hunde... *¡Glup!*", grande="¡GLUP!").save("capa.png")
    sobre("f_0001.png", "f_0001_rot.png", arriba=..., grande=...)

En `arriba`, el texto entre *asteriscos* sale en amarillo. Para un vídeo, superpón capa.png con ffmpeg
(overlay) en el tramo que toque.
"""
from __future__ import annotations

import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FUENTES = ("/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
           "C:/Windows/Fonts/ariblk.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FUENTES_LINEA = ("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "C:/Windows/Fonts/arialbd.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")

# relleno, contorno: combinaciones de alto contraste
COLORES = {
    "amarillo": ((255, 214, 0), (25, 20, 30)),
    "blanco": ((255, 255, 255), (20, 20, 28)),
    "rojo": ((240, 35, 40), (255, 255, 255)),
    "verde": ((60, 220, 90), (15, 40, 20)),
}


def _fuente(cands, size):
    for f in cands:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size)


def _ajusta(texto, cands, w_max, size):
    while size > 20:
        f = _fuente(cands, size)
        x0, _, x1, _ = f.getbbox(texto)
        if x1 - x0 <= w_max:
            return f
        size -= 4
    return _fuente(cands, size)


def _linea(d, w, y, texto, f, borde):
    """Línea de arriba: blanca con contorno negro; lo que va entre *...* en amarillo."""
    trozos, ama = [], False
    for i, t in enumerate(texto.split("*")):
        if t:
            trozos.append((t, ama))
        ama = not ama
    total = sum(d.textlength(t, font=f) for t, _ in trozos)
    x = (w - total) / 2
    for t, a in trozos:
        d.text((x, y), t, font=f, fill=(255, 214, 0) if a else (255, 255, 255), stroke_width=borde,
               stroke_fill=(15, 15, 20))
        x += d.textlength(t, font=f)


def _grande(w, h, texto, color, inclina):
    relleno, contorno = COLORES.get(color, COLORES["amarillo"])
    size = int(h * 0.105)
    f = _ajusta(texto, FUENTES, int(w * 0.86), size)
    borde = max(6, int(f.size * 0.11))
    x0, y0, x1, y1 = f.getbbox(texto, stroke_width=borde)
    tw, th = x1 - x0 + 40, y1 - y0 + 40
    t = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.text((20 - x0, 20 - y0), texto, font=f, fill=relleno, stroke_width=borde, stroke_fill=contorno)
    # brillo de arriba: franja más clara en la mitad superior de las letras
    alfa = Image.new("L", t.size, 0)
    ImageDraw.Draw(alfa).text((20 - x0, 20 - y0), texto, font=f, fill=255)
    brillo = Image.new("RGBA", t.size, (255, 255, 255, 0))
    mask = Image.new("L", t.size, 0)
    ImageDraw.Draw(mask).rectangle((0, 0, tw, int(th * 0.45)), fill=70)
    from PIL import ImageChops
    brillo.putalpha(ImageChops.multiply(alfa, mask))
    t = Image.alpha_composite(t, brillo)
    # sombra dura desplazada
    sombra = Image.new("RGBA", t.size, (0, 0, 0, 0))
    sombra.putalpha(t.getchannel("A").point(lambda v: int(v * 0.6)))
    sombra = sombra.filter(ImageFilter.GaussianBlur(3))
    out = Image.new("RGBA", (tw + 16, th + 16), (0, 0, 0, 0))
    out.alpha_composite(sombra, (12, 14))
    out.alpha_composite(t, (0, 0))
    return out.rotate(inclina, resample=Image.BICUBIC, expand=True)


def capa(w, h, arriba="", grande="", color="amarillo", inclina=4.0, alto_grande=0.8):
    """Capa RGBA (w×h) con la línea de arriba y el rótulo grande centrado a `alto_grande` de la altura."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if arriba:
        f = _ajusta(arriba.replace("*", ""), FUENTES_LINEA, int(w * 0.9), int(h * 0.042))
        _linea(d, w, int(h * 0.075), arriba, f, max(4, int(f.size * 0.16)))
    if grande:
        g = _grande(w, h, grande.upper(), color, inclina)
        im.alpha_composite(g, (max(0, (w - g.width) // 2), max(0, int(h * alto_grande - g.height / 2))))
    return im


def sobre(png_in, png_out, **kw):
    base = Image.open(png_in).convert("RGBA")
    base.alpha_composite(capa(base.width, base.height, **kw))
    base.convert("RGB").save(png_out)
    return png_out


if __name__ == "__main__":
    # python -m ytauto.b3d.rotulos ENTRADA.png SALIDA.png "línea de *arriba*" "¡GRANDE!" [color]
    sobre(sys.argv[1], sys.argv[2], arriba=sys.argv[3], grande=sys.argv[4],
          color=sys.argv[5] if len(sys.argv) > 5 else "amarillo")
