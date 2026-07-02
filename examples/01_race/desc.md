# Condición de carrera

Dos hilos comparten una variable global. Uno la **incrementa** un millón de veces y el otro la **decrementa** otro millón. El resultado *debería* ser **0**… pero casi nunca lo es.

**Por qué falla:** `++valor` no es una operación atómica, son **tres pasos** (leer → sumar → escribir). Si el planificador interrumpe a un hilo entre medias, el otro pisa el valor y **se pierde una actualización**.

**Qué observar:**
- El valor final cambia en cada ejecución y rara vez da 0.
- Es **no determinista**: depende del entrelazado de los hilos.

**Relación con la teoría:** es el problema que motiva toda la **sincronización** (Tema 10.4). La solución —proteger el acceso con un *mutex*— está en el siguiente ejemplo.

> Nota C++ vs Python: en **C++** la carrera surge sola. En **Python**, el **GIL** casi siempre serializa los hilos, así que el ejemplo cede el turno (`time.sleep(0)`) entre leer y escribir para **hacer visible** lo que igualmente *podría* pasar.
