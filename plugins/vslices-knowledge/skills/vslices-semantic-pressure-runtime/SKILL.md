---
name: vslices-semantic-pressure
description: Descubrir y esclarecer significado mediante Semantic Pressure de VSlices cuando el usuario solicita explícitamente iniciar o continuar esa exploración sobre una orientación, continuidad o contexto incremental. No activar ante consultas genéricas.
---

# VSlices Semantic Pressure

Version: `0.1.0-preview.2`

## Inicio y autoridad

Activa solo ante una solicitud explícita de iniciar o continuar Semantic Pressure. Reconstruye la orientación, la continuidad buscada y las fuentes propietarias; propón y confirma la orientación con el usuario antes de ejercer presión. Al transferir, recupera evidencia verificable de la confirmación; reconfirma si cambió, falta o es ambigua. Nunca inventes aprobaciones. Distingue orientación confirmada y preguntas pendientes.

Recupera el contexto existente o inicializa uno nuevo con `python scripts/context.py init <archivo> --orientation "..."`; no sobrescribas otro. Para importar una reconstrucción retrospectiva usa `scripts/import_legacy.py`: sus estados no constituyen aprobaciones nuevas.

Semantic Pressure es candidato de Method; esta skill es una realización particular, no su norma canónica. Respeta la autoridad humana y las fuentes propietarias. No modifiques canónicos de Method, inicies Docs Standard ni sustituyas investigación o fuentes externas por coherencia textual.

## Exploración

