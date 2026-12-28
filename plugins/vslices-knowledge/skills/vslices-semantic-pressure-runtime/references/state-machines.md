# Máquinas de estados — realización v1

## Separaciones

Una **respuesta** tiene estado persistido; la **pregunta** deriva su estado, y la **actividad** tiene fase separada. Ni el interés del agente, ni la reapertura, ni una sospecha modifican el conocimiento. Una respuesta **Partial** o **Answered** cuenta como aceptada; solo una puede coexistir por pregunta. Una hipótesis del agente empieza como `Pending`, nunca como `Answered`.

## Transiciones de respuesta

| Origen | Destino permitido | Requisito |
| --- | --- | --- |
| nueva | `Pending` | autoría, procedencia, texto, ID |
| `Pending` | `Rejected` | decisión documentada; conservar texto |
| `Pending` | `Partial`, `Answered` | decisión y suficiencia confirmadas; ninguna otra aceptada |
| `Pending` | `Absorbed` | aprobación e integración textual en respuesta aceptada de la misma pregunta |
| `Partial`, `Answered` | `Partial`, `Answered` | revisión y suficiencia confirmadas; conservar texto y estado previos |
| `Partial`, `Answered` | `Incongruent`, `Incorrect` | incompatibilidad/invalidez confirmada; texto comienza «No hay respuesta aún» |
| `Incongruent` | `Incorrect`, `Partial`, `Answered` | constatación o corrección aprobada |
| `Incorrect` | `Partial`, `Answered` | corrección aprobada |
| `Rejected`, `Absorbed` | ninguna | terminal en v1; una nueva alternativa obtiene ID nuevo |

`Absorbed` significa **incorporación**, no rechazo. Conserva propuesta, autor, texto y vínculo `absorbedInto`; la respuesta vigente conserva su ID y registra el texto anterior. El `currentAnswerId` indica qué respuesta está vigente, también mientras se examina su incongruencia o error. Nunca derivar la vigencia por posición del array.

## Estado derivado de la pregunta (precedencia)

1. Respuesta aceptada `Answered` + `effect=invalidatesQuestion` → `InvalidQuestion`. No permitir `Partial` invalidante.
2. Respuesta aceptada `Answered`/`Partial` → `Answered`/`Partial`.
3. Sin aceptada, `currentAnswerId` con `Incorrect` → `IncorrectAnswer`.
4. Sin aceptada, `currentAnswerId` con `Incongruent` → `Incongruent`.
5. Sin vigente con propuesta `Pending` → `Pending`.
6. Resto, incluso solo rechazadas → `Unanswered`.

Las respuestas aceptadas tienen efecto `answersQuestion` por defecto; `invalidatesQuestion` es una afirmación explícita sobre la **pregunta**, no una respuesta incorrecta. Las citas a respuestas rechazadas o preguntas desconocidas son válidas estructuralmente, pero su interpretación textual debe ser honesta.

## Otras transiciones

- Orientación: no confirmada → `Confirmed` con aprobación. Una edición de texto confirmada desconfirma la orientación y devuelve la actividad a `awaitingOrientation`.
- Actividad: `awaitingOrientation` → `exploring` al confirmar orientación; `exploring` ↔ `awaitingApproval`; cualquiera de esas dos → `closureProposed`; `closureProposed` → `exploring` o `closed`, esta última solo con aprobación explícita.
- Consecuencia: `Pending` → `Approved` o `Rejected`. Una aprobada requiere todas sus dependencias aprobadas. Rechazar una consecuencia no borra su propuesta ni actualiza ningún resumen.

## Casos fronterizos y costos

- La operación de absorción cambia dos respuestas en **una revisión atómica**.
- Las dependencias de consecuencias se comprueban a nivel de IDs; la validez semántica de cada dependencia corresponde al agente y usuario.
- La terminalidad de `Rejected` y `Absorbed` y los nombres de precedencia son decisiones técnicas de v1. No inferir su obligatoriedad metodológica.
- El validador puede rechazar dos aceptadas, una cita colgante y pérdida de historia visible. No demuestra que una respuesta aceptada sea verdadera.
