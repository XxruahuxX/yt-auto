#!/usr/bin/env bash
# Junta las partes de un render y deja el vídeo en un borrador. Lo ejecuta GitHub Actions (render.yml):
#  - al final de cada parte: solo sigue la última en acabar, y así el montaje no espera cola;
#  - en el trabajo «montar», por si ninguna se vio la última.
# Variables: NUM, PARTES (las de esta ejecución; 0: solo montar), ORIGEN (ejecuciones anteriores de las que sale el resto), GH_TOKEN.
set -euo pipefail
tag="render-$NUM"
run="$GITHUB_RUN_ID"
api="repos/$GITHUB_REPOSITORY"

if gh release view "$tag" --json body -q .body 2>/dev/null | grep -q "$GITHUB_SHA"; then
  echo "$tag ya está montado con este mismo código"
  exit 0
fi
if [ "$PARTES" != 0 ]; then
  hechas=$(gh api "$api/actions/runs/$run/artifacts?per_page=100" -q '[.artifacts[] | select(.name | startswith("f-"))] | length')
  echo "partes hechas: $hechas de $PARTES"
  if [ "$hechas" -lt "$PARTES" ]; then exit 0; fi
fi

# si algo se cuelga o falla, el motivo sale como aviso de la ejecución (los registros no se pueden leer mientras corre)
paso=preparar
trap 'e=$?; if [ $e -ne 0 ]; then echo "::error title=montaje $NUM::fallo $e en $paso: $(tail -c 1200 paso.log 2>/dev/null | tr "\n" "~")"; fi' EXIT

sudo timeout 300 apt-get update -qq
sudo timeout 600 apt-get install -y -qq fonts-inter fonts-noto-color-emoji ffmpeg libegl1 libgl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6
pip install -q bpy==5.3.1 pillow PyYAML requests numpy   # algunos módulos 3D importan bpy también para los rótulos

rm -rf partes juntas salida
paso=descargar
mkdir -p juntas
read -ra de <<< "${ORIGEN:-}"                                   # primero lo de antes y encima lo de ahora
if [ "$PARTES" != 0 ]; then de+=("$run"); fi
for r in "${de[@]}"; do
  timeout 900 gh run download "$r" -R "$GITHUB_REPOSITORY" -p 'f-*' -D partes
  for d in partes/*/; do cp -r "$d". juntas/; done
  rm -rf partes
done
paso=montar
PYTHONFAULTHANDLER=1 timeout -s ABRT -k 20 1500 python -m ytauto.nube montar juntas "salida/$NUM.mp4" > paso.log 2>&1
tail -5 paso.log
paso=guardar
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "salida/$NUM.mp4"

# sin --target: si la rama ha seguido avanzando, GitHub no deja apuntar a este commit (403) y se pierde el vídeo
gh release delete "$tag" --yes 2>/dev/null || true
gh release create "$tag" "salida/$NUM.mp4" --draft --title "$tag" --notes "Render en la nube, código $GITHUB_SHA. Sin publicar en YouTube."
