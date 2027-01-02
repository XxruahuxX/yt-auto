"""Narración con Gemini TTS (mismo motor de voz que Google Flow/Veo), plan gratuito.

El plan gratis da pocas peticiones al día (~10), así que se pide TODO el guion en una sola
llamada y luego se corta por escenas buscando los silencios entre párrafos.

Variables de entorno:
    GEMINI_API_KEY      clave de Google AI Studio (obligatoria)
    GEMINI_TTS_MODEL    modelo (por defecto gemini-3.8-flash-tts)
    GEMINI_VOICE        voz precargada (por defecto Orus, elegida por el usuario el 27-nov)
    GEMINI_TEMPO        acelera el audio final (por defecto 1.0)
    GEMINI_STYLE        instrucción de estilo (si no, la del guion o STYLE por defecto)
"""
from __future__ import annotations

import base64
import difflib
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np
import requests

SR_IN = 24000  # Gemini devuelve PCM 16 bits, mono, 24 kHz
STYLE = ("Lee este guion como un narrador de Shorts de humor y fútbol en YouTube, con acento "
         "de España (castellano peninsular). Ritmo RÁPIDO, como en TikTok, sin pausas dentro de "
         "las frases. Tono cercano y con chispa, remarcando lo gracioso y bajando la voz en el "
         "suspense. Deja una pausa corta solo entre párrafos.")
# Desde Gemini 3.8, el campo `text` se lee tal cual y el estilo va aparte, en `speech_metadata.style`, y corto
# (https://ai.google.dev/gemini-api/docs/generate-content/speech-generation). Con PROMPT, el 3.8 leía a veces las
# notas en voz alta y cada repetición gasta una petición del cupo diario.
ESTILO_CORTO = "narrador de Shorts de humor y fútbol, acento de España (castellano), ritmo rápido, cercano y con chispa"
# Modelos anteriores: notas de dirección + transcripción en el mismo texto. También con GEMINI_TTS_NOTAS=1.
PROMPT = """# AUDIO PROFILE: Narrador de Shorts de fútbol y humor
## DIRECTOR'S NOTES
{style}
## TRANSCRIPT
{text}"""
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def _parte(model: str, text: str, style: str) -> dict:
    """El trozo del cuerpo con el texto y el estilo, según el modelo."""
    if model.startswith("gemini-3.8") and not os.environ.get("GEMINI_TTS_NOTAS"):
        return {"text": text, "speech_metadata": {"style": ESTILO_CORTO if style == STYLE else style}}
    return {"text": PROMPT.format(style=style, text=text)}


