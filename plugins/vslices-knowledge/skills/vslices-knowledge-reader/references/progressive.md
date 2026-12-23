# Consumo progresivo (KR-10)

Elegir la operación por intención, no por una secuencia obligatoria.

| Intención | Entrada inicial | Ampliación pertinente |
|---|---|---|
| Identificar un concepto | find-target o search | target-artifacts, get-questions |
| Recuperar una afirmación | get-fragment o get-answer | respuesta completa, preguntas ascendentes y descendientes |
| Comprender composición | get-references o get-perspectives | resolve-reference, get-incoming |
| Comprender recorrido | get-entry-points, traverse | get-points, get-connections |
| Auditar evidencia | sources de la unidad | source-passage, source-revisions |

Conservar scope, snapshot, artifactId, revision, path y digest cuando estén disponibles. Pasar --expect-snapshot en cada ampliación; ante cambio, reiniciar las recuperaciones afectadas sin mezclar instantáneas. No elegir silenciosamente ante ambigüedad.

Un fragmento no constituye necesariamente una respuesta independiente. Examinar los hermanos si pueden modificar la afirmación; examinar questionPath y las respuestas ascendentes cuando delimitan su alcance. Recuperar preguntas descendientes pertinentes si pueden introducir excepciones. Mantener limitaciones explícitas, posiciones incompatibles y fuentes asociadas a cada fragmento. No convertir una limitación en negación ni una cita en prueba de verdad.

No imponer una profundidad mínima universal. Detener la recuperación cuando la intención concreta esté atendida sin omitir contexto material; declarar qué no se examinó cuando afecte la interpretación. No declarar suficiencia epistemológica ni completar vacíos por inferencia.

Ejemplo: una búsqueda localiza "el solicitante inicia el pago". get-fragment devuelve hermanos; get-answer recupera "solo solicitantes internos" y la excepción documentada. Conservar las tres afirmaciones y sus fuentes, sin generalizar a solicitantes externos. Si una fuente no está disponible, distinguir recuperación documental de verificación de evidencia.

La reducción de contexto se mide sobre bytes de resultados, no tokens ni calidad inferencial. El agente sigue siendo responsable de interpretar pertinencia; las pruebas deterministas verifican disponibilidad y conservación del contexto, no comprensión semántica.
