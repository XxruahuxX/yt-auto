"""138 «¿Y si Egipto y Marruecos fueran un solo país?» (plantilla video_unpais.py): dos figuras por país.

Datos (comprobados el 16-dic-2026): Egipto 7 Copas de África (récord); Marruecos cuarta en el Mundial 2022 (primera
africana en semifinales); en 2026 Egipto ganó por fin un partido de Mundial y Salah es su máximo goleador en Mundiales.
No son vecinos: mapa de broma, Marruecos (sin el Sáhara Occidental) desplazado junto a Egipto. Caricaturas.
Guion y voz: guiones/138_egipto_marruecos.yaml."""
from .video_unpais import main as _main
from . import unpais_arreglos  # noqa: F401  (registra «dato2» y «pareja2»)

ROJO_E, BLANCO, NEGRO, ROJO_M, VERDE_M, ORO = (200, 20, 34), (245, 245, 248), (20, 20, 24), (193, 39, 45), \
    (0, 98, 51), (192, 150, 50)
KIT_EG = dict(kit=ROJO_E, pantalon=BLANCO, medias=NEGRO, ribete=BLANCO)
KIT_MA = dict(kit=ROJO_M, pantalon=VERDE_M, medias=ROJO_M, ribete=VERDE_M)

EGIPTO = [(25.0, 31.6), (27.5, 31.2), (29.9, 31.3), (32.3, 31.3), (34.2, 31.3), (34.9, 29.5), (34.3, 28.0),
          (33.0, 29.6), (32.6, 29.9), (33.6, 27.2), (35.0, 24.5), (36.9, 22.0), (31.3, 22.0), (25.0, 22.0)]
_MA = [(-5.9, 35.8), (-5.3, 35.9), (-4.4, 35.2), (-2.9, 35.3), (-2.2, 35.1), (-1.75, 34.75), (-1.7, 33.3),
       (-1.4, 32.7), (-2.9, 32.1), (-3.7, 31.7), (-3.6, 30.9), (-4.6, 30.3), (-5.6, 29.5), (-7.0, 29.4), (-8.7, 28.7),
       (-8.7, 27.7), (-13.2, 27.7), (-12.0, 28.2), (-10.2, 29.3), (-9.6, 30.4), (-9.8, 31.4), (-9.3, 32.6),
       (-8.5, 33.3), (-6.8, 34.1), (-6.3, 35.0)]
MARRUECOS = [(x + 25.0, y - 3.0) for x, y in _MA]

CFG = dict(
    nombre_a="EGIPTO", nombre_b="MARRUECOS",
    lon0=24.0, lat0=27.0, k=0.24, vista=(24.5, 27.0), cam_h=10.2, q_dx=-1.2,
    caja_mar=((8.0, 15.0), (40.0, 37.0)),
    poly_a=EGIPTO, poly_b=MARRUECOS, acerca_b=(1.3, 0.0),
    centro_a=(30.0, 26.5), centro_b=(18.5, 28.8), bandera_en=(24.5, 18.3),
    col_a=ROJO_E, col_b=VERDE_M, kit_a=KIT_EG, kit_b=KIT_MA,
    bandera=([ROJO_E, BLANCO, NEGRO], [ROJO_M, VERDE_M, ROJO_M]),
    hinchas=[ROJO_E, BLANCO, NEGRO, ROJO_M, VERDE_M, BLANCO],
    asientos=((200, 20, 34), (232, 232, 236), (0, 98, 51)),
    estrella_a="salah", estrella_b="hakimi",
    cuatro=["aboutrika", "salah", "hakimi", "bono"],
    cracks=dict(
        salah=("SALAH", 1.75),
        aboutrika=dict(kit=ROJO_E, num="22", pelo="rapado", pelo_col=(30, 22, 16), piel=(190, 136, 96), ojos=(40, 26, 16),
                       pantalon=BLANCO, medias=NEGRO, ribete=BLANCO, alto=1.80),
        hakimi=dict(kit=ROJO_M, num="2", pelo="rizos", pelo_col=(20, 14, 10), piel=(176, 124, 90), ojos=(40, 26, 16),
                    pantalon=VERDE_M, medias=ROJO_M, ribete=VERDE_M, alto=1.81),
        bono=dict(kit=(40, 44, 52), num="1", pelo="rapado", pelo_col=(22, 16, 12), piel=(186, 134, 96), ojos=(40, 26, 16),
                  pantalon=(40, 44, 52), medias=(40, 44, 52), ribete=VERDE_M, guantes=True, alto=1.92),
    ),
    extras={"aboutrika": [lambda p: __import__("ytauto.b3d.famosos", fromlist=["x"]).barba(p, (40, 30, 22), grosor=0.014,
                                                                                           densa=False)],
            "bono": [lambda p: __import__("ytauto.b3d.famosos", fromlist=["x"]).barba(p, (24, 18, 12), densa=True)]},
    extras_gancho=(("10", "rizos", (22, 16, 12), (176, 120, 84)), ("2", "rizos", (20, 14, 10), (176, 124, 90))),
    escenas=dict(
        golpe=("golpe", dict(texto=("", 0.6), fiesta=2.6)),
        mapa=("mapa", dict(hunde=0.6, oro=1.65, bandera=2.61)),
        copas=("bloques", dict(a=dict(cifra=("7", 0.63), alegre=0.65), b=dict(), bote=0.63)),
        mundial=("estrella", dict(quien="hakimi", sale=None, texto=("4º", 0.79), fiesta=3.8, lado=-1)),
        egipcios=("pareja2", dict(quienes=("salah", "aboutrika"), sale=(None, 2.27))),
        marroquies=("pareja2", dict(quienes=("hakimi", "bono"), sale=(None, 1.55), fiesta=1.6, lado=-1)),
        cierre=("cierre4", dict(brazalete=0.61, yo=1.21)),
    ),
    rotulos={
        "golpe": [("SALAH + ABOUTRIKA", "rojo", 0.0, 1.75), ("HAKIMI + BONO", "verde", 1.79, 3.0),
                  ("¿EL MISMO EQUIPO?", "amarillo", 3.03, None)],
        "mapa": [("NORTE DE ÁFRICA", "blanco", 0.55, 1.62), ("UN PAÍS", "amarillo", 1.65, 2.58),
                 ("UNA SELECCIÓN", "amarillo", 2.61, None)],
        "copas": [("EGIPTO: 7 COPAS DE ÁFRICA", "rojo", 0.63, 1.92), ("MÁS QUE NADIE", "amarillo", 1.95, None)],
        "mundial": [("MARRUECOS", "verde", 0.2, 0.75), ("4º EN EL MUNDIAL 2022", "amarillo", 0.79, 2.7),
                    ("1ª AFRICANA EN SEMIS", "amarillo", 2.73, None)],
        "egipcios": [("SALAH", "rojo", 0.89, 2.24), ("ABOUTRIKA", "rojo", 2.27, None)],
        "marroquies": [("HAKIMI", "verde", 0.91, 1.52), ("BONO", "verde", 1.55, None)],
        "cierre": [("¿CAPITÁN?", "amarillo", 0.55, 1.18), ("COMENTA", "blanco", 1.21, None)],
    },
)


def main():
    _main(CFG)


if __name__ == "__main__":
    main()
