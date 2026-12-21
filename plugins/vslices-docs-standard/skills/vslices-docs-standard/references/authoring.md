# Autoría documental progresiva: domain-context

## Del recorrido a las evidencias

- Partir de la continuidad buscada, no de una cantidad prevista de archivos. Aplicar las seis preguntas y sus conexiones de `domain-context.yml` en la medida en que revelen conocimiento material.
- Detectar dónde el conocimiento existente permite responder la pregunta raíz de un Document. Conservar el texto de la pregunta base tal como figura en `documents.yml`, pero permitir apartados internos elegidos por el agente. **No reproducir ni exigir el árbol de preguntas hijas** del estándar en esta realización.
- Utilizar `capability-nexus.yml` para componer perspectivas sobre una capacidad solamente si tal composición contribuye a entenderla. Sus seis Documents son recomendaciones, no archivos obligatorios.
- Un único Document puede servir a varias preguntas del Path; una pregunta puede aportar a varios documentos; múltiples instancias del mismo tipo son válidas si tienen targets distintos. No duplicar un artefacto porque una recomendación aparezca dos veces.

## Primacía documental y reconciliación temporal

- **Primero el estado vigente**: los Documents contienen definiciones, reglas, límites y excepciones suficientes para consultar y continuar conocimiento sin abrir el JSON de Semantic Pressure. Las referencias a esa fuente permiten auditar, no completan por sí mismas una respuesta insuficiente.
- **Después la trayectoria**: reconstruir revisiones y decisiones posteriores antes de llamar actual a una formulación histórica. Distinguir posición anterior, evidencia o tensión, cambio y posición vigente; separar cierre de la exploración de cuestiones de implementación pendientes.
- Si distintas fuentes discrepan sin una resolución posterior respaldada, documentar el conflicto atribuido y reconocer que la posición vigente no está determinada; no forzar consenso.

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
- **Document**: título/target concreto, tipo, **pregunta base de su tipo y respuesta**, fuentes/referencias; apartados libres para preservar sentido y faltantes. Para nuevos Documents, declarar `artifact.kind: document`, `artifact.type` y `artifact.target` (sujeto concreto explicado); no presuponer que ese sujeto es todo el dominio ni un límite técnico. Los Documents históricos sin target siguen siendo legibles hasta revisión. No copiar la definición del árbol de preguntas dentro del documento.
- **Nexus**: target de la composición, tipo `capability` y enlaces explicados a perspectivas documentales pertinentes. No copiar el contenido de sus miembros. Documentar una perspectiva ausente solo cuando esa ausencia sea material.
- **Relaciones directas**: registrar vínculos justificados entre Documents en `metadata.relates` conforme al contrato normativo, y enlaces legibles entre Nexus/Path y las perspectivas pertinentes sin inventar otros contratos. Los enlaces relativos deben resolver realmente a archivos generados o existentes.

Markdown es la realización de **este skill**; el contrato de `metadata.relates` sí pertenece a Docs Standard. No atribuir al Tooling actual implementación de análisis o propagación de impactos. No imponer nombres de carpetas, esquemas de DB, tipos C# ni componentes técnicos del dominio.

## Revisión de continuidad

1. ¿Puede un lector reconstruir **qué continuidad se quiso preservar** y por qué se eligió el Path?
2. ¿Cada Document responde su pregunta base y distingue conocimiento de hipótesis y ausencia?
3. ¿Se puede recorrer del Path a los artefactos y entre artefactos sin referencias rotas ni destinos inventados?
4. ¿Los tags delimitan ámbitos reales y las relaciones declaran un significado específico y una razón?
5. ¿Las decisiones, cambios de interpretación, contradicciones y cuestiones abiertas conservan procedencia?
6. ¿Se evitaron artefactos sin responsabilidad y la repetición del conocimiento por completar listas?
7. ¿Puede otro agente **comprender el dominio sin abrir las fuentes exploratorias**, y detectar regresiones temporales entre posiciones históricas y vigentes?
8. ¿Puede otro agente identificar **qué documentos revisar primero** ante un cambio, usando relaciones explícitas y sus razones, sin que lo documentado pretenda haber demostrado el impacto?

## DS-04.3 — Autoría por perspectiva normativa
Para cualquier tipo registrado, recuperar su pregunta raíz y procedencia mediante `python scripts/authoring.py payment.authorization behavior`. El resultado es una responsabilidad de autoría, no una instancia documental ni una respuesta. Seleccionar la perspectiva por la necesidad de conocimiento, recuperar el target existente mediante DS-03 y revisar artefactos previos antes de crear. El mecanismo comprueba sintaxis de clave y pertenencia del tipo, no existencia del target ni suficiencia semántica. No exige preguntas hijas ni crea archivos. Los 16 tipos están disponibles para preparar autoría; su calidad semántica requiere evaluación con casos reales. La navegación de Paths de v1 sigue limitada a domain-context.

## DS-05.1 — Interrogación documental progresiva
Partir de la responsabilidad preparada y de las fuentes disponibles. Formular preguntas subordinadas solo cuando una necesidad material de explicación lo justifique; registrar su razón y, cuando corresponda, su pregunta padre. El agente elige las preguntas, no el script. El plan puede comenzar vacío y terminar sin preguntas subordinadas si la respuesta raíz es suficiente. `scripts/interrogation.py` ofrece start/add_question como mecanismo experimental en memoria, con IDs estables durante la evolución del plan, rechazo de duplicados léxicos y padres inexistentes. No es un historial de descubrimiento, no persiste Documents, no valida relevancia semántica ni genera respuestas. Si falta conocimiento que exige investigación o decisión externa, reconocer la carencia y remitir al proceso de descubrimiento pertinente; no inventar conocimiento. Próximo incremento: respuestas sustentadas, faltantes y criterios de cierre.

## DS-05.2 — Respuestas y procedencia
`interrogation.answer(plan, question_id, text, sources)` registra una respuesta vigente, con None para la raíz o el UUID de una pregunta subordinada. Exige contenido y al menos una referencia con kind/locator. Para los tres modelos reconocidos (kind semantic-pressure, work-semantics-modeling, system-realizations-modeling), exige además schemaVersion, contextId, revision, elementId e interpretationId (identificador de respuesta aceptada o interpretación, según fuente). Estos nombres son una proyección experimental, no un cambio a los esquemas de origen. El agente debe recuperar los valores reales y verificar la autoridad de la fuente; no inventarlos. Si no están disponibles, conservar la carencia para DS-05.3. La operación devuelve una copia y reemplaza la respuesta vigente sin crear historial paralelo. No verifica que la fuente exista o sustente la afirmación; tampoco resuelve contradicciones ni persiste Documents.

## DS-05.3 — Limitaciones del conocimiento
`limit` distingue partial (con respuesta sustentada), unknown, conflicting (dos o más posiciones distintas con fuentes propias) y not-applicable. Exige razón; las fuentes revisadas pueden estar vacías si no existen. No convierte ausencia en respuesta. Una respuesta posterior elimina la limitación vigente; no constituye prueba automática de resolución semántica. Para unknown, conflicting y not-applicable se retira la respuesta vigente del plan devuelto; el estado anterior permanece intacto y las posiciones en conflicto deben proporcionarse explícitamente. No es historial de descubrimiento ni persistencia definitiva. El agente debe preservar conocimiento no afectado y justificar cambios materiales al actualizar Documents existentes.
