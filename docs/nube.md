# Render en la nube (sin PC)

GitHub Actions hace los fotogramas y el montaje. El repositorio es público, así que las máquinas son gratis.

1. Voz Orus en la caché: `python -m ytauto.tts_gemini guiones/X.yaml` (como siempre).
2. Guion y módulo 3D guardados en un commit.
3. `python -m ytauto.nube pedir guiones/134_brasil_argentina.yaml video_up134`. Sube la rama `render/134` con el
   pedido y los audios. Desde aquí se puede apagar el PC.
4. Seguimiento: pestaña Actions del repositorio, «Render en la nube».
5. `python -m ytauto.nube bajar 134` deja `videos/134.mp4`. Revisar con `python -m ytauto.hoja` y subir a YouTube
   con `ytauto.publish`, igual que antes.

- Tamaño: 720x1280 por fotograma (en el PC, 540x960), montado a 1080x1920.
- Si falta un fotograma o una frase de voz, el montaje falla. No pone un fondo vacío ni otra voz.
- En GitHub no hay claves de YouTube ni de Gemini. La nube no publica nada.
- El vídeo queda en una publicación en borrador, que solo ven los colaboradores. Los fotogramas sueltos se guardan
  1 día y, al ser público el repositorio, cualquiera con cuenta de GitHub puede descargarlos. Los audios se ven en la rama.
- Volver a hacer `pedir` con el mismo número cancela el render anterior y empieza otro.