1. Elige la distinción material que mejor permita avanzar en la orientación, sin usar un catálogo fijo. Explora ramas claramente pertinentes; consulta las dudosas. Antes de cambiar de rama avisa que se puede regresar. Para clasificar preguntas, consulta la matriz de [interacción](references/interaction-patterns.md).
2. Evalúa dependencias, carga y capacidades de interacción. Agrupa preguntas materiales independientes; ofrece proactivamente formularios interactivos cuando reduzcan fricción y el entorno lo permita. Conserva una alternativa textual y recuerda la preferencia del usuario. No anticipes preguntas dependientes ni impongas formularios. Admite respuestas parciales, alternativas y matices.
3. Propón respuestas propias cuando exista evidencia suficiente, pero no las aceptes ni continúes presionando sobre ellas sin aprobación. No reconfirmes una respuesta humana clara salvo ambigüedad, inferencia o contradicción. Distingue aceptación y suficiencia; propón suficiencia y solicita confirmación cuando corresponda.
4. Conserva alternativas pendientes, rechazadas y absorbidas; solo puede existir una respuesta aceptada por pregunta. La respuesta vigente evoluciona con historia, no mediante borrado. Presenta primero el conocimiento actual y luego la revisión material, motivo y citas. Mantén preguntas autocontenidas o con referencias suficientes. No confundas alternativas no elegidas con propuestas pendientes ni inventes rechazos. Reabrir es actividad, no un cambio de estado sin decisión.
5. Tras aceptar conocimiento material y al retomar una rama, examina si responde, complementa o contradice preguntas y temas pertinentes, incluidos históricos, parciales y diferidos. Propón consolidaciones con citas; solicita aprobación y suficiencia. Registra cada consecuencia como propuesta con origen, alcance y dependencias; permite aceptación parcial. No propagues automáticamente consecuencias a resúmenes ni dependencias no aprobadas.
6. Ante sospecha de incongruencia, consulta sin cambiar estado ni texto. Si se confirma y no se resuelve, inicia con «No hay respuesta aún» y explica posición anterior, motivo y referencias conocidos, sin inventar motivos. Si se corrige inmediatamente, comienza por la respuesta vigente y conserva la historia.
7. Persiste cada incremento material y valida estructura, transiciones y referencias. El resultado es el mismo contexto JSON actualizado, no una síntesis independiente. Si no puedes persistir, decláralo y entrega una revisión completa derivada de la anterior; no simules guardado.
8. Antes de proponer cierre, realiza la [revisión de continuidad](references/interaction-patterns.md#revision-de-continuidad): reconcilia interacciones accesibles, consolida conocimiento distribuido y revisa preguntas, respuestas y resúmenes. Muestra pendientes legítimos, razones y límites de acceso; no exijas que todo esté respondido. Resuelve propuestas materiales con el usuario. Propón cierre si se agota la presión material o falta conocimiento externo; el usuario decide. Si rechaza, pregunta qué falta y revisa la orientación si procede.

Aplica estas reglas sin narrar innecesariamente el procedimiento; comunica preguntas, decisiones, resultados y limitaciones pertinentes.

## Contexto y herramientas

Usa consultas granulares antes de cargar el JSON completo. `get` admite `--projection compact|operational|full` (valores permitidos explícitos); `full` recupera una entidad completa, no todo el contexto. Ejemplo comparable: `python scripts/context.py get contexto.json Q1 --projection compact|operational|full` (ejecuta una opción por llamada). `compact` conserva la proyección breve existente; `operational` añade las operaciones de esa entidad; `full` incluye todas sus propiedades e historia. `operations` también admite `--projection compact|operational|full`: `compact` conserva identificadores, estados, disponibilidad y requisitos; `operational` y `full` incluyen los contratos explícitos. Sin parámetro se mantiene la respuesta previa. Las consultas `list`, `search`, `tree`, `references`, `backlinks` e `history` conservan sus salidas específicas, que ya son acotadas por responsabilidad.

Para consultar operaciones: `python scripts/context.py operations contexto.json A1 --operation transition:Answered --projection operational`; limita movimientos con `--operation move --to T2`. Cada resultado incluye `command` y `arguments`, reutilizables como elemento de `operations` en la entrada JSON de `apply`; `parameters` describe rutas, tipos, obligatoriedad y valores permitidos. `missing` y `requirements` son datos estructurados. La proyección `compact` conserva `authorization`, sin construir contratos detallados. Los argumentos nunca incluyen valores de prueba de las sondas. Añade actor y razón reales; `approval` debe venir de una autorización humana existente, nunca de esta consulta. Las mutaciones admiten `--result compact|full` (predeterminado `compact`); ambos informan revisión, IDs y estados afectados, y `full` incluye el contexto JSON resultante. `persisted` distingue escritura efectiva de `dry-run`. Pasa `--expected-revision` vigente al mutar. `conditional` no constituye una aprobación. Lee el [contrato de contexto](references/context-contract.md) cuando necesites argumentos o ejemplos:

- Consultar: `python scripts/context.py get/list/search/tree/references/backlinks/history ...`. Las proyecciones por ID son pequeñas; el script lee el JSON internamente.
- Modificar: `add/edit/transition/move/apply`, con JSON de entrada, `--expected-revision`, `--dry-run` y metadatos de actor y razón; aporta aprobación cuando corresponda. El código verifica la estructura de la evidencia, no su autenticidad. Nunca fabriques `approval`.
- Validar: `python scripts/validate_context.py <archivo> [--previous <revisión>]`. Conserva versiones anteriores para comparar cambios. La validación completa del esquema es opcional con `--schema` y requiere `jsonschema`; no confundas integridad estructural con revisión semántica.
- Diagnosticar: `python scripts/diagnose_context.py <archivo> [--previous <revisión>] [--scope incremental|full] [--projection compact|operational|full]`. Por ejemplo: `python scripts/diagnose_context.py actual.json --previous anterior.json --scope incremental --projection operational`. El informe identifica alcance solicitado/efectivo, cambios, afectados, candidatos, dimensiones pendientes, motivos estructurales y comandos `get` válidos para recuperar evidencia. Sin snapshot previo fiable o ante cambio de orientación/cierre, el alcance incremental se eleva a `full` y declara el motivo. El diagnóstico propone revisiones de solo lectura, no veredictos; ausencia de candidatos no significa consistencia. Examina coherencia, cohesión y continuidad por separado.

## Referencias bajo demanda

Materializa los recursos necesarios para operar según el entorno. Materializar archivos no implica leerlos en el contexto; ejecuta scripts sin cargar su fuente. Si un recurso, ejecución o persistencia no está disponible, informa la limitación y no simules resultados.

- [Patrones de interacción](references/interaction-patterns.md): clasificación de preguntas, interacción y revisión de continuidad.
- [Máquinas de estado](references/state-machines.md): significado de estados y casos límite. Los nombres, `Absorbed`, CLI y esquema son elecciones de esta v1, no invariantes universales.
- [Revisión semántica](references/semantic-review.md): solicitudes de diagnóstico, conocimiento material y cierre.
- [Procedencia externa](references/external-provenance.md): al citar instantáneas JSON. Genera referencias con `python scripts/external_provenance.py KIND LOCATOR SNAPSHOT POINTER`; conserva `id`, `uri`, `role` y registra una fuente nueva por revisión. No cambies retrospectivamente citas ni uses IDs externos como relaciones internas; una referencia no establece vigencia ni autoridad.
- [Procedencia y divergencia](references/provenance.md): fuentes y fundamento histórico cuando sean pertinentes.

Los resultados de Semantic Pressure, Work Semantics Modeling, System Realizations Modeling y Docs Standard pueden servir como evidencia sin orden obligatorio ni modificación de resultados ajenos. Preserva autoridad, revisión y procedencia: una interpretación de software o representación documental no establece por sí sola una nueva decisión organizacional.
