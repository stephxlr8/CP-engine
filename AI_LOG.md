# Bitácora de uso de IA (apéndice)

| Fecha | Herramienta | Para qué se usó | Qué parte del repo | Qué revisamos / cambiamos nosotros |
|---|---|---|---|---|
| 2026-12-02 | ChatGPT | Asesoramiento general sobre el funcionamiento del código y resolución de dudas. | Repositorio en general. | Comprensión de la lógica y el funcionamiento del código. |
| 2026-12-02 | ChatGPT | Apoyo en la elaboración y organización de la presentación del proyecto. | Presentación del proyecto. | Selección y adaptación del contenido para la exposición. |

## Qué hicimos nosotros sin IA

- Desarrollo e implementación del código del proyecto.

## Cómo verificamos que el código está bien

- 46 tests unitarios (`python -m unittest discover -s tests -t .`).
- El benchmark compara cada índice contra la fuerza bruta y utiliza `assert` para detectar resultados distintos.
