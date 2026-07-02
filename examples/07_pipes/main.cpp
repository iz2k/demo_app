// Pipe (IPC): comunicación por tubería entre dos PROCESOS.
// El hijo escribe mensajes en la tubería; el padre los lee. La tubería es un
// flujo de bytes unidireccional gestionado por el SO.
#include <iostream>
#include <string>
#include <cstring>

#ifdef _WIN32
// ----------------------------- Windows -----------------------------
#include <windows.h>

int child_main(HANDLE hWrite) {
    const char *msgs[] = {"Hola padre", "esto va por la tuberia",
                          "arquitectura de computadores"};
    for (auto m : msgs) {
        std::string line = std::string(m) + "\n";
        DWORD written;
        WriteFile(hWrite, line.c_str(), (DWORD)line.size(), &written, NULL);
    }
    CloseHandle(hWrite);
    return 0;
}

int main(int argc, char **argv) {
    if (argc > 2 && std::strcmp(argv[1], "--child") == 0) {
        HANDLE hWrite = (HANDLE)(uintptr_t)std::stoull(argv[2]);
        return child_main(hWrite);
    }
    std::cout << std::unitbuf;
    SECURITY_ATTRIBUTES sa{}; sa.nLength = sizeof(sa); sa.bInheritHandle = TRUE;
    HANDLE hRead, hWrite;
    if (!CreatePipe(&hRead, &hWrite, &sa, 0)) { std::cerr << "no pipe\n"; return 1; }
    SetHandleInformation(hRead, HANDLE_FLAG_INHERIT, 0);   // el padre no hereda la lectura
    std::cout << "[padre] creo una tuberia y lanzo al hijo...\n";

    char path[MAX_PATH]; GetModuleFileNameA(NULL, path, MAX_PATH);
    std::string cmd = std::string("\"") + path + "\" --child " +
                      std::to_string((uintptr_t)hWrite);
    STARTUPINFOA si{}; si.cb = sizeof(si); PROCESS_INFORMATION pi{};
    CreateProcessA(NULL, (LPSTR)cmd.c_str(), NULL, NULL, TRUE, 0, NULL, NULL, &si, &pi);
    CloseHandle(hWrite);                                   // el padre solo lee

    char buf[256]; DWORD n;
    std::string line;
    while (ReadFile(hRead, buf, sizeof(buf), &n, NULL) && n > 0) {
        for (DWORD i = 0; i < n; ++i) {
            line += buf[i];
            if (buf[i] == '\n') { std::cout << "[padre] recibido: " << line; line.clear(); }
        }
    }
    CloseHandle(hRead);
    WaitForSingleObject(pi.hProcess, INFINITE);
    CloseHandle(pi.hProcess); CloseHandle(pi.hThread);
    std::cout << "[padre] tuberia cerrada.\n";
    return 0;
}

#else
// ----------------------------- POSIX (macOS/Linux) -----------------------------
#include <unistd.h>
#include <sys/wait.h>
#include <cstdio>

int main() {
    std::cout << std::unitbuf;
    int fd[2];
    if (pipe(fd) != 0) { std::cerr << "no pipe\n"; return 1; }
    std::cout << "[padre] creo una tuberia y hago fork()...\n";

    pid_t pid = fork();
    if (pid == 0) {                                    // ---- hijo: escribe ----
        close(fd[0]);
        const char *msgs[] = {"Hola padre", "esto va por la tuberia",
                              "arquitectura de computadores"};
        for (auto m : msgs) {
            std::string line = std::string(m) + "\n";
            ssize_t r = write(fd[1], line.c_str(), line.size());
            (void)r;
        }
        close(fd[1]);
        _exit(0);
    }
    close(fd[1]);                                      // ---- padre: lee ----
    FILE *in = fdopen(fd[0], "r");
    char line[256];
    while (fgets(line, sizeof(line), in))
        std::cout << "[padre] recibido: " << line;
    fclose(in);
    waitpid(pid, nullptr, 0);
    std::cout << "[padre] tuberia cerrada.\n";
    return 0;
}
#endif
