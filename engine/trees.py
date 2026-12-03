"""
Árboles de búsqueda para consultas por RANGO de códigos postales.

BASE: el BST que vimos en clase (Node con value/left/right, insert iterativo,
preorder/inorder/posorder, search con número de visitas, min, max, count,
delete e is_bst). Cambios que le hicimos para el proyecto (marcados con  # CAMBIO):

  1. Cada nodo guarda una lista `records`: un CP tiene varias colonias, así que
     un valor repetido NO se descarta (en clase imprimía 'already existent value'),
     sino que se agrega el registro al nodo que ya existe.
  2. Contadores `size` (valores distintos) y `comparisons` (trabajo al insertar),
     para el benchmark.
  3. BUG de clase corregido: en min() y max() el `return` estaba DENTRO del while,
     así que regresaba el 2º nodo en vez del último (y None si solo había raíz).
  4. Nuevo: range_query(low, high) -> in-order que poda ramas que no sirven.
  5. Nuevo: get(value) -> los registros de ese CP;  height() iterativa.

OJO: los recorridos recursivos de clase (inorder, count, ...) truenan con
RecursionError si el árbol se degenera (datos ORDENADOS, como el archivo de
SEPOMEX). Por eso el motor usa el AVL (booster) o baraja los datos antes del BST.
"""


class Node:
    def __init__(self, value, record=None):
        self.value = value
        self.left = None
        self.right = None
        self.records = []                      # CAMBIO 1
        if record is not None:
            self.records.append(record)


class BST:

    def __init__(self):
        self.root = None
        self.size = 0                          # CAMBIO 2
        self.comparisons = 0

    def _new_node(self, value, record):
        return Node(value, record)

    def insert(self, value, record=None):
        new = self._new_node(value, record)

        if self.root is None:
            self.root = new
            self.size += 1
            return

        current = self.root

        while current is not None:
            self.comparisons += 1
            if value < current.value:

                if current.left is None:
                    current.left = new
                    self.size += 1
                    return

                current = current.left
            elif value > current.value:

                if current.right is None:
                    current.right = new
                    self.size += 1
                    return

                current = current.right
            else:
                # CAMBIO 1: valor repetido -> se agrega el registro al nodo existente
                if record is not None:
                    current.records.append(record)
                return

    # ---------------- recorridos (igual que en clase) ----------------
    def preorder(self):
        tree = []
        self.preorder_recursive(self.root, tree)
        return tree

    def preorder_recursive(self, current, tree):
        if current is not None:
            tree.append(current.value)
            self.preorder_recursive(current.left, tree)
            self.preorder_recursive(current.right, tree)

    def inorder(self):
        tree = []
        self.inorder_recursive(self.root, tree)
        return tree

    def inorder_recursive(self, current, tree):
        if current is not None:
            self.inorder_recursive(current.left, tree)
            tree.append(current.value)
            self.inorder_recursive(current.right, tree)

    def posorder(self):
        tree = []
        self.posorder_recursive(self.root, tree)
        return tree

    def posorder_recursive(self, current, tree):
        if current is not None:
            self.posorder_recursive(current.left, tree)
            self.posorder_recursive(current.right, tree)
            tree.append(current.value)

    # ---------------- búsqueda (igual que en clase) ----------------
    def search(self, value):
        current = self.root
        n_visits = 0
        while current is not None:
            n_visits += 1
            if value == current.value:
                return True, n_visits
            elif value < current.value:
                current = current.left
            else:
                current = current.right
        return False, n_visits

    def get(self, value):
        """CAMBIO 5: igual que search, pero regresa la lista de registros (o None)."""
        current = self.root
        while current is not None:
            if value == current.value:
                return current.records
            elif value < current.value:
                current = current.left
            else:
                current = current.right
        return None

    def min(self):
        current = self.root
        if current is None:
            return None
        while current.left is not None:
            current = current.left
        return current.value                   # CAMBIO 3: fuera del while

    def max(self):
        current = self.root
        if current is None:
            return None
        while current.right is not None:
            current = current.right
        return current.value                   # CAMBIO 3: fuera del while

    def count(self):
        return self.count_recursive(self.root)

    def count_recursive(self, current):
        if current is None:
            return 0
        return 1 + self.count_recursive(current.left) + self.count_recursive(current.right)

    # ---------------- borrar (igual que en clase) ----------------
    def delete(self, value):
        self.root, deleted = self.delete_recursive(self.root, value)
        if deleted:
            self.size -= 1
        return deleted

    def delete_recursive(self, current, value):

        if current is None:                 # value not in the tree
            return None, False

        # encontrar el nodo
        if value < current.value:
            current.left, deleted = self.delete_recursive(current.left, value)
            return current, deleted
        if value > current.value:
            current.right, deleted = self.delete_recursive(current.right, value)
            return current, deleted

        # si es hoja o solo un hijo
        if current.left is None:
            return current.right, True
        if current.right is None:
            return current.left, True

        # si tiene ambos hijos
        successor = current.right
        while successor.left is not None:
            successor = successor.left

        current.value = successor.value
        current.records = successor.records    # los registros viajan con el valor
        current.right, _ = self.delete_recursive(current.right, successor.value)
        return current, True

    def is_bst(self):
        return self.is_bst_recursive(self.root, float('-inf'), float('inf'))

    def is_bst_recursive(self, current, low, high):
        if current is None:
            return True
        if not (low < current.value < high):
            return False
        return (self.is_bst_recursive(current.left, low, current.value) and
                self.is_bst_recursive(current.right, current.value, high))

    # ---------------- NUEVO para el proyecto ----------------
    def range_query(self, low, high):
        """CAMBIO 4: todos los registros con low <= value <= high, en orden.
        Es un inorder, pero solo baja a la izquierda si ahí puede haber valores
        >= low, y a la derecha si puede haber valores <= high.
        Costo: O(h + k)   (h = altura, k = resultados)."""
        result = []
        self.range_recursive(self.root, low, high, result)
        return result

    def range_recursive(self, current, low, high, result):
        if current is None:
            return
        if low < current.value:
            self.range_recursive(current.left, low, high, result)
        if low <= current.value <= high:
            result.extend(current.records)
        if current.value < high:
            self.range_recursive(current.right, low, high, result)

    def height(self):
        """CAMBIO 5: altura por niveles (sin recursión, para que no truene
        cuando el árbol se degenera con datos ordenados)."""
        if self.root is None:
            return 0
        level = [self.root]
        h = 0
        while level:
            h += 1
            next_level = []
            for node in level:
                if node.left is not None:
                    next_level.append(node.left)
                if node.right is not None:
                    next_level.append(node.right)
            level = next_level
        return h


