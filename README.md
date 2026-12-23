# VSlices Agent Skills

Espacio para desarrollar, distribuir y evaluar capacidades reutilizables de agentes que trabajan con VSlices. Abarca el desarrollo y la continuidad del conocimiento, el modelado, la orientación arquitectónica y técnica, y la realización y verificación de software. Las capacidades de conocimiento no están limitadas al dominio del software.

El repositorio conserva su carácter de investigación y evolución: la disponibilidad de una Skill no demuestra su suficiencia ni la validación integral de su uso.

## Guías de arquitectura y desarrollo (preview)

| Skill | Responsabilidad |
| --- | --- |
| [VSlices Architecture Guide](plugins/vslices-development/skills/vslices-architecture-guide/SKILL.md) | Service, Product, Composition, ownership, contratos, despliegue y verificación transversal. Sustituye Solution Architecture. |
| [VSlices Development Guide](plugins/vslices-development/skills/vslices-development-guide/SKILL.md) | Spaces, Work, Grounding, Hosting, organización interna y pruebas por responsabilidad. |

Capability Architecture fue retirada de la superficie activa; consultar [registro de retiro DI-12](docs/development-integration-di-12.md) y su snapshot histórico. Son dimensiones complementarias, invocables por separado. Consultar [reconciliación DI-01–03](docs/development-integration-di-01-03.md). La integración semántica de las skills de desarrollo y su instalación efectiva se verifican por incrementos DI-09–14.


## Skills especializadas de desarrollo (preview)

| Skill | Responsabilidad |
| --- | --- |
| [Spaces Development](plugins/vslices-development/skills/vslices-spaces-development/SKILL.md) | Realizar definiciones semánticas e invariantes de Spaces. |
| [Feature Development](plugins/vslices-development/skills/vslices-feature-development/SKILL.md) | Realizar operaciones de Work, Request/Response y Algebra mínimo. |
| [Capability Development](plugins/vslices-development/skills/vslices-capability-development/SKILL.md) | Realizar contratos ejecutables y proveedores, verificar garantías de implementación. |

[LanguageExt Development](plugins/vslices-development/skills/language-ext-development/SKILL.md) se distribuye dentro del plugin `vslices-development`. Consultarla según necesidad para APIs y composición funcional; no sustituye los contratos de VSlices.

Las tres dependen de la **disponibilidad** de Knowledge Reader y de los recursos comunes de Development Guide ([contrato de correspondencias](plugins/vslices-development/skills/vslices-development-guide/references/realization-metadata.md), [validador](plugins/vslices-development/skills/vslices-development-guide/scripts/realization_metadata.py)). Instalar/distribuir los recursos conjuntamente cuando se necesite esa suite. No es una secuencia obligatoria: las entradas documentales ya recuperadas y las especificaciones directas siguen siendo válidas. Los manifiestos registran los plugins; no se afirma resolución automática de dependencias. La disponibilidad de las 11 Skills se comprobó en una sesión de ChatGPT el 22-12-2026; esto no acredita por sí solo la ejecución integral ni la equivalencia exacta de versiones. Desarrollo entrega metadatos por archivo y hallazgos; Docs Standard documenta en una acción separada.

## Propósito

Las Skills permiten a los agentes desarrollar, recuperar y organizar conocimiento, comprender y modelar problemas y realizaciones, aplicar criterios y realizar y verificar soluciones dentro de responsabilidades delimitadas. Deben facilitar la comprensión de qué decisiones existen, por qué existen, qué beneficios buscan, qué costos introducen, dónde está la autoridad y cómo actuar ante casos no previstos. No son órdenes descontextualizadas ni reemplazos de la evidencia.

La autoridad sobre hechos, significado y decisiones permanece en sus fuentes y responsables humanos u organizacionales. Los agentes pueden investigar, proponer, realizar y revisar dentro de su ámbito autorizado, sin declarar decisiones nuevas como aprobadas ni atribuirse verificaciones no ejecutadas.

## Evolución en exploración

