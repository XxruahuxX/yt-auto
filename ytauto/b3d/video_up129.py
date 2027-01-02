"""129 «Messi vs Cristiano: sus goles con la selección sin amistosos» (plantilla video_unpais.py, sin mapa).

Idea de la referencia https://www.youtube.com/shorts/9B1EQxr1xjM, hecha a nuestra manera en 3D. Datos (comprobados
el 14-dic-2026): Cristiano 146 goles con Portugal (22 en amistosos), Messi 126 con Argentina (55 en amistosos) ->
sin amistosos 124 contra 71. Grandes torneos: Messi 21 en Mundiales + 14 en Copa América = 35; Cristiano 11 en
Mundiales + 14 en Eurocopas = 25. Guion y voz: guiones/129_messi_cristiano_goles.yaml."""
from .video_rioplata import ARGENTINA
from .video_unpais import main as _main

CELESTE, BLANCO, NEGRO, ROJ_P, VERDE_P, AMA = (120, 185, 235), (245, 245, 250), (22, 22, 30), (200, 16, 46), \
    (0, 102, 51), (252, 214, 30)
KIT_AR = dict(kit=CELESTE, pantalon=NEGRO, medias=BLANCO, ribete=BLANCO)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)

_PT = [(-8.9, 41.9), (-8.2, 42.1), (-6.2, 41.9), (-6.9, 41.0), (-6.9, 40.2), (-7.0, 39.6), (-7.5, 39.6), (-7.0, 38.9),
       (-7.3, 38.2), (-7.5, 37.2), (-8.9, 37.0), (-8.8, 38.7), (-9.5, 38.8), (-8.9, 40.3)]
_C, _S, _POS = (-7.8, 39.5), 2.6, (-47.5, -37.0)
PORTUGAL = [(_POS[0] + (x - _C[0]) * _S, _POS[1] + (y - _C[1]) * _S) for x, y in _PT]

CFG = dict(
    nombre_a="MESSI", nombre_b="CRISTIANO",
    lon0=-60.0, lat0=-37.0, k=0.2, vista=(-57.0, -37.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-78.0, -56.0), (-36.0, -18.0)),
    poly_a=ARGENTINA, poly_b=PORTUGAL, acerca_b=(-6.8, 0.0),
    centro_a=(-65.0, -33.0), centro_b=(-47.5, -37.0), bandera_en=(-46.0, -49.0),
    col_a=CELESTE, col_b=ROJ_P, kit_a=KIT_AR, kit_b=KIT_PT,
    bandera=([CELESTE, BLANCO, CELESTE], ("v", VERDE_P, ROJ_P, ROJ_P)),
    hinchas=[CELESTE, BLANCO, ROJ_P, VERDE_P, CELESTE, AMA],
    asientos=((120, 185, 235), (232, 232, 236), (200, 16, 46)),
    estrella_a="messi", estrella_b="cr7",
    cracks=dict(messi=("MESSI", 1.70), cr7=("CR7", 1.87)),
    extras_gancho=(("10", "rizos", (24, 18, 14), (150, 100, 70)), ("8", "raya", (40, 28, 20), (226, 180, 140))),
    escenas=dict(
        golpe=("golpe", dict(texto=("146", 0.6))),
        total=("bloques", dict(a=dict(cifra=("126", 1.49)), b=dict(cifra=("146", 0.83), alegre=2.75), bote=2.75)),
        amistosos=("bloques", dict(a=dict(cifra=("71", 4.59), triste=4.6), b=dict(cifra=("124", 2.71), alegre=2.75),
                                   bote=2.71)),
        torneos=("bloques", dict(a=dict(cifra=("35", 2.93), alegre=2.95), b=dict(cifra=("25", 4.51), triste=4.52),
                                 bote=2.93)),
        mundiales=("dato", dict(texto=[("21", 1.57, 0.6), ("11", 3.09, 0.5)])),
        messi=("estrella", dict(quien="a", sale=0.2, texto=("35", 0.69), corona=True, fiesta=0.7)),
        cierre=("cierre", dict(brazalete=0.33, yo_a=0.9, yo_b=1.37)),
    ),
    rotulos={
        "golpe": [("146 VS 126", "amarillo", 0.0, 1.6), ("¿QUIÉN TIENE MÁS?", "blanco", 1.63, None)],
        "total": [("GOLES CON SU SELECCIÓN", "blanco", 0.15, 2.7), ("GANA CRISTIANO", "rojo", 2.75, None)],
        "amistosos": [("SIN AMISTOSOS", "amarillo", 0.15, 2.65), ("CRISTIANO: 124", "rojo", 2.71, 4.0),
                      ("MESSI: 71", "blanco", 4.07, None)],
        "torneos": [("MUNDIAL + COPA/EURO", "amarillo", 0.55, 2.65), ("MESSI: 35", "blanco", 2.71, 4.0),
                    ("CRISTIANO: 25", "rojo", 4.07, None)],
        "mundiales": [("SOLO MUNDIALES", "amarillo", 0.25, 1.25), ("MESSI: 21", "blanco", 1.29, 2.7),
                      ("CRISTIANO: 11", "rojo", 2.75, None)],
        "messi": [("CAMBIA DE DUEÑO", "amarillo", 0.69, None)],
        "cierre": [("¿QUIÉN ES MEJOR?", "amarillo", 0.15, 1.3), ("¿MESSI O CRISTIANO?", "blanco", 1.37, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
