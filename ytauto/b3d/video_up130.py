"""130 «¿Y si Chequia y Eslovaquia fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 14-dic-2026): Checoslovaquia hasta el 31-dic-1992; finales del Mundial perdidas en 1934 (Italia)
y 1962 (Brasil); Eurocopa 1976 (penalti de Panenka, final contra la RFA). Chequia jugó el Mundial 2026. Contorno
simplificado a mano. Guion y voz: guiones/130_chequia_eslovaquia.yaml."""
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  («dato2»: abrazo sin cabezas fundidas, 23-dic)

ROJO, AZUL, BLANCO = (215, 20, 26), (17, 69, 126), (244, 244, 248)
KIT_CZ = dict(kit=ROJO, pantalon=AZUL, medias=ROJO, ribete=BLANCO)
KIT_SK = dict(kit=AZUL, pantalon=BLANCO, medias=AZUL, ribete=ROJO)

CFG = dict(
    nombre_a="CHEQUIA", nombre_b="ESLOVAQUIA",
    lon0=17.3, lat0=49.3, k=0.9, vista=(17.3, 49.3), cam_h=10.0, q_dx=-1.6,
    caja_mar=((10.5, 46.5), (24.0, 52.2)),
    frontera=[(16.95, 48.62), (17.2, 48.88), (17.65, 48.87), (18.1, 49.05), (18.55, 49.5), (18.85, 49.52)],
    resto_a=[(18.6, 49.9), (17.9, 50.0), (17.6, 50.25), (16.9, 50.45), (16.3, 50.66), (15.4, 50.98), (14.8, 50.88),
             (14.3, 51.05), (13.5, 50.65), (12.5, 50.4), (12.1, 50.3), (12.4, 49.8), (12.9, 49.35), (13.8, 48.77),
             (14.7, 48.6), (15.0, 49.0), (16.1, 48.75)],
    resto_b=[(19.4, 49.6), (20.1, 49.2), (20.9, 49.35), (21.8, 49.4), (22.55, 49.08), (22.15, 48.4), (21.4, 48.55),
             (20.5, 48.55), (19.9, 48.2), (19.0, 48.1), (18.0, 47.85), (17.15, 48.0)],
    centro_a=(15.3, 49.8), centro_b=(19.7, 48.75), bandera_en=(17.3, 47.0),
    col_a=ROJO, col_b=AZUL, kit_a=KIT_CZ, kit_b=KIT_SK,
    bandera=([BLANCO, ROJO], [BLANCO, AZUL, ROJO]),
    hinchas=[ROJO, BLANCO, AZUL, ROJO, BLANCO, AZUL],
    asientos=((215, 20, 26), (232, 232, 236), (17, 69, 126)),
    estrella_a="schick", estrella_b="lobotka",
    cracks=dict(
        schick=dict(kit=ROJO, num="10", pelo="raya", pelo_col=(120, 84, 50), piel=(240, 200, 170), ojos=(70, 90, 110),
                    pantalon=AZUL, medias=ROJO, ribete=BLANCO, alto=1.91),
        lobotka=dict(kit=AZUL, num="22", pelo="rapado", pelo_col=(50, 36, 26), piel=(236, 196, 166),
                     ojos=(60, 44, 30), pantalon=BLANCO, medias=AZUL, ribete=ROJO, alto=1.70),
    ),
    extras_gancho=(("10", "raya", (120, 84, 50), (240, 200, 170)), ("22", "rapado", (50, 36, 26), (236, 196, 166))),
    escenas=dict(
        gancho=("gancho2", dict(q=2.51, corte=3.71, miedo=4.63)),   # gancho de pregunta (24-dic)
        golpe=("golpe", dict(texto=("2", 0.6))),
        mapa=("mapa", dict(hunde=0.57, oro=1.23, bandera=2.09)),
        historia=("dato2", dict(texto=[("1993", 2.21, 0.6)], abrazo=0.95, antiguo=True)),
        finales=("dato", dict(texto=[("1934", 0.81, 0.55), ("1962", 3.21, 0.55)], antiguo=True)),
        euro=("dato2", dict(texto=[("1976", 0.37, 0.6)], abrazo=2.29)),
        schick=("estrella", dict(quien="a", sale=0.75, balon=True, fiesta=0.8)),
        lobotka=("estrella", dict(quien="b", sale=0.95, balon=True, fiesta=1.0, lado=-1)),
        cierre=("cierre", dict(brazalete=0.61, yo_a=1.21, yo_b=1.4)),
    ),
    rotulos={
        "gancho": [("¿CHEQUIA + ESLOVAQUIA?", "amarillo", 0.1, 3.66), ("DARÍA MIEDO", "rojo", 4.61, None)],
        "golpe": [("2 FINALES DEL MUNDIAL", "amarillo", 0.0, 1.0), ("¿CHEQUIA + ESLOVAQUIA?", "blanco", 1.05, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.5, 1.2), ("UN PAÍS", "amarillo", 1.23, 2.05),
                 ("UNA SELECCIÓN", "amarillo", 2.09, None)],
        "historia": [("CHECOSLOVAQUIA", "amarillo", 0.95, 2.15), ("HASTA 1993", "blanco", 2.21, None)],
        "finales": [("FINAL 1934: ITALIA", "blanco", 0.8, 3.15), ("FINAL 1962: BRASIL", "amarillo", 3.21, None)],
        "euro": [("1976", "amarillo", 0.37, 2.25), ("CAMPEONA DE EUROPA", "amarillo", 2.29, 3.25),
                 ("PENALTI A LO PANENKA", "blanco", 3.29, None)],
        "schick": [("SCHICK", "rojo", 0.75, None)],
        "lobotka": [("LOBOTKA", "blanco", 0.95, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.55, 1.18), ("¿SCHICK O LOBOTKA?", "blanco", 1.21, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
