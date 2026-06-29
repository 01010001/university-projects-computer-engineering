#include <pthread.h>
#include <stdio.h>

// Mutex'ler tanımlanıyor
pthread_mutex_t first_mutex = PTHREAD_MUTEX_INITIALIZER;
pthread_mutex_t second_mutex = PTHREAD_MUTEX_INITIALIZER;

/* Thread 1'in çalıştırdığı fonksiyon */
void *do_work_one(void *param) {
    int done = 0;
    while (!done) {
        pthread_mutex_lock(&first_mutex);
        if (pthread_mutex_trylock(&second_mutex) == 0) { // Başarılı oldu
            printf("Thread 1: is yapiliyor...\n");
            pthread_mutex_unlock(&second_mutex);
            pthread_mutex_unlock(&first_mutex);
            done = 1;
        } else {
            pthread_mutex_unlock(&first_mutex); // Serbest bırak
        }
    }
    pthread_exit(0);
}

/* Thread 2'nin çalıştırdığı fonksiyon */
void *do_work_two(void *param) {
    int done = 0;
    while (!done) {
        pthread_mutex_lock(&second_mutex);
        if (pthread_mutex_trylock(&first_mutex) == 0) { // Başarılı oldu
            printf("Thread 2: is yapiliyor...\n");
            pthread_mutex_unlock(&first_mutex);
            pthread_mutex_unlock(&second_mutex);
            done = 1;
        } else {
            pthread_mutex_unlock(&second_mutex); // Serbest bırak
        }
    }
    pthread_exit(0);
}

int main() {
    pthread_t thread1, thread2;

    // Thread'ler oluşturuluyor
    pthread_create(&thread1, NULL, do_work_one, NULL);
    pthread_create(&thread2, NULL, do_work_two, NULL);

    // Thread'lerin bitmesi bekleniyor
    pthread_join(thread1, NULL);
    pthread_join(thread2, NULL);

    printf("islem tamamlandi.\n");
    return 0;
}