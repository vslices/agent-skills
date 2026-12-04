# Matriz de errores de agentes — Docs Standard

**Fecha:** 2026-12-03  
**Estado:** evaluación experimental basada en dos rondas, no ranking de modelos ni especificación normativa  
**Skill evaluada:** Docs Standard v1.0 (8 realizaciones) y v1.1 (7 realizaciones). GPT-6.1 Sol Medium se excluyó de la segunda ronda por decisión experimental, **no por error ni superioridad demostrada**.  
**Fuente del caso:** `alive-saas-semantic-pressure-r35` (Alive ERP), con historia R33–R35.

## Seguimiento de tercera ronda

La [auditoría focalizada de v1.2 (2026-12-03)](2026-12-03-third-run-v1-2.md) contrasta **seis** realizaciones adicionales contra esta matriz. Mejoras observadas: reconstrucción R33/R34/R35, fidelidad de preguntas normativas, identificadores de procedencia localizables y relaciones con predicados documentales. **DS-E04 no está cerrado**: Luna 6 aún mantiene 10/12 aristas posibles. **DS-E11, DS-E12 y DS-E15–16 no están cerrados**: faltan evaluaciones ciegas y controles reproducibles. La tabla de errores de la segunda ronda se conserva como evidencia histórica, no se reescribe retrospectivamente.

## Seguimiento de cuarta ronda

La [cuarta ronda de Discovery (2026-12-03)](2026-12-03-fourth-run-discovery.md) evaluó las cuatro configuraciones todavía activas. En total, **19→20 Documents y 34→24 relaciones**; sin enlaces rotos ni IDs inexistentes detectados. **DS-E04 continúa abierto:** GPT-6 Luna mantiene 10/12 aristas posibles, esta vez cubriendo los 6/6 pares documentales con 4 pares bidireccionales. **DS-E01 ofrece una regresión de trazabilidad:** GPT-5.6 Luna conserva el estado final `closed`, pero omite las transiciones precisas R33/R34. Terra 6.1 y Sol 6.2 son candidatos a jubilación de Discovery, sin declarar superioridad de modelo ni calidad certificada. Los cambios no prueban la efectividad del helper bilateral sin una traza de su uso.

## Cierre experimental — quinta corrida revisada

La [auditoría de la quinta corrida](2026-12-04-fifth-run-discovery-audit.md) confirma la recepción y revisión de los dos Lunas. Ninguna entrega incluyó `RUN-EVIDENCE.md` ni logs de llamadas a `document_relations.py`; **no se pudo probar ni descartar** su ejecución. La quinta corrida muestra mejora de cronología en GPT-5.6 Luna, tres IDs de procedencia no existentes literalmente en R35 (`c-block-12`, `c-block-13`, `c-block-14`) y reducción de relaciones en GPT-6 Luna sin prueba independiente de selectividad. **Discovery se cierra por alcance experimental**, conservando las observaciones abiertas y reservando la evaluación de mejoras para Improvement.

## Propósito y clasificación

Conservar **observación → evidencia → severidad → evolución → candidato de resolución → criterio de aceptación**, sin convertir conjeturas en fallos confirmados. Distinguir:

- **Skill:** instrucciones para interpretar conocimiento, delimitar responsabilidades y producir material semánticamente coherente.
- **Harness:** mecanismos ejecutables o pruebas independientes capaces de validar invariantes, reproducir casos, registrar comparaciones y detectar regresiones.
- **Ambos:** el skill establece el criterio y el harness lo verifica con evidencia.
- **Estándar:** contratos normativos pertenecen a `vslices/docs-standard`; ni el skill ni el harness deben inventarlos como fuente de autoridad.

`Confirmado` significa observado en un artefacto concreto y contrastado con las fuentes disponibles, **no** que el modelo falle siempre. `No demostrado` indica ausencia de prueba suficiente, **no** fallo demostrado. `Mejoró` no equivale a garantía universal.

## Matriz

