# Resultados del benchmark

Dataset: 144,593 registros (Correos de México). Python 3.13.18.
Tiempos = promedio por consulta. Fuerza bruta = revisar todas las filas.

## Consultas: fuerza bruta vs índice

| n | Consulta | Índice | Fuerza bruta (µs) | Índice (µs) | Python baseline (µs) | Aceleración |
|---|---|---|---|---|---|---|
| 1,000 | CP exacto | hash table | 37.9 | 0.6 | 0.15 | x66 |
| 1,000 | Rango de CP | AVL | 38.5 | 2.2 | 0.46 | x18 |
| 1,000 | Prefijo de colonia | trie | 1,239.7 | 20.1 | — | x62 |
| 10,000 | CP exacto | hash table | 1,070.8 | 1.2 | 0.41 | x891 |
| 10,000 | Rango de CP | AVL | 790.9 | 16.4 | 1.73 | x48 |
| 10,000 | Prefijo de colonia | trie | 13,186.6 | 31.4 | — | x420 |
| 50,000 | CP exacto | hash table | 3,879.0 | 1.4 | 0.56 | x2,711 |
| 50,000 | Rango de CP | AVL | 2,045.5 | 22.8 | 3.04 | x90 |
| 50,000 | Prefijo de colonia | trie | 65,182.3 | 32.2 | — | x2,021 |
| 144,593 | CP exacto | hash table | 5,677.3 | 1.2 | 0.79 | x4,545 |
| 144,593 | Rango de CP | AVL | 5,660.8 | 36.1 | 6.73 | x157 |
| 144,593 | Prefijo de colonia | trie | 224,150.2 | 33.3 | — | x6,723 |

## Construcción de índices (ms)

| n | Índice | ms |
|---|---|---|
| 1,000 | hash table (CP) | 3.1 |
| 1,000 | AVL (rangos) | 3.5 |
| 1,000 | trie (colonias) | 8.9 |
| 10,000 | hash table (CP) | 33.7 |
| 10,000 | AVL (rangos) | 33.5 |
| 10,000 | trie (colonias) | 135.5 |
| 50,000 | hash table (CP) | 202.3 |
| 50,000 | AVL (rangos) | 181.6 |
| 50,000 | trie (colonias) | 508.1 |
| 144,593 | hash table (CP) | 174.9 |
| 144,593 | AVL (rangos) | 812.1 |
| 144,593 | trie (colonias) | 2,113.6 |

## Memoria por índice (MB, tracemalloc)

| n | Índice | MB |
|---|---|---|
| 1,000 | hash table (CP) | 0.21 |
| 1,000 | AVL (rangos) | 0.18 |
| 1,000 | trie (colonias) | 0.81 |
| 10,000 | hash table (CP) | 1.63 |
| 10,000 | AVL (rangos) | 1.34 |
| 10,000 | trie (colonias) | 5.78 |
| 50,000 | hash table (CP) | 4.73 |
| 50,000 | AVL (rangos) | 3.93 |
| 50,000 | trie (colonias) | 22.68 |
| 144,593 | hash table (CP) | 8.39 |
| 144,593 | AVL (rangos) | 6.83 |
| 144,593 | trie (colonias) | 55.15 |

## Ordenamiento por (municipio, colonia) — segundos (* = estimado con O(n²))

| n | Algoritmo | Segundos |
|---|---|---|
| 1,000 | Bubble sort | 0.0392 |
| 10,000 | Bubble sort | 7.8081 |
| 50,000 | Bubble sort | 195.2023 * |
| 144,593 | Bubble sort | 1,632.4482 * |
| 1,000 | Selection sort | 0.0226 |
| 10,000 | Selection sort | 8.3469 |
| 50,000 | Selection sort | 208.6714 * |
| 144,593 | Selection sort | 1,745.0887 * |
| 1,000 | Insertion sort | 0.0183 |
| 10,000 | Insertion sort | 2.8467 |
| 50,000 | Insertion sort | 71.1674 * |
| 144,593 | Insertion sort | 595.1625 * |
| 1,000 | Merge sort | 0.0011 |
| 10,000 | Merge sort | 0.0191 |
| 50,000 | Merge sort | 0.1126 |
| 144,593 | Merge sort | 0.3982 |
| 1,000 | Heap sort | 0.0017 |
| 10,000 | Heap sort | 0.0312 |
| 50,000 | Heap sort | 0.1974 |
| 144,593 | Heap sort | 0.7065 |
| 1,000 | sorted() Python (baseline) | 0.0003 |
| 10,000 | sorted() Python (baseline) | 0.0075 |
| 50,000 | sorted() Python (baseline) | 0.0410 |
| 144,593 | sorted() Python (baseline) | 0.1119 |

