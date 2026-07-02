"""Exclusión mutua (mutex).
El mismo caso que la condición de carrera, pero cada acceso al recurso compartido
queda protegido por un Lock -> la carrera desaparece y el resultado es siempre 0."""
import threading

g = {"value": 0}
lock = threading.Lock()


def increase(n):
    for _ in range(n):
        with lock:              # entra en la seccion critica
            g["value"] += 1     # sale al terminar el bloque with


def decrease(n):
    for _ in range(n):
        with lock:
            g["value"] -= 1


def main():
    N = 1_000_000
    print("[Python] Igual que la carrera, pero cada acceso protegido por Lock.")
    a = threading.Thread(target=increase, args=(N,))
    b = threading.Thread(target=decrease, args=(N,))
    a.start(); b.start()
    a.join(); b.join()
    v = g["value"]
    print(f"\nValor final (deberia ser 0): {v}")
    print("=> Correcto: el Lock garantiza la exclusion mutua." if v == 0
          else "=> Inesperado.")


if __name__ == "__main__":
    main()
