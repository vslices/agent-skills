# Casos de consumidores — Serviu

## Landing, Accounts e Identity

Consultar [Landing Product](https://github.com/atom-dev-serviu/landing-product/blob/main/RESPONSIBILITIES.md), [bootstrap](https://github.com/atom-dev-serviu/landing-product/blob/main/BOOTSTRAP.md), [Account Service](https://github.com/atom-dev-serviu/account-service/blob/main/RESPONSIBILITIES.md), [Identity Service](https://github.com/atom-dev-serviu/identity-service/blob/main/RESPONSIBILITIES.md) y [Landing Composition](https://github.com/atom-dev-serviu/landing-composition/blob/main/RESPONSIBILITIES.md).

- Cambio de credencial: Accounts posee las reglas y la mutación; Landing posee experiencia, intención de producto y feedback. Portal: Landing presenta aplicaciones conforme a contratos de catálogo/autorización, no inventa permisos en UI.
- Accounts/Identity Hosting exponen comandos de mutación; GET operacionales health/ready no son consultas de negocio. Esta política es local, no una prohibición universal de lectura de Services.
- Landing posee lectura de perfil y la realización de sus Queries, incluso cuando combina Accounts e Identity. Las fuentes externas no se convierten por ello en datos propios. La política del 30-11-2026 corrige la publicación previa de vistas de consumo desde Service: migraciones V1 existentes son deuda histórica; preservar acceso mínimo y compatibilidad hasta transferencia coordinada. Ver [transferencia](https://github.com/atom-dev-serviu/payment-request-composition/issues/8).
- Una sola base SQL Server para Landing, Accounts e Identity en desarrollo, QA y PROD es una condición local de operabilidad; los esquemas conservan custodia separada. Ante propuesta de separación física detener adopción, identificar joins, garantías, permisos, migraciones y fallos, proponer desarrollo compensatorio y repetir pruebas. PostgreSQL del experimento Ticket Support no sustituye esta decisión.
- En integración usar SQL Server real aislado, migraciones auténticas de los servicios y la realización candidata del Product; verificar tipos, columnas, nulabilidad, empresa opcional, asociaciones, permisos y materialización; registrar versiones. Mocks y esquemas sintéticos son útiles localmente pero no acreditan ese contrato. Probar HTTP y recorridos pertinentes; navegador solo cuando aporta evidencia.
- Si la creación de identidad y la creación de cuenta se separan y la segunda falla, reconocer estado parcial y estudiar conciliación; no asumir rollback distribuido.

## Layout de Composition (acuerdo de Landing)

Mantener AppHost y archivos .NET habituales en raíz; montar participantes como submódulos/gitlinks bajo products/ y services/ según su responsabilidad. Aspire referencia proyectos y recursos sin absorber código. Mantener dependencias internas dentro del repositorio de su dueño (TerritorialDivisions era código directo bajo identity-service/dependencies/, no submódulo de Composition). Repositorios de dominio en singular según la convención del consumidor. Para cambios transversales preferir rama homónima solo en repos modificados; fijar commits, no ramas ni latest.

Una estructura objetivo no demuestra que la migración esté terminada. Recuperar versiones y participantes actuales; no congelar el listado inicial de Landing como único escenario posible. Hosting ensambla cada participante; Composition verifica el conjunto.

## Gate de publicación

CI local no autoriza publicación de un Service común. Identificar composiciones consumidoras afectadas; verificar contratos y escenarios contra revisiones/gitlinks exactos. Si no existe gate agregador del propietario, registrar verificaciones ejecutadas y faltantes, no aprobar globalmente. No presentar una prueba aislada como evidencia de compatibilidad global.
