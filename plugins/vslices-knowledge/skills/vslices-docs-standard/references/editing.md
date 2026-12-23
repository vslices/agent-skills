# DS-08 — Escritura localizada por identidad

Continuar una instancia JSON existente mediante operaciones sobre IDs estables, sin regenerar el artefacto, reinterpretar fuentes intactas ni reemplazar el documento completo como acto de autoría. La escritura física sigue siendo el reemplazo atómico de una instantánea JSON pequeña (DS-06); se modifica solo el contenido semántico seleccionado. No hay un segundo modelo persistido, diff semántico automático, caché ni SQLite.

## Uso sencillo

Crear inicialmente la instancia con las operaciones de DS-05 y guardar según DS-06. Para continuar una instancia existente, usar editing.py. Primero preparar una lista JSON de operaciones, con IDs de la instancia actual y citas concretas. Ejemplo esquemático de actualizar un fragmento (sustituir ID y sources por valores reales):

```json
[
  {
    "op": "update",
    "kind": "fragment",
    "id": "UUID-del-fragmento",
    "data": {
      "text": "La regla vigente, incluidos sus límites.",
      "sources": []
    }
  }
]
```

El ejemplo omite deliberadamente el contenido de las citas; sources no puede estar vacío. Obtener fuentes concretas mediante provenance.py; para JSON proporcionar instantáneas exactas de las revisiones usadas. No fabricar un digest o puntero.

```sh
python scripts/editing.py --registry targets.json --operations ops.json \
  --source context.json inputs/context-r6.json \
  --scope nexus.json --scope path.json doc.json
```

Por defecto prepara una vista previa (no modifica el JSON). Revisar changes (IDs agregados, actualizados o retirados, incluyendo contenedores), incomingReviewCandidates, validation y baseSha256. Ejecutar el mismo comando con `--apply --expect SHA256_DE_LA_VISTA_PREVIA` para persistir. El digest identifica la instancia base (no los bytes de formato ni solo el número de revisión). El resultado de apply informa los nuevos IDs y revisión efectivos; los UUID creados durante preview son provisionales. Para usar el ID de un nodo recién creado en otra operación, utilizar el resultado aplicado y continuar en otra revisión. Varias operaciones sobre IDs existentes pueden aplicarse juntas en una revisión.

API equivalente: `edit_file(registry, destination, scope_paths, operations, snapshots=[(locator, snapshot)], complete=False, expected=..., apply=True)` en editing.py. Se puede repetir --source para distintas revisiones de un mismo locator. El destino siempre pertenece al alcance; --scope agrega archivos independientes, no rutas deducidas de citas. Para operaciones que retiran nodos, entregar todos los artefactos persistidos del alcance de identidad y declarar --complete. Esta es una afirmación del llamador; el mecanismo no descubre archivos ni prueba que se hayan entregado todos. No exigir que una asociación registrada se materialice solo por existir.

## Operaciones admitidas

Cada operación tiene op, kind (salvo limitaciones), ID para update/remove, data para add/update y razón explícita para remove. No usar índices de lista como identidad. Los campos de creación y actualización se limitan a los del nodo, no aceptar ID ni propiedades arbitrarias.

| Clase | add | update | remove |
| --- | --- | --- | --- |
| question | data: text, reason, parent; o definitionId en lugar de text para Path | text/reason/parent de pregunta propia; solo reason de pregunta normativa seleccionada | Sin respuesta ni limitación; resolver hijos, puntos y referencias explícitamente |
| answer | parent = ID de pregunta (rootId para raíz), data.fragments = lista no vacía de text/sources | Editar sus fragmentos; conservar ID de respuesta | Retirar explícitamente respuesta y fragmentos; validar referencias |
| fragment | parent = ID de respuesta; data: text, sources | text y/o sources, siempre incluir sources | No retirar último fragmento; usar remove answer |
| point | questionId, label, sources, targetId opcional | campos de point; targetId null lo omite | Resolver conexiones y referencias explícitamente |
| connection | from, to, relation, sources | mismos campos, conservar ID | Retirar conexión concreta |
| reference | from/to (direcciones tipadas), relation, reason, sources | mismos campos, conservar ID | Desvincular sin eliminar destino |

parent null representa el nivel superior; en raíz se puede usar rootId donde se indica. La pregunta raíz y la responsabilidad seleccionada (incluida typeless) no se sustituyen aquí; un cambio de responsabilidad requiere una decisión de autoría distinta, no un patch accidental.

Limitaciones:
- `{"op":"set-limitation","id":"ID-pregunta","data":{"status":"partial","reason":"...","sources":[...]}}` usa el contrato DS-05/06; conflicting incluye positions atribuidas. No retirar una respuesta implícitamente al poner unknown, conflicting o not-applicable: retirar respuesta de forma explícita en el mismo lote.
- `{"op":"clear-limitation","id":"ID-pregunta","reason":"..."}` retira solo la limitación. Editar un fragmento no la elimina. No asumir que dejar de citar una incertidumbre la resuelve.

Las nuevas fuentes JSON y las fuentes de contenido modificado deben resolver contra su revisión exacta. Las citas de contenido intacto no se reconstruyen ni se exige que sus snapshots históricos estén disponibles; su ausencia se informa como unverified. Fuentes no JSON siguen admitidas, pero sin verificación automática. Mantener revisión humana/semántica de los cambios y su atribución.

## Garantías

- Aplicar sobre copia de la instancia base. Validar el lote final con DS-07 antes de reemplazar el archivo; una operación inválida o un error de validación no escribe conocimiento. Los cambios nuevos de referencia exigen que ambos extremos estén en el alcance suministrado y resuelvan, aunque el alcance sea parcial. No corregir automáticamente referencias entrantes.
- Eliminar nodos requiere declaración explícita de alcance completo para comprobar referencias conocidas. No hay eliminación en cascada de otros nodos/artefactos. Una respuesta contiene sus propios fragmentos; remove answer retira esa unidad explícitamente. Para eliminar un nodo referenciado desde otro archivo, primero editar explícitamente esa referencia y después retirar el nodo. No hay transacción multiarchivo.
- La comparación de la instantánea base exacta detecta revisiones obsoletas incluso si dos ramas comparten número de revisión. No-op conserva los bytes y revisión previos. Se incrementa una vez por lote.
- Bloquear cooperativamente registro y archivos de instancia suministrados, en orden estable, durante lectura, comprobación y commit de un solo archivo, usando los locks POSIX ya presentes; soltar al finalizar. Preview puede crear archivos operacionales .lock, no modifica JSON. No garantiza concurrencia con editores externos, alcance no suministrado, cambios fuera de la sesión ni durabilidad multiarchivo; se conserva el límite de fcntl en Python Windows nativo.
- Reportar referencias entrantes a nodos editados, retirados o contenedores cuyo contenido cambió dentro del alcance suministrado como candidatos de revisión, no como prueba de impacto semántico ni autorización para propagar cambios. Se mantiene Git como historial; guardar las razones del cambio en el flujo de trabajo/commit cuando corresponda, no duplicar un historial canónico.

DS-09 [proyecta](projection.md) el estado resultante sin volver a interpretar el conocimiento. DS-10 prepara [diagnósticos semánticos atribuidos](diagnostics.md); DS-11 evalúa fidelidad mediante casos reales. Knowledge Reader permanece independiente y no participa en invalidación ni mantenimiento de caché.

## DI-05/06

Consultar [contenido estructurado y tags](structured-content.md) para la extensión experimental. Los datos estructurados son valores copiados exactamente y las etiquetas no son relaciones ni nuevos tipos.
