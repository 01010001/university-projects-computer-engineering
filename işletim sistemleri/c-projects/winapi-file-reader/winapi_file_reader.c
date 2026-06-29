#include <windows.h>
#include <stdio.h>
int main() {
HANDLE hFile;
char buffer[100];
DWORD bytesRead;
// Dosyayı aç
hFile = CreateFile("ornek.txt", GENERIC_READ, 0, NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
if (hFile == INVALID_HANDLE_VALUE) {
printf("Dosya açılamadı (hata kodu: %ld)\n", GetLastError());
return 1;
}
// Dosyadan veri oku
if (ReadFile(hFile, buffer, sizeof(buffer) - 1, &bytesRead, NULL)) {

buffer[bytesRead] = '\0'; // String olarak sonlandır
printf("Okunan %ld bayt: %s\n", bytesRead, buffer);
} else {
printf("Okuma başarısız (hata kodu: %ld)\n", GetLastError());
}
// Dosyayı kapat
CloseHandle(hFile);
return 0;

}
