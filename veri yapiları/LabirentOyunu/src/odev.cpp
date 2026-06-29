#include <iostream>
#include <cstdio>
#include <stack>
#include <windows.h>

#define YUKSEKLIK 20
#define GENISLIK 50

using namespace std;

typedef enum {//kullanmadım
    ASAGI, SOL, YUKARI, SAG
} Yon;

struct konum{
    int x,y;
};

stack<konum> oyuncuKonumu;
 
FILE* dosyaChar = fopen("text.txt", "r");
char karakter;
char map[YUKSEKLIK][GENISLIK];

void setColor(){
    HANDLE hConsole = GetStdHandle(STD_OUTPUT_HANDLE);
    SetConsoleTextAttribute(hConsole, BACKGROUND_BLUE | BACKGROUND_INTENSITY | 15 | FOREGROUND_RED | FOREGROUND_GREEN | FOREGROUND_BLUE);
}

void mapYazdir(){
    system("cls");
        for (int i = 0; i < YUKSEKLIK; i++)
            {
                for (int x = 0; x < GENISLIK; x++)
                {
                    
                     if (oyuncuKonumu.top().x == x && oyuncuKonumu.top().y == i)
                        {
                            cout << map[i][x];
                            
                        }
                        else if(map[i][x] != '#')
                        {
                            cout << ' ';
                        }else{cout << map[i][x];}
                    
                }                
                cout << endl;
            }
    Sleep(100);
}

bool solKontrol(){
    return map[oyuncuKonumu.top().y][oyuncuKonumu.top().x - 1] == ' ';
}

bool sagKontrol(){
    return map[oyuncuKonumu.top().y][oyuncuKonumu.top().x + 1] == ' ';
}

bool altKontrol(){
    return map[oyuncuKonumu.top().y + 1][oyuncuKonumu.top().x] == ' ' && map[oyuncuKonumu.top().y + 1][oyuncuKonumu.top().x] != 'C';
}

bool ustKontrol(){
    return map[oyuncuKonumu.top().y - 1][oyuncuKonumu.top().x] == ' ' && map[oyuncuKonumu.top().y - 1][oyuncuKonumu.top().x] != 'B';
}

//cikisin sadece alt tarafta olduğun var sayıyoruz
bool cikisKontrol(){
    return map[oyuncuKonumu.top().y + 1][oyuncuKonumu.top().x] == 'C';
}

