# Trazabilidad semántica del Runtime

Mapa de mantenimiento del inventario SP01–SP22 y R01–R32 del bootstrap de optimización. Las filas identifican dónde se conserva la responsabilidad en Runtime; no convierten IDs de planificación en términos canónicos de Method. La skill original permanece como referencia histórica comparativa y no se modifica.

## Inventario SP

| ID | Responsabilidad | Ubicación resultante |
|---|---|---|
| SP01 | Identidad y propósito | [SKILL.md: orientación y autoridad](../SKILL.md) |
| SP02 | Activación explícita | [SKILL.md: orientación y autoridad](../SKILL.md); optimización de carga selectiva, H06 |
| SP03 | Autoridad y orientación | [SKILL.md: orientación y autoridad](../SKILL.md) |
| SP04 | Continuidad y recuperación | [SKILL.md: orientación y autoridad y cierre](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| SP05 | Selección semántica | [SKILL.md: exploración](../SKILL.md) |
| SP06 | Navegación de ramas | [SKILL.md: exploración](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| SP07 | Interacción y agrupación | [SKILL.md: interacción](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| SP08 | Proposición autónoma | [SKILL.md: interacción](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| SP09 | Aceptación y suficiencia | [SKILL.md: interacción y resolución](../SKILL.md); [state-machines.md](state-machines.md) |
| SP10 | Evolución e historia | [SKILL.md: resolución y evolución](../SKILL.md); [state-machines.md](state-machines.md) |
| SP11 | Consecuencias | [SKILL.md: consecuencias e incongruencias](../SKILL.md); [state-machines.md](state-machines.md) |
| SP12 | Incongruencias | [SKILL.md: consecuencias e incongruencias](../SKILL.md); [semantic-review.md](semantic-review.md) |
| SP13 | Persistencia | [SKILL.md: persistencia y herramientas](../SKILL.md); [lifecycle.md](lifecycle.md) |
| SP14 | Consulta selectiva | [SKILL.md: persistencia y herramientas](../SKILL.md); [query.md](query.md) |
| SP15 | Mutación | [SKILL.md: persistencia y herramientas](../SKILL.md); [mutation.md](mutation.md) |
| SP16 | Validación | [lifecycle.md](lifecycle.md); [recovery.md](recovery.md) |
| SP17 | Diagnóstico | [SKILL.md: continuidad, revisión y cierre](../SKILL.md); [diagnosis.md](diagnosis.md); [semantic-review.md](semantic-review.md) |
| SP18 | Cierre | [SKILL.md: continuidad, revisión y cierre](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| SP19 | Límites respecto de Method | [SKILL.md: orientación y autoridad](../SKILL.md); [provenance.md](provenance.md) |
| SP20 | Colaboración entre skills | [SKILL.md: orientación y autoridad](../SKILL.md) |
| SP21 | Procedencia externa granular | [external-provenance.md](external-provenance.md) |
| SP22 | Mantenimiento y pruebas | [provenance.md](provenance.md); scripts de prueba Runtime |

## Inventario R

| ID | Responsabilidad | Ubicación resultante |
|---|---|---|
| R01 | Estructura JSON | [lifecycle.md](lifecycle.md); `assets/context.schema.json` |
| R02 | Contratos de consulta | [query.md](query.md) |
| R03 | Contratos de mutación | [mutation.md](mutation.md) |
| R04 | Evidencia de aprobación | [SKILL.md: interacción y consecuencias](../SKILL.md); [state-machines.md](state-machines.md); [mutation.md](mutation.md) |
| R05 | Concurrencia y atomicidad | [lifecycle.md](lifecycle.md); [recovery.md](recovery.md) |
| R06 | Importación histórica | [SKILL.md: orientación](../SKILL.md); [recovery.md](recovery.md) |
| R07 | Activación, transferencia y cierre | [SKILL.md: orientación y cierre](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| R08 | Matriz de preguntas emergentes | [interaction-patterns.md](interaction-patterns.md) |
| R09 | Agrupación y carga cognitiva | [SKILL.md: interacción](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| R10 | Formularios y alternativas | [SKILL.md: interacción](../SKILL.md); [interaction-patterns.md](interaction-patterns.md) |
| R11 | Autoría, aceptación y suficiencia | [SKILL.md: interacción y resolución](../SKILL.md); [state-machines.md](state-machines.md) |
| R12 | Revisión de continuidad | [SKILL.md: continuidad](../SKILL.md); [interaction-patterns.md](interaction-patterns.md); [semantic-review.md](semantic-review.md) |
| R13 | Evaluación comparativa | [provenance.md](provenance.md), como plan histórico pospuesto; no ejecutado |
| R14 | Transiciones de respuestas | [state-machines.md](state-machines.md) |
| R15 | Estado derivado de pregunta | [state-machines.md](state-machines.md) |
| R16 | Transiciones de orientación y actividad | [state-machines.md](state-machines.md) |
| R17 | Transiciones de consecuencias | [state-machines.md](state-machines.md) |
| R18 | Significado de estados y efectos | [SKILL.md: resolución](../SKILL.md); [state-machines.md](state-machines.md) |
| R19 | Fuentes históricas | [provenance.md](provenance.md) |
| R20 | Distribución de autoridad | [SKILL.md: orientación y autoridad](../SKILL.md); [provenance.md](provenance.md) |
| R21 | Divergencia de Method | [provenance.md](provenance.md) |
| R22 | Decisiones técnicas v1 | [provenance.md](provenance.md) |
| R23 | Procedimiento de revisión | [SKILL.md: continuidad](../SKILL.md); [interaction-patterns.md](interaction-patterns.md); [semantic-review.md](semantic-review.md) |
| R24 | Coherencia | [semantic-review.md](semantic-review.md) |
| R25 | Cohesión | [semantic-review.md](semantic-review.md) |
| R26 | Continuidad | [semantic-review.md](semantic-review.md); [interaction-patterns.md](interaction-patterns.md) |
| R27 | Alcance incremental/integral | [diagnosis.md](diagnosis.md) |
| R28 | Validación estructural | [lifecycle.md](lifecycle.md) |
| R29 | Contrato de referencias externas | [external-provenance.md](external-provenance.md) |
| R30 | Hashes, punteros y anclas | [external-provenance.md](external-provenance.md) |
| R31 | Fidelidad, vigencia y autoridad | [SKILL.md: orientación](../SKILL.md); [provenance.md](provenance.md); [external-provenance.md](external-provenance.md) |
| R32 | Registro de revisiones externas | [external-provenance.md](external-provenance.md) |

## Revisión de conservación

El Runtime mantiene las responsabilidades permanentes en ocho bloques del núcleo; las transiciones y contratos operativos siguen en referencias ejecutables. La interacción ordinaria no depende de leer patrones especializados. El agente debe reconocer la condición de uso desde las referencias del núcleo: exploración dudosa, modalidad que reduce fricción, ambigüedad/incompatibilidad, decisión de aceptación/suficiencia o revisión de continuidad. La trazabilidad de este mapa no acredita por sí sola equivalencia de comportamiento en LFM3; no se realizó evaluación conductual.

## Correcciones focalizadas H05.1

Estos IDs nombran observaciones de la revisión H05.1; no son los R14–R17 del inventario original de bootstrap.

| Observación | Diferencia H05 → corrección | Ubicación y recuperación |
|---|---|---|
| H05.1 R14 — iniciativa autónoma | H04.1 decía que el agente proponga con evidencia suficiente; H05 solo retenía el límite de aprobación. Se restituye iniciativa positiva, `Pending`, autoría/procedencia y aprobación humana. Proponer no confirma suficiencia. | Núcleo, [interacción](../SKILL.md#3-interaccion). No requiere referencia para decidir si proponer. |
| H05.1 R15 — cierre | H04.1 explicitaba condición, propuestas por resolver y conducta si el cierre se rechaza; H05 solo reservaba la decisión final al usuario. Se recuperan esas condiciones y el retorno a orientación. | Núcleo, [continuidad, revisión y cierre](../SKILL.md#8-continuidad-revision-y-cierre). [interaction-patterns.md](interaction-patterns.md), [diagnosis.md](diagnosis.md) y [semantic-review.md](semantic-review.md) amplían la revisión integral. |
| H05.1 R16 — procedencia externa | El contrato ya conserva identidad, URI, rol, revisión de snapshot, fuente local nueva por revisión, no retargeting, separación de IDs y límites de fidelidad/autoridad. | El núcleo da condición explícita antes de registrar, reutilizar o citar snapshots; recupere [external-provenance.md](external-provenance.md). [mutation.md](mutation.md) solo al registrar la fuente mediante operación. |
| H05.1 R17 — patrones | H05 conserva los detalles; se hacen directas en el núcleo selección/autoría, suficiencia, alternativas no elegidas y preferencia de modalidad. La referencia queda para procedimientos de integración, ambigüedad, dependencias, formularios y revisión detallada. | Núcleo, [interacción y resolución](../SKILL.md#3-interaccion) y [resolución](../SKILL.md#4-resolucion); recupere [interaction-patterns.md](interaction-patterns.md) ante selección modificada, forma especializada o revisión detallada; [state-machines.md](state-machines.md) para absorción/transición. |

## Recorridos documentales H05.1

Recorrido manual de instrucciones, sin sesiones de LLM. «Core basta» significa que la orientación de conducta cabe en SKILL.md; no elimina contratos deterministas si luego se ejecuta una operación.

| Escenario | Instrucción suficiente en el núcleo | Referencia adicional y momento |
|---|---|---|
| Evidencia suficiente para proponer | Sí: proponer autónomamente, `Pending`, autoría/procedencia, no aceptar sin aprobación. | Ninguna para formular; [mutation.md](mutation.md) si se registra. |
| Respuesta humana directa y clara | Sí: registrar sin reconfirmar, salvo ambigüedad, inferencia o contradicción. | [mutation.md](mutation.md) al persistir. |
| Selección de propuesta existente | Sí: conservar identidad/autoría y registrar selección como evidencia cuando corresponda, sin duplicar. | [state-machines.md](state-machines.md) y [mutation.md](mutation.md) al confirmar estado y persistir. |
| Modificación de una alternativa | Sí: preservar la aportación y no asumir suficiencia. | [interaction-patterns.md](interaction-patterns.md) para el patrón; [state-machines.md](state-machines.md) para integración/absorción; [mutation.md](mutation.md) para escritura. |
| Respuesta aceptada pero insuficiente | Sí: aceptación no implica suficiencia; continuar presión material y pedir confirmación de suficiencia cuando corresponda. | [state-machines.md](state-machines.md) si hay transición; [mutation.md](mutation.md) para persistir. |
| Preguntas independientes agrupables | Sí: agrupar si reduce carga y esperar dependencias. | [interaction-patterns.md](interaction-patterns.md) si modalidad estructurada o dependencias complejas aportan valor. |
| Alternativas no seleccionadas | Sí: no inferir rechazo, no exigir decisión sobre cada una ni presentar todo `Pending` como trabajo. | [interaction-patterns.md](interaction-patterns.md) si la procedencia de pendientes necesita presentación detallada. |
| Citar nueva revisión externa | Sí: condición de consultar antes de registrar/reutilizar/citar y prohibición de retargeting o inferencia de autoridad. | [external-provenance.md](external-provenance.md); [mutation.md](mutation.md) al añadir fuente local. |
| Presión material agotada | Sí: revisión integral antes de proponer cierre y decisión humana. | [diagnosis.md](diagnosis.md), [semantic-review.md](semantic-review.md), [interaction-patterns.md](interaction-patterns.md) para evidencia/recorrido; [query.md](query.md) para recuperación selectiva. |
| Falta conocimiento externo indispensable | Sí: comunicar límite; no inferir suficiencia del conocimiento existente. Si se propone cierre, aplicar revisión integral. | [diagnosis.md](diagnosis.md), [semantic-review.md](semantic-review.md) y [interaction-patterns.md](interaction-patterns.md) para revisión; [external-provenance.md](external-provenance.md) si se cita una fuente. |
| Usuario rechaza el cierre | Sí: preguntar qué falta y revisar orientación si corresponde. | [interaction-patterns.md](interaction-patterns.md) para recorrido; [state-machines.md](state-machines.md) y [mutation.md](mutation.md) solo al cambiar orientación/actividad. |

### Inferencias materiales restantes

- «Evidencia suficiente para proponer» continúa siendo juicio del agente, distinto de la suficiencia de respuesta que puede requerir confirmación humana.
- El Runtime verifica estructura y transiciones, no autenticidad de aprobación, selección semántica, suficiencia ni calidad de evidencia.
- La elección de agrupar o usar formulario depende de la carga, dependencias, capacidades reales y preferencias; no hay umbral mecánico ni se ensayó conductualmente.
- El cierre cuando falta conocimiento externo requiere distinguir dependencia indispensable de una mera ausencia de información. El núcleo evita llamar suficiente al conocimiento existente; el agente debe explicar la limitación.
