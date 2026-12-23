# 2026-12-23 — Lifecycle Navigator preview.1 (#18)

## Cambios realizados

Incorporación de `vslices-lifecycle-navigator` al catálogo como capacidad atómica de orientación y mantenimiento de estado. Provee semántica de Method Orientation y cinco fases de Design, contrato de estado vigente y evolución independiente, CLI portable de biblioteca estándar, pruebas de continuidad y de interoperabilidad, metodología de evaluación e inventario de casos. Registro en marketplace y manifiesto propio `0.1.0-preview.1`.

## Dónde se aplicaron

- [Plugin](../plugins/vslices-lifecycle-navigator/plugin.json) y [Skill](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/SKILL.md).
- [Contrato preview](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/references/state-and-evolution.md), [semántica](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/references/lifecycle.md) y [casos](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/EVALUATION.md).
- [Marketplace](../.agents/plugins/marketplace.json), [README](../README.md), [CI](../.github/workflows/lifecycle-navigator.yml) y [prueba de interoperabilidad](../tests/test_lifecycle_interoperability.py).
- [Recorrido de evaluación Vitae](../evaluations/lifecycle-navigator/vitae-2026-12-23/README.md).

## Por qué se hicieron

[#18](https://github.com/vslices/agent-skills/issues/18) requiere recuperar, revisar y mantener una dimensión viva sin confundir Orientation de Method con fase de Design. [#20](https://github.com/vslices/agent-skills/issues/20) requiere separar estado y evolución como evidencia para documentación. El escenario Vitae tiene conocimiento propio y trabajo experimental pero no un MVP planificado; es incorrecto reiniciar comprensión o fabricar estado histórico por falta de un archivo.

## Cómo resuelven el problema

Estado portable por alcance con registros identificables, atribución y fuentes; no hay currentPhase ni transiciones lineales. La evolución combina anotaciones semánticas por registro con antes/después verificables, revisión/digest y recuperación; no-op mantiene revisión y produce evidencia propia. Lectura vigente no exige reproducir todas las evoluciones. El mecanismo usa revisión/digest esperado, lock cooperativo, escritura pendiente y recuperación explícita. Docs Standard consume la evolución como JSON genérico, no se invoca automáticamente. La semántica se recuperó de las fuentes de Design y Method referenciadas por #18; no se modifican canónicos, Docs Standard ni otras Skills.

Decisiones de realización para probar: ruta relativa por defecto .vslices/lifecycle.json solo cuando no hay convención y la raíz está autorizada; carpeta hermana de evoluciones identificables; alcance inmutable en preview; modelo de registros, glosa de cada cambio y conservación de las evoluciones. No se fija un esquema para Modality ni se introduce motor común. La protección de cierre exige suficiente evidencia de retrospectiva y recepción/respuesta a feedback para declarar closed; no convierte esos campos en un gate ni prueba cierre semántico.

## Riesgos reducidos

- Reiniciar Understanding, inventar iteraciones/decisiones, confundir un uso nuevo con cambio material o promover el conocimiento de un actor a acuerdo colectivo.
- Perder relación entre estado y evolución, aceptar escritura obsoleta, o ignorar una escritura parcial.
- Confundir CI con cierre de ciclo, feedback con aprobación, Orientation con fase o modalidad.
- Propagar cambios entre responsabilidades ajenas o perder procedencia documental.

## Riesgos aumentados o introducidos

- Registros y anotaciones pueden generar coste excesivo o granularidad inadecuada; evaluar proporcionalidad en usos reales.
- La carpeta de evoluciones crece; no imponer retención física universal ni borrar fuentes citadas. Lectura coteja máximas revisiones, no auditoría integral de historia.
- Lock cooperativo y pending requieren atención tras interrupción; no hay transacción multiarchivo ni garantía de durabilidad ante pérdida eléctrica/escritor externo.
- El validador no garantiza clasificación, verdad, suficiencia ni aprobación de las fuentes; no debe reemplazar criterio por campos.
- El alcance no se puede migrar automáticamente y la reconstrucción requiere historia completa o fuentes suficientes.

## Estado y verificación

13 pruebas unitarias y 3 pruebas de interoperabilidad/distribución y salidas experimentales pasaron localmente en Python 3.12. Validación estructural de SKILL.md con quick_validate correcta. Consumo genérico por el mecanismo real de procedencia de Docs Standard: resolución exacta y rechazo de una instantánea alterada. Se incluyó CI para repetir las pruebas.

Recorrido manual de Vitae con fuentes reales y procesos independientes de CLI (no agentes independientes): inicialización, revisión, no-op y replay congruente. Se conserva como evidencia experimental, no estado de producto. Pendientes de evaluación: desempeño conductual con/sin Skill, instalación efectiva, nueva sesión de agente, documento generado por Docs Standard, contraste Serviu y revisión del contrato. No cerrar #18/#20 por existir esta realización.

---

## Ampliación preview.2 — LC-01 a LC-07

**Motivación:** aplicar la [matriz de operaciones deterministas](https://github.com/vslices/agent-skills/blob/main/docs/skill-development-procedure.md) (#20, PR #21) al navegador para reservar inferencia al conocimiento, interpretación, atribución, juicio y decisión. Aprobación de implementación conjunta en esta conversación, no resolución normativa del ciclo de vida.

| Bloque | Realización | Matriz |
| --- | --- | --- |
| LC-01 | Plantillas e init explícito, defaults no semánticos, IDs generados reproducibles por base/plan | D01–D03, D09 |
| LC-02 | add/update/remove con edición anidada explícita, candidato, anotaciones y evolución derivados, preview compacto | D04–D06, D33 |
| LC-03 | summary/query/get/references/history/changes, filtros y páginas, conteos y tokens de instantánea | D10–D17 |
| LC-04 | diagnose, diagnósticos agregados, duplicados exactos, impactos de aristas explícitas | D19–D24, D27–D29 |
| LC-05 | auditoría integral de cadena retenida, replay/restore desordenados y restore-local; se conserva mecanismo pending | D30–D39 |
| LC-06 | inventario y binding explícito de fuentes locales, digest y puntero/valor exacto | D25–D26 |
| LC-07 | regresión del contrato, CLI, interoperabilidad y reducción de entrada/salida | D43–D46 (medición de volumen; no benchmark de modelo) |

Puntos de entrada y referencias operativas: [Skill](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/SKILL.md), [operaciones deterministas](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/references/deterministic-operations.md), [mecanismos](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/scripts/lifecycle_tools.py), [regresiones](../plugins/vslices-lifecycle-navigator/skills/vslices-lifecycle-navigator/scripts/test_lifecycle_tools.py). El plugin sube a `0.1.0-preview.2`; estado y evolución conservan schemaVersion 0.1.0. Los comandos de candidato completo se conservan. No se cambian otros plugins ni JSON del recorrido Vitae.

### Evidencia

29 pruebas unitarias (13 anteriores + 16 nuevas) y 4 de integración (3 anteriores + 1 nueva), Python 3.12. La transición histórica Vitae revisión 1→2 reproducida con operaciones explícitas de actualización/append mantiene exactamente el estado, delta y anotaciones; igualando useId y recordedAt reproduce el evento original. Persistencia probada únicamente sobre una copia temporal. Auditoría de los tres eventos originales congruente con revisión 2 y digest `8bde7507fc70ce80bf73a15434a45b8273c38d20b3cb87f6355fd17e5d762791`. Prueba de procedencia de Docs Standard sigue operativa.

| Medición (JSON canonicalizado, bytes UTF-8) | Candidato completo | Operaciones |
| --- | ---: | ---: |
| Input de edición (candidato+notes vs plan) | 8299 | 5328 |
| Preview (estado+evolución vs compacto) | 15894 | 1275 |

35,8% menos bytes de input, 92,0% menos bytes de preview en **ese caso**. No se midieron tokens, latencia del modelo, correcciones de agente ni precio de inferencia. La igualdad del resultado no implica igualdad de actuación semántica. Prueba repetible: `python tests/test_lifecycle_interoperability.py -v`.

### Decisiones y límites añadidos

Una operación por registro, varios edits explícitos por operación; sin merge profundo inferido, cascadas, elección automática de estado, fase, autoridad o modalidad. IDs derivados para add sin ID y hash de plan revisado; no se introduce tercer resultado persistente. El script lee internamente todo el estado para verificar integridad y calcula proyecciones para el agente; la lectura normal sigue sin replay de historia integral. Auditoría de cadena y detección de forks/huecos no demuestran que todos los no-ops históricos se retuvieron. Los diagnósticos agregan el primer error de contrato por registro y comprobaciones independientes, no todos los fallos internos. Vinculación local de fuentes explícita: sin red ni inferencia de locators; no acredita revisión real sin un hash/valor esperado, ni la verdad de la afirmación. No implementar caché, migración o motor compartido hasta observar presión.

Validación conductual independiente, consumo documental completo, disponibilidad instalada y Serviu siguen oportunidades de investigación; por decisión de Hernán no son bloqueos para distribuir un preview de uso interno.
