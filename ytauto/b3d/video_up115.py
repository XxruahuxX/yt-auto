"""115 «¿Y si Colombia y Venezuela fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): Gran Colombia 1819-1831; Colombia 7 Mundiales (1962, 1990, 1994, 1998, 2014,
2018, 2026), Venezuela 0; 2014: cuartos de final y James máximo goleador (6); Rondón, máximo goleador de Venezuela.
Guion y voz: guiones/115_colombia_venezuela.yaml."""
from .video_unpais import main as _main

AMA, AZU, ROJ, VINO = (252, 209, 22), (20, 50, 140), (206, 17, 38), (128, 20, 42)
KIT_COL = dict(kit=AMA, pantalon=AZU, medias=ROJ, ribete=AZU)
KIT_VEN = dict(kit=VINO, pantalon=VINO, medias=VINO, ribete=(240, 190, 60))


def _barba(p):
    from .famosos import barba
    barba(p, (20, 14, 10), grosor=0.012, densa=False)


CFG = dict(
    nombre_a="COLOMBIA", nombre_b="VENEZUELA",
    lon0=-70.0, lat0=4.0, k=0.36, vista=(-69.3, 4.6), cam_h=10.8, q_dx=-2.0,
    caja_mar=((-80.5, -5.2), (-58.5, 14.0)),
    frontera=[(-71.3, 11.85), (-72.4, 11.1), (-72.9, 10.4), (-73.0, 9.2), (-72.4, 8.1), (-72.4, 7.4), (-71.0, 7.0),
              (-70.0, 6.95), (-69.4, 6.1), (-67.8, 6.2), (-67.5, 5.5), (-67.8, 4.5), (-67.3, 3.4), (-67.8, 2.8),
              (-67.2, 2.0), (-66.9, 1.2)],
    resto_a=[(-69.8, 1.1), (-69.4, -1.1), (-69.9, -4.2), (-70.7, -3.8), (-72.9, -2.4), (-73.6, -1.3), (-75.3, -0.1),
             (-77.0, 0.8), (-78.8, 1.4), (-77.6, 2.6), (-77.3, 4.0), (-77.4, 6.5), (-77.9, 7.2), (-77.3, 8.4),
             (-76.8, 8.0), (-75.6, 9.4), (-75.5, 10.5), (-74.8, 11.0), (-73.3, 11.3), (-72.2, 11.9), (-71.7, 12.45)],
    resto_b=[(-65.5, 0.8), (-64.0, 1.8), (-64.4, 3.9), (-62.8, 4.0), (-60.8, 4.6), (-60.7, 5.2), (-61.4, 5.9),
             (-60.0, 8.5), (-61.5, 9.9), (-62.5, 10.6), (-64.0, 10.5), (-65.0, 10.1), (-66.2, 10.6), (-68.2, 10.5),
             (-69.8, 11.4), (-70.2, 12.1), (-70.4, 11.6), (-71.4, 10.9)],
    centro_a=(-74.2, 4.2), centro_b=(-65.2, 7.0), bandera_en=(-63.0, 12.6),
    col_a=AMA, col_b=VINO, kit_a=KIT_COL, kit_b=KIT_VEN,
    bandera=([AMA, AMA, AZU, ROJ], [AMA, AZU, ROJ]),
    hinchas=[AMA, AZU, ROJ, VINO, AMA, (246, 246, 250)],
    asientos=((150, 30, 50), (232, 232, 236), (20, 50, 140)),
    estrella_a="diaz", estrella_b="rondon",
    cracks=dict(
        diaz=dict(kit=AMA, num="7", pelo="rizos", pelo_col=(16, 12, 10), piel=(128, 84, 56), ojos=(40, 26, 16),
                  pantalon=AZU, medias=ROJ, ribete=AZU, alto=1.80),
        rondon=dict(kit=VINO, num="23", pelo="rapado", pelo_col=(20, 14, 10), piel=(118, 78, 52), ojos=(40, 26, 16),
                    pantalon=VINO, medias=VINO, ribete=(240, 190, 60), alto=1.86),
        james=dict(kit=AMA, num="10", pelo="raya", pelo_col=(40, 26, 18), piel=(214, 160, 120), ojos=(50, 34, 20),
                   pantalon=AZU, medias=ROJ, ribete=AZU, alto=1.80),
    ),
    extras={"rondon": [_barba]},
    extras_gancho=(("9", "rapado", (30, 22, 16), (150, 100, 70)), ("10", "rizos", (24, 18, 14), (196, 146, 106))),
    escenas=dict(
        gancho=("gancho", dict(a=0.33, b=0.91, q=1.97, corte=3.1, miedo=4.23)),
        mapa=("mapa", dict(hunde=0.6, oro=1.17, bandera=1.89)),
        historia=("dato", dict(texto=[("1819", 1.33, 0.6)], abrazo=2.63)),
        mundiales=("bloques", dict(a=dict(cifra=("7", 1.57), alegre=1.6), b=dict(cero=2.61, triste=2.65), bote=1.6)),
        james=("estrella", dict(quien="james", sale=3.39, texto=("2014", 1.41), corona=3.69, fiesta=3.7)),
        diaz=("estrella", dict(quien="a", sale=0.91, balon=True, fiesta=1.05)),
        rondon=("estrella", dict(quien="b", sale=0.27, texto=("Nº1", 0.91), corona=True, fiesta=0.95, lado=-1)),
        cierre=("cierre", dict(brazalete=0.63, yo_a=1.17, yo_b=1.35)),
    ),
    rotulos={
        "gancho": [("¿COLOMBIA + VENEZUELA?", "amarillo", 0.33, 3.05), ("DARÍA MIEDO", "rojo", 4.2, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.55, 1.15), ("UN PAÍS", "amarillo", 1.17, 1.85),
                 ("UNA SELECCIÓN", "amarillo", 1.89, None)],
        "historia": [("HACE 200 AÑOS", "blanco", 1.1, 3.6), ("LA GRAN COLOMBIA", "amarillo", 3.65, None)],
        "mundiales": [("COLOMBIA: 7", "blanco", 1.5, 2.1), ("VENEZUELA: 0", "rojo", 2.13, None)],
        "james": [("2014: CUARTOS", "blanco", 1.4, 3.35), ("JAMES: MÁXIMO GOLEADOR", "amarillo", 3.39, None)],
        "diaz": [("LUIS DÍAZ", "amarillo", 0.9, None)],
        "rondon": [("RONDÓN", "blanco", 0.27, 0.9), ("MÁXIMO GOLEADOR", "amarillo", 0.91, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.6, 1.15), ("¿DÍAZ O RONDÓN?", "verde", 1.17, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
