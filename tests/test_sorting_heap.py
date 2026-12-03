"""Tests de ordenamiento, heap y Top-K."""

import random
import unittest

from engine import MinHeap, top_k, ordenar, multi_key, ALGORITMOS
from tests.helpers import sample_records


class TestSorting(unittest.TestCase):
    def test_numeros_aleatorios(self):
        data = [random.Random(i).randint(-50, 50) for i in range(300)]
        for nombre, sort in ALGORITMOS.items():
            with self.subTest(algoritmo=nombre):
                self.assertEqual(sort(data.copy()), sorted(data))   # sorted() = solo para verificar

    def test_casos_borde(self):
        for nombre, sort in ALGORITMOS.items():
            with self.subTest(algoritmo=nombre):
                self.assertEqual(sort([]), [])
                self.assertEqual(sort([1]), [1])
                self.assertEqual(sort([3, 3, 3]), [3, 3, 3])
                self.assertEqual(sort(list(range(10, 0, -1))), list(range(1, 11)))

    def test_multi_llave(self):
        recs = sample_records()
        key = multi_key("municipio", "colonia")
        esperado = [key(r) for r in sorted(recs.to_pylist(), key=key)]
        for nombre in ALGORITMOS:
            with self.subTest(algoritmo=nombre):
                got = ordenar(recs, nombre, key=key)
                self.assertEqual([key(r) for r in got], esperado)
                self.assertEqual(len(recs), len(got))          # no pierde ni duplica
        # sin acentos: "Álvaro Obregón" queda al inicio, no al final
        self.assertEqual(ordenar(recs, "heap", key=key)[0].municipio, "Álvaro Obregón")

    def test_estable_gracias_a_la_posicion(self):
        data = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
        for nombre in ALGORITMOS:          # incluso selection y heap, por el desempate
            got = ordenar(data, nombre, key=lambda t: t[0])
            self.assertEqual(got, [(1, "b"), (1, "d"), (2, "a"), (2, "c")])

    def test_algoritmo_invalido(self):
        with self.assertRaises(ValueError):
            ordenar([3, 1], "quick")


class TestHeap(unittest.TestCase):
    def test_pop_in_order(self):
        h = MinHeap()
        for x in [5, 1, 8, 3, 9, 2]:
            h.push(x, f"item{x}")
        out = [h.pop()[0] for _ in range(6)]
        self.assertEqual(out, [1, 2, 3, 5, 8, 9])
        with self.assertRaises(IndexError):
            h.pop()

    def test_top_k(self):
        data = [("a", 5), ("b", 50), ("c", 1), ("d", 30), ("e", 40)]
        got = top_k(data, 3, score=lambda kv: kv[1])
        self.assertEqual([item[0] for _, item in got], ["b", "e", "d"])
        self.assertEqual(len(top_k(data, 0, score=lambda kv: kv[1])), 0)
        self.assertEqual(len(top_k(data, 99, score=lambda kv: kv[1])), 5)


if __name__ == "__main__":
    unittest.main()
