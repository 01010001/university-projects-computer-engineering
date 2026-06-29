#include <stdio.h>

int main()
{
    int a, b;
    printf("en: ");
    scanf("%d", &a);
    printf("boy: ");
    scanf("%d", &b);

    for (int i = 0; i <= a; i++)
    {
        printf("*");
    }
    printf("\n");
    for (int i = 0; i < b -2; i++)
    {
        printf("*");
        for (int j = 0; j < a - 1; j++)
        {
            printf(" ");
        }
        printf("*\n");
    }
    for (int i = 0; i <= a; i++)
    {
        printf("*");
    }

    printf("\n \n");

    // farklı çözüm
    for (int i = 0; i <= b; i++)
    {
        if (i == 0 || i == b)
        {
            for (int l = 0; l <= a; l++)
            {
                printf("*");
            }
            printf("\n");
        }
        else
        {
          
            printf("*");
            for (int j = 0; j < a - 1; j++)
            {
                printf(" ");
            }
            printf("*\n");
            
        }
        
        
    }
    

    return 0;
}
