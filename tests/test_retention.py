from ytauto.retention import analyze, biggest_drop, ratio_at, section

# Curva típica de Short: caída al principio, otra a mitad y repunte por bucle al final
CURVE = [(i / 100, y, 0.6) for i, y in enumerate(
    [1.0] + [0.8 - 0.002 * i for i in range(1, 50)] + [0.6 - 0.002 * i for i in range(50, 101)])]


def test_ratio_at_interpolates():
    c = [(0.0, 1.0, 0.5), (0.5, 0.5, 0.5), (1.0, 0.3, 0.5)]
    assert ratio_at(c, 0.25) == 0.75
    assert ratio_at(c, 0.0) == 1.0 and ratio_at(c, 1.0) == 0.3
    assert ratio_at([], 0.5) == 0.0


def test_biggest_drop_skips_start():
    x, drop = biggest_drop(CURVE)
    assert x == 0.5 and round(drop, 3) == 0.202


def test_analyze():
    d = analyze(CURVE, 30)
    assert d["drop_s"] == 15.0
    assert round(d["hook"], 2) == 0.78
    assert d["vs_yt"] == 0.6
    assert d["end"] == round(CURVE[-1][1], 3)


def test_section():
    rows = [{"id": "a", "title": "Vídeo A", "format": "serie", "duration_s": 30, "privacy": "public"},
            {"id": "b", "title": "Vídeo B", "format": "porque", "duration_s": 30, "privacy": "public"}]
    text = section(rows, {"a": {"avg_view_pct": 80, **analyze(CURVE, 30)}})
    assert "| serie | 1 | 80 %" in text and "Vídeo B" not in text
    assert "s 15" in text
    assert "Sin datos" in section(rows, {})


def test_biggest_drop_ignores_end():
    c = [(i / 100, 0.5, 0.5) for i in range(96)] + [(i / 100, 0.1, 0.5) for i in range(96, 101)]
    assert biggest_drop(c) == (0.0, 0.0)
