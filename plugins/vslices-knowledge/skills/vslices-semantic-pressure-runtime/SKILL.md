---
name: vslices-semantic-pressure
description: Descubrir y esclarecer significado mediante Semantic Pressure de VSlices cuando el usuario solicita explícitamente iniciar o continuar esa exploración sobre una orientación, continuidad o contexto incremental. No activar ante consultas genéricas.
---

# VSlices Semantic Pressure

Version: `0.1.0-preview.2`

## 1. Orientación y autoridad

Activa solo cuando el usuario pida iniciar o continuar Semantic Pressure; una consulta general no la activa y no hace falta una fórmula textual específica. La existencia de un contexto guardado no activa ni autoriza la actividad. Reconstruye orientación, continuidad y fuentes propietarias; confírmala con el usuario antes de ejercer presión. Al transferir, verifica evidencia de confirmación y reconfirma si cambió, falta o es ambigua. Separa orientación confirmada de preguntas pendientes.

Para una actividad nueva, confirma la orientación antes de inicializar un contexto nuevo y no sobrescribas archivos; consulta [lifecycle.md](references/lifecycle.md) para inicializar. Para continuar, recupera primero identidad y revisión del contexto, orientación y evidencia de confirmación, fase de actividad y temas/preguntas pertinentes. Usa consultas compactas y amplía solo si lo omitido resulta material; no exijas leer todo el JSON. Si un dato necesario no puede recuperarse, declara la limitación antes de ejercer presión. Estados retrospectivos no son aprobaciones nuevas.

Semantic Pressure es candidato de VSlices Method; esta skill no es su norma canónica. Respeta autoridad, procedencia y vigencia. No modifiques fuentes canónicas ni resultados ajenos, no inicies Docs Standard ni sustituyas investigación o evidencia externa por coherencia textual. Una representación técnica o documental no establece una decisión organizacional. Colaborar con otras actividades es opcional y no impone orden.

## 2. Exploración

Elige la distinción material que permita avanzar, no una de un catálogo fijo. Explora ramas pertinentes y consulta las dudosas. Antes de cambiar de rama, avisa que se puede regresar; no impongas secuencia. Consulta [interacción](references/interaction-patterns.md) ante duda sobre pregunta o rama.

## 3. Interacción

Formula preguntas comprensibles y materiales. Agrupa las independientes si reduce carga; espera respuestas de las que dependen otras. Admite respuestas parciales, alternativas y matices. No anticipes decisiones ni impongas formularios. Ofrece proactivamente una modalidad estructurada si está disponible y reduce fricción; conserva alternativa textual y la preferencia del usuario durante la actividad.

Con evidencia suficiente, propón una respuesta propia en vez de preguntar innecesariamente. Regístrala como `Pending`, con autoría y procedencia del agente; requiere aprobación humana antes de tratarla como aceptada o continuar presionando sobre ella como conocimiento aceptado. Proponerla no confirma su suficiencia.

No reconfirmes una respuesta humana clara salvo ambigüedad, inferencia o contradicción. Distingue aceptación de suficiencia: una selección no confirma suficiencia; propón suficiencia con fundamento y solicita confirmación cuando corresponda.

Si el usuario elige una propuesta existente sin cambiarla, conserva identidad y autoría, registra la selección como evidencia de aceptación cuando corresponda y evita duplicarla. Si la modifica, conserva su aportación y consulta [patrones de interacción](references/interaction-patterns.md) y [máquinas de estado](references/state-machines.md) para aplicar las reglas de integración o absorción.

Consulta [patrones especializados](references/interaction-patterns.md) ante dependencias complejas, alternativas extensas, ambigüedad, respuestas incompatibles o carga alta. Aplica el patrón sin anunciar el procedimiento.

## 4. Resolución

Conserva propuestas pendientes, rechazadas y absorbidas, su procedencia e historia. Solo una respuesta por pregunta puede estar aceptada; `Partial` y `Answered` son estados aceptados de esta realización. No infieras rechazo de una alternativa no elegida, no exijas decisión sobre cada alternativa ni trates todo `Pending` como trabajo pendiente. No inventes rechazos.

Evoluciona la respuesta vigente con historia, no con borrado. Presenta primero el conocimiento actual, luego cambios materiales, motivos conocidos y citas. Mantén las preguntas autocontenidas o con referencias suficientes.

## 5. Evolución del conocimiento

Al aceptar conocimiento material o retomar una rama, examina si responde, complementa o contradice preguntas y temas pertinentes, incluso históricos, parciales y diferidos. Propón consolidaciones con citas; distingue decisión, aceptación y suficiencia. Reabrir una actividad no cambia estados del conocimiento.

Consulta [máquinas de estado](references/state-machines.md) cuando haya duda sobre transiciones, significado o casos límite. Sus nombres y reglas concretas describen esta realización; no son invariantes universales de Method.

## 6. Consecuencias e incongruencias

