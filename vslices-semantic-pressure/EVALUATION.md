# Semantic Pressure r1 — evidencia de realización

## Contrato y propiedad

Basado en el plan r02 y los siete temas de la reconstrucción histórica; sin cambios canónicos de Method o Docs Standard. `assets/context.schema.json` y `scripts/context_model.py` son el contrato particular de la primera realización, no la norma del mecanismo.

## Ejecuciones locales (2026-12-01)

- `python scripts/test_context.py`: 22 pruebas de contrato, CLI y atomicidad, aprobadas incluidos casos de comparación de revisiones, transición ilegal forjada, conservación de citas y edición de orientación sin cambio semántico.
- `python scripts/import_legacy.py <histórico> <destino>`: importación de siete temas; salida convertida validada con 90 elementos indexados. La conversión conserva estados históricos como metadatos, sin fingir aprobaciones.
- `python scripts/validate_context.py assets/context.example.json`: ejemplo válido.
- Verificar nuevamente después de toda corrección.

## Evaluación no ejecutada

No se ha ejecutado aún un A/B con instancias independientes de agente con/sin skill sobre transcripciones iguales, ni un uso dialogado real del caso Alive ERP. No atribuir a los tests estructurales cumplimiento de los casos conductuales. La primera evaluación real está planificada, no realizada.

## Bordes y riesgos

- Confirmar orientación y cierre exige decisión externa: estructura de `approval` no autentica conversación.
- El importador conservador mantiene respuestas reconstruidas como propuestas para no dar validez retroactiva a estados `Answered`; se requiere contextualización al retomar.
- La CLI no representa acceso físico aleatorio al archivo y no protege frente a escritores que ignoren los locks.
- La historia de campos y eventos hace los cambios reconstruibles en el flujo de CLI, pero no es un sistema de event sourcing integral.
- La `state` de pregunta no se persiste: se proyecta y puede verificarse si proviene de una fuente externa.
- La terminalidad de `Absorbed` y `Rejected` queda revisable mediante casos reales.
