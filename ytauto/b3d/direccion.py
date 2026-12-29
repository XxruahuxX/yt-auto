"""Dirección de cámara: parte los planos largos, mete primeros planos y mueve la cámara como un operador.

La llama `pulido.finalizar()` después de `vida.animar()`. Lee las cámaras que montó la escena, decide los cortes y lo
deja todo en una sola cámara («camara_viva») con una clave por fotograma:

- corta cada 1-1,5 s: plano de la escena, primer plano, contrapicado, lateral o picado. Prueba cada opción y puntúa que
  las caras quepan enteras, que nada las tape, que no caigan bajo los subtítulos y que el corte se note;
- el corte cae en una palabra clave (la tabla T de la escena) y nunca en mitad de un golpe;
- acercamiento lento en todos los planos, cámara en mano muy suave, sacudida y tirón de zoom en cada golpe;
- enfoque en la cara del que manda, con el fondo desenfocado sin que se emborrone ninguna otra cara del plano.

Para mandar a mano, la escena define en su módulo TOMAS = {"escena": [(t0, t1, tipo, quien, ajustes), ...]}, con tipo
«base», «corto», «contra», «lateral», «picado», «bajo» (contrapicado del grupo) o «punch». Lo que no se nombra se decide solo. TOMAS = {"escena": []} deja
la cámara de la escena sin cortes nuevos. B3D_DIRECCION=0 lo apaga entero."""
from __future__ import annotations

import math
import os
import random
import sys
import zlib

import bpy
import numpy as np
from mathutils import Matrix, Vector

from .vida import _escribe, _gauss, _lee, _vuelca, _curva, _crea_curva, cortes_de, muelle, mundo

ALTO, ANCHO = 1920, 1080
SENSOR = 36.0
GRUPO = ("lateral", "picado", "bajo")                 # planos que miran a lo mismo que la escena, no a un personaje
ARRIBA = Vector((0, 0, 1))


def activa():
    return os.environ.get("B3D_DIRECCION", "1") != "0"


# ------------------------------------------------------------------ datos de la escena
def _de_la_escena(que):
    m = sys.modules.get("__main__")
    t = getattr(m, que, None)
    esc = sys.argv[2] if len(sys.argv) > 2 else ""
    return (t.get(esc) if isinstance(t, dict) else None), esc


def _palabras():
    t, _ = _de_la_escena("T")
    return sorted({float(v) for v in t.values() if isinstance(v, (int, float))}) if isinstance(t, dict) else []


def _activa_en(sc, n):
    """Cámara activa en cada fotograma, según los marcadores."""
    ms = sorted((m.frame, m.camera) for m in sc.timeline_markers if m.camera is not None) if any(
        m.camera for m in sc.timeline_markers) else []
    out, cam = [], sc.camera
    for f in range(1, n + 1):
        for g, c in ms:
            if g <= f:
                cam = c
        out.append(cam)
    return out


def _lee_camaras(sc, fps, n):
    """Posición, objetivo y lente del plano original en cada fotograma: (C, M, L)."""
    act = _activa_en(sc, n)
    C, M, L = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros(n)
    cache = {"n": n}
    for cam in {c for c in act if c is not None}:
        tt = next((c for c in cam.constraints if c.type == "TRACK_TO" and c.target is not None), None)
        len_ = _lee(cam.data, "lens", n)[:, 0]
        c = np.array([mundo(cam, cache, i).translation for i in range(n)])
        if tt is not None:
            m = np.array([mundo(tt.target, cache, i).translation for i in range(n)])
            if not tt.target.name.endswith("_mira"):               # sigue a un personaje: con muelle, sin tirones
                m = muelle(m, fps, 5.5, 1.0, _tramos_de(sc, n))
        else:
            m = np.array([(mundo(cam, cache, i) @ Matrix.Translation((0, 0, -4))).translation for i in range(n)])
        ix = [i for i in range(n) if act[i] is cam]
        C[ix], M[ix], L[ix] = c[ix], m[ix], len_[ix]
    return C, M, L


def _tramos_de(sc, n):
    ks = [0] + [c - 1 for c in cortes_de(sc) if 1 < c <= n] + [n]
    return [(a, b) for a, b in zip(ks, ks[1:]) if b > a]


# ------------------------------------------------------------------ geometría de un plano
def _ejes(C, M):
    f = (Vector(M) - Vector(C)).normalized()
    r = f.cross(ARRIBA)
    r = r.normalized() if r.length > 1e-4 else Vector((1, 0, 0))
    return f, r, r.cross(f)


