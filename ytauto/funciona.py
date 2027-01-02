"""Qué tipo de vídeo funciona mejor, con todos los públicos del canal (no solo los de uploads.json).

    python -m ytauto.funciona   -> tabla por tipo y lista de vídeos (desde DESDE, con 24 h o más)

El tipo se apunta a mano en data/tipos_video.json (id -> tipo). Los «un solo país» se clasifican solos.
Solo lee: no cambia nada en YouTube.
"""
from __future__ import annotations

import json
import re
import statistics as st
from datetime import date
from pathlib import Path

import requests

from .cli import load_env
from .publish import API, _h
from .scoring import hours_since

TIPOS = Path("data/tipos_video.json")
DESDE = "2026-12-02"
ANALYTICS = "https://youtubeanalytics.googleapis.com/v2/reports"
METRICAS = "views,averageViewPercentage,subscribersGained"


def tipo(vid: str, titulo: str, tipos: dict[str, str]) -> str:
    if vid in tipos:
        return tipos[vid]
    if re.search(r"SOLO PAÍS|SOLA SELECCIÓN", titulo):
        return "países con ARG/BRA/POR" if re.search("ARGENTINA|BRASIL|PORTUGAL", titulo) else "países, otros"
    return "SIN CLASIFICAR"


def _get(url: str, **p) -> dict:
    r = requests.get(url, headers=_h(), params=p, timeout=40)
    if not r.ok:
        raise RuntimeError(f"YouTube HTTP {r.status_code}: {r.text[:200]}")
    return r.json()


def publicos() -> list[dict]:
    canal = _get(f"{API}/channels", part="contentDetails", mine="true")["items"][0]
    lista = canal["contentDetails"]["relatedPlaylists"]["uploads"]
    # La lista de subidas a veces repite y se salta vídeos al paginar: se completa con uploads.json.
    from .stats import subidas
    ids, tok = set(subidas()), None
    while True:
        d = _get(f"{API}/playlistItems", part="contentDetails", playlistId=lista, maxResults=50,
                 **({"pageToken": tok} if tok else {}))
        ids |= {x["contentDetails"]["videoId"] for x in d["items"]}
        tok = d.get("nextPageToken")
        if not tok:
            break
    ids, out = sorted(ids), []
    for i in range(0, len(ids), 50):
        out += _get(f"{API}/videos", part="snippet,statistics,status", id=",".join(ids[i:i + 50]))["items"]
    return [v for v in out if v["status"]["privacyStatus"] == "public" and v["snippet"]["publishedAt"] >= DESDE]


def informe() -> str:
    tipos = json.loads(TIPOS.read_text(encoding="utf-8"))
    vs = publicos()
    an = {}
    for i in range(0, len(vs), 100):
        d = _get(ANALYTICS, ids="channel==MINE", startDate=DESDE, endDate=str(date.today()), metrics=METRICAS,
                 dimensions="video", filters="video==" + ",".join(v["id"] for v in vs[i:i + 100]),
                 maxResults=200, sort="-views")
        an.update({r[0]: r[1:] for r in d.get("rows", [])})
    grupos: dict[str, list] = {}
    recientes = []
    for v in vs:
        t, h = v["snippet"]["title"], hours_since(v["snippet"]["publishedAt"])
        fila = (int(v["statistics"].get("viewCount", 0)), round(h), t.replace("|", "/"), v["id"])
        k = tipo(v["id"], t, tipos)
        if h < 24:
            recientes.append((*fila, k))
        else:
            grupos.setdefault(k, []).append(fila)
    orden = sorted(grupos.items(), key=lambda g: -st.median(x[0] for x in g[1]))
    out = [f"# Qué funciona mejor · {date.today()}", "",
           f"Vídeos publicados desde {DESDE} con 24 h o más. Retención y suscriptores: YouTube Analytics (2-3 días de retraso).", "",
           "| Tipo | Vídeos | Mediana | Mín. | Máx. | Con 10.000+ | % medio visto | Subs/1.000 |", "|---|---|---|---|---|---|---|---|"]
    for k, fs in orden:
        w, a = [f[0] for f in fs], [an[f[3]] for f in fs if an.get(f[3]) and an[f[3]][0]]
        ret = f"{st.median(x[1] for x in a):.0f}" if a else "-"
        subs = f"{1000 * sum(x[2] for x in a) / sum(x[0] for x in a):.2f}" if a else "-"
        out.append(f"| {k} | {len(w)} | {st.median(w):.0f} | {min(w)} | {max(w)} | {sum(x >= 10000 for x in w)} | {ret} | {subs} |")
    out += ["", "| Vistas | Horas | Tipo | Vídeo |", "|---|---|---|---|"]
    out += [f"| {w} | {h} | {k} | [{t}](https://youtu.be/{i}) |"
            for w, h, t, i, k in sorted([(*f, k) for k, fs in orden for f in fs], reverse=True)]
    out += ["", "Con menos de 24 h (fuera de la tabla):", ""]
    out += [f"- {w} en {h} h · {k} · [{t}](https://youtu.be/{i})" for w, h, t, i, k in sorted(recientes, reverse=True)]
    return "\n".join(out)


if __name__ == "__main__":
    load_env()
    texto = informe()
    ruta = Path("reports") / f"funciona_{date.today()}.md"
    ruta.write_text(texto + "\n", encoding="utf-8")
    print(texto)
