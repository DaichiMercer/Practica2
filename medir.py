import csv
import ctypes
from ctypes import wintypes
import os
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
TAMANOS = [10**i for i in range(5, 10)]
ALGORITMOS = ["Bubble", "Merge", "Tree", "Heap", "Counting"]


class Contadores(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("fallos", wintypes.DWORD)] + [
        (k, ctypes.c_size_t) for k in ("pico", "actual", "p1", "p2", "p3", "p4", "p5", "p6")]


def pico(proceso):
    memoria = Contadores()
    memoria.cb = ctypes.sizeof(memoria)
    consultar = ctypes.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
    consultar.argtypes = [wintypes.HANDLE, ctypes.POINTER(Contadores), wintypes.DWORD]
    if not consultar(int(proceso._handle), ctypes.byref(memoria), memoria.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return memoria.pico


def medir(lenguaje, dispersa=False):
    programa = ([sys.executable, "ordenar.py"] if lenguaje == "Python" else
                [os.getenv("JAVA_EXE","java"), "-Xmx7g", "-XX:+UseG1GC", "Ordenar"])
    sufijo = "_dispersa" if dispersa else ""
    with (BASE / (lenguaje + sufijo + ".csv")).open("w", newline="") as f:
        tabla = csv.writer(f)
        tabla.writerow(["lenguaje","algoritmo","n","repeticion","ns","pico_bytes"])
        for n in ([100000] if dispersa else TAMANOS):
            for op in ALGORITMOS:
                for rep in range(1, (3 if n <= 10000000 and not dispersa else 1) + 1):
                    args = [op,str(n)] + (["dispersa"] if dispersa else [])
                    with subprocess.Popen(programa + args, cwd=BASE, text=True,
                                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
                        try:
                            ns = int(proc.stdout.readline())
                            memoria = pico(proc)
                            estado, _ = proc.communicate("\n")
                            if proc.returncode or estado.strip() != "OK":
                                raise RuntimeError(f"Fallo en {lenguaje} {op} {n}")
                        except BaseException:
                            proc.kill()
                            raise
                    tabla.writerow([lenguaje,op,n,rep,ns,memoria])
                    f.flush()
                print(lenguaje, op, n, flush=True)


if __name__ == "__main__":
    for lenguaje in sys.argv[1:] or ["Java","Python"]:
        medir(lenguaje)
        medir(lenguaje, True)
