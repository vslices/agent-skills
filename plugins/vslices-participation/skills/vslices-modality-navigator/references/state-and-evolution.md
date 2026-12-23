# Estado y evolución — contrato 0.1.0

Dos JSON diferenciados por uso completado. El contrato es preview de #19/#20 inspirado en Lifecycle preview.2; no define semántica normativa. El estado vigente se consulta antes de interpretar y actualizar; la evolución conecta dos instancias y conserva razones, fuentes y atribución para continuidad/auditoría y Docs Standard.

## Ubicación e identidad

Identificar alcance explícito y propietario de almacenamiento (p. ej. grupo, esfuerzo o proyecto si realmente comparte ámbito). Reutilizar ruta existente; si no hay convención y existe raíz autorizada, proponer `.vslices/modality.json`. No buscar otros proyectos ni inferir rutas comunes de code/docs. El script deriva carpeta hermana `modality-evolution/` del stem elegido. En ella publica un evento por uso `<revision-destino>-<useId>.json`; conservar sin reescribir por convenio, incluido el acceso a fuentes citadas. No es caché. `scope.id` y descripción inmutables dentro de este preview; una migración requiere decisión/revisión separada y no está implementada.

La revisión es entero local (primera 1); aumenta solo por cambios netos de registros. SHA-256 de JSON canonicalizado por Python (ASCII, claves ordenadas, separadores compactos) identifica la instantánea no su verdad. IDs estables ASCII de 1–128 caracteres, primer carácter alfanumérico, siguientes letras/números y . _ : -. No regenerarlos para cambiar texto. `selection/current` es una identidad fija, no una lista de elecciones vigentes.

## Estado vigente

Candidato mínimo antes de inicialización; no guardarlo automáticamente sin recuperar información material.

```json
{
  "schemaVersion": "0.1.0",
  "kind": "vslices-modality",
  "scope": {"id": "example", "description": "Alcance explícito"},
  "revision": 0,
  "selection": {},
  "considerations": {},
  "assessments": {},
  "recommendations": {},
  "openQuestions": {},
  "lifecycleReferences": {}
}
```

Cada colección es un mapa de registros por identidad. Las afirmaciones registran `kind` (observed, interpretation, proposal, decision, unknown, conflict), `text`, `attributedTo`, `sources` (lista de objetos locator/detail con textos no vacíos; solo unknown admite fuentes vacías). Una interpretación no es decisión, ni una fuente de evidencia acredita autoridad por existir. Preservar posiciones y fuentes discrepantes, no borrar por aparente redundancia.

| Colección | Registro |
| --- | --- |
| selection | Solo ID `current`: status, modality, basis (afirmación), assessmentIds (lista de IDs existentes). Puede estar ausente si no se registró información. |
| considerations | Afirmación sobre hechos, incertidumbres, conocimiento local/general, necesidades, restricciones, prioridades, riesgos y evidencia materiales. No implica clasificación de Orientation Factors. |
| assessments | modality, feasibility, basis (afirmación), considerationIds (IDs existentes). Juicio situado y atribuible, no ranking automático. |
| recommendations | action, modality, basis (afirmación proposal), assessmentIds (IDs existentes). Recomendación vigente/pendiente que debe revisarse si deja de corresponder. |
| openQuestions | Afirmación sobre incertidumbre o conflicto relevante. |
| lifecycleReferences | Afirmación con referencias de evidencia externa de Lifecycle; no replica su estado ni crea dependencia. |

`modality`: context-first, problem-first, slice-first; null solo donde el tipo lo permite. No hay valor por defecto ni modalidad "unknown". En selection:

- status=unknown, modality=null, basis.kind=unknown/conflict: selección no establecida en evidencia; preservar fuente incluso si se observa trabajo similar a una modalidad.
- status=unselected, modality=null, basis.kind=decision/observed: evidencia explícita de no disponer de selección vigente (no inferida de falta de registros).
- status=selected, modality=valor válido, basis.kind=decision/observed: registrar autor con capacidad o evidencia atribuible de decisión establecida. El validador no acredita autoridad real; no falsificar basis. Cambiar status o modality de un registro existente exige modificar basis explícitamente. Corrección de conocimiento puede volver a unknown; retirar registro solo con corrección justificada preservada en evolución.

Assessment feasibility=unassessed, uncertain, feasible, infeasible. Las dos últimas requieren basis.kind=observed/interpretation/decision, una valoración sustentada, no certeza automática. No calcular puntuaciones, no exigir assessment de las tres modalidades, no bloquear selección por cantidad de assessments; si existen discrepancias o falta información, reconocerlas. Una valoración feasible no cambia selection.

Recommendation action=select, maintain, switch (requieren modalidad destino), defer (modality=null), reconsider (modality válida o null). Siempre basis.kind=proposal. No prescribe una transición ni actualiza selection cuando se agrega/edita. La acción explica qué se propone, no una validación de que sigue siendo oportuna: al revisar evidencia, retirar/revisar recomendaciones superadas mediante operación explícita y razón. La confirmación se registra separadamente en selection; no convertir kind de la recomendación en decision.

Relaciones internas: selection/recommendations → assessments → considerations. IDs de cada lista únicos y resolubles en su colección; referencias por locator (Lifecycle u otras fuentes) se conservan como evidencia, no se tratan como FK local. No inferir relaciones por texto; no cascadas de retiro ni sincronización. La estructura de un uso puede corregir registros y referencias juntos. El modelo no define coordinación de grupos, membresía, ni agregación de modalidades.

## Evolución por uso

Raíz cerrada: schemaVersion, kind=vslices-modality-evolution, scope, useId, recordedAt (UTC momento de registro no fecha de hechos), from (null o {revision,sha256}), to ({revision,sha256}), outcome=initialized/changed/unchanged, actor, summary, reason, sources, changes. Cada cambio: collection, id, before, after (null si no existe), summary, reason, sources. El actor del incremento no sustituye persona/autoridad atribuida en las afirmaciones. El mecanismo calcula cambios exactos y exige anotaciones del autor por registro cambiado; no infiere razones ni inventa decisiones. Mantener razón general del uso aun si changes=[] y from=to; no reescribir estado en no-op.

Entidad viva, no documento normativo ni diff puramente sintáctico. Docs Standard puede consumir los eventos como JSON genérico y citar punteros efectivos, por ejemplo /summary o /changes/0/after/basis, preservando kind, attributedTo, sources, razón y digest. No inferir aprobación ni vigencia de una propuesta por su cita; no mutar los dos resultados ni llamar Docs Standard desde el script.

## Persistencia y recuperación

Usar [operaciones deterministas](deterministic-operations.md) en vez de escribir archivos de estado manualmente. Leer/head valida cabecera y últimos eventos, no reconstruye toda la historia. Un estado copiado sin historia puede leerse, pero no se afirma que sea reconstruible desde archivos ausentes. Replay/audit revisan cadena retenida; no pueden detectar no-ops perdidos sin inventario externo. Revisar antes de recuperar. Se usan lock cooperativo y escritura atómica por archivo: primero evento .pending, luego estado, luego publicación del evento. No eliminar lock sin verificar escritor; si falla apply, inspeccionar .pending y extremos. No garantiza transacción física multiarchivo, durabilidad ante pérdida eléctrica, exclusión de escritores no cooperativos ni autenticidad semántica. No inventar pasado o corregir historial a mano.
