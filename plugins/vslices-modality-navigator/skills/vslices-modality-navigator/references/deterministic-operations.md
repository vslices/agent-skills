# Operaciones deterministas — Modality Navigator preview.1

Delegar al mecanismo lo que depende de contratos y entradas explícitas; conservar en el agente la interpretación, selección de evidencia, atribución, juicio semántico, decisión y explicación del trabajo. El [contrato 0.1.0](state-and-evolution.md) tiene su propia semántica; no hay migración, otro almacén obligatorio ni motor común con Lifecycle.

## Ruta habitual

Ubicar la instalación real de la skill y el estado autorizado; ejemplos de comandos relativos a esas variables:

```sh
python "$SCRIPT" summary "$STATE"
python "$SCRIPT" query "$STATE" --collection openQuestions --expected "$BASE"
python "$SCRIPT" get "$STATE" selection current --expected "$BASE"
python "$SCRIPT" template > "$PLAN"
python "$SCRIPT" preview-ops "$STATE" --expected "$BASE" --plan "$PLAN"
python "$SCRIPT" apply-ops "$STATE" --expected "$BASE" --plan "$PLAN" --plan-sha256 "$PLAN_HASH"
python "$SCRIPT" summary "$STATE"
python "$SCRIPT" verify "$STATE" "$EVOLUTION"
```

`BASE` es el expected devuelto por summary/read, `PLAN_HASH` es planSha256 de preview-ops, y `EVOLUTION` es evolutionPath devuelto por apply-ops. Completar el input temporal y revisar el preview antes de aplicar: no persistir plantillas, hashes inventados ni candidatos semánticamente insuficientes. Reutilizar el mismo plan y base; si cambian, volver a revisar. apply-ops acepta omitir el hash del plan para uso programático, pero se recomienda suministrarlo para vincular el plan revisado. No se exige regenerar el estado como entrada ni leer toda la historia al iniciar cada uso. El resumen lee/valida el estado vigente completo internamente y devuelve una proyección acotada.

## MN-01 — Inicialización y plantillas

```sh
python "$SCRIPT" template --scope-id "$SCOPE_ID" --description "$DESCRIPTION" > "$PLAN"
python "$SCRIPT" template --collection selection --op add
python "$SCRIPT" template --collection assessments --op update
python "$SCRIPT" preview-ops "$STATE" --expected absent --plan "$PLAN"
python "$SCRIPT" init "$STATE" --plan "$PLAN" --plan-sha256 "$PLAN_HASH"
```

template imprime JSON no persistido con placeholders nulos y estructuras mecánicas. Las plantillas no constituyen evidencia. init es aplicación explícita contra base absent, no una escritura de candidato vacío por defecto; exige plan, actor, resumen, razón y fuentes reales, con scope explícito. Si existe historia sin estado, no inicializa: auditar y reconstruir. Un plan de inicialización sin registros se permite solo ante falta concreta de evidencia descrita por el autor. Los defaults unknown/unassessed no seleccionan modalidad ni afirman ausencia de una previa. La plantilla usa ID fijo current para selection; no añade registro por sí sola. Las plantillas de colección documentan la forma del registro; completar sus afirmaciones antes de aplicar.

## MN-02 — Plan incremental

Raíz cerrada: actor, summary, reason, sources, operations, y scope **solo al inicializar**. Las anotaciones por operación contienen summary, reason y sources específicos. No inventar ni heredar evidencia automáticamente. Ejemplo sintético de edición de pregunta:

```json
{
  "actor": "Autor del uso",
  "summary": "Revisar continuidad",
  "reason": "Se recibió información nueva",
  "sources": [{"locator": "fixture:input", "detail": "Ejemplo ilustrativo"}],
  "operations": [
    {
      "op": "update",
      "collection": "openQuestions",
      "id": "question-a",
      "fields": {"text": "Pregunta revisada"},
      "summary": "Reformular pregunta",
      "reason": "Precisar el alcance de incertidumbre",
      "sources": [{"locator": "fixture:input", "detail": "Ejemplo ilustrativo"}]
    }
  ]
}
```

Sustituir los datos ilustrativos por evidencia/atribución reales. Mantener coherencia de texto, kind, attributedTo y sources: cambiar texto no autoriza conservar citas que ya no sustentan la afirmación. El mecanismo no infiere esa relación.

| Operación | Cuerpo adicional | Comportamiento |
| --- | --- | --- |
| add | value, id opcional (ausente/null) | Crea registro ausente; genera ID reproducible a partir de base, alcance, índice y operación si no se proporciona; selection usa ID fijo current. No sobreescribe; usar ID explícito cuando otras operaciones lo referencian. |
| update | id y fields **o** edits | Reemplaza campos top-level conocidos o ejecuta ediciones anidadas explícitas; preserva el resto. |
| remove | id | Retira registro existente, sin cascada; exige resolver explícitamente las referencias que quedarían colgantes. |

