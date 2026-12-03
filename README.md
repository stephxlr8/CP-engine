# Postal Engine — Yucatán Data Labs

Motor de búsqueda para el **Catálogo Nacional de Códigos Postales** de Correos de México (~145 mil asentamientos).
La idea es demostrar que **la estructura de datos correcta le gana a la fuerza bruta**.

Todo está hecho en Python puro, con **estructuras propias**. El BST y los algoritmos de ordenamiento son **el código que vimos en clase**, adaptado al proyecto (cada cambio está marcado con `# CAMBIO`). Usamos listas de Python como en clase, pero ningún índice usa `dict`, `set`, `sorted()`, `heapq` ni `bisect`: esos solo aparecen en `benchmarks/` como **baseline** para comparar.

## Resultados principales (dataset completo, 144,593 filas)

| Consulta | Fuerza bruta | Nuestro índice | Aceleración |
|---|---|---|---|
| CP exacto (`97000`) | 5,677 µs | **1.2 µs** (hash table) | **x4,545** |
| Rango (`97000–97299`) | 5,661 µs | **36 µs** (AVL) | **x157** |
| Autocompletar (`san ped…`) | 224,150 µs | **33 µs** (trie) | **x6,723** |

El rango acelera "solo" x157 porque devuelve muchos resultados: cuesta O(log n + k), y buena parte del tiempo se va en juntar los k resultados.

Otros resultados:

- **Ordenar las 144 mil filas por (municipio, colonia):** merge sort tarda 0.4 s y heap sort 0.7 s. Bubble sort tardaría unos **27 minutos** (estimado con O(n²); medido hasta 10 mil filas).
- **Top-10 con heap:** 8 ms, contra 43 ms de ordenar todo (32 mil CPs).
- **BST vs AVL con datos ordenados (8,000 llaves):** el BST de clase queda con altura 8,000 y su `search()` visita en promedio 4,114 nodos. El AVL queda con altura 13 y visita 12.
- **Caché LRU** (carga realista, tipo Zipf): con 1,024 entradas acierta el 80 % de las veces, y el tiempo por consulta baja de 57 µs a 19 µs.

Las tablas completas están en [`results/summary.md`](results/summary.md) y las gráficas en `results/charts/`.

---

## Cómo correrlo

Requisitos: **Python 3.10+**. Para generar las gráficas también se necesita `pip install matplotlib`. Nada más.

```bash
# 1) Dataset: descarga el TXT de
#    https://www.correosdemexico.gob.mx/SSLServicios/ConsultaCP/CodigoPostal_Exportar.aspx
#    y guárdalo como data/CPdescarga.txt  (no se sube al repo: ver .gitignore)

# 2) Demo interactiva (la del pitch)
python cli.py

# 3) Tests unitarios (46 tests, no necesitan el dataset)
python -m unittest discover -s tests -t . -v

# 4) Benchmark completo (~1-2 min) -> results/*.csv, summary.md y charts/
python benchmarks/run_benchmarks.py
python benchmarks/run_benchmarks.py --quick      # versión rápida
python benchmarks/sorting_benchmark.py           # solo ordenamiento (estilo clase)
```

### Comandos de la demo (`python cli.py`)

```
codigo 97000                   búsqueda exacta (hash table)
bruta codigo 97000             lo mismo con fuerza bruta, para comparar en vivo
rango 97000 97299              rango de CPs (AVL)
auto chuburna                  autocompletar colonia (trie)
top 10 municipio               Top-K con heap  (también: estado, tipo, cp)
ordenar merge yucatan          ordenar por municipio y colonia
                               (bubble|selection|insertion|merge|heap)
bfs Mérida 2                   municipios a ≤ 2 saltos (BFS)
ruta Mérida -> Valladolid      ruta más corta (Dijkstra)
deshacer / rehacer             historial (pilas)
encolar cp 24000  /  lote      cola de consultas pendientes
stats                          métricas de índices y caché
```

