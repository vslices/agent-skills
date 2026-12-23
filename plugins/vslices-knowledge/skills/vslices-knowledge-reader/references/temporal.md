# Continuidad temporal (KR-09)

La instantánea identifica los bytes observados del registro y candidatos JSON, sus rutas relativas y la declaración de cobertura. No identifica un commit Git ni una transacción multifichero. Dos ramas con contenido idéntico pueden producir la misma instantánea; dos contenidos distintos con igual revisión local no deben confundirse.

Usar --expect-snapshot DIGEST para exigir continuidad entre consultas. Ante snapshot-changed, revisar el nuevo alcance y recuperar las unidades necesarias; no mezclar resultados como si fueran contemporáneos. El modo strict relee bytes canónicos; auto usa metadatos como heurística, cached exige observaciones disponibles y no es un lector histórico offline.

No ordenar revisiones de artefactos independientes ni deducir vigencia por fecha. Para consultar historia, seleccionar explícitamente un checkout o copia de fuentes históricas. No cambiar ramas ni modificar fuentes desde el lector.

Límite: la comprobación compara instantáneas observadas, no garantiza atomicidad frente a escrituras concurrentes durante una consulta.