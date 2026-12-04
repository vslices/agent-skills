# Vinculación explícita de VSlices Documents

Este auxiliar edita relaciones dirigidas de `metadata.relates` y no constituye el VSlices CLI ni redefine Docs Standard.

**Requisitos:** Python 3.10+; ninguna instalación de paquetes. Incluye una copia de `ruamel.yaml 0.18.17` bajo `scripts/_vendor/`, con su licencia MIT. Es indispensable distribuir **el directorio completo** `scripts/`; copiar solo `document_relations.py` no basta.

## Comandos

```bash
python scripts/document_relations.py discovery --workspace docs --left a.md --right b.md
python scripts/document_relations.py link --workspace docs --left a.md --right b.md --forward-relation depende-de --forward-reason "A requiere B"
python scripts/document_relations.py link --workspace docs --left a.md --right b.md --forward-relation depende-de --forward-reason "A requiere B" --reverse-relation informa --reverse-reason "B informa A" --apply
python scripts/document_relations.py unlink --workspace docs --left a.md --right b.md --forward-relation depende-de --apply
```

`link` y `unlink` son dry-run por defecto; `--apply` persiste. La arista inversa solo se crea si se indican explícitamente su relación **y** su razón; jamás se infiere automáticamente. `--replace` permite revisar explícitamente la razón de una arista existente.

Los Document deben existir dentro del workspace y tener `artifact.kind: document`. Se verifican las precondiciones de ambos extremos y se preparan escrituras temporales; el rollback ante fallos es **best effort**, no una transacción resistente a interrupciones o ediciones concurrentes. Validar siempre la procedencia y el significado de cada relación mediante revisión humana.

## Pruebas sin dependencias instaladas

Desde la raíz de `vslices-docs-standard`:

```bash
python -S -m unittest discover -s tests -v
```
