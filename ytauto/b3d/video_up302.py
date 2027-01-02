"""302 «¿Y si Brasil y España fueran un solo país?» (plantilla video_unpais.py): España, agrandada, cruza el Atlántico y encaja frente a Brasil. Vinicius y Lamine Yamal.
Datos y fuentes, en la descripción del guion. Caricaturas (parodia), sin escudos ni logos. Guion y voz: guiones/302_brasil_espana.yaml."""
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)
from .unpais_lote300 import *  # noqa: F403
from .video_unpais import main as _main
from .video_up116 import BRASIL
from .video_up135 import FRONTERA, RESTO_A

N = "302"
OTRO = lleva(RESTO_A + FRONTERA[1:], (-25.0, -6.0), 1.7)
_m, _f, _p = (Reloj(N, e) for e in ("mundiales", "final", "pareja"))

CFG = dict(
    nombre_a="BRASIL", nombre_b="ESPAÑA",
    lon0=-45.0, lat0=-14.0, k=0.17, vista=(-40.0, -13.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-76.0, -36.0), (-14.0, 9.0)),
    centro_a=(-52.0, -12.0), centro_b=(-25.0, -6.0), bandera_en=(-33.0, -23.0),
    poly_a=BRASIL, poly_b=OTRO, acerca_b=(-4.5, 0.0),
    col_a=AMA, kit_a=KIT_BR, col_b=ROJO_E, kit_b=KIT_ES,
    bandera=([VERDE, AMA, VERDE], [ROJO_E, AMA_E, ROJO_E]),
    hinchas=[AMA, VERDE, ROJO_E, AMA_E, AMA, ROJO_E],
    asientos=((0, 120, 60), (252, 214, 30), (190, 18, 32)),
    estrella_a="vini", estrella_b="lamine",
    cracks=dict(vini=("VINI", 1.76), lamine=("LAMINE", 1.80)),
    **arma(
        golpe=golpe(N, ["Vinicius", "Lamine Yamal"], ["amarillo", "rojo"]),
        mapa=mapa(N),
        mundiales=(("bloques", dict(a=dict(copas=[_m("cinco") + .03 * i for i in range(5)], alegre=_m("cinco")),
                                    b=dict(copas=[_m("dos") + .03 * i for i in range(2)], alegre=_m("dos")), bote=_m("cinco"))),
                   [("BRASIL: 5", "amarillo", _m("cinco") - .04, _m("España") - .07), ("ESPAÑA: 2", "rojo", _m("España") - .04, _m("Juntos") - .07),
                    ("7 MUNDIALES", "amarillo", _m("siete") - .04, _m("más") - .07), ("MÁS QUE NADIE", "blanco", _m("más") - .04, None)]),
        final=(("dato2", dict(texto=[("2013", _f("2013"), .55), ("3-0", _f("Tres"), .6)], piel_a=(128, 84, 56), piel_b=(226, 180, 140))),
               [("COPA CONFEDERACIONES", "blanco", _f("2013") - .04, _f("Tres") - .07), ("GANÓ BRASIL", "amarillo", _f("Brasil") - .04, None)]),
        pareja=(("pareja2", dict(quienes=("vini", "lamine"), sale=(None, _p("Yamal") - .04), fiesta=_p("Yamal") + .1)),
                [("VINICIUS", "amarillo", _p("Vinicius") - .04, _p("Yamal") - .07), ("YAMAL", "rojo", _p("Yamal") - .04, None)]),
        cierre=cierre(N, "faltas", "¿QUIÉN LAS TIRA?"),
    ),
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
