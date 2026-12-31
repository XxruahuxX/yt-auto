"""Mezcla en un vídeo ya montado los sonidos que acompañan al movimiento, por debajo de la voz.

    python -m ytauto.sonoriza entrada.mp4 guiones/sonidos/186.json salida.mp4 [--solo sonidos.wav]

El json lo escribe ytauto.b3d.sonidos: [{"escena", "dur", "sonidos": [[segundo, nombre, volumen], ...]}]. Lo que se pone o se
quita a mano está en extra.yaml, junto al json: {186: {bus: {mas: [[1.2, whoosh, 1.0]], sin: [toc]}}}. Todo se sintetiza aquí
(sin derechos de terceros). El sonido baja 6 dB mientras habla la voz y, en la banda del habla, nunca pasa de 6 dB por debajo de ella."""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import yaml

from . import audio

SR = audio.SR
_rng = np.random.default_rng(21)


def _banda(n: int, a: float, b: float) -> np.ndarray:
    """Ruido entre a y b hercios, con pico 1."""
    esp = np.fft.rfft(_rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    esp *= 1 / (1 + (a / np.maximum(f, 1)) ** 4) / (1 + (f / b) ** 4)
    x = np.fft.irfft(esp, n)
    return x / np.abs(x).max()


def _tono(n: int, f0: float, f1: float, tau: float) -> np.ndarray:
    """Seno que baja (o sube) de f0 a f1 con constante de tiempo tau."""
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / tau)) / SR)


def _cae(n: int, por_s: float, ataque: float = 0.002) -> np.ndarray:
    t = np.arange(n) / SR
    return np.clip(t / ataque, 0, 1) * np.exp(-por_s * t)


def corte() -> np.ndarray:
    """Roce de aire muy corto, para el cambio de plano."""
    n = int(0.20 * SR)
    u = np.linspace(0, 1, n)
    x = _banda(n, 350, 1300) * (1 - u) + _banda(n, 1400, 5200) * u
    return x * np.sin(np.pi * u ** 0.8) ** 2 * 0.30


def salto() -> np.ndarray:
    """Impulso hacia arriba: aire con un tono que sube."""
    n = int(0.24 * SR)
    u = np.linspace(0, 1, n)
    aire = _banda(n, 500, 3200) * np.sin(np.pi * u ** 0.6) ** 2
    t = np.arange(n) / SR
    silbo = np.sin(2 * np.pi * np.cumsum(240 + 520 * (t / 0.24) ** 1.3) / SR) * np.sin(np.pi * u) ** 1.5
    return aire * 0.22 + silbo * 0.13


def caida() -> np.ndarray:
    """Pies que caen al suelo: golpe grave, roce y polvo."""
    n = int(0.42 * SR)
    return _tono(n, 150, 50, 0.035) * _cae(n, 15) * 0.75 + _banda(n, 180, 900) * _cae(n, 30) * 0.28 + _banda(n, 1600, 5200) * _cae(n, 13, 0.02) * 0.06


def choque() -> np.ndarray:
    n = int(0.30 * SR)
    return _tono(n, 210, 75, 0.022) * _cae(n, 19) * 0.6 + _banda(n, 300, 3200) * _cae(n, 42, 0.001) * 0.45


def chut() -> np.ndarray:
    """Bota contra balón."""
    n = int(0.22 * SR)
    return _tono(n, 260, 78, 0.016) * _cae(n, 26, 0.001) * 0.8 + _banda(n, 900, 5000) * _cae(n, 130, 0.0005) * 0.30


def bote() -> np.ndarray:
    """Balón que bota."""
    n = int(0.20 * SR)
    return _tono(n, 210, 105, 0.014) * _cae(n, 30, 0.001) * 0.55 + _banda(n, 500, 2200) * _cae(n, 110, 0.0005) * 0.16


def toc() -> np.ndarray:
    n = int(0.14 * SR)
    return _tono(n, 520, 300, 0.012) * _cae(n, 42, 0.001) * 0.5 + _banda(n, 500, 3000) * _cae(n, 90, 0.0005) * 0.25


