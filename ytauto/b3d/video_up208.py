"""208 «Messi contra seis leyendas»: salón de trofeos con dos vitrinas; la de las leyendas se llena y la de Messi espera tras el telón.
Guion: guiones/208_balones_seis_leyendas.yaml. Motor: duelo.py.
Messi 8, Cristiano 5, Zidane 1, Ronaldinho 1; Pelé, Maradona y Neymar 0. Pelé: 7 en la revisión de France Football."""
from __future__ import annotations

import math

from . import duelo as du
from .duelo import FPS, bpy, fr

VER, AZU = (14, 120, 100), (40, 70, 190)
XL, XM, YV = 1.95, -1.95, -1.7                # vitrinas (+x sale a la izquierda en cámara)

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, degradado, esfera, nubes
    from .famosos import CR7, MARADONA, MESSI, NEYMAR, RONALDINHO, ZIDANE
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza
    from .video_up205 import pele

    FILAS = [2.72, 1.72, .72]
    HUECO = [(x, z) for z in FILAS for x in (.92, .46, 0, -.46, -.92)]      # 15 sitios
    HUECO_M = [(x, z) for z in FILAS for x in (.75, 0, -.75)][:8]

    def balon_oro(n, s=.2, fantasma=False):
        """Balón de Oro: esfera dorada con costuras sobre peana."""
        e = _vacio(n, (0, 0, -40))
        if fantasma:
            m = mat("fantasma", srgb(150, 215, 255), .2, emit=.7)
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .55
            ba = m
        else:
            m, ba = mat("oro_b", srgb(255, 178, 30), .2, coat=.8), mat("peana_b", srgb(120, 70, 30), .5)
        esfera(n + "s", (0, 0, s * .55), (s, s, s), m, e, 24)
        _cilindro(n + "p", (0, 0, -s * .85), (0, 0, -s * .35), s * .6, ba, e, 20)
        if not fantasma:
            co = mat("costura", srgb(190, 110, 10), .35)
            for k in range(3):
                t = _torno(f"{n}c{k}", [(s * 1.0, -.012), (s * 1.02, 0), (s * 1.0, .012)], co, 28, (0, 0, s * .55), e)
                t.rotation_euler = (math.pi / 2 * (k > 0), math.radians(60) * k, math.radians(50) * k)
        return e

    def vitrina(n, x, col, texto):
        e = _vacio(f"vit{n}", (x, YV, 0))
        cr, or_ = mat("crema", srgb(248, 236, 212), .6), mat("oro_v", srgb(240, 176, 50), .3, coat=.6)
        _caja(f"v{n}f", (0, -.35, 1.85), (2.7, .1, 3.3), mat(f"v{n}fm", srgb(*col), .7), e)
        for s in (-1, 1):
            _caja(f"v{n}l{s}", (s * 1.36, 0, 1.85), (.16, .8, 3.5), cr, e, bisel=.03)
            _cilindro(f"v{n}c{s}", (s * 1.36, .46, .2), (s * 1.36, .46, 3.5), .08, or_, e, 20)
        for k, z in enumerate([3.55, 2.42, 1.42, .42]):
            _caja(f"v{n}b{k}", (0, 0, z), (2.8, .8, .1), cr if k else or_, e, bisel=.03)
        _caja(f"v{n}z", (0, .02, .18), (3.0, 1.0, .4), cr, e, bisel=.04)
        _caja(f"v{n}r", (0, .1, 3.9), (2.5, .2, .55), mat(f"v{n}rm", srgb(*col), .5), e, bisel=.05)
        numero(f"v{n}t", texto, (x, YV + .23, 3.9), .36, mat("letra_v", srgb(255, 240, 200), .4))
        for q in (-.8, 0, .8):
            esfera(f"v{n}h{q}", (q, .3, 3.46), (.08, .08, .04), mat("luz_v", srgb(255, 245, 210), .3, emit=6), e, 12)
        return e

    def telon(dur, abre=None):
        """Telón rojo con interrogación delante de la vitrina de Messi; se recoge a los lados en `abre`."""
        ro = mat("telon", srgb(196, 24, 40), .75, sheen=.4)
        ro2 = mat("telon2", srgb(166, 16, 32), .75, sheen=.4)
        for s in (-1, 1):
            e = _vacio(f"tel{s}", (XM + s * 1.42, YV + .62, 0))
            for k in range(9):
                _cilindro(f"te{s}{k}", (-s * (.08 + k * .16), 0, .1), (-s * (.08 + k * .16), 0, 3.5), .1, (ro, ro2)[k % 2], e, 14)
            if abre is not None:
                key(e, fr(abre), scale=(1, 1, 1))
                key(e, fr(abre) + 9, scale=(.12, 1, 1))
        _cilindro("barra", (XM - 1.6, YV + .62, 3.55), (XM + 1.6, YV + .62, 3.55), .06, mat("oro_v", srgb(240, 176, 50), .3, coat=.6))
        q = numero("interr", "?", (XM, YV + .78, 1.9), 1.5, mat("inter", srgb(255, 214, 60), .4, emit=.3))
        if abre is not None and q is not None:
            key(q, fr(abre) - 1, location=q.location.copy())
            key(q, fr(abre), location=(0, 0, -40))

    def mundo(dur, abre=None, messi=8):
        degradado([(0.0, (20, 60, 80)), (0.5, (40, 110, 140)), (0.7, (30, 70, 130)), (1.0, (20, 30, 80))], 1.0)
        ma, mv = mat("marmol", srgb(246, 242, 232), .14, coat=.6), mat("marmol_v", srgb(16, 116, 116), .14, coat=.6)
        for i in range(-7, 8):
            for j in range(-6, 7):
                _caja(f"bl{i}_{j}", (i * 1.25, j * 1.25, -.05), (1.25, 1.25, .1), (ma, mv)[(i + j) % 2])
        cr, or_ = mat("crema", srgb(248, 236, 212), .6), mat("oro_v", srgb(240, 176, 50), .3, coat=.6)
        for i, x in enumerate((-8, -5.2, 0, 5.2, 8)):
            _cilindro(f"col{i}", (x, -4.2, 0), (x, -4.2, 6.2), .36, cr, None, 24)
            for z in (.12, 6.1):
                _cilindro(f"coa{i}{z}", (x, -4.2, z - .14), (x, -4.2, z + .14), .52, or_, None, 24)
        _caja("dintel", (0, -4.2, 6.6), (18, 1.0, .7), cr, bisel=.05)
        _caja("dintel2", (0, -4.15, 6.22), (18, 1.05, .1), or_)
        # Balón de Oro gigante al fondo, girando
        g = balon_oro("gigante", 1.35)
        for f in range(1, fr(dur) + 10, 10):
            key(g, f, location=(0, -6.4, 2.6 + .1 * math.sin(f * .05)), rotation_euler=(0, 0, f * .02))
        nubes(16, ((-22, 22), (-26, -14), (1, 11)), 3, (200, 230, 245), (1.3, 3))
        for i in range(40):
            esfera(f"est{i}", (-18 + (i * 7.3) % 36, -28, 6 + (i * 3.7) % 14), (.07,) * 3, mat("estrella", srgb(255, 245, 210), .4, emit=5), seg=8)
        vitrina("l", XL, VER, "LEYENDAS")
        vitrina("m", XM, AZU, "MESSI")
        telon(dur, abre)
        for i, (x, z) in enumerate(HUECO_M[:messi]):
            balon_oro(f"me{i}", .27).location = (XM + x, YV + .05, z)

    def lleno(i0, n):
        for i in range(i0, i0 + n):
            x, z = HUECO[i]
            balon_oro(f"le{i}", .19).location = (XL + x, YV + .05, z)

    def vuela(i, t, desde, fantasma=False):
        """Un balón va del jugador a su sitio de la vitrina en arco."""
        b = balon_oro(f"vu{i}", .19, fantasma)
        x, z = HUECO[i]
        q = Vector((XL + x, YV + .05, z))
        a = Vector(desde)
        key(b, fr(t) - 11, location=(0, 0, -40))
        for k in range(-10, 1, 2):
            u = (k + 10) / 10
            p = a.lerp(q, u)
            p.z += .9 * math.sin(math.pi * u)
            p.y += .55 * math.sin(math.pi * u)
            key(b, fr(t) + k, location=p, rotation_euler=(0, 0, u * 6.28))
        for k, s in ((0, 1), (3, 1.3), (7, 1)):
            key(b, fr(t) + k, scale=(s,) * 3)
        return b

    def montar(sc, nombre, dur, cl, cm=None, abre=None):
        e = Escena(sc, nombre, dur, VER, AZU, "6 LEYENDAS", "MESSI")
        mundo(dur, abre)
        e.marcador(cl, cm or [(0, -1)])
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

    def lanza(p, t):
        p.pose(fr(t) - 14, shoulders=((-1.2, .3), (-1.2, -.3)), elbows=(-.6, -.6), lean=.1, knees=(.4, .4), hips=(-.2, -.2))
        p.pose(fr(t) - 9, shoulders=((-2.7, .3), (-2.7, -.3)), elbows=(-.1, -.1), lean=-.12)
        p.reposo(fr(t) + 6)

    def niega(p, t):
        """Manos vacías: palmas a los lados y cabeza que niega."""
        p.pose(fr(t), shoulders=((-.5, 1.0), (-.5, -1.0)), elbows=(-1.2, -1.2), lean=-.04)
        for k in range(6):
            p.cabeza(fr(t) + k * 4, (.35, -.35)[k % 2], .05)

    # --- tomas
    def pp(t, p, lado=.35, sube=.15):
        return dict(t=t, sigue=p.pos, de=((lado, 3.4, 1.65), (lado * .5, 2.9, 1.6)), mira=((0, 0, 1.38 + sube), (0, 0, 1.4 + sube)), lente=38)

    def medio(t, p, lado=.7, d=5.0):
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.6), (lado * .5, d - .6, 1.5)), mira=((0, 0, 1.15), (0, 0, 1.15)), lente=30)

    def vit(t, x, lado=.3, d=6.2, z=2.1):
        c = Vector((x, YV, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, z), (lado * .5, d - .8, z)), mira=((0, 0, 1.95), (0, 0, 1.95)), lente=32)

    def general(t, d=9.6, lado=.8, z=2.2, alto=1.75):
        c = Vector((0, -1, 0))
        return dict(t=t, sigue=lambda _: c, de=((lado, d, z), (lado * .3, d - .9, z - .2)), mira=((0, 0, alto), (0, 0, alto)), lente=28)

    def s_gancho(sc, dur):
        """Messi 1,57 · seis leyendas 2,21."""
        e = montar(sc, "gancho", dur, [(0, 0)])
        e.meta["marcador"] = None
        m = pon(MESSI, 1.7, 0, 2.2, dur, 3)
        fs = [(CR7, 1.84, 2.0, 1.0), (pele, 1.74, 1.25, -.1), (RONALDINHO, 1.8, -1.25, -.1), (MARADONA, 1.66, -2.0, 1.0), (ZIDANE, 1.84, .62, -1.0), (NEYMAR, 1.76, -.62, -1.0)]
        ls = [pon(f, h, x, y, dur, 5 + i * 3) for i, (f, h, x, y) in enumerate(fs)]
        m.expresion(1, "grito")
        jarras(m, fr(1.5))
        m.expresion(fr(1.6), "picaro")
        for i, p in enumerate(ls):
            p.expresion(1, ("enfadado", "feliz", "feliz", "picaro", "enfadado", "sorpresa")[i])
            if i in (0, 3):
                brazos_arriba(p, fr(2.2 + i * .05), .8)
        e.titulo("¿MÁS BALONES DE ORO?", "MESSI O 6 LEYENDAS")
        e.chapa(1.55, 2.12, "MESSI", m.root, 2.35, AZU)
        e.fx("golpe", t0=0, dur=.35)
        atras = Vector((0, 0, 0))
        e.planos([general(0, 9.4, .8, 1.9, 1.5), pp(1.5, m, .3, .34),
                  dict(t=2.14, sigue=lambda _: atras, de=((-3.7, 5.2, 1.5), (-3.3, 5.0, 1.5)), mira=((-1.3, 0, 1.3), (-1.2, 0, 1.3)), lente=30),
                  pp(2.75, ls[0], .3, .34), pp(3.2, ls[3], -.3, .3)], latigos=[1.5, 2.14], temblores=[(0, 9, .05)])
        return e

    def s_cris(sc, dur):
        """cinco 1,03 · de golpe 1,77."""
        e = montar(sc, "cris", dur, [(0, 0), (.98, 0), (1.5, 5)])
        c = pon(CR7, 1.84, XL - .1, .7, dur, 3)
        c.expresion(1, "enfadado")
        c.expresion(fr(1.6), "grito")
        lanza(c, 1.05)
        for i in range(5):
            vuela(i, 1.05 + i * .11, (XL - .1 + (.5 if i % 2 else -.5), 1.0, 1.9))
        brazos_arriba(c, fr(1.75), .4)
        e.chapa(.1, .7, "CRISTIANO", c.root, 2.45, (205, 26, 48))
        e.cifra(1.02, 9, "+{}", "DE GOLPE", "amarillo", [(1.0, 0), (1.5, 5)], y=1130)
        e.planos([pp(0, c, .3, .34), vit(.72, XL, -1.7, 5.4, 4.3), pp(1.6, c, -.3)], latigos=[0], temblores=[(1.05, 16, .03), (1.77, 7, .05)])
        return e

    def s_cero(sc, dur):
        """Pelé .15 cero .35 · Maradona 1,11 cero 1,53."""
        e = montar(sc, "cero", dur, [(0, 5)])
        lleno(0, 5)
        a, b = pon(pele, 1.74, 1.6, 1.0, dur, 3), pon(MARADONA, 1.66, -.2, 1.0, dur, 9)
        a.expresion(1, "feliz")
        a.expresion(fr(.4), "sorpresa")
        niega(a, .35)
        b.expresion(1, "picaro")
        b.expresion(fr(1.5), "triste")
        niega(b, 1.5)
        e.chapa(.05, 1.0, "PELÉ", a.root, 2.35, (16, 140, 80))
        e.chapa(1.05, 9, "MARADONA", b.root, 2.3, (40, 130, 215))
        e.cifra(.38, 1.02, "0", "BALONES", "rojo", y=1130)
        e.cifra(1.53, 9, "0", "¡TAMBIÉN!", "rojo", y=1130)
        e.planos([medio(0, a, .5, 4.6), pp(.5, a, .3), medio(1.05, b, -.5, 4.6), pp(1.6, b, -.3)], latigos=[0, 1.05], temblores=[(.4, 6, .04), (1.55, 7, .05)])
        return e

    def s_refuerzos(sc, dur):
        """Zidane 1,09 uno 1,85 · Ronaldinho 2,33 otro 2,83 · Neymar 3,57 ninguno 4,21 · siete 5,13."""
        e = montar(sc, "refuerzos", dur, [(0, 5), (1.8, 5), (1.9, 6), (2.85, 6), (2.95, 7)])
        lleno(0, 5)
        z, r, n = pon(ZIDANE, 1.84, 2.9, .9, dur, 3), pon(RONALDINHO, 1.8, 1.3, .9, dur, 9), pon(NEYMAR, 1.76, -.35, .9, dur, 15)
        z.expresion(1, "enfadado")
        z.expresion(fr(1.95), "feliz")
        r.expresion(1, "feliz")
        r.expresion(fr(2.9), "grito")
        n.expresion(1, "feliz")
        n.expresion(fr(4.1), "triste")
        lanza(z, 1.85)
        vuela(5, 1.85, (2.9, 1.3, 1.95))
        lanza(r, 2.9)
        vuela(6, 2.9, (1.3, 1.3, 1.95))
        niega(n, 4.15)
        for p in (z, r):
            brazos_arriba(p, fr(5.1), .5)
        e.chapa(1.0, 1.75, "ZIDANE", z.root, 2.45, (40, 70, 190))
        e.chapa(2.25, 2.8, "RONALDINHO", r.root, 2.45, (16, 140, 80))
        e.chapa(3.5, 5.0, "NEYMAR", n.root, 2.4, (16, 140, 80))
        e.cifra(1.85, 2.3, "+1", "", "amarillo", y=1130)
        e.cifra(2.85, 3.45, "+1", "", "amarillo", y=1130)
        e.cifra(4.2, 4.85, "0", "NINGUNO", "rojo", y=1130)
        e.cifra(5.12, 9, "7", "ENTRE LOS SEIS", "amarillo", y=1130)
        gr = Vector((1.28, .9, 0))
        g = lambda t, d=6.4: dict(t=t, sigue=lambda _: gr, de=((.8, d, 1.5), (.3, d - .8, 1.5)), mira=((0, 0, 1.25), (0, 0, 1.25)), lente=28)
        e.planos([g(0), pp(1.02, z, .3, .34), vit(1.72, XL, -1.9, 5.6, 4.3), pp(2.28, r, .3, .34), vit(2.78, XL, 1.9, 5.6, 4.3), medio(3.45, n, -.5, 4.6), pp(4.12, n, .3), g(4.85, 6.8)],
                 latigos=[0, 2.28, 3.45], temblores=[(1.86, 6, .04), (2.9, 6, .04), (5.13, 8, .05)])
        return e

    def s_raro(sc, dur):
        """raro .93 · hasta el 95 1,81 · solo 2,27 · europeos 3,51. Cae una reja delante de Pelé y Maradona."""
        e = montar(sc, "raro", dur, [(0, 7)])
        lleno(0, 7)
        a, b = pon(pele, 1.74, .85, .9, dur, 3), pon(MARADONA, 1.66, -.85, .9, dur, 9)
        a.expresion(1, "picaro")
        a.expresion(fr(2.35), "sorpresa")
        b.expresion(1, "enfadado")
        b.expresion(fr(2.35), "grito")
        for p in (a, b):
            manos_cabeza(p, fr(2.6))
        re = _vacio("reja", (0, 0, 0))
        or_ = mat("oro_v", srgb(240, 176, 50), .3, coat=.6)
        for k in range(9):
            x = -2.0 + k * .5
            _cilindro(f"rj{k}", (x, 2.0, 0), (x, 2.0, 3.0), .05, or_, re, 14)
        for z in (.12, 2.95):
            _caja(f"rjt{z}", (0, 2.0, z), (4.3, .14, .14), or_, re, bisel=.02)
        for t, z in ((0, 7), (2.1, 7), (2.3, 0), (2.36, .22), (2.43, 0)):
            key(re, fr(t), location=(0, 0, z))
        ca = _vacio("cartel", (0, 2.2, 3.75))
        _caja("car", (0, 0, 0), (3.9, .1, 1.25), mat("cartel_r", srgb(210, 26, 36), .5), ca, bisel=.05)
        for i, (tx, z, s) in enumerate((("SOLO EUROPEOS", .27, .46), ("HASTA 1995", -.27, .46))):
            o = numero(f"cart{i}", tx, (0, 0, 0), s, mat("cart_l", srgb(255, 255, 255) if i == 0 else srgb(255, 220, 60), .4))
            o.parent = ca
            o.location = (0, .08, z)
        for t, z in ((0, 9), (1.75, 9), (1.95, 3.75)):
            key(ca, fr(t), location=(0, 2.2, z))
        for k in range(6):
            key(ca, fr(1.95) + k * 4, rotation_euler=(0, .1 * (-1) ** k / (1 + k * .6), 0))
        e.cifra(3.4, 9, "¡PROHIBIDO!", "PARA PELÉ Y MARADONA", "rojo", y=1090)
        c = Vector((0, .9, 0))
        cara = dict(t=0, sigue=a.pos, de=((.3, 3.5, 1.75), (.12, 2.3, 1.65)), mira=((0, 0, 1.52), (0, 0, 1.6)), lente=40)
        j = lambda t, d, z, al: dict(t=t, sigue=lambda _: c, de=((.7, d, z), (.2, d - .7, z)), mira=((0, 0, al), (0, 0, al)), lente=28)
        e.planos([cara, medio(1.0, b, -.5, 4.6), j(1.7, 7.6, 1.5, 2.2), pp(2.65, a, .25), pp(3.1, b, -.25), j(3.45, 7.6, 1.5, 2.25)],
                 latigos=[1.0], temblores=[(1.95, 6, .04), (2.3, 9, .08)])
        return e

    def s_pele(sc, dur):
        """rehízo .93 · cuentas 1,33 · Pelé 2,01 · siete 2,63."""
        e = montar(sc, "pele", dur, [(0, 7), (1.75, 7), (2.6, 14)])
        lleno(0, 7)
        a, m = pon(pele, 1.74, XL - .2, .9, dur, 3), pon(MESSI, 1.7, XM + .2, .9, dur, 9)
        a.expresion(1, "sorpresa")
        a.expresion(fr(1.9), "grito")
        brazos_arriba(a, fr(2.0), .9)
        m.expresion(1, "picaro")
        m.expresion(fr(2.1), "sorpresa")
        jarras(m, 1)
        for i in range(7):
            vuela(7 + i, 1.8 + i * .13, (XL + (i - 3) * .5, 1.2, 4.6), True)
        # revista que baja y se abre
        rv = _vacio("revista", (XL - .2, 1.7, 1.2))
        for s in (-1, 1):
            h = _vacio(f"hoja{s}", (0, 0, 0))
            h.parent = rv
            _caja(f"hoj{s}", (s * .42, 0, 0), (.82, .04, 1.1), mat("papel", srgb(252, 248, 236), .7), h, bisel=.01)
            for k in range(5):
                _caja(f"ren{s}{k}", (s * .42, .03, .36 - k * .18), (.6 if k % 2 else .5, .015, .06), mat("tinta_r", srgb(60, 60, 80) if k else srgb(220, 40, 50), .7), h)
            key(h, fr(.35), rotation_euler=(0, 0, s * 1.35))
            key(h, fr(.8), rotation_euler=(0, 0, s * .18))
        for t, z in ((0, 4.2), (.35, 1.2), (1.55, 1.2), (1.8, 5.5)):
            key(rv, fr(t), location=(XL - .2, 1.75, z))
        e.cifra(2.02, 9, "{}", "LE TOCABAN A PELÉ", "celeste", [(1.75, 0), (2.6, 7)], y=1130)
        e.planos([medio(0, a, .6, 5.0), vit(1.35, XL, -1.7, 6.0, 4.3), pp(2.0, a, .3), pp(2.42, m, -.3)], latigos=[0, 2.42], temblores=[(1.8, 24, .025), (2.63, 6, .05)])
        return e

    def s_cierre(sc, dur):
        """vitrina .73 · seis leyendas 1,31 · siete 2,25 · Messi 2,89 · ocho 4,01."""
        e = montar(sc, "cierre", dur, [(0, 14), (.65, 14), (1.1, 7)], [(0, -1), (3.95, -1), (4.05, 8)], abre=3.95)
        lleno(0, 7)
        for i in range(7, 14):
            b = balon_oro(f"fa{i}", .19, True)
            x, z = HUECO[i]
            b.location = (XL + x, YV + .05, z)
            t = .65 + (i - 7) * .06
            key(b, fr(t), scale=(1, 1, 1))
            key(b, fr(t) + 3, scale=(1.5,) * 3)
            key(b, fr(t) + 5, scale=(.001,) * 3)
        ls = [pon(f, h, x, y, dur, 5 + i * 3) for i, (f, h, x, y) in enumerate(((pele, 1.74, 2.9, .9), (CR7, 1.84, 1.5, .9), (ZIDANE, 1.84, .55, -.5)))]
        m = pon(MESSI, 1.7, XM + .1, 1.0, dur, 9)
        for i, p in enumerate(ls):
            p.expresion(1, ("sorpresa", "feliz", "feliz")[i])
            p.expresion(fr(1.4), "picaro")
            p.expresion(fr(4.05), "sorpresa")
        manos_cabeza(ls[1], fr(4.2))
        m.expresion(1, "picaro")
        m.expresion(fr(4.0), "feliz")
        jarras(m, 1)
        fiesta(m, fr(4.02), fr(dur) + 6, tuple(m.q), math.pi, .2)
        confeti_desde((XM, .4, 0), 2.6, 4.2, 150, fr(4.0), fr(dur) + 20, 21)
        e.chapa(2.85, 3.85, "MESSI", m.root, 2.35, AZU)
        e.cifra(.7, 1.3, "NO CUENTAN", "", "rojo", y=1130)
        e.cifra(2.22, 2.85, "7", "ENTRE SEIS", "verde", y=1130)
        e.cifra(4.02, 9, "8", "ÉL SOLO", "amarillo", y=1130)
        e.fx("golpe", t0=4.02, dur=.35)
        c = Vector((1.7, .9, 0))
        e.planos([vit(0, XL, -1.7, 6.0, 4.3), dict(t=1.25, sigue=lambda _: c, de=((.8, 5.8, 1.5), (.4, 5.3, 1.5)), mira=((0, 0, 1.25), (0, 0, 1.25)), lente=28),
                  pp(2.2, ls[1], .3), pp(2.82, m, -.3, .34), vit(3.65, XM, 1.7, 5.8, 4.3), general(4.45, 9.0, -.6, 2.0)], latigos=[0, 2.82], temblores=[(.65, 12, .03), (4.0, 10, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
