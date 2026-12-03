"""
Estructuras lineales propias: DynamicArray, Stack y Queue.

Regla del proyecto: NO usamos list.append, list.sort, dict, set, heapq, etc.
dentro de nuestras estructuras. Lo único que usamos de Python es un bloque
de memoria de tamaño fijo `[None] * capacidad`, que funciona igual que un
arreglo en C: tamaño fijo, acceso por índice y nada más.
"""


class DynamicArray:
    """Arreglo dinámico (como ArrayList de Java).

    - Acceso por índice: O(1)
    - append: O(1) amortizado (cuando se llena, se duplica la capacidad)
    """

    def __init__(self, capacity=8):
        self._cap = capacity if capacity > 0 else 1
        self._data = [None] * self._cap   # bloque fijo, como un arreglo de C
        self._n = 0

    # ---------- operaciones básicas ----------
    def __len__(self):
        return self._n

    def append(self, item):
        if self._n == self._cap:
            self._resize(self._cap * 2)
        self._data[self._n] = item
        self._n += 1

    def pop(self):
        """Quita y regresa el último elemento. O(1)."""
        if self._n == 0:
            raise IndexError("pop de un DynamicArray vacío")
        self._n -= 1
        item = self._data[self._n]
        self._data[self._n] = None
        return item

    def _resize(self, new_cap):
        new_block = [None] * new_cap
        for i in range(self._n):
            new_block[i] = self._data[i]
        self._data = new_block
        self._cap = new_cap

    def _check(self, i):
        if i < 0:
            i += self._n
        if i < 0 or i >= self._n:
            raise IndexError(f"índice {i} fuera de rango (tamaño {self._n})")
        return i

    def __getitem__(self, i):
        return self._data[self._check(i)]

    def __setitem__(self, i, value):
        self._data[self._check(i)] = value

    def swap(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def __iter__(self):
        for i in range(self._n):
            yield self._data[i]

    def __repr__(self):
        preview = ", ".join(repr(self._data[i]) for i in range(min(self._n, 5)))
        extra = ", ..." if self._n > 5 else ""
        return f"DynamicArray([{preview}{extra}], n={self._n})"

    # ---------- utilidades ----------
    def copy(self):
        out = DynamicArray(self._n)
        for i in range(self._n):
            out.append(self._data[i])
        return out

    def first(self, k):
        """Regresa un DynamicArray nuevo con los primeros k elementos."""
        k = min(k, self._n)
        out = DynamicArray(k)
        for i in range(k):
            out.append(self._data[i])
        return out

    def extend(self, iterable):
        for item in iterable:
            self.append(item)

    @classmethod
    def from_iterable(cls, iterable):
        arr = cls()
        for item in iterable:
            arr.append(item)
        return arr

    def to_pylist(self):
        """SOLO para tests e imprimir (no se usa dentro de las estructuras)."""
        return [self._data[i] for i in range(self._n)]


class _LinkedNode:
    __slots__ = ("value", "next")

    def __init__(self, value, nxt=None):
        self.value = value
        self.next = nxt


class Stack:
    """Pila con lista ligada (LIFO). push/pop/peek: O(1)."""

    def __init__(self):
        self._top = None
        self._n = 0

    def push(self, value):
        self._top = _LinkedNode(value, self._top)
        self._n += 1

    def pop(self):
        if self._top is None:
            raise IndexError("pop de una pila vacía")
        node = self._top
        self._top = node.next
        self._n -= 1
        return node.value

    def peek(self):
        if self._top is None:
            raise IndexError("peek de una pila vacía")
        return self._top.value

    def clear(self):
        self._top = None
        self._n = 0

    def is_empty(self):
        return self._n == 0

    def __len__(self):
        return self._n

    def __iter__(self):
        """Recorre de arriba hacia abajo."""
        node = self._top
        while node is not None:
            yield node.value
            node = node.next


class Queue:
    """Cola con lista ligada (FIFO). enqueue/dequeue: O(1)."""

    def __init__(self):
        self._head = None   # de aquí se saca
        self._tail = None   # aquí se mete
        self._n = 0

    def enqueue(self, value):
        node = _LinkedNode(value)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._n += 1

    def dequeue(self):
        if self._head is None:
            raise IndexError("dequeue de una cola vacía")
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._n -= 1
        return node.value

    def peek(self):
        if self._head is None:
            raise IndexError("peek de una cola vacía")
        return self._head.value

    def is_empty(self):
        return self._n == 0

    def __len__(self):
        return self._n

    def __iter__(self):
        node = self._head
        while node is not None:
            yield node.value
            node = node.next
