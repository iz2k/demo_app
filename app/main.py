"""Punto de entrada de la app de demos de concurrencia/IPC.

Doble función:
  - Si se invoca con  --run-py <script>  ejecuta ese ejemplo Python y sale
    (patrón que permite usar el intérprete embebido al congelar con PyInstaller).
  - Si no, lanza la GUI.
"""
import multiprocessing
import sys


def _dispatch_run_py() -> None:
    if "--run-py" in sys.argv:
        i = sys.argv.index("--run-py")
        script = sys.argv[i + 1]
        sys.argv = [script]                 # argv limpio para el ejemplo
        # Ejecutamos el fichero como FUENTE (no con runpy.run_path): cuando la app
        # está congelada (PyInstaller) y el script vive DENTRO del bundle (bajo
        # sys._MEIPASS), runpy.run_path lo intercepta el frozen importer de
        # PyInstaller, que busca un módulo __main__ y falla ("can't find __main__"
        # / PyiFrozenImporter). Leer + exec() del fuente evita los path-hooks y es
        # idéntico en macOS/Linux/Windows.
        with open(script, "r", encoding="utf-8") as fh:
            src = fh.read()
        globs = {"__name__": "__main__", "__file__": script}
        exec(compile(src, script, "exec"), globs)
        raise SystemExit(0)


def main() -> None:
    multiprocessing.freeze_support()
    _dispatch_run_py()
    try:
        from gui import launch          # noqa: PLC0415
    except ImportError:
        from app.gui import launch      # type: ignore  # noqa: PLC0415
    launch()


if __name__ == "__main__":
    main()
