# Operaciones deterministas

Convención opcional: `.vslices/participation.json` y directorio hermano `participation-evolution/` (para otro basename, <stem>-evolution). Un estado puede estar centralizado, distribuido o híbrido. Mover ambos juntos conservando ID. No se impone un estado por repositorio. Consultas de múltiples estados conservan ruta, ID, revisión/digest, copias y divergencias por ID; no fusionan.

En ejemplos, `P` es la ruta a participation.py. Todas las respuestas operacionales son JSON; errores de validación/sistema devuelven exit 1; resultados de búsqueda vacíos no son errores.

| Intención | Comando tras python P |
|---|---|
| Descubrimiento | discover --path archivo --root espacio --follow --limit 100 |
| Visitar estado | read archivo / summary archivo |
| Identificar | new-id / template --scope "ámbito" / template --collection efforts --action add |
| Consulta | query a.json b.json --collection efforts --q "término" --status active --limit 20 --offset 0 |
| Consulta actor/esfuerzo/evidencia | query a.json --actor id --effort id --evidence locator --full |
| Recuperación granular | get participations id a.json b.json / references efforts id a.json b.json |
| Relaciones | navigate effort-id a.json b.json --depth 3 --direction both |
| Temporal | query a.json --collection contributions --from 2026-12-01 --to 2026-12-31 --include-unknown |
| Trayectoria | history archivo --revision 2 / changes archivo --entity id --from 2026-12-01 |
| Validación | validate archivo / audit archivo / diagnose archivo |
| Reconstrucción | reconstruct archivo --revision 1 / reconstruct archivo |
| Recuperación | recover archivo / restore-local archivo |

`query` combina filtros literales, tipo, estado, IDs referenciados directamente y evidencia; incluye claims referidos localmente en búsqueda literal, no deduce relaciones indirectas. Proyección por --fields (coma), --full o columnas compactas; --sort id/name/status/kind/description. El filtro temporal usa inicio de origin para esfuerzos/participaciones (no vigencia), occurredAt para contribuciones, intervalo de vigencia conocido para relaciones. Indeterminados incluidos explícitamente con --include-unknown; extremos abiertos no equivalen a duración infinita. Historial filtra tiempo de registro, no ocurrencia. Navegación usa coincidencias de ID como candidatos, sin inferir transitividad ni equivalencia.

Discovery busca convención dentro de raíces explícitas, sin seguir symlinks de directorio ni .git/node_modules; ubicaciones no convencionales se aportan con --path. --follow sigue referencias locales a JSON dentro de raíces autorizadas o paths explícitos; referencias state:ID se contrastan con candidatos encontrados. No consulta red ni repositorios remotos automáticamente. Resultado distingue found, candidate, not-found, inaccessible, indeterminate según superficie. Límite de candidatos no es límite de tiempo ni de cantidad de archivos recorridos. No-found solo aplica a ámbito buscado; ausencia de evidencia no demuestra ausencia de trabajo. Referencias externas pueden requerir recuperación mediante herramientas del actor.

## Mantenimiento

1. `read archivo`: capturar expected (digest o absent), no cachear de una sesión a otra.
2. Preparar plan explícito con metadata y operaciones. Para inicializar añadir id y scope; generar IDs una vez.
3. `preview-ops archivo plan.json --expected DIGEST` (o absent) devuelve cambios compactos y planDigest; --details para antes/después. Revisar significado, autorización y evidencia. La previsualización no escribe.
4. `init archivo plan.json --plan-digest PLAN_DIGEST` para inicializar, o `apply-ops archivo plan.json --expected DIGEST --plan-digest PLAN_DIGEST` para actualizar. Plan de ejemplo sin cambio:

```json
{"actor":{"id":"registrador","name":"Registrador"},"reason":"Revisión explícita","summary":"Sin cambios materiales","references":[],"operations":[]}
```

Operaciones: `{"op":"update","collection":"efforts","entityId":"e-1","fields":{"status":"paused"},"reason":"Motivo fundado","references":[{"locator":"evidencia"}]}`. add usa value completo, remove sin fields/value. Una operación por entidad por plan. El validador comprueba el conjunto final, permitiendo altas relacionadas en cualquier orden; no cambia otras entidades implícitamente. No copiar el plan de ejemplo como hechos.

5. Entregar statePath y evolutionPath exactos y outcomes. Docs Standard recibe el JSON de evolución con fuente, revisión/hash y selector pertinente; utiliza su propia capacidad para producir documentación, no modificar estado. El resultado unchanged también tiene evolución, sin reescritura de estado. Cada uso persistido corresponde a un plan y un edge; consultas exploratorias no escriben.

## Integridad y recuperación local

Bloqueo cooperativo exclusivo <file>.lock (PID informativo), hash esperado del estado, hash del plan revisado, verificación de historia antes de escribir; .pending durable se prepara antes de reemplazar estado y publicar evolución. Escrituras atómicas por archivo con fsync del contenido, no transacción distribuida ni garantía frente a fallos de hardware/filesystem. Una interrupción puede dejar .pending y lock; diagnosticar, confirmar que no hay otro escritor y retirar manualmente un lock realmente obsoleto; recover verifica ambos endpoints y el predecesor antes de completar. Nunca eliminar evidencia para forzar un resultado. restore-local reconstruye solo un archivo faltante; no sobrescribe uno corrupto. Una copia de estado sin historia es consultable con history not-present, pero no puede ampliarse como historia reconstruible hasta recuperar la cadena. audit reproduce toda la historia; read valida estructura y cabeza, no toda la historia.

El diseño es para confianza cooperativa local, no protección adversarial ni sincronización distribuida. Copias divergentes requieren revisión humana/inferencial con autoridad, no resolución automática. Consultas distribuidas no ofrecen snapshot transaccional multiestado.
