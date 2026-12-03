"""Tests de las estructuras básicas: DynamicArray, Stack, Queue, HashTable, LRU."""

import unittest

from engine import DynamicArray, Stack, Queue, HashTable, LRUCache


class TestDynamicArray(unittest.TestCase):
    def test_append_get_and_grow(self):
        arr = DynamicArray(2)
        for i in range(100):
            arr.append(i * 10)
        self.assertEqual(len(arr), 100)
        self.assertEqual(arr[0], 0)
        self.assertEqual(arr[99], 990)
        self.assertEqual(arr[-1], 990)

    def test_set_swap_pop(self):
        arr = DynamicArray.from_iterable([1, 2, 3])
        arr[0] = 9
        arr.swap(0, 2)
        self.assertEqual(arr.to_pylist(), [3, 2, 9])
        self.assertEqual(arr.pop(), 9)
        self.assertEqual(len(arr), 2)

    def test_out_of_range(self):
        arr = DynamicArray()
        with self.assertRaises(IndexError):
            arr[0]
        with self.assertRaises(IndexError):
            arr.pop()

    def test_first(self):
        arr = DynamicArray.from_iterable(range(10))
        self.assertEqual(arr.first(3).to_pylist(), [0, 1, 2])
        self.assertEqual(len(arr.first(50)), 10)


class TestStackQueue(unittest.TestCase):
    def test_stack_lifo(self):
        s = Stack()
        for x in "abc":
            s.push(x)
        self.assertEqual(s.peek(), "c")
        self.assertEqual([s.pop(), s.pop(), s.pop()], ["c", "b", "a"])
        self.assertTrue(s.is_empty())
        with self.assertRaises(IndexError):
            s.pop()

    def test_queue_fifo(self):
        q = Queue()
        for x in "abc":
            q.enqueue(x)
        self.assertEqual(q.peek(), "a")
        self.assertEqual([q.dequeue(), q.dequeue()], ["a", "b"])
        q.enqueue("d")
        self.assertEqual([q.dequeue(), q.dequeue()], ["c", "d"])
        self.assertTrue(q.is_empty())
        with self.assertRaises(IndexError):
            q.dequeue()


class TestHashTable(unittest.TestCase):
    def test_put_get_update(self):
        h = HashTable()
        h.put("97000", "Mérida")
        h.put("24000", "Campeche")
        h.put("97000", "Mérida Centro")       # actualizar
        self.assertEqual(h.get("97000"), "Mérida Centro")
        self.assertEqual(h.get("00000", "nada"), "nada")
        self.assertEqual(len(h), 2)

    def test_many_keys_rehash(self):
        h = HashTable(capacity=4)
        for i in range(5000):
            h.put(f"{i:05d}", i)
        self.assertEqual(len(h), 5000)
        self.assertGreater(h.resizes, 0)
        for i in range(0, 5000, 97):
            self.assertEqual(h.get(f"{i:05d}"), i)
        self.assertLessEqual(h.stats()["factor_carga"], 0.75)

    def test_collisions_with_tiny_table(self):
        # con max_load enorme nunca crece: todo colisiona en 2 casillas
        h = HashTable(capacity=2, max_load=1000)
        for i in range(50):
            h.put(i, i)
        for i in range(50):
            self.assertEqual(h.get(i), i)
        self.assertGreater(h.stats()["cadena_mas_larga"], 1)

    def test_remove(self):
        h = HashTable()
        for k in "abcde":
            h.put(k, k.upper())
        self.assertTrue(h.remove("c"))
        self.assertFalse(h.remove("c"))
        self.assertFalse(h.contains("c"))
        self.assertEqual(sorted(h.keys()), ["a", "b", "d", "e"])


class TestLRU(unittest.TestCase):
    def test_eviction_order(self):
        c = LRUCache(2)
        c.put("a", 1)
        c.put("b", 2)
        c.get("a")              # "a" pasa a ser la más reciente
        c.put("c", 3)           # se expulsa "b"
        self.assertEqual(c.get("b"), (False, None))
        self.assertEqual(c.get("a"), (True, 1))
        self.assertEqual(c.get("c"), (True, 3))
        self.assertEqual(c.evictions, 1)

    def test_hit_rate(self):
        c = LRUCache(10)
        c.put("x", 1)
        c.get("x")
        c.get("x")
        c.get("y")
        self.assertAlmostEqual(c.hit_rate, 2 / 3)


if __name__ == "__main__":
    unittest.main()