El [issue #17](https://github.com/vslices/agent-skills/issues/17) registra la exploración de Skills de responsabilidad individual, Skills derivadoras que orienten la selección y composición de capacidades, y definiciones de agentes a partir de roles y responsabilidades. Los pipelines se estudian como recorridos orientativos según escenarios reales, no como secuencias obligatorias. Esta dirección está en exploración; no implica que las Skills derivadoras, los roles o los agentes estén ya definidos o implementados.

## Orientación de la participación (preview)

[Participation Guide](plugins/vslices-participation/skills/vslices-participation-guide/SKILL.md) proporciona criterios situados de roles, autoridad, autonomía, capacidades, actuación y colaboración. No mantiene estado propio ni sustituye Participation Navigator (#24, preview). Procedencia y evaluación: #26.

## Navegadores de continuidad (preview)

| Skill | Responsabilidad |
| --- | --- |
| [Lifecycle Navigator](plugins/vslices-participation/skills/vslices-lifecycle-navigator/SKILL.md) | Orientar participación responsable respecto de Orientation (Method) y las cinco fases (Design); mantener JSON vigente y evolución JSON independiente por uso, con edición incremental, consultas, diagnóstico y auditoría. |
| [Modality Navigator](plugins/vslices-participation/skills/vslices-modality-navigator/SKILL.md) | Explicar las modalidades de Design y orientar su selección/mantenimiento/cambio por Method; conservar estado y evolución independientes, con edición incremental y auditoría. |
| [Participation Navigator](plugins/vslices-participation/skills/vslices-participation-navigator/SKILL.md) | Recuperar y mantener continuidad de esfuerzos, participaciones y contribuciones; estado y evolución reconstruibles, descubrimiento y navegación distribuida con procedencia. |

Lifecycle no selecciona modalidad; Modality no administra fases ni iteraciones. Los navegadores conservan estados independientes y pueden referenciar evidencia ajena sin obligar sincronización ni pipeline. Participation mantiene continuidad operacional situada, no determina modalidad ni fase. Sus evoluciones son evidencia para Docs Standard en una acción separada. Contratos preview: [#18](https://github.com/vslices/agent-skills/issues/18), [#19](https://github.com/vslices/agent-skills/issues/19); Participation: [#24](https://github.com/vslices/agent-skills/issues/24); normalización: [#20](https://github.com/vslices/agent-skills/issues/20).

## Modelado especializado y recuperación de conocimiento

| Skill | Responsabilidad |
| --- | --- |
| [Work Semantics Modeling](plugins/vslices-modeling/skills/vslices-work-semantics-modeling/SKILL.md) | Comprender trabajo organizacional: actores, perfiles, cadenas, procesos, flujos y relaciones de participación. |
| [System Realizations Modeling](plugins/vslices-modeling/skills/vslices-system-realizations-modeling/SKILL.md) | Modelar realizaciones de software: Spaces, Features, Capabilities y organización semántica, secuencial y arquitectónica. |
| [Knowledge Reader](plugins/vslices-knowledge/skills/vslices-knowledge-reader/SKILL.md) | Recuperar y navegar conocimiento documental, grillas y procedencia sin modificarlo. |

Las capacidades de modelado son complementarias e independientes; pueden consumir evidencia de otras Skills sin exigir su ejecución previa.

## Conocimiento incremental y continuidad documental

[Semantic Pressure](plugins/vslices-knowledge/skills/vslices-semantic-pressure/SKILL.md) y [Docs Standard](plugins/vslices-knowledge/skills/vslices-docs-standard/SKILL.md) son **capacidades atómicas** con responsabilidades diferentes y complementarias:

- **Semantic Pressure desarrolla conocimiento** mediante exploración orientada. Su contexto incremental conserva preguntas, alternativas, determinaciones, revisiones, razones y procedencia, incluida la atribución a quienes sostienen o aprueban afirmaciones. Una posición revisada no elimina el conocimiento histórico de que se sostuvo ni el motivo de su revisión.
- **Docs Standard conserva el conocimiento documental vigente** mediante Documents, Nexus, Continuity Paths y relaciones semánticas. Esa representación es la **fuente primaria de consulta del conocimiento actual para agentes y personas**: debe ser comprensible sin reconstruir íntegramente la exploración que la alimentó.
- Los resultados de Semantic Pressure son **materia prima para incrementos documentales**, no la base de lectura ordinaria del estado actual. Las fuentes y sus responsables conservan autoridad sobre los hechos y decisiones que respaldan; el hecho de documentar una interpretación no la convierte automáticamente en verdad o decisión aprobada.
- **Semantic Pressure también puede leer Docs Standard** como conocimiento de partida para una exploración posterior. Docs Standard puede incorporar conocimiento de Semantic Pressure o de otras fuentes, sin depender de ejecutar ese skill.

La distinción es entre **trayectoria acumulativa** y **estado documental revisable**. Se puede revisar una interpretación vigente sin borrar sus antecedentes: lo anterior permanece como conocimiento sobre la evolución de nuestras posiciones. «Append-only» describe aquí esa conservación semántica de la trayectoria; **no impone un mecanismo físico particular de almacenamiento** ni implica que cualquier propuesta pase automáticamente al conocimiento vigente.

La futura composición entre exploración y documentación podrá coordinar ambas capacidades, pero no cambia sus responsabilidades individuales. Las relaciones entre documentos permitirán reconocer candidatos de influencia, revisión e impacto; no constituyen por sí solas prueba de causalidad ni autorizan propagaciones automáticas.

## Procedimiento de construcción

Consultar [procedimiento de desarrollo y evaluación](docs/skill-development-procedure.md). La prioridad es **cobertura semántica probada**, no longitud documental.

## Autoridad conceptual y enrutamiento

La identidad conceptual de Framework y Language Specification se recupera primero desde [the-alive-lab/vslices](https://github.com/the-alive-lab/vslices), que funciona también como **router** hacia [Framework](https://github.com/the-alive-lab/vslices/blob/main/products/framework/README.md), [Language Specification](https://github.com/the-alive-lab/vslices/blob/main/products/lang-specification/README.md) y las superficies especializadas. Las Skills transmiten criterios y facilitan su aplicación; **no son fuentes normativas competidoras**. La terminología operacional vigente es **Composition** (antes Nexo/Nexus); no confundirla con Nexus documental de Docs Standard.

## Fuentes actuales y autoridad

- [Landing Product: responsabilidades](https://github.com/atom-dev-serviu/landing-product/blob/main/RESPONSIBILITIES.md)
- [Account Service: responsabilidades](https://github.com/atom-dev-serviu/account-service/blob/main/RESPONSIBILITIES.md)
- [Identity Service: responsabilidades](https://github.com/atom-dev-serviu/identity-service/blob/main/RESPONSIBILITIES.md)
- [Landing Composition: responsabilidades](https://github.com/atom-dev-serviu/landing-composition/blob/main/RESPONSIBILITIES.md)
- [VSlices Framework](https://github.com/vslices/framework) — estudiar las superficies canónicas de Spaces / Work / Grounding antes de redactar su Skill como normativa.

Los contratos específicos de un repositorio conservan sus responsabilidades concretas. Las Skills no deben copiar todo su contenido; deben orientarse a consultarlos y explicar cómo interpretar los casos reales.

## Registro de cambios

Las mejoras de las Skills y su justificación se registran en [notas/](notas/README.md). Cada nota describe ubicación, motivo, mecanismo de resolución y riesgos reducidos y aumentados; no debe confundir una propuesta con una validación ejecutada.

## Antecedente histórico: primera realización de continuidad documental

- [`vslices-docs-standard`](plugins/vslices-knowledge/skills/vslices-docs-standard/SKILL.md) conserva conocimiento y carencias desde una continuidad seleccionada explícitamente. La v1 soporta `domain-context`, incorpora la definición del recorrido y de Capability Nexus, y utiliza solo las preguntas base de ocho Documents recomendados.
- Las recomendaciones de Documents/Nexus son opcionales. Los tags agrupan temas; las relaciones directas expresan vínculos justificados entre artefactos para facilitar futuras revisiones de impacto. Su convención Markdown es provisional, no un nuevo contrato normativo de Tooling.
- Es una capacidad independiente de Semantic Pressure. La generación autónoma de nuevos Continuity Paths se ha diferido al [issue #4](https://github.com/vslices/agent-skills/issues/4). La evaluación con agentes reales figuraba pendiente en esta primera realización; no extrapolar ese estado histórico al catálogo actual.

## Estado

**23-12-2026 — reorganización:** cuatro plugins de distribución (`vslices-participation`, `vslices-knowledge`, `vslices-modeling`, `vslices-development`), 14 Skills existentes; Participation Navigator permanece en diseño. La instalación de los nuevos identificadores debe verificarse en el host.

**23-12-2026 — Participation Navigator:** realización preview de #24; 15 skills en cuatro plugins. La evaluación de host y longitudinal permanece pendiente.

**23-12-2026:** Participation Guide preview.1 incorpora criterios derivados de 67 respuestas de Semantic Pressure; catálogo fuente de 13 plugins y 14 Skills. Evaluación conductual pendiente.

**23-12-2026:** Lifecycle Navigator preview.2 y Modality Navigator preview.1 incorporan continuidad y operaciones deterministas; el catálogo fuente contiene 12 plugins y 13 Skills. Pendiente comprobación de disponibilidad instalada y evaluación conductual de los navegadores.

**22-12-2026:** el marketplace contenía 10 plugins y 11 Skills (LanguageExt Development se distribuye dentro de Development Guide). Las 11 fueron descubiertas en el catálogo de Skills de una sesión de ChatGPT y se consultaron sus instrucciones principales. Esto acredita disponibilidad en esa sesión, no validación integral, paridad exacta con main ni disponibilidad en todos los entornos. Los pipelines, roles y agentes permanecen en exploración (#17).

**Antecedente — 30-10-2026:** primeros borradores de ambas Skills publicados con referencias y casos de evaluación. **No instaladas ni evaluadas todavía con agentes reales**. Spaces, Work y Grounding pertenecen conceptualmente a VSlices Framework; Language Specification articula su expresión en el lenguaje sin asumir ownership. No adoptar como norma definitiva los nombres de las dimensiones sin contrastarlos con el vocabulario canónico.

## VSlices Marketplace

Importar https://github.com/vslices/agent-skills desde la consola de administración de ChatGPT, rama main, Path vacío. Revisar las políticas de instalación. Las fuentes de las skills distribuidas viven en `plugins/<plugin>/skills/<skill>/`; editar allí, no duplicar. Incrementar la versión del manifiesto cuando cambie el contenido distribuido. El catálogo se encuentra en main. Las guías y capacidades especializadas conservan su carácter preview donde se indica. Consultar los registros DI-09–14 para la trayectoria de integración y sus evidencias; la comprobación de disponibilidad del 22-12-2026 no sustituye esas verificaciones.
