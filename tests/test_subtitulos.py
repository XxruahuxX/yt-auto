from ytauto import shorts


def _escena(**mas):
    ks = shorts.KScene(dict(say="Un meteorito va directo", **mas), 2.0, 2.2)
    ks.cap_y = 250
    return ks


def test_altura_del_subtitulo_por_tramos():
    ks = _escena(caption_ys=[[0, 1.5, 640]])
    assert [ks._altura_subtitulo(t) for t in (0, 1.49, 1.5, 2.1)] == [640, 640, 250, 250]


def test_altura_del_subtitulo_sin_tramos():
    assert _escena()._altura_subtitulo(1.0) == 250
