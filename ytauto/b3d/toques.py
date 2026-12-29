"""La bota llega al balón: en cada chut, el cuerpo se corre lo justo para que el pie que golpea quede detrás del balón cuando sale.

Lo llama vida.animar (B3D_TOQUES=0 lo apaga). Para verlo sin renderizar:
    python -m ytauto.b3d.toques video_x escena segundos [escena segundos ...]
"""
from __future__ import annotations

import importlib
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

BALON = ("balon", "pelota", "bola")
BOTA = 0.11                                                         # del centro de la bota a la puntera
LEJOS = 0.8                                                         # más que esto no es un chut suyo


def _balones(n):
    """Balones que se mueven: [(objeto, posición por fotograma, radio por fotograma, ¿se ve?)]."""
    from .vida import _curva, _lee, mundo
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH" or "estela" in o.name or o.name.startswith("de_"):
            continue
        if not o.name.lower().startswith(BALON) and not any(s.material and s.material.name.startswith("balon_blanco") for s in o.material_slots):
            continue
        d = sorted(max(v[i] for v in o.bound_box) - min(v[i] for v in o.bound_box) for i in range(3))
        if d[0] < 0.8 * d[2]:
            continue
        cache = {"n": n}
        M = [mundo(o, cache, i) for i in range(n)]
        p = np.array([m.translation for m in M])
        if np.ptp(p, axis=0).max() < 0.3:
            continue
        rad = np.array([max(abs(v) for v in m.to_scale()) for m in M]) * d[2] / 2
        ve = rad > 0.04
        if _curva(o, "hide_render") is not None:
            ve &= _lee(o, "hide_render", n)[:, 0] < 0.5
        out.append((o, p, rad, ve))
    return out


def salidas(p, ve, fps, cortes):
    """Índices en los que un balón parado sale disparado (el último en que sigue quieto)."""
    v = np.linalg.norm(np.diff(p, axis=0), axis=1) * fps
    cs, out = {c - 1 for c in cortes}, []
    for i in range(1, len(v) - 2):
        quieto = v[i - 1] < 0.8 and v[max(0, i - 2)] < 0.8
        if quieto and v[i] >= 0.8 and max(v[i:i + 3]) > 4 and ve[i] and ve[i + 1] and not cs & {i, i + 1, i + 2} and p[i, 2] > -0.5:
            out.append(i)
    return out


def _botas(r, n, cache, q):
    from .vida import mundo
    for k in "LR":
        o = bpy.data.objects.get(f"{r.n}_bota{k}")
        if o is None or o.type != "MESH" or not 0 <= q < n:
            continue
        c = sum((Vector(x) for x in o.bound_box), Vector()) / 8
        yield k, np.array(mundo(o, cache, q) @ c)


def chuts(rigs, n, fps, cortes):
    """Cada salida con la bota que la golpea: [dict(i, balon, quien, pie, corre=(dx, dy), hueco)]."""
    out, caches = [], {r.n: {"n": n} for r in rigs}
    for o, p, rad, ve in _balones(n):
        for i in salidas(p, ve, fps, cortes):
            d = p[min(n - 1, i + 3)] - p[i]
            d2 = d[:2] / max(1e-6, float(np.linalg.norm(d[:2])))
            mejor = None
            for r in rigs:
                if np.linalg.norm(r.pos[i, :2] - p[i, :2]) > 1.8 * r.talla + LEJOS:
                    continue
                antes = dict(_botas(r, n, caches[r.n], i - 1))
                for k, b in _botas(r, n, caches[r.n], i):
                    if k not in antes or abs(b[2] - p[i, 2]) > 0.55 * r.talla:
                        continue
                    vb = (b - antes[k])[:2] * fps
                    meta = p[i, :2] - d2 * (rad[i] + BOTA * r.talla) if np.linalg.norm(d[:2]) > 0.25 else p[i, :2]
                    corre = meta - b[:2]
                    if np.linalg.norm(vb) < 1.2 or float(vb @ d2) < 0.2 * np.linalg.norm(vb):       # ese pie no está chutando
                        continue
                    if o.get("a_mano"):                             # golpeo colocado a mano (dos a la vez): no se corrige
                        corre = corre * 0
                    h = float(np.linalg.norm(corre))
                    if h < LEJOS * r.talla and (mejor is None or h < mejor["hueco"]):
                        lado = np.array(next(q for j, q in _botas(r, n, caches[r.n], i) if j != k)) - b      # hacia dónde queda el pie de apoyo
                        mejor = dict(i=i, balon=o.name, quien=r.n, pie=k, corre=corre, hueco=h, r=r, punto=p[i].copy(), rumbo=d2.copy(), radio=float(rad[i]),
                                     lado=-1.0 if lado[0] * -d2[1] + lado[1] * d2[0] > 0 else 1.0)
            if mejor:
                out.append(mejor)
            else:
                out.append(dict(i=i, balon=o.name, quien=None, pie=None, corre=None, hueco=None, r=None))
    return out


