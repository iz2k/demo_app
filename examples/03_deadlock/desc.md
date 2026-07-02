# Interbloqueo (deadlock)

Dos hilos necesitan **dos cerrojos**, pero los piden en **orden opuesto**:
- `task1`: coge **m1**, luego pide **m2**.
- `task2`: coge **m2**, luego pide **m1**.

Si cada uno consigue su primer cerrojo a la vez, **se quedan esperando para siempre** el segundo: cada uno tiene lo que el otro necesita. (Una pequeña espera fuerza ese entrelazado para que ocurra siempre.)

**Las 4 condiciones de Coffman** (deben darse todas):
- exclusión mutua · retención y espera · no apropiación · **espera circular**.

**Cómo se evita:** imponer un **orden global** de adquisición (que todos pidan m1 antes que m2) rompe la espera circular.

**En la demo:** el programa **no termina**. La app detecta el cuelgue con un *watchdog* (timeout) y lo corta, mostrando "BLOQUEO detectado" — que es justo el comportamiento esperado.

**Relación con la teoría:** Tema 10.4, sección de interbloqueos.
