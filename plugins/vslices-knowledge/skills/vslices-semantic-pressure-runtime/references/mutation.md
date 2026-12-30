# Modificar conocimiento

Toda mutación usa el contexto JSON existente, recibe JSON por `--input`, requiere `--expected-revision N` y acepta `--dry-run`. Ejecuta desde la carpeta del skill.

```sh
python scripts/context.py <add|edit|transition|move|apply> <file> ... --input <json-file> --expected-revision <revision> [--dry-run] [--result <result>]
```

`--result` acepta `compact|full`, predeterminado `compact`. `compact` devuelve `ok`, `dryRun`, `persisted`, revisión anterior y resultante, IDs afectados y estados resultantes pertinentes. `full` añade `context` con el JSON completo de la transacción, incluso durante dry-run.

## Operaciones

| Operación y sintaxis | Entrada JSON | Condiciones |
|---|---|---|
| `add <file> <parent-id> --input ...` | `value` y `metadata` | `topic` bajo contexto/tema; `question` bajo tema; `answer` bajo pregunta; `consequence` y `source` bajo contexto. Respuesta requiere `author` y `provenance` y nace `Pending`. |
| `edit <file> <id> --input ...` | `changes`, `metadata`; opcional `approvedConsequenceIds` | Campos admitidos: orientación `text`; tema `title`; pregunta `text`; resumen/respuesta `text,citations`; consecuencia `proposal`; fuente `uri,role`. Editar resumen o respuesta aceptada exige aprobación estructural. |
| `transition <file> <id> --to <state> --input ...` | `metadata`; según transición, `text` o `into` | Estados admitidos dependen del tipo y estado vigente. Consulta `operations` para el enum y requisitos del ID actual. No deduzcas ni elijas automáticamente una transición. |
| `move <file> <id> --to <topic-id> --input ...` | `metadata` | Solo tema/pregunta a tema; requiere evidencia de aprobación. No mover tema a descendiente. |
| `apply <file> --input ...` | `{operations:[...]}` | Lote atómico: cada miembro usa el contrato tipado `add`, `edit`, `transition` o `move`. Si un miembro falla, no se persiste el lote. |

Todas las entradas de mutación tienen metadata:

```json
{"actor":"Limen","reason":"Registrar pregunta pertinente"}
```

Cuando `operations` indique aprobación requerida, la entrada debe incluir evidencia que haya proporcionado la autoridad humana:

```json
{"actor":"user","reason":"Suficiencia confirmada","approval":{"by":"user","reference":"conversation:message-42"}}
```

La presencia de la forma no autentica por sí misma la decisión.

## Reutilizar un contrato

Consulta primero si necesitas identificar requisitos o argumentos: `python scripts/context.py operations session.json answer-2 --operation transition:Answered --projection operational`. Copia `arguments` como miembro de `operations` en un input de `apply`; rellena únicamente `missing` con datos reales. La aprobación no se obtiene de la consulta.

```json
{"operations":[{"op":"transition","id":"answer-2","to":"Answered","metadata":{"actor":"user","reason":"Suficiencia confirmada","approval":{"by":"user","reference":"conversation:message-42"}}}]}
```

```sh
python scripts/context.py apply session.json --input batch.json --expected-revision 8 --result compact
```

La revisión debe ser la del contexto que se acaba de consultar. El comando vuelve a cargar y validar el archivo bajo lock, compara `--expected-revision`, aplica el lote a una copia y valida la transacción antes de persistir. Una consulta anterior no reserva estado ni autoriza la operación.

## Resultado y simulación

Éxito compacto representativo:

```json
{"ok":true,"dryRun":false,"persisted":true,"revision":9,"previousRevision":8,"affectedIds":["answer-2"],"states":{"answer-2":"Answered"}}
```

`--dry-run` devuelve `dryRun:true,persisted:false`, con la revisión calculada y estados candidatos, sin escribir el JSON. Un error devuelve `ok:false`, `code`, `requirements`, `authorization` y `error`. La forma y clases de códigos se detallan en [recovery.md](recovery.md).
