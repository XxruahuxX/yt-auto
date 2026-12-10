"""116 «¿Y si Brasil y Portugal fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): Reino Unido de Portugal, Brasil y los Algarves (1815-1822), corte en Río;
Brasil 5 Mundiales, Portugal 0; Portugal: Eurocopa 2016 y Ligas de Naciones 2019 y 2025; Cristiano, máximo
goleador de la historia de las selecciones. Mapa estilizado: Portugal agrandado (×2,2) y puesto en el Atlántico.
Guion y voz: guiones/116_brasil_portugal.yaml."""
from .video_unpais import main as _main

AMA, VERDE, AZU, ROJ_P, VERDE_P = (252, 214, 30), (0, 150, 64), (20, 60, 160), (200, 16, 46), (0, 102, 51)
KIT_BR = dict(kit=AMA, pantalon=AZU, medias=(246, 246, 250), ribete=VERDE)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)

BRASIL = [(-60.0, 5.2), (-51.6, 4.2), (-50.0, 1.8), (-48.5, -1.2), (-44.0, -2.5), (-38.5, -3.7), (-35.0, -5.5),
          (-35.2, -9.0), (-38.5, -13.0), (-39.2, -17.7), (-40.9, -21.9), (-44.5, -23.3), (-48.5, -26.0),
          (-48.8, -28.6), (-53.4, -33.7), (-57.6, -30.2), (-53.8, -27.1), (-54.6, -25.5), (-58.2, -20.1),
          (-58.1, -16.3), (-60.2, -13.6), (-65.3, -10.5), (-69.6, -11.0), (-73.9, -7.4), (-72.9, -5.0), (-70.0, -4.2),
          (-69.4, -1.1), (-69.9, 1.7), (-66.9, 1.2), (-64.0, 3.8)]
_PT = [(-8.9, 41.9), (-8.2, 42.1), (-6.2, 41.9), (-6.9, 41.0), (-6.9, 40.2), (-7.0, 39.6), (-7.5, 39.6), (-7.0, 38.9),
       (-7.3, 38.2), (-7.5, 37.2), (-8.9, 37.0), (-8.8, 38.7), (-9.5, 38.8), (-8.9, 40.3)]
_C, _S, _POS = (-7.8, 39.5), 2.2, (-25.5, -3.0)
PORTUGAL = [(_POS[0] + (x - _C[0]) * _S, _POS[1] + (y - _C[1]) * _S) for x, y in _PT]

CFG = dict(
    nombre_a="BRASIL", nombre_b="PORTUGAL",
    lon0=-45.0, lat0=-14.0, k=0.17, vista=(-40.0, -13.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-76.0, -36.0), (-14.0, 9.0)),
    poly_a=BRASIL, poly_b=PORTUGAL, acerca_b=(-5.6, -1.5),
    centro_a=(-52.0, -12.0), centro_b=(-25.0, -3.0), bandera_en=(-22.0, -24.0),
    col_a=AMA, col_b=ROJ_P, kit_a=KIT_BR, kit_b=KIT_PT,
    bandera=([VERDE, AMA, VERDE], ("v", VERDE_P, ROJ_P, ROJ_P)),
    hinchas=[AMA, VERDE, ROJ_P, VERDE_P, AMA, AZU],
    asientos=((0, 120, 60), (232, 232, 236), (200, 16, 46)),
    estrella_a="vini", estrella_b="cr7",
    cracks=dict(vini=("VINI", 1.76), cr7=("CR7", 1.87)),
    extras_gancho=(("10", "rizos", (24, 18, 14), (150, 100, 70)), ("8", "raya", (40, 28, 20), (226, 180, 140))),
    escenas=dict(
        gancho=("gancho", dict(a=0.35, b=0.91, q=1.83, corte=2.92, miedo=4.01)),
        mapa=("mapa", dict(hunde=0.59, oro=1.23, bandera=2.03)),
        historia=("dato", dict(texto=[("1815", 0.21, 0.6)], abrazo=1.83)),
        mundiales=("bloques", dict(a=dict(copas=[1.73, 1.76, 1.8, 1.83, 1.86], alegre=1.75),
                                   b=dict(cero=2.61, triste=2.63, nota=("2016", 4.35)), bote=1.75)),
        cristiano=("estrella", dict(quien="b", sale=1.23, texto=("Nº1", 2.17), corona=True, fiesta=2.2, lado=-1)),
        vini=("estrella", dict(quien="a", sale=0.61, balon=True, fiesta=0.7)),
        cierre=("cierre", dict(brazalete=0.75, yo_a=1.39, yo_b=1.57)),
    ),
    rotulos={
        "gancho": [("¿BRASIL + PORTUGAL?", "amarillo", 0.35, 2.9), ("DARÍA MIEDO", "rojo", 4.0, None)],
        "mapa": [("SIN OCÉANO", "blanco", 0.55, 1.2), ("UN PAÍS", "amarillo", 1.23, 2.0),
                 ("UNA SELECCIÓN", "amarillo", 2.03, None)],
        "historia": [("1815", "amarillo", 0.2, 1.8), ("UN MISMO REINO", "blanco", 1.83, None)],
        "mundiales": [("BRASIL: 5", "verde", 1.29, 2.2), ("PORTUGAL: 0", "rojo", 2.25, 3.45),
                      ("EURO 2016", "amarillo", 3.47, None)],
        "cristiano": [("CRISTIANO", "blanco", 1.2, 2.1), ("MÁXIMO GOLEADOR", "amarillo", 2.17, None)],
        "vini": [("VINÍCIUS", "amarillo", 0.6, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.7, 1.35), ("¿VINI O CRISTIANO?", "verde", 1.39, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
