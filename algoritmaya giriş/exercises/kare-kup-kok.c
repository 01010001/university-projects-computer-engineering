#include <stdio.h>
#include <math.h>

int main(){

    int kullanici_girdisi_1;
    scanf("%d", &kullanici_girdisi_1);
    printf("karesi %f \n", pow(kullanici_girdisi_1, 2));
    printf("kupu %f \n", pow(kullanici_girdisi_1, 3));
    printf("karekok %f \n", sqrt(kullanici_girdisi_1));
}