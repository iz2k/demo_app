# Exclusión mutua (mutex)

La solución a la condición de carrera: un **mutex** (*mutual exclusion*) garantiza que **solo un hilo a la vez** entre en la **sección crítica** (el acceso al recurso compartido).

**Cómo funciona:**
- Antes de tocar el recurso, el hilo **adquiere** el cerrojo (`lock`).
- Al terminar, lo **libera** (`unlock`).
- Si otro hilo lo tiene, el que llega **espera**.

En C++ se usa `std::lock_guard` (adquiere al entrar, libera al salir del bloque); en Python, `with lock:`. En ambos el resultado es **siempre 0**, sin importar el entrelazado.

**El precio:** los hilos se **serializan** en la sección crítica, así que conviene que esa sección sea **lo más corta posible**.

**Relación con la teoría:** mutex y semáforo (Tema 10.4) son los mecanismos básicos de sincronización; el mutex es el caso de "uno dentro a la vez".
