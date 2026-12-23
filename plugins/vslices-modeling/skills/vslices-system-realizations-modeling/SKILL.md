---
name: vslices-system-realizations-modeling
description: Modelar una solución de software mediante Spaces, Features, Capabilities y organización semántica, secuencial y arquitectónica cuando se solicita diseñar o comprender una realización de sistema. No establecer reglas organizacionales a partir de decisiones técnicas.
---

# VSlices System Realizations Modeling

Version: `0.1.0-preview.2`

## Colaboracion y continuidad

- Recuperar el objetivo, contexto, evidencia y decisiones existentes. Leer `references/sources.md` y consultar las fuentes pertinentes antes de definir conceptos.
- Al iniciar una responsabilidad de investigación, recuperar las hipótesis y restricciones ya aportadas; invitar al ingeniero a añadirlas cuando falten o exista una decisión material abierta. Proponer tambien interpretaciones propias; contrastar y disentir con razones. No convertir la conversacion en un cuestionario ni exigir aprobaciones menores.
- Distinguir evidencia, interpretacion, propuesta, decision y desconocimiento. Consolidar decisiones materiales con entendimiento compartido; conservar preguntas abiertas y procedencia.
- Elegir el orden por la evidencia y la necesidad de comprension. Volver a responsabilidades anteriores cuando aparezca nueva evidencia. No exigir completar todo el dominio.
- Al cerrar cada intercambio, indicar resultados relevantes, incertidumbres y siguiente movimiento pertinente. No afirmar persistencia ni verificacion sin evidencia.
- Recomendar Docs Standard para continuidad documental o Semantic Pressure para exploracion deliberada cuando aporten valor; no ejecutarlas como fases obligatorias. La otra skill de modelado es complementaria, no prerrequisito.
## Responsabilidades de investigacion

1. **Delimitar:** preguntar que trabajo sistematizar o que permitir realizar al sistema. Distinguir comprension, sistematizacion y realizacion actual. Preservar dependencias externas como precondiciones y condiciones habilitantes posteriores como postcondiciones; no confundir declaracion con verificacion automatica. No dividir artificialmente el trabajo por limites tecnicos.
2. **Descubrir y definir:** acordar lluvia de ideas libre, orientada por Space/Feature/Capability o combinada. Admitir conceptos candidatos sin clasificacion. Space: significado, partes, Points y limites determinantes. Feature: intencion, entradas, precondiciones, salidas y postcondiciones; explorar errores, participantes, comportamiento, consecuencias y garantias cuando pertinentes. Capability: operacion o familia, necesidad, contrato y garantias; distinguir proveedor. Considerar proveedor en memoria para pruebas cuando sea adecuado, sin atribuirle durabilidad.
3. **Organizar semanticamente:** usar coherencia para descubrir agrupaciones y cohesion para examinar su justificacion. Considerar departamentos, areas, trabajo y relaciones conceptuales como fuentes de burbujas revisables. No equiparar dominio, departamento y modulo.
4. **Organizar secuencialmente:** descubrir y contrastar relaciones entre Features mediante precondiciones, postcondiciones e invalidaciones. Reconocer alternativas, dependencias externas y discontinuidades sin inventar funcionalidades. Consultar `references/sequences.md` y ejecutar `scripts/semantic_sequences.py` cuando se disponga de contratos booleanos acordados. No confundir validacion formal con validez del negocio.
5. **Organizar solucion:** tomar monolito modular como referencia inicial, no fase obligatoria. Examinar uso, recursos, mantenibilidad, experimentabilidad, disponibilidad, seguridad y contexto operacional. Evaluar coherencia, cohesion y consecuencias del acoplamiento al separar, unir o mantener responsabilidades. Distinguir autoridad funcional y unidad de ejecucion. No imponer servicios distribuidos.

Consultar las guías pertinentes indicadas en references/sources.md antes de profundizar. Mantener abiertas las cuestiones no resueltas de System Process, Action, Step y divisores de significado. No exigir Work Semantics previo ni confundir realizacion propuesta con autoridad organizacional.


## Contexto incremental (preview.2)

