// Productor-consumidor (buffer acotado con mutex + variable de condición)
// Un productor mete items en un buffer de capacidad limitada; dos consumidores
// los sacan. El productor espera si está lleno; el consumidor, si está vacío.
#include <iostream>
#include <thread>
#include <mutex>
#include <condition_variable>
#include <queue>
#include <chrono>

std::mutex m;
std::condition_variable cv;          // una CV: "el buffer ha cambiado"
std::queue<int> buf;
const size_t CAP = 5;
const int TOTAL = 15;
int produced = 0, consumed = 0;

void producer() {
    for (int i = 1; i <= TOTAL; ++i) {
        std::unique_lock<std::mutex> lock(m);
        cv.wait(lock, [] { return buf.size() < CAP; });      // espera si lleno
        buf.push(i); ++produced;
        std::cout << "produce " << i << "  (buffer=" << buf.size() << ")\n";
        lock.unlock();
        cv.notify_all();
        std::this_thread::sleep_for(std::chrono::milliseconds(30));
    }
}

void consumer(int id) {
    while (true) {
        std::unique_lock<std::mutex> lock(m);
        cv.wait(lock, [] { return !buf.empty() || consumed >= TOTAL; });
        if (buf.empty() && consumed >= TOTAL) { cv.notify_all(); break; }
        int x = buf.front(); buf.pop(); ++consumed;
        std::cout << "   consumidor " << id << " consume " << x
                  << "  (buffer=" << buf.size() << ")\n";
        lock.unlock();
        cv.notify_all();
        std::this_thread::sleep_for(std::chrono::milliseconds(70));
    }
}

int main() {
    std::cout << std::unitbuf;
    std::cout << "Buffer acotado (CAP=5). 1 productor, 2 consumidores, 15 items.\n\n";
    std::thread p(producer), c1(consumer, 1), c2(consumer, 2);
    p.join(); c1.join(); c2.join();
    std::cout << "\nHecho: producidos " << produced << ", consumidos " << consumed << "\n";
    return 0;
}
