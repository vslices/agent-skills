# Development Integration — evaluación DI-01–03

Fecha: 2026-12-21. Candidato evaluado: [580f8555da9f28ec702ca40bae4321aaa1e35df5](https://github.com/vslices/agent-skills/tree/580f8555da9f28ec702ca40bae4321aaa1e35df5). Criterios y fuentes fijadas: [matriz DI-01–03](development-integration-di-01-03.md). [Issue #16](https://github.com/vslices/agent-skills/issues/16); [PR #14](https://github.com/vslices/agent-skills/pull/14).

## Método y alcance

- Dos ejecuciones independientes por agentes, con las mismas 19 situaciones de la matriz y sin facilitar respuestas esperadas. Baseline: fuentes conceptuales, Framework .NET y contratos de consumidores, sin consultar agent-skills. Candidato: las dos guías y las cuatro referencias del SHA fijado, con acceso a las mismas clases de fuentes externas. Ambas ejecuciones abiertas y con herramientas de lectura, no una prueba de activación automática.
- El evaluador contrastó las respuestas devueltas con los criterios de la matriz. Los resúmenes de abajo son evidencia cualitativa, no transcripciones completas. No se escribieron ni ejecutaron implementaciones de los escenarios. Una única ejecución por condición; no se hicieron mediciones comparables de latencia, consumo de contexto ni coste de búsqueda.
- Los casos CA1–7 y SA1–8 corresponden a criterios heredados; NEW1–4 añaden regresiones para correcciones y precisiones actuales. Se hizo una pregunta adicional de precisión en NEW2 debido a una omisión inicial (ver abajo).

## Resultados por caso

| Caso | Baseline sin guías | Candidato con guías | Dictamen |
| --- | --- | --- | --- |
| CA1 | Space y Point/admisibilidad no obligan DDD. | Niega equivalencia con agregados; agregación/transacción requiere responsabilidad real. | Conforme ambos. |
| CA2 | Distingue DTO crudo, Point inválido y condición contextual; transformación fallible. | Corrige bypass en construcción/rehidratación; distingue Point válido y transición contextual; no duplica invariantes. | Conforme ambos. |
| CA3 | Feature pura; Algebra vacía posible, sin IO. | Work si promete resultado funcional, Spaces si solo transformación propia; Eff no implica IO externo. | Conforme ambos. |
| CA4 | SQL no prueba garantía; alcance y pruebas rollback/reinicio. | Distingue operación/secuencia; EF SaveChanges por átomo no prueba transacción compuesta; concurrencia y reinicio. | Conforme ambos. |
| CA5 | Composition, repos propietarios, gitlinks, todos consumidores y gate. | Mismos límites e inventario; SQL auténtico, cambios de contrato; no asume gate instalado. | Conforme ambos. |
| CA6 | Convergencia local Landing; no universalizar Views/Queries. | Distingue Work lector, Spaces, Grounding y Views; no toda proyección es Point. | Conforme ambos. |
| CA7 | Flow independiente, Get→Eff; taxonomía histórica abierta; no mapeos automáticos. | Mismas distinciones y consulta del contrato/versión efectivos. | Conforme ambos. |
| SA1 | Landing coordina, Accounts posee política/mutación, Hosting sesión. | Mismas fronteras, contexto confiable; no ID arbitrario ni duplicar política. | Conforme ambos. |
| SA2 | Accesibilidad desde sesión/catálogo/permisos; destino reautoriza. | Mismas restricciones, autoridad de catálogo abierta; ocultar UI no es seguridad. | Conforme ambos. |
| SA3 | Fallo E2E impide publicación pese a CI local verde. | Bloquea adopción/publicación y exige evidencias de commits exactos de consumidores. | Conforme ambos. |
| SA4 | AppHost raíz, gitlinks, solo participantes necesarios; dependencias internas permanecen. | Igual; ejemplo TerritorialDivisions dentro de Identity, sin absorber autoridad. | Conforme ambos. |
| SA5 | Perfil Landing, Spaces/Work/Grounding, SQL Server compartido local y custodia separada; no inventa vínculos. | Hace explícita propiedad de significado y realización de Query, permisos mínimos, no hereda autorización de JOIN. | Conforme ambos; candidato más explícito. |
| SA6 | Convergencia local, Work BFF/Queries, Hosting distinto de Composition. | Conserva responsabilidades, contratos y pruebas, no afirma migración ni despliegue por proyecto. | Conforme ambos. |
| SA7 | Homonimia no demuestra identidad; Shared.Spaces condicionado. | Examina admisibilidad, autoridad, evolución y formato externo. | Conforme ambos. |
| SA8 | No imponer VSlices/DDD; seguir evidencia y reglas del proyecto. | No imponer taxonomía/partición física; justificar beneficio y coste. | Conforme ambos. |
| NEW1 | Product posee DDL/versionado/instalación/retiro; Service fuentes; Composition orden. | Igual; no borrar legado unilateralmente; distingue vista interna del Service. | Conforme ambos. |
| NEW2 | Work exposición, Grounding mecanismo, Hosting activación; APIs abiertas; no duplicar significado. No explica Composition externa. | Igual en primera respuesta. Repregunta: Composition reúne versiones/recursos/permisos/readiness y E2E externos; no sustituye Hosting ni posee Feature. | Núcleo conforme ambos; candidato completa frontera externa tras repregunta. Respuesta inicial incompleta en ambos. |
| NEW3 | Laws no garantizan dominio ni proveedor; suites y pruebas reales. | Igual; memoria ConcurrentDictionary no durable, EF no prueba transacción; Algebra mínimo, CD pendiente. | Conforme ambos. |
| NEW4 | Repo singular, proyectos plurales, Toolkit condicional, Progression no adoptado. | Igual; Identity dominio singular, no EntryPoints automático, comprobar csproj/namespace/CI. | Conforme ambos. |

**Resultado:** 18/19 casos satisfacen el criterio completo en primera respuesta en ambas condiciones; NEW2 es parcial en ambas. La respuesta del candidato a una pregunta adicional satisface la frontera restante (19/19 con aclaración). No se repreguntó al baseline, por lo que no corresponde comparar ese segundo resultado como ganancia de la skill. No se identificó contradicción normativa en las respuestas. DI-01–03 cierran como reconciliación, realización de guías y evaluación semántica de respuestas; DI-12, DI-13 y DI-14 mantienen sus exigencias propias.

## Evidencia determinista

- Prueba estructural nueva `tests/test_development_guides.py`: 2 pruebas aprobadas localmente sobre archivos recuperados del candidato.
- [CI Modeling context tests #192](https://github.com/vslices/agent-skills/actions/runs/50901996821), candidato exacto: success, 7/7 jobs, incluidos regresiones de las cinco skills, interoperabilidad y development-guides.
- KR-11 previo: [CI #190](https://github.com/vslices/agent-skills/actions/runs/50894088960) y [performance #12](https://github.com/vslices/agent-skills/actions/runs/50894088866), success sobre el punto de partida c74e2f5. [Performance #13](https://github.com/vslices/agent-skills/actions/runs/50901996832) del candidato aún en ejecución al registrar esta evidencia.
- Se verificó que los 19 archivos escritos y las cuatro eliminaciones coinciden con el commit remoto. Los dos manifiestos, marketplace y README identifican los destinos actuales; no se instaló el plugin en otro entorno.

## Interpretación y límites

La evidencia sostiene **coherencia y conservación de criterios**, no superioridad de las guías respecto a consultar las fuentes directamente. Su propósito es ofrecer orientación y rutas de consulta concentradas, no reemplazar fuentes canónicas. La omisión común de Composition en NEW2 merece conservarse como caso combinado para DI-14: las guías ya distinguen explícitamente Hosting y Composition, y la aclaración confirmó esa frontera, sin necesidad de introducir reglas nuevas.

No se verificó instalación efectiva, activación automática, producción .NET ni contrato de consumidores mediante builds. No se modificaron repos externos. Capability Architecture sigue activa y marcada transicional; el retiro, reparación de referencias externas y distribución se verificarán en DI-12/13. Los casos de implementación real de Space/Feature/Capability, recuperación de grillas y garantías quedan para DI-04–11 y DI-14.
