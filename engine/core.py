"""
PostalEngine: une todos los módulos.

Índices (Módulo A):
  cp_index    HashTable   CP -> registros               (búsqueda exacta)
  range_index AVLTree/BST CP -> registros               (rangos)
  name_trie   Trie        nombre de colonia -> registros (autocompletar)
Ordenamiento y Top-K (Módulo B), grafo (Módulo C), historial (Módulo D),
y caché LRU (booster) delante de las consultas de texto.

Cada consulta indexada tiene su versión de FUERZA BRUTA (revisar fila por
fila) para compararlas en el benchmark.
"""

import random
import time

from .linear import DynamicArray
from .hash_table import HashTable, append_to_bucket
from .trees import BST, AVLTree
from .trie import Trie
from .heap import top_k
from .sorting import ordenar, multi_key, CUADRATICOS
from .graph import MunicipalityGraph, INF
from .history import QueryHistory, QueryBatch
from .lru import LRUCache
from .text import normalize


class PostalEngine:
    def __init__(self, records, tree="avl", build_graph=True, cache_size=256):
        self.records = records
        self.build_times = DynamicArray()     # (nombre, segundos)

        t = time.perf_counter()
        self.cp_index = HashTable()
        for r in records:
            append_to_bucket(self.cp_index, r.cp, r)
        self._log_build("hash table (CP)", t)

        t = time.perf_counter()
        if tree == "avl":
            self.range_index = AVLTree()
            for r in records:
                self.range_index.insert(r.cp_int, r)
        else:
            # BST normal: barajamos el orden de inserción, porque el archivo
            # viene ORDENADO por CP y el BST se degeneraría en una lista.
            self.range_index = BST()
            order = DynamicArray(len(records))
            for i in range(len(records)):
                order.append(i)
            rng = random.Random(42)
            for i in range(len(order) - 1, 0, -1):     # Fisher–Yates
                j = rng.randint(0, i)
                order.swap(i, j)
            for i in order:
                r = records[i]
                self.range_index.insert(r.cp_int, r)
        self._log_build(f"{tree.upper()} (rangos)", t)

        t = time.perf_counter()
        self.name_trie = Trie()
        for r in records:
            self.name_trie.insert(r.colonia, r)
        self._log_build("trie (colonias)", t)

        self.graph = None
        if build_graph:
            t = time.perf_counter()
            self.graph = MunicipalityGraph(records)
            self._log_build("grafo (municipios)", t)

        self.cache = LRUCache(cache_size) if cache_size else None
        self.history = QueryHistory()
        self.batch = QueryBatch()

    def _log_build(self, name, t0):
        self.build_times.append((name, time.perf_counter() - t0))

    # ==================================================================
    # Módulo A — consultas con índice
    # ==================================================================
    def find_by_cp(self, cp):
        cp = str(cp).strip().zfill(5)
        found = self.cp_index.get(cp)
        return found if found is not None else DynamicArray()

    def find_range(self, lo, hi):
        lo, hi = int(lo), int(hi)
        if lo > hi:
            lo, hi = hi, lo
        return self.range_index.range_query(lo, hi)

    def autocomplete(self, prefix, limit=10):
        """DynamicArray de (nombre, cuántos asentamientos se llaman así)."""
        out = DynamicArray()
        for node in self.name_trie.autocomplete(prefix, limit):
            out.append((node.display, len(node.records)))
        return out

    # ==================================================================
    # Fuerza bruta (lo que hace el "sistema actual" de la startup)
    # ==================================================================
    def brute_find_by_cp(self, cp):
        cp = str(cp).strip().zfill(5)
        out = DynamicArray()
        for r in self.records:
            if r.cp == cp:
                out.append(r)
        return out

    def brute_find_range(self, lo, hi):
        lo, hi = int(lo), int(hi)
        out = DynamicArray()
        for r in self.records:
            if lo <= r.cp_int <= hi:
                out.append(r)
        return out

    def brute_autocomplete(self, prefix, limit=10):
        """Revisa TODOS los nombres, junta los que empiezan con el prefijo
        (sin repetir) y los ordena alfabéticamente con merge sort."""
        p = normalize(prefix)
        names = HashTable()
        for r in self.records:
            key = normalize(r.colonia)
            if key.startswith(p):
                entry = names.get(key)
                if entry is None:
                    names.put(key, (r.colonia, 1))
                else:
                    names.put(key, (entry[0], entry[1] + 1))
        arr = DynamicArray()
        for key, (display, count) in names.items():
            arr.append((key, display, count))
        arr = ordenar(arr, "merge", key=lambda t: t[0])
        out = DynamicArray()
        for i in range(min(limit, len(arr))):
            out.append((arr[i][1], arr[i][2]))
        return out

    # ==================================================================
    # Módulo B — ordenamiento y Top-K
    # ==================================================================
    def sort_records(self, algorithm="merge", fields=("municipio", "colonia"), records=None):
        """Regresa una lista nueva ordenada por los campos (multi-llave)."""
        records = self.records if records is None else records
        return ordenar(records, algorithm, key=multi_key(*fields))

    def records_of_state(self, estado):
        target = normalize(estado)
        out = DynamicArray()
        for r in self.records:
            if normalize(r.estado) == target:
                out.append(r)
        return out

    def count_by(self, field):
        """HashTable valor -> cuántos registros. Ej. municipio -> # colonias."""
        counts = HashTable()
        for r in self.records:
            if field == "municipio":
                k = f"{r.municipio}, {r.estado}"
            else:
                k = getattr(r, field)
            counts.put(k, counts.get(k, 0) + 1)
        return counts

    def top_k_by(self, field="municipio", k=10):
        """Top-K con heap: los k valores de `field` con más asentamientos."""
        counts = self.count_by(field)
        return top_k(counts.items(), k, score=lambda kv: kv[1])

    # ==================================================================
    # Módulo C — grafo
    # ==================================================================
    def reachable(self, municipio, hops):
        idx, options = self.graph.resolve(municipio)
        if idx is None:
            return None, options
        return self.graph.bfs_within(idx, hops), None

    def route(self, a, b):
        ia, opt_a = self.graph.resolve(a)
        ib, opt_b = self.graph.resolve(b)
        if ia is None:
            return None, ("origen", opt_a)
        if ib is None:
            return None, ("destino", opt_b)
        return self.graph.shortest_path(ia, ib), None

    # ==================================================================
    # Consultas en texto + caché + historial + lote
    # ==================================================================
    def run(self, command, record=True):
        """Ejecuta una consulta escrita como texto. Usa la caché LRU.
        Regresa un QueryResult."""
        command = " ".join(command.strip().split())
        key = normalize(command)
        t = time.perf_counter()
        hit = False
        if self.cache is not None:
            hit, result = self.cache.get(key)
        if not hit:
            result = self._execute(command)
            if self.cache is not None and result.ok:
                self.cache.put(key, result)
        elapsed = (time.perf_counter() - t) * 1000
        if record and result.ok:
            self.history.record(command)
        return result.with_timing(elapsed, hit)

    def undo(self):
        q = self.history.undo()
        return None if q is None else self.run(q, record=False)

    def redo(self):
        q = self.history.redo()
        return None if q is None else self.run(q, record=False)

    def enqueue(self, command):
        self.batch.add(command)

    def process_batch(self):
        return self.batch.process(lambda q: self.run(q))

    def _execute(self, command):
        parts = command.split(" ")
        op = parts[0].lower() if parts else ""
        args = parts[1:]
        try:
            if op in ("codigo", "cp") and len(args) == 1:
                rows = self.find_by_cp(args[0])
                return QueryResult(command, f"Código {args[0]}: {len(rows)} asentamientos",
                                   _pretty_records(rows))
            if op == "rango" and len(args) == 2:
                rows = self.find_range(args[0], args[1])
                return QueryResult(command, f"Códigos {args[0]}–{args[1]}: {len(rows)} asentamientos",
                                   _pretty_records(rows))
            if op == "auto" and args:
                prefix = " ".join(args)
                rows = DynamicArray()
                for name, count in self.autocomplete(prefix, 10):
                    rows.append(f"{name}  ({count})")
                return QueryResult(command, f"Autocompletar '{prefix}'", rows)
            if op == "top" and args:
                k = int(args[0])
                field = args[1] if len(args) > 1 else "municipio"
                if field not in ("municipio", "estado", "tipo", "cp"):
                    return QueryResult.error(command, "campo para top: municipio, estado, tipo o cp")
                rows = DynamicArray()
                for count, (name, _) in self.top_k_by(field, k):
                    rows.append(f"{name}: {count}")
                return QueryResult(command, f"Top {k} {field} con más asentamientos", rows)
            if op == "ordenar" and args:
                alg = args[0].lower()
                estado = " ".join(args[1:])
                base = self.records_of_state(estado) if estado else self.records
                if alg in CUADRATICOS and len(base) > 20000:
                    return QueryResult.error(command, f"{alg} sort con {len(base)} filas tardaría "
                                                      "demasiado (O(n²)); filtra por estado")
                t = time.perf_counter()
                srt = self.sort_records(alg, records=base)
                ms = (time.perf_counter() - t) * 1000
                return QueryResult(command, f"{len(srt)} filas ordenadas por municipio, colonia "
                                            f"con {alg} sort en {ms:.1f} ms (primeras 15)",
                                   _pretty_records(srt[:15]))
            if op == "bfs" and len(args) >= 2:
                hops = int(args[-1])
                muni = " ".join(args[:-1])
                res, options = self.reachable(muni, hops)
                if res is None:
                    return QueryResult.error(command, _not_found(muni, options))
                rows = DynamicArray()
                for name, h in res:
                    rows.append(f"[{h} saltos] {name}")
                return QueryResult(command, f"Alcanzables desde {muni} en ≤{hops} saltos: {len(res)}", rows)
            if op == "ruta" and "->" in command:
                a, b = command[5:].split("->", 1)
                a, b = a.strip(), b.strip()
                res, problem = self.route(a, b)
                if res is None:
                    which, options = problem
                    return QueryResult.error(command, f"{which}: " + _not_found(a if which == "origen" else b, options))
                cost, path = res
                if cost == INF:
                    return QueryResult(command, "No hay camino (están en componentes distintas del grafo)",
                                       DynamicArray())
                rows = DynamicArray()
                for i, name in enumerate(path):
                    rows.append(f"{i}. {name}")
                return QueryResult(command, f"Ruta más corta: costo {cost}, {len(path) - 1} saltos", rows)
        except ValueError as exc:
            return QueryResult.error(command, f"argumento inválido ({exc})")
        return QueryResult.error(command, "consulta no reconocida (escribe 'ayuda')")


class QueryResult:
    def __init__(self, command, title, rows, ok=True):
        self.command = command
        self.title = title
        self.rows = rows
        self.ok = ok
        self.elapsed_ms = 0.0
        self.from_cache = False

    @classmethod
    def error(cls, command, message):
        return cls(command, message, DynamicArray(), ok=False)

    def with_timing(self, elapsed_ms, from_cache):
        r = QueryResult(self.command, self.title, self.rows, self.ok)
        r.elapsed_ms = elapsed_ms
        r.from_cache = from_cache
        return r


def _pretty_records(rows):
    out = DynamicArray(len(rows))
    for r in rows:
        out.append(r.pretty())
    return out


def _not_found(name, options):
    if options is not None and len(options) > 0:
        return f"'{name}' es ambiguo, especifica el estado: " + "; ".join(options)
    return f"no encontré el municipio '{name}'"
