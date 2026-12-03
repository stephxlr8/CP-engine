"""
BENCHMARK — el corazón del proyecto.

Mide, con n = 1,000 / 10,000 / 50,000 / dataset completo:
  1. Fuerza bruta vs índices en 3 tipos de consulta (CP exacto, rango, prefijo)
     (+ baseline de Python: dict y bisect, SOLO como referencia)
  2. Tiempo de construcción y memoria de cada índice (tracemalloc)
  3. Ordenamiento: algoritmos de clase + heap sort (ver sorting_benchmark.py)
  4. Top-K con heap vs ordenar todo
  5. Booster: BST vs AVL con datos ORDENADOS
  6. Booster: caché LRU, tasa de aciertos con una carga realista (Zipf)

Uso:
    python benchmarks/run_benchmarks.py                 # todo (~3-5 min)
    python benchmarks/run_benchmarks.py --quick         # versión rápida para probar
    python benchmarks/run_benchmarks.py --data otro.txt # con otro archivo (ronda sorpresa)

Resultados: results/*.csv, results/summary.md y gráficas en results/charts/.
"""

import argparse
import bisect
import csv
import os
import random
import sys
import time
import tracemalloc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine import (DynamicArray, HashTable, BST, AVLTree, Trie, LRUCache, PostalEngine,  # noqa: E402
                    load_records, ordenar, top_k)
from engine.hash_table import append_to_bucket  # noqa: E402
from engine.text import normalize  # noqa: E402

RESULTS = os.path.join(ROOT, "results")
SEED = 42


# ----------------------------------------------------------------------
# utilidades
# ----------------------------------------------------------------------
def timeit(fn, repeat=1):
    """Promedio en microsegundos de llamar fn() `repeat` veces."""
    t = time.perf_counter()
    for _ in range(repeat):
        out = fn()
    return (time.perf_counter() - t) / repeat * 1e6, out


def mean_us(fn, queries):
    t = time.perf_counter()
    for q in queries:
        fn(q)
    return (time.perf_counter() - t) / len(queries) * 1e6


def sample(records, n, rng):
    """Muestra aleatoria de n registros, conservando el orden del archivo."""
    if n >= len(records):
        return records
    idx = sorted(rng.sample(range(len(records)), n))
    out = DynamicArray(n)
    for i in idx:
        out.append(records[i])
    return out


