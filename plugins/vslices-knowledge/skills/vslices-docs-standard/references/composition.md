# DS-05.7–11 — Composición experimental de las tres familias

## Contraste normativo

El manifiesto histórico observado (blob 2976a3c488b638656a5cf1ab5293832fb7cb25f4) reunía 16 Documents, 2 Nexus y 13 Continuity Paths. El inventario activo de preview.2 fija el borrador upstream PR #5 (27 Documents, 15 Nexus y 19 Paths; no integrado en main). Consultar las definiciones propietarias en [Nexus](https://github.com/vslices/docs-standard/tree/main/nexus) y [Continuity Paths](https://github.com/vslices/docs-standard/tree/main/continuity-paths). Los README observados (Nexus y Path) distinguen expresamente:

- Document explica, mediante preguntas y respuestas documentales.
- Nexus compone perspectivas alrededor de un target. La definición admite preguntas abiertas **opcionales** que especializan la composición. Los dos tipos registrados no declaran preguntas; no inventar una raíz obligatoria ni absorber preguntas de Documents.
- Continuity Path interroga la continuidad y la organiza como grafo. Su pregunta raíz organiza el recorrido; el grafo admite ramificación y convergencia. En la definición actual no existe un bloque de respuesta libre análogo al Document. Representar respuestas a preguntas mediante puntos, conexiones y referencias, no mediante un Document incrustado.
- Las recomendaciones son orientación abierta; no son lista de destinos admitidos, cobertura exigida ni obligación de crear artefactos. La genealogía de descubrimiento en las definiciones no autoriza a esta skill a realizar Semantic Pressure.

`composition-inventory.json` proyecta las 15 definiciones registradas, con ruta, blob, texto, propósito, recorrido recomendado, preguntas anidadas, conexiones, recomendaciones y scopes cuando existen. Se generó a partir de los YAML originales; la escritura y validación en ejecución usa solamente JSON y Python estándar. `composition_inventory()` comprueba integridad interna, cobertura del manifiesto fijado y recomendaciones resolubles a tipos conocidos; no prueba autenticidad ni actualidad de las fuentes. Usar `definition(family, type)` para inspeccionar una definición puntual. No cargar todo el inventario en el contexto del agente si no es necesario.

## Mecanismos compartidos (DS-05.7)

Cada instancia nueva se inicia contra la asociación seleccionada en el registro DS-03 v2. Mantener la instancia existente al continuar: no reiniciar identidades. Compartir identidad de artefacto, identidad de preguntas cuando existan, contexto de continuidad, referencias y procedencia. Document y Nexus usan `add_question`, `answer_fragments` y `limit` de interrogation.py. Top-level questions de Nexus no necesitan padre. La duplicación léxica se rechaza entre preguntas hermanas; una pregunta igual bajo otro padre puede corresponder a un contexto distinto. No deducir equivalencia semántica de coincidencias textuales.

El registro identifica a Document y Nexus por targetId, y al Path por targetIds de participantes. No hacer que un Path posea targets o que obligatoriamente tenga un único target focal. Estas asociaciones y los IDs de artefactos están acotados a un registro: no afirmar identidad global entre registros.

## Nexus (DS-05.8)

```python
from pathlib import Path
from composition import start_nexus, node_reference, add_reference
from interrogation import add_question, answer
from provenance import cite_json

nexus = start_nexus(Path("targets.json"), "authorization-nexus",
                    continuity, "capability")
# 'doc' es un Document existente de la misma identidad documental de registro.
# 'snapshot' y 'refs' contienen la evidencia concreta seleccionada.
nexus = add_reference(nexus, node_reference(nexus),
                      doc, node_reference(doc),
                      "composes", "Preserva el comportamiento de la capacidad",
                      refs, snapshots=snapshots)
```

Preferir un tipo registrado pertinente y preservar su procedencia. Una instancia typeless requiere propósito propio y razón explícita; no es una definición normativa nueva. Ver [selección](type-selection.md). Un Nexus puede reunir referencias sin preguntas; cuando sea útil organizar la composición con preguntas, formularlas explícitamente y sustentar las respuestas mediante fuentes. No reproducir contenido de Documents como responsabilidades propias del Nexus. Un Nexus puede referenciar otro Nexus o una perspectiva que no esté entre sus recomendaciones. La pertinencia de cada asociación debe explicarse, no inferirse de coincidencia de targets.

## Continuity Path (DS-05.9)

