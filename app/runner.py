"""Ejecución de los ejemplos y captura de stdout/stderr en vivo.

Modelo de ejecución (funciona igual en desarrollo y congelado con PyInstaller):
  - C++   -> binario nativo precompilado en  bin/<plataforma>/<id>[.exe]
  - Python-> se relanza el propio ejecutable con  --run-py <script>  (así usa el
             intérprete embebido cuando está congelado; en dev usa python3 + main.py)

`run()` es bloqueante y está pensado para llamarse desde un hilo trabajador: emite
cada línea por el callback `on_line(stream, text)` con stream in {"out","err","sys"}.
"""
from __future__ import annotations

import os
import queue
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path


def project_root() -> Path:
    # congelado (PyInstaller): los datos van junto al bundle (sys._MEIPASS)
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    # desarrollo: app/runner.py -> raíz del proyecto = parent de app/
    return Path(__file__).resolve().parent.parent


def platform_tag() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "darwin"
    return "linux"


def _exe_suffix() -> str:
    return ".exe" if platform_tag() == "windows" else ""


def cpp_binary(example_id: str) -> Path:
    return project_root() / "bin" / platform_tag() / (example_id + _exe_suffix())


def py_script(example_id: str) -> Path:
    return project_root() / "examples" / example_id / "main.py"


def _app_main() -> Path:
    return Path(__file__).resolve().with_name("main.py")


def build_command(example_id: str, lang: str) -> list[str]:
    """Devuelve el comando a ejecutar para (ejemplo, lenguaje)."""
    if lang == "cpp":
        binp = cpp_binary(example_id)
        if not binp.exists():
            raise FileNotFoundError(
                f"Binario C++ no encontrado: {binp}\n"
                f"Compila primero con:  python build/build_examples.py"
            )
        if platform_tag() != "windows":
            try:
                os.chmod(binp, 0o755)   # el empaquetado puede perder el bit de ejecución
            except Exception:
                pass
        return [str(binp)]

    if lang == "py":
        script = py_script(example_id)
        if not script.exists():
            raise FileNotFoundError(f"Script Python no encontrado: {script}")
        if getattr(sys, "frozen", False):
            return [sys.executable, "--run-py", str(script)]
        return [sys.executable, str(_app_main()), "--run-py", str(script)]

    raise ValueError(f"Lenguaje desconocido: {lang!r}")


def _popen(cmd: list[str]) -> subprocess.Popen:
    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"   # salida Python en vivo (no se pierde al matar)
    kwargs = dict(
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        cwd=str(project_root()),
        env=env,
    )
    if platform_tag() == "windows":
        # grupo propio (para matar al proceso y a sus hijos) + sin ventana: la GUI
        # está congelada con --windowed (sin consola), así que cada ejemplo lanzado
        # haría parpadear una terminal. CREATE_NO_WINDOW deja la consola oculta y
        # los pipes de stdout/stderr siguen funcionando; los hijos del propio
        # ejemplo (06/07) heredan esa consola oculta, así que tampoco parpadean.
        kwargs["creationflags"] = (subprocess.CREATE_NEW_PROCESS_GROUP  # type: ignore[attr-defined]
                                   | subprocess.CREATE_NO_WINDOW)        # type: ignore[attr-defined]
    else:
        kwargs["start_new_session"] = True
    return subprocess.Popen(cmd, **kwargs)


def _kill_tree(proc: subprocess.Popen) -> None:
    try:
        if platform_tag() == "windows":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           capture_output=True)
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def run(example_id: str, lang: str, on_line, timeout_s: float = 20.0,
        expect_hang: bool = False, stop_event: threading.Event | None = None) -> int:
    """Ejecuta el ejemplo. Bloqueante. Devuelve el código de salida (o -1)."""
    try:
        cmd = build_command(example_id, lang)
    except Exception as e:  # noqa: BLE001
        on_line("err", str(e))
        return -1

    on_line("sys", f"$ {' '.join(cmd)}")
    t0 = time.monotonic()
    try:
        proc = _popen(cmd)
    except Exception as e:  # noqa: BLE001
        on_line("err", f"No se pudo lanzar: {e}")
        return -1

    q: "queue.Queue[tuple[str, str] | None]" = queue.Queue()

    def reader(stream, tag):
        try:
            for line in iter(stream.readline, ""):
                q.put((tag, line.rstrip("\n")))
        finally:
            q.put(None)

    threads = [
        threading.Thread(target=reader, args=(proc.stdout, "out"), daemon=True),
        threading.Thread(target=reader, args=(proc.stderr, "err"), daemon=True),
    ]
    for t in threads:
        t.start()

    finished = 0
    killed = False
    while finished < 2:
        try:
            item = q.get(timeout=0.1)
        except queue.Empty:
            item = "TICK"
        if item is None:
            finished += 1
            continue
        if item != "TICK":
            on_line(item[0], item[1])
            continue
        # tick: comprobar parada / timeout
        if stop_event is not None and stop_event.is_set() and proc.poll() is None:
            on_line("sys", "— detenido por el usuario —")
            _kill_tree(proc)
            killed = True
        if (time.monotonic() - t0) > timeout_s and proc.poll() is None:
            if expect_hang:
                on_line("sys", f"— sin terminar tras {timeout_s:.0f}s: "
                               f"BLOQUEO detectado (esperado en este ejemplo) —")
            else:
                on_line("sys", f"— timeout de {timeout_s:.0f}s: proceso terminado —")
            _kill_tree(proc)
            killed = True

    proc.wait()
    code = proc.returncode if not killed else (0 if expect_hang else -1)
    dt = time.monotonic() - t0
    on_line("sys", f"— fin (código {proc.returncode}, {dt:.2f}s) —")
    return code


# --- prueba por línea de comandos: python app/runner.py <id> <cpp|py> ---
if __name__ == "__main__":
    eid = sys.argv[1] if len(sys.argv) > 1 else "01_race"
    lng = sys.argv[2] if len(sys.argv) > 2 else "py"

    timeout, hang = 20.0, False
    try:
        import catalog  # type: ignore
        ex = next((e for e in catalog.load_examples() if e.id == eid), None)
        if ex:
            timeout, hang = ex.timeout_s, ex.expect_hang
    except Exception:  # noqa: BLE001
        pass

    def _print(stream, text):
        prefix = {"out": "", "err": "[err] ", "sys": "\033[2m· "}.get(stream, "")
        suffix = "\033[0m" if stream == "sys" else ""
        print(prefix + text + suffix)

    rc = run(eid, lng, _print, timeout_s=timeout, expect_hang=hang)
    sys.exit(0 if rc == 0 else 1)
