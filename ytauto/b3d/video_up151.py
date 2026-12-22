"""151 «Messi vs Cristiano: goles sin penaltis» (plantilla video_unpais.py, sin mapa; como el 129).

Datos (CADUCAN: revisar el día de la voz y antes de publicar; Al Nassr juega el 23 y el 27-dic): a 20-dic-2026, goles
oficiales Cristiano 991 y Messi 937; de penalti (sin tandas) Cristiano 185 y Messi 115 -> sin penaltis Messi 822 y
Cristiano 806. Las cifras están en CIFRAS: si cambian, se cambian ahí y en el guion (y se rehace la voz).
TIEMPOS PROVISIONALES: sin voz todavía (cupo de Gemini); ajustar con Whisper cuando exista.
Guion y voz: guiones/151_sin_penaltis.yaml."""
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

CIFRAS = dict(total_m="937", total_c="991", pen_m="115", pen_c="185", sin_m="822", sin_c="806")
C = CIFRAS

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
        gancho=("golpe", dict(texto=("SIN PENALTIS", 0.45))),
        total=("bloques", dict(a=dict(cifra=(C["total_m"], 3.0)), b=dict(cifra=(C["total_c"], 2.2), alegre=2.3),
                               bote=2.2)),
        penaltis=("bloques", dict(a=dict(cifra=(C["pen_m"], 3.6)), b=dict(cifra=(C["pen_c"], 1.9)), bote=1.9)),
        quita=("bloques", dict(a=dict(cifra=(C["sin_m"], 2.2), alegre=2.25), b=dict(cifra=(C["sin_c"], 2.9),
                                                                               triste=2.95), bote=2.2)),
        cierre=("cierre", dict(brazalete=99, yo_a=1.2, yo_b=1.5)),
    ),
    rotulos={
        "gancho": [("SIN PENALTIS", "amarillo", 0.0, 1.6), ("¿QUIÉN GANA?", "blanco", 1.63, None)],
        "total": [("TODOS LOS GOLES", "blanco", 0.15, 2.15), (f"CRISTIANO: {C['total_c']}", "rojo", 2.2, 2.95),
                  (f"MESSI: {C['total_m']}", "blanco", 3.0, None)],
        "penaltis": [("DE PENALTI", "amarillo", 0.15, 1.85), (f"CRISTIANO: {C['pen_c']}", "rojo", 1.9, 3.55),
                     (f"MESSI: {C['pen_m']}", "blanco", 3.6, None)],
        "quita": [("SIN PENALTIS", "amarillo", 0.15, 2.15), (f"MESSI: {C['sin_m']}", "blanco", 2.2, 2.85),
                  (f"CRISTIANO: {C['sin_c']}", "rojo", 2.9, None)],
        "cierre": [("¿DEBEN CONTAR IGUAL?", "amarillo", 0.15, 1.6), ("COMENTA", "blanco", 1.65, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
