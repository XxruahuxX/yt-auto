# Gancho y retención en los vídeos de países (medido el 24-dic-2026)

Fuente: YouTube Analytics (audienceWatchRatio por elapsedVideoTimeRatio; visitas por día natural del Pacífico,
datos hasta el 22-dic). «3 s → 10 s» es la curva de retención en esos segundos; «pierde» es la caída entre ambos.
Gancho y mapa: segundo en que acaban, medido con Whisper sobre la voz del PC (099 y 100 sin voz en el PC).

| Vídeo | Fecha | Gancho | 3 s → 10 s | Pierde | Visitas día 1 | Fin gancho / fin mapa |
|---|---|---|---|---|---|---|
| 099 España + Portugal | 04-dic | pregunta | 1,27 → 1,03 | 18 % | 6.249 | — |
| 100 Texas y California | 07-dic | pregunta | 1,18 → 0,94 | 20 % | 4.108 | — |
| 102 Argentina + Uruguay | 09-dic | pregunta | 1,29 → 0,97 | 25 % | 11.777 | 4,5 / 7,6 |
| 116 Brasil + Portugal | 11-dic | pregunta | 1,32 → 1,10 | 17 % | 36.116 | 4,5 / 7,8 |
| 105 Inglaterra + Escocia | 12-dic | pregunta | 1,15 → 0,90 | 22 % | 3.578 | 5,4 / 8,5 |
| 115 Colombia + Venezuela | 13-dic | pregunta | 1,20 → 0,96 | 20 % | 3.150 | 4,6 / 7,7 |
| 117 Chile + Perú | 14-dic | pregunta | 1,18 → 0,81 | 31 % | 1.268 | 3,9 / 7,0 |
| 118 Alemania (1ª, recortada) | 12-dic | dato | 1,23 → 0,68 | 45 % | 3.042 | — |
| 118 Alemania (2ª) | 14-dic | dato | 1,21 → 0,69 | 43 % | 1.311 | 2,7 / 5,6 |
| 119 México + Centroamérica | 15-dic | dato | 1,14 → 0,62 | 46 % | 3.393 | 3,3 / 6,1 |
| 128 Argentina + Portugal | 15-dic | nombres | 1,25 → 0,98 | 21 % | 35.103 | 2,8 / 6,0 |
| 120 Francia + Bélgica | 16-dic | nombres | 1,22 → 0,72 | 41 % | 1.183 | 2,1 / 5,1 |
| 121 Países Bajos + Bélgica | 16-dic | nombres | 1,21 → 0,76 | 37 % | 1.312 | 2,2 / 5,3 |
| 122 Serbia + Croacia | 17-dic | dato | 1,13 → 0,61 | 46 % | 1.125 | 2,2 / 5,2 |
| 123 Suecia + Noruega | 18-dic | nombres | 1,74 → 1,19 | 31 % | 1.351 | 1,8 / 4,9 |
| 124 EE. UU. + Canadá | 18-dic | dato | 1,13 → 0,60 | 47 % | 1.145 | 1,9 / 5,0 |
| 125 Irlandas | 19-dic | nombres | 1,46 → 0,93 | 36 % | 890 | 2,0 / 4,7 |
| 126 Uruguay + Paraguay | 19-dic | dato | 1,22 → 0,81 | 34 % | 2.635 | 2,9 / 6,0 |
| 134 Brasil + Argentina | 22-dic | nombres | 1,22 → 0,81 | 34 % | 1.448 | 3,8 / 6,9 |

## Lo medido

- Gancho de pregunta («¿Y si … fueran un solo país? Su selección daría miedo.»): pierden 17–31 % (mediana 20 %).
- Gancho de nombres o de dato: pierden 21–47 % (mediana 40 %); solo el 128 (Messi y Cristiano) baja del 30 %.
- Con pregunta, los países con poco tirón (Colombia + Venezuela, Inglaterra + Escocia, Texas) pierden igual de poco
  que los grandes. Con nombres, solo el de más tirón pierde poco.
- Con pregunta el mapa acaba en el segundo 7–8,5; con nombres o dato, en el 4,7–6,9, y la escena de fechas cae
  dentro de la ventana 3–10 s.
- Fuente de tráfico: 96–98 % feed de Shorts en todos. engagedViews/visitas: 47–52 % en los dos grupos (no separa).

## Lo que NO se puede separar

- Gancho y fecha van juntos: todas las preguntas son del 4 al 14-dic y todos los nombres o datos del 12 al 22-dic.
  Puede ser cansancio del formato. Única pista en contra: el 128 (15-dic) perdió poco.
- El gancho de pregunta dura unos 2 s más y empuja la escena de fechas después del segundo 10.
- Son 19 subidas: es una tendencia, no una prueba.

## Regla para los próximos guiones (decidida el 24-dic)

- Vídeos de países: gancho de pregunta, con las dos estrellas ya visibles en el fotograma 0 (escena «gancho2» de
  `ytauto/b3d/unpais_arreglos.py`).
- Prueba en curso: 130, 133, 141, 154 y 164 llevan gancho de pregunta; 131 y 138 se quedan con el de nombres como
  comparación (mismos días). Revisar la tabla cuando haya datos de esos días.
