"""Interbloqueo (deadlock).
Dos hilos adquieren DOS cerrojos en ORDEN OPUESTO. Si cada uno consigue su primer
cerrojo a la vez, ambos esperan para siempre el segundo."""
import threading
import time

m1 = threading.Lock()
m2 = threading.Lock()


def task1():
    with m1:                       # coge m1
        time.sleep(0.05)
        print("task1: tengo m1, pido m2...")
        with m2:                   # espera m2 (lo tiene task2)
            print("Tarea 1 completada")


def task2():
    with m2:                       # coge m2
        time.sleep(0.05)
        print("task2: tengo m2, pido m1...")
        with m1:                   # espera m1 (lo tiene task1)
            print("Tarea 2 completada")


def main():
    print("[Python] task1 coge m1->m2 ; task2 coge m2->m1 (orden opuesto).")
    t1 = threading.Thread(target=task1)
    t2 = threading.Thread(target=task2)
    t1.start(); t2.start()
    t1.join(); t2.join()
    print("(si lees esto, esta vez no hubo deadlock)")


if __name__ == "__main__":
    main()
