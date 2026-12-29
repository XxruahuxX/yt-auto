"""Qué suena en cada escena y cuándo: cortes de cámara, saltos, caídas, choques, sustos y cosas que chocan o caen.

    python -m ytauto.b3d.sonidos video_siu --pedido render/186 > guiones/sonidos/186.json
    python -m ytauto.b3d.sonidos video_siu gancho:3.81                    una escena a mano

Monta cada escena sin renderizar y saca los instantes del movimiento definitivo (30 por segundo). Lo que se pone a mano (un
silbato, una alarma) va en guiones/sonidos/extra.yaml. ytauto/sonoriza.py los mezcla en el vídeo ya montado."""
import importlib
import json
import os
import sys

from .gags import FUERA, escenas_de, montar

METAL = ("ling", "copa", "trofeo", "oro", "tapa", "tp", "mon", "lata", "larguero", "pesa", "mancuerna", "cuchillo", "tenedor", "campana", "cadena")
BALON = ("balon", "pelota", "bola", "bal", "llu")                      # así empieza el nombre de la cosa


def _cosas(sc, fps, n, rigs, r) -> list:
    """Cambios bruscos de velocidad de las cosas sueltas que se ven: [(s, nombre, m/s, talla, ¿sale disparada?)]."""
    import bpy
    import numpy as np

    from . import direccion as d
    raices = {}
    for o in d._atrezo(sc):
        if o.hide_render or FUERA.match(o.name) or any(o.name.startswith(q + "_") for q in rigs):
            continue
        q = o
        while q.parent is not None and q.parent.type == "EMPTY":
            q = q.parent
        if q.parent is None and not any(q.name.startswith(k) for k in rigs):
            raices.setdefault(q, []).append(o)
    movidas = []
    for q, os_ in raices.items():
        a = q.animation_data and q.animation_data.action
        if a:
            movidas.append((q, max(max(o.dimensions) for o in os_)))
    if not movidas or len(movidas) > 400:
        return []
    pos = np.zeros((len(movidas), n, 4))
    for i in range(n):
        sc.frame_set(i + 1)
        for j, (q, _) in enumerate(movidas):
            m = q.matrix_world
            pos[j, i] = (*m.translation, max(abs(v) for v in m.to_scale()))
    out = []
    for j, (q, talla) in enumerate(movidas):
        v = np.diff(pos[j, :, :3], axis=0) * fps
        esc = pos[j, :, 3]
        ult = -99
        for i in range(2, n - 2):
            if esc[i] < 0.02 or esc[i - 1] < 0.02 or esc[i + 1] < 0.02 or i - ult < 4:
                continue
            antes, luego = v[i - 1], v[i]
            dv = float(np.linalg.norm(luego - antes))
            va, vl = float(np.linalg.norm(antes)), float(np.linalg.norm(luego))
            cae = antes[2] < -1.4 and luego[2] > 0.35 * antes[2]
            chuta = vl > 5 and dv > 4.5 and va < 0.6 * vl
            frena = va > 4 and vl < 0.4 * va
            if not (dv > 1.6 and (cae or chuta or frena)):
                continue
            p = d._proy(r["C"][i], r["M"][i], r["L"][i], pos[j, i, :3])
            if p is None or not (-0.12 < p[0] < 1.12 and -0.12 < p[1] < 1.12):
                continue
            ult = i
            out.append((round(i / fps, 3), q.name, round(max(dv, va), 1), round(float(talla), 2), bool(chuta)))
    return sorted(out)


