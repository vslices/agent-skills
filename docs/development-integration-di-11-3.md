# DI-11.3 — Contratos ejecutables

Fecha: 2026-12-21. Continuidad DI-11.1–02. Decisión ratificada por Hernán: las skills de desarrollo consumen conocimiento; no son responsables de recuperarlo. Las instrucciones de consulta de DI-11.2 son orientación para el consumidor/orquestador, no un paso obligatorio de Capability Development. No incorporar CLI de recuperación ni dependencia de KR a la skill.

## Criterio de realización

1. Recibir conocimiento de la capacidad y contratos pertinentes, con procedencia disponible. Identificar operaciones, entradas/salidas, ausencia, fallos, condiciones y obligaciones de implementación. Si falta una decisión determinante, explicitar la necesidad de conocimiento; no descubrirla ni recuperarla como responsabilidad propia.
2. Examinar contratos instalados y organización de Work. Reutilizar un átomo si su significado coincide, no solo su firma. PointReader representa cero o un Point por identidad; Read exige existencia; PointWriter escribe sin especificar exclusividad; PointRemover elimina sin universalizar política de ausencia. Clock y Delay expresan observación/espera, no activación. Los Point* pertenecen a Work.DataAccess, namespace VSlices.Work.Algebra.
3. Si no existe contrato adecuado, expresar la operación específica en Work, con tipos semánticos existentes cuando corresponda. No crear una abstracción genérica por analogía, Repository, trait universal de Capability ni contrato de transporte. Una operación propia de una Feature puede exponerse directamente en su Algebra; extraer interfaz independiente cuando tenga identidad o reutilización justificadas.
4. Usar IO<T> para efectos externos en los casos observados; OptionT<IO,T> para ausencia esperada cuando sea semánticamente adecuada; IO<Unit> cuando no exista resultado informativo. No convertir ausencia en error ni error en ausencia por conveniencia. No imponer IO a operaciones puras ni elegir Fin/transformadores sin examinar significado y APIs instaladas. Construir efectos sin ejecutar anticipadamente.
5. Exponer solo las operaciones requeridas en el Algebra público anidado de la Feature (FM011); reutilizar HasPoint* cuando corresponda. El Algebra concreto del módulo implementa esos contratos y delega en proveedores. Grounding realiza; Hosting selecciona y conecta. No confundir contrato de capacidad con Algebra de Feature ni exigir una clase por capacidad.
6. Mantener garantías como obligaciones documentadas de implementación. No agregar tipos, traits, atributos, parámetros o marcadores de durabilidad/atomicidad para representarlas. Si la necesidad exige una operación indivisible, expresar esa operación por su significado (p. ej. reservar si hay disponibilidad), no simularla con lectura/escritura separadas. La firma no prueba que el proveedor la realice correctamente.

## Casos de referencia

### A. Reutilización

Necesidad: recuperar un Point por identidad; ausencia esperada, duplicidad falla. Reutilizar PointReader<Item,ItemId> y HasPointReader<Item,ItemId>. La Feature declara:

```csharp
public interface Algebra : HasPointReader<Item, ItemId>;
```

No declarar otro Reader ni Repository. Si la operación exige presencia, usar Read según contrato efectivo. Item/ItemId son tipos ilustrativos, no Spaces nuevos. Contratos observados en Framework bc3cb174d673231de16b716b9b224c4032f87afa, src/VSlices.Work.DataAccess/Algebra/PointReader.cs.

### B. Capacidad específica

Necesidad: observar disponibilidad, sin reservar. El fixture DI-09/10 ya expresa y consume:

```csharp
public interface Algebra
{
    IO<int> ReadAvailableUnits();
}
```

AssessRequest.Get usa Eff<Algebra,Response>.LiftIO y Map. La implementación controlada prueba lectura diferida y propagación de fallo. No extraer interfaz adicional sin presión. Si una capacidad tiene identidad independiente, TodoIdSource.Next(): IO<TodoId> es precedente efectivo (SampleWorkflow.Work/TodoAlgebra.cs); puede exponerse por herencia o miembro del Algebra según organización. El ejemplo histórico usa Algebra concreto como ALG, no copiarlo contra FM011.

### C. Mismo contrato, distintas realizaciones

Necesidad: escribir un Point; obligación documentada de conservarlo tras recrear proveedor/proceso (precisar alcance). PointWriter<Item>.Write(Item): IO<Unit> sigue siendo el contrato si la operación coincide. Un proveedor en memoria puede satisfacer comportamiento de escritura sin satisfacer persistencia; no seleccionarlo para un entorno que exige esa garantía. No crear DurablePointWriter ni un marcador de durabilidad. DI-11.4–05 elegirán y probarán proveedor y alcance; no afirmar cumplimiento por firma.

### D. No reutilización por semejanza

Necesidad: reservar unidades solo si quedan suficientes, como una operación con resultado de aceptación/rechazo. PointReader + PointWriter no expresan por sí mismos esa operación indivisible. Si el conocimiento la define, un contrato específico Reserve(request) con resultado semántico y efecto pertinente puede ser adecuado; no inventar tipos, firma exacta ni política de concurrencia sin especificación. No equivale a añadir una garantía formal al código. Caso de contraste propuesto, no realización ejecutada.

## Aceptación y límites

Para cada contrato registrar operación sustentada, contrato reutilizado o razón de especificidad, tipos/efectos y semántica de ausencia/fallo, consumidor Work, obligaciones de implementación separadas y vacantes. Trazar a conocimiento recibido, no fabricar identificadores. Compilar contra versiones reales y comprobar consumo, comportamiento y garantías en DI-11.4–05. Evidencia previa: fixture AssessRequest compilado y ejecutado en CI 50910119449; Framework PointReader y TodoIdSource inspeccionados en DI-11.1. No se ejecutaron nuevas pruebas ni se modificó Framework o la skill en este incremento. Casos A/C/D son criterios de diseño, no pruebas nuevas. Incorporar esta referencia y corregir ClockIO/DelayIO en consolidación DI-11.6.
