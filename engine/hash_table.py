from .linear import DynamicArray


class _Entry:
    __slots__ = ("key", "value", "next")

    def __init__(self, key, value, nxt=None):
        self.key = key
        self.value = value
        self.next = nxt


class HashTable:
    def __init__(self, capacity=16, max_load=0.75):
        self._cap = capacity if capacity > 0 else 16
        self._buckets = [None] * self._cap
        self._n = 0
        self._max_load = max_load
        self.collisions = 0
        self.resizes = 0

    @staticmethod
    def _hash(key):
        text = key if isinstance(key, str) else str(key)
        h = 0
        for ch in text:
            h = (h * 31 + ord(ch)) & 0xFFFFFFFF
        return h

    def _index(self, key):
        return self._hash(key) % self._cap

    def put(self, key, value):
        i = self._index(key)
        node = self._buckets[i]
        while node is not None:
            if node.key == key:
                node.value = value
                return
            node = node.next
        if self._buckets[i] is not None:
            self.collisions += 1
        self._buckets[i] = _Entry(key, value, self._buckets[i])
        self._n += 1
        if self._n / self._cap > self._max_load:
            self._rehash(self._cap * 2)

    def get(self, key, default=None):
        node = self._buckets[self._index(key)]
        while node is not None:
            if node.key == key:
                return node.value
            node = node.next
        return default

    def contains(self, key):
        node = self._buckets[self._index(key)]
        while node is not None:
            if node.key == key:
                return True
            node = node.next
        return False

    __contains__ = contains

    def remove(self, key):
        i = self._index(key)
        prev, node = None, self._buckets[i]
        while node is not None:
            if node.key == key:
                if prev is None:
                    self._buckets[i] = node.next
                else:
                    prev.next = node.next
                self._n -= 1
                return True
            prev, node = node, node.next
        return False

    def _rehash(self, new_cap):
        old = self._buckets
        self._cap = new_cap
        self._buckets = [None] * new_cap
        self._n = 0
        self.resizes += 1
        for head in old:
            node = head
            while node is not None:
                i = self._index(node.key)
                self._buckets[i] = _Entry(node.key, node.value, self._buckets[i])
                self._n += 1
                node = node.next

    def __len__(self):
        return self._n

    def items(self):
        for head in self._buckets:
            node = head
            while node is not None:
                yield node.key, node.value
                node = node.next

    def keys(self):
        for k, _ in self.items():
            yield k

    def values(self):
        for _, v in self.items():
            yield v

    def stats(self):
        longest, used = 0, 0
        for head in self._buckets:
            length, node = 0, head
            while node is not None:
                length += 1
                node = node.next
            if length:
                used += 1
            if length > longest:
                longest = length
        return {
            "elementos": self._n,
            "casillas": self._cap,
            "factor_carga": round(self._n / self._cap, 3),
            "casillas_usadas": used,
            "cadena_mas_larga": longest,
            "colisiones_insercion": self.collisions,
            "rehashes": self.resizes,
        }


def append_to_bucket(table, key, value):
    arr = table.get(key)
    if arr is None:
        arr = DynamicArray(2)
        table.put(key, arr)
    arr.append(value)
