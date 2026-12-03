# Autoría documental progresiva: domain-context

## Del recorrido a las evidencias

- Partir de la continuidad buscada, no de una cantidad prevista de archivos. Aplicar las seis preguntas y sus conexiones de `domain-context.yml` en la medida en que revelen conocimiento material.
- Detectar dónde el conocimiento existente permite responder la pregunta raíz de un Document. Conservar el texto de la pregunta base tal como figura en `documents.yml`, pero permitir apartados internos elegidos por el agente. **No reproducir ni exigir el árbol de preguntas hijas** del estándar en esta realización.
- Utilizar `capability-nexus.yml` para componer perspectivas sobre una capacidad solamente si tal composición contribuye a entenderla. Sus seis Documents son recomendaciones, no archivos obligatorios.
- Un único Document puede servir a varias preguntas del Path; una pregunta puede aportar a varios documentos; múltiples instancias del mismo tipo son válidas si tienen targets distintos. No duplicar un artefacto porque una recomendación aparezca dos veces.

## Estados de conocimiento, sin introducir una nueva máquina normativa

| Situación observada | Conservación correcta |
| --- | --- |
| Suficiente para la pregunta base | Documentar la respuesta y su sustento. |
| Parcial | Documentar lo conocido y delimitar explícitamente qué falta y por qué importa. |
| Falta conocimiento material | Declarar «No determinado con las fuentes disponibles», conservar la pregunta relevante y las fuentes revisadas; no inventar respuesta ni generar automáticamente un Document vacío. |
| Hay conflicto entre fuentes | Conservar ambas posiciones, atribuciones y tensión, sin producir un falso consenso. |
| No aplica a la continuidad | No exigir el artefacto ni tratar su ausencia como deuda. |

Una pregunta del Path puede quedar sin respuesta y seguir siendo útil. Conservar su ausencia en la **instancia navegable del Path** si todavía no existe una perspectiva documental con una respuesta real. Si una respuesta documental es parcial, registrar la carencia dentro del **Document que posee esa responsabilidad**. No duplicar mecánicamente la misma carencia en cada archivo.

## Representación mínima de salida

- **Punto de entrada del Path** (p. ej., `continuity-path.md`): continuidad y target, tipo `domain-context`, recorrido efectivamente realizado mediante IDs estables de preguntas del YAML, nodos/conexiones significativas, enlaces a Documents/Nexus, preguntas materiales pendientes, fuentes y fecha o versión si se conoce. Mantener la posibilidad de volver a recorrerlo; no convertirlo en un checklist de completitud.
- **Document**: título/target concreto, tipo, **pregunta base de su tipo y respuesta**, fuentes/referencias; apartados libres para preservar sentido y faltantes. Si el entorno tolera front-matter, conservar al menos `artifact.kind: document` y `artifact.type` como identidad de tipo. No copiar la definición del árbol de preguntas dentro del documento.
- **Nexus**: target de la composición, tipo `capability` y enlaces explicados a perspectivas documentales pertinentes. No copiar el contenido de sus miembros. Documentar una perspectiva ausente solo cuando esa ausencia sea material.
- **Índice de relaciones**: puede estar distribuido en el front-matter de los Documents y Nexus, más enlaces visibles en el Path. Los enlaces relativos deben resolver realmente a los archivos generados.

La materialización Markdown y la representación de relaciones son convenios de **este skill**, no afirmaciones de conformidad con una versión ejecutable de Tooling. No imponer nombres de carpetas, esquemas de DB, tipos C# ni componentes técnicos del dominio.

## Revisión de continuidad

1. ¿Puede un lector reconstruir **qué continuidad se quiso preservar** y por qué se eligió el Path?
2. ¿Cada Document responde su pregunta base y distingue conocimiento de hipótesis y ausencia?
3. ¿Se puede recorrer del Path a los artefactos y entre artefactos sin referencias rotas ni destinos inventados?
4. ¿Los tags delimitan ámbitos reales y las relaciones declaran un significado específico y una razón?
5. ¿Las decisiones, cambios de interpretación, contradicciones y cuestiones abiertas conservan procedencia?
6. ¿Se evitaron artefactos sin responsabilidad y la repetición del conocimiento por completar listas?
7. ¿Podría otro agente identificar **qué documentos revisar primero** ante un cambio sin que lo documentado pretenda haber demostrado el impacto?
