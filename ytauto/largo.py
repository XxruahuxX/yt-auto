"""Montaje de un vídeo largo horizontal (1920x1080): dos torres de goles que crecen año a año.

Uso: python -m ytauto.largo GUION.yaml PIEZAS SALIDA.mp4            vídeo entero (4 procesos)
     python -m ytauto.largo GUION.yaml PIEZAS --fotos CARPETA 3.5,20  fotogramas sueltos (segundos)
     python -m ytauto.largo GUION.yaml PIEZAS --miniatura SALIDA.jpg
     python -m ytauto.largo GUION.yaml PIEZAS --mapa                 inicio de cada escena y capítulos de YouTube
     python -m ytauto.largo GUION.yaml PIEZAS --voz N                 pide a Gemini la voz del grupo N

PIEZAS es la salida de ytauto/b3d/largo_sprites.py. La voz sale siempre de la caché de Gemini «Orus»: si falta una
frase, el montaje se para; no usa otra voz. Junto al vídeo deja los subtítulos (.srt) y los capítulos (.txt)."""
from __future__ import annotations

import difflib
import json
import math
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

from . import audio, tts_gemini

W, H, FPS = 1920, 1080, 24
PX, PX_EDAD = 6.0, 4.8                      # píxeles por gol en las torres (por edad hay más distancia entre las dos)
TX = {"cr7": 520, "messi": 1400}            # centro de cada torre
BW = 380                                    # ancho de los bloques
SUELO = 915                                 # y del suelo al empezar
PIE = 764                                   # y de los pies dentro del clip (860 de alto)
NOMBRE = {"cr7": "CRISTIANO", "messi": "MESSI"}
COLOR = {"cr7": (226, 40, 58), "messi": (70, 156, 236)}
ORO, BLANCO, TINTA = (255, 205, 64), (255, 255, 255), (16, 20, 38)
FUENTE = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
CAP = 1.9                                   # segundos de la cortinilla de capítulo
COLA = 7.0                                  # final para la pantalla final de YouTube


# ================================================================== dibujo
def _pre(im: Image.Image | np.ndarray) -> np.ndarray:
    """RGBA con el color multiplicado por la transparencia (así se puede escalar y mezclar sin bordes negros)."""
    a = np.asarray(im).astype(np.uint16)
    a = a.copy()
    a[..., :3] = (a[..., :3] * a[..., 3:4] + 127) // 255
    return a.astype(np.uint8)


def pega(dst: np.ndarray, src: np.ndarray, x: float, y: float, esc: float = 1.0, alfa: float = 1.0,
         ax: float = 0.5, ay: float = 0.5) -> None:
    """Coloca src (premultiplicado) con su punto (ax, ay) en (x, y)."""
    if alfa <= 0.004 or esc <= 0.01:
        return
    if abs(esc - 1) > 0.002:
        src = cv2.resize(src, (max(1, round(src.shape[1] * esc)), max(1, round(src.shape[0] * esc))),
                         interpolation=cv2.INTER_AREA if esc < 1 else cv2.INTER_LINEAR)
    h, w = src.shape[:2]
    x0, y0 = round(x - w * ax), round(y - h * ay)
    a, b, c, d = max(0, x0), max(0, y0), min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if a >= c or b >= d:
        return
    s = src[b - y0:d - y0, a - x0:c - x0]
    if alfa < 0.996:
        s = cv2.convertScaleAbs(s, alpha=alfa)
    z = dst[b:d, a:c]
    inv = cv2.cvtColor(255 - s[..., 3], cv2.COLOR_GRAY2RGB)
    dst[b:d, a:c] = cv2.add(cv2.multiply(z, inv, scale=1 / 255), s[..., :3])


@lru_cache(maxsize=64)
def fuente(t: int):
    return ImageFont.truetype(FUENTE, t)


