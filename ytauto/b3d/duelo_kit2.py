"""Añadidos al kit de duelos para los vídeos 252 a 272: más jugadores, la bota de oro de la pierna buena y borrar una pierna a la pata coja."""
from .duelo import bpy, fr

if bpy is not None:
    from .duelo_kit import *
    from .duelo_kit import _A, _B, _BR, _M, _caja, _cilindro, _metalico, _torno, _u, _vacio
    from .famosos import *

    caja, cilindro, torno, vacio = _caja, _cilindro, _torno, _vacio               # con nombre público: `import *` no trae los de guion bajo
    NEG2, CEL2, ESP, POR = (24, 24, 30), (120, 190, 236), (206, 24, 36), (176, 20, 40)
    _E = dict(pan=(30, 40, 96), med=(30, 40, 96), rib=AMA)                          # España
    _V = dict(pan=BLA, med=BLA, rib=(196, 160, 70))
    G.update({
        "lewa": (lambda: jug("lewa", BLA, "9", "raya", "castano", "clara", pan=(214, 30, 48), med=BLA, rib=(214, 30, 48)), 1.85),
        "ibra": (lambda: jug("ibra", AMA, "10", "raya", "castano", "media", pan=(30, 80, 170), med=AMA, rib=(30, 80, 170), bar=True, mel=.2), 1.95),
        "suarez_uru": (lambda: jug("suarez", CEL2, "9", "pinchos", "negro", "media", pan=NEG2, med=NEG2), 1.81),
        "suarez_mia": (lambda: jug("suarez", (244, 160, 190), "9", "pinchos", "negro", "media", rib=NEG2), 1.81),
        "romario": (lambda: jug("romario", AMA, "11", "rapado", "negro", "morena", **_BR), 1.68),
        "eusebio": (lambda: jug("eusebio", POR, "13", "rapado", "negro", "oscura", pan=BLA, med=POR, rib=(20, 110, 60)), 1.75),
        "distefano": (lambda: jug("distefano", ALB, "9", "raya", (176, 140, 92), "clara", **_A), 1.78),
        "distefano_mad": (lambda: jug("distefano", BLA, "9", "raya", (176, 140, 92), "clara", **_M), 1.78),
        "villa": (lambda: jug("villa", ESP, "7", "cresta", "negro", "clara", bar=False, **_E), 1.75),
        "raul": (lambda: jug("raul", ESP, "10", "raya", "negro", "clara", **_E), 1.80),
        "raul_mad": (lambda: jug("raul", BLA, "7", "raya", "negro", "clara", **_M), 1.80),
        "torres": (lambda: jug("torres", ESP, "9", "raya", "rubio", "clara", mel=.18, **_E), 1.86),
        "santillana": (lambda: jug("santillana", BLA, "9", "rizos", "castano", "clara", **_M), 1.78),
        "cesar": (lambda: jug("cesar", AZB, "9", "raya", "negro", "media", **_B), 1.76),
        "kubala": (lambda: jug("kubala", AZB, "10", "raya", "rubio", "clara", **_B), 1.77),
        "samitier": (lambda: jug("samitier", AZB, "8", "raya", "negro", "clara", **_B), 1.74),
        "ronaldinho_bra": (lambda: jug("ronaldinho", AMA, "10", "rizos", (20, 14, 10), (120, 78, 50), mel=.32, **_BR), 1.80),
        "rivaldo_bra": (lambda: jug("rivaldo", AMA, "10", "raya", "negro", "media", **_BR), 1.84),
        "figo_por": (lambda: jug("figo", POR, "7", "raya", "negro", "media", pan=(20, 100, 60), med=POR, rib=(20, 110, 60)), 1.80),
    })

    ZUR, DER = "R", "L"                                                            # en el muñeco, L y R son las del que mira: su izquierda es R

    def bota_de(p, lado, col, s=1.7, emit=.9, nombre="bota_oro"):
        """Bota grande de un color en un pie, para que se vea de lejos. lado: ZUR o DER."""
        o = bpy.data.objects[f"{p.n}_bota{lado}"]
        m = mat(nombre, srgb(*col), .25, emit=emit)
        o.data.materials.clear()
        o.data.materials.append(m)
        o.scale = tuple(v * s for v in o.scale)
        o.location.y -= .03
        return o

    def bota_oro(p, lado=ZUR, s=1.7):
        """La pierna buena: de oro y brillante."""
        return bota_de(p, lado, (255, 196, 30), s)

    def pie(t, p, lado=1, d=3.3, lente=27, z=1.0):
        """La bota en primer término y él detrás, desde abajo."""
        return dict(t=t, sigue=p.pos, de=((lado * 1.0, d, .3), (lado * .8, d - .25, .35)), mira=((0, 0, z - .05), (0, 0, z)), lente=lente)

    def patea(p, t, lado=ZUR):
        """Enseña la bota: levanta la pierna hacia la cámara y la mantiene casi un segundo."""
        i = 0 if lado == "L" else 1
        h, r = [.1, .1], [.1, .1]
        p.pose(max(1, fr(t) - 5), hips=(0, 0), knees=(.05, .05), shoulders=((0, .3), (0, -.3)), elbows=(-.3, -.3))
        h[i], r[i] = -1.25, .15
        for k, z in ((4, 1.0), (16, .85), (26, 1.0)):
            q = list(h)
            q[i] *= z
            p.pose(fr(t) + k, hips=tuple(q), knees=tuple(r), shoulders=((.3, .7), (.3, -.7)), elbows=(-.3, -.3), lean=-.16)

    def balsa(m, quien, x, sem, y=1.5, col=(255, 140, 40), **k):
        """Jugador de pie en un flotador redondo que sube con el agua de una `inundacion`."""
        o = torno("balsa", [(0, 0), (.8, 0), (.95, .1), (.95, .2), (.8, .28), (.66, .2), (0, .2)], mat("balsa", srgb(*col), .5, coat=.3), 40)
        z = lambda t: m.nv(t) - .02 + .03 * math.sin(t * 3.6)
        for f in range(1, fr(m.e.dur) + 6):
            key(o, f, location=(x, y, z((f - 1) / FPS)))
        return pon(m.e, quien, lambda t: Vector((x, y, z(t) + .2)), m.e.dur, sem, **k)

    def pata_coja(p, t0, t1, lado=ZUR, cada=.42, alto=.16, pos=None):
        """Recoge la pierna `lado` y va a saltitos con la otra. Devuelve la función de salto (metros en t) por si hay que sumarla a su sitio."""
        i = 0 if lado == "L" else 1
        t, k = t0, 0
        while t <= t1:
            sube = k % 2
            h, r = [0, 0], [0, 0]
            h[i], r[i] = -.75, 1.95
            h[1 - i], r[1 - i] = (-.1, .12) if sube else (-.35, .7)
            s = .9 if sube else .55
            p.pose(fr(t), hips=tuple(h), knees=tuple(r), shoulders=((-.1, 1.0 * s + .4), (-.1, -1.0 * s - .4)), elbows=(-.3, -.3), lean=.04, pelvis_z=alto if sube else -.07)
            t += cada / 2
            k += 1

    def aspa(nombre, punto, t0, t1, dur, s=.5, col=(232, 24, 44)):
        """Una X roja que aparece de golpe en punto(t) y se queda hasta t1: lo que se borra."""
        v = _vacio(nombre, (0, 0, -70))
        m = mat("aspa", srgb(*col), .5, emit=1.2)
        for g in (PI / 4, -PI / 4):
            _caja(f"{nombre}{g:.1f}", (0, 0, 0), (1.0, .09, .22), m, v, (0, g, 0), bisel=.03)
        key(v, 1, location=(0, 0, -70), scale=(.01,) * 3)
        key(v, max(1, fr(t0) - 1), location=(0, 0, -70), scale=(.01,) * 3)
        for f in range(fr(t0), fr(min(t1, dur)) + 4):
            u = min(1, (f - fr(t0)) / 6)
            key(v, f, location=punto((f - 1) / FPS), scale=(s * (2.2 - 1.2 * u),) * 3)
        f = fr(min(t1, dur)) + 5                                       # primero encoge y luego se va: si no, el desenfoque deja una mancha
        key(v, f, location=punto((f - 1) / FPS), scale=(.01,) * 3)
        key(v, f + 2, location=(0, 0, -70), scale=(.01,) * 3)
        return v

    def de_pie(m, quien, i, sem, **k):
        """De pie en la punta del cohete i, con las piernas a la vista (m.piloto las mete en la cabina)."""
        d = torno(f"tapa{i}", [(0, 0), (.66, 0), (.7, .05), (.66, .1), (0, .1)], mat("tapa", srgb(236, 240, 250), .35, coat=.5), 40)
        z = lambda t: .55 + m.zs[i](t) + 2.15
        for f in range(1, fr(m.e.dur) + 6):
            key(d, f, location=(m.xs[i], 0, z((f - 1) / FPS)))
        return pon(m.e, quien, lambda t: Vector((m.xs[i], 0, z(t) + .1)), m.e.dur, sem, **k)

    def pasos(*ps):
        """[(t, v)] a claves de marcador que cambian de golpe."""
        r, v0 = [], None
        for t, v in ps:
            if v0 is not None:
                r.append((t - .01, v0))
            r.append((t, v))
            v0 = v
        return r

    def tirando(t, p, lado, d=3.5, z=1.55, lente=31):
        """Tira y afloja: tres cuartos de uno del equipo `lado`, con sitio encima para su nombre o su copa."""
        return dict(t=t, sigue=p.pos, de=((-lado * .9, d, 1.7), (-lado * .7, d - .35, 1.65)), mira=((0, 0, z), (0, 0, z + .02)), lente=lente)

    def polvo(m, lado, i, t):
        """Polvo al caer el jugador i del equipo `lado` de la cuerda m."""
        humo((lado * (1.75 + i * 1.16) + m.x(t + .34), .3, .1), t + .32, (214, 190, 160), 10, .6, 3 + i)

    def flota(m, quien, x, y, sem, **k):
        """Alguien que ya se cayó: flota en la `inundacion` con la cabeza fuera y moviendo los brazos."""
        p = pon(m.e, quien, lambda t: Vector((x, y, m.nv(t) - 1.02 + .07 * math.sin(t * 5 + sem))), m.e.dur, sem, **k)
        agita(p, 0, m.e.dur, .16)
        return p

    _B2 = (20, 20, 26)
    G.update({                                                                   # uno por club, con su camiseta
        "koeman": (lambda: jug("koeman", (160, 24, 60), "4", "raya", "rubio", "clara", pan=AZB, med=AZB, ray=((20, 60, 150), 5)), 1.81),
        "koeman_nar": (lambda: jug("koeman", (250, 120, 24), "4", "raya", "rubio", "clara", rib=AZB), 1.81),
        "kaka_mil": (lambda: jug("kaka", (206, 20, 36), "22", "raya", "castano", "clara", pan=BLA, med=_B2, ray=(_B2, 7)), 1.84),
        "milan": (lambda: jug("milan", (206, 20, 36), "3", "raya", "castano", "clara", pan=BLA, med=_B2, ray=(_B2, 7)), 1.86),
        "river": (lambda: jug("river", BLA, "9", "raya", "castano", "clara", pan=_B2, med=BLA, rib=(214, 24, 40), mel=.3), 1.80),
        "united": (lambda: jug("united", (214, 30, 34), "7", "pinchos", "rubio", "clara", pan=BLA, med=_B2), 1.79),
        "buffon": (lambda: jug("buffon", (250, 206, 40), "1", "raya", "negro", "clara", pan=_B2, med=_B2, rib=_B2, bar=False), 1.92),
        "flamengo": (lambda: jug("flamengo", (206, 20, 36), "10", "rizos", "negro", "morena", pan=BLA, med=(206, 20, 36), ray=(_B2, 5)), 1.78),
        "sevilla": (lambda: jug("sevilla", BLA, "9", "pinchos", "negro", "media", rib=(214, 24, 40)), 1.80),
        "valencia": (lambda: jug("valencia", BLA, "10", "raya", "castano", "clara", pan=_B2, med=_B2, rib=(250, 140, 30), bar=False), 1.84),
        "atleti": (lambda: jug("atleti", (214, 24, 40), "8", "rizos", "negro", "morena", pan=(30, 60, 150), med=(214, 24, 40), ray=(BLA, 5)), 1.80),
        "athletic": (lambda: jug("athletic", (214, 24, 40), "11", "raya", "castano", "clara", pan=_B2, med=_B2, ray=(BLA, 7), bar=True), 1.86),
        "inter": (lambda: jug("inter", (24, 70, 170), "10", "raya", "negro", "media", pan=_B2, med=_B2, ray=(_B2, 7)), 1.82),
        "bayern": (lambda: jug("bayern", (220, 24, 44), "13", "raya", "castano", "clara", rib=BLA), 1.84),
        "dortmund": (lambda: jug("dortmund", (252, 218, 30), "10", "rizos", "castano", "clara", pan=_B2, med=(252, 218, 30), rib=_B2), 1.78),
        "hamburgo": (lambda: jug("hamburgo", BLA, "7", "rizos", "negro", "clara", pan=(214, 24, 40), med=(30, 90, 190), rib=(30, 90, 190)), 1.76),
        "juve": (lambda: jug("juve", BLA, "10", "raya", "castano", "clara", pan=BLA, med=BLA, ray=(_B2, 7), rib=_B2), 1.82),
        "xavi": (lambda: jug("xavi", (160, 24, 60), "6", "raya", "negro", "clara", pan=AZB, med=AZB, ray=((20, 60, 150), 5)), 1.76),
    })
