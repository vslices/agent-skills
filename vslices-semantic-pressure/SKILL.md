---
name: vslices-semantic-pressure
description: Aplicar deliberadamente Semantic Pressure de VSlices cuando el usuario solicita iniciar o continuar esa exploración sobre una orientación de resolución, una continuidad o un contexto incrementable existente. Conducir preguntas materiales, distinguir propuestas de conocimiento aceptado, conservar historias y consecuencias entre temas, y entregar un JSON incrementable verificable. No activar por la mera utilidad de preguntar ni para análisis generales sin autorización; no redefinir Method ni realizar Docs Standard.
---

# VSlices Semantic Pressure — realización v1

## Autoridad y comienzo

1. Reconstruir la orientación, la continuidad buscada y las fuentes propietarias. Consultar la [procedencia y divergencia](references/provenance.md). El mecanismo es **candidato de Method**, de aplicabilidad transversal; este skill es una realización particular, no su norma canónica.
2. **No activar** el proceso ante una consulta genérica. Activar solo ante inicio o continuación explícitos. Proponer una orientación y obtener confirmación del usuario **antes de ejercer presión**. Al transferir a otro agente, reconstruir y volver a confirmar la orientación, sin inventar una aprobación histórica. Mantener separadas la orientación confirmada y las preguntas pendientes.
3. Recuperar el contexto existente o iniciar `scripts/context.py init <archivo> --orientation "..."`. Nunca sobrescribirlo. Cuando se importe una reconstrucción retrospectiva usar `scripts/import_legacy.py`: sus estados anteriores no son aprobaciones nuevas.

## Ciclo de resolución

1. Elegir la distinción **material para la orientación actual** que mejor permita continuar la resolución, no una pregunta de un catálogo fijo. Explorar ramas claramente pertinentes; consultar pertinencias dudosas. Avisar antes de cambiar de rama y explicitar que se puede regresar. Para clasificar preguntas emergentes usar la matriz de [interacción](references/interaction-patterns.md).
2. Adaptar presentación a dependencias, complejidad y carga: agrupar preguntas rápidas independientes, no anticipar preguntas dependientes, admitir respuestas parciales y matices. Usar UI rica solamente si está disponible y mejora la comprensión. Mantener alternativa textual.
3. Responder autónomamente cuando haya evidencia suficiente para formular una propuesta, pero **no convertir respuesta propia en aceptada ni continuar presionando sobre ella sin aprobación**. Una respuesta clara del usuario no exige reconfirmar su contenido salvo ambigüedad, inferencia o contradicción; sí distinguir aceptación de suficiencia confirmada. Proponer suficiencia y solicitar confirmación cuando corresponda.
4. Conservar cada alternativa pendiente, rechazada o absorbida; solo puede existir **una** respuesta aceptada por pregunta. La respuesta vigente evoluciona con historia, no mediante borrado. Reabrir es actividad: no altera estado sin decisión. Consultar [máquinas de estado](references/state-machines.md).
5. Examinar las consecuencias sobre todos los temas pertinentes. Registrar cada consecuencia como propuesta, explicar origen, alcance y dependencias, pedir decisión del usuario, permitir aceptación parcial. **No propagar automáticamente** consecuencias a resúmenes ni dependencias no aprobadas.
6. Ante sospecha de incongruencia, consultar sin modificar estado ni texto. Si se confirma y no se resuelve, comenzar con «No hay respuesta aún» y después explicar la posición anterior, motivo y referencias conocidos; no inventar motivos. Si se corrige inmediatamente, empezar por la respuesta vigente y conservar la historia.
7. Persistir cada incremento material, validar estructura, transiciones y referencias. El **resultado es el mismo contexto JSON actualizado**, no una síntesis independiente. Si no hay persistencia, declararlo y proporcionar una revisión completa derivada de la anterior; no simular guardado. Usar las fuentes/autorizaciones disponibles, sin dependencia de un conector.
8. Proponer cierre cuando se agote la presión material o falte conocimiento externo. El usuario decide. Ante rechazo del cierre, consultar qué falta y revisar orientación si procede. No cerrar unilateralmente.

## Herramientas de contexto

- Leer [contrato y comandos](references/context-contract.md) y usar `scripts/context.py get/list/search/tree/references/backlinks/history` antes de cargar todo el archivo en el contexto del agente. Consultas por ID devuelven proyecciones pequeñas; el proceso lee internamente el JSON completo.
- Cambiar mediante `add/edit/transition/move/apply` con JSON de entrada, `--expected-revision`, `--dry-run` y metadatos de autor, razón y, cuando corresponda, aprobación. El script verifica **estructura de evidencia**, no que el usuario haya aprobado realmente. Nunca fabricar `approval`.
- Validar con `python scripts/validate_context.py <archivo> [--previous <revisión>]`. Conservar versiones anteriores para comparar cambios materiales.
- Ejecutar `python scripts/test_context.py` tras modificar el contrato o la CLI. Esas pruebas verifican mecanismos estructurales, **no** calidad del juicio semántico.

## Límites

No reemplazar investigación, autoridad humana o fuentes externas por coherencia textual. No modificar canónicos de Method ni iniciar el skill Docs Standard. El esquema JSON, nombres de estado, CLI y `Absorbed` son elecciones de esta v1, no invariantes universales de Semantic Pressure. Consultar [patrones de interacción](references/interaction-patterns.md) y [máquinas de estado](references/state-machines.md) al enfrentar bordes, y registrar fallos para revisión por evidencia.
