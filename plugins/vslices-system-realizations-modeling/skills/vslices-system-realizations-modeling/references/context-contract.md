# Contrato de contexto preview.2

La instancia JSON (assets/context.schema.json) conserva contextId, revision, previousRevision, elementos, interpretaciones, preguntas, consecuencias, fuentes y eventos. El contrato de transición y referencias se comprueba con scripts/context_model.py y scripts/validate_context.py. La revisión es local al contexto; el digest identifica la instantánea exacta.

`python scripts/context.py init CONTEXT --orientation "..."` crea un contexto nuevo. `get CONTEXT ID`, `list CONTEXT --type element`, `search CONTEXT --text "..."`, `references CONTEXT ID`, `backlinks CONTEXT ID` y `history CONTEXT ID` consultan la instancia. `apply CONTEXT --input OPERATIONS.json --expected-revision N --dry-run` verifica un candidato; omitir dry-run solo para persistir un incremento aprobado conforme a su autoridad. OPERATIONS.json contiene operations; cada operación incluye metadata actor/reason y approval cuando la transición lo exige.

## Grillas para continuidad documental (DI-04)

Consultar [grillas](grids.md). No confundir la proyección de registros existentes con un segundo modelo semántico.
