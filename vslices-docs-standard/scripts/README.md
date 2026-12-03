# Vinculación explícita de VSlices Documents

Este script es una **herramienta auxiliar de la skill**, inspirada en el ciclo `new → discovery → update → discovery` de VSlices CLI. No es la implementación del CLI oficial ni define un contrato normativo nuevo. VSlices Docs Standard continúa definiendo `metadata.relates`; Tooling es el dueño del mecanismo ejecutable canónico.

## Requisitos

Python 3.10+ y `ruamel.yaml` (`python -m pip install ruamel.yaml`) para preservar lo más posible el YAML existente durante una edición.

## Uso

Primero inspeccionar las relaciones existentes:

```bash
python scripts/document_relations.py discovery --workspace docs --left participation.md --right tenancy.md
```

Preparar dos perspectivas explícitas, conservando una razón independiente para cada una:

```bash
python scripts/document_relations.py link --workspace docs \
  --left participation.md --right tenancy.md \
  --forward-relation depende-de \
  --forward-reason "Las reglas de participación presuponen la frontera documentada del tenant" \
  --reverse-relation delimita \
  --reverse-reason "La frontera de tenancy restringe la interpretación de las reglas de participación"
```

El comando anterior **no escribe**: siempre comienza en modo dry-run. Aplicar solamente después de revisar ambos predicados y sus razones:

```bash
python scripts/document_relations.py link --workspace docs \
  --left participation.md --right tenancy.md \
  --forward-relation depende-de \
  --forward-reason "Las reglas de participación presuponen la frontera documentada del tenant" \
  --reverse-relation delimita \
  --reverse-reason "La frontera de tenancy restringe la interpretación de las reglas de participación" \
  --apply
```

Después ejecutar `discovery` nuevamente. Para una relación unilateral, omitir `--reverse-relation` y `--reverse-reason`; no se inventa la inversa. Para actualizar **la razón de una relación existente**, exigir `--replace`. Para retirar una arista, utilizar `unlink --forward-relation <predicado> --apply` con los mismos `--workspace/--left/--right`.

## Garantías y límites

- Ambos archivos deben ser Documents Markdown existentes **dentro del mismo workspace**, con `artifact.kind: document`.
- Calcula rutas POSIX relativas desde cada Document, acepta subcarpetas y rechaza escape del workspace.
- Las direcciones se escriben como entradas **independientes** de `metadata.relates`, cada una con `target/relation/reason`.
- Conserva cuerpos Markdown, tags y entradas no relacionadas; repeticiones idénticas no producen cambios.
- Valida ambas precondiciones antes de escribir. Prepara archivos temporales y realiza rollback **best-effort** si falla una escritura; **no** ofrece atomicidad garantizada frente a cortes de energía, fallos del proceso o escritores concurrentes.
- No certifica que los predicados sean adecuados ni que las relaciones estén respaldadas por evidencia. No fuerza una arista inversa ni asume simetría o transitividad.
- No sustituye `vslices new/discovery/update` ni la implementación documental oficial del Tooling; debe preferirse Tooling cuando disponga de una operación equivalente con garantías mayores.

Pruebas:

```bash
python -m unittest discover -s tests -v
```
