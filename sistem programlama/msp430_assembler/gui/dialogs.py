from tkinter import messagebox
import os

def show_about():
    messagebox.showinfo("Hakkında", "MSP430 Assembler GUI\nVersiyon 1.0\nGeliştirici: Grup 7")

def show_usage():
    usage_text = """
    MSP430 Assembler Nasıl Kullanılır?

    1. Assembly kodunuzu metin kutusuna yazın veya "Dosya > Aç" menüsünden bir dosya seçin.
    2. "Assemble Et" butonuna tıklayarak kodunuzu makine koduna çevirin.
    3. Çıktı, 'output.bin' dosyasına kaydedilir ve sonuç ekranda gösterilir.
    4. "Temizle" butonu ile metin kutusunu temizleyebilirsiniz.
    5. "Dosya > Kaydet" menüsünden assembly kodunuzu kaydedebilirsiniz.
    """
    messagebox.showinfo("Nasıl Kullanılır?", usage_text)

def show_supported_commands():
    commands_text = """
    Desteklenen MSP430 Komutları ve Direktifler:

    Komutlar:
    - MOV.W: Word (16-bit) taşıma işlemi.
    - ADD.W: Word toplama işlemi.
    - SUB.W: Word çıkarma işlemi.
    - CMP.W: Word karşılaştırma işlemi.
    - BIC.W: Word bit temizleme işlemi.
    - BIS.W: Word bit ayarlama işlemi.
    - XOR.W: Word XOR işlemi.
    - CALL: Alt programa çağrı.
    - PUSH.W: Word yığın işlemi.
    - JNE: Eşit değilse atla.
    - JEQ: Eşitse atla.
    - JNC: Taşma yoksa atla.
    - JC: Taşma varsa atla.
    - JMP: Koşulsuz atla.
    - NOP: İşlem yapma.

    Direktifler:
    - .text: Kod bölümü tanımlar
    - .data: Başlatılmış veri bölümü
    - .bss: Başlatılmamış veri bölümü
    - .sect: Özel bölüm tanımlar
    - .usect: Başlatılmamış bölüm için alan ayırır
    - .word: 16-bit veri tanımlar
    - .byte: 8-bit veri tanımlar
    - .string: String tanımlar
    - .set/.equ: Sembol tanımlar
    - .def/.global: Global sembol tanımlar
    - .ref: Harici sembol referansı
    """
    messagebox.showinfo("Desteklenen Komutlar", commands_text)