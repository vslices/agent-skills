# DI-11.2 — Consumo documental de capacidades

Fecha: 2026-12-21. Continuidad: DI-11.1. Contratos examinados en agent-skills 5840572c76593957c22cb0e85e57e679e9b641d4. No se introduce un segundo modelo, formato de grilla ni dependencia obligatoria.

## Entrada y recuperación

Aceptar especificación directa suficiente o grilla íntegra de Docs Standard. Con Knowledge Reader, usar el registro y alcance reales:

```sh
python reader.py --registry REGISTRY --root ROOT --mode native --complete find-grids --tag capability
python reader.py --registry REGISTRY --root ROOT --mode native --complete get-grid ARTIFACT FRAGMENT --expect-snapshot SNAPSHOT
```

Filtrar por targetId, perspectiva, contextId y elementId cuando se conozcan; paginar hasta resolver identidad. El tag clasifica, no acredita kind ni suficiencia. Confirmar grid.kind=capability y perfil system-realizations-grid-v1. Mantener el snapshot devuelto por la primera consulta en todas las expansiones; ante cambio, reiniciar lectura explícitamente. Native, auto y cached son alternativas del lector, no fases. Si hay ambigüedad o falta de documentos, no seleccionar por mayor revisión ni reconstruir datos ausentes. Un resultado no encontrado con alcance incompleto no prueba inexistencia.

## Interpretación sin pérdida

Seleccionar currentInterpretationId de cada registro, respetando estado y efecto; conservar propuestas e historial como evidencia, no obligaciones vigentes. La raíz capabilityValue admite únicamente name, need, operations y guarantees (todos opcionales en schema). No exigir campos inputs, outputs, conditions o contracts dentro de esa raíz: entradas/salidas se recuperan de operaciones, compromisos, relaciones y anexos; condiciones y contratos son elementos propios. No inventar una firma desde un nombre. Las relaciones incidentes incluyen endpoints disponibles, no cierre transitivo; seguir referencias documentales y recuperar grillas adicionales cuando la obligación lo requiera. No asumir que toda relación histórica está vigente.

| Pregunta de desarrollo | Evidencia a recuperar |
|---|---|
| Qué permite hacer y para quién | need, operaciones, Features relacionadas |
| Qué recibe y devuelve | operaciones, compromisos de Contract, Spaces y anexos pertinentes |
| Cuándo es admisible | Condition.meaning, Contract.conditions, contexto de Feature |
| Qué debe cumplir la implementación | capability.guarantees, Contract.guarantees y compromisos aplicables |
| Qué falta o discrepa | preguntas abiertas, consecuencias pendientes, limitaciones de pregunta y ancestros, anexos, interpretaciones alternativas |
| Qué se ha comprobado | evidencia de pruebas por proveedor, versión, entorno y alcance; no inferirla de la grilla |

Campo omitido no equivale a vacío, desconocido no equivale a no aplicable. Una lista explícitamente vacía tampoco prueba que el modelo sea exhaustivo. Partial permite trabajar en obligaciones sustentadas; Defined no certifica suficiencia ni cumplimiento. Si hay tensión entre anexos y grilla, conservar ambas fuentes y resolver autoridad antes de realizar la obligación afectada. No modificar documentación ni modelo como efecto de leer.

## Salida de consumo

Entregar una lectura de trabajo (no nuevo artefacto canónico ni esquema obligatorio): capacidad e identidad; operaciones con significado y tipos sustentados; condiciones; garantías requeridas por implementación; relaciones y dependencias pertinentes; vacantes que bloquean una decisión concreta; evidencia disponible y alcance. Trazar cada obligación a artifactId, fragmentId, revisión/digest documental, contextId, elementId, sourceRevision/sourceDigest y sourceIndex/puntero exacto o fragmento anexo. Para especificación directa citar su ubicación real sin fabricar identificadores. Mantener garantía requerida separada de resultado de prueba (verificada, incumplida, no verificada). No formalizar garantías en el contrato de código. DI-11.3 decidirá expresión ejecutable; DI-11.4–05 realizarán y verificarán proveedores.

## Contraste con evidencia existente

- DI-07/08: tests/test_realization_grid_interoperability.py recupera Capability c, Contract k y relación r3; preserva operaciones, garantías, identidad, fuentes y contexto en tres modos sin fuente original. La prueba aprobada en CI #207 (50905275119) sustenta recuperación, no interpretación semántica autónoma.
- DI-09/10: tests/realization-development/prepare.py genera ReadAvailability, recupera el documento tras eliminar el contexto y Program.cs consume su interpretación vigente. CI 50910119449 aprobó la realización. Need: observar cantidad; operación: leer disponibilidad una vez y propagar fallo; garantía: cantidad no negativa del proveedor controlado, sin reserva. Feature AssessRequest aporta condición contextual y Space RequestedUnits aporta rango de solicitud, no rango universal de disponibilidad. El test de Work acredita lectura y fallo en el proveedor controlado; no acredita disponibilidad real ni durabilidad.
- Caso de contraste para futura evaluación: una Capability WritePoint con garantía de persistencia tras reinicio y otra interpretación propuesta sin esa garantía. Conservar la vigente, no elegir propuesta por conveniencia. Si el contrato no precisa qué reinicio (proveedor, proceso, servidor), registrar vacante; no prometer durabilidad general. Si el proveedor es memoria, no atribuirle esa garantía. Este caso es un criterio semántico propuesto, no prueba ejecutada.

## Cierre

El consumo documental reutiliza las superficies ya realizadas y probadas. No se necesita modificar SRM, DS o KR para este incremento. No se reejecutó CI ni se hizo evaluación independiente de agente; se inspeccionaron contratos efectivos y se reutilizó evidencia de DI-07–10. La referencia se incorporará a Capability Development en DI-11.6. No se crea la skill antes de sus restantes incrementos.
