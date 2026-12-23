# KR-08 — Observaciones y acceso

Auto por defecto: comprobar metadatos de archivos (device, inode, size, mtime_ns, ctime_ns), reutilizar representación observada o leer y materializar. --strict fuerza lectura de bytes en auto/native. Cached solo acepta observaciones vigentes, sin escribir; no es offline. Metadatos son heurística, no prueba criptográfica. Se enumera todo el alcance para detectar duplicados, movimientos y eliminaciones. SQLite derivado en ROOT/.knowledge-reader/cache.sqlite3, .gitignore local. Native no usa ni crea caché. La identidad de artefacto se resuelve en el índice en memoria; aún se deserializan representaciones completas de SQLite. No se afirma materialización granular ni mejora de latencia hasta medir. No hay instantánea atómica multifichero. No confiar en caché manipulada.

## Consolidación D1

La consulta puntual utiliza resúmenes de identidad y materializa el documento solicitado. El recorrido de metadatos sigue siendo global para detectar duplicados. No existe caché granular de fragmentos ni índice de búsqueda persistente. Se difieren hasta observar presión real. La caché no es una fuente de autoridad ni protege contra manipulación deliberada. Ante una base ilegible, auto puede leer las fuentes directamente; cached falla explícitamente. Eliminar la caché derivada permite reconstruirla.

Benchmark #3 (50740737487), 10000 documentos: C/D1, inicialización 26776/3505 ms, mediana caliente 1785/1440 ms, búsqueda 5470/5966 ms, payloads calientes 10001/2, almacenamiento 102154242/57393154 bytes. Cinco muestras calientes; corpus sintético, no garantía de latencia.

## Cierre de KR-08

Commit 55a7d7f: regresión funcional #175 (50773386428) y rendimiento #1 (50773386849) aprobados. 24 escenarios, nueve pares por escenario, igualdad documental y cero lecturas canónicas calientes. Auto: reducción de tiempo entre 6.4% y 49.0%; cached: entre 6.8% y 49.4%. Se acepta D1 para esta iteración; no se garantiza superioridad universal ni en frío.

DI-08: versión kr08-v4 añade tags opcionales al resumen compacto. Auto reconstruye observaciones necesarias; cached de una versión anterior no acredita la nueva lectura. Las etiquetas se consultan sin deserializar payloads de documentos en caché caliente; find-grids carga los candidatos filtrados.
