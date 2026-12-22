"""118 «¿Y si Alemania del Este y del Oeste fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): RDA 1-0 RFA, 22-jun-1974, Hamburgo (Sparwasser), único partido entre ellas; la
RFA ganó el Mundial 1974 (y 1954 y 1990); reunificación el 3-oct-1990; la Alemania unida ganó en 2014.
Aquí «a» es el Este (RDA, a la derecha del mapa pero a la izquierda de la lista) y «b» el Oeste (RFA).
Guion y voz: guiones/118_alemania_este_oeste.yaml."""
from .video_unpais import main as _main

AZU_E, BLANCO, NEGRO, ROJO, ORO = (30, 80, 170), (240, 240, 244), (24, 24, 28), (221, 0, 0), (255, 206, 0)
KIT_ESTE = dict(kit=AZU_E, pantalon=BLANCO, medias=AZU_E, ribete=BLANCO)
KIT_OESTE = dict(kit=BLANCO, pantalon=NEGRO, medias=BLANCO, ribete=NEGRO)

CFG = dict(
    nombre_a="ESTE", nombre_b="OESTE",
    lon0=10.4, lat0=51.3, k=0.9, vista=(10.6, 51.2), cam_h=10.0, q_dx=-1.6,
    caja_mar=((4.6, 46.8), (16.4, 55.8)),
    frontera=[(10.9, 54.0), (10.75, 53.6), (11.0, 53.3), (11.6, 53.05), (10.9, 52.85), (10.6, 52.6), (11.0, 52.3),
              (10.6, 51.95), (10.6, 51.6), (10.0, 51.4), (10.2, 51.0), (10.0, 50.65), (10.6, 50.35), (11.6, 50.4),
              (12.1, 50.3)],
    resto_a=[(12.5, 50.4), (13.5, 50.65), (14.3, 50.9), (14.8, 50.85), (15.0, 51.1), (14.7, 52.1), (14.15, 52.85),
             (14.4, 53.3), (14.2, 53.9), (13.8, 54.1), (13.6, 54.6), (12.4, 54.45), (11.4, 54.05)],
    resto_b=[(12.5, 49.7), (13.8, 48.8), (13.0, 47.5), (10.5, 47.5), (9.6, 47.5), (8.6, 47.7), (7.6, 47.6),
             (8.1, 48.9), (6.4, 49.2), (6.4, 49.5), (6.1, 50.1), (6.0, 50.8), (5.9, 51.8), (6.8, 51.9), (7.0, 52.4),
             (7.2, 53.3), (8.5, 53.6), (8.9, 53.9), (8.6, 54.9), (9.5, 54.85), (10.0, 54.5), (11.0, 54.4)],
    centro_a=(12.6, 52.2), centro_b=(9.0, 50.2), bandera_en=(15.6, 49.0),
    col_a=AZU_E, col_b=BLANCO, kit_a=KIT_ESTE, kit_b=KIT_OESTE,
    bandera=([NEGRO, ROJO, ORO], [NEGRO, ROJO, ORO]),
    hinchas=[NEGRO, ROJO, ORO, AZU_E, BLANCO, ROJO],
    asientos=((40, 40, 46), (232, 232, 236), (200, 20, 30)),
    estrella_a="sparwasser", estrella_b="beckenbauer",
    cracks=dict(
        sparwasser=dict(kit=AZU_E, num="14", pelo="raya", pelo_col=(150, 110, 60), piel=(240, 200, 170),
                        ojos=(70, 90, 110), pantalon=BLANCO, medias=AZU_E, ribete=BLANCO, alto=1.80),
        beckenbauer=dict(kit=BLANCO, num="5", pelo="raya", pelo_col=(110, 70, 40), piel=(240, 204, 176),
                         ojos=(60, 80, 110), pantalon=NEGRO, medias=BLANCO, ribete=NEGRO, alto=1.81),
        muller=dict(kit=BLANCO, num="13", pelo="raya", pelo_col=(130, 90, 50), piel=(244, 206, 180),
                    ojos=(70, 90, 120), pantalon=NEGRO, medias=BLANCO, ribete=NEGRO, alto=1.85),
    ),
    extras_gancho=(("10", "raya", (90, 60, 30), (240, 200, 170)), ("9", "rizos", (60, 40, 24), (236, 196, 164))),
    escenas=dict(
        golpe=("golpe", dict(texto=('1-0', 0.75))),
        gancho=("gancho", dict(a=0.93, b=1.41, q=2.09, corte=3.15, miedo=4.27)),
        mapa=("mapa", dict(hunde=0.53, oro=0.99, bandera=1.87)),
        partido=("dato", dict(texto=[("1974", 2.29, 0.6), ("1-0", 4.69, 0.6)], piel_a=(240, 200, 170),
                              piel_b=(240, 204, 176))),
        oeste=("estrella", dict(quien="b", texto=("1974", 1.25), corona=True, fiesta=1.3, lado=-1)),
        union=("dato", dict(texto=[("1990", 0.27, 0.6)], abrazo=3.73, piel_a=(240, 200, 170), piel_b=(240, 204, 176))),
        cuarta=("estrella", dict(quien="muller", sale=0.59, texto=("2014", 2.11), corona=True, fiesta=2.15)),
        cierre=("cierre", dict(brazalete=0.37, yo_a=1.21, yo_b=1.95)),
    ),
    rotulos={
        "golpe": [('ALEMANIA VS ALEMANIA', 'blanco', 0.0, 1.7), ('¿ESTE + OESTE = 1 PAÍS?', 'amarillo', 1.75, None)],
        "gancho": [("¿ESTE + OESTE?", "amarillo", 0.93, 3.1), ("DARÍA MIEDO", "rojo", 4.25, None)],
        "mapa": [("SIN MURO", "blanco", 0.53, 0.97), ("UN PAÍS", "amarillo", 0.99, 1.85),
                 ("UNA SELECCIÓN", "amarillo", 1.87, None)],
        "partido": [("SOLO UNA VEZ", "blanco", 0.15, 2.25), ("MUNDIAL 1974", "amarillo", 2.29, 4.15),
                    ("GANÓ EL ESTE 1-0", "rojo", 4.17, None)],
        "oeste": [("EL OESTE, CAMPEÓN", "amarillo", 0.4, None)],
        "union": [("1990: OTRO MUNDIAL", "amarillo", 0.27, 2.0), ("¡SE UNIERON!", "verde", 2.77, None)],
        "cuarta": [("JUNTAS", "blanco", 0.55, 1.5), ("4º MUNDIAL: 2014", "amarillo", 1.53, None)],
        "cierre": [("¿CUÁL ERA MEJOR?", "amarillo", 0.15, 1.2), ("¿ESTE U OESTE?", "verde", 1.21, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
