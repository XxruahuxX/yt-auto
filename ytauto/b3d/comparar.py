"""Vídeo comparativo antes/después de dos renders de la misma escena (carpetas de fotogramas f_0001.png...).

Uso: python -m ytauto.b3d.comparar DIR_ANTES DIR_DESPUES SALIDA.mp4 [lento_desde lento_hasta]

Genera SALIDA.mp4 (lado a lado, 24 fps) y, si se pasan fotogramas, añade al final el mismo tramo a cámara
lenta (×0,5) para ver bien el movimiento y la física."""
from __future__ import annotations

import os
import subprocess
import sys

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _etiqueta(txt, y=24):
    t = txt.replace(":", r"\:")
    return (f"drawtext=fontfile={FONT}:text='{t}':x=(w-text_w)/2:y={y}:fontsize=30:fontcolor=white:"
            "box=1:boxcolor=black@0.55:boxborderw=12")


def comparar(antes, despues, salida, lento=None, fps=24):
    a = os.path.join(antes, "f_%04d.png")
    b = os.path.join(despues, "f_%04d.png")
    filtro = (f"[0:v]scale=576:1024,{_etiqueta('ANTES')}[a];"
              f"[1:v]scale=576:1024,{_etiqueta('DESPUÉS')}[b];"
              "[a][b]hstack=inputs=2,format=yuv420p[v]")
    tmp = salida + ".normal.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", a, "-framerate", str(fps),
                    "-i", b, "-filter_complex", filtro, "-map", "[v]", "-c:v", "libx264", "-crf", "17",
                    "-preset", "slow", tmp], check=True)
    if not lento:
        os.replace(tmp, salida)
        return salida
    f0, f1 = lento
    tmp2 = salida + ".lento.mp4"
    filtro2 = (f"[0:v]trim=start_frame={f0 - 1}:end_frame={f1},setpts=2*(PTS-STARTPTS),"
               f"{_etiqueta('CÁMARA LENTA ×0,5', 970)}[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-filter_complex", filtro2, "-map", "[v]",
                    "-r", str(fps), "-c:v", "libx264", "-crf", "17", "-preset", "slow", tmp2], check=True)
    lista = salida + ".txt"
    with open(lista, "w") as fh:
        fh.write(f"file '{os.path.abspath(tmp)}'\nfile '{os.path.abspath(tmp2)}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy",
                    salida], check=True)
    for f in (tmp, tmp2, lista):
        os.remove(f)
    return salida


if __name__ == "__main__":
    lento = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else None
    print(comparar(sys.argv[1], sys.argv[2], sys.argv[3], lento))
