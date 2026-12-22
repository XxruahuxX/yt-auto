"""117 «¿Y si Chile y Perú fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): Copas América: Chile 2 (2015, 2016), Perú 2 (1939, 1975); Chile tercero en 1962;
ninguno fue al Mundial 2026; Alexis, máximo goleador de Chile; Guerrero, de Perú.
Guion y voz: guiones/117_chile_peru.yaml."""
from .video_unpais import main as _main

ROJ_C, AZU_C, BLANCO, ROJ_P = (213, 43, 30), (0, 57, 166), (246, 246, 250), (217, 16, 35)
KIT_CHI = dict(kit=ROJ_C, pantalon=AZU_C, medias=BLANCO, ribete=BLANCO)
KIT_PER = dict(kit=BLANCO, pantalon=BLANCO, medias=BLANCO, ribete=ROJ_P, banda=("diagonal", ROJ_P))


def _banda(p):
    from .video_bernabeu import banda
    banda(p, ROJ_P, "diagonal")


def _barba(p):
    from .famosos import barba
    barba(p, (20, 14, 10), grosor=0.012, densa=False)


CFG = dict(
    nombre_a="CHILE", nombre_b="PERÚ",
    lon0=-72.0, lat0=-27.0, k=0.15, vista=(-72.0, -24.0), cam_h=10.0, q_dx=-1.4,
    caja_mar=((-83.0, -57.5), (-61.0, 1.5)),
    frontera=[(-70.37, -18.35), (-69.95, -17.95), (-69.5, -17.5)],
    resto_b=[(-69.0, -16.2), (-69.4, -15.3), (-68.7, -12.5), (-69.6, -10.9), (-70.6, -11.0), (-70.5, -9.5),
             (-72.2, -10.0), (-73.2, -9.4), (-73.9, -7.4), (-72.9, -5.0), (-70.0, -4.2), (-70.7, -3.8), (-72.9, -2.4),
             (-73.6, -1.3), (-75.3, -0.1), (-76.6, -2.6), (-78.4, -3.4), (-78.7, -4.6), (-79.6, -4.4), (-80.3, -3.4),
             (-81.3, -4.7), (-80.8, -6.0), (-79.5, -8.0), (-77.6, -11.0), (-76.2, -13.6), (-74.5, -15.6),
             (-72.5, -16.8), (-71.3, -17.6)],
    resto_a=[(-68.4, -19.0), (-68.2, -21.3), (-67.2, -22.8), (-68.3, -24.5), (-68.5, -27.0), (-69.8, -30.0),
             (-70.0, -33.0), (-70.4, -36.0), (-71.0, -39.5), (-71.7, -42.0), (-71.6, -44.5), (-72.4, -47.5),
             (-73.4, -49.8), (-71.9, -52.0), (-68.6, -52.6), (-67.3, -55.9), (-70.0, -55.2), (-72.5, -53.5),
             (-74.6, -52.0), (-75.4, -48.0), (-74.7, -45.0), (-73.8, -43.0), (-73.9, -41.0), (-73.6, -38.0),
             (-72.4, -35.0), (-71.6, -32.0), (-71.4, -29.0), (-70.8, -26.0), (-70.4, -23.0), (-70.2, -20.5)],
    centro_a=(-70.6, -30.0), centro_b=(-74.5, -9.5), bandera_en=(-79.0, -30.0),
    col_a=ROJ_C, col_b=BLANCO, kit_a=KIT_CHI, kit_b=KIT_PER,
    bandera=([BLANCO, ROJ_C], ("v", ROJ_P, BLANCO, ROJ_P)),
    hinchas=[ROJ_C, AZU_C, BLANCO, ROJ_P, BLANCO, ROJ_C],
    asientos=((0, 57, 166), (232, 232, 236), (213, 43, 30)),
    placa_fondo=(30, 30, 40),
    estrella_a="alexis", estrella_b="guerrero",
    cracks=dict(
        alexis=dict(kit=ROJ_C, num="7", pelo="raya", pelo_col=(22, 16, 12), piel=(196, 146, 106), ojos=(40, 26, 16),
                    pantalon=AZU_C, medias=BLANCO, ribete=BLANCO, alto=1.69),
        guerrero=dict(kit=BLANCO, num="9", pelo="rapado", pelo_col=(20, 14, 10), piel=(176, 124, 88),
                      ojos=(40, 26, 16), pantalon=BLANCO, medias=BLANCO, ribete=ROJ_P, alto=1.85),
    ),
    extras={"alexis": [_barba], "guerrero": [_banda, _barba]},
    extras_gancho=(("10", "rizos", (24, 18, 14), (190, 140, 100)), ("8", "raya", (24, 18, 14), (170, 120, 84))),
    escenas=dict(
        gancho=("gancho", dict(a=0.41, b=0.89, q=1.71, corte=2.65, miedo=3.53)),
        mapa=("mapa", dict(hunde=0.6, oro=1.21, bandera=2.07)),
        copas=("bloques", dict(a=dict(cifra=("2", 1.43), alegre=1.45), b=dict(cifra=("2", 2.31), alegre=2.33),
                               bote=1.45)),
        mundial=("dato", dict(texto=[("1962", 0.99, 0.6), ("3º", 2.71, 0.5)])),
        alexis=("estrella", dict(quien="a", sale=0.85, texto=("Nº1", 1.87), corona=True, fiesta=1.9)),
        guerrero=("estrella", dict(quien="b", sale=0.53, texto=("Nº1", 1.27), corona=True, fiesta=1.3, lado=-1)),
        cierre=("cierre", dict(brazalete=0.65, yo_a=1.27, yo_b=1.45)),
    ),
    rotulos={
        "gancho": [("¿CHILE + PERÚ?", "amarillo", 0.41, 2.6), ("DARÍA MIEDO", "rojo", 3.5, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.57, 1.2), ("UN PAÍS", "amarillo", 1.21, 2.05),
                 ("UNA SELECCIÓN", "amarillo", 2.07, None)],
        "copas": [("CHILE: 2", "blanco", 0.95, 1.8), ("PERÚ: 2", "blanco", 1.85, 2.8),
                  ("¡4 COPAS AMÉRICA!", "amarillo", 2.83, None)],
        "mundial": [("MUNDIAL 1962", "blanco", 0.6, 2.2), ("CHILE, 3º", "amarillo", 2.21, None)],
        "alexis": [("ALEXIS SÁNCHEZ", "blanco", 0.85, 1.85), ("MÁXIMO GOLEADOR", "amarillo", 1.87, None)],
        "guerrero": [("PAOLO GUERRERO", "blanco", 0.5, 1.25), ("MÁXIMO GOLEADOR", "amarillo", 1.27, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.6, 1.25), ("¿ALEXIS O GUERRERO?", "verde", 1.27, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
