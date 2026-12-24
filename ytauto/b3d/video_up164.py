"""164 «¿Y si Portugal y Francia fueran un solo país?» (plantilla video_unpais.py, sin cambiarla): Francia se desliza
sobre España hasta tocar Portugal («quitamos España de en medio»). Cristiano, Figo, Mbappé y Zidane.

Datos (comprobados el 22-dic-2026): Francia 2 Mundiales (1998, 2018); Portugal 0, pero campeón de la Eurocopa 2016
ganando la final a Francia (1-0 en la prórroga, Éder 109', Stade de France, 10-jul-2016); Cristiano, máximo
goleador de Portugal. Caricaturas (parodia), sin escudos ni logos.
Tiempos de la voz Orus (Whisper + 0,15 s), 23-dic-2026.
Guion y voz: guiones/164_portugal_francia.yaml."""
from .video_up135 import FRONTERA as _PIRINEOS, RESTO_B as _FR_RESTO
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»; planos suaves)

ROJ_P, VERDE_P, AZUL_F, BLANCO, ROJO_F = (200, 16, 46), (0, 102, 51), (22, 36, 92), (244, 244, 248), (206, 17, 38)
KIT_PT = dict(kit=ROJ_P, pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P)
KIT_FR = dict(kit=AZUL_F, pantalon=BLANCO, medias=ROJO_F, ribete=BLANCO)

PORTUGAL = [(-8.9, 41.9), (-8.2, 42.1), (-6.2, 41.9), (-6.9, 41.0), (-6.9, 40.2), (-7.0, 39.6), (-7.5, 39.6),
            (-7.0, 38.9), (-7.3, 38.2), (-7.5, 37.2), (-8.9, 37.0), (-8.8, 38.7), (-9.5, 38.8), (-8.9, 40.3)]
FRANCIA = _PIRINEOS + _FR_RESTO

CFG = dict(
    nombre_a="PORTUGAL", nombre_b="FRANCIA",
    lon0=-3.0, lat0=42.5, k=0.45, vista=(-4.6, 42.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-16.0, 33.0), (12.0, 53.0)),
    poly_a=PORTUGAL, poly_b=FRANCIA, acerca_b=(-7.2, -4.8),
    centro_a=(-8.0, 39.6), centro_b=(2.5, 46.8), bandera_en=(-12.0, 45.0),
    col_a=ROJ_P, col_b=AZUL_F, kit_a=KIT_PT, kit_b=KIT_FR,
    bandera=(("v", VERDE_P, ROJ_P, ROJ_P), ("v", AZUL_F, BLANCO, ROJO_F)),
    hinchas=[ROJ_P, VERDE_P, AZUL_F, BLANCO, ROJO_F, ROJ_P],
    asientos=((200, 16, 46), (232, 232, 236), (22, 36, 92)),
    estrella_a="cr7", estrella_b="mbappe",
    cuatro=["figo", "cr7", "mbappe", "zidane"],
    cracks=dict(cr7=("CR7", 1.87), mbappe=("MBAPPE", 1.78), zidane=("ZIDANE", 1.85),
                figo=dict(kit=ROJ_P, num="", pelo="raya", pelo_col=(52, 36, 24), piel=(226, 182, 146),
                          ojos=(70, 46, 26), pantalon=ROJ_P, medias=ROJ_P, ribete=VERDE_P, alto=1.80)),
    extras_gancho=(("7", "raya", (40, 28, 20), (226, 180, 140)), ("10", "rapado", (28, 20, 16), (118, 76, 50))),
    escenas=dict(
        gancho=("gancho2", dict(q=2.23, corte=3.33, miedo=4.05)),   # gancho de pregunta (24-dic)
        golpe=("golpe", dict(texto=("", 0.6), fiesta=3.47)),
        mapa=("mapa", dict(hunde=1.39, oro=3.45, bandera=4.21)),
        mundiales=("bloques", dict(a=dict(cero=2.55, triste=2.57, nota=("EURO", 3.87)),
                                   b=dict(copas=[1.05, 1.08], alegre=1.06), bote=1.05)),
        final=("dato2", dict(texto=[("2016", 1.75, 0.55), ("1-0", 3.95, 0.6)])),
        portugueses=("pareja2", dict(quienes=("cr7", "figo"), sale=(None, 3.63), texto=("Nº1", 2.45))),
        franceses=("pareja2", dict(quienes=("mbappe", "zidane"), sale=(None, 1.57), fiesta=2.31)),
        cierre=("cierre4", dict(brazalete=0.61, yo=1.21)),
    ),
    rotulos={
        "gancho": [("¿PORTUGAL + FRANCIA?", "amarillo", 0.1, 3.28), ("DARÍA MIEDO", "rojo", 4.03, None)],
        "golpe": [("CRISTIANO + FIGO", "rojo", 0.15, 1.7), ("MBAPPÉ + ZIDANE", "blanco", 1.75, 3.4),
                  ("¿EL MISMO EQUIPO?", "amarillo", 3.47, None)],
        "mapa": [("SIN ESPAÑA EN MEDIO", "blanco", 1.39, 2.55), ("¡ES BROMA! SOLO EN EL MAPA", "amarillo", 2.59, 3.4),
                 ("UN PAÍS", "amarillo", 3.45, 4.15), ("UNA SELECCIÓN", "amarillo", 4.21, None)],
        "mundiales": [("FRANCIA: 2", "blanco", 1.05, 2.5), ("PORTUGAL: 0", "rojo", 2.55, 3.8),
                      ("EURO 2016", "amarillo", 3.87, None)],
        "final": [("FINAL 2016", "amarillo", 1.75, 3.9), ("1-0 EN LA PRÓRROGA", "rojo", 3.95, None)],
        "portugueses": [("CRISTIANO", "rojo", 1.39, 2.4), ("MÁXIMO GOLEADOR", "amarillo", 2.45, 3.58),
                        ("FIGO", "rojo", 3.63, None)],
        "franceses": [("MBAPPÉ", "blanco", 0.77, 1.52), ("ZIDANE", "blanco", 1.57, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.61, 1.18), ("COMENTA", "blanco", 1.21, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
