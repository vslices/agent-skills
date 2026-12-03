# 2026-12-03 — Separación entre Discovery Runs e Improvement Runs

## Cambios realizados
- Se creó `AGENTS.md` en la raíz con instrucciones para agentes que construyan, evalúen o evolucionen Skills.
- Se amplió `docs/skill-development-procedure.md` para distinguir exploración de defectos de comparación controlada de mejoras.
- Se actualizó `README.md` para enlazar ambas instrucciones desde el punto de entrada.

## Dónde se aplicaron
Repositorio `vslices/agent-skills`, rama `docs/agent-skill-evaluation-two-modes`.

## Por qué se hicieron
Las corridas de Docs Standard demostraron que una misma ejecución puede revelar fallos o servir como control, pero no deben interpretarse igual. Además, repetir agentes que ya no aportan defectos nuevos consume recursos sin mejorar proporcionalmente el conocimiento.

## Cómo resuelven el problema
- **Discovery:** partir de una Skill pequeña pero coherente, buscar fallos nuevos, conservar evidencia en una matriz acumulativa y valorar el rendimiento marginal de exploración.
- **Improvement:** congelar baselines, comparar versiones y registrar mejoras, regresiones, controles negativos y límites causales.
- **Campeones:** jubilación de Discovery por bajo rendimiento marginal de *nuevos defectos*, no por excelencia del agente; conservar casos y reactivarlos cuando corresponda.
- **Trazabilidad:** `defecto observado → causa hipotética → intervención → resultado medido → estado revisado`.

## Riesgos reducidos
- Confundir variedad exploratoria con una comparación causal controlada.
- Declarar una mejora sin repetir la evaluación.
- Consumir corridas en configuraciones que ya no aportan hallazgos nuevos.
- Sobreadaptar la Skill a ejemplos públicos o premiar solo validez estructural.

## Riesgos introducidos
- Mayor trabajo de conservación de entradas, salidas y configuraciones.
- Riesgo de que «jubilación» o «campeón» se interpreten como una clasificación de calidad: las instrucciones lo niegan expresamente.
- Riesgo de baselines obsoletos: se mantiene reactivación contextual y controles periódicos.

## Estado y verificación
Redacción incorporada al procedimiento vigente, con enlace desde README y entrada de agentes. **No se han implementado runners nuevos ni ejecutado una evaluación conductual en esta modificación documental.** La adopción en nuevas Skills y sus resultados siguen sujetos a observación.
