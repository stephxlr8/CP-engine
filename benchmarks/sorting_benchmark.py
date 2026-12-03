import argparse
import csv
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine import load_records, multi_key, ALGORITMOS as ALGS


ALGORITMOS = {
    "Bubble sort": ALGS["bubble"],
    "Selection sort": ALGS["selection"],
    "Insertion sort": ALGS["insertion"],
    "Merge sort": ALGS["merge"],
    "Heap sort": ALGS["heap"],
    "sorted() Python (baseline)": sorted,
}
CUADRATICOS = ("Bubble sort", "Selection sort", "Insertion sort")


def preparar_datos(records, tamanos, seed=42):
    random.seed(seed)
    llave = multi_key("municipio", "colonia")
    todos = list(records)
    datos = {}
    for n in tamanos:
        muestra = random.sample(todos, n) if n < len(todos) else todos[:]
        random.shuffle(muestra)
        datos[n] = [(llave(r), i) for i, r in enumerate(muestra)]
    return datos


def medir(func, lista, reps):
    assert func(lista.copy()) == sorted(lista), f"{func.__name__} falló"
    tiempos = []
    for _ in range(reps):
        copia = lista.copy()
        t0 = time.perf_counter()
        func(copia)
        tiempos.append(time.perf_counter() - t0)
    return sum(tiempos) / len(tiempos)


def correr(records, quick=False):
    full = len(records)
    TAMANOS = [n for n in (1000, 10000, 50000) if n < full] + [full]
    REPETICIONES = {n: (5 if n <= 1000 else 1) for n in TAMANOS}
    LIMITE_CUADRATICOS = 1000 if quick else 10000
    DATOS = preparar_datos(records, TAMANOS)

    resultados = {nombre: {} for nombre in ALGORITMOS}
    estimado = set()

    for nombre, func in ALGORITMOS.items():
        anterior = None
        for n in TAMANOS:
            if nombre in CUADRATICOS and n > LIMITE_CUADRATICOS:
                resultados[nombre][n] = resultados[nombre][anterior] * (n / anterior) ** 2
                estimado.add((nombre, n))
            else:
                print(f"Midiendo {nombre} con n={n:,}...")
                resultados[nombre][n] = medir(func, DATOS[n], REPETICIONES[n])
                anterior = n

    print("\nTiempos promedio en SEGUNDOS (* = estimado)")
    print(f"{'Algoritmo':<28}" + "".join(f"{n:>14,}" for n in TAMANOS))
    for nombre in ALGORITMOS:
        fila = f"{nombre:<28}"
        for n in TAMANOS:
            marca = "*" if (nombre, n) in estimado else ""
            fila += f"{resultados[nombre][n]:>13.5f}{marca or ' '}"
        print(fila)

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

    from charts import chart_sorting
    chart_sorting(os.path.join(ROOT, "results"), os.path.join(ROOT, "results", "charts"))
    print("  -> results/charts/3_ordenamiento.png")


if __name__ == "__main__":
    main()
