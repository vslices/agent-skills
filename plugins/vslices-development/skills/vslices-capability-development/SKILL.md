---
name: vslices-capability-development
description: Implementar y revisar capacidades ejecutables de VSlices Framework (.NET), sus contratos de Work, proveedores de Grounding, consumo por Features y garantías comprobables de implementación. Usar al crear o modificar operaciones que obtienen hechos, persisten, consultan, generan identidades, observan tiempo o realizan efectos externos; elegir y verificar implementaciones sin redefinir significado de Spaces ni coordinación de Features.
---

# Desarrollo de capacidades

Version: `0.1.0-preview.2`

## Límite y autoridad

Realizar capacidades a partir de conocimiento disponible: qué operación necesita Work, con qué entradas, resultados, fallos, condiciones y garantías. La capacidad no es un proveedor, ni su disponibilidad acredita garantías. Work posee los contratos requeridos; Grounding implementa; Hosting configura, ensambla y activa. Spaces posee significado y admisibilidad; una Feature coordina comportamiento y solicita solo lo que necesita. No convertir estas responsabilidades en DDD ni imponer proyectos, repositorios genéricos o un proveedor por capacidad.

Consultar [Framework conceptual](https://github.com/the-alive-lab/vslices/blob/main/products/framework/README.md) y la versión realmente instalada de [Framework .NET](https://github.com/vslices/framework). Usar Architecture Guide al cruzar participantes, Development Guide para organización y Feature/Spaces Development para sus responsabilidades. No sustituir el modelo de realización ni diseñar extensiones de Framework en esta skill. No introducir mecanismos para formalizar garantías en tipos, traits, atributos o parámetros: conservarlas como obligaciones documentadas y comprobarlas en implementación.

## Conocimiento y correspondencias

Aceptar una especificación directa suficiente o una grilla documentada íntegra. Knowledge Reader (`vslices-knowledge-reader`) es una dependencia explícita de disponibilidad; invocarlo para recuperar o ampliar conocimiento cuando haga falta. Consultar [consumo de grillas](references/documented-realizations.md). Si la entrada ya contiene la evidencia pertinente, no repetir búsqueda. No iniciar obligatoriamente SRM/DS ni implementar otro lector. Ante falta de ámbito/lector, declarar límites y usar solo evidencia disponible.

Aplicar el contrato común **realization-metadata 1.0.0** de `vslices-development-guide`: leer `references/realization-metadata.md` y usar su único `scripts/realization_metadata.py`. Localizar recursos realmente disponibles; no copiar mecanismos ni exigir activar la guía como fase. Crear/actualizar un `<archivo>.meta.json` por archivo de realización afectado, con símbolos de contrato y proveedor, referencias exactas, interpretación utilizada y decisiones. Un archivo puede expresar varias correspondencias; no separar un proveedor o Algebra por metadatos. Emitir `development-feedback.json` con conocimiento no localizado, vacantes, incongruencias, decisiones o `findings: []`. No modificar conocimiento documental desde desarrollo. Revisar correspondencias cuando cambie código/documentación antes de renovar hashes; no dar por verificada semántica porque el validador no detecte cambios.

## Realizar

1. **Delimitar obligación.** Distinguir operación, necesidad, autoridad y alcance; identificar entradas/salidas semánticas, ausencia esperada frente a fallo, condiciones y garantías requeridas. No inferir firma o garantía por nombre, tecnología o tag. Registrar vacantes; detener solo una obligación indispensable no resoluble.
2. **Seleccionar contrato ejecutable.** Verificar paquete/código vigente y consumidores; reutilizar el átomo solamente si significa la misma operación. Si no coincide, declarar operación específica con tipos y efectos pertinentes para Work; no crear Repository, trait universal, ni interfaz independiente por rutina. Consultar [contratos y proveedores](references/contracts-and-providers.md) y `language-ext-development` para API LanguageExt efectiva. Un contrato de operación indivisible puede ser específico por significado; eso no formaliza una garantía en tipos.
3. **Realizar los proveedores.** Conservar significado de identificadores y Points, reglas de ausencia/fallo, mapeos, permisos, efectos diferidos y recursos del entorno. El mecanismo concreto debe cumplir obligaciones: una escritura en memoria no prueba persistencia, SQL no prueba atomicidad. No ocultar una excepción de IO como ausencia válida, seleccionar arbitrariamente un duplicado o introducir reglas de dominio en el adaptador. No imponer un proveedor falso a una Feature pura.
4. **Integrar el consumidor.** Cada Feature posee su interfaz Algebra mínima pública anidada según FM011 vigente; un Algebra concreto puede componer proveedores/contratos. Grounding realiza el efecto; Hosting selecciona/configura/activa. No duplicar la operación ni afirmar garantía por composición. Preservar autoridad de datos/contratos entre participantes; una Query representacional pertenece al Product consumidor incluida su realización, no al Service por custodiar hechos.
5. **Verificar.** Compilar contra versiones concretas y probar consumo desde Work, éxito, ausencia, errores, efectos diferidos, mapeo y sustitución según contrato; ejecutar las pruebas de garantías pertinentes contra el proveedor real o entorno representativo. Comparar memoria/real cuando sea útil sin exigir a memoria obligaciones distintas. Consultar [verificación y límites](references/verification.md). No confundir Laws estructurales, observación de comportamiento y evidencia de garantía.
6. **Entregar.** Código de contrato/proveedores y cambios necesarios de ensamblaje, pruebas y resultados, acompañantes y reporte de retroalimentación. Explicar qué se requirió, qué se hizo y por qué, qué se comprobó y en qué alcance, qué quedó sin verificar o contradicho. Evitar afirmar compatibilidad, durabilidad o publicación a partir de una prueba local. Si falta el recurso común o el lector, conservar las fuentes disponibles y comunicar exactamente qué no pudo verificarse.

## Casos de frontera

- Una lectura opcional no autoriza tratar datos inválidos, permisos denegados o multiplicidad como ausencia; el contrato y proveedor deben conservar esas diferencias.
- Una operación *reservar si hay disponibilidad* puede necesitar indivisibilidad; leer y escribir por separado no la realiza necesariamente. Precisar contrato y mecanismo apropiados; no crear un marcador de atomicidad.
- Endpoint/TimedTask son formas de exposición requeridas por Work, mecanismos realizados en Grounding, seleccionados y conectados por Hosting. No asumir APIs universales aún abiertas; Composition integra participantes externos, no adquiere la Feature.
- Para un sistema ajeno a VSlices, no imponer esta organización. Aplicar sus contratos y evidencia vigente.
