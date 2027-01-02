from ytauto import shorts


def test_boton_entra_y_sale_antes_del_final():
    assert shorts._sigueme_escala(0.2, 4.0) == 0
    assert abs(shorts._sigueme_escala(2.0, 4.0) - 1) < 0.01
    assert shorts._sigueme_escala(3.9, 4.0) == 0


def test_boton_cabe_en_el_video():
    im = shorts._sigueme_img("un texto larguísimo que no cabría de ninguna manera en una sola línea del vídeo")
    assert im.width <= shorts.W
