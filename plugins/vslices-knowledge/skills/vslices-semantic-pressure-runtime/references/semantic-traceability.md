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