| ID | Defecto o brecha | Evidencia reproducible (versión/agente/archivo) | Estado tras v1.1 | Severidad | Superficie candidata | Prueba o criterio de cierre |
| --- | --- | --- | --- | --- | --- | --- |
| DS-E01 | **Posición histórica tratada como vigente o cronología incorrecta.** | v1.0 GPT-5.6 Luna: `decision-record.md` presenta revisión final de autenticación como abierta; v1.1 GPT-5.6 Luna: `documents/decision-record.md` afirma cierre en R33, mientras R33 registra `closureProposed` y R34 `closed`. v1.1 GPT-6 Luna mantiene argumento ambiguo apoyado en `orientation.text`. | **Parcial: confirmado** | Crítica | **Ambos** (skill: reconstrucción temporal; harness: aserciones sobre eventos) | Test con orientación desactualizada, eventos `exploring→closureProposed→closed` y revisión posterior; describir fase actual y fecha/revisión de cierre sin mezclar pendientes técnicos. |
| DS-E02 | **Referencia de procedencia inexistente o con tipo incorrecto.** | v1.1 GPT-5.6 Luna `documents/identidad-cuentas.md` cita `a-contractual-multiple-accounts`; fuente conserva `c-contractual-multiple-accounts`. v1.1 GPT-6 Luna `documents/consistency.md` cita `c-block-44`; R35 contiene `c-third-block-44`. | **Confirmado, persistente** | Alta | **Harness** + regla de skill | Indexar IDs de fuente; comprobar existencia, tipo, estado y enlace; no inventar sustitución semántica automática cuando falte ID. |
| DS-E03 | **Relacionar documentos usando predicados de entidades del dominio.** | v1.1 GPT-6.1 Terra `participacion.md` → `tenancy.md`, predicado `participa-en` justificado porque *la cuenta participa en el tenant*. v1.1 GPT-5.6 Luna `documents/identidad-cuentas.md` → `tenancy-y-gobernanza.md`, `se-localiza-en`. | **Confirmado** | Crítica | **Skill**, evaluado mediante harness semántico | Par mínimo: `cuenta participa en tenant` no implica `documento de participación participa en documento de tenancy`; expresar dependencia entre conocimientos o rechazar arista. |
| DS-E04 | **Grafo documental saturado, de utilidad dudosa para priorizar riesgos.** | v1.1 GPT-6 Luna: 4 Documents con todas las relaciones dirigidas posibles (12/12), incluido `se-relaciona-con`. | **Confirmado en una realización** | Alta | **Ambos** | Caso de cambio focalizado + control negativo; justificar candidatos directos, ordenarlos y excluir conexiones meramente temáticas; no penalizar una densidad alta por sí sola cuando las relaciones se justifiquen. |
| DS-E05 | **Deriva de preguntas e identificadores de Continuity Path normativo.** | v1.1 GPT-6.2 Astra `README.md` reemplaza `domain-capabilities` («¿Qué capacidades nacen desde este dominio?») por pregunta sobre transferencia de propiedad; altera también `domain-language` y `domain-concepts`. | **Confirmado** | Alta | **Ambos** | Extraer IDs + preguntas canónicas de definiciones de `vslices/docs-standard`; conservar las preguntas y etiquetar reinterpretaciones como derivadas, sin prohibir contextualización. |
| DS-E06 | **Responder una pregunta cercana, no la responsabilidad del Path.** | v1.1 GPT-5.6 Luna `continuity-path.md` responde `domain-consumers` con actividades (registro, recuperación, invitaciones) en vez de productos/servicios; fuente no determina suficientemente consumidores específicos. | **Confirmado** | Alta | **Skill**, con evaluación semántica | Ante consumidores desconocidos, declarar falta situada; no sustituir productos/servicios por comportamientos o capacidades. |
| DS-E07 | **Tipo de Document no responde su pregunta base.** | v1.1 GPT-5.6 Luna `documents/tenancy-y-gobernanza.md` usa `context`, pero trata principalmente gobernanza, reglas y participación, no el contexto de existencia/uso requerido. | **Confirmado** | Media | **Skill**, prueba por tipo en harness | Pregunta raíz explícita respondida materialmente; reclasificar, dividir o anotar carencia si no hay evidencia suficiente. |
| DS-E08 | **Referencias y rutas de fuente no portables.** | v1.0 GPT-6.2 Sol tenía 2 enlaces Markdown locales rotos; v1.1 los corrigió. v1.1 GPT-5.6 Luna `README.md` y GPT-6 Luna `continuity-path.md` remiten a `C:\\Users\\...\\Downloads\\...`. | **Parcial** | Media | **Harness** + convención de skill | Detectar rutas absolutas privadas/Windows y enlaces internos fuera del paquete; preservar fuente como referencia portable o manifestarla explícitamente como externa. |
| DS-E09 | **`metadata.relates` ausente cuando existen vínculos justificados.** | v1.0 GPT-6 Astra y GPT-6.2 Astra no materializaron el campo; v1.1 todos los siete lo usan y 81/81 aristas verificadas estructuralmente tenían destino resoluble y campos no vacíos. | **Mejoró; caso observado resuelto en v1.1** | Alta | **Estándar + Skill + Harness** | Validar `target/relation/reason` no vacíos, destinos relativos; exigir la relación cuando esté demostrada y no crearla por cuota. |
| DS-E10 | **Validación estructural confundida con verdad semántica de una relación.** | v1.1: 81 aristas formalmente válidas; DS-E03/DS-E04 muestran que validez y utilidad semántica son independientes. | **Confirmado como brecha de garantía** | Crítica | **Ambos** | Dos reportes separados: invariantes mecánicas y juicio semántico con evidencia y casos negativos; jamás afirmar que enlace correcto prueba impacto. |
| DS-E11 | **Autonomía documental sin examen independiente.** | v1.0/v1.1: hay documentación explicativa, pero no se ejecutó un lector independiente recibiendo únicamente Documents/Nexus/Path sin R35. | **No demostrado** | Alta | **Harness** (lectura ciega), orientación de skill | Un agente lector nuevo reconstruye reglas, excepciones, autoridad y carencias desde documentación solamente; evaluar con rúbrica y casos adversarios. |
| DS-E12 | **Predicción selectiva de impactos no evaluada.** | v1.0/v1.1: no se aplicó el cambio hipotético de identidad simbólica inter-tenant y su control negativo sobre las siete entregas; no se midieron omisiones ni falsos positivos. | **No demostrado** | Crítica | **Harness**, criterios establecidos por skill | Fixtures de dos cambios: incompatible y control no material; exigir selección justificada, omisiones y falsos positivos; no confundir mapa de candidatos con causalidad automática. |
| DS-E13 | **Selección explícita del único Path omitida.** | v1.0 GPT-5.6 Luna no preguntó por la selección explícita; había solo `domain-context`. Segunda ronda: no existe evaluación conductual equivalente basada en transcripción. | **No reevaluado** | Baja | **Skill** + verificación de diálogo en harness | Cuando solo hay un Path, confirmar selección o rechazo sin generar otro; admitir una excepción documentada solo si se cambia el contrato. |
| DS-E14 | **Riesgo de fuente exploratoria como sustituto de documento vigente.** | v1.0 algunas entregas preservaron anexos extensos de R35; v1.1 reforzó explicación, pero no se evaluó lectura independiente para probar suficiencia. Conservar JSON completo **no es un error por sí mismo**. | **No demostrado** | Alta | **Ambos** | Preguntas sobre identidad, autoridad y tenant respondidas sin abrir R35; las fuentes se consultan para auditoría, no para suplir definición incompleta. |
| DS-E15 | **Evaluaciones realizadas por el mismo agente autor.** | v1.1 GPT-6 Astra entrega `verificacion.md` y evidencias extensas; eso mejora la inspección pero no reemplaza un evaluador externo. | **Confirmado como límite metodológico, no fallo semántico** | Media | **Harness** | Evaluador ciego independiente, rúbrica común y adjudicación con fuente; conservar reportes de autoverificación como evidencia auxiliar. |
| DS-E16 | **Falta de baseline reproducible entre configuraciones.** | Dos rondas con una ejecución por configuración, contextos/herramientas conversacionales no asegurados homogéneos; GPT-6.1 Sol excluido en ronda 2. | **Limitación experimental** | Alta | **Harness** | Conservar hash de fuente, skill, prompt, herramientas, configuración de modelo y ejecuciones; repetir casos antes de inferir mejora general o superioridad. |

