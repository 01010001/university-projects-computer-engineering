#include <stdio.h>
#include <conio.h>

int main(){

    float a,b;
    char ch;
    
    do{
        printf("dort islemden birisini gir");
        ch = getche();


    }while (ch != '+' && ch != '?' && ch != '/' && ch != '-');

    printf("ilk sayiyi gir");
    scanf("%d", &a);
    
    printf("ikinci sayiyi gir");
    scanf("%d", &b);


    switch (ch)
    {
    case '+':
        printf("%d", a + b);
        break;
    case '-':
        printf("%d", a - b);
        break;
    case '/':
        
    if (ch == '/' && b == 0)
    {
        printf("sonsuz");
    }
    else{
    printf("%f", a / b);
    }
        break;
    case '*':
        printf("%d", a * b);
        break;
    
    default:
        break;
    }


    return 0;
}