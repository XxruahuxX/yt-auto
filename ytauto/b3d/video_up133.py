"""133 «¿Y si Perú y Bolivia fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 15-dic-2026): Confederación Perú-Boliviana (1836-1839, Santa Cruz); Copas América: Perú 1939 y
1975, Bolivia 1963 (anfitriona). Leyendas: Cubillas y el Diablo Etcheverry (caricaturas). Contorno simplificado a
mano. Guion y voz: guiones/133_peru_bolivia.yaml."""
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  («dato2»: abrazo sin cabezas fundidas; planos de «bloques» abiertos, 23-dic)

ROJO_P, BLANCO, ROJO_B, AMA_B, VERDE_B = (217, 16, 35), (246, 246, 250), (213, 43, 30), (249, 228, 0), (0, 122, 51)
KIT_PE = dict(kit=BLANCO, pantalon=BLANCO, medias=BLANCO, ribete=ROJO_P)
KIT_BO = dict(kit=VERDE_B, pantalon=BLANCO, medias=VERDE_B, ribete=AMA_B)

CFG = dict(
    nombre_a="PERÚ", nombre_b="BOLIVIA",
    lon0=-69.5, lat0=-12.5, k=0.23, vista=(-69.5, -12.5), cam_h=10.0, q_dx=-1.6,
    caja_mar=((-84.0, -25.5), (-55.0, 1.5)),
    frontera=[(-69.57, -10.95), (-68.9, -11.8), (-68.7, -12.6), (-68.9, -13.4), (-69.05, -14.3), (-69.35, -14.9),
              (-69.2, -15.5), (-69.0, -16.25), (-69.5, -17.0), (-69.5, -17.5)],
    resto_a=[(-70.4, -18.35), (-71.4, -17.7), (-72.5, -16.8), (-74.0, -15.9), (-75.2, -15.0), (-76.2, -13.6),
             (-77.1, -12.1), (-78.0, -10.5), (-79.0, -8.5), (-79.9, -7.0), (-81.2, -5.9), (-81.3, -4.3), (-80.3, -3.4),
             (-80.0, -4.3), (-79.0, -4.9), (-78.4, -3.5), (-77.0, -2.8), (-75.6, -1.5), (-75.2, -0.1), (-73.6, -1.3),
             (-72.0, -2.4), (-70.0, -2.3), (-69.95, -4.2), (-73.2, -7.0), (-72.4, -9.4), (-70.6, -9.6), (-70.5, -11.0)],
    resto_b=[(-69.0, -18.9), (-68.4, -19.4), (-68.7, -20.4), (-68.2, -21.3), (-67.8, -22.8), (-67.2, -22.8),
             (-65.7, -22.1), (-64.3, -22.8), (-62.8, -22.0), (-61.7, -20.6), (-60.0, -19.3), (-59.1, -19.3),
             (-58.15, -20.15), (-57.6, -18.2), (-58.4, -16.3), (-60.2, -16.2), (-60.5, -13.8), (-61.9, -13.4),
             (-63.6, -12.4), (-65.3, -11.7), (-65.3, -10.3), (-66.6, -9.9), (-68.4, -11.0)],
    centro_a=(-75.0, -9.5), centro_b=(-64.5, -16.8), bandera_en=(-77.0, -20.0),
    col_a=ROJO_P, col_b=VERDE_B, kit_a=KIT_PE, kit_b=KIT_BO,
    bandera=(("v", ROJO_P, BLANCO, ROJO_P), [ROJO_B, AMA_B, VERDE_B]),
    hinchas=[ROJO_P, BLANCO, VERDE_B, AMA_B, ROJO_B, BLANCO],
    asientos=((217, 16, 35), (232, 232, 236), (0, 122, 51)),
    estrella_a="cubillas", estrella_b="diablo",
    cuatro=["guerrero", "cubillas", "diablo", "martins"],
    cracks=dict(
        cubillas=dict(kit=BLANCO, num="10", pelo="rizos", pelo_col=(24, 18, 14), piel=(170, 116, 80), ojos=(40, 26, 16),
                      pantalon=BLANCO, medias=BLANCO, ribete=ROJO_P, alto=1.72),
        guerrero=dict(kit=BLANCO, num="9", pelo="rapado", pelo_col=(24, 18, 14), piel=(176, 124, 90), ojos=(40, 26, 16),
                      pantalon=BLANCO, medias=BLANCO, ribete=ROJO_P, alto=1.85),
        martins=dict(kit=VERDE_B, num="9", pelo="rapado", pelo_col=(24, 18, 14), piel=(150, 104, 72), ojos=(40, 26, 16),
                     pantalon=BLANCO, medias=VERDE_B, ribete=AMA_B, alto=1.83),
        diablo=dict(kit=VERDE_B, num="10", pelo="raya", pelo_col=(30, 22, 16), piel=(196, 146, 104), ojos=(40, 26, 16),
                    pantalon=BLANCO, medias=VERDE_B, ribete=AMA_B, alto=1.73),
    ),
    extras_gancho=(("10", "rizos", (24, 18, 14), (170, 116, 80)), ("10", "raya", (30, 22, 16), (196, 146, 104))),
    escenas=dict(
        gancho=("gancho2", dict(q=1.87, corte=3.05, miedo=3.79, quienes=('guerrero', 'martins'))),   # gancho de pregunta (24-dic)
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.7)),
        mapa=("mapa", dict(hunde=0.57, oro=1.23, bandera=2.09)),
        historia=("dato2", dict(texto=[("1836", 3.11, 0.55), ("1839", 4.57, 0.55)], abrazo=1.31, antiguo=True)),
        copas=("bloques", dict(a=dict(copas=[1.89, 1.93], alegre=1.9),
                               b=dict(copas=[2.79], nota=("1963", 3.51), alegre=2.8), bote=1.89)),
        peruanos=("pareja", dict(quienes=("cubillas", "guerrero"), sale=(None, 2.05), texto=("Nº1", 3.09))),
        bolivianos=("pareja", dict(quienes=("diablo", "martins"), sale=(None, 2.15), texto=("Nº1", 3.29), lado=-1)),
        cierre=("cierre4", dict(brazalete=0.61, yo=1.21)),
    ),
    rotulos={
        "gancho": [("¿PERÚ + BOLIVIA?", "amarillo", 0.1, 3.0), ("DARÍA MIEDO", "rojo", 3.77, None)],
        "golpe": [("CUBILLAS + GUERRERO", "blanco", 0.0, 1.74), ("ETCHEVERRY + MARTINS", "verde", 1.77, 3.55),
                  ("¿EL MISMO EQUIPO?", "amarillo", 3.61, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.5, 1.2), ("UN PAÍS", "amarillo", 1.23, 2.05),
                 ("UNA SELECCIÓN", "amarillo", 2.09, None)],
        "historia": [("CONFEDERACIÓN", "amarillo", 1.3, 2.0), ("PERÚ-BOLIVIANA", "blanco", 2.05, 3.05),
                     ("1836-1839", "amarillo", 3.11, 3.9)],   # corto: en el primer plano taparía las caras
        "copas": [("PERÚ: 2", "rojo", 1.31, 2.35), ("BOLIVIA: 1", "verde", 2.39, 3.45), ("1963, EN CASA", "amarillo", 3.51, None)],
        "peruanos": [("CUBILLAS", "rojo", 0.91, 2.0), ("PAOLO GUERRERO", "rojo", 2.05, 3.05),
                     ("MÁXIMO GOLEADOR", "amarillo", 3.09, None)],
        "bolivianos": [("EL DIABLO ETCHEVERRY", "verde", 1.01, 2.1), ("MARCELO MARTINS", "verde", 2.15, 3.25),
                       ("MÁXIMO GOLEADOR", "amarillo", 3.29, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.55, 1.18), ("COMENTA", "blanco", 1.21, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
