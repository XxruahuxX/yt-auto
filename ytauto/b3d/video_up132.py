"""132 «¿Y si Japón y Corea del Sur fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 14-dic-2026): Mundial 2002 organizado por los dos (el primero con dos anfitriones); Corea del
Sur cuarta (semifinales) en 2002; Japón en 8 Mundiales seguidos (1998-2026); Son, récord de partidos con Corea.
No son vecinos por tierra: el mar se «quita» acercando Japón (sin Hokkaido, contorno simplificado a mano).
Guion y voz: guiones/132_japon_corea.yaml."""
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  («dato2»: abrazo sin cabezas fundidas, 23-dic)

AZUL_J, BLANCO, ROJO_K, NEGRO, AZUL_K, ROJO_J = (20, 40, 120), (244, 244, 248), (205, 30, 50), (24, 24, 30), \
    (0, 52, 120), (188, 0, 45)
KIT_JP = dict(kit=AZUL_J, pantalon=BLANCO, medias=AZUL_J, ribete=BLANCO)
KIT_KR = dict(kit=ROJO_K, pantalon=NEGRO, medias=ROJO_K, ribete=BLANCO)

COREA = [(126.6, 37.75), (127.1, 38.3), (128.35, 38.6), (129.4, 37.1), (129.45, 35.9), (129.1, 35.1), (128.0, 34.8),
         (126.6, 34.3), (126.3, 34.7), (126.6, 35.6), (126.5, 36.6), (126.1, 36.8), (126.65, 37.4)]
_JP = [(129.7, 33.2), (130.0, 32.0), (130.6, 31.0), (131.4, 31.4), (131.9, 32.9), (132.4, 33.4), (133.0, 32.8),
       (134.2, 33.3), (135.1, 33.6), (135.8, 33.5), (136.8, 34.3), (137.6, 34.6), (138.8, 34.6), (139.8, 35.0),
       (140.8, 35.7), (140.9, 37.0), (141.0, 38.3), (141.9, 39.5), (141.5, 40.8), (140.9, 41.5), (140.0, 40.8),
       (140.0, 39.5), (139.5, 38.2), (138.6, 37.6), (137.3, 36.9), (136.7, 37.3), (136.0, 36.0), (135.2, 35.7),
       (133.3, 35.6), (132.0, 35.0), (131.0, 34.4), (130.4, 33.9)]
JAPON = [(x - 1.2, y + 0.6) for x, y in _JP]

CFG = dict(
    nombre_a="JAPÓN", nombre_b="COREA",
    lon0=133.0, lat0=36.0, k=0.4, vista=(133.0, 36.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((122.5, 29.0), (144.0, 43.5)),
    poly_a=JAPON, poly_b=COREA, acerca_b=(1.0, -0.5),
    centro_a=(137.0, 36.6), centro_b=(127.8, 36.3), bandera_en=(126.5, 31.5),
    col_a=AZUL_J, col_b=ROJO_K, kit_a=KIT_JP, kit_b=KIT_KR,
    bandera=(("v", BLANCO, ROJO_J, BLANCO), ("v", BLANCO, AZUL_K, ROJO_K)),
    hinchas=[AZUL_J, BLANCO, ROJO_K, AZUL_J, BLANCO, ROJO_K],
    asientos=((20, 40, 120), (232, 232, 236), (205, 30, 50)),
    estrella_a="kubo", estrella_b="son",
    cuatro=["nakata", "kubo", "son", "park"],
    cracks=dict(
        kubo=dict(kit=AZUL_J, num="20", pelo="raya", pelo_col=(30, 22, 16), piel=(236, 200, 160), ojos=(40, 28, 18),
                  pantalon=BLANCO, medias=AZUL_J, ribete=BLANCO, alto=1.73),
        nakata=dict(kit=AZUL_J, num="7", pelo="raya", pelo_col=(150, 92, 40), piel=(236, 200, 160), ojos=(40, 28, 18),
                    pantalon=BLANCO, medias=AZUL_J, ribete=BLANCO, alto=1.75),
        park=dict(kit=ROJO_K, num="21", pelo="rapado", pelo_col=(20, 16, 12), piel=(230, 192, 152), ojos=(40, 28, 18),
                  pantalon=NEGRO, medias=ROJO_K, ribete=BLANCO, alto=1.75),
        son=dict(kit=ROJO_K, num="7", pelo="raya", pelo_col=(24, 18, 14), piel=(234, 198, 160), ojos=(40, 28, 18),
                 pantalon=NEGRO, medias=ROJO_K, ribete=BLANCO, alto=1.83),
    ),
    extras_gancho=(("20", "raya", (30, 22, 16), (236, 200, 160)), ("7", "raya", (24, 18, 14), (234, 198, 160))),
    escenas=dict(
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.5)),
        mapa=("mapa", dict(hunde=0.61, oro=1.13, bandera=1.91)),
        historia=("dato2", dict(texto=[("2002", 1.99, 0.6)], abrazo=0.79)),
        corea=("estrella", dict(quien="b", sale=1.01, texto=("4º", 1.69), fiesta=1.7, lado=-1)),
        japon=("estrella", dict(quien="a", sale=0.21, texto=("8", 0.61), fiesta=1.21)),
        coreanos=("pareja", dict(quienes=("son", "park"), sale=(None, 1.63), fiesta=1.7, lado=-1)),
        japoneses=("pareja", dict(quienes=("nakata", "kubo"), sale=(None, 1.37), fiesta=1.4)),
        cierre=("cierre4", dict(brazalete=0.55, yo=1.17)),
    ),
    rotulos={
        "golpe": [("SON + PARK", "rojo", 0.0, 1.55), ("NAKATA + KUBO", "blanco", 1.59, 3.0),
                  ("¿EL MISMO EQUIPO?", "amarillo", 3.07, None)],
        "mapa": [("SIN MAR", "blanco", 0.6, 1.1), ("UN PAÍS", "amarillo", 1.13, 1.88),
                 ("UNA SELECCIÓN", "amarillo", 1.91, None)],
        "historia": [("ORGANIZARON JUNTOS", "blanco", 0.3, 1.95), ("EL MUNDIAL 2002", "amarillo", 1.99, None)],
        "corea": [("COREA", "rojo", 1.01, 1.65), ("SEMIFINALES", "amarillo", 1.69, None)],
        "japon": [("JAPÓN", "blanco", 0.21, 0.58), ("8 MUNDIALES SEGUIDOS", "amarillo", 0.61, None)],
        "coreanos": [("SON", "rojo", 0.65, 1.6), ("PARK JI-SUNG", "rojo", 1.63, None)],
        "japoneses": [("NAKATA", "blanco", 0.83, 1.34), ("KUBO", "blanco", 1.37, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.5, 1.12), ("COMENTA", "blanco", 1.17, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