Persistir el conocimiento en un JSON UTF-8 portable, recuperando el contexto existente antes de continuar. No sobrescribir ni reiniciar su identidad. Registrar cada incremento material con revision, previousRevision, events y sources. Usar una coleccion elements con identificadores estables, kind, currentInterpretationId e interpretations. Cada interpretacion conserva id, state, effect, value, author, provenance, citations e history.

Reinterpretar la maquina de Semantic Pressure: Pending, Partial, Defined (equivalente a Answered), Rejected, Incongruent, Incorrect, Absorbed. Solo una interpretacion aceptada (Partial o Defined) por elemento. Pending puede pasar a Rejected, Partial, Defined o Absorbed; Partial y Defined pueden revisarse entre si o pasar a Incongruent o Incorrect; Incongruent puede pasar a Incorrect, Partial o Defined; Incorrect puede pasar a Partial o Defined. Rejected y Absorbed son terminales. Registrar evidencia de decision y conservar valores anteriores. Absorbed requiere absorbedInto. El efecto invalidatesElement requiere Defined para invalidar efectivamente el elemento; no eliminarlo. El efecto ordinario es definesElement.

Derivar el estado del elemento de la interpretacion vigente; no mantener un estado independiente. Identificar referencias afectadas y registrar pendingConsequences sin propagacion semantica automatica. Distinguir campos desconocidos (omitidos) de colecciones conocidas vacias. No exigir exhaustividad para aceptar conocimiento suficiente.

Tipos iniciales: scope, space, point, feature, capability, contract, condition, semanticGroup, solutionUnit, relation. Las relaciones son elementos revisables con value.from, value.predicate, value.to y justificacion. No imponer relaciones no sustentadas por el dominio.

Entregar el mismo contexto actualizado como fuente opcional para Docs Standard, distinguiendo interpretaciones vigentes, alternativas, invalidaciones y preguntas abiertas. El contrato experimental no sustituye las fuentes canónicas.

## Herramientas de contexto

Consultar [contrato y comandos](references/context-contract.md). Usar `scripts/context.py init` solo para un contexto nuevo; recuperar el existente mediante `get/list/search/references/backlinks/history` según necesidad. Aplicar incrementos mediante `apply --input ... --expected-revision ...`, usar `--dry-run` para revisar candidatos y conservar metadatos de autor, razón y aprobación cuando corresponda. No fabricar aprobaciones. Si no se puede persistir, declarar el límite; no afirmar guardado ni validación sin ejecución.

Para recuperar una grilla íntegra sin reinterpretar el modelo, usar `scripts/grids.py CONTEXT.json ELEMENT_ID --locator LOCATOR`; consultar [contrato de grillas](references/grids.md). Conservar los registros exactos y sus citas, no completar campos omitidos.

## Validacion individual
Ejecutar `python scripts/validate_context.py CONTEXT.json` sobre el contexto propio. Consultar `references/validation.md` para interpretar los hallazgos y realizar la revision semantica. No requerir artefactos de otras skills. No confundir integridad determinista con suficiencia semantica.

## Colaboración entre skills

Consumir opcionalmente los resultados de Semantic Pressure (descubrimiento de significado), Work Semantics Modeling (trabajo organizacional), System Realizations Modeling (solución de software) y Docs Standard (reorganización documental) como evidencia. No exigir un orden de ejecución ni modificar resultados ajenos. Preservar autoridad, revisión y procedencia; una interpretación de software no establece por sí sola una regla organizacional. Una representación documental no constituye una decisión nueva.

### Procedencia granular externa

Para citar una instantánea JSON de otra skill, conservar el registro de fuente existente (`id`, `uri`, `role`) y añadir opcionalmente `reference` conforme a `assets/context.schema.json`. Consultar [procedencia externa](references/external-provenance.md) y generar la referencia con `python scripts/external_provenance.py KIND LOCATOR SNAPSHOT POINTER`. Registrar una fuente local nueva para cada revisión citada; no cambiar retrospectivamente el destino de citas existentes. No utilizar IDs externos como relaciones internas ni inferir vigencia o autoridad a partir de una referencia.
