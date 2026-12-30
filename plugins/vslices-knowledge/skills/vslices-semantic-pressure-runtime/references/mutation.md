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

## Invocación directa y consulta de operaciones

`operations` es una consulta opcional para resolver incertidumbre dependiente del contexto. Si ya conoces el comando, sus parámetros e IDs, la revisión vigente y que se satisfacen sus precondiciones y autorizaciones, invoca directamente el comando de mutación. La consulta no es un paso obligatorio y no autoriza una decisión semántica.

Los argumentos en `operations[].arguments` se pueden copiar como miembro en `apply`; `missing` identifica rutas que faltan. Añade metadata real y cualquier aprobación humana recibida. Nunca inventes una aprobación. Tanto la consulta previa como los argumentos copiados pueden quedar obsoletos: la mutación vuelve a cargar y validar el contexto y compara `--expected-revision` antes de persistir.

### Ejemplos directos

Cada ejemplo muestra el JSON completo pasado por `--input`; `N` representa la revisión que el agente conoce como vigente. El archivo de entrada se guarda, por ejemplo, como `input.json`.

Añadir tema al contexto, tema `ctx`:

```json
{"value":{"type":"topic","id":"T1","title":"Acceso"},"metadata":{"actor":"Limen","reason":"Registrar el tema solicitado"}}
```

```sh
python scripts/context.py add session.json ctx --input input.json --expected-revision N
```

Añadir pregunta al tema `T1`:

```json
{"value":{"type":"question","id":"Q1","text":"¿Qué acceso se necesita?"},"metadata":{"actor":"Limen","reason":"Registrar la pregunta solicitada"}}
```

```sh
python scripts/context.py add session.json T1 --input input.json --expected-revision N
```

Añadir respuesta propuesta a `Q1` (se crea en estado `Pending`):

```json
{"value":{"type":"answer","id":"A1","text":"Acceso de solo lectura","author":"Limen","provenance":"conversation:message-42"},"metadata":{"actor":"Limen","reason":"Registrar la propuesta"}}
```

```sh
python scripts/context.py add session.json Q1 --input input.json --expected-revision N
```

Editar texto de la pregunta `Q1`:

```json
{"changes":{"text":"¿Qué nivel de acceso se necesita?"},"metadata":{"actor":"Limen","reason":"Precisar la pregunta solicitada"}}
```

```sh
python scripts/context.py edit session.json Q1 --input input.json --expected-revision N
```

Una transición semántica requiere conocer el estado y destino admisible. Para una transición `answer-2` a `Answered` cuya consulta marque aprobación humana requerida, la entrada solo puede incluir una aprobación efectivamente proporcionada por la autoridad humana:

```json
{"metadata":{"actor":"user","reason":"Suficiencia confirmada","approval":{"by":"user","reference":"conversation:message-42"}}}
```

```sh
python scripts/context.py transition session.json answer-2 --to Answered --input input.json --expected-revision N
```

Para agrupar contratos ya conocidos, `apply` recibe argumentos como operaciones tipadas:

```json
{"operations":[{"op":"edit","id":"Q1","changes":{"text":"¿Qué nivel de acceso se necesita?"},"metadata":{"actor":"Limen","reason":"Precisar la pregunta solicitada"}}]}
```

```sh
python scripts/context.py apply session.json --input input.json --expected-revision N --result compact
```

### Consultar y reutilizar

Si necesitas conocer disponibilidad, parámetros, valores permitidos o requisitos del estado actual, consulta, por ejemplo:

```sh
python scripts/context.py operations session.json answer-2 --operation transition:Answered --projection operational
```

Con `revision: 8` y `arguments: {"op":"transition","id":"answer-2","to":"Answered"}`, copia esos argumentos a `operations` y completa solo los campos pendientes con datos válidos. `metadata.approval` debe proceder de la autoridad humana, nunca de la consulta. Ejemplo de lote cuando la aprobación ya fue proporcionada:

```json
{"operations":[{"op":"transition","id":"answer-2","to":"Answered","metadata":{"actor":"user","reason":"Suficiencia confirmada","approval":{"by":"user","reference":"conversation:message-42"}}}]}
```

```sh
python scripts/context.py apply session.json --input input.json --expected-revision 8 --result compact
```

La consulta y la mutación son comandos separados: `operations` no reserva estado y la ejecución revalida bajo lock, compara la revisión esperada, aplica a una copia y valida la transacción antes de persistir.

## Resultado y simulación

Éxito compacto representativo:

```json
{"ok":true,"dryRun":false,"persisted":true,"revision":9,"previousRevision":8,"affectedIds":["answer-2"],"states":{"answer-2":"Answered"}}
```

`--dry-run` devuelve `dryRun:true,persisted:false`, con la revisión calculada y estados candidatos, sin escribir el JSON. Un error devuelve `ok:false`, `code`, `requirements`, `authorization` y `error`. La forma y clases de códigos se detallan en [recovery.md](recovery.md).
