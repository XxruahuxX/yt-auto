"""Variantes de dos escenas de la plantilla video_unpais.py, sin tocar la plantilla (la mejora otro hilo).

- «dato2»: como «dato», pero sin abrazo: en el «abrazo» se acercan solo hasta chocar las manos en alto, con las
  cabezas separadas (en «dato» las cabezas grandes se funden). El texto, a la altura de los jugadores y algo más
  alto, para que no lo tape el pelo; la cámara lo encuadra por debajo de los subtítulos.
- «pareja2»: como «pareja», con cortes: mientras está solo el primero, plano centrado en él (y en su «Nº1»); cuando
  sale el segundo, plano más abierto y centrado en los dos (en «pareja» el primero salía pegado al borde).

Uso: importar este módulo en el video_upNNN.py (registra los tipos) y poner "dato2"/"pareja2" en cfg["escenas"]."""
from __future__ import annotations

from . import video_unpais as U
from .core import all_fcurves

if U.bpy is not None:
    from mathutils import Vector


def _lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def _sin_rebote(cl):
    """pulido.interpolar() pone Bézier auto-clamped: la clave pegada a un corte toma la pendiente del salto y la toma
    se pasa de largo (zoom fantasma). Con una clave más a 1 fotograma de cada extremo, la pendiente queda la de la toma."""
    if len(cl) < 2 or cl[-1][0] - cl[0][0] < 6:
        return cl
    (fa, pa, ma), (fb, pb, mb) = cl[0], cl[1]
    ua = 1 / (fb - fa)
    (fy, py, my), (fz, pz, mz) = cl[-2], cl[-1]
    uz = 1 - 1 / (fz - fy)
    return ([cl[0], (fa + 1, _lerp(pa, pb, ua), _lerp(ma, mb, ua))] + cl[1:-1] +
            [(fz - 1, _lerp(py, pz, uz), _lerp(my, mz, uz)), cl[-1]])


def _tramos(fa, fb, variantes):
    """Reparte [fa, fb) en tomas de ~1–1,5 s (regla de cortes) alternando las variantes (lente, cam0, cam1, mira)."""
    n = max(1, round((fb - fa) / (1.35 * U.FPS)))
    cortes = [fa + round(i * (fb - fa) / n) for i in range(n + 1)]
    return [(variantes[i % len(variantes)][0],
             [(cortes[i], variantes[i % len(variantes)][1], variantes[i % len(variantes)][3]),
              (cortes[i + 1] - 1, variantes[i % len(variantes)][2],
               variantes[i % len(variantes)][3])]) for i in range(n)]


def _planos(sc, tomas):
    claves, lentes = [], []
    tomas = [(lente, _sin_rebote(cl)) for lente, cl in tomas]
    for k, (lente, cl) in enumerate(tomas):
        if k:
            sc.timeline_markers.new(f"corte{cl[0][0]}", frame=cl[0][0])
        claves += cl
        lentes += [(cl[0][0], lente), (cl[-1][0], lente)]
    cm = U.camara(sc, "c1", claves, lens=tomas[0][0])
    for f, v in lentes:
        cm.data.lens = v
        cm.data.keyframe_insert("lens", frame=f)
    for fc in all_fcurves(cm.data):          # sin esto, la lente empieza a cambiar un fotograma antes del corte (sale borroso)
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return cm


def s_dato2(cfg, sc, dur, t):
    F = U.F
    U._kits(cfg)
    a = U.vb.jugador("dato_a", "pa", "", pelo="raya", pelo_col=(60, 40, 26), piel=t.get("piel_a", (226, 180, 140)))
    b = U.vb.jugador("dato_b", "pb", "", pelo="raya", pelo_col=(40, 28, 20), piel=t.get("piel_b", (190, 140, 100)))
    if t.get("antiguo"):
        from .famosos import gorra, pantalon_largo
        for p, k in ((a, "kit_a"), (b, "kit_b")):
            gorra(p, cfg[k]["kit"], cfg[k]["kit"])
            pantalon_largo(p)
    la, lb = Vector((0.8, -6.0, 0)), Vector((-0.8, -6.0, 0))
    U.de_pie(a, la, U.mirar_a(la, lb))
    U.de_pie(b, lb, U.mirar_a(lb, la))
    U.balon((0.0, -6.0, 0.11))
    for p, s in ((a, 3001), (b, 3002)):
        p.expresion(1, "picaro")
        U.jarras(p, F(0.5))
        U.vida(p, dur, s)
    z = 2.85
    for i, (tx, tt, alto) in enumerate(t["texto"]):
        n = U.numero(f"dato{i}", tx, (0.0, -6.1, z), alto, U.oro_m())
        U.aparecer(n, F(tt))
        z += alto + 0.25
    for p in (a, b):
        p.expresion(F(t["texto"][-1][1]), "feliz")
    if t.get("abrazo"):
        fa = F(t["abrazo"])
        for p, l, o in ((a, la, lb), (b, lb, la)):
            y = U.mirar_a(l, tuple(o)[:2])
            U.key(p.root, fa - 1, location=l, rotation_euler=(0, 0, y))
            U.key(p.root, fa + 8, location=l + (o - l).normalized() * 0.12, rotation_euler=(0, 0, y))   # 1,36 m: las cabezas no se tocan
            p.pose(fa + 6, shoulders=((-2.5, 0.25), (-2.5, -0.25)), elbows=(-0.15, -0.15))          # manos arriba: chocan
            p.expresion(fa + 6, "feliz")
    U.estadio(cfg, brazos=0.35, botes=[(t["texto"][-1][1], 99, 0.12)])
    zt = z - 0.25 - t["texto"][-1][2] / 2
    f0, zm = F(t["texto"][0][1]), 0.5 * (1.4 + zt)
    _planos(sc, _tramos(1, f0, [(26, (0.0, -1.2, 1.6), (0.0, -1.4, 1.65), (0.0, -6.0, 1.5)),
                                (30, (0.3, -1.9, 1.05), (0.25, -2.1, 1.1), (0.0, -6.0, 1.6))])
                + _tramos(f0, F(dur) + 1, [(26, (0.25, -1.9, 1.9), (0.15, -2.2, 1.95), (0.0, -6.0, zm)),
                                       (28, (-0.35, -2.3, 2.35), (-0.3, -2.5, 2.35), (0.0, -6.0, zm))]))


