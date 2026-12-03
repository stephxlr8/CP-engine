"""
Módulo D — Historial de consultas.

- QueryHistory: dos PILAS para deshacer / rehacer (como el botón atrás /
  adelante del navegador).
    * Al ejecutar una consulta nueva: se mete a `undo` y se vacía `redo`.
    * Deshacer: saco la actual de `undo`, la meto a `redo`, y la "actual"
      pasa a ser la que quedó arriba de `undo`.
    * Rehacer: saco de `redo` y la regreso a `undo`.
- QueryBatch: una COLA de consultas pendientes que se procesan en orden
  de llegada (FIFO) cuando el usuario lo pide.
"""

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
        """Regresa la consulta que queda como actual, o None si no se puede."""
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
        """Del más reciente al más viejo (para mostrar)."""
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
        """Saca TODAS las consultas en orden FIFO y las ejecuta con `runner`.
        Regresa DynamicArray de (consulta, resultado)."""
        out = DynamicArray()
        while not self._q.is_empty():
            q = self._q.dequeue()
            out.append((q, runner(q)))
        return out
