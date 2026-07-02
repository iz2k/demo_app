# Productor-consumidor

El problema de sincronización clásico: un **productor** genera datos y los deja en un **buffer** de **capacidad limitada**; uno o varios **consumidores** los retiran. Hay que coordinar dos cosas:

- El productor **espera** si el buffer está **lleno**.
- El consumidor **espera** si el buffer está **vacío**.

**Las herramientas:**
- Un **mutex** protege el buffer (solo uno lo toca a la vez).
- Una **variable de condición** (*condition variable*) permite **dormir** hasta que el estado cambie, en vez de comprobar en bucle (*busy-waiting*). Quien modifica el buffer **avisa** (`notify`).

**Qué observar:**
- El `buffer=N` nunca pasa de la capacidad (5): el productor se frena al llenarse.
- Los dos consumidores se reparten los items.
- El programa **termina** al consumir los 15.

**Relación con la teoría:** Tema 10.4. La variable de condición es la pieza que evita la espera activa; en C++ es `std::condition_variable`, en Python `threading.Condition`.

> En Python, `queue.Queue` ya implementa este patrón listo para usar; aquí lo hacemos a mano para ver el mecanismo.