def metal() -> np.ndarray:
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    k = _rng.uniform(0.88, 1.14)
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-d * t) for f, a, d in ((1710, 1.0, 11), (2890, 0.7, 14), (4310, 0.45, 19), (6050, 0.25, 26)))
    return x * np.clip(t / 0.0008, 0, 1) * 0.20 + _tono(n, 190, 90, 0.015) * _cae(n, 34, 0.001) * 0.2


def susto() -> np.ndarray:
    """Dos notas pulsadas que suben."""
    n = int(0.34 * SR)
    out = np.zeros(n)
    for st, f in ((0.0, 987.8), (0.07, 1480.0)):
        p, m = int(st * SR), n - int(st * SR)
        t = np.arange(m) / SR
        out[p:] += (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)) * _cae(m, 17)
    return out * 0.20


def papel() -> np.ndarray:
    """Papel que se rasga."""
    n = int(0.38 * SR)
    grano = np.repeat(_rng.uniform(0.15, 1.0, n // 330 + 1), 330)[:n] ** 2
    u = np.linspace(0, 1, n)
    return _banda(n, 1800, 8000) * grano * np.sin(np.pi * u ** 0.7) * 0.42


def publico() -> np.ndarray:
    """Grada que se levanta y se apaga."""
    n = int(1.9 * SR)
    t = np.arange(n) / SR
    env = np.clip(t / 0.35, 0, 1) ** 1.5 * np.clip((1.9 - t) / 1.1, 0, 1) ** 1.3
    vaiven = 1 + 0.22 * np.sin(2 * np.pi * 5.3 * t) * np.sin(2 * np.pi * 0.7 * t + 1)
    x = _banda(n, 380, 1500) + 0.55 * _banda(n, 1500, 3600) + 0.35 * _banda(n, 160, 420)
    return x / np.abs(x).max() * env * vaiven * 0.45


def burbuja() -> np.ndarray:
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(420 + 2600 * t) / SR) * _cae(n, 28, 0.004) * 0.35


def pinchazo() -> np.ndarray:
    """Rueda que revienta y se queda sin aire."""
    n = int(0.75 * SR)
    t = np.arange(n) / SR
    fuga = _banda(n, 2200, 9000) * np.clip(t / 0.03, 0, 1) * np.exp(-3.4 * t) * (1 + 0.35 * np.sin(2 * np.pi * (26 - 18 * t) * t))
    return _tono(n, 320, 90, 0.012) * _cae(n, 34, 0.0006) * 0.7 + fuga * 0.22


def escape() -> np.ndarray:
    """Botella que sale disparada: chorro de gas que sube y baja."""
    n = int(1.05 * SR)
    t = np.arange(n) / SR
    v = 1 + 0.4 * np.sin(2 * np.pi * 3.1 * t)
    return (_banda(n, 1500, 7500) * 0.30 + _banda(n, 250, 1100) * 0.22) * v * np.clip(t / 0.05, 0, 1) * np.clip((1.05 - t) / 0.3, 0, 1)


def resbalon() -> np.ndarray:
    """Flauta de émbolo: sube al resbalar y cae."""
    n = int(0.62 * SR)
    t = np.arange(n) / SR
    u = t / 0.62
    f = 520 + 620 * np.sin(np.pi * np.minimum(1, u * 1.15)) - 260 * u
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.012 * np.sin(2 * np.pi * 7 * t))) / SR)
    return x * np.clip(t / 0.03, 0, 1) * np.clip((0.62 - t) / 0.12, 0, 1) * 0.20


