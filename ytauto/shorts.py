"""Generador de Shorts verticales (1080x1920) a partir de un guion YAML.

Cada escena = una tarjeta con texto + narración TTS (Piper, local). Sin material ajeno.

    python -m ytauto.shorts guiones/001.yaml salida/001.mp4
"""
from __future__ import annotations

import glob
import math
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import wave
from pathlib import Path

import requests
import yaml
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
def _primera(*cands: str) -> str:
    return next((c for c in cands if os.path.exists(c)), cands[0])


BOLD = _primera("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "C:/Windows/Fonts/ariblk.ttf")
SEMI = _primera("/usr/share/fonts/opentype/inter/Inter-Bold.otf", "C:/Windows/Fonts/arialbd.ttf")
GREEN_D, STRIPE, LINE = (6, 46, 28), (9, 56, 34), (40, 110, 70)
YELLOW, WHITE = (255, 214, 10), (255, 255, 255)
HANDLE = "@DatoCrackFutboll"


def _voice() -> str:
    models = sorted(glob.glob(str(Path(__file__).resolve().parent.parent / "models" / "*.onnx")))
    if not models:
        raise RuntimeError("No hay voz Piper en models/. Ver README.")
    return models[0]


def tts(text: str, out: Path, length_scale: float = 0.9) -> float:
    """Gemini (Orus) si hay clave: usa la caché que deja tts_gemini.prepare(guion); si la frase
    no está, 1 petición suelta. Si no, ElevenLabs / Chatterbox / Kokoro / Piper."""
    if _gemini_on():
        from . import tts_gemini
        try:
            return tts_gemini.tts_one(text, out)
        except Exception as e:  # noqa: BLE001
            if not os.environ.get("TTS_ALLOW_FALLBACK"):
                raise RuntimeError(f"Gemini TTS falló ({e}). La voz del canal es SIEMPRE Gemini Orus: "
                                   "no se monta con otra voz (TTS_ALLOW_FALLBACK=1 solo para pruebas).") from e
            print(f"Gemini TTS falló ({e}); uso el motor por defecto", file=sys.stderr)
    elif not os.environ.get("TTS_ALLOW_FALLBACK"):
        raise RuntimeError("Falta GEMINI_API_KEY: la voz del canal es SIEMPRE Gemini Orus.")
    if os.environ.get("ELEVENLABS_API_KEY"):
        return tts_elevenlabs(text, out)
    if os.environ.get("TTS_ENGINE", "kokoro") == "chatterbox" and Path(CHATTERBOX_PY).exists():
        return tts_chatterbox(text, out)
    if (MODELS / "kokoro-v1.0.onnx").exists():
        return tts_kokoro(text, out)
    return tts_piper(text, out, length_scale)


MODELS = Path(__file__).resolve().parent.parent / "models"
_kokoro = None
CHATTERBOX_PY = os.environ.get("CHATTERBOX_PY", "/home/user/tts-venv/bin/python")
_cb = None


def tts_chatterbox(text: str, out: Path) -> float:
    """Chatterbox Multilingual (MIT), voz por defecto. Corre en un venv aparte (worker persistente)."""
    global _cb
    import json as _json
    if _cb is None:
        env = dict(os.environ, HF_HUB_DISABLE_XET="1")
        env.setdefault("CB_REF", str(Path(__file__).resolve().parent.parent / "assets" / "voz_ref_davefx.wav"))
        _cb = subprocess.Popen([CHATTERBOX_PY, str(Path(__file__).with_name("tts_chatterbox_worker.py"))],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        while (_cb.stdout.readline() or "ready").strip() != "ready":
            pass
    raw = out.with_suffix(".raw.wav")
    _cb.stdin.write(_json.dumps({"text": text, "out": str(raw)}) + "\n")
    _cb.stdin.flush()
    if not _cb.stdout.readline().startswith("ok"):
        raise RuntimeError("Chatterbox falló")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,aresample=44100,"
                    "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80", str(out)],
                   check=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


def tts_kokoro(text: str, out: Path) -> float:
    """Kokoro (Apache 2.0, local, uso comercial permitido). Voces: em_alex, ef_dora, em_santa."""
    global _kokoro
    import soundfile as sf
    from kokoro_onnx import Kokoro
    if _kokoro is None:
        _kokoro = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    samples, sr = _kokoro.create(text, voice=os.environ.get("KOKORO_VOICE", "em_alex"),
                                 speed=float(os.environ.get("KOKORO_SPEED", "1.1")), lang="es")
    raw = out.with_suffix(".raw.wav")
    sf.write(str(raw), samples, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,aresample=44100,"
                    "highpass=f=90,lowpass=f=11000,equalizer=f=250:t=q:w=1:g=-3,"
                    "acompressor=threshold=-18dB:ratio=3:attack=5:release=80", str(out)],
                   check=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


def tts_elevenlabs(text: str, out: Path) -> float:
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB")
    resp = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
        params={"output_format": "mp3_44100_128"}, timeout=120,
        headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"},
        json={"text": text, "model_id": os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"),
              "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3}})
    if not resp.ok:
        raise RuntimeError(f"ElevenLabs HTTP {resp.status_code}: {resp.text[:300]}")
    mp3 = out.with_suffix(".mp3")
    mp3.write_bytes(resp.content)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "44100", str(out)],
                   check=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


def tts_piper(text: str, out: Path, length_scale: float = 0.9) -> float:
    raw = out.with_suffix(".raw.wav")
    subprocess.run([sys.executable, "-m", "piper", "-m", _voice(), "-f", str(raw),
                    "--length-scale", str(length_scale), "--noise-w", "0.5",
                    "--sentence-silence", "0.15"],
                   input=text.encode(), check=True, capture_output=True)
    # quita silencios largos (el modelo mete hasta 1,5 s) y acelera un poco el ritmo
    af = ("silenceremove=start_periods=1:start_threshold=-40dB:stop_periods=-1:"
          "stop_duration=0.2:stop_threshold=-40dB,atempo=1.08,aresample=44100")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", af, str(out)],
                   check=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]+")


