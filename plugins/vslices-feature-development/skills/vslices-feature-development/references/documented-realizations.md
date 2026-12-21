# Desarrollo de Features desde grillas documentadas

Localizar `find-grids --tag feature` con target/perspectiva e identidad de origen cuando sea pertinente, recuperar `get-grid ARTIFACT FRAGMENT_ID --expect-snapshot DIGEST`. Usar registro y alcance explícitos; si se dispone directamente de documentación íntegra, no exigir ejecutar Knowledge Reader ni SRM.

- Conservar perfil, selección currentInterpretationId, estado/efecto, identidad, revisión, procedencia, preguntas, límites y anexos. No seleccionar propuestas o invalidaciones como vigentes; Partial no acredita suficiencia y Defined no certifica verdad.
- Examinar intención, entradas, salidas (ausencia explícita no equivale a campo omitido), comportamiento, condiciones y garantías. Recuperar Spaces, Capabilities, Contracts y Conditions por relaciones y referencias sustentadas, con la misma instantánea. Distinguir pre/postcondiciones solo cuando la evidencia lo permita. No inventar formas de error ni garantías a partir de un nombre.
- Distinguir regla intrínseca del Space, admisibilidad contextual de Work, capacidad requerida y proveedor concreto. Derivar Request/Response, Algebra mínimo, composición y observación de efectos de los contratos instalados. No añadir capacidades ficticias, transacción ni Grounding innecesario. Si falta una garantía indispensable, identificarla como no realizable/verificada, no simularla.
- Ejecutar Modeling Laws de la versión efectiva y pruebas positivas/negativas de condiciones, fallos de capacidad, ausencia si aplica y comportamiento/composición. Los proveedores controlados sirven para observar Work, no acreditan garantías operacionales de Grounding (DI-11).
- Trazar cada obligación, decisión y prueba a artifactId/fragmentId/revisión/digest y contextId/elementId/revisión/puntero exacto o anexo. Informar defectos de realización, límites del Framework, cuestiones del modelo y decisiones provisionales por separado. Conservar autoridad documental y no cambiar reglas silenciosamente.

Consultar el caso sintético DI-09/10 en tests/realization-development de agent-skills como evidencia situada, no patrón universal.
