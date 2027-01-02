"""301 «¿Y si Argentina y Francia fueran un solo país?» (plantilla video_unpais.py): Francia, agrandada, cruza el Atlántico y encaja frente a Argentina. Messi y Mbappé.
Datos y fuentes, en la descripción del guion. Caricaturas (parodia), sin escudos ni logos. Guion y voz: guiones/301_argentina_francia.yaml."""
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)
from .unpais_lote300 import *  # noqa: F403
from .video_unpais import main as _main
from .video_rioplata import ARGENTINA
from .video_up135 import FRONTERA, RESTO_B

N = "301"
OTRO = lleva(FRONTERA + RESTO_B, (-42.0, -37.0), 1.5)
_m, _f, _p = (Reloj(N, e) for e in ("mundiales", "final", "pareja"))

CFG = dict(
    nombre_a="ARGENTINA", nombre_b="FRANCIA",
    lon0=-56.0, lat0=-38.0, k=0.1, vista=(-54.0, -38.0), cam_h=10.6, q_dx=-1.2,
    caja_mar=((-80.0, -58.0), (-22.0, -18.0)),
    poly_a=ARGENTINA, poly_b=OTRO, acerca_b=(-4.5, 0.0),
    centro_a=(-64.0, -35.0), centro_b=(-42.0, -37.0), bandera_en=(-50.0, -51.0),
    col_a=CELESTE, kit_a=KIT_AR,
    col_b=AZUL_F, kit_b=KIT_FR,
    bandera=([CELESTE, BLANCO, CELESTE], ("v", AZUL_F, BLANCO, ROJO_F)),
    hinchas=[CELESTE, BLANCO, AZUL_F, ROJO_F, CELESTE, AZUL_F],
    asientos=((117, 170, 219), (232, 232, 236), (22, 36, 92)),
    estrella_a="messi", estrella_b="mbappe",
    cracks=dict(messi=("MESSI", 1.70), mbappe=("MBAPPE", 1.78)),
    **arma(
        golpe=golpe(N, ["Messi", "Mbappé"], ["blanco", "azul"]),
        mapa=mapa(N),
        mundiales=(("bloques", dict(a=dict(copas=[_m("tres") + .03 * i for i in range(3)], alegre=_m("tres")),
                                    b=dict(copas=[_m("dos") + .03 * i for i in range(2)], alegre=_m("dos")), bote=_m("tres"))),
                   [("ARGENTINA: 3", "blanco", _m("tres") - .04, _m("Francia") - .07), ("FRANCIA: 2", "azul", _m("Francia") - .04, _m("Juntos") - .07),
                    ("5 MUNDIALES", "amarillo", _m("cinco") - .04, _m("Brasil") - .07), ("= BRASIL", "amarillo", _m("Brasil") - .04, None)]),
        final=(("dato2", dict(texto=[("2022", _f("2022"), .55), ("5 GOLES", _f("cinco"), .5)], piel_b=(118, 76, 50))),
               [("FINAL 2022", "blanco", _f("2022") - .04, _f("cinco") - .07), ("5 GOLES ENTRE LOS DOS", "amarillo", _f("cinco") - .04, None)]),
        pareja=(("pareja2", dict(quienes=("messi", "mbappe"), sale=(None, _p("Mbappé") - .04), fiesta=_p("Mbappé") + .1)),
                [("PARÍS", "blanco", _p("París"), _p("Messi") - .07), ("PASE DE MESSI", "blanco", _p("Messi") - .04, _p("Mbappé") - .07),
                 ("MBAPPÉ", "azul", _p("Mbappé") - .04, None)]),
        cierre=cierre(N, "penaltis", "¿QUIÉN LOS TIRA?"),
    ),
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
