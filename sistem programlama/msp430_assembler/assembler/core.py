import re
from .opcodes import OPCODES
from .expressions import evaluate_expression
from .sections import sections, text_section, data_section, bss_section, current_section, symbols, data, data_names
from .parser import first_pass
from .operand import parse_operand
from .linker import link, linked_labels
from .loader import process_includes
from .elf import ELFGenerator
def assemble_line(line, labels,symbol_names):
    global current_section, symbols
    tokens = re.sub(r"[,\s]+", " ", line).split()
    if not tokens:
        return None    
    if tokens[0].startswith("."):
        directive = tokens[0].lower()
       
        if directive == ".text":
            current_section = text_section
            return None
        elif directive == ".data":
            current_section = data_section
            return None
        elif directive == ".bss":
            current_section = bss_section
            return None
    
        elif directive == ".word":
            if current_section.type == "bss":
                current_section.reserve_space(2 * len(tokens[1:]))
            else:
                
                for val in tokens[1:]:
                    try:
                        if val.upper() in symbols:
                            value = symbols[val.upper()]
                        else:
                            value = int(val, 0)
                        data[f"label.{current_section.pc}"] = value
                        current_section.add_content(value, 2)
                    except ValueError:
                        raise ValueError(f"Geçersiz .word değeri: {val}")
            return None
        elif directive == ".byte":
            if current_section.type == "bss":
                current_section.reserve_space(len(tokens[1:]))
            else:
                for val in tokens[1:]:
                    try:
                        if val.upper() in symbols:
                            value = symbols[val.upper()]
                        else:
                            value = int(val, 0)
                        data[f"label.{current_section.pc}"] = value
                        current_section.add_content(value, 1)
                    except ValueError:
                        raise ValueError(f"Geçersiz .byte değeri: {val}")
            return None
        elif directive == ".string":
            if current_section.type == "bss":
                raise ValueError(".string directive not allowed in .bss section")
            string_val = "".join(tokens[1:]).replace('"','')
            for c in string_val:
                data_names[f"label.{current_section.pc}"] = 'string'
                data[f"label.{current_section.pc}"] = ord(c)
                current_section.add_content(ord(c), 1)
            return None
        elif directive in [".def", ".global"]:
            if len(tokens) < 2:
                raise ValueError(f"{directive} directive requires a symbol name")
            symbol = tokens[1].upper()
            symbols[symbol] = 0  
            return None
        elif directive == ".ref":
            if len(tokens) < 2:
                raise ValueError(".ref directive requires a symbol name")
            symbol = tokens[1].upper()
            
            symbol_names[symbol] = 'ref'  # Bu sembolün bir referans olduğunu işaretle  
            return None
        
  
        else:
            raise ValueError(f"Bilinmeyen direktif: {directive}")
        
    elif len(tokens) >= 3 and tokens[1].lower() in [".set", ".equ"]:
        symbol = tokens[0].upper()
        try:
            # İfadeyi değerlendir (0x1234 gibi hex değerleri destekler)
            value = evaluate_expression(tokens[2:])
            
            # Sembol tablosuna mutlaka kaydet
            symbols[symbol] = value
            symbol_names[symbol] = 'set'
            
            # Hata ayıklama için
            print(f"DEBUG: Symbol {symbol} set to {value} (hex: {hex(value)})")
        except ValueError as e:
            raise ValueError(f"Geçersiz {tokens[1]} değeri: {tokens[2]} - {str(e)}")
        return None
    mnemonic = tokens[0].upper()

    if mnemonic not in OPCODES:
        raise ValueError(f"Geçersiz komut: {mnemonic}")
    
    opcode = OPCODES[mnemonic]
    if mnemonic in ["MOV.W", "ADD.W", "SUB.W", "CMP.W", "BIC.W", "BIS.W", "XOR.W"]:
        if len(tokens) < 3:
            raise ValueError(f"Eksik operand: {line}")
        src, src_mode = parse_operand(tokens[1], labels)
        dst, dst_mode = parse_operand(tokens[2], labels)
        if src_mode == 10: # absolute mod
            target = tokens[1].strip().lstrip("&")
            instruction = opcode | (2 << 8) | dst | (1 << 4) | (dst_mode << 7)
            current_section.add_content(instruction, 2)
            if target.upper() in labels:
                    linked_labels[target.upper()] = labels[target.upper()]
                    current_section.add_label(labels[target.upper()])
                    current_section.add_content(labels[target.upper()], 2)
                    return None
            if target.upper() in symbols:
                    current_section.add_content(labels[target.upper()], 2)
                    return None
            else:
                try:
                    offset = int(target, 0)
                except ValueError:
                    raise ValueError(f"Geçersiz: {target}")

        if tokens[1].upper() in symbol_names:       
            if symbol_names[tokens[1].upper()] == 'set':
                src_mode = 5
        if src_mode == 2 and tokens[1].upper() in symbols:
            instruction = opcode | (src << 8) | dst | (1 << 4) | (dst_mode << 7)
            current_section.add_content(instruction, 2)
            temp_symbol = tokens[1].upper()
            if symbol_names[temp_symbol] == 'ref':
                current_section.add_content(0, 2) 
            elif symbol_names[temp_symbol] == 'def':
                target = tokens[1].strip()
  
                current_section.add_content(labels[target.upper()], 2)
            
            return None
        if src_mode == 1:  
            target = tokens[1].strip().lstrip("#")
            if target.upper() in labels:
                    instruction = opcode | (0 << 8) | dst | (3 << 4) | (0 << 7)
                    current_section.add_content(instruction, 2)
                    current_section.add_content(data[f"label.{src}"],2)
                    return None
            if target.upper() in symbols:
                    print(f"Symbols: {symbols}")
                    instruction = opcode | (0 << 8) | dst | (3 << 4) | (0 << 7)
                    current_section.add_content(instruction, 2)
                    current_section.add_content(symbols[target.upper()], 2)
                    print(f"DEBUG: Used symbol {target}={symbols[target.upper()]}")  # Hata ayıklama
                    return None
            else:
                instruction = opcode | (0 << 8) | dst | (3 << 4) | (0 << 7)
                current_section.add_content(instruction, 2)
                current_section.add_content(src, 2)  
        elif src_mode == 5:
            target = tokens[1].strip()
            instruction = opcode | (0 << 8) | dst | (1 << 4) | (dst_mode << 7)
            current_section.add_content(instruction, 2)

            if target.upper() in labels:
                linked_labels[target.upper()] = labels[target.upper()]
                current_section.add_label(labels[target.upper()])
                current_section.add_content(labels[target.upper()], 2)
                return None
            elif target.upper() in symbols:
                current_section.add_content(symbols[target.upper()], 2)
                return None
            else:
                # Sayısal offset kullanılıyorsa
                try:
                    offset = int(target, 0)
                except ValueError:
                    raise ValueError(f"Geçersiz: {target}")
        else:
            instruction = opcode | (src << 8) | dst | (src_mode << 4) | (dst_mode << 7)
            current_section.add_content(instruction, 2)
    elif mnemonic in ["JNE", "JEQ", "JNC", "JC", "JN", "JGE", "JL", "JMP"]:
        if len(tokens) < 2:
            raise ValueError(f"Eksik operand: {line}")
        
        # Hedef adresi al (etiket veya sayısal offset)
        target = tokens[1].strip()
        
        # Etiket kullanılıyorsa
        if target.upper() in labels:
            offset = labels[target.upper()] - (current_section.pc + 2)  # PC şu anki komutun başlangıcını gösterir
            offset = offset // 2  # MSP430'da offset word cinsindendir (2 byte)
        elif target.upper() in symbols:
            offset = symbols[target.upper()] - (current_section.pc + 2)
            offset = offset // 2
        else:
            # Sayısal offset kullanılıyorsa
            try:
                offset = int(target, 0)
            except ValueError:
                raise ValueError(f"Geçersiz jump hedefi: {target}")
        
        # Offset 10-bit signed (-512..511) olmalı
        if not -512 <= offset <= 511:
            raise ValueError(f"Jump offset çok büyük: {offset} (-512..511 aralığında olmalı)")
        
        # Instruction format: opcode | (10-bit offset)
        instruction = opcode | (offset & 0x3FF)  # 10-bit mask
        current_section.add_content(instruction, 2)    

    return None

