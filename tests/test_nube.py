"""Reparto del render en la nube: ni fotogramas repetidos ni huecos."""
import pytest

from ytauto import nube


def _escenas(*ns):
    return [dict(anim=f"x_3d_e{i}", dur=n / 24, n=n) for i, n in enumerate(ns)]


@pytest.mark.parametrize("ns", [(100, 60, 80, 90, 70, 75, 110, 95), (30,), (5, 5, 5), (500, 20), (110, 122, 85, 79, 112, 92, 169, 99, 92, 69)])
def test_trozos_cubren_todo_sin_repetir(ns):
    esc = _escenas(*ns)
    ts = nube.trozos(esc)
    assert all(t["hasta"] - t["desde"] < nube.MAX_PARTE for t in ts)          # ninguna parte llega al límite de GitHub
    assert len(ts) <= max(nube.MAQUINAS, sum(-(-n // nube.MAX_PARTE) for n in ns))
    for e in esc:
        fs = [f for t in ts if "x_3d_" + t["escena"] == e["anim"] for f in range(t["desde"], t["hasta"] + 1)]
        assert fs == list(range(1, e["n"] + 1))


def test_fotogramas_como_la_plantilla():
    assert nube.fotogramas(4.3, 24) == 104      # F(4.3) en video_penalti
    assert nube.fotogramas(2.91) == 90          # los 71 del guion, llevados a 30 por segundo


def test_cada_fotograma_del_video_usa_uno_distinto():
    """A 30 por segundo no puede haber imágenes repetidas: es lo que hacía que el movimiento fuera a tirones."""
    from ytauto.fps3d import fotogramas, indice
    inicio = 0.0
    for dur in (2.91, 2.456, 2.399, 2.816, 2.192, 2.535):
        n = fotogramas(dur)
        locales = [f / 30 - inicio for f in range(2000) if inicio <= f / 30 < inicio + dur]
        idx = [indice(t, 30, n) for t in locales]
        assert idx == list(range(idx[0], idx[0] + len(idx))) and idx[-1] <= n - 1
        inicio += dur


def test_fps_de_la_carpeta(tmp_path):
    from ytauto.fps3d import fps_de
    assert fps_de(tmp_path) == 24
    (tmp_path / "fps.txt").write_text("30")
    assert fps_de(tmp_path, 24) == 30


def test_duracion():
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


def test_plan_dice_cuantas_partes_hay(tmp_path, monkeypatch, capsys):
    """La última parte en acabar monta el vídeo: necesita saber cuántas son."""
    import json
    f = tmp_path / "pedido.json"
    f.write_text(json.dumps(dict(guion="guiones/195_x.yaml", version="v2", escenas=_escenas(100, 60, 80))))
    monkeypatch.setattr(nube, "PEDIDO", f)
    nube.plan()
    d = dict(x.split("=", 1) for x in capsys.readouterr().out.strip().splitlines())
    assert int(d["partes"]) == len(json.loads(d["matriz"])["include"]) and d["num"] == "195-v2"


def test_elegidos_escena_entera_o_tramos():
    """Para cambiar unas cámaras sin repetir el vídeo."""
    esc = _escenas(10, 20)
    assert nube.elegidos(["e0", "e1:3-5,9-9"], esc) == {("e0", f) for f in range(1, 11)} | {("e1", f) for f in (3, 4, 5, 9)}
    for mal in ("e2", "e1:15-21", "e1:0-4", "e1:9-7"):
        with pytest.raises(ValueError):
            nube.elegidos([mal], esc)
