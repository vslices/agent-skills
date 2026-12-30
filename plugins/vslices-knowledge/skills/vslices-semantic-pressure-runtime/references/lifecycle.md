# Inicializar, validar y conservar revisiones

## Inicializar

```sh
python scripts/context.py init <new-file> --orientation <text>
```

No sobrescribe un archivo existente. Devuelve `ok`, `contextId`, `revision:0`, `orientationId` y `activityId`. La orientación inicia sin confirmar y la actividad como `awaitingOrientation`; consulta al usuario y confirma la orientación mediante el contrato de [mutation.md](mutation.md) antes de explorar.

El JSON v1 tiene raíz `schemaVersion`, `id/contextId`, `revision`, `previousRevision`, `activity`, `orientation`, `topics`, `pendingConsequences`, `events` y `sources`. Los IDs navegables son únicos dentro del contexto. Tema contiene resumen, preguntas y subtemas recursivos; pregunta contiene respuestas e `currentAnswerId`; su estado se deriva. La definición estructural completa está en `assets/context.schema.json`; los estados y su interpretación pertenecen a [state-machines.md](state-machines.md).

## Validar

```sh
python scripts/validate_context.py <file> [--previous <previous-file>] [--schema]
```

Verifica invariantes del Runtime, referencias, estados derivados e historial. Con `--previous`, comprueba continuidad de identidad, incremento de una revisión, eventos y transiciones permitidas. `--schema` también usa JSON Schema Draft 2020-12 y requiere el paquete opcional `jsonschema`.

Éxito: `{"ok":true,"revision":9,"elementCount":14,"validatedAgainstPrevious":true,"schemaValidated":false}`. Esta validación es estructural; no decide verdad ni suficiencia.

## Revisiones y persistencia

Cada transacción válida sube exactamente una unidad, establece `previousRevision` y añade eventos inmutables. Guarda snapshots previos fuera de la CLI si se necesitarán para comparar incrementos o auditoría. El historial por entidad no sustituye un registro completo de versiones.

Las mutaciones exigen `--expected-revision`. En POSIX usan lock cooperativo y reemplazo atómico con temporal en el mismo directorio. En entornos sin `fcntl` el contrato es escritor único; no se promete bloqueo entre escritores concurrentes. Consultas y diagnóstico nunca escriben ni suben la revisión.

## Preparar revisión integral

Después de cambios ordinarios, conserva el JSON previo para `diagnose_context.py --scope incremental --previous`. Antes de cierre, ante cambio de orientación o si la evidencia incremental resulta insuficiente, solicita `--scope full`. El [contrato de diagnóstico](diagnosis.md) distingue candidatos estructurales de la revisión semántica humana. El cierre sigue bajo autoridad humana.
