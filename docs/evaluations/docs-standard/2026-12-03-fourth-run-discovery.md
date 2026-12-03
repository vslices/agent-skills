# Cuarta ronda — Discovery con agentes activos (2026-12-03)

**Evidencia:** ZIP `fourth-run.zip` aportado por Hernán en la conversación; **el ZIP no se versiona en este repositorio**. Contraste con `third-run(1).zip` y R35 de la misma conversación.

**Alcance:** inspección de cuatro entregas Medium, front-matter, enlaces, citas con identificador visible, selección de preguntas, cronología y ejemplos de revisión de impacto. No se conoce de estas carpetas la versión exacta de Skill efectivamente instalada ni una traza de comandos: **no atribuir causalidad a la actualización del script bilateral ni afirmar que se utilizó**.

## Resultado cuantitativo

| Configuración | Documents R3 → R4 | Aristas R3 → R4 | Pares bilaterales R4 | Pares relacionados R4 |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.6 Luna Medium | 5 → 5 | 10 → 4 | 0 | 4 de 10 |
| GPT-6 Luna Medium | 4 → 4 | 10 → 10 | 4 | 6 de 6 |
| GPT-6.1 Terra Medium | 4 → 5 | 5 → 4 | 0 | 4 de 10 |
| GPT-6.2 Sol Medium | 6 → 6 | 9 → 6 | 0 | 6 de 15 |
| **Total** | **19 → 20** | **34 → 24** | **4** | — |

- **0 enlaces Markdown locales rotos**, **0 destinos locales de `metadata.relates` rotos**, **0 IDs inexistentes detectados** en referencias expresadas con los prefijos `a-`, `c-`, `q-`, `event-` y `topic-`. Esta comprobación **no** verifica que cada referencia respalde lo que se afirma.
- Las cuatro entregas incluyen `domain-language`, `domain-concepts`, `domain-behaviors`, `domain-capabilities`, `domain-consumers` y `context-boundaries` como recorrido del `domain-context`.
- Las cuatro mantienen desconocidos los consumidores concretos, en vez de tratarlos como operaciones de registro/invitación.
- Solo Terra incluye una copia completa de R35 dentro del ZIP; su hash SHA-256 coincide con el archivo base `8dd8c5f6db616a62f171e3a274e04b5b8222e4514096d14d577603a2fbb023b9`. Los otros tres remiten a R35 como fuente adjunta externa.

## Evaluación por agente

### GPT-5.6 Luna — mejora estructural con regresión de precisión temporal

Baja de diez a cuatro aristas y sus cinco Documents responden, a primera vista, preguntas propias de sus tipos. Incluye Continuity Path, Nexus y registro explícito de fuente. Reconoce que el estado vigente es exploración `closed`, y que la realización técnica sigue abierta.

**Tensión verificable:** `documents/decision-record.md` dice «En las transiciones posteriores de R35, el usuario confirmó suficiencia [...] y confirmó el cierre» sin identificar R33 (propuesta de cierre) y R34 (transición confirmada a `closed`). Los archivos de esta entrega no mencionan literalmente R33 ni R34. No es una atribución demostrablemente falsa del estado final, pero se pierde precisión respecto de la tercera ronda y del historial de eventos. Clasificar como **DS-E01: regresión de trazabilidad temporal**, no como reapertura inventada.

### GPT-6 Luna — sigue siendo el explorador prioritario de selectividad

Permanece en diez aristas entre cuatro Documents, pero ahora conecta **los seis pares posibles**, con **cuatro pares bidireccionales**. La tercera ronda conectaba solo cinco pares (los cinco bidireccionales). Por tanto la densidad numérica sigue 10/12, pero crece la cobertura no dirigida de 5/6 a **6/6**.

La relación inversa no es necesariamente errónea: `tenancy-y-autoridad.md → decisiones-y-estado.md: se-funda-en` puede coexistir con `decisiones-y-estado.md → tenancy-y-autoridad.md: registra-decisiones-sobre`, dado que son predicados distintos y hay razones distintas. El defecto no es su reciprocidad per se, sino la necesidad de **una prueba focalizada con controles negativos** para evaluar utilidad y falsos positivos. El helper de vínculos bilaterales no decide la pertinencia de ninguna arista.

La cronología R33/R34/R35 y la procedencia están mejor especificadas; los consumidores siguen reconocidos como desconocidos.

### GPT-6.1 Terra — posible campeón por rendimiento marginal de Discovery

Produce cinco Documents (antes cuatro), cuatro aristas (antes cinco), sin trasladar `participa-en` de una relación de entidades a la de Documents. Reconciliación explícita R33 `closureProposed` → R34 `closed`; fuente R35 integral y verificable. Incluye prueba propia de cambio localizado con candidato a revisión y descarte de `tenancy.md` por falta de dependencia directa.

No se detectó un nuevo defecto específico en la revisión focalizada. Su autocomprobación no sustituye una evaluación ciega y no establece superioridad general. **Candidato a jubilación de Discovery** si se confirma que su costo marginal de nuevos hallazgos sigue siendo bajo; preservar como baseline.

### GPT-6.2 Sol — candidato a jubilar de Discovery

Baja de nueve a seis aristas con seis Documents y conserva Nexus navegable. Documenta explícitamente las transiciones R33/R34, la consolidación R35, las preguntas normativas del Path y la falta de consumidores concretos. Incluye una prueba propia de cambio hipotético (correo compartido por dos cuentas), revisa `cuentas.md` y `autenticacion.md`, descarta `tenancy.md` como impacto directo.

No se encontró un fallo nuevo que aporte una clase de error adicional en esta ronda. **Candidato a jubilación de Discovery**, preservando su utilidad como control positivo; la comprobación semántica independiente no está cerrada.

## Decisiones experimentales sugeridas

1. **Mantener GPT-6 Luna en Discovery**: principal caso activo DS-E04, ahora más informativo (6/6 parejas conectadas, cuatro recíprocas).
2. **Mantener GPT-5.6 Luna una ronda focalizada**: probar DS-E01 con una rúbrica que exija secuencia y procedencia, no solo estado final; evitar sobrecontar un defecto conocido como defecto nuevo.
3. **Considerar jubilación de GPT-6.1 Terra y GPT-6.2 Sol**: poco rendimiento marginal de *nuevas clases* en esta ronda. Conservar los resultados como baselines de Improvement; reactivación contextual.
4. **Hacer Improvement controlado**: fijar exactamente versión de Skill, prompt, contexto R35, herramientas y rúbrica; presentar cambios focales y controles negativos a lectores independientes. No afirmar que el script bilateral mejoró la calidad sin evidencia de invocación y de comportamiento.
5. **Investigar pertinencia documental**: cuatro aristas vs diez no implica automáticamente mayor calidad. La semántica requiere examen de razones y casos de cambio adversario.

**Conclusión:** mejora observable de parsimonia en 3/4 configuraciones y mantenimiento de coherencia estructural. Solo Luna 6 conserva una presión significativa sobre selectividad; Luna 5.6 aporta una regresión de precisión histórica. El resto se acerca al umbral práctico de campeones de Discovery, sin certificación de calidad ni inferencia estadística.