def grillos() -> np.ndarray:
    """Noche de verano sin nadie: dos grillos."""
    n = int(1.15 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for st, f, a in ((0.0, 4150, 1.0), (0.42, 4150, 1.0), (0.84, 4150, 0.9), (0.21, 4620, 0.45), (0.66, 4620, 0.45)):
        u = t - st
        on = (u >= 0) & (u < 0.21)
        out += np.where(on, np.sin(2 * np.pi * f * u) * np.sin(np.pi * np.clip(u / 0.21, 0, 1)) * (0.5 + 0.5 * np.sin(2 * np.pi * 33 * u - 1.5)) ** 1.5, 0) * a
    return out * 0.17


def silbido() -> np.ndarray:
    """Quien silba mirando al techo para disimular."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for st, d, f in ((0.0, 0.17, 1175), (0.20, 0.17, 1319), (0.40, 0.17, 1175), (0.60, 0.36, 988)):
        u = t - st
        on = (u >= 0) & (u < d)
        out += np.where(on, np.sin(2 * np.pi * f * u + 0.5 * np.sin(2 * np.pi * 6 * u)) * np.clip(u / 0.02, 0, 1) * np.clip((d - u) / 0.05, 0, 1), 0)
    return (out + _banda(n, 1000, 2500) * 0.03 * (np.abs(out) > 0.01)) * 0.15


def camara() -> np.ndarray:
    """Obturador de una cámara de fotos."""
    n = int(0.20 * SR)
    out = np.zeros(n)
    for st, g in ((0.0, 1.0), (0.075, 0.75)):
        p, m = int(st * SR), n - int(st * SR)
        out[p:] += _banda(m, 1800, 7000) * _cae(m, 95, 0.0005) * g
    return out * 0.5


def lluvia() -> np.ndarray:
    n = int(1.7 * SR)
    t = np.arange(n) / SR
    gotas = np.zeros(n)
    for p in _rng.integers(0, n - 700, 160):
        gotas[p:p + 700] += np.sin(2 * np.pi * _rng.uniform(1600, 5200) * np.arange(700) / SR) * np.exp(-np.arange(700) / 90) * _rng.uniform(0.2, 1)
    return (_banda(n, 900, 9000) * 0.45 + gotas * 0.16) * np.clip(t / 0.25, 0, 1) * np.clip((1.7 - t) / 0.4, 0, 1) * 0.5


def fuego() -> np.ndarray:
    """Llamarada."""
    n = int(0.85 * SR)
    t = np.arange(n) / SR
    chasquidos = np.zeros(n)
    for p in _rng.integers(int(0.1 * SR), n - 400, 26):
        chasquidos[p:p + 400] += _rng.standard_normal(400) * np.exp(-np.arange(400) / 45) * _rng.uniform(0.1, 0.5)
    return _banda(n, 90, 900) * np.clip(t / 0.09, 0, 1) * np.exp(-3.6 * t) * 0.62 + chasquidos * 0.16


def hielo() -> np.ndarray:
    """Se congela: campanillas de cristal y un crujido."""
    n = int(0.8 * SR)
    out = _banda(n, 2500, 9000) * _cae(n, 26, 0.002) * 0.16
    for st, f in ((0.0, 2093), (0.05, 2637), (0.10, 3136), (0.15, 4186)):
        p, m = int(st * SR), n - int(st * SR)
        out[p:] += np.sin(2 * np.pi * f * np.arange(m) / SR) * _cae(m, 9) * 0.10
    return out


def alarma() -> np.ndarray:
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    f = np.where((t * 3.6) % 1 < 0.5, 784.0, 587.3)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return np.tanh(1.6 * x) * np.clip(t / 0.02, 0, 1) * np.clip((1.1 - t) / 0.25, 0, 1) * 0.11


def temblor() -> np.ndarray:
    """Suelo que tiembla."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    return _banda(n, 38, 170) * np.sin(np.pi * t / 0.9) ** 0.8 * (1 + 0.4 * np.sin(2 * np.pi * 11 * t)) * 0.5


def pasada() -> np.ndarray:
    """Un autobús que pasa muy cerca: crece, cruza en el centro (0,45 s) y se va más grave."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    x = (t - 0.45) / 0.45
    env = np.exp(-(x / 0.42) ** 2)
    motor = np.sign(np.sin(2 * np.pi * np.cumsum(96 - 26 / (1 + np.exp(-9 * x))) / SR)) * 0.10
    return (_banda(n, 160, 1500) * 0.55 + motor) * env * 0.9


def _ola(n: int) -> np.ndarray:
    """Entrada y salida suaves: encadenado cada medio segundo, suena seguido."""
    return np.sin(np.pi * np.arange(n) / n) ** 2


def carta() -> np.ndarray:
    """Tarjeta que cae sobre un montón."""
    n = int(0.09 * SR)
    return _banda(n, 1800, 7500) * _cae(n, 60, 0.0008) * 0.30 + _tono(n, 420, 180, 0.02) * _cae(n, 55, 0.001) * 0.35


def cohete() -> np.ndarray:
    """Motor de cohete: un segundo que entra y sale suave. Encadenado cada medio segundo suena seguido."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    return (_banda(n, 45, 240) * 0.60 + _banda(n, 500, 2600) * 0.17 * (1 + 0.3 * np.sin(2 * np.pi * 17 * t))) * _ola(n)


def agua() -> np.ndarray:
    """Agua que corre y sube, un segundo encadenable."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    gor = sum(np.sin(2 * np.pi * (f * t + 1.6 * np.sin(2 * np.pi * v * t))) for f, v in ((310, 7), (430, 5), (560, 9)))
    return (_banda(n, 160, 800) * 0.42 + _banda(n, 1200, 5200) * 0.12 + gor * 0.035) * _ola(n)


def rodar() -> np.ndarray:
    """Bola de nieve que rueda: bajo que retumba y nieve que cruje, un segundo encadenable."""
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    return (_banda(n, 45, 220) * 0.60 * (1 + 0.35 * np.sin(2 * np.pi * 4 * t)) + _banda(n, 1300, 4800) * 0.22 * np.abs(np.sin(2 * np.pi * 4.5 * t)) ** 3) * _ola(n)


def cruje() -> np.ndarray:
    """Cuerda tensa que cruje: chasquidos cada vez más juntos."""
    n = int(0.55 * SR)
    x, t0 = np.zeros(n), 0.0
    for k in range(17):
        i, m = int(t0 * SR), int(0.030 * SR)
        if i + m >= n:
            break
        x[i:i + m] += _tono(m, 900 + 40 * k, 520 + 24 * k, 0.008) * _cae(m, 120, 0.0008) * (0.5 + 0.5 * np.sin(np.pi * (k + 1) / 18))
        t0 += 0.042 - 0.0013 * k
    return x * 0.42 + _banda(n, 700, 2600) * _ola(n) * 0.05


SONIDOS = {f.__name__: f for f in (corte, salto, caida, choque, chut, bote, toc, metal, susto, papel, publico, burbuja, pinchazo, escape, resbalon, grillos, silbido, camara, lluvia, fuego,
                                   hielo, alarma, temblor, pasada, carta, cohete, agua, rodar, cruje)}
SONIDOS.update({k: v for k, v in audio.SFX.items() if k not in SONIDOS})


def pista(escenas: list, total: float) -> np.ndarray:
    """Todos los sonidos del vídeo en una pista, colocados por escena."""
    out, t0 = np.zeros(int(total * SR) + 1), 0.0
    for e in escenas:
        for t, nombre, vol, *_ in e["sonidos"]:
            x = SONIDOS[nombre]() * vol
            ini = t0 + t - (0.07 if nombre in ("corte", "salto") else 0.0)          # el aire va un pelo antes que la imagen
            audio._place(out, max(0.0, ini), x)
        t0 += e["dur"]
    return out


def escenas(ruta: Path) -> list:
    """El json de un vídeo con lo de extra.yaml ya sumado."""
    es = json.loads(ruta.read_text(encoding="utf-8"))
    extra = ruta.with_name("extra.yaml")
    a_mano = (yaml.safe_load(extra.read_text(encoding="utf-8")) or {}).get(int(ruta.stem), {}) if extra.exists() else {}
    for e in es:
        x = a_mano.get(e["escena"]) or {}
        primero = next((q for q in e["sonidos"] if q[1] == "susto"), None)              # un susto por escena: más, cansa
        suyos = [q for q in e["sonidos"] if q[1] not in x.get("sin", []) and (q[1] != "susto" or q is primero)]
        e["sonidos"] = sorted(suyos + [list(q) for q in x.get("mas", [])], key=lambda q: q[0])
    return es


def _nivel(x: np.ndarray, seg: float) -> np.ndarray:
    """Nivel eficaz en una ventana de `seg` segundos centrada en cada muestra."""
    m = int(seg * SR)
    c = np.concatenate([[0.0], np.cumsum(np.pad(x ** 2, (m // 2, m - m // 2)))])
    return np.sqrt(np.maximum(0, c[m:m + len(x)] - c[:len(x)]) / m)


def _deja_oir(voz: np.ndarray, fx: np.ndarray, margen: float = 6.0) -> np.ndarray:
    """Recorta los efectos solo entre 300 y 4000 Hz, que es donde se entiende el habla, y solo mientras hay voz: ahí se quedan
    `margen` dB por debajo. El golpe grave y el aire agudo no se tocan."""
    f = np.fft.rfftfreq(len(fx), 1 / SR)
    habla_hz = (f >= 300) & (f <= 4000)
    medio = np.fft.irfft(np.fft.rfft(fx) * habla_hz, len(fx))
    v = _nivel(np.fft.irfft(np.fft.rfft(voz) * habla_hz, len(voz)), 0.12)
    s = _nivel(medio, 0.04)
    tope = v * 10 ** (-margen / 20)
    g = np.where((v > 0.2 * np.percentile(v, 90)) & (s > tope), tope / np.maximum(s, 1e-9), 1.0)
    m = int(0.03 * SR)
    g = np.convolve(np.pad(np.maximum(g, 0.12), m, mode="edge"), np.ones(m) / m, mode="same")[m:-m]
    return fx + medio * (g - 1)


def mezclar(entrada: Path, escenas: list, salida: Path, solo: Path | None = None) -> dict:
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(entrada), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    voz = np.frombuffer(crudo, np.float32).astype(np.float64)
    fx = pista(escenas, len(voz) / SR)[:len(voz)]
    fx = np.pad(fx, (0, len(voz) - len(fx)))
    pico = np.abs(voz).max()
    env = np.convolve(np.abs(voz), np.ones(2205) / 2205, mode="same")
    duck = np.convolve(np.where(env > 0.10 * pico, 0.5, 1.0), np.ones(3307) / 3307, mode="same")
    fx = _deja_oir(voz, np.tanh(fx * duck / 0.6) * 0.6 * pico * 0.88)
    x = voz + fx
    x *= min(1.0, 0.98 / np.abs(x).max())
    if solo:
        _wav(solo, fx)
    tmp = Path(str(salida) + ".wav")
    _wav(tmp, x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada), "-i", str(tmp), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(salida)], check=True)
    tmp.unlink()

    def db(v):
        return round(20 * np.log10(max(1e-9, v)), 1)
    return dict(sonidos=sum(len(e["sonidos"]) for e in escenas), pico_voz=db(pico), pico_efectos=db(np.abs(fx).max()), rms_voz=db(np.sqrt((voz ** 2).mean())), rms_efectos=db(np.sqrt((fx ** 2).mean())))


def _wav(ruta: Path, x: np.ndarray) -> None:
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def main() -> None:
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    solo = Path(sys.argv[sys.argv.index("--solo") + 1]) if "--solo" in sys.argv else None
    if solo:
        a.remove(str(solo))
    print(mezclar(Path(a[0]), escenas(Path(a[1])), Path(a[2]), solo))


if __name__ == "__main__":
    main()
