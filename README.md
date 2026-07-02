# Demos de concurrencia e IPC

App de escritorio para **enseñar en clase** los ejemplos de procesos, sincronización
e IPC del Tema 10, en **C++ y Python**, sin necesidad de compilar en el aula.

Eliges un ejemplo en un combo, ves su **descripción + diagrama**, su **código**
(pestaña C++/Python) y lo **ejecutas** con un botón, viendo la salida en vivo.

## Estructura

```
demos-concurrencia/   (en Teoria/_resources/)
├── app/
│   ├── main.py        # entrada: GUI, y dispatcher --run-py (para correr Python congelado)
│   ├── gui.py         # interfaz (CustomTkinter): 3 filas (combo · desc+diagrama · código+salida)
│   ├── runner.py      # ejecuta cada ejemplo y captura stdout/stderr en vivo (+ watchdog)
│   └── catalog.py     # descubre los ejemplos de examples/
├── examples/
│   └── NN_nombre/
│       ├── meta.json  # id, título, tema, timeout_s, expect_hang
│       ├── desc.md    # descripción (markdown sencillo)
│       ├── diagram.svg
│       ├── main.cpp
│       └── main.py
├── build/
│   └── build_examples.py   # compila los C++ a bin/<plataforma>/
├── bin/<plataforma>/       # binarios C++ (generados; no se versionan)
├── requirements.txt
└── run_dev.sh
```

## Modo desarrollo

```bash
pip install -r requirements.txt          # customtkinter, pillow, pygments, cairosvg, pyinstaller
./run_dev.sh                             # compila los C++ y abre la GUI
# o a mano:
python build/build_examples.py
python app/main.py
```

Requiere un compilador C++ (`clang++` o `g++`) en el PATH para los ejemplos en C++.

## Cómo se ejecuta cada ejemplo

- **C++**: se precompila a `bin/<plataforma>/<id>` y la app lo lanza como proceso.
- **Python**: la app se **relanza a sí misma** con `--run-py <script>`, de modo que usa
  su propio intérprete (también cuando está congelada con PyInstaller). Sin Python instalado.

Salida **sin buffer** (se ve en vivo) y **watchdog**: los ejemplos que se cuelgan a
propósito (deadlock) o no terminan (productor-consumidor) se cortan por `timeout_s`.

## Empaquetar a ejecutable (en cada SO por separado)

PyInstaller **no** compila para otro SO: genera el binario del SO donde se ejecuta.

```bash
# 1) compilar los C++ de ESTE SO
python build/build_examples.py
# 2) renderizar los diagramas a PNG (solo si cambiaron; requiere rsvg-convert)
python build/render_diagrams.py
# 3) congelar la app (incluye binarios C++, ejemplos con sus PNG, y assets de customtkinter)
pyinstaller --noconfirm --windowed --name demos-concurrencia \
  --add-data "examples:examples" \
  --add-data "bin:bin" \
  --collect-all customtkinter \
  app/main.py
```

Resultado en `dist/demos-concurrencia/`. Repetir en Windows para el `.exe`.
No hace falta cairo en ningún momento: los diagramas viajan ya como PNG.
En Windows el separador de `--add-data` es `;` en vez de `:`.

## Añadir un ejemplo

Crea `examples/NN_nombre/` con `meta.json`, `desc.md`, `diagram.svg`, `main.cpp` y
`main.py`. Aparecerá solo en el combo (ordenado por `order`). Recompila los C++.
