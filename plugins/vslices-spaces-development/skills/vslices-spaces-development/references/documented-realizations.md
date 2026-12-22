# Desarrollo de Spaces desde grillas documentadas

Con Knowledge Reader disponible como dependencia explícita, cuando haga falta recuperar conocimiento usar `find-grids --tag space --target-id UUID` (opcional --perspective, --context-id, --element-id), seguido de `get-grid ARTIFACT FRAGMENT_ID --expect-snapshot DIGEST`, con registro, alcance y modo explícitos. Si ya se dispone del fragmento íntegro y su contexto, consumirlo directamente. No ejecutar el escritor ni abrir el modelo de origen como requisito de lectura.

- Confirmar perfil, identidad (contextId, elementId), revisión/digest, selección currentInterpretationId, estado/efecto, preguntas, anexos y limitaciones. Distinguir alternativas, historial, invalidaciones y campos omitidos de valores admitidos. Si no hay interpretación vigente utilizable, no seleccionar una alternativa por cuenta propia. Partial permite realizar solo lo sustentado; no afirmar completitud. Un Defined no prueba verdad.
- Reconstruir significado, estructura, Points, límites, identidad/igualdad y evolución de los registros exactos, usando relaciones explícitas y anexos. Recuperar otras grillas de Spaces relacionadas, condiciones o referencias pertinentes, bajo la misma instantánea; no convertir toda relación en dependencia de código. No interpretar un campo omitido como lista vacía o regla inexistente.
- Separar invariantes intrínsecas de restricciones de uso de una Feature. Si falta información indispensable, registrar pregunta y detener solo la garantía afectada; no inventar condiciones o seleccionar una representación técnica como si fuera una regla de dominio.
- Aplicar contratos efectivos de Framework y leyes SM001–SM008 si esa versión las contiene; probar aceptación/rechazo, igualdad y evolución cuando exista. Usar DiscreteSpaceSemanticLaws con testigos reales; no confundir reflexión con corrección del significado.
- En el informe, enlazar cada decisión/invariante y test con identidad documental (artifactId, fragmentId, revisión/digest), identidad y revisión de origen, puntero/cita y campo o anexo pertinente. Separar defecto de implementación, limitación de Framework, vacante/contradicción del modelo y decisión provisional. No modificar significado ni propagar revisión silenciosamente.

La realización DI-09/10 de tests/realization-development en agent-skills es un caso sintético, no una plantilla de dominio ni prueba universal. Verificar versión y contratos de cada consumidor.

## Continuidad con código

Usar el contrato común `references/realization-metadata.md` de `vslices-development-guide`, no un formato local. Registrar la correspondencia por archivo con fragmentos específicos y conservar información previa pertinente; validar mediante el script común y emitir el reporte de retroalimentación indicado en SKILL.md. Una referencia histórica o no recuperable exige revisar su uso, no reemplazarla por una identidad supuesta.
