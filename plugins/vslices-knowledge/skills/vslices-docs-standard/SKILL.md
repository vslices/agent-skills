---
name: vslices-docs-standard
description: Reorganizar conocimiento existente en artefactos VSlices Docs Standard, con procedencia verificable, cuando el usuario solicita documentar conocimiento o materializar una continuidad documental. 
---

# VSlices Docs Standard

Version: `0.1.0-preview.2`

## Responsabilidad y límites

**Reorganizar conocimiento existente** según la continuidad proporcionada y la responsabilidad específica de Continuity Paths, Nexus y Documents. Las preguntas organizan el material disponible; no descubren conocimiento nuevo ni evalúan si es suficiente para un objetivo. Conservar relaciones, procedencia, temas compartidos y limitaciones explícitas de las fuentes. Esta capacidad es **atómica**: no conducir Semantic Pressure, no coordinar otros skills, no propagar impactos como si se hubiera validado un mecanismo de reinterpretación.

**Docs Standard es la superficie primaria de consulta del conocimiento documental vigente**, no una copia de Semantic Pressure ni un índice que obligue a abrirlo. Sus Documents deben expresar de forma autocontenida el conocimiento que documentan; las fuentes sostienen y permiten auditar sus afirmaciones. Docs Standard define tipos y preguntas; el usuario y sus fuentes aportan conocimiento y autoridad; el agente propone organización y documentación. No presentar una realización Markdown provisional como contrato normativo de Tooling.

## Flujo de ejecución

