---
name: vslices-lifecycle-navigator
description: Orientar y mantener la continuidad del ciclo de vida de VSlices en un proyecto o alcance de trabajo. Usar al incorporar o reorientar participantes, retomar una iteración, situar trabajo y evidencia, revisar responsabilidades de Method y Design, interpretar cierre y continuidad entre iteraciones o actualizar su estado y evolución JSON. No seleccionar modalidades, dirigir un pipeline obligatorio ni sustituir las capacidades que realizan el trabajo.
---

# VSlices Lifecycle Navigator

Version: `0.1.0-preview.2`

## Responsabilidad y autoridad

Orientar participación responsable en la continuidad del trabajo y mantener sus dos resultados persistentes. Las fases pertenecen a [Design](https://github.com/the-alive-lab/vslices/blob/main/products/design/lifecycle.md); Orientation pertenece a [Method](https://github.com/the-alive-lab/vslices/blob/main/products/method/orientation.md). Consultar [semántica y fuentes](references/lifecycle.md) al razonar sobre responsabilidades, límites o discrepancias. La skill no es autoridad conceptual ni adquiere autorización sobre decisiones del proyecto.

## Recuperar antes de interpretar

1. Localizar el estado vigente del **alcance concreto** antes de interpretar o actualizar el ciclo. Reutilizar la ruta/identidad existente o indicada por el consumidor; no buscar indiscriminadamente en otros proyectos. Si hay varios alcances candidatos, resolver la identidad materialmente ambigua. Acordar/usar una ubicación autorizada si no existe; no inferir que docs y código están en el mismo repo. Consultar [contrato](references/state-and-evolution.md) para las rutas.
2. Ejecutar `summary` de `scripts/lifecycle.py` con la ruta real para recuperar identidad, revisión/digest, inventario y conteos del estado vigente. Consultar los registros pertinentes con `query`, `get`, `references` (usar `--expected`); usar `read` cuando se necesite el estado completo. Una vista parcial no sustituye consultar la información material del alcance. Ante ausencia, reconocerla y reconstruir desde evidencia disponible, sin inventar estados previos. Ante estado inválido, discrepancia o escritura pendiente, conservar evidencia y resolver/revisar explícitamente; no reinicializar ni sobreescribir. La recuperación del estado es obligatoria para usos del navegador; **no** es una nueva fase ni exige Orientation formal en cada uso.
3. Contrastar la situación vigente contra fuentes pertinentes, trabajo real y declaraciones atribuidas. Usar entradas recuperadas directamente; Knowledge Reader puede ayudar si se necesita conocimiento documental, no es una fase ni dependencia de ejecución. Distinguir conocimiento del estado, interpretación, propuesta, determinación y autoridad. No asumir exhaustividad histórica. Revisar solo lo material para el siguiente trabajo.

## Navegar por responsabilidades

| Responsabilidad | Dueño | Atención |
| --- | --- | --- |
| Orientation | Method | Situar actores/equipo frente a intención, trabajo, evidencia, decisiones, incertidumbre, responsabilidades y autoridad. |
| Understanding | Design | Comprender el problema y trabajo real, no tomar solicitudes de features como requisitos justificados. |
| Contextualizing | Design | Situar comprensión en contextos de dominio, organización y técnica; reconocer límites y dependencias. |
| Planning | Design | Comparar respuestas y adoptar decisiones provisionales suficientes para avanzar. |
| Building | Design | Realizar y probar la respuesta elegida; obtener evidencia que puede revisar lo anterior. |
| Validating | Design | Contrastar resultados con comprensión, expectativas, criterios y consecuencias; producir retrospectiva y responder feedback recibido. |

No imponer fase única, avance irreversible, esfuerzo uniforme, checklist ni reinicio de Understanding. Interpretar la actividad real y reconocer contribuciones a varias fases sin confundir experimentos con cierre. Orientar la siguiente participación mediante razones y límites; no transformar una recomendación en compromiso. Orientation individual y compartida no son intercambiables; preservar divergencias y autoridad. Orientation se recomienda al inicio y entre iteraciones si se usa Method, puede ejercerse durante una iteración y no es una compuerta. Validating cierra la iteración mediante retrospectiva y respuesta al feedback recibido, si existe; CI verde no basta y responder no implica aceptar. No afirmar cierre sin evidencia; no inventar feedback inexistente ni un documento obligatorio. Esos resultados alimentan la siguiente Orientation y selección/reconsideración de modalidad por Method. No elegir ni cambiar modalidad desde esta skill: referenciar una decisión/evidencia ajena cuando sea pertinente.

## Persistir y entregar ambos resultados

- Mantener `lifecycle.json` vigente: identidad del alcance, iteraciones y contribuciones por fase, Orientation actor/equipo separada, cuestiones abiertas, posibles participaciones y referencias a modalidad. Usar solo registros necesarios; no crear cinco estados vacíos por simetría.
- Conservar un JSON de evolución independiente **por uso**, también si no hay cambio material. Incluir instancias origen/destino mediante revisión y digest, registro de lo ocurrido, razones, evidencia y atribución. No inventar transiciones ni incrementar artificialmente la revisión. Mantener propuestas distinguibles de decisiones; la inicialización tiene origen ausente.
- Leer [contrato de ambos JSON y comandos](references/state-and-evolution.md). Preferir un plan de operaciones `add/update/remove` con anotaciones semánticas integradas; `template` genera el input, `preview-ops` calcula cambios, IDs e impactos, `apply-ops` persiste contra el digest y el hash del plan revisado. Usar `init` con plan explícito si no hay estado ni historia. No regenerar el JSON completo si basta una edición parcial. Consultar [operaciones incrementales, navegación y diagnósticos](references/deterministic-operations.md). Usar `diagnose` para errores estructurales, `audit` para revisar la cadena retenida, `restore-local` solo si falta el estado y la historia es suficiente y `recover` solo para una escritura pendiente revisada. Verificar ambos resultados tras guardar. El script comprueba estructura, identidad, correspondencia e integridad de revisiones; `sources` comprueba localización y coincidencia exacta solo con fuentes vinculadas explícitamente. No resuelve autoridad, verdad, suficiencia semántica ni relevancia inferida. Los diagnósticos de duplicados/impactos explícitos requieren revisión, nunca borrado automático.
- Entregar rutas reales, alcance, revisión anterior/nueva, resumen y límites. Si el guardado no es posible, presentar ambos candidatos como no persistidos (o informar el resultado parcial exacto); no declarar actualizado el estado. Conservar las evoluciones referenciables; Docs Standard puede consumirlas en una **acción independiente** como JSON genérico con procedencia exacta. No invocar Docs Standard, escribir sus documentos ni modificar resultados de otras skills.

Consultar [casos de evaluación](EVALUATION.md) al revisar la skill. La representación preview es una decisión de realización revisable, no normativa de Method, Design o Planifications.
