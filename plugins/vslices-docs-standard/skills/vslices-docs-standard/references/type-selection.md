# DS-05 — Selección de tipos y responsabilidades abiertas

## Primero la responsabilidad, después el tipo

Antes de iniciar un artefacto, identificar qué debe reorganizar del conocimiento entregado. Elegir su familia: Document explica un target; Nexus compone perspectivas sobre un target; Continuity Path organiza un recorrido mediante un grafo. La familia no depende de que exista un tipo registrado.

Consultar el catálogo ligero, sin cargar todas las definiciones:

```sh
python scripts/catalog.py
python scripts/catalog.py --family document
python scripts/catalog.py --family nexus
python scripts/catalog.py --family path --type domain-context
```

El resultado deriva de los inventarios validados y conserva la identidad del manifiesto fijado. Para Documents presenta la pregunta raíz; para Nexus, scopes, perspectivas recomendadas e interrogantes opcionales; para Paths, propósito y pregunta raíz. Recuperar la definición completa únicamente cuando se seleccione. No confundir idénticos identificadores en familias distintas (por ejemplo viability Document explica la viabilidad de un target; viability Path navega condiciones y elementos que permiten sostenerlo).

Escoger la perspectiva que realmente corresponda. Si dos perspectivas responden responsabilidades distintas, considerar dos artefactos o reutilizar los existentes en lugar de crear un contenedor genérico. Por ejemplo, context ubica el target; scope delimita su alcance; structure organiza sus elementos; behavior explica qué debe ocurrir; consistency expresa lo que debe mantenerse coherente. La orientación de continuidad contextualiza la selección, pero no exige crear cada tipo sugerido.

## Typeless (experimental)

Typeless es una instancia válida de cualquiera de las tres familias sin una definición normativa registrada, **no un tipo llamado typeless**, una cuarta familia ni la opción por defecto. Usarlo solo cuando las responsabilidades existentes no representen adecuadamente la responsabilidad que se desea documentar. Revisar primero tipos pertinentes y artefactos reutilizables. Registrar una razón concreta de la diferencia de responsabilidad (no «no hay tiempo», «guardar todo aquí» o «el tipo es desconocido»). No pedir aprobación humana por defecto ni abrir un proceso de descubrimiento para llenar el artefacto.

Los mecanismos comprueban que la responsabilidad y la razón sean explícitas y no vacías; **no pueden probar que sean semánticamente adecuadas**. La revisión debe contrastarlas con los tipos disponibles y las fuentes. No exigir una lista artificial de todos los tipos descartados.

- Document: registrar explícitamente la asociación sin perspectiva normativa, conservar target y declarar la pregunta raíz propia. La respuesta conserva las mismas reglas de fragmentos, citas y referencias.
- Nexus: declarar el propósito concreto de composición acerca del target, sin raíz obligatoria; las preguntas opcionales y las referencias conservan sus contratos.
- Continuity Path: conservar la continuidad entregada, declarar una pregunta raíz propia y construir el mismo grafo sustentado. No solicitar hijos de una definición inexistente.

```python
from artifacts import operate
from interrogation import start_document
from composition import start_nexus, start_path

# registry, ids, continuity, question, purpose and reason come from the task.
operate(registry, "register", "custom-doc", "document", "payment", typeless=True)
doc = start_document(registry, "custom-doc", continuity,
                     question=question, reason=reason)
nexus = start_nexus(registry, "custom-nexus", continuity, None,
                    purpose=purpose, reason=reason)
path = start_path(registry, "custom-path", continuity, None,
                  question=question, reason=reason)
```

Nexus y Path deben tener previamente sus asociaciones registradas. En Document, el registro DS-03 conserva `perspective: null` como ausencia explícita de tipo. En las instancias typeless se omiten `type` y `definition`, y se guarda `typelessReason`. La pregunta raíz propia tiene texto e ID de instancia, no un ID de definición fabricado. Una instancia con tipo registrado conserva la procedencia normativa exacta; no acepta opciones typeless simultáneas. Una cadena desconocida se rechaza, nunca se convierte automáticamente en ausencia de tipo.

Para preparación manual de un Document:

```sh
python scripts/authoring.py payment behavior
python scripts/authoring.py payment --typeless --question "Pregunta propia" --reason "Diferencia concreta"
python scripts/artifacts.py --registry targets.json register custom-doc --kind document --target payment --typeless
```

No cambia la autoridad normativa. DS-06 incorpora estas alternativas a la [persistencia experimental](persistence.md); DS-07 [verifica su integridad estructural](validation.md). El catálogo se actualizará automáticamente al sustituir los inventarios con definiciones verificadas. La ampliación propuesta en [Docs Standard PR #5](https://github.com/vslices/docs-standard/pull/5) ya está fijada en los inventarios experimentales (27 Documents, 15 Nexus y 19 Paths); no se trata como parte de main.
