# Modality Navigator — recorrido experimental de Vitae, 23-12-2026

**No es estado operacional de Vitae ni una modalidad seleccionada por su propietario.** Este recorrido usa exclusivamente el [estado de evaluación de Lifecycle ya publicado](https://github.com/vslices/agent-skills/blob/eeda3e91577929c1f80472f1cc4f84ccfa5288fe/evaluations/lifecycle-navigator/vitae-2026-12-23/lifecycle.json), revisión 2, y las fuentes de Design/Method consultadas en [d10d237](https://github.com/the-alive-lab/vslices/tree/d10d237aa00e08b9465d44c97473f6dcad393406). No se volvió a investigar el repositorio de producto ni se afirma que esa evaluación represente su situación actual completa.

1. Inicialización: propósito/límites documentados, PoCs, MVP no planificado y evidencia experimental recuperados; selección unknown, no se declara ausente históricamente. Referencia de continuidad sin modificar Lifecycle.
2. Revisión: tres evaluaciones de viabilidad uncertain, con razones condicionadas al objetivo de la siguiente decisión y propuesta de aplazar selección expresa (`defer`). No se atribuye una elección o cambio autorizado; tampoco se declara inviabilidad. El juicio pertenece a este recorrido.
3. Revisión sin novedad: mismo estado vigente, nueva evolución unchanged.

Los cuatro JSON son salidas reales del mecanismo incremental, creadas mediante preparación, preview y apply; se conservaron las razones y fuentes exactas. Los IDs/tiempos de registro provienen del mecanismo. La tercera evolución no altera revisión ni digest. Audit reproduce la revisión 2 con SHA-256 `8404373051b869abc0e7ba7d5d2e7cb3f3d08c414448e2fa832730e5df1886e9`.

## Regresión

```sh
python plugins/vslices-modality-navigator/skills/vslices-modality-navigator/scripts/modality.py audit evaluations/modality-navigator/vitae-2026-12-23/modality.json
python tests/test_modality_interoperability.py -v
```

El test reconstruye el plan incremental de la transición histórica 1→2, compara candidato completo, delta, anotaciones y evento original (igualando metadatos de uso), ejecuta de nuevo solo en almacenamiento temporal y prueba cita exacta con el mecanismo de Docs Standard. Verifica digest de bytes del artefacto de Lifecycle original y puntero /modalityReferences mediante binding local explícito. Las restantes fuentes HTTPS no se afirman comprobadas por el script local.

| JSON canonicalizado UTF-8 | Candidato completo | Operaciones incrementales |
| --- | ---: | ---: |
| Entrada (candidato + notes vs plan) | 15598 B | 11236 B |
| Preview (estado + evolución vs compacto) | 21454 B | 3296 B |

Reducción aproximada 28,0% y 84,6% en ese caso. Bytes no son tokens, latencia, coste o suficiencia del juicio. Este recorrido fue guiado por autor con fuentes de evaluación, no una prueba ciega con agentes independientes.
