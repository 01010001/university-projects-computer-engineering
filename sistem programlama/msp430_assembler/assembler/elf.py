import struct
from collections import defaultdict
from .sections import text_section, data_section, bss_section, symbols

class ELFGenerator:
    def __init__(self):
        # ELF sabitleri
        self.ELF_MAGIC = b'\x7fELF'         # ELF dosya işaretçisi
        self.ELF_CLASS_32 = 1               # 32-bit ELF
        self.ELF_DATA_LITTLE = 1            # Little endian
        self.ELF_TYPE_EXEC = 2              # Yürütülebilir dosya
        self.ELF_MACHINE_MSP430 = 0x430     # MSP430 mimarisi (resmî olmayan)
        self.ELF_VERSION = 1

        # ELF bölüm türleri
        self.SHT_NULL = 0
        self.SHT_PROGBITS = 1
        self.SHT_SYMTAB = 2
        self.SHT_STRTAB = 3

        # ELF bölüm bayrakları
        self.SHF_ALLOC = 0x2
        self.SHF_EXECINSTR = 0x4
        self.SHF_WRITE = 0x1

        # ELF sembol bayrakları ve türleri
        self.STB_GLOBAL = 1
        self.STB_LOCAL = 0
        self.STT_FUNC = 2
        self.STT_OBJECT = 1
        self.STT_NOTYPE = 0

    def generate_elf(self, machine_code, all_symbols):
        # .text bölümünü binary olarak paketle
        text_data = self._pack_section_data(text_section.content)
        text_size = len(text_data)
        text_addr = 0x0200  # .text başlangıç adresi

        # .data bölümünü hazırla
        data_data = self._pack_section_data(data_section.content)
        data_size = len(data_data)
        data_addr = text_addr + text_size
        data_offset = 0x0200 + text_size  # Dosya içindeki offset

        # Bölüm isimleri tablosu (şematik)
        shstrtab = b'\x00.text\x00.data\x00.shstrtab\x00.symtab\x00.strtab\x00'

        # Sembol ve string tablolarını oluştur
        symtab, strtab = self._create_symbol_tables(all_symbols)

        # Giriş adresi (başlangıç noktası)
        e_entry = all_symbols.get('_start', text_addr)

        # Program başlıkları (segment tanımı)
        program_headers = [
            {
                'type': 1,  # LOAD segmenti
                'offset': 0x200,
                'vaddr': text_addr,
                'paddr': text_addr,
                'filesz': text_size,
                'memsz': text_size,
                'flags': 0x5,  # Read + Execute
                'align': 0x1
            },
            {
                'type': 1,  # LOAD segmenti
                'offset': data_offset,
                'vaddr': data_addr,
                'paddr': data_addr,
                'filesz': data_size,
                'memsz': data_size,
                'flags': 0x6,  # Read + Write
                'align': 0x1
            }
        ]

        # ELF bölüm başlıkları
        sections = [
            # Null section (ilk bölüm hep boş olur)
            {'name': 0, 'type': self.SHT_NULL, 'flags': 0, 'addr': 0, 
            'offset': 0, 'size': 0, 'link': 0, 'info': 0, 
            'addralign': 0, 'entsize': 0},

            # .text bölümü
            {'name': 1, 'type': self.SHT_PROGBITS, 
            'flags': self.SHF_ALLOC | self.SHF_EXECINSTR,
            'addr': text_addr, 'offset': 0x200, 'size': text_size,
            'link': 0, 'info': 0, 'addralign': 2, 'entsize': 0},

            # .data bölümü
            {'name': 7, 'type': self.SHT_PROGBITS, 
            'flags': self.SHF_ALLOC | self.SHF_WRITE,
            'addr': data_addr, 'offset': data_offset, 'size': data_size,
            'link': 0, 'info': 0, 'addralign': 2, 'entsize': 0},

            # .shstrtab (bölüm isimleri string tablosu)
            {'name': 14, 'type': self.SHT_STRTAB, 'flags': 0,
            'addr': 0, 'offset': 0x300, 'size': len(shstrtab),
            'link': 0, 'info': 0, 'addralign': 1, 'entsize': 0},

            # .symtab (sembol tablosu)
            {'name': 23, 'type': self.SHT_SYMTAB, 'flags': 0,
            'addr': 0, 'offset': 0x400, 'size': len(symtab),
            'link': 4, 'info': 1, 'addralign': 4, 'entsize': 16},

            # .strtab (sembol isimleri için string tablosu)
            {'name': 31, 'type': self.SHT_STRTAB, 'flags': 0,
            'addr': 0, 'offset': 0x500, 'size': len(strtab),
            'link': 0, 'info': 0, 'addralign': 1, 'entsize': 0},
        ]

        # ELF içeriği (bytearray)
        elf = bytearray()

        # ELF başlığı
        elf += self._create_elf_header(e_entry, len(program_headers), len(sections))

        # Program başlıklarını ekle
        for phdr in program_headers:
            elf += self._create_program_header(phdr)

        # .text başlangıcına kadar boşluk bırak
        pad_len = 0x200 - len(elf)
        if pad_len > 0:
            elf += bytes(pad_len)

        # .text bölümü
        elf += text_data

        # .data offsetine kadar boşluk bırak
        pad_len = data_offset - len(elf)
        if pad_len > 0:
            elf += bytes(pad_len)

        # .data bölümü
        elf += data_data

        # .shstrtab offsetine kadar boşluk
        pad_len = 0x300 - len(elf)
        if pad_len > 0:
            elf += bytes(pad_len)

        # .shstrtab ekle
        elf += shstrtab

        # .symtab offsetine kadar boşluk
        pad_len = 0x400 - len(elf)
        if pad_len > 0:
            elf += bytes(pad_len)

        # .symtab ekle
        elf += symtab

        # .strtab offsetine kadar boşluk
        pad_len = 0x500 - len(elf)
        if pad_len > 0:
            elf += bytes(pad_len)

        # .strtab ekle
        elf += strtab

        return bytes(elf)

    # Bölüm içeriğini ikili olarak paketler (.text/.data için)
    def _pack_section_data(self, section_content):
        data = bytearray()
        for pc, value in section_content:
            if isinstance(value, int):
                data += struct.pack('<H', value)  # 16-bit little endian
            else:
                data += value  # String ya da bytearray doğrudan eklenir
        return data

    # Sembol ve string tablolarını oluşturur
    def _create_symbol_tables(self, all_symbols):
        symtab = bytearray()
        strtab = bytearray(b'\x00')  # İlk giriş boş string
        
        # Null sembol (ilk giriş boş olmak zorunda)
        symtab += struct.pack('<IIIBBH', 0, 0, 0, 0, 0, 0)

        # Adreslerine göre sıralı semboller
        sorted_symbols = sorted(all_symbols.items(), key=lambda x: x[1])

        for name, value in sorted_symbols:
            # Sembol ismini ASCII olarak string tablosuna ekle
            name_encoded = name.encode('ascii') + b'\x00'
            strtab += name_encoded
            name_offset = len(strtab) - len(name_encoded)

            # Sembol tipi belirlenir
            if name == '_start':
                st_type = self.STT_FUNC
            elif name in ['.text', '.data', '.bss']:
                st_type = self.STT_NOTYPE
            else:
                st_type = self.STT_OBJECT

            # Sembol tablosuna giriş eklenir
            symtab += struct.pack('<IIIBBH', 
                name_offset,                 # st_name (string tablosundaki offset)
                value,                       # st_value (adres)
                0,                           # st_size
                self.STB_GLOBAL if name.isupper() else self.STB_LOCAL,  # bağlayıcı
                st_type,                     # tür
                0                            # shndx (şimdilik 0)
            )

        return symtab, strtab

    # ELF başlığını oluşturur
    def _create_elf_header(self, entry, phnum, shnum):
        # ELF e_ident alanı (ilk 16 byte)
        e_ident = struct.pack(
            '<4sBBB9s',
            self.ELF_MAGIC,
            self.ELF_CLASS_32,
            self.ELF_DATA_LITTLE,
            self.ELF_VERSION,
            b'\x00' * 9  # padding
        )

        # ELF header kalan alanlar
        header = struct.pack(
            '<HHIIIIIHHHHHH',
            self.ELF_TYPE_EXEC,       # dosya tipi (yürütülebilir)
            self.ELF_MACHINE_MSP430,  # hedef makine
            1,                        # versiyon
            entry,                    # giriş adresi
            52,                       # program header başlangıcı (offset)
            0x600,                    # section header başlangıcı (offset)
            0,                        # flags
            52,                       # ELF header boyutu
            32,                       # program header boyutu
            phnum,                    # program header sayısı
            40,                       # section header boyutu
            shnum,                    # section header sayısı
            1                         # shstrtab index'i
        )

        return e_ident + header

    # Program başlığı (segment) oluşturur
    def _create_program_header(self, phdr):
        return struct.pack(
            '<IIIIIIII',
            phdr['type'], phdr['offset'], phdr['vaddr'], phdr['paddr'],
            phdr['filesz'], phdr['memsz'], phdr['flags'], phdr['align']
        )

    # Section header (şimdilik kullanılmıyor)
    def _create_section_header(self, shdr):
        return struct.pack(
            '<IIIIIIIIII',
            shdr['name'], shdr['type'], shdr['flags'], shdr['addr'],
            shdr['offset'], shdr['size'], shdr['link'], shdr['info'],
            shdr['addralign'], shdr['entsize']
        )
