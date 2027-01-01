"""Música de fondo y efectos de sonido sintetizados (originales, sin derechos de terceros)."""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100
_rng = np.random.default_rng(7)


def _env(n: int, attack: float = 0.005, decay: float = 8.0) -> np.ndarray:
    t = np.arange(n) / SR
    a = np.clip(t / attack, 0, 1)
    return a * np.exp(-decay * t)


def whoosh(dur: float = 0.35) -> np.ndarray:
    n = int(dur * SR)
    noise = _rng.standard_normal(n)
    # barrido: de grave a agudo con forma de campana
    t = np.linspace(0, 1, n)
    shape = np.sin(np.pi * t) ** 2
    lp = np.convolve(noise, np.ones(12) / 12, mode="same")
    hp = noise - np.convolve(noise, np.ones(40) / 40, mode="same")
    return (lp * (1 - t) + hp * t) * shape * 0.35


def pop() -> np.ndarray:
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    f = 600 + 900 * np.exp(-30 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 30) * 0.5


def tick() -> np.ndarray:
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2200 * t) + 0.5 * _rng.standard_normal(n)) * _env(n, 0.0005, 90) * 0.35


def ding() -> np.ndarray:
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318.5, 1), (1975.5, 0.5), (2637, 0.25)))
    return x * _env(n, 0.002, 4) * 0.3


def music(seconds: float, bpm: int = 104) -> np.ndarray:
    """Loop sencillo: bombo, hi-hat, bajo y arpegio en La menor."""
    n = int(seconds * SR) + SR
    out = np.zeros(n)
    beat = 60 / bpm
    kick_n = int(0.25 * SR)
    kt = np.arange(kick_n) / SR
    kick = np.sin(2 * np.pi * np.cumsum(50 + 90 * np.exp(-25 * kt)) / SR) * _env(kick_n, 0.001, 14)
    hat_n = int(0.04 * SR)
    hat_noise = _rng.standard_normal(hat_n)
    hat = (hat_noise - np.convolve(hat_noise, np.ones(4) / 4, mode="same")) * _env(hat_n, 0.0005, 70) * 0.25
    roots = [55.0, 43.65, 65.41, 49.0]  # A1 F1 C2 G1
    chords = [[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 293.66]]

    def add(sig: np.ndarray, p: int) -> None:
        end = min(p + len(sig), n)
        out[p:end] += sig[: end - p]

    i, t = 0, 0.0
    while t < seconds + 1:
        bar, step = divmod(i, 8)  # corcheas
        pos = int(t * SR)
        if step in (0, 4):
            add(kick * 0.9, pos)
        add(hat * (1.0 if step % 2 else 0.6), pos)
        if step in (0, 3, 6):
            bn = int(beat * 0.9 * SR)
            bt = np.arange(bn) / SR
            add(np.tanh(2 * np.sin(2 * np.pi * roots[bar % 4] * bt)) * _env(bn, 0.005, 3) * 0.28, pos)
        nn = int(beat / 2 * 0.9 * SR)
        nt = np.arange(nn) / SR
        f = chords[bar % 4][step % 3] * (2 if step >= 4 else 1)
        add((np.sin(2 * np.pi * f * nt) + 0.3 * np.sin(4 * np.pi * f * nt)) * _env(nn, 0.003, 9) * 0.10, pos)
        i += 1
        t += beat / 2
    return out[: int(seconds * SR)]


def boom() -> np.ndarray:
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    noise = np.convolve(_rng.standard_normal(n), np.ones(60) / 60, mode="same") * 6
    sub = np.sin(2 * np.pi * (55 * np.exp(-1.5 * t) + 30) * t)
    return (noise * 0.6 + sub) * _env(n, 0.004, 2.5) * 0.7


def fall() -> np.ndarray:
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    f = 1800 * np.exp(-1.6 * t) + 200
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + 0.15 * _rng.standard_normal(n)
    return x * np.clip(t / 0.3, 0, 1) * 0.4


