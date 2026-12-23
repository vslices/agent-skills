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
