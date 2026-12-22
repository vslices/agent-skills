# DI-13 — Distribución (incremento 1)

Decisión Hernán: mantener LanguageExt dentro de VSlices. Realización elegida: skill independiente por identidad, dentro del plugin vslices-development-guide, sin nuevo plugin ni copia por especialización. Se preservan los cinco archivos de [origen Framework](https://github.com/vslices/framework/tree/bc3cb174d673231de16b716b9b224c4032f87afa/.agents/skills/language-ext-development/) y los cuatro casos originales de [Spaces](https://github.com/vslices/framework/tree/bc3cb174d673231de16b716b9b224c4032f87afa/tests/skills/vslices-spaces-development). Importación exacta del snapshot, no prueba de ejecución de casos. La guía de LanguageExt no reemplaza contratos propietarios de Spaces, Feature o Capability. Las tres ya remiten a language-ext-development; verificar disponibilidad efectiva por nombre y no asumir resolución automática. El fork futuro no se presenta como existente.

Pendiente: validar distribución multi-skill y recursos fuera del checkout, revisar referencias activas de consumidores, instalación efectiva en marketplace y evaluación de casos originales. No cerrar DI-13 por presencia de archivos.

## Incremento 2
Prueba de distribución aislada: seis plugins empaquetados por raíz, extracción ZIP, catálogo de siete identidades, enlaces locales contenidos y existentes, recursos LanguageExt, dependencias por nombre y ejecución del validador compartido desde el árbol extraído. No equivale a instalación en ChatGPT ni prueba activación automática. CI pendiente.

## Incremento 3 — evidencia y bloqueo de aceptación

- CI [50946508689](https://github.com/vslices/agent-skills/actions/runs/50946508689): success en f0cd64d, tras corregir el error de generación de la prueba del run 50944144428. Distribución aislada aprobada.
- Comparación de árboles Git contra Framework bc3cb174d673231de16b716b9b224c4032f87afa: 9/9 blobs idénticos (5 archivos LanguageExt, 4 archivos de evaluación Spaces).
- Protocolo original: E01–E12, 48 puntos, condiciones A/B en sesiones nuevas; campaña integral, 28 puntos, oráculo separado. No puntuar este turno: el evaluador ya leyó los oráculos y no dispone de ejecución independiente de agentes. El caso integral todavía dirige al Framework histórico; conservar original y suministrar ruta candidata explícita al ejecutar, sin modificar el oráculo.
- Descubrimiento real de skills en esta conversación: disponibles SP, WSM, SRM y DS; no aparecen Architecture Guide, Development Guide, LanguageExt, Spaces, Feature, Capability ni Knowledge Reader. No se acredita instalación de la suite candidata. No hay acción disponible para importar una rama del marketplace administrativo.
- Pendientes: prueba en sesiones independientes, instalación administrativa y reconciliación de consumidores externos. No fusionar ni marcar aceptación completa por la prueba ZIP. El bloqueo de instalación no impide preparar DI-14 en el repositorio.