1. **Reconocer la continuidad.** Preguntar «¿Qué continuidad quieres realizar, continuar, respetar o iniciar?» solo si no se ha proporcionado el contexto de continuidad. Cuando el usuario ya la manifestó, reconstruirla brevemente sin repetir información ni atribuirle objetivos nuevos.
2. **Ofrecer elección explícita.** Consultar el [catálogo ligero y selección de tipos](references/type-selection.md); presentar tipos Path registrados pertinentes con su propósito y permitir al usuario elegir o rechazar, incluida una responsabilidad de Path propia cuando no encaje ningún tipo. No imponer un Path ni exigirlo cuando no se necesita. Si ya fue seleccionado explícitamente en la sesión, continuar. Consultar la cobertura experimental de [composición](references/composition.md); no inventar nuevas definiciones normativas.
3. **Recuperar las definiciones.** Usar el inventario fijado para Documents y `definition(family, type)` de scripts/composition.py para la definición Path o Nexus pertinente. Las instantáneas YAML históricas de v1 siguen siendo legibles. Consultar [fuentes y autoridad](references/sources.md). Son una instantánea de las definiciones propietarias, no una redefinición; contrastar con el estándar vigente si es accesible.
4. **Recuperar el conocimiento.** Revisar fuentes e instancias existentes antes de decidir qué crear o actualizar. Usar los JSON de Semantic Pressure, Work Semantics Modeling y System Realizations Modeling, documentos y demás materiales entregados como **fuentes**; no ejecutar ni modificar los procesos de origen. Distinguir conocimiento aceptado, interpretaciones, hipótesis, propuestas, decisiones y desconocidos. **Reconstruir la secuencia de revisiones posteriores** antes de declarar una posición histórica vigente; separar cierre de la exploración de cuestiones de realización todavía abiertas. No deducir que un estado formal garantiza verdad externa.
5. **Recorrer el Path según la continuidad.** Elegir preguntas y conexiones pertinentes; el árbol es un espacio de navegación, no un formulario completo ni un orden obligatorio. Reorganizar las afirmaciones existentes acorde a las preguntas pertinentes; conservar las incertidumbres, conflictos y restricciones que las fuentes expresen. No convertir una omisión en deuda ni formular preguntas para obtener conocimiento nuevo. Utilizar documentos o Nexus recomendados **solo cuando ayuden**, reutilizando los existentes. No crear una instancia por pregunta ni completar todas las recomendaciones. Consultar [autoría progresiva](references/authoring.md).
6. **Documentar desde la pregunta base.** Cada Document responde a la pregunta raíz vigente de su tipo (o a una pregunta raíz propia en una instancia typeless explícita), con la organización interna que el agente juzgue útil. **Redactar el conocimiento actual de forma autocontenida**: el lector no debe necesitar reconstruir el JSON fuente para comprender las definiciones, reglas, límites y excepciones. Cada fragmento semántico de respuesta debe citar los pasajes concretos que lo sustentan; para JSON, conservar la referencia resoluble al fragmento y la identidad de la revisión. Las citas permiten contrastar fidelidad, no reemplazan explicaciones. **No exigir ni generar automáticamente las preguntas hijas** de su definición; la respuesta puede usar apartados libres. Para un Nexus, conservar una composición navegable de perspectivas alrededor de un target, mediante referencias y preguntas opcionales que expliquen la composición sin asumir responsabilidades de Documents. Para un Path organizar un grafo de puntos, conexiones y referencias con evidencia, no bloques de respuesta libre de Document.
7. **Registrar carencias y relaciones mientras se escribe.** Conservar limitaciones explícitas de la fuente **en el lugar adecuado**: dentro del Document si califican su contenido; en la instancia del Path si corresponden al recorrido. Diferenciar lo desconocido de lo no aplicable. Identificar para cada nuevo Document el **`artifact.target` concreto** que explica, sin presumir cobertura de todo el dominio ni inferir un límite técnico a partir de su nombre. En preview.2 conservar relaciones justificadas como referencias tipadas del JSON; proyectar a `metadata.relates` solo las relaciones directas entre Documents typed con destinos proyectados (DS-09). Conservar tags explícitos de clasificación en el JSON y su proyección; no inventar dependencias a partir de ellos. Para otros artefactos, conservar conexiones navegables sin inventar un front-matter normativo. Seguir [relaciones y tags](references/relations.md).
8. **Materializar y verificar.** Crear o actualizar archivos, incluido un **punto de entrada navegable del Continuity Path**, cuando las herramientas y permisos lo permitan. En preview.2 guardar la instancia JSON siguiendo [persistencia DS-06](references/persistence.md). Markdown es una realización histórica o una proyección, no la fuente canónica de esta vista previa; no sustituir el JSON por Markdown. **Separar verificación estructural de verificación semántica**: comprobar rutas relativas y destinos existentes, y además justificar el sentido y evidencia de cada relación. Comprobar que los documentos se entiendan sin abrir las fuentes y contrastar cada fragmento con sus evidencias, preservando condiciones, excepciones, modalidad, autoría y vigencia. No evaluar suficiencia del conocimiento para la continuidad ni simular descubrimiento. Verificar que enlaces, preguntas base, fuentes, relaciones, atribuciones, carencias y continuidad se reconstruyan; no sobreescribir conocimiento anterior sin distinguir el cambio. Si no se pueden guardar archivos, entregar contenido completo y comunicar el límite.
9. **Entregar evidencia.** Indicar qué conocimiento se reorganizó, qué artefactos quedaron, qué limitaciones explícitas se conservaron y qué referencias permiten verificar las afirmaciones. No emitir juicios de cobertura del conocimiento ni transformar preguntas no recorridas en deuda documental.

## Garantías

