"""Qué suena en un duelo de cifras (guiones 231 a 251) y cuándo, además de los pop, whoosh y boom que ya pone el guion.

    python -m ytauto.b3d.sonidos_duelo ESCENA:DUR guiones/239_x.yaml video_up239 > escena.json
    python3 -m ytauto.b3d.sonidos_duelo todo guiones/239_x.yaml video_up239 gancho:4.682 dos:3.333 … > guiones/sonidos/239.json

Monta cada escena sin renderizar (6 s) y saca los cortes, las caídas, las cosas que se mueven y lo propio de cada prueba: tablas,
tarjetas, motores. Lo que se pone a mano va en guiones/sonidos/extra.yaml, y ytauto/sonoriza.py lo mezcla con el vídeo montado."""
from __future__ import annotations

import contextlib
import importlib
import io
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

FPS = 30
MUNDOS = ("balanza", "cuerda", "tubos", "inundacion", "cohetes", "nieve", "puente")
PRO = {"puente": 0.95}                                                  # volumen de lo que cae o choca, según la prueba


def _espia(m) -> dict:
    """Envuelve la prueba de la escena para saber cuál es, con qué datos y qué se echa en los platos."""
    visto = {"mundo": "", "cargas": [], "zs": []}

    def envuelve(nombre, f):
        def g(*a, **k):
            w = f(*a, **k)
            visto["mundo"], visto["zs"] = nombre, getattr(w, "zs", [])
            carga = getattr(w, "carga", None)
            if carga:
                def apunta(n, cuantas, t0, t1, *aa, **kk):
                    visto["cargas"].append((cuantas, t0, t1))
                    return carga(n, cuantas, t0, t1, *aa, **kk)
                w.carga = apunta
            return w
        return g
    for nombre in MUNDOS:
        if hasattr(m, nombre):
            setattr(m, nombre, envuelve(nombre, getattr(m, nombre)))
    return visto


def _marcas(guion: str, esc: str) -> list:
    """[(segundo, nombre)] de los sonidos que ya lleva el guion en esa escena."""
    import yaml
    for s in yaml.safe_load(open(guion, encoding="utf-8"))["scenes"]:
        if s["anim"] == "x_3d_" + esc:
            return [(float(b), a) for a, _, b in (x.partition("@") for x in s.get("sfx", [])) if b]
    return []


def _seguido(nombre: str, nivel, dur: float, vol: float) -> list:
    """Un sonido continuo a trozos de un segundo cada medio, con el volumen de cada momento: nivel(t) entre 0 y 1."""
    out = []
    for k in range(int(dur / 0.5) + 1):
        v = max(0.0, min(1.0, nivel(min(dur, k * 0.5))))
        if v > 0.08:
            out.append((round(k * 0.5 - 0.5, 3), nombre, round(vol * v, 2)))
    return out


def escena(esc: str, dur: float, guion: str, modulo: str) -> list:
    for k in ("B3D_DIRECCION", "B3D_FONDOS", "B3D_FX", "B3D_TOQUES"):
        os.environ[k] = "0"
    os.environ.update(B3D_SIN_HIERBA="1", B3D_SIN_PUBLICO="1")
    import bpy

    from . import direccion, pulido, sonidos, vida
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = importlib.import_module("ytauto.b3d." + modulo)
    visto, cogido, animar = _espia(m), {}, vida.animar

    def con_copia(sc, fps, n):
        cogido.update(vivo=animar(sc, fps, n), n=n)
        return cogido["vivo"]
    vida.animar = con_copia
    sc = bpy.context.scene
    with contextlib.redirect_stdout(io.StringIO()):
        m.ESCENAS[esc](sc, dur)
        pulido.finalizar(sc, FPS, int(round(1 + dur * FPS)), 216, 384, 1, encuadre_auto=False)
    n = cogido["n"]
    C, M, L = direccion._lee_camaras(sc, FPS, n)
    planos = [dict(a=f - 1, tipo="", quien="") for f in [1] + vida.cortes_de(sc)]
    auto = sonidos.lista(m, esc, sc, FPS, n, cogido["vivo"], dict(C=C, M=M, L=L, planos=planos))
    marcas = _marcas(guion, esc)
    cerca = lambda t, nombres, d: any(a in nombres and abs(b - t) < d for b, a in marcas)      # noqa: E731
    out, ult = [], -9.0
    for t, nombre, vol, *_ in auto:
        if (nombre == "corte" and cerca(t, ("whoosh", "boom"), 0.2)) or (nombre == "burbuja" and cerca(t, ("pop",), 0.15)):
            continue                                                    # ese cambio ya suena
        if nombre == "toc":
            if t - ult < 0.085:
                continue
            ult = t
            vol *= PRO.get(visto["mundo"], 0.7)
        out.append((t, nombre, round(vol * (0.75 if nombre in ("corte", "susto") else 1.0), 2)))
    for cuantas, t0, t1 in visto["cargas"]:                             # tarjetas que caen en un plato: tocan 9 fotogramas después
        if t1 > 0:
            paso = max(0.06, (t1 - t0) / max(1, cuantas - 1))
            k = 0
            while t0 + k * paso <= t1 + 0.01:
                out.append((round(t0 + k * paso + 0.27, 3), "carta", round(0.75 + 0.12 * (k % 3), 2)))
                k += 1
    if visto["mundo"] == "cohetes":
        def motor(t):
            v = max(((z(t + 0.05) - z(t - 0.05)) / 0.1 for z in visto["zs"]), default=0)
            return 0.25 * (max(z(t) for z in visto["zs"]) > 0.4) + (max(0.0, v) / 14) ** 0.6
        out += _seguido("cohete", motor, dur, 1.05)
    return sorted(out)


def main() -> None:
    a = sys.argv[1:]
    if a[0] != "todo":
        esc, _, dur = a[0].partition(":")
        json.dump(escena(esc, float(dur), a[1], a[2]), sys.stdout)
        return
    blender = os.environ.get("BLENDER_PY", sys.executable)

    def una(x):
        r = subprocess.run([blender, "-m", "ytauto.b3d.sonidos_duelo", x, a[1], a[2]], capture_output=True, text=True, check=True)
        return dict(escena=x.partition(":")[0], dur=float(x.partition(":")[2]), sonidos=json.loads(re.findall(r"^.*(\[\[.*\]\]|\[\])\s*$", r.stdout, re.M)[-1]))
    with ThreadPoolExecutor(4) as ex:
        print(json.dumps(list(ex.map(una, a[3:])), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
