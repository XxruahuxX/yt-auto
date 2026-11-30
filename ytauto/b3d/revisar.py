"""Control de calidad automático de una escena animada: mide los defectos típicos que delatan una animación
amateur, para comparar versiones con números y no solo a ojo.

- hundimiento: cuánto atraviesa el cuerpo el césped (m);
- flotando: fotogramas en que un personaje parado/tumbado no toca el suelo (m de hueco);
- patinaje: velocidad del pie apoyado (m/s): debería ser ~0, si no los pies resbalan;
- tirones: picos de aceleración del tronco > 60 m/s² (6 g) fuera de los cortes de plano: poses que «saltan».

Uso desde código: informe(sc, f0, f1) -> dict. Por línea de comandos:
    python -m ytauto.b3d.revisar MODULO ESCENA DURACION
"""
from __future__ import annotations

import importlib
import sys

import bpy
from mathutils import Vector


def _raiz(o):
    while o.parent:
        o = o.parent
    return o


def informe(sc, f0, f1, fps=24):
    cortes = {m.frame for m in sc.timeline_markers}
    pref = sorted({o.name[:-len("_codoL")] for o in bpy.data.objects if o.name.endswith("_codoL")})
    datos = {}
    for n in pref:
        root = bpy.data.objects[n]
        mallas = [o for o in bpy.data.objects if o.type == "MESH" and _raiz(o) is root]
        vs = {o: [Vector(v.co) for v in list(o.data.vertices)[:: max(1, len(o.data.vertices) // 60)]] for o in mallas}
        suelas = [bpy.data.objects.get(f"{n}_suela{s}") for s in ("L", "R")]
        datos[n] = dict(root=root, mallas=mallas, vs=vs, suelas=[s for s in suelas if s], torso=bpy.data.objects[n + "_torso"])
    res = {n: dict(hundimiento=0.0, patinaje=[], tirones=0, acel_max=0.0) for n in pref}
    prev_pie = {}
    tor = {n: [] for n in pref}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for n, d in datos.items():
            mz = min((o.evaluated_get(dg).matrix_world @ v).z for o in d["mallas"] for v in d["vs"][o])
            res[n]["hundimiento"] = max(res[n]["hundimiento"], -mz)
            for s in d["suelas"]:
                mw = s.evaluated_get(dg).matrix_world
                pts = [mw @ v for v in d["vs"][s]]
                p = min(pts, key=lambda q: q.z)
                k = (n, s.name)
                de_pie = d["torso"].matrix_world.translation.z > 0.9      # tumbado o en plancha: deslizar es lo correcto
                if de_pie and p.z < 0.02 and k in prev_pie and prev_pie[k][1] < 0.02 and f not in cortes:
                    dxy = (Vector((p.x, p.y)) - Vector((prev_pie[k][0].x, prev_pie[k][0].y))).length * fps
                    res[n]["patinaje"].append(dxy)
                prev_pie[k] = (p, p.z)
            tor[n].append((f, d["torso"].matrix_world.translation.copy()))
    for n in pref:
        t = tor[n]
        for i in range(1, len(t) - 1):
            f = t[i][0]
            if any(abs(f - c) <= 1 for c in cortes):
                continue
            a = (t[i + 1][1] - 2 * t[i][1] + t[i - 1][1]).length * fps * fps
            res[n]["acel_max"] = max(res[n]["acel_max"], a)
            if a > 60.0:
                res[n]["tirones"] += 1
        pt = res[n]["patinaje"]
        res[n]["patinaje_medio"] = sum(pt) / len(pt) if pt else 0.0
        res[n]["patinaje_max"] = max(pt) if pt else 0.0
        del res[n]["patinaje"]
    return res


def imprimir(res, titulo=""):
    print(f"== {titulo}")
    for n, r in res.items():
        print(f"  {n:6s} hundimiento {r['hundimiento'] * 100:5.1f} cm | pie apoyado resbala {r['patinaje_medio']:.2f} m/s "
              f"(máx {r['patinaje_max']:.2f}) | tirones {r['tirones']:3d} (acel. máx {r['acel_max']:.0f} m/s²)")


if __name__ == "__main__":
    mod, esc, dur = sys.argv[1], sys.argv[2], float(sys.argv[3])
    M = importlib.import_module("ytauto.b3d." + mod)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M.ESCENAS[esc](sc, dur)
    if "--pulido" in sys.argv:
        from .pulido import finalizar
        cont = getattr(M, "CONTACTO", None)
        finalizar(sc, M.FPS, M.F(dur), 288, 512, contacto=cont[-1] if cont else None)
    elif "--antiguo" in sys.argv:
        from .core import all_fcurves
        cuts = sorted(m.frame for m in sc.timeline_markers if m.frame > 1)
        for o in bpy.data.objects:
            for fc in all_fcurves(o):
                if fc.modifiers:
                    continue
                kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
                for i, kp in enumerate(kps):
                    kp.interpolation = "BEZIER"
                    if i + 1 < len(kps):
                        nf = kps[i + 1].co.x
                        if any(kp.co.x < c and c <= nf <= c + 1 for c in cuts):
                            kp.interpolation = "CONSTANT"
    imprimir(informe(sc, 1, M.F(dur)), f"{mod}.{esc}")
