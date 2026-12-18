/* Windowless Chrome native-messaging launcher.

   Chrome starts this exe. A .cmd host opens a console for every message.
   This process has no console. It reads edp-host.command.txt (UTF-16 LE)
   beside itself and runs that command with the Chrome pipes attached.
*/
#define WIN32_LEAN_AND_MEAN
#include <windows.h>

static int load_command(const wchar_t *dir, wchar_t *cmd, int cap) {
    wchar_t path[MAX_PATH];
    HANDLE file;
    BYTE raw[32768];
    DWORD n = 0;
    int wide;

    lstrcpyW(path, dir);
    if (lstrlenW(path) + 24 >= MAX_PATH) return 0;
    lstrcatW(path, L"\\edp-host.command.txt");
    file = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ, NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (file == INVALID_HANDLE_VALUE) return 0;
    if (!ReadFile(file, raw, sizeof(raw) - 4, &n, NULL)) {
        CloseHandle(file);
        return 0;
    }
    CloseHandle(file);
    raw[n] = 0;
    raw[n + 1] = 0;
    raw[n + 2] = 0;
    raw[n + 3] = 0;
    if (n >= 2 && raw[0] == 0xFF && raw[1] == 0xFE) {
        lstrcpynW(cmd, (wchar_t *)(raw + 2), cap);
    } else {
        wide = MultiByteToWideChar(CP_UTF8, 0, (char *)raw, (int)n, cmd, cap - 1);
        if (wide <= 0) return 0;
        cmd[wide] = 0;
    }
    while (cmd[0] == L' ' || cmd[0] == L'\r' || cmd[0] == L'\n') {
        MoveMemory(cmd, cmd + 1, (lstrlenW(cmd) + 1) * sizeof(wchar_t));
    }
    wide = lstrlenW(cmd);
    while (wide > 0 && (cmd[wide - 1] == L'\r' || cmd[wide - 1] == L'\n' || cmd[wide - 1] == L' ')) {
        cmd[--wide] = 0;
    }
    return cmd[0] != 0;
}

int WINAPI WinMain(HINSTANCE instance, HINSTANCE prev, LPSTR cmdline, int show) {
    wchar_t self[MAX_PATH];
    wchar_t *slash;
    wchar_t cmd[32768];
    STARTUPINFOW si;
    PROCESS_INFORMATION pi;
    DWORD code = 1;
    (void)instance;
    (void)prev;
    (void)cmdline;
    (void)show;

    if (!GetModuleFileNameW(NULL, self, MAX_PATH)) return 1;
    slash = wcsrchr(self, L'\\');
    if (!slash) return 1;
    *slash = 0;
    if (!load_command(self, cmd, 32768)) return 1;

    ZeroMemory(&si, sizeof(si));
    si.cb = sizeof(si);
    si.dwFlags = STARTF_USESTDHANDLES | STARTF_USESHOWWINDOW;
    si.wShowWindow = SW_HIDE;
    si.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
    si.hStdOutput = GetStdHandle(STD_OUTPUT_HANDLE);
    si.hStdError = GetStdHandle(STD_ERROR_HANDLE);
    ZeroMemory(&pi, sizeof(pi));
    if (!CreateProcessW(NULL, cmd, NULL, NULL, TRUE,
                        CREATE_NO_WINDOW | CREATE_UNICODE_ENVIRONMENT,
                        NULL, self, &si, &pi)) {
        return 1;
    }
    WaitForSingleObject(pi.hProcess, INFINITE);
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return (int)code;
}
