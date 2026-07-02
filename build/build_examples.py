"""Compila todos los ejemplos C++ a  bin/<plataforma>/<id>[.exe].

Uso:  python build/build_examples.py            (compila todos)
      python build/build_examples.py 01_race    (solo uno)

Detecta el compilador (clang++ o g++). En Windows enlaza estático para que el
.exe corra en cualquier PC sin DLLs de MinGW.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


def platform_tag() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "darwin"
    return "linux"


def find_msvc_vcvars() -> str | None:
    """En Windows, localiza vcvars64.bat de Visual Studio vía vswhere (MSVC cl.exe).

    Devuelve la ruta a vcvars64.bat o None. Solo se usa como respaldo cuando no
    hay clang++/g++ en el PATH; no afecta a macOS/Linux.
    """
    if platform_tag() != "windows":
        return None
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    vswhere = Path(pf86) / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if not vswhere.exists():
        return None
    r = subprocess.run([str(vswhere), "-latest", "-products", "*",
                        "-property", "installationPath"],
                       capture_output=True, text=True)
    inst = r.stdout.strip().splitlines()[0].strip() if r.stdout.strip() else ""
    if not inst:
        return None
    vcvars = Path(inst) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
    return str(vcvars) if vcvars.exists() else None


def find_compiler() -> tuple[str, str]:
    """Devuelve (kind, tool): kind in {"gnu", "msvc"}.

    Preferimos clang++/g++ (GNU). En Windows, si no hay ninguno, usamos MSVC
    (cl.exe vía vcvars64.bat) — así no hace falta instalar MinGW si ya hay
    Visual Studio. La rama GNU es la única que se usa en macOS/Linux.
    """
    for c in ("clang++", "g++"):
        if shutil.which(c):
            return ("gnu", c)
    vcvars = find_msvc_vcvars()
    if vcvars:
        return ("msvc", vcvars)
    sys.exit("ERROR: no se encontró clang++/g++ ni MSVC (Visual Studio) en este equipo.")


def compile_one(cpp: Path, compiler: tuple[str, str], outdir: Path) -> bool:
    kind, tool = compiler
    eid = cpp.parent.name
    suffix = ".exe" if platform_tag() == "windows" else ""
    out = outdir / (eid + suffix)
    print(f"  · {eid:24} -> {out.name}")

    if kind == "msvc":
        # MSVC: /Od (sin optimizar, como -O0) para que las carreras afloren;
        # /MT enlaza la CRT estática -> el .exe corre sin VC++ redistributable.
        obj = outdir / (eid + ".obj")
        inner = (f'call "{tool}" >nul 2>&1 && '
                 f'cl /nologo /std:c++17 /EHsc /Od /MT '
                 f'"{cpp}" /Fe:"{out}" /Fo:"{obj}"')
        r = subprocess.run(inner, capture_output=True, text=True, shell=True)
        if r.returncode != 0:
            print(f"    ✗ ERROR:\n{r.stdout}\n{r.stderr}")
            return False
        return True

    # GNU (clang++/g++)
    # -O0: sin optimizar, para que los bucles NO se colapsen y las carreras afloren
    cmd = [tool, "-std=c++17", "-O0", str(cpp), "-o", str(out)]
    if platform_tag() == "windows":
        cmd += ["-static", "-static-libgcc", "-static-libstdc++"]
    else:
        cmd += ["-pthread"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"    ✗ ERROR:\n{r.stderr}")
        return False
    return True


def main() -> int:
    compiler = find_compiler()
    outdir = ROOT / "bin" / platform_tag()
    outdir.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else None

    cpps = sorted(EXAMPLES.glob("*/main.cpp"))
    if only:
        cpps = [c for c in cpps if c.parent.name == only]
    if not cpps:
        sys.exit(f"No hay ejemplos C++ que compilar (filtro: {only}).")

    kind, tool = compiler
    shown = "MSVC (cl.exe)" if kind == "msvc" else tool
    print(f"Compilador: {shown} · plataforma: {platform_tag()} · salida: {outdir}")
    ok = sum(compile_one(c, compiler, outdir) for c in cpps)
    print(f"\n{ok}/{len(cpps)} compilados correctamente.")
    return 0 if ok == len(cpps) else 1


if __name__ == "__main__":
    raise SystemExit(main())
