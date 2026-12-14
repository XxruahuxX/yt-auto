"""128 «¿Y si Argentina y Portugal fueran un solo país?» (plantilla video_unpais.py): Messi y Cristiano juntos.

Datos (comprobados el 14-dic-2026): Balones de Oro Messi 8 y Cristiano 5 (la gala de 2026 la ganó Kane);
Cristiano 146 goles con Portugal (máximo goleador de la historia de las selecciones), Messi 125-126 con Argentina
(las fuentes difieren: «más de 120»); Mundiales Argentina 3, Portugal 0; Portugal Eurocopa 2016. España ganó el
Mundial 2026 (1-0 a Argentina en la final). No son vecinos: mapa de broma, Portugal agrandado (×2,6) y puesto en
el Atlántico frente a Argentina. Guion y voz: guiones/128_argentina_portugal.yaml."""
from .video_rioplata import ARGENTINA
from .video_unpais import main as _main

CELESTE, BLANCO, NEGRO, ROJ_P, VERDE_P, AMA = (120, 185, 235), (245, 245, 250), (22, 22, 30), (200, 16, 46), \
    (0, 102, 51), (252, 214, 30)
KIT_AR = dict(kit=CELESTE, pantalon=NEGRO, medias=BLANCO, ribete=BLANCO)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)

_PT = [(-8.9, 41.9), (-8.2, 42.1), (-6.2, 41.9), (-6.9, 41.0), (-6.9, 40.2), (-7.0, 39.6), (-7.5, 39.6), (-7.0, 38.9),
       (-7.3, 38.2), (-7.5, 37.2), (-8.9, 37.0), (-8.8, 38.7), (-9.5, 38.8), (-8.9, 40.3)]
_C, _S, _POS = (-7.8, 39.5), 2.6, (-47.5, -37.0)
PORTUGAL = [(_POS[0] + (x - _C[0]) * _S, _POS[1] + (y - _C[1]) * _S) for x, y in _PT]

CFG = dict(
    nombre_a="ARGENTINA", nombre_b="PORTUGAL",
    lon0=-60.0, lat0=-37.0, k=0.2, vista=(-57.0, -37.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-78.0, -56.0), (-36.0, -18.0)),
    poly_a=ARGENTINA, poly_b=PORTUGAL, acerca_b=(-6.8, 0.0),
    centro_a=(-65.0, -33.0), centro_b=(-47.5, -37.0), bandera_en=(-46.0, -49.0),
    col_a=CELESTE, col_b=ROJ_P, kit_a=KIT_AR, kit_b=KIT_PT,
    bandera=([CELESTE, BLANCO, CELESTE], ("v", VERDE_P, ROJ_P, ROJ_P)),
    hinchas=[CELESTE, BLANCO, ROJ_P, VERDE_P, CELESTE, AMA],
    asientos=((120, 185, 235), (232, 232, 236), (200, 16, 46)),
    estrella_a="messi", estrella_b="cr7",
    cracks=dict(messi=("MESSI", 1.70), cr7=("CR7", 1.87)),
    extras_gancho=(("10", "rizos", (24, 18, 14), (150, 100, 70)), ("8", "raya", (40, 28, 20), (226, 180, 140))),
    escenas=dict(
        golpe=("golpe", dict(texto=("13", 0.6))),
        mapa=("mapa", dict(hunde=0.65, oro=1.23, bandera=2.21)),
        balones=("dato", dict(texto=[("13", 0.97, 0.6)], abrazo=4.13)),
        goles=("bloques", dict(a=dict(cifra=("+120", 3.79), alegre=3.8), b=dict(cifra=("146", 1.09), alegre=1.1),
                               bote=1.09)),
        mundiales=("bloques", dict(a=dict(copas=[1.55, 1.58, 1.61], alegre=1.57),
                                   b=dict(cero=2.43, triste=2.45, nota=("2016", 4.05)), bote=1.55)),
        messi=("estrella", dict(quien="a", sale=1.2, balon=True, fiesta=1.3)),
        cristiano=("estrella", dict(quien="b", sale=0.55, texto=("Nº1", 0.6), corona=True, fiesta=0.6, lado=-1)),
        cierre=("cierre", dict(brazalete=0.59, yo_a=1.15, yo_b=1.4)),
    ),
    rotulos={
        "golpe": [("MESSI + CRISTIANO", "amarillo", 0.0, 1.25), ("¿ARGENTINA + PORTUGAL?", "blanco", 1.27, None)],
        "mapa": [("SIN OCÉANO", "blanco", 0.6, 1.2), ("UN PAÍS", "amarillo", 1.23, 2.18),
                 ("UNA SELECCIÓN", "amarillo", 2.21, None)],
        "balones": [("13 BALONES DE ORO", "amarillo", 0.97, 2.5), ("MESSI: 8", "blanco", 2.53, 3.5),
                    ("CRISTIANO: 5", "rojo", 3.53, None)],
        "goles": [("CRISTIANO: 146", "rojo", 1.09, 3.1), ("MESSI: +120", "blanco", 3.15, None)],
        "mundiales": [("ARGENTINA: 3", "blanco", 0.85, 2.1), ("PORTUGAL: 0", "rojo", 2.15, 3.5),
                      ("EURO 2016", "amarillo", 3.55, None)],
        "messi": [("MESSI", "blanco", 1.2, None)],
        "cristiano": [("CRISTIANO", "rojo", 0.55, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.55, 1.12), ("¿MESSI O CRISTIANO?", "blanco", 1.15, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
