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

Para trabajar con el contexto, consulta solamente el contrato de la actividad actual:

| Necesidad | Referencia |
|---|---|
| Buscar, recuperar entidades y consultar operaciones | [query.md](references/query.md) |
| Crear o modificar conocimiento | [mutation.md](references/mutation.md) |
| Inicializar, validar o conservar revisiones | [lifecycle.md](references/lifecycle.md) |
| Revisar candidatos de forma incremental o integral | [diagnosis.md](references/diagnosis.md) |
| Resolver errores, requisitos y recuperación histórica | [recovery.md](references/recovery.md) |

Las guías de significado permanecen separadas: [state-machines.md](references/state-machines.md), [semantic-review.md](references/semantic-review.md), [interaction-patterns.md](references/interaction-patterns.md) y referencias de procedencia. `operations` informa posibilidades estructurales, no decide qué conocimiento aceptar ni fabrica aprobación. Para mutar, usa la revisión esperada actual y la autoridad humana requerida.

## Referencias bajo demanda

Materializa los recursos necesarios para operar según el entorno. Materializar archivos no implica leerlos en el contexto; ejecuta scripts sin cargar su fuente. Si un recurso, ejecución o persistencia no está disponible, informa la limitación y no simules resultados.

- [Patrones de interacción](references/interaction-patterns.md): clasificación de preguntas, interacción y revisión de continuidad.
- [Máquinas de estado](references/state-machines.md): significado de estados y casos límite. Los nombres, `Absorbed`, CLI y esquema son elecciones de esta v1, no invariantes universales.
- [Revisión semántica](references/semantic-review.md): solicitudes de diagnóstico, conocimiento material y cierre.
- [Procedencia externa](references/external-provenance.md): al citar instantáneas JSON. Genera referencias con `python scripts/external_provenance.py KIND LOCATOR SNAPSHOT POINTER`; conserva `id`, `uri`, `role` y registra una fuente nueva por revisión. No cambies retrospectivamente citas ni uses IDs externos como relaciones internas; una referencia no establece vigencia ni autoridad.
- [Procedencia y divergencia](references/provenance.md): fuentes y fundamento histórico cuando sean pertinentes.
- [Contrato previo de contexto](references/context-contract.md): índice compatible hacia los contratos operativos granulares.

Los resultados de Semantic Pressure, Work Semantics Modeling, System Realizations Modeling y Docs Standard pueden servir como evidencia sin orden obligatorio ni modificación de resultados ajenos. Preserva autoridad, revisión y procedencia: una interpretación de software o representación documental no establece por sí sola una nueva decisión organizacional.
