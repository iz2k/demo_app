// Sección crítica (la consola como recurso compartido)
// Si varios hilos escriben en la consola SIN protección, sus mensajes se
// entremezclan. Un mutex hace que cada línea salga entera.
#include <iostream>
#include <thread>
#include <mutex>
#include <vector>
#include <chrono>

std::mutex io_mutex;
const int N = 6;

void worker_unsafe(int id) {
    // El mensaje sale en 3 trozos; entre medias puede colarse otro hilo.
    std::cout << "[hilo ";
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
    std::cout << id;
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
    std::cout << "] esto deberia ir junto\n";
}

void worker_safe(int id) {
    std::lock_guard<std::mutex> lock(io_mutex);     // seccion critica: la consola
    std::cout << "[hilo ";
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
    std::cout << id;
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
    std::cout << "] esto deberia ir junto\n";
}

int main() {
    std::cout << std::unitbuf;
    std::cout << "=== SIN proteger la consola (los mensajes se entremezclan) ===\n";
    {
        std::vector<std::thread> v;
        for (int i = 0; i < N; ++i) v.emplace_back(worker_unsafe, i);
        for (auto &t : v) t.join();
    }
    std::cout << "\n=== CON mutex (cada linea sale entera) ===\n";
    {
        std::vector<std::thread> v;
        for (int i = 0; i < N; ++i) v.emplace_back(worker_safe, i);
        for (auto &t : v) t.join();
    }
    return 0;
}
