"""136 «¿Y si Alemania y Polonia fueran un solo país?» (plantilla video_unpais.py): dos figuras por país.

Datos (comprobados el 16-dic-2026): Alemania 4 Mundiales (1954, 1974, 1990, 2014); Polonia tercera en 1974 y 1982;
Klose 16 goles en Mundiales; Lewandowski, máximo goleador y capitán de Polonia (sigue en la selección; Polonia no fue
al Mundial 2026). Boniek, estrella del 82. Frontera Óder-Neisse y contornos simplificados a mano. Caricaturas.
Guion y voz: guiones/136_alemania_polonia.yaml."""
from .video_unpais import main as _main

BLANCO, NEGRO, ROJO_P, ROJO_D, ORO_D = (245, 245, 248), (22, 22, 26), (220, 30, 50), (221, 0, 0), (255, 206, 0)
KIT_DE = dict(kit=BLANCO, pantalon=NEGRO, medias=BLANCO, ribete=NEGRO)
KIT_PL = dict(kit=BLANCO, pantalon=ROJO_P, medias=BLANCO, ribete=ROJO_P)

FRONTERA = [(14.22, 53.93), (14.4, 53.3), (14.15, 52.85), (14.6, 52.6), (14.7, 52.1), (14.75, 51.6), (15.0, 51.1),
            (14.82, 50.87)]
RESTO_A = [(14.3, 50.9), (13.5, 50.6), (12.5, 50.4), (12.2, 50.3), (12.5, 49.7), (13.0, 49.3), (13.8, 48.8),
           (13.4, 48.5), (13.0, 47.5), (12.2, 47.6), (11.0, 47.4), (10.2, 47.3), (9.6, 47.5), (8.6, 47.65), (7.6, 47.6),
           (7.6, 48.1), (8.2, 48.95), (7.6, 49.05), (6.4, 49.45), (6.4, 49.8), (6.1, 50.1), (6.4, 50.35), (6.0, 50.75),
           (6.1, 51.2), (5.9, 51.8), (6.8, 51.9), (7.0, 52.2), (7.0, 53.3), (8.0, 53.55), (8.6, 53.9), (8.9, 54.4),
           (8.6, 54.9), (9.9, 54.8), (10.9, 54.3), (11.6, 54.1), (12.5, 54.4), (13.6, 54.6), (14.0, 54.0)]
RESTO_B = [(15.4, 50.8), (16.3, 50.65), (16.6, 50.15), (17.0, 50.3), (17.8, 49.95), (18.6, 49.9), (19.4, 49.6),
           (20.1, 49.2), (21.0, 49.4), (22.1, 49.1), (22.6, 49.1), (22.8, 49.6), (24.0, 50.5), (24.1, 50.9),
           (23.6, 51.6), (23.6, 52.1), (23.2, 52.3), (23.9, 53.15), (23.5, 54.0), (22.8, 54.35), (21.4, 54.33),
           (19.6, 54.4), (18.7, 54.4), (18.4, 54.8), (17.0, 54.75), (16.0, 54.25), (14.6, 53.95)]

CFG = dict(
    nombre_a="ALEMANIA", nombre_b="POLONIA",
    lon0=15.0, lat0=51.5, k=0.5, vista=(15.0, 51.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((2.0, 44.0), (28.0, 58.0)),
    frontera=FRONTERA, resto_a=RESTO_A, resto_b=RESTO_B,
    centro_a=(10.3, 51.0), centro_b=(19.2, 52.0), bandera_en=(15.5, 46.6),
    col_a=(60, 60, 66), col_b=ROJO_P, kit_a=KIT_DE, kit_b=KIT_PL,
    bandera=([NEGRO, ROJO_D, ORO_D], [BLANCO, ROJO_P]),
    hinchas=[BLANCO, NEGRO, ROJO_P, ORO_D, BLANCO, ROJO_P],
    asientos=((40, 40, 46), (232, 232, 236), (220, 30, 50)),
    estrella_a="musiala", estrella_b="lewandowski",
    cuatro=["klose", "musiala", "lewandowski", "boniek"],
    cracks=dict(
        musiala=dict(kit=BLANCO, num="10", pelo="rizos", pelo_col=(18, 14, 10), piel=(160, 110, 76), ojos=(40, 26, 16),
                     pantalon=NEGRO, medias=BLANCO, ribete=NEGRO, alto=1.84),
        klose=dict(kit=BLANCO, num="11", pelo="rapado", pelo_col=(110, 80, 50), piel=(240, 200, 170), ojos=(70, 100, 130),
                   pantalon=NEGRO, medias=BLANCO, ribete=NEGRO, alto=1.84),
        lewandowski=("LEWANDOWSKI", 1.85),
        boniek=dict(kit=BLANCO, num="20", pelo="rizos", pelo_col=(170, 105, 55), piel=(244, 206, 180), ojos=(70, 100, 130),
                    pantalon=ROJO_P, medias=BLANCO, ribete=ROJO_P, alto=1.76),
    ),
    extras_gancho=(("10", "rizos", (18, 14, 10), (160, 110, 76)), ("9", "raya", (60, 42, 28), (244, 206, 178))),
    escenas=dict(
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.45)),
        mapa=("mapa", dict(hunde=0.71, oro=1.45, bandera=2.23)),
        mundiales=("bloques", dict(a=dict(copas=[1.01, 1.04, 1.07, 1.1], alegre=1.05),
                                   b=dict(cifra=("3º", 2.79), nota=("x2", 3.19), alegre=3.2), bote=1.01)),
        klose=("estrella", dict(quien="klose", sale=None, texto=("16", 1.15), corona=1.2, fiesta=1.2)),
        alemanes=("pareja", dict(quienes=("musiala", "klose"), sale=(None, 1.49))),
        polacos=("pareja", dict(quienes=("lewandowski", "boniek"), sale=(None, 3.17), texto=("Nº1", 1.67), lado=-1)),
        cierre=("cierre4", dict(brazalete=0.89, yo=1.49)),
    ),
    rotulos={
        "golpe": [("MUSIALA + KLOSE", "blanco", 0.0, 1.54), ("LEWANDOWSKI + BONIEK", "rojo", 1.57, 3.05),
                  ("¿EL MISMO EQUIPO?", "amarillo", 3.09, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.6, 1.42), ("UN PAÍS", "amarillo", 1.45, 2.2),
                 ("UNA SELECCIÓN", "amarillo", 2.23, None)],
        "mundiales": [("ALEMANIA: 4", "blanco", 0.75, 2.15), ("POLONIA: 3ª", "rojo", 2.21, 3.95),
                      ("1974 Y 1982", "amarillo", 4.05, None)],
        "klose": [("KLOSE", "blanco", 0.15, 1.1), ("16 GOLES EN MUNDIALES", "amarillo", 1.15, None)],
        "alemanes": [("MUSIALA", "blanco", 1.11, 1.46), ("KLOSE", "blanco", 1.49, None)],
        "polacos": [("LEWANDOWSKI", "rojo", 0.71, 1.64), ("MÁXIMO GOLEADOR", "amarillo", 1.67, 3.1),
                    ("BONIEK", "rojo", 3.17, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.85, 1.45), ("COMENTA", "blanco", 1.49, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
