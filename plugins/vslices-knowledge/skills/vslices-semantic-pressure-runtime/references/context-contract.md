# Contrato JSON y CLI granular — v1

## Alcance

El resultado de la actividad es **el propio contexto JSON incrementable**. Este contrato es una implementación portable sobre un archivo UTF-8; no es una definición universal ni una base de datos. `assets/context.schema.json` documenta forma local (Draft 2020-12). El validador Python comprueba además invariantes entre elementos y revisiones sin dependencias externas.

Raíz: `schemaVersion=1.0.0`, `id=contextId`, `revision`, `previousRevision`, `activity`, `orientation`, `topics`, `pendingConsequences`, `events`, `sources`. Todos los elementos navegables tienen IDs opacos únicos en el contexto (incluidos orientación, actividad y cada resumen). No cambiar IDs existentes.

- **Orientación:** `text`, `confirmed`, `history`, `provenance` opcional. La transferencia requiere confirmar vigencia aunque el archivo indique confirmación anterior.
- **Actividad:** `phase` independiente del conocimiento; inicia como `awaitingOrientation`.
- **Tema:** `title`, `summary`, `questions`, `subtopics` recursivos. **Resumen:** `text` con vigente antes de historia y `citations` a preguntas/respuestas, incluso en temas diferentes o sin respuesta.
- **Pregunta:** `text`, `history`, `currentAnswerId`, `answers`; el `state` es derivado. Puede proyectarse en el JSON si coincide exactamente con la derivación, pero la CLI evita almacenarlo.
- **Respuesta:** `state`, `effect` (`answersQuestion` o `invalidatesQuestion`), `text`, `author`, `provenance`, `citations`, `history`. `absorbedInto` relaciona una propuesta incorporada con su respuesta vigente; `legacyState`/`legacyProvenance` registran reconstrucciones sin acreditar aprobación.
- **Consecuencia:** `proposal`, `originAnswerIds`, `affectedTopicIds`, `dependsOn`, `state`, `decision`. La aprobación no materializa la propuesta; una edición aparte y aprobada modifica resúmenes.
- **Evento:** `revision`, `type`, `targetIds`, `metadata`, `before` (reconstrucción adicional). Las historias de campo registran `before`, autor y motivo; los eventos anteriores son inmutables.
- **Fuente:** `uri`, `role`.

## Crear y consultar

Ejecutar desde la carpeta del skill. Los comandos emiten JSON conciso; el archivo completo se lee internamente, pero nunca se vuelca por defecto al contexto del agente.

```sh
python scripts/context.py init session.json --orientation "Comprender la responsabilidad del sistema"
python scripts/context.py tree session.json
python scripts/context.py get session.json <id>
python scripts/context.py get session.json <id> --expand
python scripts/context.py list session.json --type question --state Pending --topic <topic-id>
python scripts/context.py search session.json --text "responsabilidad"
python scripts/context.py references session.json <id>
python scripts/context.py backlinks session.json <id>
python scripts/context.py history session.json <id>
python scripts/validate_context.py session.json --previous session-v0.json
```

`get` sin `--expand` devuelve el elemento sin arrays descendientes; `list` y `search` retornan IDs y proyecciones breves. `history` incluye eventos asociados. Referencias a otra orientación/contexto no son válidas en v1.

`get --projection full` devuelve la entidad completa sin consultar operaciones. El diagnóstico usa este contrato para recuperar evidencia sin evaluar mutaciones. `operations --projection compact` conserva disponibilidad, requisitos y `authorization`, omitiendo parámetros/argumentos detallados. Para contratos completos use `--projection operational`; `--operation` y `--to` acotan candidatos antes de evaluarlos. Los errores exponen `code`, `requirements` y `authorization` por separado del mensaje.

Los contratos estructurados expresan conjuntos determinables mediante `allowedValues`, incluidos conjuntos vacíos. En `transition:Absorbed`, `into.allowedValues` son las respuestas aceptadas receptoras de la misma pregunta en la revisión consultada. La mutación vuelve a comprobar que el destino siga cumpliendo la condición y exige el texto integrado y aprobación humana; el conjunto no elige un destino ni concede autorización.

