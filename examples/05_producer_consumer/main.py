"""Productor-consumidor (buffer acotado con mutex + variable de condición).
Un productor mete items en un buffer de capacidad limitada; dos consumidores los
sacan. El productor espera si está lleno; el consumidor, si está vacío."""
import threading
import time
from collections import deque

CAP = 5
TOTAL = 15
cv = threading.Condition()           # lleva su propio Lock dentro
buf = deque()
state = {"produced": 0, "consumed": 0}


def producer():
    for i in range(1, TOTAL + 1):
        with cv:
            cv.wait_for(lambda: len(buf) < CAP)              # espera si lleno
            buf.append(i); state["produced"] += 1
            print(f"produce {i}  (buffer={len(buf)})")
            cv.notify_all()
        time.sleep(0.03)


def consumer(cid):
    while True:
        with cv:
            cv.wait_for(lambda: buf or state["consumed"] >= TOTAL)
            if not buf and state["consumed"] >= TOTAL:
                cv.notify_all(); break
            x = buf.popleft(); state["consumed"] += 1
            print(f"   consumidor {cid} consume {x}  (buffer={len(buf)})")
            cv.notify_all()
        time.sleep(0.07)


def main():
    print("Buffer acotado (CAP=5). 1 productor, 2 consumidores, 15 items.\n")
    p = threading.Thread(target=producer)
    c1 = threading.Thread(target=consumer, args=(1,))
    c2 = threading.Thread(target=consumer, args=(2,))
    p.start(); c1.start(); c2.start()
    p.join(); c1.join(); c2.join()
    print(f"\nHecho: producidos {state['produced']}, consumidos {state['consumed']}")


if __name__ == "__main__":
    main()