## Top-10 con heap vs ordenar todo

| Registros | CPs distintos | Heap (ms) | Merge sort completo (ms) |
|---|---|---|---|
| 1,000 | 940 | 0.3 | 0.66 |
| 10,000 | 7,012 | 1.88 | 7.28 |
| 50,000 | 19,881 | 5.55 | 24.59 |
| 144,593 | 32,080 | 8.37 | 43.18 |

## BST vs AVL

| n | Entrada | Árbol | Construir (ms) | Altura | Comparaciones | Buscar (µs) | Nodos visitados |
|---|---|---|---|---|---|---|---|
| 500 | ordenado | BST | 6.8 | 500 | 124,750 | 8.55 | 257.6 |
| 500 | ordenado | AVL | 1.1 | 9 | 3,989 | 0.35 | 8.0 |
| 500 | aleatorio | BST | 0.3 | 19 | 4,679 | 0.45 | 10.4 |
| 500 | aleatorio | AVL | 1.1 | 11 | 3,838 | 0.39 | 8.2 |
| 1,000 | ordenado | BST | 26.1 | 1,000 | 499,500 | 18.48 | 514.6 |
| 1,000 | ordenado | AVL | 2.5 | 10 | 8,977 | 0.35 | 8.9 |
| 1,000 | aleatorio | BST | 0.8 | 20 | 10,429 | 0.49 | 11.2 |
| 1,000 | aleatorio | AVL | 2.5 | 12 | 8,690 | 0.4 | 9.1 |
| 2,000 | ordenado | BST | 105.3 | 2,000 | 1,999,000 | 38.56 | 1028.8 |
| 2,000 | ordenado | AVL | 5.7 | 11 | 19,953 | 0.44 | 10.0 |
| 2,000 | aleatorio | BST | 1.7 | 23 | 23,607 | 0.51 | 12.7 |
| 2,000 | aleatorio | AVL | 5.5 | 13 | 19,404 | 0.43 | 10.2 |
| 4,000 | ordenado | BST | 458.3 | 4,000 | 7,998,000 | 78.68 | 2057.1 |
| 4,000 | ordenado | AVL | 12.3 | 12 | 43,905 | 0.48 | 11.0 |
| 4,000 | aleatorio | BST | 3.7 | 27 | 52,434 | 0.64 | 13.9 |
| 4,000 | aleatorio | AVL | 12.1 | 14 | 42,916 | 0.52 | 11.1 |
| 8,000 | ordenado | BST | 1,655.1 | 8,000 | 31,996,000 | 156.71 | 4113.6 |
| 8,000 | ordenado | AVL | 29.1 | 13 | 95,809 | 0.61 | 12.1 |
| 8,000 | aleatorio | BST | 8.5 | 28 | 115,990 | 0.68 | 15.5 |
| 8,000 | aleatorio | AVL | 28.3 | 15 | 94,030 | 0.57 | 12.3 |

## Caché LRU (carga Zipf)

| Capacidad | Consultas | Aciertos (%) | Total (ms) | µs/consulta |
|---|---|---|---|---|
| 0 | 20,000 | 0.0 | 1,130.4 | 56.5 |
| 16 | 20,000 | 24.7 | 985.5 | 49.3 |
| 64 | 20,000 | 43.5 | 806.7 | 40.3 |
| 256 | 20,000 | 61.3 | 624.0 | 31.2 |
| 1024 | 20,000 | 79.5 | 383.4 | 19.2 |
