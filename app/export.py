"""Prepara el código fuente de un ejemplo (un solo archivo) con una cabecera de
instrucciones, para que el alumno lo compile/ejecute por su cuenta."""
from __future__ import annotations

CPP_HEADER = """// ---------------------------------------------------------------
// Compilar y ejecutar (C++):
//   Linux/macOS:  g++ -std=c++17 -O0 -pthread {f} -o demo  &&  ./demo
//   Windows:      g++ -std=c++17 -O0 -static -static-libgcc -static-libstdc++ {f} -o demo.exe  &&  demo.exe
//   Nota: -O0 (sin optimizar) es a proposito; con optimizacion las carreras pueden ocultarse.
// ---------------------------------------------------------------

"""

PY_HEADER = """# ---------------------------------------------------------------
# Ejecutar (Python 3):   python3 {f}      (o  python {f}  en Windows)
# Solo biblioteca estandar; sin dependencias externas.
# ---------------------------------------------------------------

"""


def default_filename(example, lang: str) -> str:
    return f"{example.id}.{'cpp' if lang == 'cpp' else 'py'}"


def annotated_source(example, lang: str, filename: str) -> str:
    code = example.code.get(lang, "")
    header = (CPP_HEADER if lang == "cpp" else PY_HEADER).format(f=filename)
    return header + code
