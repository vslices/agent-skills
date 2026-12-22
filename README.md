# VSlices Agent Skills

Espacio para desarrollar y evaluar capacidades reutilizables de agentes que trabajan con VSlices. Este repositorio parte como **espacio de investigación y preparación**; no presupone que las Skills descritas ya estén implementadas, validadas o instaladas.

## Guías de arquitectura y desarrollo (preview)

| Skill | Responsabilidad |
| --- | --- |
| [VSlices Architecture Guide](plugins/vslices-architecture-guide/skills/vslices-architecture-guide/SKILL.md) | Service, Product, Composition, ownership, contratos, despliegue y verificación transversal. Sustituye Solution Architecture. |
| [VSlices Development Guide](plugins/vslices-development-guide/skills/vslices-development-guide/SKILL.md) | Spaces, Work, Grounding, Hosting, organización interna y pruebas por responsabilidad. |

Capability Architecture fue retirada de la superficie activa; consultar [registro de retiro DI-12](docs/development-integration-di-12.md) y su snapshot histórico. Son dimensiones complementarias, invocables por separado. Consultar [reconciliación DI-01–03](docs/development-integration-di-01-03.md). La integración semántica de las skills de desarrollo y su instalación efectiva se verifican por incrementos DI-09–14.


## Skills especializadas de desarrollo (preview)

| Skill | Responsabilidad |
| --- | --- |
| [Spaces Development](plugins/vslices-spaces-development/skills/vslices-spaces-development/SKILL.md) | Realizar definiciones semánticas e invariantes de Spaces. |
| [Feature Development](plugins/vslices-feature-development/skills/vslices-feature-development/SKILL.md) | Realizar operaciones de Work, Request/Response y Algebra mínimo. |
| [Capability Development](plugins/vslices-capability-development/skills/vslices-capability-development/SKILL.md) | Realizar contratos ejecutables y proveedores, verificar garantías de implementación. |

[LanguageExt Development](plugins/vslices-development-guide/skills/language-ext-development/SKILL.md) se distribuye como segunda skill del plugin Development Guide. Consultarla según necesidad para APIs y composición funcional; no sustituye los contratos de VSlices.

Las tres dependen de la **disponibilidad** de Knowledge Reader y de los recursos comunes de Development Guide ([contrato de correspondencias](plugins/vslices-development-guide/skills/vslices-development-guide/references/realization-metadata.md), [validador](plugins/vslices-development-guide/skills/vslices-development-guide/scripts/realization_metadata.py)). Instalar/distribuir los recursos conjuntamente cuando se necesite esa suite. No es una secuencia obligatoria: las entradas documentales ya recuperadas y las especificaciones directas siguen siendo válidas. Los manifiestos registran los plugins; no se afirma resolución automática de dependencias ni instalación efectiva hasta DI-13. Desarrollo entrega metadatos por archivo y hallazgos; Docs Standard documenta en una acción separada.

## Propósito

Las Skills deben permitir a un agente nuevo comprender **qué decisión arquitectónica existe, por qué existe, qué beneficio busca, qué costo introduce, dónde está la autoridad y cómo actuar frente a un caso no previsto**. No deben convertirse en un conjunto de órdenes descontextualizadas ni en un reemplazo de la evidencia.

La responsabilidad de **definir o cambiar** la arquitectura sigue en sus responsables humanos/organizacionales; una Skill ayuda a comprenderla, aplicarla, detectar tensiones y proponer revisiones, sin declarar decisiones nuevas como aprobadas.

## Conocimiento incremental y continuidad documental

[Semantic Pressure](plugins/vslices-semantic-pressure/skills/vslices-semantic-pressure/SKILL.md) y [Docs Standard](plugins/vslices-docs-standard/skills/vslices-docs-standard/SKILL.md) son **capacidades atómicas** con responsabilidades diferentes y complementarias:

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

## Skill de continuidad documental (primera realización)

- [`vslices-docs-standard`](plugins/vslices-docs-standard/skills/vslices-docs-standard/SKILL.md) conserva conocimiento y carencias desde una continuidad seleccionada explícitamente. La v1 soporta `domain-context`, incorpora la definición del recorrido y de Capability Nexus, y utiliza solo las preguntas base de ocho Documents recomendados.
- Las recomendaciones de Documents/Nexus son opcionales. Los tags agrupan temas; las relaciones directas expresan vínculos justificados entre artefactos para facilitar futuras revisiones de impacto. Su convención Markdown es provisional, no un nuevo contrato normativo de Tooling.
- Es una capacidad independiente de Semantic Pressure. La generación autónoma de nuevos Continuity Paths se ha diferido al [issue #4](https://github.com/vslices/agent-skills/issues/4). La evaluación con agentes reales continúa pendiente.

## Estado

**30-10-2026:** primeros borradores de ambas Skills publicados con referencias y casos de evaluación. **No instaladas ni evaluadas todavía con agentes reales**. Spaces, Work y Grounding pertenecen conceptualmente a VSlices Framework; Language Specification articula su expresión en el lenguaje sin asumir ownership. No adoptar como norma definitiva los nombres de las dimensiones sin contrastarlos con el vocabulario canónico.

## VSlices Marketplace

Importar https://github.com/vslices/agent-skills desde la consola de administración de ChatGPT, rama main, Path vacío. Revisar las políticas de instalación. Las fuentes de las skills distribuidas viven en `plugins/<plugin>/skills/<skill>/`; editar allí, no duplicar. Incrementar la versión del manifiesto cuando cambie el contenido distribuido. Las nuevas guías están registradas como preview en la rama del PR #14; la instalación efectiva y la distribución integral se verifican en DI-13. Las referencias antiguas en repositorios consumidores se reconciliarán entonces.
