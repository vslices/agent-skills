# DI-13 — Distribución (incremento 1)

Decisión Hernán: mantener LanguageExt dentro de VSlices. Realización elegida: skill independiente por identidad, dentro del plugin vslices-development-guide, sin nuevo plugin ni copia por especialización. Se preservan los cinco archivos de [origen Framework](https://github.com/vslices/framework/tree/bc3cb174d673231de16b716b9b224c4032f87afa/.agents/skills/language-ext-development/) y los cuatro casos originales de [Spaces](https://github.com/vslices/framework/tree/bc3cb174d673231de16b716b9b224c4032f87afa/tests/skills/vslices-spaces-development). Importación exacta del snapshot, no prueba de ejecución de casos. La guía de LanguageExt no reemplaza contratos propietarios de Spaces, Feature o Capability. Las tres ya remiten a language-ext-development; verificar disponibilidad efectiva por nombre y no asumir resolución automática. El fork futuro no se presenta como existente.

Pendiente: validar distribución multi-skill y recursos fuera del checkout, revisar referencias activas de consumidores, instalación efectiva en marketplace y evaluación de casos originales. No cerrar DI-13 por presencia de archivos.

## Incremento 2
Prueba de distribución aislada: seis plugins empaquetados por raíz, extracción ZIP, catálogo de siete identidades, enlaces locales contenidos y existentes, recursos LanguageExt, dependencias por nombre y ejecución del validador compartido desde el árbol extraído. No equivale a instalación en ChatGPT ni prueba activación automática. CI pendiente.
