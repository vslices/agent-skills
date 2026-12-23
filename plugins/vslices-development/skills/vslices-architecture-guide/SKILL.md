---
name: vslices-architecture-guide
description: Comprender y aplicar la distribución de responsabilidades de soluciones VSlices entre Services, Products, Composition y dependencias. Usar para decidir ownership, integración, contratos entre participantes, repositorios, despliegue, migraciones transversales y regresiones de solución; no imponer este patrón a sistemas ajenos ni sustituir el modelado de la solución o el desarrollo interno.
---

# VSlices Architecture Guide

Version: `0.1.0-preview.2`

## Autoridad y alcance

Consultar la [orientación de Framework](https://github.com/the-alive-lab/vslices/blob/main/products/framework/README.md), el [patrón Service–Product–Composition](https://github.com/the-alive-lab/vslices/blob/main/products/framework/service-product-nexus.md) y los contratos vigentes de los participantes (por ejemplo, RESPONSIBILITIES.md). Distinguir decisión aprobada, propuesta, realización observada y verificación. Esta guía no reasigna ownership ni obliga a distribuir sistemas. Para diseñar una solución aún no determinada, usar System Realizations Modeling cuando corresponda; para su organización interna, consultar vslices-development-guide.

## Distribución por responsabilidad

- **Service:** posee responsabilidad funcional reutilizable, reglas, garantías y estado bajo su autoridad. Ofrece capacidades privadas a Products autorizados mediante contratos identificables. Distinguir identidad del producto consumidor y del usuario originador cuando corresponda; no trasladar autoridad por transporte. No confundir servicio con API, repositorio, proceso o base de datos.
- **Product:** posee experiencia, procesos propios, coordinación entre capacidades y significado de sus representaciones. No duplica invariantes, hechos ni custodia de escritura de Services. Una lectura que combine varias fuentes puede pertenecer al Product.
- **Composition:** reúne participantes, recursos, configuración y versiones para ejecutar y verificar un escenario reproducible. No posee reglas funcionales ni realizaciones de sus participantes. No confundir Composition (antes Nexo operacional) con Nexus documental de Docs Standard ni con Hosting interno.
- **Dependency:** ofrece mecanismos reutilizables sin adquirir autoridad funcional. Un recurso operacional no se vuelve una biblioteca ni Service por estar disponible en un escenario.

Separar ownership semántico, repositorio, proyecto, proceso, despliegue y recurso. No exigir microservicios, bases separadas, HTTP, una Composition por participante ni despliegue por proyecto. Justificar la separación por necesidades y consecuencias observables.

## Contratos entre participantes

- Localizar dueño de los hechos, reglas, escritura, experiencia, consultas y verificación. Examinar contratos, alcance de acceso, errores, condiciones y garantías antes de modificar una frontera.
- El Product posee tanto el significado de sus Queries como su realización: mapeos, DDL, vistas o proyecciones persistidas cuando existan, migraciones y ciclo de vida. El Service posee sus tablas, invariantes, escrituras y migraciones propias. La coexistencia física no transfiere ownership ni concede accesos. Una capacidad de lectura interna del Service no es una Query representacional del Product.
- Composition configura recursos, permisos autorizados, disponibilidad y secuencia de instalación; comprueba compatibilidad. No crear vistas de Product desde migraciones de Service ni de Composition. Para deuda histórica, coordinar una transferencia con versiones, permisos mínimos, preservación de consumidores y pruebas; no eliminar artefactos en uso unilateralmente.
- Compartir dependencias solo tras comprobar identidad de responsabilidad y contrato, no por parecido nominal. Mantener dependencias internas bajo el participante propietario.

## Integración y publicación

- Leer contratos actuales y código antes de modificar. Identificar consumidores afectados; operar desde la Composition pertinente cuando exista, modificando el repositorio propietario, fijando revisiones concretas. Los nombres de rama y un CI local verde no garantizan integración.
- Verificar contratos versionados entre participantes (SQL, HTTP u otros), migraciones reales, escenarios E2E y fallos parciales, con entorno y evidencia reproducibles. Usar navegador cuando sea necesario para experiencia, no para todo contrato.
- Para la política de publicación de Serviu, reunir resultados de todas las composiciones consumidoras afectadas; el pipeline del servicio propietario debe consolidarlos. Fallido, omitido, cancelado, pendiente o desconocido no acredita aprobación. No afirmar que este pipeline exista sin comprobarlo.
- Diferenciar versión remota, candidata evaluada, adoptada y desplegada. No promover gitlinks o autodeploy que eludan la compuerta aplicable.
- Aplicar las decisiones de Layout, SQL Server y revisión de fuentes de [casos de consumidores](references/consumer-cases.md) solo en su ámbito. No reproducir layouts históricos como normas universales.

Explicar decisiones relevantes con responsabilidad, beneficio esperado, costo/riesgo y evidencia. Si no se puede consultar un contrato o ejecutar una prueba, declararlo sin inventar garantías. Consultar [fuentes y razones](references/sources-and-rationale.md) para contrastar significado y procedencia.
