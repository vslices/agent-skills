# Evidencia de capacidades y garantías

Precisar primero la obligación y su alcance (qué operación, proveedor, entorno, intervalo, fallos y recursos). Separar requerido, implementado, observado, no verificado y contradicho. No transformar una garantía no comprobada en incumplimiento ni en cumplimiento. La disponibilidad de una operación no demuestra comportamiento o garantía.

| Propiedad | Evidencia pertinente según contrato |
| --- | --- |
| Consumo | Compilar consumidor Work contra paquete/revisión efectivos; probar operación desde Algebra/Feature cuando corresponda. |
| Comportamiento | Éxito, identidad, ausencia opcional/lectura requerida, errores, datos inválidos, mapeo y sustitución. Comprobar efectos diferidos y ejecución observada. |
| Persistencia | Escribir y leer con un proveedor distinto tras recreación o reinicio en el ámbito requerido. Un reinicio normal no simula crash o pérdida de energía. |
| Atomicidad | Ejercitar alcance real, fallos intermedios, rollback y observación externa; si hay varios participantes, no presumir una transacción compartida. |
| Concurrencia | Probar intercalaciones pertinentes, colisiones/aislamiento y resultado esperado. Una colección concurrente no demuestra atomicidad de Feature. |
| Contratos externos | Probar motor, migraciones, permisos y datos/versiones reales o representativos. Compatibilidad entre consumidores exige evidencia de Composition; no basta una prueba local o esquema inventado. |

Las Modeling Laws de Features/Spaces prueban estructuras seleccionadas, no comportamiento ni garantías. Proveedores controlados permiten probar Work; no acreditan garantías operacionales del proveedor real. Evitar garantías ficticias al proveedor en memoria si su alcance no las incluye. Si un requisito no se puede demostrar, expresarlo como límite y revisar elección de mecanismo.

## Evidencia situada

En [fixture de desarrollo de capacidades](https://github.com/vslices/agent-skills/tree/71264b68778ae18987b1d321232a2de3de2a4640/tests/capability-development), PointReader/Writer son reutilizados, EntryIdSource es específico, MemoryEntries y FileEntries implementan contratos comunes. [CI #7](https://github.com/vslices/agent-skills/actions/runs/50928514976) ejecutó 47 PASS: muestra de 32 identificadores, deferred IO, ausencia/fallo, roundtrip, reemplazo, recreación, errores y lectura/escritura en procesos independientes. FileEntries cumple solo la obligación probada de persistir tras reinicio normal en mismo directorio; no atomicidad ante crash, concurrencia, pérdida de energía o unicidad global. El chequeo de fallas acepta excepción, no clasificación exhaustiva. No es una prueba de una Feature completa ni instancia universal de Framework.

## Informe mínimo

Por operación/correspondencia: fuente e interpretación, contrato efectivo y versión (reutilizado o específico con razón), consumidor, proveedor y mecanismo, obligaciones de implementación, casos positivos/negativos y resultados observados, límites y revisión necesaria. Entregar acompañantes y reporte JSON de hallazgos del contrato común; no inventar un mecanismo de garantías ni escribir documentación desde desarrollo. Un diagnóstico de integridad no certifica semántica.
