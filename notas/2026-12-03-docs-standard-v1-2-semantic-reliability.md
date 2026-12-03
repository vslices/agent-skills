# 2026-12-03 — Docs Standard v1.2: discernimiento semántico y regresiones

**Estado:** implementación de instrucciones y casos de aceptación, **sin nueva evaluación conductual ejecutada**.  
**Base:** v1.1 en `feat/vslices-docs-standard-v1`; matriz de auditoría en [PR #6](https://github.com/vslices/agent-skills/pull/6), propuesta registrada en [issue #7](https://github.com/vslices/agent-skills/issues/7).

## 1. Cambios realizados

- `SKILL.md`: clarifica el examen previo de relaciones, fidelidad del Path y de preguntas raíz, reconciliación temporal, verificación de procedencia, portabilidad, control de selectividad y distinción entre autoexamen y validación independiente.
- `references/relations.md`: incorpora un procedimiento para distinguir una relación entre entidades del dominio de una relación entre conocimiento documentado; ejemplo incorrecto `participa-en`, ejemplo de dependencia razonada y caso negativo de tags compartidos.
- `references/authoring.md`: propone reconstrucción de posición inicial → revisiones → estado vigente → conservación de límites, con caso R33 `closureProposed`, R34 `closed`, R35 con conocimiento adicional; separa preguntas normativas de derivadas y exige responsabilidad documental y citas verificables.
- `EVALUATION.md`: agrega E20–E27 como casos de regresión explícitos, incluidos negativos.

## 2. Dónde se aplicaron

En `vslices/agent-skills/vslices-docs-standard/`, rama `feat/docs-standard-v1-2-semantic-reliability` (basada en v1.1). No se cambió `vslices/docs-standard` ni `vslices/agent-harness`.

## 3. Motivación

Evidencias de quince realizaciones: DS-E01 (cronología de cierre), DS-E02 (IDs fuente inexistentes), DS-E03 (traslado de predicados del dominio), DS-E04 (saturación de relaciones), DS-E05 (preguntas canónicas reemplazadas), DS-E06/07 (pregunta no respondida), DS-E08 (rutas privadas no portables), DS-E11/12/14 (capacidades no demostradas). **No deducir que todos los agentes presentan cada problema.**

## 4. Mecanismo propuesto de resolución

Una instrucción genérica como «registrar relaciones justificadas» se transforma en decisiones observables con contraejemplos, selección de candidatos y descartes, conservación de pregunta normativa, reconstrucción cronológica y verificación previa de IDs. Se mantiene interpretación semántica en el agente, no como chequeo mecánico universal.

## 5. Riesgos reducidos (hipótesis)

Menor probabilidad de relaciones por analogía de nombres, grafos completos no justificados, cronología regresiva, referencias inventadas y respuestas que sustituyen la pregunta del Path. **No verificados mediante nuevas corridas**.

## 6. Riesgos introducidos

- Más instrucciones y carga de contexto; mitigar con referencia progresiva.
- Exceso de cautela que suprima relaciones valiosas; la guía permite densidad justificada y vínculos navegacionales.
- Revisión del agente confundida con comprobación independiente; distinguirlas explícitamente.
- Dependencia de estructura concreta de Semantic Pressure; el ejemplo R35 es regresión, no norma de todos los contextos.
- Posible duplicidad con harness futuro; mantener validación ejecutable fuera de decisiones semánticas del skill.

## 7. Estado y verificación

**Realizado:** cambios textuales y ampliación de casos; PR de revisión separado de v1.1.  
**Pendiente:** reejecutar modelo(s) con igual entrada/prompt/herramientas, validar E20–E27 mediante adjudicación independiente y construir validador determinista en [agent-harness issue #8](https://github.com/vslices/agent-harness/issues/8). No afirmar que el skill corrigió errores hasta observar nuevos resultados.

**Decisión de implementación:** mantener Nexus opcional, `metadata.relates` normativo desde Docs Standard y Semantic Pressure como fuente, no requisito operacional.