def _proy(C, M, L, P, ejes=None):
    """(x, y, escala): posición en el cuadro (0..1 desde arriba a la izquierda) y alto de un metro a esa distancia."""
    f, r, u = ejes or _ejes(C, M)
    v = Vector(P) - Vector(C)
    z = v.dot(f)
    if z < 0.05:
        return None
    k = L / SENSOR / z
    return 0.5 + v.dot(r) * k * ALTO / ANCHO, 0.5 - v.dot(u) * k, k


class Escena:
    def __init__(self, sc, fps, n, vivo):
        self.sc, self.fps, self.n = sc, fps, n
        self.rigs = vivo["rigs"]
        self.infos = vivo["infos"]
        self.golpes = vivo["golpes"]
        self.cab, self.dir, self.talla, self.pie = {}, {}, {}, {}
        cache = {"n": n}
        for nm, r in self.rigs.items():
            ms = [mundo(r.neck, cache, i) for i in range(n)]
            self.cab[nm] = np.array([m @ Vector((0, 0, 0.37)) for m in ms])
            self.dir[nm] = np.array([(m.to_3x3() @ Vector((0, -1, 0))).normalized() for m in ms])
            self.talla[nm] = r.talla
            self.pie[nm] = r.pos
        self.R = {nm: 0.34 * 1.28 * k for nm, k in self.talla.items()}          # radio de la cabeza de vinilo
        self._f = None
        # paneles de focos de las torres del estadio: un rectángulo blanco justo detrás de una cabeza parece un fallo
        self.paneles = [sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8 for o in bpy.data.objects
                        if o.name in ("panel-11.5", "panel10.0", "panel34.0", "panel-34.0")]

    def en(self, i):
        if self._f != i:
            self.sc.frame_set(i + 1)
            self.dg = bpy.context.evaluated_depsgraph_get()
            self._f = i

    def libre(self, i, A, B, margen=0.05, mios=()):
        """¿Hay línea de visión de A a B en el fotograma i? Ignora lo que no se renderiza, los efectos y a `mios`."""
        self.en(i)
        A, B = Vector(A), Vector(B)
        d = B - A
        largo = d.length - margen
        d.normalize()
        q, usado = A.copy(), 0.0
        for _ in range(14):
            if usado >= largo:
                return True
            ok, p, _, _, o, _ = self.sc.ray_cast(self.dg, q, d, distance=largo - usado)
            if not ok:
                return True
            real = bpy.data.objects.get(o.name)
            if not (o.hide_render or o.name.startswith("fx") or (real is not None and self._raiz(real) in mios)):
                return False
            paso = (p - q).length + 0.01
            q, usado = q + d * paso, usado + paso
        return True

    @staticmethod
    def _raiz(o):
        while o.parent is not None:
            o = o.parent
        return o.name


def _nota(E, i, C, M, L, sujeto, actores=()):
    """Puntúa un encuadre en el fotograma i. Devuelve (nota, {personaje: (x, y, radio)}).
    actores: los que saltan, caen o chocan en ese tramo; dejarlos fuera o cortados cuesta caro."""
    ej = _ejes(C, M)
    s, vistos = 0.0, {}
    for nm in E.rigs:
        p = _proy(C, M, L, E.cab[nm][i], ej)
        if p is None:
            continue
        x, y, k = p
        ry = E.R[nm] * k
        rx = ry * ALTO / ANCHO
        if x + rx < 0 or x - rx > 1 or y + ry < 0 or y - ry > 1:
            s -= 2.5 if nm in actores else 0.0
            continue
        dentro = x - rx > 0.02 and x + rx < 0.98 and y - ry > 0.135 and y + ry < 0.80
        cara = float(Vector(E.dir[nm][i]).dot((Vector(C) - Vector(E.cab[nm][i])).normalized()))
        frente = max(0.0, cara)
        vistos[nm] = (x, y, ry)
        if nm == sujeto:
            s += (3.0 if dentro else -3.5) + 2.0 * frente
            s -= 2.0 * max(0.0, abs(x - 0.5) - 0.2)
        elif dentro:
            s += 0.5 + 0.4 * frente - (1.5 if cara < -0.2 and ry > 0.05 else 0.0)     # una nuca grande no aporta nada
        else:
            fuera = max(rx - x, x + rx - 1, 0.135 + ry - y, y + ry - 0.80) / (2 * rx)
            s -= (1.6 * min(1.0, max(0.25, fuera)) if ry > 0.05 else 0.3) + (1.6 if nm in actores else 0.0)
    for P in E.paneles if sujeto else ():
        p = _proy(C, M, L, P, ej)
        if p is not None:
            w, h = 3.4 * p[2] * ALTO / ANCHO, 2.2 * p[2]
            if any(ry > 0.05 and abs(p[0] - x) < w + ry * ALTO / ANCHO and abs(p[1] - y) < h + ry for x, y, ry in vistos.values()):
                s -= 2.2
    return s, vistos