int main(){
    setColor();

    if (dosyaChar) //dosya var mı
    {
        //cout << "dosya konumu: " << dosyaChar;
        char leastMove;
        int i = 0;
        int x = 0;
        while ((karakter = getc(dosyaChar)) != EOF) //dosyanın başından sonuna
        {
            if (karakter == '\n') //newline kontrolü
            {
                karakter = getc(dosyaChar);
                x = 0;
                i++;
            }
            map[i][x] = karakter;
            x++;
        }

        konum baslangic;
        for (int x = 0; x < GENISLIK; x++)//baslangıç noktası
        {
            if (map[0][x] == ' ')
            {
                map[0][x] = 'B';
                baslangic.y = 0;
                baslangic.x = x;
                break;
            }
        }
        konum cikis;
        for (int x = 0; x < GENISLIK; x++)//bitiş noktası
        {
            if (map[19][x] == ' ')
            {
                map[19][x] = 'C';
                cikis.y = 19;
                cikis.x = x;
                break;
            }
        }

        oyuncuKonumu.push(baslangic);
        if (map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] == 'B' )//başlangıçtaki oyuncuyu alt basamağa yönlendirir.
        {
            konum temp;
            map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 118;
            mapYazdir();
            temp.x = oyuncuKonumu.top().x;
            temp.y = oyuncuKonumu.top().y + 1;
            oyuncuKonumu.push(temp);
            map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 118;
            mapYazdir();
            leastMove = 118;
        }

        while (map[oyuncuKonumu.top().x][oyuncuKonumu.top().y] != 'C')
        {
            if (solKontrol())
            {
                while (solKontrol())// sol taraf boş
                {
                    konum temp;
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 60;
                    if (leastMove != 60)
                    {
                        mapYazdir();
                    }
                    temp.x = oyuncuKonumu.top().x - 1;
                    temp.y = oyuncuKonumu.top().y;
                    oyuncuKonumu.push(temp);
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 60;
                    mapYazdir();
                    leastMove = 60;
                }
            }else if (sagKontrol())
            {
                while (sagKontrol())// sağ taraf boş
                {
                    konum temp;
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 62;
                    if (leastMove != 62)
                    {
                        mapYazdir();
                    }
                    temp.x = oyuncuKonumu.top().x + 1;
                    temp.y = oyuncuKonumu.top().y;
                    oyuncuKonumu.push(temp);
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 62;
                    mapYazdir();
                    leastMove = 62;
                }
            }else if (ustKontrol())
            {
                while (ustKontrol())//üst taraf
                {
                    konum temp;
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 94;
                    if (leastMove != 94)
                    {
                        mapYazdir();
                    }
                    temp.x = oyuncuKonumu.top().x;
                    temp.y = oyuncuKonumu.top().y - 1;
                    oyuncuKonumu.push(temp);
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 94;
                    mapYazdir();
                    leastMove = 94;
                }
            }else if (cikisKontrol())
            {
                konum temp;
                map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 118;
                mapYazdir();
                    temp.x = oyuncuKonumu.top().x;
                    temp.y = oyuncuKonumu.top().y + 1;
                    oyuncuKonumu.push(temp);
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 118;
                    mapYazdir();
                    leastMove = 118;
                cout <<endl << "cikisa ulasildi" << endl;
                break;
            }
            else if (altKontrol())
            {
                while (altKontrol())// alt taraf boş
                {
                    konum temp;
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 118;
                    if (leastMove != 118)
                    {
                        mapYazdir();
                    }
                    temp.x = oyuncuKonumu.top().x;
                    temp.y = oyuncuKonumu.top().y + 1;
                    oyuncuKonumu.push(temp);
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 118;
                    mapYazdir();
                    leastMove = 118;
                }
            }else//stackden çıkar.
            {
                //cout <<endl << "y:"<<  oyuncuKonumu.top().y << " x:" << oyuncuKonumu.top().x;
                konum currentPosition = oyuncuKonumu.top();
                oyuncuKonumu.pop();
                konum nextPosition = oyuncuKonumu.top();
                //cout <<endl << "y:"<<  oyuncuKonumu.top().y << " x:" << oyuncuKonumu.top().x;
                if (nextPosition.x < currentPosition.x)
                {
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x+1] = 60;
                    
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 60;
                    mapYazdir();
                }
                else if (nextPosition.x > currentPosition.x)//stackten çıkarınca sağa hareket ediyor
                {
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x-1] = 62;
                    
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 62;
                    mapYazdir();
                }else if (nextPosition.y < currentPosition.y)
                {
                    map[oyuncuKonumu.top().y+1][oyuncuKonumu.top().x] = 94;
                    
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 94;
                    mapYazdir();
                }else if (nextPosition.y > currentPosition.y)
                {
                    map[oyuncuKonumu.top().y-1][oyuncuKonumu.top().x] = 118;
                    
                    map[oyuncuKonumu.top().y][oyuncuKonumu.top().x] = 118;
                    mapYazdir();
                }
            }

            //gereksizmiş
            // if (map[oyuncuKonumu.top().y - 1][oyuncuKonumu.top().x] == 'C')
            // {
            //     cout << endl << "cikisa ulasildi" << endl;
            //     break;
            // }
        }
    }

    fclose(dosyaChar);
    cin.get();
    HANDLE hConsole = GetStdHandle(STD_OUTPUT_HANDLE);
    SetConsoleTextAttribute(hConsole, 15);
    return 0;
}