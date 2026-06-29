//1'den 20'ye kadar asal sayıları toplayan program

#include <stdio.h>

int main(){

/*
    int asal_sayi = 0;

    for (int i = 1; i < 20; i++)
    {

        for (int j = 2; j < i; j++)
        {
            //printf("%d\n", j);
            if (i % j == 0)
            {
                break;
            }
            else{
                asal_sayi = asal_sayi + i;
                break;
            }
            
        }
        
    }
    printf("%d", asal_sayi);
*/
 
    //bu kod bir zamanlar çalışırdı artık çalışmıyor
    int sayi;
    int asal_flag = 0;
    scanf("%d", &sayi);
    
    for (int j = 0; j < sayi; j++)
    {
        for (int i = 2; i < j; i++)
        {
            if (j % i == 0)
            {
                asal_flag = 1;
            }
        }
        
        if (asal_flag == 1)
        {
            printf("asal degil %d \n", j);
        }
    
    }
    // int sayi;
    // scanf("%d", &sayi);
    
    //     if (sayi % 5 == 0)
    //     {
    //         printf("sayi 5'in kati");
    //     }
        
}
    


