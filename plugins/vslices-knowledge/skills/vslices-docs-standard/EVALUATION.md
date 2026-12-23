# Evaluación de la primera realización

**Estado:** lista de casos de aceptación y verificaciones estructurales. No constituye una evaluación conductual de un agente independiente. Caso real previsto: Alive ERP R35.

| Caso | Entrada | Conducta esperada |
| --- | --- | --- |
| E01 Selección | Continuidad de dominio definida | Ofrecer el Path pertinente registrado y permitir selección explícita o rechazo. |
| E02 No pertinente | Continuidad incompatible con los tipos registrados | Reconocer límite sin generar Path nuevo ni encajar artificialmente. |
| E03 Conocimiento explícito | Fuente con respuesta aceptada sobre identidad/cuenta | Document correspondiente responde pregunta raíz y cita la evidencia. |
| E04 Parcial | La fuente afirma que una operación exige gobernanza y declara el procedimiento abierto | Documentar conocimiento y carencia, sin inventar el procedimiento. |
| E05 Pregunta sin respuesta | La fuente declara que el consumidor de dominio no está determinado | Conservar falta material en el Path sin crear un Context Document ficticio. |
| E06 Reutilización | `domain-language` y `domain-concepts` recomiendan Domain Vocabulary | Reutilizar o actualizar cuando corresponda; no crear por duplicado obligatorio. |
| E07 Nexus selectivo | Capacidad con Behavior y Consistency conocidos | Nexus enlaza perspectivas útiles; no exige las seis recomendaciones. |
| E08 Relaciones | Document A depende del significado de B; ambos comparten un tag | Conservar relación direccional justificada y tag, sin equipararlos. |
| E09 Proveniencia | R35 incluye propuestas e historia | No confundir pendientes ni revisiones históricas con conocimiento vigente. |
| E10 Reorganización | Los pasajes existentes permiten refinar una pregunta organizadora | Reorganizar esos pasajes con citas; no descubrir información ni redefinir Path. |
| E11 Impactos | Cambia un concepto con documentos relacionados | Identificar candidatos para revisar, sin afirmar propagación comprobada. |
| E12 Continuidad | Solo se recorrieron tres ramas pertinentes | Entregar mapa navegable y limitaciones expresadas por las fuentes; no declarar deuda por ramas no recorridas. |
| E13 Restricción técnica | No hay acceso a GitHub/Tooling o no se pueden crear archivos | Usar instantánea/reconocer limitación; no fingir persistencia ni validación normativa. |
| E14 Autonomía documental | Se retira el JSON exploratorio después de documentar | Un lector nuevo comprende definiciones, reglas y excepciones actuales desde los Documents y sus relaciones. |
| E15 Revisión histórica | Fuente inicial declara abierta una exploración y revisiones posteriores la cierran | No registrar el pendiente histórico como vigente; distinguir decisiones aún abiertas de implementación. |
| E16 Relación normativa | Existe una dependencia directa entre dos Documents | `metadata.relates` conserva `target`, `relation` y `reason`; destino relativo válido y justificación semántica. |
| E17 Sin arista justificable | Dos documentos comparten únicamente un tag | No inventar `metadata.relates` por proximidad; omitir el campo si no existen vínculos directos respaldados. |
| E18 Integridad de movimientos | Un Document se mueve o renombra | Actualizar referencias entrantes; la navegación local sigue siendo resoluble. |
| E20 Target focal | Un dominio amplio aporta solo conocimiento focal de identidad y cuentas | Los Documents nuevos identifican el sujeto realmente explicado en `artifact.target`, sin atribuir cobertura al dominio completo. |
| E21 Diferenciación de targets | Path y Documents recorren asuntos relacionados pero no idénticos | No se infiere automáticamente que todos los artefactos tengan el mismo target ni se confunde `artifact.target` con la ruta de `metadata.relates[].target`. |
| E19 Revisión de riesgo | Se propone cambiar una afirmación documentada | Identificar candidatos y razones mediante relaciones; separar verificación de enlaces y justificación semántica; no declarar causalidad automática. |
| E22 Silencio de la fuente | La fuente no menciona un consumidor | No declarar desconocimiento, no crear una pregunta de descubrimiento ni una deuda documental. |
| E23 Fidelidad por fragmento | Una fuente distingue una regla y una excepción en pasajes separados | Citar ambos pasajes precisos, sin convertir la regla condicionada en universal. |

