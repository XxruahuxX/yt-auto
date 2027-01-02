"""¿Se mete algún personaje dentro de otro? Lo mide escena por escena, sin renderizar nada.

    python -m ytauto.b3d.cruces video_siu gancho:3.81 messi:2.46        escenas y duraciones a mano
    python -m ytauto.b3d.cruces video_siu --pedido render/186           las del pedido de esa rama

Monta cada escena con el movimiento definitivo (30 por segundo, con vida y colisiones) y mira cabeza y cuerpo de todos los
personajes en uno de cada tres fotogramas. Escribe «limpio» o, por pareja: (veces, primer fotograma, último, hondura de 0 a 1).
Por debajo de 0,15 es un roce que no se ve. También avisa de las cabezas que quedan bajo el suelo y de las botas hundidas
en él: (veces, primer fotograma, último, centímetros). Solo vale si el suelo de la escena está en z = 0.
Los que esperan fuera de plano en el mismo sitio salen como cruce: comprueba esos fotogramas antes de tocar nada."""
import contextlib
import importlib
import io
import json
import os
import subprocess
import sys
import tempfile

CADA = 3
HONDO = 0.1
HUNDIDA = 0.06
PIEZAS = ("_cabeza", "_cuerpo")


def dentro(puntos, elipsoide) -> float:
    """Hondura (0: fuera; 1: en el centro) del punto que más se mete en el elipsoide (inversa, centro, radios)."""
    import numpy as np
    inv, c, r = elipsoide
    u = ((puntos @ inv[:3, :3].T + inv[:3, 3]) - c) / r
    return max(0.0, 1.0 - float(np.linalg.norm(u, axis=1).min()))


def _pieza(o, dg):
    import numpy as np
    e = o.evaluated_get(dg)
    v = np.empty(len(e.data.vertices) * 3)
    e.data.vertices.foreach_get("co", v)
    v, m = v.reshape(-1, 3), np.array(e.matrix_world)
    if abs(np.linalg.det(m[:3, :3])) < 1e-9:                         # encogido a cero: escondido
        return None
    a, b = v.min(0), v.max(0)
    w = v @ m[:3, :3].T + m[:3, 3]
    return w, (np.linalg.inv(m), (a + b) / 2, np.maximum((b - a) / 2, 1e-4)), w.mean(0), np.linalg.norm(w - w.mean(0), axis=1).max()


def medir(sc) -> tuple[list, dict, dict, dict]:
    """(personajes, cruces por pareja, cabezas bajo el suelo, botas hundidas) de la escena ya montada."""
    import bpy
    import numpy as np
    quien = sorted(o.name[:-7] for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_cabeza"))
    piezas = {q: [bpy.data.objects[q + s] for s in PIEZAS if q + s in bpy.data.objects and not bpy.data.objects[q + s].hide_render] for q in quien}
    suelas = {q: [o for o in bpy.data.objects if o.name in (q + "_suelaL", q + "_suelaR") and not o.hide_render] for q in quien}
    cruces, suelo, botas = {}, {}, {}
    for f in range(sc.frame_start, sc.frame_end + 1, CADA):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        dat = {q: [p for p in (_pieza(o, dg) for o in piezas[q]) if p] for q in quien}
        for i, p in enumerate(quien):
            if dat[p] and dat[p][0][2][2] < 0.12 and dat[p][0][0][:, 2].max() > 0.05:
                suelo.setdefault(p, []).append(f)
            bajo = min((x[0][:, 2].min() for x in (_pieza(o, dg) for o in suelas[p]) if x), default=0.0)
            if bajo < -HUNDIDA:
                botas.setdefault(p, []).append((f, round(-100 * float(bajo))))
            for q in quien[i + 1:]:
                peor = 0.0
                for a in dat[p]:
                    for b in dat[q]:
                        if np.linalg.norm(a[2] - b[2]) < a[3] + b[3]:
                            peor = max(peor, dentro(a[0], b[1]), dentro(b[0], a[1]))
                if peor > HONDO:
                    cruces.setdefault((p, q), []).append((f, round(peor, 2)))
    def resumen(d):
        return {k: (len(v), v[0][0], v[-1][0], max(x[1] for x in v)) for k, v in d.items()}

    return quien, resumen(cruces), suelo, resumen(botas)


def main() -> None:
    os.environ.update(B3D_FONDOS="0", B3D_FX="0", B3D_DIRECCION="0", B3D_SIN_HIERBA="1")  # solo hace falta el movimiento
    import bpy

    from .pulido import finalizar
    m = importlib.import_module("ytauto.b3d." + sys.argv[1])
    if not hasattr(m, "ESCENAS"):                                        # plantilla video_unpais: las escenas están en CFG
        from . import video_unpais as U
        m._set_out = U._set_out
        m.ESCENAS = {n: (lambda sc, dur, tp=tp, t=t: U.TIPOS[tp](m.CFG, sc, dur, t)) for n, (tp, t) in m.CFG["escenas"].items()}
    if "--pedido" in sys.argv:
        t = subprocess.run(["git", "show", f"origin/{sys.argv[sys.argv.index('--pedido') + 1]}:nube/pedido.json"], check=True, capture_output=True, text=True).stdout
        escenas = [(e["anim"].removeprefix("x_3d_"), e["dur"]) for e in json.loads(t)["escenas"]]
    else:
        escenas = [(e, float(d)) for e, d in (x.split(":") for x in sys.argv[2:])]
    for n, dur in escenas:
        with tempfile.TemporaryDirectory() as d:
            if hasattr(m, "_set_out"):                                   # los duelos (duelo.py) no guardan nada al montar
                m._set_out(d)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc = bpy.context.scene
            with contextlib.redirect_stdout(io.StringIO()):
                m.ESCENAS[n](sc, dur)
                finalizar(sc, getattr(m, "FPS", 30), m.F(dur) if callable(getattr(m, "F", None)) else round(dur * 30) + 1, 216, 384, 1, encuadre_auto=False)
            quien, cruces, suelo, botas = medir(sc)
        print(n, f"{len(quien)} personajes:", cruces or "limpio", f"| cabeza bajo el suelo: {suelo}" if suelo else "",
              f"| botas hundidas: {botas}" if botas else "", flush=True)


if __name__ == "__main__":
    main()
