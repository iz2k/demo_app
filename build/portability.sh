#!/usr/bin/env bash
# Demuestra que los ejemplos C++ son independientes de OS y arquitectura:
# compila el MISMO fuente para varios {OS x arch} y lo ejecuta.
#
#   macOS arm64    -> nativo (este Mac)
#   macOS x86_64   -> clang -arch x86_64, se ejecuta bajo Rosetta
#   Linux arm64    -> Docker (nativo en Apple Silicon)
#   Linux x86_64   -> Docker linux/amd64 (qemu, lento)  [opcional: SKIP_AMD64=1 para saltarlo]
#
# Las fuentes se pasan al contenedor por stdin (tar) para NO usar el bind-mount
# de Docker sobre OneDrive (I/O lentísima). Los binarios se guardan en
# dist/portability/<target>/.
set -u
cd "$(dirname "$0")/.."
PY="${TECNUN_PY:-/opt/anaconda3/bin/python3}"
IDS="01_race 02_mutex 03_deadlock 04_critical_section 05_producer_consumer 06_shared_memory 07_pipes"

mac_target() {  # $1 = arch (arm64|x86_64)
  local arch="$1" T="dist/portability/macos-$1" ok=0
  mkdir -p "$T"
  for d in examples/*/; do id=$(basename "$d")
    clang++ -std=c++17 -O0 -pthread -arch "$arch" "$d/main.cpp" -o "$T/$id" 2>/dev/null && ok=$((ok+1))
  done
  echo "### macOS $arch  ($ok/7 compilados, $(file "$T/01_race" | grep -o "$arch" | head -1))"
  for id in $IDS; do printf "  %-22s " "$id"; "$PY" build/run_bin.py "$T/$id" 6; done
}

linux_target() {  # $1 = docker platform (linux/arm64|linux/amd64), $2 = label
  local plat="$1" label="$2" T="dist/portability/$2"
  mkdir -p "$T"
  tar --no-xattrs -C examples -cf - . 2>/dev/null | docker run -i --rm --platform "$plat" gcc:13 bash -c '
    mkdir -p /w && tar -C /w -xf - 2>/dev/null && cd /w; ok=0
    for d in */; do id=${d%/}; g++ -std=c++17 -O0 -pthread "$d/main.cpp" -lrt -o "/o_$id" 2>/dev/null && ok=$((ok+1)); done
    echo "### '"$label"'  ($ok/7 compilados, $(uname -m))" >&2
    for id in '"$IDS"'; do
      out=$(timeout 6 "/o_$id" 2>/dev/null); rc=$?
      [ $rc -eq 124 ] && st="hang" || st="ok  "
      printf "  %-22s %s | %s\n" "$id" "$st" "$(echo "$out" | tail -1)" >&2
    done
    tar -C / -cf - $(for id in '"$IDS"'; do echo o_$id; done) 2>/dev/null
  ' | tar -C "$T" -xf - --transform "s/^o_//" 2>/dev/null
}

echo "========= MATRIZ DE PORTABILIDAD (mismo fuente C++) ========="
mac_target arm64
mac_target x86_64
if command -v docker >/dev/null && docker system info >/dev/null 2>&1; then
  linux_target linux/arm64 linux-arm64
  [ "${SKIP_AMD64:-0}" = "1" ] || linux_target linux/amd64 linux-x86_64
else
  echo "### Linux: Docker no disponible (arranca Docker Desktop para estos targets)"
fi
echo "============================================================"
echo "Binarios en dist/portability/<target>/  ·  Linux x86_64 tambien se puede hacer en WSL."
