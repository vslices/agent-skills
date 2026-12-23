# Organización y decisiones de consumidor

## Módulos y dependencias

En .NET, agrupar las Features por módulo coherente, con su contrato de capacidades y runtime concreto según Framework vigente. La composición entre módulos no transfiere significado, ownership ni garantías. Las referencias de proyecto exponen dependencias de código, no el orden de ejecución. Consultar [Work model](https://github.com/vslices/framework/blob/master/docs/feature-model.md) y [Point Algebras](https://github.com/vslices/framework/blob/master/docs/point-algebras.md) para contratos efectivos; la skill especializada de Feature gobierna detalles de realización. 
Una Dependency técnica puede vivir dentro del participante propietario. No extraer un proyecto por simetría ni imponer Shared.Spaces sin comparar significado, admisibilidad y dueño.

## Identity Service

Consultar [RESPONSIBILITIES.md](https://github.com/atom-dev-serviu/identity-service/blob/main/RESPONSIBILITIES.md). Convenio operacional: repositorio por dominio singular (identity-service); proyectos .csproj y namespaces base por dominio plural (Identities.Spaces / Work / Grounding / Hosting y, si se adopta, Toolkit). Preservar conceptos individuales como Identity. En renombrados revisar directorios, .csproj, RootNamespace, ProjectReference, imports, archivos de solución, tests, pipelines y documentación.

La organización acordada usa src/Identities.Spaces, src/Identities.Work, src/Identities.Grounding, src/Identities.Hosting y tests/Identities.Tests.Regression. Progression es una intención experimental; no crearla ni crear Toolkit o EntryPoints automáticamente. TerritorialDivisions era código directo en dependencies/ del servicio, no un participante operacional por estar en una carpeta. Confirmar estado actual antes de una migración.

## Landing Product (estructura objetivo del 31-10-2026)

Consultar [bootstrap](https://github.com/atom-dev-serviu/landing-product/blob/main/BOOTSTRAP.md) y [contrato](https://github.com/atom-dev-serviu/landing-product/blob/main/RESPONSIBILITIES.md).
- Landing.Spaces: significado propio de lectura y Points utilizados por las experiencias; representaciones coherentes sin trasladar invariantes de Accounts/Identity.
- Landing.Work: todas las Features de consulta y coordinación procedentes de BFF y Queries, también cuando una consulta es simple. No convertir Spaces en casos de uso.
- Landing.Grounding: mecanismos y mapeos de las capacidades de acceso y proyección propias del Product. El Product conserva ownership de realización; Architecture Guide delimita fuentes y acceso externo.
- Landing.Views: experiencia y representación. Landing.Hosting: DI y runtime del producto; juntos como unidad desplegable ordinaria, salvo necesidad concreta (cliente móvil nativo, por ejemplo).
- Shared.Spaces y Shared.Views: evaluar semántica/admisibilidad o responsabilidad visual realmente compartidas, no similitud sintáctica. No confundir representaciones de tipos con preferencias contextuales de formato, cultura o unidad.

BFF/Queries/Views.Host históricos son fuente de código y obligaciones; no la estructura objetivo ni evidencia de migración culminada. La convergencia de Features de consulta en Work no implica que Views sea Space, que toda proyección sea un Point ni que el Framework haya cerrado el modelo representacional interno para todo Product. No extrapolar la taxonomía automáticamente.

## Razón y costo

Spaces conserva autoridad de admisibilidad, a costo de explicitar criterios y evidencia. Work hace examinable comportamiento y composición, pero expresar obligaciones no prueba su realización. Grounding permite contrastar alternativas concretas y garantías, a costo de implementación y observación. Hosting concentra configuración y ciclo de vida, sin convertirse en dueño funcional. Separarlos físicamente puede reducir acoplamiento o introducir complejidad; elegir según presión real.
