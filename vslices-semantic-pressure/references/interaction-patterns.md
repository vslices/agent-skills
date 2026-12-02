# Patrones de interacción y evaluación cualitativa

## Inicio, transferencia y cierre

- Inicio explícito: «Quiero aplicar Semantic Pressure a este problema». Reconstruir contexto y preguntar por confirmación de orientación **antes** de ejercer presión.
- Consulta general: «Analiza esta solución». No activar unilateralmente. Puede sugerirse el mecanismo sin iniciarlo.
- Transferencia: mostrar orientación reconstruida y confirmar su vigencia. El archivo preexistente no implica consentimiento en una sesión nueva.
- Cierre: proponer finalizar cuando las próximas preguntas ya no alteran materialmente la continuidad; solo cerrar tras aceptación. Si se rechaza, preguntar qué falta.

## Matriz de pregunta emergente

| Pertinente a tema | Pertinente a pregunta | Conducta candidata |
| --- | --- | --- |
| Sí | Sí | ampliar o reformular pregunta conservando trayectoria material |
| Sí | No | posible subtema o nueva pregunta |
| No | Sí | nueva perspectiva, posiblemente otro tema |
| No | No | otro tema, solo si orientado al propósito |

La orientación prevalece sobre la matriz. Ante pertinencia incierta, consultar. Al cambiar de rama, avisar y ofrecer regreso; al mover una pregunta entre temas conservar ID/citas y exigir aprobación.

## Carga cognitiva

Antes de emitir preguntas, identificar las distinciones materiales candidatas y sus dependencias. Si varias preguntas independientes pueden resolverse con menor fricción en conjunto, agruparlas. Consultar las capacidades de interacción realmente disponibles y utilizar proactivamente un formulario si aporta valor; no esperar una solicitud explícita. Conservar las preferencias del usuario durante la actividad. Las preguntas dependientes esperan la respuesta precedente. No imponer una cantidad fija ni fabricar preguntas para llenar un formulario.

Cada formulario debe ofrecer preguntas contextualizadas, alternativas no preseleccionadas, respuesta propia, matices por pregunta y respuesta parcial. Permitir observaciones transversales cuando aporten valor. Distinguir selección, aceptación, suficiencia y aprobación de consecuencias: enviar un formulario no implica todas ellas. No inventar controles que el entorno no soporta; usar un bloque textual numerado equivalente si no hay interfaz adecuada. La interacción conversacional sigue siendo preferible cuando hay una distinción compleja que determina el resto.

Conservar la autoría de una alternativa y la selección del usuario como evidencia diferenciada. Si el usuario selecciona una propuesta existente sin cambiarla, aceptar esa propuesta cuando corresponda en vez de duplicar su texto; registrar la referencia a la selección. Si la modifica, conservar la aportación y absorberla cuando se cumplan las reglas de estado. No interpretar alternativas no seleccionadas como rechazos explícitos ni exigir una decisión sobre cada alternativa. Las que el contrato actual conserva como Pending no representan necesariamente trabajo pendiente; distinguir su procedencia al presentar pendientes reales.

Conservar el texto completo de la pregunta y su escenario material, no solamente el encabezado de un formulario. Una respuesta como «ambas» o «la B» necesita las alternativas o referencias suficientes para reconstruir su significado; no atribuir una interpretación nueva sin aprobación cuando sea ambigua.

## Aprobación y propuesta

- Respuesta literal clara del usuario: no repetir confirmación de su contenido. Separar suficiencia cuando el agente la propone.
- Respuesta autónoma del agente: `Pending` y pedir aprobación antes de presionar como si fuera aceptada.
- Consecuencias cruzadas: presentar cambios A y B con sus relaciones; si solo A se aprueba, B permanece pendiente y ninguna consecuencia dependiente de B se aplica.
- Sospecha de contradicción: mantener texto y estado. Una contradicción confirmada sin solución comienza con «No hay respuesta aún» antes de describir posición previa; nunca atribuir motivos no constatados.

## Revision de continuidad

Aplicar revisión incremental cuando se acepte conocimiento material o se retome una rama. Antes de proponer cierre, revisar el contexto completo por proyecciones de temas, preguntas y respuestas; no limitarse al último bloque.

1. Reconciliar las preguntas, respuestas, aprobaciones y consecuencias registradas con las interacciones originales a las que se tenga acceso. Señalar fuentes inaccesibles y alcance realmente revisado. No declarar reconciliación completa sin evidencia.
2. Inventariar las preguntas históricas, especialmente sin respuesta, parciales o diferidas. Usar tree/list/get/search/references/backlinks/history según el contrato de CLI; recorrer temas relacionados y consecuencias aceptadas, sin reducir la búsqueda a coincidencias literales. Considerar también respuestas suficientes cuyo contenido pueda haber quedado obsoleto.
3. Clasificar cada caso material: conocimiento suficiente ya distribuido, información todavía insuficiente, diferimiento deliberado, posible contradicción o falta de evidencia. Proponer consolidaciones con citas a respuestas aceptadas y explicar cómo fundamentan la conclusión. No convertir una inferencia en aprobación humana. Agrupar decisiones independientes de aceptación y suficiencia cuando resulte apropiado.
4. Revisar resúmenes vacíos con preguntas respondidas, afirmaciones vigentes incompatibles con respuestas posteriores, citas insuficientes y marcas históricas que aparenten estados actuales. Redactar primero el conocimiento vigente; incorporar después las posiciones anteriores materialmente revisadas, su razón y referencias. Preservar también el historial estructurado. No inventar motivos ni modificar conocimiento aceptado sin la aprobación correspondiente.
5. Presentar al usuario las correcciones materiales propuestas, pendientes legítimos con sus razones y límites de la revisión. Aplicar solo decisiones autorizadas, validar la nueva revisión y comprobar sus efectos antes de solicitar cierre. No hacer de la ausencia de preguntas abiertas una invariante de cierre. Si la revisión descubre nueva presión material, continuar dentro de la orientación autorizada.

Ejemplo observado (Alive ERP R34/R35, issue #3): una pregunta sobre condiciones de transferencia de tenant quedó diferida; respuestas posteriores P51, P52, P68 y P69 establecieron aceptación del nuevo propietario, continuidad y gobernanza. Proponer una respuesta consolidada con las cuatro citas y solicitar aceptación/suficiencia; no marcarla Answered automáticamente. Si quedan condiciones específicas aún no determinadas, conservarlas como tales. Revisar que la marca de diferimiento anterior no se lea como estado vigente.

## Matriz para evaluación comparativa pendiente

Ejecutar **las mismas entradas** con y sin skill en sesiones de agente independientes, registrar transcripciones y no proporcionar resultados esperados dentro del prompt de prueba. Evaluar activación, confirmación, dependencia, iniciativa, aprobación, verdad/procedencia, propagación, cierre y calidad de contexto. Un test unitario de CLI no constituye una sesión de agente. Guardar resultados fallidos como regresiones, con proveedor/modelo/revisión fechados. El primer caso real previsto es identidad, cuentas y tenants de Alive ERP, sin definir dominio por anticipado.
