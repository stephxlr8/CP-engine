# Bitácora de uso de IA (apéndice)

> La rúbrica dice: *usar IA está permitido; no poder explicar tu propio código, no.*
> Llenen esta tabla con lo que de verdad pasó. Cada integrante debe poder explicar
> su módulo línea por línea en la defensa individual.

| Fecha | Herramienta | Para qué se usó | Qué parte del repo | Qué revisamos / cambiamos nosotros |
|---|---|---|---|---|
| 2026-12-02 | Asistente de IA | Estructura inicial del repo, implementación de estructuras, tests y script de benchmark | `engine/`, `tests/`, `benchmarks/`, `cli.py` | _(llenar: qué leyeron, qué probaron, qué modificaron)_ |
| 2026-12-02 | Asistente de IA | Integrar el código de clase (BST, algoritmos de ordenamiento, benchmark de ordenamiento) y corregir el bug de `min()`/`max()` | `engine/trees.py`, `engine/sorting.py`, `benchmarks/sorting_benchmark.py` | _(llenar)_ |
| | | | | |

## Qué hicimos nosotros sin IA
- _(p. ej. decidir qué significa una arista del grafo, correr y leer los benchmarks, preparar la ronda sorpresa…)_

## Cómo verificamos que el código está bien
- 46 tests unitarios (`python -m unittest discover -s tests -t .`)
- El benchmark compara cada índice contra la fuerza bruta y truena (`assert`) si dan resultados distintos.
