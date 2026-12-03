"""
Benchmark de ORDENAMIENTO — basado en el código que vimos en clase.

Diferencias con el de clase:
  - Los datos ya no son enteros aleatorios: son los REGISTROS del catálogo de
    Correos de México, ordenados por (municipio, colonia) — orden multi-llave.
  - Tamaños del proyecto: 1,000 / 10,000 / 50,000 / dataset completo.
  - Se agrega heap sort (requisito) y sorted() de Python como baseline.
  - Como 50,000 no es 10 veces 10,000, la estimación de los cuadráticos usa
    (n / n_anterior)² en vez de "x100".

Uso:
    python benchmarks/sorting_benchmark.py            # completo (~2 min)
    python benchmarks/sorting_benchmark.py --quick    # cuadráticos solo hasta 1,000
"""

import argparse
import csv
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine import load_records, multi_key, ALGORITMOS as ALGS  # noqa: E402

# ---------- 2. Algoritmos ----------
# (los de clase viven en engine/sorting.py; aquí solo los nombramos)
ALGORITMOS = {
    "Bubble sort": ALGS["bubble"],
    "Selection sort": ALGS["selection"],
    "Insertion sort": ALGS["insertion"],
    "Merge sort": ALGS["merge"],
    "Heap sort": ALGS["heap"],
    "sorted() Python (baseline)": sorted,
}
CUADRATICOS = ("Bubble sort", "Selection sort", "Insertion sort")


# ---------- 1. Datos ----------
def preparar_datos(records, tamanos, seed=42):
    """Para cada n: una muestra aleatoria de registros, ya DECORADA como
    (llave, posición) — igual que hace engine.sorting.ordenar().
    La llave es (municipio, colonia) sin acentos."""
    random.seed(seed)  # reproducible
    llave = multi_key("municipio", "colonia")
    todos = list(records)
    datos = {}
    for n in tamanos:
        muestra = random.sample(todos, n) if n < len(todos) else todos[:]
        random.shuffle(muestra)
        datos[n] = [(llave(r), i) for i, r in enumerate(muestra)]
    return datos


# ---------- 3. Medición ----------
def medir(func, lista, reps):
    # Verificar que ordena bien
    assert func(lista.copy()) == sorted(lista), f"{func.__name__} falló"
    tiempos = []
    for _ in range(reps):
        copia = lista.copy()  # mismos datos para todos
        t0 = time.perf_counter()
        func(copia)
        tiempos.append(time.perf_counter() - t0)
    return sum(tiempos) / len(tiempos)


def correr(records, quick=False):
    full = len(records)
    TAMANOS = [n for n in (1000, 10000, 50000) if n < full] + [full]
    REPETICIONES = {n: (5 if n <= 1000 else 1) for n in TAMANOS}
    LIMITE_CUADRATICOS = 1000 if quick else 10000  # arriba de esto se estima
    DATOS = preparar_datos(records, TAMANOS)

    resultados = {nombre: {} for nombre in ALGORITMOS}
    estimado = set()

    for nombre, func in ALGORITMOS.items():
        anterior = None
        for n in TAMANOS:
            if nombre in CUADRATICOS and n > LIMITE_CUADRATICOS:
                # O(n²): k veces más datos -> ~k² veces más tiempo
                resultados[nombre][n] = resultados[nombre][anterior] * (n / anterior) ** 2
                estimado.add((nombre, n))
            else:
                print(f"Midiendo {nombre} con n={n:,}...")
                resultados[nombre][n] = medir(func, DATOS[n], REPETICIONES[n])
                anterior = n

    # ---------- 4. Tabla ----------
    print("\nTiempos promedio en SEGUNDOS (* = estimado)")
    print(f"{'Algoritmo':<28}" + "".join(f"{n:>14,}" for n in TAMANOS))
    for nombre in ALGORITMOS:
        fila = f"{nombre:<28}"
        for n in TAMANOS:
            marca = "*" if (nombre, n) in estimado else ""
            fila += f"{resultados[nombre][n]:>13.5f}{marca or ' '}"
        print(fila)

    # guardar CSV para el reporte y la gráfica
    rows = []
    for nombre in ALGORITMOS:
        for n in TAMANOS:
            rows.append((n, nombre, round(resultados[nombre][n], 6),
                         "sí" if (nombre, n) in estimado else "no"))
    path = os.path.join(ROOT, "results", "sorting.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["n", "algoritmo", "segundos", "estimado"])
        w.writerows(rows)
    print(f"  -> {os.path.relpath(path, ROOT)}")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "CPdescarga.txt"))
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    records, report = load_records(args.data)
    print(report)
    correr(records, args.quick)
    # ---------- 5. Gráfica ----------
    from charts import chart_sorting
    chart_sorting(os.path.join(ROOT, "results"), os.path.join(ROOT, "results", "charts"))
    print("  -> results/charts/3_ordenamiento.png")


if __name__ == "__main__":
    main()
