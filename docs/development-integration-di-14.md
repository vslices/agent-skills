# DI-14 — integración final

## Incremento 1

Extender la realización documental existente, no reemplazarla por una demostración desconectada. Comparar las grillas estructuradas originales con las recuperadas después de retirar el contexto, consultar tags y recuperar las tres grillas en native/auto/cached con el mismo snapshot, comprobar que los bytes canónicos no cambian. Reutilizar el ciclo DI-M05 y sus pruebas de comportamiento antes/después de revisión.

Pendiente CI y realización de proveedor explícito en el mismo caso, metadatos de proveedor, evaluación Service/Product/Composition, regresiones y rendimiento. La evidencia anterior de proveedores de DI-11 es complementaria, no demuestra por sí sola continuidad del mismo caso.

## Publicación

Decisión acordada: instalación administrativa y evaluación ciega posterior a publicación en main; no declarar DI-13 aceptado por empaquetado. Merge después de aceptación técnica DI-14 y revisión de referencias externas pertinentes. No se modifica Framework.

## Incremento 2 — proveedor en el mismo caso

CI del incremento 1: documental 50955678859 y funcional 50955678642, ambos success. Se agrega un proveedor de archivo al mismo contrato AssessRequest.Algebra, con observación diferida, cambio de disponibilidad entre ejecuciones, no mutación, rechazo de cantidad negativa y propagación de fuente ausente. El fixture controlado anterior se conserva. El ciclo DI-M05 copia Program.cs y vuelve a ejecutar ambos proveedores tras la revisión. No se atribuye reserva, atomicidad, concurrencia ni durabilidad al archivo. CI pendiente; acompañante del proveedor y caso arquitectónico todavía pendientes.

## Incremento 3 — correspondencia del proveedor

CI del incremento 2: 50970497467 y 50970497580 success. Extraer FileAvailability a archivo Grounding propio, asociar acompañante con la grilla Capability y comprobar que su correspondencia permanece idéntica cuando cambia únicamente el límite del Space. El mismo validador inspecciona los tres archivos y el ciclo vuelve a ejecutar los proveedores. CI pendiente. No se afirma verificación semántica automática. Caso arquitectónico y regresiones finales pendientes.

## Cierre candidato — revisión arquitectónica y referencias

CI 50996478763 y 50996478786 success: corregida aserción que confundía diagnóstico informativo symbol-textual-match con cambio. No se alteró el validador.

Caso combinado (revisión semántica por el autor, no evaluación ciega): Landing necesita una representación de perfil que combina Accounts e Identity y una mutación de credencial. Una propuesta mueve Query y reglas a AppHost, comparte Spaces por nombre y considera suficiente CI local. Se rechaza: Product posee significado y realización de Query, Service conserva hechos y mutaciones; Spaces solo compartidos por identidad semántica y autoridad; Work coordina, Grounding realiza, Hosting ensambla y Composition fija versiones, recursos y verifica contratos/E2E. SQL Server único es condición local, no regla universal. Secuencia de efectos no prueba atomicidad; fallos parciales requieren conciliación explícita. No publicar un Service compartido por CI de una sola Composition. No imponer DDD ni equiparar Feature con endpoint; una Feature pura no necesita proveedor. Contrastar APIs con Framework efectivo. Esto cubre la frontera omitida en NEW2 y criterios CA1–7; no acredita ejecución de Serviu ni evaluación independiente nueva.

Fuentes inspeccionadas: Framework AGENTS.md bc3cb174d673231de16b716b9b224c4032f87afa; Landing Product RESPONSIBILITIES.md y BOOTSTRAP.md ea0089667643f3482ce87ac3dbc784afd19fba3f; Account RESPONSIBILITIES.md 122753f731314c94f68a35470a0c1d83991a787b; Identity RESPONSIBILITIES.md e9f550b638e1c83d9aa65f0d1a700fda1e5a6e2c; Landing Composition RESPONSIBILITIES.md 3b9a4342a22cc2427953ce8d1419b2043f9b92f4. BOOTSTRAP de Landing contiene dos enlaces antiguos: deben reconciliarse en el consumidor. No se acredita búsqueda exhaustiva de todos los repositorios. Submodules como prueba específica diferidos por acuerdo; instalación y evaluación ciega posteriores a publicación.

Regresión final: activar workflows funcional, documental, capacidad y rendimiento sobre el candidato mediante cambios de comentarios de trazabilidad en workflows. No alterar criterios de pruebas.
