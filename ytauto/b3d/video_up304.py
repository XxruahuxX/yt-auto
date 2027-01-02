"""304 «¿Y si Portugal y México fueran un solo país?» (plantilla video_unpais.py): Portugal, agrandado, cruza el Atlántico y encaja junto a México. Cristiano y Hugo Sánchez.
Datos y fuentes, en la descripción del guion. Caricaturas (parodia), sin escudos ni logos. Guion y voz: guiones/304_portugal_mexico.yaml."""
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)
from .unpais_lote300 import *  # noqa: F403
from .video_unpais import main as _main
from .video_up116 import _PT
from .video_up119 import CFG as _MX

N = "304"
OTRO = lleva(_PT, (-76.0, 25.5), 2.3)
_m, _g, _p = (Reloj(N, e) for e in ("mundiales", "pichichis", "pareja"))

CFG = dict(
    nombre_a="MÉXICO", nombre_b="PORTUGAL",
    lon0=-94.0, lat0=23.0, k=0.17, vista=(-94.0, 21.5), cam_h=10.4, q_dx=-1.6,
    caja_mar=((-121.0, 6.0), (-64.0, 38.0)),
    poly_a=_MX["frontera"] + _MX["resto_a"], poly_b=OTRO, acerca_b=(-7.0, -1.0),
    centro_a=(-101.5, 23.5), centro_b=(-76.0, 25.5), bandera_en=(-91.5, 13.5),
    col_a=VERDE_M, kit_a=KIT_MX, col_b=ROJ_P, kit_b=KIT_PT,
    bandera=(("v", VERDE_M, BLANCO, ROJO_M), ("v", VERDE_P, ROJ_P, ROJ_P)),
    hinchas=[VERDE_M, BLANCO, ROJ_P, VERDE_P, ROJ_P, BLANCO],
    asientos=((0, 104, 71), (232, 232, 236), (200, 16, 46)),
    estrella_a="hugo", estrella_b="cr7",
    cracks=dict(hugo=HUGO, cr7=("CR7", 1.87)),
    **arma(
        golpe=golpe(N, ["Cristiano", "Hugo Sánchez"], ["rojo", "verde"]),
        mapa=mapa(N),
        mundiales=(("bloques", dict(a=dict(cero=_m("Cero", 1), triste=_m("Cero", 1) + .04), b=dict(cero=_m("Cero", 2), triste=_m("Cero", 2)), bote=99)),
                   [("¿MUNDIALES?", "blanco", _m("Portugal"), _m("Cero") - .07), ("0 Y 0", "rojo", _m("Cero") - .04, None)]),
        pichichis=(("bloques", dict(b=dict(cifra=("3", _g("tres")), alegre=_g("tres")), a=dict(cifra=("5", _g("cinco")), alegre=_g("cinco")),
                                    bote=_g("tres"))),
                   [("CRISTIANO: 3", "rojo", _g("Cristiano") - .04, _g("Hugo") - .07), ("HUGO: 5", "verde", _g("Hugo") - .04, _g("Ocho") - .07),
                    ("8 PICHICHIS", "amarillo", _g("Ocho") - .04, None)]),
        pareja=(("pareja2", dict(quienes=("cr7", "hugo"), sale=(None, None), fiesta=_p("doscientos"))),
                [("+200 GOLES", "amarillo", _p("doscientos") - .04, _p("Real") - .07), ("CON EL MADRID", "blanco", _p("Real") - .04, None)]),
        cierre=cierre(N, "penaltis", "¿QUIÉN LOS TIRA?"),
    ),
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
