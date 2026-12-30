"""248 «Champions: el Real Madrid contra toda Inglaterra»: tira y afloja sobre pintura, un kilo por copa.
Guion: guiones/248_madrid_vs_inglaterra.yaml. Liverpool 6, United 3, Chelsea 2, Forest 2, Aston Villa 1, City 1 = 15; Real Madrid, 15."""
from . import duelo as du
from .duelo import bpy

if bpy is not None:
    from .duelo_kit import *
    from .duelo_mundos import *
    from .video_bernabeu import copa_europa
    from .video_maldicion import _torno

    F, ETQ = (ROJ, AZU), ("INGLATERRA", "REAL MADRID")
    SEIS = ((lambda: jug("liver", (200, 16, 40), "8", "raya", "castano", "clara", rib=ORO), "LIVERPOOL"),
            (lambda: jug("manu", (214, 30, 34), "10", "pinchos", "rubio", "clara", pan=BLA, med=(24, 24, 30)), "MANCHESTER UNITED"),
            (lambda: jug("chels", (24, 66, 176), "11", "rapado", "negro", "oscura", med=BLA), "CHELSEA"),
            (lambda: jug("villa", (122, 22, 60), "9", "raya", "rubio", "clara", pan=BLA, med=(140, 200, 235), rib=(140, 200, 235), bar=False), "ASTON VILLA"),
            (lambda: jug("city", (120, 184, 232), "17", "pinchos", "castano", "clara", pan=BLA), "MANCHESTER CITY"),
            (lambda: jug("forest", (226, 24, 44), "6", "raya", "negro", "media", pan=BLA, bar=True), "NOTTINGHAM FOREST"))
    ALT = (1.8, 1.84, 1.82, 1.78, 1.86, 1.82)

    def base(sc, n, dur, dx, ci=None, cm=None, **k):
        m = cuerda(sc, n, dur, dx, ETQ, F, "pintura", **k)
        if ci:
            m.e.marcador(ci, cm or [(0, -1)])
        return m

    def club(m, i, t0=-1.0, cara="grito"):
        return m.tira(SEIS[i][0], 1, i, 11 + i, t0=t0, alto=ALT[i], cara=cara)

    def copas(p, n, t0, dur, por=3, s=.62):
        """n copas de plata que aparecen una a una encima de la cabeza."""
        z = p.h * 1.36
        for i in range(n):
            fila, col = divmod(i, por)
            de = min(por, n - fila * por)
            c = copa_europa(f"cp{p.n}{i}", (0, 0, -70), s)
            t1 = t0 + .09 * i
            if i == 0:                                                       # menos espejo: reflejaba el césped y salía verde
                b = bpy.data.materials["plata_europa"].node_tree.nodes["Principled BSDF"].inputs
                b["Roughness"].default_value, b["Metallic"].default_value = .32, .55
                b["Base Color"].default_value = (.86, .88, .93, 1)
            key(c, 1, scale=(.001,) * 3, location=(3 * i, 0, -70))
            for f in range(fr(t1), fr(dur) + 4, 2):
                t = (f - 1) / FPS
                u = min(1, (t - t1) / .22)
                key(c, f, scale=(s * (u + .35 * math.sin(u * PI)),) * 3,
                    location=p.pos(t) + Vector(((col - (de - 1) / 2) * .46, -.05, z + fila * .46 + .03 * math.sin(t * 5 + i))), rotation_euler=(0, 0, .5 * math.sin(t * 3 + i)))

    def fila(t, x=0.0, cam=(-1.0, 3.7, 2.1), z=.8):
        return toma(t, (cam[0] + x, cam[1], cam[2]), (cam[0] + .5 + x, cam[1] - .2, cam[2] - .1), (2.5 + x, 0, z), lente=20)

    def frente(t, x=0.0, d=5.9, z=1.0):
        return toma(t, (x, d, 1.9), (x, d - .5, 1.8), (x, 0, z), lente=24)

    def cara_de(t, p, lado=1, d=3.8, z=1.5):
        return dict(t=t, sigue=p.pos, de=((-lado * .9, d, 1.65), (-lado * .7, d - .35, 1.6)), mira=((0, 0, z), (0, 0, z + .02)), lente=34)

    def s_gancho(sc, dur):
        """El Real Madrid solo ~1,7 · toda Inglaterra junta ~2,9."""
        m = base(sc, "gancho", dur, [(0, 0), (1.6, -.12), (2.6, .1), (dur, .35)])
        c = m.tira("cr_mad", -1, 0, 4, cara="grito")
        g = [club(m, i, cara=("grito", "enfadado")[i % 2]) for i in range(6)]
        caras(c, (1.5, "enfadado"), (2.8, "sorpresa"))
        e = m.e
        e.titulo("¿QUIÉN TIENE", "MÁS CHAMPIONS?")
        nombre(e, 1.55, 2.5, "REAL MADRID", c, AZU)
        e.fx("golpe", t0=0, dur=.35)
        e.planos([frente(0), cara_de(1.5, c, -1, 3.5, 1.72), fila(2.55)], latigos=[1.5, 2.55], temblores=[(0, 9, .04)])
        return e

    def llegan(m, quienes, ts, vs, fin, dur):
        e = m.e
        ps = [club(m, i, t0=t) for i, t in zip(quienes, ts)]
        for k, (p, i, t) in enumerate(zip(ps, quienes, ts)):
            humo((1.75 + i * 1.16 + m.x(t + .34), .3, .1), t + .32, (250, 246, 238), 10, .6, 3 + i)
            copas(p, vs[k], t + .45, dur)
            e.cifra(t + .5, (list(ts) + [fin])[k + 1] - .05, f"+{vs[k]}", SEIS[i][1], "blanco")
        return ps

    def s_nueve(sc, dur):
        """Liverpool 6 .75 · United 1,35, 3 2,39 · nueve 3,19."""
        m = base(sc, "nueve", dur, [(0, -.1), (.5, -.1), (.95, .2), (2.0, .22), (2.4, .32), (dur, .34)], [(0, 0), (.6, 0), (1.05, 6), (2.0, 6), (2.45, 9)])
        c = m.tira("cr_mad", -1, 0, 4, cara="picaro")
        caras(c, (.9, "enfadado"))
        ps = llegan(m, (0, 1), (.2, 1.62), (6, 3), 3.05, dur)
        e = m.e
        e.cifra(3.05, 9, "¡NUEVE!", "", "rojo")
        e.planos([cara_de(0, ps[0], 1, 4.7, 1.95), cara_de(1.64, ps[1], 1, 4.7, 1.9), frente(2.92, .8, 6.6, 1.35)], latigos=[1.64, 2.92], temblores=[(.54, 9, .06), (1.96, 9, .05)])
        return e

    def s_trece(sc, dur):
        """Chelsea 2 .89 · Aston Villa 1 1,99 · City 1 3,29 · trece 3,73."""
        m = base(sc, "trece", dur, [(0, .34), (.4, .34), (.9, .42), (1.6, .42), (2.0, .48), (2.9, .48), (3.3, .55)], [(0, 9), (.5, 9), (.95, 11), (1.75, 11), (2.05, 12), (3.0, 12), (3.35, 13)])
        c = m.tira("cr_mad", -1, 0, 4, cara="enfadado")
        for i in (0, 1):
            club(m, i, cara="feliz")
        ps = llegan(m, (2, 3, 4), (.1, 1.32, 2.55), (2, 1, 1), 3.65, dur)
        e = m.e
        e.cifra(3.68, 9, "¡TRECE!", "", "rojo")
        e.planos([cara_de(0, ps[0], 1, 4.4, 1.85), cara_de(1.34, ps[1], 1, 4.4, 1.85), cara_de(2.57, ps[2], 1, 4.4, 1.85), cara_de(3.6, c, -1, 3.5)], latigos=[1.34, 2.57, 3.6],
                 temblores=[(.44, 9, .05), (1.66, 9, .05), (2.89, 9, .05)])
        return e

    def s_raro(sc, dur):
        """Nottingham Forest 1,35 · tiene dos 2,39 · ¡Más Champions que Ligas! 3,19."""
        m = base(sc, "raro", dur, [(0, .55), (1.4, .55), (1.9, .64)], [(0, 13), (2.3, 13), (2.7, 15)])
        c = m.tira("cr_mad", -1, 0, 4, cara="grito")
        for i in range(3, 5):
            club(m, i, cara="enfadado")
        p = club(m, 5, t0=1.05, cara="picaro")
        caras(p, (3.1, "grito"))
        humo((1.75 + 5 * 1.16 + m.x(1.39), .3, .1), 1.37, (250, 246, 238), 12, .7, 3)
        copas(p, 2, 2.35, dur)
        li = _torno("liga", [(0, 0), (.17, 0), (.17, .1), (.07, .14), (.05, .26), (.15, .36), (.2, .62), (.18, .63), (0, .6)], metal("oro_liga", (250, 196, 60), .2), 28, (0, 0, -70))
        for f in range(fr(3.75), fr(dur) + 4, 2):
            t = (f - 1) / FPS
            u = min(1, (t - 3.75) / .22)
            key(li, f, location=p.pos(t) + Vector((-.86, .4, .78 + .02 * math.sin(t * 5))), scale=(.85 * (u + .3 * math.sin(u * PI)),) * 3)
        e = m.e
        nombre(e, 1.45, 2.3, "NOTTINGHAM FOREST", p, ROJ)
        e.cifra(2.37, 3.6, "2", "CHAMPIONS", "blanco")
        e.cifra(3.72, 9, "1", "LIGA", "amarillo")
        e.planos([cara_de(0, c, -1, 3.5), cara_de(1.0, p, 1, 4.6, 1.75), cara_de(2.32, p, 1, 4.3, 1.85)], latigos=[1.0, 2.32], temblores=[(1.39, 9, .06)])
        return e

    def s_tiron(sc, dur):
        """Seis equipos tirando a la vez .15 · el Madrid no se mueve 2,35."""
        m = base(sc, "tiron", dur, [(0, .62), (1.2, .7), (1.7, .3), (dur, .26)], [(0, 15)])
        c = m.tira("cr_mad", -1, 0, 4, cara="enfadado")
        caras(c, (1.8, "picaro"))
        for i in range(6):
            p = club(m, i, cara=("enfadado", "grito")[i % 2])
            caras(p, (2.2, "sorpresa"))
        e = m.e
        e.cifra(.2, 1.75, "6 CONTRA 1", "", "rojo")
        e.cifra(2.3, 9, "NI SE MUEVE", "", "celeste")
        e.planos([fila(0, .2), frente(1.0, 0, 6.5), cara_de(1.8, c, -1, 3.1)], latigos=[1.8], temblores=[(.2, 45, .02)])
        return e

    def s_cierre(sc, dur):
        """Inglaterra, quince 1,27 · Madrid 1,99, quince 2,67 · Empate 3,25: se rompe la cuerda."""
        m = base(sc, "cierre", dur, [(0, .3), (1.2, .5), (1.9, .4), (2.7, .02), (3.2, 0)], [(0, 15)], [(0, 0), (2.0, 0), (2.7, 15)], rompe=3.28)
        c = m.tira("cr_mad", -1, 0, 4, cara="enfadado")
        g = [club(m, i, cara=("grito", "enfadado")[i % 2]) for i in range(6)]
        caras(c, (2.0, "grito"), (3.3, "sorpresa"), (4.2, "feliz"))
        for p in g:
            caras(p, (3.3, "sorpresa"))
        copas(c, 15, 2.02, dur, 5, .5)
        humo((0, .4, 1.1), 3.28, (255, 240, 200), 12, .7, 4)
        for s in (-1, 1):
            confeti_desde((s * 2.6, 1.8, 0), 1.6, 3.2, 70, fr(3.35), fr(dur) + 20, 21 + s)
        e = m.e
        e.cifra(1.2, 2.55, "15", "TODA INGLATERRA", "rojo")
        e.cifra(2.62, 3.2, "15", "REAL MADRID", "celeste")
        e.cifra(3.28, 9, "¡EMPATE!", "15 A 15", "amarillo")
        e.fx("golpe", t0=3.28, dur=.35)
        e.planos([fila(0, .2), cara_de(1.9, c, -1, 5.4, 2.15), toma(3.0, (-.2, 8.0, 2.2), (-.2, 7.6, 2.1), (-.2, 0, 1.45), lente=22)], latigos=[1.9, 3.0], temblores=[(3.28, 14, .08)])
        return e

    ESCENAS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("s_")}
else:
    ESCENAS = {}


def main():
    du.main(ESCENAS)


if __name__ == "__main__":
    main()
