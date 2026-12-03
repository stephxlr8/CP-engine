"""Tests de los índices: BST, AVL y Trie."""

import random
import unittest

from engine import BST, AVLTree, Trie


class TestBSTClase(unittest.TestCase):
    """El ejemplo de clase (50, 12, 66, 70, 60) + los cambios del proyecto."""

    def setUp(self):
        self.t = BST()
        for v in [50, 12, 66, 70, 60]:
            self.t.insert(v)

    def test_recorridos(self):
        self.assertEqual(self.t.inorder(), [12, 50, 60, 66, 70])
        self.assertEqual(self.t.preorder(), [50, 12, 66, 60, 70])
        self.assertEqual(self.t.posorder(), [12, 60, 70, 66, 50])
        self.assertEqual(self.t.count(), 5)
        self.assertTrue(self.t.is_bst())

    def test_search_con_visitas(self):
        self.assertEqual(self.t.search(60), (True, 3))
        self.assertEqual(self.t.search(99), (False, 3))

    def test_min_max_corregidos(self):
        # el código de clase regresaba 12/66 aquí por el return dentro del while
        t = BST()
        for v in [50, 30, 70, 20, 40, 80]:
            t.insert(v)
        self.assertEqual(t.min(), 20)
        self.assertEqual(t.max(), 80)
        solo = BST()
        solo.insert(5)
        self.assertEqual((solo.min(), solo.max()), (5, 5))
        self.assertIsNone(BST().min())

    def test_delete_como_en_clase(self):
        for v in [50, 12, 66, 70, 60]:
            self.assertTrue(self.t.delete(v))
            self.assertTrue(self.t.is_bst(), "Broken after deletion")
        self.assertEqual(self.t.inorder(), [])
        self.assertFalse(self.t.delete(50))

    def test_repetidos_agrupan_registros(self):
        t = BST()
        t.insert(97000, "Mérida Centro")
        t.insert(97000, "La Quinta")
        t.insert(24000, "Campeche")
        self.assertEqual(t.get(97000), ["Mérida Centro", "La Quinta"])
        self.assertEqual(t.size, 2)
        self.assertIsNone(t.get(1))

    def test_range_query(self):
        t = BST()
        for cp in [97000, 97115, 24000, 97300, 1000, 97119, 97780]:
            t.insert(cp, f"r{cp}")
        self.assertEqual(t.range_query(97000, 97299), ["r97000", "r97115", "r97119"])
        self.assertEqual(t.range_query(98000, 99999), [])
        self.assertEqual(len(t.range_query(0, 99999)), 7)

    def test_datos_ordenados_degeneran(self):
        t = BST()
        for v in range(3000):                 # como viene el archivo de SEPOMEX
            t.insert(v)
        self.assertEqual(t.height(), 3000)    # ¡se volvió una lista!
        with self.assertRaises(RecursionError):
            t.inorder()                        # los recorridos recursivos truenan


class TestAVL(unittest.TestCase):
    def test_balanceado_con_datos_ordenados(self):
        t = AVLTree()
        for v in range(3000):
            t.insert(v, v)
        self.assertLessEqual(t.height(), 17)   # 1.44·log2(3000) ≈ 16.6
        self.assertGreater(t.rotations, 0)
        self.assertEqual(t.inorder(), list(range(3000)))   # ya no truena
        self.assertTrue(t.is_bst())
        self.assertEqual((t.min(), t.max()), (0, 2999))

    def test_propiedad_avl_aleatorio(self):
        t = AVLTree()
        keys = list(range(2000))
        random.Random(7).shuffle(keys)
        for k in keys:
            t.insert(k, k)

        def check(node):
            if node is None:
                return 0
            hl, hr = check(node.left), check(node.right)
            self.assertLessEqual(abs(hl - hr), 1)
            return max(hl, hr) + 1
        self.assertEqual(check(t.root), t.height())

    def test_mismo_rango_que_bst(self):
        keys = list(range(0, 3000, 7))
        random.Random(3).shuffle(keys)
        a, b = AVLTree(), BST()
        for k in keys:
            a.insert(k, k)
            b.insert(k, k)
        self.assertEqual(a.range_query(100, 900), b.range_query(100, 900))
        self.assertEqual(a.search(700)[0], True)
        self.assertLess(a.search(700)[1], 15)


class TestTrie(unittest.TestCase):
    def setUp(self):
        self.t = Trie()
        for name in ["San Ramón Norte", "Santa Ana", "San Ángel", "Santa Gertrudis Copó",
                     "Sol", "Centro", "San Ramón Norte"]:
            self.t.insert(name, name)

    def test_autocomplete_alphabetical(self):
        got = [n.display for n in self.t.autocomplete("san")]
        self.assertEqual(got, ["San Ángel", "San Ramón Norte", "Santa Ana", "Santa Gertrudis Copó"])

    def test_accents_and_case_ignored(self):
        got = [n.display for n in self.t.autocomplete("SAN ANG")]
        self.assertEqual(got, ["San Ángel"])

    def test_counts_repeated_names(self):
        node = self.t.autocomplete("san ramon")[0]
        self.assertEqual(len(node.records), 2)
        self.assertEqual(self.t.word_count, 6)

    def test_limit_and_missing(self):
        self.assertEqual(len(self.t.autocomplete("s", limit=2)), 2)
        self.assertEqual(len(self.t.autocomplete("xyz")), 0)
        self.assertTrue(self.t.contains("centro"))
        self.assertFalse(self.t.contains("cent"))


if __name__ == "__main__":
    unittest.main()
