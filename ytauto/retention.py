"""Retención de audiencia de los vídeos propios (YouTube Analytics API).

Para cada vídeo público descarga la curva de retención (100 puntos a lo largo del vídeo):
- audienceWatchRatio: fracción de espectadores que sigue viendo en ese punto (en Shorts
  puede pasar de 1 por los bucles).
- relativeRetentionPerformance: comparación con los vídeos de YouTube de duración parecida
  (0,5 = mediana; por encima, retiene mejor que la media).

YouTube Analytics tarda 1-3 días en tener datos: los vídeos sin datos se omiten.
Las curvas se guardan en data/retention.json.

    python -m ytauto.retention   -> imprime la sección de retención
"""
from __future__ import annotations

import json
import statistics
from collections import defaultdict
from datetime import date
from pathlib import Path

import requests

from .publish import _h

ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"
CACHE = Path("data/retention.json")
START = "2026-01-01"
HOOK_S = 3.0  # segundos que cuentan como gancho


def _query(params: dict) -> dict:
    resp = requests.get(ANALYTICS, headers=_h(), timeout=30, params={
        "ids": "channel==MINE", "startDate": START, "endDate": date.today().isoformat(), **params})
    if not resp.ok:
        raise RuntimeError(f"YouTube Analytics {resp.status_code}: {resp.text[:300]}")
    return resp.json()


def fetch_curve(video_id: str) -> list[tuple[float, float, float]]:
    """[(fracción del vídeo, audienceWatchRatio, relativeRetentionPerformance), ...]"""
    data = _query({"dimensions": "elapsedVideoTimeRatio",
                   "metrics": "audienceWatchRatio,relativeRetentionPerformance",
                   "filters": f"video=={video_id}", "sort": "elapsedVideoTimeRatio"})
    return [(float(r[0]), float(r[1]), float(r[2])) for r in data.get("rows") or []]


def fetch_totals(video_ids: list[str]) -> dict[str, dict]:
    """Duración media vista (s) y porcentaje medio visto por vídeo."""
    out = {}
    for i in range(0, len(video_ids), 200):
        chunk = video_ids[i:i + 200]
        data = _query({"dimensions": "video", "metrics": "averageViewDuration,averageViewPercentage",
                       "filters": "video==" + ",".join(chunk), "maxResults": len(chunk),
                       "sort": "-averageViewPercentage"})
        for vid, dur, pct in data.get("rows") or []:
            out[vid] = {"avg_view_s": float(dur), "avg_view_pct": float(pct)}
    return out


def ratio_at(curve: list[tuple[float, float, float]], x: float) -> float:
    """audienceWatchRatio interpolado en la fracción x del vídeo."""
    if not curve:
        return 0.0
    if x <= curve[0][0]:
        return curve[0][1]
    for (x0, y0, _), (x1, y1, _) in zip(curve, curve[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 > x0 else y0
    return curve[-1][1]


def biggest_drop(curve: list[tuple[float, float, float]], skip: float = 0.05,
                 tail: float = 0.9) -> tuple[float, float]:
    """(fracción del vídeo, caída) del mayor descenso entre puntos seguidos.

    Se ignoran el primer 5 % (los que deslizan al instante) y el último 10 % (la salida
    natural al acabar, que ya se ve en la columna «Final»).
    """
    best = (0.0, 0.0)
    for (_, y0, _), (x1, y1, _) in zip(curve, curve[1:]):
        if skip < x1 < tail and y0 - y1 > best[1]:
            best = (x1, y0 - y1)
    return best


def analyze(curve: list[tuple[float, float, float]], duration_s: float) -> dict:
    hook_x = min(HOOK_S / duration_s, 1.0) if duration_s else 0.1
    drop_x, drop = biggest_drop(curve)
    return {
        "hook": round(ratio_at(curve, hook_x), 3),
        "mid": round(ratio_at(curve, 0.5), 3),
        "end": round(curve[-1][1], 3) if curve else 0.0,
        "drop_s": round(drop_x * duration_s, 1),
        "drop": round(drop, 3),
        "vs_yt": round(statistics.mean(p[2] for p in curve), 2) if curve else 0.0,
    }


def collect(rows: list[dict]) -> dict[str, dict]:
    """Añade la retención a cada fila pública (necesita r['duration_s']). Devuelve {id: datos}."""
    pub = [r for r in rows if r["privacy"] == "public"]
    totals = fetch_totals([r["id"] for r in pub])
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    out = {}
    for r in pub:
        curve = fetch_curve(r["id"])
        if not curve:
            continue
        info = {**totals.get(r["id"], {}), **analyze(curve, r.get("duration_s", 0))}
        out[r["id"]] = info
        cache[r["id"]] = {"curve": curve, **info}
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))
    return out


def _pct(x: float) -> str:
    return f"{x * 100:.0f} %"


def section(rows: list[dict], ret: dict[str, dict]) -> str:
    rs = [r for r in rows if r["id"] in ret]
    if not rs:
        return "## Retención\n\nSin datos de YouTube Analytics todavía (tardan 1-3 días)."
    out = ["## Retención", "",
           "Gancho = espectadores que siguen a los 3 s. Final = siguen al acabar (>100 % = bucles). "
           "Vs YouTube: 0,50 es la mediana de vídeos de duración parecida.", "",
           "| Formato | Vídeos | % medio visto | Gancho | Final | Vs YouTube |", "|---|---|---|---|---|---|"]
    by_fmt = defaultdict(list)
    for r in rs:
        by_fmt[r["format"]].append(ret[r["id"]])
    med = lambda xs, k: statistics.median(x.get(k, 0.0) for x in xs)  # noqa: E731
    for fmt, xs in sorted(by_fmt.items(), key=lambda kv: -med(kv[1], "vs_yt")):
        out.append(f"| {fmt} | {len(xs)} | {med(xs, 'avg_view_pct'):.0f} % | {_pct(med(xs, 'hook'))} | "
                   f"{_pct(med(xs, 'end'))} | {med(xs, 'vs_yt'):.2f} |")
    out += ["", "| Vídeo | Formato | Duración | % medio visto | Gancho | Final | Mayor caída | Vs YouTube |",
            "|---|---|---|---|---|---|---|---|"]
    for r in sorted(rs, key=lambda r: -ret[r["id"]]["vs_yt"]):
        d = ret[r["id"]]
        out.append(f"| [{r['title'][:45]}](https://youtu.be/{r['id']}) | {r['format']} | "
                   f"{r.get('duration_s', 0):.0f} s | {d.get('avg_view_pct', 0):.0f} % | {_pct(d['hook'])} | "
                   f"{_pct(d['end'])} | -{d['drop'] * 100:.0f} pts en el s {d['drop_s']:.0f} | {d['vs_yt']:.2f} |")
    return "\n".join(out)


if __name__ == "__main__":
    from .cli import load_env
    from .stats import fetch
    load_env()
    rows = fetch()
    print(section(rows, collect(rows)))
