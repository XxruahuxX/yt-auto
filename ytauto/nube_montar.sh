#!/usr/bin/env bash
# Junta las partes de un render y deja el vídeo en un borrador. Lo ejecuta GitHub Actions (render.yml):
#  - al final de cada parte: solo sigue la última en acabar, y así el montaje no espera cola;
#  - en el trabajo «montar», por si ninguna se vio la última.
# Variables: NUM, PARTES, ORIGEN (ejecución de la que salen los fotogramas; vacía: esta), GH_TOKEN.
set -euo pipefail
tag="render-$NUM"
run="${ORIGEN:-$GITHUB_RUN_ID}"
api="repos/$GITHUB_REPOSITORY"

if gh release view "$tag" --json body -q .body 2>/dev/null | grep -q "$GITHUB_SHA"; then
  echo "$tag ya está montado con este mismo código"
  exit 0
fi
if [ -z "${ORIGEN:-}" ]; then
  hechas=$(gh api "$api/actions/runs/$run/artifacts?per_page=100" -q '[.artifacts[] | select(.name | startswith("f-"))] | length')
  echo "partes hechas: $hechas de $PARTES"
  if [ "$hechas" -lt "$PARTES" ]; then exit 0; fi
fi

sudo apt-get update -qq
sudo apt-get install -y -qq fonts-inter fonts-noto-color-emoji ffmpeg libegl1 libgl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6
pip install -q bpy==5.3.1 pillow PyYAML requests numpy   # algunos módulos 3D importan bpy también para los rótulos

rm -rf partes juntas salida
gh run download "$run" -R "$GITHUB_REPOSITORY" -p 'f-*' -D partes
mkdir -p juntas
for d in partes/*/; do cp -r "$d". juntas/; done
rm -rf partes
python -m ytauto.nube montar juntas "salida/$NUM.mp4"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "salida/$NUM.mp4"

# sin --target: si la rama ha seguido avanzando, GitHub no deja apuntar a este commit (403) y se pierde el vídeo
gh release delete "$tag" --yes 2>/dev/null || true
gh release create "$tag" "salida/$NUM.mp4" --draft --title "$tag" --notes "Render en la nube, código $GITHUB_SHA. Sin publicar en YouTube."
