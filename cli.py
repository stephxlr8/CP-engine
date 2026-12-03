"""
Demo interactiva del motor (para el DEMO EN VIVO de 3 minutos).

    python cli.py                         # usa data/CPdescarga.txt
    python cli.py --data otro_archivo.csv # ronda sorpresa
    python cli.py --dedup                 # quita duplicados al cargar
    python cli.py --tree bst              # usa el BST normal en vez del AVL
"""

import argparse
import os
import sys
import time

from engine import PostalEngine, load_records

HELP = """
Consultas:
  codigo 97000                 búsqueda exacta por código postal   (hash table)
  rango 97000 97299            todos los CP en un rango            (AVL / BST)
  auto san ped                 autocompletar nombre de colonia     (trie)
  top 10 [municipio|estado|tipo|cp]   los que tienen más asentamientos (heap)
  ordenar merge yucatan        ordenar por municipio y colonia
                               (bubble|selection|insertion|merge|heap)
  bfs Mérida 2                 municipios alcanzables en ≤N saltos (BFS)
  ruta Mérida -> Tizimín       ruta más corta entre municipios     (Dijkstra)
  bruta codigo 97000           lo mismo pero con FUERZA BRUTA, para comparar
                               (sirve con: codigo, rango, auto)
Historial y lote:
  deshacer / rehacer           volver a la consulta anterior / siguiente  (pilas)
  encolar <consulta>           agregar una consulta al lote               (cola)
  lote                         ejecutar todas las consultas encoladas
  historial                    ver historial
Otros:
  stats                        métricas de los índices y de la caché
  ayuda | salir
"""

MAX_ROWS = 12


def show(result):
    if result is None:
        print("  (no hay nada que deshacer/rehacer)")
        return
    tag = "  [caché]" if result.from_cache else ""
    status = "" if result.ok else "⚠ "
    print(f"  {status}{result.title}   ({result.elapsed_ms:.3f} ms){tag}")
    for i, row in enumerate(result.rows):
        if i == MAX_ROWS:
            print(f"    ... y {len(result.rows) - MAX_ROWS} más")
            break
        print(f"    {row}")


def brute(engine, args):
    op = args[0].lower() if args else ""
    t = time.perf_counter()
    if op in ("codigo", "cp") and len(args) == 2:
        n = len(engine.brute_find_by_cp(args[1]))
    elif op == "rango" and len(args) == 3:
        n = len(engine.brute_find_range(args[1], args[2]))
    elif op == "auto" and len(args) > 1:
        n = len(engine.brute_autocomplete(" ".join(args[1:])))
    else:
        print("  uso: bruta codigo 97000 | bruta rango 97000 97299 | bruta auto san")
        return
    ms = (time.perf_counter() - t) * 1000
    print(f"  FUERZA BRUTA revisó {len(engine.records):,} filas -> {n} resultados en {ms:.3f} ms")


def stats(engine):
    print("  Construcción de índices:")
    for name, secs in engine.build_times:
        print(f"    {name:<22} {secs * 1000:9.1f} ms")
    h = engine.cp_index.stats()
    print(f"  Hash table: {h['elementos']:,} CPs en {h['casillas']:,} casillas, "
          f"factor de carga {h['factor_carga']}, cadena más larga {h['cadena_mas_larga']}, "
          f"{h['rehashes']} rehashes")
    t = engine.range_index
    extra = f", {t.rotations:,} rotaciones" if hasattr(t, "rotations") else ""
    print(f"  Árbol de rangos: {t.size:,} llaves, altura {t.height()}{extra}")
    print(f"  Trie: {engine.name_trie.word_count:,} nombres distintos, {engine.name_trie.node_count:,} nodos")
    if engine.graph:
        print(f"  Grafo: {len(engine.graph):,} municipios, {engine.graph.edge_count:,} aristas")
    if engine.cache:
        c = engine.cache
        print(f"  Caché LRU: {len(c)}/{c.capacity}, aciertos {c.hits}, fallos {c.misses} "
              f"({c.hit_rate * 100:.1f}%)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                   "data", "CPdescarga.txt"))
    ap.add_argument("--dedup", action="store_true")
    ap.add_argument("--tree", choices=("avl", "bst"), default="avl")
    ap.add_argument("--cache", type=int, default=256)
    args = ap.parse_args()

    if not os.path.exists(args.data):
        sys.exit(f"No encuentro {args.data}. Descarga el catálogo de Correos de México y ponlo en data/")

    t = time.perf_counter()
    records, report = load_records(args.data, dedup=args.dedup)
    print(f"Cargado en {time.perf_counter() - t:.2f} s -> {report}")
    t = time.perf_counter()
    engine = PostalEngine(records, tree=args.tree, cache_size=args.cache)
    print(f"Índices listos en {time.perf_counter() - t:.2f} s. Escribe 'ayuda'.")

    while True:
        try:
            line = input("\npostal-engine> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            continue
        cmd = line.split()[0].lower()
        rest = line[len(cmd):].strip()
        if cmd in ("salir", "exit", "quit"):
            break
        elif cmd in ("ayuda", "help"):
            print(HELP)
        elif cmd in ("deshacer", "undo"):
            show(engine.undo())
        elif cmd in ("rehacer", "redo"):
            show(engine.redo())
        elif cmd == "encolar":
            engine.enqueue(rest)
            print(f"  en cola: {len(engine.batch)} consulta(s)")
        elif cmd == "lote":
            if len(engine.batch) == 0:
                print("  la cola está vacía")
            for query, result in engine.process_batch():
                print(f"\n  > {query}")
                show(result)
        elif cmd == "historial":
            for i, q in enumerate(engine.history.as_list()):
                print(f"  {'→' if i == 0 else ' '} {q}")
        elif cmd == "bruta":
            brute(engine, line.split()[1:])
        elif cmd == "stats":
            stats(engine)
        else:
            show(engine.run(line))


if __name__ == "__main__":
    main()
