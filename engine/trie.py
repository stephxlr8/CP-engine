from .linear import DynamicArray, Stack
from .text import normalize


class TrieNode:
    __slots__ = ("ch", "child", "sibling", "display", "records")

    def __init__(self, ch):
        self.ch = ch
        self.child = None
        self.sibling = None
        self.display = None
        self.records = None


class Trie:
    def __init__(self):
        self.root = TrieNode("")
        self.node_count = 1
        self.word_count = 0

    def _find_child(self, node, ch):
        child = node.child
        while child is not None and child.ch < ch:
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
        new = TrieNode(ch)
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

            if node.sibling is not None:
                stack.push(node.sibling)
            if node.child is not None:
                stack.push(node.child)
            if node.display is not None:
                out.append(node)
        return out.first(limit)
