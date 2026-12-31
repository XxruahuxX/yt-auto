"""198 «Mundial, Champions y Balón de Oro»: concurso con trampilla; al que le falta un trofeo se cae a la piscina de bolas.
Guion: guiones/198_los_tres_trofeos.yaml. Motor: duelo.py."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr

ROJO, AZUL, ORO = (214, 26, 48), (30, 70, 190), (226, 140, 0)
Z = 6.0                                       # altura del plató
R0 = 0.85                                     # radio de la trampilla
TX = (1.62, 0.0, -1.62)                       # mundial, champions, balón (izquierda a derecha en pantalla)

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera
    from .famosos import CR7, INIESTA, MBAPPE, MESSI, barba
    from .personaje import Personaje
    from .video_bernabeu import copa_europa
    from .video_iberia import corona, fiesta
    from .video_maldicion import _torno, confeti_desde, copa_mundo
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def ronaldo9():
        return Personaje("r9", kit=(252, 214, 30), num="9", pelo="rapado", pelo_col=(46, 32, 24), piel=(158, 106, 72),
                         ojos=(50, 32, 20), pantalon=(20, 60, 160), medias=(250, 250, 250), ribete=(0, 140, 70)).build()

    def rodri():
        p = Personaje("rodri", kit=(190, 18, 32), num="16", pelo="pinchos", pelo_col=(58, 38, 24), piel=(240, 198, 166),
                      ojos=(70, 50, 30), pantalon=(20, 30, 80), medias=(20, 30, 80), ribete=(250, 196, 0)).build()
        barba(p, (84, 58, 38), grosor=0.008, densa=False)
        return p

    def cobaya():
        return Personaje("cob", kit=(120, 60, 200), num="?", pelo="pinchos", pelo_col=(230, 120, 30), piel=(248, 205, 175),
                         ojos=(40, 110, 90), pantalon=(250, 250, 250), medias=(120, 60, 200), ribete=(255, 214, 0)).build()

    def _luz(nombre):
        m = bpy.data.materials.new(nombre)
        m.use_nodes = True
        return m

    def _tinta(m, claves):
        """claves [(t, 'gris'|'verde'|'rojo')], cambio seco."""
        b = m.node_tree.nodes["Principled BSDF"]
        cols = {"gris": ((110, 100, 170), 0.35), "verde": ((30, 230, 100), 2.2), "rojo": ((255, 30, 40), 2.2)}
        for t, e in claves:
            c, k = cols[e]
            for f, on in ((max(1, fr(t)), 1),):
                b.inputs["Base Color"].default_value = (*srgb(*c), 1)
                b.inputs["Emission Color"].default_value = (*srgb(*c), 1)
                b.inputs["Emission Strength"].default_value = k
                for nm in ("Base Color", "Emission Color", "Emission Strength"):
                    b.inputs[nm].keyframe_insert("default_value", frame=f)
        from .core import all_fcurves
        try:
            for fc in all_fcurves(m.node_tree):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        except Exception as ex:                             # si no, el cambio es gradual (solo estética)
            print("luz sin corte seco:", ex)

    def balon_oro(nombre, loc, s=1.0):
        r = _vacio(nombre, loc)
        r.scale = (s, s, s)
        o = mat("oro_b", srgb(255, 190, 40), 0.22, coat=0.6)
        o.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.85
        _torno(nombre + "_base", [(0, 0), (0.17, 0), (0.15, 0.1), (0.1, 0.17), (0.09, 0.2), (0, 0.2)], o, 9, parent=r)
        esfera(nombre + "_bola", (0, 0, 0.41), (0.235,) * 3, o, r, 32)
        n = mat("oro_o", srgb(190, 120, 10), 0.35)
        for i in range(12):                                 # gajos marcados
            a, z = i * 2.4, -0.9 + 1.8 * i / 11
            q = math.sqrt(1 - z * z)
            esfera(f"{nombre}_p{i}", (0.2 * q * math.cos(a), 0.2 * q * math.sin(a), 0.41 + 0.2 * z), (0.06, 0.06, 0.06), n, r, 10)
        return r

    def _hoja(nombre, sx, m):
        """Media trampilla con bisagra en x = sx·R0."""
        n = 24
        vs, fs = [], []
        for z in (0.0, -0.1):
            for i in range(n + 1):
                a = -math.pi / 2 + math.pi * i / n
                vs.append((sx * (R0 - 0.02) * math.cos(a) - sx * R0, (R0 - 0.02) * math.sin(a), z))
        k = n + 1
        fs.append(list(range(k)))
        fs.append(list(range(k, 2 * k))[::-1])
        fs += [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
        me = bpy.data.meshes.new(nombre)
        me.from_pydata(vs, [], fs)
        me.materials.append(m)
        o = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = (sx * R0, 0, Z)
        return o

    def plato(luces, abre=None, cierra=None):
        """Plató completo. luces = 3 listas de claves; abre = segundo en que se abre la trampilla."""
        degradado([(0.0, (70, 30, 130)), (0.42, (150, 50, 190)), (0.52, (255, 120, 170)), (0.62, (150, 70, 220)),
                   (1.0, (40, 24, 120))], 0.8)
        mor, ros = mat("morado", srgb(96, 44, 190), 0.4, coat=0.4), mat("rosa", srgb(255, 80, 150), 0.4, coat=0.4)
        cla, orom = mat("claro", srgb(255, 244, 232), 0.45), mat("amar", srgb(255, 196, 30), 0.35, coat=0.5)
        bomb = mat("bombilla", srgb(255, 226, 140), 0.4, emit=3.0)
        _torno("tarima", [(R0, 0), (R0 + .16, .0), (R0 + .16, 0.001), (3.1, 0.001), (3.1, -.45), (R0, -.45), (R0, 0)], mor, 64, (0, 0, Z))
        _torno("aro", [(R0, .0), (R0, .035), (R0 + .16, .035), (R0 + .16, 0)], orom, 64, (0, 0, Z))
        for k, (a, b) in enumerate(((1.35, 1.6), (2.1, 2.3))):
            _torno(f"anillo{k}", [(a, .012), (b, .012)], ros if k else cla, 64, (0, 0, Z))
        for i in range(36):
            a = i * math.pi / 18
            esfera(f"bom{i}", (3.12 * math.cos(a), 3.12 * math.sin(a), Z - .2), (.085,) * 3, bomb, seg=10)
        for i in range(6):                                  # columnas
            a = i * math.pi / 3
            x, y = 2.75 * math.cos(a), 2.75 * math.sin(a)
            _cilindro(f"col{i}", (x, y, -.5), (x, y, Z - .4), .16, ros if i % 2 else cla)
        rj, bl = mat("hoja_r", srgb(235, 30, 60), .4, coat=.4), mat("hoja_b", srgb(255, 250, 245), .4, coat=.4)
        for sx, m in ((1, rj), (-1, bl)):
            h = _hoja(f"hoja{sx}", sx, m)
            if abre is not None:
                for t, v in ((0, 0), (abre, 0), (abre + .13, 1.75), (abre + .24, 1.35), (abre + .36, 1.6)):
                    key(h, fr(t), rotation_euler=(0, sx * -v, 0))
                if cierra:
                    key(h, fr(cierra), rotation_euler=(0, sx * -1.6, 0))
                    key(h, fr(cierra + .25), rotation_euler=(0, 0, 0))
        # panel trasero con los tres trofeos y sus luces
        _caja("panel", (0, -2.55, Z + 1.6), (5.9, .3, 3.9), mor, bisel=.25)
        _caja("panel2", (0, -2.42, Z + 1.6), (5.55, .2, 3.55), mat("azulon", srgb(44, 26, 120), .5), bisel=.2)
        for i in range(13):
            for zz in (Z - .2, Z + 3.4):
                esfera(f"bp{i}{zz}", (-2.75 + i * 5.5 / 12, -2.36, zz), (.07,) * 3, bomb, seg=10)
        for i, x in enumerate(TX):
            z = Z + 2.0
            m = _luz(f"luz{i}")
            _tinta(m, luces[i])
            o = _cilindro(f"disco{i}", (x, -2.32, z + .5), (x, -2.2, z + .5), .76, m)
            _torno(f"marco{i}", [(.74, 0), (.74, .1), (.86, .1), (.86, 0)], orom, 48, (x, -2.2, z + .5)).rotation_euler = (-math.pi / 2, 0, 0)
            _caja(f"repisa{i}", (x, -1.95, z - .12), (.95, .55, .16), orom, bisel=.05)
        copa_mundo("t0", (TX[0], -1.95, Z + 1.96), 1.32)
        copa_europa("t1", (TX[1], -1.95, Z + 1.96), 1.4)
        pl = bpy.data.objects["t1_cuerpo"].active_material.node_tree.nodes["Principled BSDF"]
        pl.inputs["Metallic"].default_value, pl.inputs["Roughness"].default_value = .35, .3
        gl = bpy.data.objects["t0_globo"]                   # globo más grande: que no parezca un peón de ajedrez
        gl.scale, gl.location = (1.55,) * 3, (0, 0, .64)
        bpy.data.objects["t0_cuerpo"].scale = (1.25, 1.25, 1)
        balon_oro("t2", (TX[2], -1.95, Z + 1.96), 1.35)
        # público: filas de muñecos que botan
        rng = random.Random(3)
        cols = [(255, 80, 120), (255, 190, 40), (60, 190, 230), (110, 220, 120), (240, 240, 250)]
        cu = [esfera(f"pub_c{k}", (0, 0, -40), (.42, .34, .6), mat(f"pub{k}", srgb(*c), .7), seg=14) for k, c in enumerate(cols)]
        ca = [esfera(f"pub_h{k}", (0, 0, -40), (.3, .3, .32), mat(f"pubh{k}", srgb(*c), .7), seg=14)
              for k, c in enumerate(((250, 205, 170), (170, 115, 80), (110, 72, 50)))]
        filas = []
        for k in range(5):
            r = _vacio(f"fila{k}", (0, 0, 0))
            filas.append(r)
            for f in range(1, 260, 4):
                key(r, f, location=(0, 0, .13 * abs(math.sin(f * .21 + k * 1.3))))
        for piso in range(7):
            for i in range(34):
                a = math.pi * (1.0 + i / 33) if piso % 2 else math.pi * (1.0 + (i + .5) / 33)
                rad = 7.5 + piso * 1.15
                x, y, z = rad * math.cos(a) * 1.1, rad * math.sin(a), 0.6 + piso * 1.0
                p = rng.choice(filas)
                copia(rng.choice(cu), f"c{piso}_{i}", (x, y, z), padre=p)
                copia(rng.choice(ca), f"h{piso}_{i}", (x, y, z + .78), padre=p)
        for piso in range(7):
            rad = 7.5 + piso * 1.15
            o = _torno(f"grada{piso}", [(rad - .55, -3), (rad - .55, .15 + piso), (rad + .7, .15 + piso)],
                       mat(f"grada_m{piso % 2}", srgb(*((70, 34, 150), (86, 44, 176))[piso % 2]), .7), 64)
            o.scale = (1.1, 1, 1)
        piscina()

    BOL = [(255, 60, 90), (255, 196, 30), (50, 170, 240), (80, 210, 110), (170, 90, 240), (255, 130, 40)]

    def piscina():
        _caja("suelo", (0, 0, -.6), (60, 60, .2), mat("suelo_m", srgb(80, 40, 160), .6))
        for k in range(3):
            bpy.ops.mesh.primitive_torus_add(major_radius=2.25, minor_radius=.3, location=(0, 0, -.2 + k * .42), major_segments=64)
            o = bpy.context.active_object
            o.data.materials.append(mat(f"flot{k % 2}", srgb(*((255, 80, 150), (255, 246, 235))[k % 2]), .35, coat=.6))
            for p in o.data.polygons:
                p.use_smooth = True
        base = [esfera(f"bola_b{k}", (0, 0, -30), (.17,) * 3, mat(f"bola{k}", srgb(*c), .35, coat=.5), seg=14) for k, c in enumerate(BOL)]
        rng = random.Random(8)
        n = 0
        for capa, z in enumerate((.5, .72)):
            for i in range(-7, 8):
                for j in range(-7, 8):
                    x, y = i * .3 + (j % 2) * .15 + rng.uniform(-.04, .04), j * .27 + rng.uniform(-.04, .04)
                    if math.hypot(x, y) < 2.0 and (capa or math.hypot(x, y) > 1.2):
                        copia(rng.choice(base), f"bo{n}", (x, y, z + rng.uniform(-.06, .08)))
                        n += 1
        return base

    def salpica(t, c=(0, 0), n=26, semilla=2):
        rng = random.Random(semilla)
        for i in range(n):
            o = esfera(f"sal{semilla}_{i}", (0, 0, -30), (.17,) * 3, mat(f"bola{i % 6}", srgb(*BOL[i % 6]), .35, coat=.5), seg=14)
            a, v, w = rng.uniform(0, 6.28), rng.uniform(1.0, 2.6), rng.uniform(4.5, 8)
            f0 = fr(t)
            key(o, f0 - 1, location=(c[0], c[1], .2))
            for k in range(0, 50, 2):
                u = k / FPS
                z = .8 + w * u - 4.9 * u * u
                r = .35 + v * u
                if r > 1.9 and z < 1.3:
                    r = 1.9
                key(o, f0 + k, location=(c[0] + r * math.cos(a), c[1] + r * math.sin(a), max(.72, z)))

    PIE = Vector((0, 0, Z))
    MIRA = math.pi

    def concursante(p, alto=1.8, dur=5, n=1):
        _alto(p, alto)
        p.root["fisica"] = True
        p.place(tuple(PIE), MIRA, 1)
        p.reposo(1)
        vida(p, dur, 13 * n)
        return p

    def en_piscina(p, x, y, dur, alto=1.8, cara="triste", n=3):
        """Los eliminados siguen ahí, hundidos hasta la cintura."""
        _alto(p, alto)
        p.root["fisica"] = True
        yaw = math.pi + math.atan2(-x, 5) * .5
        for f in range(1, fr(dur) + 6, 5):
            key(p.root, f, location=(x, y, -.12 + .03 * math.sin(f * .2 + x * 3)), rotation_euler=(0, 0, yaw))
        p.reposo(1)
        p.expresion(1, cara)
        vida(p, dur, 7 * n)
        return p

    def caer(p, t, n=1, hondo=-.12):
        """Se queda un instante en el aire pedaleando y cae a la piscina. Devuelve el instante del chapuzón."""
        g, h0 = 11.0, .22
        p.expresion(fr(t - .02), "neutral")
        p.expresion(fr(t + .1), "sorpresa")
        key(p.root, fr(t), location=PIE)
        for k in range(0, 5):
            f = fr(t + .05 + k * .06)
            s = 1 if k % 2 else -1
            p.pose(f, hips=(s * .7, -s * .7), knees=(.7, .7), shoulders=((-.3, 1.6 + s * .4), (-.3, -1.6 + s * .4)), elbows=(-.3, -.3))
        key(p.root, fr(t + h0), location=PIE - Vector((0, 0, .04)))
        td = math.sqrt(2 * (Z - hondo) / g)
        for k in range(1, int(td * FPS) + 1):
            u = k / FPS
            key(p.root, fr(t + h0) + k, location=(0, 0, max(hondo, Z - .5 * g * u * u)))
        brazos_arriba(p, fr(t + h0 + .12), 2.5)
        p.pose(fr(t + h0 + .3), hips=(-.3, .2), knees=(.5, .5), shoulders=((-.2, 2.4), (-.2, -2.4)), elbows=(-.3, -.3))
        p.expresion(fr(t + h0 + .1), "grito")
        t1 = t + h0 + td
        for dt, z in ((0, hondo), (.1, hondo - .3), (.35, hondo + .12), (.6, hondo - .04), (.8, hondo)):
            key(p.root, fr(t1 + dt), location=(0, 0, z))
        salpica(t1 - .02, semilla=20 + n)
        return t1

    # --- tomas
    def pp(t, lado=.3, d=2.9):
        return dict(t=t, de=((lado, d + .75, Z + 1.75), (lado * .5, d + .35, Z + 1.75)), mira=((0, 0, Z + 1.72), (0, 0, Z + 1.75)), lente=40)

    def medio(t, lado=.8):
        return dict(t=t, de=((lado, 5.0, Z + 1.7), (lado * .4, 4.5, Z + 1.65)), mira=((0, 0, Z + 1.35), (0, 0, Z + 1.4)), lente=30)

    def general(t, d=8.2, x=.5):
        return dict(t=t, de=((x, d, Z + 2.3), (-x, d - .8, Z + 2.2)), mira=((0, -1, Z + .95), (0, -1, Z + 1.0)), lente=31)

    def trofeo(t, i, d=1.9):
        x = TX[i]
        return dict(t=t, de=((x + .3, -.45, Z + 2.25), (x - .1, -.72, Z + 2.4)), mira=((x, -2, Z + 2.36), (x, -2, Z + 2.4)), lente=24)

    def desde_abajo(t, x=.25):
        return dict(t=t, de=((x, 5.8, 1.6), (x * .7, 5.3, 1.8)), mira=((0, 0, 3.6), (0, 0, 2.6)), lente=22)

    def chapuzon(t, x=-.6):
        return dict(t=t, de=((x, 5.2, 2.6), (x * .5, 4.4, 2.3)), mira=((0, 0, 1.2), (0, 0, 1.15)), lente=28)

    def montar(sc, nombre, dur, claves, abre=None, cierra=None):
        """claves: 3 listas [(t, texto, estado)] para casillas y luces."""
        e = Escena(sc, nombre, dur, ROJO, ORO, "", "")
        plato([[(t, est) for t, _, est in c] for c in claves], abre, cierra)
        e.ranuras([(n, c) for n, c in zip(("MUNDIAL", "CHAMPIONS", "BALÓN DE ORO"), claves)])
        return e

    Q = (0, "?", "gris")

    def s_gancho(sc, dur):
        e = montar(sc, "gancho", dur, [[Q], [Q], [Q]], 3.75)
        e.meta["ranuras"] = None
        e.titulo("¿QUIÉN TIENE", "LOS TRES?")
        c = concursante(cobaya(), 1.75, dur, 2)
        c.expresion(1, "feliz")
        jarras(c, fr(2.8))
        c.expresion(fr(3.0), "picaro")
        c.cabeza(fr(3.3), 0, 0)
        c.cabeza(fr(3.7), 0, .3)
        t1 = caer(c, 3.75, 1)
        a = en_piscina(CR7("cr7"), 9, 0, dur)                 # el siguiente, asustado, a un lado del plató
        a.root.animation_data_clear()
        a.place((-1.6, .3, Z), math.pi + .35, 1)
        a.reposo(1)
        a.expresion(1, "neutral")
        a.expresion(fr(3.9), "sorpresa")
        manos_cabeza(a, fr(4.3))
        manos_cabeza(a, fr(dur))
        e.cifra(0.1, 1.0, "MUNDIAL", "", "amarillo", y=1130)
        e.cifra(1.1, 1.95, "CHAMPIONS", "", "blanco", y=1130)
        e.cifra(2.02, 2.8, "BALÓN DE ORO", "", "amarillo", y=1130)
        e.fx("golpe", t0=0.0, dur=.3)
        e.fx("golpe", t0=1.05, dur=.25)
        e.fx("golpe", t0=1.98, dur=.25)
        e.planos([trofeo(0, 0), trofeo(1.05, 1), trofeo(1.98, 2), general(2.8), desde_abajo(3.9), chapuzon(t1 - .06) if t1 < dur - .3 else pp(4.7),
                  ], latigos=[1.05, 1.98, 2.8], temblores=[(t1, 9, .08)])
        return e

    def s_cristiano(sc, dur):
        e = montar(sc, "cristiano", dur, [[Q, (3.4, "0", "rojo")], [Q, (1.05, "5", "verde")], [Q, (1.98, "5", "verde")]], 3.45)
        a = concursante(CR7("cr7"), 1.8, dur, 1)
        en_piscina(cobaya(), -1.2, .5, dur, 1.75)
        a.expresion(1, "picaro")
        jarras(a, 1)
        jarras(a, fr(1.6))
        brazos_arriba(a, fr(2.0), 2.2)
        a.expresion(fr(2.0), "feliz")
        jarras(a, fr(2.6))
        a.expresion(fr(3.0), "sorpresa")
        a.mirar(fr(3.0), 0, 0)
        a.mirar(fr(3.2), 0, .4)
        t1 = caer(a, 3.45, 2)
        e.chapa(.05, .98, "CRISTIANO", a.root, 2.5, ROJO)
        e.grito(3.42, 9, "¡NINGUNO!", "rojo", 400)
        e.planos([medio(0), trofeo(1.0, 1), trofeo(1.92, 2), pp(2.75), desde_abajo(3.55), chapuzon(t1 - .06)], latigos=[0, 1.0, 1.92],
                 temblores=[(3.45, 7, .05), (t1, 9, .09)])
        return e

    def s_ronaldo(sc, dur):
        e = montar(sc, "ronaldo", dur, [[Q, (1.8, "2", "verde")], [Q, (4.3, "0", "rojo")], [Q, (2.5, "2", "verde")]], 4.7)
        a = concursante(ronaldo9(), 1.83, dur, 3)
        en_piscina(cobaya(), -1.2, .5, dur, 1.75)
        c = en_piscina(CR7("cr7"), 1.15, .55, dur, 1.8, "enfadado", 5)
        c.cabeza(1, 0, -.35)
        a.expresion(1, "feliz")
        fiesta(a, 1, fr(1.0), tuple(PIE), MIRA, .14)
        jarras(a, fr(1.3))
        a.expresion(fr(2.6), "picaro")
        jarras(a, fr(3.4))
        a.expresion(fr(3.7), "sorpresa")
        a.cabeza(fr(3.7), 0, 0)
        a.cabeza(fr(4.1), 0, .35)
        t1 = caer(a, 4.7, 3)
        e.chapa(.05, 1.0, "RONALDO", a.root, 2.5, ORO)
        e.grito(4.4, 9, "¡NUNCA!", "rojo", 400)
        e.planos([medio(0, -.8), dict(t=1.0, de=((.55, 3.7, 2.2), (.75, 3.3, 2.1)), mira=((1.15, .5, 1.35), (1.15, .5, 1.4)), lente=30),
                  trofeo(1.72, 0), trofeo(2.45, 2), pp(3.15, -.3), trofeo(4.2, 1), desde_abajo(4.8, -.25), chapuzon(t1 - .06, .6)],
                 latigos=[0, 1.72, 2.45], temblores=[(4.7, 7, .05), (t1, 9, .09)])
        return e

    def s_mbappe(sc, dur):
        e = montar(sc, "mbappe", dur, [[Q, (.68, "1", "verde")], [Q, (1.3, "0", "rojo")], [Q, (1.6, "0", "rojo")]], 2.0)
        a = concursante(MBAPPE("mbappe"), 1.79, dur, 4)
        en_piscina(CR7("cr7"), 1.15, .55, dur, 1.8, "picaro", 5)
        en_piscina(ronaldo9(), -1.2, .5, dur, 1.8, "feliz", 6)
        a.expresion(1, "picaro")
        jarras(a, 1)
        jarras(a, fr(.7))
        a.expresion(fr(1.3), "sorpresa")
        manos_cabeza(a, fr(1.6))
        t1 = caer(a, 2.0, 4)
        e.chapa(.05, .9, "MBAPPÉ", a.root, 2.5, AZUL)
        e.grito(2.05, 9, "¡ABAJO!", "rojo", 400)
        e.planos([medio(0), general(.62, 7.6), pp(1.3), desde_abajo(2.05), chapuzon(t1 - .06)], latigos=[0],
                 temblores=[(2.0, 7, .05), (t1, 9, .09)])
        return e

    def s_raro(sc, dur):
        e = montar(sc, "raro", dur, [[Q, (2.72, "1", "verde")], [Q, (3.62, "4", "verde")], [Q, (4.95, "0", "rojo")]], 5.02)
        a = concursante(INIESTA("iniesta"), 1.71, dur, 6)
        en_piscina(MBAPPE("mbappe"), 1.15, .55, dur, 1.79, "sorpresa", 5)
        en_piscina(ronaldo9(), -1.2, .5, dur, 1.8, "sorpresa", 6)
        a.expresion(1, "neutral")
        a.expresion(fr(.9), "picaro")
        jarras(a, fr(1.3))
        a.expresion(fr(2.6), "grito")
        brazos_arriba(a, fr(2.75), 2.3)
        brazos_arriba(a, fr(3.4), 2.3)
        a.expresion(fr(3.7), "feliz")
        jarras(a, fr(3.9))
        a.expresion(fr(4.5), "neutral")
        a.cabeza(fr(4.4), 0, 0)
        a.cabeza(fr(4.7), 0, .3)
        t1 = caer(a, 5.02, 5)
        e.chapa(1.62, 2.6, "INIESTA", a.root, 2.4, ROJO)
        e.grito(4.98, 9, "¡JAMÁS!", "rojo", 400)
        cara = dict(t=0, de=((.2, 3.4, Z + 1.7), (.08, 2.4, Z + 1.65)), mira=((0, 0, Z + 1.6), (0, 0, Z + 1.62)), lente=40)
        e.planos([cara, medio(1.55), trofeo(2.65, 0), pp(3.15), trofeo(3.6, 1), pp(4.35, -.3), desde_abajo(5.08), chapuzon(t1 - .06)],
                 latigos=[1.55, 2.65, 3.6], temblores=[(5.02, 7, .05), (t1, 9, .09)])
        return e

    def s_messi(sc, dur):
        e = montar(sc, "messi", dur, [[Q, (3.78, "1", "verde")], [Q, (1.0, "4", "verde")], [Q, (2.05, "8", "verde")]])
        a = concursante(MESSI("messi"), 1.7, dur, 7)
        for p, x, y, c in ((CR7("cr7"), 1.15, .6, "enfadado"), (MBAPPE("mbappe"), -1.15, .6, "sorpresa"), (INIESTA("iniesta"), 0, -.4, "feliz")):
            q = en_piscina(p, x, y, dur, 1.75, c, 8)
            q.cabeza(1, 0, -.4)
        a.expresion(1, "neutral")
        a.expresion(fr(1.0), "feliz")
        jarras(a, fr(1.7))
        a.expresion(fr(2.9), "sorpresa")
        a.cabeza(fr(2.9), 0, 0)
        a.cabeza(fr(3.2), 0, -.25)                          # mira la trampilla: tiembla pero no se abre
        a.cabeza(fr(3.7), 0, 0)
        a.expresion(fr(3.8), "grito")
        fiesta(a, fr(3.8), fr(dur) + 8, tuple(PIE), MIRA, .2)
        co = corona("corona", (0, 0, 40), 1.0)
        confeti_desde((0, .5, Z), 2.6, 4.0, 170, fr(3.75), fr(dur) + 20, 21)
        co.hide_render = True
        e.chapa(.05, .93, "MESSI", a.root, 2.4, (40, 130, 220))
        e.grito(4.1, 9, "¡SE SALVA!", "verde", 400)
        e.fx("golpe", t0=3.78, dur=.3)
        e.planos([medio(0, -.8), trofeo(.95, 1), trofeo(2.0, 2), pp(2.8), trofeo(3.45, 0), general(3.95, 7.8),
                  ], latigos=[0, .95, 2.0], temblores=[(3.78, 8, .06)])
        return e

    def s_cierre(sc, dur):
        V = [(0, "SÍ", "verde")]
        e = montar(sc, "cierre", dur, [V, V, V], .1, 3.4)
        oro = mat("estatua", srgb(255, 186, 40), .25, coat=.6)
        oro.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = .7
        a = MESSI("messi")
        _alto(a, 1.7)
        vida(a, dur, 5)
        a.expresion(1, "feliz")
        fiesta(a, 1, fr(dur) + 8, (1.35, .45, Z), MIRA, .12)
        for i in range(9):                                  # los otros nueve, en estatua dorada, salen uno a uno
            an = math.pi * (1.04 + .92 * i / 8)
            x, y = 2.35 * math.cos(an), 1.75 * math.sin(an) + .25
            r = _vacio(f"est{i}", (x, y, Z))
            esfera(f"e{i}c", (0, 0, 1.33), (.27, .27, .29), oro, r)
            esfera(f"e{i}t", (0, 0, .78), (.24, .19, .34), oro, r)
            for s in (-1, 1):
                _cilindro(f"e{i}p{s}", (s * .11, 0, .04), (s * .1, 0, .6), .085, oro, r)
                _cilindro(f"e{i}b{s}", (s * .2, 0, .98), (s * .46, 0, 1.4), .065, oro, r)
            _cilindro(f"e{i}d", (0, 0, 0), (0, 0, .07), .3, oro, r)
            t = .35 + i * .14
            key(r, 1, scale=(.001,) * 3)
            key(r, fr(t), scale=(.001,) * 3)
            key(r, fr(t + .14), scale=(1.12, 1.12, 1.2))
            key(r, fr(t + .24), scale=(1, 1, 1))
        b = rodri()
        _alto(b, 1.88)
        b.root["fisica"] = True
        b.reposo(1)
        jarras(b, fr(2.3))
        b.expresion(1, "picaro")
        vida(b, dur, 9)
        asc = _cilindro("ascensor", (0, 0, -.12), (0, 0, 0), .78, mat("asc", srgb(255, 214, 60), .3, coat=.5))
        for t, z in ((0, -2.6), (2.35, -2.6), (3.0, .12), (3.12, 0)):
            key(b.root, fr(t), location=(0, 0, Z + z), rotation_euler=(0, 0, MIRA))
            key(asc, fr(t), location=(0, 0, Z + z - .06))
        for o in (b.root, asc):                             # oculto hasta que empieza a subir
            key(o, 1, location=(40, 0, 0))
            key(o, fr(2.35) - 1, location=(40, 0, 0))
        b.expresion(fr(3.3), "grito")
        fiesta(b, fr(3.45), fr(dur) + 8, tuple(PIE), MIRA, .16)
        confeti_desde((0, .5, Z), 2.6, 4.0, 170, fr(2.7), fr(dur) + 20, 22)
        e.cifra(1.75, 2.4, "11", "EN TODA LA HISTORIA", "amarillo")
        e.chapa(3.5, 4.35, "RODRI", b.root, 2.6, ROJO)
        e.cifra(3.55, 9, "2026", "EL ÚLTIMO EN CONSEGUIRLO", "amarillo")
        e.fx("golpe", t0=1.78, dur=.3)
        e.fx("destello", t0=2.75, dur=.18)
        e.planos([dict(t=0, de=((-1.0, 6.4, Z + 2.2), (.6, 6.0, Z + 2.2)), mira=((0, -.6, Z + 1), (0, -.6, Z + 1)), lente=27),
                  general(1.0, 8.6), pp(2.45, .3, 3.3), general(3.5, 8.0), pp(4.4, -.3, 3.6)], latigos=[0], temblores=[(2.95, 8, .06)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
