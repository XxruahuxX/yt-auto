"""119 «¿Y si México y Centroamérica fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): Centroamérica en el Imperio mexicano (1822-1823); México 18 Mundiales (con 2026);
Costa Rica, cuartos en 2014; Keylor Navas, 3 Champions con el Real Madrid (2016-2018).
Centroamérica va como una sola losa (Guatemala, Belice, Honduras, El Salvador, Nicaragua, Costa Rica y Panamá).
Guion y voz: guiones/119_mexico_centroamerica.yaml."""
from .video_unpais import main as _main

VERDE, BLANCO, ROJO, AZUL = (0, 104, 71), (240, 240, 244), (206, 17, 38), (20, 70, 170)
KIT_MEX = dict(kit=VERDE, pantalon=BLANCO, medias=ROJO, ribete=BLANCO)
KIT_CA = dict(kit=AZUL, pantalon=BLANCO, medias=AZUL, ribete=BLANCO)


def _barba(p):
    from .famosos import barba
    barba(p, (20, 14, 10), grosor=0.012, densa=False)


CFG = dict(
    nombre_a="MÉXICO", nombre_b="CENTROAMÉRICA",
    lon0=-97.0, lat0=20.0, k=0.19, vista=(-94.0, 19.0), cam_h=10.0, q_dx=-1.6,
    caja_mar=((-119.0, 5.5), (-75.0, 34.0)),
    frontera=[(-92.2, 14.55), (-92.2, 15.25), (-91.7, 16.07), (-90.45, 16.07), (-90.45, 17.25), (-91.4, 17.25),
              (-91.0, 17.82), (-89.15, 17.82), (-88.3, 18.5)],
    resto_b=[(-88.2, 17.5), (-88.3, 16.2), (-88.9, 15.9), (-88.2, 15.7), (-86.0, 16.0), (-84.3, 15.8), (-83.2, 15.0),
             (-83.6, 13.0), (-83.7, 11.0), (-83.0, 10.0), (-81.4, 8.8), (-79.9, 9.4), (-78.6, 9.4), (-77.4, 8.6),
             (-77.9, 7.2), (-78.6, 8.4), (-80.4, 8.2), (-80.0, 7.5), (-81.1, 7.6), (-82.9, 8.1), (-83.7, 8.6),
             (-85.7, 9.9), (-85.8, 11.0), (-87.3, 12.9), (-89.4, 13.5), (-90.6, 13.9), (-91.4, 13.9)],
    resto_a=[(-87.5, 19.5), (-87.0, 21.5), (-88.0, 21.5), (-90.3, 21.1), (-90.5, 19.5), (-91.5, 18.5), (-94.5, 18.2),
             (-95.9, 18.8), (-97.4, 21.5), (-97.7, 24.0), (-97.2, 25.9), (-99.1, 26.4), (-100.0, 28.0),
             (-101.4, 29.8), (-103.0, 29.0), (-104.7, 30.5), (-106.5, 31.8), (-108.2, 31.3), (-111.1, 31.3),
             (-114.8, 32.5), (-117.1, 32.5), (-116.7, 31.0), (-114.8, 27.8), (-112.2, 24.8), (-109.4, 22.9),
             (-110.3, 24.2), (-112.3, 26.9), (-114.3, 30.0), (-114.8, 31.6), (-113.1, 31.2), (-111.0, 28.5),
             (-109.2, 25.6), (-105.6, 22.5), (-105.4, 20.5), (-104.3, 19.1), (-101.9, 17.9), (-99.5, 16.6),
             (-96.5, 15.7), (-94.6, 16.1), (-93.4, 15.6)],
    centro_a=(-101.5, 23.5), centro_b=(-86.0, 13.2), bandera_en=(-82.0, 22.0),
    col_a=VERDE, col_b=BLANCO, kit_a=KIT_MEX, kit_b=KIT_CA,
    bandera=(("v", VERDE, BLANCO, ROJO), [AZUL, BLANCO, AZUL]),
    hinchas=[VERDE, BLANCO, ROJO, AZUL, VERDE, BLANCO],
    asientos=((0, 104, 71), (232, 232, 236), (20, 70, 170)),
    estrella_a="raul", estrella_b="keylor",
    cracks=dict(
        raul=dict(kit=VERDE, num="9", pelo="raya", pelo_col=(20, 14, 10), piel=(196, 146, 106), ojos=(40, 26, 16),
                  pantalon=BLANCO, medias=ROJO, ribete=BLANCO, alto=1.88),
        keylor=dict(kit=(46, 46, 56), num="1", pelo="rapado", pelo_col=(20, 14, 10), piel=(190, 140, 100),
                    ojos=(40, 26, 16), pantalon=(46, 46, 56), medias=(46, 46, 56), guantes=True,
                    ribete=(190, 240, 60), alto=1.85),
    ),
    extras={"raul": [_barba], "keylor": [_barba]},
    extras_gancho=(("10", "raya", (20, 14, 10), (196, 146, 106)), ("7", "rizos", (20, 14, 10), (150, 100, 70))),
    escenas=dict(
        golpe=("golpe", dict(texto=('18', 0.8))),
        gancho=("gancho", dict(a=0.37, b=0.83, q=1.65, corte=2.45, miedo=3.39)),
        mapa=("mapa", dict(hunde=0.53, oro=1.19, bandera=1.95)),
        historia=("dato", dict(texto=[("1822", 0.31, 0.6)], abrazo=1.43, piel_a=(196, 146, 106),
                               piel_b=(176, 124, 88))),
        mundiales=("bloques", dict(a=dict(cifra=("18", 1.61), alegre=1.63),
                                   b=dict(nota=("2014", 3.75), alegre=3.35), bote=1.63)),
        keylor=("estrella", dict(quien="b", sale=1.01, texto=("3", 2.07), corona=True, fiesta=2.1, lado=-1)),
        raul=("estrella", dict(quien="a", sale=0.45, balon=True, fiesta=1.1)),
        cierre=("cierre", dict(brazalete=0.61, yo_a=1.15, yo_b=1.33)),
    ),
    rotulos={
        "golpe": [('18 MUNDIALES', 'amarillo', 0.0, 1.5), ('¿MÉXICO + CENTROAMÉRICA?', 'blanco', 1.55, None)],
        "gancho": [("¿MÉXICO + CENTROAMÉRICA?", "amarillo", 0.37, 2.4), ("DARÍA MIEDO", "rojo", 3.35, None)],
        "mapa": [("SIN FRONTERAS", "blanco", 0.53, 1.15), ("UN PAÍS", "amarillo", 1.19, 1.9),
                 ("UNA SELECCIÓN", "amarillo", 1.95, None)],
        "historia": [("1822", "amarillo", 0.3, 1.9), ("HASTA COSTA RICA", "blanco", 1.95, None)],
        "mundiales": [("MÉXICO: 18 MUNDIALES", "verde", 0.85, 2.45), ("COSTA RICA: CUARTOS 2014", "amarillo", 2.49, None)],
        "keylor": [("KEYLOR NAVAS", "blanco", 1.0, 2.05), ("3 CHAMPIONS", "amarillo", 2.07, None)],
        "raul": [("RAÚL JIMÉNEZ", "amarillo", 0.45, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.6, 1.15), ("¿RAÚL O KEYLOR?", "verde", 1.15, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
