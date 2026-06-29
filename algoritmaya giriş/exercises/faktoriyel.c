#include <stdio.h>

// bu kod yıldızlardan kare yapıyor.

int main(){

    int faktor = 1;
    int faktor_sayisi;
    printf("faktoriyel sayisi: ");
    scanf("%d", &faktor_sayisi);

    for (int i = 1; i <= faktor_sayisi; i++)
    {
        for (int i = 1; i <= faktor_sayisi; i++)
        {
            printf("*");
        }
        printf("\n");
        
    }
    
    //printf("%d", faktor);
}