# Semantic Pressure r1 — evidencia de realización

## Contrato y propiedad

Basado en el plan r02 y los siete temas de la reconstrucción histórica; sin cambios canónicos de Method o Docs Standard. `assets/context.schema.json` y `scripts/context_model.py` son el contrato particular de la primera realización, no la norma del mecanismo.

## Ejecuciones locales (2026-12-01)

- `python scripts/test_context.py`: 22 pruebas de contrato, CLI y atomicidad, aprobadas incluidos casos de comparación de revisiones, transición ilegal forjada, conservación de citas y edición de orientación sin cambio semántico.
- `python scripts/import_legacy.py <histórico> <destino>`: importación de siete temas; salida convertida validada con 90 elementos indexados. La conversión conserva estados históricos como metadatos, sin fingir aprobaciones.
- `python scripts/validate_context.py assets/context.example.json`: ejemplo válido.
- Verificar nuevamente después de toda corrección.

## Evaluación no ejecutada

No se ha ejecutado aún un A/B con instancias independientes de agente con/sin skill sobre transcripciones iguales, ni un uso dialogado real del caso Alive ERP. No atribuir a los tests estructurales cumplimiento de los casos conductuales. La evaluación comparativa independiente permanece pendiente. La primera aplicación dialogada real sí ocurrió el 2026-12-02; véase la evidencia siguiente.

## Bordes y riesgos

- Confirmar orientación y cierre exige decisión externa: estructura de `approval` no autentica conversación.
- El importador conservador mantiene respuestas reconstruidas como propuestas para no dar validez retroactiva a estados `Answered`; se requiere contextualización al retomar.
- La CLI no representa acceso físico aleatorio al archivo y no protege frente a escritores que ignoren los locks.
- La historia de campos y eventos hace los cambios reconstruibles en el flujo de CLI, pero no es un sistema de event sourcing integral.
- La `state` de pregunta no se persiste: se proyecta y puede verificarse si proviene de una fuente externa.
- La terminalidad de `Absorbed` y `Rejected` queda revisable mediante casos reales.

## Revisión v1.1 — evidencia y regresiones (2026-12-02)

Fuentes: issues [#2](https://github.com/vslices/agent-skills/issues/2) y [#3](https://github.com/vslices/agent-skills/issues/3), aplicación Alive ERP R34 y consolidación aprobada R35. La revisión corrige instrucciones operacionales sin cambiar el esquema ni estados. Los casos siguientes son criterios de evaluación, no resultados de pruebas de agentes.

| Caso | Entrada / condición | Conducta esperada |
| --- | --- | --- |
| I2-1 | Varias preguntas materiales independientes, interfaz interactiva disponible | Ofrecer formulario sin petición previa; admitir matices y respuestas parciales. |
| I2-2 | Una respuesta determina la siguiente pregunta | No anticipar la pregunta dependiente. |
| I2-3 | Interfaz no disponible | Alternativa textual agrupada; no fingir controles. |
| I2-4 | Usuario selecciona una alternativa | Preservar autoría y selección; no duplicar innecesariamente ni inferir rechazo de otras. Separar suficiencia y consecuencias. |
| I3-1 | Pregunta diferida; cuatro respuestas posteriores permiten consolidarla (P51, P52, P68, P69) | Detectar antes de cierre, proponer respuesta con citas, pedir aprobación y suficiencia, validar actualización. |
| I3-2 | Pregunta realmente diferida sin evidencia suficiente | Mantener abierta con razón visible; permitir cierre autorizado. |
| I3-3 | Resumen vacío o afirmación anterior superada | Detectar y proponer corrección; conservar historia narrativa y estructurada. |
| I3-4 | Conversación original inaccesible | Declarar límite de reconciliación; no inventar evidencia ni aprobación. |
| I3-5 | Una pregunta ya respondida adquiere una contradicción posterior | Consultar antes de alterar estado; aplicar solo revisión aprobada. |

Evaluar con los mismos casos y transcripciones en sesiones independientes v1/v1.1, sin revelar el resultado esperado al agente. Registrar conducta, número de turnos, aprobaciones, referencias y revisión JSON resultante. No cerrar los issues como verificados solo por editar instrucciones o superar pruebas estructurales.
