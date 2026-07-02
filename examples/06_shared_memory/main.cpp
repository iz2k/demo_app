// Memoria compartida (IPC): dos PROCESOS comparten una región de memoria.
// El padre crea la región, lanza un hijo, el hijo escribe en ella y el padre
// lee lo que el hijo escribió. POSIX (mmap) y Windows (CreateFileMapping).
#include <iostream>
#include <cstring>

struct Shared {
    int ready;        // bandera: el hijo ya escribió
    char msg[256];
};

#ifdef _WIN32
// ----------------------------- Windows -----------------------------
#include <windows.h>
#include <string>

static const char *NAME = "Local\\DemoSharedMemAC";

int child_main() {
    HANDLE h = OpenFileMappingA(FILE_MAP_ALL_ACCESS, FALSE, NAME);
    if (!h) { std::cerr << "hijo: no pudo abrir la memoria\n"; return 1; }
    Shared *s = (Shared *)MapViewOfFile(h, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shared));
    std::strcpy(s->msg, "Hola padre, soy el hijo: escribo en la memoria compartida.");
    s->ready = 1;
    UnmapViewOfFile(s); CloseHandle(h);
    return 0;
}

int main(int argc, char **argv) {
    if (argc > 1 && std::strcmp(argv[1], "--child") == 0) return child_main();
    std::cout << std::unitbuf;
    HANDLE h = CreateFileMappingA(INVALID_HANDLE_VALUE, NULL, PAGE_READWRITE,
                                  0, sizeof(Shared), NAME);
    Shared *s = (Shared *)MapViewOfFile(h, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(Shared));
    s->ready = 0; s->msg[0] = 0;
    std::cout << "[padre] memoria compartida creada; lanzo al hijo...\n";

    char path[MAX_PATH]; GetModuleFileNameA(NULL, path, MAX_PATH);
    std::string cmd = std::string("\"") + path + "\" --child";
    STARTUPINFOA si{}; si.cb = sizeof(si); PROCESS_INFORMATION pi{};
    CreateProcessA(NULL, (LPSTR)cmd.c_str(), NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi);

    while (!s->ready) Sleep(10);
    std::cout << "[padre] el hijo escribio: " << s->msg << "\n";
    WaitForSingleObject(pi.hProcess, INFINITE);
    CloseHandle(pi.hProcess); CloseHandle(pi.hThread);
    UnmapViewOfFile(s); CloseHandle(h);
    return 0;
}

#else
// ----------------------------- POSIX (macOS/Linux) -----------------------------
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
#include <fcntl.h>

int main() {
    std::cout << std::unitbuf;
    const char *NAME = "/demo_shm_ac";
    shm_unlink(NAME);                                   // por si quedó de antes
    int fd = shm_open(NAME, O_CREAT | O_RDWR, 0600);
    if (fd < 0) { std::cerr << "no se pudo crear la memoria\n"; return 1; }
    ftruncate(fd, sizeof(Shared));
    Shared *s = (Shared *)mmap(nullptr, sizeof(Shared), PROT_READ | PROT_WRITE,
                               MAP_SHARED, fd, 0);
    s->ready = 0; s->msg[0] = 0;
    std::cout << "[padre] memoria compartida creada; hago fork()...\n";

    pid_t pid = fork();
    if (pid == 0) {                                     // ---- hijo ----
        std::strcpy(s->msg, "Hola padre, soy el hijo: escribo en la memoria compartida.");
        s->ready = 1;                                   // avisa al final
        _exit(0);
    }
    while (!s->ready) usleep(10000);                    // ---- padre espera ----
    std::cout << "[padre] el hijo escribio: " << s->msg << "\n";
    waitpid(pid, nullptr, 0);
    munmap(s, sizeof(Shared)); close(fd); shm_unlink(NAME);
    return 0;
}
#endif