def _request(text: str, style: str, voice: str) -> np.ndarray:
    model = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
    body = {
        "contents": [{"role": "user", "parts": [_parte(model, text, style)]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    for intento in range(4):  # 429 = límite por minuto: espera y reintenta (no gasta cupo diario)
        r = requests.post(URL.format(model=model), json=body, timeout=300,
                          headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
        if r.status_code != 429 or "PerDay" in r.text or intento == 3:
            break
        time.sleep(30 * (intento + 1))
    if not r.ok:
        raise RuntimeError(f"Gemini TTS HTTP {r.status_code}: {r.text[:300]}")
    data = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    crudo = base64.b64decode(data)
    if crudo[:4] == b"RIFF":                                        # WAV completo: fuera la cabecera
        with wave.open(io.BytesIO(crudo)) as w:
            crudo = w.readframes(w.getnframes())
    return np.frombuffer(crudo[: len(crudo) // 2 * 2], dtype=np.int16).astype(np.float32) / 32768


def _silences(x: np.ndarray, min_len: float = 0.18, thr_db: float = -38) -> list[tuple[int, int]]:
    """Tramos de silencio (inicio, fin) en muestras."""
    hop = int(0.01 * SR_IN)
    frames = x[: len(x) // hop * hop].reshape(-1, hop)
    db = 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)
    quiet = db < db.max() + thr_db
    out, start = [], None
    for i, q in enumerate(np.append(quiet, False)):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * 0.01 >= min_len:
                out.append((start * hop, i * hop))
            start = None
    return out


def _norm(w: str) -> str:
    return re.sub(r"[^\wáéíóúüñ]", "", w.lower())


_U = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho "
      "diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve").split()
_D = "treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()
_C = "ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos".split()


def _en_letra(n: int) -> list[str]:
    """Número (hasta 999.999) en palabras: Whisper escribe «2016» donde el guion dice «dos mil dieciséis»."""
    if n < 30:
        return [_U[n]]
    if n < 100:
        return [_D[n // 10 - 3]] + (["y", _U[n % 10]] if n % 10 else [])
    if n < 1000:
        return ["cien"] if n == 100 else [_C[n // 100 - 1]] + (_en_letra(n % 100) if n % 100 else [])
    return ([] if n // 1000 == 1 else _en_letra(n // 1000)) + ["mil"] + (_en_letra(n % 1000) if n % 1000 else [])


def _oido(heard) -> list[tuple[str, float, float]]:
    """Palabras oídas (palabra, inicio, fin), con las cifras pasadas a letra y el tiempo repartido entre ellas."""
    out = []
    for w in heard:
        q = _norm(w.word)
        ps = _en_letra(int(q)) if q.isdecimal() and len(q) < 7 else [q]
        d = (w.end - w.start) / len(ps)
        out += [(p, w.start + i * d, w.start + (i + 1) * d) for i, p in enumerate(ps)]
    return out


def _word_cuts(x: np.ndarray, texts: list[str]) -> list[int]:
    """Fronteras exactas con Whisper: transcribe con marcas de tiempo por palabra (usando el
    propio guion como pista), alinea las palabras con el guion y corta en el hueco entre la
    última palabra de una escena y la primera de la siguiente."""
    from faster_whisper import WhisperModel  # noqa: PLC0415

    global _whisper
    if _whisper is None:
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        _whisper = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu",
                                compute_type="int8")
    y = np.interp(np.arange(0, len(x), SR_IN / 16000), np.arange(len(x)), x).astype(np.float32)
    segs, _ = _whisper.transcribe(y, language="es", word_timestamps=True,
                                  initial_prompt=" ".join(texts))
    return _fronteras(x, texts, _oido([w for sg in segs for w in sg.words]))


def _fronteras(x: np.ndarray, texts: list[str], heard: list[tuple[str, float, float]]) -> list[int]:
    """Corta entre la última palabra de una escena y la primera de la siguiente. Si alguna de las dos no se ha
    reconocido (un nombre mal oído), corta en la pausa más larga entre las reconocidas más cercanas."""
    script = [_norm(w) for t in texts for w in t.split()]
    starts = np.cumsum([len(t.split()) for t in texts])[:-1]  # índice de la 1.ª palabra de cada escena
    m = difflib.SequenceMatcher(a=script, b=[w[0] for w in heard], autojunk=False)
    a2b = {}
    for blk in m.get_matching_blocks():
        for k in range(blk.size):
            a2b[blk.a + k] = blk.b + k
    cuts, pausas = [], _silences(x, 0.12)
    for k in starts:
        nxt = next((j for j in range(k, len(script)) if j in a2b), None)
        prv = next((j for j in range(k - 1, -1, -1) if j in a2b), None)
        if nxt is None or prv is None:
            raise RuntimeError("No pude alinear la voz con el guion")
        a, b = heard[a2b[prv]][2], heard[a2b[nxt]][1]
        if (nxt, prv) != (k, k - 1) or a2b[nxt] != a2b[prv] + 1:
            hueco = [(q - p, p, q) for p, q in pausas if p >= (a - .12) * SR_IN and q <= (b + .12) * SR_IN]
            if hueco:
                _, p, q = max(hueco)
                cuts.append((p + q) // 2)
                continue
        lo, hi = int(a * SR_IN), max(int(b * SR_IN), int(a * SR_IN) + 1)
        # dentro del hueco, el punto más silencioso (ventanas de 10 ms)
        win = int(0.01 * SR_IN)
        seg = x[lo:hi]
        if len(seg) > win:
            e = np.convolve(seg ** 2, np.ones(win), mode="valid")
            cuts.append(lo + int(e.argmin()) + win // 2)
        else:
            cuts.append((lo + hi) // 2)
    if any(b <= a for a, b in zip(cuts, cuts[1:])):
        raise RuntimeError("Cortes desordenados")
    return cuts


_whisper = None


def split(x: np.ndarray, texts: list[str]) -> list[np.ndarray]:
    """Corta el audio en len(texts) trozos. Con faster-whisper instalado usa las palabras
    (exacto); si no, el método de abajo por silencios."""
    if len(texts) > 1:
        try:
            cuts = _word_cuts(x, texts)
            bounds = [0, *cuts, len(x)]
            return [x[bounds[i]:bounds[i + 1]] for i in range(len(texts))]
        except Exception as e:  # noqa: BLE001
            print(f"Alineado por palabras falló ({e}); corto por silencios", file=sys.stderr)
    return split_silences(x, texts)


def split_silences(x: np.ndarray, texts: list[str]) -> list[np.ndarray]:
    """Corta el audio en len(texts) trozos: elige, para cada frontera, el silencio más largo
    cerca de donde debería caer según la longitud del texto."""
    n = len(texts)
    if n == 1:
        return [x]
    sil = [s for s in _silences(x) if s[0] > 0 and s[1] < len(x)]
    weights = np.cumsum([len(t) for t in texts])[:-1] / sum(len(t) for t in texts)
    cuts, used = [], set()
    for w in weights:
        target = w * len(x)
        best, score = None, None
        for k, (a, b) in enumerate(sil):
            if k in used or (cuts and a <= cuts[-1]):
                continue
            mid = (a + b) / 2
            # penaliza la distancia al objetivo y premia los silencios largos (pausa de párrafo)
            s = abs(mid - target) / len(x) - 0.5 * (b - a) / SR_IN / 10
            if score is None or s < score:
                best, score = k, s
        if best is None:
            raise RuntimeError("No encuentro pausas para separar las escenas")
        used.add(best)
        cuts.append(int(sum(sil[best]) / 2))
    bounds = [0, *cuts, len(x)]
    return [x[bounds[i]:bounds[i + 1]] for i in range(n)]


def _save(x: np.ndarray, out: Path) -> float:
    raw = out.with_suffix(".raw.wav")
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR_IN)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    # recorta silencios al principio y al final, iguala volumen y pasa a 44,1 kHz
    af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "silenceremove=stop_periods=-1:stop_duration=0.22:stop_threshold=-40dB,"
          f"atempo={os.environ.get('GEMINI_TEMPO', '1.0')},highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=80,"
          "aresample=44100")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", af, str(out)],
                   check=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


CACHE = Path(os.environ.get("GEMINI_CACHE", "/mnt/project-files/yt-auto/voces/cache"))


def _cfg(style: str | None, voice: str | None) -> tuple[str, str]:
    return (os.environ.get("GEMINI_STYLE") or style or STYLE,
            voice or os.environ.get("GEMINI_VOICE", "Orus"))


def _key(text: str, style: str, voice: str) -> Path:
    model = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
    h = hashlib.sha1(f"{model}|{voice}|{style}|{text.strip()}".encode()).hexdigest()[:20]
    return CACHE / f"{h}.wav"


def _dur(p: Path) -> float:
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def cached(text: str, style: str | None = None, voice: str | None = None) -> Path | None:
    p = _key(text, *_cfg(style, voice))
    return p if p.exists() else None


_WHISPER = None
_FUGA = ("acento", "peninsular", "tiktok", "párrafo", "parrafo", "director", "tono cercano", "ritmo rápido",
         "audio profile", "narrador de shorts")


def _palabras(t: str) -> list[str]:
    import re  # noqa: PLC0415
    import unicodedata  # noqa: PLC0415
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-zñ0-9]+", t)


def _contenido(t: str) -> list[str]:
    """Palabras y cifras de una frase, las cifras siempre en número: el guion dice «setecientos once» y el transcriptor escribe «711»."""
    from .cifras import VALE, cifras  # noqa: PLC0415
    return [p for p in _palabras(t) if p not in VALE and p not in ("mil", "y") and not p.isdigit()] + [str(n) for n in cifras(t)]


def verificar(x: np.ndarray, texto: str) -> tuple[bool, str]:
    """Transcribe el audio con faster-whisper y comprueba que dice el texto (y no las notas de
    dirección: Gemini a veces lee el estilo en voz alta). Sin faster-whisper, solo mira la duración."""
    global _WHISPER
    esperado = _palabras(texto)
    seg = len(x) / SR_IN
    if seg > 0.75 * len(esperado) + 3:
        return False, f"demasiado largo ({seg:.1f} s)"
    try:
        from faster_whisper import WhisperModel  # noqa: PLC0415
    except ImportError:
        return True, "sin whisper"
    if _WHISPER is None:
        _WHISPER = WhisperModel("small", device="cpu", compute_type="int8")
    a = x.astype(np.float32)
    if a.dtype.kind != "f" or np.abs(a).max() > 1.5:
        a = a / 32768.0
    n = int(len(a) * 16000 / SR_IN)
    a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)
    segs, _ = _WHISPER.transcribe(a, language="es")
    oido = " ".join(sg.text for sg in segs)
    low = " ".join(_palabras(oido))
    if any(f in low for f in (" ".join(_palabras(w)) for w in _FUGA)) and not any(
            f in " ".join(esperado) for f in (" ".join(_palabras(w)) for w in _FUGA)):
        return False, "ha leído las notas de dirección: " + oido[:80]
    oi, debe = set(_contenido(oido)), _contenido(texto)
    cubiertas = sum(w in oi for w in debe) / max(1, len(debe))
    if cubiertas < 0.6:
        return False, f"solo coincide el {cubiertas:.0%} del texto: " + oido[:80]
    return True, f"{cubiertas:.0%}"


def tts_batch(texts: list[str], outs: list[Path], style: str | None = None,
              voice: str | None = None) -> list[float]:
    """Una sola petición para todo el guion; escribe un wav por escena y devuelve duraciones.
    Cada escena queda en la caché (por texto+voz+estilo), así tts() y render() reutilizan
    exactamente el mismo audio y no gastan cuota otra vez."""
    style, voice = _cfg(style, voice)
    keys = [_key(t, style, voice) for t in texts]
    if not all(k.exists() for k in keys):
        txt = "\n\n".join(t.strip() for t in texts)
        for intento in range(4):
            x = _request(txt, style, voice)
            CACHE.mkdir(parents=True, exist_ok=True)
            _save(x, CACHE / "_ultima_respuesta.wav")   # por si falla lo de después: no repetir la petición
            ok, motivo = verificar(x, txt)
            if ok:
                break
            print(f"Gemini TTS: audio no válido ({motivo}); repito ({intento + 1}/4)", file=sys.stderr)
        else:
            raise RuntimeError("Gemini TTS: tras 4 intentos el audio no coincide con el texto")
        CACHE.mkdir(parents=True, exist_ok=True)
        for part, k in zip(split(x, texts), keys):
            if k.exists():          # no pisar una frase ya cacheada: otros vídeos ya se renderizaron con ella
                continue
            tmp = k.with_suffix(".tmp.wav")
            _save(part, tmp)
            tmp.replace(k)
    for k, out in zip(keys, outs):
        shutil.copyfile(k, out)
    return [_dur(o) for o in outs]


def tts_one(text: str, out: Path, style: str | None = None, voice: str | None = None) -> float:
    """Una escena suelta (usa la caché si el guion ya se preparó con prepare())."""
    return tts_batch([text], [out], style, voice)[0]


def prepare(script_path: str | Path) -> int:
    """Narra un guion entero en 1 petición y lo deja en la caché. Devuelve escenas nuevas."""
    import yaml  # noqa: PLC0415
    spec = yaml.safe_load(Path(script_path).read_text(encoding="utf-8"))
    texts = [sc.get("say") or sc["text"] for sc in spec["scenes"]]
    st, vo = spec.get("voice_style"), spec.get("voice")
    missing = sum(cached(t, st, vo) is None for t in texts)
    if missing:
        import tempfile  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as d:
            tts_batch(texts, [Path(d) / f"{i}.wav" for i in range(len(texts))], st, vo)
    return missing


if __name__ == "__main__":
    from .shorts import _gemini_on  # carga la clave de secrets/gemini.env
    if not _gemini_on():
        sys.exit("Falta GEMINI_API_KEY (o GEMINI_OFF=1)")
    # python -m ytauto.tts_gemini guiones/072_x.yaml  -> deja la voz en caché (1 petición)
    for f in sys.argv[1:]:
        print(f, "escenas nuevas:", prepare(f))
