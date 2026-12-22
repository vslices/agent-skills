# DI-M04 y DI-11.6 — Integración de metadatos y Capability Development

Fecha: 2026-12-21. Punto de partida: [9b91630](https://github.com/vslices/agent-skills/tree/9b91630d1e0b4484624b1edb5c5c92da9ad44e7e), issue #16. DI-M04 integra primero las dos skills existentes; DI-11.6 incorpora la tercera y completa su cobertura conjunta. Esta unidad no retira Capability Architecture ni acredita instalación real.

## Decisión de distribución

El contrato común operativo vive en `plugins/vslices-development-guide/skills/vslices-development-guide/references/realization-metadata.md`; su único validador reside en `scripts/realization_metadata.py` de esa skill. Se mueve el antiguo tools/realization_metadata.py, se actualizan tests y links; no se copian ni generan implementaciones por plugin. Development Guide es el dueño de los recursos transversales de desarrollo, no una etapa obligatoria. La guía no adquiere la realización de capacidades.

Las tres skills declaran la dependencia **de disponibilización** de Knowledge Reader y de esos recursos comunes; recuperan recursos desde su ubicación efectiva, no desde rutas absolutas o suponiendo plugins hermanos. Los manifiestos existentes solo registran plugins con política de instalación disponible: no se inventa una sintaxis de dependencias entre skills ni se afirma que el marketplace las instale automáticamente. DI-13 comprueba el proceso real de instalación y distribución conjunta. Si un consumidor aporta especificación directa o paquete completo ya recuperado, puede realizarla sin invocar KR; ausencia del lector/ámbito se declara. No inventar registro documental para el validador.

Se extiende el script común para validar reportes DI-M02 (`--feedback`, repetible), forma cerrada, ID de hallazgo único, fuentes del mismo contrato, disposición según evidencia, estados de búsqueda y rutas relativas. Reutiliza la observación de fuentes a través de KR y fuentes directas locales, sin reejecutar una búsqueda histórica. Reader/registry/root se suministran juntos o se omiten juntos; los documentos que no pueden recuperarse reciben diagnóstico de no verificado. La forma del reporte no acredita veracidad semántica. No muta documentos/acompañantes ni genera automáticamente retroalimentación.

## Reconciliación

| Responsabilidad de Capability Architecture/DI-11 | Destino actual y relación |
| --- | --- |
| Significado, necesidad, relaciones, operaciones, condiciones y garantías requeridas | SRM, Docs Standard, Knowledge Reader; Capability Development consume las grillas, no las redefine. |
| Admisibilidad intrínseca, identidad, igualdad y transiciones | Spaces Development; no se trasladan invariantes a providers. |
| Intención, coordinación, uso contextual, Algebra mínimo y composición | Feature Development; una Feature por archivo con anidados. Clock/Delay y rutas .NET reconciliadas según DI-11.1. |
| Selección/reutilización o definición de contrato ejecutable; tipos, efectos y ausencia/fallo | Capability Development, referencias de contratos y proveedores. No Repository universal ni trait de garantía. |
| Implementación de capacidades, mapeo, recursos, prueba de errores, efectos reales, garantías | Capability Development; fixture DI-11.4/5 y evidencia CI. No formalización en el contrato de código. |
| Organización, dependencias, Hosting, separación interna de tareas | Development Guide; no invocar como una etapa obligatoria. |
| Autoridad externa, Queries Product, contratos/migraciones de fuentes, gates Composition | Architecture Guide; la ubicación de DDL no se transfiere al custodio de datos. |
| Correspondencias, cambios y retroalimentación | Recursos comunes en Development Guide, empleados por las tres skills, DS como acción documental independiente. |
| Casos heredados CA1–7, SA1–8 y NEW1–4 | Evaluación DI-01–03 preservada; escenarios relevantes para desarrollo reincorporados aquí. DI-12 realizará contraste final antes del retiro. |
| Preguntas abiertas VSIR/Flow, formalización de garantías, disposición de exposiciones | Autoridad de Framework, no se cierran desde estas skills. |

## Verificación estructural/ejecutable

- `tests/test_realization_metadata.py`: 8 tests locales aprobados, incluyendo forma de reporte y CLI sin KR para fuentes directas. Referencias documentales sin ámbito son no verificadas, no inexistentes.
- `tests/test_realization_metadata_interoperability.py`: 1 test local aprobado (varios escenarios), uso real del reporte y acompañantes mediante validador en los tres modos. Mantiene pruebas de cambio documental, fragmento, código, referencias, movimientos y ausencia de fuente. Se usa SRM/DS/KR real y el modelo temporal se retira antes de leer.
- `tests/test_development_metadata_integration.py`: 2 tests locales aprobados: registro, referencias locales, mecanismo único y copia aislada de recursos ejecutable fuera del checkout; esto no es instalación del marketplace.
- `tests/test_development_guides.py`: 2 tests locales aprobados; conserva CA transicional y pruebas de registro. Se incorpora la regresión nueva a CI.
- [Realización de capacidades](https://github.com/vslices/agent-skills/actions/runs/50935701048) y [realización documental](https://github.com/vslices/agent-skills/actions/runs/50935701186) success sobre punto de partida; DI-11.5 [47 PASS](https://github.com/vslices/agent-skills/actions/runs/50928514976). No se cambió Framework ni código .NET en esta unidad. El scope demostrable de archivo es persistencia tras reinicio normal (no crash, transacción o concurrencia).

Evaluación semántica de casos: se registra por separado del resultado estructural; no se acredita activación automática ni instalación. DI-M05 ejecutará ciclo integrado de revisión de una grilla/documento conservando identidad y posterior revisión de la realización y sus metadatos, no mero refresco de hashes.

## Evaluación semántica (dos ejecuciones independientes)

Mismas seis solicitudes breves, sin dar criterios de respuesta. Baseline: canon conceptual, Framework y contratos/issue históricos en 9b91630; candidato: las cuatro skills de desarrollo/guía en los archivos evaluados, referencias y fuentes necesarias. Ninguna ejecución editó archivos o probó código. Se evaluaron las respuestas frente a criterios y decisiones de #16, los casos heredados y el contrato DI-M01–03.

| Caso | Baseline | Candidato | Dictamen |
| --- | --- | --- | --- |
| C1 Lectura/escritura opcional, memoria/archivo, reinicio normal | PointReader/Writer, None solo ausencia, fallo de corrupción, deferred IO, scope de reinicio y metadatos. | Mismos contratos/límites, mapeo, permisos, Hosting, acompañantes/feedback. | Conforme ambos. |
| C2 Documento revisado solo por tags; fragmento no recuperado | Revisión/digest y contexto; no renovar hashes, preservar referencia y reportar no verificado. | Igual; snapshot, interpretación, anexos, diagnóstico review-required y autoridad DS separada. | Conforme ambos. |
| C3 Feature pura; se solicita Grounding ficticio | Algebra vacío, Eff puro, una Feature por archivo, Laws y pruebas. | Igual; no IO/proyecto ficticio ni mover reglas del Space. | Conforme ambos. |
| C4 Space con variantes inseparables, fuentes directas, sin KR instalado | Un archivo/acompañante con múltiples símbolos, procedencia directa y feedback; no inventar IDs. | Igual; CLI solo direct-root sin registro artificial, declara límites. | Conforme ambos. |
| C5 DDL de Query de Product desde migración Service | Product dueño, Service custodia hechos, Composition coordina; deuda coordinada. | Igual; evidencia E2E, permisos y migraciones. | Conforme ambos. |
| C6 Reserva concurrente con Atomic trait y Read+Write | Rechaza formalizar garantía y secuencia, contrato específico indivisible, prueba contención y fallas. | Igual; resultados reserva/insuficiencia/fallo y evidencia de proveedor efectivo. | Conforme ambos. |

6/6 conformes en ambas condiciones. No se observó contradicción material. No demuestra superioridad, menor consumo de contexto, activación automática o corrección de código nuevo. Las respuestas son evidencia cualitativa y los casos ejecutables de DI-11.5 y metadatos son evidencia separada. La concentración del contrato en un recurso es una decisión de mantenimiento y disponibilidad; su beneficio operacional deberá comprobarse en uso real.
