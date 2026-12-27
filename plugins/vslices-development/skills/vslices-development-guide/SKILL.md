---
name: vslices-development-guide
description: >-
  Comprender y aplicar la organización interna del desarrollo con VSlices Framework: Spaces, Work, Grounding, Hosting, módulos, dependencias, namespaces, proyectos y pruebas por responsabilidad. Usar al organizar o revisar código de un participante VSlices, elegir ubicaciones de implementación o ensamblar realizaciones; no sustituir el modelado semántico ni los contratos de desarrollo especializado.
---

# VSlices Development Guide

Version: `0.1.0-preview.3`

## Autoridad y alcance

Consultar [Framework conceptual](https://github.com/the-alive-lab/vslices/blob/main/products/framework/README.md), la [realización .NET](https://github.com/vslices/framework) y los contratos/versiones del consumidor. Framework posee sus conceptos; Language Specification articula su expresión sin transferir esa autoridad. No confundir concepto, forma de lenguaje, ley estructural y comportamiento verificado. La correspondencia exacta Framework–Language Specification sigue abierta.

Esta guía organiza el desarrollo interno de un participante. Para distribuir responsabilidades entre Services, Products y Composition, consultar vslices-architecture-guide. Para definir significado o diseñar una realización nueva, usar el modelado pertinente cuando aporte valor; no exigir ejecutar otras skills como fases.

## Superficies internas

- **Spaces:** organiza definiciones de Spaces, sus Points admisibles, estructura, identidad cuando corresponde, reglas y transformaciones de significado. No es un Space superior ni un agregado DDD. Una función pura de elegibilidad o transición puede ser parte del Space si su autoridad le pertenece; no obtiene hechos externos dentro de una transformación pura.
- **Work:** organiza Features identificables (intención, entrada, salida y promesa de resultado), composición y capacidades requeridas, incluyendo acceso y formas de exposición/activación. Una consulta es Feature aunque delegue una única lectura. Coordinar la operación y obtener hechos antes de aplicar reglas puras; preservar admisibilidad del Space. No confundir Feature con método, endpoint, transacción, todo Work o Flow.
- **Grounding:** realiza las capacidades de Work, mediante mecanismos concretos sujetos a condiciones y garantías. No adquiere autoridad para redefinir reglas de Spaces o intención de Features. Una Feature pura puede no necesitar Grounding. Capacidad disponible no equivale a garantía satisfecha: no inferir aislamiento, durabilidad o atomicidad por SQL, por IO o por una secuencia.
- **Hosting:** selecciona, ensambla, configura y activa realizaciones en un entorno concreto, incluidos runtime y ciclo de vida. No es solo EntryPoints ni Composition. Work define qué exposición/activación necesita; Grounding realiza sus mecanismos; Hosting los conecta. Endpoint, TimedTask, REST/CLI/gRPC son vocabulario o ejemplos candidatos; no afirmar contratos/proveedores universales cerrados.
- **Views**, cuando esté justificada por la experiencia del Product, presenta y adapta interacción; no adquiere reglas autoritativas, consultas de base de datos ni ejecución de Work por presentar sus resultados.

Estas son responsabilidades compatibles, no aliases de Domain/Application/Infrastructure ni taxonomía física exhaustiva.

## Organización de desarrollo

- Comprender desde propósito y trabajo hacia Features y Spaces; profundizar desde significados y admisibilidad hacia comportamiento y realizaciones. Iterar en ambas direcciones; no exigir construir todos los Spaces primero ni crear proyectos vacíos.
- Organizar módulos por cohesión de significado y responsabilidad, no por homónimos o por tecnología accidental. Los nombres de proyecto y namespace facilitan navegación pero no demuestran pertenencia. Distinguir dependencias de código de dirección de ejecución.
- Work consume Spaces; Grounding implementa contratos requeridos por Work; Hosting conecta realizaciones. Evitar dependencia de Space puro a Work, Hosting o adquisición externa; no usar una dependencia de implementación como dueño semántico. No convertir esta orientación en matriz universal de ProjectReference independiente del caso.
- En la realización Work actual, exponer el mínimo algebraico requerido por cada Feature y componer módulos explícitamente; no usar una bolsa de dependencias, Repository o intérprete Free por analogía. No exigir un trait de proveedor genérico retirado por Framework. Para APIs y leyes vigentes consultar las skills especializadas y la versión instalada.
- Si se considera compartir Spaces, comprobar identidad semántica, admisibilidad y ownership explícito; distinguir referencia a un concepto externo de propiedad del concepto, representación coherente de preferencias de cultura/formato. No extraer Shared.Spaces por igualdad de nombres.
- La separación física y el despliegue son decisiones distintas. En Serviu, consultar [organización y casos de consumidor](references/organization.md) antes de mover archivos o nombres.

## Recursos comunes de continuidad de desarrollo

Spaces, Feature y Capability Development comparten el [contrato de correspondencias y retroalimentación](references/realization-metadata.md) y el validador `scripts/realization_metadata.py`. Proveer estos recursos a las tres skills desde esta ubicación única; no es necesario activar la guía como fase. Knowledge Reader es dependencia explícita de disponibilidad para desarrollo; invocarlo cuando falte recuperación, no cuando ya se dispone de una entrada documental completa o una especificación directa suficiente. Docs Standard documenta hallazgos en una acción separada. No evaluar corrección semántica por hash ni crear un lector paralelo.

## Verificación según responsabilidad

- Spaces: leyes estructurales aplicables y testigos positivos/negativos de construcción, igualdad, admisibilidad y evolución.
- Work: leyes estructurales aplicables, Request/Response, comportamiento, composición, errores, ausencia y efectos con capacidades controladas.
- Grounding: contratos de capacidades, mapeos y garantías con proveedores reales o controlados según el alcance; no atribuir durabilidad a memoria o atomicidad a una secuencia.
- Hosting: ensamblaje, configuración, DI, permisos, disponibilidad, ciclo de vida y rutas/activación cuando correspondan. Views: interacción, navegación, representación y feedback.
- Para compatibilidad interparticipantes, contratos versionados y E2E de solución, acudir a Architecture Guide. Local verde no demuestra integración.

Consultar [realización y fuentes](references/framework-realization.md) al elegir mecanismos; comprobar las APIs efectivamente instaladas. Para implementar, usar vslices-spaces-development, vslices-feature-development o vslices-capability-development en su ámbito. No duplicar aquí sus contratos de realización. Si la documentación disponible es suficiente para la tarea, usarla directamente; no exigir una cadena de modelado, documentación y lectura. Si una realización revela una contradicción del significado, comunicarla y conservar la autoridad para revisarla antes de modificarlo.

Registrar lo realizado, revisiones, pruebas ejecutadas y límites; explicar beneficio, costo y evidencia de decisiones materiales.