Consolidar una operación por registro. Las ediciones anidadas se expresan como lista ordenada `edits`, cada una con op, pointer (JSON Pointer relativo al registro) y value excepto remove. `add` agrega propiedad ausente de objeto, `replace` reemplaza propiedad/índice existente, `remove` retira propiedad/índice existente, `append` agrega valor a un array existente. No hay inserciones implícitas, root replacement, JSON merge, ni inferencia de índices. Los índices de array corresponden al resultado de las ediciones anteriores de ese plan. Ejemplo: `{"op":"append","pointer":"/assessmentIds","value":"assessment-a"}` (ID ilustrativo; usar uno existente). Usar `fields` cuando ya se tiene el campo íntegro. Validar el candidato final en conjunto, incluido el grafo de referencias. No cambiar identidad/alcance por plan.

preview-ops no escribe; devuelve expected, planSha256, from, to, outcome, operaciones resueltas (IDs y changed), lista compacta de campos alterados/digests de registros, impactos y diagnósticos. Pasar --details si se necesitan before/after completos y anotaciones. La revisión/digest y los IDs generados de preview y apply coinciden para base y plan iguales; useId y recordedAt de evolución se crean al persistir. El mecanismo deriva las anotaciones de cambios netos, determina revisión y construye ambos resultados mediante la persistencia existente. Un update idéntico se marca changed=false; si no hay delta, no incrementa revisión ni inventa una anotación de cambio. El significado del uso sin cambio debe constar en las anotaciones de raíz. Para un uso sin cambios, operations=[].

## MN-03 — Recuperación de información

| Comando | Devuelve |
| --- | --- |
| summary STATE | Alcance, endpoint, expected, historia de cabecera, selección y kind de su basis, conteos de colecciones, evaluaciones por modalidad/viabilidad, propuestas por acción y kinds de afirmaciones. Si estado realmente ausente devuelve status=absent. No infiere modalidad. |
| query STATE | Registros con collection/id/value o --ids-only. Filtros combinables: --collection, --kind (existe afirmación de ese kind en el registro), --status (selección), --modality, --feasibility (assessments), --action (recommendations), --id-prefix. Sin ranking semántico ni inferencia de modalidad. |
| get STATE COLLECTION ID | Registro exacto. |
| references STATE COLLECTION ID | Relaciones explícitas entre selection/recommendations, assessments y considerations, entrantes o salientes; no inferencia a partir de texto. |
| read STATE | Estado completo (compatibilidad, cuando resulte pertinente). |

Usar --expected para consultar una sola base. query/references/history/changes/sources admiten --offset y --limit (1..100, default 25) y devuelven total y nextOffset. La unidad paginada es registro/evento/cambio/locator, no bytes; un único registro puede ser grande. Orden estable de colecciones e IDs. No concluir irrelevancia de registros no leídos ni ausencia de hechos del mundo por falta de registros.

## MN-04 — Diagnóstico

```sh
python "$SCRIPT" diagnose "$STATE"
python "$SCRIPT" diagnose "$CANDIDATE" --candidate
```

diagnose analiza el archivo sin mutarlo, agrupa errores independientes de raíz, colecciones, registros e integridad referencial. Reutiliza el contrato de persistencia; reporta el primer error de contrato de cada registro, además de referencias faltantes y duplicados exactos detectables independientemente. Corregir y reejecutar para descubrir errores internos sucesivos; no promete enumerar todo error de un registro inválido. Detecta sintaxis/clave duplicada, forma, revisión, cardinalidad, referencias, bases de selección/recomendación y viabilidad. Los duplicados exactos dentro de una colección son review, nunca un criterio de fusión. preview-ops informa las aristas explícitas añadidas, retiradas y entrantes a registros modificados (no impacto semántico). Errores de plan/contrato fallan antes de persistir; si el guardado interrumpe, revisar estado, lock y pending.

Los diagnósticos tienen code, pointer, severity, detail y file cuando aplica. Los comandos nuevos devuelven JSON estructurado incluso ante error de ejecución esperado; status=invalid sale con código no cero. status=unverified informa falta de comprobación, review-required requiere revisión, structurally-consistent solo acredita comprobaciones estructurales realizadas. No asumir verdad por cualquiera de ellos. Los comandos de candidato completo conservan el patrón del precedente Lifecycle (error en stderr y código no cero).

## MN-05 — Continuidad integral

