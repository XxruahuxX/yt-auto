"""Render en la nube (GitHub Actions): el vídeo sale entero sin que el PC esté encendido.

    python -m ytauto.nube pedir guiones/134_brasil_argentina.yaml video_up134   -> crea y sube la rama render/134
    python -m ytauto.nube repetir 134 v2                                         -> lo rehace con el motor de ahora, desde la rama actual
    python -m ytauto.nube estrenar guiones/155_x.yaml video_x v2                 -> como pedir, desde la rama actual (sin rama render/155)
    python -m ytauto.nube completar 230 v2 EJECUCIÓN[,OTRA]                      -> si una parte se cortó: rehace solo lo que falta y monta
    python -m ytauto.nube completar 230 v3 EJECUCIÓN gancho cierre:40-95,120-140 -> rehace esa escena y esos fotogramas; el resto, de EJECUCIÓN
    python -m ytauto.nube completar 232 v3 EJECUCIÓN voz raro:30-54              -> además, rehace las escenas cuya frase se ha regrabado
    python -m ytauto.nube bajar 134 [CARPETA]                                    -> descarga el vídeo terminado (134-v2 si es repetido)

`pedir` necesita que la voz Orus del guion ya esté en la caché (python -m ytauto.tts_gemini guiones/X.yaml):
copia esos audios a la rama para que el montaje use exactamente la misma voz. En la nube no hay ninguna clave.
El flujo .github/workflows/render.yml reparte los fotogramas entre varias máquinas, monta el vídeo y lo deja en
una publicación en borrador (solo la ven los colaboradores del repositorio) llamada render-<nº>.

Los demás comandos (plan, trozo, montar) los usa el propio flujo.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import yaml

from .fps3d import SALIDA, fotogramas

MAQUINAS = 18                   # partes en que se divide; en la prueba del 22-dic GitHub dio 8 máquinas a la vez
MAX_PARTE = 45                  # fotogramas por parte: a 1080x1920 cada uno tarda entre 40 y 150 s, y a las 4 h GitHub corta
ANCHO, ALTO = 1080, 1920        # nativo: hasta el 29-dic-2026 se hacía a 720x1280 y 24 por segundo
MUESTRAS = 16                   # a 1080 hay 2,25 veces más píxeles: con el filtro de ruido, 16 bastan
PEDIDO = Path("nube/pedido.json")
VOCES = Path("nube/voces")
RAIZ = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------ cuentas (sin Blender ni red)
def numero(guion: str | Path) -> str:
    m = re.match(r"(\d+)", Path(guion).name)
    if not m:
        raise ValueError(f"El guion no empieza por un número: {guion}")
    return m.group(1)


def duracion(voz: float, escena: dict) -> float:
    """La misma cuenta que shorts.render() en los guiones karaoke."""
    return voz + escena.get("pause", 0.05) + 0.15


def trozos(escenas: list[dict], maquinas: int = MAQUINAS) -> list[dict]:
    """Reparte los fotogramas en bloques parecidos, sin mezclar escenas en un mismo bloque."""
    total = sum(e["n"] for e in escenas)
    maquinas = max(maquinas, sum(-(-e["n"] // MAX_PARTE) for e in escenas))
    partes = {e["anim"]: 1 for e in escenas}
    for _ in range(maquinas - len(escenas)):          # la siguiente máquina va a la escena con el bloque más largo
        peor = max(escenas, key=lambda e: e["n"] / partes[e["anim"]])
        if peor["n"] / partes[peor["anim"]] <= 12:
            break
        partes[peor["anim"]] += 1
    out = []
    for e in escenas:
        k, n = partes[e["anim"]], e["n"]
        for i in range(k):
            a, b = n * i // k + 1, n * (i + 1) // k
            out.append(dict(escena=e["anim"].removeprefix("x_3d_"), dur=e["dur"], desde=a, hasta=b))
    assert sum(t["hasta"] - t["desde"] + 1 for t in out) == total
    return out


def elegidos(solo, escenas: list[dict]) -> set[tuple[str, int]]:
    """Qué fotogramas piden «gancho» (la escena entera) o «gancho:1-40,90-120» (solo esos)."""
    n, out = {e["anim"].removeprefix("x_3d_"): e["n"] for e in escenas}, set()
    for s in solo:
        nom, _, tramos = s.partition(":")
        if nom not in n:
            raise ValueError(f"No hay ninguna escena «{nom}»: {', '.join(n)}")
        for tramo in tramos.split(",") if tramos else [f"1-{n[nom]}"]:
            a, b = (int(x) for x in tramo.split("-"))
            if not 1 <= a <= b <= n[nom]:
                raise ValueError(f"{nom} tiene {n[nom]} fotogramas: {tramo} no vale")
            out |= {(nom, f) for f in range(a, b + 1)}
    return out


def faltan(carpeta: Path, escenas: list[dict]) -> list[str]:
    """Fotogramas que faltan: sin esto, el montaje pondría un fondo vacío sin avisar."""
    return [f"{e['anim']}/f_{f:04d}.png" for e in escenas for f in range(1, e["n"] + 1)
            if not (carpeta / e["anim"] / f"f_{f:04d}.png").exists()]


# ------------------------------------------------------------------ pedir / bajar (PC o hilo)
def _git(*a: str, cwd: str | Path = RAIZ) -> str:
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def preparar(guion: str, modulo: str, destino: Path, ancho: int = ANCHO, alto: int = ALTO,
             fotogramas_de: str = "", fps: int = SALIDA, muestras: int = MUESTRAS) -> dict:
    """Escribe el pedido y las voces dentro de `destino` (una copia del repositorio)."""
    from . import tts_gemini
    spec = yaml.safe_load((RAIZ / guion).read_text(encoding="utf-8"))
    escenas, voces = [], []
    for sc in spec["scenes"]:                      # al cambiar esto, mira también `completar … voz`
        if not str(sc.get("anim", "")).startswith("x_3d_"):
            raise ValueError(f"Escena sin animación 3D: {sc.get('anim')}")
        voz = tts_gemini.cached(sc.get("say") or sc["text"], spec.get("voice_style"), spec.get("voice"))
        if voz is None:
            raise RuntimeError(f"Falta la voz Orus de «{(sc.get('say') or sc['text'])[:50]}». "
                               f"Antes: python -m ytauto.tts_gemini {guion}")
        d = round(duracion(tts_gemini._dur(voz), sc), 3)
        escenas.append(dict(anim=sc["anim"], dur=d, n=fotogramas(d, fps)))
        voces.append(voz)
    pedido = dict(guion=Path(guion).as_posix(), modulo=modulo, ancho=ancho, alto=alto, fps=fps, muestras=muestras, escenas=escenas,
                  pedido_en=datetime.now(timezone.utc).isoformat(timespec="seconds"))    # repetir un pedido lo relanza
    if fotogramas_de:
        pedido["fotogramas_de"] = str(int(fotogramas_de))
    (destino / VOCES).mkdir(parents=True, exist_ok=True)
    for v in voces:
        shutil.copyfile(v, destino / VOCES / v.name)
    (destino / PEDIDO).write_text(json.dumps(pedido, ensure_ascii=False, indent=1), encoding="utf-8")
    return pedido


def pedir(guion: str, modulo: str, fotogramas_de: str = "") -> str:
    """Sube la rama render/<nº> con el último commit, el pedido y las voces. No toca la rama de trabajo.
    fotogramas_de: número de una ejecución anterior; reutiliza sus fotogramas y solo repite el montaje."""
    if _git("status", "--porcelain", "--", "ytauto", guion):
        raise RuntimeError("Hay cambios sin guardar en ytauto/ o en el guion: haz commit antes de pedir el render.")
    rama = f"render/{numero(guion)}"
    with tempfile.TemporaryDirectory() as tmp:
        copia = Path(tmp) / "copia"
        _git("worktree", "add", "--detach", str(copia), "HEAD")
        try:
            p = preparar(guion, modulo, copia, fotogramas_de=fotogramas_de)
            _git("add", "-f", "nube", cwd=copia)
            _git("commit", "-m", f"Render en la nube: {Path(guion).stem}", cwd=copia)
            _git("push", "--force", "origin", f"HEAD:refs/heads/{rama}", cwd=copia)
        finally:
            _git("worktree", "remove", "--force", str(copia))
    print(f"{rama} en marcha: {len(p['escenas'])} escenas, {sum(e['n'] for e in p['escenas'])} fotogramas")
    return rama


def repetir(num: str, version: str = "v2", fotogramas_de: str = "") -> dict:
    """Rehace un vídeo ya montado con el motor de ahora: mismas voces y duraciones que su pedido anterior (rama render/<nº>),
    a 1080x1920 y 30 por segundo. Deja un commit en la rama actual y la sube; el resultado es render-<nº>-<versión>,
    así que el borrador anterior se conserva. fotogramas_de: ejecución que ya tiene los fotogramas; solo se repite el montaje."""
    if _git("status", "--porcelain", "--", "ytauto", "guiones", ".github"):
        raise RuntimeError("Hay cambios sin guardar: haz commit antes de pedir el render.")
    rama = _git("rev-parse", "--abbrev-ref", "HEAD")
    antes = json.loads(_git("show", f"origin/render/{num}:nube/pedido.json"))
    escenas = [dict(anim=e["anim"], dur=e["dur"], n=fotogramas(e["dur"])) for e in antes["escenas"]]
    p = dict(guion=antes["guion"], modulo=antes["modulo"], version=version, ancho=ANCHO, alto=ALTO, fps=SALIDA, muestras=MUESTRAS,
             escenas=escenas, pedido_en=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if fotogramas_de:
        p["fotogramas_de"] = fotogramas_de
    if (RAIZ / "nube").exists():
        _git("rm", "-r", "-q", "-f", "--ignore-unmatch", "nube")
    _git("checkout", f"origin/render/{num}", "--", "nube/voces")
    (RAIZ / PEDIDO).write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    _git("add", "-f", "nube")
    _git("commit", "-m", f"Render en la nube: {Path(p['guion']).stem} ({version})")
    _git("push", "-u", "origin", rama)
    print(f"{num}-{version} en marcha: {len(escenas)} escenas, {sum(e['n'] for e in escenas)} fotogramas")
    return p


def regrabadas(p: dict, sha: str, destino: Path) -> tuple[dict, list[str]]:
    """El mismo pedido con las voces y duraciones de ahora (quedan en `destino`), y las escenas cuya frase se ha vuelto a grabar."""
    from . import tts_gemini
    q = preparar(p["guion"], p["modulo"], destino, p["ancho"], p["alto"], fps=p["fps"], muestras=p["muestras"])
    antes = {Path(x).name for x in _git("ls-tree", "-r", "--name-only", sha, "--", str(VOCES)).split()}
    spec = yaml.safe_load((RAIZ / p["guion"]).read_text(encoding="utf-8"))
    voz = {sc["anim"]: tts_gemini.cached(sc.get("say") or sc["text"], spec.get("voice_style"), spec.get("voice")).name for sc in spec["scenes"]}
    return q, [e["anim"].removeprefix("x_3d_") for e in q["escenas"] if voz[e["anim"]] not in antes]


def completar(num: str, version: str, runs: str, *solo: str) -> list[dict]:
    """Un render que se quedó a medias: rehace solo los fotogramas que no guardaron las ejecuciones `runs` (una o varias, con comas;
    sus partes duran un día) y monta con los de todas. Mismo pedido, en un commit nuevo de la rama actual. solo: escenas enteras o
    tramos que se rehacen, como «cierre:40-95» (el resto tiene que acabar en `runs` antes que esto): para cambiar unas cámaras sin
    repetir el vídeo. «voz»: se ha vuelto a grabar alguna frase; esas escenas se rehacen enteras, con su duración nueva, y las demás
    se aprovechan. Si no falta ninguno, solo se repite el montaje."""
    if _git("status", "--porcelain", "--", "ytauto", "guiones", ".github"):
        raise RuntimeError("Hay cambios sin guardar: haz commit antes de pedir el render.")
    repo = "/".join(_git("remote", "get-url", "origin").removesuffix(".git").split("/")[-2:])
    ids = runs.split(",")
    api = lambda r: json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/actions/runs/{r}"], text=True))      # noqa: E731
    sha = api(ids[0])["head_sha"]
    p = json.loads(_git("show", f"{sha}:nube/pedido.json"))
    if numero(p["guion"]) != str(num):
        raise RuntimeError(f"La ejecución {ids[0]} es del {numero(p['guion'])}, no del {num}.")
    voces = Path(tempfile.mkdtemp())
    if "voz" in solo:
        p, otras = regrabadas(p, sha, voces)
        solo = [x for x in solo if x != "voz"] + otras
        print("frases nuevas en:", ", ".join(otras) or "ninguna")
    hechas = set()
    for r in ids:
        guardadas = {a["name"] for a in api(f"{r}/artifacts?per_page=100")["artifacts"] if not a["expired"]}
        for t in api(f"{r}/jobs?per_page=100")["jobs"]:
            m = re.match(r"(\S+) (\d+)-(\d+)$", t["name"])         # las que siguen en marcha acabarán antes que las que se piden ahora
            if m and (f"f-{m[1]}-{m[2]}" in guardadas or t["status"] == "in_progress"):
                hechas |= {(m[1], f) for f in range(int(m[2]), int(m[3]) + 1)}
    ts, nombres = [], [e["anim"].removeprefix("x_3d_") for e in p["escenas"]]
    pedidos = elegidos(solo, p["escenas"])
    huecos = [[f for f in range(1, e["n"] + 1) if ((nom, f) in pedidos if solo else (nom, f) not in hechas)] for nom, e in zip(nombres, p["escenas"])]
    parte = min(MAX_PARTE, max(12, -(-sum(map(len, huecos)) // MAQUINAS)))      # si falta poco, trozos cortos: acaba antes
    for nom, e, faltan_ in zip(nombres, p["escenas"], huecos):
        while faltan_:                                       # tramos seguidos
            k, tope = 1, -(-len(faltan_) // -(-len(faltan_) // parte))
            while k < min(len(faltan_), tope) and faltan_[k] == faltan_[0] + k:
                k += 1
            ts.append(dict(escena=nom, dur=e["dur"], desde=faltan_[0], hasta=faltan_[k - 1]))
            faltan_ = faltan_[k:]
    rama = _git("rev-parse", "--abbrev-ref", "HEAD")
    p.update(version=version, fotogramas_de=" ".join(ids), partes=ts, pedido_en=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if (RAIZ / "nube").exists():
        _git("rm", "-r", "-q", "-f", "--ignore-unmatch", "nube")
    if (voces / VOCES).exists():
        shutil.copytree(voces / VOCES, RAIZ / VOCES, dirs_exist_ok=True)
    else:
        _git("checkout", sha, "--", "nube/voces")
    (RAIZ / PEDIDO).write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    _git("add", "-f", "nube")
    _git("commit", "-m", f"Render en la nube: {Path(p['guion']).stem} ({version}, lo que faltaba)")
    _git("push", "-u", "origin", rama)
    print(f"{num}-{version} en marcha: {len(ts)} partes, {sum(t['hasta'] - t['desde'] + 1 for t in ts)} fotogramas; el resto, de {runs}")
    return ts


def estrenar(guion: str, modulo: str, version: str = "v2") -> dict:
    """Como pedir, pero el pedido va en un commit de la rama actual: para un guion que no tiene rama render/<nº>.
    La voz Orus de todas sus frases tiene que estar en la caché."""
    if _git("status", "--porcelain", "--", "ytauto", "guiones", ".github"):
        raise RuntimeError("Hay cambios sin guardar: haz commit antes de pedir el render.")
    with tempfile.TemporaryDirectory() as tmp:                      # primero aparte: si falta una voz, no se toca nada
        p = dict(preparar(guion, modulo, Path(tmp)), version=version)
        if (RAIZ / "nube").exists():
            _git("rm", "-r", "-q", "-f", "--ignore-unmatch", "nube")
        shutil.copytree(Path(tmp) / "nube", RAIZ / "nube", dirs_exist_ok=True)
    (RAIZ / PEDIDO).write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    _git("add", "-f", "nube")
    _git("commit", "-m", f"Render en la nube: {Path(guion).stem} ({version})")
    _git("push", "-u", "origin", _git("rev-parse", "--abbrev-ref", "HEAD"))
    print(f"{numero(guion)}-{version} en marcha: {len(p['escenas'])} escenas, {sum(e['n'] for e in p['escenas'])} fotogramas")
    return p


def bajar(num: str, carpeta: str = "videos") -> Path:
    repo = re.sub(r"^.*github\.com[:/]|\.git$", "", _git("remote", "get-url", "origin"))
    repo = "/".join(repo.split("/")[-2:])
    lista = json.loads(subprocess.run(["gh", "api", f"repos/{repo}/releases?per_page=100"], check=True,
                                      capture_output=True, text=True).stdout)
    rel = next((r for r in lista if r["tag_name"] == f"render-{num}"), None)
    if rel is None:
        raise RuntimeError(f"El vídeo {num} todavía no está terminado (no existe render-{num}).")
    a = next(x for x in rel["assets"] if x["name"].endswith(".mp4"))
    out = Path(carpeta) / a["name"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as f:
        subprocess.run(["gh", "api", "-H", "Accept: application/octet-stream",
                        f"repos/{repo}/releases/assets/{a['id']}"], check=True, stdout=f)
    if out.stat().st_size != a["size"]:
        raise RuntimeError(f"Descarga incompleta: {out.stat().st_size} de {a['size']} bytes")
    print(out)
    return out


# ------------------------------------------------------------------ lo que ejecuta GitHub Actions
def _pedido() -> dict:
    return json.loads(PEDIDO.read_text(encoding="utf-8"))


def plan() -> None:
    if not PEDIDO.exists():         # el push borra el pedido: nada que hacer
        print("num=")
        return
    p = _pedido()
    ts = p.get("partes") or ([] if p.get("fotogramas_de") else trozos(p["escenas"]))
    print("matriz=" + json.dumps({"include": ts or [dict(escena="nada", dur=0, desde=0, hasta=0)]}))
    print(f"partes={len(ts)}")                              # 0: los fotogramas ya están y solo se monta
    print("num=" + numero(p["guion"]) + (f"-{p['version']}" if p.get("version") else ""))
    print("origen=" + str(p.get("fotogramas_de", "")))


def trozo(escena: str, dur: str, desde: str, hasta: str, out: str = "render") -> None:
    p = _pedido()
    env = dict(os.environ, B3D_TROZO=f"{desde}-{hasta}", B3D_VIDA="1" if p.get("fps", 24) != 24 else "0")
    if p.get("muestras"):
        env["B3D_MUESTRAS"] = str(p["muestras"])
    subprocess.run([sys.executable, "-m", f"ytauto.b3d.{p['modulo']}", out, escena, dur,
                    str(p["ancho"]), str(p["alto"])], check=True, env=env)
    hechos = len(list(Path(out, f"x_3d_{escena}").glob("f_*.png")))
    if hechos != int(hasta) - int(desde) + 1:
        raise RuntimeError(f"{escena}: {hechos} fotogramas en vez de {int(hasta) - int(desde) + 1}")


def montar(carpeta: str, salida: str) -> None:
    p = _pedido()
    huecos = faltan(Path(carpeta), p["escenas"])
    if huecos:
        raise RuntimeError(f"Faltan {len(huecos)} fotogramas: {huecos[:5]}")
    def rotula(e: dict) -> None:
        orden = [sys.executable, "-m", f"ytauto.b3d.{p['modulo']}", "--rotulos", carpeta, e["anim"].removeprefix("x_3d_")]
        for intento in range(3):                               # con Blender cargado, alguna vez se queda colgado: otra vez
            try:
                r = subprocess.run(orden, capture_output=True, text=True, timeout=420)
            except subprocess.TimeoutExpired:
                print(f"rótulos de {e['anim']}: colgados, intento {intento + 1}", flush=True)
                continue
            if r.returncode:                                   # el motivo, a la vista: el registro de la nube no se puede leer desde fuera
                raise RuntimeError(f"rótulos de {e['anim']}: {r.stderr[-900:]}")
            return
        raise RuntimeError(f"Los rótulos de {e['anim']} no acaban")
    with ThreadPoolExecutor(os.cpu_count() or 2) as ex:        # una escena por núcleo: en serie eran 8 minutos
        list(ex.map(rotula, p["escenas"]))
    # la clave es un relleno: todas las frases salen de nube/voces y, si faltara una, el montaje falla
    env = dict(os.environ, B3D_DIR=carpeta, B3D_FPS=str(p.get("fps", 24)), GEMINI_CACHE=str(VOCES), GEMINI_API_KEY="solo-cache")
    env.pop("TTS_ALLOW_FALLBACK", None)
    subprocess.run([sys.executable, "-m", "ytauto.shorts", p["guion"], salida], check=True, env=env)


if __name__ == "__main__":
    orden = {"pedir": pedir, "repetir": repetir, "estrenar": estrenar, "completar": completar, "bajar": bajar, "plan": plan, "trozo": trozo, "montar": montar}.get(
        sys.argv[1] if len(sys.argv) > 1 else "")
    if orden is None:
        sys.exit(__doc__)
    orden(*sys.argv[2:])
