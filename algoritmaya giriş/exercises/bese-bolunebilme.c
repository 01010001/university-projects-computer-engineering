#include <stdio.h>
#include <conio.h>

int main(){

int i = 1;
int besolan, besolmayan =0;

while(i<=100){
if(i % 5 == 0){
    besolan = besolan + i;
}
else{
    besolmayan = besolmayan + i;
}
i++;
}
printf("%d\n%d", besolan, besolmayan);

}