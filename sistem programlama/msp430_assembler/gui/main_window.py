import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from assembler.core import assemble
from assembler.sections import symbols
from assembler.memory import add_to_memory
from assembler.linker import linked_labels
from gui.menu_handlers import open_file, save_file
from gui.dialogs import show_about, show_usage, show_supported_commands
import struct

code_input = None
output_display = None
symbol_output_display = None
line_numbers = None
style = None
notebook = None
symbol_table_display = None  # Treeview sembol tablosu için


def get_program_headers(elf_data):
    e_phoff = struct.unpack_from("<I", elf_data, 28)[0]
    e_phentsize = struct.unpack_from("<H", elf_data, 42)[0]
    e_phnum = struct.unpack_from("<H", elf_data, 44)[0]

    headers = []
    for i in range(e_phnum):
        offset = e_phoff + i * e_phentsize
        ph = struct.unpack_from("<IIIIIIII", elf_data, offset)
        headers.append({
            "type": ph[0],
            "offset": ph[1],
            "vaddr": ph[2],
            "paddr": ph[3],
            "filesz": ph[4],
            "memsz": ph[5],
            "flags": ph[6],
            "align": ph[7],
        })
    return headers


def display_elf_content_as_report(elf_data, all_symbols):
    from assembler.sections import data_section, text_section
    program_headers = get_program_headers(elf_data)

    text_seg = None
    data_seg = None

    for ph in program_headers:
        if ph['flags'] & 0x1 and ph['flags'] & 0x4:  # Execute & Read → .text
            text_seg = ph
        elif ph['flags'] & 0x2 and ph['flags'] & 0x4:  # Write & Read → .data
            data_seg = ph

    output_display.config(state="normal")
    output_display.delete("1.0", "end")

    # ELF Header
    output_display.insert(tk.END, "ELF Header:\n", "section")
    magic = ' '.join(f"{b:02X}" for b in elf_data[:16])
    output_display.insert(tk.END, f"Magic:          {magic}\n")
    output_display.insert(tk.END, f"Class:          ELF32\n")
    output_display.insert(tk.END, f"Data:           little endian\n")
    output_display.insert(tk.END, f"Type:           EXEC (Executable file)\n")
    output_display.insert(tk.END, f"Machine:        Texas Instruments msp430\n")

    entry_point = struct.unpack_from("<I", elf_data, 24)[0]
    output_display.insert(tk.END, f"Entry point:    0x{entry_point:04X} (address of _start)\n\n")

    # Section Headers (ELF'ten alınan)
    output_display.insert(tk.END, "Section Headers:\n\n", "section")
    output_display.insert(tk.END, "Name    Type      Address   Size   Flags    Purpose\n")
    if text_seg:
        output_display.insert(tk.END, f".text   PROGBITS  0x{text_seg['vaddr']:04X}    {text_seg['filesz']:<5}  AX       Code section\n")
    if data_seg:
        output_display.insert(tk.END, f".data   PROGBITS  0x{data_seg['vaddr']:04X}    {data_seg['filesz']:<5}  WA       Data section\n")
    output_display.insert(tk.END, "\n")

    # Program Headers (gerçek ELF verisinden)
    output_display.insert(tk.END, "Program Headers:\n\n", "section")
    output_display.insert(tk.END, "Type  VirtAddr  PhysAddr  FileSize  MemSize  Flags\n")

    for ph in program_headers:
        flags = ""
        if ph["flags"] & 0x4:  # Read
            flags += "R"
        if ph["flags"] & 0x2:  # Write
            flags += "W"
        if ph["flags"] & 0x1:  # Execute
            flags += "E"

        output_display.insert(tk.END,
            f"LOAD  0x{ph['vaddr']:04X}    0x{ph['paddr']:04X}     {ph['filesz']:<8} {ph['memsz']:<7} {flags}\n"
        )


    # Symbol Table
    output_display.insert(tk.END, "Symbol Table:\n\n", "section")
    output_display.insert(tk.END, "Name     Value     Type    Section\n")
 
    for sym, val in sorted(all_symbols.items(), key=lambda x: x[1]):
        
        section = ".text" if sym.upper() == "_START" else ".data"
        sym_type = "FUNC" if sym.upper() == "_START" else "OBJECT"
        if section == ".data":
            val += text_section.pc
        elif section == ".text":
            val += 0x0200
        output_display.insert(tk.END, f"{sym:<8}  0x{val:04X}   {sym_type:<6} {section}\n")

    # Memory Layout
    output_display.insert(tk.END, "\nMemory Layout:\n\n", "section")
    # .text section
    output_display.insert(tk.END, f"\nText Section ({0x0200:04X}):\n")
    for addr, value in sorted(text_section.content, key=lambda x: x[0]):
        output_display.insert(tk.END, f"0x{addr:04X}: 0x{value:04X}\n")
    # .data section
    output_display.insert(tk.END, f"Data Section ({text_section.pc:04X}):\n")
    for addr, value in sorted(data_section.content, key=lambda x: x[0]):
        label = ""
        for sym, val in all_symbols.items():
            if val == addr:
                label = f" ; {sym}"
        output_display.insert(tk.END, f"0x{addr:04X}: 0x{value:04X}{label}\n")



    output_display.config(state="disabled")

