# Estado y evolución — contrato 0.1.0 (plugin preview.2)

Este contrato es una realización experimental de #18/#20; no define un formato de Method o Design. Dos JSON distintos **por uso**, incluso sin cambio material. El estado no depende de reproducir la historia para leerse; la evolución conserva tanto la explicación semántica como los cambios de registros que permiten reconstruirla. No promueve una interpretación a decisión por persistirla.

## Ubicación, identidad, fuentes

- Elegir el alcance explícito (proyecto, continuidad o esfuerzo acotado) y el repositorio/almacenamiento propietario. Reutilizar rutas/convenciones existentes. Si es nuevo y se dispone de raíz autorizada sin convención, proponer `.vslices/lifecycle.json` relativa a **esa raíz**. No asumir que documentación y código comparten ubicación. No crear varios estados para el mismo alcance.
- El script deriva del nombre del archivo la carpeta hermana `lifecycle-evolution/` (por ejemplo). Cada uso publica un archivo inmutable por convenio `<revision-destino>-<useId>.json`. Conservar las evoluciones en el almacén del consumidor, incluida su procedencia exacta; no sobrescribir archivos citados, ni asumir Git. Rutas de máquina no son identidad.
- `scope.id` y descripción delimitan la continuidad; este preview no permite cambiar el alcance por edición silenciosa. Si la identidad o descripción requiere migración, revisar explícitamente, conservar la instancia previa y acordar vinculación nueva; el script no implementa migraciones.
- `revision` es entero local: primera instancia = 1, solo sube cuando cambia un registro material. El SHA-256 de JSON canonicalizado (ASCII, claves ordenadas, separadores compactos) identifica la instantánea exacta, no verdad semántica. Los identificadores son opacos y estables (letras/números y . _ : -); no regenerar por cambios de nombre.
- Toda afirmación registra `kind`, `text`, `attributedTo`, `sources` (lista de objetos `locator` y `detail`). El locator debe localizar la fuente real, preferentemente revisión/fragmento exacto, y detail describir qué evidencia sustenta. Usar conversación/artefacto/observación accesible y atribuible; no inventar IDs, citas, eventos, permisos. Los kinds son `observed`, `interpretation`, `proposal`, `decision`, `unknown`, `conflict`. Solo unknown admite fuentes vacías. No representar un desacuerdo como consenso; para propuestas conservar quién propone, para decisiones quién posee/ejerció autoridad y su evidencia. Identificar al autor del incremento aparte.

## Estado actual

Raíz cerrada, ejemplo mínimo **candidato antes de primera escritura** (valores ilustrativos, sin pretensión de hechos de un proyecto real):

```json
{
  "schemaVersion": "0.1.0",
  "kind": "vslices-lifecycle",
  "scope": {"id": "example-continuity", "description": "Alcance explícito de este seguimiento"},
  "revision": 0,
  "iterations": {},
  "orientations": {},
  "openQuestions": {},
  "nextParticipation": {},
  "modalityReferences": {}
}
```

No guardar un estado vacío automáticamente: recuperar evidencia y cuestiones relevantes antes de inicializar. Las cinco colecciones son objetos con IDs estables de registro; vacías si no hay registros sustentables, no significan que el mundo carezca de ellos. El candidato tiene la revisión que se leyó (0 para inicialización); no incrementarla manualmente.

| Colección | Valor por ID |
| --- | --- |
| iterations | Objeto con subject (alcance de la iteración), status (unconfirmed, open, closed), statusBasis (afirmación), phases (nombre de fase de Design → lista no vacía de afirmaciones sobre trabajo/evidencia), retrospectives (lista de afirmaciones sobre artefactos retrospectivos), feedback (objeto). |
| orientations | Objeto con perspective (actor/team), subject (actor o equipo distinguible), iterationIds (IDs existentes, vacío si no corresponde), claims (lista no vacía de afirmaciones de posición, intención, conocimiento, responsabilidades, divergencias, autoridad y dependencias). |
| openQuestions | Afirmación sobre incertidumbre o conflicto relevante. |
| nextParticipation | Afirmación sobre siguiente participación, con razón/evidencia y distinción propuesta/decisión. |
| modalityReferences | Afirmación sobre una referencia pertinente al estado/decisión de modalidad ajena, **no** selección o cambio por el navegador. |

