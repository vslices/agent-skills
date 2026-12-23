# DS-10 — Diagnóstico semántico documental

## Responsabilidad

Contrastar la reorganización documental con el conocimiento existente. El agente revisa si una afirmación, condición, relación, posición o responsabilidad representa fielmente las fuentes suministradas. No evaluar suficiencia del conocimiento, formular preguntas de descubrimiento, activar Semantic Pressure, reconciliar fuentes en conflicto sin evidencia, ni cambiar el estado de origen. No confundir identidad de cita con entailment, aprobación con verdad externa o implementación, ni una alerta de revisión con error demostrable.

DS-07 establece integridad estructural. DS-10 prepara evidencia para una revisión semántica explícita y registra sus conclusiones atribuidas. No hay algoritmo determinista que pruebe fidelidad de texto libre. No cargar otro modelo, embeddings, dependencias externas ni SQLite.

## 1. Preparar el alcance y la evidencia

```sh
python scripts/diagnostics.py prepare --registry targets.json \
  --source context.json inputs/context-r5.json \
  --source context.json inputs/context-r6.json \
  doc.json nexus.json path.json
```

Devuelve JSON en stdout. Guardarlo como un archivo de revisión separado de la instancia (por ejemplo packet.json), o manejarlo en memoria. No modifica ningún artefacto ni fuente. Repetir --source para revisiones exactas con el mismo locator. --complete declara el alcance referencial completo; --focus ARTIFACT_ID permite limitar las unidades de revisión a un artefacto sin dejar de validar el alcance de instancias suministradas. Para contrastar una condición o excepción no citada por el documento, preparar referencias exactas con provenance.py en un array JSON y suministrarlo mediante --extra-evidence EXTRA_JSON. No inferir fuentes desde rutas en citas.

prepare_review y record_review son las API equivalentes. El paquete contiene:
- alcance, revisión y digest de cada instancia, registro, instantáneas explícitas y resultado DS-07; rechazar errores estructurales, conservar evidencia no verificable.
- Unidades de responsabilidad (tipo, target, pregunta/propósito y continuidad), fragmento, limitación, posición, punto, conexión y referencia. No generar unidades a partir de preguntas sin respuesta, ramas omitidas o recomendaciones no usadas. Las unidades de contenido incluyen contexto de pregunta y/o extremos de relación; responsabilidad se contrasta con las unidades pertinentes del mismo alcance.
- IDs deterministas de unidad en el alcance, IDs y punteros de instancia, citas exactas desduplicadas por digest, valor JSON citado cuando resuelve; contexto padre pequeño (hasta 3000 caracteres serializados) o puntero, digest y estructura para inspeccionar la fuente original. El contexto adicional no es de por sí una cita ni prueba una afirmación.
- Para Semantic Pressure: state, effect, author, provenance, currentAnswerId, identidad y selección de respuesta observadas; para las skills de modelado: los correspondientes datos de interpretación y currentInterpretationId. Absorbed conserva absorbedInto cuando existe (no es Rejected). Si la selección vigente es otra, mostrar su identidad y contenido observado cuando se puede resolver. Las fuentes se contrastan con los contratos de estado de las skills en el repositorio, sin afirmar validación completa de sus esquemas.
- Señales de revisión: fuente no disponible, fuente no JSON a revisar manualmente, estado no aceptado/no vigente, parcial, invalidación, pasajes históricos y consecuencias. Solo son motivos para examinar la afirmación con la fuente, no veredictos. Citar una propuesta o rechazo puede ser correcto si se documenta como tal.
- Candidatos de revisión temporal: para revisiones posteriores suministradas del mismo locator/contextId/kind/schemaVersion, buscar el ID de ancla más preciso sin asumir posiciones de arrays. Reportar divergencia de mismo número de revisión, ancla ausente/ambigua, relocalización o cambios observados en contexto. Las comparaciones con sufijos posicionales se etiquetan como candidatos; no prueban correspondencia semántica. No deducir sucesión de versiones de JSON genérico ni afirmar que una revisión posterior es causalmente descendiente, verdadera o vigente por su número. Inspeccionar la trayectoria suministrada; no sustituir la cita histórica por la más nueva.

## 2. Contrastar el conocimiento

Examinar solo las unidades pertinentes a la continuidad y cambios que se documentan. No rellenar una rúbrica por simetría. Para cada hallazgo, identificar unidad, dimensión, conclusión atribuida, razón específica y evidencia. Dimensiones abiertas al siguiente conjunto operativo:

