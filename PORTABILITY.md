# Portabilidad: mismo fuente, distinto OS y arquitectura

Demostración de que los ejemplos C++ (mismo `main.cpp`) compilan y se ejecutan en
varias combinaciones de **sistema operativo × arquitectura**. El código Python,
al ser interpretado, corre en cualquiera con un intérprete Python 3.

## Matriz (7 ejemplos cada uno)

| OS | Arquitectura | Cómo se ha hecho | Resultado |
|---|---|---|---|
| **macOS** | arm64 (Apple Silicon) | nativo (`clang++`) | ✅ 7/7 compilan y corren |
| **macOS** | x86_64 | `clang++ -arch x86_64`, ejecutado bajo **Rosetta 2** | ✅ 7/7 |
| **Linux** | arm64 (aarch64) | **Docker** `--platform linux/arm64` (nativo en M-series) | ✅ 7/7 |
| **Linux** | x86_64 | **WSL** (g++) + PyInstaller onefile | ✅ 7/7 + **app completa (GUI onefile)** |
| **Windows** | x86_64 | `g++` (MinGW) + PyInstaller → `.exe` | ✅ 7/7 (app completa) |
| **Windows** | arm64 | nativo (**MSVC `cl`** 14.42 + **Python 3.12 ARM64** + PyInstaller) | ✅ 7/7 + **app completa (GUI nativa)** |
| **Windows** | arm64 | x64 emulado (el `.exe` PyInstaller existente) | ✅ app + 7/7 (GUI, Python y C++ bajo emulación) |

> En todos, el ejemplo **03_deadlock** sale como `hang`: se cuelga **a propósito**
> (espera circular) y lo corta el watchdog/timeout. Es el comportamiento esperado.

Los binarios generados quedan en `dist/portability/<target>/` (macos-arm64,
macos-x86_64, linux-arm64, linux-x86_64, **windows-arm64**). Cada uno es código
máquina **nativo** de su arquitectura — p. ej. `dist/portability/linux-arm64/01_race`
es un ELF AArch64, `dist/portability/linux-x86_64/01_race` un ELF x86-64,
`dist/portability/macos-x86_64/01_race` un Mach-O x86_64, y
`dist/portability/windows-arm64/01_race.exe` un PE **ARM64 (AA64)** —
verificable con `dumpbin /headers <exe> | findstr machine` (dice `AA64`, no `8664`).

## Reproducir (desde el Mac)

```bash
bash build/portability.sh            # macOS arm64 + x86_64 + Linux arm64 + Linux x86_64(qemu)
SKIP_AMD64=1 bash build/portability.sh   # sin el Linux x86_64 emulado (más rápido)
```
Requiere Docker Desktop arrancado para los targets de Linux.

### Windows ARM64 (desde un PC/VM Windows on ARM)

Compilación **nativa** con MSVC (Visual Studio 2022, componente *MSVC v143 — ARM64*),
desde Git Bash o `cmd`:

```bat
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvarsarm64.bat"
for %E in (01_race 02_mutex 03_deadlock 04_critical_section 05_producer_consumer 06_shared_memory 07_pipes) do ^
  cl /nologo /std:c++17 /EHsc /Od examples\%E\main.cpp /Fe:dist\portability\windows-arm64\%E.exe
```

`vcvarsarm64.bat` activa el toolset **nativo** ARM64→ARM64 (`Host arm64 / Target arm64`).
Se usa `/Od` (sin optimización) a propósito: con `/O2` el optimizador colapsa el bucle de
`01_race` en una sola operación y la condición de carrera deja de observarse. El `.exe` x64
empaquetado (`dist/windows-x86_64/`) **también** funciona en Windows ARM, ejecutado bajo la capa de
emulación x64 del SO (GUI, ejemplos Python vía `--run-py` y binarios C++ del bundle).

**App completa (GUI) nativa ARM64.** Con un **Python 3.12 ARM64** (`python.org` para Windows
on ARM) los 7 ejemplos Python corren nativos, y PyInstaller 6.x (bootloader ARM64) genera un
`.exe` **ARM64** que embebe el intérprete ARM64 y los binarios C++ ARM64:

```bat
py -V:3.12-arm64 -m pip install customtkinter pillow pygments pyinstaller
py -V:3.12-arm64 -m PyInstaller --noconfirm --windowed --name demos-concurrencia-arm64 ^
  --add-data "examples;examples" --add-data "bin;bin" --collect-all customtkinter app\main.py
```

Requisitos: en Visual Studio Installer, el componente **«MSVC v143 — VS 2022 C++ ARM64 build
tools»**; y un Python **ARM64** (el `python` por defecto del sistema puede ser x64 emulado —
compruébalo con `python -c "import struct;print(struct.calcsize('P'))"` y la cabecera PE).

## Por qué funciona en todos

- **El estándar de C++** (`<thread>`, `<mutex>`, `<condition_variable>`) es el
  mismo en todas las plataformas: sincronización idéntica en mac/Linux/Windows.
- Lo **específico del SO** (IPC: memoria compartida y pipes) se aísla con
  `#ifdef _WIN32` (Win32 API) vs `#else` (POSIX: `fork`/`mmap`/`pipe`). Un solo
  fichero, dos caminos.
- La **arquitectura** (arm64 vs x86_64) la resuelve el compilador: mismo fuente,
  distinto código máquina. Rosetta (mac), qemu (Docker) y la **emulación x64 de
  Windows on ARM** permiten además ejecutar binarios de otra arquitectura sobre
  esta máquina.
