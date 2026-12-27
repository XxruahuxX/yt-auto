"""Cuentas del vídeo largo: las cifras que dice la voz salen de la tabla de goles del guion."""
from pathlib import Path

import yaml

SPEC = yaml.safe_load((Path(__file__).parent.parent / "guiones/L01_messi_cristiano_carrera.yaml").read_text(encoding="utf-8"))
P = SPEC["partidos"]
C, M = SPEC["goles"]["cr7"], SPEC["goles"]["messi"]


def hasta(g, ano):
    return sum(v for a, v in g.items() if a <= ano)


def dif(ano):
    return hasta(C, ano) - hasta(M, ano)


def test_totales_y_diferencias():
    assert (hasta(C, 2026), hasta(M, 2026)) == (992, 937)
    assert {a: dif(a) for a in (2005, 2008, 2010, 2012, 2015, 2019, 2021, 2024, 2026)} == {
        2005: 31, 2008: 60, 2010: 37, 2012: 10, 2015: 42, 2019: 24, 2021: 45, 2024: 66, 2026: 55}
    assert all(dif(a) > 0 for a in C) and min(dif(a) for a in range(2012, 2027)) == 10
    assert max(dif(a) for a in C) == 66


def test_anos_ganados_y_2010_2018():
    assert sum(C[a] > M[a] for a in range(2005, 2027)) == 12
    assert sum(C[a] < M[a] for a in range(2005, 2027)) == 10
    assert [sum(g[a] for a in range(2010, 2019)) for g in (M, C)] == [529, 515]


def test_misma_edad():
    e = {k: (hasta(C, 1985 + k), hasta(M, 1987 + k)) for k in range(18, 40)}
    assert e[19] == (19, 15) and e[25] == (206, 319) and e[36][1] - e[36][0] == 18 and e[39] == (916, 937)
    assert all(m > c for k, (c, m) in e.items() if k >= 20)


def test_por_partido():
    assert P["cr7"] - P["messi"] == 165 and round(100 * 937 / P["messi"]) == 79 and round(100 * 992 / P["cr7"]) == 73
