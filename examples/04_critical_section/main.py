"""Sección crítica (la consola como recurso compartido).
Si varios hilos escriben SIN protección, sus mensajes se entremezclan.
Un Lock hace que cada línea salga entera."""
import sys
import threading
import time

io_lock = threading.Lock()
N = 6


def worker_unsafe(i):
    # El mensaje sale en 3 trozos; entre medias puede colarse otro hilo.
    sys.stdout.write("[hilo ")
    time.sleep(0.002)
    sys.stdout.write(str(i))
    time.sleep(0.002)
    sys.stdout.write("] esto deberia ir junto\n")


def worker_safe(i):
    with io_lock:                                  # seccion critica: la consola
        sys.stdout.write("[hilo ")
        time.sleep(0.002)
        sys.stdout.write(str(i))
        time.sleep(0.002)
        sys.stdout.write("] esto deberia ir junto\n")


def run(target):
    ts = [threading.Thread(target=target, args=(i,)) for i in range(N)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


def main():
    print("=== SIN proteger la consola (los mensajes se entremezclan) ===")
    run(worker_unsafe)
    print("\n=== CON Lock (cada linea sale entera) ===")
    run(worker_safe)


if __name__ == "__main__":
    main()
