import random

BLANK = ' '
AI = 'X'
INSAN = 'O'

EGITIM = 10000
EGITIM_EPSILONU = 0.4

ZAFER_ODULU = 10
KAYBIN_BEDELİ = -10
BERABERLIGIN_SONUCU = 0


class oynuncu_Insan:
    def Oyunu_Goster(self, oyun):
        print('|'.join(oyun[0:3]))
        print('|'.join(oyun[3:6]))
        print('|'.join(oyun[6:9]))

    def odul(self, value, oyun):
        pass

    def Hamle_Yap(self, oyun):
        while True:
            try:
                self.Oyunu_Goster(oyun)
                Hamle = int(input("Hangi hamleyi yapacaksin (1-9 arasinda secin lutfen): "))
                if not (Hamle - 1 in range(9)):
                    raise ValueError
                if oyun[Hamle - 1] != ' ':
                    raise ValueError
            except ValueError:
                print("Gecersiz hamledir.Baska bir hamle girin lutfen\n")
            else:
                return Hamle - 1


class Oyuncu_AI:
    def __init__(self, epsilon=0.4, alpha=0.3, gamma=0.9, defaultQ=1):
        self.EPSILON = epsilon
        self.ALPHA = alpha
        self.GAMMA = gamma
        self.defaultQ = defaultQ

        self.q = {}  # Q(s,a) için q barındırır
        self.Hamle = None
        self.oyun = [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ']

    def Oyunu_Goster(self, oyun):
        print('|'.join(oyun[0:3]))
        print('|'.join(oyun[3:6]))
        print('|'.join(oyun[6:9]))

    def Yapilabilir_Hamleler(self, oyun):
        return [i for i in range(9) if oyun[i] == ' ']

    
    #Oyunun o andaki halini ve hamle yapilabilecek yerleri veririz bu fonksiyona.Verilenlere gore Q degerlerini verir o konumlarin.
    def Q_al(self, oyunun_durumu, hamle_yapilacak_yer):
        if self.q.get((oyunun_durumu, hamle_yapilacak_yer)) is None:
            self.q[(oyunun_durumu, hamle_yapilacak_yer)] = self.defaultQ
        return self.q[(oyunun_durumu, hamle_yapilacak_yer)]

    def Hamle_Yap(self, oyun):
        self.oyun = tuple(oyun)
        hamle_yapilabilecek_yerler = self.Yapilabilir_Hamleler(oyun)
        
        #Hamle yapabilecek yerler degiskeninden icindeki tum yerlerin teker teker yerlerini  Q degerleri adli degiskene atariz.
        Q_Degerleri = [self.Q_al(self.oyun, hamle_yapilacak_yer) for hamle_yapilacak_yer in hamle_yapilabilecek_yerler]
        
        #Hamle yapilabilecek yerlerin q degerlerini aldiktan sonra bu degerler arasindan maksimunu buluyoruz.Bunun amaci en verimli hamleyi
        #belirlemektir.Q learning algoritmasına göre en verimli hamle tabii ki.
        Maks_Q = max(Q_Degerleri) if Q_Degerleri else 0

        # Rastgele bir hamle yapip yapmayacagimizi belirlemek icin bunu yapiyoruz.random fonksiyonu 0 ile 1 arasinda bir deger dondurur.
        #Bunu kullanarak EPSILON degeriyle yuzde kac oranda rastgele hamle yapacagini ayarlayabiliyoruz.EPSILON=0.2 demek %20 ihtimalle
        #rastgele hamle yapmasini istedigimiz anlamina gelir
        if random.random() < self.EPSILON:
            En_iyi_hamle = random.choice(hamle_yapilabilecek_yerler)
        else:
            bestActions = [hamle_yapilabilecek_yerler[i] for i in range(len(hamle_yapilabilecek_yerler)) if Q_Degerleri[i] == Maks_Q]
            #Hamle yapilacak yerlerin Q degerlerini Q degerleri degiskenine atilik.Dongude her indekste Q degerleri degiskenindeki
            #degerler ile Maks_ Q nun denk olup olmadıgi kontrol ediliyor.Eger denkse bu en iyi hamle anlamina gelmekte zaten.
            En_iyi_hamle = random.choice(bestActions) if bestActions else random.choice(hamle_yapilabilecek_yerler)
        
        self.Hamle = En_iyi_hamle
        return self.Hamle

    #Sonuca gore odul degiskeni zafer ise 10,kayıp ise -10,berabere ise 0 olarak gelecektir bu fonksiyona.
    #Oyun degiskeni ise oyunun 
    def odul(self, odul, oyun):
        if self.Hamle is not None:
            Q = self.Q_al(self.oyun, self.Hamle)
            future_actions = self.Yapilabilir_Hamleler(oyun)
            if future_actions:  #Lİstenin obş olup olmadığına göre çalışıyor.Doluysa dogru demektir yani.
                QPrime = max([self.Q_al(tuple(oyun), a) for a in future_actions])
            else:
                QPrime = 0
            self.q[(self.oyun, self.Hamle)] = Q + self.ALPHA * (odul + self.GAMMA * QPrime - Q) # Qprime = Qmax


class TicTacToe:
    def __init__(self, oyuncu1, oyuncu2):
        self.oyuncu1 = oyuncu1
        self.oyuncu2 = oyuncu2
        self.hangi_oyuncunun_turu = random.choice([True, False])    #Nesne olusturulurken rastegele belirlenir bu
        self.oyun = [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ']

    #oyun_GG_mi fonsiyonunda oyuncularin sembolleri verilir ve oyun uzerinden incelenir.Yani oyunun durumuna bakılır ve kazanma sartlarini
            #saglayip saglamadigini ve hangi sembolun kazandigini geri donduruyor.
            
            #UNUTMAYIN KI ILK DONDURDUGU SEY OYUNU BITIP BITMEDIGI (TRUE FALSE)  VE KAZANANIN KIM OLDUGUDU!!!!!
    def oyun_GG_mi(self, oyuncularin_sembolleri):      
        #Her iki oyuncuyuda yani HEM X HEM DE O'yu kontrol eder ve kazanan olup olmadigini ve kazanan varsa kimin oldugunu bulur.
        for oyuncunun_sembolu in oyuncularin_sembolleri:    
            # yatayda kazanan olup olmadigini ve bakar ve ustteki dongu sebebiyle her iki oyuncuyada bakar .
            for i in range(3):
                if self.oyun[3 * i + 0] == oyuncunun_sembolu and\
                        self.oyun[3 * i + 1] == oyuncunun_sembolu and\
                        self.oyun[3 * i + 2] == oyuncunun_sembolu:  #\Satir devami oldugunu belirtmek icin kullanilir
                    return True, oyuncunun_sembolu

            # Dikeyde kazanan olup olmadigini kontrol eder
            #Mesela 1 4 7 durumunda ilk sutunda 3 sembolde ayni olursa kazanır .
            for j in range(3):
                if self.oyun[j + 0] == oyuncunun_sembolu and \
                        self.oyun[j + 3] == oyuncunun_sembolu and \
                        self.oyun[j + 6] == oyuncunun_sembolu:  #\Satir devami oldugunu belirtmek icin kullanilir
                    return True, oyuncunun_sembolu

            # Sol ve sag caprazda kazanan olup olmadigini ve kazananin kim oldugunu bulmak icin bu if dongusunu kullaniriz.
            if self.oyun[0] == oyuncunun_sembolu and self.oyun[4] == oyuncunun_sembolu and\
                    self.oyun[8] == oyuncunun_sembolu:
                return True, oyuncunun_sembolu

            if self.oyun[2] == oyuncunun_sembolu and self.oyun[4] == oyuncunun_sembolu and self.oyun[6] == oyuncunun_sembolu:
                return True, oyuncunun_sembolu

        #Ustteki for dongusu sonucunda kazanan belirlenemediyse Oyunda bos bir yerin kalip kalmadigi kontrol edilir ve eger bos yer
        #kalmadiysa oyun berabere demektir.Ustteki durumlarda zaten bir kazana olup olmadigi kontrol edildigi icin zaten 2 ihtimal kalır.
        #Bos yer kaldiysa oyun bitmemis demektir ve bos yer kalmadiysa berabere demektir
        if self.oyun.count(' ') == 0:
            return True, None
        else:
            return False, None

    def play(self):
        while True:
            if self.hangi_oyuncunun_turu:        #self.hangi_oyuncunun_turu = random.choice([True, False]) bu fonksiyonla kimin ilk baslayacagini
                ilk_oyuncu = self.oyuncu1       #belirliyoruz.True gelirse ilk AI sonra insan ////False gelirsede ilk insan Sonra AI olur.
                ikinci_oyuncu = self.oyuncu2
                oyuncularin_sembolleri = (AI, INSAN) # AI==X    VE INSAN==O idir.Sembollerdir bunlar ve en ustte evrensel bicimde tanimlanmistir.
            else:
                ilk_oyuncu = self.oyuncu2
                ikinci_oyuncu = self.oyuncu1
                oyuncularin_sembolleri = (INSAN, AI) # AI==X    VE INSAN==O idir.Sembollerdir bunlar ve en ustte evrensel bicimde tanimlanmistir. 

            OyunBitti, Kazanan = self.oyun_GG_mi(oyuncularin_sembolleri)  #oyun_GG_mi fonksiyonundan oyunun bitip bitmedigini ve Kazanma durumunu geri
            if OyunBitti:                                               #dondururuz ve iki ayrı degiskene atariz bunlari
                if Kazanan == oyuncularin_sembolleri[0]:   
                    ilk_oyuncu.Oyunu_Goster(self.oyun)                  #While True
                    print("\n %s Kazandi " % ilk_oyuncu.__class__.__name__)
                    ilk_oyuncu.odul(ZAFER_ODULU, self.oyun)
                    ikinci_oyuncu.odul(KAYBIN_BEDELİ, self.oyun)
                elif Kazanan == oyuncularin_sembolleri[1]:
                    ilk_oyuncu.Oyunu_Goster(self.oyun)
                    print("\n %s Kazandi " % ikinci_oyuncu.__class__.__name__)
                    ikinci_oyuncu.odul(ZAFER_ODULU, self.oyun)
                    ilk_oyuncu.odul(KAYBIN_BEDELİ, self.oyun)
                else:
                    ilk_oyuncu.Oyunu_Goster(self.oyun)
                    print("\nBerabere")
                    ikinci_oyuncu.odul(BERABERLIGIN_SONUCU, self.oyun)
                    ilk_oyuncu.odul(BERABERLIGIN_SONUCU, self.oyun)
                break

            self.hangi_oyuncunun_turu = not self.hangi_oyuncunun_turu #Bir hamleden sonra diger oyuncuya hakkin gecmesi icin 
            #True durumunda sıra AI da idi .Onun hamlesi yapildiktan sonra siranin Insana gecmesi icin degiskenin degeri False olmali 
            #bu sebeple 'not'ini aldik yani.

            Hamle = ilk_oyuncu.Hamle_Yap(self.oyun)
            self.oyun[Hamle] = oyuncularin_sembolleri[0]   #Oyuncularin sembolu listesinde iki deger vardir ve o turda listenin ilk elemanindaki
                                                #sembol yani oyuncu hamle yapacaltir o sembolle

if __name__ == '__main__':  #Python dosyasi acildiginda olusturulan ozel bir degisken ve atanan otamatik bir degerdir.Modulerlik amactir.
    Oyuncu_AI1 = Oyuncu_AI()    #Clastan nesne tureldi burada.
    Oyuncu_AI_2 = Oyuncu_AI()       #Nesne turetilirken rastgele sekilde ilk kimin baslayacagi belirlenir.
    print("1.AI oyuncusu egitilmektedir.Sabretmenizi diler size iyi gunler dileriz.\n")

    Oyuncu_AI1.EPSILON = EGITIM_EPSILONU
    Oyuncu_AI_2.EPSILON = EGITIM_EPSILONU
    for i in range(EGITIM):
        print(i," defa tekerrur etti ")
        game = TicTacToe(Oyuncu_AI1, Oyuncu_AI_2)
        game.play()
    print('\nEgitim bitmistir.Sabriniz icin tesekkur eder ve iyi gunler dileriz')

    Oyuncu_AI1.EPSILON = 0      #Burada kesfetme oranini sıfıra indiriyoruz.Bunun sebebi artik Oyuncu_AI1 in sadece Q degerlerine gore
                        #yapmasini istememizdir.Cunku egitilmesinin sonuclariyla kapismak ana amac.Kesif orani kendi kendine egitirken
                        #gerekmektedir.
    oynayan_Insan = oynuncu_Insan() #oyuncu_Insan clasinda oynayna_Insan adli bir nesne olusturduk.
    while True:
        game = TicTacToe(Oyuncu_AI1, oynayan_Insan) 
        game.play()
