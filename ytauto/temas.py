"""Qué vídeo conviene hacer antes, según lo que ya ha funcionado en el canal.

    python -m ytauto.temas      -> ordena los guiones sin subir por la mediana de vistas de su grupo

Grupos por las figuras que nombra la voz: Messi o Cristiano, otra figura mundial o ninguna. Es una comparación
de medianas entre vídeos publicados, no una predicción: con pocos vídeos en un grupo, tómala con cuidado.
"""
from __future__ import annotations

import re
import statistics
from pathlib import Path

import yaml

DESDE = "2026-12-04"            # primer día del estilo actual («vinilo»); lo anterior no es comparable
EDAD_MIN_H = 48                 # con menos horas publicadas, las vistas aún no dicen nada
GRUPOS = ("Messi o Cristiano", "otra figura", "sin figura")
_TOP = re.compile(r"\b(Messi|Cristiano)\b", re.I)
_OTRAS = re.compile(r"\b(Neymar|Mbapp[eé]|Lamine|Yamal|Vin[ií]cius|Ronaldinho|Maradona|Pel[eé]|Haaland|Modric|"
                    r"Su[aá]rez|Valverde|James|Falcao|Zidane|Iniesta|Salah|Lewandowski|Bellingham|Kane|Ronaldo|"
                    r"Beckham|Bale|Son)\b")


def voz(spec: dict) -> str:
    return " ".join(str(s.get("say") or s.get("text") or "") for s in spec.get("scenes", []))


def grupo(spec: dict) -> str:
    t = voz(spec)
    return GRUPOS[0] if _TOP.search(t) else GRUPOS[1] if _OTRAS.search(t) else GRUPOS[2]


def medianas(filas: list[dict]) -> dict[str, dict]:
    """filas: las de stats.fetch() (con `grupo`). Solo vídeos públicos, del estilo actual y con 48 h o más."""
    out = {}
    for g in GRUPOS:
        v = [r["views"] for r in filas if r.get("grupo") == g and r["privacy"] == "public"
             and r["published"] >= DESDE and r["age_h"] >= EDAD_MIN_H]
        if v:
            out[g] = dict(n=len(v), mediana=statistics.median(v), minimo=min(v), maximo=max(v))
    return out


def ordenar(guiones: list[tuple[str, dict]], med: dict[str, dict]) -> list[tuple[str, str, float]]:
    filas = [(nombre, grupo(spec)) for nombre, spec in guiones]
    return sorted(((n, g, med.get(g, {}).get("mediana", 0)) for n, g in filas), key=lambda x: (-x[2], x[0]))


def pendientes(subidos: set[str], desde: int = 100) -> list[tuple[str, dict]]:
    out = []
    for p in sorted(Path("guiones").glob("[0-9]*.yaml")):
        if p.as_posix() not in subidos and int(p.name.split("_")[0]) >= desde:
            out.append((p.name, yaml.safe_load(p.read_text(encoding="utf-8"))))
    return out


if __name__ == "__main__":
    from .cli import load_env
    from .stats import fetch, subidas
    load_env()
    med = medianas(fetch(guardar=False))
    for g, m in med.items():
        print(f"{g}: {m['n']} vídeos, mediana {m['mediana']:.0f} ({m['minimo']}-{m['maximo']})")
    print()
    for nombre, g, m in ordenar(pendientes(set(subidas().values())), med):
        print(f"{m:8.0f}  {g:18} {nombre}")
