# Turno persistente 2 — DI-04–06

Base: e1c340c9c7cc27fcf6528761e7f8d7a329f0b340. DI-04: f9e4d8dab7842a2884419c0a85e93100e85891c2. Mecanismos DI-05/06: 67bb87724feba1c5c539393881070d3e74119db3.

## Decisiones y presión

- El esquema SRM y guía conceptual no son idénticos: campos opcionales, pre/postcondiciones no separadas, relaciones de contrato/condición independientes. Extraer registros completos del modelo real con citas exactas, no inventar un esquema paralelo ni perder propuestas, invalidaciones o historia. El alcance es el elemento raíz y registros incidentes directamente relacionados, no cierre transitivo del contexto. Se recuperó la referencia context-contract.md faltante.
- Alternativas DI-05: un tipo documental nuevo, campo dedicado a cada grilla, o fragmento genérico estructurado. Elegido este último porque las tres familias necesitan preservar registros JSON del mismo modo; exactitud por cita + digest, sin duplicar contratos de SRM. Información anexa se documenta separadamente. No se confunde una copia exacta con conocimiento suficiente.
- DI-06: tags temáticos al nivel del artefacto, independientes de identidad, responsabilidad y relaciones. Semántica de agrupación recuperada de references/relations.md y front-matter upstream e7a8646. Tags siguen siendo convención experimental, no promoción normativa. Vocabulario abierto, lista sin duplicados exactos, actualización explícita y no-op.
- Extensión aditiva preview.2 v1.0.0. Se actualiza simultáneamente el validador de almacenamiento de Knowledge Reader y se evita interpretar un JSON estructurado como árbol de citas documentales. No se implementan todavía consultas por tags ni selección de grillas (DI-08). Los lectores previos estrictos no pueden leer instancias con nuevos campos.

## Evidencia

DI-04: CI funcional #195 exitoso (50903439861); prueba usa CLI init y mutate reales para crear tres familias, extraer los registros y comparar cada entrada con su cita, incluyendo relaciones, ausencia vs colección vacía y propuesta. DI-05/06: pruebas de regresión de autoría, round trip, revisión, rechazo de divergencia y snapshot ausente, proyección y clasificación sin cambio de identidad. Resultados CI se registran en el issue/PR tras comprobarlos.

No se modificó el repositorio normativo ni consumidores externos. DI-07/08 deben verificar el flujo real SRM → Docs Standard → Knowledge Reader, en todos los modos, con cambios de revisión y evidencia de recuperación completa.
