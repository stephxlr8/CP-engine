"""
Módulo C — Grafo de MUNICIPIOS.

QUÉ ES UN NODO: un municipio (identificado como "Municipio, Estado", porque
hay nombres repetidos: p. ej. "Benito Juárez" existe en varios estados).

QUÉ ES UNA ARISTA: dos municipios están conectados si comparten algo de la
RED POSTAL:
  (a) la misma OFICINA POSTAL (columna c_oficina) reparte correo en ambos, o
  (b) tienen CPs con la misma ZONA POSTAL (los primeros 3 dígitos del CP).
Justificación: si una misma oficina o zona de reparto cubre los dos, en la
vida real están cerca y conectados logísticamente. Con la regla (a) sola el
grafo queda muy partido (688 componentes); con (a)+(b) los 106 municipios de
Yucatán quedan en una sola componente y el grafo total baja a 161 componentes.

PESO DE LA ARISTA: |CP_representativo(A) - CP_representativo(B)|, mínimo 1.
El dataset NO trae coordenadas; pero en México los CP se asignan por zonas
geográficas (97xxx = Yucatán, 970xx-973xx = zona Mérida...). Por eso la
diferencia numérica entre CPs es un "proxy" de la distancia. Es una
aproximación y la reportamos como limitación.

Representación: lista de adyacencia. Cada nodo tiene una lista ligada de
aristas (Edge). Los nombres se traducen a índice con nuestra HashTable.

- BFS (N saltos): O(V + E)
- Dijkstra con nuestro MinHeap: O((V + E) log V)
"""

from .linear import DynamicArray, Queue
from .hash_table import HashTable, append_to_bucket
from .heap import MinHeap
from .text import normalize

INF = float("inf")


class Edge:
    __slots__ = ("to", "weight", "next")

    def __init__(self, to, weight, nxt):
        self.to = to
        self.weight = weight
        self.next = nxt


class Graph:
    def __init__(self):
        self._index = HashTable()        # nombre -> índice
        self.names = DynamicArray()      # índice -> nombre
        self._adj = DynamicArray()       # índice -> primera arista (lista ligada)
        self._edge_set = HashTable()     # "i-j" para no repetir aristas
        self.edge_count = 0

    def add_node(self, name):
        idx = self._index.get(name)
        if idx is None:
            idx = len(self.names)
            self._index.put(name, idx)
            self.names.append(name)
            self._adj.append(None)
        return idx

    def node_id(self, name):
        return self._index.get(name)

    def add_edge(self, a, b, weight):
        """Arista NO dirigida entre los índices a y b."""
        if a == b:
            return False
        lo, hi = (a, b) if a < b else (b, a)
        tag = f"{lo}-{hi}"
        if self._edge_set.contains(tag):
            return False
        self._edge_set.put(tag, True)
        self._adj[a] = Edge(b, weight, self._adj[a])
        self._adj[b] = Edge(a, weight, self._adj[b])
        self.edge_count += 1
        return True

    def neighbors(self, i):
        e = self._adj[i]
        while e is not None:
            yield e.to, e.weight
            e = e.next

    def degree(self, i):
        d = 0
        for _ in self.neighbors(i):
            d += 1
        return d

    def __len__(self):
        return len(self.names)

    # ------------------------------------------------------------------
    # BFS: todo lo alcanzable en N saltos
    # ------------------------------------------------------------------
    def bfs_within(self, start, max_hops):
        """Regresa DynamicArray de (nombre, saltos), ordenado por saltos."""
        out = DynamicArray()
        if start is None:
            return out
        hops = DynamicArray(len(self.names))
        for _ in range(len(self.names)):
            hops.append(-1)                # -1 = no visitado
        q = Queue()
        hops[start] = 0
        q.enqueue(start)
        while not q.is_empty():
            u = q.dequeue()
            out.append((self.names[u], hops[u]))
            if hops[u] == max_hops:
                continue                    # no seguimos expandiendo
            for v, _ in self.neighbors(u):
                if hops[v] == -1:
                    hops[v] = hops[u] + 1
                    q.enqueue(v)
        return out

    # ------------------------------------------------------------------
    # Dijkstra: camino más corto con pesos
    # ------------------------------------------------------------------
    def shortest_path(self, source, target):
        """Regresa (costo_total, DynamicArray con nombres del camino).
        Si no hay camino: (inf, DynamicArray vacío)."""
        n = len(self.names)
        dist = DynamicArray(n)
        prev = DynamicArray(n)
        for _ in range(n):
            dist.append(INF)
            prev.append(-1)
        dist[source] = 0
        heap = MinHeap()
        heap.push(0, source)
        while not heap.is_empty():
            d, u = heap.pop()
            if d > dist[u]:
                continue                     # entrada vieja del heap
            if u == target:
                break
            for v, w in self.neighbors(u):
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heap.push(nd, v)
        path = DynamicArray()
        if dist[target] == INF:
            return INF, path
        # reconstruir el camino hacia atrás y voltearlo
        rev = DynamicArray()
        cur = target
        while cur != -1:
            rev.append(self.names[cur])
            cur = prev[cur]
        for i in range(len(rev) - 1, -1, -1):
            path.append(rev[i])
        return dist[target], path


class MunicipalityGraph(Graph):
    """Grafo de municipios construido desde los registros."""

    def __init__(self, records):
        super().__init__()
        self._by_short_name = HashTable()   # "merida" -> DynamicArray de índices
        rep_cp = DynamicArray()             # índice -> CP más bajo del municipio
        groups = HashTable()                # "o:oficina" o "z:zona" -> DynamicArray de índices

        for r in records:
            name = f"{r.municipio}, {r.estado}"
            existed = self._index.contains(name)
            idx = self.add_node(name)
            if not existed:
                rep_cp.append(r.cp_int)
                append_to_bucket(self._by_short_name, normalize(r.municipio), idx)
            elif r.cp_int < rep_cp[idx]:
                rep_cp[idx] = r.cp_int
            if r.oficina:
                _add_to_group(groups, "o:" + r.oficina, idx)
            _add_to_group(groups, "z:" + r.cp[:3], idx)

        self.group_count = len(groups)
        for _, group in groups.items():
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    a, b = group[i], group[j]
                    w = rep_cp[a] - rep_cp[b]
                    w = w if w > 0 else -w
                    self.add_edge(a, b, w if w > 0 else 1)

    def resolve(self, text):
        """Convierte lo que escribe el usuario en un índice de nodo.
        Acepta "Mérida" o "Mérida, Yucatán". Si el nombre corto es ambiguo
        regresa (None, DynamicArray de opciones)."""
        text = text.strip()
        if "," in text:
            muni, estado = text.split(",", 1)
            target_m, target_e = normalize(muni), normalize(estado)
            candidates = self._by_short_name.get(target_m)
            if candidates is not None:
                for idx in candidates:
                    if normalize(self.names[idx].split(",", 1)[1]) == target_e:
                        return idx, None
            return None, DynamicArray()
        candidates = self._by_short_name.get(normalize(text))
        if candidates is None:
            return None, DynamicArray()
        if len(candidates) == 1:
            return candidates[0], None
        options = DynamicArray()
        for idx in candidates:
            options.append(self.names[idx])
        return None, options


def _add_to_group(groups, key, idx):
    """Mete idx al grupo `key` sin repetir (los registros vienen agrupados,
    así que casi siempre basta con revisar el último)."""
    group = groups.get(key)
    if group is None:
        group = DynamicArray(2)
        groups.put(key, group)
    if len(group) > 0 and group[len(group) - 1] == idx:
        return
    for g in group:
        if g == idx:
            return
    group.append(idx)
