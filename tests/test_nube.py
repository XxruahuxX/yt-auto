"""Reparto del render en la nube: ni fotogramas repetidos ni huecos."""
import pytest

from ytauto import nube


def _escenas(*ns):
    return [dict(anim=f"x_3d_e{i}", dur=n / 24, n=n) for i, n in enumerate(ns)]


@pytest.mark.parametrize("ns", [(100, 60, 80, 90, 70, 75, 110, 95), (30,), (5, 5, 5), (500, 20)])
def test_trozos_cubren_todo_sin_repetir(ns):
    esc = _escenas(*ns)
    ts = nube.trozos(esc)
    assert len(ts) <= nube.MAQUINAS
    for e in esc:
        fs = [f for t in ts if "x_3d_" + t["escena"] == e["anim"] for f in range(t["desde"], t["hasta"] + 1)]
        assert fs == list(range(1, e["n"] + 1))


def test_fotogramas_como_la_plantilla():
    assert nube.fotogramas(4.3) == 104          # F(4.3) en video_penalti
    assert nube.duracion(3.0, {"pause": 0.6}) == pytest.approx(3.75)
    assert nube.duracion(3.0, {}) == pytest.approx(3.2)


def test_faltan_avisa_de_huecos(tmp_path):
    esc = _escenas(3)
    d = tmp_path / "x_3d_e0"
    d.mkdir()
    for f in (1, 3):
        (d / f"f_{f:04d}.png").touch()
    assert nube.faltan(tmp_path, esc) == ["x_3d_e0/f_0002.png"]


def test_numero():
    assert nube.numero("guiones/134_brasil_argentina.yaml") == "134"