Feedback: `{"receipt":"unknown"|"none-received"|"received","basis":<afirmación>,"items":{"<id>":{"observation":<afirmación>,"response":<afirmación o null>}}}`. Distinguir ausencia constatada de desconocimiento, y respuesta efectuada de propuesta de respuesta. Si no hay evidencia suficiente para afirmar apertura/cierre, usar unconfirmed y conservar lo declarado por sus autores; no inferir open porque no se conoce cierre. Si se declara closed, el contrato exige evidencia de retrospectiva y haber determinado recepción (sin inventar ausencia) y, si existe feedback, su respuesta efectiva. Esto es un criterio de **representación de un cierre sustentado**, no gate operacional adicional ni prueba de que el cierre sea correcto. Preservar desconocimiento si el historial es parcial. Las fases pueden faltar, coexistir o reaparecer; Orientation no es clave de phases. No asignar una iteración ficticia para registrar trabajo cuyo agrupamiento se desconoce; conservar evidencia situada en orientación/preguntas mientras se aclara.

No borrar una afirmación o registro por redundancia aparente. Revisar su significado, conservar historia en las evoluciones, distinguir una corrección de una nueva decisión. No generar IDs para iteraciones que no se sabe si existieron ni proyectar "MVP faltante" como ausencia de conocimiento.

## Evolución por uso

Raíz: schemaVersion, kind (`vslices-lifecycle-evolution`), useId, scope, recordedAt (UTC, momento de registro, no momento de los hechos), from (null para inicialización; en otro caso revision y sha256), to (revision y sha256), outcome (initialized/changed/unchanged), actor, summary, reason, sources, changes. Cada cambio conserva collection, id, before y after (null significa registro ausente), summary, reason, sources. No es un diff suficiente por sí mismo: el autor explica qué ocurrió y por qué con fuentes, además de lo cambiado por identidad. La ausencia de cambios conserva la misma revisión/digest y changes vacío; el motivo de revisión se conserva sin fabricar cambios. Un uso con inicialización y ninguna afirmación puede describir solo la falta concreta de evidencia; no inventar un estado previo.

La CLI deriva automáticamente el delta de registros a partir del candidato. El archivo temporal de anotaciones (no un tercer resultado persistente) contiene:

```json
{
  "actor": "autor real del incremento",
  "summary": "Qué ocurrió en el uso",
  "reason": "Por qué se examinó o revisó el estado",
  "sources": [{"locator": "referencia real", "detail": "evidencia efectiva"}],
  "changes": [
    {
      "collection": "nextParticipation",
      "id": "proxima-contribucion",
      "summary": "Qué cambió en este registro",
      "reason": "Por qué cambió",
      "sources": [{"locator": "referencia real", "detail": "evidencia efectiva"}]
    }
  ]
}
```

Anotar cada registro agregado, revisado o retirado exactamente una vez; no crear cambios sin delta, incluidos no-ops. Un motivo general no reemplaza las razones específicas. El script comprueba forma/correspondencia, no autenticidad de fuentes ni suficiencia de las razones.

## Operaciones (Python 3.12 probado, biblioteca estándar)

**Preferir** las [operaciones incrementales y consultas parciales](deterministic-operations.md) de preview.2. Se mantiene sin cambios el contrato JSON 0.1.0 y la interfaz de candidato completo; las evoluciones anteriores siguen siendo utilizables. Los comandos siguientes son el modo de compatibilidad cuando ya se dispone del candidato completo.

Resolver ruta de `scripts/lifecycle.py` desde la instalación/checkout real. `STATE` es una ubicación autorizada y `CANDIDATE`/`NOTES` archivos temporales de trabajo fuera de esa ubicación de estado; no modificarlos por medio del lector. No escribir estado directamente.

