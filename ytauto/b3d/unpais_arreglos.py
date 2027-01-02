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


def s_gancho2(cfg, sc, dur, t):
    """Como «gancho» (la del 116: losas con su estrella en el mapa, «?» y corte a los dos frente al portero que
    tiembla), con tres cambios (24-dic): las dos estrellas se ven ya en el fotograma 0, sin animación de entrada;
    el primer plano es corto, sobre las dos estrellas, y luego se abre al mapa (y en «q» otro ángulo si la toma
    pasa de 2,2 s); t["quienes"] (opcional) elige las caricaturas del gancho si no son estrella_a/estrella_b.
    t: q (sale «?»), corte (al portero), miedo."""
    F = U.F
    fc = U.corte(sc, t["corte"])
    mp, root, a, b, mu, _ = U.tablero(cfg)
    U.key(root, fc - 1, location=(0, 0, 0))
    U.key(root, fc, location=(0, 0, -30))
    zt = U.Z_MAR + U.Z_TIERRA
    qa, qb = t.get("quienes", ("a", "b"))
    pa, pb = U.crack(cfg, qa), U.crack(cfg, qb)
    la = Vector((*mp.xy(*cfg["centro_a"]), zt))
    lb = Vector((*mp.xy(*cfg["centro_b"]), zt))
    ya, yb = U.mirar_a(la, (la.x * 0.3, 4.0)), U.mirar_a(lb, (lb.x * 0.3, 4.0))
    U.de_pie(pa, la, ya)
    U.de_pie(pb, lb, yb)
    for p, l0, y0, otro in ((pa, la, ya, lb), (pb, lb, yb, la)):
        p.expresion(1, "feliz")
        U.jarras(p, 2)
        key_q = F(t["q"])
        U.key(p.root, key_q - 12, location=l0, rotation_euler=(0, 0, y0))
        y1 = U.mirar_a(l0, otro)
        U.key(p.root, key_q - 2, location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
        p.expresion(key_q - 10, "picaro")
        U.key(p.root, fc - 1, location=l0, rotation_euler=(0, 0, (y0 + y1) / 2))
    v = Vector(mp.xy(*cfg["vista"]))
    qx = v.x + cfg.get("q_dx", 1.6)
    q = U.numero("interroga", "?", (qx, v.y, 2.0), 1.5, U.oro_m())
    U.aparecer(q, F(t["q"]))
    U.key(q, F(t["q"]) + 8, location=(qx, v.y, 2.0))
    U.key(q, fc - 1, location=(qx, v.y, 2.2))
    U.key(q, fc, location=(v.x, v.y, -30))
    # plano final: frente al portero (de espaldas a cámara), igual que «gancho»
    gk = U.Personaje("portero", kit=(44, 46, 56), num="1", pelo="raya", pelo_col=(60, 40, 24), piel=(236, 196, 164),
                     ojos=(60, 90, 140), pantalon=(30, 30, 36), medias=(44, 46, 56), guantes=True,
                     ribete=(190, 240, 60)).build()
    base = Vector((0.0, -10.55, 0))
    U.oculto(gk.root, fc)
    gk.place(tuple(base), U.math.pi, fc)
    U.vt.guardia(gk, fc)
    gk.expresion(fc, "sorpresa", 0.6)
    U.temblar(gk, fc + 2, F(dur) + 2, base, U.math.pi, 0.02, 7)
    U.manos_cabeza(gk, F(t["miedo"]))
    gk.expresion(F(t["miedo"]) - 2, "sorpresa")
    gk.cabeza(F(t["miedo"]), 0.0, 0.08, 0.0)
    U.vida(gk, dur, 2991, skip=[(0, t["corte"] + 0.6)])
    U._kits(cfg)
    filas = [(pa, Vector((-0.95, -8.2, 0))), (pb, Vector((0.95, -8.15, 0)))]
    ex = cfg.get("extras_gancho", (("7", "rapado", (30, 22, 16), (150, 100, 70)),
                                   ("11", "pinchos", (40, 28, 20), (220, 180, 140))))
    extras = [U.vb.jugador("ex_a", "pa", ex[0][0], pelo=ex[0][1], pelo_col=ex[0][2], piel=ex[0][3]),
              U.vb.jugador("ex_b", "pb", ex[1][0], pelo=ex[1][1], pelo_col=ex[1][2], piel=ex[1][3])]
    filas += [(extras[0], Vector((-1.75, -8.85, 0))), (extras[1], Vector((1.75, -8.9, 0)))]
    for k, (p, l) in enumerate(filas):
        if p in extras:
            U.oculto(p.root, fc)
        y = U.mirar_a(l, (0, -10.6))
        p.place(tuple(l), y, fc)
        U.jarras(p, fc)
        p.expresion(fc, "picaro")
        U.key(p.root, F(t["miedo"]) - 7, location=l, rotation_euler=(0, 0, y))
        U.key(p.root, F(t["miedo"]), location=l + Vector((0, -0.18, 0)), rotation_euler=(0, 0, y))
        if p in extras:
            U.vida(p, dur, 2990 + k)
    U.vida(pa, dur, 2993)
    U.vida(pb, dur, 2994)
    U.estadio(cfg, brazos=0.4, botes=[(0.0, t["corte"], 0.12)])
    # cámara: 1) las dos estrellas de cerca; 2) el mapa entero (y otro ángulo en «q» si es larga); 3) el portero
    h = cfg.get("cam_h", 9.6)
    m = (la + lb) / 2
    hc = max(0.85 * h, 2.2 * (la - lb).length + 2.0) * t.get("cerca", 1.0)     # los dos enteros desde el fotograma 0
    f1 = F(t.get("abre", 1.3))
    tomas = [(1, (m.x, m.y + 0.55 * hc, zt + 0.8 * hc), (m.x, m.y, zt + 0.7)),
             (f1 - 1, (m.x, m.y + 0.52 * hc, zt + 0.76 * hc), (m.x, m.y, zt + 0.7)),
             (f1, (v.x, v.y + 0.62 * h, h), (v.x, v.y, 0.3))]
    fq = F(t["q"])
    if t["corte"] - t.get("abre", 1.3) > 2.2 and fc - fq > 12:
        sc.timeline_markers.new(f"corte{fq}", frame=fq)
        tomas += [(fq - 1, (v.x, v.y + 0.6 * h, 0.96 * h), (v.x, v.y, 0.4)),
                  (fq, (v.x - 0.25 * h, v.y + 0.5 * h, 0.8 * h), (v.x, v.y + 0.1, 0.5)),
                  (fc - 1, (v.x - 0.2 * h, v.y + 0.47 * h, 0.78 * h), (v.x, v.y + 0.1, 0.55))]
    else:
        tomas += [(fc - 1, (v.x + 0.1, v.y + 0.55 * h, 0.92 * h), (v.x, v.y + 0.1, 0.5))]
    sc.timeline_markers.new(f"corte{f1}", frame=f1)
    # portero: plano abierto con los cuatro enteros (lente 24 desde más atrás) y, en «miedo», corte a primer plano
    # del portero solo (cámara pasada la fila de los cuatro: nadie cortado por el borde)
    fm = F(t["miedo"]) - 2
    sc.timeline_markers.new(f"corte{fm}", frame=fm)
    tomas += [(fc, (0.0, -3.0, 2.3), (0.0, -10.6, 1.15)),
              (fm - 1, (0.0, -3.3, 2.25), (0.0, -10.6, 1.18)),
              (fm, (0.0, -8.3, 1.55), (0.0, -10.55, 1.35)),
              (F(dur), (0.0, -8.45, 1.55), (0.0, -10.55, 1.38))]
    cm = U.camara(sc, "c1", tomas, lens=30)
    lente = cm.data
    for f, val in ((1, 30.0), (fc - 1, 30.0), (fc, 22.0), (fm - 1, 22.0), (fm, 26.0), (F(dur), 26.0)):
        lente.lens = val
        lente.keyframe_insert("lens", frame=f)
    U.temblor(cm, F(t["miedo"]), 8, 0.05, 3)


U.TIPOS.setdefault("gancho2", s_gancho2)
U.TIPOS.setdefault("dato2", s_dato2)
U.TIPOS.setdefault("pareja2", s_pareja2)

# Estas dos escenas ya traen sus cortes: los automáticos de la plantilla (desplazamiento lateral y lente ×1,55) son
# los que sacaban a Kane por el borde y metían las cabezas en primerísimo plano.
_cortes_plantilla = U.cortes_auto


# En «bloques» y «cierre» los planos laterales y la lente ×1,55 dejaban a un jugador cortado por el borde (visto en
# las pruebas del 154): para esas escenas, planos más suaves (lente ≤1,12 y poco desplazamiento).
PLANOS_SUAVES = [(None, 1.0), ((0.0, 0.0, 0.0), 1.12), ((0.45, 0.3, -0.4), 1.0), ((0.0, 0.3, -0.7), 1.05),
                 ((-0.45, 0.3, -0.3), 1.0)]
PLANOS_BLOQUES = [(None, 0.7), ((0.0, 0.0, 0.0), 0.76), ((0.0, 0.3, -0.6), 0.72)]     # más abierto: los dos enteros (23-dic)


def _cortes(sc, tipo, dur, t):
    if tipo in ("dato2", "pareja2", "gancho2"):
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
