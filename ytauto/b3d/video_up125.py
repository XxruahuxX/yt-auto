"""125 «¿Y si Irlanda e Irlanda del Norte fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): hasta 1921 una sola selección (IFA) para toda la isla; Mundiales: Irlanda 3
(1990, 1994, 2002; cuartos en 1990) e Irlanda del Norte 3 (1958, 1982, 1986; cuartos en 1958); George Best, Balón
de Oro 1968; ninguna fue al Mundial 2026. Medias banderas: colores de las camisetas (no la bandera del Úlster).
Guion y voz: guiones/125_irlandas.yaml."""
from .video_unpais import main as _main

VER_I, VER_N, BLA, NAR = (22, 155, 98), (0, 92, 50), (246, 246, 250), (255, 136, 62)
KIT_IRL = dict(kit=VER_I, pantalon=BLA, medias=VER_I, ribete=NAR)
KIT_NIR = dict(kit=VER_N, pantalon=BLA, medias=VER_N, ribete=BLA)


def _barba(p):
    from .famosos import barba
    barba(p, (40, 28, 20), grosor=0.012, densa=False)


CFG = dict(
    nombre_a="IRLANDA", nombre_b="IRLANDA DEL NORTE",
    lon0=-7.8, lat0=53.4, k=1.7, vista=(-7.8, 53.3), cam_h=10.0, q_dx=-1.6,
    caja_mar=((-12.0, 50.8), (-4.0, 56.2)),
    frontera=[(-7.25, 55.07), (-7.55, 54.8), (-7.9, 54.7), (-8.15, 54.45), (-7.75, 54.2), (-7.3, 54.15),
              (-7.0, 54.35), (-6.65, 54.05), (-6.27, 54.1)],
    resto_b=[(-5.9, 54.2), (-5.5, 54.35), (-5.45, 54.7), (-5.7, 54.85), (-6.0, 55.05), (-6.25, 55.2), (-6.9, 55.2)],
    resto_a=[(-6.2, 53.6), (-6.0, 53.0), (-6.3, 52.2), (-7.0, 52.1), (-8.3, 51.8), (-9.8, 51.45), (-10.3, 51.9),
             (-9.9, 52.6), (-9.3, 53.1), (-10.1, 53.5), (-9.9, 54.2), (-8.6, 54.3), (-8.6, 54.65), (-8.3, 55.15),
             (-7.6, 55.25)],
    centro_a=(-8.0, 53.0), centro_b=(-6.6, 54.6), bandera_en=(-10.9, 55.3),
    col_a=VER_I, col_b=VER_N, kit_a=KIT_IRL, kit_b=KIT_NIR,
    bandera=(("v", VER_I, BLA, NAR), [VER_N, BLA, VER_N]),
    hinchas=[VER_I, BLA, NAR, VER_N, BLA, VER_I],
    asientos=((0, 120, 70), (232, 232, 236), (0, 92, 50)),
    estrella_a="keane", estrella_b="best",
    cracks=dict(
        keane=dict(kit=VER_I, num="6", pelo="rapado", pelo_col=(60, 40, 26), piel=(240, 200, 176), ojos=(60, 70, 80),
                   pantalon=BLA, medias=VER_I, ribete=NAR, alto=1.78),
        best=dict(kit=VER_N, num="11", pelo="coleta", pelo_col=(30, 20, 14), piel=(242, 206, 182), ojos=(60, 80, 110),
                  pantalon=BLA, medias=VER_N, ribete=BLA, alto=1.75),
    ),
    extras={"keane": [_barba]},
    extras_gancho=(("10", "raya", (150, 90, 50), (244, 206, 180)), ("8", "raya", (60, 40, 26), (240, 200, 176))),
    escenas=dict(
        golpe=("golpe", dict(texto=('', 0.6))),
        gancho=("gancho", dict(a=0.45, b=1.17, q=2.43, corte=3.4, miedo=4.47)),
        mapa=("mapa", dict(hunde=0.57, oro=1.17, bandera=1.87)),
        historia=("dato", dict(texto=[("1921", 1.69, 0.6)], abrazo=2.67, antiguo=True)),
        mundiales=("bloques", dict(a=dict(cifra=("3", 0.85), alegre=0.87), b=dict(cifra=("3", 1.17), alegre=1.19),
                                   bote=2.71)),
        best=("estrella", dict(quien="best", sale=1.0, texto=("1968", 2.59), corona=2.01, fiesta=2.6, lado=-1)),
        keane=("estrella", dict(quien="keane", sale=0.6, fiesta=1.3)),
        cierre=("cierre", dict(brazalete=0.59, yo_a=1.17, yo_b=1.35)),
    ),
    rotulos={
        "golpe": [('BEST + KEANE', 'amarillo', 0.0, 1.0), ('¿LAS DOS IRLANDAS?', 'blanco', 1.05, None)],
        "gancho": [("¿IRLANDA + IRLANDA DEL NORTE?", "amarillo", 0.45, 3.35), ("DARÍA MIEDO", "rojo", 4.45, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.57, 1.15), ("UNA ISLA", "amarillo", 1.17, 1.85),
                 ("UNA SELECCIÓN", "amarillo", 1.87, None)],
        "historia": [("HASTA 1921", "amarillo", 1.5, 2.6), ("UNA SOLA SELECCIÓN", "blanco", 2.67, None)],
        "mundiales": [("3 MUNDIALES", "blanco", 0.85, 1.6), ("CADA UNA", "blanco", 1.17, 2.6),
                      ("LAS DOS, A CUARTOS", "amarillo", 2.71, None)],
        "best": [("GEORGE BEST", "blanco", 1.27, 2.0), ("BALÓN DE ORO 1968", "amarillo", 2.01, None)],
        "keane": [("ROY KEANE", "amarillo", 1.25, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.55, 1.17), ("¿KEANE O BEST?", "verde", 1.17, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