def _salen(sc, fps, n, rigs, r) -> list:
    """Segundos en que algo crece de cero a su tamaño dentro del cuadro."""
    from . import direccion as d
    from .core import all_fcurves
    out = []
    for o in d._atrezo(sc):
        q = o
        while q is not None and not (q.animation_data and q.animation_data.action and any(c.data_path == "scale" for c in all_fcurves(q))):
            q = q.parent
        if q is None or o.hide_render or FUERA.match(o.name) or any(q.name.startswith(k + "_") or q.name == k for k in rigs):
            continue
        cs = [c for c in all_fcurves(q) if c.data_path == "scale"]
        v = [max(abs(c.evaluate(f)) for c in cs) for f in range(1, n + 1)]
        tope = max(v)
        if tope < 0.02 or max(o.dimensions) < 0.05:
            continue
        for i in range(2, n - 2):
            if v[i - 1] < 0.06 * tope <= v[i] and v[min(n - 1, i + 6)] > 0.5 * tope:
                sc.frame_set(min(n, i + 5))
                p = d._proy(r["C"][i], r["M"][i], r["L"][i], q.matrix_world.translation)
                if p is not None and 0 < p[0] < 1 and 0 < p[1] < 1:
                    out.append(round(i / fps, 3))
    return sorted(set(out))


def lista(m, esc, sc, fps, n, vivo, r) -> list:
    """[(segundo, sonido, volumen)] de la escena."""
    out = [(round(p["a"] / fps, 3), "corte", 0.8) for p in r["planos"][1:]]
    ult = -9.0
    for t in sorted(_salen(sc, fps, n, list(vivo["rigs"]), r) + [float(x[2]) for x in (getattr(m, "ROTULOS", None) or {}).get(esc, [])]):
        if t - ult > 0.11 and t > 0.1:                                # cosas y rótulos que salen de la nada
            out.append((round(t, 3), "burbuja", 0.5))
            ult = t
    from .direccion import _proy
    visto = []
    for g in vivo["golpes"]:
        i = min(n - 1, g["f"] - 1)
        cab = vivo["rigs"][g["quien"]].cabeza[i]
        q = _proy(r["C"][i], r["M"][i], r["L"][i], cab)
        if q is None or not (-0.15 < q[0] < 1.15 and -0.15 < q[1] < 1.15) or any(abs(i - k) < 4 and t == g["tipo"] for k, t in visto):
            continue
        visto.append((i, g["tipo"]))
        vol = min(1.0, 0.35 + 0.12 * g["fuerza"])
        out.append((round(i / fps, 3), {"cae": "caida", "choca": "choque", "salta": "salto"}[g["tipo"]], round(vol, 2)))
    for f, _ in sorted((f, nm) for nm in vivo["rigs"] for f in vivo["infos"][nm].get("sustos", []))[:3]:
        out.append((round((f - 1) / fps, 3), "susto", 0.6))
    ultimo = {}
    for t, nm, v, talla, chuta in _cosas(sc, fps, n, list(vivo["rigs"]), r):
        s = "metal" if nm.lower().startswith(METAL) else ("chut" if chuta else "bote") if nm.lower().startswith(BALON) else "toc"
        if t - ultimo.get(s, -9) < (0.05 if s == "metal" else 0.12):
            continue
        ultimo[s] = t
        out.append((t, s, round(min(1.0, 0.3 + 0.05 * v) * (0.6 if talla < 0.15 else 1.0), 2), nm))
    limpio = []
    for x in sorted(out, key=lambda x: (x[0], x[1])):                 # dos sustos o dos caídas a la vez suenan una sola vez
        if not any(y[1] == x[1] and x[0] - y[0] < 0.1 for y in limpio if x[1] != "metal"):
            limpio.append(x)
    return limpio


def main() -> None:
    os.environ.update(B3D_FONDOS="0", B3D_FX="0")
    m = importlib.import_module("ytauto.b3d." + sys.argv[1])
    todo = []
    for esc, dur in escenas_de(sys.argv[2:]):
        s = montar(m, esc, dur, lambda sc, fps, n, vivo, base, r, esc=esc: lista(m, esc, sc, fps, n, vivo, r))
        todo.append(dict(escena=esc, dur=dur, sonidos=s))
        print(esc, s, file=sys.stderr, flush=True)
    print(json.dumps(todo, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
