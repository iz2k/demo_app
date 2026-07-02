# Pipes / tuberías (IPC)

El otro gran modelo de IPC (frente a la memoria compartida): **paso de mensajes**. Una **tubería** (*pipe*) es un **flujo de bytes** que el SO mantiene entre dos procesos: lo que uno **escribe** por un extremo, el otro lo **lee** por el otro.

**En la demo:**
- El **padre** lanza un **hijo** y abre una tubería con él.
- C++: `pipe()` + `fork()` (POSIX) o `CreatePipe` + proceso hijo (Windows). El hijo escribe mensajes; el padre los lee.
- Python: usa la **stdin/stdout** del hijo como tubería; el padre envía y el hijo responde.

**Características:**
- **Unidireccional** (un sentido) en su forma básica; para ida y vuelta se usan dos.
- Más **lento** que la memoria compartida (el dato se **copia** del emisor al receptor), pero **más seguro y simple**: cada proceso solo ve su extremo, sin necesidad de sincronizar memoria.
- Es la base de la **tubería del shell**: `ls | grep foo` conecta la salida de `ls` con la entrada de `grep`.

**Memoria compartida vs pipes:**
- Memoria compartida → rápida, pero hay que sincronizar.
- Pipes → copia datos, pero el SO gestiona el flujo (sin carreras).

**Relación con la teoría:** Tema 10.5 (IPC), modelo de paso de mensajes.
