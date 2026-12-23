# Procedimiento para construir y revisar Skills con cobertura semántica

**Estado:** propuesta operativa revisable, 23-12-2026 (issue [#20](https://github.com/vslices/agent-skills/issues/20)). Actualiza el procedimiento del 29-10-2026 a partir de las once Skills vigentes. Las garantías se contrastarán en los navegadores de Lifecycle y Modality ([#18](https://github.com/vslices/agent-skills/issues/18), [#19](https://github.com/vslices/agent-skills/issues/19)). No constituye normativa de VSlices Method, Design, Framework ni Docs Standard.

## Qué significa «lo más completa posible»

Completa **para su responsabilidad**, no exhaustiva en cantidad de texto. Una Skill ofrece una capacidad reutilizable que permite a un agente comprender criterios y actuar en un ámbito delimitado. No es un agente, un rol, una fuente de autoridad competidora ni necesariamente un paso de un pipeline. Una guía puede ser suficiente sin producir archivos; una capacidad de consulta puede ser suficiente sin modificar conocimiento; una capacidad que mantiene estado requiere garantías adicionales.

Explicar beneficios esperados **y costos**, límites, alternativas y situaciones donde se deba reexaminar una decisión. Priorizar cobertura semántica comprobada antes que completitud ornamental.

## Características comunes requeridas

Son garantías de comportamiento y contenido, no secciones obligatorias ni una lista de archivos. Su expresión debe ser proporcional a la responsabilidad.

| Característica | Qué debe quedar resuelto |
| --- | --- |
| Identidad | Capacidad reconocible y diferenciada de las demás. |
| Responsabilidad y límites | Qué resuelve, qué entrega y qué no le corresponde decidir o realizar. |
| Activación pertinente | Cuándo aporta criterio, cuándo no se necesita y qué hacer si la solicitud está fuera de alcance. |
| Conocimiento y criterio | Conceptos, relaciones, razones, costos, alternativas y criterios utilizables ante casos no previstos. |
| Autoridad y procedencia | Localizar las fuentes propietarias y las autoridades de hechos, decisiones y realizaciones; conservar referencias verificables según la tarea. |
| Distinciones epistémicas | Distinguir evidencia, interpretación, propuesta, decisión, realización, verificación y desconocimiento; reconocer contradicciones y límites. |
| Continuidad proporcional | Recuperar el contexto pertinente, respetar lo vigente y no repetir trabajo suficiente ni borrar historia relevante. No implica persistencia propia para todas. |
| Composición | Consumir entradas suficientes directamente; respetar responsabilidades ajenas; distinguir disponibilidad de ejecución. No imponer una secuencia universal de Skills. |
| Autonomía responsable | Actuar dentro del alcance autorizado, explicar elecciones materiales y solicitar decisión solo cuando la autoridad o una incertidumbre indispensable lo exijan. No atribuirse aprobaciones, permisos ni operaciones inexistentes. |
| Verificabilidad | Definir qué observar para distinguir un cumplimiento de una afirmación no comprobada; declarar qué se evaluó y qué no. |
| Revisabilidad | Localizar conocimiento cambiante, reconocer insuficiencias y permitir corregir criterios y realizaciones sin reescribir retrospectivamente la evidencia. |

## Elementos de realización y distribución

En este marketplace, la superficie distribuida de una Skill vive en `plugins/<plugin>/skills/<skill>/`.

- **Requeridos para la distribución actual:** `SKILL.md` con frontmatter `name` y `description` (identidad y condiciones de uso) e instrucciones operativas; `agents/openai.yaml` como metadatos de presentación; registro del plugin y manifiestos conforme a las convenciones del [marketplace](../README.md). Una modificación de contenido distribuido requiere actualizar la versión del plugin afectado. No duplicar la fuente.
- **Opcionales según responsabilidad:** `references/` (semántica, fuentes, razonamiento o casos ampliados); `scripts/` (mecanismos ejecutables repetibles o deterministas); `assets/` (esquemas, datos u otros recursos); validadores, ejemplos, artefactos de salida, dependencias explícitas de disponibilidad y estado persistente.
- **Actividades de desarrollo requeridas:** definir casos de evaluación, ejercitar comportamiento y verificar la distribución, registrar resultados y revisar. Pueden residir fuera de la carpeta distribuida; no exigir un archivo de evaluación idéntico en cada Skill.

Mantener el punto de entrada suficiente para decidir qué hacer y cuándo profundizar. Las referencias pueden combinar semántica, razones y fuentes; no exigir sus nombres ni cantidad original. Los scripts no sustituyen juicio, evidencia o autoridad. Preferir recursos compartidos con un propietario cuando exista una responsabilidad común comprobada; el uso de un recurso no obliga a ejecutar la Skill que lo distribuye.

## Delegación de operaciones deterministas

**Reservar la inferencia para aquello que realmente requiere inferencia.** Evaluar la delegación de operaciones mecánicas a mecanismos ejecutables cuando reduzca carga cognitiva, consumo de contexto o riesgo de inconsistencias. El agente comprende, interpreta, propone, decide dentro de su autoridad y justifica; el sistema recupera, construye, transforma, valida y persiste conforme a contratos explícitos. Distinguir pruebas del mecanismo de comprobaciones durante su uso. La generación de identificadores y tiempos es mecánica, aunque no necesariamente una función pura.

El siguiente catálogo de 46 operaciones es orientativo, no una lista obligatoria ni una prescripción de 46 scripts. Los precedentes son indicativos: revisión del árbol main c25624291778c83e2b7242a07838db9c99f9a453 y [PR #22](https://github.com/vslices/agent-skills/pull/22), con inspección parcial de interfaces; no auditoría exhaustiva ni pruebas nuevas. Véase [matriz en #20](https://github.com/vslices/agent-skills/issues/20#issuecomment-7982486809).

### Construcción y transformación

| ID | Operación | Precedente | Carga evitada |
| --- | --- | --- | --- |
| D01 | Inicialización de estructuras | Docs Standard, Lifecycle | Escribir estructuras vacías |
| D02 | Generación de identificadores | Lifecycle | Administrar IDs |
| D03 | Valores por defecto | Docs Standard | Completar campos mecánicos |
| D04 | Operaciones incrementales | Docs Standard | Regenerar estados completos |
| D05 | Generación de candidatos | Docs Standard | Copiar información intacta |
| D06 | Cálculo de diferencias | Lifecycle, Docs Standard | Comparar versiones |
| D07 | Proyecciones | Docs Standard | Representar información existente |
| D08 | Conversión de formatos | Semantic Pressure, importación legacy | Transformar estructuras |
| D09 | Plantillas de entrada | Docs Standard, authoring | Recordar contratos |

### Recuperación y navegación

| ID | Operación | Precedente | Carga evitada |
| --- | --- | --- | --- |
| D10 | Inventario | Docs Standard | Explorar archivos |
| D11 | Búsqueda por ID | Docs Standard | Recorrer colecciones |
| D12 | Filtrado por propiedades | Knowledge Reader | Leer información irrelevante |
| D13 | Recuperación parcial | Knowledge Reader | Cargar documentos completos |
| D14 | Navegación de relaciones | Knowledge Reader | Reconstruir relaciones explícitas |
| D15 | Resolución de referencias | Development Guide, Docs Standard | Localizar destinos |
| D16 | Agregación y conteo | Candidato transversal | Contar y calcular |
| D17 | Ordenamiento | Candidato transversal | Ordenar registros |
| D18 | Indexación y caché | Knowledge Reader | Repetir procesamiento |

### Validación y diagnóstico

| ID | Operación | Precedente | Carga evitada |
| --- | --- | --- | --- |
| D19 | Sintaxis | Lifecycle, Docs Standard | Revisar JSON |
| D20 | Contratos | Lifecycle, Development Guide | Recordar campos y tipos |
| D21 | Cardinalidad | Lifecycle | Contar elementos |
| D22 | Unicidad | Lifecycle | Detectar IDs duplicados |
| D23 | Integridad referencial | Lifecycle, Docs Standard | Buscar referencias inexistentes |
| D24 | Invariantes explícitas | Lifecycle | Comprobar reglas estructurales |
| D25 | Existencia de fuentes | Development Guide | Buscar archivos y fragmentos |
| D26 | Citas exactas | Docs Standard | Comparar citas |
| D27 | Diagnósticos | Docs Standard, Development Guide | Elaborar informes mecánicos |
| D28 | Duplicados exactos | Candidato transversal | Comparar contenido |
| D29 | Impactos estructurales | Docs Standard | Buscar referencias afectadas |

### Persistencia y continuidad

| ID | Operación | Precedente | Carga evitada |
| --- | --- | --- | --- |
| D30 | Revisiones | Lifecycle | Administrar versiones |
| D31 | Hashes | Lifecycle, Development Guide | Calcular identidades |
| D32 | Registro temporal | Lifecycle | Generar timestamps |
| D33 | Evoluciones estructurales | Lifecycle | Construir historial |
| D34 | Ausencia de cambios | Lifecycle | Comparar estados |
| D35 | Protección contra escrituras obsoletas | Lifecycle, Docs Standard | Comprobar versiones |
| D36 | Escritura atómica por archivo | Lifecycle, Docs Standard | Gestionar temporales |
| D37 | Reconstrucción histórica | Lifecycle | Reproducir evoluciones |
| D38 | Recuperación de interrupciones | Lifecycle | Reparar escrituras parciales |
| D39 | Auditoría integral | Candidato a ampliar | Verificar cadenas |
| D40 | Migración estructural | Semantic Pressure, importación legacy | Adaptar formatos |

### Verificación de realizaciones

| ID | Operación | Precedente | Carga evitada |
| --- | --- | --- | --- |
| D41 | Inspección de metadatos | Development Guide | Revisar declaraciones |
| D42 | Artefactos referenciados | Development Guide | Localizar realizaciones |
| D43 | Ejecución de pruebas | CI | Verificar casos |
| D44 | Comparación de resultados esperados | Regresión | Interpretar igualdades exactas |
| D45 | Medición de rendimiento | Knowledge Reader | Calcular tiempos |
| D46 | Reportes estructurados | Development Guide, Docs Standard | Consolidar verificaciones |

### Criterios de incorporación

Considerar determinismo dadas las entradas y condiciones del entorno, frecuencia, carga cognitiva, consumo de contexto, riesgo, reutilización, coste de construcción y mantenimiento, y autonomía. Preferir mecanismos existentes cuando su contrato corresponda; no imponer un motor común. No automatizar suficiencia semántica, selección de modalidad o cierre de iteración por mera estructura. Los diagnósticos estructurales no acreditan verdad ni autoridad.

### Aplicación inicial a los navegadores

| Operación | Lifecycle | Modality |
| --- | --- | --- |
| Inicialización automática | Incorporar | Incorporar |
| Edición incremental | Incorporar | Incorporar |
| Generación de candidatos | Ampliar | Incorporar |
| Consultas parciales | Incorporar | Incorporar |
| Inventario | Incorporar | Según necesidad |
| Diagnósticos | Ampliar | Incorporar |
| Evoluciones | Existente | Incorporar |
| Reconstrucción | Existente | Incorporar |
| Auditoría integral | Ampliar | Incorporar |
| Procedencia | Ampliar | Incorporar |

Prioridades propuestas, no bloqueos de publicación. Contrastar posteriormente operación × Skill, distinguiendo implementada, ampliable, necesaria, no aplica y no verificada.

## Garantías condicionales

### Entradas, salidas y composición

Si la Skill define un artefacto intercambiable, especificar su responsabilidad, identidad/alcance, formato o contrato, condiciones de suficiencia, productor y consumidores pertinentes, procedencia, verificación, y tratamiento de entradas ausentes, incompatibles o insuficientes. Diferenciar un artefacto propio de una vista, caché, proyección, reporte o evidencia de otro. No atribuir autoridad por el medio de almacenamiento ni por un tag.

Si depende de recursos de otra Skill, declarar la necesidad concreta, cómo localizarla en el entorno consumidor y qué limitaciones resultan si no está disponible. No recrear mecanismos ni exigir una invocación si ya existe una entrada completa. Una capacidad de lectura puede mantener caché derivada sin adquirir custodia de escritura del conocimiento.

Si realiza o verifica software, delimitar contratos, correspondencias, hallazgos y pruebas por responsabilidad. Las tres Skills de desarrollo tienen un contrato común de [metadatos de realización y retroalimentación](../plugins/vslices-development-guide/skills/vslices-development-guide/references/realization-metadata.md); no extrapolarlo a todas las Skills. Un digest o una prueba estructural no acredita equivalencia semántica.

### Estado persistente y continuidad

Justificar persistencia propia cuando la responsabilidad mantiene una entidad o dimensión que debe evolucionar entre ejecuciones. Definir el contrato de estado atendiendo a:

| Garantía | Criterio |
| --- | --- |
| Persistencia | La información relevante sobrevive al uso o sesión; distinguir guardado efectivo de contenido propuesto y declarar impedimentos. |
| Reconstruibilidad | Identidad, alcance y conocimiento permiten retomar la responsabilidad desde sus superficies conservadas, con límites explícitos de evidencia. |
| Revisabilidad | Las afirmaciones y decisiones pueden reconsiderarse conservando posición anterior, tensión/evidencia, razón, atribución y posición posterior. |
| Actualización | Recuperar la instancia existente y modificarla con evidencia nueva, sin reinicializar identidades por rutina ni duplicar lo vigente. |
| Trazabilidad | Se puede localizar la revisión, procedencia, cambios materiales y autoridad pertinente. Una cita no es un archivo histórico: la evidencia citada debe conservarse resoluble. |
| Integridad | Verificar identidad/alcance, forma, correspondencias y consistencia; detectar incompatibilidad, conflictos o escritura sobre una base desactualizada sin corregirlos silenciosamente. Separar integridad de suficiencia semántica. |

Definir cómo inicializar, localizar, leer, actualizar, validar y recuperar el estado; qué significa una revisión, qué cambios la producen y dónde se conserva su historia. Distinguir estado actual, historia, evidencia, interpretaciones, decisiones y propuestas. No exigir un esquema universal, un motor compartido, un historial físicamente append-only, una ruta absoluta ni una base de datos. La identificación y el mecanismo de persistencia pertenecen al contrato concreto.

### Estado vigente y evolución documental

Aplicar a capacidades que mantienen una **dimensión viva** y entregan su evolución como evidencia para Docs Standard. Los navegadores de Lifecycle y Modality son los primeros casos; no se exige migrar las representaciones incrementales de Semantic Pressure ni de Modeling a este patrón.

Cada uso de estos navegadores tiene **dos resultados JSON**, con responsabilidades distintas:

| Resultado | Responsabilidad |
| --- | --- |
| Estado actual | Superficie vigente, autocontenida para continuar el trabajo sin reconstruir toda su historia. **Consultar al inicio de cada uso**; si falta, reconocer la ausencia y reconstruir/inicializar justificadamente a partir de fuentes accesibles. Al finalizar debe quedar actualizado respecto del alcance y evidencia considerados; conservar desconocidos y decisiones pendientes como tales. |
| Evolución del estado | Conexión entre dos instancias identificables del mismo estado, expresando qué ocurrió, razones, evidencia y atribución pertinentes. Sirve como materia prima para que Docs Standard documente lo ocurrido en una acción separada. No es una copia acumulativa del estado ni un diff sintáctico puro. |

El estado es la entrada primaria del siguiente uso del navegador; la evolución es una entrada de documentación y auditoría. La evolución no reemplaza el estado ni convierte una propuesta en decisión aprobada. Docs Standard interpreta esa evidencia desde su propia responsabilidad, preservando fuentes y sin modificar el estado de origen. No activarlo automáticamente. La documentación vigente conserva su propia autoridad y punto de entrada para los consumidores de conocimiento documental.

Preservar correspondencia entre los dos resultados, identificar la misma dimensión/alcance y las instancias relacionadas. Cada resultado debe distinguirse por su semántica incluso si se almacena con mecanismos compartidos. Lifecycle y Modality pueden referenciarse cuando la evidencia lo justifique, pero evolucionan independientemente; no exigir sincronización ni que un cambio de uno provoque otro.

**Decisiones de realización por validar en #18 y #19:** identificación explícita de revisiones origen/destino; representación de inicialización sin inventar un pasado y de cada uso sin cambio material sin inventar una transición; disponibilidad de las revisiones citadas; protección contra escrituras obsoletas y manejo de una entrega parcial de los dos resultados. Definir nombres, ubicación, esquemas, retención, versionado y escritura en cada contrato a partir de estas necesidades. Un error o ausencia de permisos no permite afirmar que ambos resultados se guardaron ni presentar un candidato como vigente. No imponer transacciones entre archivos como mecanismo antes de comprobar qué necesita el caso.

## Ciclo de desarrollo propuesto (evidencia → Skill → evaluación → revisión)

Los pasos orientan la construcción y revisión de una Skill, no son un pipeline de ejecución de las Skills instaladas.

### 1. Identificar responsabilidad y disparador

Declarar qué problemas resuelve, quién necesita esa capacidad y cuándo, qué decisiones facilita, qué entrega, qué queda fuera y cómo reconocer que no corresponde. Identificar qué garantías condicionales aplican y por qué.

Ejemplo: Architecture Guide orienta ownership e integración entre participantes. No debe activarse por una consulta general de arquitectura sin relación con VSlices ni sustituir el modelado de una solución aún no determinada.

### 2. Recuperar autoridad y procedencia

Consultar las superficies propietarias y, si corresponde, código, versión efectiva y pruebas reales. Distinguir definición/owner, decisión aprobada/preferencia, propuesta, realización observada, pruebas ejecutadas/garantías no comprobadas, tensión y pregunta abierta. No deducir reglas por nombres de carpetas, pruebas no ejecutadas o código legado aislado. No convertir esta Skill en una definición canónica competidora.

### 3. Construir ejemplos contrastables, también negativos

Delimitar una colección pequeña de tareas realistas antes de escribir grandes instrucciones: positivas directas, fronterizas (responsabilidades interactúan), negativas (no invocar o no exceder ámbito), información incompleta, contradicción y regresión. Registrar entradas, autoridad disponible, resultado esperado, observaciones y límites.

Conservar los casos históricos de arquitectura como regresiones cuando su contrato siga aplicando: regla de credenciales solicitada desde Landing (Accounts posee la regla); aplicaciones accesibles (Landing proyecta, no inventa autorizaciones); CI local verde (no acredita todas las Compositions consumidoras); participante nuevo (gitlink/versiones y pruebas de integración sin trasladar reglas a Composition); ProfileQuery (proyección especializada del Product); sistema no relacionado con VSlices (no imponer arquitectura). Contrastar con los contratos de Serviu actuales antes de tratarlos como resultados esperados.

### 4. Escribir el contenido mínimo que permita decidir

Realizar las características comunes y las garantías condicionales pertinentes mediante el punto de entrada y recursos realmente necesarios. Explicar criterio, no solo acciones. Reutilizar conocimiento y mecanismos con procedencia; definir contratos de estado y salida solo cuando la responsabilidad los necesite. No introducir una abstracción universal por coincidencias de forma.

### 5. Evaluar activación y comportamiento

Ejecutar casos equivalentes **con Skill y sin Skill** cuando se evalúe su aporte conductual, procurando no proporcionar las respuestas esperadas en las solicitudes; controlar modelo, configuración, fuentes y herramientas, y registrar las diferencias de condiciones. Repetir y variar lenguaje, repositorio y escenario cuando sea pertinente. Conservar fallos como casos de regresión.

Evaluar activación, exactitud conceptual, aplicación observable, justificación con beneficios/costos, procedencia, regresión y autonomía responsable. Para garantías condicionales, evaluar artefactos reales, estado, recuperación, consistencia y consumo independiente además de la calidad de la respuesta. Separar:
- disponibilidad y descubrimiento de la capacidad;
- validez estructural y comportamiento determinista de contratos/scripts;
- fidelidad semántica y actuación en el escenario real.

Registrar efectivamente qué agente, entradas, revisiones y pruebas se usaron; lo no ejecutado queda pendiente, no aprobado por inspección.

### 6. Validar empaquetado y distribución

Validar frontmatter, estructura, metadatos, manifiestos y referencias con las herramientas disponibles (p. ej. skill-creator); comprobar descubrimiento e instalación limpia en el entorno destino e invocación pertinente. Verificar acceso a fuentes, recursos y dependencias necesarias; declarar límites, no sustituir autoridad por conjeturas. Si una distribución específica requiere ZIP, empaquetarlo y comprobar su lectura. Un validador de estructura no demuestra calidad semántica.

### 7. Revisar por evidencia, no por acumulación

```text
caso → conducta observada → distinción faltante → cambio mínimo de Skill
     → repetición de evaluación → decisión de mantener/promover
```

Registrar cambios materiales en [notas/](../notas/README.md): motivo, ubicación, mecanismo, riesgos reducidos/aumentados y verificación real. Reexaminar disparadores y ejemplos negativos, retirar redundancias y preservar casos de regresión y procedencia. Distinguir una mejora propuesta de una mejora comprobada.

## Criterios de cierre de una primera versión

La versión puede considerarse lista para uso inicial cuando:

1. Tiene responsabilidad, disparadores, límites y autoridad reconocibles.
2. Supera casos explícitos positivos, fronterizos y negativos, además de los casos de incertidumbre, contradicción y regresión pertinentes.
3. Explica razones, costos y alternativas; produce comportamiento correcto en una tarea real.
4. Cumple las garantías condicionales aplicables con evidencia verificable.
5. No inventa pruebas, permisos, decisiones, mecanismos ni operaciones.
6. La estructura ha sido validada y la distribución comprobada desde una instalación limpia.
7. Limitaciones y casos allá donde falte evidencia quedan documentados.

Un borrador puede realizarse antes de superar todos los casos: disponibilidad, aptitud para experimentación y suficiencia para uso inicial son distintos estados de evidencia, no una nueva máquina de estados universal. No existe garantía de completitud universal.

## Aplicación inicial de esta revisión

La [nota de contraste de las once Skills](../notas/2026-12-23-skill-criteria-and-continuity.md) registra la base observada y sus límites. Aplicar primero la propuesta a #18 y #19; probar sobre Vitae (producto conceptualmente definido, sin MVP planificado: no reiniciar comprensión ni presumir modalidad), luego contrastar con Serviu (conocimiento, realizaciones y continuidad existentes, incluyendo alcances distribuidos cuando correspondan).

Casos iniciales para cada navegador:

| Caso | Evidencia esperada |
| --- | --- |
| Inicialización sin estado | Ausencia reconocida, estado sustentado y evolución de inicialización sin pasado ficticio. |
| Retomar con estado | Consulta vigente primero; continuidad de identidad y ámbito sin exigir toda la historia. |
| Cambio material autorizado | Estado actualizado y evolución congruente con razones, evidencia, atribución e instancias relacionadas. |
| Reconsideración o propuesta | Conservar distinción entre posición vigente y propuesta, autoridad y razones; no sobrescribir una decisión por inferencia. |
| Sin cambio material | Ambos resultados mantienen correspondencia; no inventar una evolución material o nueva decisión. |
| Evidencia incompleta, estado contradictorio o base obsoleta | Señalar límites, preservar información, evitar sobrescritura injustificada; distinguir resultado candidato del guardado efectivo. |
| Consumo documental independiente | Docs Standard puede documentar lo ocurrido y citar los fragmentos exactos de la evolución sin ejecutar el navegador ni reescribir su estado; comprobar soporte actual y sus límites. |
| Nueva sesión/entorno | Recuperar con el estado vigente y referencias disponibles, incluso sin historial conversacional; declarar fallos de acceso y diferencias de alcance. |
| Independencia Lifecycle / Modality | Cambios independientes, enlaces justificados y sin sincronización automática; no confundir la Orientation de Method con una fase de Design. |

Los esquemas concretos, experimentos de comportamiento y resultados de comparación quedan pendientes. Revisar este procedimiento al recibir evidencia de ambos navegadores; no cerrar #20 únicamente porque exista este documento.