```sh
python "$SCRIPT" read "$STATE"
python "$SCRIPT" preview "$STATE" --expected "$BASE" --candidate "$CANDIDATE" --notes "$NOTES"
python "$SCRIPT" apply "$STATE" --expected "$BASE" --candidate "$CANDIDATE" --notes "$NOTES"
python "$SCRIPT" read "$STATE"
python "$SCRIPT" verify "$STATE" "$EVOLUTION"
```

- read devuelve state, expected (digest o absent), history (head-matched o not-present). Verifica los extremos y cambios de las evoluciones de mayor revisión, no reproduce toda la trayectoria. Si el estado se copió sin historia, puede leerse y continuarse, pero no afirmar reconstrucción de la historia ausente.
- preview no escribe; devuelve el candidato de salida y evolución provisional con useId preview. Revisar pase y autoridad antes de apply. apply usa base esperada, crea identidad del uso y devuelve rutas, extremos y outcome. Una revisión sin cambios no reescribe el estado. verify comprueba congruencia entre destino actual y última evolución suministrada, no valida todas las fuentes. No usar verify contra una evolución cuya revisión no sea la vigente; usar replay con historia ordenada.
- `python "$SCRIPT" replay E1.json E2.json ...` reconstruye/valida desde inicialización, comparando extremos y valores exactos. Suministrar los archivos retenidos en cualquier orden: preview.2 los ordena por revisión destino, evento productor antes que no-ops de esa revisión; compara extremos durante replay, rechaza huecos, bifurcaciones e identidades repetidas. El orden de no-ops en una misma revisión es de presentación, no causal. No saltar cambios. Si falta historial, no inventarlo: proteger archivos y reconstruir con evidencia disponible. Si se perdió el estado, conservar evoluciones; replay produce candidato reconstruido que debe revisarse. Usar `python "$SCRIPT" restore "$STATE" E1.json E2.json ...` solo en la ubicación ausente tras verificar alcance, autoridad e inventario; no sobrescribe ni omite historia local, no declara un nuevo origen. Si la historia está en otro almacén, mantenerla accesible. Una reparación de almacenamiento no sustituye el siguiente uso del navegador.
- Escritores cooperativos usan lock exclusivo y escrituras temporales con reemplazo atómico por archivo. Primero escriben una evolución oculta `.pending`, después el estado, finalmente publican la evolución. Si hubo interrupción, el lector rechaza estado ambiguo. Inspeccionar el estado, la evolución pendiente y la autoridad del incremento; solo después usar `python "$SCRIPT" recover "$STATE"` para completar si el estado actual coincide con origen o destino y el delta se verifica. Si queda un lock por terminación abrupta, comprobar que no hay escritor activo antes de retirarlo; nunca eliminar lock a ciegas. Si hay inconsistencia sin resolución, preservar evidencia y declarar el límite. No editar/regenerar archivos de historia para hacer pasar comprobaciones.
- No se garantiza una transacción física multiarchivo, exclusión frente a escritores no cooperativos, durabilidad ante pérdida eléctrica, autenticidad de citas ni sincronización entre repositorios. No afirmar resultados persistidos si apply/recover fallan. No reemplazar almacenamiento del consumidor con caché.

## Consumo por Docs Standard

Entregar la ruta y revisión/digest del archivo persistido de evolución; conservarlo accesible. Docs Standard puede tratarlo como fuente JSON genérica conforme a su contrato de procedencia (p. ej. `/summary`, `/changes/0/reason` o `/changes/0/after` del archivo realmente leído; no inventar punteros). Acompañar los calificadores/atribuciones de las afirmaciones y fuentes originales. Una cita exacta no acredita vigencia ni aprobación; el documento posterior debe preservar esa distinción y ser autocontenido. No se añade un tipo normativo de documento ni se exige invocar Docs Standard. No mutar modelos de origen ni solicitar sincronización automática de modalidad.