def hit() -> np.ndarray:
    """Golpe corto para palabras clave: bombo grave + chasquido."""
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-30 * t)) / SR) * _env(n, 0.001, 18)
    click = _rng.standard_normal(n) * _env(n, 0.0005, 120) * 0.25
    return (body * 0.55 + click) * 0.7


def clang() -> np.ndarray:
    """Golpe metálico (balón de hierro): parciales inarmónicos que se apagan + golpe grave."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    parts = ((410, 1.0, 5.0), (1093, 0.6, 7.0), (2010, 0.35, 9.0), (3170, 0.2, 12.0))
    ring = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-d * t) for f, a, d in parts)
    thump = np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-25 * t)) / SR) * np.exp(-14 * t)
    return (ring * 0.2 + thump * 0.5) * np.clip(t / 0.001, 0, 1)


def splash() -> np.ndarray:
    """Chapuzón: ruido filtrado que se abre y cae, con un golpe grave al entrar en el agua."""
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    noise = _rng.standard_normal(n)
    lp = np.convolve(noise, np.ones(6) / 6, mode="same")
    body = np.sin(2 * np.pi * np.cumsum(70 + 160 * np.exp(-20 * t)) / SR) * np.exp(-12 * t)
    return (lp * _env(n, 0.004, 5.5) * 0.55 + body * 0.35) * 0.8


def glup() -> np.ndarray:
    """Burbujas «glu-glup»: cuatro gotas con el tono subiendo, cada vez más rápidas."""
    out = np.zeros(int(0.7 * SR))
    for k, (st, f0) in enumerate(((0.0, 380), (0.17, 460), (0.31, 540), (0.42, 300))):
        n = int(0.11 * SR)
        t = np.arange(n) / SR
        f = f0 * (1 + 2.2 * t / 0.11)
        blip = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.003, 26)
        p = int(st * SR)
        out[p:p + n] += blip * (0.5 if k < 3 else 0.65)
    return out * 0.6


def rebobinar() -> np.ndarray:
    """Cinta rebobinando: chirrido que sube de tono a saltos, con siseo, 0,6 s."""
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = 500 + 2600 * (t / 0.6) ** 1.5 + 180 * np.sin(2 * np.pi * 23 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.12 + 0.08 * _rng.standard_normal(n)
    x = np.convolve(x, np.ones(5) / 5, mode="same")
    return x * np.clip(t / 0.03, 0, 1) * np.clip((0.6 - t) / 0.08, 0, 1) * 0.8


def silbato() -> np.ndarray:
    """Silbato de árbitro: tono agudo con trino (bola dentro), 0,5 s."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 2900 + 120 * np.sign(np.sin(2 * np.pi * 34 * t))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * _rng.standard_normal(n)
    return x * np.clip(t / 0.02, 0, 1) * np.clip((0.5 - t) / 0.06, 0, 1) * 0.22


