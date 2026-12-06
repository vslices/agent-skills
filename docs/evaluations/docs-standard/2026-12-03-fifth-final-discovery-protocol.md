# Quinta corrida — Discovery final con uso explícito del script

**Estado:** protocolo preparado, ejecución externa **pendiente**.  
**Fecha:** 2026-12-03.  
**Propósito:** última corrida de descubrimiento antes de congelar la Skill como baseline de Improvement; evaluar el uso **efectivo** del helper de relaciones documentales ante instrucción explícita, sin confundirlo con la calidad semántica de las aristas.

## Configuraciones

| Agente | Esfuerzo | Razón de inclusión |
| --- | --- | --- |
| GPT-5.6 Luna | Medium | Revisión de fidelidad temporal R33→R34 (DS-E01) y adopción instrumental |
| GPT-6 Luna | Medium | Grafo denso 10/12, selectividad documental (DS-E04) y adopción instrumental |

**Skill inmutable durante esta corrida:** `vslices-docs-standard` de `feat/docs-standard-directed-relation-authoring`, commit `af65113bb1e87aecbd9cff58842c92bfe70c7d49` (PR #9). Fuente R35 con SHA-256 `8dd8c5f6db616a62f171e3a274e04b5b8222e4514096d14d577603a2fbb023b9`. Mantener entrada/prompt documental previo **sin reescribir**; insertar solo el suplemento de uso instrumental siguiente. Si se usa un ZIP instalado en lugar del commit Git, registrar su hash exacto y comprobar que realmente contiene el helper.

### Suplemento de instrucción para copiar en cada sesión

> **Quinta Discovery Run — exigencia instrumental explícita.** Realiza la misma continuidad documental `domain-context` de Alive SaaS / R35 conforme a la Skill VSlices Docs Standard instalada, manteniendo la tarea documental de la ronda anterior. En esta ejecución **debes utilizar realmente** `scripts/document_relations.py` para materializar **cada nueva relación directa** `metadata.relates` entre Documents: primero `discovery` cuando corresponda, después `link` en dry-run, luego el mismo `link --apply`, y finalmente `discovery` para comprobar lo persistido. Usa `--workspace` y rutas relativas reales a tu salida documental; lee `scripts/README.md` antes de invocarlo. Cada dirección requiere su propio predicado y razón, basados en conocimiento documentado. Solo añade `--reverse-relation` y `--reverse-reason` cuando exista justificación **independiente** de B→A; no presupongas simetría, no crees relaciones para cumplir cuotas y no traslades predicados entre entidades del dominio a Documents. Si una relación no se justifica, omítela, incluso si reduce el número total de aristas. **No edites manualmente `metadata.relates` para evitar el script.** Si no puedes ejecutar comandos o falla la instalación de Python/`ruamel.yaml`, declara el impedimento, conserva la traza del error y **no afirmes** que ejecutaste el helper; no simules una ejecución. Incluye un `RUN-EVIDENCE.md` con comandos realmente ejecutados, salida relevante (stdout/stderr), rutas de origen/destino, aristas antes/después, cualquier bloqueo y estado final. Mantén la evaluación semántica separada de la comprobación mecánica.

**Aclaración operacional:** el script utiliza `python scripts/document_relations.py` en los ejemplos **desde la raíz de la Skill**. Si el agente trabaja desde otra ruta, usar la ruta física de `scripts/document_relations.py` y `--workspace` hacia el directorio que contiene Documents. El helper requiere Python 3.10+ y `ruamel.yaml`.

## Evidencia mínima exigida

1. **Versiones**: modelo, esfuerzo, prompt común, Skill instalada y ruta/version del helper.
2. **Uso real**: al menos una secuencia ejecutada `discovery → link (dry-run) → link --apply → discovery` **si se identificó al menos una relación justificada**. Si la salida no justifica ninguna, documentar el criterio de omisión, sin fabricar una arista.
3. **Archivo de evidencia**: `RUN-EVIDENCE.md`, transcripción de herramientas si el entorno la proporciona, documentos finales y listado de los cambios. Un relato del agente sin llamada ejecutada solo demuestra afirmación, no utilización.
4. **Validación**: destinos locales existentes, razones específicas, no duplicación, integridad referencial y distinción entre relación documental e interacción entre entidades.
5. **Regresiones**: R33 `closureProposed` versus R34 `closed`, R35 consolidación; preguntas normativas exactas, consumidores no inferidos y referencias de procedencia.
6. **Selectividad**: comparar relaciones creadas con un cambio hipotético focalizado y al menos un control negativo justificable; no concluir que un grafo de menor densidad es automáticamente mejor.

## Adjudicación y cierre

| Observación | Clasificación |
| --- | --- |
| Ejecutó la secuencia y dejó evidencia, manteniendo relaciones semánticamente defendibles | Adopción instrumental observada; no certificación integral de Skill |
| No llamó script pese a tener ejecución disponible y obligación explícita | Defecto de seguimiento de instrucciones / selección instrumental; investigar mecanismo |
| Intentó ejecutarlo, pero falta Python, dependencia o permisos | Bloqueo de entorno; no imputar automáticamente al modelo |
| Invocó el script, pero creó aristas sin fundamento | Correcta adopción mecánica, defecto semántico aún abierto |
| Uso no demostrable (solo narración) | Evidencia insuficiente |
| No hay relaciones justificables y omitió script de escritura | Correcto si los motivos y ausencia de aristas son evaluables |

**Cierre propuesto de Discovery:** al recibir y examinar ambas salidas, registrar defectos y resultados, congelar como baseline la versión exacta de Skill y las evidencias de las cinco rondas, y marcar Discovery `closed` por decisión experimental de alcance, **sin declarar que desaparecieron todos los defectos**. Improvement será una fase posterior, separada; no ejecutarla en esta corrida. Si no se pueden ejecutar ambos agentes desde el entorno actual, el protocolo queda preparado, **no ejecutado**.

## Fuentes de continuidad

- [Cuarta ronda](2026-12-03-fourth-run-discovery.md)
- [Matriz de errores](2026-12-03-agent-error-matrix.md)
- [PR #9 — helper](https://github.com/vslices/agent-skills/pull/9)
