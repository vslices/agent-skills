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

## Discernimiento antes de materializar una arista

**No trasladar directamente predicados entre entidades del dominio a relaciones entre documentos.** `Cuenta participa en Tenant` es una proposición del dominio; por sí sola no demuestra que `participacion.md participa-en tenancy.md`. Los Documents conservan conocimiento **sobre** esas entidades, no se convierten en ellas.

Para cada relación candidata:

1. **Explicar el conocimiento de origen y destino** que se conecta, sin usar únicamente los nombres de los archivos o los sujetos que describen.
2. **Distinguir el nivel semántico:** ¿la frase describe conceptos del dominio o dependencia/contraste/derivación entre afirmaciones documentadas? Reescribir la relación al nivel documental o descartarla.
3. **Probar la dirección y el alcance:** si cambia la afirmación concreta del documento destino, ¿qué parte del conocimiento origen merecería *examinarse*, y por qué? Si solo comparten vocabulario, usar tags o un enlace de navegación, no afirmar dependencia.
4. **Considerar selectividad:** plantear un cambio localizado; justificar al menos un candidato material a revisión y un documento que no necesita revisión, si existe evidencia suficiente. No exigir que todo grafo sea disperso ni penalizar densidad justificada, pero rechazar conexiones completas construidas por comodidad.
5. **Persistir solo relaciones defendibles:** elegir predicado direccional preciso, `target` existente y `reason` que explique el conocimiento conectado. Los vínculos navegacionales legítimos pueden ser más débiles que una dependencia; no etiquetarlos falsamente como dependencia o impacto.

**Contraejemplo — relación entre entidades disfrazada de relación documental**

```yaml
# Incorrecto: el motivo se refiere a conceptos, no al vínculo entre Documents.
metadata:
  relates:
    - target: tenancy.md
      relation: participa-en
      reason: La cuenta participa en un tenant
```

**Ejemplo contextual — vínculo entre conocimientos**

```yaml
# Solo si el contenido de ambos documentos realmente respalda la razón.
metadata:
  relates:
    - target: tenancy.md
      relation: depende-de
      reason: Las reglas de participación aquí expuestas presuponen la definición de frontera y autoridad del tenant conservada en tenancy.md
```

**Contraejemplo — proximidad temática sin dependencia**

Dos documentos que hablan sobre acceso pueden compartir el tag `acceso`; si sus reglas no dependen una de otra, no crear arista solo para conectar todo el grafo. Una relación `relacionado-con` solo es útil si explica una conexión **más informativa** que el tag compartido.

**Límite:** imaginar un cambio hipotético permite identificar candidatos a revisión, no demostrar efectos causales ni ejecutar Documentary Reinterpretation.

## Autoría asistida de vínculos dirigidos

Para vincular A (emisor) con B (receptor), **preferir el [script auxiliar](../scripts/README.md) cuando exista ejecución de Python**, tanto para un único vínculo como para dos direcciones independientemente justificadas. No esperar a que el grafo sea grande: una sola modificación puede equivocarse en rutas relativas, repetir una entrada al reintentar o alterar por accidente campos existentes. Se inspira en el ciclo **discovery → update → discovery** de VSlices CLI, pero **no es** un comando oficial de Tooling. Este procedimiento se aplica únicamente a Documents en Markdown con el contrato `metadata.relates`.

- A → B requiere su propio predicado y `reason` que fundamente el significado documental.
- B → A es **opcional**: su predicado y razón son una afirmación **distinta** que debe justificarse independientemente. No deducir el inverso del predicado A → B por diccionario, por proximidad ni por orden espacial.
- Materializar las dos direcciones en una invocación es una comodidad transaccional, **no** una regla de simetría del estándar.
- El script verifica estructura y rutas y muestra un dry-run antes de aplicar; el agente sigue siendo responsable de examinar la evidencia y la pertinencia de las relaciones.
- Una relación bidireccional escrita no prueba causalidad ni mejora automáticamente la selectividad: utilizar los tests de impacto para decidir su utilidad.

Por ejemplo, `participa-en` y `contiene` pueden ser predicados **si** describen efectivamente la conexión entre los conocimientos documentados. El script no puede convertir automáticamente `cuenta participa en tenant` en `participacion.md participa-en tenancy.md`.

## Revisión orientada a impactos

Al producir o actualizar un documento:

1. Inspeccionar otros documentos semánticamente pertinentes, comenzando por relaciones explícitas existentes y luego por tags compartidos como candidatos de exploración.
2. Registrar relaciones cuando el contenido aporte evidencia suficiente de su naturaleza y dirección. Separar `relacionado-con` genérico de `depende-de`, `delimita`, `influye-en`, `contradice` u otros términos concretos; no fingir una ontología universal ni declarar un efecto causal establecido.
3. Conservar las fuentes de cada afirmación material. Si una relación es hipotética, identificarla como tal o no registrarla como establecida.
4. Ante un cambio, ofrecer una **lista de artefactos candidatos a revisión** y las razones de esa selección, sin asegurar que todos serán afectados ni ejecutar una propagación automática de impactos.
5. Evitar ciclos de referencias imposibles de navegar, referencias inexistentes, destinos ambiguos y tags convertidos tácitamente en aristas causales.

No realizar el mecanismo candidato `Documentary Reinterpretation` aquí; eso requiere una coordinación e interpretación propias. El skill atómico Docs Standard **conserva la base documental** que puede permitir su aplicación futura.
