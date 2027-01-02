"""201 «Chicharito o seis estrellas juntas»: suben por la escalera de una pirámide; cada gol es un peldaño. Las estrellas se
relevan: cuando a una se le acaban los goles, se sienta. Guion: guiones/201_chicharito.yaml. Motor: duelo.py.
Di María 4, Falcao 4, Alexis 5, Depay 7, Antony 12, Sancho 12 = 44. Chicharito 59."""
from __future__ import annotations

import math
import random

from . import duelo as du
from .duelo import FPS, bpy, fr, valor

VERDE, AZUL = (0, 140, 80), (120, 60, 190)
DY, DZ = 0.36, 0.23                           # huella y contrahuella: un gol = un peldaño
XC, XE = 1.25, -1.25                          # +x sale a la izquierda en cámara
CIMA = 59
RELEVO = [(4, "DI MARÍA"), (8, "FALCAO"), (13, "ALEXIS"), (20, "DEPAY"), (32, "ANTONY"), (44, "SANCHO")]

if bpy is not None:
    from mathutils import Vector

    from .core import key, mat, srgb
    from .duelo import Escena, _alto, _caja, _cilindro, _vacio, copia, degradado, esfera, nubes, pelota
    from .famosos import barba, diadema, melena, rayas
    from .personaje import Personaje
    from .video_iberia import fiesta, numero
    from .video_maldicion import _torno, confeti_desde
    from .video_penalti import vida
    from .video_piscina import brazos_arriba
    from .video_temblor import jarras, manos_cabeza

    def _q(n, **k):
        return Personaje(n, **k).build()

    def chicharito():
        return _q("chicha", kit=(0, 120, 70), num="14", pelo="pinchos", pelo_col=(46, 30, 20), piel=(232, 184, 146), ojos=(70, 90, 50),
                  pantalon=(245, 245, 248), medias=(200, 20, 40), ribete=(255, 255, 255))

    def estrella(i):
        if i == 0:
            p = _q("dimaria", kit=(245, 245, 250), num="7", pelo="rapado", pelo_col=(34, 24, 18), piel=(228, 180, 142), ojos=(50, 34, 22),
                   pantalon=(22, 22, 30), medias=(245, 245, 250), ribete=(120, 185, 235))
            rayas(p, (245, 245, 250), (120, 185, 235), n=15)
            return p
        if i == 1:
            p = _q("falcao", kit=(255, 212, 0), num="9", pelo="rapado", pelo_col=(40, 26, 18), piel=(222, 172, 130), ojos=(60, 40, 24),
                   pantalon=(20, 50, 140), medias=(210, 30, 40), ribete=(20, 50, 140))
            melena(p, (40, 26, 18), largo=.3)
            return p
        if i == 2:
            return _q("alexis", kit=(214, 20, 34), num="7", pelo="pinchos", pelo_col=(18, 14, 12), piel=(206, 152, 110), ojos=(40, 28, 18),
                      pantalon=(20, 50, 140), medias=(250, 250, 250), ribete=(255, 255, 255))
        if i == 3:
            p = _q("depay", kit=(255, 120, 10), num="10", pelo="rapado", pelo_col=(24, 18, 14), piel=(168, 116, 80), ojos=(44, 30, 20),
                   pantalon=(255, 255, 255), medias=(255, 120, 10), ribete=(20, 20, 26))
            diadema(p)
            barba(p, (28, 20, 16), grosor=.008, densa=False)
            return p
        if i == 4:
            return _q("antony", kit=(252, 220, 40), num="19", pelo="rapado", pelo_col=(240, 214, 140), piel=(176, 122, 84), ojos=(44, 30, 20),
                      pantalon=(20, 60, 160), medias=(250, 250, 250), ribete=(0, 140, 70))
        return _q("sancho", kit=(250, 250, 252), num="25", pelo="rizos", pelo_col=(20, 14, 12), piel=(122, 80, 52), ojos=(40, 26, 16),
                  pantalon=(24, 34, 84), medias=(250, 250, 252), ribete=(200, 20, 40))

    def escalon(v):
        return Vector((0, v * DY, v * DZ))

    def mundo():
        degradado([(0.0, (70, 120, 70)), (0.48, (255, 226, 150)), (0.54, (255, 170, 110)), (0.66, (240, 110, 130)),
                   (1.0, (90, 70, 170))], 0.95)
        pi, pi2, ju = mat("piedra", srgb(226, 190, 136), .9), mat("piedra2", srgb(200, 158, 108), .9), mat("junta", srgb(176, 128, 88), .9)
        # escalinata completa con alfardas a los lados
        for v in range(-3, CIMA + 1):
            p = escalon(v)
            _caja(f"esc{v}", (0, p.y - DY / 2, p.z - .6), (4.7, DY + .02, 1.2), pi if v % 2 else pi2)
        L = math.hypot(CIMA * DY, CIMA * DZ)
        an = math.atan2(DZ, DY)
        for s in (-1, 1):
            o = _caja(f"alf{s}", (s * 2.75, CIMA * DY / 2, CIMA * DZ / 2 - .25), (.75, L + 1.4, 1.1), ju, bisel=.08)
            o.rotation_euler = (an, 0, 0)
            fu = mat("llama_t", srgb(255, 150, 30), .5, emit=5)
            for v in range(0, CIMA + 1, 10):                # pebeteros y cartel de altura
                q = escalon(v)
                _torno(f"peb{s}{v}", [(0, 0), (.16, 0), (.1, .25), (.27, .5), (.2, .5), (0, .42)], pi2, 16, (s * 2.75, q.y, q.z + .28))
                ll = esfera(f"ll{s}{v}", (s * 2.75, q.y, q.z + .95), (.15, .15, .3), fu, seg=12)
                for f in range(1, 220, 4):
                    k = 1 + .25 * math.sin(f * .9 + v + s)
                    key(ll, f, scale=(.15 * k, .15 * k, .3 * (2 - k)))
                if v:
                    _caja(f"car{s}{v}", (s * 2.75, q.y + .35, q.z + .33), (.8, .1, .46), mat("cartel_v", srgb(150, 40, 70), .6), bisel=.05)
                    numero(f"cn{s}{v}", str(v), (s * 2.75, q.y + .42, q.z + .33), .34, mat("cartel_t", srgb(255, 236, 180), .5))
        # cuerpos escalonados de la pirámide a los lados
        for k in range(7):
            y0, z0 = CIMA * DY * k / 7, CIMA * DZ * k / 7
            for s in (-1, 1):
                _caja(f"cuerpo{k}{s}", (s * (9.5 - k * .55), (y0 + CIMA * DY + 6) / 2 + .8, z0 - .2), (12.6 - 1.1 * k, CIMA * DY + 5 - y0, 2.0),
                      pi if k % 2 else pi2, bisel=.12)
        q = escalon(CIMA)
        _caja("cima", (0, q.y + 4.0, q.z - .6), (12, 8.0, 1.2), pi, bisel=.05)
        # plaza y selva abajo
        _caja("plaza", (0, -30, -1.9), (300, 130, .2), mat("selva_s", srgb(74, 150, 62), .95))
        _caja("plaza2", (0, -9, -1.75), (17, 17, .2), mat("arena_s", srgb(238, 200, 140), .95))
        rng = random.Random(9)
        ho = [mat(f"arbol{i}", srgb(*c), .9) for i, c in enumerate(((44, 130, 60), (70, 160, 60), (30, 110, 70)))]
        base = [esfera(f"arb{i}", (0, 0, -60), (1, 1, .85), h, seg=14) for i, h in enumerate(ho)]
        for i in range(150):
            x, y = rng.uniform(-42, 42), rng.uniform(-66, 2)
            if abs(x) < 11 and y > -20:
                continue
            r = rng.uniform(1.4, 3)
            copia(rng.choice(base), f"ar{i}", (x, y, -1.2 + r * .3), (r, r, r * .8))
        for j, (x, y, h) in enumerate(((-19, -42, 9), (17, -50, 12), (34, -62, 10), (-38, -66, 12))):
            for k in range(6):                              # otras pirámides al fondo
                a = h * 1.35 * (1 - k / 7)
                _caja(f"pir{j}{k}", (x, y, -1.8 + h * (k + .5) / 6), (a, a, h / 6), pi if k % 2 else pi2, bisel=.1)
            _caja(f"tpl{j}", (x, y, -1.8 + h + .6), (h * .22, h * .22, 1.4), ju, bisel=.1)
        for i, (x, y, h) in enumerate(((-24, -95, 20), (6, -104, 26), (38, -98, 22))):
            _torno(f"mt{i}", [(0, 0), (h * 1.5, 0), (h * .5, h * .7), (0, h)], mat("monte_v", srgb(120, 84, 150), .95), 16, (x, y, -3))
        esfera("sol", (13, -112, 14), (6, 1, 6), mat("sol_m", srgb(255, 236, 160), .5, emit=3))
        nubes(16, ((-40, 40), (-80, -40), (12, 30)), 5, (255, 226, 214), (1.4, 2.8))
        # papel picado: guirnaldas de lado a lado
        cols = [(255, 60, 130), (255, 200, 30), (40, 180, 230), (90, 200, 90), (160, 80, 220), (255, 120, 40)]
        cu = mat("cordel", srgb(250, 240, 220), .8)
        for j, v in enumerate(range(6, CIMA + 8, 12)):
            c = escalon(v)
            zt = c.z + 6.6
            for s in (-1, 1):
                _cilindro(f"pal{j}{s}", (s * 3.3, c.y, c.z - 1), (s * 3.3, c.y, zt + .1), .05, ju)
            for i in range(11):
                u = i / 10
                x, z = -3.3 + 6.6 * u, zt - 1.0 * 4 * u * (1 - u) * .55
                if i < 10:
                    u2 = (i + 1) / 10
                    _cilindro(f"cor{j}{i}", (x, c.y, z), (-3.3 + 6.6 * u2, c.y, zt - 2.2 * u2 * (1 - u2)), .012, cu, None, 6)
                    o = _caja(f"pp{j}{i}", (x + .33, c.y, z - .34), (.52, .015, .46), mat(f"pap{(i + j) % 6}", srgb(*cols[(i + j) % 6]), .7))
                    for f in range(1, 220, 8):
                        key(o, f, rotation_euler=(.3 * math.sin(f * .12 + i + j), 0, .1 * math.sin(f * .09 + i)))

    def carril(n, x, col, claves, dur):
        """Peldaños que se encienden de color cuando el contador los alcanza."""
        ms = [mat(f"pel{n}{k}", srgb(*c), .4, coat=.4, emit=.25) for k, c in enumerate((col, tuple(min(255, int(v * .6 + 100)) for v in col)))]
        fin, ini = int(round(max(v for _, v in claves))), int(round(valor(claves, 0)))
        f = 0
        for k in range(1, fin + 1):
            p = escalon(k)
            o = _caja(f"pl{n}{k}", (x, p.y - DY / 2 + .015, p.z - DZ / 2 + .02), (2.15, DY + .02, DZ), ms[(k // 5) % 2], bisel=.02)
            if k > ini:
                while valor(claves, f / 120) < k - .2 and f / 120 < dur + 1:
                    f += 1
                f0 = fr(f / 120)
                l = o.location.copy()
                key(o, max(0, f0 - 1), scale=(.001,) * 3, location=l)
                key(o, f0 + 1, scale=(1.04, 1.1, 1.5), location=l + Vector((0, 0, .06)))
                key(o, f0 + 5, scale=(1, 1, 1), location=l)

        def pos(t):
            v = valor(claves, t)
            return Vector((x, v * DY - .14, v * DZ + .02))
        return pos

    def subir(p, pos, t0, t1, fase0=0.0):
        """Sube corriendo siguiendo el contador entre t0 y t1; apoya en peldaños enteros."""
        fase, y0 = fase0, pos(t0).y
        corre = True
        for f in range(fr(t0), fr(t1) + 1, 2):
            t = (f - 1) / FPS
            q = pos(t)
            v = (pos(t + .04).y - pos(t - .04).y) / .08
            fase += max(0, q.y - y0) / .42
            y0 = q.y
            if v > .3:
                p.zancada(f, fase, amp=min(1.25, .75 + v / 8), inclina=.1)
                corre = True
            elif corre:
                p.reposo(f + 3)
                corre = False
            key(p.root, f, location=q, rotation_euler=(0, 0, math.pi))

    def sentado(p, v, f=1, cara="triste"):
        """Agotado, sentado en el borde de su peldaño, fuera del carril."""
        q = escalon(v) + Vector((-2.72, .1, .18))
        key(p.root, f, location=q + Vector((0, 0, -.1)), rotation_euler=(0, 0, math.pi - .25))
        p.pose(f, hips=(-1.45, -1.4), knees=(1.35, 1.3), shoulders=((-.7, .25), (-.7, -.25)), elbows=(-.5, -.5), lean=.25, pelvis_z=-.42)
        p.cabeza(f, .15, -.15)
        p.expresion(f, cara)

    def balones(pos, t0, t1, n, sem):
        """Balones que ruedan escaleras abajo por delante sin tocar a nadie."""
        rng = random.Random(sem)
        for i in range(n):
            b = pelota(f"bj{sem}{i}", .17)
            x = pos(t0).x + rng.choice((-1, 1)) * rng.uniform(.62, .95)
            t = t0 + (t1 - t0) * i / max(1, n - 1)
            b0 = pos(t) + Vector((0, 5.0, 0))
            key(b, fr(t) - 1, scale=(.001,) * 3)
            for k in range(0, 34, 2):
                u = k / FPS
                y = b0.y - 9 * u
                key(b, fr(t) + k, scale=(.17,) * 3, location=(x, y, y / DY * DZ + .3 + .55 * abs(math.sin(u * 9))), rotation_euler=(u * 14, 0, 0))
            key(b, fr(t) + 35, scale=(.001,) * 3)

    def montar(sc, nombre, dur, ca, ce, quien=(), sentados=()):
        """quien = [(i, t0, t1)] relevos que corren en esta escena; sentados = estrellas que ya terminaron."""
        e = Escena(sc, nombre, dur, VERDE, AZUL, "CHICHARITO", "SEIS ESTRELLAS")
        mundo()
        pc, pe = carril("c", XC, (0, 170, 90), ca, dur), carril("e", XE, (150, 70, 220), ce, dur)
        e.sa, e.sb = pc, pe
        e.a = _alto(chicharito(), 1.72)
        e.a.root["fisica"] = True
        e.a.reposo(1)
        subir(e.a, pc, 0, dur)
        vida(e.a, dur, 3)
        e.st = {}
        for i in sentados:
            p = _alto(estrella(i), 1.72)
            p.root["fisica"] = True
            sentado(p, RELEVO[i][0], 1)
            vida(p, dur, 20 + i)
            e.st[i] = p
        for i, t0, t1 in quien:
            p = _alto(estrella(i), 1.75)
            p.root["fisica"] = True
            q = pe(t0)
            if t0 > 0:                                        # espera al lado y entra al carril en su relevo
                p.reposo(1)
                key(p.root, 1, location=(40, 0, 0), rotation_euler=(0, 0, math.pi))
                key(p.root, fr(t0) - 5, location=(40, 0, 0))
                key(p.root, fr(t0) - 4, location=q + Vector((0, 0, 1.7)), rotation_euler=(0, 0, math.pi))
            p.reposo(fr(t0) if t0 else 1)
            subir(p, pe, t0, t1)
            p.expresion(1, "enfadado")
            if t1 < dur - .2:                                 # se le acaban los goles: salta a un lado y se sienta
                p.expresion(fr(t1), "dolor")
                key(p.root, fr(t1) + 3, location=pe(t1) + Vector((-.75, 0, .45)), rotation_euler=(0, 0, math.pi))
                sentado(p, RELEVO[i][0], fr(t1) + 7, "triste")
            vida(p, dur, 20 + i)
            e.st[i] = p
        e.sm = lambda t: Vector((0, max(pc(t).y, pe(t).y), max(pc(t).z, pe(t).z)))
        e.marcador(ca, ce)
        return e

    # --- tomas: la cámara va por delante, más arriba en la escalera
    def pp(t, s, lado=.35):
        return dict(t=t, sigue=s, de=((lado, 3.1, 3.15), (lado * .5, 2.8, 3.0)), mira=((0, 0, 1.42), (0, 0, 1.44)), lente=36)

    def medio(t, s, lado=.9, d=5.6):
        return dict(t=t, sigue=s, de=((lado, d, 4.4), (lado * .4, d - .5, 4.1)), mira=((0, 0, 1.0), (0, 0, 1.05)), lente=29)

    def picado(t, s, lado=.8):
        return dict(t=t, sigue=s, de=((lado, 5.2, 6.9), (lado * .5, 4.9, 6.5)), mira=((0, .5, .6), (0, .5, .6)), lente=28)

    def lateral(t, s, sg):
        return dict(t=t, sigue=s, de=((sg * 4.4, 3.4, 3.7), (sg * 4.0, 3.1, 3.5)), mira=((0, .1, 1.0), (0, .1, 1.0)), lente=27)

    def espalda(t, s, lado=.6):
        return dict(t=t, sigue=s, de=((lado, -4.2, .5), (lado * .5, -3.9, .6)), mira=((0, 2.4, 2.3), (0, 2.4, 2.3)), lente=25)

    def general(t, s, d=8.4):
        return dict(t=t, sigue=s, de=((.5, d, d * .64 + 1.5), (-.3, d - .8, d * .64 + 1.1)), mira=((0, .3, .8), (0, .3, .8)), lente=30)

    def s_gancho(sc, dur):
        e = montar(sc, "gancho", dur, [(0, 14), (dur + .4, 40)], [(0, 20), (dur + .4, 36)], [(4, 0, dur)], (1, 3))
        e.meta["marcador"] = None
        e.titulo("¿QUIÉN METIÓ", "MÁS GOLES?")
        e.a.expresion(1, "grito")
        e.a.expresion(fr(2.7), "feliz")
        e.cifra(1.75, 2.65, "6 ESTRELLAS", "", "blanco", y=1130)
        e.cifra(2.85, 9, "¿O ÉL SOLO?", "", "verde", y=1130)
        e.chapa(2.7, 9, "CHICHARITO", e.a.root, 2.5, VERDE)
        balones(e.sa, 0, 1.0, 4, 1)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([general(0, e.sm, 5.6), espalda(1.0, e.sb, .7), pp(1.7, e.sb, -.35), medio(2.65, e.sa)], latigos=[1.7, 2.65], temblores=[(0, 8, .05)])
        return e

    def s_dos(sc, dur):
        c = [(0, 0), (.1, 0), (.8, 4), (1.15, 4), (1.75, 8)]
        e = montar(sc, "dos", dur, [(0, 0)], c, [(0, 0, .95), (1, 1.12, dur)])
        jarras(e.a, fr(.5))
        e.a.expresion(1, "picaro")
        e.chapa(.05, .85, "DI MARÍA", e.st[0].root, 2.5, AZUL)
        e.chapa(1.15, 1.9, "FALCAO", e.st[1].root, 2.5, AZUL)
        e.cifra(.4, 1.0, "4", "GOLES", "blanco", y=1130)
        e.cifra(1.42, 1.93, "+4", "GOLES", "blanco", y=1130)
        e.cifra(1.97, 9, "8", "ENTRE LOS DOS", "amarillo", y=1130)
        e.planos([medio(0, e.sb, -.8), espalda(.75, e.sb, -.6), pp(1.15, e.sb), picado(1.9, e.sb)], latigos=[0, 1.15], temblores=[(1.97, 7, .04)])
        return e

    def s_tres(sc, dur):
        c = [(0, 8), (.05, 8), (.7, 13), (1.05, 13), (1.75, 20)]
        e = montar(sc, "tres", dur, [(0, 0)], c, [(2, 0, .85), (3, 1.03, dur)], (1,))
        e.chapa(.05, .8, "ALEXIS", e.st[2].root, 2.5, AZUL)
        e.chapa(1.06, 1.75, "DEPAY", e.st[3].root, 2.5, AZUL)
        e.cifra(.37, .95, "+5", "GOLES", "blanco", y=1130)
        e.cifra(1.28, 1.8, "+7", "GOLES", "blanco", y=1130)
        e.cifra(1.93, 9, "20", "ENTRE CUATRO", "amarillo", y=1130)
        e.planos([pp(0, e.sb, -.3), picado(.6, e.sb), medio(1.03, e.sb, .8, 5.2), espalda(1.6, e.sb, -.6), pp(1.98, e.sb)], latigos=[0, 1.03],
                 temblores=[(1.93, 7, .04)])
        return e

    def s_cuatro(sc, dur):
        c = [(0, 20), (.1, 20), (.86, 32), (1.12, 32), (1.85, 44)]
        e = montar(sc, "cuatro", dur, [(0, 0)], c, [(4, 0, .92), (5, 1.12, dur)], (3,))
        e.chapa(.1, .85, "ANTONY", e.st[4].root, 2.5, AZUL)
        e.chapa(1.12, 1.8, "SANCHO", e.st[5].root, 2.5, AZUL)
        e.st[5].expresion(fr(1.9), "feliz")
        e.cifra(.6, 1.05, "+12", "GOLES", "blanco", y=1130)
        e.cifra(1.42, 1.95, "+12", "GOLES", "blanco", y=1130)
        e.cifra(2.06, 9, "44", "ENTRE LAS SEIS", "amarillo", y=1130)
        e.fx("golpe", t0=2.06, dur=.3)
        e.planos([medio(0, e.sb, -.8), espalda(.6, e.sb, .6), pp(1.08, e.sb), picado(1.55, e.sb), pp(2.05, e.sb, -.3)], latigos=[0, 1.08],
                 temblores=[(2.06, 9, .06)])
        return e

    def s_raro(sc, dur):
        e = montar(sc, "raro", dur, [(0, 0)], [(0, 44)], (), (5, 4, 3))
        a = e.a
        a.expresion(1, "picaro")
        jarras(a, 1)
        jarras(a, fr(3.6))
        a.expresion(fr(4.1), "feliz")
        brazos_arriba(a, fr(4.35), 2.0)
        s5 = e.st[5]
        s5.expresion(1, "picaro")
        # lluvia de billetes y monedas sobre las estrellas; una sola moneda para Chicharito
        rng = random.Random(4)
        bi, mo = mat("billete", srgb(110, 200, 110), .7), mat("moneda", srgb(255, 200, 40), .25, coat=.6)
        q = escalon(44) + Vector((-2.4, 0, 0))
        for i in range(70):
            t = 1.3 + rng.random() * 1.9
            if i % 2:
                o = _caja(f"bil{i}", (0, 0, -40), (.42, .22, .015), bi)
            else:
                o = _cilindro(f"mon{i}", (0, 0, -.02), (0, 0, .02), .13, mo, None, 20)
            x, y = q.x + rng.uniform(-1.6, 1.6), q.y + rng.uniform(.75, 2.0)
            z1 = y / DY * DZ + .35
            r = rng.uniform(0, 6)
            for k in range(6):
                u = k / 5
                key(o, fr(t) + k * 6, location=(x + .3 * math.sin(k + r), y, z1 + 4.5 * (1 - u)), rotation_euler=(r + k, r * 2 + k * .8, k))
            key(o, fr(t) - 1, location=(0, 0, -40))
        pz = _cilindro("mon_c", (0, 0, -.03), (0, 0, .03), .26, mo, None, 28)
        pa = e.sa(0)
        for t, z in ((0, 40), (3.85, 40), (3.86, 4.6), (4.15, 3.0), (4.3, 2.75), (4.6, 2.85)):
            key(pz, fr(t), location=(pa.x, pa.y + .3, pa.z + z), rotation_euler=(math.pi / 2, 0, t * 5))
        e.cifra(2.1, 3.35, "{} M", "DE EUROS EN FICHAJES", "amarillo", [(2.1, 0), (2.7, 250)], y=1130)
        e.cifra(3.35, 3.6, "+250 M", "DE EUROS EN FICHAJES", "amarillo", y=1130)
        e.chapa(3.68, 4.2, "CHICHARITO", a.root, 2.5, VERDE)
        e.cifra(4.25, 9, "8 M", "", "verde", y=1130)
        cara = dict(t=0, sigue=e.sa, de=((.25, 3.7, 3.5), (.1, 2.5, 2.7)), mira=((0, 0, 1.45), (0, 0, 1.48)), lente=38)
        sq = lambda t: escalon(44) + Vector((-2.6, 0, 0))
        e.planos([cara, dict(t=1.1, sigue=sq, de=((1.4, 4.4, 4.2), (1.0, 4.0, 3.9)), mira=((.2, 0, .9), (.2, 0, .9)), lente=30),
                  dict(t=2.05, sigue=sq, de=((.5, 3.0, 2.9), (.3, 2.7, 2.7)), mira=((0, 0, 1.0), (0, 0, 1.0)), lente=34),
                  dict(t=2.85, sigue=sq, de=((1.8, 5.4, 5.8), (1.3, 5.0, 5.6)), mira=((.3, -.6, .4), (.3, -.6, .4)), lente=28),
                  medio(3.6, e.sa, .8, 5.0), pp(4.15, e.sa)], latigos=[1.1, 3.6], temblores=[(1.6, 8, .03)])
        return e

    def s_chicha(sc, dur):
        c = [(0, 0), (.12, 0), (1.5, 20)]
        e = montar(sc, "chicha", dur, c, [(0, 44)])
        e.a.expresion(1, "enfadado")
        e.a.expresion(fr(.5), "grito")
        balones(e.sa, .1, 1.3, 5, 2)
        e.cifra(.3, 1.15, "2010-11", "PRIMERA TEMPORADA", "blanco", y=1130)
        e.cifra(1.2, 9, "20", "GOLES, ÉL SOLO", "verde", y=1130)
        e.planos([medio(0, e.sa), espalda(.55, e.sa, .6), pp(1.05, e.sa), picado(1.6, e.sa)], latigos=[0], temblores=[(.12, 8, .05)])
        return e

    def s_cierre(sc, dur):
        c = [(0, 20), (.15, 20), (1.55, 46), (2.3, 59)]
        e = montar(sc, "cierre", dur, c, [(0, 44)], (), (5, 4))
        a = e.a
        a.expresion(1, "grito")
        e.st[5].expresion(1, "feliz")
        e.st[5].expresion(fr(1.0), "sorpresa")
        q = e.sa(3)
        fiesta(a, fr(2.4), fr(dur) + 6, tuple(q), math.pi, .22)
        balones(e.sa, .2, 1.6, 6, 3)
        confeti_desde((XC, q.y + .5, q.z), 2.8, 4.5, 170, fr(2.2), fr(dur) + 20, 21)
        e.cifra(.7, 1.4, "44", "LAS SEIS ESTRELLAS", "amarillo", y=1130)
        e.chapa(1.42, 1.9, "CHICHARITO", a.root, 2.5, VERDE)
        e.cifra(1.92, 9, "{}", "CHICHARITO, ÉL SOLO", "verde", [(1.92, 44), (2.3, 59)], y=1130)
        e.fx("golpe", t0=2.3, dur=.35)
        sq = lambda t: escalon(44) + Vector((-2.6, 0, 0))
        e.planos([medio(0, e.sa), dict(t=.6, sigue=sq, de=((1.6, 4.4, 4.2), (1.3, 4.0, 3.9)), mira=((.5, 0, .9), (.6, 0, .9)), lente=29),
                  pp(1.4, e.sa), espalda(1.8, e.sa, .5), medio(2.3, e.sa, .8, 5.2), general(2.95, e.sa, 6.0)], latigos=[0, 1.4],
                 temblores=[(.15, 8, .04), (2.3, 10, .07)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