## Modificaciones tipadas y evidencia

Todas las modificaciones requieren `--expected-revision N`, un JSON vía `--input ruta.json` (o `--input -` para stdin), y aceptan `--dry-run`. Devuelven revisión, IDs afectados o error. Un error deja el archivo intacto. Cada escritura válida incrementa una sola revisión y registra eventos.

```json
{"metadata":{"actor":"Limen","reason":"Pregunta relevante identificada"},
 "value":{"type":"question","id":"q-17","text":"¿Quién decide?"}}
```

```sh
python scripts/context.py add session.json <topic-id> --input operation.json --expected-revision 3
```

Tipos admitidos: `topic` bajo contexto/tema, `question` bajo tema, `answer` bajo pregunta, `consequence` y `source` bajo contexto. Las respuestas nuevas son siempre `Pending`. Los temas nuevos reciben resumen vacío e ID `topic-id-summary`. Las preguntas nuevas reciben lista vacía de respuestas.

```json
{"metadata":{"actor":"user","reason":"Respuesta suficiente confirmada",
 "approval":{"by":"user","reference":"conversation:message-42"}}}
```

```sh
python scripts/context.py transition session.json <answer-id> --to Answered --input decision.json --expected-revision 4
```

`transition` permite respuestas, consecuencias, orientación (`--to Confirmed`) y actividad (incluido `--to closed` con evidencia de aprobación). Para respuesta vigente incongruente/incorrecta se exige `text` comenzando con «No hay respuesta aún»; para `Absorbed`, `into` (ID de la vigente) y `text` (nuevo contenido integrado). `edit` usa `changes` (campos permitidos por tipo) y `metadata`. Editar resumen exige aprobación; las consecuencias relacionadas pueden declararse en `approvedConsequenceIds` y deben estar aprobadas.

```json
{"metadata":{"actor":"user","reason":"Reorganización aprobada",
 "approval":{"by":"user","reference":"conversation:message-53"}}}
```

```sh
python scripts/context.py move session.json <question-id> --to <topic-id> --input decision.json --expected-revision 5
```

Mover temas y preguntas conserva sus IDs, respuestas y referencias. No se permite mover un tema bajo uno de sus descendientes.

Para transacción de varias operaciones:

```json
{"operations":[
  {"op":"transition","id":"consequence-1","to":"Approved", "metadata":{"actor":"user","reason":"aprobada", "approval":{"by":"user","reference":"message-1"}}},
  {"op":"edit","id":"summary-1","changes":{"text":"Comprensión actual...","citations":["answer-1"]}, "approvedConsequenceIds":["consequence-1"],"metadata":{"actor":"user","reason":"propagación aprobada", "approval":{"by":"user","reference":"message-1"}}}
]}
```

```sh
python scripts/context.py apply session.json --input batch.json --expected-revision 6 --dry-run
python scripts/context.py apply session.json --input batch.json --expected-revision 6
```

**La presencia del campo `approval` no autentica ninguna decisión humana.** Nunca inventar referencias ni equivaler el resultado técnico a aceptación semántica. La CLI no evalúa pertinencia, verdad o autoridad real.

## Seguridad de escritura

En sistemas POSIX se usa exclusión mutua mediante bloqueo cooperativo sobre `<archivo>.lock`, validación de revisión esperada y reemplazo atómico con archivo temporal en el mismo directorio. En plataformas no POSIX, **solo escritor único**; no se promete bloqueo multiplataforma. No se soporten escritores hostiles que ignoren el lock. Conservar revisiones externas o control de versiones cuando sea relevante, porque `history` no representa un event sourcing completo y el JSON puede editarse fuera de la CLI.

## Importación histórica

```sh
python scripts/import_legacy.py semantic-pressure-context.json new-context.json
```

La reconstrucción v1 de exploración tenía estados `Answered` históricos sin confirmación de suficiencia. La importación los deja como propuestas `Pending`, preserva `legacyState`, texto, ID, procedencia y citas, y deja la orientación sin confirmar. **No** se afirma que se rechazaran las posiciones antiguas: se conservan como evidencia, pendientes de reconocimiento formal bajo el contrato nuevo. Mantener el archivo original como fuente histórica independiente.
