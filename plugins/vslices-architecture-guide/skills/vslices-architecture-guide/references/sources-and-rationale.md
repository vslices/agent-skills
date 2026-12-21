# Fuentes y razones

- [Framework conceptual](https://github.com/the-alive-lab/vslices/blob/main/products/framework/README.md) y [patrón de solución](https://github.com/the-alive-lab/vslices/blob/main/products/framework/service-product-nexus.md): autoridad conceptual, incluye antecedentes históricos y corrección del 30-11-2026. No promover los ejemplos a taxonomía universal.
- [Framework especializado](https://github.com/vslices/framework): código y contratos de realización, no especificación de toda topología.
- [Contratos de consumidores](consumer-cases.md): consultar la revisión pertinente antes de ejecutar un cambio; una decisión local vigente prevalece sobre un ejemplo anterior. Una contradicción material requiere revisión explícita, no elegir arbitrariamente.

## Beneficios, costos y contraejemplos

- Service: conserva reglas y garantías reconocibles para más de una experiencia. Costo: contratos, compatibilidad y coordinación. Contraejemplo: mover reglas de credencial a Landing porque allí se invocan.
- Product: permite evolucionar representación y experiencia sin apropiarse de hechos ni escritura. Costo: coordinación, acceso a fuentes y tratamiento de fallos parciales. Contraejemplo: mover una Query de perfil a Identity solo porque lee identidades.
- Composition: evidencia reproducible de regresión transversal. Costo: ambientes, matrices E2E, versiones y coordinación de compuertas. Contraejemplo: publicar Accounts con CI local verde aunque Landing falle.
- Una dependencia reduce repetición si comparte responsabilidad real; puede aumentar acoplamiento y confundir autoridad si se extrae por parecido de nombres. Separar unidad de despliegue de frontera funcional.

Preguntar ante una ambigüedad: ¿quién define los hechos y reglas?, ¿quién define el resultado de producto?, ¿quién realiza y prueba su representación?, ¿quién comprueba compatibilidad del conjunto?
