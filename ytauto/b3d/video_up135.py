"""135 «¿Y si España y Francia fueran un solo país?» (plantilla video_unpais.py): dos figuras por país.

Datos (comprobados el 16-dic-2026): Mundiales España 2 (2010 y 2026) y Francia 2 (1998 y 2018); Eurocopas España 4
(1964, 2008, 2012, 2024) y Francia 2 (1984, 2000); Mbappé, máximo goleador de la historia de los Mundiales (22 tras
el Mundial 2026, uno más que Messi); Iniesta marcó el gol de la final de 2010. Caricaturas (parodia).
Guion y voz: guiones/135_espana_francia.yaml."""
# contornos copiados de video_iberia.py (importarlo exige bpy y el paso de rótulos corre fuera de Blender)
_CE = [(-6.95, 37.2), (-6.4, 36.8), (-6.29, 36.53), (-5.6, 36.01), (-5.2, 36.3), (-4.4, 36.7), (-3.5, 36.72), (-2.19, 36.72), (-1.3, 37.55), (-0.69, 37.63), (-0.48, 38.35), (0.23, 38.73), (-0.33, 39.45), (0.2, 40.1), (0.87, 40.7), (1.25, 41.1), (2.2, 41.4), (3.2, 41.9), (3.32, 42.32), (3.17, 42.43), (2.0, 42.42), (1.45, 42.6), (0.7, 42.85), (-0.5, 42.8), (-1.4, 43.05), (-1.78, 43.37), (-3.0, 43.4), (-3.8, 43.47), (-4.5, 43.4), (-5.85, 43.66), (-7.05, 43.55), (-7.69, 43.75), (-8.4, 43.37), (-9.2, 43.18), (-9.27, 42.88), (-9.0, 42.55), (-8.75, 42.25), (-8.87, 42.12)]
_PT = [(-7.42, 37.19), (-7.52, 37.56), (-7.3, 37.88), (-6.95, 38.2), (-7.3, 38.42), (-7.24, 38.74), (-7.1, 38.88), (-7.07, 39.05), (-7.38, 39.39), (-7.53, 39.66), (-7.01, 39.67), (-6.88, 39.92), (-6.86, 40.27), (-6.84, 40.61), (-6.8, 40.87), (-6.93, 41.03), (-6.55, 41.25), (-6.19, 41.58), (-6.55, 41.97), (-6.95, 41.95), (-7.43, 41.85), (-7.9, 41.86), (-8.15, 41.82), (-8.2, 42.12), (-8.55, 42.05), (-8.88, 41.87)]
from .video_unpais import main as _main

ROJO_E, AMA_E, AZUL_F, BLANCO, ROJO_F, MARINO = (190, 18, 32), (250, 196, 0), (22, 36, 92), (244, 244, 248), \
    (206, 17, 38), (20, 30, 80)
KIT_ES = dict(kit=ROJO_E, pantalon=MARINO, medias=MARINO, ribete=AMA_E)
KIT_FR = dict(kit=AZUL_F, pantalon=BLANCO, medias=ROJO_F, ribete=BLANCO)

# Pirineos, del Cantábrico al Mediterráneo
FRONTERA = [(-1.78, 43.37), (-1.40, 43.05), (-0.50, 42.80), (0.70, 42.85), (1.45, 42.60), (2.00, 42.42),
            (3.17, 42.43)]
RESTO_A = _CE[18::-1] + _PT + _CE[37:25:-1]                                                   # España
RESTO_B = [(3.1, 43.1), (4.8, 43.4), (6.2, 43.1), (7.5, 43.8), (7.0, 44.2), (6.6, 45.1), (7.0, 45.9), (6.0, 46.2),
           (6.9, 47.4), (7.6, 47.6), (8.2, 48.95), (7.6, 49.05), (6.4, 49.45), (5.8, 49.55), (5.4, 49.6),
           (4.85, 49.8), (4.2, 49.95), (3.6, 50.5), (2.9, 50.7), (2.55, 51.09), (1.6, 50.9), (1.5, 50.1),
           (0.2, 49.5), (-1.2, 49.4), (-1.9, 49.7), (-1.6, 48.6), (-3.0, 48.8), (-4.7, 48.4), (-4.4, 47.8),
           (-2.5, 47.3), (-2.1, 46.8), (-1.2, 46.0), (-1.4, 44.6)]                                     # Francia

