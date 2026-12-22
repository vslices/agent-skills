# Relaciones documentales y agrupaciones temáticas

## Finalidad

La documentación debe poder ayudar a **detectar y anticipar problemas potenciales** al encontrar significados compartidos, dependencias, influencia y posibles efectos entre artefactos. Una relación directa es una afirmación contextual, no una propagación causal demostrada; un tag sugiere pertenencia semántica a un ámbito, no dependencia.

## Dos mecanismos complementarios

- **Tags**: etiquetas breves y consistentes que agrupan artefactos alrededor de temas reconocibles, por ejemplo `identidad`, `cuentas` o `tenancy`. Mantener un vocabulario humano comprensible; evitar sinónimos arbitrarios. Los documentos pueden compartir varios tags. Compartir tag no establece impacto ni relación directa.
- **Relaciones explícitas**: indicar un `target` identificable, una `relation` que exprese cómo se vinculan los artefactos y una razón verificable o referencia al conocimiento que justifica el vínculo. La dirección y el sentido no se pueden asumir como reversibles. No inventar relaciones por mera proximidad temática. No imponer vocabulario cerrado de `relation` en v1.

## Contrato persistido: `metadata.relates`

[Docs Standard front-matter](https://github.com/vslices/docs-standard/blob/main/documents/front-matter.md) define **`metadata.relates` como contrato documental persistido** para vínculos directos justificados entre Documents, no como extensión experimental del skill. Cuando exista una relación directa respaldada por conocimiento, representarla:

```yaml
---
artifact:
  kind: document
  type: consistency
metadata:
  tags: [cuentas, tenancy]
  relates:
    - target: ../vocabulary/identidad.md
      relation: depende-de
      reason: La regla de la cuenta presupone el significado documentado de identidad
---
```

Cada entrada requiere **`target`**, **`relation`** y **`reason`** no vacíos:

- `target`: ruta relativa POSIX a un Document existente dentro del mismo espacio documental, resoluble desde la carpeta del documento origen. Rutas absolutas, URLs externas y placeholders no cumplen este contrato local.
- `relation`: predicado semántico direccional de **origen hacia destino**; vocabulario abierto. No suponer simetría ni transitividad.
- `reason`: justificación específica del conocimiento que fundamenta esa arista, con procedencia cuando esté disponible. No repetir solo el nombre de la relación.

El campo puede omitirse cuando **no existen relaciones directas justificadas**: no generar vínculos especulativos para cumplir una cuota. Mover documentos requiere actualizar los enlaces entrantes y verificar destinos. La ruta es un localizador, no una identidad inmutable.

`metadata.tags` permanece como **convención operacional de agrupación temática** de este skill, no reemplaza `metadata.relates` ni adquiere semántica causal. Para Nexus y Paths no inventar una identidad de front-matter que el estándar aún no definió; conservar relaciones mediante enlaces navegables.

Verificar **(1)** presencia de campos y resolución de rutas y **(2)** justificación semántica de cada arista por separado. Un enlace funcional no demuestra que la relación es verdadera.

## Revisión orientada a impactos

Al producir o actualizar un documento:

1. Inspeccionar otros documentos semánticamente pertinentes, comenzando por relaciones explícitas existentes y luego por tags compartidos como candidatos de exploración.
2. Registrar relaciones cuando el contenido aporte evidencia suficiente de su naturaleza y dirección. Separar `relacionado-con` genérico de `depende-de`, `delimita`, `influye-en`, `contradice` u otros términos concretos; no fingir una ontología universal ni declarar un efecto causal establecido.
3. Conservar las fuentes de cada afirmación material. Si una relación es hipotética, identificarla como tal o no registrarla como establecida.
4. Ante un cambio, ofrecer una **lista de artefactos candidatos a revisión** y las razones de esa selección, sin asegurar que todos serán afectados ni ejecutar una propagación automática de impactos.
5. Evitar ciclos de referencias imposibles de navegar, referencias inexistentes, destinos ambiguos y tags convertidos tácitamente en aristas causales.

No realizar el mecanismo candidato `Documentary Reinterpretation` aquí; eso requiere una coordinación e interpretación propias. El skill atómico Docs Standard **conserva la base documental** que puede permitir su aplicación futura.

## Preview.2 — persistencia JSON y proyección DS-09

El contrato anterior distingue la relación normativa de la convención temática operacional. En preview.2, la referencia tipada del JSON es la única instancia canónica; [DS-09](projection.md) proyecta metadata.relates solo para relaciones directas de Document typed a Document typed con destino mapeado. Las relaciones granulares conservan sus anclas en la vista; no ampliar su responsabilidad. DI-06 incorpora `tags` opcional al JSON canónico experimental; proyectar únicamente etiquetas suministradas a metadata.tags en Document typed y al cuerpo en otras familias. No afirmar promoción normativa. Consultar [contenido estructurado y tags](structured-content.md). La revisión de candidatos a impacto sigue sin propagación automática.