def write_csv(name, rows, header):
    path = os.path.join(RESULTS, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  -> {os.path.relpath(path, ROOT)}")


def fmt_n(n):
    return f"{n:,}"


# ----------------------------------------------------------------------
# 1 + 2. Consultas: fuerza bruta vs índices, construcción y memoria
# ----------------------------------------------------------------------
def bench_queries(records, sizes, quick):
    print("\n[1] Fuerza bruta vs índices")
    rows, build_rows, mem_rows = [], [], []
    for n in sizes:
        rng = random.Random(SEED)
        recs = sample(records, n, rng)
        e = PostalEngine(recs, tree="avl", build_graph=False, cache_size=0)
        for name, secs in e.build_times:
            build_rows.append((len(recs), name, round(secs * 1000, 2)))

        all_cps = [r.cp for r in recs]
        cps = [rng.choice(all_cps) for _ in range(150)] + [f"{rng.randint(0, 99999):05d}" for _ in range(50)]
        ranges = []
        for _ in range(100):
            lo = int(rng.choice(all_cps))
            ranges.append((lo, lo + 299))                 # ventana de 300 códigos, como 97000-97299
        prefixes = [normalize(rng.choice(recs).colonia)[:3] for _ in range(100)]

        # baseline de Python (dict y lista ordenada + bisect), SOLO para comparar
        py_dict = {}
        for r in recs:
            py_dict.setdefault(r.cp, []).append(r)
        py_sorted = sorted(recs, key=lambda r: r.cp_int)
        py_keys = [r.cp_int for r in py_sorted]

        def py_range(q):
            i = bisect.bisect_left(py_keys, q[0])
            j = bisect.bisect_right(py_keys, q[1])
            return py_sorted[i:j]

        # verificar que el índice da lo mismo que la fuerza bruta
        for cp in cps[:20]:
            assert len(e.find_by_cp(cp)) == len(e.brute_find_by_cp(cp))
        for q in ranges[:10]:
            assert len(e.find_range(*q)) == len(e.brute_find_range(*q))
        for p in prefixes[:5]:
            assert e.autocomplete(p).to_pylist() == e.brute_autocomplete(p).to_pylist()

        # la fuerza bruta es lenta: con datos grandes usamos menos consultas (promedio igual)
        nb = 200 if n <= 10000 else (40 if not quick else 15)
        nb_auto = 100 if n <= 10000 else (15 if not quick else 5)

        tests = (
            ("CP exacto", cps, cps[:nb], e.brute_find_by_cp, e.find_by_cp, "hash table",
             lambda q: py_dict.get(q, ())),
            ("Rango de CP", ranges, ranges[:nb], lambda q: e.brute_find_range(*q),
             lambda q: e.find_range(*q), "AVL", py_range),
            ("Prefijo de colonia", prefixes, prefixes[:nb_auto], e.brute_autocomplete,
             e.autocomplete, "trie", None),
        )
        for qtype, qs, qs_brute, brute, idx, idx_name, base in tests:
            t_b = mean_us(brute, qs_brute)
            t_i = mean_us(idx, qs)
            t_p = mean_us(base, qs) if base else ""
            rows.append((len(recs), qtype, idx_name, round(t_b, 2), round(t_i, 2),
                         round(t_p, 2) if t_p != "" else "", round(t_b / t_i, 1)))
            print(f"  n={fmt_n(len(recs)):>8}  {qtype:<19} bruta={t_b:>10.1f} µs   "
                  f"{idx_name}={t_i:>7.1f} µs   x{t_b / t_i:,.0f} más rápido")

        # memoria de cada índice (tracemalloc mide lo que Python reserva)
        for name, build in (("hash table (CP)", lambda: _build_hash(recs)),
                            ("AVL (rangos)", lambda: _build_avl(recs)),
                            ("trie (colonias)", lambda: _build_trie(recs))):
            tracemalloc.start()
            obj = build()
            cur, _peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            del obj
            mem_rows.append((len(recs), name, round(cur / 1024 / 1024, 2)))

    write_csv("queries.csv", rows, ["n", "consulta", "indice", "fuerza_bruta_us",
                                    "indice_us", "python_baseline_us", "aceleracion_x"])
    write_csv("build_times.csv", build_rows, ["n", "indice", "ms"])
    write_csv("memory.csv", mem_rows, ["n", "indice", "MB"])
    return rows, build_rows, mem_rows


def _build_hash(recs):
    h = HashTable()
    for r in recs:
        append_to_bucket(h, r.cp, r)
    return h


def _build_avl(recs):
    t = AVLTree()
    for r in recs:
        t.insert(r.cp_int, r)
    return t


def _build_trie(recs):
    t = Trie()
    for r in recs:
        t.insert(r.colonia, r)
    return t


# ----------------------------------------------------------------------
# 3. Ordenamiento -> benchmarks/sorting_benchmark.py (basado en el código de clase)
# ----------------------------------------------------------------------
def bench_sorting(records, quick):
    print("\n[3] Ordenamiento por (municipio, colonia)")
    import sorting_benchmark
    return sorting_benchmark.correr(records, quick)


# ----------------------------------------------------------------------
# 4. Top-K
# ----------------------------------------------------------------------
def bench_topk(records, sizes):
    print("\n[4] Top-10 CPs con más asentamientos: heap vs ordenar todo")
    rows = []
    for n in sizes:
        recs = sample(records, n, random.Random(SEED))
        counts = HashTable()
        for r in recs:
            counts.put(r.cp, counts.get(r.cp, 0) + 1)
        items = DynamicArray.from_iterable(counts.items())
        us_heap, a = timeit(lambda: top_k(items, 10, score=lambda kv: kv[1]), repeat=3)
        us_sort, b = timeit(lambda: ordenar(items, "merge", key=lambda kv: -kv[1])[:10], repeat=3)
        assert [s for s, _ in a] == [kv[1] for kv in b]
        rows.append((len(recs), len(items), round(us_heap / 1000, 2), round(us_sort / 1000, 2)))
        print(f"  n={fmt_n(len(recs)):>8} ({len(items):>6} CPs)  heap={us_heap / 1000:7.2f} ms  "
              f"ordenar todo={us_sort / 1000:8.2f} ms")
    write_csv("topk.csv", rows, ["n_registros", "n_cps", "heap_topk_ms", "merge_sort_todo_ms"])
    return rows


# ----------------------------------------------------------------------
# 5. BST vs AVL con datos ordenados
# ----------------------------------------------------------------------
def bench_bst_vs_avl(quick):
    print("\n[5] BST normal vs AVL (llaves ordenadas vs aleatorias)")
    sizes = [500, 1000, 2000, 4000] + ([] if quick else [8000])
    rows = []
    for n in sizes:
        keys_sorted = list(range(n))
        keys_random = random.Random(SEED).sample(keys_sorted, n)
        probes = random.Random(1).choices(keys_sorted, k=1000)
        for order, keys in (("ordenado", keys_sorted), ("aleatorio", keys_random)):
            for cls in (BST, AVLTree):
                t = cls()
                t0 = time.perf_counter()
                for k in keys:
                    t.insert(k, k)
                build_ms = (time.perf_counter() - t0) * 1000
                search_us = mean_us(t.search, probes)
                visits = sum(t.search(p)[1] for p in probes) / len(probes)   # search() de clase
                name = "BST" if cls is BST else "AVL"
                rows.append((n, order, name, round(build_ms, 2), t.height(), t.comparisons,
                             round(search_us, 2), round(visits, 1)))
                if order == "ordenado":
                    print(f"  n={n:>5}  {order:<9} {name}: altura={t.height():>5}  "
                          f"construir={build_ms:>9.1f} ms  visitas por búsqueda={visits:>7.1f}")
    write_csv("bst_vs_avl.csv", rows, ["n", "orden_entrada", "arbol", "construir_ms",
                                       "altura", "comparaciones", "buscar_us", "visitas_promedio"])
    return rows


# ----------------------------------------------------------------------
# 6. Caché LRU
# ----------------------------------------------------------------------
def bench_lru(records, quick):
    print("\n[6] Caché LRU con carga tipo Zipf (pocas consultas muy populares)")
    rng = random.Random(SEED)
    e = PostalEngine(records, build_graph=False, cache_size=0)
    pool = ([f"cp {r.cp}" for r in rng.sample(records.to_pylist(), 3000)] +
            [f"auto {normalize(r.colonia)[:3]}" for r in rng.sample(records.to_pylist(), 1000)] +
            [f"rango {r.cp_int} {r.cp_int + 299}" for r in rng.sample(records.to_pylist(), 1000)])
    rng.shuffle(pool)
    weights = [1 / (rank + 1) ** 1.0 for rank in range(len(pool))]        # Zipf s=1
    workload = rng.choices(pool, weights=weights, k=4000 if quick else 20000)
    rows = []
    for cap in (0, 16, 64, 256, 1024):
        e.cache = LRUCache(cap) if cap else None
        t0 = time.perf_counter()
        for q in workload:
            e.run(q, record=False)
        total = time.perf_counter() - t0
        hit = e.cache.hit_rate if e.cache else 0.0
        rows.append((cap, len(workload), round(hit * 100, 1), round(total * 1000, 1),
                     round(total / len(workload) * 1e6, 1)))
        print(f"  caché={cap:>5}  aciertos={hit * 100:5.1f}%  total={total * 1000:8.1f} ms")
    write_csv("lru.csv", rows, ["capacidad", "consultas", "hit_rate_pct", "total_ms", "us_por_consulta"])
    return rows


# ----------------------------------------------------------------------
# resumen en Markdown (para pegar en el reporte / Notion)
# ----------------------------------------------------------------------
def write_summary(q_rows, build_rows, mem_rows, sort_rows, topk_rows, tree_rows, lru_rows, report):
    L = ["# Resultados del benchmark", "",
         f"Dataset: {report.loaded:,} registros (Correos de México). Python {sys.version.split()[0]}.",
         "Tiempos = promedio por consulta. Fuerza bruta = revisar todas las filas.", "",
         "## Consultas: fuerza bruta vs índice", "",
         "| n | Consulta | Índice | Fuerza bruta (µs) | Índice (µs) | Python baseline (µs) | Aceleración |",
         "|---|---|---|---|---|---|---|"]
    for n, qt, idx, b, i, p, x in q_rows:
        L.append(f"| {n:,} | {qt} | {idx} | {b:,.1f} | {i:,.1f} | {p if p != '' else '—'} | x{x:,.0f} |")
    L += ["", "## Construcción de índices (ms)", "", "| n | Índice | ms |", "|---|---|---|"]
    L += [f"| {n:,} | {name} | {ms:,.1f} |" for n, name, ms in build_rows]
    L += ["", "## Memoria por índice (MB, tracemalloc)", "", "| n | Índice | MB |", "|---|---|---|"]
    L += [f"| {n:,} | {name} | {mb} |" for n, name, mb in mem_rows]
    L += ["", "## Ordenamiento por (municipio, colonia) — segundos (* = estimado con O(n²))", "",
          "| n | Algoritmo | Segundos |", "|---|---|---|"]
    L += [f"| {n:,} | {a} | {seg:,.4f}{' *' if est == 'sí' else ''} |" for n, a, seg, est in sort_rows]
    L += ["", "## Top-10 con heap vs ordenar todo", "", "| Registros | CPs distintos | Heap (ms) | Merge sort completo (ms) |",
          "|---|---|---|---|"]
    L += [f"| {n:,} | {c:,} | {h} | {s} |" for n, c, h, s in topk_rows]
    L += ["", "## BST vs AVL", "",
          "| n | Entrada | Árbol | Construir (ms) | Altura | Comparaciones | Buscar (µs) | Nodos visitados |",
          "|---|---|---|---|---|---|---|---|"]
    L += [f"| {n:,} | {o} | {a} | {b:,.1f} | {h:,} | {c:,} | {s} | {v} |" for n, o, a, b, h, c, s, v in tree_rows]
    L += ["", "## Caché LRU (carga Zipf)", "", "| Capacidad | Consultas | Aciertos (%) | Total (ms) | µs/consulta |",
          "|---|---|---|---|---|"]
    L += [f"| {c} | {q:,} | {h} | {t:,.1f} | {u} |" for c, q, h, t, u in lru_rows]
    path = os.path.join(RESULTS, "summary.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"  -> {os.path.relpath(path, ROOT)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "CPdescarga.txt"))
    ap.add_argument("--quick", action="store_true", help="menos repeticiones (para probar rápido)")
    ap.add_argument("--no-charts", action="store_true")
    args = ap.parse_args()

    os.makedirs(os.path.join(RESULTS, "charts"), exist_ok=True)
    print(f"Cargando {args.data} ...")
    records, report = load_records(args.data)
    print(f"  {report}")
    full = len(records)
    sizes = [n for n in (1000, 10000, 50000) if n < full] + [full]

    q = bench_queries(records, sizes, args.quick)
    s = bench_sorting(records, args.quick)
    k = bench_topk(records, sizes)
    t = bench_bst_vs_avl(args.quick)
    lru = bench_lru(records, args.quick)
    write_summary(*q, s, k, t, lru, report)

    if not args.no_charts:
        from charts import make_all
        make_all(RESULTS)
    print("\nListo.")


if __name__ == "__main__":
    main()
