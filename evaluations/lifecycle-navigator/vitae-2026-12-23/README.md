# Recorrido inicial de Lifecycle Navigator — Vitae

**23-12-2026 · preview.1 · caso LN-01 a LN-04, parcial.**

Los JSON de este directorio pertenecen exclusivamente a una evaluación del contrato y a una inspección guiada por su autor. **No son el estado operacional de Vitae**, no se modificó ese repositorio y ninguna propuesta se declara decisión de producto. No constituyen prueba de comportamiento independiente, comparación controlada con/sin skill ni aceptación por Hernán.

Fuentes: [definición de alcance de Vitae](https://github.com/the-alive-lab/vitae/blob/e146a4a5fbb9839538cfa1d71e5960f621f177ca/docs/domain/scope.md), [benchmark semántico local](https://github.com/the-alive-lab/vitae/blob/e146a4a5fbb9839538cfa1d71e5960f621f177ca/research/small-models/experiments/2026-12-20-ollama-semantic-benchmark/README.md) y [escenario explícito de #18](https://github.com/vslices/agent-skills/issues/18). La falta de MVP planificado proviene del escenario confirmado por Hernán, no de inferir ausencia por búsqueda incompleta. No se inspeccionó la totalidad de artefactos, conversaciones o decisiones de Vitae.

## Ejecución

Tres usos mediante procesos CLI separados; cada uno lee el estado antes de preparar un candidato, ejecuta preview, aplica contra el digest recuperado y verifica la correspondencia destino/evolución.

| Uso | Resultado | Observación |
| --- | --- | --- |
| 1 | [initialized, ausencia → 1](lifecycle-evolution/00000001-4e534a3ad8ff42a5ab27da9511adb0eb.json) | Conserva conocimiento documentado y pregunta por identidad de iteración; propone delimitar alcance de MVP sin reiniciar Understanding. No presupone modalidad, cierre ni perspectiva compartida. |
| 2 | [changed, 1 → 2](lifecycle-evolution/00000002-d895a3ef46dd4fb5a6179c68229be90a.json) | Reabre JSON resultante y añade evidencia del benchmark; revisa propuesta de participación. Reconoce contribución de experimentación a Building/Validating sin inferir cierre de producto. |
| 3 | [unchanged, 2 → 2](lifecycle-evolution/00000002-4f8e2cd37c664c6fa7c9ce8fce61772a.json) | Conserva misma revisión/digest y entrega evolución sin cambios ficticios. |

[Estado vigente de la evaluación](lifecycle.json), revisión 2, SHA-256 de JSON canonicalizado `8bde7507fc70ce80bf73a15434a45b8273c38d20b3cb87f6355fd17e5d762791`. Se ejecutó replay de las tres evoluciones en el orden anterior y se contrastó igualdad con el estado leído. El proceso no dependió de retener el primer candidato.

La publicación de estas salidas de evaluación en Agent Skills fue autorizada explícitamente por Hernán. La regresión `test_published_vitae_walkthrough_outputs` reconstruye los archivos persistidos, comprueba las revisiones/semántica de no-op y resuelve la cita exacta de la propuesta con el mecanismo de Docs Standard. No reevalúa la suficiencia semántica de la propuesta.

## Observación

La posibilidad de representar evidencia situada sin inventar una identidad de iteración es necesaria: el contrato no exige llenar artificialmente phases ni crear una iteración si el agrupamiento es desconocido. La información conceptual disponible y un experimento técnico no prueban que se haya planificado o cerrado un MVP. La siguiente participación es una propuesta y no una decisión de selección/cambio de modalidad. El estado contiene la posición de un actor, no un acuerdo de equipo inferido.

Pendientes: evaluación por agentes independientes (sin respuestas anticipadas; con/sin skill), validación de instalación efectiva del marketplace, reentrada en sesión independiente y prueba documental completa de una evolución, comparación con Serviu, revisión de suficiencia del formato y del mecanismo de persistencia. El test de interoperabilidad existente sí demuestra citas exactas a JSON genérico, no la calidad de un documento generado.


## Regresión preview.2

Los archivos originales de estado y evolución no se modifican. `tests/test_lifecycle_interoperability.py` reproduce la transición histórica revisión 1→2 a partir de un plan incremental con las mismas anotaciones y evidencias. Comprueba igualdad exacta del resultado y del evento al igualar sus metadatos de registro, y aplica el plan solo en un directorio temporal. El audit de la cadena local reproduce el digest publicado.

Tamaño canonicalizado de entradas: 8299 B (candidato + notas) frente a 5328 B (plan). Preview: 15894 B (completo) frente a 1275 B (compacto). Son bytes, no una medición de tokens, tiempo/coste del modelo ni desempeño semántico.
