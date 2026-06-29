#include <stdio.h>

int main(){

    int T1 = 1;
    int T2 = 2;
    int i, j;

    for (i = 1; i <= 5; i = i + 3)
    {
        for (j = 3; j >= -1; j = j - 3)
        {
            T1 = T1 + i + j;
        }
        
        T2 = T2 + T1 + i + j;

    }

    printf("%d \n%d", T1, T2);
}