# Contratos ejecutables y proveedores

## Elegir por significado, no por nombre

Contrastar la versión instalada con el código real. Fuentes de referencia observadas en [Framework bc3cb174](https://github.com/vslices/framework/tree/bc3cb174d673231de16b716b9b224c4032f87afa); no asumir que ese commit es la versión del consumidor.

| Contrato observado | Responsabilidad y límites |
| --- | --- |
| [PointReader](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Work.DataAccess/Algebra/PointReader.cs) | ReadOrDefault devuelve OptionT<IO,POINT>; Read deriva IO<POINT> y exige existencia. Duplicidad no es elección arbitraria ni ausencia. |
| [PointWriter](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Work.DataAccess/Algebra/PointWriter.cs) | Write devuelve IO<Unit>. No expresa inserción exclusiva, durabilidad o upsert atómico. |
| [PointRemover](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Work.DataAccess/Algebra/PointRemover.cs) | Remove devuelve IO<Unit>. Política de ausencia depende del contrato. |
| [Clock](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Work/Algebra/Clock.cs), [Delay](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Work/Algebra/Delay.cs) | Clock.Now IO<Moment>, Delay.For/Until IO<Unit>. No son scheduling ni activación. |
| [AlgebraMix](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Work/Algebra/AlgebraMix.cs) | Composición de runtimes; no es otra operación ni prueba garantía transversal. |

Point* y HasPoint* pertenecen al proyecto Work.DataAccess, namespace VSlices.Work.Algebra; verificar referencias y versión. Usar HasPoint* en el Algebra mínimo de Feature si coincide con su necesidad (por ejemplo `public interface Algebra : HasPointReader<Item, ItemId>;`). No crear un Repository para envolver el mismo contrato. Si la capacidad es específica de una Feature, declararla en su Algebra; extraer interfaz nominal cuando identidad/reutilización justifiquen hacerlo. El ejemplo efectivo [TodoAlgebra](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/examples/SampleWorkflow/SampleWorkflow.Work/TodoAlgebra.cs) declara TodoIdSource.Next; no copiar su uso histórico de Algebra concreto como ALG contra FM011.

Para efectos externos preferir IO<T> cuando corresponda; OptionT<IO,T> para ausencia semánticamente válida y IO<Unit> sin dato de resultado. No imponer IO a lo puro. Comprobar APIs de LanguageExt instaladas. Mantener el efecto diferido: crear IO no debe ejecutar una escritura o lectura; no usar None para silenciar un error. No tratar tipos de transporte como Points aceptados si el contrato requiere transformación.

## Seleccionar el mecanismo

- [InMemoryTodoWork](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/examples/SampleWorkflow/SampleWorkflow.Grounding/InMemoryTodoWork.cs) utiliza ConcurrentDictionary por instancia y generación Guid. No persiste al recrearlo; la concurrencia de la colección no acredita atomicidad de una secuencia.
- [EntityFrameworkPointIO](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Grounding.DataAccess.EFCore/EntityFrameworkPointIO.cs) ofrece proyección configurable, AsNoTracking, SingleOrNoneIO, escritura AnyIO seguida de Add/Update, SaveChangesIO y detach; no prueba un upsert atómico concurrente ni una transacción compuesta. Elegir mapeo y contrastar restricciones, acceso y esquema reales.
- [SystemTimeIO](https://github.com/vslices/framework/blob/bc3cb174d673231de16b716b9b224c4032f87afa/src/VSlices.Grounding/SystemTimeIO.cs) usa TimeProvider y token del entorno; esperas no positivas/pasadas no esperan. No extrapolar precisión o scheduling.
- Un proveedor puede implementar varias interfaces, pero no debe adquirir reglas de Spaces o decisiones de Feature. En Product, Grounding realiza proyecciones propias de Product; Service conserva hechos y autoridad de escritura. Si un contrato cruza participantes, consultar Architecture Guide y consumidores reales.
- Si una obligación exige indivisibilidad, seleccionar un contrato de operación y mecanismo que puedan cumplirla; no inferirla de varios IO. Preservar garantías requeridas como conocimiento documental. Distinción expresa: no crear DurablePointWriter, Atomic trait ni atributos de garantía para satisfacer esta skill.