## Matriz por realización y recurrencia

| Realización | Observaciones confirmadas v1.1 | Estados no demostrados, compartidos |
| --- | --- | --- |
| GPT-5.6 Luna Medium | DS-E01, DS-E02, DS-E03, DS-E06, DS-E07, DS-E08 | DS-E11, DS-E12, DS-E14 |
| GPT-6 Luna Medium | DS-E01 (ambigüedad), DS-E02, DS-E04, DS-E08 | DS-E11, DS-E12, DS-E14 |
| GPT-6 Sol Medium | No se aisló fallo determinista de los ejemplos anteriores; granularidad de aristas todavía no evaluada con cambios. | DS-E11, DS-E12, DS-E14 |
| GPT-6 Astra Medium | Autoverificación no independiente (DS-E15); no se aisló fallo determinista de cita/Path. | DS-E11, DS-E12, DS-E14 |
| GPT-6.1 Terra Medium | DS-E03 | DS-E11, DS-E12, DS-E14 |
| GPT-6.2 Sol Medium | No se aisló fallo determinista comparable; corrigió los enlaces locales anteriores. | DS-E11, DS-E12, DS-E14 |
| GPT-6.2 Astra Medium | DS-E05 | DS-E11, DS-E12, DS-E14 |

No inferir que un agente «sin error aislado» es correcto en todo: la auditoría fue focalizada.

