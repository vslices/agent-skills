---
name: vslices-work-semantics-modeling
description: Modelar el significado del trabajo organizacional mediante actores, perfiles, cadenas, procesos y flujos
---

# VSlices Work Semantics Modeling

## Colaboracion y continuidad

- Recuperar el objetivo, contexto, evidencia y decisiones existentes. Leer `references/sources.md` y consultar las fuentes pertinentes antes de definir conceptos.
- Antes de cada nueva responsabilidad de investigacion, invitar al ingeniero a aportar hipotesis, restricciones o indicar que no tiene puntos iniciales. Proponer tambien interpretaciones propias; contrastar y disentir con razones. No convertir la conversacion en un cuestionario ni exigir aprobaciones menores.
- Distinguir evidencia, interpretacion, propuesta, decision y desconocimiento. Consolidar decisiones materiales con entendimiento compartido; conservar preguntas abiertas y procedencia.
- Elegir el orden por la evidencia y la necesidad de comprension. Volver a responsabilidades anteriores cuando aparezca nueva evidencia. No exigir completar todo el dominio.
- Al cerrar cada intercambio, indicar resultados relevantes, incertidumbres y siguiente movimiento pertinente. No afirmar persistencia ni verificacion sin evidencia.
- Recomendar Docs Standard para continuidad documental o Semantic Pressure para exploracion deliberada cuando aporten valor; no ejecutarlas como fases obligatorias. La otra skill de modelado es complementaria, no prerrequisito.
## Responsabilidades de investigacion

1. **Actores:** reconocer posiciones contextuales de participacion, no personas, cuentas ni permisos. Distinguir actores solo por diferencias pertinentes; preservar diferencias organizacionales aunque sean equivalentes en una aplicacion.
2. **Trabajo:** reconocer Work Chain (unidad de produccion o servicio), Work Process (unidad minima reconocible de trabajo coordinado dentro de una cadena) y Work Flow (unidad minima de trabajo identificable semanticamente en el contexto). Distinguir pertenencia, participacion y composicion; no imponer jerarquia ni cardinalidad departamental. Examinar si una subdivision tiene significado propio o solo explica comportamiento interno.
3. **Perfiles:** reconocer unidades minimas de participacion por capacidades y responsabilidades organizacionales. Una composicion de perfiles existentes no es un nuevo perfil elemental. No confundir cargo, departamento, permiso o Capability tecnica con perfil.
4. **Relacion:** reconocer que perfiles pueden ejecutar cada Work Flow. Admitir multiples perfiles y conocimiento parcial; no inventar categorias de participacion ni derivar autorizaciones tecnicas. Revisar granularidad si el significado de las contribuciones lo exige.
5. **Profundizacion:** explorar intencion, activacion, informacion, comportamiento, resultado y consecuencias segun pertinencia. Distinguir resultado de consecuencias; reconocer condiciones, reglas y variantes. No convertir perspectivas en campos obligatorios ni anticipar mecanismos.

Consultar la guia correspondiente antes de cada responsabilidad. Considerar suficiente el conocimiento que permite explicar el significado pertinente y sus limites para el objetivo actual. Los diagramas son proyecciones opcionales, no evidencia de completitud.


## Contexto incremental (preview.2)

Persistir el conocimiento en un JSON UTF-8 portable, recuperando el contexto existente antes de continuar. No sobrescribir ni reiniciar su identidad. Registrar cada incremento material con revision, previousRevision, events y sources. Usar una coleccion elements con identificadores estables, kind, currentInterpretationId e interpretations. Cada interpretacion conserva id, state, effect, value, author, provenance, citations e history.

Reinterpretar la maquina de Semantic Pressure: Pending, Partial, Defined (equivalente a Answered), Rejected, Incongruent, Incorrect, Absorbed. Solo una interpretacion aceptada (Partial o Defined) por elemento. Pending puede pasar a Rejected, Partial, Defined o Absorbed; Partial y Defined pueden revisarse entre si o pasar a Incongruent o Incorrect; Incongruent puede pasar a Incorrect, Partial o Defined; Incorrect puede pasar a Partial o Defined. Rejected y Absorbed son terminales. Registrar evidencia de decision y conservar valores anteriores. Absorbed requiere absorbedInto. El efecto invalidatesElement requiere Defined para invalidar efectivamente el elemento; no eliminarlo. El efecto ordinario es definesElement.

Derivar el estado del elemento de la interpretacion vigente; no mantener un estado independiente. Identificar referencias afectadas y registrar pendingConsequences sin propagacion semantica automatica. Distinguir campos desconocidos (omitidos) de colecciones conocidas vacias. No exigir exhaustividad para aceptar conocimiento suficiente.

Tipos iniciales: actor, profile, workChain, workProcess, workFlow, relation. Las relaciones son elementos revisables con value.from, value.predicate, value.to y justificacion. No imponer relaciones no sustentadas por el dominio.

Entregar el contexto actualizado como fuente para Docs Standard, distinguiendo interpretaciones vigentes, alternativas, invalidaciones y preguntas abiertas. No afirmar validacion determinista hasta disponer de un validador ejecutado. Este contrato experimental no sustituye las fuentes canonicas. Consultar references/context-contract.md para las operaciones ejecutables de persistencia y consulta; recuperar el contexto existente y validar cada incremento.

## Validacion individual
Ejecutar `python scripts/validate_context.py CONTEXT.json` sobre el contexto propio. Consultar `references/validation.md` para interpretar los hallazgos y realizar la revision semantica. No requerir artefactos de otras skills. No confundir integridad determinista con suficiencia semantica.

## Colaboración entre skills

Consumir opcionalmente los resultados de Semantic Pressure (descubrimiento de significado), Work Semantics Modeling (trabajo organizacional), System Realizations Modeling (solución de software) y Docs Standard (reorganización documental) como evidencia. No exigir un orden de ejecución ni modificar resultados ajenos. Preservar autoridad, revisión y procedencia; una interpretación de software no establece por sí sola una regla organizacional. Una representación documental no constituye una decisión nueva.

### Procedencia granular externa

Para citar una instantánea JSON de otra skill, conservar el registro de fuente existente (`id`, `uri`, `role`) y añadir opcionalmente `reference` conforme a `assets/context.schema.json`. Consultar [references/external-provenance.md](references/external-provenance.md). No utilizar IDs externos como relaciones internas ni inferir vigencia o autoridad a partir de una referencia.
