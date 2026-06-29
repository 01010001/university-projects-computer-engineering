#include <stdio.h>
#include <conio.h>

int main(){

    int g = 1;
    
    do{
        printf("%d\n", &g);
        g++;
    }while (g<10);


    return 0;
}