"""En qué segundo se dice cada palabra de un guion, para atar las escenas a la voz y no a números sueltos.

    python -m ytauto.reloj guiones/238_x.yaml          mide la voz ya grabada y escribe guiones/tiempos/238.json

    w = Reloj("238", "gancho")          en el módulo de Blender
    w("treinta")                        segundo en que empieza «treinta» (la primera vez que sale en la frase)
    w("cristiano", 2)                   la segunda vez
    w.dur                               duración de la escena

Las palabras son siempre las del guion, aunque la transcripción escriba «30». Sin voz grabada, el reloj se estima por el
largo del texto: vale para montar la escena; al grabar la voz se mide y todo se recoloca solo."""
from __future__ import annotations

import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "guiones" / "tiempos"
ENTRADA = 0.15                                      # la voz empieza 0,15 s después que la escena


def limpia(p: str) -> str:
    p = unicodedata.normalize("NFD", p.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in p if unicodedata.category(c) != "Mn"))


def palabras(texto: str) -> list[str]:
    return [p for p in texto.split() if limpia(p)]


def estimar(texto: str, pausa: float = 0.05) -> dict:
    """Reloj aproximado: 0,05 s por letra y un respiro en cada signo."""
    t, fuera = ENTRADA, []
    for p in palabras(texto):
        fuera.append([p, round(t, 2)])
        t += 0.044 + 0.05 * len(limpia(p)) + (0.37 if p.endswith("...") else 0.31 if p[-1] in ".?!:" else 0.12 if p[-1] in ",;" else 0)
    return {"dur": round(t - 0.2 + pausa + 0.1, 2), "p": fuera, "estimado": True}


def acierto(texto: str, oidas: list[tuple[str, float]]) -> int:
    """Cuántas palabras del guion se oyeron. Con el guion de pista, la transcripción a veces se come media frase corta."""
    a, b = [limpia(p) for p in palabras(texto)], [limpia(p) for p, _ in oidas]
    return sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())


def casar(texto: str, oidas: list[tuple[str, float]], fin: float) -> list[list]:
    """Pone a cada palabra del guion el tiempo de la que se oyó; las que no casan, repartidas entre sus vecinas."""
    suyas = palabras(texto)
    a, b = [limpia(p) for p in suyas], [limpia(p) for p, _ in oidas]
    t: list[float | None] = [None] * len(a)
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(m.size):
            t[m.a + k] = oidas[m.b + k][1]
    i = 0
    while i < len(t):
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None:
                j += 1
            t0, t1 = (t[i - 1] if i else ENTRADA - .2), (t[j] if j < len(t) else fin)
            for k in range(i, j):
                t[k] = t0 + (t1 - t0) * (k - i + 1) / (j - i + 1)
            i = j
        i += 1
    return [[p, round(x, 2)] for p, x in zip(suyas, t)]


class Reloj:
    def __init__(self, num: str, escena: str):
        f = CARPETA / f"{num}.json"
        d = json.loads(f.read_text(encoding="utf8")) if f.exists() else {}
        if escena not in d:
            import yaml
            sp = yaml.safe_load(next((RAIZ / "guiones").glob(f"{num}_*.yaml")).read_text(encoding="utf8"))
            sc = next(s for s in sp["scenes"] if s["anim"] == "x_3d_" + escena)
            d[escena] = estimar(sc["say"], sc.get("pause", .05))
        self.dur, self.p = d[escena]["dur"], [(limpia(p), t) for p, t in d[escena]["p"]]

    def __call__(self, palabra: str, n: int = 1, mas: float = 0.0) -> float:
        q = limpia(palabra)
        ts = [t for p, t in self.p if p == q] or [t for p, t in self.p if p.startswith(q)]
        if len(ts) < n:
            raise KeyError(f"«{palabra}» ({n}) no está en: {' '.join(p for p, _ in self.p)}")
        return round(ts[n - 1] + mas, 2)


def medir(guion: str) -> None:
    import os
    import wave

    import numpy as np
    import yaml
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    from faster_whisper import WhisperModel

    from . import tts_gemini as T
    from .cifras import no_casan

    def leer(p):
        w = wave.open(str(p))
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        n = int(len(x) * 16000 / w.getframerate())
        return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    m, sp, d = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4), yaml.safe_load(open(guion, encoding="utf8")), {}
    for sc in sp["scenes"]:
        p = T.cached(sc["say"], sp.get("voice_style"), sp.get("voice"))
        dur = T._dur(p) + sc.get("pause", .05) + .15
        s, _ = m.transcribe(leer(p), language="es", word_timestamps=True, initial_prompt=sc["say"])
        oidas = [(w.word.strip(), w.start + ENTRADA) for x in s for w in x.words]
        libre = list(m.transcribe(leer(p), language="es", beam_size=5, word_timestamps=True)[0])      # sin darle el guion: si no, oye lo que espera oír
        oidas = max(oidas, [(w.word.strip(), w.start + ENTRADA) for x in libre for w in x.words], key=lambda o: acierto(sc["say"], o))
        e = sc["anim"].removeprefix("x_3d_")
        d[e] = {"dur": round(dur, 3), "p": casar(sc["say"], oidas, T._dur(p) + ENTRADA)}
        print(e, round(dur, 2), " ".join(f"{a}@{b}" for a, b in d[e]["p"]))
        if mal := no_casan(sc["say"], " ".join(x.text for x in libre)):
            print(f"  ¡OJO! {e}: {mal}. Escúchala o repite esa frase antes de hacer el vídeo.")
    CARPETA.mkdir(parents=True, exist_ok=True)
    num = re.match(r"\d+", Path(guion).name)[0]
    (CARPETA / f"{num}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf8")
    print("total", round(sum(x["dur"] for x in d.values()), 1), "s")


if __name__ == "__main__":
    for g in sys.argv[1:]:
        medir(g)
