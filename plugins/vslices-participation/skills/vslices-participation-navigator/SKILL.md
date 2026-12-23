---
name: vslices-participation-navigator
description: Descubrir, navegar, reconstruir y mantener continuidad situada de esfuerzos, actores, participaciones, contribuciones y relaciones mediante Participation State y Participation Evolution. Usar al retomar trabajo, consultar responsabilidades, atribución o historia, reconocer un esfuerzo, o registrar cambios materiales de participación. No determina autoridad ni sustituye Participation Guide, Lifecycle, Modality o Docs Standard.
---

# VSlices Participation Navigator

Version: `0.1.0-preview.2`

Un esfuerzo es una unidad de continuidad del trabajo, no necesariamente un proyecto, ticket, fase o sesión. Puede iniciarse o descubrirse. Registrar trabajo no lo constituye ni obliga a continuarlo. La participación es una relación situada y la contribución es un aporte ocurrido, con atribución diferenciada. Consultar [semántica](references/semantics.md) para distinguir estos conceptos y sus límites.

## Orientación de uso

- Determinar intención y ámbito de la consulta, preservando los límites de acceso. **Visitar el estado vigente antes de interpretarlo o revisarlo**; descubrir ubicaciones si no se conocen. Si no existe, consultar evidencia pertinente antes de proponer una inicialización. No inventar estado.
- Recuperar lo proporcional: resumen, filtros, entidad, relaciones o evolución histórica. No exigir coincidencia textual exacta: formular criterios de búsqueda alternativos; la búsqueda literal no decide relevancia. Consultar otras fuentes si hay ausencia, divergencia o incertidumbre.
- Diferenciar trayectoria histórica, estado vigente y punto pertinente para continuar. Este último se reconstruye según actor, intención, condiciones, responsabilidades y compromisos; no hay cursor ni prioridad global obligatorios.
- No inferir autoridad, intención, compromiso, ejecución, responsabilidad, equivalencia o vigencia por mera asociación, coincidencia de IDs o ausencia de registro. Preservar evidencia y atribución, incluyendo contradicciones.
- Si el uso mantiene continuidad persistente, preparar operaciones explícitas, revisar previsualización y persistir mediante los scripts. Registrar también un uso sin cambios mediante outcome unchanged. Una consulta instrumental de solo lectura puede permanecer así (p. ej., explorar candidatos o una superficie ajena); no escribir sin una ubicación autorizada y un estado identificado. No crear estados de forma automática.
- Entregar estado vigente y evolución JSON por cada uso persistido, con rutas, revisión, digest y resultado. El segundo es la conexión verificable entre instancias del primero. Docs Standard puede consumir la evolución como evidencia en una acción separada; no se activa automáticamente.

## Realización

Usar Python 3.10+ estándar: `python <skill>/scripts/participation.py --help`. Resolver la carpeta instalada de esta skill, sin asumir una ubicación de plugin. No editar los JSON vigentes ni fabricar deltas manualmente. Consultar:

- [Contratos y formas JSON](references/contracts.md).
- [Operaciones deterministas y almacenamiento](references/operations.md).
- [Evaluación y límites](EVALUATION.md).

El agente interpreta intención, significado, pertinencia, evidencia y decisiones. Los scripts realizan identidad técnica, validación, recuperación, diferencias, hashes, escritura y reconstrucción; no certifican verdad, autoría intelectual ni autorización.

Participation Guide orienta cómo participar; Lifecycle y Modality conservan sus estados independientes; Knowledge Reader recupera conocimiento documental y Docs Standard lo documenta. Usar de forma independiente, cuando corresponda, sin pipeline obligatorio, sincronización implícita ni dependencia de un harness.
