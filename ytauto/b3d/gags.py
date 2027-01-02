"""¿Se ve lo que pasa? Cosas que se mueven o aparecen en una escena y que los cortes automáticos dejan fuera de cuadro.

    python -m ytauto.b3d.gags video_hamburguesa hoy:2.19 cena:3.25       escenas y duraciones a mano
    python -m ytauto.b3d.gags video_hamburguesa --pedido render/185      las del pedido de esa rama

Monta cada escena sin renderizar, con la cámara de la escena y con la de direccion.py, y compara. Escribe los planos y, por
cosa: (segundos de acción que solo enseña la cámara de la escena, segundos que se ven de verdad, primer segundo). Lo que
salga se arregla en el módulo del vídeo con TOMAS = {"escena": [(desde, hasta, tipo, quien)]}."""
import contextlib
import importlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile

CADA = 3
FUERA = re.compile(r"^(fx|pav|bur\d|chispa|confeti|papel|destello|brillo|de_|hierba|cesped|grada|linea|raya)")


def medir(sc, fps, n, rigs, base, real) -> dict:
    """{cosa: (s perdidos, s vistos, primer s)}. base y real son (C, M, L) por fotograma."""
    import bpy
    import numpy as np
    from . import direccion as d

    piezas = {}
    for o in d._atrezo(sc):
        if o.hide_render or FUERA.match(o.name) or any(o.name.startswith(q + "_") for q in rigs):
            continue
        r = o
        while r.parent is not None and r.parent.type == "EMPTY" and not any(r.parent.name.startswith(q) for q in rigs):
            r = r.parent
        piezas.setdefault(re.sub(r"[-_.\d]+$", "", r.name) or r.name, []).append(o)
    if not piezas:
        return {}
    idx = list(range(0, n, CADA))
    pos = {o: np.zeros((len(idx), 4)) for os_ in piezas.values() for o in os_}
    for j, i in enumerate(idx):
        sc.frame_set(i + 1)
        dg = bpy.context.evaluated_depsgraph_get()
        for o, p in pos.items():
            m = o.evaluated_get(dg).matrix_world
            c = m @ (sum((d.Vector(q) for q in o.bound_box), d.Vector()) / 8)
            p[j] = (*c, max(abs(v) for v in m.to_scale()) * max((d.Vector(q) - d.Vector(o.bound_box[6])).length for q in o.bound_box) / 2)
    ver = {}
    for nm, (C, M, L) in (("base", base), ("real", real)):
        ejes = [d._ejes(C[i], M[i]) for i in idx]
        for o, p in pos.items():
            v = np.zeros(len(idx), bool)
            for j, i in enumerate(idx):
                q = d._proy(C[i], M[i], L[i], p[j][:3], ejes[j]) if p[j][3] > 0.012 else None
                v[j] = q is not None and 0.0 < q[0] < 1.0 and 0.0 < q[1] < 1.0 and q[2] * p[j][3] > 0.006
            ver[(nm, o)] = v
    out = {}
    for g, os_ in piezas.items():
        perdido, visto = np.zeros(len(idx), bool), np.zeros(len(idx), bool)
        for o in os_:
            p = pos[o]
            mueve = np.zeros(len(idx), bool)
            paso = np.linalg.norm(np.diff(p[:, :3], axis=0), axis=1)
            sale = (p[1:, 3] > 0.02) & (p[:-1, 3] < 0.012)
            for j in np.nonzero((paso > 0.05) & (p[1:, 3] > 0.012) | sale)[0]:
                mueve[j + 1:j + 5] = True                          # lo que tarda en leerse
            perdido |= mueve & ver[("base", o)]
            visto |= mueve & ver[("real", o)]
        if perdido.sum() >= 3 and visto.sum() < max(4, 0.45 * perdido.sum()):
            k = CADA / fps
            out[g] = (round(float(perdido.sum()) * k, 2), round(float(visto.sum()) * k, 2), round(idx[int(np.argmax(perdido))] / fps, 2))
    return out


def escenas_de(args) -> list:
    """[(escena, segundos)]: a mano («hoy:2.19») o del pedido de una rama («--pedido render/185»)."""
    if "--pedido" in args:
        t = subprocess.run(["git", "show", f"origin/{args[args.index('--pedido') + 1]}:nube/pedido.json"], check=True, capture_output=True, text=True).stdout
        return [(e["anim"].removeprefix("x_3d_"), e["dur"]) for e in json.loads(t)["escenas"]]
    return [(e, float(d)) for e, d in (x.split(":") for x in args if ":" in x)]


def montar(m, esc, dur, mide):
    """Monta la escena entera sin renderizar y devuelve lo que diga mide(sc, fps, n, vivo, plano de la escena, plan)."""
    import bpy

    from . import direccion, pulido
    res = {}
    aplicar = direccion.aplicar

    def con_medida(sc, fps, n, vivo):
        base = direccion._lee_camaras(sc, fps, n)
        r = aplicar(sc, fps, n, vivo)
        res["r"] = mide(sc, fps, n, vivo, base, r)
        return r
    suyo = direccion._de_la_escena
    direccion.aplicar = con_medida
    direccion._de_la_escena = lambda que: ((getattr(m, que, None) or {}).get(esc), esc)
    try:
        with tempfile.TemporaryDirectory() as d:
            m._set_out(d)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc = bpy.context.scene
            with contextlib.redirect_stdout(io.StringIO()):
                m.ESCENAS[esc](sc, dur)
                pulido.finalizar(sc, m.FPS, m.F(dur), 216, 384, 1, encuadre_auto=False)
    finally:
        direccion.aplicar, direccion._de_la_escena = aplicar, suyo
    return res.get("r")


def main() -> None:
    os.environ.update(B3D_FONDOS="0", B3D_FX="0")
    m = importlib.import_module("ytauto.b3d." + sys.argv[1])
    for esc, dur in escenas_de(sys.argv[2:]):
        planos, fuera = montar(m, esc, dur, lambda sc, fps, n, vivo, base, r: (
            [(round(p["a"] / fps, 2), p["tipo"], p["quien"]) for p in r["planos"]],
            medir(sc, fps, n, list(vivo["rigs"]), base, (r["C"], r["M"], r["L"]))))
        print(esc, " ".join(f"{a}:{t}{'·' + q if q else ''}" for a, t, q in planos), "|", fuera or "todo se ve", flush=True)


if __name__ == "__main__":
    main()
