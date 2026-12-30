# Consultar y recuperar conocimiento

Ejecuta desde la carpeta del skill. Todos los comandos de esta referencia son de solo lectura. `file` es una ruta JSON existente; `id` es un ID exacto del contexto.

## Consultas

| Comando | Intención y sintaxis | Resultado |
|---|---|---|
| `get` | `python scripts/context.py get <file> <id> [--projection <projection>]`; `--expand` sigue disponible como alias de `full` | `{"type":"question","value":{...}}`; la pregunta incluye estado derivado. |
| `list` | `python scripts/context.py list <file> [--type <type>] [--state <state>] [--topic <topic-id>]` | Array de `{id,type,state,label}`. Filtros opcionales se combinan. |
| `search` | `python scripts/context.py search <file> --text <text>` | Array de `{id,type,snippet}`; búsqueda literal sin distinción de mayúsculas en `text`, `title` o `proposal`. |
| `tree` | `python scripts/context.py tree <file>` | Temas anidados, IDs, títulos y estado de preguntas; no cuerpos. |
| `references` | `python scripts/context.py references <file> <id>` | Array `{id,type}` de referencias directas. |
| `backlinks` | `python scripts/context.py backlinks <file> <id>` | Array `{id,type}` de entidades que referencian el ID. |
| `history` | `python scripts/context.py history <file> <id>` | `{id,history,events}` con eventos completos dirigidos a la entidad. |

`type` corresponde a los tipos existentes (`context`, `orientation`, `activity`, `topic`, `summary`, `question`, `answer`, `consequence`, `event`, `source`). `state` filtra el estado persistido o derivado; los elementos sin estado devuelven `null`.

## Proyecciones de `get`

`--projection` acepta `compact`, `operational` o `full`; por omisión es `compact`.

| Valor | Información |
|---|---|
| `compact` | Propiedades locales breves, sin arrays descendientes ni `history`. Tema agrega conteos; pregunta agrega conteo de respuestas y estado derivado. |
| `operational` | La proyección compacta más `operations` para esa entidad. Puede evaluar disponibilidad de operaciones. |
| `full` | Propiedades completas de esa entidad, incluidas historias y descendientes. No consulta operaciones ni devuelve todo el contexto. |

Ejemplo: `python scripts/context.py get session.json question-7 --projection full`. La salida anterior `{type,value}` se conserva. Para recuperar evidencia diagnóstica sin sondear mutaciones, usa `full`; consulta [diagnosis.md](diagnosis.md).

## Consultar operaciones

```sh
python scripts/context.py operations <file> [id] [--operation <operation>] [--to <topic-id>] [--projection <projection>]
```

`--operation` limita por nombre exacto como `transition:Answered`, `edit` o `move`. `--to` limita destinos de movimientos y solo aplica a `move`. La proyección predeterminada es `operational`.

- `compact`: revisión y, por operación, `entityId`, `entityType`, `entityState`, `operation`, `status`, `missing`, `requirements` y `authorization`; no construye contratos detallados.
- `operational` y `full`: incluyen además `command`, `arguments`, `parameters` y `missing`.

Ejemplo de salida operativa representativa:

```json
{"revision":8,"entityId":"answer-2","operations":[{"entityId":"answer-2","entityType":"answer","entityState":"Pending","operation":"transition:Answered","command":"transition","arguments":{"op":"transition","id":"answer-2","to":"Answered"},"parameters":[{"path":"id","type":"string","required":true},{"path":"to","type":"string","required":true,"allowedValues":["Absorbed","Answered","Partial","Rejected"]},{"path":"metadata.approval","type":"object","required":true,"when":"human approval","properties":["by","reference"]}],"missing":["metadata.actor","metadata.reason","metadata.approval"],"status":"conditional","authorization":"human_approval","requirements":[{"code":"authorization_required","parameter":"metadata.approval"}]}]}
```

Los IDs y argumentos conocidos se copian a la operación correspondiente. Los contratos describen rutas, tipos, obligatoriedad, condiciones y conjuntos `allowedValues`; un conjunto vacío indica que no hay valor estructural admisible en la revisión consultada. `missing` enumera rutas que el agente debe aportar. `authorization` separa `human_approval` de disponibilidad estructural. Nunca convertir un valor permitido en selección semántica ni fabricar aprobación. La ejecución revalida contra la revisión vigente; ver [mutation.md](mutation.md).

Ejemplo compacto representativo:

```json
{"revision":8,"entityId":"answer-2","operations":[{"entityId":"answer-2","entityType":"answer","entityState":"Pending","operation":"transition:Answered","status":"conditional","missing":["metadata.actor","metadata.reason","metadata.approval"],"requirements":[{"code":"authorization_required","parameter":"metadata.approval"}],"authorization":"human_approval"}]}
```

`status` describe disponibilidad estructural; `missing` son campos de entrada pendientes; `requirements` contiene precondiciones/requisitos estructurados; `authorization` declara el tipo de aprobación necesaria. Si necesitas tipos, enum o argumentos rellenables, repite la misma consulta con `--projection operational`.