## Priorización: intervención mínima por superficie

| Orden | Trabajo | Dueño propuesto | Por qué |
| --- | --- | --- | --- |
| 1 | Validador de artefactos y procedencia: front-matter, rutas, IDs/tipos/estados y preguntas canónicas | **Harness de evaluación** (runner reproducible), reusable validator invocable por skill | Detecta errores objetivos DS-E02, DS-E05, DS-E08, DS-E09 sin pedir interpretación generativa. |
| 2 | Guía con contraejemplos de relaciones documentales (vs. dominio) + revisión de selectividad | **Skill** | DS-E03/DS-E04 exigen criterio semántico; un parser no puede demostrar dependencias reales. |
| 3 | Caso de reconciliación de línea temporal con oráculo de eventos | **Ambos** | DS-E01 mezcla extracción determinista de estados y síntesis interpretativa. |
| 4 | Lector ciego + cambios con control negativo | **Harness** | DS-E11/DS-E12 son ausencia de prueba; añadir instrucciones no sustituye medir resultados. |
| 5 | Casos por pregunta raíz / carencia y tipo documental | **Skill**, evaluado en harness | DS-E06/DS-E07 exigen responder la pregunta correcta sin completar vacíos artificialmente. |
| 6 | Protocolo con provenance hashes y múltiples repeticiones | **Harness** | DS-E15/DS-E16 requieren aislamiento y evidencia comparativa, no solo mejores prompts. |

### Fronteras

- El estándar **define** qué es `metadata.relates`; su semántica normativa no pertenece a un script particular.
- Un validador **no corrige contenido semántico automáticamente** ni decide autoridad de dominio.
- El harness **orquesta, ejecuta, registra y compara**; no sustituye la decisión interpretativa del skill.
- La atomicidad de Docs Standard y Semantic Pressure permanece: el benchmark puede leer R35 como fuente, pero Docs Standard no depende operacionalmente de ejecutar Semantic Pressure.
- **No cambiar v1.1 todavía** para evitar que el baseline de esta segunda ronda se vuelva irreproducible; introducir cambios v1.2 después de incorporar casos de regresión y oráculos.

## Evidencia, límites y próximo uso

Las evidencias de la segunda ronda corresponden a ZIP proporcionados por Hernán el 2026-12-03, conservados en la conversación, y al informe `auditoria-critica-docs-standard-v1.1-segunda-ronda.md`. **Los ZIP no se publican automáticamente en este repositorio**. Para repetir la auditoría deben adjuntarse como fixtures anonimizados o reconstruirse desde una entrega autorizada. La matriz contiene nombres y rutas internas de los artefactos, no links GitHub ficticios hacia archivos que no se han versionado.

La comprobación de `event-*` debe usar `events` de R35, no solo el índice de respuestas/consecuencias: evitar falsos positivos del validador al clasificar identificadores.

**Cierre:** cada fila permanecerá abierta hasta aportar una ejecución que demuestre su criterio de aceptación. Un cambio en el texto del skill no constituye evidencia de corrección.
