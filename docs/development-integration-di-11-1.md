# DI-11.1 — Investigación y reconciliación

Fecha: 2026-12-21. Alcance: lectura de fuentes, no diseño de mecanismos ni implementación de skill. Framework fijado a [bc3cb174](https://github.com/vslices/framework/tree/bc3cb174d673231de16b716b9b224c4032f87afa); agent-skills a [71f059e](https://github.com/vslices/agent-skills/tree/71f059ea4699c0e0f85d315e876a7ac30d67e318).

## Inventario efectivo

| Fuente relativa a Framework | Contrato / realización | Semántica y límites |
|---|---|---|
| src/VSlices.Work.DataAccess/Algebra/PointReader.cs | PointReader<POINT,ID>, HasPointReader | ReadOrDefault: OptionT<IO,POINT>; Read: IO<POINT> derivado, ausencia excepcional. Duplicidad debe fallar, no seleccionar arbitrariamente. |
| src/VSlices.Work.DataAccess/Algebra/PointWriter.cs | PointWriter<POINT>, HasPointWriter | Write: IO<Unit>; no especifica inserción exclusiva, upsert atómico ni durabilidad. |
| src/VSlices.Work.DataAccess/Algebra/PointRemover.cs | PointRemover<POINT,ID>, HasPointRemover | Remove: IO<Unit>; política de ausencia no universalizada. |
| src/VSlices.Work/Algebra/Clock.cs y Delay.cs | Clock.Now: IO<Moment>; Delay.For(Duration<double>), Until(Moment): IO<Unit> | Observación y espera; no scheduling ni activación. |
| src/VSlices.Work/Algebra/AlgebraMix.cs | AlgebraMix de 2–7 componentes | Composición de runtimes, no capacidad adicional ni garantía. |
| src/VSlices.Grounding/SystemTimeIO.cs | SystemTimeIO : Clock, Delay | TimeProvider, IO diferido, espera con token de entorno; duración no positiva y momento pasado no esperan. |
| src/VSlices.Grounding.DataAccess.EFCore/EntityFrameworkPointIO.cs | PointReader, Writer, Remover | Proyección configurable o Direct; AsNoTracking/SingleOrNoneIO; escritura AnyIO seguida de Update/Add, SaveChangesIO y detach; eliminación ausente no-op. No upsert atómico bajo concurrencia demostrado. |
| examples/SampleWorkflow/SampleWorkflow.Work/TodoAlgebra.cs | TodoIdSource.Next: IO<TodoId>; TodoAlgebra | Capacidad específica del consumidor, composición de átomos y fuente de identidad. |
| examples/SampleWorkflow/SampleWorkflow.Grounding/InMemoryTodoWork.cs | Implementa los tres Point* y TodoIdSource | ConcurrentDictionary por instancia, generación Guid y Transform de TodoId. No persistencia tras recrear instancia; concurrencia de colección no prueba atomicidad de Features. |

Los Point* pertenecen al proyecto Work.DataAccess aunque su namespace sea VSlices.Work.Algebra. No confundir namespace con paquete. Una implementación puede realizar varias capacidades; no imponer clase por capacidad ni Repository. El contrato contiene operaciones y tipos, con semántica documentada; la decisión de Hernán excluye formalización de garantías en tipos/traits/anotaciones, no elimina las obligaciones semánticas existentes.

## Evidencia existente (inspección, no reejecución)

- tests/VSlices.Grounding.EntityFrameworkCore.Tests/EntityFrameworkPointIOTests.cs: pruebas PostgreSQL de ausencia opcional, lectura requerida, creación, actualización, eliminación, mapeo proyectado y consumo desde Feature. No prueban reinicio del servidor, concurrencia ni atomicidad de secuencia.
- tests/VSlices.Grounding.EntityFrameworkCore.Functional.Tests/FunctionalEfCoreIntegrationTests.cs: terminales, agregaciones, mutaciones, operaciones directas y commit/rollback comprobados con nuevos contextos. La existencia de operaciones transaccionales no convierte PointWriter o una Feature en transacción.
- tests/VSlices.Grounding.Tests/SystemTimeIOTests.cs: TimeProvider fijo y esperas no positivas/pasadas; no prueba precisión temporal general ni cancelación positiva.
- agent-skills/tests/realization-development: DI-09/10 prueba capacidad específica ReadAvailableUnits con proveedor controlado y fallo propagado. No acredita Grounding real.

## Reconciliación de responsabilidades

| Responsabilidad heredada | Destino |
|---|---|
| Significado, necesidad, operaciones, condiciones y garantías requeridas | SRM; Docs Standard conserva; KR recupera |
| Admisibilidad intrínseca, identidad y evolución | Spaces Development |
| Intención, condiciones contextuales, Algebra mínimo, composición y efectos | Feature Development |
| Selección/reutilización o definición de contrato de operación, proveedor concreto, mapeo, comportamiento y evidencia de garantías | Capability Development (pendiente) |
| Organización interna, Grounding vs Hosting, dependencias y pruebas por superficie | Development Guide |
| Autoridad entre Services/Products, Queries, Composition y compatibilidad externa | Architecture Guide |
| Formalización de garantías en código | Investigación futura de Framework, excluida de DI-11 |

Contrastar vslices-capability-architecture/SKILL.md (ubicación histórica raíz), plugins/vslices-development-guide y vslices-architecture-guide, plugins/vslices-feature-development. La skill Feature Development todavía enumera ClockIO/DelayIO aunque el código fijado declara Clock/Delay; registrar corrección para consolidación, no modificar en este incremento. El ejemplo histórico ExerciseRecord usa Algebra concreto directamente y no demuestra cumplimiento de FM011 actual: reutilizar evidencia de comportamiento, no copiar su estructura como norma.

## Salida y pendientes

Inventario suficiente para DI-11.2–03. Casos candidatos: reutilizar PointReader/Writer, capacidad específica TodoIdSource o ReadAvailability, contraste de proveedor memoria vs almacenamiento persistente con obligación explícita y prueba de reapertura. Selección experimental definitiva pendiente DI-11.4. No se han inspeccionado todos los repositorios consumidores externos; SampleWorkflow y fixture DI-09/10 son consumidores situados. No se ejecutaron nuevas pruebas ni se modificó Framework. No retirar Capability Architecture hasta DI-12.
