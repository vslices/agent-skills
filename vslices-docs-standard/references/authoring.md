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

## Procedimiento de reconciliación de conocimiento

Antes de representar el estado actual de una afirmación que evolucionó:

1. **Determinar la posición inicial**: registrar qué se afirmaba, quién lo sostuvo y bajo qué autoridad, sin presumir que sigue vigente.
2. **Recorrer correcciones posteriores**: consultar respuestas actuales, historia de cada respuesta, aprobaciones, consecuencias y eventos de actividad; un resumen narrativo puede quedar desactualizado.
3. **Distinguir transición de resultado**: una propuesta de cierre no equivale a cierre efectivo; un cierre de exploración no determina necesariamente decisiones técnicas o de implementación.
4. **Expresar el estado documentable**: describir interpretación vigente, límite de autoridad y pendientes verdaderos; conservar cambios históricos por referencia o en un Decision Record cuando corresponda.
5. **Revisar contradicciones**: si la fuente no permite ordenar o resolver afirmaciones, declarar la tensión atribuida en vez de elegir arbitrariamente.

**Caso regresivo R35:** `orientation.text` todavía dice que la revisión final de autenticación permanece abierta. En la secuencia de eventos, R33 propone el cierre y R34 confirma `closed`; R35 puede añadir conocimiento sin reabrir la actividad. No describir R33 como cierre efectivo ni presentar la frase desactualizada como pendiente actual. Mantener separados los asuntos de implementación no determinados.

## Fidelidad entre preguntas y responsabilidades

Al materializar un Path, conservar **ID y texto normativos** de `domain-context.yml`. Preguntas nuevas o específicas del caso son subpreguntas *derivadas*, explícitamente distinguidas, no sustituciones de `domain-language`, `domain-concepts` o `domain-capabilities`.

Antes de crear un Document, comprobar que su **tipo** y su respuesta corresponden a la **pregunta raíz normativa** de `documents.yml`, no solo a un tema cercano. Si un Context Document reúne exclusivamente reglas de gobernanza, considerar otro tipo o redistribuir el conocimiento, en vez de renombrar la pregunta.

**Contraejemplo de sustitución:** `domain-consumers` pregunta qué *productos o servicios* utilizan los significados del dominio. Registro, invitación y recuperación son comportamientos o actividades; no constituyen por sí solos una lista de consumidores. Si la fuente no identifica consumidores, conservar esa carencia en el Path.

## Procedencia y portabilidad como parte de autoría

- Nunca fabricar IDs de respuestas, consecuencias o eventos por similitud de nombre. Comprobar identificador exacto y clase de fuente; una referencia correcta en forma puede tener tipo o estado incorrecto.
- Referenciar decisiones o posiciones con sus autores y estado actual cuando importen, sin confundir una propuesta de un agente con aprobación de una persona.
- Evitar referencias locales absolutas a `C:\\Users\\...` y carpetas privadas de descarga. Para entrega portable, emplear una referencia al archivo fuente adjunto o una localización relativa incluida efectivamente; si no existe, declarar el límite de portabilidad.
- Comprobar rutas y fuentes **por separado** de la suficiencia explicativa del Document: el lector debe entender el conocimiento vigente aunque luego audite sus respaldos.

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
9. ¿Se conservaron **IDs y preguntas normativas** del Path, diferenciándolos de las preguntas contextuales o derivadas?
10. ¿Cada cita existe y es del tipo correcto? ¿Se evitaron rutas absolutas privadas en el artefacto portable?
11. ¿Se distinguieron correctamente **cierre propuesto, cierre confirmado y asuntos de realización todavía abiertos**, sin reutilizar resúmenes históricos como estado actual?