def _tapado(E, i, C, sujeto):
    """Fracción de la cara que tapa otra cosa, o 1 si la cámara está metida en algo."""
    H, R = Vector(E.cab[sujeto][i]), E.R[sujeto]
    d = Vector(E.dir[sujeto][i])
    v = (Vector(C) - H).normalized()
    lado = v.cross(ARRIBA).normalized()
    pts = [H + v * R * 1.02, H + (v + lado * 0.8).normalized() * R * 1.03, H + (v - lado * 0.8).normalized() * R * 1.03,
           H + (v + d * 0.4 - ARRIBA * 0.6).normalized() * R * 1.04]
    mal = sum(0 if E.libre(i, C, p, mios=(sujeto,)) else 1 for p in pts)
    return mal / len(pts)


# ------------------------------------------------------------------ tipos de plano
def _rot(v, a):
    c, s = math.cos(a), math.sin(a)
    return Vector((c * v.x - s * v.y, s * v.x + c * v.y, v.z))


def _candidatos(E, i, C, M, L, nm):
    """[(tipo, posición, objetivo, lente)] para el personaje nm en el fotograma i."""
    H, k = Vector(E.cab[nm][i]), E.talla[nm]
    C, M = Vector(C), Vector(M)
    b = Vector((C.x - H.x, C.y - H.y, 0))
    b = b.normalized() if b.length > 1e-3 else Vector((0, 1, 0))
    d = Vector((E.dir[nm][i][0], E.dir[nm][i][1], 0))
    ang = 0.0
    if d.length > 0.3:
        d.normalize()
        ang = math.atan2(b.x * d.y - b.y * d.x, b.dot(d))
    ang = max(-1.15, min(1.15, ang))
    out = []
    for q, dz in ((0.45, -0.18), (0.85, -0.05), (0.15, 0.12), (0.45 + (0.45 if ang <= 0 else -0.45), -0.2)):
        v = _rot(b, ang * q if abs(q) <= 1 else q)
        dist = 2.75 * k
        out.append(("corto", H + v * dist + ARRIBA * (dz * k), H - ARRIBA * 0.17 * k, 46.0))
    pie = Vector(E.pie[nm][i])
    for a in (0.0, 0.3, -0.3):
        v = _rot(b, ang * 0.5 + a)
        out.append(("contra", Vector((pie.x, pie.y, pie.z)) + v * 3.0 * k + ARRIBA * 0.42 * k, pie + ARRIBA * 1.42 * k, 30.0))
    for a in (0.62, -0.62):
        out.append(("lateral", M + _rot(C - M, a), M.copy(), L * 1.12))
    v = Vector((C.x - M.x, C.y - M.y, 0))
    dist = (C - M).length
    if v.length > 1e-3:
        v.normalize()
        out.append(("picado", M + v * dist * 0.72 + ARRIBA * dist * 0.62, M - ARRIBA * 0.1, L * 1.1))
        suelo = min(float(E.pie[q][i][2]) for q in E.rigs)
        out.append(("bajo", Vector((M.x, M.y, suelo)) + v * dist * 0.97 + ARRIBA * 0.40, M + ARRIBA * 0.22, L * 0.98))
    T = M.lerp(H - ARRIBA * 0.2 * k, 0.85)
    out.append(("punch", C.copy(), T, L * 1.55))
    return out


SESGO = {"corto": 1.0, "contra": 0.7, "lateral": 0.2, "picado": 0.0, "punch": 0.15, "bajo": 0.45}


