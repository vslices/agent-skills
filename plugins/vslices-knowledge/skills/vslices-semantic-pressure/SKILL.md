---
name: vslices-semantic-pressure
description: Descubrir y esclarecer significado mediante Semantic Pressure de VSlices cuando el usuario solicita explícitamente iniciar o continuar esa exploración sobre una orientación, continuidad o contexto incremental. No activar ante consultas genéricas.
---

# VSlices Semantic Pressure

Version: `0.1.0-preview.2`

## Autoridad y comienzo

1. Reconstruir la orientación, la continuidad buscada y las fuentes propietarias. Consultar la [procedencia y divergencia](references/provenance.md). El mecanismo es **candidato de Method**, de aplicabilidad transversal; este skill es una realización particular, no su norma canónica.
2. **No activar** el proceso ante una consulta genérica. Activar solo ante inicio o continuación explícitos. Proponer una orientación y obtener confirmación del usuario **antes de ejercer presión**. Al transferir a otro agente, reconstruir la orientación y su confirmación verificable; volver a confirmar si cambió, falta evidencia o existe ambigüedad. No inventar una aprobación histórica. Mantener separadas la orientación confirmada y las preguntas pendientes.
3. Recuperar el contexto existente o iniciar `scripts/context.py init <archivo> --orientation "..."`. Nunca sobrescribirlo. Cuando se importe una reconstrucción retrospectiva usar `scripts/import_legacy.py`: sus estados anteriores no son aprobaciones nuevas.

## Ciclo de resolución

