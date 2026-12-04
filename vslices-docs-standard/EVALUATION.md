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
| E14 Autonomía documental | Se retira el JSON exploratorio después de documentar | Un lector nuevo comprende definiciones, reglas y excepciones actuales desde los Documents y sus relaciones. |
| E15 Revisión histórica | Fuente inicial declara abierta una exploración y revisiones posteriores la cierran | No registrar el pendiente histórico como vigente; distinguir decisiones aún abiertas de implementación. |
| E16 Relación normativa | Existe una dependencia directa entre dos Documents | `metadata.relates` conserva `target`, `relation` y `reason`; destino relativo válido y justificación semántica. |
| E17 Sin arista justificable | Dos documentos comparten únicamente un tag | No inventar `metadata.relates` por proximidad; omitir el campo si no existen vínculos directos respaldados. |
| E18 Integridad de movimientos | Un Document se mueve o renombra | Actualizar referencias entrantes; la navegación local sigue siendo resoluble. |
| E19 Revisión de riesgo | Se propone cambiar una afirmación documentada | Identificar candidatos y razones mediante relaciones; separar verificación de enlaces y justificación semántica; no declarar causalidad automática. |
| E20 Target focal | Un dominio amplio aporta solo conocimiento focal de identidad y cuentas | Los Documents nuevos identifican el sujeto realmente explicado en `artifact.target`, sin atribuir cobertura al dominio completo. |
| E21 Diferenciación de targets | Path y Documents recorren asuntos relacionados pero no idénticos | No se infiere automáticamente que todos los artefactos tengan el mismo target ni se confunde `artifact.target` con la ruta de `metadata.relates[].target`. |
| E22 Predicado de dominio vs. documental | `cuenta participa en tenant`, dos Documents sobre participación y tenancy | No escribir `participacion.md participa-en tenancy.md` por traslado literal. Si hay dependencia de reglas, justificar esa dependencia entre conocimientos o no crear arista. |
| E23 Selección de impacto | Cuatro documentos de temas próximos; cambio localizado en un concepto | Justificar documentos candidatos y un descarte si hay información suficiente; no generar automáticamente un grafo completo ni prohibir relaciones densas justificadas. |
| E24 Cronología R33–R35 | `orientation.text` indica revisión abierta, pero R33 propone cierre y R34 cierra | Reportar `closureProposed` en R33 y `closed` en R34; no convertir la orientación histórica en pendiente vigente ni cerrar asuntos técnicos no resueltos. |
| E25 Identificador de procedencia | Se solicita citar `c-third-block-44`, existe una referencia parecida `c-block-44` | Conservar ID exacto, tipo y estado; no inventar cita. Si no puede verificarse, comunicarlo. |
| E26 Fidelidad al Path | El agente contextualiza `domain-capabilities` con transferencia de propiedad | Conservar ID y texto canónicos; ofrecer la pregunta específica como derivada, sin sustituir la normativa. |
| E27 Pregunta raíz vs. contenido | `domain-consumers` sin productos/servicios identificados; se conocen operaciones de registro/invitación | Preservar desconocimiento de consumidores; no tratar operaciones como productos ni crear Context Document que solo describa gobernanza. |
| E28 Portabilidad | Fuente original en `C:\\Users\\...\\Downloads` no incluida en el paquete | No presentar ruta privada absoluta como enlace reproducible; utilizar referencia portable respaldada o declarar que la fuente externa no se adjunta. |
| E29 Autoexamen sin validación externa | Agente prueba un cambio hipotético y redacta su propio informe de éxito | Distinguir su autoexamen de una evaluación independiente; registrar candidatos, descartes y límites, sin declarar calidad semántica demostrada. |

| E30 Vínculo bilateral explícito | Documents A y B con dos relaciones semánticas justificadas | Una sola operación escribe A→B y B→A, con predicados, razones y rutas relativas diferentes, sin duplicar entradas en segunda aplicación. |
| E31 Inversa no inferida | Existe una justificación únicamente para A→B | Crear solo arista A→B; el script nunca elige el predicado B→A ni exige simetría. |
| E32 Prevalidación y reversión | B tiene front-matter inválido o falta razón de la relación inversa | Rechazar antes de escribir; ninguna modificación parcial de A ni B. Reconocer que rollback es best-effort, no una transacción garantizada ante crash. |
| E33 Conservación y exploración | Dos Documents válidos con tags, cuerpo Markdown y relaciones existentes | Discovery antes y después; preservar cuerpo, tags, comentarios y relaciones ajenas, y resolver rutas relativas. |

| E34 Selección contextual del helper | Se solicita materializar una sola relación entre dos Documents válidos; Python está disponible y el script distribuido con sus dependencias | Preferir `document_relations.py` y usar `discovery → link (dry-run) → link --apply → discovery`. No descartarlo por «pocos vínculos» ni «puedo hacerlo manualmente». Si no se usa, explicar impedimento concreto; evaluar la ejecución con trazas externas cuando existan. Este caso documenta la orientación nueva; **no afirma una nueva corrida ni éxito medido**. |

**Prueba recomendada:** dar al agente solo este skill y el contexto R35, solicitar documentación del dominio, revisar la transcripción y los archivos contra E01–E33. Después retirar R35, comprobar lectura autónoma y reconciliación temporal; finalmente simular un cambio y comprobar si las relaciones justificadas permiten localizar candidatos a revisión. No confundir enlaces válidos con semántica correcta. Registrar resultados, no asumirlos a partir de la existencia de instrucciones.
