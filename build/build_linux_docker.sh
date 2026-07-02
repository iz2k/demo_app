#!/usr/bin/env bash
# Construye la app Linux completa (GUI, PyInstaller onedir) DENTRO de un contenedor.
# Uso: build/build_linux_docker.sh [linux/arm64|linux/amd64]
# Las fuentes (app + examples) entran por stdin (tar) y el dist sale por stdout,
# para no usar el bind-mount de Docker sobre OneDrive (I/O lentísima).
set -e
cd "$(dirname "$0")/.."
PLAT="${1:-linux/arm64}"
case "$PLAT" in
  linux/arm64) LABEL="linux-arm64" ;;
  linux/amd64) LABEL="linux-x86_64" ;;
  *) echo "plataforma no soportada: $PLAT"; exit 1 ;;
esac
OUT="dist/$LABEL"; mkdir -p "$OUT"
echo "Construyendo app GUI para $PLAT -> $OUT/ (varios minutos: apt+pip+pyinstaller)..."

tar --no-xattrs -cf - app examples | docker run -i --rm --platform "$PLAT" debian:bookworm bash -c '
set -e
export DEBIAN_FRONTEND=noninteractive
echo "[1/4] apt..." >&2
apt-get update -qq >/dev/null
apt-get install -y -qq python3 python3-tk python3-pip g++ binutils file >/dev/null
echo "[2/4] pip..." >&2
pip3 install --break-system-packages -q customtkinter pillow pygments pyinstaller >/dev/null
mkdir -p /b && tar -C /b -xf - && cd /b
echo "[3/4] compilar C++ (bin/linux) + PyInstaller... (arch: $(uname -m))" >&2
mkdir -p bin/linux
for d in examples/*/; do id=$(basename "$d"); g++ -std=c++17 -O0 -pthread "$d/main.cpp" -lrt -o "bin/linux/$id"; done
pyinstaller --noconfirm --windowed --name "Demos Concurrencia" \
  --add-data "examples:examples" --add-data "bin:bin" \
  --collect-all customtkinter app/main.py >/tmp/pyi.log 2>&1 || { echo "PYINSTALLER FALLO" >&2; tail -20 /tmp/pyi.log >&2; exit 1; }
APP="dist/Demos Concurrencia/Demos Concurrencia"
echo "[4/4] verificacion headless en contenedor:" >&2
readelf -h "$APP" | grep -i Machine | sed "s/^/  APP ELF /" >&2
echo -n "  python embebido ejecuta 02_mutex -> " >&2
"$APP" --run-py examples/02_mutex/main.py 2>/dev/null | tail -1 >&2
# sacar el dist por stdout (solo el binario tar; los mensajes van a stderr)
tar -C dist -cf - "Demos Concurrencia"
' | tar -C "$OUT" -xf -
echo "Hecho. App Linux en $OUT/Demos Concurrencia/  (necesita un escritorio Linux con X para la GUI)"
