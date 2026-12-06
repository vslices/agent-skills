# VSlices Knowledge Expression — investigación y preparación

**Estado:** candidato de capacidad, 2026-12-05. No implementado, no validado, no instalable.
**Origen:** conversación Hernán–Limen sobre ASD-STE100 y continuidad del conocimiento.

## Objetivo

Desarrollar una capacidad reutilizable para expresar, evaluar y reformular conocimiento de manera que facilite su comprensión, reconstrucción, utilización y continuidad, preservando significado, alcance, procedencia y estado epistémico.

Investigar primero estándares, teorías, métodos e instrumentos independientes de un idioma particular. Seleccionar y componer sus contribuciones sin redefinirlas; contrastar su cobertura con las necesidades reales y complementar únicamente las carencias justificadas por evidencia. No exigir un modelo unificado de VSlices como condición previa.

## Responsabilidad candidata

- Expresar conocimiento disponible según propósito, destinatario y contexto.
- Evaluar expresiones existentes mediante criterios explícitos y atribuibles.
- Reformular sin introducir, eliminar o modificar determinaciones inadvertidamente; distinguir cambios de expresión de cambios de conocimiento.

Semantic Pressure desarrolla conocimiento y conserva su trayectoria incremental. Docs Standard conserva el conocimiento documental vigente en estructuras navegables. Knowledge Expression se concentra en cómo se expresa ese conocimiento, incluso fuera de documentos. Las tres capacidades son complementarias e invocables independientemente; no imponer una secuencia ni transferir autoridad sobre hechos, decisiones o estructuras documentales. No iniciar exploraciones o documentación automáticamente.

Entradas candidatas: conocimiento fuente, expresión existente si procede, propósito, destinatario, idioma y restricciones contextuales. Salidas candidatas: expresión, evaluación atribuible o reformulación con diferencias materiales y limitaciones explícitas. Los contratos y disparadores concretos quedan abiertos.

## Bases de investigación

La siguiente selección procede de una exploración bibliográfica preliminar; no constituye adopción normativa ni revisión íntegra de las fuentes.

