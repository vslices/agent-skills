# DI-09/10 — Realización de referencia

Fixture sintético y deliberadamente acotado: cantidad solicitada entera 1–100; igualdad por valor. AssessRequest recibe el Space, consulta disponibilidad una vez, acepta exactamente si la cantidad no excede lo observado, y propaga fallos de lectura. No reserva, no persiste, no promete atomicidad o durabilidad.

prepare.py usa CLI SRM, escritor DS y KR real. Elimina la fuente antes de recuperar los tres documentos. La realización C# fue escrita interpretando las obligaciones documentadas; no es un generador automático ni una evaluación ciega de otro agente. Program.cs contrasta las obligaciones con el paquete recuperado y ejecuta leyes y pruebas. El proveedor controlado solo verifica Work, no DI-11. La elección de C# int y record es una realización del fixture, no una norma general. No hay estado evolvable ni ausencia de salida en este caso. Pruebas de evolución y Option quedan fuera de este caso, no fuera de las skills.

Framework fijado en bc3cb174d673231de16b716b9b224c4032f87afa (LanguageExt.Core 5.0.0-beta-78). Se compila contra ProjectReference del código exacto, no contra una release inferida. SM008 exige DiscreteSpace nominal; corregida enumeración histórica de la skill.

## Trazabilidad

El paquete recuperado contiene artifactId, fragment.id, revision, digest, contextId, sourceRevision, sourceDigest y citas exactas. El programa consume ese paquete. Space: units/units-i, value.limits y value.meaning → RequestedUnits.Transform, igualdad, testigos y leyes. Feature: assess/assess-i, value.inputs/outputs/behavior/conditions/guarantees → Request, Response, Get y pruebas de frontera, ejecución diferida y fallo. Capability: availability/availability-i, value.operations/guarantees → Algebra mínimo y proveedor controlado. Las relaciones input-link y capability-link preservan la dependencia semántica sin introducir ownership ajeno. Los identificadores documentales concretos se generan en cada fixture y se conservan en realization-input.json como evidencia CI.

No se identificó necesidad de cambiar el modelo del fixture; discrepancia de instrucciones SM008 corregida. La validación de proveedor real y otros escenarios de desarrollo se mantiene abierta para DI-11/14. No afirmar corrección exhaustiva por leyes estructurales.
