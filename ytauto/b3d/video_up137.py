"""137 «¿Y si Inglaterra y Gales jugaran como una sola selección?» (plantilla video_unpais.py): dos figuras por país.

Datos (comprobados el 16-dic-2026): ya son el mismo país (Reino Unido) con selecciones distintas; Inglaterra campeona
del mundo en 1966; Gales semifinalista de la Eurocopa 2016; Kane, máximo goleador de Inglaterra; Bale (retirado en
2023), máximo goleador de Gales; Ramsey se retiró en abril de 2026, así que el actual es Brennan Johnson. Contornos
simplificados a mano. Caricaturas. Guion y voz: guiones/137_inglaterra_gales.yaml."""
from .video_unpais import main as _main

BLANCO, MARINO, ROJO_G, VERDE_G, ROJO_I = (246, 246, 250), (24, 30, 72), (200, 16, 46), (0, 150, 64), (206, 17, 36)
KIT_EN = dict(kit=BLANCO, pantalon=MARINO, medias=BLANCO, ribete=MARINO)
KIT_WA = dict(kit=ROJO_G, pantalon=ROJO_G, medias=ROJO_G, ribete=VERDE_G)

FRONTERA = [(-3.05, 53.25), (-2.95, 53.0), (-2.75, 52.95), (-3.15, 52.55), (-3.0, 52.3), (-3.1, 52.0), (-2.9, 51.85),
            (-2.65, 51.6)]
RESTO_A = [(-3.0, 51.2), (-3.8, 51.2), (-4.2, 51.1), (-4.6, 51.0), (-5.0, 50.6), (-5.7, 50.05), (-5.1, 49.97),
           (-4.2, 50.35), (-3.5, 50.35), (-3.0, 50.7), (-2.0, 50.6), (-1.3, 50.8), (-0.2, 50.8), (1.0, 50.95), (1.4, 51.35),
           (0.9, 51.5), (1.3, 51.9), (1.7, 52.6), (1.4, 52.95), (0.3, 53.0), (0.1, 53.5), (-0.2, 54.1), (-0.6, 54.5),
           (-1.3, 54.75), (-1.6, 55.6), (-2.05, 55.8), (-2.6, 55.6), (-3.0, 55.05), (-3.4, 54.9), (-3.6, 54.6),
           (-3.2, 54.1), (-2.9, 53.7), (-3.0, 53.4)]
RESTO_B = [(-3.2, 51.45), (-3.6, 51.4), (-4.0, 51.55), (-4.3, 51.65), (-4.9, 51.6), (-5.3, 51.75), (-5.1, 52.0),
           (-4.6, 52.15), (-4.1, 52.4), (-4.1, 52.9), (-4.6, 52.8), (-4.75, 52.8), (-4.3, 53.15), (-4.6, 53.3),
           (-4.3, 53.4), (-3.8, 53.3), (-3.3, 53.35)]

CFG = dict(
    nombre_a="INGLATERRA", nombre_b="GALES",
    lon0=-2.0, lat0=52.8, k=0.95, vista=(-1.9, 52.8), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-9.0, 48.5), (4.5, 57.5)),
    frontera=FRONTERA, resto_a=RESTO_A, resto_b=RESTO_B,
    centro_a=(-1.2, 52.6), centro_b=(-3.8, 52.3), bandera_en=(-1.2, 49.6),
    col_a=(236, 236, 240), col_b=ROJO_G, kit_a=KIT_EN, kit_b=KIT_WA,
    bandera=([BLANCO, ROJO_I, BLANCO], [BLANCO, VERDE_G]),
    hinchas=[BLANCO, ROJO_I, ROJO_G, VERDE_G, MARINO, BLANCO],
    asientos=((24, 30, 72), (232, 232, 236), (200, 16, 46)),
    estrella_a="kane", estrella_b="bale",
    cuatro=["beckham", "kane", "bale", "johnson"],
    cracks=dict(
        kane=("KANE", 1.88),
        beckham=dict(kit=BLANCO, num="7", pelo="raya", pelo_col=(214, 184, 120), piel=(244, 208, 180), ojos=(70, 100, 140),
                     pantalon=MARINO, medias=BLANCO, ribete=MARINO, alto=1.80),
        bale=dict(kit=ROJO_G, num="11", pelo="raya", pelo_col=(44, 30, 20), piel=(240, 204, 176), ojos=(70, 100, 130),
                  pantalon=ROJO_G, medias=ROJO_G, ribete=VERDE_G, alto=1.85),
        johnson=dict(kit=ROJO_G, num="9", pelo="rapado", pelo_col=(22, 16, 12), piel=(150, 100, 70), ojos=(40, 26, 16),
                     pantalon=ROJO_G, medias=ROJO_G, ribete=VERDE_G, alto=1.79),
    ),
    extras={"bale": [lambda p: __import__("ytauto.b3d.famosos", fromlist=["x"]).coleta_larga(p, (44, 30, 20))]},
    extras_gancho=(("9", "raya", (140, 100, 62), (250, 206, 178)), ("11", "raya", (44, 30, 20), (240, 204, 176))),
    escenas=dict(
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.0)),
        mapa=("mapa", dict(hunde=0.85, oro=1.65, bandera=2.47)),
        historia=("dato", dict(texto=[("UK", 1.61, 0.6)], abrazo=0.87)),
        mundiales=("bloques", dict(a=dict(copas=[1.53], alegre=1.55),
                                   b=dict(cifra=("1/2", 3.69), nota=("2016", 4.89), alegre=3.7), bote=1.53)),
        ingleses=("pareja", dict(quienes=("kane", "beckham"), sale=(None, 2.51), texto=("Nº1", 1.47))),
        galeses=("pareja", dict(quienes=("bale", "johnson"), sale=(None, 1.81), fiesta=1.85, lado=-1)),
        cierre=("cierre4", dict(brazalete=0.65, yo=1.27)),
    ),
    rotulos={
        "golpe": [("KANE + BECKHAM", "blanco", 0.0, 1.25), ("BALE + JOHNSON", "rojo", 1.29, 2.52),
                  ("¿EL MISMO EQUIPO?", "amarillo", 2.55, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.8, 1.62), ("UN PAÍS", "amarillo", 1.65, 2.44),
                 ("UNA SELECCIÓN", "amarillo", 2.47, None)],
        "historia": [("YA SON UN PAÍS", "blanco", 0.4, 1.58), ("REINO UNIDO", "amarillo", 1.61, 2.6),
                     ("PERO JUEGAN SEPARADOS", "blanco", 2.63, None)],
        "mundiales": [("INGLATERRA: MUNDIAL 1966", "blanco", 0.85, 2.85), ("GALES: SEMIS EURO 2016", "rojo", 2.91, None)],
        "ingleses": [("KANE", "blanco", 0.89, 1.44), ("MÁXIMO GOLEADOR", "amarillo", 1.47, 2.48),
                     ("BECKHAM", "blanco", 2.51, None)],
        "galeses": [("BALE", "rojo", 0.89, 1.78), ("BRENNAN JOHNSON", "rojo", 1.81, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.6, 1.24), ("COMENTA", "blanco", 1.27, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