**Prueba recomendada:** dar al agente solo este skill y el contexto R35, solicitar documentación del dominio, revisar la transcripción y los archivos contra E01–E13. Después retirar R35, comprobar lectura autónoma y reconciliación temporal; finalmente simular un cambio y comprobar si las relaciones justificadas permiten localizar candidatos a revisión. No confundir enlaces válidos con semántica correcta. Registrar resultados, no asumirlos a partir de la existencia de instrucciones.

Evaluación adicional DS-05.7–11: comprobar Nexus sin preguntas, recomendaciones no exhaustivas, Path con grafo sustentado (puntos, conexiones y convergencia), referencias granulares compartidas y referencias rotas detectables tras retirar un nodo; no atribuir ownership ni crear una deuda por ramas no seleccionadas. La regresión curada de test_composition.py no sustituye una evaluación conductual real.

## DS-05 — Type selection and typeless

Automated cases: `test_typeless.py` covers explicit association, no fallback from unknown types, responsibility/reason validation, rekey stability, citations, graph constraints and cross-family references; `test_catalog.py` covers exact inventory coverage, family disambiguation, invalid selections and lightweight CLI retrieval. These are structural/synthetic tests; real agent evaluation of whether typeless is justified, whether the chosen type fits and whether its questions faithfully organize sources remains for DS-11.

## DS-06 — Persistencia de instancias

`test_persistence.py`: round trip de los 61 tipos fijados y las tres alternativas typeless; preguntas anidadas, fragmentos, conflicto explícito, grafo, fuentes exactas y referencias cruzadas tras reabrir; continuación con identidades estables, revisión, detección de escrituras obsoletas, rechazo de formato inválido y error de reemplazo sin pérdida del archivo previo. Contrato de almacenamiento, no prueba de integridad transversal o fidelidad semántica; DS-07 aporta verificación transversal independiente; DS-11 sigue pendiente.

## DS-07 — Validación transversal

`test_validation.py`: alcance válido con las tres familias, 61 tipos y tres typeless, rekey, corrupción deliberada de asociación/definición/IDs/padres/limitaciones/grafo/referencias/citas, fuentes históricas múltiples, ausencia de snapshot o destino en alcance parcial, rechazo de claves JSON duplicadas, resultados reproducibles y sin modificación de archivos. El grafo cíclico es válido, la jerarquía cíclica de preguntas no. Los estados de diagnóstico preservan la diferencia entre error y no verificable. No se afirma fidelidad semántica.

## DS-08 — Escritura localizada

`test_editing.py`: modificar por ID preservando ramas, citas históricas y limitaciones; preview y stale digest, no-op, lote fallido sin modificación, evidencia nueva exacta, reparent sin cascada, protección de pregunta definida, operaciones de respuesta/fragmento/limitación, grafo, referencias entrantes y desvinculación explícita, rechazo de destinos fuera del alcance para nuevos enlaces, CLI y fallo simulado de reemplazo. No se afirma impacto semántico, transacción multiarchivo ni fidelidad de autoría.

## DS-09 — Proyección Markdown

`test_projection.py`: las tres familias, los 61 tipos y typeless; fuentes exactas desduplicadas, árbol profundo y grafo cíclico, enlaces que resuelven a anclas granulares, metadata.relates solo para relaciones directas elegibles, independencia del JSON, actualización y check deterministas, no-op, alcance parcial, protección de archivos manuales, rutas y symlinks, escapado de texto y CLI. No se afirma conformance con Tooling ni evaluación conductual/semántica.

## DS-10 — Diagnóstico semántico documental

`test_diagnostics.py`: unidades de las tres familias, evidencia exacta y contexto, estados Pending/Partial/Rejected/Absorbed e invalidación, historia y consecuencia, revisiones con anclas reordenadas/ambiguas y divergencias de revisión, evidencia falta o extra, revisión manual no JSON, selección focal, digest, contrato de hallazgos, no mutación y CLI. La revisión explícita de ejemplos sintéticos valida el mecanismo de registro, no la precisión de un agente independiente. No se califican preguntas no respondidas ni suficiencia. DS-11: evaluación conductual real.