- No fabricar respuestas, autorizaciones, decisiones, consumidores de dominio, efectos ni enlaces. No completar documentos por simetría.
- Distinguir **conocimiento conocido, parcial, desconocido, cuestionado y no aplicable**; conservar estas distinciones solo si están respaldadas por las fuentes; ausencia de mención no equivale a desconocimiento.
- Conservar **procedencia concreta por fragmento semántico**, con referencias al JSON exacto cuando corresponda; una propuesta no se convierte en determinación por figurar en un documento. La procedencia respalda; **no sustituye el conocimiento documental vigente**.
- Reconstruir la **posición vigente** a partir de revisiones y decisiones posteriores. Preservar posiciones anteriores como historia, nunca como pendientes actuales por simple copia de una fuente desactualizada.
- `recommendations` del Continuity Path y Nexus son orientación **no obligatoria ni exhaustiva**. Un artefacto puede contribuir a varias preguntas y una pregunta puede relacionarse con varios artefactos.
- `artifact.target` es la referencia semántica al sujeto explicado por un Document nuevo; no es la ruta de otro documento, un ámbito jerárquico obligatorio ni el target automático del Path. Los **tags agrupan por semántica compartida**; no sustituyen relaciones directas ni prueban dependencias. `metadata.relates` es **contrato persistido de Docs Standard para relaciones justificadas entre Documents**, no una extensión provisional de la skill. Las relaciones permiten identificar candidatos de influencia, revisión e impacto; no prueban automáticamente efectos causales.
- No añadir una nueva definición normativa de Path o Document ni activar Semantic Pressure. La generación autónoma de Paths está diferida en [issue #4](https://github.com/vslices/agent-skills/issues/4).

Usar [casos de evaluación](EVALUATION.md) para revisar la primera experiencia real antes de extender la semántica o los mecanismos.

## Modeling outputs as documentary sources
When generating or updating Documents from Semantic Pressure, Work Semantics Modeling or System Realizations Modeling outputs, read [model-inputs.md](references/model-inputs.md). Treat each output as an independent optional source; preserve revision and exact fragment provenance, distinguish accepted knowledge from proposals, and inspect existing Documents before authoring. Do not require or mutate upstream models.

## Contenido estructurado y tags (DI-05/06)

Preservar datos estructurados exactos cuando una representación textual perdería campos, tipos, relaciones o identidad. Usar fragmentos con `structured` y citas exactas, no convertir el contenido en un enlace ni confundir el texto explicativo con la estructura. Mantener información anexa en fragmentos separados con fuentes propias. Para autoría, edición, validación y clasificación consultar [contenido estructurado y tags](references/structured-content.md). No reconstruir ni modificar modelos de origen.

Para documentar una grilla de SRM suministrada, usar [continuidad de grillas](references/realization-grids.md): conservar el perfil, todos los registros y estados, etiquetar según su kind y mantener información anexa con fuentes propias. No completar ni recortar el modelo; una revisión de grilla no borra hermanos, preguntas ni limitaciones.

## Herramientas de autoría preview.2

Usar JSON como persistencia canónica experimental. El inventario activo (27 Documents, 15 Nexus, 19 Paths) está fijado al borrador upstream e7a8646e6184e55ae98c4ad455cbade03b450d63; no afirmar promoción normativa. Markdown es una proyección; no introducir SQLite.

| Necesidad | Mecanismo y referencia |
|---|---|
| Identificar targets y asociaciones | scripts/targets.py, scripts/artifacts.py; [identidad](references/target-identity.md) |
| Seleccionar responsabilidad | scripts/catalog.py; [selección](references/type-selection.md), [vocabulario](references/vocabulary.md) |
| Iniciar Document y organizar preguntas | scripts/interrogation.py, scripts/authoring.py; [autoría](references/authoring.md) |
| Componer Nexus y Path | scripts/composition.py; [composición](references/composition.md), [responsabilidades](references/artifact-responsibilities.md) |
| Citar fuentes exactas | scripts/provenance.py; [entradas](references/model-inputs.md) |
| Guardar y recuperar la misma instancia | scripts/persistence.py; [persistencia](references/persistence.md) |
| Validar estructura y citas | scripts/validation.py; [validación](references/validation.md) |
| Actualizar por identidad | scripts/editing.py; [edición](references/editing.md) |
| Proyectar Markdown | scripts/projection.py; [proyección](references/projection.md) |
| Revisar fidelidad | scripts/diagnostics.py; [diagnóstico](references/diagnostics.md) |

Recuperar instancias existentes antes de iniciar otras. Usar typeless solo con responsabilidad propia y razón concreta. Guardar la misma instancia sin regenerar IDs. Para editar, preparar operaciones por ID, validar la vista previa y aplicar con digest base esperado; no modificar hermanos ni eliminar por cascada. Suministrar el alcance explícito y las revisiones exactas de las fuentes; distinguir valid, invalid y unverified. No confundir validez estructural con fidelidad semántica. Registrar hallazgos atribuidos, corregir mediante edición localizada y reproyectar. No sobrescribir Markdown manual ni modificar fuentes. Evaluar la conducta mediante uso real y registrar hallazgos.

## Colaboración entre skills

Consumir opcionalmente los resultados de Semantic Pressure (descubrimiento de significado), Work Semantics Modeling (trabajo organizacional), System Realizations Modeling (solución de software) y Docs Standard (reorganización documental) como evidencia. No exigir un orden de ejecución ni modificar resultados ajenos. Preservar autoridad, revisión y procedencia; una interpretación de software no establece por sí sola una regla organizacional. Una representación documental no constituye una decisión nueva.
