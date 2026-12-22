# DS-09 — Proyección determinista a Markdown

El JSON de DS-06 es la única instancia canónica de preview.2. Markdown es una vista reproducible del mismo conocimiento, no una segunda autoría ni una entrada para inferir cambios al JSON. No llamar un modelo de IA para proyectar. Esta realización no promueve una definición normativa, formato de Tooling ni migración del Markdown histórico.

## Uso

Seleccionar el registro y las instancias a visualizar. Declarar el directorio raíz de proyección y un par JSON/ruta Markdown relativa por artefacto. No imponer carpetas o nombres de documentos.

```sh
python scripts/projection.py --registry targets.json --output-root docs \
  --artifact knowledge/payment.json documents/payment.md \
  --artifact knowledge/nexus.json nexus/payment.md \
  --artifact knowledge/path.json paths/continuity.md
```

Con --source LOCATOR FILE (repetible) se comprueban las revisiones originales disponibles mediante DS-07; no se necesita abrir las fuentes para expresar el contenido ya documentado. Con --complete, los destinos de referencias deben haber sido suministrados. Usar --check para comprobar si las vistas están presentes y al día sin escribir ningún archivo (exit 0=current, 2=outdated, 1=rejected). Sin --check, el comando materializa las rutas explícitas y devuelve un reporte con written/unchanged y el resultado de validación. Una referencia fuera de alcance parcial se muestra como identidad no enlazada y unverified, no como enlace fabricado. Un error estructural bloquea la proyección.

API: project_files(registry, root, mappings, snapshots=..., complete=False, check=False). mappings contiene pares (ruta JSON, ruta Markdown relativa al root). No realiza descubrimiento de archivos, consultas de repositorio ni cambios de caché.

## Representaciones

- **Document:** pregunta raíz, respuestas por fragmentos en orden y árbol de preguntas en profundidad (con enlaces explícitos al padre, incluso más allá de seis niveles de encabezado), razones de organización, limitaciones y posiciones atribuidas.
- **Nexus:** composición y sus relaciones navegables, preguntas opcionales, respuestas de composición si existen. No copiar conocimiento de artefactos referenciados ni inventar pregunta raíz.
- **Continuity Path:** pregunta raíz, preguntas seleccionadas, puntos bajo su pregunta con participante cuando corresponda, conexiones dirigidas en forma de lista navegable (incluye grafos cíclicos y convergentes), referencias a perspectivas. No generar respuestas Document ni inferir conexiones del árbol de preguntas. Un diagrama Mermaid u otra vista gráfica puede ser una proyección posterior del mismo grafo; no es necesario para navegar esta primera vista.
- **Typeless:** mantener familia, responsabilidad explícita, pregunta propia o propósito y razón; sin inventar tipo, front-matter normativo o ID de definición. No tratar ausencia de preguntas/respuestas como deuda.

Todas las familias muestran contexto de continuidad, identidad, revisión, enlace relativo al archivo JSON explícito y SHA256 del contenido semántico de la instancia. Los IDs se proyectan como anclas estables ds-{kind}-{id}; referencias usan rutas POSIX relativas de las vistas suministradas y ancla exacta (incluye fragmento, respuesta, pregunta, punto y conexión). Los títulos y denominaciones no determinan la identidad. Las denominaciones de targets de registro se pueden mostrar como ayuda de navegación; no reemplazan UUID ni responsabilidad original.

Cada afirmación o relación con fuentes conserva enlaces S1, S2, etc., a las citas exactas en una sección de fuentes. Se desduplican citas idénticas por digest de su estructura; se conserva locator, pointer, revisión, hash, anchors y demás metadatos sin leer o inventar contenido de la fuente. La numeración es de presentación; las anclas de citas dependen de su contenido. La disponibilidad de revisiones afecta el reporte DS-07, no el contenido renderizado. El texto de autoría se presenta como texto (se escapa sintaxis Markdown/HTML, se preserva orden, párrafos e indentación visual); no se ejecuta Markdown embebido en una afirmación. No se afirma reversibilidad byte a byte desde la vista ni compatibilidad con todos los renderizadores Markdown.

## Compatibilidad y relaciones

Se contrastó documents/front-matter.md de vslices/docs-standard en el commit e7a8646e6184e55ae98c4ad455cbade03b450d63 del borrador upstream PR #5. Document con tipo registrado proyecta artifact.kind, artifact.type y artifact.target (denominación registrada en la instancia). metadata.relates proyecta únicamente relaciones explícitas de artefacto Document typed hacia otro Document typed mapeado a una vista en el mismo root. Cada entrada conserva ruta relativa, predicado y razón. La evidencia y la granularidad siguen en el cuerpo. No promover referencias entre nodos a relaciones globales de Documents, ni representar destino no proyectado como ruta local resoluble. DI-06 proyecta los tags presentes en el JSON experimental a metadata.tags de Document typed y a una línea visible en el cuerpo (todas las familias). No fabricar etiquetas ni campos normativos diferidos. DI-05 muestra cada valor estructurado íntegro como JSON con su cita, en un bloque de código cuya longitud de delimitador protege el contenido. Esta vista no afirma conformidad integral con Tooling (sus preguntas normativas y sus comentarios de identidad son un contrato separado). Nexus, Path y typeless no reciben front-matter normativo inventado.

## Seguridad de escritura y reproducibilidad

- Para las mismas instancias y mapeo de rutas, registro y renderer, resultado UTF-8/LF determinista, sin timestamps ni IDs nuevos. Diferencias de fuentes disponibles no alteran la vista. El modo check identifica vistas desactualizadas y ausentes; no actualiza el JSON.
- Solo escribir rutas .md dentro del root, sin rutas absolutas, segmentos de escape, symlinks ni colisiones de mapeo. Se comprueba el alcance completo de salidas suministradas antes de empezar a escribir. Un marcador de propiedad (registro relativo + ID de artefacto) y digest del contenido generado permite distinguir vistas gestionadas y detectar modificaciones manuales. Rechazar archivos sin marcador, de otro propietario o modificados manualmente; no sobreescribir documentos históricos. Si el contenido coincide, conservar bytes/mtime.
- Reemplazo atómico por archivo y comprobación del contenido anterior antes de escribir; no transacción multiarchivo, no garantía frente a escritores externos concurrentes. El marcador no es una firma criptográfica ni autorización de escritura. No retirar vistas antiguas automáticamente cuando cambian rutas/mapeo; resolver su retirada explícitamente. Mantener LF al versionar vistas (cambios de bytes manuales, incluso conversiones CRLF, se detectan).
- Se requieren solo módulos Python estándar. El límite previo de fcntl para el runtime nativo Windows sigue pendiente. El resultado de DS-07 distingue errores de evidencia no verificable; Markdown no concede autoridad adicional a una afirmación.

DS-10 incorpora [diagnósticos semánticos atribuidos](diagnostics.md) y DS-11 casos reales de autoría. Knowledge Reader sigue independiente.
