# Diagnóstico operativo

El diagnóstico calcula solicitudes candidatas de revisión. No produce veredictos, no cambia el contexto y no consulta disponibilidades de mutación. Interpreta las dimensiones solo el agente con evidencia pertinente; véase [semantic-review.md](semantic-review.md).

## Comando y parámetros

```sh
python scripts/diagnose_context.py <file> [--previous <previous-file>] [--scope incremental|full] [--projection compact|operational|full]
```

| Parámetro | Tipo | Requerido | Valores / valor predeterminado |
|---|---|---:|---|
| `file` | Ruta JSON | Sí | Contexto actual existente. |
| `--previous` | Ruta JSON | No | Snapshot anterior completo. Sin `--scope`, su presencia selecciona `incremental`; su ausencia selecciona `full`. |
| `--scope` | Enum | No | `incremental`, `full`; predeterminado inferido de `--previous`. |
| `--projection` | Enum | No | `compact`, `operational`, `full`; predeterminado `compact`. Controla expansión de `subjects` y entrega de `evidenceRequests`, no el alcance de revisión. |

## Alcance

- `incremental` compara con `--previous` y selecciona entidades cambiadas, relacionadas por referencias/contención y sus temas/resúmenes pertinentes.
- Sin snapshot anterior, el incremental solicitado se eleva a `full`, con limitación declarada.
- Cambio de orientación o actividad `closureProposed`/`closed` también eleva a `full`.
- `full` revisa el ámbito completo y emite la solicitud transversal `context:<contextId>`, también cuando se proporciona snapshot previo.

No hay interpretación automática: `semanticVerdict` y coherencia/cohesión/continuidad quedan como `not-assessed`; `dimensionsPending` nombra las dimensiones a revisar. Sin candidatos no se infiere consistencia. Las relaciones estructurales no son dependencias semánticas exhaustivas.

## Resultado

El informe incluye `revision`, `previousRevision`, `scopeRequested`, `scopeEffective`, IDs cambiados/afectados/candidatos, `selectionReasons`, `semanticReviews`, `subjects`, `dimensionsPending` y `limitations`. `compact` entrega proyecciones breves y sin comandos de recuperación. `operational` añade solicitudes ejecutables `get`; `full` además expande los cuerpos de `subjects`.

Ejemplo de recuperación devuelta (la ruta sale de `file`):

```json
{"entityId":"answer-2","command":"get","arguments":{"file":"session.json","id":"answer-2","--projection":"full"}}
```

Ese comando recupera el cuerpo completo de la entidad, sin sondear operaciones. Se pueden recuperar candidatos en otras llamadas, sin modificar el contexto.

## Recorridos

Incremental: `python scripts/diagnose_context.py current.json --previous previous.json --scope incremental --projection operational`. Usa sus IDs/razones; ejecuta cada `evidenceRequests[].command` con los argumentos indicados.

`scope` determina cuántas entidades considera el Runtime; `projection` determina cuánto contenido entrega la respuesta. Un scope `full` puede devolver candidatos y dimensiones de todo el contexto con cuerpos de `subjects` breves, sin expandir simultáneamente cada cuerpo. `operational` incluye `evidenceRequests` para recuperar selectivamente los sujetos pertinentes con `get --projection full`. `full` amplía los cuerpos de sujetos incluidos en ese informe; úsalo cuando esa expansión aporte información necesaria, no como requisito del scope integral.

Integral ordinaria: `python scripts/diagnose_context.py current.json --scope full --projection operational`. Revisa solicitudes `semanticReviews`, sus dimensiones y motivos; luego ejecuta solo los `evidenceRequests` pertinentes. Mantén pendiente la revisión de cualquier dimensión/evidencia material aún no examinada. El runtime examina alcance integral, pero la entrega operativa no carga automáticamente todos los cuerpos. La salida técnica no autoriza cierre; consulta `semantic-review.md`.

Para una revisión local que no necesita comandos de recuperación, `--scope full --projection compact` puede bastar. Si se necesita historia, citas o contenido completo de sujetos, elige `--projection full` o ejecuta una solicitud `get` individual. Ninguna proyección cambia el alcance ni permite declarar terminada la revisión antes de considerar evidencia material.
