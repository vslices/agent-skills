# Turno persistente 3 — DI-07/08

Base: e092dccc9f8c07c59f30f88c093814fd3c83821f. DI-07: 8a9f6a4c1ec7a8560968afd11766e0b7a2110146. DI-08: 21088a1662f31c9f1946b0c2faa409a4b041ea41.

## Decisiones

- Un JSON estructurado y un tag no identifican por sí solos una grilla. Se añade perfil explícito system-realizations-grid-v1 dentro del formato genérico de DI-05. El contrato del perfil preserva origen y registros; no crea modelo semántico nuevo. Exportaciones antiguas sin perfil siguen legibles como JSON genérico y pueden reexportarse de la revisión original. Un lector anterior estricto no admite la nueva propiedad.
- Docs Standard consume la exportación suministrada, verifica igualdad exacta, clasifica por kind y usa las operaciones documentales existentes para revisar conservando ID de fragmento y anexos. No ejecuta SRM, no elige revisión ni declara suficiencia. El perfil por sí solo no prueba que un tercero no haya recortado la selección; la cobertura de registros incidentes pertenece al exportador y se prueba con la salida real. Las relaciones transitivas pueden exigir consultas adicionales.
- KR enumera tags, filtra por intersección exacta, target UUID y perspectiva; localiza grillas por perfil, contextId y elementId, y recupera el bloque completo por identidad documental. Devuelve hermanos, limitaciones, contexto, referencias declaradas y otras preguntas navegables. Referencias entrantes mediante operación existente. No infiere significado o vigencia.
- Caché kr08-v4: tags en resumen compacto derivado, no nuevo modelo ni índice semántico. Auto recompone observaciones, cached no usa la versión anterior. Mantener invariantes de frescura y no escritura canónica.
- Plugins SRM, DS, KR incrementados a 0.1.0-preview.3. Distribución e instalación efectivas siguen DI-13.

## Verificación

CI #203 aprobado sobre DI-07 (50904905471). Prueba transversal tests/test_realization_grid_interoperability.py usa SRM CLI real, APIs de autoría y edición de Docs Standard y procesos independientes de Knowledge Reader. Fixture sintético de tres familias con relaciones, propuesta y pregunta, anexos, limitación y relación documental, fuente fuera del alcance y temporalmente ausente, clasificación/tag sin perfil, revisión explícita, caché y snapshot. Compara registros contra sus citas y conjuntos esperados, y sobres de lectura entre native/auto/cached. Comprueba ausencia de mutaciones por lector y conservación de IDs, otros documentos y anexos. No constituye ejecución de código .NET ni evaluación de agentes reales.

Registrar resultado del CI y performance en issue/PR antes de marcar cierre. DI-09–11 consumen estos contratos para implementación especializada. DI-14 mantiene validación integral de realización, distribución y regresión semántica.
