"""
Montículo mínimo (min-heap) propio + consulta Top-K.

El heap vive en un DynamicArray: para el nodo en i,
  hijo izquierdo = 2i+1, hijo derecho = 2i+2, padre = (i-1)//2.
La raíz (índice 0) siempre es el elemento de MENOR prioridad.

- push / pop: O(log n)     - peek: O(1)

Cada entrada es (prioridad, contador, elemento). El contador desempata para
que Python nunca tenga que comparar dos elementos (por ejemplo dos registros).
"""

from .linear import DynamicArray


class MinHeap:
    def __init__(self):
        self._a = DynamicArray()
        self._counter = 0

    def __len__(self):
        return len(self._a)

    def is_empty(self):
        return len(self._a) == 0

    def push(self, priority, item):
        self._a.append((priority, self._counter, item))
        self._counter += 1
        self._sift_up(len(self._a) - 1)

    def peek(self):
        if len(self._a) == 0:
            raise IndexError("peek de un heap vacío")
        p, _, item = self._a[0]
        return p, item

    def pop(self):
        """Saca el de menor prioridad. Regresa (prioridad, elemento)."""
        if len(self._a) == 0:
            raise IndexError("pop de un heap vacío")
        a = self._a
        a.swap(0, len(a) - 1)
        p, _, item = a.pop()
        if len(a) > 0:
            self._sift_down(0)
        return p, item

    def pushpop(self, priority, item):
        """Mete y luego saca el mínimo (más rápido que push + pop)."""
        if len(self._a) > 0 and self._a[0][0] < priority:
            old_p, _, old_item = self._a[0]
            self._a[0] = (priority, self._counter, item)
            self._counter += 1
            self._sift_down(0)
            return old_p, old_item
        return priority, item

    def _sift_up(self, i):
        a = self._a
        while i > 0:
            parent = (i - 1) // 2
            if a[i] < a[parent]:
                a.swap(i, parent)
                i = parent
            else:
                break

    def _sift_down(self, i):
        a = self._a
        n = len(a)
        while True:
            left, right, smallest = 2 * i + 1, 2 * i + 2, i
            if left < n and a[left] < a[smallest]:
                smallest = left
            if right < n and a[right] < a[smallest]:
                smallest = right
            if smallest == i:
                return
            a.swap(i, smallest)
            i = smallest


def top_k(items, k, score):
    """Los k elementos con MAYOR score, del mayor al menor.

    Idea: mantener un min-heap de tamaño k. La raíz es "el peor de los mejores".
    Si llega uno mejor que la raíz, lo reemplaza.  Costo: O(n log k)
    (ordenar todo sería O(n log n); con n=150 mil y k=10 es mucho menos trabajo).
    """
    if k <= 0:
        return DynamicArray()
    heap = MinHeap()
    for item in items:
        s = score(item)
        if len(heap) < k:
            heap.push(s, item)
        else:
            heap.pushpop(s, item)
    # sacar del heap da de menor a mayor -> lo volteamos
    tmp = DynamicArray(len(heap))
    while not heap.is_empty():
        tmp.append(heap.pop())
    out = DynamicArray(len(tmp))
    for i in range(len(tmp) - 1, -1, -1):
        out.append(tmp[i])          # (score, item) de mayor a menor
    return out
