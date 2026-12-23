# Evaluación de Participation Navigator

Preview, issue [#24](https://github.com/vslices/agent-skills/issues/24). Contratos y matriz de [#20](https://github.com/vslices/agent-skills/issues/20).

## Evaluación reproducible

Ejecutar `python -m unittest discover -s scripts -p 'test_*.py' -v` desde esta skill. Desde raíz usar también `python tests/test_participation_interoperability.py -v`. CI usa Python 3.12 y solo biblioteca estándar.

| Responsabilidad | Mecanismo | Evidencia |
|---|---|---|
| Identidad/distribución | IDs estables, discovery, provenance | copias, divergencias, referencias no resueltas |
| Consultas | filtros, temporalidad, paginación, proyección | resultados granular y distribuido |
| Persistencia | operaciones, preview, stale guard, no-op | estados initialized/changed/unchanged |
| Integridad | validación, replay/reverse, audit | reconstrucción, manipulación, retiro referenciado |
| Recuperación | lock, pendiente, restore | interrupciones entre archivos |
| Interoperabilidad | independiente de otros navigator; referencias | fixtures y cita exacta de evolución |

Se evalúan escenarios representativos Vitae y SERVIU mediante fixtures explícitamente sintéticos y observaciones acotadas de fuentes de Vitae fijadas por commit, sin atribuir decisiones o compromisos reales no constatados. Las pruebas contrastan la lectura manual de registros completos con la recuperación granular determinista: verificar equivalencia de selección y reducción de campos entregados; no se afirma reducción medida de tokens/costo de agentes reales. La pertinencia semántica, comparación con/sin skill en sesiones de agentes, instalación host y evaluación longitudinal en los esfuerzos reales quedan para experimentación posterior. Las pruebas no certifican verdad semántica.

## Aplicación de la matriz determinista

| IDs de la matriz | Realización/responsabilidad |
|---|---|
| D01–D07, D09 | init, new-id, template, preview-ops, apply-ops, delta y proyección |
| D10–D17 | discover, get, query, navigate, references, summary, sort/offset/limit |
| D19–D24, D27–D29 | validación JSON/estructural, diagnóstico, hashes de copias divergentes; rechazo de vínculos internos huérfanos |
| D25, D26, D42 | resolución limitada a estados disponibles; cita exacta mediante Docs Standard; evidencia externa se recupera aparte |
| D30–D39 | revisión, hash, registro temporal, evolución, no-op, protección concurrente, reemplazo, replay, recover, audit |
| D41, D43, D44, D46 | metadata, regresiones, comparación exacta, resultados JSON |
| D08, D18, D40, D45 | conversiones, índice/cache persistente, migración y medición comparativa diferidos hasta evidencia de necesidad |

No confundir integridad de estados reconstruibles con autenticidad de la historia: sin ancla externa, una reescritura coordinada o retiro de un no-op puede ser indistinguible. No se impone una cadena criptográfica de autoría ni firma en esta preview.