from .sections import reset_globals

# Modify the assemble function to include ELF generation
def assemble(assembly_code, imported_files=None, base_dir=None):
    lines = assembly_code.splitlines()
    lines = [line.split(';')[0].strip() for line in assembly_code.split('\n') if line.strip()]
    lines = process_includes(lines, base_dir)

    try:
        processed_lines = process_includes(lines)
    except ValueError as e:
        return None, str(e)
    
    reset_globals()
    
    labels, remainder_lines, symbol_names = first_pass(processed_lines)
    
    for sect in sections.values():
        sect.pc = 0
        sect.content = []
    
    current_section = text_section
    text_section.pc = 512
    for remainder_line in remainder_lines:
        assemble_line(remainder_line, labels, symbol_names)
    link()

    text_section.content = reverse_bytes_and_update_content(text_section.content)
    data_section.content = reverse_bytes_and_update_content(data_section.content)
    bss_section.content = reverse_bytes_and_update_content(bss_section.content)
    machine_code = {}
    for sect_name, sect in sections.items():
        if sect.type in ["text", "data", "sect"]:
            machine_code[sect_name] = sect.content
    print(labels)
    all_symbols = {**labels}
    # Generate ELF file
    elf_generator = ELFGenerator()
    elf_data = elf_generator.generate_elf(machine_code, all_symbols)
 
    return machine_code, all_symbols, elf_data

def reverse_bytes_and_update_content(content):
    def reverse_bytes(val):
        hex_str = format(val, '04x')
        bytes_pairs = [hex_str[i:i+2] for i in range(0, len(hex_str), 2)]
        bytes_pairs.reverse()
        reversed_hex_str = ''.join(bytes_pairs)
        return int(reversed_hex_str, 16)

    # İkinci değerleri al, ters çevir ve int yap
    reversed_int_values = [reverse_bytes(val[1]) for val in content]

    # Yeni liste oluştur
    new_content = [(content[i][0], reversed_int_values[i]) for i in range(len(content))]
    return new_content
