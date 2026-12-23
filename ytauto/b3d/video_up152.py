"""152 «Messi vs Cristiano en 4 pruebas: ¡acaba empate!» (plantilla video_unpais.py, sin mapa; como el 129 y el 151).

Datos (recuentos de diciembre de 2026; cambian algo según la fuente, por eso la voz dice «unos» y «más de»): de cabeza
Cristiano 151-158 y Messi 26-32; desde fuera del área Messi 105 y Cristiano 68-72; con la pierna menos buena Cristiano
158-186 (izquierda); de falta Messi 65-69 y Cristiano 63-64. En pantalla solo se ponen las cifras redondas que dice la voz.
Tiempos de la voz Orus (Whisper + 0,15 s), 23-dic-2026. Guion y voz: guiones/152_cuatro_pruebas.yaml."""
from .video_rioplata import ARGENTINA
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  (planos suaves en «bloques» y «cierre»)

CELESTE, BLANCO, NEGRO, ROJ_P, VERDE_P, AMA = (120, 185, 235), (245, 245, 250), (22, 22, 30), (200, 16, 46), \
    (0, 102, 51), (252, 214, 30)
KIT_AR = dict(kit=CELESTE, pantalon=NEGRO, medias=BLANCO, ribete=BLANCO)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)

_PT = [(-8.9, 41.9), (-8.2, 42.1), (-6.2, 41.9), (-6.9, 41.0), (-6.9, 40.2), (-7.0, 39.6), (-7.5, 39.6), (-7.0, 38.9),
       (-7.3, 38.2), (-7.5, 37.2), (-8.9, 37.0), (-8.8, 38.7), (-9.5, 38.8), (-8.9, 40.3)]
_C, _S, _POS = (-7.8, 39.5), 2.6, (-47.5, -37.0)
PORTUGAL = [(_POS[0] + (x - _C[0]) * _S, _POS[1] + (y - _C[1]) * _S) for x, y in _PT]

CFG = dict(
    nombre_a="MESSI", nombre_b="CRISTIANO",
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
    extras_gancho=(("10", "rizos", (24, 18, 14), (150, 100, 70)), ("7", "raya", (40, 28, 20), (226, 180, 140))),
    escenas=dict(
        gancho=("golpe", dict(texto=("0-0", 1.95))),
        cabeza=("bloques", dict(a=dict(cifra=("30", 3.29), triste=3.3), b=dict(cifra=("+150", 1.63), alegre=1.65),
                                bote=1.63)),
        lejos=("bloques", dict(a=dict(cifra=("100", 1.77), alegre=1.8), b=dict(cifra=("70", 3.27)), bote=1.77)),
        mala=("estrella", dict(quien="b", sale=None, texto=("+150", 2.29), corona=2.29, fiesta=2.3)),
        falta=("estrella", dict(quien="a", sale=None, texto=("2-2", 2.49), corona=0.95, fiesta=1.0)),
        cierre=("cierre", dict(brazalete=99, yo_a=1.55, yo_b=2.17)),
    ),
    rotulos={
        "gancho": [("MESSI VS CRISTIANO", "amarillo", 0.15, 1.9), ("4 PRUEBAS", "blanco", 1.95, 3.1),
                   ("¿QUIÉN GANA?", "amarillo", 3.13, None)],
        "cabeza": [("DE CABEZA", "amarillo", 0.15, 1.58), ("CRISTIANO: +150", "rojo", 1.63, 3.0),
                   ("MESSI: UNOS 30", "blanco", 3.03, 4.25), ("1-0 CRISTIANO", "rojo", 4.31, None)],
        "lejos": [("DESDE FUERA DEL ÁREA", "amarillo", 0.15, 1.72), ("MESSI: UNOS 100", "blanco", 1.77, 3.2),
                  ("CRISTIANO: UNOS 70", "rojo", 3.27, 4.45), ("EMPATE 1-1", "amarillo", 4.49, None)],
        "mala": [("PIERNA MALA", "amarillo", 0.15, 1.35), ("GANA CRISTIANO", "rojo", 1.39, 2.25),
                 ("+150 CON LA IZQUIERDA", "rojo", 2.29, None)],
        "falta": [("DE FALTA", "amarillo", 0.15, 0.9), ("GANA MESSI", "blanco", 0.95, 2.45),
                  ("¡2-2!", "amarillo", 2.49, None)],
        "cierre": [("EL DESEMPATE", "amarillo", 0.15, 1.5), ("¿MESSI O CRISTIANO?", "blanco", 1.55, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