**Guion sugerido para la demo de 3 min:** `bruta codigo 97000` → `codigo 97000` (mostrar los ms) → `auto chuburna` → `rango 97000 97299` → `ruta Mérida -> Valladolid` → `deshacer` (sale `[caché]`) → `stats`.

---

## Estructura del repo

```
engine/
  linear.py       DynamicArray, Stack, Queue                 (Módulo A, D)
  hash_table.py   HashTable con encadenamiento separado      (Módulo A)
  trees.py        BST de clase (+ rangos) y AVLTree (booster) (Módulo A)
  trie.py         Trie hijo-izquierdo/hermano-derecho        (Módulo A)
  sorting.py      bubble, selection, insertion, merge (clase)
                  + heap sort + orden multi-llave            (Módulo B)
  heap.py         MinHeap + top_k                            (Módulo B)
  graph.py        Grafo de municipios, BFS, Dijkstra         (Módulo C)
  history.py      Undo/redo (2 pilas) + lote (cola)          (Módulo D)
  lru.py          Caché LRU (booster)                        (Booster)
  loader.py       Carga + limpieza del archivo (ronda sorpresa)
  text.py         Normalización (sin acentos, minúsculas)
  core.py         PostalEngine: une todo + versiones de fuerza bruta
cli.py            demo interactiva
benchmarks/       run_benchmarks.py, sorting_benchmark.py (clase) y charts.py
tests/            unittest (estructuras, índices, sorting/heap, motor)
results/          CSVs, summary.md, charts/*.png
```

---

## Decisiones de diseño

| Decisión | Por qué |
|---|---|
| **Hash table con encadenamiento separado**, hash polinomial base 31 y rehash al pasar de 0.75 de factor de carga | Es fácil de explicar y borrar es sencillo. Con el dataset completo la cadena más larga mide 6. |
| **La llave del hash es el CP como texto** (`"01000"`) | Conserva los ceros a la izquierda. |
| **BST = el de clase**, con 3 cambios: los valores repetidos agrupan registros (un CP tiene varias colonias), se agregó `range_query()` y se corrigió el bug de `min()`/`max()` | En clase, `min()` y `max()` tenían el `return` dentro del `while`, así que regresaban el 2º nodo y no el último. |
| **AVL como índice de rangos** (hereda del BST de clase; solo cambia `insert`) | El archivo de SEPOMEX viene **ordenado por CP**. Con datos ordenados el BST de clase se vuelve una lista (altura = n) y sus recorridos recursivos truenan con `RecursionError`. El BST normal sigue disponible con `--tree bst`, que baraja el orden de inserción. |
| **Trie hijo-izquierdo/hermano-derecho** con hermanos ordenados | No necesita un `dict` de hijos. Usar 40 casillas por nodo costaría unos 200 MB con 620 mil nodos. Además el autocompletado sale en orden alfabético sin ordenar después. |
| **Normalizar texto** (sin acentos, minúsculas) | El usuario puede escribir `merida` y encuentra Mérida. Al ordenar, "Álvaro Obregón" no se va al final (en Unicode 'Á' > 'Z'). |
| **Ordenamiento = algoritmos de clase sin tocar**, usando "decorar-ordenar-desdecorar" | Cada registro se vuelve `(llave, posición)`, con llave = `("merida", "centro")`. Los algoritmos de clase comparan esas tuplas tal cual: primero la llave y, si empata, la posición. Así funciona el orden por varias llaves y además todos quedan estables. |
| **Grafo: nodo = municipio, arista = misma oficina postal O misma zona postal (3 primeros dígitos del CP)** | Si una oficina o zona reparte en ambos municipios, están conectados en la vida real. Solo con la oficina, el grafo quedaba en 688 pedazos; con las dos reglas, los 106 municipios de Yucatán forman una sola componente. |
| **Peso de la arista = diferencia entre los CP más bajos** | El dataset no trae coordenadas. Como los CP se asignan por zona geográfica, la diferencia numérica sirve como proxy de la distancia. |
| **Undo/redo con 2 pilas, lote con cola** | Funciona como los botones atrás y adelante del navegador. Hacer una consulta nueva borra el "rehacer". |

