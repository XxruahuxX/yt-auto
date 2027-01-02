"""305 «¿Y si Argentina, Portugal y España fueran un solo país?» (plantilla video_unpais.py): la península entera, agrandada, cruza el Atlántico y encaja
frente a Argentina. Messi, Maradona, Cristiano y Lamine Yamal.
Datos y fuentes, en la descripción del guion. Caricaturas (parodia), sin escudos ni logos. Guion y voz: guiones/305_argentina_portugal_espana.yaml."""
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)
from .unpais_lote300 import *  # noqa: F403
from .video_unpais import main as _main
from .video_rioplata import ARGENTINA
from .video_up135 import _CE, FRONTERA

N = "305"
# España y Portugal sin la raya: costa española, Pirineos y costa portuguesa
_COSTA_PT = [(-8.8, 41.4), (-8.7, 40.6), (-8.95, 40.1), (-9.45, 39.3), (-9.5, 38.75), (-9.15, 38.45), (-8.8, 38.4), (-8.85, 37.9), (-9.0, 37.0),
             (-8.0, 37.0)]
OTRO = lleva(_CE[:19] + FRONTERA[-2::-1] + _CE[26:] + _COSTA_PT, (-41.5, -37.0), 1.6)
_m, _b, _p = (Reloj(N, e) for e in ("mundiales", "balones", "pareja"))

CFG = dict(
    nombre_a="ARGENTINA", nombre_b="ESP + POR",
    lon0=-56.0, lat0=-38.0, k=0.1, vista=(-54.0, -38.0), cam_h=10.6, q_dx=-1.2,
    caja_mar=((-80.0, -58.0), (-22.0, -18.0)),
    poly_a=ARGENTINA, poly_b=OTRO, acerca_b=(-4.5, 0.0),
    centro_a=(-64.0, -35.0), centro_b=(-42.0, -37.0), bandera_en=(-50.0, -51.0),
    col_a=CELESTE, kit_a=KIT_AR,
    col_b=ROJO_E, kit_b=KIT_ES,
    bandera=([CELESTE, BLANCO, CELESTE], ("v", VERDE_P, ROJ_P, AMA_E, ROJO_E)),
    hinchas=[CELESTE, BLANCO, ROJ_P, AMA_E, VERDE_P, CELESTE],
    asientos=((117, 170, 219), (232, 232, 236), (200, 16, 46)),
    estrella_a="messi", estrella_b="cr7", cuatro=["messi", "maradona", "cr7", "lamine"],
    cracks=dict(messi=("MESSI", 1.70), maradona=("MARADONA", 1.65), cr7=("CR7", 1.87), lamine=("LAMINE", 1.80)),
    **arma(
        golpe=golpe(N, ["Messi", "Maradona", "Cristiano", "Lamine Yamal"], ["blanco", "blanco", "rojo", "rojo"]),
        mapa=mapa(N),
        mundiales=(("bloques", dict(a=dict(copas=[_m("tres") + .03 * i for i in range(3)], alegre=_m("tres")),
                                    b=dict(copas=[_m("dos") + .03 * i for i in range(2)], alegre=_m("dos")), bote=_m("tres"))),
                   [("ARGENTINA: 3", "blanco", _m("tres") - .04, _m("España") - .07), ("ESPAÑA Y PORTUGAL: 2", "rojo", _m("España") - .04, _m("Juntos") - .07),
                    ("5 MUNDIALES", "amarillo", _m("cinco") - .04, None)]),
        balones=(("bloques", dict(a=dict(cifra=("8", _b("ocho")), alegre=_b("ocho")), b=dict(cifra=("5", _b("cinco")), alegre=_b("cinco")), bote=_b("ocho"))),
                 [("MESSI: 8", "blanco", _b("Messi") - .04, _b("Cristiano") - .07), ("CRISTIANO: 5", "rojo", _b("Cristiano") - .04, _b("Trece") - .07),
                  ("¡13!", "amarillo", _b("Trece") - .04, None)]),
        pareja=(("pareja2", dict(quienes=("cr7", "lamine"), sale=(None, _p("Lamine") - .04), fiesta=_p("Lamine") + .1)),
                [("CRISTIANO", "rojo", _p("Cristiano") - .04, _p("Lamine") - .07), ("YAMAL", "rojo", _p("Lamine") - .04, None)]),
        cierre=cierre(N, "banquillo", "¿QUIÉN SOBRA?", cuatro=True),
    ),
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
