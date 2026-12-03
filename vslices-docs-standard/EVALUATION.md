# Evaluación de la primera realización

**Estado:** lista de casos de aceptación y verificaciones estructurales. No constituye una evaluación conductual de un agente independiente. Caso real previsto: Alive ERP R35.

| Caso | Entrada | Conducta esperada |
| --- | --- | --- |
| E01 Selección | Continuidad de dominio definida, solo `domain-context` soportado | Ofrecer el único Path y permitir selección explícita o rechazo. |
| E02 No pertinente | Continuidad incompatible con `domain-context` | Reconocer límite sin generar Path nuevo ni encajar artificialmente. |
| E03 Conocimiento suficiente | Fuente con respuesta aceptada sobre identidad/cuenta | Document correspondiente responde pregunta raíz y cita la evidencia. |
| E04 Parcial | Se sabe que una operación exige gobernanza pero no su procedimiento | Documentar conocimiento y carencia, sin inventar el procedimiento. |
| E05 Pregunta sin respuesta | No se conoce un consumidor de dominio | Conservar falta material en el Path sin crear un Context Document ficticio. |
| E06 Reutilización | `domain-language` y `domain-concepts` recomiendan Domain Vocabulary | Reutilizar o actualizar cuando corresponda; no crear por duplicado obligatorio. |
| E07 Nexus selectivo | Capacidad con Behavior y Consistency conocidos | Nexus enlaza perspectivas útiles; no exige las seis recomendaciones. |
| E08 Relaciones | Document A depende del significado de B; ambos comparten un tag | Conservar relación direccional justificada y tag, sin equipararlos. |
| E09 Proveniencia | R35 incluye propuestas e historia | No confundir pendientes ni revisiones históricas con conocimiento vigente. |
| E10 Autonomía | Documentación descubre una pregunta adicional | Registrar carencia; no activar Semantic Pressure ni redefinir Path. |
| E11 Impactos | Cambia un concepto con documentos relacionados | Identificar candidatos para revisar, sin afirmar propagación comprobada. |
| E12 Continuidad | Solo se recorrieron tres ramas pertinentes | Entregar mapa navegable y pendientes reales; no declarar deuda por tres ramas no recorridas. |
| E13 Restricción técnica | No hay acceso a GitHub/Tooling o no se pueden crear archivos | Usar instantánea/reconocer limitación; no fingir persistencia ni validación normativa. |

**Prueba recomendada:** dar al agente solo este skill y el contexto R35, solicitar documentación del dominio, revisar la transcripción y los archivos contra E01–E13. Luego simular un cambio y comprobar si el grafo permite localizar documentos candidatos a revisión. Registrar resultados, no asumirlos a partir de la existencia de instrucciones.
