// Exclusión mutua (mutex)
// El mismo caso que la condición de carrera, pero cada acceso al recurso
// compartido queda protegido por un mutex -> la carrera desaparece.
#include <iostream>
#include <thread>
#include <mutex>

long g_value = 0;
std::mutex m;

void increase(long n) {
    for (long i = 0; i < n; ++i) {
        std::lock_guard<std::mutex> lock(m);   // entra en la seccion critica
        ++g_value;
    }                                          // sale (lock liberado)
}

void decrease(long n) {
    for (long i = 0; i < n; ++i) {
        std::lock_guard<std::mutex> lock(m);
        --g_value;
    }
}

int main() {
    const long N = 1'000'000;
    std::cout << "[C++] Igual que la carrera, pero cada ++/-- protegido por mutex.\n";
    std::thread a(increase, N);
    std::thread b(decrease, N);
    a.join();
    b.join();
    std::cout << "\nValor final (deberia ser 0): " << g_value << "\n";
    std::cout << (g_value == 0
        ? "=> Correcto: el mutex garantiza la exclusion mutua.\n"
        : "=> Inesperado.\n");
    return 0;
}