def _elige(E, a, b, C, M, L, previo, usados, sorteo, tipo=None, quien=None):
    """El mejor plano distinto del de la escena para los índices [a, b)."""
    muestras = [a + (b - a) // 6, (a + b) // 2, b - 1 - (b - a) // 8]
    m = muestras[1]
    actores = {g["quien"] for g in E.golpes if a - 5 <= g["f"] - 1 <= b}
    # candidatos a protagonista: los que se ven en el plano de la escena, primero los que más se mueven
    _, vistos = _nota(E, m, C[m], M[m], L[m], None)
    orden = sorted(vistos, key=lambda nm: -(vistos[nm][2] * 4 + 1.0 - float(E.infos[nm]["quieto"][m]) +
                                            (0.6 if any(a - 6 <= f <= b for f in E.infos[nm].get("sustos", [])) else 0) +
                                            (1.6 if nm in actores else 0)))
    if quien:
        orden = [nm for nm in E.rigs if nm == quien]
    mejor = None
    for j, nm in enumerate(orden[:3]):
        for t, c, o, l in _candidatos(E, m, C[m], M[m], L[m], nm):
            if tipo and t != tipo:
                continue
            dc, do = c - Vector(E.cab[nm][m]), o - Vector(E.cab[nm][m])
            if t in GRUPO:
                dc, do = c - Vector(M[m]), o - Vector(M[m])
            nota = SESGO[t] - 0.35 * j - 0.8 * usados.count(t) + sorteo.uniform(0, 0.35)
            if np.ptp(E.pie[nm][a:b, 2]) > 0.14 * E.talla[nm]:        # si salta, se tiene que ver el salto entero
                nota += {"corto": -4.0, "punch": -3.0, "contra": 1.6, "lateral": 0.8}.get(t, 0.0)
            for i in muestras:
                ancla = Vector(M[i]) if t in GRUPO else Vector(E.cab[nm][i])
                if t == "punch":
                    s, _ = _nota(E, i, C[i], ancla + do, l, nm, actores)
                else:
                    s, _ = _nota(E, i, ancla + dc, ancla + do, l, nm, actores)
                nota += s / len(muestras)
            if c.z < 0.16:
                nota -= 3
            if previo is not None:                                    # que el corte se note: ángulo o tamaño distintos
                pc, po, pl = previo
                giro = (Vector(pc) - Vector(po)).normalized().angle((c - o).normalized(), 0)
                tam = (l / (c - o).length) / (pl / (Vector(pc) - Vector(po)).length)
                if giro < math.radians(22) and 0.74 < tam < 1.35:
                    nota -= 4
            if mejor is None or nota > mejor[0] - 6:
                mal = max(_tapado(E, i, (Vector(E.cab[nm][i]) if t not in GRUPO else Vector(M[i])) + dc
                                  if t != "punch" else Vector(C[i]), nm) for i in (muestras[0], muestras[2]))
                nota -= 7 * mal
            if mejor is None or nota > mejor[0]:
                mejor = (nota, t, nm, dc, do, l)
    return mejor


# ------------------------------------------------------------------ cortes
def _cortes_nuevos(E, a, b, k, palabras):
    """k-1 cortes dentro de [a, b): repartidos, pegados a una palabra clave y fuera de los golpes."""
    fps, out = E.fps, []
    for q in range(1, k):
        ideal = a + (b - a) * q / k
        cand = [round(w * fps) - 1 for w in palabras]
        cand = [c for c in cand if abs(c - ideal) < 0.42 * fps and c - a > 0.62 * fps and b - c > 0.62 * fps]
        c = min(cand, key=lambda c: abs(c - ideal)) if cand else int(round(ideal))
        salta = [g["f"] - 1 for g in E.golpes if g["tipo"] == "salta" and abs(g["f"] - 1 - ideal) < 0.55 * fps]
        if salta:                                                     # el mejor corte: al despegar, ya en el plano abierto
            c = min(salta, key=lambda i: abs(i - ideal)) - 2
        for g in E.golpes if not salta else []:                       # el golpe se ve entero: se corta justo antes o después
            i = g["f"] - 1
            if -5 <= c - i <= 7:
                c = i - 6 if c <= i + 1 else i + 9
        if out and c - out[-1] < 0.55 * fps:
            continue
        if c - a > 0.5 * fps and b - c > 0.5 * fps:
            out.append(c)
    return out


def _al_pie(E, q, aj):
    """A ras de césped y pegado al balón, del lado de la bota que golpea y un poco por delante: (posición, objetivo, lente)."""
    b, d, k = Vector(q["punto"]), Vector((*q["rumbo"], 0.0)), E.talla[q["quien"]]
    s = Vector((-d.y, d.x, 0.0)) * q["lado"] * aj.get("lado", 1)
    g = aj.get("giro", 0.5)
    v = s * math.cos(g) + d * math.sin(g)
    return b + v * aj.get("dist", 1.45) * k + ARRIBA * 0.16 * k, b - d * 0.12 * k + ARRIBA * 0.17 * k, 30.0 * aj.get("lente", 1.0)


def planificar(sc, fps, n, vivo):
    """Lista de planos: [dict(a, b, tipo, quien, C, M, L)] con arrays por fotograma."""
    E = Escena(sc, fps, n, vivo)
    C, M, L = _lee_camaras(sc, fps, n)
    manual, esc = _de_la_escena("TOMAS")
    sorteo = random.Random(zlib.crc32(esc.encode()) + n)
    palabras = _palabras()
    planos = []
    impar = zlib.crc32(esc.encode()) % 2 == 1 and esc not in ("gancho", "cierre")
    for a, b in _tramos_de(sc, n):
        D = (b - a) / fps
        if manual is not None:
            trozos = []
            x = a
            for t0, t1, tipo, *resto in manual:
                i0, i1 = max(a, round(t0 * fps)), min(b, round(t1 * fps)) if t1 is not None else b
                if i1 <= i0:
                    continue
                if i0 > x:
                    trozos.append((x, i0, "base", None, {}))
                trozos.append((i0, i1, tipo, resto[0] if resto else None, resto[1] if len(resto) > 1 else {}))
                x = i1
            if x < b:
                trozos.append((x, b, "base", None, {}))
        else:
            k = 1 if D < 1.55 or not E.rigs else 2 if D < 2.75 else 3 if D < 4.2 else round(D / 1.3)
            cs = [a, *_cortes_nuevos(E, a, b, k, palabras), b]
            trozos = []
            for j, (x, y) in enumerate(zip(cs, cs[1:])):
                es_base = (j % 2 == 0) != (impar and len(cs) == 3)
                trozos.append((x, y, "base" if es_base else None, None, {}))
        junta = []
        for q in trozos:                                              # ni un destello: lo que no llega a 0,2 s se lo queda el de al lado
            if junta and min(q[1] - q[0], junta[-1][1] - junta[-1][0]) < 0.2 * fps:
                junta[-1] = (junta[-1][0], q[1], *max(junta[-1], q, key=lambda z: z[1] - z[0])[2:])
            else:
                junta.append(q)
        trozos = junta
        usados = [p["tipo"] for p in planos]
        for x, y, tipo, quien, aj in trozos:
            if tipo == "pie":                                         # el golpeo, de cerca
                q = next((q for q in vivo.get("toques") or [] if q["quien"] and x - 3 <= q["i"] < y and quien in (None, q["quien"])), None)
                if q:
                    c, o, l = _al_pie(E, q, aj)
                    planos.append(dict(a=x, b=y, tipo="pie", quien=q["quien"], C=np.tile(np.array(c), (y - x, 1)), M=np.tile(np.array(o), (y - x, 1)),
                                       L=np.full(y - x, l), nota=0, golpe=q["i"]))
                    usados.append("pie")
                    continue
                tipo = "base"
            previo = None
            if planos:
                p = planos[-1]
                previo = (p["C"][-1], p["M"][-1], p["L"][-1])
            if tipo != "base":
                ref = previo
                if ref is None or tipo is None and x == a:
                    ref = (C[min(n - 1, y)], M[min(n - 1, y)], L[min(n - 1, y)])
                m = _elige(E, x, y, C, M, L, ref, usados, sorteo, tipo, quien)
                if m is not None and (m[0] > 2.2 or tipo):
                    nota, t, nm, dc, do, l = m
                    H = _gauss(E.cab[nm][x:y], 2.2) if t not in GRUPO else M[x:y]
                    if t == "punch":
                        c = C[x:y].copy()
                    else:
                        H2 = _gauss(H, 4)                              # la cámara va más tranquila que la mirada
                        c = H2 + np.array(dc)
                    o = H + np.array(do)
                    planos.append(dict(a=x, b=y, tipo=t, quien=nm, C=c, M=o, L=np.full(y - x, l * aj.get("lente", 1.0)), nota=nota))
                    usados.append(t)
                    continue
            if planos and planos[-1]["tipo"] == "base" and planos[-1]["b"] == x and x != a:
                p = planos[-1]                                         # no había nada mejor: sigue el mismo plano
                p.update(b=y, C=np.concatenate([p["C"], C[x:y]]), M=np.concatenate([p["M"], M[x:y]]), L=np.concatenate([p["L"], L[x:y]]))
                continue
            planos.append(dict(a=x, b=y, tipo="base", quien=None, C=C[x:y].copy(), M=M[x:y].copy(), L=L[x:y].copy(), nota=0))
    return E, planos


# ------------------------------------------------------------------ operador: acercamiento, pulso, golpes y foco
def _pulso(n, fps, rng, frecs):
    t = np.arange(n) / fps
    return np.stack([sum(a * np.sin(2 * math.pi * f * rng.uniform(0.85, 1.15) * t + rng.uniform(0, 6.28)) for f, a in frecs) for _ in range(3)], axis=1)


def _recoloca(E, p):
    """Plano de la escena: si una cabeza que ya está en cuadro queda cortada por un lado, gira un poco y abre lo justo."""
    a, k = p["a"], p["b"] - p["a"]
    giro, abre = np.zeros(k), np.zeros(k)
    for j in range(k):
        i = a + j
        ej = _ejes(p["C"][j], p["M"][j])
        lo, hi = 0.035, 0.965
        for nm in E.rigs:
            q = _proy(p["C"][j], p["M"][j], p["L"][j], E.cab[nm][i], ej)
            if q is None:
                continue
            x, y, esc = q
            rx = E.R[nm] * esc * ALTO / ANCHO * 1.06
            if -0.10 < x < 1.10 and -0.05 < y < 1.05 and rx < 0.4:
                lo, hi = min(lo, x - rx), max(hi, x + rx)
        sobra_i, sobra_d = 0.035 - lo, hi - 0.965
        if sobra_i > 0 or sobra_d > 0:
            giro[j] = (max(0, sobra_d) - max(0, sobra_i)) * (0.5 if sobra_i > 0 and sobra_d > 0 else 0.62)
            abre[j] = max(0.0, sobra_i + sobra_d - abs(giro[j])) / 0.93
    if not giro.any() and not abre.any():
        return
    giro, abre = _gauss(np.clip(giro, -0.13, 0.13), 7), _gauss(np.clip(abre, 0, 0.18), 7)
    for j in range(k):
        f, r, _u = _ejes(p["C"][j], p["M"][j])
        d = float((Vector(p["M"][j]) - Vector(p["C"][j])).length)
        ancho = SENSOR * ANCHO / ALTO / p["L"][j] * d
        p["M"][j] = np.array(Vector(p["M"][j]) + r * giro[j] * ancho)
        p["L"][j] = p["L"][j] / (1 + abre[j])


FUERA = ("publico", "estadio", "decorado_v", "fx", "con_borde")


def _atrezo(sc):
    """Objetos de la escena que cuentan para encuadrar: ni fondo, ni efectos, ni cosas enormes."""
    fuera = {o for c in FUERA if (q := bpy.data.collections.get(c)) is not None and c != "con_borde" for o in q.all_objects}
    return [o for o in sc.objects if o.type in ("MESH", "FONT", "CURVE") and o not in fuera and not o.name.startswith(("fx", "cesped", "hierba"))
            and max(o.dimensions) < 3.2]


def _aprieta(E, p, cosas):
    """Plano de la escena con aire de sobra: se acerca hasta un 35 % y recentra, sin sacar nada de lo que se ve cerca de los personajes."""
    a, k = p["a"], p["b"] - p["a"]
    if k < 8 or not E.rigs:
        return
    x0, x1, y0, y1 = 1.0, 0.0, 1.0, 0.0
    for j in sorted({round(q * (k - 1) / 7) for q in range(8)}):
        i = a + j
        E.en(i)
        ej = _ejes(p["C"][j], p["M"][j])
        zs = []
        for nm in E.rigs:                                             # cabeza (con pelo) y pies de cada uno
            q = _proy(p["C"][j], p["M"][j], p["L"][j], E.cab[nm][i], ej)
            if q is None or not (-0.1 < q[0] < 1.1 and -0.1 < q[1] < 1.1):
                continue
            zs.append(float((Vector(E.cab[nm][i]) - Vector(p["C"][j])).dot(ej[0])))
        if not zs:
            return
        for o in cosas:
            if o.hide_render:
                continue
            m = o.evaluated_get(E.dg).matrix_world
            c = m.translation
            z = float((c - Vector(p["C"][j])).dot(ej[0]))
            if z < 0.3 or z > max(zs) + 1.6:
                continue
            q = _proy(p["C"][j], p["M"][j], p["L"][j], c, ej)
            if q is None or not (-0.02 < q[0] < 1.02 and -0.02 < q[1] < 1.02):
                continue
            for e in o.bound_box:
                w = _proy(p["C"][j], p["M"][j], p["L"][j], m @ Vector(e), ej)
                if w is not None:
                    x0, x1, y0, y1 = min(x0, w[0]), max(x1, w[0]), min(y0, w[1]), max(y1, w[1])
    x0, x1, y0, y1 = max(0.0, x0), min(1.0, x1), max(0.0, y0), min(1.0, y1)
    if x1 <= x0 or y1 <= y0:
        return
    z = min(0.93 / (x1 - x0), 0.66 / (y1 - y0), 1.35)
    if z < 1.04:
        return
    # en horizontal, centrado; en vertical, algo por encima del medio y con la cabeza por debajo del subtítulo (0,19)
    dx = (x0 + x1) / 2 - 0.5
    dy = (y0 - 0.5) + (0.5 - max(0.19, 0.47 - (y1 - y0) * z / 2)) / z
    tope = 0.5 * (1 - 1 / z) + 0.06                                   # que no se vaya a buscar cielo o césped de más
    dx, dy = max(-tope, min(tope, dx)), max(-tope, min(tope, dy))
    for j in range(k):
        f, r, u = _ejes(p["C"][j], p["M"][j])
        d = float((Vector(p["M"][j]) - Vector(p["C"][j])).length)
        alto = SENSOR / p["L"][j] * d
        p["M"][j] = np.array(Vector(p["M"][j]) + r * dx * alto * ANCHO / ALTO - u * dy * alto)
        p["L"][j] *= z
    p["aprieta"] = round(z, 2)


def aplicar(sc, fps, n, vivo):
    """Decide los planos, crea la cámara viva y la deja como única cámara de la escena. Devuelve los planos."""
    publico = _oculta_publico(True)
    try:
        E, planos = planificar(sc, fps, n, vivo)
        cosas = _atrezo(sc)
        for p in planos:
            if p["tipo"] == "base":
                p["C"], p["M"], p["L"] = p["C"].copy(), p["M"].copy(), p["L"].copy()
                _aprieta(E, p, cosas)
    finally:
        _oculta_publico(False, publico)
    _, esc = _de_la_escena("T")
    rng = random.Random(zlib.crc32(esc.encode()) + 7)
    C, M, L, foco, N = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros(n), np.zeros(n), np.zeros(n)
    giro = np.zeros(n)
    for j, p in enumerate(planos):
        a, b = p["a"], p["b"]
        k = b - a
        if p["tipo"] == "base":
            _recoloca(E, p)
        u = np.linspace(0, 1, k) if k > 1 else np.zeros(1)
        d = np.linalg.norm(p["C"] - p["M"], axis=1)
        # acercamiento lento si el plano no se mueve ya por su cuenta
        tam = p["L"] / d
        mueve = abs(tam[-1] / tam[0] - 1) + np.linalg.norm(p["C"][-1] - p["C"][0]) / d.mean()
        z = 1 + (0.075 if p["tipo"] != "base" else 0.05) * (3 * u ** 2 - 2 * u ** 3) * max(0.0, 1 - mueve / 0.25)
        if j % 3 == 2:
            z = z[::-1]                                                # uno de cada tres se aleja
        p["L"] = p["L"] * z
        # cámara en mano
        p["M"] = p["M"] + _pulso(k, fps, rng, ((0.33, 0.0055), (0.9, 0.0022), (2.1, 0.0009))) * d[:, None]
        p["C"] = p["C"] + _pulso(k, fps, rng, ((0.25, 0.0035), (0.7, 0.0016))) * d[:, None]
        giro[a:b] = _pulso(k, fps, rng, ((0.3, 0.0035), (1.1, 0.0012)))[:, 0]
        C[a:b], M[a:b], L[a:b] = p["C"], p["M"], p["L"]
    # entrada de golpe en el gancho: el vídeo arranca ya en movimiento
    if esc == "gancho" and planos:
        q = min(planos[0]["b"], int(0.42 * fps))
        u = np.arange(q) / q
        L[:q] *= 1 + 0.24 * (1 - u) ** 3 * np.cos(2.2 * u)
        giro[:q] += 0.035 * (1 - u) ** 3 * np.cos(9 * u)
    # golpes: sacudida que se apaga y tirón de zoom (si la escena no puso ya su temblor)
    hechos = _temblores(sc)
    for g in vivo["golpes"]:
        i0 = g["f"] - 1
        if g["tipo"] == "salta" or i0 >= n:
            continue
        nm = g["quien"]
        ej = _ejes(C[i0], M[i0])
        pr = _proy(C[i0], M[i0], L[i0], E.cab[nm][i0], ej)
        if pr is None or not (-0.1 < pr[0] < 1.1 and -0.1 < pr[1] < 1.1):
            continue
        fz = min(1.0, g["fuerza"] / 5.5)
        fin = next((p["b"] for p in planos if p["a"] <= i0 < p["b"]), n)
        for i in range(i0, min(fin, i0 + 14)):
            t = (i - i0) / fps
            L[i] *= 1 + 0.055 * fz * math.exp(-t / 0.11)
            if any(abs(i0 + 1 - h) < 8 for h in hechos):
                continue
            am = 0.013 * fz * math.exp(-t / 0.12) * np.linalg.norm(C[i] - M[i])
            M[i] += np.array([rng.uniform(-am, am), rng.uniform(-am, am) * 0.4, rng.uniform(-am, am) * 1.3])
            giro[i] += rng.uniform(-0.012, 0.012) * fz * math.exp(-t / 0.12)
    for p in planos:                                                  # la bota da al balón: la cámara, a su lado, lo nota
        if "golpe" in p:
            for i in range(p["golpe"] + 1, min(p["b"], p["golpe"] + 10)):
                t = (i - p["golpe"]) / fps
                am = 0.05 * math.exp(-t / 0.10)
                M[i] += np.array([rng.uniform(-am, am), rng.uniform(-am, am), rng.uniform(-am, am)])
                giro[i] += rng.uniform(-0.03, 0.03) * math.exp(-t / 0.10)
    # foco y diafragma por plano
    for p in planos:
        a, b = p["a"], p["b"]
        m = (a + b) // 2
        ej = _ejes(C[m], M[m])
        prof = {}
        for nm in E.rigs:
            pr = _proy(C[m], M[m], L[m], E.cab[nm][m], ej)
            if pr is not None and -0.05 < pr[0] < 1.05 and -0.05 < pr[1] < 1.05:
                prof[nm] = (float((Vector(E.cab[nm][m]) - Vector(C[m])).dot(ej[0])), pr)
        if p["quien"] in prof:
            q = p["quien"]
        elif prof:
            q = min(prof, key=lambda nm: abs(prof[nm][1][0] - 0.5) + 0.12 * prof[nm][0])
        else:
            q = None
        for i in range(a, b):
            e2 = _ejes(C[i], M[i])
            foco[i] = float((Vector(E.cab[q][i]) - Vector(C[i])).dot(e2[0])) if q else float(np.linalg.norm(M[i] - C[i]))
        foco[a:b] = np.maximum(0.4, _gauss(foco[a:b], 3))
        d, l = foco[m] * 1000, L[m]
        fondo = 0.36 if p["tipo"] in ("corto", "contra", "punch", "pie") else 0.26        # mm de desenfoque en el infinito
        nn = l * l / (fondo * d)
        for z, pr in prof.values():
            if pr[2] * 0.43 > 0.035 and z > 0.3:                       # caras que cuentan: nítidas
                nn = max(nn, l * l * abs(1 / d - 1 / (z * 1000)) / 0.045)
        N[a:b] = min(8.0, max(0.35, nn))
    cam = _camara_viva(sc, C, M, L, giro, foco, N, planos, n)
    print("planos:", [(p["a"] + 1, p["tipo"], p["quien"] or p.get("aprieta"), round(float(p["nota"]), 1)) for p in planos], flush=True)
    return dict(planos=planos, camara=cam, C=C, M=M, L=L)


def _temblores(sc):
    out = []
    for o in bpy.data.objects:
        if o.type == "CAMERA":
            fc = _curva(o, "delta_location", 0)
            if fc is not None:
                ks = [k.co.x for k in fc.keyframe_points if abs(k.co.y) > 0.002]
                out += [ks[0]] if ks else []
    return out


def _oculta_publico(si, antes=None):
    """El público no estorba para decidir la cámara y evaluarlo es lento: fuera mientras se planifica."""
    lc = bpy.context.view_layer.layer_collection.children.get("publico")
    if lc is None:
        return None
    if si:
        antes = lc.exclude
        lc.exclude = True
        return antes
    lc.exclude = bool(antes)
    return None


def _camara_viva(sc, C, M, L, giro, foco, N, planos, n):
    cortes = [p["a"] + 1 for p in planos[1:]]
    dat = bpy.data.cameras.new("camara_viva")
    cam = bpy.data.objects.new("camara_viva", dat)
    sc.collection.objects.link(cam)
    dat.sensor_width, dat.clip_start, dat.clip_end = SENSOR, 0.05, 2000
    cam.rotation_mode = "QUATERNION"
    qs, prev = np.zeros((n, 4)), None
    for i in range(n):
        f, r, u = _ejes(C[i], M[i])
        c, s = math.cos(giro[i]), math.sin(giro[i])
        r2, u2 = r * c + u * s, u * c - r * s
        q = Matrix((r2, u2, -f)).transposed().to_quaternion()
        if prev is not None and q.dot(prev) < 0:
            q.negate()
        prev = q
        qs[i] = q
    _escribe(cam, "location", C, cortes)
    _escribe(cam, "rotation_quaternion", qs, cortes)
    _escribe(dat, "lens", L, cortes)
    dat.dof.use_dof = True
    dat.dof.aperture_blades = 7
    dat.dof.focus_object = None
    for path, v in (("dof.focus_distance", foco), ("dof.aperture_fstop", N)):
        dat.keyframe_insert(path, frame=1)
        _vuelca(_curva(dat, path, 0), v, cortes)
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    for c in cortes:
        sc.timeline_markers.new(f"corte{c}", frame=int(c))
    sc.camera = cam
    return cam
