"""122 «¿Y si Serbia y Croacia fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): ambas en Yugoslavia hasta 1991; Yugoslavia semifinalista en 1930 y 1962; Croacia
subcampeona en 2018 y tercera en 1998 y 2022; Modrić, Balón de Oro 2018; Mitrović, máximo goleador de Serbia.
Bosnia y Herzegovina va en gris (vecino). Guion y voz: guiones/122_serbia_croacia.yaml."""
from .video_unpais import main as _main

ROJO_S, AZUL_S, BLANCO, ROJO_C, AZUL_C = (198, 54, 60), (12, 64, 140), (240, 240, 244), (220, 30, 40), (23, 23, 150)
KIT_SRB = dict(kit=ROJO_S, pantalon=BLANCO, medias=ROJO_S, ribete=AZUL_S)
KIT_CRO = dict(kit=BLANCO, pantalon=BLANCO, medias=AZUL_C, ribete=ROJO_C)


def _barba(p):
    from .famosos import barba
    barba(p, (20, 14, 10), grosor=0.012, densa=False)


CFG = dict(
    nombre_a="SERBIA", nombre_b="CROACIA",
    lon0=18.0, lat0=44.3, k=0.75, vista=(18.2, 44.3), cam_h=9.0, q_dx=-1.6,
    caja_mar=((12.8, 41.6), (23.6, 47.0)),
    frontera=[(18.85, 45.9), (19.0, 45.55), (19.4, 45.2), (19.1, 44.9)],
    resto_a=[(19.3, 44.4), (19.6, 43.9), (19.2, 43.5), (20.3, 42.9), (20.6, 42.3), (21.6, 42.25), (22.4, 42.3),
             (22.9, 42.9), (22.4, 43.6), (22.7, 44.2), (22.0, 44.5), (21.4, 44.8), (21.5, 45.2), (20.6, 45.6),
             (20.3, 46.1), (19.6, 46.2), (19.0, 46.0)],
    resto_b=[(18.2, 45.1), (17.0, 45.2), (16.0, 45.2), (15.8, 44.7), (16.2, 44.2), (17.3, 43.4), (17.7, 42.95),
             (18.5, 42.45), (17.5, 42.85), (16.4, 43.4), (15.4, 43.9), (15.0, 44.5), (14.5, 45.2), (13.6, 45.1),
             (13.5, 45.5), (14.6, 45.6), (15.4, 45.8), (16.3, 46.4), (16.9, 46.4), (17.6, 45.95)],
    vecinos=[[(16.1, 45.15), (17.0, 45.15), (18.2, 45.05), (19.05, 44.85), (19.25, 44.4), (19.55, 43.9), (19.15, 43.5),
              (18.5, 42.55), (17.75, 43.0), (17.35, 43.45), (16.3, 44.2), (15.9, 44.7)]],
    centro_a=(20.8, 44.0), centro_b=(16.6, 45.6), bandera_en=(14.5, 43.0),
    col_a=AZUL_S, col_b=ROJO_C, kit_a=KIT_SRB, kit_b=KIT_CRO,
    bandera=([ROJO_S, AZUL_S, BLANCO], [ROJO_C, BLANCO, AZUL_C]),
    hinchas=[ROJO_S, AZUL_S, BLANCO, ROJO_C, BLANCO, AZUL_C],
    asientos=((198, 54, 60), (232, 232, 236), (12, 64, 140)),
    estrella_a="mitrovic", estrella_b="modric",
    cracks=dict(
        mitrovic=dict(kit=ROJO_S, num="9", pelo="raya", pelo_col=(30, 22, 16), piel=(236, 196, 164),
                      ojos=(50, 40, 30), pantalon=BLANCO, medias=ROJO_S, ribete=AZUL_S, alto=1.89),
        modric=("MODRIC", 1.72),
        gvardiol=dict(kit=BLANCO, num="4", pelo="rapado", pelo_col=(40, 30, 20), piel=(240, 200, 170),
                      ojos=(60, 80, 110), pantalon=BLANCO, medias=AZUL_C, ribete=ROJO_C, alto=1.85),
    ),
    extras={"mitrovic": [_barba]},
    extras_gancho=(("10", "raya", (40, 30, 20), (236, 196, 164)), ("7", "raya", (60, 40, 26), (240, 200, 170))),
    escenas=dict(
        golpe=("golpe", dict(texto=('', 0.6))),
        gancho=("gancho", dict(a=0.39, b=1.01, q=1.85, corte=2.75, miedo=4.09)),
        mapa=("mapa", dict(hunde=0.53, oro=1.15, bandera=1.93)),
        historia=("dato", dict(texto=[("1991", 1.11, 0.6)], abrazo=2.67, piel_a=(236, 196, 164),
                               piel_b=(240, 200, 170))),
        yugo=("dato", dict(texto=[("1930", 1.05, 0.5), ("1962", 1.85, 0.5)], antiguo=True,
                           piel_a=(236, 196, 164), piel_b=(240, 200, 170))),
        croacia=("estrella", dict(quien="gvardiol", sale=0.27, texto=("2018", 2.11), fiesta=2.15)),
        modric=("estrella", dict(quien="b", sale=0.93, corona=1.67, fiesta=1.7)),
        mitrovic=("estrella", dict(quien="a", sale=0.83, texto=("Nº1", 1.77), corona=True, fiesta=1.8, lado=-1)),
        cierre=("cierre", dict(brazalete=0.87, yo_a=1.41, yo_b=1.6)),
    ),
    rotulos={
        "golpe": [('BALÓN DE ORO', 'amarillo', 0.0, 1.25), ('¿SERBIA + CROACIA?', 'blanco', 1.3, None)],
        "gancho": [("¿SERBIA + CROACIA?", "amarillo", 0.39, 2.7), ("DARÍA MIEDO", "rojo", 4.05, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.53, 1.13), ("UN PAÍS", "amarillo", 1.15, 1.9),
                 ("UNA SELECCIÓN", "amarillo", 1.93, None)],
        "historia": [("HASTA 1991", "amarillo", 0.9, 2.6), ("YUGOSLAVIA", "blanco", 2.67, None)],
        "yugo": [("2 SEMIFINALES", "amarillo", 1.0, None)],
        "croacia": [("FINAL 2018", "amarillo", 1.7, 3.2), ("3ª EN 1998 Y 2022", "blanco", 3.23, None)],
        "modric": [("MODRIC", "blanco", 0.9, 1.6), ("BALÓN DE ORO", "amarillo", 1.67, None)],
        "mitrovic": [("MITROVIC", "blanco", 0.8, 1.75), ("MÁXIMO GOLEADOR", "amarillo", 1.77, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.85, 1.4), ("¿MODRIC O MITROVIC?", "verde", 1.41, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