```sh
python "$SCRIPT" audit "$STATE"
python "$SCRIPT" history "$STATE" --limit 10
python "$SCRIPT" changes "$STATE" --from-revision 1 --to-revision 2 --collection assessments
python "$SCRIPT" restore-local "$STATE"
```

audit lee, valida, ordena y reproduce las evoluciones locales retenidas; comprueba archivos, IDs, productores por revisión, saltos, extremos, cambios y congruencia con el estado actual. Distingue historia no presente, estado reconstruible ausente y cadena inválida. Una historia comenzada a mitad (estado previamente copiado sin historia completa) no permite declarar reconstructibilidad integral. Recuperar la historia externa si existe; no sintetizar la inicialización. Un hueco de no-ops no es detectable sin inventario externo, y su orden dentro de una revisión es solo de presentación. No utiliza timestamps como causalidad.

history devuelve metadatos de los usos, incluidos no-ops; changes devuelve cambios exactos con ruta y pointer del evento, filtrables por colección/ID y rango de revisiones destino (from excluida, to incluida). Ambas consultan una historia auditada; --expected-history permite estabilizar paginación de la historia incluso cuando un no-op no cambia el digest del estado. --expected estabiliza la base. Si falla audit, resolver y revisar, no filtrar el problema. restore-local requiere estado ausente, conserva los eventos y restaura solo si replay completo es congruente; usar después de revisar scope, inventario y autoridad. replay y restore ahora aceptan archivos explícitos en cualquier orden, con verificación de los extremos. recover sigue siendo recuperación explícita de una escritura pendiente.

## MN-06 — Procedencia verificable localmente

```sh
python "$SCRIPT" sources "$STATE"
python "$SCRIPT" sources "$STATE" --root "$SOURCE_ROOT" --bindings "$BINDINGS" --include-history
```

Inventaría locators exactos con archivo/punteros de ocurrencias en estado vigente y, si se pide, historia auditada. No interpreta URLs, nombres ni detalles como localizadores de archivos por heurística, no ejecuta comandos de fuentes ni hace red. Los bindings son un input temporal **explícito** que mapea cada locator a path relativo a una raíz autorizada, sha256 opcional de bytes, pointer opcional y expectedValue opcional (requiere pointer). Ejemplo de forma sintética:

```json
{
  "fixture:input": {
    "path": "evidence.json",
    "pointer": "/decision/status",
    "expectedValue": "proposed"
  }
}
```

La raíz puede ser distinta del estado/documentación; para fuentes en otras raíces ejecutar comprobaciones separadas. Rechaza rutas absolutas, traversal y symlinks que resuelvan fuera de raíz, comprueba existencia/lectura, hash esperado (si se suministra), resolución exacta del puntero JSON y valor esperado (si se suministra). No imprime el valor fuente, solo digest/puntero/estado. Sin binding o archivo accesible: unverified; hash/valor/puntero no coincidente o binding inválido: invalid; coincidencias precisan qué se comprobó (located, matched-digest, resolved, matched-exact-value). Un archivo local ubicado sin digest/valor esperado no acredita revisión ni cita exacta. No afirmar autenticidad, autoridad, vigencia ni entailment semántico; este mecanismo no reemplaza la procedencia de Docs Standard. La comprobación es local al instante y no protege de escritores externos que cambien archivos durante la lectura.

## MN-07 — Evidencia y coste

Consultar [evaluación](../EVALUATION.md). Las operaciones mecánicas no requieren un LLM, solo Python estándar. El script lee estado completo para integridad, lo que reduce contexto enviado al agente y escritura manual, no necesariamente CPU/IO del sistema. Preview compacto no elimina el detalle persistido: ambos JSON completos conservan sus responsabilidades. No se introducen cachés, índices persistentes, migración, normalización semántica, ejecución automática de Docs Standard ni selección automática de modalidad. No asumir que el precio de inferencia o los errores semánticos disminuyen en la misma proporción de bytes.


## Candidato completo (alternativa de autoría)

Si ya se dispone de un candidato íntegro, conservar base revision y scope (0 en inicialización), preparar notes con actor, summary, reason, sources y changes (una anotación exacta por cada collection/id cambiado con summary/reason/sources). Usar `preview STATE --expected BASE --candidate CANDIDATE --notes NOTES` y `apply` con los mismos argumentos. No requiere regenerar el estado como tarea rutinaria. El mismo contrato, validación, replay, lock, generación del evento y protección de base se aplican en ambos modos. `verify STATE EVOLUTION` comprueba correspondencia de evento con destino vigente y replay inverso; no sustituye audit integral para un evento histórico o una cadena completa.
