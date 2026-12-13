# Estilo base del canal (desde el 5-dic-2026)

Decisión del usuario (5-dic): toda la producción nueva pasa al estilo de los vídeos 096-099
(«estilo Sanson17»): Shorts diarios, «¿Y si…?», sueltos y «La Concentración».

**Actualización (5-dic, 14:15): solo se suben vídeos con el formato del 099**
«¿Y si ESPAÑA y PORTUGAL fueran UN SOLO PAÍS?»: 7.359 vistas en 17 h (426/h), récord del canal.
Plantilla: guiones/099_espana_portugal.yaml + ytauto/b3d/video_iberia.py
(también 100, México con Texas y California: guiones/100_* + video_mexico.py).

### Formato 099 (plantilla única)
1. Gancho «¿Y si [país A] y [país B] fueran un solo país / [región] fuera de [país]?» + «daría miedo».
2. Mapa 3D: se quita la frontera o la región se levanta y cambia de color.
3. 3-4 escenas de títulos sumados con fichas/copas en vitrinas («A tiene 4, B 1: juntas 5»),
   comparadas con el siguiente rival.
4. Una escena con los cracks de los dos países juntos (caricatura vinilo).
5. Cierre: pregunta para comentar («¿Quién sería el capitán?») o frase para el amigo, en bucle
   con el primer plano. 25-35 s, 8 escenas, efectos pop/whoosh/ding en cada cifra.
6. Ideas siguientes: Argentina + Uruguay, Colombia + Venezuela, Brasil + Portugal,
   Inglaterra + Escocia (Reino Unido), Alemania del Este + Oeste, Chile + Perú, México + Centroamérica.
   Solo datos reales comprobados.

### Regla del gancho (11-dic, petición del usuario): enganchar desde el fotograma 0
Desde el 118: nada de presentar la pregunta en frío. La primera escena (tipo `golpe` en video_unpais.py) arranca ya
con lo más llamativo: las dos estrellas juntas celebrando, confeti, dato en oro gigante y cámara que entra de golpe
y tiembla desde el primer fotograma. La primera frase de voz es muy corta (6-8 palabras) con el dato o la imagen más
fuerte («Alemania contra Alemania... y ganó la pequeña»); la pregunta «¿A + B?» va como rótulo encima, no dicha
antes. Vale también para los vídeos sueltos (127 Maradona: la jugada congelada en el aire desde el fotograma 0).
Si la voz Orus del gancho ya estaba hecha, se regenera solo esa frase (las de 118-126 salieron en una sola petición:
guiones/_lote_golpes.yaml).

Los otros formatos de abajo quedan como referencia; no se producen mientras la regla siga.

## Por qué: datos (YouTube API, 5-dic 10:30 UTC)

Vistas a ~20 h de publicar (para comparar en igualdad de horas):

| Vídeo | Estilo | Vistas a ~20 h |
|---|---|---|
| ¿Y si ESPAÑA y PORTUGAL fueran UN SOLO PAÍS? (099) | nuevo | 6.388 a 15 h → ~8.800 (récord del canal, ×2,2 el anterior) |
| ¿Y si los cracks jugaran en un campo de HIELO? | 3D antiguo | 4.032 |
| El GOL que hizo TEMBLAR el suelo de Barcelona (097) | nuevo | 3.697 (3.º mejor arranque) |
| El ÚNICO estadio con estas 4 FINALES (098) | nuevo | 1.659 |
| España y la MALDICIÓN del 22 de JUNIO (096) | nuevo | 1.065 |
| Mediana del canal (30 vídeos con dato a ~20 h) | — | ~1.400 |

- Mediana de los 4 nuevos a 20 h: ~2.700, casi el doble de la mediana del canal.
- 2 de los 4 son el 1.º y el 3.º mejor arranque de la historia del canal.
- Vistas/hora actuales: 099 439/h, 097 185/h, 098 83/h, 096 53/h. La Concentración caps. 4-7: 11-26/h.
- Lo que más funciona es la mezcla: pregunta «¿Y si…?» + datos reales de selecciones/países
  + objetos 3D que cuentan el dato (mapa, piscina, sismógrafo, escalera de rondas).

## Qué es el estilo (obligatorio en cada vídeo nuevo)

1. **Look «vinilo»** (ytauto/b3d/estilo.py, ya activo por defecto en `pulido.finalizar()`):
   cabezas ×1,28, ojos grandes con dos brillos, piel mate de plastilina, sol dorado,
   grada sin techo con asientos de colores, público saturado y confeti.
   `B3D_ESTILO=clasico` solo para re-renderizar escenas de vídeos ya publicados.
