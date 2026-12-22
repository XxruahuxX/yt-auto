import json

import pytest

from ytauto import stats, temas


def _spec(*frases):
    return {"scenes": [{"say": f} for f in frases]}


def test_grupo_por_figuras():
    assert temas.grupo(_spec("Por Argentina: Messi... y Maradona.")) == "Messi o Cristiano"
    assert temas.grupo(_spec("Por Brasil: Neymar.")) == "otra figura"
    assert temas.grupo(_spec("Sus goles son muchos.", "¿Quién sería el capitán?")) == "sin figura"


def test_medianas_ignora_privados_recientes_y_estilo_antiguo():
    base = dict(grupo="sin figura", privacy="public", published="2026-12-10T10:00:00Z", age_h=100, views=1000)
    filas = [base, {**base, "views": 3000}, {**base, "privacy": "private", "views": 9},
             {**base, "age_h": 5, "views": 9}, {**base, "published": "2026-11-20T10:00:00Z", "views": 9}]
    assert temas.medianas(filas)["sin figura"] == dict(n=2, mediana=2000, minimo=1000, maximo=3000)


class _R:
    ok = True

    def json(self):
        return {"items": []}


def test_sin_permiso_usa_la_clave(monkeypatch):
    visto = {}

    def caducado():
        raise RuntimeError("invalid_grant")
    monkeypatch.setattr(stats, "_h", caducado)
    monkeypatch.setattr(stats.requests, "get", lambda url, **k: visto.update(k) or _R())
    monkeypatch.setenv("YOUTUBE_API_KEY", "k")
    assert stats._videos(["a"]) == []
    assert visto["params"]["key"] == "k" and visto["headers"] == {}
    monkeypatch.delenv("YOUTUBE_API_KEY")
    with pytest.raises(RuntimeError):
        stats._videos(["a"])


def test_subidas_quita_la_nota(monkeypatch, tmp_path):
    f = tmp_path / "u.json"
    f.write_text(json.dumps({"guiones/1.yaml (cortado, público)": {"id": "x"}, "guiones/2.yaml": "y"}))
    monkeypatch.setattr(stats, "UPLOADS", f)
    assert stats.subidas() == {"x": "guiones/1.yaml", "y": "guiones/2.yaml"}
