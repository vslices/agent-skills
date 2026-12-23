# Contratos preview 0.1.0

El validador ejecutable es `scripts/participation.py`. JSON UTF-8, claves únicas, sin NaN, mapas indexados por ID estable. IDs de 1–128 caracteres ASCII alfanuméricos con . _ : - internos; el generador produce UUID hex. El ID de estado y todos los IDs de entidades son distintos dentro de una instancia; coincidencia entre instancias es candidato, no equivalencia. Campos enumerados son requeridos salvo Reference y propiedades opcionales de inline. Arrays vacíos representan falta de elementos registrados, no ausencia de trabajo o autoridad; null expresa desconocimiento cuando se admite. Cadenas no vacías. Los templates son esqueletos para completar, no evidencia ni registros válidos por sí mismos.

## Estado

```json
{
  "kind": "vslices-participation",
  "schemaVersion": "0.1.0",
  "id": "state-example",
  "revision": 1,
  "scope": {"description": "Ámbito explícito"},
  "efforts": {}, "actors": {}, "participations": {},
  "contributions": {}, "relations": {}, "claims": {}
}
```

| Colección | Campos |
|---|---|
| efforts | id, name, description, purpose (KnowledgeReference/null), status, origin, references |
| actors | id, name, description, kind (abierto), references |
| participations | id, actorId, effortId, description, status, roles, responsibilities, commitments, authority (arrays KnowledgeReference), origin, references |
| contributions | id, effortId, description, attributions (array no vacío de {actorId, description}, actores distintos), kind, intention (string/null), result (string/null), occurredAt (momento/TemporalExtent/null), references |
| relations | id, sourceEffortId, targetEffortId, kind, description, attributedTo (IDs), validFrom, validUntil (momento/null), references |
| claims | id, kind, description, attributedTo (IDs), references |

Estados y kinds cerrados iniciales en [semántica](semantics.md). Tipos:

- Reference: `{"locator":"state:other","selector":"/efforts/e-1","description":"evidencia","revision":2,"digest":"..."}`; solo locator requerido. Selector, description, revision (positiva o etiqueta externa), digest opcionales. `#` o `state:<ID propio>` + selector exige entidad local presente. Referencia explícita a un estado/artefacto externo con selector exacto `/colección/id` permite un vínculo externo no resuelto; no implica existencia. Los scripts resuelven únicamente estados locales suministrados, con selector de entidad y verificación opcional de revisión/hash de estado. No interpretan selector de evidencia arbitraria.
- Origin: kind (initiated/discovered/mixed/unknown), description, startedAt, recognizedAt, recordedAt, attributedTo (IDs), references. Los dos primeros momentos de trabajo/reconocimiento pueden ser null; recordedAt obligatorio. No se ordenan artificialmente.
- TemporalExtent: `{"from":"2026-12-20","to":null,"description":null}`. Fechas ISO día o timestamps ISO con offset; intervalos con extremos desconocidos. Extremos conocidos no invertidos.
- KnowledgeReference: `{"kind":"inline","value":{"description":"...","kind":"proposal","attributedTo":[],"references":[]}}` (solo description dentro de value requerido) o `{"kind":"reference","claimId":"c-1"}`.

Referencias internas deben resolver en la colección correcta. No hay cascadas. Una operación de retiro que dejaría referencias internas huérfanas se rechaza; revisar explícitamente la relación. Scope es inmutable en esta preview (reorganizar físicamente sí es posible).

## Evolución

kind=vslices-participation-evolution, schemaVersion=0.1.0, id, stateId, useId (UUID hex), scope (copia para reconstrucción), recordedAt, actor (id/name del registrador, no necesariamente entidad), from/to (revision/digest; from null al inicializar), outcome, reason, summary, changes, references. Cada cambio: collection, entityId, before, after, reason, references. Incorporación before null, retiro after null, actualización ambos. Initialized revision 1; changed incrementa exactamente una revisión y contiene cambios; unchanged conserva endpoints e identidad, sin cambios, sin reescribir estado. ID de evolución = evolution- + useId.

Digest SHA-256 sobre JSON canónico de objeto completo (sort_keys, ensure_ascii, separadores compactos); no es firma ni certificación semántica. Los deltas llevan registros completos para replay y verificación inversa. El orden se obtiene por revisión, cambio material antes de no-op, y luego recordedAt/useId entre no-ops de una misma revisión. Sin promesa de orden causal entre usos sin cambio ni de consenso distribuido.
