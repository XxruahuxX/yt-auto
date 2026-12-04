# Análisis de retención · 28-nov-2026

Datos: YouTube Analytics, 35 vídeos públicos con curva de retención (los 2 más recientes aún no tienen datos).
«Vs YouTube» = `relativeRetentionPerformance` medio: 0,50 es la mediana de los vídeos de YouTube de la misma duración.

## Conclusiones

1. **El final es lo que más diferencia hay entre vídeos, y lo controla el guion.**

   | Cómo acaba el vídeo | Vídeos | Siguen al final (mediana) | Vs YouTube | Vistas (mediana) |
   |---|---|---|---|---|
   | Remate de la historia, sin pedir nada | 4 | 44 % | 0,55 | 2.799 |
   | Pregunta para comentar | 20 | 31 % | 0,50 | 1.440 |
   | «Síguenos» | 11 | 23 % | 0,47 | 1.504 |

   El mejor final del canal: «Ahora en el pueblo me llaman El Muro. Nadie sabe que fue con la nariz. Bueno, ahora vosotros sí.» Al acabar sigue el 79 % y la gente lo repite en bucle.
   Los 5 peores finales terminan todos en «Síguenos» o en una pregunta genérica (balón cubo: 10 %; media luna: 18 %; perro: 19 %).
   Ojo: solo hay 4 vídeos con remate. Es una pista fuerte, pero hay que confirmarla.

2. **Los storytime en primera persona son los que mejor retienen.** 3 de los 4 vídeos mejor valorados frente a YouTube son de la serie: «Mentí para jugar la final» (0,72), «Me pusieron de portero como castigo» (0,62) y «El árbitro pitó un penalti inventado» (0,59). Empiezan con un conflicto concreto en la primera frase.

3. **Los «¿Por qué…?» que dan la respuesta en la primera frase retienen peor.** «Esa media luna del área no es decoración. Está ahí por los penaltis» es el peor del canal (0,28). Si la duda se resuelve en el segundo 3, ya no hay motivo para quedarse.

4. **La caída a mitad de vídeo es pequeña y siempre en el mismo sitio: segundos 4-7** (3-7 puntos). Es el salto del gancho a la explicación o al contexto. No es grave.

5. **La duración no penaliza.** Con más duración baja el % medio visto (correlación -0,45), pero frente a vídeos de la misma duración no cambia nada (0,04). Los de 30-40 s tienen la mediana de vistas más alta (2.182).

6. **La retención explica poco las vistas** (correlación 0,2). Lo que más pesa es cuántas veces YouTube enseña el vídeo y cuánta gente no lo desliza. Ese dato («visto frente a deslizado») solo está en YouTube Studio, no en la API.

## Cambios para los próximos guiones

1. **Acabar con un remate de la historia**: un giro o una frase que cierre y conecte con el principio, para que se repita en bucle. Quitar «Síguenos» de la última frase. Si se quiere pedir comentario, que sea dentro del remate (como en «vs»: «¿Para ti quién es el mejor? Comenta: Messi o Cristiano», 61 % al final).
2. **En «¿Por qué…?», no dar la respuesta hasta el final.** Primera frase = pregunta o dato raro. Respuesta en la última escena.
3. **Mantener el storytime en primera persona con conflicto en la primera frase** como formato principal.
4. **Experimento para la regla de 48 h:** 3 vídeos con final de remate frente a 3 con final de pregunta, mismo formato.

## Vídeos con mejor y peor retención

| Vídeo | Vs YouTube | Siguen al final | Vistas |
|---|---|---|---|
| Mentí para jugar la final… y la paré con la nariz | 0,72 | 79 % | 2.425 |
| Messi vs Cristiano: ¿quién tiene más Balones de Oro? | 0,68 | 61 % | 1.050 |
| Me pusieron de portero como castigo | 0,62 | 37 % | 1.528 |
| … | | | |
| Un perro encontró la Copa del Mundo robada | 0,39 | 19 % | 1.209 |
| ¿Y si el balón fuera un cubo? | 0,38 | 10 % | 2.297 |
| ¿Por qué el área tiene una media luna? | 0,28 | 18 % | 1.264 |
