"""300 «¿Y si Argentina y México fueran un solo país?» (plantilla video_unpais.py): México, a escala, baja al Atlántico y encaja frente a Argentina. Messi y Memo Ochoa.
Datos y fuentes, en la descripción del guion. Caricaturas (parodia), sin escudos ni logos. Guion y voz: guiones/300_argentina_mexico.yaml."""
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)
from .unpais_lote300 import *  # noqa: F403
from .video_unpais import main as _main
from .video_rioplata import ARGENTINA
from .video_up119 import CFG as _MX

N = "300"
OTRO = lleva(_MX["frontera"] + _MX["resto_a"], (-40.5, -37.0), 0.62)
_w = {e: Reloj(N, e) for e in ("mundiales", "copas", "pareja")}
_m, _c, _p = _w["mundiales"], _w["copas"], _w["pareja"]

CFG = dict(
    nombre_a="ARGENTINA", nombre_b="MÉXICO",
    lon0=-56.0, lat0=-38.0, k=0.1, vista=(-54.0, -38.0), cam_h=10.6, q_dx=-1.2,
    caja_mar=((-80.0, -58.0), (-22.0, -18.0)),
    poly_a=ARGENTINA, poly_b=OTRO, acerca_b=(-4.5, 0.0),
    centro_a=(-64.0, -35.0), centro_b=(-42.0, -37.0), bandera_en=(-50.0, -51.0),
    col_a=CELESTE, kit_a=KIT_AR,
    col_b=VERDE_M, kit_b=KIT_MX,
    bandera=([CELESTE, BLANCO, CELESTE], ("v", VERDE_M, BLANCO, ROJO_M)),
    hinchas=[CELESTE, BLANCO, VERDE_M, ROJO_M, CELESTE, VERDE_M],
    asientos=((117, 170, 219), (232, 232, 236), (0, 104, 71)),
    estrella_a="messi", estrella_b="ochoa",
    cracks=dict(messi=("MESSI", 1.70), ochoa=OCHOA), extras=dict(ochoa=[rizos_ochoa]),
    **arma(
        golpe=golpe(N, ["Messi", "Memo Ochoa"], ["blanco", "verde"]),
        mapa=mapa(N, "distancia"),
        mundiales=(("bloques", dict(a=dict(copas=[_m("tres") + .03 * i for i in range(3)], alegre=_m("tres")),
                                    b=dict(cero=_m("ninguno"), triste=_m("ninguno") + .04), bote=_m("tres"))),
                   [("ARGENTINA: 3", "blanco", _m("tres") - .04, _m("México") - .03), ("MÉXICO: 0", "verde", _m("México"), None)]),
        copas=(("bloques", dict(a=dict(cifra=("16", _c("dieciséis")), alegre=_c("dieciséis")),
                                b=dict(cifra=("13", _c("trece")), alegre=_c("trece")), bote=_c("dieciséis"))),
               [("16 COPAS AMÉRICA", "blanco", _c("dieciséis") - .04, _c("trece") - .07), ("13 COPAS ORO", "verde", _c("trece") - .04, _c("Veintinueve") - .07),
                ("¡29!", "amarillo", _c("Veintinueve") - .04, None)]),
        pareja=(("pareja2", dict(quienes=("messi", "ochoa"), sale=(None, _p("Ochoa") - .04), fiesta=_p("celebran"))),
                [("QATAR 2022", "blanco", _p("Qatar"), _p("Ochoa") - .07), ("GOL A OCHOA", "verde", _p("Ochoa") - .04, _p("Aquí") - .07),
                 ("¡JUNTOS!", "amarillo", _p("celebran") - .04, None)]),
        cierre=cierre(N, "capitán", "¿CAPITÁN?"),
    ),
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