def _emoji_img(emoji: str, size: int) -> Image.Image:
    """Noto Color Emoji solo se rasteriza a 109 px; se escala después."""
    font = ImageFont.truetype(EMOJI_FONT, 109)
    im = Image.new("RGBA", (int(140 * len(emoji)), 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), emoji, font=font, embedded_color=True)
    im = im.crop(im.getbbox())
    k = size / im.height
    return im.resize((max(1, int(im.width * k)), size), Image.LANCZOS)


def _ease_out_back(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def _fit(d, text: str, max_w: int, size: int, font_path: str, max_lines: int = 6):
    """Reduce la fuente hasta que el texto quepa en max_w y max_lines."""
    while size > 40:
        font = ImageFont.truetype(font_path, size)
        avg = d.textlength("abcdefghijklmnopqrstuvwxyz", font=font) / 26
        lines = textwrap.wrap(text, width=max(8, int(max_w / avg)))
        if len(lines) <= max_lines and all(d.textlength(l, font=font) <= max_w for l in lines):
            return font, lines
        size -= 6
    return ImageFont.truetype(font_path, size), textwrap.wrap(text, 20)


class Background:
    """Césped con franjas que se desplazan y círculo central que late."""

    def __init__(self):
        self.tile = Image.new("RGB", (W * 2, H), GREEN_D)
        d = ImageDraw.Draw(self.tile)
        for i in range(0, 16, 2):
            d.rectangle([i * W // 8, 0, (i + 1) * W // 8, H], fill=STRIPE)

    def frame(self, t: float) -> Image.Image:
        off = int(t * 60) % (W // 4)
        img = self.tile.crop((off, 0, off + W, H))
        d = ImageDraw.Draw(img)
        r = 300 + 12 * math.sin(t * 2 * math.pi * 104 / 60)  # late al ritmo de la música
        d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=LINE, width=6)
        d.line([(0, H // 2), (W, H // 2)], fill=LINE, width=6)
        # viñeta inferior y superior para dar profundidad
        return img


def _word_img(word: str, font, color) -> Image.Image:
    w = int(font.getlength(word)) + 20
    h = int(font.size * 1.35)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((10 + 4, 6), word, font=font, fill=(0, 0, 0, 140))  # sombra
    d.text((10, 0), word, font=font, fill=color)
    return im


class Scene:
    def __init__(self, sc: dict, default_label: str, speech: float, dur: float):
        self.sc, self.speech, self.dur = sc, speech, dur
        self.label = sc.get("label", default_label)
        probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        self.big = sc.get("big")
        found = "".join(_EMOJI_RE.findall(sc["text"])).replace("\ufe0f", "")
        text = " ".join(_EMOJI_RE.sub("", sc["text"]).split())
        emoji = sc.get("emoji") or found
        self.emoji = _emoji_img(emoji, 230 if not self.big else 150) if emoji else None
        self.font, lines = _fit(probe, text, 900, 92, BOLD)
        hl = [w.strip(".,¿?¡!") for w in (sc.get("highlight") or "").lower().split()]
        lh = self.font.size * 1.22
        y = 880 if self.big else (H - lh * len(lines)) / 2 + (90 if self.emoji else -40)
        self.words = []  # (img, x, y)
        for line in lines:
            x = (W - probe.textlength(line, font=self.font)) / 2
            for word in line.split():
                color = YELLOW if word.lower().strip(".,¿?¡!") in hl else WHITE
                im = _word_img(word, self.font, color)
                self.words.append((im, x - 10, y))
                x += probe.textlength(word + " ", font=self.font)
            y += lh
        self.lf = ImageFont.truetype(BOLD, 64)
        if self.big:
            self.bf, _ = _fit(probe, self.big, 900, 260, BOLD, 1)
            m = re.match(r"(\d+)(.*)", self.big)
            self.count = (int(m.group(1)), m.group(2)) if m and int(m.group(1)) > 9 else None

    def draw(self, img: Image.Image, t: float) -> None:
        d = ImageDraw.Draw(img)
        # etiqueta: cae desde arriba
        k = _ease_out_back(t / 0.35)
        lw = d.textlength(self.label, font=self.lf)
        y0 = -120 + (250 + 120) * k
        d.rounded_rectangle([(W - lw) / 2 - 40, y0, (W + lw) / 2 + 40, y0 + 110], 30, fill=YELLOW)
        d.text(((W - lw) / 2, y0 + 12), self.label, font=self.lf, fill=GREEN_D)
        # número grande: cuenta hacia arriba y rebota
        if self.big:
            text = self.big
            if "countdown" in self.sc.get("sfx", []):
                text = str(max(1, 3 - int((t - 0.15) / max(self.speech / 3, 0.3))))
            elif self.count:
                p = min(t / 0.7, 1.0)
                text = f"{round(self.count[0] * (1 - (1 - p) ** 3))}{self.count[1]}"
            s = 0.3 + 0.7 * _ease_out_back(t / 0.4)
            big = _word_img(text, self.bf, YELLOW)
            bw, bh = max(1, int(big.width * s)), max(1, int(big.height * s))
            big = big.resize((bw, bh), Image.LANCZOS)
            img.paste(big, (int((W - bw) / 2), int(640 - bh / 2)), big)
        # emoji: entra con rebote y luego flota
        if self.emoji is not None:
            s = _ease_out_back((t - 0.1) / 0.35) if t > 0.1 else 0
            if s > 0.05:
                e = self.emoji
                ew, eh = max(1, int(e.width * s)), max(1, int(e.height * s))
                e = e.resize((ew, eh), Image.BILINEAR).rotate(8 * math.sin(t * 3), expand=True,
                                                               resample=Image.BICUBIC)
                float_y = 14 * math.sin(t * 4)
                if self.big:
                    half = self.bf.getlength(self.big) / 2
                    cx, cy = W / 2 + half + 90, 520
                    if cx > W - 90:  # número muy ancho: emoji en la esquina
                        cx, cy = W - 110, 370
                else:
                    first_y = self.words[0][2] if self.words else H / 2
                    cx, cy = W / 2, first_y - 170
                img.paste(e, (int(cx - e.width / 2), int(cy - e.height / 2 + float_y)), e)
        # palabras: aparecen una a una al ritmo de la voz
        n = len(self.words)
        span = max(self.speech * 0.8, 0.3)
        for i, (im, x, y) in enumerate(self.words):
            t0 = 0.15 + span * i / max(n, 1)
            if t < t0:
                continue
            s = 0.4 + 0.6 * _ease_out_back((t - t0) / 0.18)
            if s >= 0.999 and abs(s - 1) < 1e-3:
                img.paste(im, (int(x), int(y)), im)
            else:
                w2, h2 = max(1, int(im.width * s)), max(1, int(im.height * s))
                r = im.resize((w2, h2), Image.BILINEAR)
                img.paste(r, (int(x + (im.width - w2) / 2), int(y + (im.height - h2) / 2)), r)


PANEL = (110, 425, 970, 885)  # zona del visual (x0, y0, x1, y1)
PANEL_CY = (PANEL[1] + PANEL[3]) // 2
MASCOT_FEET = 1262
NAVY, NAVY_L, ORANGE, INK = (16, 24, 44), (26, 38, 66), (255, 140, 40), (20, 20, 28)


class KBackground:
    """Fondo oscuro tipo pizarra con líneas de campo muy tenues (estilo karaoke)."""

    def __init__(self):
        self.base = Image.new("RGB", (W, H), NAVY)
        d = ImageDraw.Draw(self.base)
        for y in range(H):  # degradado vertical suave
            k = abs(y - H / 2) / (H / 2)
            c = tuple(int(NAVY_L[i] * (1 - k) + NAVY[i] * k) for i in range(3))
            d.line([(0, y), (W, y)], fill=c)
        lc = (36, 52, 86)
        d.rectangle([60, 140, W - 60, H - 140], outline=lc, width=4)
        d.line([(60, H // 2), (W - 60, H // 2)], fill=lc, width=4)
        d.rectangle([W / 2 - 220, 140, W / 2 + 220, 420], outline=lc, width=4)
        d.rectangle([W / 2 - 220, H - 420, W / 2 + 220, H - 140], outline=lc, width=4)

    def frame(self, t: float) -> Image.Image:
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        r = 260 + 10 * math.sin(t * 2 * math.pi * 104 / 60)
        d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=(40, 58, 96), width=4)
        return img


def _tile(ch: str, size: int, fill, fg) -> Image.Image:
    im = Image.new("RGBA", (size + 12, size + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 12, size + 6, size + 14], 22, fill=(0, 0, 0, 120))  # sombra
    d.rounded_rectangle([0, 0, size, size], 22, fill=fill)
    f = ImageFont.truetype(BOLD, int(size * 0.62))
    tw = d.textlength(ch, font=f)
    d.text(((size - tw) / 2, size * 0.12), ch, font=f, fill=fg)
    return im


def _word_times(words: list[str], speech: float) -> list[float]:
    """Reparte la duración de la voz entre palabras según su longitud."""
    w = [len(x) + 2 for x in words]
    tot, acc, out = sum(w), 0, []
    for x in w:
        out.append(0.15 + speech * acc / tot)
        acc += x
    return out


class KScene:
    """Escena estilo karaoke: gancho fijo arriba, visual en el centro, subtítulo palabra a palabra."""

    def __init__(self, sc: dict, speech: float, dur: float):
        self.sc, self.speech, self.dur = sc, speech, dur
        probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        say = sc.get("say", sc.get("text", ""))
        self.words = _EMOJI_RE.sub("", say).split()
        self.times = _word_times(self.words, speech)
        self.hl = {w.strip(".,¿?¡!:;…").lower() for w in (sc.get("highlight") or "").split()}
        self.cf = ImageFont.truetype(BOLD, 86)
        # bloques de subtítulo de ~18 caracteres
        self.chunks, cur = [], []
        for i, w in enumerate(self.words):
            if cur and (len(" ".join(self.words[j] for j in cur + [i])) > 18 or len(cur) >= 4):
                self.chunks.append(cur)
                cur = []
            cur.append(i)
        if cur:
            self.chunks.append(cur)
        emoji = sc.get("emoji") or "".join(_EMOJI_RE.findall(sc.get("text", ""))).replace("\ufe0f", "")
        self.tiles = sc.get("tiles") or []
        self.big = sc.get("big")
        small = bool(self.tiles or self.big)
        self.emoji = _emoji_img(emoji, 150 if small else 280) if emoji else None
        if self.tiles:
            n = len(self.tiles)
            self.ts = min(130, int((PANEL[2] - PANEL[0] - 60) / n) - 14)
            hl_idx = set(sc.get("tiles_hl", []))
            self.tile_imgs = [_tile(c, self.ts, ORANGE if i in hl_idx else (245, 240, 228),
                                    WHITE if i in hl_idx else INK) for i, c in enumerate(self.tiles)]
        if self.big:
            self.bf, _ = _fit(probe, self.big, 820, 200, BOLD, 1)
            m = re.match(r"(\d+)(.*)", self.big)
            self.count = (int(m.group(1)), m.group(2)) if m and int(m.group(1)) > 9 else None

    def _paste_scaled(self, img, im, cx, cy, s, rot=0.0):
        if s <= 0.05:
            return
        w2, h2 = max(1, int(im.width * s)), max(1, int(im.height * s))
        r = im.resize((w2, h2), Image.BILINEAR)
        if rot:
            r = r.rotate(rot, expand=True, resample=Image.BICUBIC)
        img.paste(r, (int(cx - r.width / 2), int(cy - r.height / 2)), r)

    def draw(self, img: Image.Image, t: float, captions: bool = True) -> None:
        d = ImageDraw.Draw(img)
        cy = PANEL_CY
        # panel fijo para el visual: todo el vídeo usa las mismas zonas
        k = _ease_out_back(t / 0.3)
        if self.sc.get("anim"):
            from . import anim
            anim.draw(img, self.sc["anim"], t, self.dur, PANEL, full=True)
        elif k > 0.02:
            pw, ph = (PANEL[2] - PANEL[0]) / 2 * min(k, 1.04), (PANEL[3] - PANEL[1]) / 2 * min(k, 1.04)
            d.rounded_rectangle([W / 2 - pw, cy - ph, W / 2 + pw, cy + ph], 44, fill=(22, 32, 58),
                                outline=(46, 64, 104), width=4)
        if self.tiles:
            n, step = len(self.tiles), self.ts + 14
            x0 = (W - step * n) / 2 + step / 2
            ty = cy + (95 if self.emoji is not None else 0)
            span = max(min(self.speech * 0.6, 0.12 * n), 0.3)
            for i, im in enumerate(self.tile_imgs):
                t0 = 0.15 + span * i / n
                s = _ease_out_back((t - t0) / 0.22) if t > t0 else 0
                self._paste_scaled(img, im, x0 + i * step, ty, s)
        if self.big:
            text = self.big
            if self.count:
                p = min(t / 0.7, 1.0)
                text = f"{round(self.count[0] * (1 - (1 - p) ** 3))}{self.count[1]}"
            big = _word_img(text, self.bf, YELLOW)
            by = cy + (85 if self.emoji is not None else 0)
            self._paste_scaled(img, big, W / 2, by, 0.3 + 0.7 * _ease_out_back(t / 0.4))
        if self.emoji is not None:
            ey = cy - 120 if (self.tiles or self.big) else cy
            s = _ease_out_back((t - 0.05) / 0.35) if t > 0.05 else 0
            self._paste_scaled(img, self.emoji, W / 2, ey + 14 * math.sin(t * 4), s, 6 * math.sin(t * 3))
        if captions:
            self.draw_caption(img, t)

    def _altura_subtitulo(self, t: float) -> int:
        """`caption_ys` de la escena: [[desde, hasta, y], ...] en segundos, para que el subtítulo no tape una cara."""
        return next((y for a, b, y in self.sc.get("caption_ys", []) if a <= t < b), getattr(self, "cap_y", 1150))

    def draw_caption(self, img: Image.Image, t: float) -> None:
        d = ImageDraw.Draw(img)
        # subtítulo karaoke
        cur = max([i for i, t0 in enumerate(self.times) if t >= t0] or [0])
        if getattr(self, "pair_mode", False):
            # estilo «par»: dos palabras en minúscula, blancas con borde negro, sin colores
            i0 = cur - cur % 2
            txt = " ".join(w.strip(".,…:;") for w in self.words[i0:i0 + 2]).lower().strip()   # sin puntos ni comas
            f = ImageFont.truetype(BOLD, 92)
            lw = d.textlength(txt, font=f)
            if lw > W - 100:
                f = ImageFont.truetype(BOLD, int(92 * (W - 100) / lw))
                lw = d.textlength(txt, font=f)
            k = min(1.0, (t - self.times[i0]) / 0.1)
            y = self._altura_subtitulo(t) + 8 * (1 - k)
            d.text(((W - lw) / 2 + 4, y + 6), txt, font=f, fill=(0, 0, 0), stroke_width=11, stroke_fill=(0, 0, 0))
            d.text(((W - lw) / 2, y), txt, font=f, fill=WHITE, stroke_width=10, stroke_fill=(8, 8, 12))
            return
        if getattr(self, "word_mode", False):
            # estilo storytime: solo la palabra actual, grande y centrada, con un pequeño «pop»
            w = self.words[cur]
            key = w.strip(".,¿?¡!:;…").lower()
            k = min(1.0, (t - self.times[cur]) / 0.12)
            size = int(118 * (1.18 - 0.18 * k))
            f = ImageFont.truetype(BOLD, size)
            txt = w.upper()
            lw = d.textlength(txt, font=f)
            if lw > W - 80:
                f = ImageFont.truetype(BOLD, int(size * (W - 80) / lw))
                lw = d.textlength(txt, font=f)
            col = YELLOW if key in self.hl else WHITE
            d.text(((W - lw) / 2, 1180), txt, font=f, fill=col, stroke_width=12, stroke_fill=(5, 6, 12))
            return
        chunk = next(c for c in self.chunks if cur in c or c[-1] >= cur)
        line = " ".join(self.words[i] for i in chunk)
        lw = d.textlength(line, font=self.cf)
        y = 1300
        x = (W - lw) / 2
        for i in chunk:
            w = self.words[i]
            key = w.strip(".,¿?¡!:;…").lower()
            col = YELLOW if i == cur else (ORANGE if key in self.hl else WHITE)
            if i > cur:
                col = (205, 210, 220)
            if i == cur:
                bump = 10 * max(0.0, 1 - (t - self.times[i]) / 0.15)
                d.text((x, y - bump), w, font=self.cf, fill=col, stroke_width=10, stroke_fill=(5, 6, 12))
            else:
                d.text((x, y), w, font=self.cf, fill=col, stroke_width=9, stroke_fill=(5, 6, 12))
            x += d.textlength(w + " ", font=self.cf)


def _mascot_pose(sc: dict) -> str:
    if sc.get("pose"):
        return sc["pose"]
    if sc.get("big") or "ding" in sc.get("sfx", []):
        return "celebra"
    if "?" in sc.get("say", ""):
        return "piensa"
    if sc.get("tiles"):
        return "senala"
    return "explica"


def _draw_mascot(img: Image.Image, vida, cur: str, local: float, now: float, level: float,
                 cx: float = W / 2, feet: float = MASCOT_FEET, scale: float = 0.5) -> None:
    """level: volumen de la voz en este fotograma (0-1), mueve la boca y los gestos.

    vida: mascota_vida.Vida de este vídeo (parpadeo, respiración, peso, inercia y gestos).
    """
    from . import mascota as m
    from . import mascota_vida as mv
    pose, face, mouth = mv.frame(vida, cur, local, now, level, 1 / FPS)
    lay = m.render_layer(pose, scale=scale, mouth=mouth, face=face)
    d = ImageDraw.Draw(img)
    sw = (130 - 0.6 * pose.get("lift", 0)) * scale / 0.5
    d.ellipse([cx - sw, feet - 10 * scale / 0.5, cx + sw, feet + 14 * scale / 0.5], fill=(10, 14, 28))
    img.paste(lay, (int(cx - 500 * scale), int(feet - m.GROUND * scale)), lay)


_HOOK_CACHE: dict = {}


def _hook_layout(hook: str, font):
    """Ajusta el tamaño para que el gancho quepa en 2 líneas (no invade el panel)."""
    if hook in _HOOK_CACHE:
        return _HOOK_CACHE[hook]
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for size in range(font.size, 38, -2):
        f = ImageFont.truetype(BOLD, size)
        words, lines, cur = hook.split(), [], ""
        for w in words:
            test = f"{cur} {w}".strip()
            if probe.textlength(test, font=f) <= W - 200:
                cur = test
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        if len(lines) <= 2:
            break
    _HOOK_CACHE[hook] = (f, lines)
    return f, lines


def _hook_bar(img: Image.Image, hook: str, t: float, font, t_fin: float | None = None) -> None:
    """Pregunta gancho fija arriba durante todo el vídeo (o hasta t_fin: entonces sube y se va en 0,3 s,
    para no tapar los rótulos 3D que van arriba del plano)."""
    d = ImageDraw.Draw(img)
    font, lines = _hook_layout(hook, font)
    lh = font.size * 1.2
    h = lh * len(lines) + 50
    k = _ease_out_back(t / 0.4)
    y0 = -h + (200 + h) * k
    if t_fin is not None and t > t_fin:
        s = min(1.0, (t - t_fin) / 0.3)
        if s >= 1.0:
            return
        y0 = 200 - (200 + h) * s * s
    d.rounded_rectangle([70, y0, W - 70, y0 + h], 34, fill=WHITE)
    for j, l in enumerate(lines):
        lw = d.textlength(l, font=font)
        d.text(((W - lw) / 2, y0 + 22 + j * lh), l, font=font, fill=INK)


def _sigueme_img(texto: str) -> Image.Image:
    """Botón rojo «SÍGUEME» con una línea debajo (campo `sigueme` del guion)."""
    fb, ft = ImageFont.truetype(BOLD, 74), ImageFont.truetype(BOLD, 46)
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    while d.textlength(texto, font=ft) > W - 220 and ft.size > 24:
        ft = ImageFont.truetype(BOLD, ft.size - 2)
    bw = int(d.textlength("SÍGUEME", font=fb)) + 110
    w = max(bw, int(d.textlength(texto, font=ft))) + 40
    im = Image.new("RGBA", (w, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (w - bw) // 2
    d.rounded_rectangle([x0, 14, x0 + bw, 134], 60, fill=(0, 0, 0, 110))
    d.rounded_rectangle([x0, 4, x0 + bw, 124], 60, fill=(230, 28, 36), outline=WHITE, width=6)
    d.text((w / 2, 64), "SÍGUEME", font=fb, fill=WHITE, anchor="mm")
    d.text((w / 2, 178), texto, font=ft, fill=WHITE, anchor="mm", stroke_width=7, stroke_fill=(8, 8, 12))
    return im


def _sigueme_escala(local: float, dur: float) -> float:
    """Entra a los 0,5 s de la última escena y se va 0,2 s antes del final, para no ensuciar el bucle."""
    if local < 0.5 or local > dur - 0.2:
        return 0.0
    return min(_ease_out_back((local - 0.5) / 0.3), max(0.0, (dur - 0.2 - local) / 0.12))


GEMINI_ENV = os.environ.get("GEMINI_ENV", "/mnt/project-files/yt-auto/secrets/gemini.env")


def _gemini_on() -> bool:
    if os.environ.get("GEMINI_OFF") == "1":
        return False
    if not os.environ.get("GEMINI_API_KEY") and Path(GEMINI_ENV).exists():
        for line in Path(GEMINI_ENV).read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() == "GEMINI_API_KEY":
                os.environ["GEMINI_API_KEY"] = v.strip()
    return bool(os.environ.get("GEMINI_API_KEY"))


def _pretts(spec: dict, tmp: Path) -> list[float] | None:
    """Voz por defecto desde el 27-nov: Gemini TTS, voz Orus (elegida por el usuario).
    Narra todo el guion en una petición (o lo saca de la caché). Si no hay clave, GEMINI_OFF=1
    o falla, devuelve None y se usa el motor de siempre (TTS_ENGINE)."""
    if not _gemini_on():
        return None
    from . import tts_gemini
    texts = [sc.get("say") or sc["text"] for sc in spec["scenes"]]
    try:
        return tts_gemini.tts_batch(texts, [tmp / f"{i}.wav" for i in range(len(texts))],
                                    style=spec.get("voice_style"), voice=spec.get("voice"))
    except Exception as e:  # noqa: BLE001 - nunca romper la producción por la voz
        print(f"Gemini TTS falló ({e}); uso el motor por defecto", file=sys.stderr)
        return None


def _linea(spec: dict, tmp: Path, karaoke: bool) -> tuple[list, list, list, float]:
    """La línea de tiempo del guion: (segundo, escena, habla, duración), las voces y los efectos con su segundo, y el total."""
    from . import audio

    linea, voices, sfx, t = [], [], [], 0.0
    pre = _pretts(spec, tmp)
    for i, sc in enumerate(spec["scenes"]):
        wav = tmp / f"{i}.wav"
        speech = pre[i] if pre else tts(sc.get("say") or sc["text"], wav)
        dur = speech + sc.get("pause", 0.05 if karaoke else 0.15) + 0.15
        voices.append((t + 0.15, audio.read_wav(wav)))
        sfx.append((max(0.0, t - 0.1), "whoosh"))
        if sc.get("big"):
            sfx.append((t + 0.1, "pop"))
        if sc.get("tiles"):
            n = len(sc["tiles"])
            span = max(min(speech * 0.6, 0.12 * n), 0.3)
            sfx += [(t + 0.15 + span * k / n, "tick") for k in range(n)]
        a = sc.get("anim")
        if a == "meteorito":
            sfx.append((t + 0.15, "fall"))
        elif a == "impacto":
            sfx += [(t, "fall"), (t + 1.0, "boom")]
        elif a == "airburst":
            sfx.append((t + 0.9, "boom"))
        elif a == "crater":
            sfx += [(t + 0.6 + k * 0.16, "tick") for k in range(11)]
        elif a == "mordisco":
            sfx.append((t + 0.9, "pop"))
        elif a == "cola":
            sfx.append((t + 0.35, "pop"))
        elif a == "presa":
            sfx += [(t + 0.15 + k * 0.18, "tick") for k in range(12)]
        elif a == "porteria_cero":
            sfx.append((t + 0.3, "ding"))
        elif a == "suspendido":
            sfx.append((t + 0.55, "pop"))
        for name in sc.get("sfx", []):
            if name == "segundos":
                sfx += [(t + k, "tick") for k in range(1, int(dur))]
            elif name == "countdown":
                sfx += [(t + 0.15 + k * speech / 3, "tick") for k in range(3)]
            else:                                   # «nombre@segundos» fija el instante dentro de la escena
                nm, _, off = name.partition("@")
                sfx.append((t + (float(off) if off else 0.15), nm))
        linea.append((t, sc, speech, dur))
        t += dur
    return linea, voices, sfx, t


def rehacer_sonido(script_path: str | Path, video: str | Path, salida: str | Path) -> float:
    """Vuelve a mezclar la voz, la música y los efectos de un vídeo ya montado. La imagen se copia tal cual."""
    from . import audio

    spec = yaml.safe_load(Path(script_path).read_text(encoding="utf-8"))
    karaoke = spec.get("style") == "karaoke"
    hay = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                               check=True, capture_output=True, text=True).stdout)
    with tempfile.TemporaryDirectory() as tmp:
        mixwav = Path(tmp) / "mix.wav"
        _, voices, sfx, total = _linea(spec, Path(tmp), karaoke)
        if abs(hay - total) > 0.1:
            raise RuntimeError(f"El vídeo dura {hay:.2f} s y el guion {total:.2f} s: no son el mismo montaje")
        audio.mix(total, voices, sfx, mixwav, bpm=124 if karaoke else 104)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(mixwav), "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(salida)], check=True)
    return total


def render(script_path: str | Path, out_path: str | Path) -> float:
    from . import audio

    spec = yaml.safe_load(Path(script_path).read_text(encoding="utf-8"))
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    default_label = spec.get("label", "¿SABÍAS QUE...?")
    karaoke = spec.get("style") == "karaoke"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        linea, voices, sfx, total = _linea(spec, tmp, karaoke)
        scenes = []
        for t, sc, speech, dur in linea:
            ks = KScene(sc, speech, dur) if karaoke else Scene(sc, default_label, speech, dur)
            if karaoke:
                ks.word_mode = spec.get("caption") in ("palabra", "par")
                ks.pair_mode = spec.get("caption") == "par"
                ks.cap_y = spec.get("caption_y", 1150)
            scenes.append((t, ks))
        # retención: golpe de zoom + sonido en cada palabra clave (máx. uno cada 0,7 s)
        punches = []
        if karaoke:
            for st, scn in scenes:
                for w, t0 in zip(scn.words, scn.times):
                    if w.strip(".,¿?¡!:;…").lower() in scn.hl and (not punches or st + t0 - punches[-1] > 0.7):
                        punches.append(st + t0)
        mixwav = tmp / "mix.wav"
        audio.mix(total, voices, sfx, mixwav, bpm=124 if karaoke else 104)

        # volumen de la voz por fotograma (para la boca de la mascota)
        import numpy as np
        vtrack = np.zeros(int(total * audio.SR) + audio.SR)
        for st, data in voices:
            p0 = int(st * audio.SR)
            vtrack[p0:p0 + len(data)] += data[: len(vtrack) - p0]
        hop = audio.SR // FPS
        env = np.array([np.sqrt(np.mean(vtrack[i * hop:(i + 1) * hop] ** 2)) for i in range(int(total * FPS) + 1)])
        env = np.clip(env / (np.percentile(env[env > 0.005], 90) if (env > 0.005).any() else 1), 0, 1)
        env = np.convolve(env, np.ones(3) / 3, mode="same")
        bg = KBackground() if karaoke else Background()
        hf = ImageFont.truetype(SEMI, 48)
        hookf = ImageFont.truetype(BOLD, 62)
        boton = _sigueme_img(spec["sigueme"]) if spec.get("sigueme") else None
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(mixwav),
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_path)],
            stdin=subprocess.PIPE)
        last_prev = last_frame = None
        last_idx = 0
        from .mascota_vida import Vida
        vida = Vida(seed=sum(map(ord, Path(out_path).stem)))
        for f in range(int(total * FPS)):
            now = f / FPS
            start, scene = next((s, sc) for s, sc in reversed(scenes) if s <= now)
            local = now - start
            img = bg.frame(now)
            idx = next(i for i, (st, _) in enumerate(scenes) if st == start)
            closing = karaoke and idx == len(scenes) - 1 and len(scenes) > 1 and not spec["scenes"][idx].get("anim")
            if not closing:  # en el cierre solo quedan fondo, mascota y subtítulo
                scene.draw(img, local)
            if karaoke and spec.get("mascot", True):
                cur = "saluda" if closing and not spec["scenes"][idx].get("pose") else _mascot_pose(spec["scenes"][idx])
                if spec["scenes"][idx].get("anim") and not closing:  # animación a pantalla completa: mascota en la esquina
                    _draw_mascot(img, vida, cur, local, now, float(env[f]), cx=W - 150, feet=1290, scale=0.3)
                else:
                    _draw_mascot(img, vida, cur, local, now, float(env[f]))
            if closing:
                # cierre: la cámara se acerca a la mascota y los subtítulos quedan fijos encima
                z = 1 + 0.75 * (1 - (1 - min(local / 0.7, 1.0)) ** 3)
                cw, ch = W / z, H / z
                cx, cyz = W / 2, MASCOT_FEET - (1250 - H / 2) / z  # pies justo encima del subtítulo
                x0 = min(max(cx - cw / 2, 0), W - cw)
                y0 = min(max(cyz - ch / 2, 0), H - ch)
                img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)
                scene.draw_caption(img, local)
            elif karaoke and spec.get("hook"):
                n_hook = spec.get("hook_escenas")          # solo durante las N primeras escenas
                t_fin = scenes[n_hook][0] if n_hook and n_hook < len(scenes) else None
                _hook_bar(img, spec["hook"], now, hookf, t_fin)
            if boton is not None and idx == len(scenes) - 1:
                k = _sigueme_escala(local, total - start)
                if k > 0.05:
                    b = boton if abs(k - 1) < 0.01 else boton.resize(
                        (max(1, int(boton.width * k)), max(1, int(boton.height * k))), Image.BILINEAR)
                    # a la altura del pecho, encima del rótulo: arriba tapaba los ojos en los primeros planos
                    img.paste(b, (int(W / 2 - b.width / 2), int(spec.get("sigueme_y", 1110) - b.height / 2)), b)
            if punches:
                lp = max([p for p in punches if p <= now] or [-9])
                a = now - lp
                if a < 0.3:
                    z = 1 + 0.075 * (1 - a / 0.3) ** 2
                    sh = int(8 * (1 - a / 0.12)) if a < 0.12 else 0
                    zw, zh = int(W * z), int(H * z)
                    ox, oy = (zw - W) // 2 + (sh if f % 2 else -sh), (zh - H) // 2
                    img = img.resize((zw, zh), Image.BILINEAR).crop((ox, oy, ox + W, oy + H))
            d = ImageDraw.Draw(img)
            d.rectangle([0, 0, int(W * now / total), 14], fill=YELLOW)
            d.text(((W - d.textlength(HANDLE, font=hf)) / 2, H - 420), HANDLE, font=hf,
                   fill=(170, 210, 185))
            # transición: barrido lateral con desenfoque de movimiento entre escenas
            if karaoke and idx != last_idx:
                last_prev, last_idx = last_frame, idx
            if karaoke and idx > 0 and local < 0.28 and last_prev is not None and spec.get("transition") != "none":
                p = 1 - (1 - local / 0.28) ** 3
                off = int(W * p)
                comp = Image.new("RGB", (W, H))
                comp.paste(last_prev, (-off, 0))
                comp.paste(img, (W - off, 0))
                if p < 0.9:
                    sm = comp.resize((W // 6, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
                    comp = Image.blend(comp, sm, 0.55 * (1 - p))
                img = comp
            elif not karaoke and local < 0.2:
                z = 1.06 - 0.06 * (local / 0.2)
                zw, zh = int(W * z), int(H * z)
                img = img.resize((zw, zh), Image.BILINEAR).crop(
                    ((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
            if karaoke:
                last_frame = img
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg falló al codificar el vídeo")
    return total


if __name__ == "__main__":
    from .cli import load_env
    load_env()
    print(f"{render(sys.argv[1], sys.argv[2]):.1f} s -> {sys.argv[2]}")
