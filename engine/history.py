from .linear import Stack, Queue, DynamicArray


class QueryHistory:
    def __init__(self):
        self._undo = Stack()
        self._redo = Stack()

    def record(self, query):
        self._undo.push(query)
        self._redo.clear()

    def current(self):
        return None if self._undo.is_empty() else self._undo.peek()

    def undo(self):
        if len(self._undo) <= 1:
            return None
        self._redo.push(self._undo.pop())
        return self._undo.peek()

    def redo(self):
        if self._redo.is_empty():
            return None
        q = self._redo.pop()
        self._undo.push(q)
        return q

    def can_undo(self):
        return len(self._undo) > 1

    def can_redo(self):
        return not self._redo.is_empty()

    def as_list(self):
        return DynamicArray.from_iterable(self._undo)


class QueryBatch:
    def __init__(self):
        self._q = Queue()

    def add(self, query):
        self._q.enqueue(query)

    def __len__(self):
        return len(self._q)

    def pending(self):
        return DynamicArray.from_iterable(self._q)

    def process(self, runner):
        out = DynamicArray()
        while not self._q.is_empty():
            q = self._q.dequeue()
            out.append((q, runner(q)))
        return out
