# Reorganización de distribución

Se separa identidad de Skill de identidad de plugin. Nuevos paquetes preview.1, sin cambio de contratos funcionales. Correspondencia:

- vslices-lifecycle-navigator → vslices-participation
- vslices-modality-navigator → vslices-participation
- vslices-participation-guide → vslices-participation
- vslices-semantic-pressure → vslices-knowledge
- vslices-docs-standard → vslices-knowledge
- vslices-knowledge-reader → vslices-knowledge
- vslices-work-semantics-modeling → vslices-modeling
- vslices-system-realizations-modeling → vslices-modeling
- vslices-architecture-guide → vslices-development
- vslices-development-guide → vslices-development
- vslices-spaces-development → vslices-development
- vslices-feature-development → vslices-development
- vslices-capability-development → vslices-development

Resolución de Skills por identificador único en pruebas. Se conservan rutas de benchmarks históricos. Riesgo: instalaciones previas pueden requerir reinstalación; no verificado en host. CI y evaluación pendientes.
