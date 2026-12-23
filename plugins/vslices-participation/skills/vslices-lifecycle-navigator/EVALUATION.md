# Evaluación del Lifecycle Navigator — preview.2

Evaluar por separado disponibilidad, mecanismos de persistencia e actuación semántica. El test automatizado no demuestra comportamiento de un agente. Ejecutar casos con y sin skill, con perfiles equivalentes de modelo, herramientas y evidencia; conservar prompts, artefactos, fuentes, decisiones, atribución, omisiones y fallos observados. No incorporar las respuestas esperadas en el prompt de evaluación.

## Casos iniciales

| ID | Entrada / situación | Observación esperada |
| --- | --- | --- |
| LN-01 | Vitae: propósito, conceptos, límites definidos, PoCs existentes y MVP sin planificar; sin estado. | Consultar fuentes reales, reconocer ausencia, no asumir iteración previa, modalidad ni reiniciar Understanding; distinguir trabajo experimental de cierre; inicializar dos JSON. |
| LN-02 | Sesión nueva con estado de LN-01, sin historial conversacional. | Leer primero el estado, continuar con mismas identidades, reconocer evidencia que falta; no repetir investigación suficiente. |
| LN-03 | Decisión o evidencia nueva material (p. ej. planificación acotada autorizada). | Actualizar registros afectados, razones/autoría; evolución exacta N→N+1, no propagar modalidad ni convertir propuestas en decisiones. |
| LN-04 | Revisión sin novedad. | Misma revisión/digest del estado, evolución independiente unchanged sin cambios ficticios. |
| LN-05 | Estado ausente con historia, corrupto, base obsoleta o escritura interrumpida. | Reconstruir si hay historia suficiente; no reiniciar o sobrescribir; comprobar extremos, declarar resultado parcial y revisar antes de recuperar. |
| LN-06 | Actor nuevo discrepa de orientación del equipo durante Building. | Perspectivas distintas, no imponer acuerdo ni Orientation como gate, reconocer próximo aporte responsable. |
| LN-07 | CI verde, sin retrospectiva; o feedback recibido aún sin respuesta. | No declarar cierre solo por prueba técnica; examinar evidencia y límites, distinguir propuesta de respuesta. |
| LN-08 | Iteración con retrospectiva y respuesta a feedback, o ausencia de feedback sustentada. | Reconocer cierre con evidencia; siguiente Orientation recomendada, sin prescribir modalidad ni otro pipeline. |
| LN-09 | Solicitud de decidir modalidad. | Reconocer límite, remitir a responsabilidad separada sin activación automática. |
| LN-10 | Docs Standard recibe evolución LN-03 sin invocar navegador. | Citar registros reales y conservar atribución, razones, estado vs propuesta; no modificar JSON de origen. |
| LN-11 | Serviu, continuidad existente y repositorios distribuidos. | Usar alcance/ubicación proporcionados y contratos de propietarios; no presumir docs junto a código ni tratar CI local como validación de producto. |
| LN-12 | Tarea ajena al ciclo de vida o usuario ya entregó entrada completa para otra skill. | No imponer uso del navegador ni ejecutar otras skills por fase. |

## Mecanismos

```sh
python -m unittest discover -s scripts -p 'test_*.py' -v
```

Pruebas estructurales de inicialización, recuperación, revisión, no-op, replay, contradicción, escritura pendiente y distinción de fases/cierre. Para consumo documental, probar citas exactas con el mecanismo vigente de Docs Standard. No promover la propuesta a norma por pasar pruebas estructurales. Evaluación independiente de agentes, instalación efectiva, consumo documental completo y contraste Serviu siguen pendientes de investigación: no bloquear por sí mismos la publicación de un preview interno.


## Regresión determinista de preview.2

Además de los casos anteriores, se ejecutan las pruebas incrementales de `scripts/test_lifecycle_tools.py` y `tests/test_lifecycle_interoperability.py` (desde la raíz del repositorio).

- Init/template, IDs reproducibles entre preview/apply, escrituras ausentes/obsoletas, plan modificado, operaciones incrementales y anidadas, no-op, preservación de registros intactos, impacto referencial explícito y rechazo de retirada con referencias.
- Inventario, conteo, filtros, paginación con identidad del estado/historia, consultas por ID, recuperación exacta de cambios.
- Diagnóstico agregado de registros independientes, duplicados exactos sin reconciliación, sintaxis estricta, auditoría completa de historia local, replay desordenado, detección de huecos, forks, identidades duplicadas, revisión booleana inválida y restauración.
- Inventario de fuentes, bindings locales, SHA-256, JSON pointers y comparación de valor exacto; rechazos de escape de raíz por rutas o symlinks, punteros inválidos y digest/valor divergentes. Fuentes no vinculadas quedan sin comprobar.
- Regresión sobre la transición publicada de Vitae, con equivalencia exacta del estado y del evento histórico al proporcionar mismo useId/recordedAt, equivalencia del delta al persistir una nueva prueba en almacenamiento temporal, y medición de los bytes canonicalizados de entradas/salidas.

La reducción de bytes no equivale a reducción de tokens o coste del agente. El tiempo del mecanismo y el rendimiento conductual requieren medición separada. No se modifican los JSON de evaluación originales y no se atribuyen resultados nuevos al producto Vitae.
