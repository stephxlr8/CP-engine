from .text import normalize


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


def heap_sort(a):
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        hundir(a, i, n)
    for fin in range(n - 1, 0, -1):
        a[0], a[fin] = a[fin], a[0]
        hundir(a, 0, fin)
    return a


def hundir(a, i, n):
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


def multi_key(*campos):
    def llave(registro):
        valores = []
        for c in campos:
            v = getattr(registro, c)
            valores.append(normalize(v) if isinstance(v, str) else v)
        return tuple(valores)
    return llave


def ordenar(elementos, algoritmo="merge", key=None):
    if algoritmo not in ALGORITMOS:
        raise ValueError(f"algoritmo desconocido: {algoritmo} (usa {', '.join(ALGORITMOS)})")
    originales = list(elementos)
    if key is None:
        decorados = [(x, i) for i, x in enumerate(originales)]
    else:
        decorados = [(key(x), i) for i, x in enumerate(originales)]
    ordenados = ALGORITMOS[algoritmo](decorados)
    return [originales[i] for _, i in ordenados]