def s_pareja2(cfg, sc, dur, t):
    F = U.F
    n1, n2 = t["quienes"]
    s1, s2 = t.get("sale", (None, None))
    ff = t.get("fiesta", max(s1 or 0, s2 or 0) + 0.3)
    for nom, x, ss, sd in ((n1, 0.72, s1, 3071), (n2, -0.72, s2, 3072)):
        p = U.crack(cfg, nom)
        l = Vector((x, -6.0, 0))
        y = U.mirar_a(l, (0.3 * x, 0.0))
        U.de_pie(p, l, y)
        if ss:
            U.oculto(p.root, F(ss))
            p.place(tuple(l), y, F(ss))
            U.aparecer(p.root, F(ss), p.root.scale[0])
        p.expresion(1, "picaro")
        U.jarras(p, F((ss or 0) + 0.3))
        p.expresion(F(ff), "grito")
        U.fiesta(p, F(ff) + 1, F(dur) + 4, l, y, 0.15)
        U.vida(p, dur, sd)
    tx, tt = t.get("texto") or ("", None)
    if tx:
        n = U.numero("texto", tx, (0.72, -6.4, 3.1), t.get("alto", 0.42), U.oro_m())     # encima del primero, sin tocar el pelo
        U.aparecer(n, F(tt))
    U.confeti_desde((0, -6.2, 0), 2.5, 4.0, 120, F(ff), F(dur) + 24, 331)
    U.estadio(cfg, brazos=0.5, botes=[(ff, 99, 0.18)])
    duo = [(24, (0.0, -2.4, 1.85), (0.0, -2.6, 1.9), (0.0, -6.0, 1.9)),
           (28, (-0.6, -2.7, 1.7), (-0.5, -2.8, 1.75), (0.0, -6.0, 1.9))]
    if s2:
        f2 = F(s2)
        solo = [(30, (0.72, -2.7, 1.95), (0.72, -2.9, 1.95), (0.72, -6.0, 2.05)),
                (36, (1.4, -3.0, 1.85), (1.3, -3.1, 1.85), (0.72, -6.0, 2.15))]
        _planos(sc, _tramos(1, f2, solo) + _tramos(f2, F(dur) + 1, duo))
    else:
        _planos(sc, _tramos(1, F(dur) + 1, duo))


U.TIPOS.setdefault("dato2", s_dato2)
U.TIPOS.setdefault("pareja2", s_pareja2)

# Estas dos escenas ya traen sus cortes: los automáticos de la plantilla (desplazamiento lateral y lente ×1,55) son
# los que sacaban a Kane por el borde y metían las cabezas en primerísimo plano.
_cortes_plantilla = U.cortes_auto


# En «bloques» y «cierre» los planos laterales y la lente ×1,55 dejaban a un jugador cortado por el borde (visto en
# las pruebas del 154): para esas escenas, planos más suaves (lente ≤1,12 y poco desplazamiento).
PLANOS_SUAVES = [(None, 1.0), ((0.0, 0.0, 0.0), 1.12), ((0.45, 0.3, -0.4), 1.0), ((0.0, 0.3, -0.7), 1.05),
                 ((-0.45, 0.3, -0.3), 1.0)]
PLANOS_BLOQUES = [(None, 0.85), ((0.0, 0.0, 0.0), 0.95), ((0.0, 0.3, -0.6), 0.9)]     # más abierto: los dos caben


def _cortes(sc, tipo, dur, t):
    if tipo in ("dato2", "pareja2"):
        return
    if tipo in ("bloques", "cierre"):
        orig = U.PLANOS
        U.PLANOS = PLANOS_BLOQUES if tipo == "bloques" else PLANOS_SUAVES
        try:
            return _cortes_plantilla(sc, tipo, dur, t)
        finally:
            U.PLANOS = orig
    return _cortes_plantilla(sc, tipo, dur, t)


if U.cortes_auto is _cortes_plantilla and not getattr(_cortes_plantilla, "_arreglos", False):
    _cortes._arreglos = True
    U.cortes_auto = _cortes
