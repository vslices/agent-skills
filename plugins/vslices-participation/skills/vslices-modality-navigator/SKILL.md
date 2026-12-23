---
name: vslices-modality-navigator
description: Orientar selección, mantenimiento y reconsideración de modalidades de VSlices y mantener estado vigente y evolución JSON. Usar cuando sea necesario justificar Context-First, Problem-First o Slice-First frente a incertidumbre, prioridades, evidencia, viabilidad o continuidad; retomar una decisión o revisar una modalidad. No convertir una propuesta en decisión, imponer fases ni elegir automáticamente.
---

# VSlices Modality Navigator

Version: `0.1.0-preview.2`

## Responsabilidad y autoridad

**Design** define las modalidades y su énfasis dentro de las cinco fases; **Method** decide contextual y revisablemente seleccionar, mantener o cambiar el énfasis. Consultar [semántica, criterios y fuentes propietarias](references/modalities.md). Una modalidad no es una fase, una identidad permanente ni una ruta de progreso obligatoria. Orientation (Method) permite situar el trabajo, no equivale a Context-First. Lifecycle Navigator conserva esa dimensión y no selecciona modalidad; no se exige ejecutarlo.

## Recuperar la continuidad antes de decidir

1. Identificar el alcance de trabajo (proyecto/grupo/continuidad acotada) y la ubicación autorizada existente. No asumir que code/docs comparten raíz ni que todo un proyecto comparte una modalidad. Consultar [contrato](references/state-and-evolution.md).
2. Ejecutar `summary` de `scripts/modality.py` sobre la ruta real; recuperar identidad, revisión/digest, selección e inventario. Usar `query/get/references` con `--expected` para examinar evidencia pertinente, o `read` si se necesita el estado completo. Visitar estado vigente en cada uso; no reconstruir toda la historia por rutina. Si falta estado con historia, auditar/reconstruir; si no existe, reconocer ausencia e inicializar desde evidencia; si hay lock/pending o inconsistencia, preservar y resolver explícitamente. No reinicializar ni sobrescribir.
3. Contrastar lo vigente con evidencia actual y autoridad. Distinguir lo que conoce organización y equipo (local/general), fuentes accesibles y faltantes, necesidades, presiones, restricciones, riesgos, viabilidad y próxima decisión responsable. Una interpretación retrospectiva de trabajos previos no acredita una elección histórica. No tratar la falta de información como explícita ausencia de selección.
4. Comparar alternativas pertinentes, incluida la continuidad de modalidad vigente y la insuficiencia de evidencia. Elegir el menor énfasis útil para hacer la siguiente decisión más segura. Registrar alternativas y razones materiales, sin rellenar tres evaluaciones obligatorias ni puntuar factores. Distinguir decisión autorizada o selección observada, interpretación de viabilidad y propuesta. **Si se carece de autoridad, recomendar, no decidir.** Si no hay base suficiente, conservar desconocimiento y proponer qué aclarar.

## Criterios de orientación

| Modalidad (Design) | Considerar cuando | Riesgo característico |
| --- | --- | --- |
| Context-First | Incertidumbre contextual material y acceso a fuentes pertinentes para resolverla | Descubrimiento sin decisiones; suponer disponibilidad de conocimiento |
| Problem-First | Problema/oportunidad visible cuya naturaleza, causas, límites o mejora importan a la próxima decisión | Tratar síntomas o aislar optimización del trabajo adyacente |
| Slice-First | Suficiente comprensión inicial y realización vertical significativa, observable, acotada y reversible capaz de producir aprendizaje útil | Construcción ciega, extrapolación de PoC a producción o compromiso accidental |

Las tres conservan Understanding, Contextualizing, Planning, Building y Validating, incluida retrospectiva y respuesta a feedback recibido. No iniciar automáticamente Context-First por desconocimiento ni Slice-First por falta de fuentes o presencia de PoCs. Reconsiderar al cambiar incertidumbre, prioridades, consecuencias o viabilidad, incluso durante una iteración: cambiar énfasis no requiere reiniciarla. La falta de presión nueva puede justificar mantener modalidad o registrar un uso sin cambios. Value Orientations y Orientation Factors son candidatos de interpretación, no reglas ni scores aprobados.

## Guardar los dos resultados por uso

- Mantener `modality.json` vigente con selección efectiva (si se puede establecer), consideraciones, evaluaciones de viabilidad, recomendaciones, preguntas abiertas y referencias externas pertinentes. Un estado unknown o unselected no es una modalidad adicional. No inventar una selección ni promover una recomendación por guardarla.
- Conservar evolución independiente `modality-evolution/<revision>-<useId>.json`: instancias origen/destino, razones, evidencia y atribución, incluso sin cambio material. El no-op no reescribe estado ni aumenta revisión; la inicialización no inventa origen.
- Preferir `template`, `preview-ops`, `init/apply-ops` con plan incremental y hash revisado. El script deriva candidato, diferencias, IDs, revisión/digest y evolución; el autor aporta semántica y evidencia. Consultar [operaciones deterministas](references/deterministic-operations.md). Revisar antes de escribir, resolver referencias explícitas sin cascadas, verificar resultado con `summary` y `verify`. Usar `diagnose/audit` para problemas, `restore-local` solo ante estado ausente y reconstruible, `recover` solo para pendiente revisado.
- Entregar rutas reales, alcance, extremos, outcome, selección actual (o límite de conocimiento), propuesta y razones. Si persistencia falla, declarar qué se guardó/no se guardó y continuar solo tras resolver el impedimento. No presentar candidatos como estado vigente.
- Docs Standard puede consumir evolución como JSON genérico **en acción separada**, preservando fuentes, atribución y distinciones epistémicas. No invocarlo automáticamente ni modificar Lifecycle. `sources` verifica localización y coincidencia exacta cuando hay bindings explícitos, no verdad, autoridad o suficiencia semántica.

La skill funciona con Python estándar sin otras skills; referencias externas son fuentes de criterio y evidencia, no dependencias de ejecución. Consultar [evaluación](EVALUATION.md). El formato es una realización revisable, no normativa de Method/Design.
