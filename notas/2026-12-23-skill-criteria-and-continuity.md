# 2026-12-23 — Características y garantías de VSlices Agent Skills (#20)

**Estado:** primer incremento documental en revisión. Contraste de diseño, no evaluación conductual. 
**Base:** main de agent-skills, commit [c256242](https://github.com/vslices/agent-skills/tree/c25624291778c83e2b7242a07838db9c99f9a453), y alcance del [issue #20](https://github.com/vslices/agent-skills/issues/20).

## Cambios realizados

Actualización del procedimiento operativo de construcción del 29-10-2026: características comunes de comportamiento; estructura de distribución actual; elementos opcionales; garantías condicionales de artefactos, dependencias, estado persistente y transferencia documental; evaluación y revisión. Se conserva el ciclo y los casos de regresión históricos de arquitectura, ahora sujetos a los contratos vigentes.

El patrón estado–evolución se aplica inicialmente a Lifecycle y Modality con dos resultados JSON por uso. Se consulta primero el estado actual, se lo mantiene vigente y se entrega separadamente evidencia de evolución a Docs Standard. No se fijan esquemas ni se migran las Skills existentes.

## Dónde se aplicaron

- [docs/skill-development-procedure.md](../docs/skill-development-procedure.md)
- Esta nota y su entrada en [notas/README.md](README.md).

No se modificaron Skills distribuidas, manifests, versiones ni mecanismos ejecutables.

## Por qué se hicieron

El procedimiento anterior se refería a Solution Architecture y Capability Architecture, que ya no son el catálogo activo. Usaba una estructura de referencias ilustrativa que no reflejaba todas las realizaciones actuales. #17 explora composición de capacidades y agentes, mientras #18/#19 requieren continuidad de dimensiones vivas. La normalización tiene que preservar responsabilidades atómicas y no convertir diferencias de implementación en requisitos universales.

### Contraste con las once Skills existentes

Se inspeccionaron las once entradas `SKILL.md`, el inventario del marketplace (10 plugins), presencia de metadatos `agents/openai.yaml` y recursos pertinentes de contratos de contexto, persistencia, correspondencias y entradas documentales. Esta matriz registra indicios concretos de diseño, no declara conformidad completa con el nuevo procedimiento.

| Skill (entrada inspeccionada) | Responsabilidad y salida | Evidencia de distinción |
| --- | --- | --- |
| [vslices-architecture-guide](../plugins/vslices-architecture-guide/skills/vslices-architecture-guide/SKILL.md) | Orientación de arquitectura interparticipantes; criterio aplicable | Ownership, contratos y pruebas, sin estado propio prescrito; no imponer distribución. |
| [vslices-development-guide](../plugins/vslices-development-guide/skills/vslices-development-guide/SKILL.md) | Orientación de desarrollo interno; criterio y recursos comunes | Separa Spaces/Work/Grounding/Hosting, verificación y dependencias de disponibilidad. |
| [vslices-spaces-development](../plugins/vslices-spaces-development/skills/vslices-spaces-development/SKILL.md) | Realización de Spaces; código, acompañantes y feedback | Entrada directa suficiente o grilla; correspondencias por archivo e incremento con hallazgos. |
| [vslices-feature-development](../plugins/vslices-feature-development/skills/vslices-feature-development/SKILL.md) | Realización de Features; código, acompañantes y feedback | Contrato nominal, Algebra mínimo; recurso compartido y pruebas por comportamiento. |
| [vslices-capability-development](../plugins/vslices-capability-development/skills/vslices-capability-development/SKILL.md) | Realización de capacidades; contratos/proveedores, acompañantes y feedback | Distingue garantía de disponibilidad; no documentar desde desarrollo. |
| [language-ext-development](../plugins/vslices-development-guide/skills/language-ext-development/SKILL.md) | Orientación LanguageExt; criterio técnico aplicable | Consulta de versión/API efectiva; segunda Skill del plugin Development Guide, no exige estado propio. |
| [vslices-work-semantics-modeling](../plugins/vslices-work-semantics-modeling/skills/vslices-work-semantics-modeling/SKILL.md) | Modelado de trabajo; contexto JSON incremental | Identidad, interpretaciones, revisiones, fuentes y eventos; no exige modelado de software. |
| [vslices-system-realizations-modeling](../plugins/vslices-system-realizations-modeling/skills/vslices-system-realizations-modeling/SKILL.md) | Modelado de realizaciones; contexto JSON incremental y grillas | Separa realizaciones propuestas de autoridad organizacional; no exige WSM previo. |
| [vslices-knowledge-reader](../plugins/vslices-knowledge-reader/skills/vslices-knowledge-reader/SKILL.md) | Recuperación de conocimiento; consultas y procedencia | Solo lectura del conocimiento, caché derivada; no exige ejecutar Skills de origen. |
| [vslices-semantic-pressure](../plugins/vslices-semantic-pressure/skills/vslices-semantic-pressure/SKILL.md) | Desarrollo incremental de conocimiento; contexto JSON | Preguntas, respuestas, transiciones, revisiones, aprobación y diagnóstico; no ejecuta Docs Standard. |
| [vslices-docs-standard](../plugins/vslices-docs-standard/skills/vslices-docs-standard/SKILL.md) | Organización documental; Documents/Nexus/Paths JSON y proyecciones | Instancias revisables autocontenidas, citas exactas, historial externo y separación de descubrimiento. |

### Recursos que sustentan el contraste

- [Contrato de correspondencias](../plugins/vslices-development-guide/skills/vslices-development-guide/references/realization-metadata.md): artefactos de desarrollo y reporte independiente; no equivalencia semántica por hash; dependencia de disponibilidad.
- [Contexto de Semantic Pressure](../plugins/vslices-semantic-pressure/skills/vslices-semantic-pressure/references/context-contract.md) y [contexto de System Realizations](../plugins/vslices-system-realizations-modeling/skills/vslices-system-realizations-modeling/references/context-contract.md): identidad estable, revisión esperada y eventos; no trasladar sus máquinas de estado a los navegadores.
- [Persistencia Docs Standard](../plugins/vslices-docs-standard/skills/vslices-docs-standard/references/persistence.md): identidad independiente de ruta, revisión solo por cambio de contenido y trayectoria Git; diferente del historial interno de contextos.
- [Entradas documentales](../plugins/vslices-docs-standard/skills/vslices-docs-standard/references/model-inputs.md): admite JSON genérico y referencias exactas de revisiones, sin modificar modelos fuente. Esto hace plausible la transferencia de evolución, pero no acredita soporte específico ni fidelidad de los navegadores aún no implementados.

## Cómo resuelven el problema

Separar garantías comunes de mecanismos condicionales permite orientar Skills nuevas sin uniformar los existentes. La continuidad de una dimensión viva exige estado recuperable y actualización más una representación de su evolución cuando su consumidor es Docs Standard. Las dos responsabilidades quedan separadas: recuperar estado vigente frente a reconstruir y documentar lo ocurrido. La autoridad sobre Lifecycle (Design y Orientation de Method) y Modality (Design, selección/cambio de Method) sigue en las fuentes propietarias.

## Riesgos reducidos

- Convertir una forma de archivo, persistencia, máquina de estados o pipeline en requisito general.
- Confundir contexto, estado vigente, evidencia histórica, estado de verificación y decisión.
- Perder atribución o continuidad al reiniciar una actividad o reemplazar estado con una síntesis.
- Inferir calidad semántica de validadores estructurales o disponibilidad en un catálogo.
- Introducir dependencias de ejecución y duplicar lectores, validadores o conocimiento.

## Riesgos aumentados o introducidos

- Interpretar la lista común como plantilla ceremonial: evaluar por comportamiento proporcional, no número de secciones.
- Duplicar conocimiento o dejar dos JSON inconsistentes: separar semánticamente ambos resultados y comprobar su correspondencia; el mecanismo queda por validar.
- Coste de conservar revisiones, procedencia y pruebas en sesiones/entornos distintos; limitar al alcance material y evitar mecanismos generales anticipados.
- Confundir preview experimental con norma de Method o Design; conservar fuentes y estado de evaluación explícitos.

## Estado y verificación

- Contraste documental de las once entradas y recursos seleccionados; no auditoría exhaustiva de scripts, tests ni paridad de instalaciones.
- El procedimiento propone criterios comprobables. No se ejecutó todavía ningún experimento conductual de #18/#19 ni de consumo documental de su evolución.
- Queda pendiente definir contratos concretos y evaluar los casos del procedimiento sobre Vitae y después Serviu; revisar el procedimiento con la evidencia. No cerrar #20 por existir esta primera revisión.
