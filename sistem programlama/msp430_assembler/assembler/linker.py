from .sections import text_section, data_section

# Assembly kodundaki label (etiket) adreslerini tutan sözlük
linked_labels = {}

def link():
    # .data section içindeki her öğenin adresini (x) .text section'ın bitiş adresine göre yeniden konumlandır
    # Böylece .data section, .text section'ın hemen ardından bellekte yer alır
    data_section.content = [(x + text_section.pc, y) for x, y in data_section.content]

    # Tüm label adreslerini güncelle: Her label .text section'dan sonra yer alacağı için .text'in pc değeri kadar ötele
    for k in linked_labels:
        linked_labels[k] += text_section.pc

    # .text içeriğini güncelle:
    # Eğer (a, b) çifti bir label ise, b (değer) kısmını .text section'ın pc'si kadar artır.
    # Diğer öğeler olduğu gibi kalır.
    text_section.content = [
        (a, b + text_section.pc) if (a, b) in text_section.labels else (a, b)
        for (a, b) in text_section.content
    ]
