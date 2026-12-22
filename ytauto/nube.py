"""Render en la nube (GitHub Actions): el vídeo sale entero sin que el PC esté encendido.

    python -m ytauto.nube pedir guiones/134_brasil_argentina.yaml video_up134   -> crea y sube la rama render/134
    python -m ytauto.nube bajar 134 [CARPETA]                                    -> descarga el vídeo terminado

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
from datetime import datetime, timezone
from pathlib import Path

import yaml

FPS = 24
MAQUINAS = 18                   # partes en que se divide; en la prueba del 22-dic GitHub dio 8 máquinas a la vez
ANCHO, ALTO = 720, 1280         # en el PC se hacía a 540x960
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


def fotogramas(dur: float) -> int:
    return int(round(1 + dur * FPS))          # igual que F() en video_penalti


def trozos(escenas: list[dict], maquinas: int = MAQUINAS) -> list[dict]:
    """Reparte los fotogramas en bloques parecidos, sin mezclar escenas en un mismo bloque."""
    total = sum(e["n"] for e in escenas)
    if len(escenas) > maquinas:
        maquinas = len(escenas)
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


def faltan(carpeta: Path, escenas: list[dict]) -> list[str]:
    """Fotogramas que faltan: sin esto, el montaje pondría un fondo vacío sin avisar."""
    return [f"{e['anim']}/f_{f:04d}.png" for e in escenas for f in range(1, e["n"] + 1)
            if not (carpeta / e["anim"] / f"f_{f:04d}.png").exists()]


# ------------------------------------------------------------------ pedir / bajar (PC o hilo)
def _git(*a: str, cwd: str | Path = RAIZ) -> str:
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def preparar(guion: str, modulo: str, destino: Path, ancho: int = ANCHO, alto: int = ALTO,
             fotogramas_de: str = "") -> dict:
    """Escribe el pedido y las voces dentro de `destino` (una copia del repositorio)."""
    from . import tts_gemini
    spec = yaml.safe_load((RAIZ / guion).read_text(encoding="utf-8"))
    escenas, voces = [], []
    for sc in spec["scenes"]:
        if not str(sc.get("anim", "")).startswith("x_3d_"):
            raise ValueError(f"Escena sin animación 3D: {sc.get('anim')}")
        voz = tts_gemini.cached(sc.get("say") or sc["text"], spec.get("voice_style"), spec.get("voice"))
        if voz is None:
            raise RuntimeError(f"Falta la voz Orus de «{(sc.get('say') or sc['text'])[:50]}». "
                               f"Antes: python -m ytauto.tts_gemini {guion}")
        d = round(duracion(tts_gemini._dur(voz), sc), 3)
        escenas.append(dict(anim=sc["anim"], dur=d, n=fotogramas(d)))
        voces.append(voz)
    pedido = dict(guion=Path(guion).as_posix(), modulo=modulo, ancho=ancho, alto=alto, escenas=escenas,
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
    print("matriz=" + json.dumps({"include": trozos(p["escenas"])}))
    print("num=" + numero(p["guion"]))
    print("origen=" + str(p.get("fotogramas_de", "")))


def trozo(escena: str, dur: str, desde: str, hasta: str, out: str = "render") -> None:
    p = _pedido()
    env = dict(os.environ, B3D_TROZO=f"{desde}-{hasta}")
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
    for e in p["escenas"]:
        subprocess.run([sys.executable, "-m", f"ytauto.b3d.{p['modulo']}", "--rotulos", carpeta,
                        e["anim"].removeprefix("x_3d_")], check=True)
    # la clave es un relleno: todas las frases salen de nube/voces y, si faltara una, el montaje falla
    env = dict(os.environ, B3D_DIR=carpeta, B3D_FPS=str(FPS), GEMINI_CACHE=str(VOCES), GEMINI_API_KEY="solo-cache")
    env.pop("TTS_ALLOW_FALLBACK", None)
    subprocess.run([sys.executable, "-m", "ytauto.shorts", p["guion"], salida], check=True, env=env)


if __name__ == "__main__":
    orden = {"pedir": pedir, "bajar": bajar, "plan": plan, "trozo": trozo, "montar": montar}.get(
        sys.argv[1] if len(sys.argv) > 1 else "")
    if orden is None:
        sys.exit(__doc__)
    orden(*sys.argv[2:])
