# Modalidades de Design y selección/cambio por Method

Síntesis operativa de fuentes propietarias, consultadas el 23-12-2026 en [VSlices](https://github.com/the-alive-lab/vslices/tree/d10d237aa00e08b9465d44c97473f6dcad393406). Ante discrepancia, consultar el canon vigente; esta skill no redefine los conceptos.

## Design: tres énfasis del mismo ciclo

| Fase | Context-First | Problem-First | Slice-First |
| --- | --- | --- | --- |
| Understanding | Fuerte: trabajo real, actores, conceptos y supuestos | Focalizada: quién vive el problema, síntomas, causas alternativas | Acotada: intención de aprendizaje, conceptos y seguridad |
| Contextualizing | Fuerte: flujos, límites, responsables, dependencias | Focalizada: contexto que puede cambiar la respuesta, efectos adyacentes | Contexto mínimo significativo para observar sin engaño |
| Planning | Basada en comprensión: comparar mejoras justificadas | Fuerte: alternativas, resultado esperado, aceptación, riesgos | Focalizada: menor ruta end-to-end, hipótesis, exclusiones, observación y reversión |
| Building | Realizar/experimentar, conservar conexión con comprensión | Realizar/probar respuesta, reevaluar supuesto de problema | Fuerte: realización vertical, integración y evidencia runtime |
| Validating | Contrastar consecuencias y comprensión | Comprobar mejora real, impactos y discrepancias | Fuerte: distinguir aprendizaje demostrado de no probado |

Validating tiene responsabilidad propia: contrastar resultados, retrospectiva y respuesta al feedback recibido, si existe. No es fase Method ni se sustituye con demo/CI. Ninguna modalidad elimina fases, obliga un conjunto documental ni prescribe duración o una secuencia universal.

### Context-First — [fuente Design](https://github.com/the-alive-lab/vslices/blob/main/products/design/modalities/context-first.md)

Necesidad: contexto insuficiente vuelve frágil la elección del problema o solución, y existe una vía pertinente para aumentar comprensión (expertos, evidencia, observación). Prioriza trabajo, lenguaje, actores, límites, efectos. No presupone software ni arquitectura. Condición práctica: investigar incertidumbres cuya resolución puede alterar la próxima decisión; detener/ampliar proporcionalmente. Riesgos: inventario documental como sustituto de comprensión, excesiva investigación, retrasar feedback. Falta de fuentes puede volver inviable el énfasis.

### Problem-First — [fuente Design](https://github.com/the-alive-lab/vslices/blob/main/products/design/modalities/problem-first.md)

Necesidad: un problema, dolor, oportunidad o limitación visible, no aún diagnóstico. Enfocar contexto suficiente para distinguir síntoma/causa, afectados, dependencias y consecuencias; comparar alternativas incluidas las no software, definir evidencia de mejora, no exhaustividad del dominio. Ampliar contexto si cambia decisión; reconsiderar si la pregunta dominante ya no es el problema o su respuesta. Riesgos: localismo, solución técnica prematura, optimizar una parte perjudicando otra.

### Slice-First — [fuente Design](https://github.com/the-alive-lab/vslices/blob/main/products/design/modalities/slice-first.md)

Necesidad: una incertidumbre que realización y observación resuelven mejor que análisis adicional, con comprensión inicial suficiente y un experimento viable. Definir intención, hipótesis, ruta mínima end-to-end significativa, qué observar, exclusiones, límites de riesgo y reversibilidad. Una PoC técnicamente funcional no acredita usuario, validez de dominio, robustez ni producción. Si no hay forma de observar o riesgo de error no acotado, reevaluar. Una mejora conocida puede no requerir slice de aprendizaje.

## Method: selección y switching

[Modality Selection](https://github.com/the-alive-lab/vslices/blob/main/products/method/modality-selection.md): considerar incertidumbre dominante para la próxima decisión, continuidad, qué sabe organización/equipo (local/general), acceso a fuentes, necesidades, consecuencias y restricciones. Priorizar el menor énfasis útil, no maximizar una modalidad intrínsecamente mejor. [Orientation](https://github.com/the-alive-lab/vslices/blob/main/products/method/orientation.md) es recomendada inicialmente y entre iteraciones, puede apoyar durante ellas; no gate ni Context-First. [Lifecycle](https://github.com/the-alive-lab/vslices/blob/main/products/design/lifecycle.md) conserva responsabilidad Design.

[Modality Switching](https://github.com/the-alive-lab/vslices/blob/main/products/method/modality-switching.md): reconsiderar cuando el énfasis deja de reducir incertidumbre relevante. Las seis transiciones entre modalidades son defendibles según evidencia: Context→Problem por problema material delimitado; Context→Slice por aprendizaje realizable seguro; Problem→Context por contexto que cambia comprensión; Problem→Slice por prueba acotada significativa; Slice→Problem por problema mal identificado; Slice→Context por actores, límites o consecuencias desconocidas. No es una máquina de transición obligatoria; mantener puede ser correcto, cambiar puede demostrar aprendizaje. Debates repetidos, documentación creciente sin decisión, retroalimentación contradictoria o slice sin mejora son señales para revisar, no disparadores automáticos.

Autoridad: propuesta del agente queda como propuesta hasta decisión atribuible; selección efectiva requiere evidencia de decisión/observación, no interpretación de trabajo histórico. Un proyecto puede tener alcances distintos; no extrapolar una modalidad de investigación a todo producto. Si se desconoce la selección, decirlo; si se conoce que no hay selección vigente, registrarlo con fuentes; no convertir desconocimiento en no selección. No forzar selección ante evidencia insuficiente.

## Modelo candidato, no algoritmo

[Value Orientations](https://github.com/the-alive-lab/vslices/blob/main/mechanisms/value-orientations.md) y [Orientation Factors](https://github.com/the-alive-lab/vslices/blob/main/forces/README.md) son hipótesis revisables. Most Value (valor a corto plazo) puede favorecer Problem-First; Most Continuity (valor duradero y continuidad trabajo/software) puede favorecer Context-First con fuentes suficientes; Least Resistance (esfuerzo proporcional) puede favorecer Slice-First seguro bajo restricciones y conocimiento local. No son equivalencias, categorías de resultados, scores ni reglas de selección; evidencia interpretada y viabilidad importan, cantidad de fuentes no mide confianza y no hay exigencia de triángulo. El candidato modela iteración de un grupo independiente, no compone grupos en paralelo ni padres/hijos. Preservar interpretaciones como tales.

## Límites de composición

Lifecycle aporta orientación y evidencia de fases, no decisión de modalidad. Planifications coordina una realización sin redefinirla. Knowledge Reader puede recuperar evidencia si está disponible; Docs Standard conserva evolución en una acción separada. No obligar invocación ni sincronización. Usar fuentes directas y decisiones atribuibles, conservar divergencias, revisar si cambia evidencia. 
