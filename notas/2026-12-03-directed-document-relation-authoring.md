# 2026-12-03 — Autoría dirigida de relaciones entre Documents

**Estado:** script auxiliar implementado y probado localmente. **No** constituye nuevo contrato normativo ni comando oficial VSlices Tooling.

## Cambios realizados

- Agregado `vslices-docs-standard/scripts/document_relations.py`, herramienta CLI-inspired para `discovery`, `link` y `unlink` entre dos Documents.
- Agregadas pruebas `tests/test_document_relations.py` y manual `scripts/README.md`.
- Integradas instrucciones de selección semántica en `SKILL.md` y `references/relations.md`; E30–E33 en `EVALUATION.md`.

## Dónde se aplicaron

Rama `feat/docs-standard-directed-relation-authoring` sobre `feat/docs-standard-v1-2-semantic-reliability` de `vslices/agent-skills`.

## Por qué

La tercera ronda mostró un grafo de GPT-6 Luna con diez de doce aristas posibles. Una operación única de vinculación emisor/receptor puede hacer explícita la revisión conjunta de ambas perspectivas y evitar desalineaciones de rutas o edición manual. **No prueba que diez aristas sean incorrectas ni resuelve por sí sola su pertinencia semántica.**

## Mecanismo y autoridad

Cada arista escrita conserva `target`, `relation` y `reason` desde el Document que la declara. La relación inversa es **opcional e independiente**: no se genera sin predicado y razón explícitos. El script valida ambos Documents, previsualiza en dry-run, prepara cambios y permite aplicación, idempotencia y eliminación conservadora.

`vslices/docs-standard` continúa siendo autoridad sobre el contrato documental; `vslices/tooling` posee el mecanismo CLI canónico. La herramienta auxiliar solo imita el ciclo de descubrimiento/actualización y no se presenta como soporte oficial del CLI. La v0.3.0-preview documenta asociaciones bilaterales en Nexus/Continuity Paths, no una obligación de inversas para Documents.

## Riesgos reducidos

- Rutas relativas incorrectas en una operación manual bilateral.
- Duplicación accidental al repetir la misma instrucción.
- Ediciones parciales evitables por ausencia de prevalidación.
- Inferencia automática de una arista inversa sin sentido.

## Riesgos introducidos

- Dependencia Python de `ruamel.yaml` para preservación razonable de YAML.
- Edición de dos archivos sin transacción de filesystem realmente crash-atomic; rollback best-effort.
- Riesgo de confundir consistencia estructural con validez semántica.
- Riesgo de duplicar mecanismos que VSlices Tooling pueda exponer oficialmente.

## Verificación

Ejecutadas siete pruebas unitarias locales satisfactorias: bilateral, unilateral, dry-run, idempotencia, discovery, prevalidación e intento de modificación conflictiva. La skill empacada pasó validación de estructura con skill-creator.

**Pendientes:** ejecución real con agente independiente y un caso de impacto selectivo, integración eventual con Tooling si el mecanismo se promueve a CLI. No cerrar DS-E04, DS-E11 ni DS-E12 por introducir el script.
