import os
from .sections import symbols, text_section
from .parser import first_pass

# .include direktiflerini işleyip ilgili dosyaları birleştiren yardımcı fonksiyon
def process_includes(lines, base_dir=None):
    processed_lines = []  # Sonuç olarak döndürülecek işlenmiş satırlar

    for line in lines:
        stripped = line.strip()  # Satırın başındaki ve sonundaki boşlukları temizle

        # Eğer satır .include direktifi ile başlıyorsa
        if stripped.lower().startswith('.include'):
            parts = stripped.split()

            # .include ardından bir dosya adı gelmelidir
            if len(parts) < 2:
                raise ValueError(".include directive requires a filename")

            # Dosya adını tırnaktan temizle
            filename = parts[1].strip('"\'')
            
            # Temel dizin verilmişse ve dosya adı mutlak yol değilse, birleştir
            if base_dir and not os.path.isabs(filename):
                filename = os.path.join(base_dir, filename)
            
            try:
                # Dosyayı oku
                with open(filename, 'r') as f:
                    # Satırları oku, noktalı virgülden sonrasını (yorumları) at ve boş olmayanları al
                    included_lines = [line.split(';')[0].strip() for line in f.readlines()]
                    included_lines = [line for line in included_lines if line]
                    
                    # Rekürsif olarak iç içe .include direktiflerini işle
                    included_lines = process_includes(included_lines, os.path.dirname(filename))
                    
                    # first_pass ile sembolleri belirle (ilk geçiş işlemi)
                    labels, _, symbol_names = first_pass(included_lines)

                    # Yeni bulunan sembolleri global sembol tablosuna ekle (eğer daha önce tanımsız referans olarak geçtiyse)
                    for symbol, value in labels.items():
                        if symbol in symbols and symbols[symbol] == 0 and symbol_names.get(symbol) == 'ref':
                            symbols[symbol] = value
                    
                    # İşlenmiş içeriği ana içeriğe ekle
                    processed_lines.extend(included_lines)

            except FileNotFoundError:
                # Dosya bulunamazsa hata ver
                raise ValueError(f"Included file not found: {filename}")
        else:
            # .include değilse satırı doğrudan ekle
            processed_lines.append(line)

    return processed_lines  # Tüm işlenmiş satırları döndür
