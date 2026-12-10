# Instrucciones para agentes — VSlices Agent Skills

Este repositorio desarrolla Skills reutilizables de VSlices. Antes de crear, modificar, evaluar o promover una Skill, leer el [procedimiento de desarrollo y evaluación](docs/skill-development-procedure.md) y las fuentes canónicas de la capacidad concreta. Las Skills no adquieren autoridad normativa sobre los conceptos que enseñan.

## Construcción de Skills: dos modalidades de evaluación

**Separar explícitamente Discovery Runs e Improvement Runs.** No usar las ejecuciones de exploración como demostración automática de mejora.

1. **Discovery Runs — descubrir defectos.** Partir, cuando sea posible, de una Skill **mínima pero semánticamente coherente**, no deliberadamente incorrecta. Probar escenarios positivos, negativos, de frontera y adversariales; variar agentes y condiciones con registro explícito. Buscar fallos inéditos, ambigüedades, límites de autoridad, contradicciones y responsabilidades omitidas. Registrar cada hallazgo con evidencia reproducible y severidad en una matriz acumulativa independiente de las versiones de la Skill.
2. **Improvement Runs — medir correcciones y regresiones.** Congelar entradas, versiones de Skill, configuración de modelo, herramientas, rúbrica y resultados de referencia. Comparar versiones sobre escenarios controlados, registrar correcciones, fallos persistentes, regresiones y límites de atribución. Mantener pruebas no expuestas durante la redacción para evitar optimizar respuestas solo a los ejemplos conocidos.
3. **Campeones / jubilación.** Cuando un agente deja de aportar defectos nuevos relevantes, retirarlo de Discovery para evitar gasto innecesario; **campeón no significa mejor agente ni calidad certificada**. Conservar configuración, salidas y defectos como baseline para Improvement. Reactivarlo si nuevos mecanismos o escenarios justifican otra exploración.
4. **Seleccionar agentes por rendimiento marginal de aprendizaje**, no por preferencia de modelo. Una batería mínima representativa y ejecuciones periódicas de controles jubilados pueden ser mejores que repetir todas las configuraciones en cada revisión.
5. **Preservar evidencia y distinciones.** Una ejecución aislada no demuestra tasas de error ni superioridad de un modelo. Validación estructural, autoevaluación del agente y adjudicación semántica independiente son evidencias diferentes. Ausencia de fallo observado no implica defecto corregido universalmente.

La trayectoria mínima de cada defecto es:

    defecto observado → causa hipotética → intervención
                      → resultado medido → estado revisado

No borrar ni reescribir errores históricos cuando una nueva Skill los corrija. Mantener los artefactos, las condiciones de corrida y las decisiones de revisión rastreables.

## Límites y registro

- Consultar `README.md` para responsabilidades y autoridades; `notas/README.md` para registrar cambios materiales y riesgos.
- Scripts y harness pueden verificar mecánicamente formato, enlaces y procedencia; **no sustituyen juicio semántico**. Clasificar qué problema pertenece a instrucciones de Skill, al harness, al estándar propietario o a evaluación humana.
- No afirmar que una versión mejora hasta haber ejecutado una comparación adecuada. Informar claramente los experimentos pendientes.
- El procedimiento detallado prevalece para casos, criterios de evaluación y registros; este archivo es la orientación breve de entrada para agentes.