## Complejidad

| Operación | Estructura | Promedio | Peor caso | Memoria |
|---|---|---|---|---|
| CP exacto | Hash table | O(1) | O(n) (todo en una cadena) | O(n) |
| Rango [a, b] | AVL | O(log n + k) | O(log n + k) | O(n) |
| Rango [a, b] | BST normal | O(log n + k) | O(n + k) (datos ordenados) | O(n) |
| Autocompletar | Trie | O(P·σ + k) | O(P·σ + k) | O(total de caracteres) |
| Fuerza bruta (cualquiera) | Arreglo | O(n) | O(n) | O(1) |
| Bubble / selection / insertion | — | O(n²) | O(n²) | O(1) |
| Merge sort | — | O(n log n) | O(n log n) | O(n), estable |
| Heap sort | — | O(n log n) | O(n log n) | O(1), no estable |
| Top-K | Min-heap de tamaño k | O(n log k) | O(n log k) | O(k) |
| BFS a N saltos | Lista de adyacencia + cola | O(V + E) | O(V + E) | O(V) |
| Dijkstra | Lista de adyacencia + min-heap | O((V+E) log V) | O((V+E) log V) | O(V) |
| Caché LRU get/put | Hash + lista doble | O(1) | O(1) | O(capacidad) |

k = resultados, P = largo del prefijo, σ = hijos por nodo del trie.

## Boosters implementados

1. **AVL vs BST con datos ordenados.** Rotaciones LL, RR, LR y RL. Ver `results/charts/4_bst_vs_avl.png`.
2. **Caché LRU** delante del motor, con su tasa de aciertos medida. Ver `results/charts/5_cache_lru.png`.

## Limitaciones y qué mejoraríamos

- **El peso del grafo es aproximado** (diferencia de CP, no kilómetros). Lo mejoraríamos cruzando el dataset con coordenadas de INEGI.
- **El trie usa mucha memoria** (55 MB, contra 8 MB del hash). Una mejora sería un *radix trie*, que comprime las cadenas sin bifurcaciones.
- **Python puro es más lento que C:** nuestra hash table tarda 1.2 µs y el `dict` de Python 0.8 µs. La complejidad es la misma; la diferencia es la constante.
- **El AVL no tiene `delete`** (el de clase rompería el balance). El motor no borra CPs, así que lo dejamos como mejora futura.
- **El autocompletado solo busca por el inicio del nombre**, así que "Hidalgo" no encuentra "Chuburna de Hidalgo". Se podría indexar cada palabra del nombre.
- **Faltan dos boosters:** fuzzy search (distancia de edición podada con el trie) y un índice en disco.

---

## Preparación para la ronda sorpresa (20 min)

| Si el archivo trae… | Qué hacer | Dónde |
|---|---|---|
| **Valores sucios** (espacios, CP sin ceros, CP con letras, nombres vacíos) | Ya se limpia solo; el reporte de carga dice cuántas filas se repararon o descartaron | `loader.py` |
| **Duplicados** | `python cli.py --dedup` (se detectan con una HashTable) | `loader.py` |
| **Otro formato** (CSV con `,` `;` o tab, UTF-8, columnas en otro orden) | Ya se detecta solo; si una columna tiene otro nombre, se agrega a `COLUMNS` | `loader.py` |
| **Archivo mucho más grande** | Probar con `--quick`. Hash, AVL y trie escalan bien. Si no cabe en RAM, se necesita un índice en disco (booster 4) | `benchmarks/` |
| **Nueva consulta** (por ejemplo, colonia exacta o municipio) | Crear otra `HashTable` con llave = `normalize(campo)` en `core.py` y un `if op == ...` en `_execute` | `core.py` |
| **Datos ordenados o al revés** | El AVL no se ve afectado; con el BST normal se vería la degeneración | `trees.py` |

Truco: `python benchmarks/run_benchmarks.py --data archivo_sorpresa.txt --quick` regenera todos los números con el archivo nuevo.

## Uso de IA

Ver [`AI_LOG.md`](AI_LOG.md).
