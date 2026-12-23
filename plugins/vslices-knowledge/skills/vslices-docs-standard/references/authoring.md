# Autoría documental progresiva: domain-context

## Del recorrido a las evidencias

- Partir de la continuidad buscada, no de una cantidad prevista de archivos. Aplicar las seis preguntas y sus conexiones de `domain-context.yml` en la medida en que organicen el material disponible.
- Detectar dónde el conocimiento existente permite responder la pregunta raíz de un Document. Conservar el texto de la pregunta base tal como figura en `documents.yml`, pero permitir apartados internos elegidos por el agente. **No reproducir ni exigir el árbol de preguntas hijas** del estándar en esta realización.
- Utilizar `capability-nexus.yml` para componer perspectivas sobre una capacidad solamente si tal composición contribuye a entenderla. Sus seis Documents son recomendaciones, no archivos obligatorios.
- Un único Document puede servir a varias preguntas del Path; una pregunta puede aportar a varios documentos; múltiples instancias del mismo tipo son válidas si tienen targets distintos. No duplicar un artefacto porque una recomendación aparezca dos veces.

## Primacía documental y reconciliación temporal

- **Primero el estado vigente**: los Documents contienen las definiciones, reglas, límites y excepciones presentes en las fuentes, expresadas de forma autocontenida sin abrir el JSON de Semantic Pressure. Las referencias a esa fuente permiten auditar, no sustituyen la expresión del conocimiento.
- **Después la trayectoria**: reconstruir revisiones y decisiones posteriores antes de llamar actual a una formulación histórica. Distinguir posición anterior, evidencia o tensión, cambio y posición vigente; separar cierre de la exploración de cuestiones de implementación pendientes.
- Si distintas fuentes discrepan sin una resolución posterior respaldada, documentar el conflicto atribuido y reconocer que la posición vigente no está determinada; no forzar consenso.

## Estados de conocimiento, sin introducir una nueva máquina normativa

| Situación observada | Conservación correcta |
| --- | --- |
| Afirmación respaldada | Documentar la respuesta y su sustento. |
| Parcial | Documentar lo conocido y conservar la limitación declarada en la fuente. |
| Incertidumbre explícita | Atribuir lo no determinado a la fuente; no inventar respuesta ni generar automáticamente un Document vacío. |
| Silencio de la fuente | Omitir la afirmación; no convertir el silencio en desconocimiento, pregunta pendiente o deuda. |
| Hay conflicto entre fuentes | Conservar ambas posiciones, atribuciones y tensión, sin producir un falso consenso. |
| No aplica a la continuidad | No exigir el artefacto ni tratar su ausencia como deuda. |

Si una fuente declara una cuestión abierta pertinente al recorrido, conservarla en la **instancia navegable del Path** cuando no corresponda a un Document. Si la fuente limita una afirmación documental, conservar esa limitación dentro del **Document que posee esa responsabilidad**. No duplicar mecánicamente la misma carencia en cada archivo.

## Representación mínima de salida

- **Punto de entrada del Path** (p. ej., `continuity-path.md`): continuidad y target, tipo `domain-context`, recorrido efectivamente realizado mediante IDs estables de preguntas del YAML, nodos/conexiones significativas, enlaces a Documents/Nexus, preguntas abiertas explícitas de las fuentes, fuentes y fecha o versión si se conoce. Mantener la posibilidad de volver a recorrerlo; no convertirlo en un checklist de completitud.
- **Document**: título/target concreto, tipo, **pregunta base de su tipo y respuesta**, fuentes/referencias; apartados libres para preservar sentido y limitaciones explícitas. Para nuevos Documents, declarar `artifact.kind: document`, `artifact.type` y `artifact.target` (sujeto concreto explicado); no presuponer que ese sujeto es todo el dominio ni un límite técnico. Los Documents históricos sin target siguen siendo legibles hasta revisión. No copiar la definición del árbol de preguntas dentro del documento.
- **Nexus**: target de la composición, tipo `capability` y enlaces explicados a perspectivas documentales pertinentes. No copiar el contenido de sus miembros. No atribuir ausencia de conocimiento a perspectivas no utilizadas.
- **Relaciones directas**: registrar vínculos justificados entre Documents en `metadata.relates` conforme al contrato normativo, y enlaces legibles entre Nexus/Path y las perspectivas pertinentes sin inventar otros contratos. Los enlaces relativos deben resolver realmente a archivos generados o existentes.

