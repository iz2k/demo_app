"""Ejecuta un binario con timeout y muestra su última línea (para la matriz de
portabilidad). El deadlock se cuelga a propósito -> se marca 'hang'."""
import subprocess
import sys

binp = sys.argv[1]
timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
try:
    r = subprocess.run([binp], capture_output=True, text=True, timeout=timeout)
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    print("ok   | " + (lines[-1] if lines else "(sin salida)"))
except subprocess.TimeoutExpired as e:
    so = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
    lines = [ln for ln in so.splitlines() if ln.strip()]
    print("hang | " + (lines[-1] if lines else "(colgado: esperado en deadlock)"))
except Exception as e:  # noqa: BLE001
    print("ERR  | " + str(e))
