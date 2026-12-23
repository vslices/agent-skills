# Procedencia externa exacta

Una fuente puede incluir `reference`, compatible con la referencia JSON de Docs Standard. Conservar `id`, `uri` y `role`; usar el ID local de fuente en las asociaciones existentes. La referencia identifica una instantánea, no una relación interna ni una decisión.

Derivar `kind`, `locator`, `pointer` RFC 6901 no raíz, `snapshotSha256` (SHA256 de JSON serializado con claves ordenadas, ensure_ascii=True, separators=(',', ':'), allow_nan=False), y `anchors` (objetos con pointer e id de cada objeto identificado recorrido). Para los tres modelos incluir schemaVersion, contextId y revision exactos. Para JSON genérico omitir esos tres campos. Si está disponible, reutilizar cite_json de Docs Standard; no exigir instalar esa skill. No inventar hashes o anchors: si no se puede derivar la referencia, conservar la fuente URI ordinaria y declarar el límite.

La validación de esquema comprueba forma, no resolución ni fidelidad. Contrastar con la instantánea original antes de usar como evidencia; no sustituir por una revisión posterior. Conservar revisiones históricas y distinguir evidencia de autoridad. No modificar la fuente externa ni propagar consecuencias automáticamente.

Generar referencias sin otra skill: `python scripts/external_provenance.py KIND LOCATOR SNAPSHOT POINTER`. Registrar mediante la operación add de source existente. Para una revisión posterior, añadir una nueva fuente local; no retargetear una cita histórica. El validador local comprueba la forma sin requerir la instantánea externa.