Markdown es la realización de **este skill**; el contrato de `metadata.relates` sí pertenece a Docs Standard. No atribuir al Tooling actual implementación de análisis o propagación de impactos. No imponer nombres de carpetas, esquemas de DB, tipos C# ni componentes técnicos del dominio.

## Revisión de continuidad

1. ¿Puede un lector reconstruir **qué continuidad se quiso preservar** y por qué se eligió el Path?
2. ¿Cada Document reorganiza lo que sus fuentes expresan y distingue afirmaciones, hipótesis y limitaciones explícitas?
3. ¿Se puede recorrer del Path a los artefactos y entre artefactos sin referencias rotas ni destinos inventados?
4. ¿Los tags delimitan ámbitos reales y las relaciones declaran un significado específico y una razón?
5. ¿Las decisiones, cambios de interpretación, contradicciones y cuestiones abiertas conservan procedencia?
6. ¿Se evitaron artefactos sin responsabilidad y la repetición del conocimiento por completar listas?
7. ¿Puede otro agente **comprender el conocimiento documentado sin abrir las fuentes exploratorias**, y detectar regresiones temporales entre posiciones históricas y vigentes?
8. ¿Puede otro agente identificar **qué documentos revisar primero** ante un cambio, usando relaciones explícitas y sus razones, sin que lo documentado pretenda haber demostrado el impacto?

## DS-04.3 — Autoría por perspectiva normativa
Para cualquier tipo registrado, recuperar su pregunta raíz y procedencia mediante `python scripts/authoring.py payment.authorization behavior`. El resultado es una responsabilidad de autoría, no una instancia documental ni una respuesta. Seleccionar la perspectiva por el significado del conocimiento disponible y la continuidad proporcionada, recuperar el target existente mediante DS-03 y revisar artefactos previos antes de crear. El mecanismo comprueba sintaxis de clave y pertenencia del tipo, no existencia del target ni fidelidad semántica. No exige preguntas hijas ni crea archivos. Los 27 tipos actualmente fijados en preview.2 están disponibles para preparar autoría; su calidad semántica requiere evaluación con casos reales. La navegación histórica de v1 se limitaba a domain-context; ver composition.md para la cobertura experimental posterior.

## DS-05.R — Reorganización progresiva (preview.2)
Partir de la pregunta raíz normativa, el contexto de continuidad proporcionado y el material existente. Formular preguntas subordinadas para separar, agrupar o expresar fragmentos de ese material; registrar su razón organizadora y su padre cuando corresponda. No formular preguntas para adquirir conocimiento nuevo ni juzgar su suficiencia. El plan puede quedar vacío si no hay material pertinente, sin convertir eso en deuda.

`scripts/interrogation.py` ofrece start/add_question y answer_fragments. Cada fragmento contiene texto y sus propias fuentes; answer es la comodidad para un solo fragmento. Dividir afirmaciones independientemente verificables, sin exigir una cita por oración. Conservar la modalidad, condiciones, excepciones, atribución y estado temporal del material. Consultar [model-inputs.md](model-inputs.md) para construir y resolver referencias concretas al JSON. El formato fragments sustituye text/sources de la vista previa anterior; no migra instancias persistidas. Trabajar directamente sobre una sola instancia documental en memoria, que se guarda directamente mediante DS-06.

`limit` conserva partial (con respuesta presente), unknown, conflicting y not-applicable solo cuando el material respalda la limitación. Exige fuentes, salvo conflicto expresado mediante posiciones distintas con fuentes propias. No crea pendientes por omisión. Una respuesta posterior puede reemplazar una limitación en el plan, pero el agente debe considerar la evidencia y preservar la historia pertinente. El código comprueba estructura y resolución de citas JSON, nunca equivalencia semántica, desconocimiento real o suficiencia.

## DS-05.4 — Autoría integrada
Seleccionar explícitamente una asociación Document del registro DS-03 v2 (reutilizar una instancia existente si ya fue creada). Para una instancia nueva, usar:

```python
from pathlib import Path
from interrogation import start_document, add_question, answer_fragments
from provenance import cite_json

doc = start_document(Path("targets.json"), "payment-behavior",
                     "Documentar las reglas de autorización entregadas")
snapshot = {"rule": "External transfers require approval."}
ref = cite_json("json", "rules.json", snapshot, "/rule")
doc = add_question(doc, "¿Qué transferencias requieren aprobación?",
                   "Organizar la regla proporcionada")
doc = answer_fragments(doc, doc["questions"][-1]["id"],
    [{"text": "Las transferencias externas requieren aprobación.", "sources": [ref]}],
    snapshots={"rules.json": snapshot})
```

