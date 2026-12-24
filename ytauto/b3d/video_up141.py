"""141 «¿Y si Argentina, Brasil y Portugal fueran un solo país?» (plantilla video_unpais.py, sin cambiarla): Brasil y
Argentina van juntos como lado A (un solo bloque de tierra, como en el 134) y Portugal, agrandado y llevado al
Atlántico frente a Brasil, es el lado B (como en el 128). Messi, Neymar y Cristiano.

Datos (comprobados): Mundiales Brasil 5 y Argentina 3, Portugal 0 (Eurocopa 2016); Messi y Neymar, juntos en el
Barcelona y en el PSG; Cristiano, máximo goleador de la historia de las selecciones; Neymar, máximo goleador de
Brasil. Caricaturas (parodia). Guion y voz: guiones/141_argentina_brasil_portugal.yaml."""
from .video_rioplata import FRONTERA as _UY, RESTO_AR as _AR
from .video_up116 import BRASIL as _BR
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)

AMA, VERDE, AZU, CELESTE, BLANCO, NEGRO, ROJ_P, VERDE_P = (252, 214, 30), (0, 150, 64), (20, 60, 160), \
    (120, 185, 235), (245, 245, 250), (22, 22, 30), (200, 16, 46), (0, 102, 51)
KIT_A = dict(kit=AMA, pantalon=AZU, medias=BLANCO, ribete=CELESTE)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)

# Brasil + Argentina sin la frontera entre ellos (contorno exterior: Brasil y luego Argentina con Uruguay)
_RESTO_BR = _BR[_BR.index((-58.2, -20.1)):] + _BR[:_BR.index((-53.4, -33.7)) + 1]
_RESTO_AR = _AR[9:] + _UY[:-1]
BR_AR = _RESTO_BR + _RESTO_AR[::-1]

_PT = [(-8.9, 41.9), (-8.2, 42.1), (-6.2, 41.9), (-6.9, 41.0), (-6.9, 40.2), (-7.0, 39.6), (-7.5, 39.6), (-7.0, 38.9),
       (-7.3, 38.2), (-7.5, 37.2), (-8.9, 37.0), (-8.8, 38.7), (-9.5, 38.8), (-8.9, 40.3)]
_C, _S, _POS = (-7.8, 39.5), 2.6, (-26.0, -16.0)
PORTUGAL = [(_POS[0] + (x - _C[0]) * _S, _POS[1] + (y - _C[1]) * _S) for x, y in _PT]

CFG = dict(
    nombre_a="BRA + ARG", nombre_b="PORTUGAL",
    lon0=-52.0, lat0=-22.0, k=0.1, vista=(-50.0, -22.0), cam_h=10.6, q_dx=-1.2,
    caja_mar=((-80.0, -58.0), (-14.0, 9.0)),
    poly_a=BR_AR, poly_b=PORTUGAL, acerca_b=(-4.5, 0.0),
    centro_a=(-55.0, -15.0), centro_b=(-26.0, -16.0), bandera_en=(-40.0, -45.0),
    col_a=AMA, col_b=ROJ_P, kit_a=KIT_A, kit_b=KIT_PT,
    bandera=([VERDE, AMA, CELESTE], ("v", VERDE_P, ROJ_P, ROJ_P)),
    hinchas=[AMA, CELESTE, ROJ_P, VERDE, BLANCO, AMA],
    asientos=((0, 120, 60), (120, 185, 235), (200, 16, 46)),
    estrella_a="messi", estrella_b="cr7",
    cuatro=["ney", "messi", "cr7", "vini"],
    cracks=dict(ney=("NEYMAR", 1.75), messi=("MESSI", 1.70), cr7=("CR7", 1.87), vini=("VINI", 1.76)),
    extras_gancho=(("10", "raya", (92, 58, 32), (238, 192, 158)), ("7", "rapado", (38, 26, 18), (222, 168, 128))),
    escenas=dict(
        gancho=("gancho2", dict(q=2.97, corte=4.15, miedo=4.93)),   # gancho de pregunta (24-dic)
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.81)),
        mapa=("mapa", dict(hunde=0.57, oro=1.23, bandera=2.09)),
        mundiales=("bloques", dict(a=dict(copas=[1.59 + 0.03 * i for i in range(8)], alegre=1.62),
                                   b=dict(cero=2.97, triste=2.99, nota=("2016", 4.55)), bote=1.59)),
        pareja=("pareja2", dict(quienes=("messi", "ney"), sale=(None, 1.53), fiesta=2.55)),
        cristiano=("estrella", dict(quien="b", sale=None, corona=1.93, fiesta=1.93, lado=-1)),   # en plano desde el fotograma 1; sin «Nº1» (se cruzaba con el subtítulo): ya lo dice el rótulo
        cierre=("cierre4", dict(brazalete=0.61, yo=1.21)),
    ),
    rotulos={
        "gancho": [("¿ARGENTINA + BRASIL + PORTUGAL?", "amarillo", 0.1, 4.1), ("DARÍA MIEDO", "rojo", 4.91, None)],
        "golpe": [("MESSI", "blanco", 0.15, 0.9), ("NEYMAR", "amarillo", 0.93, 1.5), ("CRISTIANO", "rojo", 1.55, 2.5),
                  ("¿MISMA SELECCIÓN?", "amarillo", 2.55, None)],
        "mapa": [("SIN FRONTERAS", "blanco", 0.5, 1.2), ("UN PAÍS", "amarillo", 1.23, 2.05),
                 ("UNA SELECCIÓN", "amarillo", 2.09, None)],
        "mundiales": [("8 MUNDIALES", "amarillo", 1.59, 2.6), ("PORTUGAL: 0", "rojo", 2.65, 3.85),
                      ("EURO 2016", "amarillo", 3.89, None)],
        "pareja": [("MESSI", "blanco", 0.81, 1.5), ("NEYMAR", "amarillo", 1.53, 2.5),
                   ("¡YA JUGARON JUNTOS!", "amarillo", 2.55, None)],
        "cristiano": [("CRISTIANO", "rojo", 0.6, 1.9), ("MÁXIMO GOLEADOR", "amarillo", 1.93, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.61, 1.18), ("COMENTA", "blanco", 1.21, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
