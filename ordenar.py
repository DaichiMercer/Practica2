import math
import sys
from time import perf_counter_ns
import numpy as np

BLOQUE = 262144


def entrada(n):
    m = math.isqrt(n)
    a = np.full(n, -0.25, dtype=np.float32)
    claves = 1 + np.arange(m, dtype=np.int64) * 256 // m
    a[-m:] = (claves - 1) * 0.25
    inicio = n - m - 1
    fin = inicio + 2 * ((m + 1) // 2)
    pares = a[inicio:fin].reshape(-1, 2)
    pares[:] = pares[:, ::-1].copy()
    return a


def dispersa(n):
    x = np.arange(n, dtype=np.uint32) + np.uint32(2026)
    x ^= x >> 16
    x *= np.uint32(0x7feb352d)
    x ^= x >> 15
    x *= np.uint32(0x846ca68b)
    x ^= x >> 16
    return ((x % 257).astype(np.float32) - 1) * 0.25


def bubble(a):
    for fin in range(len(a), 1, -1):
        mayor = a[0]
        cambios = False
        for i in range(1, fin, BLOQUE):
            tramo = a[i:min(i + BLOQUE, fin)]
            prefijos = np.maximum.accumulate(np.maximum(tramo, mayor))
            previos = np.empty_like(tramo)
            previos[0] = mayor
            previos[1:] = prefijos[:-1]
            mayor = prefijos[-1]
            if np.any(tramo < previos):
                cambios = True
            salida = np.minimum(previos, tramo)
            a[i - 1:i - 1 + len(tramo)] = salida
        a[fin - 1] = mayor
        if not cambios:
            break


def mezclar(a, izq, medio, fin):
    izq += int(a[izq:medio].searchsorted(a[medio], side="right"))
    fin = medio + int(a[medio:fin].searchsorted(a[medio - 1], side="left"))
    if izq == medio or fin == medio:
        return
    izquierda = a[izq:medio].copy()
    i, j, k = 0, medio, izq
    while i < len(izquierda) and j < fin:
        if izquierda[i] <= a[j]:
            a[k] = izquierda[i]
            i += 1
        else:
            a[k] = a[j]
            j += 1
        k += 1
    if i < len(izquierda):
        a[k:k + len(izquierda) - i] = izquierda[i:]


def merge(a):
    limites = [0]
    for i in range(1, len(a), BLOQUE):
        fin = min(i + BLOQUE, len(a))
        cortes = np.flatnonzero(a[i:fin] < a[i-1:fin-1])
        limites.extend((cortes + i).tolist())
    limites.append(len(a))
    while len(limites) > 2:
        nuevos = [0]
        for j in range(0, len(limites) - 1, 2):
            if j + 2 < len(limites):
                mezclar(a, limites[j], limites[j+1], limites[j+2])
            nuevos.append(limites[min(j+2, len(limites)-1)])
        limites = nuevos


class Nodo:
    def __init__(self, x, cantidad):
        self.x = x
        self.cantidad = cantidad
        self.izq = self.der = None


def insertar(raiz, x, cantidad):
    if raiz is None:
        return Nodo(x, cantidad)
    nodo = raiz
    while nodo.x != x:
        lado = "izq" if x < nodo.x else "der"
        hijo = getattr(nodo, lado)
        if hijo is None:
            setattr(nodo, lado, Nodo(x, cantidad))
            return raiz
        nodo = hijo
    nodo.cantidad += cantidad
    return raiz


def tree(a):
    raiz = None
    for p in range(0, len(a), BLOQUE):
        tramo = a[p:p+BLOQUE]
        cortes = (np.flatnonzero(tramo[1:] != tramo[:-1]) + 1).tolist()
        inicio = 0
        for fin in cortes + [len(tramo)]:
            raiz = insertar(raiz, float(tramo[inicio]), fin - inicio)
            inicio = fin
    pila = []
    nodo, i = raiz, 0
    while pila or nodo is not None:
        while nodo is not None:
            pila.append(nodo)
            nodo = nodo.izq
        nodo = pila.pop()
        a[i:i+nodo.cantidad] = nodo.x
        i += nodo.cantidad
        nodo = nodo.der


def hundir(a, i, fin):
    valor = a[i]
    while 2 * i + 1 < fin:
        j = 2 * i + 1
        if j + 1 < fin and a[j] < a[j+1]:
            j += 1
        if valor >= a[j]:
            break
        a[i] = a[j]
        i = j
    a[i] = valor


def heap(a):
    n = len(a)
    if n < 2:
        return
    vista = memoryview(a)
    minimo = a.min()
    ultimo = n // 2 - 1
    for nivel in range((ultimo + 1).bit_length() - 1, -1, -1):
        primero = (1 << nivel) - 1
        fin = min((2 << nivel) - 1, ultimo + 1)
        for p in range(primero, fin, BLOQUE):
            q = min(p + BLOQUE, fin)
            padres = a[p:q]
            izq = a[2*p+1:2*q+1:2]
            der = a[2*p+2:2*q+2:2]
            mover = padres < izq
            mover[:len(der)] |= padres[:len(der)] < der
            for i in np.flatnonzero(mover):
                hundir(vista, p + int(i), n)
    for fin in range(n-1, 0, -1):
        if vista[0] == minimo:
            break
        vista[0], vista[fin] = vista[fin], vista[0]
        hundir(vista, 0, fin)


def counting(a):
    cuentas = np.zeros(257, dtype=np.int64)
    for i in range(0, len(a), BLOQUE):
        claves = (a[i:i+BLOQUE] * 4 + 1).astype(np.intp)
        cuentas += np.bincount(claves, minlength=257)
    i = 0
    for clave, cuenta in enumerate(cuentas):
        fin = i + int(cuenta)
        a[i:fin] = (clave - 1) * 0.25
        i = fin


def verificar(a):
    n = len(a)
    m = math.isqrt(n)
    for i in range(0, n-m, BLOQUE):
        if not np.all(a[i:min(i+BLOQUE,n-m)] == -0.25):
            return False
    esperado = (np.arange(m, dtype=np.int64) * 256 // m) * 0.25
    return np.array_equal(a[n-m:], esperado)


if __name__ == "__main__":
    algoritmos = {"Bubble":bubble,"Merge":merge,"Tree":tree,"Heap":heap,"Counting":counting}
    aleatoria = len(sys.argv) > 3 and sys.argv[3] == "dispersa"
    a = (dispersa if aleatoria else entrada)(int(sys.argv[2]))
    inicio = perf_counter_ns()
    algoritmos[sys.argv[1]](a)
    print(perf_counter_ns() - inicio, flush=True)
    sys.stdin.readline()
    correcto = (np.array_equal(a, np.sort(dispersa(len(a)))) if aleatoria else verificar(a))
    print("OK" if correcto else "ERROR")
