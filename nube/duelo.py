"""Duelos en la nube: solo los fotogramas; rótulos, voz y montaje se hacen en el PC con duelo2.sh.

    python nube/duelo.py pedir 205 "gancho 3.96" "salida 2.75" ...   -> escribe nube/duelo.json (luego, commit y push)
    python nube/duelo.py abrir duelo-205.tar CARPETA                 -> deja CARPETA/crudo/x_3d_*/f_0001.png y CARPETA/meta
"""
import json
import math
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

FPS, ANCHO, ALTO, PARTE = 30, 720, 1280, 42
PEDIDO = Path(__file__).with_name("duelo.json")


def n_de(dur: float) -> int:
    return math.ceil(dur * FPS)


def pedir(num: str, *escenas: str) -> None:
    es = [dict(escena=e.split()[0], dur=float(e.split()[1])) for e in escenas]
    PEDIDO.write_text(json.dumps(dict(num=num, escenas=es), indent=1), encoding="utf8")


def plan() -> None:
    p, ts = json.loads(PEDIDO.read_text(encoding="utf8")), []
    for e in p["escenas"]:
        n = n_de(e["dur"])
        k = -(-n // PARTE)
        ts += [dict(e, desde=n * i // k + 1, hasta=n * (i + 1) // k) for i in range(k)]
    print("matriz=" + json.dumps({"include": ts}))
    print("num=" + p["num"])


def trozo(num: str, escena: str, dur: str, desde: str, hasta: str) -> None:
    fs = range(int(desde), int(hasta) + 1)
    subprocess.run([sys.executable, "-m", f"ytauto.b3d.video_up{num}", "render", escena, dur, str(ANCHO), str(ALTO), ",".join(map(str, fs))], check=True)
    faltan = [f for f in fs if not Path(f"render/crudo/x_3d_{escena}/f_{f:04d}.png").exists()]
    if faltan:
        raise SystemExit(f"{escena}: faltan {faltan}")


def juntar(carpeta: str, salida: str) -> None:
    c = Path(carpeta)
    with tarfile.open(salida, "w") as t:
        for e in json.loads(PEDIDO.read_text(encoding="utf8"))["escenas"]:
            d, n = c / f"crudo/x_3d_{e['escena']}", n_de(e["dur"])
            if len(list(d.glob("f_*.png"))) != n:
                raise SystemExit(f"{e['escena']}: {len(list(d.glob('f_*.png')))} fotogramas de {n}")
            v = c / f"{e['escena']}.mkv"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{d}/f_%04d.png", "-c:v", "libx264", "-crf", "6",
                            "-preset", "slow", "-pix_fmt", "yuv444p", str(v)], check=True)
            t.add(v, v.name)
            t.add(c / f"meta/{e['escena']}.json", f"meta/{e['escena']}.json")


def abrir(tar: str, destino: str) -> None:
    d = Path(destino)
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(tar) as t:
        t.extractall(tmp, filter="data")
        (d / "meta").mkdir(parents=True, exist_ok=True)
        for m in Path(tmp, "meta").glob("*.json"):
            (d / "meta" / m.name).write_bytes(m.read_bytes())
        for v in Path(tmp).glob("*.mkv"):
            s = d / f"crudo/x_3d_{v.stem}"
            s.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-start_number", "1", f"{s}/f_%04d.png"], check=True)
            print(v.stem, len(list(s.glob("f_*.png"))))


if __name__ == "__main__":
    dict(pedir=pedir, plan=plan, trozo=trozo, juntar=juntar, abrir=abrir)[sys.argv[1]](*sys.argv[2:])
