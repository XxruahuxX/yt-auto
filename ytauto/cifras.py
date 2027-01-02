"""Cifras que se dicen en una frase, para comparar lo que dice la voz con lo que pone el guion.

    cifras("Inglaterra, quince. El Madrid... ¡quince!")  -> [15, 15]
    cifras("Inglaterra, 15. El Madrid, 11.")             -> [15, 11]

«Un», «uno» y «una» no cuentan: casi siempre son artículos."""
import re
import unicodedata

VALE = {p: i for i, p in enumerate("cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis "
                                   "diecisiete dieciocho diecinueve veinte veintiun veintidos veintitres veinticuatro veinticinco "
                                   "veintiseis veintisiete veintiocho veintinueve treinta".split())}
VALE |= {p: 10 * i for i, p in enumerate("cuarenta cincuenta sesenta setenta ochenta noventa".split(), 4)}
VALE |= {"uno": 1, "una": 1, "veintiuno": 21, "veintiuna": 21, "cien": 100, "ciento": 100, "quinientos": 500, "setecientos": 700, "novecientos": 900}
VALE |= {p + "cientos": 100 * i for p, i in (("dos", 2), ("tres", 3), ("cuatro", 4), ("seis", 6), ("ocho", 8))}
VALE |= {p[:-2] + "as": v for p, v in list(VALE.items()) if p.endswith("cientos") or p == "quinientos"}


def cifras(frase: str) -> list[int]:
    t = unicodedata.normalize("NFD", frase.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"(\d)[.,](?=\d{3}\b)", r"\1", t)                 # 1.283 -> 1283
    fuera: list[int] = []
    n: int | None = None                                         # el número que se está formando
    y = False
    for p in re.findall(r"\d+|[a-z]+|[.,;:!?]", t):
        v = int(p) if p.isdigit() else VALE.get(p)
        if p == "y" and n is not None and n % 100 in range(30, 100, 10):
            y = True
            continue
        if p == "mil":
            n, y = (n or 1) * 1000, False
            continue
        sigue = v is not None and n is not None and not p.isdigit() and (
            (y and v < 10) or (not y and v < 100 <= n and n % 100 == 0) or (not y and v < 1000 <= n and n % 1000 == 0))
        if sigue:
            n += v
        else:
            if n is not None:
                fuera.append(n)
            n = v
        y = False
    return [x for x in fuera + ([n] if n is not None else []) if x != 1]


def no_casan(guion: str, oido: str) -> str:
    """Vacío si la voz dice las mismas cifras que el guion; si no, las dos listas. Junta las cifras porque el transcriptor a veces
    pega dos («2011 2012» -> «20112012»)."""
    a, b = cifras(guion), cifras(oido)
    return "" if "".join(map(str, a)) == "".join(map(str, b)) else f"el guion dice {a} y se oye {b}"
