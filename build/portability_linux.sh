#!/usr/bin/env bash
# Compila y ejecuta los 7 ejemplos en el Linux actual (p. ej. WSL).
# Guarda los binarios en dist/portability/linux-<arch>/ (p. ej. linux-x86_64).
set -u
cd "$(dirname "$0")/.."
if ! command -v g++ >/dev/null; then
  echo "Falta g++.  Instálalo con:  sudo apt-get update && sudo apt-get install -y g++"
  exit 1
fi
ARCH=$(uname -m)
T="dist/portability/linux-$ARCH"
mkdir -p "$T"
IDS="01_race 02_mutex 03_deadlock 04_critical_section 05_producer_consumer 06_shared_memory 07_pipes"

ok=0
for d in examples/*/; do
  id=$(basename "$d")
  if g++ -std=c++17 -O0 -pthread "$d/main.cpp" -lrt -o "$T/$id" 2>/dev/null; then
    ok=$((ok+1))
  else
    echo "FALLO al compilar $id"
  fi
done
echo "### Linux $ARCH  ($ok/7 compilados)"
file "$T/01_race" | sed 's/.*: //'
echo "--- ejecutar (03_deadlock se cuelga a propósito -> hang) ---"
for id in $IDS; do
  out=$(timeout 6 "$T/$id" 2>/dev/null); rc=$?
  [ $rc -eq 124 ] && st="hang" || st="ok  "
  printf "  %-22s %s | %s\n" "$id" "$st" "$(echo "$out" | tail -1)"
done
echo "Binarios en $T/"
