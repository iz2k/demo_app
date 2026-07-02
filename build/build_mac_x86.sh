#!/usr/bin/env bash
# Construye la app de macOS x86_64 (se ejecuta bajo Rosetta en Apple Silicon).
# Usa un entorno conda osx-64 (Python x86_64) porque PyInstaller no cross-compila.
set -e
cd "$(dirname "$0")/.."
ROOT="$PWD"
CONDA=/opt/anaconda3/bin/conda
ENV=demos_x86
PYBIN=/opt/anaconda3/envs/$ENV/bin/python

if [ ! -x "$PYBIN" ]; then
  echo "[1/4] creando entorno osx-64 (Python x86_64)..."
  CONDA_SUBDIR=osx-64 "$CONDA" create -y -n "$ENV" python=3.12
fi
echo "[2/4] instalando dependencias x86_64..."
"$PYBIN" -m pip install -q --upgrade pip
"$PYBIN" -m pip install -q customtkinter pillow pygments pyinstaller
echo "  python arch: $("$PYBIN" -c 'import platform;print(platform.machine())')"
"$PYBIN" -c "import tkinter, customtkinter, PIL, pygments; print('  deps OK')"

echo "[3/4] PyInstaller -> dist/mac-x86_64 ..."
rm -rf "dist/mac-x86_64" build/pyinstaller-x86
"$PYBIN" -m PyInstaller --noconfirm --windowed --name "Demos Concurrencia" \
  --distpath dist/mac-x86_64 --workpath build/pyinstaller-x86 --specpath build/spec-x86 \
  --add-data "$ROOT/examples:examples" --add-data "$ROOT/bin:bin" \
  --collect-all customtkinter app/main.py

echo "[4/4] limpiar onedir + zip..."
rm -rf "dist/mac-x86_64/Demos Concurrencia"
xattr -dr com.apple.quarantine "dist/mac-x86_64/Demos Concurrencia.app" 2>/dev/null || true
ditto -c -k --sequesterRsrc --keepParent \
  "dist/mac-x86_64/Demos Concurrencia.app" "dist/mac-x86_64/Demos Concurrencia (mac-x86_64).zip"
echo "DONE: arch del binario de la app:"
file "dist/mac-x86_64/Demos Concurrencia.app/Contents/MacOS/Demos Concurrencia" | sed 's/.*: //'