def _peso(r, i, a, b, fps):
    """1 alrededor del golpeo; sube y baja solo mientras el cuerpo ya se mueve, para que el pie de apoyo no patine."""
    w = np.zeros(len(r.pos))
    v = np.concatenate((np.linalg.norm(np.diff(r.pos[:, :2], axis=0), axis=1) * fps, [0.0]))
    w[max(a, i - 2):min(b, i + 4)] = 1
    for paso, desde, tope, dur in ((-1, i - 2, a - 1, 0.45), (1, i + 4, b, 0.6)):
        x, j = 1.0, desde
        while j != tope and 0 <= j < len(w):
            if v[j] > 0.45:
                x = max(0.0, x - 1 / (dur * fps))
            w[j] = max(w[j], x * x * (3 - 2 * x))
            j += paso
    return w


def corrige(rigs, n, fps, cortes, minimo=0.06):
    """Corre el cuerpo de quien chuta. Devuelve los chuts, con lo que ha movido cada uno."""
    from .vida import _escribe, _lee, _tramos
    if os.environ.get("B3D_TOQUES", "1") == "0":
        return []
    cs, suma = chuts(rigs, n, fps, cortes), {}
    for c in cs:
        r = c["r"]
        if r is None or c["hueco"] < minimo or r.root.parent is not None:
            continue
        a, b = next((a, b) for a, b in _tramos(list(cortes), n) if a <= c["i"] < b)
        suma.setdefault(r, np.zeros((n, 2)))
        suma[r] += _peso(r, c["i"], a, b, fps)[:, None] * c["corre"][None, :]
    for r, s in suma.items():
        dl = _lee(r.root, "delta_location", n)
        dl[:, :2] += np.clip(s, -LEJOS, LEJOS)
        _escribe(r.root, "delta_location", dl, cortes)
        r.pos[:, :2] += s
    if cs:
        print("toques:", [(c["balon"], c["i"] + 1, c["quien"], c["pie"], c["hueco"] and round(c["hueco"], 2)) for c in cs][:10], flush=True)
    return cs


def _otra_parte(rigs, n, p, rad, i):
    """Lo más cercano que no sea una bota: (quién, 'cabeza' o 'mano', hueco entre superficies)."""
    from .vida import MANO_LOCAL, mundo
    m = []
    for r in rigs:
        m.append((float(np.linalg.norm(r.cabeza[i] - p[i])) - rad[i] - 0.40 * r.talla, r.n, "cabeza"))
        for k, o in r.cod.items():
            h = np.array(mundo(o, r.cache, i) @ MANO_LOCAL[k])
            m.append((float(np.linalg.norm(h - p[i])) - rad[i] - 0.08 * r.talla, r.n, "mano"))
    return min(m) if m else (9.0, None, None)


def _a_la_vista(sc, p, rad, i, n, quienes, cuantos=10):
    """En cuántos fotogramas de los siguientes al golpeo se ve el balón: dentro del cuadro y sin nadie delante."""
    from bpy_extras.object_utils import world_to_camera_view
    ven = 0
    for q in range(i + 1, min(n, i + 1 + cuantos)):
        sc.frame_set(q + 1)
        c, b = sc.camera, Vector(p[q])
        u = world_to_camera_view(sc, c, b)
        if not (0.02 < u.x < 0.98 and 0.02 < u.y < 0.98 and u.z > 0):
            continue
        o, tapado = c.matrix_world.translation + Vector(), False
        for _ in range(12):                                         # solo tapan los personajes: la estela y las chispas, no
            d = b - o
            if d.length < 1.2 * rad[q]:
                break
            choca, donde, _, _, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d.normalized(), distance=d.length - 1.15 * rad[q])
            if not choca:
                break
            if ob.name.startswith(quienes):
                tapado = True
                break
            o = donde + d.normalized() * 0.02
        ven += not tapado
    return ven


def antes_y_luego(vivo, n, fps, cortes, sc=None) -> list:
    """[(balón, segundo, quién, pie, hueco de antes, hueco que queda, de 10 fotogramas, en cuántos se ve el balón)]; si no es un pie, lo más cercano y a cuánto."""
    fin = {(c["balon"], c["i"]): c["hueco"] for c in chuts(list(vivo["rigs"].values()), n, fps, cortes)}
    r = lambda x: None if x is None else round(float(x), 2)         # noqa: E731
    rigs, donde, out = list(vivo["rigs"].values()), {o.name: (p, rad) for o, p, rad, _ in _balones(n)}, []
    for c in vivo.get("toques") or []:
        ven = _a_la_vista(sc, *donde[c["balon"]], c["i"], n, tuple(q.n + "_" for q in rigs)) if sc else None
        if c["quien"] is None:
            h, q, parte = _otra_parte(rigs, n, *donde[c["balon"]], c["i"])
            out.append((c["balon"], round(c["i"] / fps, 2), q, parte, r(h), r(h), ven))
        else:
            out.append((c["balon"], round(c["i"] / fps, 2), c["quien"], c["pie"], r(c["hueco"]), r(fin.get((c["balon"], c["i"]))), ven))
    return out


def main() -> None:
    os.environ.update(B3D_FONDOS="0", B3D_FX="0")
    from . import gags
    m = importlib.import_module("ytauto.b3d." + sys.argv[1])

    def mide(sc, fps, n, vivo, base, r):
        from .vida import cortes_de
        return antes_y_luego(vivo, n, fps, cortes_de(sc), sc)
    for esc, dur in zip(sys.argv[2::2], sys.argv[3::2]):
        print("TOQUES", sys.argv[1], esc, gags.montar(m, esc, float(dur), mide), flush=True)


if __name__ == "__main__":
    main()
