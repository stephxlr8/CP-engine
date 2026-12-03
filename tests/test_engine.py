"""Tests de carga/limpieza, grafo, historial y del motor completo."""

import os
import unittest

from engine import load_records, PostalEngine, Graph, QueryHistory, QueryBatch
from tests.helpers import write_sample, sample_records, ROWS, HEADER


class TestLoader(unittest.TestCase):
    def test_official_txt(self):
        recs = sample_records()
        self.assertEqual(len(recs), len(ROWS))
        r = recs[0]
        self.assertEqual((r.cp, r.colonia, r.municipio, r.estado), ("97000", "Mérida Centro", "Mérida", "Yucatán"))

    def test_csv_utf8_without_legal_line(self):
        path = write_sample(encoding="utf-8", legal=False, sep=",")
        try:
            recs, rep = load_records(path)
        finally:
            os.remove(path)
        self.assertEqual(len(recs), len(ROWS))
        self.assertEqual(rep.delimiter, ",")
        self.assertEqual(recs[0].colonia, "Mérida Centro")

    def test_dirty_rows(self):
        dirty = ROWS[:3] + [
            "1000|San Ángel 2|Colonia|Álvaro Obregón|Ciudad de México||01001|09|01001||09|010|0009|Urbano|",   # cero perdido
            "ABCDE|Mala|Colonia|X|Y||1|1|1||1|1|1|Urbano|",           # CP inválido
            "97000|   |Colonia|Mérida|Yucatán||97002|31|97002||09|050|0001|Urbano|",   # sin nombre
            "97000|  Mérida   Centro |Colonia|Mérida|Yucatán||97002|31|97002||09|050|0001|Urbano|",  # duplicado con espacios
            "",
        ]
        path = write_sample(rows=dirty)
        try:
            recs, rep = load_records(path)
            recs2, rep2 = load_records(path, dedup=True)
        finally:
            os.remove(path)
        self.assertEqual(rep.fixed_cp, 1)
        self.assertEqual(rep.bad_cp, 1)
        self.assertEqual(rep.empty_name, 1)
        self.assertEqual(rep.duplicates, 1)
        self.assertEqual(len(recs), 5)
        self.assertEqual(len(recs2), 4)
        self.assertTrue(any(r.cp == "01000" for r in recs))

    def test_columns_in_other_order(self):
        cols = HEADER.split("|")
        order = [3, 0, 4, 1, 2] + list(range(5, len(cols)))     # municipio, cp, estado, colonia...
        header = "|".join(cols[i] for i in order)
        rows = ["|".join(r.split("|")[i] for i in order) for r in ROWS]
        path = write_sample(rows=rows, header=header)
        try:
            recs, _ = load_records(path)
        finally:
            os.remove(path)
        self.assertEqual(recs[0].cp, "97000")
        self.assertEqual(recs[0].municipio, "Mérida")


class TestGraph(unittest.TestCase):
    def test_bfs_and_dijkstra_small(self):
        g = Graph()
        a, b, c, d = (g.add_node(x) for x in "ABCD")
        g.add_edge(a, b, 1)
        g.add_edge(b, c, 1)
        g.add_edge(a, c, 5)           # directo pero caro
        g.add_edge(c, d, 1)
        self.assertFalse(g.add_edge(a, b, 1))    # no duplica
        hops = {name: h for name, h in g.bfs_within(a, 1)}
        self.assertEqual(hops, {"A": 0, "B": 1, "C": 1})
        cost, path = g.shortest_path(a, d)
        self.assertEqual(cost, 3)
        self.assertEqual(path.to_pylist(), ["A", "B", "C", "D"])

    def test_no_path(self):
        g = Graph()
        a, b = g.add_node("A"), g.add_node("B")
        cost, path = g.shortest_path(a, b)
        self.assertEqual(cost, float("inf"))
        self.assertEqual(len(path), 0)

    def test_municipality_graph(self):
        e = PostalEngine(sample_records())
        res, _ = e.reachable("Mérida", 1)
        names = [n for n, _ in res]
        self.assertIn("Conkal, Yucatán", names)          # misma oficina 97002
        self.assertNotIn("Campeche, Campeche", names)
        (cost, path), _ = e.route("Merida", "Ixil")        # sin acentos también
        self.assertEqual(path[0], "Mérida, Yucatán")
        self.assertEqual(path[len(path) - 1], "Ixil, Yucatán")


class TestHistory(unittest.TestCase):
    def test_undo_redo(self):
        h = QueryHistory()
        for q in ["q1", "q2", "q3"]:
            h.record(q)
        self.assertEqual(h.undo(), "q2")
        self.assertEqual(h.undo(), "q1")
        self.assertIsNone(h.undo())                # ya no hay más atrás
        self.assertEqual(h.redo(), "q2")
        h.record("q4")                              # consulta nueva borra el redo
        self.assertIsNone(h.redo())
        self.assertEqual(h.current(), "q4")

    def test_batch_fifo(self):
        b = QueryBatch()
        for q in ["a", "b", "c"]:
            b.add(q)
        out = b.process(lambda q: q.upper())
        self.assertEqual(out.to_pylist(), [("a", "A"), ("b", "B"), ("c", "C")])
        self.assertEqual(len(b), 0)


class TestEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.e = PostalEngine(sample_records())
        cls.e_bst = PostalEngine(sample_records(), tree="bst", build_graph=False)

    def test_index_equals_brute_force(self):
        e = self.e
        for cp in ["97000", "24010", "1000", "99999"]:
            self.assertEqual(sorted(r.colonia for r in e.find_by_cp(cp)),
                             sorted(r.colonia for r in e.brute_find_by_cp(cp)))
        for lo, hi in [(97000, 97299), (0, 99999), (50000, 60000)]:
            for eng in (self.e, self.e_bst):
                self.assertEqual(sorted(r.colonia for r in eng.find_range(lo, hi)),
                                 sorted(r.colonia for r in eng.brute_find_range(lo, hi)))
        for p in ["san", "SANTA", "cen", "zzz"]:
            self.assertEqual(e.autocomplete(p).to_pylist(), e.brute_autocomplete(p).to_pylist())

    def test_run_cache_and_undo(self):
        e = PostalEngine(sample_records(), cache_size=8)
        r1 = e.run("cp 97000")
        self.assertTrue(r1.ok)
        self.assertFalse(r1.from_cache)
        self.assertTrue(e.run("CP   97000").from_cache)     # misma consulta normalizada
        e.run("auto san")
        back = e.undo()
        self.assertEqual(back.command.lower(), "cp 97000")
        self.assertEqual(e.redo().command, "auto san")
        self.assertFalse(e.run("hola mundo").ok)

    def test_batch_and_top(self):
        e = PostalEngine(sample_records())
        e.enqueue("cp 24000")
        e.enqueue("top 1")
        out = e.process_batch()
        self.assertEqual(len(out), 2)
        self.assertIn("Mérida, Yucatán: 5", out[1][1].rows[0])

    def test_sort_command(self):
        r = self.e.run("ordenar insertion yucatan")
        self.assertTrue(r.ok)
        self.assertIn("Conkal", r.rows[0])


if __name__ == "__main__":
    unittest.main()
