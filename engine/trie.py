"""
Trie (árbol de prefijos) para AUTOCOMPLETAR nombres de colonia.

Representación "hijo-izquierdo / hermano-derecho":
cada nodo tiene UN puntero a su primer hijo y UN puntero a su siguiente hermano.
Así no necesitamos un dict de hijos por nodo (prohibido) ni un arreglo de
40 casillas por nodo (gastaría muchísima memoria con ~150 mil nombres).
Los hermanos se guardan ORDENADOS alfabéticamente, así el autocompletado sale
en orden alfabético sin tener que ordenar después.

Ejemplo con "san", "sol":        (raíz)
                                   |
                                   s
                                   |
                                   a ---> o      (a y o son hermanos)
                                   |      |
                                   n*     l*     (* = fin de nombre)

- insertar: O(L · σ)   L = largo del nombre, σ = hijos por nodo (pequeño)
- autocompletar: O(P · σ + k)   P = largo del prefijo, k = nodos recorridos
"""

from .linear import DynamicArray, Stack
from .text import normalize


class TrieNode:
    __slots__ = ("ch", "child", "sibling", "display", "records")

    def __init__(self, ch):
        self.ch = ch
        self.child = None      # primer hijo
        self.sibling = None    # siguiente hermano
        self.display = None    # nombre original (con acentos) si aquí termina uno
        self.records = None    # DynamicArray de registros con ese nombre


class Trie:
    def __init__(self):
        self.root = TrieNode("")
        self.node_count = 1
        self.word_count = 0    # nombres distintos

    def _find_child(self, node, ch):
        child = node.child
        while child is not None and child.ch < ch:   # están ordenados
            child = child.sibling
        if child is not None and child.ch == ch:
            return child
        return None

    def _get_or_create_child(self, node, ch):
        prev, child = None, node.child
        while child is not None and child.ch < ch:
            prev, child = child, child.sibling
        if child is not None and child.ch == ch:
            return child
        new = TrieNode(ch)          # insertar en su lugar alfabético
        new.sibling = child
        if prev is None:
            node.child = new
        else:
            prev.sibling = new
        self.node_count += 1
        return new

    def insert(self, name, record=None):
        key = normalize(name)
        if not key:
            return
        node = self.root
        for ch in key:
            node = self._get_or_create_child(node, ch)
        if node.display is None:
            node.display = name
            node.records = DynamicArray(1)
            self.word_count += 1
        if record is not None:
            node.records.append(record)

    def _walk(self, prefix):
        node = self.root
        for ch in normalize(prefix):
            node = self._find_child(node, ch)
            if node is None:
                return None
        return node

    def contains(self, name):
        node = self._walk(name)
        return node is not None and node.display is not None

    def autocomplete(self, prefix, limit=10):
        """Regresa hasta `limit` nodos terminales (nombre + registros)
        que empiezan con `prefix`, en orden alfabético.
        DFS en pre-orden con nuestra pila."""
        out = DynamicArray()
        start = self._walk(prefix)
        if start is None:
            return out
        if start.display is not None:
            out.append(start)
        if start.child is None:
            return out
        stack = Stack()
        stack.push(start.child)
        while not stack.is_empty() and len(out) < limit:
            node = stack.pop()
            # primero se procesa el hijo, después el hermano -> orden alfabético
            if node.sibling is not None:
                stack.push(node.sibling)
            if node.child is not None:
                stack.push(node.child)
            if node.display is not None:
                out.append(node)
        return out.first(limit)
