---
name: vslices-docs-standard
description: Realizar o continuar una continuidad documental usando VSlices Docs Standard cuando el usuario solicita documentar conocimiento, organizar artefactos o ejecutar un Continuity Path. Guiar la selección explícita del recorrido, conservar conocimiento disponible y faltante en Documents y Nexus, establecer relaciones documentales y tags, y entregar una representación navegable. La primera versión soporta domain-context. No activar Semantic Pressure, definir nuevos Paths ni inventar conocimiento.
---

# VSlices Docs Standard — primera realización

## Responsabilidad y límites

Realizar una **continuidad buscada** mediante artefactos que permitan conservar, consultar y continuar conocimiento. No limitarse a producir archivos: conservar preguntas pertinentes, relaciones, procedencia, temas compartidos y carencias materiales. Esta capacidad es **atómica**: no conducir Semantic Pressure, no coordinar otros skills, no propagar impactos como si se hubiera validado un mecanismo de reinterpretación.

Docs Standard define tipos y preguntas; el usuario y sus fuentes aportan conocimiento y autoridad; el agente propone organización y documentación. No presentar una realización Markdown provisional como contrato normativo de Tooling.

## Flujo de ejecución

1. **Reconocer la continuidad.** Preguntar «¿Qué continuidad quieres realizar, continuar, respetar o iniciar?» solo si no está suficientemente expresada. Cuando el usuario ya la manifestó, reconstruirla brevemente sin repetir información ni atribuirle objetivos nuevos.
2. **Ofrecer elección explícita.** Presentar `domain-context` como la única opción soportada en esta v1 **solo si es pertinente**, junto con su propósito, y permitir al usuario seleccionarla o rechazarla, aunque sea la única alternativa. No imponerla silenciosamente. Si ya fue seleccionada explícitamente en la sesión, continuar. Si no encaja, explicar el límite sin inventar nuevos Continuity Paths; esa capacidad pertenece a una evolución futura.
3. **Recuperar las definiciones.** Leer [domain-context.yml](references/domain-context.yml), [documents.yml](references/documents.yml) y, cuando corresponda, [capability-nexus.yml](references/capability-nexus.yml). Consultar [fuentes y autoridad](references/sources.md). Son una instantánea de las definiciones propietarias, no una redefinición; contrastar con el estándar vigente si es accesible.
4. **Recuperar el conocimiento.** Revisar fuentes e instancias existentes antes de decidir qué crear o actualizar. Si se recibe un JSON de Semantic Pressure, utilizarlo como **fuente** de respuestas, resúmenes, historia, citas y consecuencias; no ejecutar ese skill ni depender de su presencia. Distinguir conocimiento aceptado, interpretaciones, hipótesis, propuestas, decisiones y desconocidos. No deducir que un estado formal garantiza verdad externa.
5. **Recorrer el Path según la continuidad.** Elegir preguntas y conexiones pertinentes; el árbol es un espacio de navegación, no un formulario completo ni un orden obligatorio. Identificar qué se conoce, qué se conoce parcialmente, qué falta y qué no aplica. Utilizar documentos o Nexus recomendados **solo cuando ayuden**, reutilizando los existentes. No crear una instancia por pregunta ni completar todas las recomendaciones. Consultar [autoría progresiva](references/authoring.md).
6. **Documentar desde la pregunta base.** Cada Document responde a la pregunta raíz vigente de su tipo, con la organización interna que el agente juzgue útil. En esta v1 **no exigir ni generar automáticamente las preguntas hijas** de su definición; la respuesta puede usar apartados libres. Para un Nexus, conservar una composición navegable de perspectivas alrededor de un target, principalmente mediante referencias, sin copiar los Documents completos.
7. **Registrar carencias y relaciones mientras se escribe.** Conservar conocimiento faltante relevante **en el lugar adecuado**: dentro del Document si limita su respuesta; en la instancia del Path si afecta el recorrido sin justificar un Document. Diferenciar lo desconocido de lo no aplicable. Identificar tags para temas compartidos y relaciones directas justificadas entre artefactos con destinos resolubles. Seguir [relaciones y tags](references/relations.md).
8. **Materializar y verificar.** Crear o actualizar archivos, incluido un **punto de entrada navegable del Continuity Path**, cuando las herramientas y permisos lo permitan. En ausencia de Tooling compatible, usar Markdown y front-matter provisional documentado, sin exigir nombres de carpetas. Verificar que enlaces, preguntas base, fuentes, relaciones, atribuciones, carencias y continuidad se reconstruyan; no sobreescribir conocimiento anterior sin distinguir el cambio. Si no se pueden guardar archivos, entregar contenido completo y comunicar el límite.
9. **Entregar evidencia.** Indicar qué continuidad se cubrió, qué artefactos quedaron, qué preguntas del recorrido aportaron conocimiento, qué permanece desconocido y qué relaciones permiten revisar posibles impactos. No declarar completitud porque se visitaron todas las preguntas: las no pertinentes no son deuda documental.

## Garantías

- No fabricar respuestas, autorizaciones, decisiones, consumidores de dominio, efectos ni enlaces. No completar documentos por simetría.
- Distinguir **conocimiento conocido, parcial, desconocido, cuestionado y no aplicable**; describir la carencia sin iniciar automáticamente exploraciones para resolverla.
- Conservar **procedencia concreta** hasta preguntas/respuestas fuente cuando esté disponible; una propuesta no se convierte en determinación por figurar en un documento.
- `recommendations` del Continuity Path y Nexus son orientación **no obligatoria ni exhaustiva**. Un artefacto puede contribuir a varias preguntas y una pregunta puede relacionarse con varios artefactos.
- Los **tags agrupan por semántica compartida**; no sustituyen relaciones directas ni prueban dependencias. Las **relaciones** permiten identificar candidatos de influencia, revisión e impacto; no prueban automáticamente efectos causales.
- No añadir una nueva definición normativa de Path o Document ni activar Semantic Pressure. La generación autónoma de Paths está diferida en [issue #4](https://github.com/vslices/agent-skills/issues/4).

Usar [casos de evaluación](EVALUATION.md) para revisar la primera experiencia real antes de extender la semántica o los mecanismos.