# ======================================================================
#              AVL  (booster: BST que se auto-balancea)
# ======================================================================

class AVLNode(Node):
    def __init__(self, value, record=None):
        super().__init__(value, record)
        self.height = 1


def h(node):
    return node.height if node is not None else 0


def update_height(node):
    node.height = max(h(node.left), h(node.right)) + 1


class AVLTree(BST):
    """Hereda TODO el BST de clase (search, get, min, max, recorridos,
    range_query, is_bst). Solo cambia insert: después de insertar revisa el
    balance de cada nodo y rota si |altura(izq) - altura(der)| > 1.
    Así la altura queda en ~1.44·log2(n): con 32 mil CPs, 15 niveles."""

    def __init__(self):
        super().__init__()
        self.rotations = 0

    def _new_node(self, value, record):
        return AVLNode(value, record)

    def insert(self, value, record=None):
        self.root = self.insert_recursive(self.root, value, record)

    def insert_recursive(self, current, value, record):
        if current is None:
            self.size += 1
            return self._new_node(value, record)

        self.comparisons += 1
        if value < current.value:
            current.left = self.insert_recursive(current.left, value, record)
        elif value > current.value:
            current.right = self.insert_recursive(current.right, value, record)
        else:
            if record is not None:
                current.records.append(record)
            return current

        update_height(current)
        balance = h(current.left) - h(current.right)

        if balance > 1 and value < current.left.value:      # Izquierda-Izquierda
            return self.rotate_right(current)
        if balance < -1 and value > current.right.value:    # Derecha-Derecha
            return self.rotate_left(current)
        if balance > 1 and value > current.left.value:      # Izquierda-Derecha
            current.left = self.rotate_left(current.left)
            return self.rotate_right(current)
        if balance < -1 and value < current.right.value:    # Derecha-Izquierda
            current.right = self.rotate_right(current.right)
            return self.rotate_left(current)
        return current

    def rotate_right(self, y):
        """      y            x
                / \\          / \\
               x   C  ->    A   y
              / \\              / \\
             A   B            B   C      """
        self.rotations += 1
        x = y.left
        y.left = x.right
        x.right = y
        update_height(y)
        update_height(x)
        return x

    def rotate_left(self, x):
        """    x                y
              / \\              / \\
             A   y     ->     x   C
                / \\          / \\
               B   C        A   B        """
        self.rotations += 1
        y = x.right
        x.right = y.left
        y.left = x
        update_height(x)
        update_height(y)
        return y

    def height(self):
        return h(self.root)          # O(1): cada nodo guarda su altura

    def delete(self, value):
        raise NotImplementedError("El motor no borra CPs; el delete con rebalanceo AVL "
                                  "queda como mejora futura (el de clase rompería el balance).")