2. **Rótulos vinilo** (ytauto/b3d/rotulos.py): una línea corta arriba con las palabras
   clave en amarillo (`*así*`) y un grito grande en mayúsculas con contorno grueso.
   Subtítulo karaoke `style: karaoke`, `caption: par`, `caption_y: 250`, `mascot: false`.
3. **El dato se cuenta con un objeto 3D**, no con texto: mapas que se levantan y cambian de color,
   pedestales con números, agua que sube, gráficas o escaleras físicas, marcadores gigantes.
   Modelos: video_iberia.py (mapa + vitrinas), video_piscina.py (pedestales + agua),
   video_temblor.py (sismógrafo), video_maldicion.py (escalera de rondas), video_bernabeu.py
   (estadio + placas), video_mexico.py (mapa con sedes).
4. **Temas**: selecciones, países, estadios y récords reales y comprobados; mejor si el
   gancho es un «¿Y si…?» con mapa o países (099 y 100). Cracks que conozcan en MX y AR.
5. **Gancho** (≤2 s): la imagen más rara del vídeo + frase de impacto con el país o el número.
6. **Estructura**: 6-8 escenas de 3-4 s, una cifra por escena, efectos de sonido (pop, whoosh,
   ding, boom) en cada aparición.
7. **Cierre en bucle** (docs/plan_crecimiento.md): el último plano igual o casi igual al primero
   y la última frase enlaza con la primera. Corte seco, sin «suscríbete».
8. **Compartir**: una frase «manda esto a tu amigo…» por vídeo, a mitad o justo antes del final.
9. **Duración**: 25-35 s.
10. **Voz**: siempre Gemini «Orus». Nunca otra voz.

## Por formato

- **«¿Y si…?» (14:00 o 18:00)**: siempre con mapa, países o selecciones y cifras reales
  (modelo video_iberia.py / video_mexico.py). Los escenarios absurdos (hielo, Luna, cama elástica)
  pasan a llevar también rótulos vinilo y una cifra real por escena.
- **Sueltos (14:00)**: datos curiosos de selecciones/estadios/récords contados con objetos 3D
  (modelos video_piscina.py, video_temblor.py, video_bernabeu.py, video_maldicion.py).
- **La Concentración (21:00)**: misma trama, con el look vinilo y los rótulos vinilo desde el
  primer capítulo que aún no esté renderizado (T2 Cap 1 y Cap 2 ya están hechos y se quedan así).
  Revisar en la vista previa los encuadres fijos: con la cabeza más grande puede salirse del plano.

## Medir

- Cada vídeo nuevo a 20 h y a 48 h frente a la mediana del canal (~1.400 a 20 h, 1.371 a 48 h).
- Si 3 vídeos seguidos del estilo quedan por debajo de la mediana, revisar el estilo con el usuario.

### Regla de cámara y físicas (13-dic-2026): más dinamismo, nadie se atraviesa

Petición del dueño al ver el vídeo de Maradona («atraviesa a todos los jugadores… que enfoque a la mano… más
cambios de cámara, más dinamismo. En todos los vídeos en general»). Se aplica al 127 y del 122 en adelante:

- **Sin atravesarse.** Ningún personaje pasa a través de otro. En regates, los rivales se colocan a un lado de la
  ruta, se lanzan al pasar y caen sin llegar a tocar el cuerpo del que corre (≥ 0,8 m). En saltos, los cuerpos
  no se solapan (Maradona delante del portero, con hueco).
- **Primer plano en la acción clave** (la mano en el balón, el remate, la cifra): corte seco a un plano detalle
  con lente larga (45-50 mm) y vuelta al general cuando entra el gol.
- **Cambio de plano cada ~1-1,5 s**: general, picado, contrapicado, lateral, detalle. Cortes secos (marcador
  `corte<f>`), no barridos lentos. Sacudida de cámara en los impactos (gol, red, choque).
- En la plantilla `video_unpais.py` lo hace `cortes_auto()`: corta en cada evento de la escena (segundos del
  dict) y, si no hay, cada ~1,3 s, rotando plano base / corto / lateral / contrapicado. El gancho («golpe») ya
  tiene su propia cámara. En los vídeos sueltos (p. ej. `video_mano.py`), `planos()` monta las tomas a mano.