def display_elf_content(elf_data):
    symbol_output_display.config(state="normal")
    symbol_output_display.delete("1.0", tk.END)


    for i in range(0, len(elf_data), 16):
        chunk = elf_data[i:i+16]
        hex_part = ' '.join(f"{byte:02X}" for byte in chunk)
        ascii_part = ''.join((chr(byte) if 32 <= byte < 127 else '.') for byte in chunk)
        symbol_output_display.insert(tk.END, f"{i:08X}  {hex_part:<47}  {ascii_part}\n")



    symbol_output_display.config(state="disabled")

def update_line_numbers():
    lines = code_input.get("1.0", "end-1c").split("\n")
    line_numbers.config(state="normal")
    line_numbers.delete("1.0", "end")
    for i in range(1, len(lines) + 1):
        line_numbers.insert("end", f"{i}\n")
    line_numbers.config(state="disabled")

def syntax_highlight():
    code_input.tag_remove("keyword", "1.0", tk.END)
    code_input.tag_remove("directive", "1.0", tk.END)
    code_input.tag_config("keyword", foreground="#66D9EF")
    code_input.tag_config("directive", foreground="#A6E22E")

    keywords = ["MOV.W", "ADD.W", "SUB.W", "CMP.W", "BIC.W", "BIS.W", "XOR.W", "JNE", "JEQ", "JNC", "JC", "JN", "JGE", "JL", "JMP"]
    directives = [".text", ".data", ".bss", ".word", ".byte", ".string", ".set", ".equ", ".def", ".ref"]

    for word in keywords:
        start = "1.0"
        while True:
            pos = code_input.search(word.lower(), start, stopindex=tk.END, nocase=True)
            if not pos:
                break
            end = f"{pos}+{len(word)}c"
            code_input.tag_add("keyword", pos, end)
            start = end

    for word in directives:
        start = "1.0"
        while True:
            pos = code_input.search(word, start, stopindex=tk.END)
            if not pos:
                break
            end = f"{pos}+{len(word)}c"
            code_input.tag_add("directive", pos, end)
            start = end

def assemble_code():
    assembly_code = code_input.get("1.0", tk.END).strip()

    imported_files = []
    for line in assembly_code.split('\n'):
        line = line.strip()
        if line.lower().startswith('.include'):
            parts = line.split()
            if len(parts) > 1:
                filename = parts[1].strip('"\'')
                imported_files.append(filename)

    try:
        machine_code, all_symbols, elf_data = assemble(assembly_code, imported_files, base_dir=None)

        # Makine kodu çıktısı için: content olarak machine_code'ı kullanabiliriz
        content = {
            ".text": machine_code
        }
        display_output(content, all_symbols, success=True)
        display_elf_content_as_report(elf_data, all_symbols)
        display_elf_content(elf_data)
        display_memory_view()
        # Dosyaya kaydet (Opsiyonel)
        with open("file.elf", "wb") as f:
            f.write(elf_data)

        messagebox.showinfo("Başarılı", "Assemble işlemi tamamlandı ve ELF dosyası oluşturuldu.")
    except Exception as e:
        messagebox.showerror("Hata", f"Derleme sırasında hata oluştu:\n{e}")

def display_output(content, all_symbols, success=True):
    output_display.config(state="normal")
    output_display.delete("1.0", "end")
    output_display.insert(tk.END, "Assembled Output\n\n", "section")

    for section, data in content.items():
        output_display.insert(tk.END, f"Section: {section}\n")
        if isinstance(data, list):
            for addr, val in sorted(data, key=lambda x: x[0]):
                output_display.insert(tk.END, f"0x{addr:04X}: 0x{val:04X}\n")
        elif isinstance(data, bytes):
            # hex göster
            hex_str = ' '.join(f"{b:02X}" for b in data)
            output_display.insert(tk.END, hex_str + "\n")
        else:
            output_display.insert(tk.END, str(data) + "\n")
        output_display.insert(tk.END, "\n")

    output_display.config(state="disabled")
