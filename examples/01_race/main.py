"""Condición de carrera (race condition).
Dos hilos modifican una variable global compartida SIN protección.

El incremento son TRES pasos: leer -> sumar -> escribir. En CPython el GIL casi
siempre serializa los hilos, así que para que la carrera AFLORE de forma fiable
cedemos el turno (time.sleep(0)) justo entre leer y escribir: si el planificador
cambia de hilo ahí, el otro pisa el valor y se pierde la actualización.
(En C++ la misma carrera ocurre sola, sin necesidad de ceder el turno.)"""
import threading
import time

g = {"value": 0}            # recurso compartido, sin protección


def increase(n):
    for _ in range(n):
        tmp = g["value"]            # 1) leer
        time.sleep(0)               #    ceder el turno (puede colarse el otro hilo)
        g["value"] = tmp + 1        # 2+3) sumar y escribir (valor quizá obsoleto)


def decrease(n):
    for _ in range(n):
        tmp = g["value"]
        time.sleep(0)
        g["value"] = tmp - 1


def main():
    N = 20_000
    print("[Python] Dos hilos sobre g['value'] (sin Lock):")
    print(f"         hilo A: +1  ·  hilo B: -1  ·  {N} veces cada uno")

    a = threading.Thread(target=increase, args=(N,))
    b = threading.Thread(target=decrease, args=(N,))
    a.start(); b.start()
    a.join(); b.join()

    v = g["value"]
    print(f"\nValor final (deberia ser 0): {v}")
    if v != 0:
        print("=> Se han PERDIDO actualizaciones: condicion de carrera.")
    else:
        print("=> Esta vez salio 0 (raro); reejecuta.")


if __name__ == "__main__":
    main()
