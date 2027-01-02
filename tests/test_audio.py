"""Los efectos no pueden tapar la voz."""
import numpy as np

from ytauto import audio


def _banda(x, a=300, b=4000):
    f = np.fft.rfftfreq(len(x), 1 / audio.SR)
    return np.fft.irfft(np.fft.rfft(x) * ((f >= a) & (f <= b)), len(x))


def _db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


def _pistas():
    t = np.arange(2 * audio.SR) / audio.SR
    voz = np.where((t > .15) & (t < 1.2), .3 * np.sin(2 * np.pi * 600 * t) * np.clip((t - .15) / .1, 0, 1), 0)     # arranca floja
    fx = np.zeros_like(voz)
    audio._place(fx, .05, audio.boom())
    return voz, fx


def test_el_golpe_del_inicio_no_tapa_la_primera_palabra():
    voz, fx = _pistas()
    a, b = int(.2 * audio.SR), int(.5 * audio.SR)
    antes, ahora = _banda(fx), _banda(audio.bajo_la_voz(voz, fx))
    assert _db(antes[a:b]) > _db(_banda(voz)[a:b]) - 9          # así sonaba: el golpe encima de la voz
    assert _db(ahora[a:b]) < _db(_banda(voz)[a:b]) - 8


def test_sin_voz_los_efectos_no_se_tocan():
    _, fx = _pistas()
    assert audio.bajo_la_voz(np.zeros_like(fx), fx) is fx


def test_donde_nadie_habla_el_efecto_suena_mas():
    voz, _ = _pistas()
    nivel = []
    for t0 in (.6, 1.5):                                        # el mismo efecto, con la voz encima y en un silencio
        fx = np.zeros_like(voz)
        audio._place(fx, t0, audio.pop())
        nivel.append(_db(audio.bajo_la_voz(voz, fx)[int(t0 * audio.SR):int((t0 + .1) * audio.SR)]))
    assert nivel[1] > nivel[0] + 5
