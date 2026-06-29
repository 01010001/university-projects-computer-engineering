#include <stdio.h>
#include <conio.h>

int main(){

int fak;
int faktor = 1;
int i = 1;

scanf("%d", &fak);


while(i<=fak){
faktor = faktor*i;
i++;

}

printf("%d", faktor);

}