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

Cuatro preguntas **independientes** breves pueden agruparse. Las dependientes deben esperar la respuesta precedente. Permitir respuesta parcial («1 y 3 ahora») y matices; no diseñar un formulario rígido cuando el chat resulta mejor. La interfaz disponible es un medio, no una premisa ni un contrato de Semantic Pressure.

## Aprobación y propuesta

- Respuesta literal clara del usuario: no repetir confirmación de su contenido. Separar suficiencia cuando el agente la propone.
- Respuesta autónoma del agente: `Pending` y pedir aprobación antes de presionar como si fuera aceptada.
- Consecuencias cruzadas: presentar cambios A y B con sus relaciones; si solo A se aprueba, B permanece pendiente y ninguna consecuencia dependiente de B se aplica.
- Sospecha de contradicción: mantener texto y estado. Una contradicción confirmada sin solución comienza con «No hay respuesta aún» antes de describir posición previa; nunca atribuir motivos no constatados.

## Matriz para evaluación comparativa pendiente

Ejecutar **las mismas entradas** con y sin skill en sesiones de agente independientes, registrar transcripciones y no proporcionar resultados esperados dentro del prompt de prueba. Evaluar activación, confirmación, dependencia, iniciativa, aprobación, verdad/procedencia, propagación, cierre y calidad de contexto. Un test unitario de CLI no constituye una sesión de agente. Guardar resultados fallidos como regresiones, con proveedor/modelo/revisión fechados. El primer caso real previsto es identidad, cuentas y tenants de Alive ERP, sin definir dominio por anticipado.