| Fuente | Contribución a investigar | Estado |
| --- | --- | --- |
| [ISO 24495-1:2023](https://www.iso.org/standard/78907.html) | Lenguaje claro: relevancia, localización, comprensión, utilización; evaluación con destinatarios | Prioritaria; texto normativo completo pendiente |
| [ISO 704:2022](https://www.iso.org/standard/79077.html) | Trabajo terminológico, conceptos, definiciones y designaciones | Prioritaria; texto normativo completo pendiente |
| Grice, Logic and Conversation (1975); [introducción a pragmática](https://plato.stanford.edu/entries/pragmatics/) | Cantidad, calidad, relación y manera; cooperación comunicativa | Prioritaria; teoría, no instrumento validado por sí mismo |
| [Clark y Brennan, Grounding in Communication (1991)](https://web.stanford.edu/~clark/1990s/Clark%2C%20H.H.%20_%20Brennan%2C%20S.E.%20_Grounding%20in%20communication_%201991.pdf) | Evidencia de comprensión suficiente para el propósito comunicativo | Prioritaria; estudiar operacionalización |
| [Kuhn, A Survey and Classification of Controlled Natural Languages (2014)](https://aclanthology.org/J14-1005/) | PENS: precisión, expresividad, naturalidad, simplicidad | Complementaria; caracteriza lenguajes, no mensajes individuales |
| [CDC Clear Communication Index](https://www.cdc.gov/ccindex/) | Instrumento de evaluación de materiales comunicativos | Complementaria; alcance sanitario, no asumir validez universal |
| [AHRQ Teach-Back](https://www.ahrq.gov/health-literacy/improve/precautions/tool5.html) | Reconstrucción por el receptor como evidencia de comprensión | Complementaria; transferencia a agentes por validar |
| [ASD-STE100](https://www.asd-ste100.org/) | Antecedente de restricciones lingüísticas verificables | Referencia comparativa; realización específica en inglés |

Common Logic, SBVR y W3C PROV quedan como antecedentes adyacentes para futuras necesidades de conservación formal, semántica y procedencia; no se seleccionan todavía como reglas generales de expresión.

Para cada fuente recuperar versión, alcance, licencia, prescripciones, instrumentos, evidencia de validez, límites, costos y aplicabilidad multilingüe. Distinguir citas, interpretaciones, decisiones de adopción y propuestas propias. No afirmar conformidad ISO sin acceso suficiente al texto y evaluación pertinente.

## Cobertura inicial y necesidades residuales

Hipótesis de cobertura, no resultados experimentales:
- Claridad, pertinencia, localización y utilidad: ISO 24495-1 y Grice.
- Identidad conceptual y terminología: ISO 704.
- Comprensión compartida: Grounding y Teach-Back.
- Caracterización del lenguaje: PENS.
- Evaluación de expresiones: ISO 24495-1 y CDC Index, con límites.
- Cobertura parcial por estudiar: incertidumbre, esfuerzo cognitivo, reconstrucción y fidelidad semántica.
- Cobertura aún no identificada suficientemente: conservación a través de transmisiones sucesivas, extensión y revisión sin pérdida, trazabilidad de expresiones transformadas.

No confundir una carencia de esta selección con inexistencia de conocimiento publicado. Buscar fuentes adicionales antes de diseñar complementos.

## Medidas candidatas

| Dimensión | Observación o medida propuesta |
| --- | --- |
| Conservación semántica | Determinaciones fuente correctamente reconstruidas / determinaciones pertinentes; registrar pérdidas, contradicciones y adiciones no respaldadas por separado |
| Estado epistémico | Proporción de afirmaciones reconstruidas con su condición de hecho, hipótesis, propuesta, decisión o desconocido conservada |
| Comprensión | Respuestas correctas a preguntas independientes y reconstrucción libre por receptores sin acceso a la fuente |
| Utilidad | Éxito en una tarea posterior que depende del conocimiento; errores atribuibles a la expresión |
| Localización | Tiempo y éxito al encontrar información pertinente |
| Esfuerzo | Tiempo de lectura y reconstrucción, consultas aclaratorias, tokens y costo cuando corresponda; no equiparar longitud con comprensión |
| Identidad conceptual | Confusiones entre conceptos, usos inconsistentes de designaciones y pérdida de condiciones o excepciones |
| Continuidad | Pérdidas y adiciones por cada transmisión sucesiva; capacidad de extender o revisar sin alterar inadvertidamente determinaciones anteriores |
| Procedencia | Afirmaciones que conservan sus referencias y atribuciones cuando son pertinentes |

Son propuestas de operacionalización, no métricas validadas ni umbrales adoptados. Definir unidades, denominadores, casos no aplicables, criterios de anotación y acuerdo entre evaluadores antes de comparar. No agregar todo a una puntuación universal. La reducción de esfuerzo no debe ocultar pérdidas materiales.

## Plan incremental

1. Recuperar las fuentes prioritarias y registrar contribuciones con procedencia.
2. Extraer prescripciones e instrumentos sin unificarlos prematuramente.
3. Contrastar cobertura con casos reales y registrar necesidades residuales.
4. Evaluar expresiones originales frente a reformulaciones usando los mismos propósitos, fuentes y tareas; comparar con y sin intervención, variando idioma, destinatario y capacidad del modelo. Separar evaluación humana y artificial. Conservar casos negativos y desacuerdos.
5. Buscar contribuciones adicionales; diseñar el complemento mínimo solo ante carencia demostrada.
6. En cuanto una contribución esté suficientemente comprendida, delimitada y operacionalizada para su uso, incorporarla a una realización reutilizable experimental (pre-release), conforme al [procedimiento del repositorio](../docs/skill-development-procedure.md), sin esperar a completar la investigación ni la validación global.
7. Revisar mediante regresiones y usos reales.

Casos iniciales: preguntas y determinaciones de Semantic Pressure; documentos autocontenidos de Docs Standard; handoffs; definiciones de dominio con condiciones y excepciones; explicaciones didácticas. Incluir fuentes incompletas, contradicciones, reformulaciones que pierden opcionalidad, y tareas donde la intervención no aporta valor.

## Criterios de avance

Distinguir disponibilidad de uso y madurez de publicación:

- **Investigación:** contribución todavía no suficientemente comprendida u operacionalizada.
- **Pre-release experimental:** incorporar cada contribución lista para uso con procedencia, alcance, criterios de aplicación, límites conocidos y ejemplos contrastables. Habilitar su reutilización sin exigir que toda la investigación esté cerrada o que su eficacia general esté validada. Registrar resultados y fallos del uso; no presentar beneficios esperados como demostrados.
- **Release estable:** promover cuando la evidencia acumulada permita sostener las garantías declaradas, con evaluación de casos positivos, negativos y regresiones, límites explícitos y las verificaciones pertinentes del procedimiento del repositorio.

La evaluación ocurre antes, durante y después de la incorporación según el riesgo y la evidencia disponible. Los umbrales cuantitativos se decidirán tras observar baselines; no declarar resultados todavía. Estos estados son una orientación de madurez, no una convención de versionado ni una máquina de estados definitiva.

## No objetivos actuales

No crear SKILL.md, scripts ni empaquetado en el incremento documental inicial; esta restricción no se extiende a futuros incrementos listos para uso experimental. No anticipar gramática controlada, diccionario obligatorio, representación intermedia, puntuación universal ni nueva especificación normativa. No modificar las skills existentes. No declarar resueltas preguntas de investigación por coherencia de esta propuesta.

Nombre provisional: `vslices-knowledge-expression`. La carpeta conserva la orientación de preparación; no atribuye ownership conceptual definitivo a un producto de VSlices.

## Continuidad

Primera decisión: constituir una superficie de preparación en agent-skills, no realizar todavía la skill. Próximo incremento: estudiar ISO 24495-1, ISO 704, Grice y Grounding, registrar contribuciones y sus instrumentos con referencias verificadas. Mantener resultados, preguntas y revisiones separables a medida que crezca la investigación.

Revisión de orientación (2026-12-05, Hernán): realizar capacidades reutilizables tan pronto como estén listas para uso, inicialmente como pre-release; no diferir su realización hasta disponer de evidencia suficiente para una publicación estable.
