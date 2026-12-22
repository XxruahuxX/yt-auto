"""Hoja de contacto: un solo JPG con N fotogramas de un mp4 o de una carpeta de PNG.

Sirve para revisar un render mirando UNA imagen (~1.5k tokens) en vez de abrir
fotogramas sueltos (cada PNG abierto cuesta lo mismo que la hoja entera).

    python -m ytauto.hoja VIDEO.mp4 [SALIDA.jpg] [N=12]
    python -m ytauto.hoja CARPETA_PNG [SALIDA.jpg] [N=12]

Rejilla de 6 columnas, miniaturas de 180 px de ancho, con el segundo/fotograma rotulado.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ANCHO, COLS = 180, 6


def _duracion(mp4: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", mp4], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def _de_video(mp4: str, n: int, tmp: Path) -> list[tuple[str, Path]]:
    dur = _duracion(mp4)
    out = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        p = tmp / f"{i:03d}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", mp4,
                        "-frames:v", "1", "-vf", f"scale={ANCHO}:-2", str(p)], check=True)
        out.append((f"{t:.1f}s", p))
    return out


def _de_carpeta(d: Path, n: int) -> list[tuple[str, Path]]:
    fs = sorted(d.glob("*.png"))
    if not fs:
        sys.exit(f"sin PNG en {d}")
    idx = sorted({round(i * (len(fs) - 1) / max(1, n - 1)) for i in range(n)})
    return [(fs[i].stem, fs[i]) for i in idx]


def hoja(origen: str, salida: str | None = None, n: int = 12) -> Path:
    src = Path(origen)
    salida = Path(salida or src.with_suffix("").as_posix() + "_hoja.jpg")
    with tempfile.TemporaryDirectory() as td:
        items = _de_carpeta(src, n) if src.is_dir() else _de_video(str(src), n, Path(td))
        mini = []
        for et, p in items:
            im = Image.open(p).convert("RGB")
            im = im.resize((ANCHO, round(im.height * ANCHO / im.width)))
            ImageDraw.Draw(im).text((4, 4), et, fill=(255, 255, 0))
            mini.append(im)
    h = mini[0].height
    filas = (len(mini) + COLS - 1) // COLS
    lienzo = Image.new("RGB", (COLS * ANCHO, filas * h), (0, 0, 0))
    for i, im in enumerate(mini):
        lienzo.paste(im, ((i % COLS) * ANCHO, (i // COLS) * h))
    lienzo.save(salida, quality=80)
    return salida


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    print(hoja(a[0], a[1] if len(a) > 1 else None, int(a[2]) if len(a) > 2 else 12))