```python
from composition import start_path, add_defined_path_question, add_point, connect_points

path = start_path(Path("targets.json"), "payments-path", continuity, "domain-context")
path = add_defined_path_question(path, "domain-capabilities",
                                 "Organizar la capacidad en las fuentes")
q = path["questions"][-1]["id"]
path = add_point(path, None, "Pagos", context_refs, snapshots=snapshots)
path = add_point(path, q, "Autorización", capability_refs, snapshots=snapshots)
path = connect_points(path, path["points"][0]["id"], path["points"][1]["id"],
                      "habilita", capability_refs, snapshots=snapshots)
```

Seleccionar solo hijos normativos pertinentes y sus padres concretos; recuperar etiqueta y recomendaciones en la definición, sin afirmar que una conexión sugerida se cumple. add_question también admite preguntas organizadoras propias de la instancia (no promueve una definición nueva). La identidad de pregunta de instancia es distinta de definitionId. Un punto representa una respuesta localizada (label, questionId, procedencia, targetId opcional entre participantes registrados); una pregunta puede tener varios puntos. Conectar puntos por IDs, relación y fuentes: las conexiones no se infieren del árbol de preguntas. El grafo puede converger; no hay cardinalidad uno-a-uno ni orden total. Actuar sobre el grafo, no llamar answer/answer_fragments en Paths. limit anota incertidumbres expresas sin borrar el grafo; partial requiere al menos un punto de esa pregunta. Un inicio vacío es autoría en curso, no una representación final conforme al requisito de grafo. No etiquetar preguntas no recorridas como desconocidas.

## Referencias entre artefactos (DS-05.10)

```python
from composition import node_reference, add_reference, validate_reference

fragment_id = doc["rootAnswer"]["fragments"][0]["id"]
path = add_reference(path, node_reference(path, "point", path["points"][1]["id"]),
                     doc, node_reference(doc, "fragment", fragment_id),
                     "explains", "Explica la autorización referenciada",
                     capability_refs, snapshots=snapshots)
validate_reference(path["references"][-1], [path, doc, nexus])
```

Un extremo se identifica por artifactId, kind y nodeId; tipos admitidos artifact, question, answer, fragment, point y connection. Las referencias tienen ID, extremos dirigidos, relación, razón y evidencia. Son independientes del contenido destino y de su posición, no ownership ni copia. Validar ambos extremos durante autoría, contra instancias explícitamente suministradas del mismo registro. La comprobación rechaza destino inexistente/ambiguo, tipo de nodo incompatible y referencias duplicadas; no establece semántica de la relación. Si se retira el nodo destino, revalidar y resolver explícitamente referencias entrantes (no mutar al resto automáticamente). Conservar el ID de un fragmento retenido mantiene la referencia; no demuestra que sigue siendo semánticamente pertinente. No usar estos vínculos experimentales como nuevo contrato normativo de metadata.relates.

## DS-05.11 — Caso integrado y límites

`test_composition.py` ejercita los 19 tipos Path, 15 tipos Nexus, Nexus sin pregunta ni tipo, selección de preguntas anidadas, puntos con evidencia, grafo convergente, limitaciones explícitas, referencias de granularidades distintas y reutilización de un fragmento de Document por dos Nexus independientes, junto a un Path que navega a esos artefactos. Contrasta un caso sintético de autorización/transferencias con los pasajes suministrados; no pretende evaluación general de IA ni conformance normativa. Verifica que conservar un ID retiene una referencia y eliminarlo produce error al revalidar. No elimina artefactos ni guarda instancias, tampoco implementa una consulta de lectura de repositorios.

DS-06 permite guardar y reabrir las instancias de las tres familias sin transformación; ver [persistencia](persistence.md). DS-07 [verifica integridad transversal](validation.md) sobre instancias suministradas; DS-08 permite [escritura localizada](editing.md) sin cascadas. DS-09 [proyecta los artefactos](projection.md) sin condicionar su semántica al formato Markdown. Knowledge Reader sigue en issue #15, incluidos SQLite y consultas optimizadas. No hay nuevas dependencias de ejecución.

## DS-05 — Selección y composición typeless

La alternativa typeless conserva requerimientos de target, continuidad, fuentes y referencias. Nexus declara un propósito propio sin raíz obligatoria; Path declara una pregunta raíz propia y no admite selección de hijos normativos. Ambos conservan el modelo de composición anterior. Consultar [selección de tipos](type-selection.md) y `test_typeless.py` para el recorrido integrado.
