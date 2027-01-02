"""Piezas comunes de los duelos 231-251: jugadores, colocación, planos y paisajes. Motor: duelo.py. Pruebas: duelo_mundos.py.
Convenio: la cámara está en +y y +x sale a la izquierda; un personaje con giro π mira a cámara."""
from __future__ import annotations

import math
import random

from .duelo import FPS, bpy, fr, valor

ROJ, CEL, VER, AZU, MOR, NAR, NEG, GRA = ((205, 26, 48), (40, 130, 215), (22, 150, 80), (36, 50, 150), (112, 54, 190), (236, 120, 20),
                                          (40, 42, 56), (150, 20, 56))
PI = math.pi

if bpy is not None:
    from mathutils import Vector

    from .core import attach, key, mat, sphere, srgb
    from .duelo import _alto, _caja, _cilindro, _vacio, aparta, copia, esfera, nubes, pelota
    from .famosos import (CR7, HAALAND, KANE, LAMINE, MARADONA, MBAPPE, MESSI, NEYMAR, RAMOS, RONALDINHO, ZIDANE, barba, melena, rayas)
    from .personaje import HEAD_C, Personaje
    from .video_iberia import numero
    from .video_maldicion import _torno, confeti_desde, copa_mundo
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    # ------------------------------------------------------------------ jugadores
    PIEL = {"clara": (250, 206, 178), "media": (232, 184, 146), "morena": (206, 152, 112), "oscura": (112, 72, 48), "negra": (84, 54, 38)}
    PELO = {"negro": (22, 16, 12), "castano": (78, 50, 30), "rubio": (222, 184, 110), "cano": (196, 196, 200)}

    def _u(n):
        """Nombre sin usar en la escena: el mismo jugador puede salir dos veces con distinta camiseta (materiales por nombre)."""
        while n + "_codoL" in bpy.data.objects:
            n += "b"
        return n

    def jug(n, cam, num="9", pelo="raya", col="castano", piel="clara", pan=None, med=None, rib=(255, 255, 255), ray=None, bar=None, mel=0, ojos=(70, 46, 26)):
        """Jugador genérico. ray=(otro color, nº de rayas); bar=densa sí/no; mel=largo de la melena."""
        pc = PELO.get(col, col)
        p = Personaje(_u(n), kit=cam, num=num, pelo=pelo, pelo_col=pc, piel=PIEL.get(piel, piel), ojos=ojos, pantalon=pan or cam, medias=med or pan or cam,
                      ribete=rib).build()
        if ray:
            rayas(p, cam, ray[0], n=ray[1])
        if bar is not None:
            barba(p, tuple(min(255, int(c * 1.15 + 6)) for c in pc), densa=bar)
        if mel:
            melena(p, pc, mel)
        return p

    def tinte(p, cam, pan=None, med=None, rib=None):
        """Cambia los colores de un famoso de camiseta lisa."""
        for m, c in ((p.m_shirt, cam), (p.m_shorts, pan or cam), (p.m_socks, med or pan or cam), (p.m_trim, rib)):
            if c:
                m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*srgb(*c)[:3], 1)
        return p

    BLA, AZB, GRB, ORO = (250, 250, 252), (26, 44, 130), (164, 22, 60), (250, 200, 40)
    _B = dict(pan=AZB, med=AZB, rib=ORO, ray=(GRB, 9))                            # Barcelona
    _M = dict(pan=BLA, med=BLA, rib=(196, 160, 70))                               # Madrid
    _A = dict(pan=(22, 22, 30), med=(245, 245, 250), rib=(120, 185, 235), ray=((120, 185, 235), 15))   # Argentina
    _BR = dict(pan=(30, 90, 200), med=BLA, rib=(0, 140, 70))                      # Brasil
    ALB, AMA = (245, 245, 250), (252, 214, 30)

    # nombre -> (función, altura)
    G = {
        "cr": (lambda: CR7(_u("cr7")), 1.84), "cr_mad": (lambda: tinte(CR7(_u("cr7")), BLA, rib=(196, 160, 70)), 1.84),
        "cr_utd": (lambda: tinte(CR7(_u("cr7")), (206, 24, 34), BLA, (24, 24, 30), BLA), 1.84),
        "cr_nas": (lambda: tinte(CR7(_u("cr7")), (250, 206, 30), (30, 70, 190), (250, 206, 30), (30, 70, 190)), 1.84),
        "cr_juv": (lambda: tinte(CR7(_u("cr7")), (240, 240, 244), (24, 24, 30), (24, 24, 30), (24, 24, 30)), 1.84),
        "messi": (lambda: MESSI(_u("messi")), 1.70),
        "messi_bar": (lambda: jug("messi", AZB, "10", "raya", (92, 58, 32), (238, 192, 158), bar=True, **_B), 1.70),
        "messi_mia": (lambda: jug("messi", (244, 160, 190), "10", "raya", (92, 58, 32), (238, 192, 158), bar=True, rib=(24, 24, 30)), 1.70),
        "mbappe": (lambda: MBAPPE(_u("mbappe")), 1.78), "mbappe_mad": (lambda: tinte(MBAPPE(_u("mbappe")), BLA, rib=(196, 160, 70)), 1.78),
        "haaland": (lambda: HAALAND(_u("haaland")), 1.92), "haaland_cit": (lambda: tinte(HAALAND(_u("haaland")), (120, 184, 232), BLA, (120, 184, 232), BLA), 1.92),
        "lamine": (lambda: LAMINE(_u("lamine")), 1.78),
        "lamine_bar": (lambda: jug("lamine", AZB, "10", "rizos", (16, 12, 10), (132, 84, 54), **_B), 1.78),
        "kane": (lambda: KANE(_u("kane")), 1.86), "ramos": (lambda: RAMOS(_u("ramos")), 1.84),
        "ramos_mad": (lambda: tinte(RAMOS(_u("ramos")), BLA, rib=(196, 160, 70)), 1.84),
        "zidane": (lambda: ZIDANE(_u("zidane")), 1.84), "zidane_mad": (lambda: tinte(ZIDANE(_u("zidane")), BLA, rib=(196, 160, 70)), 1.84),
        "ronaldinho": (lambda: RONALDINHO(_u("ronaldinho")), 1.80),
        "ronaldinho_bar": (lambda: jug("ronaldinho", AZB, "10", "rizos", (20, 14, 10), (120, 78, 50), mel=.32, **_B), 1.80),
        "neymar_bar": (lambda: jug("neymar", AZB, "11", "rizos", (48, 32, 20), (196, 140, 100), bar=False, **_B), 1.75),
        "rivaldo": (lambda: jug("rivaldo", AZB, "10", "rapado", "negro", "morena", **_B), 1.84),
        "etoo": (lambda: jug("etoo", AZB, "9", "rapado", "negro", "negra", **_B), 1.80),
        "suarez": (lambda: jug("suarez", AZB, "9", "pinchos", "negro", "media", **_B), 1.81),
        "figo": (lambda: jug("figo", BLA, "10", "raya", "negro", "media", **_M), 1.80),
        "beckham": (lambda: jug("beckham", (206, 24, 34), "7", "pinchos", "rubio", "clara", pan=BLA, med=(24, 24, 30)), 1.82),
        "beckham_mad": (lambda: jug("beckham", BLA, "23", "pinchos", "rubio", "clara", mel=.16, **_M), 1.82),
        "beckham_ing": (lambda: jug("beckham", BLA, "7", "pinchos", "rubio", "clara", pan=(24, 30, 72), med=BLA, rib=(206, 24, 34)), 1.82),
        "nazario": (lambda: jug("nazario", AMA, "9", "calvo", "negro", "morena", **_BR), 1.82),
        "nazario_mad": (lambda: jug("nazario", BLA, "9", "calvo", "negro", "morena", **_M), 1.82),
        "kaka": (lambda: jug("kaka", BLA, "8", "raya", "castano", "clara", **_M), 1.84),
        "owen": (lambda: jug("owen", BLA, "11", "pinchos", "castano", "clara", **_M), 1.74),
        "bale": (lambda: jug("bale", BLA, "11", "raya", "castano", "clara", mel=.14, **_M), 1.84),
        "benzema": (lambda: jug("benzema", BLA, "9", "rapado", "negro", "morena", bar=True, **_M), 1.84),
        "pele": (lambda: jug("pele", AMA, "10", "rapado", "negro", (98, 62, 40), **_BR), 1.76),
        "pele_san": (lambda: jug("pele", BLA, "10", "rapado", "negro", (98, 62, 40), rib=(24, 24, 30)), 1.76),
        "maradona": (lambda: MARADONA(_u("diego")), 1.67),
        "batistuta": (lambda: jug("batistuta", ALB, "9", "pinchos", (196, 146, 78), "clara", bar=False, mel=.34, **_A), 1.84),
        "crespo": (lambda: jug("crespo", ALB, "11", "rapado", "negro", "media", mel=.22, **_A), 1.82),
        "juninho": (lambda: jug("juninho", BLA, "8", "raya", "negro", "media", rib=(200, 24, 40)), 1.78),
        "marcelinho": (lambda: jug("marcelinho", (246, 246, 248), "7", "rapado", "negro", "morena", pan=(24, 24, 30), med=(246, 246, 248), rib=(24, 24, 30)), 1.72),
    }

    def pon(e, quien, pos, dur, sem=1, t0=-1.0, t1=99.0, giro=PI, alto=None, cada=1, cara="feliz"):
        """Personaje de G (o función) en pos(t) o en un punto fijo, visible de t0 a t1. Devuelve el Personaje con .pos."""
        f, h = G[quien] if isinstance(quien, str) else (quien, 1.8)
        aparta()
        p = _alto(f(), alto or h)
        p.root["fisica"] = True
        p.reposo(1)
        fija = not callable(pos)
        ps = (lambda t, v=Vector(pos): v) if fija else (lambda t: Vector(pos(t)))
        g = giro if callable(giro) else (lambda t, g=giro: g)
        lejos = Vector((3.0 * len([o for o in bpy.data.objects if o.name.endswith("_codoL")]), 0, -70))
        for k in range(1, fr(dur) + 6, cada if not fija or t0 > 0 or t1 < dur or callable(giro) else 10 ** 6):
            t = (k - 1) / FPS
            key(p.root, k, location=ps(t) if t0 <= t < t1 else lejos, rotation_euler=(0, 0, g(t)))
        p.expresion(1, cara)
        vida(p, dur, sem)
        p.pos, p.h = ps, alto or h
        return p

    def nombre(e, t0, t1, texto, p, col, k=1.5):
        """Etiqueta con el nombre justo encima del pelo."""
        e.chapa(t0, t1, texto, p.root, p.h * k, col)

    def caras(p, *cl):
        for t, c in cl:
            p.expresion(fr(t), c)

    def corre(p, t0, t1, v, amp=1.0):
        """Zancadas en el sitio (o encima de algo que rueda): v = metros por segundo, número o función."""
        fase = 0.0
        for k in range(fr(t0), fr(t1) + 1, 2):
            t = (k - 1) / FPS
            vv = v(t) if callable(v) else v
            fase += min(.75, vv * 2 / FPS / .62)
            if vv > .25:
                p.zancada(k, fase, amp=amp * min(1.25, .55 + vv / 7), inclina=min(.22, vv * .02))
            else:
                p.reposo(k)

    def bota(p, t0, t1, cada=.26):
        """Brazos arriba que suben y bajan."""
        k, t = 0, t0
        while t <= t1:
            brazos_arriba(p, fr(t), 2.4 if k % 2 else 2.0, .12 if k % 2 else -.12)
            t += cada
            k += 1

    def agita(p, t0, t1, cada=.14):
        """Aspavientos: se cae, se hunde o pierde el equilibrio."""
        k, t = 0, t0
        while t <= t1:
            s = 1 if k % 2 else -1
            p.pose(fr(t), shoulders=((-.5, 1.9 + .5 * s), (-.5, -1.9 + .5 * s)), elbows=(-.3, -.3), knees=(.6 + .4 * s, .6 - .4 * s), hips=(-.4 * s, .4 * s), lean=.12 * s)
            t += cada
            k += 1

    # ------------------------------------------------------------------ planos (relativos a p.pos)
    def _z(p):
        return (p.h if hasattr(p, "h") else 1.8) / 1.8

    def pp(t, p, lado=.3, sube=.34, d=3.6, lente=36):
        """Primer plano: la cara queda bajo los contadores y encima de los subtítulos."""
        z = _z(p)
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.62 * z), (lado * .5, d - .5, 1.58 * z)), mira=((0, 0, (1.3 + sube) * z), (0, 0, (1.32 + sube) * z)), lente=lente)

    def medio(t, p, lado=.8, d=6.0, z=1.5, mz=1.25, lente=29):
        return dict(t=t, sigue=p.pos, de=((lado, d, z), (lado * .5, d - .7, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def bajo(t, p, lado=1.4, d=4.4, z=-1.2, lente=26):
        return dict(t=t, sigue=p.pos, de=((lado, d, z), (lado * .8, d - .2, z + .25)), mira=((0, 0, 1.15), (0, 0, 1.25)), lente=lente)

    def picado(t, p, lado=1.6, d=4.6, z=4.6, lente=26):
        return dict(t=t, sigue=p.pos, de=((lado, d, z), (lado * .8, d - .3, z - .3)), mira=((0, 0, .8), (0, 0, .9)), lente=lente)

    def toma(t, de0, de1, m0, m1=None, sigue=None, lente=30, frena=False):
        """Plano libre: cámara de→a y mira de→a."""
        return dict(t=t, sigue=sigue, de=(de0, de1), mira=(m0, m1 or m0), lente=lente, frena=frena)

    # ------------------------------------------------------------------ paisajes
    def _arbol(nombre, loc, s, tipo, padre=None):
        tr = mat("tronco", srgb(122, 80, 48), .9)
        if tipo == "pino":
            ho, ni = mat("pino", srgb(38, 120, 84), .85), mat("pino_n", srgb(244, 249, 255), .9)
            _cilindro(f"{nombre}t", (loc[0], loc[1], loc[2]), (loc[0], loc[1], loc[2] + .7 * s), .12 * s, tr, padre, 10)
            for k in range(3):
                z = loc[2] + (.55 + .72 * k) * s
                _torno(f"{nombre}h{k}", [(0, 0), ((.95 - .24 * k) * s, 0), (0, 1.15 * s)], ho, 14, (loc[0], loc[1], z), padre)
                _torno(f"{nombre}n{k}", [((.62 - .16 * k) * s, .42 * s), (0, 1.2 * s)], ni, 14, (loc[0], loc[1], z + .02), padre)
        elif tipo == "palma":
            ho = mat("palma", srgb(46, 160, 84), .8)
            a = Vector(loc)
            for k in range(5):
                b = a + Vector((.14 * s * (k % 2 + .4), 0, .62 * s))
                _cilindro(f"{nombre}t{k}", a, b, (.13 - .012 * k) * s, tr, padre, 10)
                a = b
            for k in range(7):
                g = 2 * PI * k / 7
                o = esfera(f"{nombre}h{k}", a + Vector((math.cos(g) * .7 * s, math.sin(g) * .7 * s, .02)), (.8 * s, .17 * s, .06 * s), ho, padre, 12)
                o.rotation_euler = (0, .42, g)
        else:
            ho = mat("copa_a", srgb(92, 172, 70), .85)
            _cilindro(f"{nombre}t", loc, (loc[0], loc[1], loc[2] + 1.1 * s), .15 * s, tr, padre, 10)
            for k, (dx, dz, r) in enumerate(((0, 1.75, .8), (.5, 1.45, .55), (-.5, 1.5, .58), (.1, 2.2, .5))):
                esfera(f"{nombre}h{k}", (loc[0] + dx * s, loc[1], loc[2] + dz * s), (r * s,) * 3, ho, padre, 14)

    def arboleda(tipo, n, caja, semilla=1, tam=(1.0, 1.7), z=0.0):
        """n árboles en caja ((x0, x1), (y0, y1)) dejando libre el centro."""
        rng = random.Random(semilla)
        for i in range(n):
            _arbol(f"ar{semilla}{i}", (rng.uniform(*caja[0]), rng.uniform(*caja[1]), z), rng.uniform(*tam), tipo)

    def montes(col, y=-34, n=9, alto=(6, 13), nieve=False, semilla=2, z=-1, ancho=46):
        rng = random.Random(semilla)
        m, ni = mat(f"monte{semilla}", srgb(*col), .95), mat("monte_n", srgb(248, 251, 255), .9)
        for i in range(n):
            x, h, r = -ancho + 2 * ancho * (i + rng.uniform(.1, .9)) / n, rng.uniform(*alto), rng.uniform(7, 11)
            yy = y - rng.uniform(0, 8)
            o = _torno(f"mo{semilla}{i}", [(r, 0), (r * .72, h * .3), (r * .4, h * .66), (r * .16, h * .92), (0, h)], m, 9, (x, yy, z))
            o.rotation_euler = (0, 0, rng.uniform(0, 3))
            if nieve:
                o = _torno(f"mn{semilla}{i}", [(r * .41, h * .655), (r * .165, h * .925), (0, h * 1.01)], ni, 9, (x, yy, z))
                o.rotation_euler = (0, 0, rng.uniform(0, 3))

    def banderines(y, z, cols, x0=-9, x1=9, n=26):
        """Guirnalda de banderines colgada entre dos postes."""
        cu = mat("cuerda_b", srgb(250, 250, 250), .7)
        ant = None
        for i in range(n + 1):
            u = i / n
            p = Vector((x0 + (x1 - x0) * u, y, z - 1.3 * 4 * u * (1 - u) * .5))
            if ant is not None:
                _cilindro(f"gu{y}{i}", ant, p, .018, cu, None, 6)
            ant = p
            _torno(f"bn{y}{i}", [(0, -.42), (.17, 0), (0, .001)], mat(f"ban{i % len(cols)}", srgb(*cols[i % len(cols)]), .7), 3, p + Vector((0, 0, -.02)))

    def grada(dur, y=-7.5, filas=4, ancho=15, cols=((220, 40, 60), (40, 120, 220), (250, 210, 50), (250, 250, 250)), semilla=5, z0=.5, base=(96, 104, 134), hueco=0.0):
        """Público de muñecos sencillos en gradas; bota cada uno a su ritmo. hueco: medio ancho libre en el centro."""
        rng = random.Random(semilla)
        ba = mat(f"grada{semilla}", srgb(*base), .8)
        for k in range(filas):
            _caja(f"gr{semilla}{k}", (0, y - k * .95, (z0 + k * .62) / 2), (ancho * 2, .95, z0 + k * .62), ba, bisel=.03)
        ps = [mat(f"fan_p{i}", srgb(*c), .6) for i, c in enumerate(((250, 206, 178), (206, 152, 112), (112, 72, 48)))]
        cs = [mat(f"fan_c{semilla}{i}", srgb(*c), .7) for i, c in enumerate(cols)]
        cab = [esfera(f"fan_k{semilla}{i}", (0, 0, -80), (.21, .2, .22), m, None, 12) for i, m in enumerate(ps)]
        cue = [esfera(f"fan_b{semilla}{i}", (0, 0, -80), (.23, .17, .34), m, None, 12) for i, m in enumerate(cs)]
        pel = esfera(f"fan_h{semilla}", (0, 0, -80), (.215, .2, .16), mat("fan_pelo", srgb(44, 30, 22), .8), None, 12)
        for k in range(filas):
            x = -ancho + .3
            while x < ancho - .2:
                if abs(x) > hueco:
                    v = _vacio(f"fan{semilla}{k}_{x:.1f}", (x + rng.uniform(-.06, .06), y - k * .95 + .1, z0 + k * .62))
                    copia(rng.choice(cue), v.name + "b", (0, 0, .3), padre=v)
                    copia(rng.choice(cab), v.name + "k", (0, 0, .78), padre=v)
                    copia(pel, v.name + "h", (0, -.03, .87), padre=v)
                    f, pa, h = rng.randrange(1, 9), rng.randrange(5, 9), rng.uniform(.05, .2)
                    zz, arr = v.location.z, False
                    while f < fr(dur) + pa:
                        v.location.z = zz + (h if arr else 0)
                        v.keyframe_insert("location", index=2, frame=f)
                        f, arr = f + pa, not arr
                x += rng.uniform(.56, .68)

    def suelo(col, z=0.0, tam=160, nombre="suelo", rug=.95):
        bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, 0, z))
        o = bpy.context.active_object
        o.name = nombre
        o.data.materials.append(mat(nombre + "_m", srgb(*col), rug))
        return o

    def lamina(claves, col=(26, 150, 214), tam=(70, 60), y=0.0, nombre="agua", fuerza=.5):
        """Lámina de agua con oleaje que sube o baja: claves [(t, z)] o altura fija."""
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, 0))
        o = bpy.context.active_object
        o.name, o.scale = nombre, (*tam, 1)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        m = bpy.data.materials.new(nombre)
        m.use_nodes = True
        nt, ln = m.node_tree.nodes, m.node_tree.links
        b = nt["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*srgb(*col), 1)
        b.inputs["Roughness"].default_value = .12
        b.inputs["Coat Weight"].default_value = .5
        tc, nz = nt.new("ShaderNodeTexCoord"), nt.new("ShaderNodeTexNoise")
        nz.noise_dimensions = "4D"
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 3
        ln.new(tc.outputs["Object"], nz.inputs["Vector"])
        fc = nz.inputs["W"].driver_add("default_value")
        fc.driver.type, fc.driver.expression = "SCRIPTED", "frame / 40"
        cr = nt.new("ShaderNodeValToRGB")                                    # crestas claras: parece agua de dibujo, no un espejo
        cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = .5, (*srgb(*col), 1)
        cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = .66, (*srgb(*[min(255, int(c * .6 + 120)) for c in col]), 1)
        ln.new(nz.outputs["Fac"], cr.inputs[0])
        ln.new(cr.outputs[0], b.inputs["Base Color"])
        bu = nt.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = fuerza, .1
        ln.new(nz.outputs["Fac"], bu.inputs["Height"])
        ln.new(bu.outputs["Normal"], b.inputs["Normal"])
        o.data.materials.append(m)
        if isinstance(claves, (int, float)):
            o.location.z = claves
        else:
            for f in range(1, int(claves[-1][0] * FPS) + 8, 2):
                o.location.z = valor(claves, (f - 1) / FPS)
                o.keyframe_insert("location", index=2, frame=f)
        return o

    def salpica(loc, t, col=(210, 240, 255), n=26, fuerza=1.0, semilla=1, padre=None):
        """Gotas que saltan de loc en el segundo t."""
        rng = random.Random(semilla + int(t * 100))
        m = mat(f"gota{col}", srgb(*col), .25, coat=.5)
        for i in range(n):
            o = esfera(f"go{semilla}{int(t * 100)}{i}", (0, 0, -70), (.001,) * 3, m, padre, 8)
            r, a = rng.uniform(.045, .13) * fuerza, rng.uniform(0, 2 * PI)
            v = Vector((math.cos(a) * rng.uniform(.6, 2.2), abs(math.sin(a)) * rng.uniform(.3, 1.8), rng.uniform(2.4, 5.2))) * fuerza
            key(o, fr(t) - 1, location=(0, 0, -70), scale=(.001,) * 3)
            for k in range(0, 27, 3):
                u = k / FPS
                key(o, fr(t) + k, location=Vector(loc) + v * u + Vector((0, 0, -5.2 * u * u)), scale=(r * (1 - .02 * k),) * 3)
            key(o, fr(t) + 28, location=(0, 0, -70), scale=(.001,) * 3)

    def humo(loc, t, col=(250, 246, 238), n=12, r=.9, semilla=1):
        """Polvo translúcido que se abre y se deshace (golpe, aterrizaje, cambio de ropa). Opacas y de color carne, las nubes parecían otra cosa."""
        from .fx import polvo
        x, y, z = loc
        suelo_ = z <= .12                                                    # aterrizaje: a ras de suelo; en el aire, más grande y más junto
        polvo((x, y, 0 if suelo_ else z), fr(t), n=n, r=r * (1.0 if suelo_ else .75), talla=.15 if suelo_ else .24,
              col=tuple(min(255, int(200 + c * .22)) for c in col), semilla=semilla, a_mano=True)

    def cartel(nombre, texto, loc, col, alto=.34, padre=None, ancho=None, tinta=(255, 255, 255)):
        """Placa de color con texto 3D de cara a cámara."""
        w = ancho or (.36 + len(texto) * alto * .68)
        tx = min(1.45 * alto, (w - .2) / (len(texto) * .54))
        _caja(nombre + "p", loc, (w, .09, alto * 1.75), mat(f"pl{col}", srgb(*col), .45, coat=.4), padre, bisel=.04)
        _caja(nombre + "m", (loc[0], loc[1] - .02, loc[2]), (w + .1, .07, alto * 1.75 + .1), mat("pl_marco", srgb(255, 255, 255), .5), padre, bisel=.05)
        numero(nombre + "t", texto, (loc[0], loc[1] + .06, loc[2]), tx, mat(f"pl_t{tinta}", srgb(*tinta), .4, emit=.15), parent=padre)

    # ------------------------------------------------------------------ comunes a los duelos 231-251
    def busto(t, p, lado=.8, d=4.0, z=1.5, lente=32):
        """Medio cuerpo, con sitio para los contadores arriba y la cifra debajo de la cara."""
        return dict(t=t, sigue=p.pos, de=((lado, d, 1.72), (lado * .7, d - .4, 1.66)), mira=((0, 0, z), (0, 0, z)), lente=lente)

    def cara(t, p, lado=.45, z=1.68, d=2.85, entra=.4, lente=34):
        """Primerísimo plano que se va acercando, con la cara entre el marcador y los subtítulos. Para abrir un vídeo o partir un plano largo."""
        return dict(t=t, sigue=p.pos, de=((lado, d, z + .12), (lado * .6, d - entra, z + .06)), mira=((0, 0, z), (0, 0, z)), lente=lente)

    def detras(t, m, lado, lejos=5.2, alto=2.5, entra=.7, mx=.8, mz=.9, y=2.9, lente=24, q=.6):
        """Tira y afloja en vertical, desde detrás del equipo `lado` (1 = izquierda de la pantalla): él delante y los rivales al fondo, a lo
        largo de la cuerda. De frente no caben los dos. q: parte del vaivén de la cuerda que sigue la cámara."""
        return dict(t=t, sigue=lambda u: Vector((q * m.x(u), 0, 0)), de=((lado * lejos, y, alto), (lado * (lejos - entra), y - .2, alto - .2)),
                    mira=((-lado * mx, 0, mz), (-lado * mx, 0, mz)), lente=lente)

    def enfila(t, m, lado, x=1.2, y=3.3, z=1.55, mx=1.9, mz=1.15, lente=22, q=.8):
        """Los de un lado de la cuerda, uno detrás de otro y de tres cuartos, desde encima del foso."""
        return dict(t=t, sigue=lambda u: Vector((q * m.x(u), 0, 0)), de=((-lado * x, y, z), (-lado * (x - .35), y - .35, z - .05)),
                    mira=((lado * mx, 0, mz), (lado * mx, 0, mz)), lente=lente)

    def esquina(t, p, lado, x=3.0, y=3.6, z=1.2, mx=1.9, mz=.6, entra=.35, lente=21):
        """Varios en fila (tubos, cohetes, bolas) desde el lado de p: él, en primer término, y los demás en diagonal detrás. Sube con p."""
        return dict(t=t, sigue=p.pos, de=((lado * x, y, z), (lado * (x - entra), y - .25, z)), mira=((-lado * mx, 0, mz), (-lado * mx, 0, mz)), lente=lente)

    def vertigo(t, p, lado=1, x=1.3, y=3.1, z=3.5, mz=.2, lente=20):
        """Desde encima de su cabeza: él cerca y, debajo, todo lo que ha subido."""
        return dict(t=t, sigue=p.pos, de=((lado * x, y, z), (lado * x * .5, y - .3, z - .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def subiendo(t, p, lado=1, x=1.4, y=3.2, z=-1.7, mz=1.0, lente=22):
        """Contrapicado que sube con él: por debajo de los pies, con lo que lo empuja en primer término."""
        return dict(t=t, sigue=p.pos, de=((lado * x, y, z), (lado * x * .6, y - .3, z + .3)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def rodando(t, p, lado=1, z=-1.6, y=4.6, mz=.4, lente=20):
        """A ras de nieve, delante de la bola: se viene encima y él va arriba. z: cuánto por debajo de sus pies (radio de la bola)."""
        return dict(t=t, sigue=p.pos, de=((lado * .9, y + .2, z), (lado * .5, y - .4, z + .1)), mira=((0, 0, mz), (0, 0, mz)), lente=lente)

    def carrera(t, p, lado, z=1.5, mz=.7, x=3.4, y=3.9, mx=2.1, lente=20):
        """Varios sobre bolas, en diagonal: p, en primer término."""
        return esquina(t, p, lado, x, y, z, mx, mz, .4, lente)

    def torre(t, mz, x=0.0, d=5.6, lente=17, z=.8):
        """A ras de suelo, mirando hacia arriba: lo alto que es."""
        return toma(t, (x, d, z), (x * .7, d - .5, z + .1), (0, 0, mz), lente=lente)

    def _metalico(n, col, r=.24):
        m = mat(n, srgb(*col), r)
        m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .85
        return m

    def trofeo(tipo, nombre):
        """Trofeo suelto: "mundial", "champions", "balon" (Balón de Oro) o "liga"."""
        if tipo == "mundial":
            return copa_mundo(nombre, (0, 0, -70), 1.0)
        if tipo == "champions":
            from .video_bernabeu import copa_europa
            c = copa_europa(nombre, (0, 0, -70), 1.0)
            for o in c.children:
                o.data.materials[0] = mat("plata_trofeo", srgb(164, 170, 186), .24, coat=.7)   # más clara se perdía contra el cielo
            return c
        v = _vacio(nombre, (0, 0, -70))
        if tipo == "balon":
            esfera(nombre + "b", (0, 0, .34), (.2,) * 3, _metalico("oro_bola", (255, 200, 50), .2), v, 22)
            _cilindro(nombre + "p", (0, 0, 0), (0, 0, .18), .13, _metalico("oro_pie", (214, 150, 40), .35), v, 18)
        else:
            o = _torno(nombre + "l", [(0, 0), (.17, 0), (.17, .1), (.07, .14), (.05, .26), (.15, .36), (.2, .62), (.18, .63), (0, .6)], _metalico("oro_liga", (250, 196, 60)), 28, (0, 0, 0))
            o.parent = v
        return v

    def premios(p, tipo, n, t0, dur, por=5, s=None, cada=.1, sube=0.0, t1=99.0, paso=None):
        """n trofeos que aparecen uno a uno, en filas, encima de la cabeza de p. t1: cuándo se van (uno para todos o una lista)."""
        fines = t1 if isinstance(t1, (list, tuple)) else [t1] * n
        s = s or dict(mundial=1.5, champions=.66, balon=.95, liga=.9)[tipo]
        paso = paso or dict(mundial=.52, champions=.5, balon=.46, liga=.5)[tipo]
        alto = dict(mundial=.62, champions=.48, balon=.6, liga=.62)[tipo]
        for i in range(n):
            fila, col = divmod(i, por)
            de = min(por, n - fila * por)
            c, ti = trofeo(tipo, f"tr{tipo}{p.n}{i}"), t0 + cada * i
            key(c, 1, scale=(.001,) * 3, location=(3 * i, 0, -70))
            t9 = fines[i]
            for f in range(fr(ti), fr(min(dur, t9 + .5)) + 4, 2):
                t = (f - 1) / FPS
                u = min(1, (t - ti) / .22) * (1 if t < t9 else max(.001, 1 - (t - t9) / .4))
                key(c, f, scale=(s * (u + .35 * math.sin(u * PI)),) * 3, rotation_euler=(0, 0, .5 * math.sin(t * 3 + i)),
                    location=p.pos(t) + Vector(((col - (de - 1) / 2) * -paso, -.05, p.h * 1.38 + sube + fila * alto + .03 * math.sin(t * 5 + i) + 9 * max(0, t - t9) ** 1.5)))