@lru_cache(maxsize=900)
def texto(s: str, tam: int, col=BLANCO, borde: int = 0, bcol=TINTA, relieve: int = 0) -> np.ndarray:
    """Texto con contorno y relieve hacia abajo (parece un rótulo de plástico)."""
    f = fuente(tam)
    m = borde + relieve + 6
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=borde)
    im = Image.new("RGBA", (x1 - x0 + 2 * m, y1 - y0 + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = (m - x0, m - y0)
    osc = tuple(int(c * 0.55) for c in col)
    if borde:
        for k in range(relieve, -1, -2):
            d.text((p[0], p[1] + k), s, font=f, fill=bcol, stroke_width=borde, stroke_fill=bcol)
    for k in range(relieve, 0, -1):
        d.text((p[0], p[1] + k), s, font=f, fill=osc)
    d.text(p, s, font=f, fill=col)
    if relieve:                                  # brillo: la mitad de arriba, más clara
        luz = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(luz).text(p, s, font=f, fill=tuple(min(255, int(c + (255 - c) * 0.45)) for c in col))
        ar = np.asarray(luz).copy()
        g = np.clip(1.15 - 2.0 * np.arange(ar.shape[0]) / ar.shape[0], 0, 1)[:, None]
        ar[..., 3] = (ar[..., 3] * g).astype(np.uint8)
        im.alpha_composite(Image.fromarray(ar))
    return _pre(im)


@lru_cache(maxsize=200)
def placa(w: int, h: int, col=TINTA, alfa: int = 225, r: int = 26, filo=None) -> np.ndarray:
    k = 2
    im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((3, 3, w * k - 4, h * k - 4), r * k, fill=(*col, alfa),
                                         outline=(*filo, 255) if filo else None, width=5 * k if filo else 0)
    return _pre(im.resize((w, h), Image.LANCZOS))


def rebote(x: float) -> float:
    """0→1 con un poco de rebote (x en 0-1)."""
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def suave(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def miles(n: int) -> str:
    return f"{n:,}".replace(",", ".")


# ================================================================== piezas 3D
class Piezas:
    def __init__(self, base: Path):
        self.base = base

    @lru_cache(maxsize=400)
    def marco(self, clip: str, f: int, esc100: int) -> np.ndarray:
        im = Image.open(self.base / clip / f"f_{f:03d}.png").convert("RGBA")
        a = _pre(im)
        e = esc100 / 100
        if esc100 != 100:
            a = cv2.resize(a, (round(a.shape[1] * e), round(a.shape[0] * e)),
                           interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC)
        return a

    def hay(self, clip: str) -> bool:
        return (self.base / clip / "listo").exists()

    @lru_cache(maxsize=80)
    def largo(self, clip: str) -> int:
        n = len(list((self.base / clip).glob("f_???.png")))
        if not n:
            raise FileNotFoundError(f"Falta el clip {clip} en {self.base}")
        return n

    def crack(self, dst, quien, cam, gesto, t, x, y_pies, esc=0.62, alfa=1.0, pop=1.0):
        """Dibuja al crack con los pies en (x, y_pies). El clip va de ida y vuelta: no hay salto al repetirse."""
        clip = f"{quien}_{cam}_{gesto}"
        n = self.largo(clip)
        k = int(max(0.0, t) * FPS) % max(1, 2 * n - 2)
        f = k + 1 if k < n else 2 * n - 1 - k
        im = self.marco(clip, f, round(esc * 100))
        y_pies -= max(0, self.planta(clip, f) - self.planta(clip.rsplit("_", 1)[0] + "_idle", 1)) * esc
        pega(dst, im, x, y_pies, pop, alfa, 0.5, PIE / 860)

    @lru_cache(maxsize=1200)
    def planta(self, clip: str, f: int) -> int:
        """Fila más baja del personaje: al coger impulso los pies bajan de más y se corrige al colocarlo."""
        a = np.asarray(Image.open(self.base / clip / f"f_{f:03d}.png").getchannel("A"))
        return int(np.flatnonzero((a > 60).any(1))[-1])

    @lru_cache(maxsize=1600)
    def bloque(self, color: str, h: int, tono: int) -> np.ndarray:
        """Bloque de BW de ancho y h de alto: los bordes redondeados no se deforman, solo se estira el centro."""
        a = self._bloque(color)
        tapa, base = 78, 26                                     # cara de arriba y canto de abajo
        h = max(h, 6)
        cen = cv2.resize(a[tapa:a.shape[0] - base], (a.shape[1], max(1, h - base)), interpolation=cv2.INTER_LINEAR)
        out = np.vstack([a[:tapa], cen, a[-base:]] if h > base else [a[:tapa], a[-h:]])
        if tono:
            out = out.copy()
            out[..., :3] = cv2.convertScaleAbs(out[..., :3], alpha=0.86)
        return out

    @lru_cache(maxsize=8)
    def _bloque(self, color: str) -> np.ndarray:
        im = Image.open(self.base / f"bloque_{color}" / "f_001.png").convert("RGBA")
        im = im.crop(im.getbbox())
        return _pre(im.resize((BW, round(im.height * BW / im.width)), Image.LANCZOS))

    @lru_cache(maxsize=30)
    def suelta(self, clip: str, ancho: int) -> np.ndarray:
        im = Image.open(self.base / clip / "f_001.png").convert("RGBA")
        im = im.crop(im.getbbox())
        return _pre(im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS))

    @lru_cache(maxsize=4)
    def fondo(self, clip: str, borroso: int = 0) -> np.ndarray:
        a = np.asarray(Image.open(self.base / clip / "f_001.png").convert("RGB").resize((W, H), Image.LANCZOS)).copy()
        lut = ((np.arange(256) / 255) ** 1.7 * 248).astype(np.uint8)          # Blender lo saca muy claro: se oscurece
        a = cv2.LUT(a, lut)
        if borroso:                                             # a un cuarto de tamaño: mismo resultado, mucho antes
            p = cv2.GaussianBlur(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), borroso / 4)
            a = cv2.resize(p, (W, H), interpolation=cv2.INTER_LINEAR)
        return a


# ================================================================== voz y tiempos
def _wav(spec, sc) -> Path:
    p = tts_gemini.cached(sc["say"], spec["voice_style"])
    if p is None:
        raise RuntimeError(f"Falta la voz Orus de «{sc['say'][:50]}» (python -m ytauto.largo GUION PIEZAS --voz {sc['grupo']})")
    return p


def palabras(spec, piezas: Path) -> dict[str, list[float]]:
    """Segundo en que empieza cada palabra del guion, medido con Whisper sobre la voz (se guarda en PIEZAS)."""
    reg = piezas / "tiempos.json"
    hecho = json.loads(reg.read_text()) if reg.exists() else {}
    modelo = None
    for sc in spec["scenes"]:
        wav = _wav(spec, sc)
        if wav.stem in hecho:
            continue
        if modelo is None:
            from faster_whisper import WhisperModel
            modelo = WhisperModel("small", device="cpu", compute_type="int8")
        x = audio.read_wav(wav)
        x16 = np.interp(np.arange(0, len(x), audio.SR / 16000), np.arange(len(x)), x).astype(np.float32)
        segs, _ = modelo.transcribe(x16, language="es", word_timestamps=True, initial_prompt=sc["say"])
        oido = [w for s in segs for w in s.words]
        g = [tts_gemini._norm(w) for w in sc["say"].split()]
        ini: list[float | None] = [None] * len(g)
        sm = difflib.SequenceMatcher(a=g, b=[tts_gemini._norm(w.word) for w in oido], autojunk=False)
        for b in sm.get_matching_blocks():
            for k in range(b.size):
                ini[b.a + k] = float(oido[b.b + k].start)
        # palabras que Whisper escribe de otra forma (cifras): se reparten por longitud entre las vecinas
        pos = np.cumsum([0] + [len(w) + 1 for w in g])
        xs = [pos[i] for i, v in enumerate(ini) if v is not None]
        ys = [v for v in ini if v is not None]
        d = tts_gemini._dur(wav)
        if not xs or xs[0] > 0:
            xs, ys = [0, *xs], [0.0, *ys]
        xs, ys = [*xs, pos[-1]], [*ys, d]
        hecho[wav.stem] = [round(float(v), 3) for v in np.interp(pos[:-1], xs, ys)]
        reg.write_text(json.dumps(hecho))
    return hecho


class Escena:
    def __init__(self, sc, t0, voz, ini):
        self.id, self.say, self.cap = sc["id"], sc["say"], sc.get("capitulo")
        self.t0, self.voz, self.ini = t0, voz, ini
        self.v0 = t0 + (CAP if self.cap else 0.12)              # la voz empieza aquí
        self.t1 = self.v0 + voz + sc.get("pausa", 0.38)

    def en(self, frase: str | None) -> float:
        """Segundo absoluto en que se dice `frase`."""
        if frase is None:
            return self.v0
        ws, fr = [tts_gemini._norm(w) for w in self.say.split()], [tts_gemini._norm(w) for w in frase.split()]
        for i in range(len(ws) - len(fr) + 1):
            if ws[i:i + len(fr)] == fr:
                return self.v0 + self.ini[i]
        raise ValueError(f"«{frase}» no está en la escena {self.id}")


# ================================================================== qué pasa en cada escena
# crece: (quién, año o edad, frase, segundos)   ropa: (quién, camiseta, frase)   gesto: (quién, gesto, frase, segundos)
AMBOS = ("cr7", "messi")
TORRE = {
    "reglas": dict(),
    "a2002": dict(crece=[("cr7", 2002, "marca sus primeros", 1.8)]),
    "a2004": dict(ropa=[("cr7", "united", "Manchester")],
                  crece=[("cr7", 2003, "un solo gol", 0.6), ("cr7", 2004, "ya son trece", 1.2)],
                  gesto=[("cr7", "triste", "le cuesta", 2.6)]),
    "a2005": dict(crece=[("messi", 2005, "marca al Albacete", 1.2), ("cr7", 2005, "Pero al acabar", 1.3)],
                  gesto=[("messi", "salto", "Es su primer", 1.6)]),
    "a2007": dict(crece=[("cr7", 2006, None, 1.1), ("messi", 2006, "contra doce", 0.9),
                         ("cr7", 2007, "treinta y cuatro", 1.1), ("messi", 2007, "contra treinta y", 1.1)],
                  gesto=[("cr7", "salto", "Cristiano tiene", 1.6)]),
    "a2008": dict(crece=[("cr7", 2008, None, 1.5), ("messi", 2008, "Balón de Oro", 1.3)],
                  gesto=[("cr7", "salto", "sesenta goles", 1.8)]),
    "a2009": dict(crece=[("messi", 2009, "marca 41", 1.5), ("cr7", 2009, "Cristiano 30", 1.1)],
                  gesto=[("messi", "salto", "Es el primer", 2.0)]),
    "a2010": dict(ropa=[("cr7", "madrid", None)],
                  crece=[("messi", 2010, "se dispara", 1.7), ("cr7", 2010, "se dispara", 1.7)]),
    "a2011": dict(crece=[("cr7", 2011, "Cristiano sesenta", 1.4), ("messi", 2011, "Messi cincuenta", 1.4)],
                  gesto=[("cr7", "chulo", None, 1.6), ("messi", "chulo", None, 1.6)]),
    "a2012": dict(crece=[("cr7", 2012, "Cristiano marca", 1.6), ("messi", 2012, "Porque Messi", 2.6)],
                  gesto=[("cr7", "sorpresa", "Porque Messi", 6)]),
    "diez": dict(gesto=[("cr7", "sorpresa", None, 4.0), ("messi", "chulo", None, 4.8)]),
    "a2013": dict(crece=[("cr7", 2013, "Responde", 2.0), ("messi", 2013, "se queda en", 1.4)],
                  gesto=[("cr7", "chulo", None, 1.4), ("messi", "triste", "Messi se lesiona", 5)]),
    "a2015": dict(crece=[("cr7", 2014, None, 1.2), ("messi", 2014, "contra cincuenta y ocho", 1.0),
                         ("cr7", 2015, "cincuenta y siete", 1.2), ("messi", 2015, "contra cincuenta y dos", 1.0)],
                  gesto=[("cr7", "salto", "Tres años", 2.2)]),
    "a2018": dict(crece=[("messi", 2016, "2016", 1.0), ("cr7", 2016, "2016", 1.0), ("messi", 2017, "2017 y", 1.0),
                         ("cr7", 2017, "2017 y", 1.0), ("messi", 2018, "gana los tres", 1.0),
                         ("cr7", 2018, "gana los tres", 1.0)],
                  gesto=[("messi", "salto", "gana los tres", 1.8), ("messi", "chulo", "los gana por", 4)]),
    "a2019": dict(ropa=[("cr7", "juve", "la Juventus")],
                  crece=[("messi", 2019, "Messi marca", 1.4), ("cr7", 2019, "Messi marca", 1.4)]),
    "a2021": dict(ropa=[("messi", "psg", "se va a París"), ("cr7", "united", "vuelve a Manchester")],
                  crece=[("cr7", 2020, "2020 y", 1.1), ("messi", 2020, "2020 y", 1.1), ("cr7", 2021, "son de", 1.1),
                         ("messi", 2021, "son de", 1.1)],
                  gesto=[("messi", "triste", "Messi deja", 2.6)]),
    "a2022": dict(ropa=[("messi", "arg", "levanta la")],
                  crece=[("cr7", 2022, "marca dieciséis", 1.1), ("messi", 2022, "Messi marca", 1.3)],
                  gesto=[("cr7", "triste", "su peor", 9), ("messi", "salto", "la Copa del", 3)]),
    "a2023": dict(ropa=[("cr7", "nassr", "Arabia"), ("messi", "miami", "2023 marca")],
                  crece=[("cr7", 2023, "2023 marca", 1.8), ("messi", 2023, "2023 marca", 1.4)],
                  gesto=[("cr7", "chulo", "Nadie en", 4)]),
    "a2024": dict(crece=[("cr7", 2024, "llega al", 1.5), ("messi", 2024, "Messi en", 1.3)],
                  gesto=[("cr7", "salto", "Es la ventaja", 2.4)]),
    "a2026": dict(ropa=[("messi", "arg", "con ocho goles")],
                  crece=[("messi", 2025, "Messi gana", 1.4), ("cr7", 2025, "Messi gana", 1.2),
                         ("messi", 2026, "también gana", 1.4), ("cr7", 2026, "también gana", 1.2)],
                  gesto=[("messi", "salto", "con ocho goles", 2.4)]),
    "final": dict(ropa=[("cr7", "por", None), ("messi", "arg", None)],
                  gesto=[("cr7", "salto", "Gana Cristiano", 2.4), ("messi", "chulo", "Gana Cristiano", 3)]),
    "mil": dict(gesto=[("cr7", "yo", "A Cristiano", 2.6), ("messi", "yo", "A Messi", 3)]),
}
EDAD = {
    "e20": dict(crece=[("cr7", 17, None, 0.6), ("cr7", 18, None, 0.6), ("messi", 18, None, 0.6),
                       ("cr7", 19, "Con 19", 1.1), ("messi", 19, "Con 19", 1.1), ("cr7", 20, "Pero con", 1.2),
                       ("messi", 20, "Pero con", 1.2)], gesto=[("messi", "salto", "Messi ya le", 2)]),
    "e25": dict(crece=[(q, a, None, 0.62) for a in range(21, 26) for q in AMBOS],
                gesto=[("messi", "salto", "Messi 319", 1.6), ("cr7", "sorpresa", "Cristiano 206", 3)]),
    "e36": dict(crece=[(q, a, None, 0.5) for a in range(26, 37) for q in AMBOS],
                gesto=[("cr7", "chulo", "Y con 36", 4)]),
    "e39": dict(crece=[(q, a, None, 0.75) for a in range(37, 40) for q in AMBOS],
                gesto=[("messi", "salto", "Gana Messi", 3), ("cr7", "triste", "Gana Messi", 3)]),
}
AVISOS = {                                  # (texto, frase, segundos): cartelito dorado entre las dos torres
    "reglas": [("1 gol oficial = 1 escalón", "Cada gol", 1.7), ("Club + selección", "con su selección", 1.8),
               ("Salida: 2002", "Empezamos", 3)],
    "a2002": [("Sporting, 17 años", "Cristiano tiene", 3.6)],
    "a2004": [("Manchester United", "Manchester", 3)],
    "a2005": [("1 de mayo de 2005", "Primero de", 2.2), ("Primer gol de Messi", "Es su primer", 2)],
    "a2007": [("Más del doble", "más del doble", 2)],
    "a2008": [("Primer Balón de Oro", "Balón de Oro", 2)],
    "a2009": [("Primer año de Messi", "Es el primer", 2)],
    "a2010": [("Real Madrid", "ya en el", 1.8)],
    "a2011": [("Por un solo gol", "por un solo", 3.4)],
    "diez": [("De +60 a +10", "que era de", 2.2), ("Lo más cerca", "Desde entonces", 3)],
    "a2013": [("Su mejor año: 69", "el mejor año", 2.2)],
    "a2015": [("3 años seguidos", "Tres años", 2.4)],
    "a2018": [("Por 4, por 1 y por 2", "los gana por", 3)],
    "a2019": [("Juventus", "la Juventus", 2)],
    "a2021": [("672 goles con el Barça", "Barcelona después", 2.2), ("París", "se va a París", 1.5),
              ("Manchester, otra vez", "vuelve a Manchester", 1.8)],
    "a2022": [("Campeón del mundo", "levanta la", 2.4)],
    "a2023": [("Al-Nassr", "Arabia", 1.8), ("Máximo goleador de 2023", "Nadie en", 2.4)],
    "a2024": [("Gol 900", "llega al", 1.8), ("Inter Miami", "Messi en", 1.6), ("Máxima ventaja", "Es la ventaja", 3)],
    "a2026": [("8 goles en el Mundial", "con ocho goles", 2.4)],
    "e25": [("113 goles más", "Messi 319", 2.6)],
    "e36": [("A solo 18", "solo dieciocho", 2)],
    "mil": [("Le faltan 8", "A Cristiano", 2.4), ("Le faltan 63", "A Messi", 2)],
}
ROPA_ANO = {"cr7": [(2002, "sporting"), (2003, "united"), (2010, "madrid"), (2019, "juve"), (2022, "united"), (2023, "nassr")],
            "messi": [(2002, "barca"), (2022, "psg"), (2024, "miami"), (2026, "arg")]}


def _ropa_ano(q, ano):
    return [c for a, c in ROPA_ANO[q] if a <= ano][-1]


class Carrera:
    """Estado de las torres en cada segundo: goles, camiseta y gesto. etiqueta: 'año' o 'edad'."""

    def __init__(self, escenas, plan, spec, edad=False):
        self.edad, self.crece, self.ropa, self.gesto = edad, [], [], []
        self.px = PX_EDAD if edad else PX
        self.ini, self.fin = escenas[0].t0, escenas[-1].t1
        nac = spec["nacidos"]
        for e in escenas:
            p = plan[e.id]
            previo: dict[tuple, float] = {}
            for q, k, fr, d in p.get("crece", []):
                t = e.en(fr)
                t = max(t, previo.get((q, fr), 0.0))            # varias seguidas con la misma frase: una detrás de otra
                previo[(q, fr)] = t + d
                g = spec["goles"][q].get(k + nac[q] if edad else k, 0)
                self.crece.append((t, t + d, q, k, g))
                if edad:
                    self.ropa.append((t, q, _ropa_ano(q, k + nac[q])))
            self.ropa += [(e.en(fr), q, c) for q, c, fr in p.get("ropa", [])]
            self.gesto += [(e.en(fr), e.en(fr) + d, q, g) for q, g, fr, d in p.get("gesto", [])]
        self.crece.sort()
        self.ropa.sort()
        self.ropa_ini = {"cr7": "sporting", "messi": "barca"}
        self.sale = next(t for t, _, q, _, _ in self.crece if q == "messi") - (2.6 if not edad else 99)
        # cámara: sigue el punto medio de las dos cimas, suavizada
        ts = np.arange(self.ini - 2, self.fin + 2, 1 / FPS)
        tt = np.array([[self.total(q, t) for q in AMBOS] for t in ts]) * self.px
        m = np.maximum(tt.mean(1), tt.max(1) - 215)             # sin cortar nunca la cabeza del que va más alto
        s = 0.42 * FPS
        k = np.exp(-0.5 * (np.arange(-60, 61) / s) ** 2)
        m = np.convolve(np.pad(m, 60, mode="edge"), k / k.sum(), mode="valid")
        self._ts, self._cam = ts, np.maximum(0, m - (SUELO - 700))

    def total(self, q, t):
        return sum(g * suave((t - a) / (b - a)) for a, b, qq, _, g in self.crece if qq == q and t > a)

    def cam(self, t):
        return float(np.interp(t, self._ts, self._cam))

    def bloques(self, q, t):
        z = 0.0
        for a, b, qq, k, g in self.crece:
            if qq == q and t > a:
                v = g * suave((t - a) / (b - a))
                yield z, v, k, g
                z += v

    def camiseta(self, q, t):
        c, desde = self.ropa_ini[q], -9.0
        for tt, qq, cc in self.ropa:
            if qq == q and tt <= t and cc != c:
                c, desde = cc, tt
        return c, desde

    def pose(self, q, t):
        for a, b, qq, g in reversed(self.gesto):
            if qq == q and a <= t < b:
                return g, t - a
        for a, b, qq, k, g in self.crece:                       # mientras sube su torre, salta
            if qq == q and a <= t < b + 0.35 and g > 20 and not self.edad:
                return "salto", t - a
        return "idle", t

    def etiqueta(self, t):
        k = [k for a, _, _, k, _ in self.crece if a <= t]
        return max(k) if k else None

    def ano(self, q, k, t):
        """Goles que lleva q en el año/edad k (para el marcador del año)."""
        return sum(round(g * suave((t - a) / (b - a))) for a, b, qq, kk, g in self.crece if qq == q and kk == k and t > a)

    def ambos(self, k, t):
        return {qq for a, b, qq, kk, _ in self.crece if kk == k and t > a} == set(AMBOS)


# ================================================================== fondo de las torres
CIELO = [(0, (150, 208, 250)), (1500, (92, 168, 240)), (2700, (70, 120, 214)), (3600, (112, 92, 190)),
         (4300, (206, 104, 140)), (4900, (96, 56, 130)), (5700, (24, 24, 74)), (7600, (8, 10, 34))]


@lru_cache(maxsize=1)
def cielo() -> np.ndarray:
    """Tira de cielo de 8.200 px: día abajo, atardecer y noche con estrellas arriba."""
    n = 8200
    hs = np.arange(n)[::-1]
    col = np.stack([np.interp(hs, [h for h, _ in CIELO], [c[i] for _, c in CIELO]) for i in range(3)], -1)
    a = np.repeat(col[:, None, :], W, 1)
    a = (a + np.random.default_rng(1).uniform(-0.5, 0.5, (n, W, 1))).round().clip(0, 255).astype(np.uint8)   # sin bandas
    rng = random.Random(5)
    for _ in range(1100):
        h = rng.uniform(4700, 8190)
        if rng.random() > (h - 4600) / 1500:
            continue
        c = int(rng.uniform(150, 255))
        cv2.circle(a, (rng.randrange(W), int(n - 1 - h)), rng.choice((1, 1, 1, 2, 2, 3)), (c, c, min(255, c + 15)), -1, cv2.LINE_AA)
    return a


@lru_cache(maxsize=1)
def nubes():
    rng = random.Random(11)
    out = []
    for i in range(34):
        prof = rng.uniform(0.35, 0.85)
        out.append((rng.uniform(500, 5200) * prof + 120, rng.uniform(-200, W + 200), prof, rng.randrange(4), rng.uniform(5, 16)))
    return sorted(out, key=lambda n: n[2])


@lru_cache(maxsize=1)
def _suelo_img(pz: Piezas) -> np.ndarray:
    a = pz.fondo("estadio")
    al = np.clip(np.arange(H) / 260, 0, 1)[:, None] * 255
    rgba = np.dstack([a, np.repeat(al, W, 1).astype(np.uint8)])
    return _pre(rgba)


def fondo_torre(pz: Piezas, cam: float, t: float) -> np.ndarray:
    c = cielo()
    y = int(c.shape[0] - H - min(cam * 0.98, c.shape[0] - H - 2))
    im = c[y:y + H].copy()
    for h, x, prof, k, vel in nubes():
        yy = 760 - (h - cam * prof)
        if -260 < yy < H + 260:
            xx = (x + vel * t + 400) % (W + 800) - 400
            noche = 1 - 0.55 * suave((cam - 3600) / 1500)
            pega(im, pz.suelta(f"nube_{k}", int(260 + 520 * prof)), xx, yy, 1, (0.55 + 0.4 * prof) * noche)
    if cam * 0.9 < H:
        pega(im, _suelo_img(pz), 0, cam * 0.9, ax=0, ay=0)
    return im


# ================================================================== escena de torres
def dibuja_torre(pz, car: Carrera, t: float, e: Escena, mil=False) -> np.ndarray:
    cam = car.cam(t)
    if mil:
        cam += 130 * suave((t - e.t0) / 1.5)
    im = fondo_torre(pz, cam, t)

    def y(z):
        return SUELO + cam - z * car.px
    tot = {q: car.total(q, t) for q in AMBOS}
    if y(1000) > -60:                                           # la meta: cinta dorada de los 1.000
        yy = y(1000) - 78                                       # a ras de la cara de arriba del bloque
        aviso = any(e.en(fr) <= t < e.en(fr) + d for _, fr, d in AVISOS.get(e.id, []))
        a = 0 if aviso and yy < 450 else suave((yy - 330) / 70)
        cv2.rectangle(im, (0, round(yy) - 5), (W, round(yy) + 5), ORO, -1)
        cv2.rectangle(im, (0, round(yy) + 5), (W, round(yy) + 9), (150, 104, 20), -1)
        pega(im, texto("1.000", 104, ORO, 10, TINTA, 8), 960, yy - 74, 1, a)
    for q in AMBOS:
        x = TX[q]
        if y(0) < H + 120:
            pega(im, placa(BW + 60, 40, (236, 238, 246), 255, 12), x, y(0) + 14)
        col = "rojo" if q == "cr7" else "azul"
        for z, v, k, g in car.bloques(q, t):
            alto = round(v * car.px)
            y0 = y(z)
            if y0 < -80 or y0 - alto > H + 90 or alto < 3:
                continue
            b = pz.bloque(col, alto, k % 2)
            pega(im, b, x, y0 + 2, ay=1.0)
            if alto >= 30:
                s = min(92, int(alto * 0.62))
                ym = y0 - alto / 2 + 2
                pega(im, texto(str(round(v)), s, BLANCO, max(2, s // 14), TINTA, max(0, s // 16)), x + 84, ym)
                et = f"{k} años" if car.edad else str(k)
                pega(im, texto(et, max(18, int(s * (0.42 if car.edad else 0.5))), (255, 240, 200), 2), x - 82, ym)
    for q in AMBOS:                                             # personajes, encima de su torre
        x, yp = TX[q], y(tot[q]) - 38
        if q == "messi" and t < car.sale:
            f = 0.5 + 0.5 * math.sin(t * 2.2)
            pega(im, texto("?", 210, (200, 214, 236), 10, TINTA, 10), x, yp - 150 - 10 * f, 1, 0.85)
            continue
        cami, desde = car.camiseta(q, t)
        g, tg = car.pose(q, t)
        if not pz.hay(f"{q}_{cami}_{g}"):
            g, tg = "idle", t
        pop = rebote((t - car.sale) / 0.4) if q == "messi" else 1.0
        dt = t - desde
        if 0 <= dt < 0.3 and not car.edad:
            pop *= 1 + 0.16 * math.sin(math.pi * dt / 0.3)
        pega(im, _sombra(), x, yp + 4)
        pz.crack(im, q, cami, g, tg, x, yp, 0.62, 1.0, pop)
        if 0 <= dt < 0.45 and not car.edad:                     # cambio de equipo: destello
            pega(im, _destello(), x, yp - 200, 0.5 + 1.6 * dt / 0.45, (1 - dt / 0.45) * 0.95)
    _marcadores(im, car, t, tot)
    d = tot["cr7"] - tot["messi"]
    k = car.etiqueta(t)
    if t > car.sale + 1 and abs(d) >= 1.5 and (k is None or car.ambos(k, t)):                     # la diferencia, medida entre las dos cimas
        ya, yb = y(tot["cr7"]) - 30, y(tot["messi"]) - 30
        li = "cr7" if d > 0 else "messi"
        y1, y2 = min(ya, yb), max(ya, yb)
        cv2.line(im, (TX["cr7"] + BW // 2 + 14, round(ya)), (960, round(ya)), BLANCO, 5, cv2.LINE_AA)
        cv2.line(im, (960, round(yb)), (TX["messi"] - BW // 2 - 14, round(yb)), BLANCO, 5, cv2.LINE_AA)
        cv2.line(im, (960, round(y1)), (960, round(y2)), BLANCO, 5, cv2.LINE_AA)
        n = round(abs(d))
        pega(im, placa(236, 118, COLOR[li], 245, 28, BLANCO), 960, (y1 + y2) / 2)
        pega(im, texto(f"+{n}", 66, BLANCO, 3), 960, (y1 + y2) / 2 - 16)
        pega(im, texto(NOMBRE[li], 24, BLANCO), 960, (y1 + y2) / 2 + 37)
    for s, fr, d in AVISOS.get(e.id, []):
        a = e.en(fr)
        if a <= t < a + d:
            r = texto(s, 40, TINTA)
            esc = rebote((t - a) / 0.3) * (1 - suave((t - a - d + 0.2) / 0.2))
            pega(im, placa(r.shape[1] + 44, 76, ORO, 250, 22), 960, 300, esc)
            pega(im, r, 960, 300, esc)
    return im


@lru_cache(maxsize=2)
def _sombra() -> np.ndarray:
    a = np.zeros((60, 260, 4), np.uint8)
    cv2.ellipse(a, (130, 30), (95, 13), 0, 0, 360, (0, 0, 0, 105), -1, cv2.LINE_AA)
    return cv2.GaussianBlur(a, (0, 0), 7)


@lru_cache(maxsize=2)
def _destello() -> np.ndarray:
    yy, xx = np.mgrid[-1:1:360j, -1:1:360j]
    r = np.hypot(xx, yy)
    al = np.clip(1.25 * (1 - r), 0, 1) ** 1.3
    return _pre(np.dstack([np.full((360, 360, 3), 255, np.uint8), (al * 255).astype(np.uint8)]))


def _marcadores(im, car, t, tot):
    for q, x in (("cr7", 158), ("messi", W - 158)):
        if q == "messi" and t < car.sale:
            continue
        pega(im, placa(256, 168, TINTA, 225, 28, COLOR[q]), x, 118)
        pega(im, texto(NOMBRE[q], 30, BLANCO), x, 66)
        pega(im, texto(str(round(tot[q])), 88, BLANCO, 3, COLOR[q], 4), x, 136)
    k = car.etiqueta(t)
    if k is None:
        return
    pega(im, texto(f"{k} AÑOS" if car.edad else str(k), 128 if not car.edad else 104, ORO, 11, TINTA, 9), 960, 92)
    if car.ambos(k, t):
        a, b = car.ano("cr7", k, t), car.ano("messi", k, t)
        pega(im, placa(330, 78, TINTA, 215, 24), 960, 206)
        pega(im, texto(str(a), 50, BLANCO, 5, COLOR["cr7"]), 960 - 86, 206)
        pega(im, texto("a", 28, (190, 200, 220)), 960, 206)
        pega(im, texto(str(b), 50, BLANCO, 5, COLOR["messi"]), 960 + 86, 206)


# ================================================================== escenas de plató
@lru_cache(maxsize=2)
def _plato(pz: Piezas) -> np.ndarray:
    a = pz.fondo("estadio_bajo", 14).astype(np.float32)
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
    v = np.clip(1.0 - 0.5 * (xx ** 2 * 0.7 + yy ** 2 * 0.6), 0.3, 1)[..., None]
    l = np.linspace(0, 1, W)[None, :, None]
    tinte = np.array(COLOR["cr7"]) * (1 - l) + np.array(COLOR["messi"]) * l     # rojo a la izquierda, azul a la derecha
    return ((a * 0.5 + tinte * 0.36) * v).clip(0, 255).astype(np.uint8)


def cartel(im, s, tam, x, y, t, t0, col=BLANCO, borde=12, rel=12, t1=None):
    """Rótulo que aparece con rebote en t0 (y se va en t1)."""
    if t < t0 or (t1 and t > t1):
        return
    pega(im, texto(s, tam, col, borde, TINTA, rel), x, y, rebote((t - t0) / 0.32))


def cuenta(im, n, tam, x, y, t, t0, d=0.9, col=BLANCO, fmt=miles):
    if t < t0:
        return
    v = round(n * suave((t - t0) / d))
    lat = 1 + 0.12 * math.sin(math.pi * min(1, max(0, (t - t0 - d) / 0.25)))
    pega(im, texto(fmt(v), tam, col, 13, TINTA, 13), x, y, rebote((t - t0) / 0.3) * lat)


def dibuja_plato(pz, e: Escena, t: float, spec) -> np.ndarray:
    im = _plato(pz).copy()
    g = spec["goles"]
    tc, tm = sum(g["cr7"].values()), sum(g["messi"].values())
    s, dt = e.id, t - e.t0
    XC, XM, Y = 330, W - 330, 1035
    zoom = 1.0 + 0.012 * dt

    def dos(gc="idle", gm="idle", cc="por", cm="arg", esc=1.18, tgc=None, tgm=None):
        en = rebote(dt / 0.45) if e.cap is None and s != "gancho" else 1.0
        for q, c, gg, x, tt, lado in (("cr7", cc, gc, XC, tgc, -1), ("messi", cm, gm, XM, tgm, 1)):
            pega(im, _sombra(), x, Y, 2.0)
            pz.crack(im, q, c, gg, t if tt is None else max(0, t - tt), x + lado * (1 - en) * 700, Y, esc, 1.0, zoom)

    def nombres(y=120):
        pega(im, texto("CRISTIANO", 58, BLANCO, 8, COLOR["cr7"]), 700, y)
        pega(im, texto("MESSI", 58, BLANCO, 8, COLOR["messi"]), W - 700, y)

    if s == "gancho":
        a, b, c = e.t0 + 0.1, e.en("Messi 937"), e.en("Más de mil")
        dos("salto", "salto" if t >= b else "chulo", tgm=b)
        if t < c:
            nombres()
            cuenta(im, tc, 220, 700, 300, t, a, 1.1)
            cuenta(im, tm, 220, W - 700, 300, t, b, 0.9)
        else:
            cuenta(im, tc + tm, 300, 960, 330, t, c, 0.8, ORO)
            cartel(im, "GOLES ENTRE LOS DOS", 66, 960, 545, t, c + 0.3)
    elif s == "trampa":
        dos("chulo", "chulo")
        cartel(im, "CAMBIA UNA REGLA…", 82, 960, 240, t, e.en("cambias una"))
        cartel(im, "CAMBIA EL GANADOR", 82, 960, 390, t, e.en("el ganador"), ORO)
        cartel(im, "?", 330, 960, 690, t, e.en("Esa regla"), ORO)
    elif s == "r2012":
        x = 520
        pega(im, _destello(), x, 560, 3.4 + 0.12 * math.sin(t * 5), 0.5)
        pega(im, _sombra(), x, Y, 2.0)
        pz.crack(im, "messi", "barca", "salto", t, x, Y, 1.22, 1, zoom)
        cuenta(im, 91, 470, 1310, 350, t, e.t0 + 0.05, 0.5, ORO)
        cartel(im, "GOLES EN 2012", 86, 1310, 620, t, e.t0 + 0.5)
        cartel(im, "Récord anterior: 85", 62, 1310, 790, t, e.en("récord de Gerd"))
        cartel(im, "Gerd Müller, 1972", 52, 1310, 880, t, e.en("Gerd Müller"), (190, 215, 245))
    elif s == "nueve":
        a, b = e.en("Messi 529"), e.en("Cristiano 515")
        dos("idle" if t < b else "chulo", "salto" if a <= t < a + 1.6 else "idle", "madrid", "barca", tgm=a)
        cartel(im, "2010 – 2018", 120, 960, 130, t, e.t0 + 0.3, ORO)
        cuenta(im, 515, 165, 735, 390, t, b)
        cuenta(im, 529, 165, W - 735, 390, t, a)
        cartel(im, "Solo 14 goles", 92, 960, 640, t, e.en("solo catorce"), ORO)
        cartel(im, "en nueve años", 60, 960, 750, t, e.en("solo catorce") + 0.3)
    elif s in ("ninguno", "anos"):
        anos = [y for y in range(2002, 2027)]
        tc_, tm_ = 0, 0
        a = e.v0 if s == "ninguno" else e.en("Desde 2005")
        dos("chulo", "triste") if s == "ninguno" else dos("idle", "idle")
        cartel(im, "¿QUIÉN ACABÓ POR DELANTE?" if s == "ninguno" else "¿QUIÉN GANÓ CADA AÑO?", 70, 960, 90, t, e.t0 + 0.2 if s == "anos" else e.v0 - 0.2, ORO)
        n = 0
        cols = 5
        for y in anos:
            tc_ += g["cr7"][y]
            tm_ += g["messi"][y]
            if s == "anos" and y < 2005:
                continue
            gana = "cr7" if (tc_ > tm_ if s == "ninguno" else g["cr7"][y] > g["messi"][y]) else "messi"
            ta = a + n * 0.085
            i, j = n % cols, n // cols
            x, yy = 960 + (i - 2) * 158, 215 + j * 92
            if t > ta:
                esc = rebote((t - ta) / 0.25)
                pega(im, placa(148, 82, COLOR[gana], 250, 18, BLANCO), x, yy, esc)
                pega(im, texto(str(y), 40, BLANCO, 3), x, yy, esc)
            n += 1
        if s == "ninguno":
            cartel(im, "25", 190, 760, 830, t, a + 2.4, COLOR["cr7"])
            cartel(im, "0", 190, 1160, 830, t, e.en("Ni uno"), COLOR["messi"])
        else:
            cartel(im, "12", 190, 760, 830, t, e.en("Cristiano doce"), COLOR["cr7"])
            cartel(im, "10", 190, 1160, 830, t, e.en("Messi diez"), COLOR["messi"])
    elif s == "mejor":
        b, a = e.en("noventa y uno"), e.en("sesenta y nueve")
        dos("sorpresa" if t >= b else "idle", "salto" if t >= b else "idle", tgm=b, tgc=b)
        cartel(im, "MEJOR AÑO", 110, 960, 120, t, e.t0 + 0.2, ORO)
        for q, n, x, t0, y in (("cr7", 69, 740, a, 2013), ("messi", 91, W - 740, b, 2012)):
            if t < t0:
                continue
            al = round(n * 5.2 * suave((t - t0) / 0.7))
            pega(im, cv2.resize(pz.bloque("rojo" if q == "cr7" else "azul", max(8, al), 0), None, fx=0.66, fy=1), x, 960, ay=1.0)
            cuenta(im, n, 140, x, 960 - al - 150, t, t0, 0.7)
            pega(im, texto(str(y), 56, BLANCO, 6), x, 915, suave((t - t0) / 0.5))
    elif s == "partidos":
        a, b, c, d = e.en("Cristiano ha"), e.en("Messi 165"), e.en("Messi marca"), e.en("Cristiano 73")
        dos("idle", "salto" if t >= c else "idle", tgm=c)
        if t < c - 0.1:
            cartel(im, "PARTIDOS JUGADOS", 92, 960, 120, t, e.t0 + 0.2, ORO)
            cuenta(im, spec["partidos"]["cr7"], 128, 738, 390, t, a)
            cuenta(im, spec["partidos"]["messi"], 128, W - 738, 390, t, b)
            cartel(im, f"{spec['partidos']['cr7'] - spec['partidos']['messi']} menos", 60, W - 738, 520, t, b + 0.7, (190, 215, 245))
        else:
            cartel(im, "GOLES CADA 100 PARTIDOS", 68, 960, 120, t, c - 0.1, ORO)
            cuenta(im, 73, 270, 730, 420, t, d)
            cuenta(im, 79, 270, W - 730, 420, t, c + 0.6)
    elif s == "regla":
        a, b = e.en("Cristiano nació"), e.en("Qué pasa")
        dos("chulo", "yo" if t > e.en("antes que Messi") else "idle", tgm=e.en("antes que Messi"))
        if t < b:
            cartel(im, "NACIDOS EN", 82, 960, 130, t, a, ORO)
            cartel(im, "1985", 145, 755, 370, t, a + 0.3)
            cartel(im, "1987", 145, W - 755, 370, t, a + 0.9)
        else:
            cartel(im, "¿Y A LA MISMA", 100, 960, 330, t, b)
            cartel(im, "EDAD?", 230, 960, 540, t, e.en("la misma edad"), ORO)
    elif s == "depende":
        a, b = e.en("Quién tiene"), e.en("Quién los")
        dos("salto" if t >= a and t < b else "idle", "salto" if t >= b else "idle", tgc=a, tgm=b)
        cartel(im, "MÁS GOLES", 92, 960, 230, t, a)
        cartel(im, "CRISTIANO", 130, 960, 360, t, e.en("Cristiano"), (255, 92, 104))
        cartel(im, "MÁS JOVEN", 92, 960, 590, t, b)
        cartel(im, "MESSI", 130, 960, 720, t, e.en("Messi"), (120, 196, 255))
    elif s == "cierre":
        a, b = e.en("Te leo"), e.en("suscríbete")
        fin = t > e.t1
        dos("salto" if t < a else "idle", "salto" if t < a else "idle", esc=1.18)
        cartel(im, "¿LLEGARÁN", 118, 960, 150, t, e.t0 + 0.2, t1=None)
        cartel(im, "A 1.000?", 150, 960, 300, t, e.t0 + 0.45, ORO)
        if t >= a and not fin:
            cartel(im, "Comenta quién llega antes", 50, 960, 470, t, a)
        if t >= b:
            k = rebote((t - b) / 0.35) * (1 + 0.03 * math.sin((t - b) * 6))
            pega(im, placa(560, 130, (225, 20, 30), 255, 65, BLANCO), 960, 960, k)
            pega(im, texto("SUSCRÍBETE", 66, BLANCO), 960, 960, k)
    else:
        raise ValueError(s)
    return im


# ================================================================== línea de tiempo
class Video:
    def __init__(self, guion, piezas):
        self.spec = yaml.safe_load(Path(guion).read_text(encoding="utf-8"))
        self.pz = Piezas(Path(piezas))
        ini = palabras(self.spec, self.pz.base)
        t, self.es = 0.0, []
        for sc in self.spec["scenes"]:
            w = _wav(self.spec, sc)
            e = Escena(sc, t, tts_gemini._dur(w), ini[w.stem])
            e.wav = w
            self.es.append(e)
            t = e.t1
        self.dur = t + COLA
        plan = {**TORRE}
        self.car = Carrera([e for e in self.es if e.id in TORRE], plan, self.spec)
        self.edad = Carrera([e for e in self.es if e.id in EDAD], EDAD, self.spec, edad=True)
        self.caps = [e for e in self.es if e.cap]

    def _escena(self, e, t):
        if e.id in TORRE:
            return dibuja_torre(self.pz, self.car, t, e, mil=e.id == "mil")
        if e.id in EDAD:
            return dibuja_torre(self.pz, self.edad, t, e)
        return dibuja_plato(self.pz, e, t, self.spec)

    def frame(self, t: float) -> np.ndarray:
        i = max(k for k, e in enumerate(self.es) if e.t0 <= t + 1e-6)
        e = self.es[i]
        im = self._escena(e, t)

        def tipo(x):
            return "t" if x.id in TORRE else "e" if x.id in EDAD else x.id
        dt = t - e.t0
        if i and dt < 0.25 and tipo(self.es[i - 1]) != tipo(e) and not e.cap:       # fundido corto entre decorados
            ant = self._escena(self.es[i - 1], t)
            im = cv2.addWeighted(im, suave(dt / 0.25), ant, 1 - suave(dt / 0.25), 0)
        if e.cap and dt < CAP + 0.1:
            im = self._cortinilla(im, e, dt)
        if t > self.dur - 0.5:
            im = cv2.convertScaleAbs(im, alpha=max(0, (self.dur - t) / 0.5))
        if e.id in TORRE and self.es[i].id == "final":
            pega(im, texto(f"Datos a {self.spec['fecha']} · club + selección", 25, BLANCO, 4), 960, 1046)
        return im

    def _cortinilla(self, im, e, dt):
        n = self.caps.index(e) + 1
        ent, sal = suave(dt / 0.3), suave((dt - CAP + 0.3) / 0.35)
        x = round(W * (sal - (1 - ent)))                        # la banda entra por la izquierda y sale por la derecha
        y0, y1 = 360, 720
        a, b = max(0, x), min(W, W + x)
        if a < b:
            im = im.copy()
            z = im[y0:y1, a:b]
            z[:] = cv2.addWeighted(z, 0.08, np.full_like(z, TINTA), 0.92, 0)
            for yy, c in ((y0, "cr7"), (y1 - 12, "messi")):
                im[yy:yy + 12, a:b] = COLOR[c]
        pega(im, texto(f"PARTE {n}", 54, ORO), 960 + x, 448)
        s = e.cap.upper()
        pega(im, texto(s, 116 if len(s) < 22 else 98, BLANCO, 0, TINTA, 6), 960 + x, 580)
        return im

    # ------------------------------------------------------------------ sonido
    def sonido(self, out: Path) -> None:
        sr = audio.SR
        n = int(self.dur * sr)
        voz, fx = np.zeros(n), np.zeros(n)

        def pon(t, nm, g=1.0):
            audio._place(fx, max(0.0, t), audio.SFX[nm]() * g)
        for e in self.es:
            audio._place(voz, e.v0, audio.read_wav(e.wav))
            if e.cap:
                pon(e.t0, "whoosh")
                pon(e.t0 + 0.25, "boom", 0.6)
            elif e.id not in TORRE and e.id not in EDAD:
                pon(e.t0 - 0.05, "whoosh", 0.7)
        for car in (self.car, self.edad):
            for a, b, q, k, g in car.crece:
                m = min(12, g)
                for j in range(m):
                    pon(a + (b - a) * (0.15 + 0.7 * j / max(1, m)), "tick", 0.45)
                pon(b - 0.05, "pop", 0.55)
            for t, q, c in car.ropa:
                if not car.edad:
                    pon(t, "whoosh", 0.6)
        por = {e.id: e for e in self.es}
        for t, nm in ((por["reglas"].en("Empezamos"), "silbato"), (por["a2012"].en("noventa y uno"), "boom"),
                      (por["r2012"].t0 + 0.4, "ding"), (por["diez"].en("se queda"), "hit"),
                      (por["e39"].en("Gana Messi"), "ding"), (por["final"].en("Gana Cristiano"), "ding"),
                      (por["gancho"].t0 + 1.1, "ding"), (por["gancho"].en("Más de mil"), "boom"),
                      (por["trampa"].en("Esa regla"), "ding"), (por["anos"].en("Messi diez"), "ding"),
                      (por["mejor"].en("noventa y uno"), "boom"), (por["mil"].en("mil"), "ding"),
                      (por["cierre"].en("suscríbete"), "ding")):
            pon(t, nm, 0.8)
        # música: el mismo tema con más o menos agudos según la parte, para que 5 minutos no suenen iguales
        base = audio.music(self.dur, bpm=100)
        k = np.hanning(121)
        apagada = np.convolve(base, k / k.sum(), mode="same") * 1.25
        abierta = np.zeros(n)
        for j, e in enumerate(self.caps):
            fin = self.caps[j + 1].t0 if j + 1 < len(self.caps) else self.dur
            abierta[int(e.t0 * sr):int(fin * sr)] = (0.25, 1.0, 0.7, 0.35, 0.8, 0.2, 1.0, 0.7)[j % 8]
        abierta[:int(self.caps[0].t0 * sr)] = 0.8

        def media(v):                                           # media móvil de 1 s sin convolución larga
            c = np.cumsum(np.pad(v, (sr // 2 + 1, sr - sr // 2 - 1), mode="edge"))
            return ((c[sr - 1:] - np.concatenate([[0], c[:-sr]]))[:len(v)]) / sr
        ab = media(abierta)
        cama = base[:n] * ab + apagada[:n] * (1 - ab)
        env = np.convolve(np.abs(voz), np.ones(2205) / 2205, mode="same")
        duck = np.convolve(np.where(env > 0.01, 0.38, 1.0), np.ones(8820) / 8820, mode="same")
        fade = np.minimum(1, np.minimum(np.arange(n) / (0.3 * sr), np.arange(n)[::-1] / (2.0 * sr)))
        mez = voz + fx * 0.5 + cama * 0.15 * duck * fade
        mez /= max(1.0, np.abs(mez).max() / 0.95)
        import wave
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((mez * 32767).astype(np.int16).tobytes())

    # ------------------------------------------------------------------ textos para YouTube
    def capitulos(self) -> str:
        fila = [(0.0, " contra ".join(str(sum(self.spec["goles"][q].values())) for q in AMBOS))] + [(e.t0, e.cap) for e in self.caps]
        return "\n".join(f"{int(t) // 60}:{int(t) % 60:02d} {s}" for t, s in fila)

    def srt(self) -> str:
        def h(t):
            ms = round(t * 1000)
            return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
        out = []
        for e in self.es:
            ws, i = e.say.split(), 0
            fines = [k + 1 for k, w in enumerate(ws) if w[-1] in ".?:"]
            for fin in fines:                                   # cada frase, en 1 o más trozos parecidos de hasta 60 letras
                n = fin - i
                partes = max(1, math.ceil(len(" ".join(ws[i:fin])) / 60))
                for k in range(partes):
                    p, j = i + n * k // partes, i + n * (k + 1) // partes
                    a, b = e.v0 + e.ini[p], e.v0 + (e.ini[j] - 0.02 if j < len(ws) else e.voz)
                    out.append(f"{len(out) + 1}\n{h(a)} --> {h(max(b, a + 0.3))}\n{' '.join(ws[p:j])}\n")
                i = fin
        return "\n".join(out)


def miniatura(guion, piezas, out: Path):
    """1280x720: los dos cracks grandes, su total y una pregunta."""
    v = Video(guion, piezas)
    im = _plato(v.pz).copy()
    lado = np.full_like(im, (18, 96, 200))                      # azul a la derecha, rojo a la izquierda, corte en diagonal
    cv2.fillPoly(lado, [np.array([(0, 0), (W // 2 + 40, 0), (W // 2 - 40, H), (0, H)])], (190, 14, 34))
    im = cv2.addWeighted(im, 0.55, lado, 0.45, 0)
    cv2.line(im, (W // 2 + 40, 0), (W // 2 - 40, H), BLANCO, 14, cv2.LINE_AA)
    for q, cam, g, f, x in (("cr7", "por", "salto", 0.55, 400), ("messi", "arg", "salto", 0.55, W - 400)):
        pega(im, _destello(), x, 560, 3.6, 0.45)
        v.pz.crack(im, q, cam, g, f, x, 1330 if q == "cr7" else 1290, 1.7)
    for q, x in (("cr7", 450), ("messi", W - 450)):
        n = sum(v.spec["goles"][q].values())
        pega(im, texto(str(n), 270, BLANCO, 18, TINTA, 16), x, 780)
    pega(im, texto("¿QUIÉN GANA?", 150, ORO, 18, TINTA, 12), 960, 985)
    Image.fromarray(im).resize((1280, 720), Image.LANCZOS).save(out, quality=93)


def _trozo(a):
    guion, piezas, f0, f1, out = a
    cv2.setNumThreads(1)
    v = Video(guion, piezas)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-threads", "1",
                          "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", str(out)], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(v.frame(f / FPS).tobytes())
        if (f - f0) % 240 == 0:
            print(f"{out.name}: {f - f0}/{f1 - f0}", flush=True)
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg falló")
    return out


def montar(guion, piezas, out: Path, procesos=4):
    v = Video(guion, piezas)
    n = int(v.dur * FPS)
    k = procesos * 3                                            # trozos más pequeños: ningún proceso espera al final
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        v.sonido(d / "a.wav")
        ts = [(guion, piezas, n * i // k, n * (i + 1) // k, d / f"v{i:02d}.mp4") for i in range(k)]
        with ProcessPoolExecutor(procesos) as ex:
            partes = list(ex.map(_trozo, ts))
        (d / "l.txt").write_text("".join(f"file '{p}'\n" for p in partes))
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "l.txt"),
                        "-i", str(d / "a.wav"), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.8:level=false", "-ar", "48000",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    out.with_suffix(".srt").write_text(v.srt(), encoding="utf-8")
    out.with_suffix(".txt").write_text(v.capitulos() + "\n", encoding="utf-8")
    print(f"{out}: {v.dur:.1f} s, {n} fotogramas")


def voz(guion, grupo: int):
    from .shorts import _gemini_on
    if not _gemini_on():
        sys.exit("Falta GEMINI_API_KEY")
    spec = yaml.safe_load(Path(guion).read_text(encoding="utf-8"))
    xs = [s["say"] for s in spec["scenes"] if s["grupo"] == grupo]
    xs = [x for x in xs if tts_gemini.cached(x, spec["voice_style"]) is None]      # solo las frases nuevas
    if not xs:
        return print(f"grupo {grupo}: la voz ya está entera en la caché")
    with tempfile.TemporaryDirectory() as d:
        ds = tts_gemini.tts_batch(xs, [Path(d) / f"{i}.wav" for i in range(len(xs))], spec["voice_style"])
    for x, s in zip(xs, ds):
        print(f"{s:5.1f} s  {len(x.split()) / s:.1f} pal/s  {x[:60]}")


def main():
    guion, piezas, modo, *resto = sys.argv[1:]
    if modo == "--voz":
        voz(guion, int(resto[0]))
    elif modo == "--mapa":
        v = Video(guion, piezas)
        for e in v.es:
            print(f"{e.t0:7.2f}  {e.id:9s} {e.voz:5.1f} s  {e.say[:60]}")
        print(f"total {v.dur:.1f} s\n{v.capitulos()}")
    elif modo == "--miniatura":
        miniatura(guion, piezas, Path(resto[0]))
    elif modo == "--fotos":
        v = Video(guion, piezas)
        d = Path(resto[0])
        d.mkdir(parents=True, exist_ok=True)
        for s in resto[1].split(","):
            Image.fromarray(v.frame(float(s))).save(d / f"t_{float(s):07.2f}.jpg", quality=92)
    else:
        montar(guion, piezas, Path(modo))


if __name__ == "__main__":
    main()
