# Grillas de realización — DI-04

La [guía conceptual](https://github.com/the-alive-lab/vslices/blob/main/mechanisms/domain-modeling/usage-guide/system-realizations/02-descubrir-conceptos.md) distingue significado, composición, características y Points de Space; intención, entradas, salidas, pre/postcondiciones de Feature; necesidad, operaciones, contratos, condiciones y garantías de Capability. El esquema preview.2 actual es más pequeño:

| Elemento | Campos de value (opcionales) |
|---|---|
| Space | name, meaning (texto); parts, limits (listas de texto) |
| Point | name, meaning; characteristics (lista) |
| Feature | name, intention, behavior; inputs, outputs, conditions, guarantees (listas) |
| Capability | name, need; operations, guarantees (listas) |
| Contract | name; commitments, conditions, guarantees (listas) |
| Condition | name, meaning |
| Relation | from, predicate, to, justification (IDs de elementos en extremos) |

No existe campo estructurado independiente para pre/postcondiciones, errores, participantes o no aplicabilidad; conservar literalmente lo que haya sido expresado en valores, condiciones, relaciones y preguntas. No inferir esos datos ni imponer predicados nuevos. Campo omitido no equivale a una lista vacía; una lista vacía conocida no demuestra no aplicabilidad. Partial/Defined, efecto, interpretaciones alternativas y trayectoria se preservan; Defined no certifica completitud ni verdad.

`python scripts/grids.py CONTEXT.json ELEMENT_ID --locator LOCATOR` devuelve un fragmento de intercambio (sin ID documental) con texto descriptivo, sources y structured (json-excerpts-v1). La primera entrada es el registro completo del elemento; siguen relaciones explícitas incidentes (también históricas/propuestas), registros de sus extremos disponibles, preguntas/consecuencias directamente asociadas al conjunto y fuentes y eventos seleccionados. Cada entrada contiene sourceIndex y value exacto de la cita correspondiente, con contextId, revision, digest, puntero y anclas. No sintetiza campos ni copia transitivamente todo el grafo. El alcance de la grilla es el elemento íntegro más las relaciones directas observadas; las referencias a otras responsabilidades, dependencias de consecuencias o fuentes externas pueden necesitar consulta adicional. La ausencia de relación no demuestra ausencia semántica. No reescribe el contexto ni convierte una interpretación pendiente o inválida en vigente.

La salida conserva todas las interpretaciones del elemento y de los registros relacionados, no solo la seleccionada. La integridad es comprobable contra la instantánea exacta, no prueba de suficiencia del modelo. Docs Standard podrá incorporar esos registros como contenido autocontenido sin ejecutar SRM ni modificarlo.

DI-07 declara `structured.profile: system-realizations-grid-v1` para identificar las exportaciones sin depender del texto descriptivo. Se preserva `format: json-excerpts-v1`; los registros y sus citas no cambian. La copia documental debe conservar el bloque íntegro.