Se obtiene la misma instancia que se va desarrollando; no hay un modelo de autoría separado. start_document recupera el UUID del target, ID de artefacto dentro del registro, perspectiva y definición normativa; conserva el contexto de continuidad proporcionado, sin evaluar su suficiencia. Rechaza asociaciones inexistentes, no documentales, perspectivas desconocidas y registros no migrados. No crea ni escribe el registro. El targetId es la referencia, la clave recuperada en responsibility es una denominación de esa lectura (puede cambiar). No llamar start_document de nuevo para continuar una instancia: reutilizarla mediante load de persistence.py. start sigue disponible como preparación no vinculada.

rootId identifica la instancia de pregunta raíz independientemente de su ID normativo; None es el selector de raíz y el parent de sus hijos directos. Las preguntas subordinadas, respuestas y fragmentos reciben UUIDs. Al reemplazar contenido de una respuesta vigente, mantener su ID; para conservar fragmentos, enviar sus IDs explícitamente desde esa misma respuesta. Fragmentos nuevos reciben IDs nuevos. No reutilizar IDs de otros nodos; no inferir correspondencia por posición o texto. Una limitación que sustituye la respuesta la retira; la reaparición posterior de una respuesta crea una nueva identidad. DS-06 conserva instantáneas con revisión; Git conserva su historia. DS-08 define [operaciones localizadas](editing.md). El mecanismo devuelve copias, no escribe fuentes ni reconstruye otras ramas.

## DS-05.5 — Revisión de fidelidad
Por cada fragmento, resolver los pasajes, confrontar significado, alcance, condiciones, excepciones, modalidades y estado temporal. Reunir referencias adicionales cuando un pasaje por sí solo no respalde la calificación. No promover Pending, hipótesis o alternativas rechazadas a reglas vigentes; no declarar contradicción por diferencias entre fuentes que no hablan del mismo sujeto. Preservar limitaciones expresas; no deducir deuda documental del silencio. Verificar que el texto se entienda sin abrir las fuentes. Si la evidencia no soporta la redacción, corregirla o no incorporarla; no iniciar descubrimiento.

La revisión curada de test_authoring_integration.py utiliza los tres ejemplos originales de los modelos como casos separados: orden de inscripción abierto e hipótesis de orden de llegada; actor Example pendiente; scope Example pendiente. No atribuye autoridad común por coincidencia de IDs. Un caso de política sintética comprueba la condición externa, la excepción interna y la condición de propuesta no aceptada. Los textos esperados fueron examinados contra los pasajes; la prueba comprueba esos casos y sus citas, no entraña equivalencia semántica general. Una evaluación conductual con casos reales se reserva a DS-11.

## DS-05.6 — Límite de consolidación
En DS-05.6 la composición ejecutable cubría Documents registrados y sus preguntas/respuestas. DS-05.7–11 amplía esta realización a Nexus y Paths; consultar composition.md para sus responsabilidades específicas, referencias y límites. La raíz normativa, contexto proporcionado, identidad y citas integran una sola instancia experimental; no hay juicio de suficiencia, segundo modelo semántico, caché ni lowering. DS-06 define [contratos persistentes experimentales](persistence.md) de las tres familias, incluyendo IDs y referencias; DS-07 aborda su validación transversal; DS-08 permite escritura localizada con validación previa. Knowledge Reader queda en issue #15; no implementar consultas de lectura ni SQLite aquí.

## Selección de responsabilidad para Documents typeless

Preferir una pregunta base registrada pertinente. Una instancia typeless requiere la pregunta raíz propia y la razón concreta por la cual su responsabilidad no encaja en los tipos registrados, además de la asociación explícita con target. Conserva IDs, fragmentos, procedencia y referencias con los mismos mecanismos; no atribuye su pregunta a una definición normativa. Consultar [selección](type-selection.md).

En preview.2 esta representación Markdown histórica se distingue de la instancia canónica JSON. [DS-09](projection.md) ofrece una proyección determinista de las tres familias; no editar las vistas para alterar conocimiento.

## DI-05/06

Consultar [contenido estructurado y tags](structured-content.md) para la extensión experimental. Los datos estructurados son valores copiados exactamente y las etiquetas no son relaciones ni nuevos tipos.
