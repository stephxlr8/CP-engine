"""
Módulo B — Ordenamiento.

BASE: los algoritmos que vimos en clase (bubble, selection, insertion, merge),
SIN CAMBIOS. Agregamos heap sort (lo pide el proyecto) en el mismo estilo.

| Algoritmo      | Familia            | Tiempo     | Estable* | Memoria extra |
|----------------|--------------------|------------|----------|---------------|
| bubble_sort    | cuadrático         | O(n²)      | sí       | O(1)          |
| selection_sort | cuadrático         | O(n²)      | no       | O(1)          |
| insertion_sort | cuadrático         | O(n²)      | sí       | O(1)          |
| merge_sort     | divide y vencerás  | O(n log n) | sí       | O(n)          |
| heap_sort      | basado en heap     | O(n log n) | no       | O(1)          |

¿CÓMO ORDENAMOS REGISTROS POR VARIAS LLAVES SIN CAMBIAR EL CÓDIGO DE CLASE?
Técnica "decorar - ordenar - desdecorar" (función `ordenar` abajo):
  1. Decorar: cada registro se convierte en una tupla (llave, posición), p. ej.
     (("merida", "centro"), 17). La llave ya es multi-campo: municipio y luego colonia.
  2. Ordenar: los algoritmos de clase comparan esas tuplas con < y >, y Python
     compara tuplas campo por campo: primero la llave, si empata, la posición.
  3. Desdecorar: con la posición recuperamos el registro.
*La posición desempata, así que en la práctica TODOS quedan estables.
"""

from .text import normalize


# ---------------------- algoritmos de clase (sin cambios) ----------------------
def bubble_sort(a):
    n = len(a)
    for i in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                hubo_cambio = True
        if not hubo_cambio:
            break
    return a


def selection_sort(a):
    n = len(a)
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return a


def insertion_sort(a):
    for i in range(1, len(a)):
        clave = a[i]
        j = i - 1
        while j >= 0 and a[j] > clave:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = clave
    return a


def merge_sort(a):
    if len(a) <= 1:
        return a
    medio = len(a) // 2
    izq = merge_sort(a[:medio])
    der = merge_sort(a[medio:])
    res = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if izq[i] <= der[j]:
            res.append(izq[i]); i += 1
        else:
            res.append(der[j]); j += 1
    res.extend(izq[i:])
    res.extend(der[j:])
    return res


# ---------------------- nuevo: heap sort (mismo estilo) ----------------------
def heap_sort(a):
    """1) Convertir la lista en un MAX-heap: el mayor queda en a[0].
       2) Cambiar a[0] con el último, "achicar" el heap y reacomodar.
    Hijos del índice i: 2i+1 y 2i+2."""
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):        # construir el heap: O(n)
        hundir(a, i, n)
    for fin in range(n - 1, 0, -1):            # sacar el mayor n-1 veces
        a[0], a[fin] = a[fin], a[0]
        hundir(a, 0, fin)
    return a


def hundir(a, i, n):
    """Baja a[i] hasta que sea mayor que sus dos hijos (sift-down)."""
    while True:
        izq, der, mayor = 2 * i + 1, 2 * i + 2, i
        if izq < n and a[izq] > a[mayor]:
            mayor = izq
        if der < n and a[der] > a[mayor]:
            mayor = der
        if mayor == i:
            return
        a[i], a[mayor] = a[mayor], a[i]
        i = mayor


ALGORITMOS = {
    "bubble": bubble_sort,
    "selection": selection_sort,
    "insertion": insertion_sort,
    "merge": merge_sort,
    "heap": heap_sort,
}
CUADRATICOS = ("bubble", "selection", "insertion")


# ---------------------- ordenar registros por varias llaves ----------------------
def multi_key(*campos):
    """multi_key("municipio", "colonia") -> función que da ("merida", "centro").
    Se normaliza (sin acentos, minúsculas) para que "Álvaro Obregón" no quede al
    final: en Unicode 'Á' va después de 'Z'."""
    def llave(registro):
        valores = []
        for c in campos:
            v = getattr(registro, c)
            valores.append(normalize(v) if isinstance(v, str) else v)
        return tuple(valores)
    return llave


def ordenar(elementos, algoritmo="merge", key=None):
    """Ordena cualquier colección de elementos con un algoritmo de clase,
    usando decorar-ordenar-desdecorar. Regresa una lista NUEVA."""
    if algoritmo not in ALGORITMOS:
        raise ValueError(f"algoritmo desconocido: {algoritmo} (usa {', '.join(ALGORITMOS)})")
    originales = list(elementos)
    if key is None:
        decorados = [(x, i) for i, x in enumerate(originales)]
    else:
        decorados = [(key(x), i) for i, x in enumerate(originales)]   # 1) decorar
    ordenados = ALGORITMOS[algoritmo](decorados)                         # 2) ordenar
    return [originales[i] for _, i in ordenados]                         # 3) desdecorar
