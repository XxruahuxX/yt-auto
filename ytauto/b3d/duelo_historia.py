"""Decorados y atrezo de los cortos de historia (259, 266 y 272) con el motor de los duelos: estadio con portería, cuarto, polilla, carta y peinados.
Lo que va pegado a la cabeza (lágrimas, flequillo, polilla) se crea con `xs=` en `sale()`, antes de colocar al personaje y en coordenadas de
construcción: la cara mira a -y, la nariz está en (0, -.345, 1.875) y el centro de la cabeza en HEAD_C."""
from .duelo import FPS, bpy, fr, valor

if bpy is not None:
    import math
    import random

    from mathutils import Vector

    from .core import world
    from .duelo_kit2 import *
    from .duelo_mundos import *
    from .video_iberia import numero

    VERDE, VERDE2 = (74, 168, 76), (62, 150, 66)

    # ------------------------------------------------------------------ personajes
    def sale(e, quien, pos, sem=1, xs=(), **k):
        """`pon` con piezas pegadas: xs son funciones que reciben al personaje recién construido."""
        f, h = G[quien] if isinstance(quien, str) else (quien, 1.8)

        def hace():
            p = f()
            for x in xs:
                x(p)
            return p
        return pon(e, hace, pos, e.dur, sem, alto=k.pop("alto", h), **k)

    def pega(o, p):
        """Cuelga o del cuello de p sin moverlo."""
        o.parent = p.neck
        o.matrix_parent_inverse = world(p.neck).inverted()
        return o

    def llanto(t0, t1):
        """Lagrimones que resbalan por la mejilla."""
        def x(p):
            rng, m = random.Random(3), mat("lagrimon", srgb(120, 200, 255), .1, emit=.9, coat=1)
            for s in (-1, 1):
                for k in range(3):
                    o, f = pega(esfera(f"{p.n}lg{s}{k}", (0, 0, -9), (.001,) * 3, m, None, 12), p), fr(t0) + 7 * k + (4 if s > 0 else 0)
                    key(o, 1, scale=(.001,) * 3)
                    while f < fr(t1):
                        key(o, max(1, f - 1), scale=(.001,) * 3)
                        for q, a, z, g in ((0, .15, 1.9, .5), (4, .17, 1.84, 1), (16, .2, 1.68, 1.1), (21, .22, 1.5, .8)):
                            key(o, f + q, location=(s * a, -.315 + .09 * (1.9 - z), z), scale=(.028 * g, .022 * g, .04 * g))
                        key(o, f + 22, scale=(.001,) * 3)
                        f += 23 + rng.randint(0, 5)
        return x

    def sentado(p, t, abre=.25, lean=-.1):
        """Sentado en el césped, con las piernas hacia delante. Su pos debe ir a z = -.42 (× altura/1,8)."""
        p.pose(fr(t), hips=(-1.5, -1.32), knees=(.25, .7), shoulders=((.35, abre), (.35, -abre)), elbows=(-.2, -.2), lean=lean)

    def chuta(p, t, lado="L"):
        """Carga, golpeo y acompañamiento."""
        i = 0 if lado == "L" else 1

        def q(a, b):
            v = [.12, .12]
            v[i] = a
            r = [.15, .15]
            r[i] = b
            return dict(hips=tuple(v), knees=tuple(r))
        for dt, a, b, lean in ((-.3, .1, .2, .05), (-.12, .95, 1.2, .2), (0, -.9, .15, -.08), (.14, -1.35, .1, -.2), (.42, 0, .1, 0)):
            p.pose(fr(t + dt), shoulders=((-.3 if a > 0 else .3, .8), (.3 if a > 0 else -.3, -.8)), elbows=(-.4, -.4), lean=lean, **q(a, b))

    # ------------------------------------------------------------------ peinados
    def parche(nombre, pts, m, r, grueso=.05):
        """Trozo de casquete: pts = malla de (lateral, adelante) en radianes desde la coronilla; filas de igual longitud."""
        vs, fs, n, k = [], [], len(pts[0]), len(pts)
        for g in (r, r + grueso):
            for fila in pts:
                for b, a in fila:
                    vs.append(HEAD_C + g * Vector((math.sin(b), -math.cos(b) * math.sin(a), math.cos(b) * math.cos(a))))
        N = n * k
        for i in range(k - 1):
            for j in range(n - 1):
                a = i * n + j
                fs += [(a, a + 1, a + n + 1, a + n), (N + a + n, N + a + n + 1, N + a + 1, N + a)]
        borde = [j for j in range(n)] + [i * n + n - 1 for i in range(1, k)] + [(k - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(k - 2, 0, -1)]
        for a, b in zip(borde, borde[1:] + borde[:1]):
            fs.append((a, N + a, N + b, b))
        me = bpy.data.meshes.new(nombre)
        me.from_pydata([tuple(v) for v in vs], [], fs)
        me.update()
        o = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(m)
        for q in me.polygons:
            q.use_smooth = True
        return o

    PELO_R = (30, 20, 14)

    def flequillo(p):
        """El de 2002: media luna de pelo encima de la frente y el resto, al cero."""
        filas = []
        for i in range(9):
            u = i / 8                                                                # 0, en la frente; 1, hacia la coronilla
            ancho = .5 * math.sqrt(max(0.0, 1 - (u * .96) ** 2))
            filas.append([(ancho * (-1 + 2 * j / 12), .84 - .6 * u) for j in range(13)])
        return pega(parche(p.n + "_fleq", filas, mat("pelo_r9", srgb(*PELO_R), .8), .335, .045), p)

    def melenita(p, n=6):
        """Pelo corto por toda la cabeza, en franjas de delante atrás para raparlo por partes. Devuelve las franjas."""
        m, o = mat("pelo_r9", srgb(*PELO_R), .8), []
        b0, b1 = -1.3, 1.3
        for i in range(n):
            a, b = b0 + (b1 - b0) * i / n, b0 + (b1 - b0) * (i + 1) / n
            filas = []
            for q in range(15):
                u = q / 14
                filas.append([(a + (b - a) * j / 4, .8 - 2.75 * u - .3 * ((a + (b - a) * j / 4) / 1.3) ** 2 * (1 - u)) for j in range(5)])
            o.append(pega(parche(f"{p.n}_fr{i}", filas, m, .33, .038), p))
        p.franjas = o
        return o

    # ------------------------------------------------------------------ polillas
    def polilla(nombre="polilla", s=1.0):
        """Con ojos grandes y dos pares de alas que baten. Mira a -y; devuelve (raíz, alas)."""
        v = vacio(nombre, (0, 0, 0))
        cu, al, al2 = mat("pol_c", srgb(150, 104, 62), .8), mat("pol_a", srgb(238, 204, 146), .7, emit=.12), mat("pol_b", srgb(186, 134, 82), .7)
        esfera(nombre + "c", (0, 0, 0), (.042, .038, .105), cu, v, 16)
        esfera(nombre + "k", (0, -.012, .115), (.05, .045, .045), cu, v, 16)
        for q in (-1, 1):
            esfera(f"{nombre}o{q}", (q * .026, -.045, .128), (.026, .02, .03), mat("pol_o", srgb(255, 255, 255), .3), v, 12)
            esfera(f"{nombre}p{q}", (q * .024, -.063, .128), (.012, .008, .015), mat("pol_p", srgb(16, 12, 10), .3), v, 10)
            cilindro(f"{nombre}n{q}", (q * .018, -.01, .15), (q * .07, -.03, .225), .006, cu, v, 6)
        alas = []
        for q in (-1, 1):
            w = vacio(f"{nombre}w{q}", (q * .025, 0, .02), v)
            esfera(f"{nombre}x{q}", (q * .125, 0, .05), (.13, .009, .085), al, w, 20)
            esfera(f"{nombre}y{q}", (q * .1, .004, -.075), (.09, .009, .07), al, w, 20)
            esfera(f"{nombre}z{q}", (q * .15, -.008, .06), (.035, .006, .03), al2, w, 14)
            alas.append(w)
        v.scale = (s,) * 3
        return v, alas

    def aletea(alas, t0, t1, paso=2, amp=1.15):
        for k, f in enumerate(range(fr(t0), fr(t1) + 1, paso)):
            for q, w in zip((-1, 1), alas):
                key(w, f, rotation_euler=(0, 0, q * (amp if k % 2 else -.35)))

    def reposa(alas, t0, t1, cada=.34):
        """Posada: abre y cierra las alas despacio."""
        k, t = 0, t0
        while t <= t1 + cada:
            for q, w in zip((-1, 1), alas):
                key(w, fr(t), rotation_euler=(0, 0, q * (-.55 if k % 2 else -.05)))
            k, t = k + 1, t + cada

    def enjambre(n, caja, dur, semilla=1, s=1.5, foco=None):
        """n polillas revoloteando dentro de la caja ((x0,x1),(y0,y1),(z0,z1)); con foco=(x,y,z), dando vueltas a esa luz."""
        v, alas = polilla(f"enj{semilla}", 1)
        aletea(alas, 0, .01)
        for w in alas:
            w.rotation_euler = (0, 0, 0)
        ms = [o for o in v.children_recursive if o.type == "MESH"]
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for o in ms:
            o.select_set(True)
        bpy.context.view_layer.objects.active = ms[0]
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        bpy.ops.object.join()
        mo, rng = bpy.context.view_layer.objects.active, random.Random(semilla)
        mo.name = f"enj_m{semilla}"
        mo.data.transform(mo.matrix_basis)                                           # la escala de la pieza activa, aplicada: si no, salen gigantes
        mo.rotation_euler, mo.scale = (0, 0, 0), (1, 1, 1)
        mo.location = (0, 0, -80)
        for i in range(n):
            o = copia(mo, f"pl{semilla}_{i}", (0, 0, 0))
            g, r = rng.uniform(.7, 1.3) * s, [rng.uniform(0, 2 * PI) for _ in range(4)]
            c = Vector([rng.uniform(*q) for q in caja])
            R, vel = rng.uniform(.5, 2.6), rng.choice((-1, 1)) * rng.uniform(1.6, 3.4)
            for f in range(1, fr(dur) + 6, 2):
                t = f / FPS
                if foco:
                    l = Vector(foco) + Vector((R * math.cos(vel * t + r[0]), .9 + .5 * math.sin(vel * t * .7 + r[1]), R * .6 * math.sin(vel * t * 1.3 + r[2])))
                else:
                    l = c + Vector((.6 * math.sin(2.1 * t + r[0]) + .25 * math.sin(7 * t + r[1]), .4 * math.sin(1.7 * t + r[2]), .45 * math.sin(2.6 * t + r[3]) + .16 * math.sin(9 * t + r[1])))
                key(o, f, location=l, rotation_euler=(.3 * math.sin(3 * t + r[1]), .5 * math.sin(2 * t + r[0]), PI + .7 * math.sin(1.4 * t + r[2])), scale=(g * (1 if (f // 2 + i) % 2 else .35), g, g))
        return mo

    # ------------------------------------------------------------------ estadio
    def estadio(e, cielo=None, cols=((206, 24, 36), (20, 130, 70), (30, 60, 160), (250, 250, 250)), ancho=17, focos=True, filas=6, vallas=(36, 50, 150)):
        degradado(cielo or NOCHE, 1.0 if cielo else 1.25)
        a, b, bl = mat("cesped_a", srgb(*VERDE), .95), mat("cesped_b", srgb(*VERDE2), .95), mat("cal", srgb(250, 250, 250), .8)
        for i in range(-11, 12):
            caja(f"fj{i}", (i * 2.2, 3, -.05), (2.2, 34, .1), a if i % 2 else b)
        suelo((52, 120, 62), -.12)
        caja("linea", (0, -7.1, .004), (60, .13, .012), bl)
        for i in range(-5, 6):
            caja(f"val{i}", (i * 3.4, -8.7, .5), (3.3, .12, 1.0), mat(f"valla{i % 2}", srgb(*(vallas if i % 2 else (250, 250, 250))), .6, emit=.1), bisel=.03)
        e.luego.append(lambda: grada(e.dur, -10, filas, ancho, cols, 8, 1.1))
        if focos:
            for s in (-1, 1):
                torre_luz(s * 7.6, -15.5, 11.5, f"t{s}")
        nubes(8, ((-30, 30), (-46, -36), (14, 24)), 4, (120, 130, 190) if not cielo else (255, 255, 255), (1.4, 3.0))

    def torre_luz(x, y, h, n="t", mira=0.0):
        g, l = mat("foco_p", srgb(196, 202, 220), .5), mat("foco_l", srgb(255, 248, 220), .4, emit=12)
        cilindro(f"{n}p", (x, y, 0), (x, y, h), .24, g, None, 14)
        caja(f"{n}c", (x, y + .3, h + .9), (4.2, .35, 2.5), mat("foco_c", srgb(60, 66, 92), .5), bisel=.08)
        for q in range(12):
            esfera(f"{n}l{q}", (x - 1.5 + (q % 4) * 1.0, y + .55, h + .15 + (q // 4) * .76), (.33, .14, .31), l, seg=14)
        return Vector((x, y + .9, h + .9))

    def porteria(x=0.0, y=-6.2, w=5.4, h=2.5, f=1.3):
        """Portería de cara a la cámara. Devuelve la red: `sacude(red, t)`."""
        bl, re = mat("poste", srgb(250, 250, 252), .35, coat=.5), mat("red_h", srgb(226, 232, 244), .8)
        for a, b in (((-w / 2, 0, 0), (-w / 2, 0, h)), ((w / 2, 0, 0), (w / 2, 0, h)), ((-w / 2, 0, h), (w / 2, 0, h))):
            cilindro(f"po{a}{b[0]}", Vector(a) + Vector((x, y, 0)), Vector(b) + Vector((x, y, 0)), .075, bl, None, 16)
        v, n = vacio("red", (x, y, 0)), 0
        for i in range(int(w / .36) + 1):
            q = -w / 2 + i * w / int(w / .36)
            cilindro(f"rv{i}", (q, -f, 0), (q, -f, h), .013, re, v, 5)
            cilindro(f"rt{i}", (q, 0, h), (q, -f, h), .013, re, v, 5)
        for i in range(8):
            z = i * h / 7
            cilindro(f"rh{i}", (-w / 2, -f, z), (w / 2, -f, z), .013, re, v, 5)
            for s in (-1, 1):
                cilindro(f"rl{i}{s}", (s * w / 2, 0, z), (s * w / 2, -f, z), .013, re, v, 5)
        return v

    def sacude(v, t):
        for dt, s in ((-.03, 1), (.07, 1.55), (.2, .9), (.33, 1.2), (.5, 1)):
            key(v, fr(t + dt), scale=(1, s, 1))

    def vuela(o, pts, gira=9.0, antes=True):
        """Balón que pasa por pts = [(t, (x, y, z), arco)]: arco = metros de más a mitad de ese tramo."""
        f0 = fr(pts[0][0])
        if antes:
            key(o, 1, location=pts[0][1])
        for (ta, a, *_), (tb, b, *r) in zip(pts, pts[1:]):
            for f in range(fr(ta), fr(tb) + 1):
                u = (f - fr(ta)) / max(1, fr(tb) - fr(ta))
                key(o, f, location=Vector(a).lerp(Vector(b), u) + Vector((0, 0, (r[0] if r else 0) * 4 * u * (1 - u))), rotation_euler=(-(f - f0) / FPS * gira, 0, (f - f0) / FPS * 3))

    def estira(p, t, lado, alcance=1.9, dur=.5):
        """Portero que se tira: se tumba en el aire hacia `lado` (+1, izquierda de la pantalla). Devuelve la función de posición."""
        for k in range(0, 30):
            u = min(1, k / (dur * FPS))
            key(p.root, fr(t) + k, rotation_euler=(0, lado * 1.25 * math.sin(u * PI / 2), PI))
        p.pose(fr(t) - 4, hips=(-.5, -.5), knees=(.9, .9), shoulders=((-.5, .7), (-.5, -.7)), elbows=(-.5, -.5))
        p.pose(fr(t) + 5, hips=(.1, -.3), knees=(.1, .7), shoulders=((-.2, 2.7), (-.2, -2.7)), elbows=(-.1, -.1))

    def salto(x, y, t, lado, alcance=1.9):
        def pos(u):
            k = max(0, min(1, (u - t) / .5))
            return Vector((x + lado * alcance * k, y, .95 * math.sin(k * PI) if k < 1 else 0))
        return pos

    # ------------------------------------------------------------------ cuarto
    def cuarto(x=0.0, pared=(104, 150, 220), piso=(214, 166, 112), noche=True, n="cu", ancho=6.4):
        """Habitación abierta por delante, con ventana, cama y balda. Todo desplazado x metros."""
        pa, pi, bl = mat(f"{n}par", srgb(*pared), .9), mat(f"{n}pis", srgb(*piso), .6, coat=.2), mat("blanco_m", srgb(248, 248, 250), .6)
        for i in range(8):
            caja(f"{n}f{i}", (x, -2.4 + i * .8, -.05), (ancho, .78, .1), pi if i % 2 else mat(f"{n}pi2", srgb(*[int(c * .92) for c in piso]), .6, coat=.2))
        caja(f"{n}p", (x, -2.9, 2.1), (ancho + .3, .16, 4.4), pa)
        for s in (-1, 1):
            caja(f"{n}l{s}", (x + s * (ancho / 2 + .08), -.7, 2.1), (.16, 4.5, 4.4), mat(f"{n}par2", srgb(*[int(c * .86) for c in pared]), .9))
        caja(f"{n}z", (x, -2.78, .12), (ancho, .08, .24), bl, bisel=.02)
        # ventana
        vx = x + 1.75
        caja(f"{n}vm", (vx, -2.8, 2.45), (1.5, .1, 1.5), bl, bisel=.03)
        caja(f"{n}vc", (vx, -2.76, 2.45), (1.3, .08, 1.3), mat(f"{n}cie", srgb(*((28, 36, 96) if noche else (150, 214, 255))), .3, emit=.7))
        for a, b in (((1.3, .1, .07), (0, 0)), ((.07, .1, 1.3), (0, 0))):
            caja(f"{n}vq{a[0]}", (vx, -2.72, 2.45), a, bl)
        if noche:
            esfera(f"{n}lu", (vx + .3, -2.73, 2.78), (.17, .03, .17), mat("luna", srgb(255, 244, 200), .5, emit=3), seg=20)
        torno(f"{n}al", [(0, 0), (1.5, 0), (1.5, .03), (0, .03)], mat(f"{n}alf", srgb(240, 92, 92), .95), 40, (x, .2, .005))
        torno(f"{n}a2", [(0, 0), (1.15, 0), (1.15, .036), (0, .036)], mat(f"{n}alg", srgb(252, 240, 224), .95), 40, (x, .2, .005))
        # balda con balón y copas de juguete
        bx = x - 1.7
        caja(f"{n}b", (bx, -2.62, 2.55), (1.7, .4, .08), mat("madera_h", srgb(168, 110, 62), .7), bisel=.02)
        o = pelota(f"{n}ba", .2)
        o.location = (bx + .5, -2.6, 2.8)
        for i, c in enumerate(((240, 90, 90), (70, 150, 240), (250, 200, 60), (90, 200, 130))):
            caja(f"{n}li{i}", (bx - .15 - .15 * i, -2.62, 2.82 - .03 * (i % 2)), (.12, .28, .46 - .06 * (i % 2)), mat(f"{n}li{i}", srgb(*c), .7), bisel=.01)

    def mesa(x=0.0, y=.75, w=1.9, col=(176, 118, 68), n="me"):
        """Escritorio con frente: tapa las piernas de quien está detrás, sentado."""
        m = mat(f"{n}m", srgb(*col), .6, coat=.2)
        caja(f"{n}t", (x, y, .86), (w, .8, .09), m, bisel=.03)
        caja(f"{n}f", (x, y + .3, .42), (w - .14, .06, .84), mat(f"{n}f", srgb(*[int(c * .86) for c in col]), .7), bisel=.02)
        for s in (-1, 1):
            caja(f"{n}s{s}", (x + s * (w / 2 - .06), y, .42), (.08, .7, .84), m, bisel=.02)
        return .905

    def hoja(nombre, lineas, w=.9, h=1.2, alto=.12, tinta=(40, 46, 110), papel=(255, 250, 232), marca=()):
        """Papel con renglones de texto 3D, de cara a la cámara y centrado en su raíz. marca: renglones subrayados en amarillo."""
        v = vacio(nombre, (0, 0, 0))
        caja(nombre + "p", (0, 0, 0), (w, .02, h), mat("papel", srgb(*papel), .9, emit=.15), v, bisel=.006)
        n = len(lineas)
        for i, tx in enumerate(lineas):
            z = h * .5 - h * (i + .75) / (n + .5)
            if i in marca:
                caja(f"{nombre}m{i}", (0, .012, z), (w * .9, .01, alto * 1.25), mat("fluor", srgb(255, 236, 60), .8, emit=.3), v)
            if tx:
                numero(f"{nombre}t{i}", tx, (0, .018, z), min(alto, 1.5 * w * .9 / max(1, len(tx))), mat(f"tinta{tinta}", srgb(*tinta), .7), parent=v)
        return v

    def avion(nombre="avion", s=1.0):
        """Avión de papel que vuela hacia +x de su raíz."""
        m = mat("papel_av", srgb(255, 252, 240), .8, emit=.25)
        me = bpy.data.meshes.new(nombre)
        me.from_pydata([(.42, 0, 0), (-.3, .3, .06), (-.3, .05, 0), (-.3, 0, -.14), (-.3, -.05, 0), (-.3, -.3, .06)], [], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)])
        o = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(o)
        o.data.materials.append(m)
        o.scale = (s,) * 3
        return o

    def micro(p, lado="L", col=(40, 42, 56)):
        """Micrófono en la mano (con `xs=`)."""
        h = world(bpy.data.objects[f"{p.n}_mano{lado}"]).translation
        for o in (cilindro(f"{p.n}mi", h + Vector((0, -.02, -.02)), h + Vector((0, -.06, -.3)), .028, mat("mic_m", srgb(36, 38, 48), .4), None, 12),
                  esfera(f"{p.n}mb", h + Vector((0, -.07, -.36)), (.068, .068, .08), mat(f"mic{col}", srgb(*col), .7), None, 16)):
            o.parent = p.el[lado]
            o.matrix_parent_inverse = world(p.el[lado]).inverted()

    def acerca_micro(p, t, lado="L"):
        a = ((-1.45, .12), (.1, -.15)) if lado == "L" else ((.1, .15), (-1.45, -.12))
        p.pose(fr(t), shoulders=a, elbows=(-.25, -.25))
