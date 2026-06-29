//for, while ve do while arasından do while tercih etmezmiş hoca
//for döngüsü basitlik ve kullanım kolaylığından dolayı tercih edilir

#include <stdio.h>
//1-1000 arası sayılardan
//tek olanların toplamı
//çift olanların çarpımı

int main(){

    int i, teklerin_toplami, ciftlerin_carpimi;
    ciftlerin_carpimi = 1;

    for (i = 1; i <= 1000; i++)
    {
        if (i % 2 == 1)
        {
            teklerin_toplami = teklerin_toplami + i;
        }
        else if (i % 2 == 0)
        {
            ciftlerin_carpimi = ciftlerin_carpimi*i;
        }   
    }
    printf("%d\n", teklerin_toplami);
    printf("%d\n", ciftlerin_carpimi);

}