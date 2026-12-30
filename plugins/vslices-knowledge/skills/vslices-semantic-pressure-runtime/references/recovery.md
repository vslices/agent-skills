# Recuperarse de condiciones operativas

Recupera estado y requisitos antes de reintentar. No completes datos por inferencia cuando el Runtime indica que faltan, ni uses una nueva revisión para repetir una decisión sin reconsiderarla.

## Errores JSON del CLI `context.py`

Una consulta o mutación fallida emite `ok:false`, `code`, `requirements`, `authorization` y `error`. La clasificación depende de `code`; `error` es texto explicativo.

| Código | Significado y acción |
|---|---|
| `authorization_required` | Falta `metadata.approval`; obtener evidencia de autoridad humana. No fabricarla. |
| `precondition_unsatisfied` | Una condición estructural todavía no se cumple; revisar `requirements`, recuperar IDs/estado y volver a consultar. |
| `parameter_required` | Falta el dato nombrado en `requirements`; aportar información real. |
| `revision_conflict` | El contexto avanzó o la revisión esperada no coincide. Volver a leer estado/evidencia y reconsiderar la operación, nunca reintentar ciegamente. |
| `invalid_operation` | La forma/estado no admite esta operación o un error de dominio no clasificado específicamente. Consultar la entidad y el contrato. |
| `invalid_input` | JSON, argumentos o propiedades inválidos/incompletos. Corregir el input usando la operación documentada. |
| `io_error` | No se pudo leer/escribir el archivo. Comprobar ruta y permisos; verificar el archivo antes de repetir. |

Ejemplo:

```json
{"ok":false,"code":"revision_conflict","requirements":["reload current context and reconsider operation"],"authorization":"none","error":"stale revision: expected 8, actual 9"}
```

En `validate_context.py` y `import_legacy.py`, la interfaz anterior emite `{ok:false,error}`; estos scripts aún no exponen el `code` estructurado del CLI principal. `diagnose_context.py` usa `argparse` y reporta input no válido por stderr/exit status, no por el mismo JSON de `context.py`.

## Requisitos pendientes

Para `operations`, usa `missing`, `requirements` y `authorization`. Los requisitos de precondición no son permisos; los valores admisibles no son una decisión ni aseguran que la ejecución futura pase. Reconsulta operaciones si cambió la revisión. Una `approval` estructuralmente presente no prueba autenticidad; usa únicamente evidencia humana real.

## Contexto inválido

Si `validate_context.py` falla, no mutar el archivo hasta resolver la primera causa indicada. Verifica si el problema es estructura local, ID duplicado, referencia colgante, estado derivado, evento o comparación con `--previous`. No reparar quitando historia, eventos o referencias para hacer pasar el validador.

## Persistencia y concurrencia

Un error del CLI no devuelve resultado exitoso. Confirma el contenido y la revisión del archivo antes de reintentar una escritura que emitió `io_error`. POSIX ofrece lock cooperativo y reemplazo atómico; sistemas no POSIX requieren escritor único. Conserva snapshots versionados externamente si la comparación o recuperación importa.

## Importación histórica

```sh
python scripts/import_legacy.py <legacy-file> <new-file>
```

El destino no puede existir. El importador conserva respuestas históricas como propuestas `Pending` con `legacyState`; no acredita aprobación ni suficiencia previas. Conserva el archivo de origen por separado. Revisa el resultado y confirma la orientación bajo el flujo actual antes de operar.

## Procedencia

La forma externa no demuestra vigencia ni autoridad. Para crear una referencia de snapshot usa [external-provenance.md](external-provenance.md); verifica contra la instantánea fuente. Si no se puede construir, conserva URI ordinaria y declara la limitación. Mantén fuentes históricas separadas según [provenance.md](provenance.md).
