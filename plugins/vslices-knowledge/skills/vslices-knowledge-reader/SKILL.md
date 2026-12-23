---
name: vslices-knowledge-reader
description: Recuperar, navegar y contextualizar conocimiento existente en Documents, Nexus y Continuity Paths de VSlices Docs Standard. Usar para consultas de significado documentado, perspectivas, preguntas, respuestas, fragmentos, relaciones y evidencia, sin modificar el conocimiento ni ejecutar exploración o modelado.
---

# VSlices Knowledge Reader

Version: `0.1.0-preview.2`

## Responsabilidad

Recuperar conocimiento documentado preservando condiciones, excepciones, limitaciones, atribución y procedencia. No descubrir significado, modelar trabajo o software, escribir documentos ni evaluar suficiencia epistemológica. No exigir la ejecución de otras skills.

## Lectura progresiva

- Reconocer la intención y el alcance de consulta; pedir aclaración solo ante ambigüedad material no resoluble.
- Localizar targets y perspectivas pertinentes. Distinguir identidad exacta de coincidencia aproximada; no seleccionar silenciosamente entre candidatos ambiguos.
- Recuperar unidades pertinentes y ampliar contexto cuando sea necesario para preservar significado. No imponer un recorrido ni cargar todos los artefactos.
- Navegar Documents por preguntas, respuestas y fragmentos; Nexus por composición y referencias; Paths por puntos y conexiones, conservando ramificaciones, convergencias y ciclos.
- Consultar primero el conocimiento documental autocontenido; abrir fuentes exactas para auditar cuando corresponda.
- Identificar alcance, revisión o instantánea y referencias recuperables en la respuesta. No afirmar vigencia por mera fecha.

Consultar [contrato de lectura](references/reading-contract.md) para profundidad, estados y límites.

## Mecanismos disponibles

Usar `python scripts/reader.py --registry REGISTRY --root ROOT overview` para orientar la consulta; `find-target QUERY` para identidad y `get-artifact ID` para recuperar una instancia. El alcance es un directorio explícito con un registro v2; `--complete` declara cobertura, no la demuestra. Revisar diagnósticos y snapshot en cada resultado. Consultar [lectura nativa](references/native-reader.md). Para recuperar unidades documentales usar `target-artifacts TARGET`, `get-questions ARTIFACT`, `get-question ARTIFACT NODE`, `get-answer ARTIFACT NODE`, `get-fragment ARTIFACT NODE`, `get-question-path ARTIFACT NODE` o `get-subtree ARTIFACT NODE`. Consultar [consultas documentales](references/document-queries.md). Si un fragmento tiene hermanos, recuperar la respuesta completa cuando puedan contener condiciones o excepciones pertinentes. Para navegación entre artefactos consultar [grafos y referencias](references/graph-queries.md). Para recuperar y verificar procedencia consultar [consultas de fuentes](references/source-queries.md). Para localizar candidatos por texto usar `search QUERY` con `--limit`, `--offset`, `--target-id`, `--perspective` y `--kind` opcionales. Consultar [búsqueda](references/search.md). Evaluar pertinencia y recuperar unidades exactas; no tratar puntuaciones como similitud semántica. No inventar operaciones aún pendientes.

Para localizar realizaciones documentadas, usar `list-tags`, `tag-artifacts --tag space`, `find-grids --tag feature` (opcional `--target-id`, `--perspective`, `--context-id`, `--element-id`) y `get-grid ARTIFACT FRAGMENT_ID`. Consultar [grillas y tags](references/grids-and-tags.md). Recuperar el fragmento estructurado íntegro, sus citas, hermanos y limitaciones; ampliar a otras preguntas o referencias cuando proceda. No interpretar tags como dependencias ni asumir que una grilla es vigente o suficiente por aparecer en resultados.

No modificar instancias, registros, fuentes ni proyecciones. El contrato de interoperabilidad es el formato documental, no la ejecución del escritor.

Para modos de acceso y caché derivada consultar [caché](references/cache.md). Usar auto por defecto; native evita la caché; cached exige contenido previamente materializado.

Para continuar una consulta sobre la misma instantánea usar `--expect-snapshot DIGEST`; si cambia, revisar el alcance y recuperar nuevamente las unidades pertinentes. Consultar [continuidad temporal](references/temporal.md). No interpretar una revisión local como orden global ni una rama como garantía de vigencia.

Aplicar [consumo progresivo](references/progressive.md) para seleccionar y ampliar unidades sin perder condiciones, excepciones, atribuciones ni límites. Mantener el digest observado entre pasos; distinguir ausencia de evidencia de ausencia de una regla.
