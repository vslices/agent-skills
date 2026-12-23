# Contenido estructurado y tags — DI-05/06

## Contrato experimental

Se amplía de manera aditiva el JSON preview.2 v1.0.0; los documentos antiguos se leen sin migración ni cambio de bytes. Un lector anterior estricto no admite las nuevas propiedades: coordinar las versiones de escritor y lector, no afirmar compatibilidad bidireccional. No es una promoción normativa upstream.

Un fragmento de respuesta mantiene id, text y sources. Admite structured opcional:

```json
{
  "format": "json-excerpts-v1",
  "entries": [
    {"sourceIndex": 0, "value": {"id": "space-id", "parts": [], "name": "Applicant"}}
  ]
}
```

Cada entrada indexa exactamente una cita JSON de la lista sources del mismo fragmento; el índice es entero no negativo, único dentro del bloque y en rango. El valor conserva tipos JSON, estructura, orden de listas y campos ausentes. No se interpreta como nodos documentales internos ni como nuevas citas del Document. El formato es genérico, no se crea un DTO Space/Feature/Capability. El fragmento mantiene ID documental separado de IDs de origen. La primera entrada de una exportación de SRM contiene el registro raíz; relaciones y otros registros conservan su procedencia. No se requiere el contexto original para leer lo copiado.

Autoría: usar answer_fragments(plan, question_id, [{"text": ..., "sources": ..., "structured": ...}], snapshots=...). La copia exacta se comprueba contra la revisión citada mediante digest canónico de cada valor (distingue bool, entero y float); no aceptar modificaciones de datos como una copia fiel. Agregar información anexa en otros fragmentos con sus propias fuentes. La cita no certifica verdad, suficiencia ni vigencia. Si falta la instantánea original en validación posterior: unverified; si existe y difiere el valor: invalid. La forma de almacenamiento admite lectura sin fuentes. No reinterpretar propuestas como vigentes.

Edición: add/update de fragment o add de answer admite structured. Para revisar, actualizar sources y structured conjuntamente, conservando el ID de fragmento; para retirar explícitamente structured usar update con structured:null y sources pertinentes. Si se cambian las citas pero no el contenido y ya no coinciden, se rechaza. Eliminar fragmentos sigue sujeto a las reglas de alcance y referencias. Usar edición con digest esperado para persistir.

## Tags

Opcional tags al nivel del artefacto: lista ordenada de cadenas no vacías, sin espacios al principio/final ni duplicados exactos. Etiquetas humanas y vocabulario abierto, sin normalización automática ni jerarquía; usar space, feature y capability cuando se documente el concepto correspondiente. No inferir tags de nombres, tipos, targets o relaciones; varias etiquetas son posibles y no establecen causalidad. Son clasificación, no evidencia de contenido ni autorización.

En autoría usar set_tags(plan, ["space", "another topic"]) (interrogation.py). En edición persistida: {"op":"set-tags","tags":["space"],"reason":"Clasificación pertinente"}; sustituye explícitamente la lista, [] retira el campo. Identidad, tipo, target, contenido y relaciones intactos, salvo revisión de la instancia si cambia. No exigir instantáneas históricas para reclasificar; evidencia intacta queda unverified si no está disponible. En Markdown typed, metadata.tags es convención operacional (no normativa); mostrar tags en el cuerpo de todas las familias, sin inventar front-matter Nexus/Path/typeless.

El lector ya reconoce el almacenamiento nuevo, conserva el contenido y no busca citas dentro del JSON copiado. La enumeración y filtrado de tags, recuperación dirigida de grillas y pruebas de continuidad completas corresponden a DI-07/08. No crear caché en el escritor.

DI-07 añade el perfil opcional `system-realizations-grid-v1` sobre el mismo formato genérico. Consultar [documentación de realizaciones](realization-grids.md); un bloque sin perfil sigue siendo contenido JSON genérico.
