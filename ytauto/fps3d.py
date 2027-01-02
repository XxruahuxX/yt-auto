"""A cuántos fotogramas por segundo se renderizó una carpeta de fotogramas 3D. Sin Blender: lo usan los rótulos,
el montaje y la nube.

Los guiones 3D se animan a 24 por segundo (F() en video_penalti). Desde el 29-dic-2026 pulido.finalizar() pasa la
animación a 30, que es a lo que sale el vídeo, y deja fps.txt junto a los fotogramas: con 24, uno de cada cinco salía repetido."""
from __future__ import annotations

import math
import os

GUION = 24
SALIDA = 30


def fps_de(carpeta, si_no: float = GUION) -> float:
    """Lo que diga fps.txt; si no existe (vídeos antiguos), `si_no`."""
    try:
        with open(os.path.join(str(carpeta), "fps.txt")) as f:
            return float(f.read().strip())
    except (OSError, ValueError):
        return float(si_no)


def ultimo(n: int, fps0: float = GUION, fps1: float = SALIDA) -> int:
    """Último fotograma al pasar un clip de n fotogramas de fps0 a fps1."""
    return n if fps0 == fps1 else int(math.ceil(1 + (n - 1) * fps1 / fps0)) + 1


def fotogramas(dur: float, fps: float = SALIDA) -> int:
    """Fotogramas de una escena de `dur` segundos: los de F() en video_penalti, llevados a `fps`."""
    return ultimo(int(round(1 + dur * GUION)), GUION, fps)


def indice(t: float, fps: float, total: int) -> int:
    """Fotograma (desde 0) que toca en el segundo t. El margen evita que 3 / 30 * 30 = 2,999… repita el anterior."""
    return max(0, min(total - 1, int(t * fps + 1e-4)))
