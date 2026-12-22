# DI-M03 — Validación determinista de correspondencias de realización

Fecha: 2026-12-21. Contrato: DI-M01; reportes de retroalimentación: DI-M02. Mecanismo común experimental originalmente en `tools/realization_metadata.py`; DI-M04 lo traslada a [Development Guide](../plugins/vslices-development-guide/skills/vslices-development-guide/scripts/realization_metadata.py). Se conserva una implementación. Instalación efectiva en DI-13.

## Uso

```sh
python plugins/vslices-development-guide/skills/vslices-development-guide/scripts/realization_metadata.py \
  --code-root src \
  --file Product.Spaces/RequestedUnits.cs \
  --file Product.Work/AssessRequest.cs \
  --reader /ruta/a/knowledge-reader/scripts/reader.py \
  --registry docs/registry.json --root docs --complete
```

Cada archivo explícito debe estar acompañado por `<nombre>.meta.json`. También se puede pasar el nombre del acompañante para diagnosticar un huérfano. El consumidor decide el conjunto de archivos de realización: no todos los archivos C# en un repositorio son realizaciones. No hay descubrimiento universal de símbolos ni de documentos. Rutas del código relativas al root; se rechazan rutas fuera del ámbito y enlaces simbólicos en los dos archivos asociados. `--direct-root` permite comprobar pasajes y hashes de fuentes directas locales; locators externos o no resolubles se marcan como no verificados.

El mecanismo llama al CLI de Knowledge Reader con ámbito explícito, consultas get-grid/get-fragment y guard de snapshot para consultas posteriores. Modo native por defecto, estricto respecto a bytes; auto también usa strict; cached conserva contrato de caché de KR y puede requerir reconstrucción mediante auto. No accede a documentos canónicos por otra vía. No modifica código, acompañantes ni documentos; KR puede mantener su caché derivada al usar auto. No impone orden de invocación de skills ni garantiza un snapshot atómico entre repositorio de código y documentación. Ejecutar sobre revisiones estables para evidencia reproducible.

## Diagnósticos y decisiones

- Forma JSON cerrada de DI-M01, versión, campos obligatorios, tipo/digest, duplicados, valores finitos, identidad referenciada, punteros RFC6901; fuentes vacías solo con decisión explícita. El validador no inventa ni repara referencias.
- Asociación de archivo y acompañante; digest de bytes calculado sobre la misma lectura que la observación textual. Un movimiento conjunto no cambia la referencia documental; el movimiento de solo uno se diagnostica al consultar el ámbito afectado.
- Símbolos: únicamente observación textual simple de declaración C# de nivel de namespace con namespace file-scoped. Se distinguen coincidencia, no localizado, ambiguo y no verificable; no es un parser/compilador, no prueba símbolos anidados, parciales, genéricos, overloads, compilación condicional, ni firmas de miembro. Para selectores member, se reporta `member-not-verifiable`. Los resultados positivos son "symbol-textual-match", no evidencia de binding real. Un namespace no compatible o construcciones léxicas claramente no soportadas se reportan como no verificables.
- Documentos: no localizado/ambiguo/no verificable, alcance limitado, revisión/digest cambiado, fragmento cambiado o intacto ante cambio del documento. Se verifica identidad de grilla y que la interpretación referida existe; una interpretación histórica no vigente se reporta, no se reemplaza. Puntero que resuelve después de un cambio no acredita que la selección sigue siendo pertinente: requiere revisión cuando cambia el fragmento o no hay digest del fragmento. No se atribuye equivalencia semántica a un puntero que resuelve.
- Fuentes directas: digest/pasaje exacto cuando un locator local está disponible; sin digest o sin acceso, indicar alcance no verificado. No seguir URLs ni buscar en otros repositorios.
- Resultados: `invalid` (exit 1: forma/asociación no válida), `review-required` (exit 2: cambios observados, referencias no recuperadas, alcance incompleto o selectores no verificables), `unchanged-observed` (exit 0: ninguna anomalía observada en el subconjunto examinado). Diagnósticos por archivo, correspondencia y fuente. Todos los informes dicen `semanticVerification: not-performed`. No convertir resultado de integridad en aceptación, obligación de modificar el código ni autorización de publicar. No se actualizan hashes automáticamente.
- Reporte DI-M02 separado: el test usa el contrato de hallazgos con procedencia. La validación genérica se añadió en DI-M04 con --feedback; integración de ciclo en DI-M05. No bloquear desarrollo por una referencia faltante sin evaluar su relevancia.

## Pruebas

Local: `python tests/test_realization_metadata.py -v` (6 tests aprobados de contrato, punteros, fuentes, JSON, subconjunto textual y asociación); `python tests/test_realization_metadata_interoperability.py -v` (1 test de flujo real, múltiples escenarios). Fixtures con SRM/DS/KR reales y copias de código de DI-09–11. Se comprueba recuperación y comparación en tres modos, ámbitos parciales, movimiento conjunto/individual, código cambiado sin mutar hashes, símbolo no localizado, referencia rota/ambigua, puntero y selector de interpretación inválidos, fuente directa ausente/cambiada, schema inválido y ruta fuera de ámbito. Dos ediciones reales mediante Docs Standard verifican diferencia entre documento revisado con fragmento intacto y fragmento revisado; el validador no muta código o acompañante. No se prueba un compilador o instalación de la skill por esta vía; los builds .NET de los fixtures se verifican separadamente en sus workflows. Se mantiene DI-M04 (integración), DI-11.6 (Capability Development), DI-M05 (ciclo de desarrollo integrado y revisión semántica), DI-13 (distribución) y DI-14 (integración completa).
