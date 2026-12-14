"""131 «¿Y si Austria y Hungría fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 14-dic-2026): Imperio austrohúngaro (1867-1918); Hungría finalista del Mundial en 1938 y 1954
(con Puskás); Austria tercera en 1954; Austria jugó el Mundial 2026 con Alaba de capitán. Contorno simplificado a
mano. Austria con su blanco y negro tradicional para no repetir el rojo de Hungría. Guion y voz:
guiones/131_austria_hungria.yaml."""
from .video_unpais import main as _main

ROJO, BLANCO, VERDE, NEGRO = (200, 16, 46), (244, 244, 248), (67, 111, 77), (24, 24, 30)
KIT_AT = dict(kit=BLANCO, pantalon=NEGRO, medias=BLANCO, ribete=ROJO)
KIT_HU = dict(kit=ROJO, pantalon=BLANCO, medias=VERDE, ribete=BLANCO)

CFG = dict(
    nombre_a="AUSTRIA", nombre_b="HUNGRÍA",
    lon0=16.2, lat0=47.2, k=0.68, vista=(16.2, 47.2), cam_h=10.0, q_dx=-1.6,
    caja_mar=((7.5, 44.2), (25.0, 50.4)),
    frontera=[(17.15, 48.0), (17.05, 47.7), (16.7, 47.6), (16.45, 47.4), (16.5, 47.0), (16.1, 46.87)],
    resto_a=[(15.6, 46.7), (14.6, 46.45), (13.7, 46.52), (12.4, 46.7), (11.0, 46.78), (10.45, 46.9), (9.6, 47.05),
             (9.55, 47.5), (10.2, 47.3), (10.9, 47.5), (12.2, 47.6), (13.0, 47.5), (12.9, 48.2), (13.7, 48.5),
             (14.7, 48.6), (15.2, 49.0), (16.1, 48.75), (16.9, 48.6)],
    resto_b=[(16.6, 46.48), (17.3, 45.95), (18.4, 45.75), (18.9, 45.92), (19.6, 46.17), (20.3, 46.15), (21.1, 46.25),
             (21.6, 46.95), (22.1, 47.55), (22.9, 47.95), (22.1, 48.4), (21.4, 48.55), (20.5, 48.55), (19.9, 48.2),
             (19.0, 48.1), (18.75, 47.85), (17.8, 47.75)],
    centro_a=(13.8, 47.4), centro_b=(19.4, 47.1), bandera_en=(16.2, 45.0),
    col_a=BLANCO, col_b=ROJO, kit_a=KIT_AT, kit_b=KIT_HU,
    bandera=([ROJO, BLANCO, ROJO], [ROJO, BLANCO, VERDE]),
    hinchas=[ROJO, BLANCO, VERDE, ROJO, BLANCO, NEGRO],
    asientos=((200, 16, 46), (232, 232, 236), (67, 111, 77)),
    estrella_a="alaba", estrella_b="szobo",
    cracks=dict(
        alaba=dict(kit=BLANCO, num="8", pelo="rapado", pelo_col=(20, 14, 10), piel=(120, 80, 56), ojos=(40, 26, 16),
                   pantalon=NEGRO, medias=BLANCO, ribete=ROJO, alto=1.80),
        szobo=dict(kit=ROJO, num="10", pelo="raya", pelo_col=(190, 160, 110), piel=(240, 204, 176), ojos=(70, 90, 110),
                   pantalon=BLANCO, medias=VERDE, ribete=BLANCO, alto=1.86),
    ),
    extras_gancho=(("8", "rapado", (20, 14, 10), (120, 80, 56)), ("10", "raya", (190, 160, 110), (240, 204, 176))),
    escenas=dict(
        golpe=("golpe", dict(texto=("", 0.6))),
        mapa=("mapa", dict(hunde=0.51, oro=1.09, bandera=1.73)),
        historia=("dato", dict(texto=[("1918", 2.31, 0.6)], abrazo=1.09, antiguo=True)),
        finales=("dato", dict(texto=[("1938", 2.17, 0.55), ("1954", 3.51, 0.55)], antiguo=True)),
        austria=("dato", dict(texto=[("3º", 0.89, 0.7)], antiguo=True)),
        szobo=("estrella", dict(quien="b", sale=1.05, balon=True, fiesta=1.1, lado=-1)),
        alaba=("estrella", dict(quien="a", sale=0.95, corona=True, fiesta=1.0)),
        cierre=("cierre", dict(brazalete=0.6, yo_a=1.37, yo_b=1.55)),
    ),
    rotulos={
        "golpe": [("SZOBOSZLAI + ALABA", "amarillo", 0.0, 1.1), ("¿AUSTRIA + HUNGRÍA?", "blanco", 1.13, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.5, 1.05), ("UN PAÍS", "amarillo", 1.09, 1.7),
                 ("UNA SELECCIÓN", "amarillo", 1.73, None)],
        "historia": [("IMPERIO AUSTROHÚNGARO", "amarillo", 0.97, 2.25), ("HASTA 1918", "blanco", 2.31, None)],
        "finales": [("HUNGRÍA: 2 FINALES", "rojo", 0.8, 2.1), ("1938", "amarillo", 2.17, 3.45),
                    ("1954, CON PUSKÁS", "amarillo", 3.51, None)],
        "austria": [("AUSTRIA", "blanco", 0.25, 0.85), ("3.ª EN 1954", "amarillo", 0.89, None)],
        "szobo": [("SZOBOSZLAI", "rojo", 1.05, None)],
        "alaba": [("ALABA, CAPITÁN", "blanco", 0.95, None)],
        "cierre": [("¿TE GUSTARÍA?", "amarillo", 0.15, 1.3), ("COMENTA", "blanco", 1.37, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
