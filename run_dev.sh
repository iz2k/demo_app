#!/usr/bin/env bash
# Lanza la app en modo desarrollo (compila los C++ y abre la GUI).
set -e
cd "$(dirname "$0")"
PY="${TECNUN_PY:-/opt/anaconda3/bin/python3}"
echo "Compilando ejemplos C++..."
"$PY" build/build_examples.py
echo "Renderizando diagramas (SVG -> PNG)..."
"$PY" build/render_diagrams.py
echo "Lanzando la GUI..."
"$PY" app/main.py
