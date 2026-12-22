# DI-12 — Retiro de Capability Architecture

Snapshot anterior al retiro: [69434f5](https://github.com/vslices/agent-skills/tree/69434f5c6d93546597dc5857910daa66754a8be4/vslices-capability-architecture). Se preserva Git y el estudio de fuentes; no se crea alias activo.

## Contraste final
Se releyeron el SKILL.md anterior y sus dos referencias, la matriz DI-01–03, reconciliación DI-M04/11.6 y las referencias actuales de organización, proveedores y consumidores. Destinos:
- Autoridad Framework, distinción Language Specification, Space/Point, Work/Feature, Grounding y Hosting: Development Guide, SRM y especializaciones.
- Admisibilidad y representación: Spaces Development; intención, composición y algebra mínimo: Feature Development; contrato, proveedor y garantías verificables: Capability Development. No formalización de garantías ni equivalencia DDD.
- Landing, Shared.Spaces, consultas, DDL, fuentes, SQL Server situado, Identity, nombres y layout: Development Guide organization y Architecture Guide consumer-cases.
- Beneficio/costo/límite y preguntas Flow/VSIR abiertas: guías y autoridad Framework.
- CA1–7, SA1–8, NEW1–4: inventario DI-01–03 y evaluación histórica; DI-M04/11.6 conserva casos especializados. DI-M05 [CI documental](https://github.com/vslices/agent-skills/actions/runs/50939201116) y [funcional](https://github.com/vslices/agent-skills/actions/runs/50939201269) verdes. El caso combinado sigue en DI-14.

Los diez entrypoints distribuidos no contienen referencias activas a los identificadores antiguos; marketplace ya no los registraba. Se retiran los cuatro archivos de la skill raíz, se actualiza README, se corrige la referencia temporal DI-11 de Development Guide y se invierte la regresión de presencia transicional. La evidencia histórica no se reescribe. No se modifican consumidores externos; su reconciliación e instalación efectiva corresponden a DI-13. La prueba estructural no acredita comportamiento autónomo. Cierre sujeto a CI del candidato.
