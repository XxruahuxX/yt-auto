"""303 «¿Y si Argentina y Colombia fueran un solo país?» (plantilla video_unpais.py): Colombia, a escala, baja al Atlántico y encaja frente a Argentina. Messi y James.
Datos y fuentes, en la descripción del guion. Caricaturas (parodia), sin escudos ni logos. Guion y voz: guiones/303_argentina_colombia.yaml."""
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)
from .unpais_lote300 import *  # noqa: F403
from .video_unpais import main as _main
from .video_rioplata import ARGENTINA
from .video_up115 import CFG as _CO

N = "303"
OTRO = lleva(_CO["frontera"] + _CO["resto_a"], (-42.0, -37.0), 0.85)
_m, _f, _j = (Reloj(N, e) for e in ("mundiales", "final", "james"))

CFG = dict(
    nombre_a="ARGENTINA", nombre_b="COLOMBIA",
    lon0=-56.0, lat0=-38.0, k=0.1, vista=(-54.0, -38.0), cam_h=10.6, q_dx=-1.2,
    caja_mar=((-80.0, -58.0), (-22.0, -18.0)),
    poly_a=ARGENTINA, poly_b=OTRO, acerca_b=(-4.5, 0.0),
    centro_a=(-64.0, -35.0), centro_b=(-42.0, -37.0), bandera_en=(-50.0, -51.0),
    col_a=CELESTE, kit_a=KIT_AR,
    col_b=AMA, kit_b=KIT_CO,
    bandera=([CELESTE, BLANCO, CELESTE], [AMA, AMA, AZU, ROJ_C]),
    hinchas=[CELESTE, BLANCO, AMA, AZU, CELESTE, AMA],
    asientos=((117, 170, 219), (232, 232, 236), (252, 214, 30)),
    estrella_a="messi", estrella_b="james",
    cracks=dict(messi=("MESSI", 1.70), james=JAMES),
    **arma(
        golpe=golpe(N, ["Messi", "James"], ["blanco", "amarillo"]),
        mapa=mapa(N, "distancia"),
        mundiales=(("bloques", dict(a=dict(copas=[_m("tres") + .03 * i for i in range(3)], alegre=_m("tres")),
                                    b=dict(cero=_m("ninguno"), triste=_m("ninguno") + .04), bote=_m("tres"))),
                   [("ARGENTINA: 3", "blanco", _m("tres") - .04, _m("Colombia") - .07), ("COLOMBIA: 0", "amarillo", _m("Colombia") - .04, _m("todavía") - .07),
                    ("TODAVÍA...", "amarillo", _m("todavía") - .04, None)]),
        final=(("dato2", dict(texto=[("2024", _f("2024"), .55), ("1-0", _f("ganó"), .6)])),
               [("FINAL 2024", "blanco", _f("2024") - .04, _f("ganó") - .07), ("GANÓ ARGENTINA", "blanco", _f("ganó") - .04, None)]),
        james=(("estrella", dict(quien="b", sale=None, corona=_j("James"), fiesta=_j("James"), lado=-1)),
               [("¿EL MEJOR?", "blanco", _j("mejor") - .04, _j("James") - .07), ("JAMES", "amarillo", _j("James") - .04, None)]),
        cierre=cierre(N, "diez", "¿EL 10?"),
    ),
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
