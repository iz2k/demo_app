"""Pipe (IPC): comunicación por tubería entre dos PROCESOS (padre <-> hijo).
El padre lanza un hijo y se comunican por una tubería: aquí, la stdin/stdout del
hijo. El padre envía mensajes y el hijo responde."""
import os
import sys
import subprocess


def child():
    # lee líneas de su stdin (la tubería desde el padre) y responde por su stdout
    for line in sys.stdin:
        msg = line.strip()
        if msg == "FIN":
            break
        print(f"recibido {msg!r} ({len(msg)} caracteres)", flush=True)


def _child_cmd(script: str):
    if getattr(sys, "frozen", False):
        return [sys.executable, "--run-py", script]
    return [sys.executable, script]


def parent():
    print("[padre] abro una tuberia con el hijo (su stdin/stdout)...")
    env = {**os.environ, "IPC_ROLE": "child"}
    p = subprocess.Popen(_child_cmd(os.path.abspath(__file__)), env=env,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         text=True, bufsize=1)
    for m in ["Hola hijo", "esto va por la tuberia", "arquitectura de computadores"]:
        print(f"[padre] envio:  {m}")
        p.stdin.write(m + "\n"); p.stdin.flush()
        print(f"[hijo ] {p.stdout.readline().strip()}")
    p.stdin.write("FIN\n"); p.stdin.flush()
    p.wait()
    print("[padre] tuberia cerrada.")


def main():
    if os.environ.get("IPC_ROLE") == "child":
        child()
    else:
        parent()


if __name__ == "__main__":
    main()