def display_memory_view():
    memory_values = add_to_memory()
    memory_display.config(state="normal")
    memory_display.delete("1.0", tk.END)
    
    # Başlık satırı
    memory_display.insert(tk.END, "Address \n")
    memory_display.insert(tk.END, "------- \n")
    
    start_address = 0x0000  # Artık 0x0000'dan başlıyor
    words_per_line = 8
    display_size = 0x300  # Gösterilecek bellek miktarı (isteğe göre ayarlayın)
    
    for i in range(0, display_size // 2, words_per_line):
        current_address = start_address + (i * 2)
        chunk = memory_values[i:i+words_per_line]
        
        # Özel renklendirme için
        line_tag = "text_section" if current_address >= 0x200 else "other_section"
        
        # Adres kısmı
        line = f"0x{current_address:04X}:  "
        memory_display.insert(tk.END, line, line_tag)
        
        # Değerler kısmı
        for val in chunk:
            val_str = f"0x{val:04X} "
            if current_address >= 0x200 and val != 0xFFFF:
                memory_display.insert(tk.END, val_str, "text_section")
            else:
                memory_display.insert(tk.END, val_str, "other_section")
        
        memory_display.insert(tk.END, "\n")
    
    memory_display.config(state="disabled")


def start_assembler_gui():
    global code_input, output_display, symbol_output_display, line_numbers, style, memory_display, notebook

    root = ttkb.Window(themename="darkly")
    root.title("MSP430 Assembler GUI")

    # Menü çubuğu
    menubar = tk.Menu(root)
    root.config(menu=menubar)

    file_menu = tk.Menu(menubar, tearoff=0)
    file_menu.add_command(label="Dosya Aç", command=lambda: open_file( code_input))
    file_menu.add_command(label="Dosya Kaydet", command=lambda: save_file(code_input))
    file_menu.add_separator()
    file_menu.add_command(label="Çıkış", command=root.quit)
    menubar.add_cascade(label="Dosya", menu=file_menu)

    help_menu = tk.Menu(menubar, tearoff=0)
    help_menu.add_command(label="Hakkında", command=show_about)
    help_menu.add_command(label="Kullanım", command=show_usage)
    help_menu.add_command(label="Desteklenen Komutlar", command=show_supported_commands)
    menubar.add_cascade(label="Yardım", menu=help_menu)

    # Solda satır numaraları
    line_numbers = tk.Text(root, width=4, padx=3, takefocus=0, border=0,
                           background="gray20", foreground="white", state="disabled")
    line_numbers.pack(side="left", fill="y")

    # Ana kod girişi
    code_input = tk.Text(root, undo=True, font=("Consolas", 12), wrap="none")
    code_input.pack(side="left", fill="both", expand=True)

    # Sağda tablarla çıktı gösterimi
    notebook = ttkb.Notebook(root)
    notebook.pack(side="right", fill="both", expand=True)

    # Makine kodu çıktısı
    output_display = scrolledtext.ScrolledText(notebook, font=("Consolas", 10))
    output_display.config(state="disabled")
    notebook.add(output_display, text="Çıktı")

    # ELF raw ve detaylar
    symbol_output_display = scrolledtext.ScrolledText(notebook, font=("Consolas", 10))
    symbol_output_display.config(state="disabled")
    notebook.add(symbol_output_display, text="ELF Detayları")
    memory_display = scrolledtext.ScrolledText(notebook, font=("Consolas", 10))
    memory_display.config(state="disabled")
    notebook.add(memory_display, text="Bellek Görünümü")
    # Kod girişine event bağla
    code_input.bind("<KeyRelease>", lambda e: [update_line_numbers(), syntax_highlight()])

    # Alt kısım butonları
    btn_frame = ttkb.Frame(root)
    btn_frame.pack(side="bottom", fill="x")

    assemble_btn = ttkb.Button(btn_frame, text="Assemble Et", command=assemble_code)
    assemble_btn.pack(side="left", padx=5, pady=5)

    clear_btn = ttkb.Button(btn_frame, text="Temizle", command=lambda: code_input.delete("1.0", "end"))
    clear_btn.pack(side="left", padx=5, pady=5)

    update_line_numbers()
    syntax_highlight()
  
    root.mainloop()