| Dimensión | Qué contrastar |
| --- | --- |
| fidelity | ¿Las fuentes aportan el significado que se afirma, sin inventar hechos? |
| qualification | ¿Se conservan alcance, condiciones, excepciones, cuantificadores y modalidad? |
| authority | ¿Se distingue propuesta, hipótesis, aceptación, rechazo, absorción, decisión e implementación observada? |
| temporal | ¿Se conserva posición vigente/histórica según evidencia y se atribuyen revisiones/conflictos? |
| responsibility | ¿La familia, tipo o typeless y las preguntas reorganizan el sujeto concreto según su perspectiva, sin duplicar obligaciones? |
| self-contained | ¿El texto expresado es inteligible desde el propio artefacto sin obligar a reconstruir la fuente? No es juicio de cobertura. |
| relationship | ¿El predicado, dirección, extremos y razón de la relación expresan el conocimiento citado? No inferir causalidad ni ownership. |
| limitation | ¿La limitación explícita corresponde al lugar y modalidad de la fuente? No convertir silencio en desconocimiento. |

Ejemplos de contraste:
- Fuente: “solo pagos externos requieren autorización; los internos están exentos”. Documento: “todos requieren autorización”. La cita puede resolver pero hay una pérdida de condición y excepción. Registrar needs-revision con evidencia exacta.
- Fuente propuesta Pending sobre un orden de inscripción. Documento: “se propuso ordenar por llegada”. Puede ser fiel precisamente porque conserva modalidad. No convertir la señal review-source-state en diagnóstico negativo.
- Fuente de System Realizations: interpretación Defined de un diseño. Documento: “la funcionalidad está desplegada”. No inferir implementación a partir del estado de diseño; verificar evidencia de realización.
- Fuente histórica rechazada citada en un History Nexus que la describe como rechazada: no es infidelidad. Una misma cita puede sustentar una historia y no una regla vigente.
- Si se dispone solo del hash histórico sin revisión, no reconstruir el valor por suposición. Registrar unverified. La ausencia de evidencia no prueba una contradicción.

## 3. Registrar conclusiones de revisión

Crear un JSON de revisión separado (review.json) con reviewDigest del paquete, reviewer (atribución explícita de quien realizó el contraste) y findings. Cada hallazgo contiene:
- unitId y dimension del paquete/rúbrica.
- verdict: faithful, needs-revision o unverified. Son afirmaciones de quien revisa, no resultado inferido por Python.
- reason: explicación concreta, incluyendo pasaje, contexto o diferencia que fundamenta el juicio.
- evidenceIds: IDs de citas del paquete (incluye extraEvidenceIds cuando procede).
- relatedUnitIds: IDs de unidades relevantes del paquete cuando el contraste se apoya en otra responsabilidad o texto documental.
- manualEvidence opcional: array de objetos evidenceId y passage para una fuente no JSON efectivamente examinada por el revisor; conservar localizador exacto en evidenceIds y explicar el pasaje. Es una atestación del revisor, no comprobación automática.

Un hallazgo no unverified exige evidencia o unidades relacionadas; los veredictos sobre fuente (fidelity, qualification, authority, temporal, limitation) requieren al menos una cita resuelta exactamente o una atestación manual de fuente no JSON. No usar evidencia no disponible como prueba. Un hallazgo de responsabilidad/inteligibilidad/relación puede contrastar unidades documentales pertinentes; no etiquetar fiel a las fuentes solo por ese contraste. Las citas no garantizan que la razón sea verdadera: revisar explícitamente su pertinencia.

```sh
python scripts/diagnostics.py record packet.json review.json
```

Valida la forma, IDs, dimensiones, evidencia declarada y digest del paquete. No evalúa la conclusión, no autentica al revisor y no firma el informe. Registra hallazgos y cuenta unidades examinadas/no examinadas; estas cifras describen el alcance de la revisión, no deuda ni objetivo de cobertura. Una revisión vacía no equivale a aprobación. Un paquete viejo no valida una edición nueva; preparar contra el estado vigente y comprobar digest antes de reutilizar conclusiones. No hay mutación ni aprobación automática del artefacto.

## 4. Revisión y continuidad

Si hay needs-revision, corregir solo la representación documental que se puede justificar con fuentes existentes mediante DS-08; conservar identidad y referencias, regenerar Markdown con DS-09 y preparar nuevo paquete. Si la fuente tiene un conflicto sin decisión, atribuirlo, sin resolverlo. Si falta evidencia, informar el límite o solicitar acceso a la fuente ya existente; no iniciar descubrimiento. No transformar la revisión en un gate de completitud o proceso de modelado.

DS-11 debe evaluar comportamiento real con estos mecanismos y fuentes auténticas. Las pruebas sintéticas DS-10 verifican transporte de evidencia, señales observables, contrato de revisión y límites; no demuestran que un agente emita diagnósticos semánticamente correctos.

## DI-05/06

Consultar [contenido estructurado y tags](structured-content.md) para la extensión experimental. Los datos estructurados son valores copiados exactamente y las etiquetas no son relaciones ni nuevos tipos.
