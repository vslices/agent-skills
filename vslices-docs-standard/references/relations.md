# Relaciones documentales y agrupaciones temáticas

## Finalidad

La documentación debe poder ayudar a **detectar y anticipar problemas potenciales** al encontrar significados compartidos, dependencias, influencia y posibles efectos entre artefactos. Una relación directa es una afirmación contextual, no una propagación causal demostrada; un tag sugiere pertenencia semántica a un ámbito, no dependencia.

## Dos mecanismos complementarios

- **Tags**: etiquetas breves y consistentes que agrupan artefactos alrededor de temas reconocibles, por ejemplo `identidad`, `cuentas` o `tenancy`. Mantener un vocabulario humano comprensible; evitar sinónimos arbitrarios. Los documentos pueden compartir varios tags. Compartir tag no establece impacto ni relación directa.
- **Relaciones explícitas**: indicar un `target` identificable, una `relation` que exprese cómo se vinculan los artefactos y una razón verificable o referencia al conocimiento que justifica el vínculo. La dirección y el sentido no se pueden asumir como reversibles. No inventar relaciones por mera proximidad temática. No imponer vocabulario cerrado de `relation` en v1.

## Convención provisional de front-matter para Markdown

Si no existe Tooling compatible, se puede utilizar lo siguiente en una **instancia concreta**:

```yaml
---
artifact:
  kind: document
  type: consistency
metadata:
  tags:
    - cuentas
    - tenancy
  relates:
    - target: ../vocabulary/identidad.md
      relation: depende-de
      reason: La interpretación de la cuenta presupone el significado documentado de identidad
---
```

Solo `artifact.kind` y `artifact.type` corresponden al modelo mínimo confirmado de Document front-matter. `metadata.tags` y `metadata.relates` son extensiones **operacionales y experimentales de este skill**, pues el estándar vigente mantiene los campos relacionales en estado diferido. No declarar que Tooling los valida o recorre. Conservar además enlaces legibles en el cuerpo del Path, y referencias a fuentes cuando sea relevante.

En un Nexus o Path la sintaxis concreta puede variar; no asignarles una identidad de front-matter normativa inexistente. Lo que importa es que la **representación resultante** sea navegable y verificable.

## Revisión orientada a impactos

Al producir o actualizar un documento:

1. Inspeccionar otros documentos semánticamente pertinentes, comenzando por relaciones explícitas existentes y luego por tags compartidos como candidatos de exploración.
2. Registrar relaciones cuando el contenido aporte evidencia suficiente de su naturaleza y dirección. Separar `relacionado-con` genérico de `depende-de`, `delimita`, `influye-en`, `contradice` u otros términos concretos; no fingir una ontología universal.
3. Conservar las fuentes de cada afirmación material. Si una relación es hipotética, identificarla como tal o no registrarla como establecida.
4. Ante un cambio, ofrecer una **lista de artefactos candidatos a revisión** y las razones de esa selección, sin asegurar que todos serán afectados ni ejecutar una propagación automática de impactos.
5. Evitar ciclos de referencias imposibles de navegar, referencias inexistentes, destinos ambiguos y tags convertidos tácitamente en aristas causales.

No realizar el mecanismo candidato `Documentary Reinterpretation` aquí; eso requiere una coordinación e interpretación propias. El skill atómico Docs Standard **conserva la base documental** que puede permitir su aplicación futura.