CFG = dict(
    nombre_a="ESPAÑA", nombre_b="FRANCIA",
    lon0=-0.5, lat0=43.5, k=0.45, vista=(0.8, 43.5), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-15.0, 34.0), (12.0, 53.0)),
    frontera=FRONTERA, resto_a=RESTO_A, resto_b=RESTO_B,
    centro_a=(-3.7, 40.2), centro_b=(2.5, 46.8), bandera_en=(1.5, 37.3),
    col_a=ROJO_E, col_b=AZUL_F, kit_a=KIT_ES, kit_b=KIT_FR,
    bandera=([ROJO_E, AMA_E, ROJO_E], ("v", AZUL_F, BLANCO, ROJO_F)),
    hinchas=[ROJO_E, AMA_E, AZUL_F, BLANCO, ROJO_F, AMA_E],
    asientos=((190, 18, 32), (232, 232, 236), (22, 36, 92)),
    estrella_a="lamine", estrella_b="mbappe",
    cuatro=["iniesta", "lamine", "mbappe", "zidane"],
    cracks=dict(lamine=("LAMINE", 1.80), iniesta=("INIESTA", 1.71), mbappe=("MBAPPE", 1.78),
                zidane=("ZIDANE", 1.85)),
    extras_gancho=(("19", "rizos", (16, 12, 10), (132, 84, 54)), ("10", "rapado", (28, 20, 16), (118, 76, 50))),
    escenas=dict(
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.2)),
        mapa=("mapa", dict(hunde=0.57, oro=1.23, bandera=2.09)),
        mundiales=("bloques", dict(a=dict(copas=[1.27, 1.3], alegre=1.28), b=dict(copas=[2.25, 2.28], alegre=2.26),
                                   bote=1.27)),
        euros=("bloques", dict(a=dict(cifra=("4", 1.15), alegre=1.16), b=dict(cifra=("2", 1.97), alegre=1.98),
                               bote=1.15)),
        record=("estrella", dict(quien="mbappe", sale=None, texto=("22", 2.99), corona=3.0, fiesta=3.0, lado=-1)),
        espanoles=("pareja", dict(quienes=("lamine", "iniesta"), sale=(None, 1.37), texto=("2010", 2.51))),
        franceses=("pareja", dict(quienes=("mbappe", "zidane"), sale=(None, 1.35), fiesta=1.4, lado=-1)),
        cierre=("cierre4", dict(brazalete=0.61, yo=1.21)),
    ),
    rotulos={
        "golpe": [("LAMINE + INIESTA", "amarillo", 0.0, 1.98), ("MBAPPÉ + ZIDANE", "blanco", 2.01, 3.4),
                  ("¿EL MISMO EQUIPO?", "amarillo", 3.43, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.5, 1.2), ("UN PAÍS", "amarillo", 1.23, 2.05),
                 ("UNA SELECCIÓN", "amarillo", 2.09, None)],
        "mundiales": [("ESPAÑA: 2", "rojo", 0.75, 1.75), ("FRANCIA: 2", "blanco", 1.77, 2.7),
                      ("4 MUNDIALES", "amarillo", 2.73, None)],
        "euros": [("ESPAÑA: 4", "rojo", 0.89, 1.65), ("FRANCIA: 2", "blanco", 1.67, 2.3),
                  ("6 EUROCOPAS", "amarillo", 2.35, None)],
        "record": [("MBAPPÉ", "blanco", 0.3, 1.1), ("MÁXIMO GOLEADOR", "amarillo", 1.15, 2.95),
                   ("22 GOLES EN MUNDIALES", "amarillo", 2.99, None)],
        "espanoles": [("LAMINE YAMAL", "amarillo", 0.73, 1.34), ("INIESTA", "rojo", 1.37, 2.48),
                      ("EL GOL DE 2010", "amarillo", 2.51, None)],
        "franceses": [("MBAPPÉ", "blanco", 0.87, 1.32), ("ZIDANE", "blanco", 1.35, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.55, 1.18), ("COMENTA", "blanco", 1.21, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
