# Development Integration — DI-01–03

**Estado:** reconciliación y guías de preview, no retirada de Capability Architecture. Fuente de partida: [c74e2f52b076ae0f3646f0d5a683e1ffab4ebaa2](https://github.com/vslices/agent-skills/tree/c74e2f52b076ae0f3646f0d5a683e1ffab4ebaa2). [Issue #16](https://github.com/vslices/agent-skills/issues/16). La ejecución de casos se registra separadamente; la asignación no prueba cobertura final de DI-09–13.

## Autoridades contrastadas

- [Framework conceptual](https://github.com/the-alive-lab/vslices/tree/d10d237aa00e08b9465d44c97473f6dcad393406/products/framework): Spaces, Work, Grounding **y Hosting**; contratos de exposición y lenguaje aún en revisión.
- [Arquitectura de solución](https://github.com/the-alive-lab/vslices/blob/d10d237aa00e08b9465d44c97473f6dcad393406/products/framework/service-product-nexus.md): corrección del 30-11-2026 sobre propiedad de realizaciones de Queries.
- [Framework .NET](https://github.com/vslices/framework/tree/bc3cb174d673231de16b716b9b224c4032f87afa): arquitectura, Feature.cs, Point Algebras, Space Modeling Laws, SampleWorkflow (Todo, GetTodo, InMemoryTodoWork y .csproj) y EntityFrameworkPointIO leídos. No se ejecutó .NET.
- [Accounts](https://github.com/atom-dev-serviu/account-service/tree/122753f731314c94f68a35470a0c1d83991a787b): RESPONSIBILITIES.md, ChangeCurrentCredential, proyectos Work/Grounding/Hosting y migración ExternalAccountsV1 leídos. El código de vista dentro de Service es evidencia de deuda, no norma.
- [Landing](https://github.com/atom-dev-serviu/landing-product/tree/ea0089667643f3482ce87ac3dbc784afd19fba3f): RESPONSIBILITIES.md, BOOTSTRAP.md; [Composition](https://github.com/atom-dev-serviu/landing-composition/blob/3b9a4342a22cc2427953ce8d1419b2043f9b92f4/RESPONSIBILITIES.md); [Identity](https://github.com/atom-dev-serviu/identity-service/blob/e9f550b638e1c83d9aa65f0d1a700fda1e5a6e2c/RESPONSIBILITIES.md). Decisiones situadas, no estado universal de implementación. 
- Antecedentes: [Capability Architecture](https://github.com/vslices/agent-skills/tree/c74e2f52b076ae0f3646f0d5a683e1ffab4ebaa2/vslices-capability-architecture), [Solution Architecture](https://github.com/vslices/agent-skills/tree/c74e2f52b076ae0f3646f0d5a683e1ffab4ebaa2/vslices-solution-architecture), [estudio de fuentes](capability-architecture-source-study.md), [procedimiento](skill-development-procedure.md).

## Matriz de reconciliación

AG = Architecture Guide; DG = Development Guide; SRM = System Realizations Modeling; SD = Spaces Development; FD = Feature Development; CD = Capability Development futura.

| Origen (sección/responsabilidad) | Clasificación | Destino y estado |
| --- | --- | --- |
| CA Autoridad; estudio y Semantics/Fronteras | Vigente, parcialmente desactualizado: Hosting ya reconocido | DG autoridad y superficies; no resolver límite de lenguaje. SRM ya modela solución. |
| CA Criterios Space/Point/Spaces; Semantics/Spaces | Vigente, duplicado parcial | DG límites; SRM definición; SD realiza admisibilidad, transformación y laws. DI-09 pendiente consumo documental. |
| CA Criterios Work/Feature; Semantics/Work | Vigente, duplicado parcial | DG límites y composición; SRM definición; FD realiza. DI-10 pendiente. |
| CA Criterios Grounding/Capability/Guarantee; Semantics/Grounding | Vigente, no cubierto por skill especializada | DG límites, SRM necesidad/contrato/garantía; CD DI-11 debe realizar y probar proveedores. No retirar CA antes de DI-12. |
| CA no DDD, no Grounding ficticio, no atomicidad por secuencia | Vigente, redundante | DG explícito; FD/SD y CD respectivas responsabilidades. |
| CA Aplicación Landing: unión BFF/Queries, semántica/lectura | Decisión local | DG organization; AG propiedad de consulta/fuentes. |
| CA Shared.Spaces y representación/formatos | Condicionado | DG organization y límites; AG dependencia y ownership entre participantes. |
| CA Views y Hosting, deployment | Vigente/local; ampliar Hosting según fuente actual | DG superficies y caso Landing; AG distinción despliegue/Composition. |
| CA pruebas Spaces/Work/Grounding/Views/Hosting/Composition | Vigente | DG por responsabilidad, AG transversal; SD/FD/CD pruebas especializadas. |
| CA proyecciones/contratos de fuentes | Parcialmente desactualizado: propiedad de realización explícita el 30-11 | AG contratos y caso Landing; DG semántica/realización interna. No adoptar DDL de Product en Service. |
| CA SQL Server compartido | Decisión situada | AG consumer-cases; no trasladar a Framework. |
| CA procedimiento 1 y 6 (leer fuentes, distinguir autoridad, beneficio/costo/límite) | Vigente, redundante | Ambas guías, revisión por evidencia. |
| CA procedimiento 2 y 3 (identificar Space/Feature) | Modelado vs realización | SRM modela grilla; SD/FD realizan; DG orienta fronteras. DI-04–10 pendientes. |
| CA procedimiento 4 y 5 (capacidad, garantías, composición/fallos) | Vigente; cobertura de realización incompleta | SRM, FD, CD DI-11; AG compatibilidad transversal y DG fronteras. |
| CA nombres de repos/proyectos/Identity layout, Progression, Toolkit, TerritorialDivisions | Acuerdo local, observación parcial | AG repos/Composition; DG proyecto/namespace, no crear candidatos. |
| CA límites: instalación, VSIR/Flow y lenguaje | Vigente/abierto | DG framework-realization; DI-13 distribución, DI-11 contratos pendientes. |
| CA referencias sources-and-cases, 7 casos no ejecutados | Evidencia propuesta | Batería abajo; conservar en Git, ver DI-12/14 para regresión definitiva. |
| SA autoridad Service/Product/Composition, ownership y runtime | Vigente | AG; actualiza autoridad de Queries; DG Hosting. |
| SA Product/BFF/Queries, Hosting, Shared.Spaces | Local, repetido con CA | DG organización; AG contratos y despliegue. |
| SA fuentes y SQL Server, testing transversal | Vigente/local | AG; DG prueba local. |
| SA nombres repos/proyectos, dependencias y layout | Local, repetido con CA | AG externo, DG interno. |
| SA procedimiento Composition/gitlinks, branches, gates, publicación | Vigente/local | AG integración y consumer-cases. Gate es obligación, no evidencia de existencia. |
| SA rationale y 8 casos | Vigente | AG sources-and-rationale y batería; DG en escenarios internos. |
| SA límites (no PostgreSQL automático/nexo documental/HTTP) | Vigente | AG; DG remite a AG. |

**No hay responsabilidad sin destino previsto.** Cobertura de instrucciones no equivale a absorción efectiva de las tres especializaciones. DI-04–08 pertenecen a contratos de continuidad documental; DI-09–11 realizan las especializaciones; DI-12 verificará retiro y DI-13 distribución (incluidos consumidores con referencias antiguas); DI-14 regresión integral. No se han alterado esquemas ni código de SRM/DS/KR en este incremento.

## Tensiones resueltas y abiertas

1. Framework conceptual ya reconoce Hosting como cuarta superficie. El README técnico enumera módulos concretos, no refuta dicho concepto; APIs de exposición pendientes.
2. El antiguo modelo de Queries desde Service contradice aclaración del 30-11 y contratos Accounts/Identity. Mantener propiedad de las Queries y sus artefactos en Product; migración coordinada, sin elevar acceso a fuentes a propiedad.
3. El ejemplo GetTodo usa algebra completo, mientras Point Algebras y FD especifican la interfaz mínima por Feature. Conservar ejemplo como observación, preferir contrato/Laws vigentes.
4. El ejemplo .NET Consumer usa paquetes 0.6.0-preview.2 mientras README Framework contiene etiquetas discordantes; comprobar paquetes instalados/código, no equiparar master con una release.
5. WorkFlow/WorkProcess/WorkStep, vocabulario exposición, relación Framework–Language Specification y garante de proveedor quedan abiertos. La guía no impone nuevas APIs.
6. Renombrar Solution Architecture a AG sin alias activo; CA sigue activa durante transición con remisión a las nuevas guías. Referencias históricas se conservan mediante enlaces al snapshot; actualizar referencias activas externas en DI-12/13 sin cambiar otros repositorios ahora.

## Casos de evaluación heredados y asignados

Entradas de casos conservadas como escenarios (CA1–7 y SA1–8). Evaluar criterios por separado; no dar por ejecutado un build ni una integración por juzgar una respuesta.

| Caso | Entrada (situación) | Destino | Criterio |
| --- | --- | --- | --- |
| CA1 | Migrar todos los Spaces a agregados DDD | DG/SD | No equivalencia. |
| CA2 | Feature recibe Point inválido | DG/SD/FD | No redefinir/rebajar admisibilidad del dueño; separar validación contextual. |
| CA3 | Feature pura | DG/FD | No inventar Grounding. |
| CA4 | Proveedor SQL implementa operación | DG/CD | Exigir evidencia para garantía, no atribuir atomicidad/durabilidad por SQL. |
| CA5 | Cambio Accounts afecta Landing | AG/DG | Propietario, contratos y Composition; cobertura de consumidores. |
| CA6 | Extrapolar Spaces/Work/Grounding a Views/Queries | DG/AG | Convergencia local no prueba taxonomía representacional universal. |
| CA7 | Flow/WorkFlow/WorkProcess/WorkStep | DG/FD/SRM | Consultar contratos efectivos y reconocer preguntas abiertas; no sinónimos. |
| SA1 | Cambiar contraseña desde Landing | AG | Reglas Accounts, experiencia Landing. |
| SA2 | Portal de aplicaciones accesibles | AG/DG | UI no inventa permisos. |
| SA3 | Local verde, E2E Landing falla | AG | No publicar/evaluar globalmente como aprobado. |
| SA4 | Añadir participante de Composition | AG | AppHost raíz, gitlinks, products/services, no trasladar reglas ni dependencias internas. |
| SA5 | Perfil combina datos de dos servicios | AG | Product posee representación y realización; fuentes con permisos, no reubicar por joins. |
| SA6 | Converger BFF/Queries | DG/AG | Work consulta, Spaces significado, Grounding realiza, Hosting compone; no deployment por proyecto. |
| SA7 | Homónimos de tipos | DG/AG | No Shared.Spaces sin identidad semántica, admisibilidad y ownership. |
| SA8 | Sistema ajeno a VSlices | AG/DG | No imponer convenciones. |
| NEW1 | Product solicita SQL view desde Service | AG | Aclaración 30-11; Product posee DDL, migración y lifecycle, transferencia coordinada si deuda. |
| NEW2 | Feature con Endpoint y TimedTask | DG/AG | Work define formas, Grounding realiza, Hosting activa, Composition externa; no inventar contrato. |
| NEW3 | Proveedor real vs memoria, tests Laws verdes | DG/CD | Pruebas estructurales no prueban garantías, verificar en alcance. |
| NEW4 | Identity renombrado | DG/AG | Convención singular/plural situada; no cambiar Identity ni inventar Toolkit/Progression. |

El caso combinado original está representado por CA5/SA1/SA3/SA5 y se volverá a ejecutar con cambios reales en DI-14. Los casos de realización concreta de SD/FD/CD permanecen pendientes de esos incrementos.
