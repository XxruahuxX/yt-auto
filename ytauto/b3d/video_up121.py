"""121 «¿Y si Países Bajos y Bélgica fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): Reino Unido de los Países Bajos (1815-1830); Países Bajos es el rival más repetido
de Bélgica (más de 120 partidos, RSSSF); finales de NED 1974, 1978 y 2010; Bélgica tercera en 2018; Lukaku, máximo
goleador de Bélgica. Guion y voz: guiones/121_paises_bajos_belgica.yaml."""
from .video_unpais import main as _main

NAR, BLANCO, ROJO_B, NEGRO, AMA, ROJO_N, AZUL_N = (255, 120, 0), (240, 240, 244), (200, 16, 46), (24, 24, 28), \
    (253, 218, 36), (174, 28, 40), (33, 70, 139)
KIT_NED = dict(kit=NAR, pantalon=NAR, medias=NAR, ribete=NEGRO)
KIT_BEL = dict(kit=ROJO_B, pantalon=ROJO_B, medias=ROJO_B, ribete=AMA)


def _barba(p):
    from .famosos import barba
    barba(p, (20, 14, 10), grosor=0.012, densa=False)


CFG = dict(
    nombre_a="P. BAJOS", nombre_b="BÉLGICA",
    lon0=5.0, lat0=51.5, k=1.7, vista=(5.0, 51.5), cam_h=10.0, q_dx=-1.6,
    caja_mar=((1.6, 49.0), (8.2, 54.1)),
    frontera=[(3.37, 51.37), (3.8, 51.25), (4.3, 51.37), (4.8, 51.45), (5.0, 51.45), (5.5, 51.3), (5.8, 51.15),
              (5.65, 50.8), (6.02, 50.75)],
    resto_a=[(6.1, 51.1), (5.95, 51.8), (6.8, 51.95), (7.05, 52.6), (7.2, 53.25), (6.9, 53.45), (5.5, 53.4),
             (4.8, 53.0), (4.6, 52.4), (4.1, 52.0), (3.6, 51.6)],
    resto_b=[(6.4, 50.35), (6.1, 50.15), (5.8, 49.55), (5.4, 49.6), (4.85, 49.8), (4.2, 49.95), (3.6, 50.5),
             (2.9, 50.7), (2.55, 51.09)],
    centro_a=(5.6, 52.3), centro_b=(4.6, 50.6), bandera_en=(2.6, 52.8),
    col_a=NAR, col_b=ROJO_B, kit_a=KIT_NED, kit_b=KIT_BEL,
    bandera=([ROJO_N, BLANCO, AZUL_N], ("v", NEGRO, AMA, ROJO_B)),
    hinchas=[NAR, NAR, ROJO_B, AMA, NEGRO, BLANCO],
    asientos=((255, 120, 0), (232, 232, 236), (200, 16, 46)),
    estrella_a="vandijk", estrella_b="lukaku",
    cracks=dict(
        vandijk=dict(kit=NAR, num="4", pelo="raya", pelo_col=(20, 14, 10), piel=(150, 100, 70), ojos=(40, 26, 16),
                     pantalon=NAR, medias=NAR, ribete=NEGRO, alto=1.95),
        lukaku=dict(kit=ROJO_B, num="10", pelo="rapado", pelo_col=(20, 14, 10), piel=(110, 72, 48),
                    ojos=(40, 26, 16), pantalon=ROJO_B, medias=ROJO_B, ribete=AMA, alto=1.91),
    ),
    extras={"vandijk": [_barba], "lukaku": [_barba]},
    extras_gancho=(("10", "raya", (200, 160, 100), (244, 206, 180)), ("7", "raya", (200, 120, 60), (246, 210, 186))),
    escenas=dict(
        golpe=("golpe", dict(texto=('', 0.6))),
        gancho=("gancho", dict(a=0.41, b=1.33, q=2.09, corte=3.2, miedo=4.29)),
        mapa=("mapa", dict(hunde=0.53, oro=1.15, bandera=1.93)),
        historia=("dato", dict(texto=[("1815", 1.09, 0.55), ("1830", 2.13, 0.55)], abrazo=3.21,
                               piel_a=(244, 206, 180), piel_b=(236, 196, 164))),
        rival=("dato", dict(texto=[("+100", 2.81, 0.7)], piel_a=(244, 206, 180), piel_b=(150, 100, 70))),
        mundiales=("bloques", dict(a=dict(cifra=("3", 1.03), triste=4.55), b=dict(nota=("2018", 3.43), triste=4.55),
                                   bote=1.05)),
        vandijk=("estrella", dict(quien="a", sale=1.01, fiesta=1.1)),
        lukaku=("estrella", dict(quien="b", sale=0.45, texto=("Nº1", 1.25), corona=True, fiesta=1.3, lado=-1)),
        cierre=("cierre", dict(brazalete=0.87, yo_a=1.41, yo_b=1.6)),
    ),
    rotulos={
        "golpe": [('VAN DIJK + LUKAKU', 'amarillo', 0.0, 1.2), ('¿P. BAJOS + BÉLGICA?', 'blanco', 1.25, None)],
        "gancho": [("¿PAÍSES BAJOS + BÉLGICA?", "amarillo", 0.41, 3.15), ("DARÍA MIEDO", "rojo", 4.25, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.53, 1.13), ("UN PAÍS", "amarillo", 1.15, 1.9),
                 ("UNA SELECCIÓN", "amarillo", 1.93, None)],
        "historia": [("1815-1830", "amarillo", 1.05, 3.15), ("UN MISMO REINO", "blanco", 3.21, None)],
        "rival": [("SU RIVAL MÁS REPETIDO", "blanco", 0.5, 2.75), ("+100 PARTIDOS", "amarillo", 2.81, None)],
        "mundiales": [("P. BAJOS: 3 FINALES", "blanco", 0.9, 2.35), ("BÉLGICA: 3ª EN 2018", "blanco", 2.41, 4.35),
                      ("NINGÚN MUNDIAL", "rojo", 4.39, None)],
        "vandijk": [("VAN DIJK", "amarillo", 0.95, None)],
        "lukaku": [("LUKAKU", "blanco", 0.45, 1.2), ("MÁXIMO GOLEADOR", "amarillo", 1.25, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.85, 1.4), ("¿VAN DIJK O LUKAKU?", "verde", 1.41, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
