# Memoria compartida (IPC)

Hasta ahora compartíamos datos entre **hilos** del mismo proceso. Aquí damos el salto a **procesos distintos**, que por defecto **no** comparten memoria: cada uno tiene su espacio de direcciones.

La **memoria compartida** es el mecanismo de IPC más **rápido**: el SO mapea una **misma región física** en ambos procesos. Escribir en ella es escribir en RAM (sin copias, sin paso de mensajes).

**En la demo:**
1. El **padre** crea una región con nombre y lanza un **hijo**.
2. El **hijo** abre la **misma** región y escribe un mensaje.
3. El **padre** lo lee. Una **bandera** (`ready`) sincroniza: el padre espera a que el hijo avise.

**Detrás:**
- C++: `shm_open` + `mmap` (POSIX) / `CreateFileMapping` + `MapViewOfFile` (Windows).
- Python: `multiprocessing.shared_memory`.

**Cuidado:** al ser memoria cruda compartida, hay que **sincronizar** los accesos (aquí, la bandera). Sin ello, vuelven las condiciones de carrera, pero ahora entre procesos.

**Relación con la teoría:** Tema 10.5 (IPC). Memoria compartida vs paso de mensajes (pipes) son los dos grandes modelos.
