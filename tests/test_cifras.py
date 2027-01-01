import pytest

from ytauto.cifras import cifras, no_casan


@pytest.mark.parametrize("frase,cuales", [
    ("Inglaterra entera, quince. El Real Madrid... ¡quince! Empate.", [15, 15]),
    ("Pelé decía que metió mil doscientos ochenta y tres goles.", [1283]),
    ("¡Quinientos, seiscientos, seiscientos setenta y dos!", [500, 600, 672]),
    ("Setenta, cien, ciento veinte.", [70, 100, 120]),
    ("Temporada dos mil once, dos mil doce. Messi, cincuenta goles.", [2011, 2012, 50]),
    ("Chelsea, dos. Aston Villa, una. ¡Trece!", [2, 13]),
    ("novecientos treinta y siete y treinta y nueve años", [937, 39]),
    ("Metió 1.283 goles, 937 y 2,5 de media", [1283, 937, 2, 5]),
    ("Un meteorito va directo al estadio", []),
])
def test_cifras(frase, cuales):
    assert cifras(frase) == cuales


def test_avisa_si_la_voz_dice_otra_cifra():
    assert no_casan("Inglaterra entera, quince. El Real Madrid... ¡quince!", "Inglaterra entera, 15. El Real Madrid, 11.")
    assert not no_casan("Cuatrocientos, cuatrocientos sesenta y tres", "400 463")
    assert not no_casan("dos mil once dos mil doce", "20112012")
