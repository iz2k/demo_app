# Sección crítica

Una **sección crítica** es el trozo de código que toca un **recurso compartido** y que solo puede ejecutar **un hilo a la vez**. Aquí el recurso es la **consola**.

Cada hilo imprime su mensaje en **tres trozos** (`[hilo`, el número, `]…`). Si no se protege, entre trozo y trozo se cuela otro hilo y la salida queda **entremezclada** (`[hilo [hilo 3] …`).

**La demo ejecuta dos fases:**
1. **Sin proteger** → los mensajes se mezclan.
2. **Con mutex/Lock** → cada línea sale entera.

**Idea clave:** no basta con que cada operación sea correcta; mientras un recurso compartido esté "a medias", nadie más debe tocarlo. Eso es la **exclusión mutua** aplicada a un recurso que no es una simple variable.

**Relación con la teoría:** Tema 10.4. Es el mismo principio que el mutex del contador, pero sobre un recurso de **E/S**.
