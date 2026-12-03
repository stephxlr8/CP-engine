from .hash_table import HashTable


class _DNode:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:
    def __init__(self, capacity=256):
        if capacity <= 0:
            raise ValueError("la capacidad debe ser > 0")
        self.capacity = capacity
        self._map = HashTable()

        self._head = _DNode()
        self._tail = _DNode()
        self._head.next = self._tail
        self._tail.prev = self._head
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def _unlink(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _push_front(self, node):
        node.prev = self._head
        node.next = self._head.next
        self._head.next.prev = node
        self._head.next = node

    def get(self, key):
        node = self._map.get(key)
        if node is None:
            self.misses += 1
            return False, None
        self.hits += 1
        self._unlink(node)
        self._push_front(node)
        return True, node.value

    def put(self, key, value):
        node = self._map.get(key)
        if node is not None:
            node.value = value
            self._unlink(node)
            self._push_front(node)
            return
        if len(self._map) >= self.capacity:
            oldest = self._tail.prev
            self._unlink(oldest)
            self._map.remove(oldest.key)
            self.evictions += 1
        node = _DNode(key, value)
        self._map.put(key, node)
        self._push_front(node)

    def __len__(self):
        return len(self._map)

    def keys_recent_first(self):
        node = self._head.next
        while node is not self._tail:
            yield node.key
            node = node.next

    def clear(self):
        self._map = HashTable()
        self._head.next = self._tail
        self._tail.prev = self._head

    def reset_stats(self):
        self.hits = self.misses = self.evictions = 0

    @property
    def hit_rate(self):
        total = self.hits + self.misses
        return self.hits / total if total else 0.0
