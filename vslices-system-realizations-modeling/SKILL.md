---
name: vslices-system-realizations-modeling
description: Modelar realizaciones de sistemas mediante Spaces, Features, Capabilities y su organización semántica, secuencial y arquitectónica.
---

# VSlices System Realizations Modeling

## Colaboracion y continuidad

- Recuperar el objetivo, contexto, evidencia y decisiones existentes. Leer `references/sources.md` y consultar las fuentes pertinentes antes de definir conceptos.
- Antes de cada nueva responsabilidad de investigacion, invitar al ingeniero a aportar hipotesis, restricciones o indicar que no tiene puntos iniciales. Proponer tambien interpretaciones propias; contrastar y disentir con razones. No convertir la conversacion en un cuestionario ni exigir aprobaciones menores.
- Distinguir evidencia, interpretacion, propuesta, decision y desconocimiento. Consolidar decisiones materiales con entendimiento compartido; conservar preguntas abiertas y procedencia.
- Elegir el orden por la evidencia y la necesidad de comprension. Volver a responsabilidades anteriores cuando aparezca nueva evidencia. No exigir completar todo el dominio.
- Al cerrar cada intercambio, indicar resultados relevantes, incertidumbres y siguiente movimiento pertinente. No afirmar persistencia ni verificacion sin evidencia.
- Recomendar Docs Standard para continuidad documental o Semantic Pressure para exploracion deliberada cuando aporten valor; no ejecutarlas como fases obligatorias. La otra skill de Domain Modeling es complementaria, no prerrequisito.
## Responsabilidades de investigacion

1. **Delimitar:** preguntar que trabajo sistematizar o que permitir realizar al sistema. Distinguir comprension, sistematizacion y realizacion actual. Preservar dependencias externas como precondiciones y condiciones habilitantes posteriores como postcondiciones; no confundir declaracion con verificacion automatica. No dividir artificialmente el trabajo por limites tecnicos.
2. **Descubrir y definir:** acordar lluvia de ideas libre, orientada por Space/Feature/Capability o combinada. Admitir conceptos candidatos sin clasificacion. Space: significado, partes, Points y limites determinantes. Feature: intencion, entradas, precondiciones, salidas y postcondiciones; explorar errores, participantes, comportamiento, consecuencias y garantias cuando pertinentes. Capability: operacion o familia, necesidad, contrato y garantias; distinguir proveedor. Considerar proveedor en memoria para pruebas cuando sea adecuado, sin atribuirle durabilidad.
3. **Organizar semanticamente:** usar coherencia para descubrir agrupaciones y cohesion para examinar su justificacion. Considerar departamentos, areas, trabajo y relaciones conceptuales como fuentes de burbujas revisables. No equiparar dominio, departamento y modulo.
4. **Organizar secuencialmente:** descubrir y contrastar relaciones entre Features mediante precondiciones, postcondiciones e invalidaciones. Reconocer alternativas, dependencias externas y discontinuidades sin inventar funcionalidades. Consultar `references/sequences.md` y ejecutar `scripts/semantic_sequences.py` cuando se disponga de contratos booleanos acordados. No confundir validacion formal con validez del negocio.
5. **Organizar solucion:** tomar monolito modular como referencia inicial, no fase obligatoria. Examinar uso, recursos, mantenibilidad, experimentabilidad, disponibilidad, seguridad y contexto operacional. Evaluar coherencia, cohesion y consecuencias del acoplamiento al separar, unir o mantener responsabilidades. Distinguir autoridad funcional y unidad de ejecucion. No imponer servicios distribuidos.

Consultar la guia correspondiente antes de cada responsabilidad. Mantener abiertas las cuestiones no resueltas de System Process, Action, Step y divisores de significado. No exigir Work Semantics previo ni confundir realizacion propuesta con autoridad organizacional.
