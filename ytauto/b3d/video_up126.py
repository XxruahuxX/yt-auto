"""126 «¿Y si Uruguay y Paraguay fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): Copas América: Uruguay 15, Paraguay 2 (1953, 1979), Argentina 16; Uruguay
campeón del mundo en 1930 y 1950. No son vecinos: Paraguay baja hasta tocar a Uruguay (mapa de broma, no a escala).
Guion y voz: guiones/126_uruguay_paraguay.yaml."""
from .video_unpais import main as _main

CEL, NEG, BLA, ROJ, AZU, ORO = (90, 170, 230), (24, 24, 30), (246, 246, 250), (210, 20, 40), (0, 56, 168), (252, 200, 40)
KIT_URU = dict(kit=CEL, pantalon=NEG, medias=NEG, ribete=BLA)
KIT_PAR = dict(kit=ROJ, pantalon=AZU, medias=AZU, ribete=BLA)

CFG = dict(
    nombre_a="URUGUAY", nombre_b="PARAGUAY",
    lon0=-57.5, lat0=-27.0, k=0.4, vista=(-57.0, -28.8), cam_h=10.0, q_dx=-1.6,
    caja_mar=((-66.0, -37.0), (-49.0, -17.0)),
    poly_a=[(-58.4, -33.9), (-58.4, -33.1), (-58.1, -32.0), (-57.6, -30.2), (-56.0, -30.1), (-55.4, -30.9),
            (-53.4, -32.6), (-53.2, -33.7), (-54.0, -34.6), (-55.0, -34.9), (-56.3, -34.9), (-57.8, -34.45)],
    poly_b=[(-62.6, -22.2), (-61.8, -19.6), (-59.0, -19.3), (-58.2, -19.8), (-57.8, -20.8), (-58.0, -22.0),
            (-56.4, -22.1), (-55.8, -22.4), (-55.6, -23.9), (-54.6, -23.9), (-54.6, -25.6), (-54.7, -26.6),
            (-55.7, -27.4), (-57.6, -27.4), (-58.6, -27.1), (-57.6, -25.3), (-59.9, -24.0), (-61.0, -23.3)],
    acerca_b=(0.0, -2.75),
    centro_a=(-56.0, -32.6), centro_b=(-58.5, -23.0), bandera_en=(-62.0, -31.0),
    col_a=CEL, col_b=ROJ, kit_a=KIT_URU, kit_b=KIT_PAR,
    bandera=([BLA, CEL, BLA, CEL, BLA], [ROJ, BLA, AZU]),
    hinchas=[CEL, BLA, ROJ, AZU, CEL, BLA],
    asientos=((90, 170, 230), (232, 232, 236), (210, 20, 40)),
    estrella_a="valverde", estrella_b="almiron",
    cracks=dict(
        valverde=dict(kit=CEL, num="15", pelo="raya", pelo_col=(50, 34, 22), piel=(236, 196, 164), ojos=(50, 36, 24),
                      pantalon=NEG, medias=NEG, ribete=BLA, alto=1.82),
        almiron=dict(kit=ROJ, num="10", pelo="rizos", pelo_col=(22, 16, 12), piel=(196, 146, 106), ojos=(40, 26, 16),
                     pantalon=AZU, medias=AZU, ribete=BLA, alto=1.74),
    ),
    extras_gancho=(("9", "rapado", (24, 18, 14), (220, 180, 140)), ("8", "raya", (24, 18, 14), (190, 140, 100))),
    escenas=dict(
        golpe=("golpe", dict(texto=('17', 0.8))),
        gancho=("gancho", dict(a=0.33, b=0.75, q=1.65, corte=2.55, miedo=3.65)),
        mapa=("mapa", dict(hunde=0.51, oro=1.13, bandera=2.13)),
        copas=("bloques", dict(a=dict(cifra=("15", 1.51), alegre=1.53), b=dict(cifra=("2", 2.59), alegre=2.61),
                               bote=1.53)),
        total=("dato", dict(texto=[("17", 0.71, 0.75)], abrazo=2.25)),
        mundiales=("dato", dict(texto=[("1930", 1.77, 0.55), ("1950", 2.99, 0.55)])),
        valverde=("estrella", dict(quien="a", sale=1.07, balon=True, fiesta=1.27)),
        almiron=("estrella", dict(quien="b", sale=0.45, balon=True, fiesta=0.87, lado=-1)),
        cierre=("cierre", dict(brazalete=0.51, yo_a=1.07, yo_b=1.25)),
    ),
    rotulos={
        "golpe": [('17 COPAS AMÉRICA', 'amarillo', 0.0, 1.7), ('¿URUGUAY + PARAGUAY?', 'blanco', 1.73, None)],
        "gancho": [("¿URUGUAY + PARAGUAY?", "amarillo", 0.33, 2.5), ("DARÍA MIEDO", "rojo", 3.6, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.51, 1.1), ("UN PAÍS", "amarillo", 1.13, 2.1),
                 ("UNA SELECCIÓN", "amarillo", 2.13, None)],
        "copas": [("URUGUAY: 15", "blanco", 0.95, 2.15), ("PARAGUAY: 2", "blanco", 2.19, None)],
        "total": [("¡17 COPAS AMÉRICA!", "amarillo", 0.71, 2.2), ("UNA MÁS QUE ARGENTINA", "verde", 2.25, None)],
        "mundiales": [("URUGUAY", "blanco", 0.15, 1.0), ("2 MUNDIALES", "amarillo", 0.95, 1.75),
                      ("1930 Y 1950", "amarillo", 1.77, None)],
        "valverde": [("FEDE VALVERDE", "amarillo", 1.07, None)],
        "almiron": [("ALMIRÓN", "amarillo", 0.45, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.5, 1.07), ("¿VALVERDE O ALMIRÓN?", "verde", 1.07, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
