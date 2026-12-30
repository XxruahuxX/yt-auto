"""209 «Antes de los 28»: tres ascensores de cristal suben por un rascacielos; cada gol son dos centímetros de altura.
Guion: guiones/209_antes_de_los_28.yaml. Motor: duelo.py.
Cristiano 339; Mbappé 27 + 256 + 109 = 392 en clubes, con Francia 67 = 459; Messi 412 con el Barça, con Argentina 46 = 458."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

ROJ, CEL, AZU = (205, 26, 48), (40, 130, 215), (36, 50, 150)
D = 0.02
XC, XM, XB = 2.0, 0.0, -2.0                   # +x sale a la izquierda en cámara

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes
    from .famosos import CR7, MBAPPE, MESSI, barba, rayas
    from .personaje import Personaje
    from .video_iberia import fiesta, numero
    from .video_maldicion import confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def color(p, m, rgb):
        for x in (m,):
            x.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(*rgb)[:3], 1)

    def vestido(n, f, cam, pan, med):
        """El mismo jugador con la camiseta lisa de otro equipo."""
        p = f(n)
        for m, c in ((p.m_shirt, cam), (p.m_shorts, pan), (p.m_socks, med)):
            color(p, m, c)
        return p

    def messi_club():
        p = Personaje("messi", kit=(26, 44, 130), num="10", pelo="raya", pelo_col=(92, 58, 32), piel=(238, 192, 158), ojos=(80, 55, 30),
                      pantalon=(26, 44, 130), medias=(26, 44, 130), ribete=(250, 196, 0)).build()
        rayas(p, (26, 44, 130), (164, 22, 60), n=9)
        barba(p, (102, 66, 38), densa=True)
        return p

    def mundo(dur, zmin, zmax):
        degradado([(0.0, (150, 206, 250)), (0.5, (214, 238, 255)), (0.62, (150, 208, 252)), (1.0, (36, 110, 220))], 1.0)
        fa, bl = mat("fachada", srgb(60, 140, 214), .5, coat=.3), mat("franja", srgb(244, 248, 252), .5)
        _caja("edificio", (0, -2.2, 15), (11, 2, 34), fa)
        vi = [mat(f"vid{i}", srgb(*c), .15, coat=.8, emit=e) for i, (c, e) in enumerate((((150, 214, 250), .1), ((255, 226, 140), .8), ((110, 180, 236), .1)))]
        ba = [_caja(f"vb{i}", (0, 0, -90), (.86, .08, .8), m, bisel=.03) for i, m in enumerate(vi)]
        rng = random.Random(4)
        k0, k1 = max(0, int((zmin - 6) / 1.25)), int((zmax + 9) / 1.25)
        for k in range(k0, k1):
            z = .7 + k * 1.25
            _caja(f"fr{k}", (0, -1.17, z - .6), (11.1, .12, .16), bl)
            for i in range(-5, 6):
                if abs(i * 1.0 - round(i)) < 1:
                    copia(rng.choice((ba[0], ba[0], ba[2], ba[1])), f"v{k}_{i}", (i, -1.18, z))
        # carriles y marcas de goles
        ri, tx = mat("carril", srgb(70, 80, 100), .35, coat=.4), mat("marca", srgb(255, 214, 50), .4, emit=.2)
        for x in (XC, XM, XB):
            for s in (-1, 1):
                _cilindro(f"ca{x}{s}", (x + s * .5, -1.05, 0), (x + s * .5, -1.05, 31), .045, ri, None, 10)
        for v in range(50, 1050, 50):
            z = v * D
            if zmin - 5 < z < zmax + 7:
                for s in (-1, 1):
                    _caja(f"mk{v}{s}", (s * 1.0, -1.02, z), (.62, .1, .34), mat("placa", srgb(24, 40, 90), .4), bisel=.03)
                    numero(f"mn{v}{s}", str(v), (s * 1.0, -.95, z), .25, tx)
        # ciudad alrededor
        cs = [(240, 170, 80), (236, 110, 110), (250, 236, 210), (90, 180, 190), (170, 140, 220)]
        for i in range(34):
            s = 1 if i % 2 else -1
            x, y, h = s * rng.uniform(9, 30), rng.uniform(-26, -3), rng.uniform(3, 13)
            _caja(f"ed{i}", (x, y, h / 2), (rng.uniform(2.4, 4), rng.uniform(2.4, 4), h), mat(f"edc{i % 5}", srgb(*cs[i % 5]), .8), bisel=.05)
        _caja("calle", (0, 4, -.1), (80, 60, .2), mat("calle", srgb(110, 176, 96), .9))
        zc = (zmin + zmax) / 2
        nubes(22, ((-30, 30), (-30, -8), (zc - 4, zc + 12)), 3, (255, 255, 255), (1.4, 3.4))

    def cabina(n, x, col, z, dur):
        """Ascensor con suelo, techo con luz y cristales a los lados; abierto por delante."""
        e = _vacio(f"cab{n}", (x, 0, 0))
        m, cr = mat(f"cab_{n}", srgb(*col), .35, coat=.6), mat("cristal", srgb(210, 236, 255), .08, coat=.8)
        cr.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .16
        _caja(f"{n}su", (0, -.1, -.12), (1.66, 1.6, .22), m, e, bisel=.04)
        _caja(f"{n}te", (0, -.1, 2.56), (1.66, 1.6, .2), m, e, bisel=.04)
        _caja(f"{n}lu", (0, -.1, 2.45), (1.2, 1.1, .03), mat("luz_c", srgb(255, 250, 230), .4, emit=5), e)
        for s in (-1, 1):
            for y in (-.86, .66):
                _cilindro(f"{n}p{s}{y}", (s * .79, y, 0), (s * .79, y, 2.5), .045, m, e, 12)
            _caja(f"{n}cr{s}", (s * .8, -.1, 1.25), (.03, 1.46, 2.4), cr, e)
        for s in (-1, 1):
            _cilindro(f"{n}cb{s}", (s * .3, -.3, 2.6), (s * .3, -.3, 34), .025, mat("cable", srgb(50, 54, 66), .4), e, 8)
        for f in range(1, fr(dur) + 6):
            key(e, f, location=(x, 0, z((f - 1) / FPS)))
        return e

    def montar(sc, nombre, dur, cc, cm, cb, hc=None, hm=None, hb=None):
        """cc, cm, cb: contadores; hc, hm, hb: alturas en goles si no coinciden con el contador."""
        e = Escena(sc, nombre, dur, ROJ, CEL, "A", "B")
        hs = [hc or cc, hm or cm, hb or cb]
        zs = [(lambda t, c=c: .3 + valor(c, t) * D) for c in hs]
        todos = [z(t * dur / 20) for z in zs for t in range(21)]
        mundo(dur, min(todos), max(todos))
        e.contadores([("CRISTIANO", cc, ROJ, 99), ("MESSI", cm, CEL, 99), ("MBAPPÉ", cb, AZU, 99)])
        for n, x, col, z in (("c", XC, (214, 30, 44), zs[0]), ("m", XM, (250, 180, 30), zs[1]), ("b", XB, (40, 60, 170), zs[2])):
            setattr(e, "k" + n, cabina(n, x, col, z, dur))
            setattr(e, "z" + n, z)
        return e

    def sube(e, f, h, cual, dur, sem, t0=-1.0, t1=99.0):
        """Jugador dentro de la cabina `cual`, visible de t0 a t1."""
        p = _alto(f(), h)
        p.root["fisica"] = True
        p.reposo(1)
        x, z = {"c": XC, "m": XM, "b": XB}[cual], getattr(e, "z" + cual)
        for k in range(1, fr(dur) + 6):
            t = (k - 1) / FPS
            key(p.root, k, location=(x, 0, z(t) if t0 <= t < t1 else -60), rotation_euler=(0, 0, math.pi))
        vida(p, dur, sem)
        p.pos = lambda t: Vector((x, 0, z(t)))
        return p

    def chispas(e, cab, t0, t1, sem=1):
        rng = random.Random(sem)
        m = mat("chispa", srgb(255, 220, 90), .4, emit=9)
        for i in range(34):
            t = rng.uniform(t0, t1)
            o = esfera(f"chi{sem}{i}", (0, 0, -50), (.035,) * 3, m, cab, 8)
            s = 1 if i % 2 else -1
            v = Vector((s * rng.uniform(.4, 1.6), rng.uniform(.4, 1.6), rng.uniform(.2, 1.8)))
            key(o, fr(t) - 1, location=(0, 0, -50))
            for k in range(0, 13, 3):
                u = k / FPS
                key(o, fr(t) + k, location=Vector((s * .84, -.5, 2.6)) + v * u * 1.6 + Vector((0, 0, -4.9 * u * u)))
            key(o, fr(t) + 13, location=(0, 0, -50))

    # --- tomas
    def pp(t, p, lado=.3, sube_=.13):
        return dict(t=t, sigue=p.pos, de=((lado, 3.6, 1.6), (lado * .5, 3.05, 1.55)), mira=((0, 0, 1.38 + sube_), (0, 0, 1.4 + sube_)), lente=38)

    def medio(t, p, lado=.8, d=5.8):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.4), (lado * .5, d - .6, 1.3)), mira=((0, 0, 1.3), (0, 0, 1.3)), lente=29)

    def bajo(t, p, lado=1.4):
        """Contrapicado: la cabina sube por la fachada."""
        return dict(t=t, sigue=p.pos, de=((lado, 4.4, -2.6), (lado * .8, 4.2, -2.3)), mira=((0, 0, 1.1), (0, 0, 1.2)), lente=26)

    def picado(t, p, lado=1.6):
        return dict(t=t, sigue=p.pos, de=((lado, 4.4, 4.4), (lado * .8, 4.1, 4.1)), mira=((0, 0, .8), (0, 0, .8)), lente=26)

    def trio(t, z, d=9.4, dz=.6, lado=.8):
        return dict(t=t, sigue=lambda t: Vector((0, 0, z(t))), de=((lado, d, dz + 1.4), (lado * .3, d - .8, dz + 1.2)), mira=((0, 0, 1.2), (0, 0, 1.2)), lente=28)

    def duo(t, e, d=7.4):
        """Messi y Mbappé."""
        return dict(t=t, sigue=lambda t: Vector((-1, 0, (e.zm(t) + e.zb(t)) / 2)), de=((.5, d, 1.6), (.2, d - .7, 1.5)), mira=((0, 0, 1.25), (0, 0, 1.25)), lente=28)

    def s_gancho(sc, dur):
        """Messi 2,31 · Cristiano 2,91 · Mbappé 3,77."""
        s = lambda v: [(-1.4, v), (dur + 1.4, v + 520)]
        e = montar(sc, "gancho", dur, s(110), s(130), s(100))
        e.meta["contadores"] = None
        c, m, b = sube(e, lambda: CR7("cr7"), 1.84, "c", dur, 3), sube(e, lambda: MESSI("messi"), 1.7, "m", dur, 9), sube(e, lambda: MBAPPE("mb"), 1.78, "b", dur, 15)
        c.expresion(1, "grito")
        m.expresion(1, "sorpresa")
        b.expresion(1, "feliz")
        brazos_arriba(b, fr(.5), 1.2)
        m.expresion(fr(2.3), "grito")
        b.expresion(fr(3.6), "picaro")
        jarras(c, fr(2.8))
        e.titulo("¿MÁS GOLES", "ANTES DE LOS 28?")
        e.chapa(2.31, 2.85, "MESSI", m.root, 2.2, CEL)
        e.chapa(2.91, 3.55, "CRISTIANO", c.root, 2.3, ROJ)
        e.chapa(3.6, 9, "MBAPPÉ", b.root, 2.25, AZU)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([trio(0, e.zm, 9.0), bajo(1.1, m, 1.8), pp(2.26, m, .3, .34), pp(2.86, c, .3, .34), pp(3.5, b, -.3, .34)], latigos=[1.1, 2.26, 2.86, 3.5], temblores=[(0, 9, .05)])
        return e

    def s_cris(sc, dur):
        """339 .81 · se atasca 2,31."""
        cc = [(0, 0), (.15, 0), (2.0, 339)]
        e = montar(sc, "cris", dur, cc, [(0, 0)], [(0, 0)], hc=[(0, 0), (.15, 0), (2.0, 339), (2.18, 350), (2.28, 330), (2.38, 342), (2.48, 336), (2.6, 339)])
        c = sube(e, lambda: CR7("cr7"), 1.84, "c", dur, 3)
        c.expresion(1, "enfadado")
        c.expresion(fr(.8), "grito")
        c.expresion(fr(2.2), "sorpresa")
        c.pose(fr(2.2), shoulders=((-.6, 1.6), (-.6, -1.6)), elbows=(-.3, -.3), knees=(.7, .7), hips=(-.4, -.4), pelvis_z=-.12)
        chispas(e, e.kc, 2.02, 2.6, 2)
        e.chapa(.1, .75, "CRISTIANO", c.root, 2.3, ROJ)
        e.cifra(.8, 2.2, "{}", "GOLES", "rojo", cc, y=1130)
        e.cifra(2.3, 9, "¡ATASCADO!", "", "rojo", y=1130)
        e.planos([pp(0, c, .3, .34), bajo(.7, c, -1.6), pp(1.45, c, -.3), medio(2.05, c, .8)], latigos=[0], temblores=[(2.02, 12, .09)])
        return e

    def s_mbappe(sc, dur):
        """Mónaco .75, 27 1,37 · París 2,13, 256 2,71 · Madrid 4,53, 109 5,03."""
        cb = [(0, 0), (.9, 0), (1.5, 27), (2.3, 27), (4.0, 283), (4.55, 283), (5.45, 392)]
        e = montar(sc, "mbappe", dur, [(0, 339)], [(0, 0)], cb)
        c = sube(e, lambda: CR7("cr7"), 1.84, "c", dur, 3)
        c.expresion(1, "triste")
        a = sube(e, lambda: vestido("mb1", MBAPPE, (226, 34, 44), (250, 250, 250), (226, 34, 44)), 1.72, "b", dur, 9, -1, 2.1)
        b = sube(e, lambda: vestido("mb2", MBAPPE, (24, 36, 90), (24, 36, 90), (24, 36, 90)), 1.76, "b", dur, 15, 2.1, 4.4)
        d = sube(e, lambda: vestido("mb3", MBAPPE, (250, 250, 252), (250, 250, 252), (250, 250, 252)), 1.78, "b", dur, 21, 4.4)
        a.expresion(1, "feliz")
        b.expresion(1, "grito")
        d.expresion(1, "enfadado")
        d.expresion(fr(5.0), "grito")
        brazos_arriba(b, fr(2.9), .8)
        e.chapa(.1, .75, "MBAPPÉ", a.root, 2.2, AZU)
        e.cifra(.78, 2.08, "{}", "EN EL MÓNACO", "rojo", [(.9, 0), (1.45, 27)], y=1130)
        e.cifra(2.15, 4.35, "+{}", "EN PARÍS", "celeste", [(2.3, 0), (4.0, 256)], y=1130)
        e.cifra(4.5, 9, "+{}", "EN EL MADRID", "blanco", [(4.55, 0), (5.4, 109)], y=1130)
        e.fx("destello", t0=2.1, dur=.16)
        e.fx("destello", t0=4.4, dur=.16)
        e.planos([pp(0, a, -.3, .34), medio(.75, a, -.8), pp(2.1, b, .3), bajo(2.75, b, 1.6), picado(3.5, b, -1.6), pp(4.4, d, -.3), bajo(5.0, d, -1.5)], latigos=[0, .75], temblores=[(2.4, 44, .025), (4.6, 24, .03)])
        return e

    def s_messi(sc, dur):
        """un solo club .95 · 412 1,71 · lo adelanta 3,45."""
        cm = [(0, 0), (.6, 0), (2.9, 380), (3.3, 385), (3.6, 412)]
        e = montar(sc, "messi", dur, [(0, 339)], cm, [(0, 392)])
        m = sube(e, messi_club, 1.7, "m", dur, 9)
        b = sube(e, lambda: vestido("mb3", MBAPPE, (250, 250, 252), (250, 250, 252), (250, 250, 252)), 1.78, "b", dur, 15)
        c = sube(e, lambda: CR7("cr7"), 1.84, "c", dur, 3)
        c.expresion(1, "triste")
        m.expresion(1, "picaro")
        m.expresion(fr(1.6), "grito")
        m.expresion(fr(3.6), "feliz")
        jarras(m, 1)
        m.reposo(fr(1.4))
        b.expresion(1, "picaro")
        b.expresion(fr(3.4), "sorpresa")
        brazos_arriba(m, fr(3.5), .5)
        e.chapa(.1, .85, "MESSI", m.root, 2.2, CEL)
        e.cifra(.92, 1.65, "1 CLUB", "", "blanco", y=1130)
        e.cifra(1.72, 3.35, "412", "SOLO CON EL BARÇA", "amarillo", y=1130)
        e.cifra(3.45, 9, "¡LO PASA!", "", "amarillo", y=1130)
        e.planos([pp(0, m, .3, .34), bajo(.85, m, 1.6), picado(1.6, m, -1.6), pp(2.3, m, -.3), duo(2.95, e, 7.6), duo(3.45, e, 6.6)], latigos=[0], temblores=[(.7, 66, .02), (3.45, 8, .06)])
        return e

    def s_raro(sc, dur):
        """último 1,21 · hoy 2,89 · máximo goleador 3,33. Cristiano sale disparado."""
        cc = [(0, 339), (2.85, 339), (4.3, 992)]
        e = montar(sc, "raro", dur, cc, [(0, 412)], [(0, 392)])
        c, m, b = sube(e, lambda: CR7("cr7"), 1.84, "c", dur, 3), sube(e, lambda: MESSI("messi"), 1.7, "m", dur, 9), sube(e, lambda: MBAPPE("mb"), 1.78, "b", dur, 15)
        c.expresion(1, "picaro")
        c.expresion(fr(1.3), "triste")
        c.expresion(fr(2.8), "grito")
        c.expresion(fr(4.4), "feliz")
        jarras(c, 1)
        c.reposo(fr(1.3))
        brazos_arriba(c, fr(4.3), .8)
        for p in (m, b):
            p.expresion(1, "picaro")
            p.expresion(fr(3.0), "sorpresa")
        chispas(e, e.kc, 2.8, 3.3, 4)
        e.cifra(1.2, 2.6, "EL ÚLTIMO", "ANTES DE LOS 28", "rojo", y=1130)
        e.cifra(3.85, 9, "{}", "Nº 1 DE LA HISTORIA", "amarillo", [(2.85, 339), (4.3, 992)], y=1130)
        e.fx("golpe", t0=4.3, dur=.35)
        cara = dict(t=0, sigue=c.pos, de=((.3, 3.7, 1.75), (.12, 2.4, 1.65)), mira=((0, 0, 1.52), (0, 0, 1.62)), lente=40)
        e.planos([cara, trio(1.1, e.zm, 9.4, .4), pp(1.95, c, -.3), bajo(2.75, c, -1.6), picado(3.4, c, 1.6), pp(4.15, c, .3)], latigos=[1.1], temblores=[(2.85, 40, .05)])
        return e

    def s_seleccion(sc, dur):
        """Messi 1,09 suma 46 1,59 · Mbappé 2,49 67 2,93. Los contadores se tapan: el total queda para el final."""
        e = montar(sc, "seleccion", dur, [(0, 339)], [(0, 412), (1.6, 412), (2.2, 458)], [(0, 392), (2.85, 392), (3.7, 459)])
        m, b = sube(e, lambda: MESSI("messi"), 1.7, "m", dur, 9), sube(e, lambda: MBAPPE("mb"), 1.78, "b", dur, 15)
        m.expresion(1, "picaro")
        m.expresion(fr(1.6), "grito")
        b.expresion(1, "enfadado")
        b.expresion(fr(2.9), "grito")
        cs = e.meta["contadores"][0]
        cs[1], cs[2] = ("MESSI", [(0, -1)], CEL, 99), ("MBAPPÉ", [(0, -1)], AZU, 99)
        e.cifra(.4, 1.05, "¿Y LA", "SELECCIÓN?", "blanco", y=1130)
        e.cifra(1.58, 2.42, "+{}", "CON ARGENTINA", "celeste", [(1.5, 0), (2.0, 46)], y=1130)
        e.cifra(2.92, 9, "+{}", "CON FRANCIA", "blanco", [(2.8, 0), (3.5, 67)], y=1130)
        e.planos([duo(0, e, 7.6), pp(1.05, m, .3), bajo(1.7, m, 1.5), pp(2.45, b, -.3), bajo(3.05, b, -1.5)], latigos=[0, 2.45], temblores=[(1.6, 18, .025), (2.85, 26, .025)])
        return e

    def s_cierre(sc, dur):
        """Messi .15 458 .39 · Mbappé 2,05 · 459 ~3,2-4,6. La cabina de Mbappé sube justo un piso más."""
        cm, cb = [(0, -1), (.35, -1), (.42, 458)], [(0, -1), (4.2, -1), (4.24, 459)]
        e = montar(sc, "cierre", dur, [(0, 339)], cm, cb, hm=[(0, 430), (.5, 458)], hb=[(0, 400), (2.1, 400), (3.9, 456), (4.15, 458), (4.35, 492)])
        m, b = sube(e, lambda: MESSI("messi"), 1.7, "m", dur, 9), sube(e, lambda: MBAPPE("mb"), 1.78, "b", dur, 15)
        m.expresion(1, "feliz")
        m.expresion(fr(2.4), "picaro")
        m.expresion(fr(4.2), "sorpresa")
        jarras(m, fr(1.4))
        manos_cabeza(m, fr(4.35))
        b.expresion(1, "enfadado")
        b.expresion(fr(4.2), "feliz")
        brazos_arriba(b, fr(4.25), 1.0)
        confeti_desde((-1, 1.0, e.zb(dur)), 2.6, 3.6, 150, fr(4.22), fr(dur) + 20, 21)
        e.chapa(2.0, 2.8, "MBAPPÉ", b.root, 2.25, AZU)
        e.cifra(.4, 1.9, "458", "MESSI", "celeste", y=1130)
        e.cifra(3.0, 4.18, "4??", "MBAPPÉ", "blanco", y=1130)
        e.cifra(4.22, 9, "459", "¡POR UN GOL!", "amarillo", y=1130)
        e.fx("golpe", t0=4.22, dur=.35)
        e.planos([pp(0, m, .3), medio(.9, m, .8), pp(1.95, b, -.3, .34), bajo(2.7, b, -1.5), duo(3.4, e, 7.2), duo(4.2, e, 8.2)], latigos=[0, 1.95], temblores=[(2.2, 48, .02), (4.2, 9, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
