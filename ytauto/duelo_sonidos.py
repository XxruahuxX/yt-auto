"""Rellena los `sfx` de un guion de duelo con los rótulos y golpes de sus escenas.

    python -m ytauto.duelo_sonidos guiones/239_x.yaml CARPETA_CON_META

Cada cifra que entra hace «pop», cada grito «hit», cada golpe de cámara «boom» y la última cifra del vídeo «ding».
Los cortes con latigazo suenan «whoosh». Nada a menos de 0,22 s de otro sonido más importante. No necesita Blender."""
import json
import re
import sys
from pathlib import Path

ORDEN = ("boom", "ding", "hit", "pop", "whoosh")


def sonidos(meta: dict, ultima: bool = False) -> list[str]:
    todos = [(f[1]["t0"], "boom") for f in meta.get("fx", []) if f[0] == "golpe"]
    todos += [(g[0], "hit") for g in meta.get("gritos", [])]
    cifras = sorted(c[0] for c in meta.get("cifras", []))
    todos += [(t, "ding" if ultima and t == cifras[-1] else "pop") for t in cifras]
    todos += [(t, "whoosh") for t in meta.get("latigos", []) if t > .2]
    quedan: list[tuple[float, str]] = []
    for t, n in sorted(todos, key=lambda x: ORDEN.index(x[1])):
        if t < meta["dur"] - .15 and all(abs(t - u) > .22 for u, _ in quedan):
            quedan.append((max(.05, t), n))
    return [f"{n}@{t:.2f}" for t, n in sorted(quedan)]


def rellena(guion: str, carpeta: str) -> None:
    p = Path(guion)
    partes = re.split(r"(?=^  - anim: )", p.read_text(encoding="utf8"), flags=re.M)
    for i, b in enumerate(partes[1:], 1):
        escena = re.match(r"  - anim: x_3d_(\w+)", b)[1]
        meta = json.loads(Path(carpeta, "meta", escena + ".json").read_text(encoding="utf8"))
        lista = "[" + ", ".join(f'"{s}"' for s in sonidos(meta, i == len(partes) - 1)) + "]"
        partes[i] = re.sub(r"^    sfx: .*$", "    sfx: " + lista, b, flags=re.M)
    p.write_text("".join(partes), encoding="utf8")


if __name__ == "__main__":
    rellena(sys.argv[1], sys.argv[2])
