"""123 «¿Y si Suecia y Noruega fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): unión bajo el mismo rey 1814-1905; Suecia finalista en 1958 (en casa); Noruega
volvió al Mundial en 2026 (el anterior, 1998). Guion y voz: guiones/123_suecia_noruega.yaml."""
from .video_unpais import main as _main

AZUL_S, AMA_S, ROJO_N, BLANCO, AZUL_N = (0, 106, 167), (254, 204, 2), (186, 12, 47), (240, 240, 244), (0, 32, 91)
KIT_SWE = dict(kit=AMA_S, pantalon=AZUL_S, medias=AMA_S, ribete=AZUL_S)
KIT_NOR = dict(kit=ROJO_N, pantalon=BLANCO, medias=AZUL_N, ribete=BLANCO)

CFG = dict(
    nombre_a="SUECIA", nombre_b="NORUEGA",
    lon0=17.0, lat0=63.0, k=0.42, vista=(17.0, 63.2), cam_h=10.0, q_dx=-1.6,
    caja_mar=((3.0, 54.5), (33.0, 72.0)),
    frontera=[(11.4, 59.0), (11.8, 59.9), (12.5, 60.4), (12.2, 61.0), (12.6, 61.6), (12.1, 62.4), (12.2, 63.0),
              (12.0, 63.4), (13.9, 64.5), (14.5, 65.5), (15.2, 66.2), (16.4, 67.6), (18.1, 68.5), (20.2, 69.0)],
    resto_a=[(20.6, 69.05), (23.9, 68.0), (23.4, 66.9), (24.1, 65.8), (21.5, 64.5), (20.5, 63.7), (18.9, 63.2),
             (17.5, 62.3), (17.4, 61.0), (17.2, 60.7), (18.8, 60.0), (18.5, 59.3), (16.8, 58.6), (16.6, 57.5),
             (16.0, 56.2), (14.7, 56.2), (13.0, 55.4), (12.5, 56.3), (11.9, 57.7), (11.2, 58.4)],
    resto_b=[(21.6, 69.3), (23.0, 68.8), (25.0, 68.9), (26.0, 69.8), (28.5, 69.0), (29.5, 69.7), (31.0, 70.3),
             (28.0, 71.0), (25.7, 71.15), (23.5, 70.8), (20.5, 70.2), (18.0, 69.7), (15.5, 68.9), (14.5, 68.0),
             (13.0, 67.0), (12.5, 66.0), (11.3, 64.8), (10.0, 64.0), (8.0, 63.0), (5.0, 62.0), (5.0, 60.5),
             (5.3, 59.0), (6.0, 58.1), (7.0, 58.0), (8.5, 58.3), (9.6, 59.0), (10.5, 59.3), (10.6, 59.9),
             (11.0, 59.2)],
    centro_a=(15.5, 61.5), centro_b=(9.0, 61.6), bandera_en=(9.0, 56.0),
    col_a=AZUL_S, col_b=ROJO_N, kit_a=KIT_SWE, kit_b=KIT_NOR,
    bandera=([AZUL_S, AMA_S, AZUL_S], [ROJO_N, BLANCO, AZUL_N, BLANCO, ROJO_N]),
    hinchas=[AMA_S, AZUL_S, ROJO_N, BLANCO, AZUL_N, AMA_S],
    asientos=((0, 106, 167), (232, 232, 236), (186, 12, 47)),
    estrella_a="isak", estrella_b="haaland",
    cracks=dict(
        isak=dict(kit=AMA_S, num="9", pelo="raya", pelo_col=(20, 14, 10), piel=(120, 78, 52), ojos=(40, 26, 16),
                  pantalon=AZUL_S, medias=AMA_S, ribete=AZUL_S, alto=1.92),
        haaland=("HAALAND", 1.95),
        odegaard=dict(kit=ROJO_N, num="10", pelo="raya", pelo_col=(170, 120, 70), piel=(246, 212, 188),
                      ojos=(70, 100, 140), pantalon=BLANCO, medias=AZUL_N, ribete=BLANCO, alto=1.78),
    ),
    extras_gancho=(("10", "raya", (200, 160, 100), (244, 206, 180)), ("8", "raya", (170, 120, 70), (246, 212, 188))),
    escenas=dict(
        golpe=("golpe", dict(texto=('', 0.6))),
        gancho=("gancho", dict(a=0.39, b=0.95, q=1.71, corte=2.65, miedo=3.95)),
        mapa=("mapa", dict(hunde=0.53, oro=1.13, bandera=1.93)),
        historia=("dato", dict(texto=[("1814", 1.05, 0.55), ("1905", 2.29, 0.55)], abrazo=3.03,
                               piel_a=(244, 206, 180), piel_b=(246, 212, 188))),
        mundiales=("dato", dict(texto=[("1958", 2.11, 0.6)], piel_a=(244, 206, 180), piel_b=(246, 212, 188))),
        noruega=("estrella", dict(quien="odegaard", sale=0.61, texto=("2026", 2.21), fiesta=2.25, lado=-1)),
        haaland=("estrella", dict(quien="b", sale=0.81, balon=True, fiesta=0.9, lado=-1)),
        isak=("estrella", dict(quien="a", sale=0.91, balon=True, fiesta=1.0)),
        cierre=("cierre", dict(brazalete=0.59, yo_a=1.15, yo_b=1.33)),
    ),
    rotulos={
        "golpe": [('HAALAND + ISAK', 'amarillo', 0.0, 1.0), ('¿SUECIA + NORUEGA?', 'blanco', 1.03, None)],
        "gancho": [("¿SUECIA + NORUEGA?", "amarillo", 0.39, 2.6), ("DARÍA MIEDO", "rojo", 3.9, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.53, 1.1), ("UN PAÍS", "amarillo", 1.13, 1.9),
                 ("UNA SELECCIÓN", "amarillo", 1.93, None)],
        "historia": [("1814-1905", "amarillo", 1.0, 3.0), ("EL MISMO REY", "blanco", 3.03, None)],
        "mundiales": [("SUECIA", "blanco", 0.15, 1.15), ("FINAL DE 1958", "amarillo", 1.19, None)],
        "noruega": [("NORUEGA", "blanco", 0.6, 2.15), ("MUNDIAL 2026", "amarillo", 2.21, 3.15),
                    ("28 AÑOS DESPUÉS", "verde", 3.19, None)],
        "haaland": [("HAALAND", "amarillo", 0.8, None)],
        "isak": [("ISAK", "amarillo", 0.9, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.55, 1.15), ("¿HAALAND O ISAK?", "verde", 1.15, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
