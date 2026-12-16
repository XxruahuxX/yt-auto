"""134 «¿Y si Brasil y Argentina fueran un solo país?» (plantilla video_unpais.py): dos figuras por país.

Datos (comprobados el 16-dic-2026): Mundiales Brasil 5 (1958, 62, 70, 94, 2002) y Argentina 3 (1978, 86, 2022);
Copas América Argentina 16 (la última, 2024) y Brasil 9; Neymar, máximo goleador de Brasil; Messi dejó la
selección en agosto de 2026 tras perder la final del Mundial 2026 con España. Caricaturas (parodia).
Guion y voz: guiones/134_brasil_argentina.yaml."""
from .video_rioplata import FRONTERA as _UY, RESTO_AR as _AR
from .video_up116 import BRASIL as _BR
from .video_unpais import main as _main

AMA, VERDE, AZU, CELESTE, BLANCO, NEGRO = (252, 214, 30), (0, 150, 64), (20, 60, 160), (120, 185, 235), \
    (245, 245, 250), (22, 22, 30)
KIT_BR = dict(kit=AMA, pantalon=AZU, medias=BLANCO, ribete=VERDE)
KIT_AR = dict(kit=CELESTE, pantalon=NEGRO, medias=BLANCO, ribete=BLANCO)

# frontera Argentina-Brasil (ríos Uruguay e Iguazú), de Uruguay a Paraguay
FRONTERA = _AR[:9]
RESTO_A = _BR[_BR.index((-58.2, -20.1)):] + _BR[:_BR.index((-53.4, -33.7)) + 1]          # Brasil
RESTO_B = _AR[9:] + _UY[:-1]                                                       # Argentina

CFG = dict(
    nombre_a="BRASIL", nombre_b="ARGENTINA",
    lon0=-57.0, lat0=-25.0, k=0.115, vista=(-57.0, -25.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((-80.0, -58.0), (-28.0, 9.0)),
    frontera=FRONTERA, resto_a=RESTO_A, resto_b=RESTO_B,
    centro_a=(-50.0, -10.0), centro_b=(-65.0, -36.0), bandera_en=(-47.0, -45.0),
    col_a=AMA, col_b=CELESTE, kit_a=KIT_BR, kit_b=KIT_AR,
    bandera=([VERDE, AMA, VERDE], [CELESTE, BLANCO, CELESTE]),
    hinchas=[AMA, VERDE, CELESTE, BLANCO, AMA, CELESTE],
    asientos=((0, 120, 60), (232, 232, 236), (120, 185, 235)),
    estrella_a="ney", estrella_b="messi",
    cuatro=["ney", "vini", "messi", "diego"],
    cracks=dict(ney=("NEYMAR", 1.75), vini=("VINI", 1.76), messi=("MESSI", 1.70), diego=("MARADONA", 1.65)),
    extras_gancho=(("10", "rizos", (48, 32, 20), (196, 140, 100)), ("10", "raya", (92, 58, 32), (238, 192, 158))),
    escenas=dict(
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.1)),
        mapa=("mapa", dict(hunde=0.63, oro=1.35, bandera=2.09)),
        mundiales=("bloques", dict(a=dict(copas=[0.61, 0.64, 0.67, 0.7, 0.73], alegre=0.65),
                                   b=dict(copas=[1.91, 1.94, 1.97], alegre=1.95), bote=0.61)),
        copas=("bloques", dict(a=dict(cifra=("9", 2.71), alegre=2.72), b=dict(cifra=("16", 1.57), alegre=1.6),
                               bote=1.57)),
        brasil=("pareja", dict(quienes=("ney", "vini"), sale=(0.79, 2.41), texto=("Nº1", 1.63))),
        argentina=("pareja", dict(quienes=("messi", "diego"), sale=(1.15, 1.89), fiesta=1.95, lado=-1)),
        cierre=("cierre4", dict(brazalete=2.91, yo=3.51)),
    ),
    rotulos={
        "golpe": [("NEYMAR + VINI", "amarillo", 0.0, 1.38), ("MESSI + MARADONA", "blanco", 1.41, 2.78),
                  ("¿EL MISMO EQUIPO?", "amarillo", 2.81, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.6, 1.33), ("UN PAÍS", "amarillo", 1.35, 2.05),
                 ("UNA SELECCIÓN", "amarillo", 2.09, None)],
        "mundiales": [("BRASIL: 5", "verde", 0.61, 1.5), ("ARGENTINA: 3", "blanco", 1.55, 2.55),
                      ("8 MUNDIALES", "amarillo", 2.59, 3.75), ("MÁS QUE NADIE", "amarillo", 3.79, None)],
        "copas": [("COPAS AMÉRICA", "amarillo", 0.3, 1.15), ("ARGENTINA: 16", "blanco", 1.17, 2.4),
                  ("BRASIL: 9", "verde", 2.45, None)],
        "brasil": [("NEYMAR", "amarillo", 0.79, 1.4), ("MÁXIMO GOLEADOR", "amarillo", 1.43, 2.38),
                   ("VINÍCIUS", "verde", 2.41, None)],
        "argentina": [("MESSI", "blanco", 1.15, 1.85), ("MARADONA", "blanco", 1.89, None)],
        "cierre": [("ETERNOS RIVALES", "amarillo", 0.5, 2.3), ("¿CAPITÁN?", "amarillo", 2.33, 3.48),
                   ("COMENTA", "blanco", 3.51, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
