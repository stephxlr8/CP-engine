"""Motor de búsqueda de códigos postales — Yucatán Data Labs."""

from .linear import DynamicArray, Stack, Queue
from .hash_table import HashTable
from .trees import BST, AVLTree
from .trie import Trie
from .heap import MinHeap, top_k
from .sorting import (bubble_sort, selection_sort, insertion_sort, merge_sort, heap_sort,
                      ordenar, multi_key, ALGORITMOS, CUADRATICOS)
from .graph import Graph, MunicipalityGraph
from .history import QueryHistory, QueryBatch
from .lru import LRUCache
from .loader import load_records, Record
from .core import PostalEngine
