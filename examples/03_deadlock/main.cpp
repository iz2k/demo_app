// Interbloqueo (deadlock)
// Dos hilos adquieren DOS cerrojos en ORDEN OPUESTO. Si cada uno consigue su
// primer cerrojo a la vez, ambos esperan para siempre el segundo.
#include <iostream>
#include <thread>
#include <mutex>
#include <chrono>

std::mutex m1, m2;

void task1() {
    std::lock_guard<std::mutex> a(m1);                 // coge m1
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "task1: tengo m1, pido m2...\n";
    std::lock_guard<std::mutex> b(m2);                 // espera m2 (lo tiene task2)
    std::cout << "Tarea 1 completada\n";
}

void task2() {
    std::lock_guard<std::mutex> b(m2);                 // coge m2
    std::this_thread::sleep_for(std::chrono::milliseconds(50));
    std::cout << "task2: tengo m2, pido m1...\n";
    std::lock_guard<std::mutex> a(m1);                 // espera m1 (lo tiene task1)
    std::cout << "Tarea 2 completada\n";
}

int main() {
    std::cout << std::unitbuf;   // salida sin buffer: se ve en vivo (no se pierde al cortar)
    std::cout << "[C++] task1 coge m1->m2 ; task2 coge m2->m1 (orden opuesto).\n";
    std::thread t1(task1);
    std::thread t2(task2);
    t1.join();
    t2.join();
    std::cout << "(si lees esto, esta vez no hubo deadlock)\n";
    return 0;
}
