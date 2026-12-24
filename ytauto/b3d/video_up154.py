"""154 «¿Y si Argentina y España fueran un solo país?» (plantilla video_unpais.py, sin cambiarla): España, agrandada,
cruza el Atlántico y encaja frente a Argentina. Messi y Lamine Yamal.

Datos (comprobados el 22-dic-2026): Mundiales Argentina 3 (1978, 1986, 2022) y España 2 (2010, 2026); juntos 5,
como Brasil; final del Mundial 2026 (19-jul, MetLife): España 1-0 Argentina en la prórroga, gol de Ferran Torres;
Messi anunció su retirada de la selección el 31-ago-2026 y se despidió el 6-oct ante Benín: 126 goles; Messi y Lamine Yamal salieron de La Masia. Caricaturas
(parodia), sin escudos ni logos. Guion y voz: guiones/154_argentina_espana.yaml."""
from .video_rioplata import ARGENTINA as _AR
from .video_up135 import FRONTERA as _PIRINEOS, RESTO_A as _ES_RESTO
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)

CELESTE, BLANCO, NEGRO, ROJO_E, AMA_E, MARINO = (117, 170, 219), (245, 245, 250), (22, 22, 30), (190, 18, 32), \
    (250, 196, 0), (20, 30, 80)
KIT_AR = dict(kit=CELESTE, pantalon=NEGRO, medias=BLANCO, ribete=BLANCO)
KIT_ES = dict(kit=ROJO_E, pantalon=MARINO, medias=MARINO, ribete=AMA_E)

_ES = _ES_RESTO + _PIRINEOS[1:]                                   # España entera (sin Portugal)
_C, _S, _POS = (-3.7, 40.2), 1.6, (-42.0, -37.0)
ESPANA = [(_POS[0] + (x - _C[0]) * _S, _POS[1] + (y - _C[1]) * _S) for x, y in _ES]

CFG = dict(
    nombre_a="ARGENTINA", nombre_b="ESPAÑA",
    lon0=-56.0, lat0=-38.0, k=0.1, vista=(-54.0, -38.0), cam_h=10.6, q_dx=-1.2,
    caja_mar=((-80.0, -58.0), (-22.0, -18.0)),
    poly_a=_AR, poly_b=ESPANA, acerca_b=(-4.5, 0.0),
    centro_a=(-64.0, -35.0), centro_b=(-42.0, -37.0), bandera_en=(-50.0, -51.0),
    col_a=CELESTE, col_b=ROJO_E, kit_a=KIT_AR, kit_b=KIT_ES,
    bandera=([CELESTE, BLANCO, CELESTE], [ROJO_E, AMA_E, ROJO_E]),
    hinchas=[CELESTE, BLANCO, ROJO_E, AMA_E, CELESTE, ROJO_E],
    asientos=((117, 170, 219), (232, 232, 236), (190, 18, 32)),
    estrella_a="messi", estrella_b="lamine",
    cracks=dict(messi=("MESSI", 1.70), lamine=("LAMINE", 1.80)),
    extras_gancho=(("10", "raya", (92, 58, 32), (238, 192, 158)), ("19", "rizos", (16, 12, 10), (132, 84, 54))),
    escenas=dict(
        gancho=("gancho2", dict(q=2.17, corte=3.35, miedo=4.07)),   # gancho de pregunta (24-dic)
        golpe=("golpe", dict(texto=("", 0.6), fiesta=1.6)),
        mapa=("mapa", dict(hunde=0.47, oro=1.23, bandera=2.21)),
        mundiales=("bloques", dict(a=dict(copas=[1.13, 1.16, 1.19], alegre=1.15), b=dict(copas=[2.43, 2.46], alegre=2.44),
                                   bote=1.13)),
        final=("dato2", dict(texto=[("2026", 1.01, 0.55), ("1-0", 3.83, 0.6)])),
        pareja=("pareja2", dict(quienes=("messi", "lamine"), sale=(None, None), fiesta=1.61)),
        cierre=("cierre", dict(brazalete=99, yo_a=1.47, yo_b=1.62)),   # sin brazalete: la pregunta es por el 10
    ),
    rotulos={
        "gancho": [("¿ARGENTINA + ESPAÑA?", "amarillo", 0.1, 3.3), ("DARÍA MIEDO", "rojo", 4.05, None)],
        "golpe": [("MESSI", "blanco", 0.15, 0.75), ("LAMINE YAMAL", "rojo", 0.77, 1.5),
                  ("¿MISMA SELECCIÓN?", "amarillo", 1.55, None)],
        "mapa": [("SIN OCÉANO", "blanco", 0.47, 1.2), ("UN PAÍS", "amarillo", 1.23, 2.18),
                 ("UNA SELECCIÓN", "amarillo", 2.21, None)],
        "mundiales": [("ARGENTINA: 3", "blanco", 0.81, 2.1), ("ESPAÑA: 2", "rojo", 2.15, 3.15),
                      ("5 MUNDIALES", "amarillo", 3.21, 4.45), ("= BRASIL", "amarillo", 4.49, None)],
        "final": [("FINAL 2026", "blanco", 1.01, 3.8), ("GANÓ ESPAÑA", "rojo", 3.83, None)],
        "pareja": [("MESSI", "blanco", 0.65, 1.58), ("YAMAL", "rojo", 1.61, None)],
        "cierre": [("¿QUIÉN LLEVA EL 10?", "amarillo", 0.57, 1.44), ("COMENTA", "blanco", 1.47, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