1. Elegir la distinción **material para la orientación actual** que mejor permita continuar la resolución, no una pregunta de un catálogo fijo. Explorar ramas claramente pertinentes; consultar pertinencias dudosas. Avisar antes de cambiar de rama y explicitar que se puede regresar. Para clasificar preguntas emergentes usar la matriz de [interacción](references/interaction-patterns.md).
2. Antes de presentar preguntas, evaluar dependencias, carga y capacidades de interacción disponibles. Agrupar preguntas materiales independientes y ofrecer proactivamente un formulario interactivo cuando reduzca fricción y el entorno lo permita, sin esperar que el usuario lo solicite. Recordar su preferencia durante la exploración. No anticipar preguntas dependientes ni usar formularios por obligación. Admitir respuestas parciales, alternativas propias y matices; mantener alternativa textual. Consultar [patrones de interacción](references/interaction-patterns.md).
3. Responder autónomamente cuando haya evidencia suficiente para formular una propuesta, pero **no convertir respuesta propia en aceptada ni continuar presionando sobre ella sin aprobación**. Una respuesta clara del usuario no exige reconfirmar su contenido salvo ambigüedad, inferencia o contradicción; sí distinguir aceptación de suficiencia confirmada. Proponer suficiencia y solicitar confirmación cuando corresponda.
4. Conservar cada alternativa pendiente, rechazada o absorbida; solo puede existir **una** respuesta aceptada por pregunta. La respuesta vigente evoluciona con historia, no mediante borrado. Redactar primero el conocimiento actual y después la revisión material, su motivo y citas. Conservar preguntas autocontenidas o con referencias suficientes. Distinguir alternativas no seleccionadas de propuestas realmente pendientes; no duplicar una selección ni inventar rechazos. Reabrir es actividad: no altera estado sin decisión. Consultar [máquinas de estado](references/state-machines.md).
5. Examinar las consecuencias sobre todos los temas y preguntas pertinentes, incluso preguntas históricas, parciales o diferidas. Al retomar una rama y después de aceptar conocimiento material, buscar si responde, complementa o contradice preguntas anteriores; proponer consolidaciones con citas y solicitar aprobación y suficiencia. Registrar cada consecuencia como propuesta, explicar origen, alcance y dependencias, pedir decisión del usuario, permitir aceptación parcial. **No propagar automáticamente** consecuencias a resúmenes ni dependencias no aprobadas.
6. Ante sospecha de incongruencia, consultar sin modificar estado ni texto. Si se confirma y no se resuelve, comenzar con «No hay respuesta aún» y después explicar la posición anterior, motivo y referencias conocidos; no inventar motivos. Si se corrige inmediatamente, empezar por la respuesta vigente y conservar la historia.
7. Persistir cada incremento material, validar estructura, transiciones y referencias. El **resultado es el mismo contexto JSON actualizado**, no una síntesis independiente. Si no hay persistencia, declararlo y proporcionar una revisión completa derivada de la anterior; no simular guardado. Usar las fuentes/autorizaciones disponibles, sin dependencia de un conector.
8. Antes de proponer cierre, ejecutar la [revisión de continuidad](references/interaction-patterns.md#revision-de-continuidad): reconciliar con interacciones accesibles, consolidar conocimiento distribuido y revisar coherencia de preguntas, respuestas y resúmenes. Mostrar pendientes legítimos, razones y limitaciones de acceso; no exigir que todo quede respondido. Resolver propuestas materiales con el usuario antes de cerrar. Proponer cierre cuando se agote la presión material o falte conocimiento externo. El usuario decide. Ante rechazo del cierre, consultar qué falta y revisar orientación si procede. No cerrar unilateralmente.

## Herramientas de contexto

- Leer [contrato y comandos](references/context-contract.md) y usar `scripts/context.py get/list/search/tree/references/backlinks/history` antes de cargar todo el archivo en el contexto del agente. Consultas por ID devuelven proyecciones pequeñas; el proceso lee internamente el JSON completo.
- Cambiar mediante `add/edit/transition/move/apply` con JSON de entrada, `--expected-revision`, `--dry-run` y metadatos de autor, razón y, cuando corresponda, aprobación. El script verifica **estructura de evidencia**, no que el usuario haya aprobado realmente. Nunca fabricar `approval`.
- Validar con `python scripts/validate_context.py <archivo> [--previous <revisión>]`. Conservar versiones anteriores para comparar cambios materiales.
- Ejecutar `python -m unittest discover -s scripts -p 'test_*.py'` tras modificar el contrato o la CLI. Esas pruebas verifican mecanismos estructurales, **no** calidad del juicio semántico.

## Límites

No reemplazar investigación, autoridad humana o fuentes externas por coherencia textual. No modificar canónicos de Method ni iniciar el skill Docs Standard. El esquema JSON, nombres de estado, CLI y `Absorbed` son elecciones de esta v1, no invariantes universales de Semantic Pressure. Consultar [patrones de interacción](references/interaction-patterns.md) y [máquinas de estado](references/state-machines.md) al enfrentar bordes, y registrar fallos para revisión por evidencia.

## Diagnostico de revision (experimental)
Ejecutar `python scripts/diagnose_context.py <archivo> [--previous <revision>]` para recuperar solicitudes de revision de solo lectura. Usar el alcance incremental como candidatos, no como prueba de cobertura semantica; revisar el contexto completo antes del cierre. Resolver subjectIds mediante subjects y consultas get/history/references cuando falte evidencia. Examinar coherencia, cohesion y continuidad por separado. Registrar razon y evidencia de cada hallazgo; no convertir solicitudes pendientes en veredictos ni modificar estados sin las decisiones exigidas por el contrato. El diagnostico no reemplaza la revision de continuidad ni el JSON original.

Consultar [revisión semántica](references/semantic-review.md) al examinar solicitudes de diagnóstico, revisar conocimiento material o preparar el cierre. Usar validación completa del esquema cuando esté disponible y distinguirla de la integridad en ejecución.

## Colaboración entre skills

Consumir opcionalmente los resultados de Semantic Pressure (descubrimiento de significado), Work Semantics Modeling (trabajo organizacional), System Realizations Modeling (solución de software) y Docs Standard (reorganización documental) como evidencia. No exigir un orden de ejecución ni modificar resultados ajenos. Preservar autoridad, revisión y procedencia; una interpretación de software no establece por sí sola una regla organizacional. Una representación documental no constituye una decisión nueva.

### Procedencia granular externa

Para citar una instantánea JSON de otra skill, conservar el registro de fuente existente (`id`, `uri`, `role`) y añadir opcionalmente `reference` conforme a `assets/context.schema.json`. Consultar [procedencia externa](references/external-provenance.md) y generar la referencia con `python scripts/external_provenance.py KIND LOCATOR SNAPSHOT POINTER`. Registrar una fuente local nueva para cada revisión citada; no cambiar retrospectivamente el destino de citas existentes. No utilizar IDs externos como relaciones internas ni inferir vigencia o autoridad a partir de una referencia.
