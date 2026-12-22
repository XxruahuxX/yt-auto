"""124 «¿Y si Estados Unidos y Canadá fueran un solo país?» (plantilla video_unpais.py).

Datos (comprobados el 10-dic-2026): coorganizaron el Mundial 2026 con México; EE. UU. tercero en 1930; Canadá ganó
en 2026 su primera eliminatoria mundialista (a Sudáfrica). Mapa simplificado (sin Alaska ni islas árticas).
Guion y voz: guiones/124_estados_unidos_canada.yaml."""
from .video_unpais import main as _main

AZU, ROJ, BLA = (10, 40, 110), (190, 20, 40), (246, 246, 250)
KIT_USA = dict(kit=BLA, pantalon=AZU, medias=BLA, ribete=ROJ)
KIT_CAN = dict(kit=ROJ, pantalon=ROJ, medias=ROJ, ribete=BLA)

CFG = dict(
    nombre_a="EE. UU.", nombre_b="CANADÁ",
    lon0=-98.0, lat0=47.0, k=0.12, vista=(-98.0, 46.0), cam_h=10.0, q_dx=-1.6,
    caja_mar=((-150.0, 20.0), (-50.0, 74.0)),
    frontera=[(-123.2, 49.0), (-110.0, 49.0), (-95.2, 49.0), (-95.2, 49.4), (-89.6, 48.0), (-84.5, 46.5),
              (-82.4, 43.0), (-79.0, 43.3), (-76.5, 44.2), (-74.7, 45.0), (-71.5, 45.0), (-69.2, 47.4),
              (-67.8, 47.0), (-67.0, 45.0)],
    resto_a=[(-70.0, 43.7), (-70.6, 41.6), (-74.0, 40.6), (-75.5, 38.5), (-76.0, 36.8), (-75.6, 35.2), (-77.9, 33.9),
             (-81.0, 31.7), (-80.0, 26.8), (-80.4, 25.2), (-81.8, 26.1), (-82.8, 28.0), (-84.0, 30.0), (-86.5, 30.4),
             (-89.6, 30.2), (-90.0, 29.1), (-94.0, 29.6), (-97.2, 27.8), (-97.4, 25.9), (-99.5, 27.5), (-101.4, 29.8),
             (-104.5, 29.6), (-106.5, 31.8), (-111.0, 31.3), (-114.8, 32.5), (-117.1, 32.5), (-118.5, 34.0),
             (-120.6, 34.6), (-122.4, 37.8), (-124.0, 40.4), (-124.5, 42.8), (-124.0, 46.3), (-124.7, 48.4)],
    resto_b=[(-66.0, 45.2), (-64.0, 45.9), (-61.0, 45.6), (-60.0, 46.2), (-64.5, 48.9), (-66.5, 49.2), (-59.0, 50.2),
             (-56.0, 51.5), (-57.5, 54.5), (-61.5, 56.5), (-64.5, 60.3), (-69.5, 58.8), (-72.0, 61.0), (-78.0, 62.3),
             (-77.5, 58.0), (-76.5, 56.0), (-79.0, 54.5), (-79.5, 51.5), (-82.3, 52.9), (-85.0, 55.3), (-92.5, 57.0),
             (-94.5, 59.0), (-94.0, 61.5), (-90.0, 64.0), (-87.0, 66.5), (-95.0, 68.5), (-105.0, 68.5),
             (-115.0, 68.0), (-125.0, 69.5), (-135.0, 69.0), (-141.0, 69.6), (-141.0, 60.3), (-137.5, 59.0),
             (-135.0, 59.6), (-130.0, 55.9), (-130.5, 54.3), (-127.5, 51.5), (-125.0, 49.8)],
    centro_a=(-100.0, 39.0), centro_b=(-108.0, 57.0), bandera_en=(-126.0, 36.0),
    col_a=AZU, col_b=ROJ, kit_a=KIT_USA, kit_b=KIT_CAN,
    bandera=([ROJ, BLA, ROJ, BLA, ROJ], ("v", ROJ, BLA, ROJ)),
    hinchas=[ROJ, BLA, AZU, ROJ, BLA, AZU],
    asientos=((10, 40, 110), (232, 232, 236), (190, 20, 40)),
    estrella_a="pulisic", estrella_b="davies",
    cracks=dict(
        pulisic=dict(kit=BLA, num="10", pelo="raya", pelo_col=(110, 76, 46), piel=(244, 206, 180), ojos=(70, 60, 40),
                     pantalon=AZU, medias=BLA, ribete=ROJ, alto=1.77),
        davies=dict(kit=ROJ, num="19", pelo="rapado", pelo_col=(18, 12, 10), piel=(92, 60, 40), ojos=(30, 20, 14),
                    pantalon=ROJ, medias=ROJ, ribete=BLA, alto=1.83),
        jdavid=dict(kit=ROJ, num="20", pelo="rizos", pelo_col=(18, 12, 10), piel=(110, 72, 48), ojos=(30, 20, 14),
                    pantalon=ROJ, medias=ROJ, ribete=BLA, alto=1.75),
    ),
    extras_gancho=(("10", "raya", (110, 76, 46), (244, 206, 180)), ("8", "rapado", (18, 12, 10), (92, 60, 40))),
    escenas=dict(
        golpe=("golpe", dict(texto=('2026', 0.6))),
        gancho=("gancho", dict(a=0.41, b=1.23, q=1.91, corte=2.81, miedo=3.73)),
        mapa=("mapa", dict(hunde=0.53, oro=1.13, bandera=1.83)),
        historia=("dato", dict(texto=[("2026", 0.49, 0.6)], abrazo=1.85)),
        mundiales=("dato", dict(texto=[("3º", 1.13, 0.5), ("1930", 3.29, 0.6)])),
        canada=("estrella", dict(quien="jdavid", sale=0.41, texto=("2026", 0.99), fiesta=2.73, lado=-1)),
        pulisic=("estrella", dict(quien="a", sale=0.85, balon=True, fiesta=0.95)),
        davies=("estrella", dict(quien="b", sale=0.67, balon=True, fiesta=0.75, lado=-1)),
        cierre=("cierre", dict(brazalete=0.65, yo_a=1.25, yo_b=1.43)),
    ),
    rotulos={
        "golpe": [('MUNDIAL 2026', 'amarillo', 0.0, 0.95), ('¿EE. UU. + CANADÁ?', 'blanco', 0.97, None)],
        "gancho": [("¿EE. UU. + CANADÁ?", "amarillo", 0.41, 2.75), ("DARÍA MIEDO", "rojo", 3.7, None)],
        "mapa": [("SIN FRONTERA", "blanco", 0.53, 1.1), ("UN PAÍS", "amarillo", 1.13, 1.8),
                 ("UNA SELECCIÓN", "amarillo", 1.83, None)],
        "historia": [("MUNDIAL 2026", "amarillo", 0.49, 1.8), ("ORGANIZADO JUNTOS", "blanco", 1.85, None)],
        "mundiales": [("EE. UU.: 3º", "amarillo", 1.13, 3.2), ("MUNDIAL 1930", "blanco", 3.29, None)],
        "canada": [("CANADÁ", "blanco", 0.41, 0.95), ("2026", "amarillo", 0.99, 2.7),
                   ("¡1ª ELIMINATORIA GANADA!", "verde", 2.73, None)],
        "pulisic": [("PULISIC", "amarillo", 0.85, None)],
        "davies": [("ALPHONSO DAVIES", "amarillo", 0.67, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.6, 1.25), ("¿PULISIC O DAVIES?", "verde", 1.25, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
