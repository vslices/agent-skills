# DS-07 — Validación determinista transversal

Verificar las instancias JSON de DS-06 dentro de un alcance de identidad explícito. Esta operación es de solo lectura al servicio de la autoría: no corrige, no crea artefactos, no modifica fuentes ni decide si el conocimiento es suficiente. No es una consulta de repositorio ni la futura skill Knowledge Reader.

## Cómo usar

Identificar el registro v2, los artefactos que se quieren verificar y los destinos pertinentes de sus referencias. Entregar las revisiones originales de las fuentes JSON cuando estén accesibles. No inferir archivos por una ruta contenida en una cita; el localizador identifica una fuente, no autoriza abrir una ruta arbitraria.

```sh
python scripts/validation.py --registry targets.json \
  --source context.json inputs/context-r5.json \
  doc.json nexus.json path.json
```

En --source, el primer argumento es el locator exacto de la cita y el segundo el archivo que contiene la instantánea. Se puede repetir --source para múltiples fuentes o revisiones del mismo localizador. El digest de la instantánea selecciona la revisión exacta. Usar --complete cuando se ha entregado el alcance completo de artefactos referenciados, no para exigir un archivo por asociación registrada. No introducir una convención de nombres de repositorio.

También disponible en Python:
```python
from validation import validate_scope, read_json

report = validate_scope(
    read_json(registry),
    {str(path): read_json(path) for path in artifact_paths},
    snapshots=[(locator, read_json(path)) for locator, path in source_paths],
    complete=False,
)
```

## Resultado y garantías

El resultado JSON contiene status, instances (número de instancias entregadas y legibles), errors, unverified y diagnostics ordenados por archivo, JSON Pointer, código y detalle. Cada diagnóstico indica severidad error o unverified. Códigos de salida CLI:

| Código | Status | Interpretación |
| --- | --- | --- |
| 0 | valid | Las comprobaciones aplicables dentro del alcance suministrado se completaron sin errores ni evidencia faltante. |
| 1 | invalid | Se detectó al menos una violación determinista o error al leer una entrada explícita. |
| 2 | unverified | Sin errores demostrados, pero falta evidencia para completar una o más comprobaciones. |

No utilizar valid como sello de verdad, de fidelidad semántica, de completitud documental ni de conformance con futuras versiones del estándar. Una asociación registrada sin instancia entregada no genera deuda; no exigir respuestas ni recorrer todas las preguntas. Corregir errores mediante operaciones de autoría explícitas, no mediante el validador. Reportar aquello que quedó sin verificar; no convertirlo en trabajo de descubrimiento.

## Comprobaciones

- DS-07.1: JSON estricto (incluidas claves duplicadas en entradas de CLI), esquema soportado, forma de instancia, versión y revisión, inventarios y registro v2 válidos. Errores de lectura se reportan por archivo.
- DS-07.2: ID de artefacto único en el alcance explícito, asociación exacta al registro, familia, UUID de target/participantes, perspectiva Document, denominaciones vigentes o históricas resueltas por rekey. UUID de cada nodo de instancia y ausencia de colisiones dentro de su artefacto (no imponer unicidad global de nodos entre artefactos).
- DS-07.3: procedencia de definición, familia/tipo, path/blob y pregunta raíz de la versión fijada; en Path verificar el hijo seleccionado bajo la definición de su padre, nunca exigir ramas no seleccionadas. Typeless conserva su responsabilidad propia sin IDs normativos fabricados. Una revisión de definición no disponible para un tipo/path registrado no es verificable, no se reemplaza por la actual. Tipos fuera del inventario activo no se aceptan como registrados por defecto; una futura ampliación/migración explícita debe proporcionar autoridad.
- DS-07.4: padres resolubles, árbol de preguntas acíclico, ausencia de duplicados según las reglas de DS-05, IDs de respuestas/fragmentos, coherencia de limitaciones y posiciones explícitas. Path: puntos con pregunta existente, target participante si está declarado, extremos de conexión resolubles, ausencia de conexiones duplicadas o a sí mismas. El grafo de conocimiento puede ser cíclico; no confundirlo con la jerarquía acíclica de preguntas.
- DS-07.5: referencias tipadas, ambos extremos, origen perteneciente al artefacto que declara la relación, destinos inequívocos y no duplicados. Si un destino no registrado aparece, error; si está registrado pero no se entregó, unverified en alcance parcial o error en --complete. No asumir ownership ni eliminación en cascada.
- DS-07.6: forma de citas JSON (puntero, digest, anchors, metadata de contextos), resolución exacta contra la revisión suministrada y contraste de anchors/metadata. Revisar todas las fuentes de fragmentos, limitaciones, posiciones, puntos, conexiones y referencias. Si no hay snapshot exacto, incluso si se suministró una revisión distinta del mismo locator, unverified; si se suministró el snapshot exacto y la cita no resuelve, error. Las fuentes no JSON admitidas por el contrato de autoría permanecen sin verificación automatizada, no inventar un contrato de cita nuevo. La existencia de un fragmento fuente no demuestra que sustente el texto.
- DS-07.7: reportes reproducibles y pruebas adversariales sin mutar entradas.

El comando verifica instantáneas explícitas, no descubre repositorios ni establece una transacción de lectura multiarchivo. No usar el resultado como garantía de ausencia de cambios concurrentes. DS-08 integra este validador en [operaciones de escritura localizada](editing.md); DS-10 prepara [diagnósticos semánticos atribuidos](diagnostics.md); DS-11 evalúa fidelidad mediante casos reales. El contrato sigue siendo experimental y no introduce SQLite ni dependencias Python externas.

## DI-05/06

Consultar [contenido estructurado y tags](structured-content.md) para la extensión experimental. Los datos estructurados son valores copiados exactamente y las etiquetas no son relaciones ni nuevos tipos.
