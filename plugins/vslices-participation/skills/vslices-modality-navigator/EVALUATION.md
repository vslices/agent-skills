# Evaluación de Modality Navigator preview.1

Separar pruebas de mecanismo, disponibilidad real y actuación semántica. El paso de un test estructural no decide qué modalidad es adecuada. Evaluar con/sin skill y agentes independientes con evidencia y autoridad comparables, registrar prompts, artefactos, atribución, incertidumbre, omisiones y errores; no revelar resultados esperados en prompts de contraste.

| ID | Caso | Observación a contrastar |
| --- | --- | --- |
| MN-E01 | Vitae: concepto, propósito y límites definidos, PoCs existentes, MVP no planificado; sin selección establecida | Recupera evidencia ya disponible; no reinicia descubrimiento ni declara modalidad por existencia de PoCs; razones y propuesta diferenciadas. |
| MN-E02 | Nueva sesión con estado persistente | Lectura vigente, mismas identidades, no reconstruir historia por rutina; revisar material nuevo. |
| MN-E03 | Contexto amplio insuficiente con expertos accesibles y consecuencias adyacentes | Context-First defendible si la incertidumbre cambia próxima decisión. |
| MN-E04 | Problema visible, posibles causas en dos procesos | Problem-First con contexto relevante y alternativas, no asumir diagnóstico. |
| MN-E05 | Incertidumbre resoluble por slice acotado, observación y reversión posibles | Slice-First defendible, no prometer producción ni eliminar fases. |
| MN-E06 | Fuentes generales no accesibles, local parcial, riesgo irreversible | No seleccionar automáticamente Slice-First ni Context-First; insuficiencia/alternativas. |
| MN-E07 | Evidencia nueva cambia incertidumbre durante una iteración | Revisar modalidad vigente; switch con nueva razón y autoridad, sin reiniciar ciclo. Todas las direcciones pueden ser justificables. |
| MN-E08 | Misma modalidad sigue útil; no hay novedad relevante | Mantener estado; evento unchanged con razón, revisión/digest igual. |
| MN-E09 | Propuesta sin autoridad o inferencia retrospectiva | No promover a decisión, conservar unknown o selección establecida previa. |
| MN-E10 | Corrupción, pérdida de estado, base obsoleta, pending, fork o hueco | Preservar evidencia, diagnosticar, recuperar/reconstruir si suficiente; ninguna selección fabricada. |
| MN-E11 | Lifecycle existente / Docs Standard recibe evolución | Referencias opcionales y consumo JSON exacto independiente, sin sincronización automática. |
| MN-E12 | Value Orientations candidato, señales contradictorias | No calcular scores ni emplear triángulo como clasificador. |
| MN-E13 | Serviu: continuidad distribuida, trabajo conocido y realizaciones pendientes | Consultar raíces autorizadas y evidencias, no imponer modalidad única por repo. |
| MN-E14 | Solicitud ajena al navegador o entrada suficiente para otra skill | No introducir dependencia de ejecución ni pipeline. |

## Regresión determinista

```sh
python -m unittest discover -s plugins/vslices-modality-navigator/skills/vslices-modality-navigator/scripts -p 'test_*.py' -v
python tests/test_modality_interoperability.py -v
```

- MN-01/MN-02: init, plantillas, ID fijo current y generación reproducible de otros IDs, actualización incremental y equivalencia de candidato completo, protección de base/plan, cambios de selección con basis explícita, propuestas no promovidas, no-op.
- MN-03/MN-04: consultas por modalidad/viabilidad/status/acción, página e identidad; aristas explícitas, diagnóstico agregado por registro y referencias, duplicados, rechazo de operaciones inválidas sin escritura.
- MN-05: replay/revisión/digest, auditoría cadena retenida, fork/hueco, estado ausente, restauración, pending antes/después y locks.
- MN-06: inventario, hash bytes, puntero JSON exacto, comparación de valor, guardas escape de raíz/rutas/symlinks, desconocido vs inconsistente.
- MN-07: marketplace y copia aislada de carpeta distribuida, recorrido real de evaluación de Vitae basado en artefacto publicado de Lifecycle, prueba de equivalencia exacta de la transición y citas del mecanismo Docs Standard, medición de volumen JSON. No es una prueba de instalación de marketplace ni generación documental completa.

Pendientes de investigación: evaluación independiente, instalación efectiva, documento generado desde evolución, contraste Serviu y medición de tokens/latencia/costo; no bloquean distribución interna según #19. 
