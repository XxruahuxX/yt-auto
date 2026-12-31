"""197 «¿Goles de Cristiano o goles que le metieron a Buffon?»: dos globos aerostáticos; cada gol los sube un poco.
Guion: guiones/197_cristiano_buffon.yaml (tiempos medidos con Whisper, ya con +0,15 s). Motor: duelo.py.
Buffon 971 = Parma 261 + Juventus 539 + PSG 25 + Italia 146. Cristiano 992 = Madrid 450 + (United 145 + Juventus 101 +
Sporting 5) + Portugal 146 + Al-Nassr 145."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

ROJO, AMBAR = (214, 26, 48), (226, 140, 0)
K = 0.0125                                    # metros por gol: 1.000 goles = 12,5 m
XC, XB = 1.75, -1.75                          # +x sale a la izquierda en cámara
SUELO = 0.25

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, smooth, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, lluvia, nubes, pelota
    from .famosos import CR7, manga_larga
    from .personaje import Personaje
    from .video_iberia import fiesta, numero
    from .video_maldicion import confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def buffon():
        p = Personaje("buffon", kit=(250, 190, 20), num="1", pelo="pinchos", pelo_col=(58, 38, 24), piel=(232, 184, 148),
                      ojos=(70, 90, 60), pantalon=(30, 30, 36), medias=(250, 190, 20), ribete=(30, 30, 36),
                      guantes=True).build()
        manga_larga(p)
        return _alto(p, 1.80)

    def cr7():
        return _alto(CR7("cr7"), 1.80)

    def _tela(nombre, a, b, gajos=16):
        """Envoltura del globo a gajos de dos colores."""
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=gajos * 4, ring_count=32)
        o = bpy.context.active_object
        o.name = nombre
        for v in o.data.vertices:                         # forma de pera: se estrecha hacia la boca
            if v.co.z < 0:
                k = 1 - 0.42 * (-v.co.z) ** 1.6
                v.co.x *= k
                v.co.y *= k
            ang = math.atan2(v.co.y, v.co.x) * gajos
            r = 1 + 0.025 * math.cos(ang)                 # gajos inflados
            v.co.x *= r
            v.co.y *= r
        o.data.materials.append(mat(nombre + "_a", srgb(*a), 0.45, coat=0.3))
        o.data.materials.append(mat(nombre + "_b", srgb(*b), 0.45, coat=0.3))
        for p in o.data.polygons:
            c = p.center
            p.material_index = int((math.atan2(c.y, c.x) + math.pi) / (2 * math.pi) * gajos) % 2
            if 0.12 < c.z < 0.3:
                p.material_index = 1
            p.use_smooth = True
        return o

    def globo(n, x, col, claves, base=0.0):
        """Globo con cesta; sube según claves [(t, goles)]. Devuelve (raíz, función de altura)."""
        root = _vacio("globo_" + n, (x, 0, 0))
        root["fisica"] = True

        def z(t):
            return SUELO + base + valor(claves, t) * K + 0.05 * math.sin(t * 2.1 + x)

        n_f = fr(claves[-1][0]) + 200
        for f in range(1, min(n_f, 260)):
            t = (f - 1) / FPS
            key(root, f, location=(x + 0.05 * math.sin(t * 1.3 + x), 0, z(t)),
                rotation_euler=(0.012 * math.sin(t * 1.7), 0.025 * math.sin(t * 1.9 + x), 0))
        mim, mim2 = mat("mimbre", srgb(176, 112, 52), 0.75), mat("mimbre2", srgb(128, 74, 32), 0.75)
        cuero = mat("cuero_" + n, srgb(*col), 0.4, coat=0.4)
        a, h = 0.62, 0.78
        _caja(n + "_suelo", (0, 0, 0.05), (2 * a, 2 * a, 0.1), mim2, root, bisel=0.03)
        for i in range(6):                                # tiras de mimbre alternas
            zz = 0.14 + i * 0.115
            m = mim if i % 2 else mim2
            for d, dims in (((0, a), (2 * a + .06, .07, .1)), ((0, -a), (2 * a + .06, .07, .1)),
                            ((a, 0), (.07, 2 * a + .06, .1)), ((-a, 0), (.07, 2 * a + .06, .1))):
                _caja(f"{n}_t{i}_{d}", (d[0], d[1], zz), dims, m, root, bisel=0.025)
        for d, dims in (((0, a), (2 * a + .16, .15, .11)), ((0, -a), (2 * a + .16, .15, .11)),
                        ((a, 0), (.15, 2 * a + .16, .11)), ((-a, 0), (.15, 2 * a + .16, .11))):
            _caja(f"{n}_borde_{d}", (d[0], d[1], h + 0.05), dims, cuero, root, bisel=0.05)
        cu = mat("cuerda", srgb(240, 225, 190), 0.8)
        for sx in (-1, 1):
            for sy in (-1, 1):
                _cilindro(f"{n}_c{sx}{sy}", (sx * a, sy * a, h), (sx * 0.62, sy * 0.62, 3.25), 0.018, cu, root, 8)
        tela = _tela("tela_" + n, col, (255, 246, 230))
        tela.parent = root
        tela.location, tela.scale = (0, 0, 4.75), (1.62, 1.62, 1.85)
        # quemador y llama que late mientras sube
        _cilindro(n + "_quem", (0, 0, 2.72), (0, 0, 2.86), 0.13, mat("metal_q", srgb(190, 195, 205), 0.25), root)
        ll = esfera(n + "_llama", (0, 0, 3.1), (0.12, 0.12, 0.3), mat("llama", srgb(255, 150, 30), 0.5, emit=5), root)
        for f in range(1, 240, 3):
            v = abs(z(f / FPS + .1) - z(f / FPS)) * 8
            s = 0.45 + min(1.0, v) + 0.25 * random.Random(f).random()
            key(ll, f, scale=(0.12 * s, 0.12 * s, 0.32 * s))
        return root, z

    def regla(tope=1000):
        """Torre graduada entre los dos globos, con placas cada 100."""
        r = _vacio("regla", (0, -1.1, 0))
        bl, az = mat("regla_b", srgb(250, 250, 252), 0.4), mat("regla_a", srgb(40, 60, 150), 0.4)
        for i in range(tope // 50 + 2):
            z0 = SUELO + 0.8 + i * 50 * K
            _caja(f"r{i}", (0, 0, z0 + 25 * K), (0.3, 0.3, 50 * K), az if i % 2 else bl, r)
        for v in range(0, tope + 1, 100):
            z0 = SUELO + 0.8 + v * K
            _caja(f"p{v}", (0, 0.2, z0), (0.98 if v < 1000 else 1.25, 0.08, 0.42), az if v < 1000 else
                  mat("placa_oro", srgb(255, 190, 20), 0.3, coat=0.5), r, bisel=0.05)
            numero(f"n{v}", str(v), (0, 0.27, z0), 0.36, bl if v < 1000 else az, parent=r)

    def mundo(regla_=True):
        degradado([(0.0, (120, 200, 120)), (0.49, (255, 236, 190)), (0.56, (150, 225, 235)), (0.7, (60, 165, 235)),
                   (1.0, (40, 95, 215))], 0.95)
        # prado, lomas y montañas
        ver = mat("prado", srgb(110, 200, 70), 0.85)
        _caja("prado", (0, -60, -0.1), (400, 260, 0.2), ver)
        rng = random.Random(4)
        for i in range(16):
            esfera(f"loma{i}", (rng.uniform(-45, 45), rng.uniform(-50, -16), -1.0), (rng.uniform(5, 10),
                   rng.uniform(4, 7), rng.uniform(1.6, 3.6)), mat(f"loma_m{i % 3}", srgb(*((90, 185, 70), (140, 210, 80),
                                                                                       (60, 160, 90))[i % 3]), 0.9))
        for i in range(11):
            x, h = -50 + i * 10 + rng.uniform(-3, 3), rng.uniform(9, 17)
            bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.8, depth=h, location=(x, -75 + rng.uniform(-6, 6), h / 2 - 1))
            o = bpy.context.active_object
            o.data.materials.append(mat(f"monte{i % 2}", srgb(*((110, 130, 200), (140, 150, 215))[i % 2]), 0.9))
            bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=h * 0.27, depth=h * 0.335,
                                            location=(x, o.location.y, h - 1 - h * 0.163))
            bpy.context.active_object.data.materials.append(mat("nieve", srgb(255, 255, 255), 0.8))
        tr, co = mat("tronco", srgb(120, 75, 40), 0.9), mat("copa", srgb(40, 140, 70), 0.9)
        t0 = _cilindro("arb_t", (0, 0, -50), (0, 0, -49), 0.14, tr)
        c0 = esfera("arb_c", (0, 0, -50), (0.7, 0.7, 0.9), co)
        for i in range(34):
            x, y = rng.uniform(-24, 24), rng.uniform(-34, -5)
            copia(t0, f"at{i}", (x, y, 0.4))
            copia(c0, f"ac{i}", (x, y, 1.5))
        nubes(26, ((-24, 24), (-34, -9), (4, 21)), 7)
        # globitos lejanos de colores
        cols = [(230, 60, 140), (60, 190, 160), (120, 80, 220), (255, 130, 40), (40, 120, 230)]
        for i in range(12):
            c = (rng.uniform(-19, 19), rng.uniform(-36, -15), rng.uniform(3, 20))
            s = rng.uniform(0.8, 1.4)
            esfera(f"gl{i}", c, (s, s, s * 1.15), mat(f"gl_m{i % 5}", srgb(*cols[i % 5]), 0.5))
            _caja(f"glc{i}", (c[0], c[1], c[2] - s * 1.65), (s * .4, s * .4, s * .3), mat("mimbre", srgb(176, 112, 52), .75))
        if regla_:
            regla()

    def subir(p, root):
        """El personaje va dentro de la cesta: se mueve con el globo."""
        p.root.parent = root
        p.place((0, -0.05, 0.1), math.pi, 1)
        p.reposo(1)

    def agarrado(p, t):
        """Manos en el borde de la cesta."""
        p.pose(fr(t), shoulders=((-0.75, 0.3), (-0.75, -0.3)), elbows=(-0.9, -0.9), lean=0.08)

    def bota(p, t0, t1, alto=0.13):
        fiesta(p, fr(t0), fr(t1), (0, -0.05, 0.1), math.pi, alto)

    def montar(sc, nombre, dur, ca, cb, regla_=True, base_a=0.0, base_b=0.0):
        e = Escena(sc, nombre, dur, ROJO, AMBAR, "METIÓ CRISTIANO", "LE METIERON A BUFFON")
        mundo(regla_)
        ga, za = globo("cr", XC, (225, 25, 45), ca, base_a)
        gb, zb = globo("bu", XB, (255, 176, 0), cb, base_b)
        a, b = cr7(), buffon()
        subir(a, ga)
        subir(b, gb)
        vida(a, dur, 11 + len(nombre))
        vida(b, dur, 57 + len(nombre))
        e.a, e.b, e.ga, e.gb = a, b, ga, gb
        e.sa = lambda t: Vector((XC, 0, za(t)))
        e.sb = lambda t: Vector((XB, 0, zb(t)))
        e.sm = lambda t: Vector((0, 0, (za(t) + zb(t)) / 2))
        return e

    # --- tomas (relativas a la cesta): primer plano, medio, contrapicado, picado y general
    def pp(t, s, lado=0.35):
        return dict(t=t, sigue=s, de=((lado, 3.5, 1.95), (lado * .6, 3.15, 1.95)), mira=((0, 0, 1.86), (0, 0, 1.9)), lente=39)

    def medio(t, s, lado=0.9, lente=30):
        return dict(t=t, sigue=s, de=((lado, 4.7, 1.9), (lado * .4, 4.2, 1.8)), mira=((0, 0, 1.55), (0, 0, 1.6)), lente=lente)

    def contra(t, s, lado=1.0):
        return dict(t=t, sigue=s, de=((lado, 4.6, -0.5), (lado * .5, 4.2, -0.3)), mira=((0, 0, 1.35), (0, 0, 1.3)), lente=27)

    def picado(t, s, lado=-1.2):
        return dict(t=t, sigue=s, de=((lado, 3.6, 4.0), (lado, 3.2, 3.7)), mira=((0, 0, 1.0), (0, 0, 1.0)), lente=25)

    def general(t, s, dz=2.2, d=11.5):
        return dict(t=t, sigue=s, de=((0.6, d, dz), (-0.3, d - .8, dz)), mira=((0, 0, 1.15), (0, 0, 1.15)), lente=30)

    # ------------------------------------------------------------------ escenas
    def s_gancho(sc, dur):
        e = montar(sc, "gancho", dur, [(0, 520), (0.9, 640), (dur, 760)], [(0, 600), (0.9, 630), (dur, 740)])
        a, b = e.a, e.b
        e.titulo("¿QUÉ ES MÁS?", "¿CR7 O BUFFON?")
        a.expresion(1, "grito")
        b.expresion(1, "sorpresa")
        bota(a, 0, 1.2, 0.2)
        jarras(a, fr(1.45))
        a.expresion(fr(1.4), "picaro")
        manos_cabeza(b, 1)
        manos_cabeza(b, fr(2.3))
        b.expresion(fr(2.4), "grito")
        brazos_arriba(b, fr(3.0), 1.7)
        lluvia(e.gb, (0, 0.45, 0.8), 1.9, 3.5, 12, 3)
        lluvia(e.ga, (0, 0.45, 0.8), 0.0, 1.8, 9, 4)
        e.chapa(1.4, 2.2, "CRISTIANO", e.ga, 0.5, ROJO)
        e.chapa(2.3, 3.0, "BUFFON", e.gb, 0.5, AMBAR)
        e.cifra(1.45, 2.2, "¿METIDOS?", "", "rojo", y=1130)
        e.cifra(2.95, 9, "¿ENCAJADOS?", "", "amarillo", y=1130)
        e.fx("golpe", t0=0.0, dur=0.35)
        e.planos([general(0, e.sm, 2.3, 11.0), medio(0.62, e.sm, 1.6, 20), pp(1.35, e.sa), pp(2.25, e.sb, -.35), contra(3.05, e.sb, -1)],
                 latigos=[1.35, 2.25], temblores=[(0.0, 8, 0.06)])
        return e

    def s_parma(sc, dur):
        e = montar(sc, "parma", dur, [(0, 0)], [(0, 0), (0.7, 0), (1.95, 261)])
        b, a = e.b, e.a
        e.marcador([(0, 0)], [(0, 0), (0.7, 0), (1.95, 261)])
        b.expresion(1, "neutral")
        agarrado(b, 0.2)
        b.expresion(fr(0.85), "sorpresa")
        b.cabeza(fr(0.9), 0, -0.25)
        brazos_arriba(b, fr(1.2), 1.6)
        b.expresion(fr(1.5), "grito")
        a.cabeza(fr(0.9), -0.5, 0.2)
        jarras(a, 1)
        lluvia(e.gb, (0, 0.45, 0.8), 0.45, 1.6, 12, 5)
        e.chapa(0.0, 0.75, "BUFFON", e.gb, 2.72, AMBAR)
        e.cifra(1.05, 9, "{}", "CON EL PARMA", "amarillo", [(1.05, 0), (1.75, 261)])
        e.planos([medio(0, e.sb, -1.0), dict(t=0.75, sigue=e.sb, de=((1.6, 5.6, 1.0), (1.0, 5.2, 0.9)), mira=((0, 0, 1.7), (0, 0, 1.7)), lente=26), pp(1.5, e.sb, .3)], latigos=[0.0], temblores=[(0.8, 8, 0.04)])
        return e

    def s_juve(sc, dur):
        c = [(0, 261), (0.6, 261), (2.35, 800)]
        e = montar(sc, "juve", dur, [(0, 0)], c)
        b = e.b
        e.marcador([(0, 0)], c)
        b.expresion(1, "sorpresa")
        agarrado(b, 0.1)
        b.expresion(fr(0.7), "grito")
        manos_cabeza(b, fr(0.95))
        manos_cabeza(b, fr(1.8))
        b.expresion(fr(2.2), "dolor")
        b.reposo(fr(2.35))
        b.expresion(fr(2.6), "triste")
        b.cabeza(fr(2.7), 0, -0.35)
        b.cabeza(fr(3.3), 0.25, 0)
        lluvia(e.gb, (0, 0.45, 0.8), 0.3, 2.0, 22, 6)
        gr = pelota("grande", 0.42)                          # el balón que le rebota en la cabeza en «ochocientos»
        gr.parent = e.gb
        for t, pos in ((2.05, (0.3, 2.2, 5.0)), (2.4, (0, 0.05, 2.72)), (2.65, (-0.9, 0.9, 3.5)), (3.1, (-2.2, 2.2, 0.5))):
            key(gr, fr(t), location=pos, rotation_euler=(t * 5, t * 3, 0))
        key(gr, 1, location=(0.3, 6, 14))
        e.cifra(0.85, 2.05, "+{}", "CON LA JUVENTUS", "amarillo", [(0.85, 0), (1.95, 539)])
        e.grito(2.4, 9, "¡800 JUSTOS!", "amarillo")
        e.fx("golpe", t0=2.4, dur=0.3)
        e.planos([picado(0, e.sb, 1.2), contra(0.85, e.sb, -1), general(1.55, e.sb, 1.7, 8.5), medio(2.1, e.sb, 0.5, 28), pp(2.95, e.sb, -.3)],
                 temblores=[(0.7, 10, 0.05), (2.4, 9, 0.08)])
        return e

    def s_italia(sc, dur):
        c = [(0, 800), (0.35, 800), (0.75, 825), (1.0, 825), (2.0, 971)]
        e = montar(sc, "italia", dur, [(0, 0)], c)
        b = e.b
        e.marcador([(0, 0)], c)
        b.expresion(1, "triste")
        agarrado(b, 0)
        b.expresion(fr(0.95), "sorpresa")
        brazos_arriba(b, fr(1.2), 1.6)
        b.expresion(fr(1.8), "grito")
        manos_cabeza(b, fr(2.1))
        manos_cabeza(b, fr(dur))
        lluvia(e.gb, (0, 0.45, 0.8), 0.2, 0.6, 4, 7)
        lluvia(e.gb, (0, 0.45, 0.8), 0.85, 1.8, 14, 8)
        e.cifra(0.35, 0.92, "+25", "EN EL PARÍS", "blanco")
        e.cifra(1.0, 1.78, "+{}", "CON ITALIA", "blanco", [(1.0, 0), (1.6, 146)])
        e.cifra(1.85, 9, "971", "LE METIERON A BUFFON", "amarillo")
        e.fx("golpe", t0=1.85, dur=0.3)
        e.planos([medio(0, e.sb, 1.0), picado(0.95, e.sb, -1.2), contra(1.4, e.sb, .9), general(1.85, e.sb, 1.2, 9.5), pp(2.55, e.sb, .3)],
                 temblores=[(1.85, 9, 0.06)])
        return e

    def s_madrid(sc, dur):
        c = [(0, 0), (1.3, 0), (2.75, 450)]
        e = montar(sc, "madrid", dur, c, [(0, 971)])
        a = e.a
        e.marcador(c, [(0, 971)])
        a.expresion(1, "picaro")
        jarras(a, 1)
        jarras(a, fr(0.8))
        a.cabeza(fr(0.5), -0.25, 0.45)
        a.mirar(fr(0.5), 0, 0.4)
        a.cabeza(fr(1.1), 0, 0)
        a.mirar(fr(1.1), 0, 0)
        a.expresion(fr(1.3), "grito")
        bota(a, 1.5, dur, 0.16)
        lluvia(e.ga, (0, 0.45, 0.8), 1.0, 2.6, 20, 9)
        e.chapa(0.1, 1.15, "CRISTIANO", e.ga, 2.72, ROJO)
        e.cifra(1.95, 9, "{}", "CON EL REAL MADRID", "rojo", [(1.95, 0), (2.7, 450)])
        e.planos([medio(0, e.sa, 1.0), dict(t=0.6, sigue=e.sa, de=((0.4, 4.2, 0.6), (0.4, 4.0, .6)), mira=((-1, -1, 4.5), (-1.2, -1, 6)), lente=22),
                  pp(1.15, e.sa, .3), contra(1.8, e.sa, -1), medio(2.6, e.sa, -.8)], latigos=[0.0], temblores=[(1.4, 8, .05)])
        return e

    def s_clubes(sc, dur):
        c = [(0, 450), (0.1, 450), (0.7, 595), (0.8, 595), (1.2, 696), (1.3, 696), (1.6, 701)]
        e = montar(sc, "clubes", dur, c, [(0, 971)])
        a, b = e.a, e.b
        e.marcador(c, [(0, 971)])
        a.expresion(1, "grito")
        bota(a, 0, 1.3, 0.18)
        jarras(a, fr(1.6))
        a.expresion(fr(1.65), "picaro")
        a.expresion(fr(2.3), "feliz")
        b.expresion(1, "sorpresa")
        lluvia(e.ga, (0, 0.45, 0.8), 0.0, 1.5, 20, 10)
        e.cifra(0.15, 0.75, "+145", "MANCHESTER UNITED", "blanco")
        e.cifra(0.8, 1.22, "+101", "JUVENTUS", "blanco")
        e.cifra(1.27, 1.75, "+5", "SPORTING", "blanco")
        e.cifra(1.8, 9, "+251", "ENTRE LOS TRES", "rojo")
        e.planos([contra(0, e.sa, 1), picado(0.75, e.sa, 1.1), medio(1.25, e.sa, -.9), pp(1.8, e.sa, .3), general(2.4, e.sm, 1.0, 13)],
                 temblores=[(0.1, 8, .05)])
        return e

    def s_raro(sc, dur):
        c = [(0, 701), (2.0, 701), (3.2, 847)]
        e = montar(sc, "raro", dur, c, [(0, 971)])
        a, b = e.a, e.b
        e.marcador(c, [(0, 971)])
        a.expresion(1, "picaro")
        jarras(a, 1)
        jarras(a, fr(1.3))
        a.cabeza(fr(0.9), 0.0, 0.0, 0.12)
        a.expresion(fr(2.0), "grito")
        bota(a, 2.0, 3.4, 0.16)
        a.reposo(fr(5.3))
        a.expresion(fr(5.4), "sorpresa")
        a.cabeza(fr(5.4), -0.55, 0.1)
        b.expresion(1, "neutral")
        agarrado(b, 0)
        agarrado(b, 3.9)
        b.expresion(fr(4.2), "triste")
        b.expresion(fr(5.2), "sorpresa")
        manos_cabeza(b, fr(5.4))
        manos_cabeza(b, fr(dur))
        lluvia(e.ga, (0, 0.45, 0.8), 1.8, 3.1, 12, 12)
        lluvia(e.gb, (0, 0.45, 0.8), 4.3, 5.6, 12, 13)
        e.chapa(1.5, 2.2, "PORTUGAL", e.ga, 2.72, ROJO)
        e.chapa(3.75, 5.1, "CON ITALIA", e.gb, 2.72, AMBAR)
        e.cifra(2.2, 3.6, "{}", "METIÓ CON PORTUGAL", "rojo", [(2.2, 0), (3.0, 146)])
        e.cifra(5.15, 5.85, "{}", "LE METIERON CON ITALIA", "amarillo", [(5.15, 0), (5.6, 146)])
        e.cifra(5.9, 9, "146 = 146", "¡LOS MISMOS!", "amarillo")
        e.fx("golpe", t0=5.9, dur=0.3)
        cara = dict(t=0, sigue=e.sa, de=((0.2, 3.6, 1.9), (0.1, 2.5, 1.9)), mira=((0, 0, 1.75), (0, 0, 1.82)), lente=42)
        e.planos([cara, medio(1.4, e.sa, 1.0), contra(2.2, e.sa, -1), pp(3.0, e.sa, -.3), medio(3.65, e.sb, -1), pp(4.5, e.sb, .3),
                  contra(5.15, e.sb, 1), general(5.9, e.sm, 1.2, 11)], latigos=[1.4, 3.65], temblores=[(2.2, 8, .05), (5.9, 8, .06)])
        return e

    def s_chilena(sc, dur):
        """Sobre una nube: chilena de Cristiano; el balón le pasa a Buffon por al lado."""
        e = Escena(sc, "chilena", dur, ROJO, AMBAR, "METIÓ CRISTIANO", "LE METIERON A BUFFON")
        mundo(False)
        e.marcador([(0, 847)], [(0, 971)])
        z0 = 9.0
        gb, zb = globo("bu", -1.9, (255, 176, 0), [(0, (z0 - .4) / K)])
        b = buffon()
        subir(b, gb)
        m = mat("nube_m", srgb(255, 250, 245), 0.9, emit=0.25)
        for i, (x, y, r) in enumerate(((0, 0, 1.2), (-1.0, .2, .9), (1.1, -.1, .95), (.4, .6, .9), (-.5, -.6, .9), (1.9, 0, .6), (-1.7, 0, .55))):
            esfera(f"cama{i}", (1.5 + x, y, z0 - .55), (r, r, .55), m)
        a = cr7()
        c = Vector((1.5, 0, z0 - .05))
        ya = -math.pi / 2                                       # de lado: la chilena se lee en silueta
        toque = fr(1.5)

        def aire(f, z, rx, k):
            key(a.root, f, location=c + Vector((0, 0, z)), rotation_euler=(rx, 0, ya))
            a.pose(f, hips=(-0.35 - 1.35 * k, -1.35 + 1.0 * k), knees=(0.25, 0.9), shoulders=((0.5, 1.0), (0.5, -1.0)),
                   elbows=(-0.4, -0.4))
        a.place(tuple(c), ya, 1)
        a.reposo(1)
        a.expresion(1, "enfadado")
        a.pose(fr(0.75), hips=(-.4, -.4), knees=(.9, .9), shoulders=((.5, .3), (.5, -.3)), lean=.3, pelvis_z=-.1)
        key(a.root, fr(0.78), location=c, rotation_euler=(0, 0, ya))
        aire(fr(1.05), 0.75, -0.7, 0.0)
        aire(toque - 3, 1.15, -1.25, 0.3)
        aire(toque, 1.2, -1.45, 1.0)
        aire(toque + 6, 1.05, -1.55, 0.9)
        key(a.root, fr(2.15), location=c + Vector((0, 0, .3)), rotation_euler=(-1.5, 0, ya))
        a.expresion(fr(1.2), "grito")
        vida(b, dur, 5)
        b.expresion(1, "neutral")
        agarrado(b, 0)
        b.cabeza(1, 0.6, 0)
        b.expresion(fr(1.4), "sorpresa")
        manos_cabeza(b, fr(1.85))
        b.expresion(fr(1.9), "grito")
        sc.frame_set(toque)
        bpy.context.view_layer.update()
        bota_ = bpy.data.objects["cr7_botaL"].matrix_world.translation.copy()
        pt = bota_ + Vector((0, 0, 0.18))
        bl = pelota("chut", 0.19)
        for f in range(1, fr(dur) + 1):
            if f <= toque:
                u = f / toque
                pos = (pt + Vector((-3.2, 2.2, 0.8))).lerp(pt, u) + Vector((0, 0, 5 * u * (1 - u)))
            else:
                u = (f - toque) / 8
                pos = pt.lerp(Vector((-2.75, 1.5, z0 + 1.75)), u)
            key(bl, f, location=pos, rotation_euler=(f * .5, f * .3, 0))
        e.cifra(0.42, 1.02, "9", "SE LOS METIÓ ÉL", "rojo")
        e.grito(1.52, 9, "¡CHILENA!", "amarillo", 1130)
        e.fx("destello", t0=1.5, dur=0.16)
        e.fx("golpe", t0=1.5, dur=0.35)
        sg = None
        e.planos([dict(t=0, sigue=sg, de=((0.6, 7.6, z0 + 1.9), (0.3, 7.0, z0 + 1.8)), mira=((-.1, 0, z0 + 1.1),) * 2, lente=27),
                  dict(t=0.85, sigue=sg, de=((2.7, 7.4, z0 + .5), (2.5, 6.9, z0 + .6)), mira=((2.15, 0, z0 + .8), (2.15, 0, z0 + .9)), lente=30),
                  dict(t=1.62, sigue=sg, de=((-1.6, 3.6, z0 + 1.7), (-1.8, 3.2, z0 + 1.6)), mira=((-1.9, 0, z0 + 1.35),) * 2, lente=36)],
                 temblores=[(1.5, 9, .09)])
        return e

    def s_cierre(sc, dur):
        c = [(0, 847), (2.3, 847), (3.75, 992)]
        ex = [(0, 0), (2.9, 0), (4.0, 62)]                      # al ganar, su globo da un último tirón (solo visual)
        e = montar(sc, "cierre", dur, [(t, valor(c, t) + valor(ex, t)) for t in [i / 12 for i in range(int(dur * 12) + 2)]], [(0, 971)])
        a, b = e.a, e.b
        e.marcador(c, [(0, 971)])
        b.expresion(1, "picaro")
        jarras(b, 1)
        jarras(b, fr(2.4))
        b.expresion(fr(3.0), "sorpresa")
        b.cabeza(fr(2.8), 0.55, -0.2)
        b.cabeza(fr(3.7), 0.55, 0.3)
        manos_cabeza(b, fr(3.6))
        manos_cabeza(b, fr(4.4))
        b.expresion(fr(4.5), "triste")
        a.expresion(1, "enfadado")
        a.expresion(fr(2.35), "grito")
        bota(a, 2.4, dur + .3, 0.2)
        lluvia(e.ga, (0, 0.45, 0.8), 2.1, 3.6, 22, 15)
        confeti_desde((0, 0, e.sa(4.2).z), 4.0, 5.0, 160, fr(3.5), fr(dur) + 24, 21)
        e.chapa(0.1, 0.75, "BUFFON", e.gb, 2.72, AMBAR)
        e.chapa(2.35, 2.9, "CRISTIANO", e.ga, 0.5, ROJO)
        e.cifra(0.8, 2.25, "971", "LE METIERON A BUFFON", "amarillo")
        e.cifra(3.35, 9, "{}", "METIÓ CRISTIANO", "rojo", [(3.35, 847), (3.75, 992)])
        e.fx("golpe", t0=3.75, dur=0.35)
        e.planos([medio(0, e.sb, -1), pp(1.2, e.sb, .3), pp(2.3, e.sa, -.3), contra(2.95, e.sa, 1), general(3.55, e.sm, 1.4, 11.5),
                  medio(4.7, e.sa, -.8), general(5.35, e.sm, 1.9, 10.5)], latigos=[0.0, 2.3], temblores=[(3.7, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
