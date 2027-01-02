# yt-auto (DatoCrack) — guía corta para sesiones

Canal de Shorts de fútbol en 3D (YouTube @datocrackfutboll, TikTok @datocrack5).
Este archivo existe para AHORRAR TOKENS: lee esto en vez de explorar el repo.

## Reglas fijas
- Voz: SIEMPRE Gemini «Orus» (`python -m ytauto.tts_gemini guiones/X.yaml`). Si falla, no montes con otra voz: avisa.
- Todo en 3D (ytauto/b3d/*, Blender vía `bpy`). Descripción con «Parodia animada: personajes caricaturizados e historia de ficción».
- Programar solo por la tarde (14:00, 18:00 o 21:00 Madrid). Registrar en data/uploads.json.
- Nunca commitear .env, token.json ni nada de secrets/.
- Lee también docs/plan_crecimiento.md (si no está en main, de la rama claude/project-thread-jq3adc) y aplica sus reglas:
  formatos, final en bucle, frase para compartir, público latino. Prevalecen sobre el reparto de formatos de la tarea
  diaria, pero nunca sobre la voz Orus.

- Qué tipo de vídeo funciona mejor: `python -m ytauto.funciona` (apunta el tipo de cada vídeo nuevo en data/tipos_video.json).
- Qué vídeo hacer antes: `python -m ytauto.temas` (docs/plan_crecimiento.md, «Actualización del 22-dic»). Messi o
  Cristiano siempre que los datos lo permitan.
- Guiones nuevos con `sigueme: "texto corto"`: botón «SÍGUEME» en la última escena (se va 0,2 s antes del final).

## Rutas
- Secretos: /mnt/project-files/yt-auto/secrets/ (.env, token.json, gemini.env, tiktok.env).
- Renders: /mnt/project-files/yt-auto/b3d/<num>_<tema>/  Shorts finales: /mnt/project-files/yt-auto/shorts/
- La carpeta del proyecto está casi llena (≈9,3 de 10 GB): borra los PNG de un render cuando el mp4 ya esté subido.

## Comandos
- Render escena: `python -m ytauto.b3d.<mod> OUT ESCENA DUR [ANCHO ALTO] [lista_only]` (dur = tts + 0.2). Reanudar: `B3D_REANUDAR=1`.
- Montaje: `PYTHONPATH=. B3D_STRETCH=1 B3D_DIR=<dir> B3D_FPS=24 HF_HUB_DISABLE_XET=1 python -m ytauto.shorts guiones/X.yaml OUT.mp4`
- Subir: `ytauto.publish.upload_video(..., synthetic=True, publish_at=UTC)`; TikTok solo borrador: `tiktok.upload_draft`.
- Stats: `python -m ytauto.stats` (si el permiso de YouTube ha caducado, usa la clave de la API) y `python -m ytauto.tiktok stats`.
- Revisión visual: `python -m ytauto.hoja VIDEO.mp4|CARPETA_PNG [SALIDA.jpg] [N]` → UN JPG con N fotogramas.

- Nadie atraviesa a nadie: `python -m ytauto.b3d.cruces <mod> escena:dur …` lo mide sin renderizar. Pásalo antes de cada render.
- Imagen y movimiento van solos al llamar a `finalizar()`: 30 fps, gestos, efectos, cortes de cámara, estadio o decorado.
  Si un corte tapa la acción: `TOMAS = {"escena": [(desde_s, hasta_s, "corto|lateral|contra|bajo|base", personaje)]}` en el
  módulo; `[]` deja solo el plano de la escena. Se apagan con `B3D_VIDA=0`, `B3D_FX=0`, `B3D_DIRECCION=0` o `B3D_FONDOS=0`.
  Manos: `manos.agarra(p, f, L=punto, R=punto)` lleva las palmas a esos puntos del mundo (en cada fotograma si se mueven).
  De pie en algo que se mueve: `p.root["pisa"] = objeto.name` y `p.root["pisa_z"]` = altura de su tapa; `vida.py` toma eso por suelo.
- Volumen final: -15 LUFS con pico bajo -1,2 dBTP (el montaje sale a unos -21).
- Sin PC: `python -m ytauto.nube pedir guiones/X.yaml <módulo>` y, al acabar, `python -m ytauto.nube bajar <nº>` (docs/nube.md).

## Cómo gastar pocos tokens
1. No leas módulos enteros (muchos pasan de 25 KB ≈ 7k tokens). Usa `grep -n` y `sed -n 'a,bp'` sobre la función que toques.
   Para un vídeo nuevo, copia el módulo más parecido (video_hielo.py, video_droide.py, cap06.py…) y edita solo lo necesario.
2. Revisa imágenes con `ytauto.hoja`: abre una hoja, no fotogramas sueltos. Nunca abras PNG a 576x1024 uno a uno.
3. Render largo (~13 s/fotograma): lánzalo con `setsid nohup … &` y espera con UN solo comando en segundo plano
   que termine cuando acabe (p. ej. `while pgrep -f ytauto.b3d >/dev/null; do sleep 60; done`). Nada de sondeos
   cada pocos minutos ni `send_later` repetidos: cada despertar relee todo el contexto de la sesión.
4. Salida de comandos corta: `| tail -20`, `-q`, `2>&1 | grep -i error`. Blender y ffmpeg imprimen miles de líneas.
5. No vuelvas a renderizar entero para un arreglo: usa la lista «only» con los fotogramas afectados y `B3D_REANUDAR=1`.
6. En una escena con público, llama a `campo()` AL FINAL, después de crear personajes y atrezo: con miles de espectadores
   puestos, cada pieza nueva es muy lenta (preparar la escena pasó de 6 min a 1; ejemplo: video_caida.py).
7. Mensajes al hilo: solo resultado o bloqueo, ≤80 palabras.
