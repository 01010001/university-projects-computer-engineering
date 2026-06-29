#include <stdio.h>
#include <conio.h>
#include <time.h>
#include <stdlib.h>

int main(){
    
    int i , random;
    srand(time(NULL));
    char rastgele;
    rastgele = 65+(rand()%26);
    printf("%d", rastgele);


}