def crac() -> np.ndarray:
    """Cristal que se raja: chasquidos secos muy juntos + golpe grave."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, st in enumerate((0.0, 0.018, 0.04, 0.07, 0.11)):
        p = int(st * SR)
        m = int(0.03 * SR)
        x[p:p + m] += _rng.standard_normal(m) * _env(m, 0.0003, 160) * (1 - 0.15 * k)
    thump = np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-30 * t)) / SR) * np.exp(-16 * t)
    return (x * 0.55 + thump * 0.45) * 0.55


SFX = {"rebobinar": rebobinar, "silbato": silbato, "crac": crac, "hit": hit, "clang": clang, "whoosh": whoosh, "pop": pop, "tick": tick, "ding": ding, "boom": boom, "fall": fall,
       "splash": splash, "glup": glup}


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
        assert w.getframerate() == SR, "las voces deben ir a 44,1 kHz"
    return data


def _place(track: np.ndarray, start: float, sig: np.ndarray) -> None:
    p = int(start * SR)
    end = min(p + len(sig), len(track))
    if end > p:
        track[p:end] += sig[: end - p]


def _nivel(x: np.ndarray, seg: float) -> np.ndarray:
    """Nivel eficaz en una ventana de `seg` segundos centrada en cada muestra."""
    m = int(seg * SR)
    c = np.concatenate([[0.0], np.cumsum(np.pad(x ** 2, (m // 2, m - m // 2)))])
    return np.sqrt(np.maximum(0, c[m:m + len(x)] - c[:len(x)]) / m)


def _deja_oir(voz: np.ndarray, fx: np.ndarray, margen: float) -> np.ndarray:
    """Recorta los efectos solo entre 300 y 4000 Hz, que es donde se entiende el habla, y solo mientras hay voz: ahí se quedan
    `margen` dB por debajo. El golpe grave y el aire agudo no se tocan."""
    f = np.fft.rfftfreq(len(fx), 1 / SR)
    habla_hz = (f >= 300) & (f <= 4000)
    medio = np.fft.irfft(np.fft.rfft(fx) * habla_hz, len(fx))
    v = _nivel(np.fft.irfft(np.fft.rfft(voz) * habla_hz, len(voz)), 0.12)
    paso = int(0.005 * SR)                              # se apartan 0,1 s antes de que empiece: «Quién» arranca flojo
    q = np.pad(v[::paso], (0, 20), mode="edge")
    luego = np.repeat(np.max([q[k:k + len(q) - 20] for k in range(21)], axis=0), paso)[:len(voz)]
    s = _nivel(medio, 0.04)
    tope = np.maximum(v, 0.35 * luego) * 10 ** (-margen / 20)
    g = np.where((luego > 0.2 * np.percentile(v, 90)) & (s > tope), tope / np.maximum(s, 1e-9), 1.0)
    m = int(0.03 * SR)
    g = np.convolve(np.pad(np.maximum(g, 0.12), m, mode="edge"), np.ones(m) / m, mode="same")[m:-m]
    return fx + medio * (g - 1)


def bajo_la_voz(voz: np.ndarray, fx: np.ndarray, margen: float = 9.0) -> np.ndarray:
    """Los efectos acompañan y no tapan: nunca más fuertes que la voz, a la mitad mientras habla y por debajo de ella donde se
    entiende el habla. Sin esto, el «boom» del inicio se comía la primera palabra del gancho."""
    pico = np.abs(voz).max()
    if not pico:
        return fx
    env = np.convolve(np.abs(voz), np.ones(2205) / 2205, mode="same")
    duck = np.convolve(np.where(env > 0.10 * pico, 0.5, 1.0), np.ones(3307) / 3307, mode="same")
    return _deja_oir(voz, np.tanh(fx * duck / 0.6) * 0.6 * pico * 0.88, margen)


def mix(total: float, voices: list[tuple[float, np.ndarray]], sfx: list[tuple[float, str]],
        out: Path, music_gain: float = 0.15, bpm: int = 104) -> None:
    n = int(total * SR)
    voice, fx = np.zeros(n), np.zeros(n)
    for start, data in voices:
        _place(voice, start, data)
    for start, name in sfx:
        _place(fx, start, SFX[name]())
    bed = music(total, bpm=bpm)
    # ducking: baja la música mientras habla la voz
    env = np.convolve(np.abs(voice), np.ones(2205) / 2205, mode="same")
    duck = np.convolve(np.where(env > 0.01, 0.3, 1.0), np.ones(4410) / 4410, mode="same")
    fade = np.ones(n)
    k = int(0.4 * SR)
    fade[:k] = np.linspace(0, 1, k)
    fade[-k:] = np.linspace(1, 0, k)
    master = voice + bajo_la_voz(voice, fx) + bed * music_gain * duck * fade
    master /= max(1.0, np.abs(master).max() / 0.95)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((master * 32767).astype(np.int16).tobytes())