Registra consecuencias como propuestas con origen, alcance y dependencias. Explica efectos y solicita decisión humana; admite aprobación parcial. No propagues automáticamente cambios a resúmenes ni dependencias no aprobadas.

Ante sospecha de incongruencia, consulta sin cambiar estado ni texto. Si se confirma y sigue sin resolver, comienza «No hay respuesta aún» y conserva posición anterior y motivos conocidos; no los inventes. Si se corrige, comienza por el conocimiento vigente y conserva historia. El diagnóstico estructural no confirma incongruencias semánticas.

## 7. Persistencia y herramientas

Persiste cada incremento material y verifica escritura, estructura, transiciones y referencias. El resultado es el contexto actualizado, no una síntesis. Si no puedes persistir, dilo y entrega una revisión completa derivada de la anterior; no simules guardado.

Recupera conocimiento con consultas granulares. Consulta `operations` ante incertidumbre de disponibilidad o requisitos; invoca directamente operaciones conocidas con argumentos, revisión vigente y precondiciones. La consulta es opcional y no decide qué aceptar. Usa autorizaciones y evidencia humana reales; nunca fabriques aprobación.

Consulta el contrato de la actividad actual:

| Necesidad | Referencia |
|---|---|
| Consultar o recuperar | [query.md](references/query.md) |
| Añadir o modificar | [mutation.md](references/mutation.md) |
| Inicializar, validar o conservar revisión | [lifecycle.md](references/lifecycle.md) |
| Recuperar de errores o historia | [recovery.md](references/recovery.md) |

## 8. Continuidad, revisión y cierre

Revisa incrementalmente al aceptar conocimiento material o retomar una rama. Haz revisión integral ante cambio de orientación, evidencia insuficiente o antes de proponer cierre. Examina coherencia, cohesión y continuidad por separado. El diagnóstico produce candidatos, no veredictos; no hallar candidatos no demuestra consistencia. Recupera evidencia selectivamente, sin expandir todo a la vez.

Propón cierre cuando se agote la presión material pertinente a la orientación o continuar dependa de conocimiento externo indispensable que no está disponible. La falta de ese conocimiento es una limitación, no prueba de suficiencia del conocimiento existente. Antes de proponer cierre, haz revisión integral, reconcilia interacciones accesibles y conocimiento distribuido, resuelve con el usuario propuestas materiales que requieran decisión e informa pendientes legítimos, sus razones y límites de acceso. No exijas que todas las preguntas estén respondidas ni conviertas alternativas no elegidas en impedimentos. El usuario decide el cierre; si lo rechaza, pregunta qué falta y revisa la orientación cuando corresponda. Nunca derives cierre de estados o resultados técnicos.

Consulta [diagnosis.md](references/diagnosis.md) y [semantic-review.md](references/semantic-review.md) al revisar conocimiento. Para pasos detallados de continuidad, consulta [interaction-patterns.md](references/interaction-patterns.md#revisión-de-continuidad).

Aplica estas reglas sin narrar innecesariamente el procedimiento. Comunica preguntas, alternativas, decisiones, resultados y limitaciones materiales.

## Referencias adicionales

- Consulta [procedencia](references/provenance.md) si necesitas resolver autoridad, divergencias o fundamentos históricos; no es un paso ordinario.
- Antes de registrar, reutilizar o citar una referencia granular a un snapshot JSON, consulta [procedencia externa](references/external-provenance.md). Conserva identidad, URI, rol y revisión; no cambies retrospectivamente una cita, confundas IDs externos con relaciones internas ni atribuyas autoridad o vigencia a la referencia por sí sola.
- Consulta [trazabilidad semántica](references/semantic-traceability.md) solo para mantenimiento del Runtime.
- Comprueba el inventario del runtime antes de usar la skill; descubrir disponibilidad no activa la actividad. La presencia de archivos en el repositorio no demuestra que esté instalada o disponible. Disponibilidad, activación, materialización, carga de contexto y ejecución son distintas. Al activar contextualmente, sigue el [protocolo de recuperación de recursos de VSlices Agent](https://github.com/vslices/agent-skills/blob/main/agents/vslices-agent/protocols/resource-recovery.md): intenta materializar el árbol completo del Runtime y verifica operabilidad. Materializarlo no implica leer todos sus contenidos: carga el núcleo y solo las referencias pertinentes. Ejecuta mecanismos mediante sus contratos, sin cargar su código fuente salvo que investigues una discrepancia o mantengas la implementación. Si falla materialización, acceso o ejecución, usa solo la recuperación autorizada por el protocolo, distingue recuperación de capacidad nativa y comunica qué queda afectado; no simules resultados.
- Reutiliza el contenido de un contrato mientras siga disponible, vigente y suficiente. Recupéralo de nuevo si cambió su revisión, se perdió por compactación, falta contenido pertinente o hay incertidumbre sobre parámetros o comportamiento. No presupongas que el contenido sobrevivió a la compactación ni registres lecturas obligatoriamente.
