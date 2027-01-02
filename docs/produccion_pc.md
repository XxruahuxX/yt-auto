# Producción en el PC (Windows) — formato 099

Desde el 7-dic-2026 los vídeos se hacen en el PC del usuario (no en la nube). Todo en `C:\Users\hugor\yt-auto`.

## Herramientas
- Blender 5.3 portable: `C:\Users\hugor\blender\blender-5.3.0-windows-x64\blender.exe` (Pillow, PyYAML y numpy
  instalados en su Python). GPU: `B3D_GPU=CUDA` (GTX 1050, ~5 s por fotograma con 10 muestras).
- Lanzador: `C:\Users\hugor\yt-auto-media\run_b3d.py` (añade el repo al path y llama a `main()` del módulo).
- Python del sistema: `py -3.13` (faster-whisper instalado para medir tiempos de palabras).
- Medios (fuera del repo): `C:\Users\hugor\yt-auto-media\` → `b3d\<nº>\x_3d_<escena>\f_*.png`, `shorts\<nº>.mp4`,
  `voces\cache` (caché de la voz Orus).
- Variables: `GEMINI_ENV=secrets/gemini.env GEMINI_CACHE=C:/Users/hugor/yt-auto-media/voces/cache`.
  Voz SIEMPRE Gemini «Orus» (por defecto). Nunca otra.

## Pasos de un vídeo
1. Guion `guiones/<nº>_<tema>.yaml` copiando la forma de `102_argentina_uruguay.yaml` (8 escenas, 25-35 s,
   datos reales comprobados en la web, «¿Y si A y B fueran un solo país? Su selección daría miedo.»).
2. Voz: `py -3.13 -m ytauto.tts_gemini guiones/<f>.yaml`. Comprobar con faster-whisper (ver abajo) que cada
   escena dice su frase entera: si el corte por silencios mezcla dos escenas, borrar esos wav de la caché y
   regenerarlos uno a uno con `tts_gemini.tts_one`.
3. Tiempos: Whisper da el inicio de cada palabra; en el vídeo la voz empieza 0,15 s después del inicio de la
   escena. Duración de escena = voz + pause (0,05 por defecto) + 0,15.
4. Escenas 3D: módulo `ytauto/b3d/video_<tema>.py` adaptando `video_rioplata.py` (mapa en losas con polígonos
   lon/lat comprobados con `--comprobar`, bloques con copas, columnas, cracks caricaturizados, brazalete).
5. Prueba: `blender -b --python run_b3d.py -- video_<tema> OUT gancho DUR 540 960 20,90` y mirar los PNG.
6. Render completo + rótulos: ver `C:\Users\hugor\yt-auto-media\render_102.sh` (Blender por escena y luego
   `py -3.13 -m ytauto.b3d.video_<tema> --rotulos OUT escena`, una sola vez por escena).
7. Montaje: `B3D_DIR=OUT B3D_FPS=24 GEMINI_ENV=... GEMINI_CACHE=... py -3.13 -m ytauto.shorts guiones/<f>.yaml
   C:/Users/hugor/yt-auto-media/shorts/<nº>.mp4`.
8. Revisar: hoja de contacto (un fotograma por segundo) y que la voz sea la de la caché Orus.
9. Subir programado: `ytauto.publish.upload_video(..., synthetic=True, publish_at=<UTC>)` y registrar en
   `data/uploads.json`. Horario: un vídeo al día a las 18:00 (hora de Madrid) salvo que haya otro hueco libre.
10. Commit en la rama de trabajo y push.

## Ideas siguientes (formato 099)
Colombia + Venezuela, Inglaterra + Escocia, Brasil + Portugal, Chile + Perú, Alemania del Este + Oeste,
México + Centroamérica. Hechos: 099 España + Portugal, 100 México + Texas/California, 102 Argentina + Uruguay. También en el mismo formato: 103 carrera de goles oficiales (video_goles.py) y 104 escorpión de Higuita (video_escorpion.py).

## Arranque automático del render (desde el 22-dic-2026, aprobado por el dueño)

- Tarea del Programador de tareas: **«DatoCrack render»** (usuario hugor, sin admin, sin contraseña guardada,
  prioridad baja 7). Disparadores: al iniciar sesión y al volver de suspensión (evento 1 de
  Power-Troubleshooter), los dos con 2 minutos de retraso, y **cada 15 minutos** (vigilancia, aprobada el 22-dic:
  si el render se cae sin que el PC se apague, por ejemplo un apagado que se queda a medias, vuelve solo).
  Si ya está corriendo, no abre otra instancia.
- Acción: `conhost --headless bash /c/Users/hugor/yt-auto-media/arranque_render.sh` (sin ventana en pantalla). Si la
  cola está viva o no queda ninguna escena pendiente en `cola_lista.txt`, sale sin hacer nada ni escribir en el registro. Si ya hay un `cola6.sh` vivo no hace nada; si
  `cola.lock` quedó huérfano lo quita; luego lanza `cola6.sh` (los vídeos de `cola_lista.txt`). Solo renderiza:
  no sube ni publica nada. Registro en `yt-auto-media/arranque.log`; definición en `yt-auto-media/tarea_render.xml`.
- **Pausar el render a propósito**: primero `Disable-ScheduledTask -TaskName 'DatoCrack render'` (si no, la
  vigilancia lo relanza en ≤15 min) y después cerrar Blender/la cola. Reanudar: `Enable-ScheduledTask -TaskName
  'DatoCrack render'` (arranca solo en ≤15 min, o al momento con `Start-ScheduledTask -TaskName 'DatoCrack render'`).
- Quitarla: `Unregister-ScheduledTask -TaskName 'DatoCrack render' -Confirm:$false`.
