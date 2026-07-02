"""Memoria compartida (IPC): dos PROCESOS comparten una región de memoria.
El padre crea la región, lanza un hijo (relanzándose a sí mismo), el hijo escribe
en ella y el padre lee lo que escribió. Usa multiprocessing.shared_memory (POSIX
y Windows)."""
import os
import sys
import subprocess
import time
from multiprocessing import shared_memory


def child():
    shm = shared_memory.SharedMemory(name=os.environ["SHM_NAME"])
    # El padre es el dueño y se encarga de liberar (unlink). Quitamos esta shm
    # del resource_tracker del hijo para que no intente limpiarla (evita warnings).
    try:
        from multiprocessing import resource_tracker
        resource_tracker.unregister(shm._name, "shared_memory")
    except Exception:
        pass
    msg = b"Hola padre, soy el hijo: escribo en la memoria compartida."
    shm.buf[1:1 + len(msg)] = msg
    shm.buf[0] = 1                       # bandera "listo" al final
    shm.close()


def _child_cmd(script: str):
    if getattr(sys, "frozen", False):
        return [sys.executable, "--run-py", script]
    return [sys.executable, script]


def parent():
    print("[padre] creo memoria compartida; lanzo al hijo...")
    shm = shared_memory.SharedMemory(create=True, size=512)
    try:
        shm.buf[0] = 0
        env = {**os.environ, "IPC_ROLE": "child", "SHM_NAME": shm.name}
        p = subprocess.Popen(_child_cmd(os.path.abspath(__file__)), env=env)
        while shm.buf[0] == 0:           # espera a que el hijo avise
            time.sleep(0.01)
        msg = bytes(shm.buf[1:]).split(b"\x00", 1)[0].decode()
        print(f"[padre] el hijo escribio: {msg}")
        p.wait()
    finally:
        shm.close()
        shm.unlink()


def main():
    if os.environ.get("IPC_ROLE") == "child":
        child()
    else:
        parent()


if __name__ == "__main__":
    main()
