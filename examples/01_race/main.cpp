// Condición de carrera (race condition)
// Dos hilos modifican una variable global compartida SIN protección.
#include <iostream>
#include <thread>

long g_value = 0;            // recurso compartido, sin protección

void increase(long n) { for (long i = 0; i < n; ++i) ++g_value; }
void decrease(long n) { for (long i = 0; i < n; ++i) --g_value; }

int main() {
    const long N = 1'000'000;
    std::cout << "[C++] Dos hilos sobre g_value (sin mutex):\n";
    std::cout << "      hilo A: +1  un millon de veces\n";
    std::cout << "      hilo B: -1  un millon de veces\n";

    std::thread a(increase, N);
    std::thread b(decrease, N);
    a.join();
    b.join();

    std::cout << "\nValor final (deberia ser 0): " << g_value << "\n";
    if (g_value != 0)
        std::cout << "=> Se han PERDIDO actualizaciones: condicion de carrera.\n";
    else
        std::cout << "=> Esta vez salio 0 (suerte); reejecuta y veras que falla.\n";
    return 0;
}
