# Plan de crecimiento (4-dic-2026)

Objetivo: pasar de ~6.000 a 15.000+ vistas/día en enero. Para cobrar anuncios desde
feb-2027 hacen falta 1.000 subs y 20 M de vistas de Shorts en 90 días (~220.000/día).

## Datos (YouTube Analytics, 15-nov a 4-dic)
- 96 % de las vistas vienen del feed de Shorts. Búsqueda 2 %. Todo depende del feed.
- Ningún vídeo despega: todos entre 1.200 y 6.700 vistas.
- % visto > 100 % (se repiten) = los que más vistas tienen:
  - ¿Y si…? 3D (Hielo 111 %), Concentración cap. 1 (110 %), Reglamento (119 %),
    «Solo el 1 % encuentra…» (85-112 %).
- Suscriptores por 1.000 vistas: «Solo el 1 % encuentra…» 6-14 (Puyol 14). Resto 1-3.
- Flojos: «¿Por qué…?» e historias reales, 48-65 % visto.
- Compartidos: 0 en casi todos los vídeos.
- Público: MX 27 %, AR 22 %, ES 12 %, CO 10 %, CL 9 %, PE 9 %.

## Reglas para cada Short (obligatorias)
1. **Formato**: solo «¿Y si…?» 3D, «La Concentración», «Solo el 1 % encuentra…» (3D)
   o historias tipo Reglamento (personaje humillado que se venga). Nada de «¿Por qué…?».
2. **Bucle**: la última frase debe enlazar con la primera (p. ej. termina en «…y por eso»
   y empieza con la frase que lo completa). Último plano igual o casi igual al primero.
   Sin pantalla final ni «suscríbete» al cierre: corta seco. En «La Concentración» se
   mantienen el cliffhanger y la pregunta del capítulo, pero dichos en ≤3 s y cortando seco.
3. **Compartir**: una vez por vídeo, frase de etiqueta natural («manda esto al amigo que…»,
   «etiqueta al que siempre…») a mitad o justo antes del final, no en los 3 primeros s.
4. **Duración**: 20-35 s. Lo corto con bucle rinde más.
5. **Gancho**: primeros 2 s con la imagen más rara del vídeo, no con contexto.
6. **Público latino**: cracks y situaciones que conozcan en MX y AR (Messi, Chicharito,
   Ochoa, Di María, Dibu, Raúl Jiménez…). Español neutro, sin expresiones solo de España.
7. **Mezcla semanal (3 al día)**: 21:00 Concentración; 14:00 y 18:00 alternan ¿Y si…? 3D
   y «Solo el 1 % encuentra…» 3D (mínimo 3 de estos a la semana).
8. **Voz**: siempre Gemini «Orus».

## Medir (cada semana)
- Vistas/día del canal (objetivo: +15 % semanal).
- Por vídeo a 48 h: % visto (objetivo > 100 %), compartidos, subs por 1.000 vistas.
- Formato que no llegue a 90 % visto en 3 vídeos seguidos: fuera.

## Actualización del 22-dic-2026 (376.540 vistas, 367 suscriptores)

Vídeos publicados del 4 al 19 de diciembre, con 48 h o más (`python -m ytauto.stats`):

| Figuras que nombra la voz | Vídeos | Mediana de vistas | Mínimo | Máximo |
|---|---|---|---|---|
| Messi o Cristiano | 6 | 30.094 | 25.019 | 36.826 |
| Otra figura (Neymar no ha salido aún) | 7 | 5.432 | 1.407 | 8.501 |
| Ninguna | 13 | 2.334 | 1.015 | 10.267 |

- El peor vídeo con Messi o Cristiano supera al mejor de los demás. Es una comparación, no un experimento: esos
  vídeos también juntan países con más público (Argentina, Brasil, Portugal, España).
- Antes del 4-dic, con el estilo antiguo, nombrarlos no cambiaba nada (mediana 1.635 frente a 1.569).
- Parejas europeas sin figura mundial (Serbia + Croacia, Suecia + Noruega, Irlandas, Francia + Bélgica): 1.000-1.800.
- Comentarios de Brasil + Portugal: unas diez personas piden a Neymar; una, juntar Argentina, Brasil y Portugal.
- Suscriptores: 1 por cada 1.000 vistas. De ahí el botón «SÍGUEME». Sustituye a la regla de cerrar sin pedirlo, pero
  solo en imagen: la voz y el corte seco siguen igual.

Reglas que salen de esto:
1. Al menos uno de los dos vídeos del día lleva a Messi o a Cristiano.
2. Ninguna pareja sin una figura mundial mientras queden parejas con ella.
3. Ideas con Messi o Cristiano aún sin hacer: Argentina + España (Messi y Yamal), Argentina + Brasil + Portugal
   (pedida), Portugal + Francia (Cristiano y Mbappé), Argentina + Colombia, Argentina + México. Comprobar los datos
   antes del guion.
4. Medir el botón: suscriptores por 1.000 vistas de los vídeos que lo llevan frente a 1,0. Si en 6 vídeos no sube, fuera.
