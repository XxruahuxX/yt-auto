# Vídeos largos (1920x1080)

Primero: `guiones/L01_messi_cristiano_carrera.yaml`, «Messi contra Cristiano, la carrera de goles año a año» (4 min 32 s).

Renderizar 6.500 fotogramas enteros en Cycles llevaría más de un día. Por eso Blender solo hace clips cortos en
bucle de cada crack, con fondo transparente, y el montaje los coloca sobre torres, cielo y rótulos.

1. Voz Orus, una petición por grupo: `python -m ytauto.largo GUION x --voz 1` (y 2, 3). Después no se repite.
2. Piezas 3D: `B3D_HILOS=1 B3D_PARTE=1/4 python -m ytauto.b3d.largo_sprites PIEZAS` (y 2/4, 3/4, 4/4 a la vez).
   Se puede parar y seguir. Son unos 760 fotogramas; con 4 núcleos, cerca de 1 hora.
3. Comprobar: `python -m ytauto.largo GUION PIEZAS --mapa` y `--fotos CARPETA 10,55.5`.
4. Montar: `python -m ytauto.largo GUION PIEZAS SALIDA.mp4`. Deja también `.srt` (subtítulos) y `.txt` (capítulos).
5. Miniatura: `python -m ytauto.largo GUION PIEZAS --miniatura SALIDA.jpg`.

Para otra carrera sirven las mismas piezas: se cambian los goles y las frases del guion y, en `largo.py`, las tablas
`TORRE`, `EDAD` y `AVISOS`. `tests/test_largo.py` comprueba que las cifras de la voz salen de la tabla.

Las piezas del primero están en `/mnt/project-files/yt-auto/largos/L01/piezas.tar`: para actualizar cifras no hace falta Blender.
