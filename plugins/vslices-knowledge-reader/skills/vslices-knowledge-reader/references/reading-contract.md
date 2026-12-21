# Contrato de lectura — KR-01

## Profundidad

Overview: identidad, tipo y estructura. Focused: unidades solicitadas. Contextual: unidades, ancestros, condiciones y relaciones pertinentes. Evidential: citas y pasajes exactos disponibles. Complete: artefacto o alcance íntegro solicitado. Componer estas opciones; no tratarlas como etapas obligatorias.

## Estados

Distinguir encontrado, no encontrado dentro del alcance, ambiguo, desconocimiento explícito y conflicto documentado. El silencio no equivale a desconocimiento. No resolver conflictos por autoridad propia. Separar estados semánticos de diagnósticos estructurales: destino fuera de alcance no equivale a destino ausente comprobado; revisión de fuente no disponible no equivale a cita inválida contra snapshot exacto. No inferir ownership ni impacto causal de relaciones.

## Casos de comportamiento

- Una respuesta contiene una excepción en un fragmento hermano: recuperar la excepción pertinente, no presentar la regla como universal.
- Dos targets comparten alias: presentar candidatos e identidades, no escoger por orden.
- Un Nexus carece de preguntas: navegar sus referencias sin inventar una raíz.
- Un Path contiene un ciclo: conservar conexiones y acotar el recorrido, no convertirlo en árbol.
- Una cita apunta a una revisión anterior no disponible: conservar la cita y declarar que no se pudo verificar, sin sustituirla por la revisión actual.
- Una consulta no encuentra una regla en alcance parcial: declarar el alcance; no afirmar inexistencia global ni iniciar Semantic Pressure.

## Contrato de realización vigente

JSON canónico; Markdown como proyección. Lectura nativa Python estándar; caché SQLite opcional, reconstruible, exclusiva del lector y ajena al escritor. Los modos native/cached/auto ofrecen equivalencia en los escenarios verificados sobre la misma instantánea. Verificar vigencia incluyendo cambios sin commit, archivos nuevos/eliminados y cambios de rama. No exigir SQL, FTS5 ni dependencias externas al agente. Consultar cache.md y temporal.md para mecanismos, condiciones y límites efectivos. La regresión y la interoperabilidad fueron verificadas en el PR #14, workflows #186 y #9 (commit 40bd4b6). La evaluación de utilidad semántica mediante uso real permanece pendiente.
