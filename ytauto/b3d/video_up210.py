"""210 «Quién lo ganó todo»: plaza del sol en una isla; cinco columnas suben con cada trofeo ganado y la que falta decide el castigo.
Guion: guiones/210_quien_lo_gano_todo.yaml. Motor: duelo.py.
Mundial, Champions, título continental, Balón de Oro y oro olímpico. Zidane y Ronaldinho 4; Di María 4 (sin Balón de Oro); Messi 5."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr

ROJ, AZU, VER, CEL = (205, 26, 48), (40, 70, 190), (16, 140, 80), (40, 130, 215)
YC, AL = -2.3, 2.75                            # columnas: distancia y altura arriba
XS = (2.1, 1.05, 0.0, -1.05, -2.1)            # mundial, champions, continental, balón, olímpico (+x sale a la izquierda)

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes
    from .famosos import CR7, MESSI, RONALDINHO, ZIDANE, rayas
    from .personaje import Personaje
    from .video_bernabeu import copa_europa
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde, copa_euro, copa_mundo
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza
    from .video_up208 import balon_oro

    def dimaria(n="dimaria", sombra=False):
        p = Personaje(n, kit=(245, 245, 250), num="11", pelo="raya", pelo_col=(30, 22, 18), piel=(226, 176, 140), ojos=(60, 40, 26),
                      pantalon=(22, 22, 30), medias=(245, 245, 250), ribete=(120, 185, 235)).build()
        rayas(p, (245, 245, 250), (120, 185, 235), n=15)
        return p

    def silueta():
        """El compañero misterioso: Messi todo en sombra."""
        p = MESSI("sombra")
        ne = mat("negro_s", srgb(16, 16, 26), .7)
        pila = [p.root]
        while pila:
            o = pila.pop()
            pila += list(o.children)
            if hasattr(o.data, "materials"):
                for i in range(len(o.material_slots)):
                    o.material_slots[i].material = ne
        return p

    def medalla(n, rgb=(255, 190, 40)):
        e = _vacio(n, (0, 0, 0))
        m = mat(f"med{rgb}", srgb(*rgb), .22, coat=.7)
        _cilindro(n + "d", (0, -.04, .27), (0, .04, .27), .25, m, e, 32)
        _cilindro(n + "a", (0, .03, .27), (0, .055, .27), .18, mat(f"med2{rgb}", srgb(*[int(c * .8) for c in rgb]), .3, coat=.5), e, 32)
        for s, c in ((-1, (40, 110, 220)), (1, (220, 40, 60))):
            _caja(f"{n}c{s}", (s * .13, 0, .7), (.13, .025, .5), mat(f"cinta{s}", srgb(*c), .7), e).rotation_euler = (0, s * .35, 0)
        return e

    def mundo(dur):
        degradado([(0.0, (30, 170, 190)), (0.45, (120, 224, 226)), (0.5, (255, 246, 220)), (0.62, (130, 214, 236)), (1.0, (30, 130, 210))], 1.0)
        ag = mat("laguna", srgb(30, 180, 196), .08, coat=1.0)
        _caja("laguna", (0, -20, -1.6), (120, 120, .2), ag)
        ar, ar2 = mat("arena", srgb(246, 214, 150), .95), mat("arena2", srgb(230, 190, 120), .95)
        _torno("isla", [(0, -.02), (9, -.02), (10.2, -.5), (11, -1.8)], ar, 64)
        _torno("borde", [(4.0, -.03), (4.0, .1), (4.3, .1), (4.3, -.03)], ar2, 64)
        # sol pintado en el suelo
        ro, am, na = mat("sol_r", srgb(224, 60, 40), .7), mat("sol_a", srgb(255, 200, 50), .7), mat("sol_n", srgb(246, 130, 40), .7)
        for i, (r, m) in enumerate(((3.95, ro), (2.3, am), (1.9, na), (1.45, am), (1.0, ro))):
            _cilindro(f"sol{i}", (0, 0, -.05), (0, 0, .004 + i * .004), r, m, None, 64)
        for k in range(16):
            a = 2 * math.pi * k / 16
            me = bpy.data.meshes.new(f"rayo{k}")
            me.from_pydata([(2.25 * math.cos(a - .17), 2.25 * math.sin(a - .17), .012), (2.25 * math.cos(a + .17), 2.25 * math.sin(a + .17), .012),
                            (3.75 * math.cos(a), 3.75 * math.sin(a), .012)], [], [(0, 1, 2)])
            me.materials.append(am)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"rayo{k}", me))
        rng = random.Random(4)
        tr = mat("tronco", srgb(150, 100, 60), .9)
        ho = [mat(f"hoja{i}", srgb(*c), .7) for i, c in enumerate(((40, 160, 80), (70, 190, 90), (24, 130, 74)))]
        for i in range(11):
            a = math.pi + math.pi * (i + .5) / 11
            r = rng.uniform(6.6, 8.6)
            x, y, h = r * math.cos(a), r * math.sin(a), rng.uniform(3.0, 5.2)
            for k in range(6):
                _cilindro(f"tr{i}{k}", (x + .05 * k * k * .3, y, h * k / 6 - .1), (x + .05 * (k + 1) ** 2 * .3, y, h * (k + 1) / 6), .17 - .015 * k, tr, None, 12)
            c = _vacio(f"copa{i}", (x + .54, y, h))
            for f in range(1, fr(dur) + 12, 12):
                key(c, f, rotation_euler=(.05 * math.sin(f * .06 + i), .06 * math.sin(f * .05 + i * 2), 0))
            for k in range(9):
                b = 2 * math.pi * k / 9
                for j in range(4):
                    d = .3 + j * .42
                    o = esfera(f"ho{i}{k}{j}", (d * math.cos(b), d * math.sin(b), .22 - .13 * j * j + .1 * j), (.34, .15, .05), ho[k % 3], c, 8)
                    o.rotation_euler = (0, .25 * j, b)
        for i in range(16):
            a = rng.uniform(0, 6.28)
            esfera(f"roca{i}", (9.6 * math.cos(a), 9.6 * math.sin(a), -.6), (rng.uniform(.4, 1),) * 3, mat("roca", srgb(196, 160, 120), .9), seg=10)
        for i in range(8):                                  # islotes lejanos
            x = -34 + i * 9.6
            esfera(f"islote{i}", (x, -46 - (i % 3) * 5, -2.4), (5 + i % 3, 4, 4 + (i * 3) % 5), ho[i % 3], seg=20)
        nubes(16, ((-34, 34), (-44, -24), (5, 16)), 3, (255, 255, 255), (1.4, 3.2))

    NOM = ("MUNDIAL", "CHAMPIONS", "CONTINENTE", "BALÓN ORO", "OLÍMPICO")

    def columnas(dur, sube, falta=None, t_falta=1.0, bronce=None):
        """`sube`: {columna: segundo en que gana ese trofeo} (negativo: ya lo tiene). La que falta se queda abajo con una cruz roja."""
        pi, pi2, na = mat("piedra", srgb(244, 226, 190), .8), mat("piedra2", srgb(226, 200, 156), .85), mat("greca", srgb(236, 110, 40), .7)
        out = []
        for i, x in enumerate(XS):
            e = _vacio(f"colu{i}", (x, YC, 0))
            _cilindro(f"cu{i}", (0, 0, -3.2), (0, 0, 0), .4, pi, e, 28)
            _cilindro(f"cc{i}", (0, 0, -.14), (0, 0, 0), .47, pi2, e, 28)
            for k in range(6):
                _cilindro(f"cg{i}{k}", (0, 0, -.62 - k * .52), (0, 0, -.5 - k * .52), .415, na, e, 28)
            _caja(f"ct{i}", (0, .43, -.33), (.9, .06, .24), mat("cartela", srgb(40, 50, 100), .5), e, bisel=.03)
            o = numero(f"cn{i}", NOM[i], (0, 0, 0), .125, mat("cart_t", srgb(255, 240, 200), .4))
            o.parent = e
            o.location = (0, .47, -.33)
            t = sube.get(i)
            if t is None:
                e.location.z = .5
            elif t < 0:
                e.location.z = AL
            else:
                for q, z in ((0, .5), (t - .12, .5), (t + .12, AL + .25), (t + .22, AL)):
                    key(e, fr(q), location=(x, YC, z))
            if t is not None:
                tr = (lambda: copa_mundo("t0", (0, 0, 0), 1.15), lambda: copa_europa("t1", (0, 0, 0), 1.2), lambda: copa_euro("t2", (0, 0, 0), 1.2),
                      lambda: balon_oro("t3", .33), lambda: medalla("t4"))[i]()
                tr.parent = e
                tr.location = (0, 0, .33 * .85 if i == 3 else 0)
                b = tr.scale[0]
                for f in range(1, fr(dur) + 10, 10):
                    key(tr, f, rotation_euler=(0, 0, .5 * math.sin(f * .05 + i)))
                if t >= 0:
                    for f, s in ((fr(t) - 4, .001), (fr(t) - 3, .001), (fr(t) + 3, 1.35), (fr(t) + 7, 1)):
                        key(tr, f, scale=(s * b,) * 3)
            out.append(e)
        if falta is not None:
            r = mat("cruz", srgb(230, 24, 40), .5, emit=.3)
            c = _vacio("cruz", (XS[falta], YC + .1, 1.35))
            for s in (-1, 1):
                _caja(f"cruz{s}", (0, 0, 0), (1.15, .16, .24), r, c, bisel=.04).rotation_euler = (0, s * math.pi / 4, 0)
            for q, s in ((0, .001), (t_falta - .03, .001), (t_falta + .12, 1.4), (t_falta + .24, 1)):
                key(c, fr(q), scale=(s,) * 3)
        if bronce is not None:
            m = medalla("bronce", (206, 120, 60))
            for q, z in ((0, -30), (bronce - .3, 6), (bronce, .5), (bronce + .1, .75), (bronce + .2, .5)):
                key(m, fr(q), location=(XS[4], YC, z), scale=(1.5,) * 3)
        return out

    def montar(sc, nombre, dur, sube, **kw):
        e = Escena(sc, nombre, dur, ROJ, AZU, "A", "B")
        e.meta["marcador"] = None
        mundo(dur)
        e.cols = columnas(dur, sube, **kw)
        return e

    def pon(f, h, x, y, dur, sem, giro=0.0):
        p = _alto(f(), h)
        p.root["fisica"] = True
        p.reposo(1)
        key(p.root, 1, location=(x, y, 0), rotation_euler=(0, 0, math.pi + giro))
        vida(p, dur, sem)
        p.q = Vector((x, y, 0))
        p.pos = lambda t: p.q
        return p

    # --- tomas
    def pp(t, p, lado=.35, sube_=.13):
        return dict(t=t, sigue=p.pos, de=((lado, 3.5, 1.65), (lado * .5, 2.95, 1.6)), mira=((0, 0, 1.38 + sube_), (0, 0, 1.4 + sube_)), lente=38)

    def medio(t, p, lado=.7, d=5.2):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.3), (lado * .5, d - .6, 1.25)), mira=((0, 0, 1.35), (0, 0, 1.35)), lente=30)

    def bajo(t, p, lado=.9):
        """Contrapicado: jugador y trofeos detrás."""
        return dict(t=t, sigue=p.pos, de=((lado, 4.2, .4), (lado * .8, 3.9, .45)), mira=((0, 0, 1.5), (0, 0, 1.55)), lente=25)

    def general(t, d=7.6, lado=.7, z=1.9, alto=1.6):
        c = Vector((0, -.6, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, z), (lado * .4, d - .8, z)), mira=((0, 0, alto), (0, 0, alto)), lente=27)

    def col(t, i, lado=.9, d=3.8, z=2.9, alto=2.75):
        c = Vector((XS[i], YC, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, z), (lado * .5, d - .6, z)), mira=((0, 0, alto), (0, 0, alto)), lente=32)

    def s_gancho(sc, dur):
        """Cristiano 1,35 · Zidane 2,19 · Ronaldinho 3,01."""
        e = montar(sc, "gancho", dur, {i: .12 + i * .13 for i in range(5)})
        c, z, r = pon(lambda: CR7("cr7"), 1.84, 1.3, .2, dur, 3), pon(lambda: ZIDANE("zz"), 1.84, 0, .5, dur, 9), pon(lambda: RONALDINHO("ro"), 1.8, -1.3, .2, dur, 15)
        c.expresion(1, "grito")
        z.expresion(1, "enfadado")
        r.expresion(1, "feliz")
        brazos_arriba(r, fr(.3), .8)
        jarras(c, fr(1.3))
        r.expresion(fr(3.0), "grito")
        e.titulo("¿QUIÉN LO", "GANÓ TODO?")
        e.chapa(1.32, 2.1, "CRISTIANO", c.root, 2.45, ROJ)
        e.chapa(2.17, 2.9, "ZIDANE", z.root, 2.45, AZU)
        e.chapa(2.98, 9, "RONALDINHO", r.root, 2.45, VER)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, 7.8), pp(1.3, c, .3, .34), pp(2.14, z, .3, .34), pp(2.95, r, -.3, .34)], latigos=[1.3, 2.14, 2.95], temblores=[(.1, 20, .05)])
        return e

    def s_cris(sc, dur):
        """Champions .85 · Eurocopa 1,51 · Balón 2,13 · Mundial 3,15 · fuera 3,53. Un muelle lo manda por los aires."""
        e = montar(sc, "cris", dur, {1: .9, 2: 1.55, 3: 2.2}, falta=0, t_falta=3.15)
        c = pon(lambda: CR7("cr7"), 1.84, 0, 0, dur, 3)
        c.expresion(1, "enfadado")
        c.expresion(fr(.9), "grito")
        c.expresion(fr(2.3), "feliz")
        c.expresion(fr(3.05), "sorpresa")
        c.expresion(fr(3.5), "grito")
        jarras(c, fr(2.4))
        t0 = 3.53
        m = mat("muelle", srgb(220, 40, 50), .35, coat=.5)
        mu = _vacio("muelle", (0, 0, -3.2))
        _cilindro("mu_t", (0, 0, 2.9), (0, 0, 3.1), .6, mat("tapa_m", srgb(255, 210, 60), .4), mu, 32)
        for k in range(12):
            _torno(f"mu{k}", [(.36, k * .24), (.45, k * .24 + .06), (.36, k * .24 + .12)], m, 24, (0, 0, 0), mu)
        for q, z in ((0, -3.2), (t0 - .02, -3.2), (t0 + .13, -.7), (t0 + .24, -1.3), (t0 + .34, -1.0)):
            key(mu, fr(q), location=(0, 0, z))
        for k in range(0, 22):
            u = k / FPS
            key(c.root, fr(t0) + k, location=(0, 0, 13 * u - 2.2 * u * u), rotation_euler=(0, 1.6 * u, math.pi + 5 * u))
        c.pose(fr(t0) + 4, shoulders=((-.3, 2.6), (-.3, -2.6)), elbows=(-.2, -.2), hips=(-.4, .3), knees=(.6, .5))
        e.chapa(.1, .8, "CRISTIANO", c.root, 2.45, ROJ)
        e.cifra(.88, 1.5, "CHAMPIONS", "", "blanco", y=1130)
        e.cifra(1.53, 2.1, "EUROCOPA", "", "blanco", y=1130)
        e.cifra(2.15, 2.72, "BALÓN DE ORO", "", "amarillo", y=1130)
        e.cifra(2.76, 3.5, "¿Y EL MUNDIAL?", "", "rojo", y=1130)
        e.cifra(3.53, 9, "¡FUERA!", "", "rojo", y=1130)
        q0 = Vector((0, 0, 0))
        e.planos([pp(0, c, .3, .34), bajo(.8, c, -.9), col(1.45, 2, 1.0), pp(2.12, c, -.3), col(2.8, 0, -.8, 3.8, 2.0, 1.6),
                  dict(t=3.42, sigue=lambda _: q0, de=((.9, 6.8, 1.0), (.7, 6.6, 1.0)), mira=((0, 0, 1.5), (0, 0, 2.4)), lente=26)],
                 latigos=[0], temblores=[(.9, 5, .04), (1.55, 5, .04), (2.2, 5, .04), (3.53, 10, .08)])
        return e

    def s_zidane(sc, dur):
        """cuatro .75 · falta 1,43 · oro olímpico 1,85. Se abre un agujero a sus pies."""
        e = montar(sc, "zidane", dur, {0: .3, 1: .42, 2: .54, 3: .66}, falta=4, t_falta=1.8)
        z = pon(lambda: ZIDANE("zz"), 1.84, 0, 0, dur, 9)
        z.expresion(1, "feliz")
        z.expresion(fr(1.5), "sorpresa")
        z.expresion(fr(2.0), "grito")
        ag = _cilindro("agujero", (0, 0, 0), (0, 0, .026), 1.0, mat("hoyo", srgb(24, 14, 20), 1), None, 48)
        l0 = ag.scale.copy()
        for q, s in ((0, .001), (1.92, .001), (2.02, 1)):
            key(ag, fr(q), scale=(l0.x * s, l0.y * s, l0.z))
        for k in range(0, 18):
            u = k / FPS
            key(z.root, fr(2.02) + k, location=(0, 0, -5.5 * u * u))
        z.pose(fr(2.05), shoulders=((-.3, 2.7), (-.3, -2.7)), elbows=(-.2, -.2))
        e.chapa(.1, .7, "ZIDANE", z.root, 2.45, AZU)
        e.cifra(.73, 1.4, "4", "DE 5 TROFEOS", "amarillo", y=1130)
        e.cifra(1.78, 9, "SIN ORO", "OLÍMPICO", "rojo", y=1130)
        e.planos([bajo(0, z, .9), pp(.72, z, -.3), col(1.38, 4, .8, 3.8, 2.0, 1.6), general(1.88, 6.6, -.6, 2.6, 1.2)], latigos=[0], temblores=[(.3, 14, .04), (2.0, 8, .05)])
        return e

    def s_dinho(sc, dur):
        """también cuatro 1,17 · Juegos 2,11 · bronce 2,73. Una bola de piedra lo persigue."""
        e = montar(sc, "dinho", dur, {0: .55, 1: .7, 2: .85, 3: 1.0}, falta=None, bronce=2.7)
        r = pon(lambda: RONALDINHO("ro"), 1.8, 0, 0, dur, 15)
        r.expresion(1, "feliz")
        r.expresion(fr(1.6), "picaro")
        r.expresion(fr(2.68), "grito")
        brazos_arriba(r, fr(1.0), .6)
        t0 = 2.72
        for k in range(0, int((dur - t0) * FPS) + 5, 2):
            y = 5.2 * k / FPS
            r.zancada(fr(t0) + k, k * .28, amp=1.3, inclina=.2)
            key(r.root, fr(t0) + k, location=(0, y, 0), rotation_euler=(0, 0, math.pi))
        r.pos = lambda t: Vector((0, 5.2 * max(0, t - t0), 0))
        bo = _vacio("bolon", (0, 0, -20))
        esfera("bolon_e", (0, 0, 0), (1.05,) * 3, mat("piedra_b", srgb(214, 196, 166), .85), bo, 40)
        for ax in range(3):
            t = _torno(f"bolon{ax}", [(1.02, -.12), (1.075, -.08), (1.075, .08), (1.02, .12)], mat("greca", srgb(236, 110, 40), .7), 40, (0, 0, 0), bo)
            t.rotation_euler = ((0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0))[ax]
        key(bo, 1, location=(0, -20, -20))
        key(bo, fr(t0) - 2, location=(0, -20, -20))
        for k in range(0, int((dur - t0) * FPS) + 5, 2):
            u = k / FPS
            key(bo, fr(t0) + k, location=(0, -1.95 + 5.4 * u, 1.05 + 2.4 * max(0, 1 - u / .22) ** 2), rotation_euler=(-5.2 * u, 0, 0))
        e.chapa(.1, .75, "RONALDINHO", r.root, 2.45, VER)
        e.cifra(1.15, 1.85, "4", "DE 5 TROFEOS", "amarillo", y=1130)
        e.cifra(1.95, 2.66, "¿Y EN LOS JUEGOS?", "", "blanco", y=1130)
        e.cifra(2.72, 9, "¡BRONCE!", "", "rojo", y=1130)
        e.planos([pp(0, r, -.3, .34), general(.5, 7.2, .6), pp(1.15, r, .3), col(1.88, 4, .8, 3.8, 1.9, 1.3),
                  dict(t=2.85, sigue=r.pos, de=((.9, 4.6, 1.0), (.6, 4.6, 1.0)), mira=((0, 0, 1.25), (0, 0, 1.25)), lente=26)], latigos=[0, 2.85],
                 temblores=[(.55, 16, .04), (2.72, 22, .06)])
        return e

    def s_raro(sc, dur):
        """raro .69 · Di María 1,27 · oro 2,43 · Mundial 3,07 · Champions 3,83 · Copa América 4,61."""
        e = montar(sc, "raro", dur, {4: 2.4, 0: 3.1, 1: 3.87, 2: 4.65})
        a = pon(dimaria, 1.78, 0, 0, dur, 21)
        a.expresion(1, "picaro")
        a.expresion(fr(2.4), "grito")
        a.expresion(fr(4.0), "feliz")
        jarras(a, 1)
        brazos_arriba(a, fr(4.65), .6)
        e.chapa(1.25, 2.3, "DI MARÍA", a.root, 2.4, CEL)
        for t0, t1, tx in ((2.4, 3.03, "ORO OLÍMPICO"), (3.07, 3.8, "MUNDIAL"), (3.84, 4.55, "CHAMPIONS"), (4.6, 9, "COPA AMÉRICA")):
            e.cifra(t0, t1, tx, "", "amarillo", y=1130)
        cara = dict(t=0, sigue=a.pos, de=((.3, 3.5, 1.75), (.12, 2.3, 1.65)), mira=((0, 0, 1.52), (0, 0, 1.6)), lente=40)
        e.planos([cara, medio(1.2, a, .7, 4.8), col(2.2, 4, .9), col(2.95, 0, -.9), pp(3.65, a, .3), col(4.45, 2, .9, 3.8, 3.1, 2.85)], latigos=[1.2],
                 temblores=[(2.4, 5, .05), (3.1, 5, .05), (3.87, 5, .05), (4.65, 6, .05)])
        return e

    def s_falta(sc, dur):
        """¿qué le falta? .29 · Balón de Oro 1,03 · se lo llevaba 1,91 · su compañero 2,59."""
        e = montar(sc, "falta", dur, {0: -1, 1: -1, 2: -1, 4: -1}, falta=3, t_falta=1.0)
        a, s = pon(dimaria, 1.78, .85, 0, dur, 21), pon(silueta, 1.7, -.95, .2, dur, 9)
        a.expresion(1, "sorpresa")
        a.expresion(fr(1.1), "triste")
        a.expresion(fr(2.2), "enfadado")
        a.cabeza(fr(1.85), 0, 0)
        a.cabeza(fr(2.1), -.8, 0)
        key(s.root, 1, location=(-6, .2, -20))
        key(s.root, fr(1.8), location=(-6, .2, -20))
        for q, y in ((1.82, 5.0), (2.02, 0), (2.1, .12), (2.18, 0)):
            key(s.root, fr(q), location=(-.95, .2, y), rotation_euler=(0, 0, math.pi))
        b = balon_oro("bo_c", .34)
        key(b, 1, location=(0, 0, -40))
        key(b, fr(1.8), location=(0, 0, -40))
        for q, y in ((1.82, 7.3), (2.02, 2.42), (2.1, 2.54), (2.18, 2.42)):
            key(b, fr(q), location=(-.95, .3, y))
        for f in range(fr(2.2), fr(dur) + 6, 6):
            key(b, f, rotation_euler=(0, 0, f * .06))
        s.pose(fr(1.8), shoulders=((-.1, 2.75), (-.1, -2.75)), elbows=(-.25, -.25))
        q = numero("interr", "?", (-.95, .82, .95), .9, mat("inter", srgb(255, 214, 60), .4, emit=.5))
        l = q.location.copy()
        key(q, 1, location=(0, 0, -40))
        key(q, fr(2.2), location=(0, 0, -40))
        key(q, fr(2.2) + 1, location=l)
        e.cifra(.15, .95, "¿QUÉ LE FALTA?", "", "blanco", y=1130)
        e.cifra(1.0, 1.85, "BALÓN DE ORO", "", "rojo", y=1130)
        e.cifra(2.55, 9, "¿SU COMPAÑERO?", "", "amarillo", y=1130)
        e.planos([pp(0, a, .3), col(.9, 3, .8, 3.8, 2.0, 1.7), general(1.75, 6.2, -.5, 1.6, 1.45), pp(2.5, s, -.3, .3)], latigos=[0], temblores=[(1.0, 6, .05), (2.02, 8, .06)])
        return e

    def s_cierre(sc, dur):
        """cinco trofeos .15-1,2 · un solo hombre 1,79 · Messi 2,93. La sombra se enciende."""
        e = montar(sc, "cierre", dur, {i: .15 + i * .24 for i in range(5)})
        s, m = pon(silueta, 1.7, 0, 0, dur, 9), pon(lambda: MESSI("messi"), 1.7, 0, 0, dur, 9)
        t0 = 2.9
        key(m.root, 1, location=(0, 0, -30))
        key(m.root, fr(t0) - 1, location=(0, 0, -30))
        key(m.root, fr(t0), location=(0, 0, 0))
        key(s.root, fr(t0) - 1, location=(0, 0, 0))
        key(s.root, fr(t0), location=(0, 0, -30))
        s.pose(1, shoulders=((-.1, 1.4), (-.1, -1.4)), elbows=(-.2, -.2))
        m.expresion(1, "feliz")
        fiesta(m, fr(t0) + 1, fr(dur) + 6, (0, 0, 0), math.pi, .2)
        confeti_desde((0, .4, 0), 2.8, 4.4, 170, fr(t0), fr(dur) + 20, 21)
        e.cifra(.15, 1.7, "{}", "TROFEOS", "amarillo", [(.12, 0), (1.25, 5)], y=1130)
        e.cifra(1.8, 2.85, "UN SOLO", "HOMBRE", "blanco", y=1130)
        e.cifra(2.93, 9, "¡MESSI!", "LOS CINCO", "amarillo", y=1130)
        e.fx("destello", t0=t0, dur=.18)
        e.fx("golpe", t0=t0, dur=.35)
        e.planos([general(0, 7.8, .6), bajo(1.0, s, -.9), pp(1.8, s, .3), medio(t0 - .03, m, .5, 5.0), general(3.5, 7.4, -.5)], latigos=[0],
                 temblores=[(.15, 36, .03), (t0, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
