"""120 «¿Y si Francia y Bélgica fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): Bélgica fue parte de Francia (1795-1815); Bélgica es el rival más repetido de
Francia (más de 70 partidos, RSSSF/UEFA); Francia 2 Mundiales, Bélgica 0.
Guion y voz: guiones/120_francia_belgica.yaml."""
from .video_unpais import main as _main

AZUL_F, BLANCO, ROJO_F, ROJO_B, NEGRO, AMA = (22, 36, 92), (240, 240, 244), (206, 17, 38), (200, 16, 46), (24, 24, 28), \
    (253, 218, 36)
KIT_FRA = dict(kit=AZUL_F, pantalon=BLANCO, medias=ROJO_F, ribete=BLANCO)
KIT_BEL = dict(kit=ROJO_B, pantalon=ROJO_B, medias=ROJO_B, ribete=AMA)

CFG = dict(
    nombre_a="FRANCIA", nombre_b="BÉLGICA",
    lon0=2.5, lat0=47.0, k=0.75, vista=(2.6, 47.6), cam_h=10.0, q_dx=-1.6,
    caja_mar=((-6.5, 41.5), (9.5, 52.5)),
    frontera=[(2.55, 51.09), (2.9, 50.7), (3.6, 50.5), (4.2, 49.95), (4.85, 49.8), (5.4, 49.6), (5.8, 49.55)],
    resto_b=[(6.1, 50.15), (6.4, 50.35), (6.0, 50.75), (5.7, 50.8), (5.8, 51.2), (5.0, 51.45), (4.4, 51.4),
             (3.4, 51.3)],
    resto_a=[(6.4, 49.45), (7.6, 49.05), (8.2, 48.95), (7.6, 47.6), (6.9, 47.4), (6.0, 46.2), (7.0, 45.9), (6.6, 45.1),
             (7.0, 44.2), (7.5, 43.8), (6.2, 43.1), (4.8, 43.4), (3.1, 43.1), (3.15, 42.45), (1.7, 42.5),
             (-0.7, 42.9), (-1.8, 43.4), (-1.4, 44.6), (-1.2, 46.0), (-2.1, 46.8), (-2.5, 47.3), (-4.4, 47.8),
             (-4.7, 48.4), (-3.0, 48.8), (-1.6, 48.6), (-1.9, 49.7), (-1.2, 49.4), (0.2, 49.5), (1.5, 50.1),
             (1.6, 50.9)],
    centro_a=(2.0, 46.6), centro_b=(4.6, 50.7), bandera_en=(-4.5, 45.0),
    col_a=(40, 80, 180), col_b=ROJO_B, kit_a=KIT_FRA, kit_b=KIT_BEL,
    bandera=(("v", AZUL_F, BLANCO, ROJO_F), ("v", NEGRO, AMA, ROJO_B)),
    hinchas=[AZUL_F, BLANCO, ROJO_F, AMA, ROJO_B, NEGRO],
    asientos=((22, 36, 92), (232, 232, 236), (200, 16, 46)),
    estrella_a="mbappe", estrella_b="debruyne",
    cracks=dict(
        mbappe=("MBAPPE", 1.78),
        debruyne=dict(kit=ROJO_B, num="7", pelo="raya", pelo_col=(200, 120, 60), piel=(246, 210, 186),
                      ojos=(70, 110, 160), pantalon=ROJO_B, medias=ROJO_B, ribete=AMA, alto=1.81),
    ),
    extras_gancho=(("10", "rizos", (20, 14, 10), (130, 86, 58)), ("10", "rapado", (24, 18, 14), (150, 100, 70))),
    escenas=dict(
        golpe=("golpe", dict(texto=('', 0.6))),
        gancho=("gancho", dict(a=0.39, b=0.87, q=1.77, corte=2.75, miedo=3.77)),
        mapa=("mapa", dict(hunde=0.53, oro=1.15, bandera=1.93)),
        historia=("dato", dict(texto=[("1795", 1.57, 0.55), ("1815", 3.27, 0.55)], abrazo=4.51,
                               piel_a=(236, 196, 164), piel_b=(244, 206, 180))),
        rival=("dato", dict(texto=[("+70", 3.65, 0.7)], piel_a=(150, 100, 70), piel_b=(236, 196, 164))),
        mundiales=("bloques", dict(a=dict(copas=[1.33, 1.37], alegre=1.35), b=dict(cero=2.19, triste=2.21),
                                   bote=1.35)),
        mbappe=("estrella", dict(quien="a", sale=0.85, balon=True, fiesta=0.95)),
        debruyne=("estrella", dict(quien="b", sale=0.93, balon=True, fiesta=1.0, lado=-1)),
        cierre=("cierre", dict(brazalete=0.87, yo_a=1.41, yo_b=1.6)),
    ),
    rotulos={
        "golpe": [('MBAPPÉ + DE BRUYNE', 'amarillo', 0.0, 1.1), ('¿FRANCIA + BÉLGICA?', 'blanco', 1.13, None)],
        "gancho": [("¿FRANCIA + BÉLGICA?", "amarillo", 0.39, 2.7), ("DARÍA MIEDO", "rojo", 3.75, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.53, 1.13), ("UN PAÍS", "amarillo", 1.15, 1.9),
                 ("UNA SELECCIÓN", "amarillo", 1.93, None)],
        "historia": [("1795-1815", "amarillo", 1.5, 4.45), ("BÉLGICA ERA FRANCIA", "blanco", 4.51, None)],
        "rival": [("SU RIVAL MÁS REPETIDO", "blanco", 1.1, 3.6), ("+70 PARTIDOS", "amarillo", 3.65, None)],
        "mundiales": [("FRANCIA: 2", "blanco", 0.8, 1.75), ("BÉLGICA: 0", "rojo", 1.81, None)],
        "mbappe": [("MBAPPÉ", "amarillo", 0.85, None)],
        "debruyne": [("DE BRUYNE", "amarillo", 0.9, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.85, 1.4), ("¿MBAPPÉ O DE BRUYNE?", "verde", 1.41, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
