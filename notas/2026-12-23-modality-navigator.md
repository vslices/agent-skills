# 2026-12-23 — Modality Navigator preview.1 (#19)

## Cambios realizados

Incorporación de `vslices-modality-navigator`, plugin independiente versión `0.1.0-preview.1`, modelo de estado y evolución JSON schemaVersion 0.1.0, documentación de semántica Design/Method, mecanismos incrementales, evaluación y registro de distribución. Se materializan los siete bloques MN-01–MN-07 del issue #19.

## Dónde se aplicaron

- [Skill](../plugins/vslices-modality-navigator/skills/vslices-modality-navigator/SKILL.md), [contrato](../plugins/vslices-modality-navigator/skills/vslices-modality-navigator/references/state-and-evolution.md), [operaciones](../plugins/vslices-modality-navigator/skills/vslices-modality-navigator/references/deterministic-operations.md), [modalidades](../plugins/vslices-modality-navigator/skills/vslices-modality-navigator/references/modalities.md).
- [Plugin](../plugins/vslices-modality-navigator/plugin.json), [marketplace](../.agents/plugins/marketplace.json), [README](../README.md), [CI](../.github/workflows/modality-navigator.yml).
- [Evaluación](../plugins/vslices-modality-navigator/skills/vslices-modality-navigator/EVALUATION.md), [regresión](../tests/test_modality_interoperability.py), [recorrido Vitae](../evaluations/modality-navigator/vitae-2026-12-23/README.md).

## Por qué se hicieron

[#19](https://github.com/vslices/agent-skills/issues/19) requiere continuidad de modalidad como dimensión viva, distinguir Design y Method y dos resultados por uso. [#20](https://github.com/vslices/agent-skills/issues/20) y la [matriz de operaciones deterministas](../docs/skill-development-procedure.md) orientan delegar transformaciones al mecanismo sin inferencia. [#22](https://github.com/vslices/agent-skills/pull/22) ofrece precedente incorporado en eeda3e9. No volver a inventar mecanismos ni introducir un motor común sin presión de mantenimiento.

## Cómo resuelven el problema

La modalidad efectiva scope-local tiene identidad fija current: puede desconocerse, constatarse no seleccionada o estar seleccionada con base explícita de tipo observed/decision. Consideraciones, evaluaciones de viabilidad, recomendaciones proposal, preguntas y referencias externas son registros diferentes, relacionados por identidad cuando corresponda. No promueve automáticamente recomendación, evidencia o viabilidad. Cambio de modalidad/status exige basis revisada; no es una máquina de transiciones. No se impone modalidad universal por proyecto ni se confunde Orientation o fase con modalidad. Modelado específico revisable, no un esquema normativo de Method.

Se adaptaron los mecanismos del Lifecycle Navigator preview.2 (core y navegación; commit 17da9e3) a este contrato, conservando una realización autónoma de biblioteca estándar. Las diferencias semánticas están en invariantes, proyecciones, relaciones y plantillas de Modality. No se altera el código o JSON de Lifecycle, ni se requiere su ejecución. La repetición de parte del código es consolidable si el uso demuestra presión, no ahora.

| Bloque | Realización |
| --- | --- |
| MN-01 | init/template, identidad fija current, IDs derivados de base/plan |
| MN-02 | add/update/remove, campos/edits anidados, preview compacto, protección stale/hash, candidato y evolución exacta |
| MN-03 | summary/query/get/references/history/changes, conteos y filtros propios, paginación/identidades |
| MN-04 | diagnose, errores independientes, duplicados exactos, impactos explícitos, sin cascadas |
| MN-05 | audit, replay, restore-local, protección de locks/pending, recuperación explícita |
| MN-06 | sources, inventario y binding local con SHA-256, puntero y valor esperado, no red |
| MN-07 | regresión unitaria, integración y CI, prueba de citas, igualdad y medición de volumen |

## Riesgos reducidos

- Confundir propuesta con autorización, ausencia de evidencia con ausencia de selección, PoC con Slice-First o cambio con reinicio de iteración.
- Botar información intacta al reescribir estado, inventar revisiones/cambios, perder referencias, operar sobre base antigua o entregar dos archivos inconsistentes.
- Leer la trayectoria completa por rutina, recalcular inventarios y diferencias, generar estados manualmente o automatizar suficiencia semántica.
- Perder relaciones de procedencia al documentar, volver dependientes las dos dimensiones.

## Riesgos aumentados o introducidos

- El esquema de un alcance/una selección actual no modela coordinación de grupos; no extrapolar. Feasibility es juicio explícito no garantía, y la propuesta puede quedar desactualizada si el autor no la revisa.
- El validador no acredita autoridad, fuentes remotas, autenticidad ni suficiencia. Bindings opcionales, alcance local; una lectura exacta no demuestra una afirmación.
- Mecanismos adaptados de manera autónoma implican duplicación y riesgo de divergencia; observar mantenimiento antes de extraer biblioteca común. Sin caché, migración ni sincronización.
- El archivo vigente se lee completo internamente; auditoría escala con trayectoria, no detecta no-ops perdidos sin inventario; diagnostica primer error de contrato por registro, más comprobaciones independientes.
- Lock cooperativo y persistencia atómica por archivo no garantizan transacción multiarchivo ni durabilidad ante pérdida eléctrica.

## Estado y verificación

31 pruebas unitarias + 4 de integración = 35 correctas localmente (Python 3.12). Prueba de distribución ejecuta copia aislada de la carpeta de skill, no instalación marketplace. Tres evoluciones reales del recorrido de Vitae se auditan hasta revisión 2; selección unknown y propuesta defer. Reproduce exactamente estado, evento (metadatos de registro igualados) y delta semántico; no modifica Lifecycle ni Vitae operacional. Docs Standard lee cita exacta como propuesta y rechaza instantánea alterada. Input canonicalizado 15598→11236 B (-28,0%); preview 21454→3296 B (-84,6%). Medición de bytes, no tokens ni costo. Ejecutar CI del PR antes de integrar.

Pendientes no bloqueantes para preview interno según #19: agentes independientes con/sin skill, instalación efectiva, documento generado, contraste Serviu, medición de tokens/latencia/coste de inferencia y revisión evolutiva del modelo.
