# DS-06 — Persistencia canónica experimental

## Contrato

Una instancia = un archivo JSON UTF-8. La instancia de autoría de DS-05 es el contenido persistido: no hay DTO intermedio, Markdown embebido, caché ni duplicación de conocimiento. El formato de preview.2 es experimental, no una definición normativa promovida. El registro DS-03 mantiene la asociación e identidad del target; el archivo mantiene el conocimiento de un artefacto independiente en ese alcance del registro. La ruta es un localizador elegido por el repositorio consumidor, no su identidad. No asignar una segunda instancia al mismo ID del registro por crear otro archivo.

Campos comunes:
- `schemaVersion: "1.0.0"`: versión del contrato de instancias, independiente de la versión del registro y del contexto fuente.
- `revision`: entero positivo local a la trayectoria del artefacto. Creación = 1; cambia al persistir contenido diferente. No equivale a commit Git ni a revisión de una fuente. Git conserva la trayectoria; no se duplica un historial dentro del archivo.
- `artifact`: ID de artefacto dentro del registro, `kind` y UUID `targetId` o lista `targetIds` en Path.
- `responsibility`: denominación del target para Document/Nexus, tipo y procedencia de definición (path/blob), o responsabilidad typeless y razón explícita. La denominación puede quedar histórica tras rekey; el UUID es la referencia.
- `continuity`: contexto de organización; no criterio de suficiencia.
- `questions`: preguntas de instancia con ID, texto, razón y parent (null = raíz implícita o pregunta superior de Nexus). Pueden incluir una limitación explícita, una respuesta (Document/Nexus) o un definitionId de Path.
- `references`: relaciones justificadas independientes con IDs y extremos tipados (artifactId, kind, nodeId), razón, predicado y fuentes.

| Familia | Campos particulares | Responsabilidad |
| --- | --- | --- |
| Document | rootId, rootAnswer opcional, rootLimitation opcional | Explicar el target desde la pregunta raíz. |
| Nexus | Sin raíz obligatoria; preguntas opcionales | Componer perspectivas sin adquirir ownership. |
| Continuity Path (`path`) | rootId, points, connections, rootLimitation opcional | Recorrer conocimiento mediante un grafo sustentado; no posee respuestas estilo Document. |

Las respuestas conservan ID y lista ordenada de fragmentos (ID, texto, fuentes); limitaciones conservan status, razón, fuentes y posiciones atribuidas cuando corresponda. Los puntos conservan ID, questionId, label, fuentes y targetId opcional; las conexiones conservan ID, from/to, relación y fuentes. Las citas JSON conservan locator, pointer, snapshotSha256, anchors y metadatos del contexto fuente cuando corresponda. No resolverlas a texto en lugar de persistirlas. La ausencia de respuestas/recorridos no equivale a una deuda ni a una afirmación.

## Operaciones de autoría

Usar Python estándar y `scripts/persistence.py`. No es la skill lectora de repositorios.

```python
from persistence import load, save
from interrogation import start_document, add_question

# Primera creación: registry y destination son rutas explícitas.
instance = start_document(registry, artifact_id, continuity)
# Incorporar conocimiento sustentado mediante answer/answer_fragments, limit, etc.
saved = save(destination, instance)

# Continuar, nunca volver a llamar start_document para un artefacto existente.
previous = load(destination)
changed = add_question(previous, question_text, reason)
# Incorporar únicamente respuestas justificadas por las fuentes.
saved = save(destination, changed, previous=previous)
```

Para Nexus y Path se conserva el mismo contrato con start_nexus/start_path. Las operaciones existentes devuelven una copia con los metadatos de persistencia intactos una vez reabierta la instancia. save devuelve la instancia guardada (no modifica la entrada). No crear archivos vacíos por simetría; la capacidad técnica de guardar una instancia parcial no es una obligación metodológica.

- Creación rechaza un destino existente. Actualización exige la instancia previa exacta, misma revisión e identidad de artefacto y de raíz. Si otra escritura o cambio de rama ha modificado el contenido, rechazar y reconstruir la continuidad; no forzar sobrescritura. Una escritura sin cambio no incrementa revisión ni modifica bytes.
- Serialización determinista (claves ordenadas, listas en su orden original, Unicode, salto de línea), rechazo de claves duplicadas, versiones desconocidas y valores no JSON. No reordenar preguntas o fragmentos por su ID.
- Archivo temporal en el mismo directorio y reemplazo atómico, con lock cooperativo por archivo siguiendo el mecanismo POSIX del registro actual. El archivo .lock es operacional, no conocimiento; excluirlo y los temporales del versionado. No eliminarlo mientras haya escritores activos. No se garantiza concurrencia con editores externos no cooperativos, transacciones entre archivos ni durabilidad ante pérdida eléctrica. El uso de fcntl hereda el límite de compatibilidad del registro en Python Windows nativo.
- load lee la instancia sin reconstruir IDs, sin requerir inventarios actuales ni abrir las fuentes. Esto permite leer conocimiento autocontenido aun si el contexto original no está disponible. Para contrastar su procedencia utilizar las funciones de provenance.py con las revisiones exactas. Un cambio de inventario no altera silenciosamente una responsabilidad anterior; una versión de formato desconocida se rechaza, sin migración implícita.

## Límites y siguiente incremento

persistence.validate es el contrato estructural ejecutable de almacenamiento, no una validación semántica o de integridad transversal. DS-07 implementa esas comprobaciones de [integridad transversal](validation.md) en un alcance explícito (identidades, registro, preguntas, limitaciones, endpoints, referencias y procedencia). No se afirma que una referencia sea válida porque se puede guardar. La unicidad de ID de artefacto se comprueba sobre las instancias efectivamente suministradas, no por exploración automática del repositorio.

DS-08 implementa [operaciones localizadas por identidad](editing.md), con prevalidación, digest base esperado y candidatos de revisión. Usarlas para editar instancias existentes; save permanece como mecanismo de almacenamiento de bajo nivel, no como sustituto de la validación de autoría. DS-09 implementa [proyección Markdown](projection.md), incluidas relaciones directas elegibles de metadata.relates; DI-05/06 añaden opcionalmente fragmentos estructurados y tags al contrato experimental, sin promover normativa ni alterar Docs Standard. Consultar [contenido estructurado y tags](structured-content.md). Knowledge Reader (#15) decidirá localización y consultas sobre estas instancias, con lectura nativa y caché derivada opcional. No implementar SQLite aquí.
