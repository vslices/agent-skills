# Procedencia, autoridad, revisiones y decisiones técnicas

## Fuentes inspeccionadas para v1 (2026-12-01)

- [Semantic Pressure, definición candidata de Method](https://github.com/the-alive-lab/vslices/blob/d12d0d37e3b9ff822f6b5bf7a4d92e93a27f32fe/mechanisms/semantic-pressure.md). Se consultó el contenido de `the-alive-lab/vslices` en `main`, blob `d12d0d37e3b9ff822f6b5bf7a4d92e93a27f32fe`. Es candidato: no transformar su redacción en estándar aprobado.
- [Procedimiento para construir skills](https://github.com/vslices/agent-skills/blob/main/docs/skill-development-procedure.md), blob `9adb95fb1f0a7731f29843095e1ea63ebf4e795e`: activación precisa, autoridad, casos positivos/negativos, evaluación comparativa, empaquetado y revisión.
- [README del repositorio agent-skills](https://github.com/vslices/agent-skills/blob/main/README.md), blob `c34fdcafd0f9e3e6f2e1aea3ccd4e8a69d19a6fd`: convenciones de carpeta de skill y separación de autoridades.
- `semantic-pressure-context.json` (materia prima proporcionada el 2026-12-01), revisión 1: **reconstrucción retrospectiva** de siete temas; `Answered` no prueba suficiencia individual.
- `semantic-pressure-realization-plan-r02.md` (proporcionado el 2026-12-01), revisión 2: plan autorizado para realización. No constituye un cambio normativo de Method.
- [Bootstrap operacional de Development](https://github.com/vslices/development-space/blob/main/operations/BOOTSTRAP-code-development-and-verification.md), blob `f29a72495e27ec154db9870168dd1a0bb23077ce`: pruebas locales reproducibles y transparencia de evidencia.

## Autoridad

**Method** posee la semántica conceptual del mecanismo. Esta skill, desarrollada en `vslices/agent-skills`, tiene responsabilidad de conducta de agente, acceso granular y formato incrementable v1. **Docs Standard** posee documentalidad normativa; no recibe cambios de este PR. La operación del skill no exige adoptar este JSON como formato universal de Method.

## Tensión no resuelta con la definición candidata

La definición candidata de Method admite una continuidad explícita **o reconstruible**, sin artefacto obligatorio. La realización v1 exige confirmación explícita inicial y un JSON incrementable como producto. No borrar esta divergencia ni atribuir a Method reglas que pertenecen al skill. Dejar su eventual reconciliación a la autoridad del mecanismo.

## Elecciones particulares de v1

- JSON UTF-8, identificadores globalmente únicos y un árbol recursivo de temas.
- Estados de respuesta y proyección de pregunta determinista; `invalidatesQuestion` requiere `Answered` suficiente.
- `currentAnswerId` conserva identidad vigente durante incongruencia/incorrectitud.
- `Absorbed` conserva propuesta incorporada a una respuesta vigente, sin simular rechazo.
- Editar resúmenes y mover temas/preguntas requiere evidencia de aprobación; `apply` permite conjunto atómico.
- Python estándar para validación transcontextual; schema Draft 2020-12 declarativo.
- CLI de granularidad semántica con lectura completa del archivo internamente, reemplazo atómico en POSIX y revisión esperada.
- Importador histórico que no inventa aprobación para posiciones retrospectivas.

**Limitación:** ni el schema ni las pruebas locales comprueban que las preguntas elegidas sean materiales, que las consecuencias se hayan reconocido completamente ni que un humano haya aprobado realmente; la evaluación conductual comparativa debe registrarse separadamente.
